// ============================================================================
// PulseLink 360 — Main Wearable Firmware (nRF52840)
// Vishwakarma Awards 2026-27 | Team ID: VK26-IITI-HT-0378
// ============================================================================

#include <Arduino.h>
#include <ArduinoJson.h>
#include "config.h"
#include "rule_engine.h"
#include "sensors.h"
#include "modem_a7672s.h"

PulseLinkSensors sensors;
PulseLinkRuleEngine ruleEngine;
OfflineAlertQueue offlineQueue;
ModemA7672S modem(Serial1);
GnssFix lastGnssFix;

uint32_t lastAccelMs = 0;
uint32_t lastHrPublishMs = 0;
uint32_t lastSpo2Ms = 0;
uint32_t lastTempMs = 0;
uint32_t lastGnssMs = 0;
uint32_t lastRetryMs = 0;

bool prevButtonState = HIGH;
bool sosButtonEvent = false;
bool cancelButtonEvent = false;

static void setFeedback(bool hapticOn, bool buzzerOn) {
    digitalWrite(PIN_VIBRATION_MOTOR, hapticOn ? HIGH : LOW);
    digitalWrite(PIN_BUZZER, buzzerOn ? HIGH : LOW);
}

static String buildPayloadJson(const VitalSample& s, AlertTrigger trig, bool isAlert) {
    JsonDocument doc;
    doc["device_id"] = DEVICE_ID;
    doc["team_id"] = TEAM_ID;
    doc["timestamp_ms"] = s.timestamp_ms;
    doc["hr_bpm"] = s.hr_bpm;
    doc["spo2_pct"] = s.spo2_pct;
    doc["temp_c"] = s.temp_c;
    doc["accel_mag_g"] = s.accel_mag_g;
    doc["sqi"] = s.sqi;
    doc["battery_pct"] = s.battery_pct;
    doc["state"] = (int)ruleEngine.state();
    doc["is_alert"] = isAlert;
    doc["trigger"] = PulseLinkRuleEngine::triggerName(trig);
    if (lastGnssFix.valid) {
        doc["lat"] = lastGnssFix.lat;
        doc["lon"] = lastGnssFix.lon;
    } else {
        doc["lat"] = nullptr;
        doc["lon"] = nullptr;
    }
    String out;
    serializeJson(doc, out);
    return out;
}

static void dispatchAlert(const VitalSample& s, AlertTrigger trig) {
    String payload = buildPayloadJson(s, trig, true);
    // 1. Always emit JSON over USB Serial (for bench logger / BLE gateway)
    Serial.println(payload);

    // 2. Attempt LTE Cat-1 HTTP POST to backend
    String url = String(BACKEND_HOST) + BACKEND_ALERT_PATH;
    bool sent = modem.postJsonHTTP(url.c_str(), payload);
    if (!sent) {
        // 3. Fallback to SMS with last-known GNSS coordinates
        String sms = String("PULSELINK360 ALERT [") +
                     PulseLinkRuleEngine::triggerName(trig) +
                     "] HR:" + String(s.hr_bpm, 0) +
                     " SpO2:" + String(s.spo2_pct, 0) + "%" +
                     " Temp:" + String(s.temp_c, 1) + "C";
        if (lastGnssFix.valid) {
            sms += " GPS:https://maps.google.com/?q=" +
                   String(lastGnssFix.lat, 6) + "," + String(lastGnssFix.lon, 6);
        }
        bool smsOk = modem.sendSmsFallback(CAREGIVER_PHONE, sms);
        if (!smsOk) {
            // 4. Store-and-forward offline queue
            AlertPacket pkt{};
            pkt.timestamp_ms = s.timestamp_ms;
            pkt.trigger = trig;
            pkt.hr_bpm = s.hr_bpm;
            pkt.spo2_pct = s.spo2_pct;
            pkt.temp_c = s.temp_c;
            pkt.battery_pct = s.battery_pct;
            pkt.lat = lastGnssFix.lat;
            pkt.lon = lastGnssFix.lon;
            offlineQueue.push(pkt);
        }
    }
}

void setup() {
    Serial.begin(115200);
    pinMode(PIN_SOS_BUTTON, INPUT_PULLUP);
    pinMode(PIN_VIBRATION_MOTOR, OUTPUT);
    pinMode(PIN_BUZZER, OUTPUT);
    setFeedback(false, false);

    bool sensorsOk = sensors.begin();
    bool modemOk = modem.begin();

    JsonDocument boot;
    boot["event"] = "BOOT";
    boot["device_id"] = DEVICE_ID;
    boot["max30102"] = sensors.snapshot().max30102_ok;
    boot["max30205"] = sensors.snapshot().max30205_ok;
    boot["lis3dh"] = sensors.snapshot().lis3dh_ok;
    boot["modem_a7672s"] = modemOk;
    boot["sensors_any_ok"] = sensorsOk;
    serializeJson(boot, Serial);
    Serial.println();

    // Short startup haptic blip
    setFeedback(true, false);
    delay(120);
    setFeedback(false, false);
}

void loop() {
    uint32_t now = millis();

    // Continuous PPG polling
    sensors.pollPPG();

    // Debounced SOS / Cancel button (active LOW)
    bool btn = digitalRead(PIN_SOS_BUTTON);
    if (prevButtonState == HIGH && btn == LOW) {
        if (ruleEngine.state() == STATE_CANCEL_WINDOW) {
            cancelButtonEvent = true;
        } else {
            sosButtonEvent = true;
        }
    }
    prevButtonState = btn;

    // 50 Hz accelerometer sampling & fall evaluation
    bool fallTriggered = false;
    if (now - lastAccelMs >= ACCEL_SAMPLE_MS) {
        lastAccelMs = now;
        sensors.pollAccel();
        if (ruleEngine.evaluateFall50Hz(sensors.snapshot().accel_mag_g, now)) {
            fallTriggered = true;
        }
    }

    // 10 s SpO2 window
    if (now - lastSpo2Ms >= SPO2_UPDATE_MS) {
        lastSpo2Ms = now;
        sensors.computeSpO2();
    }

    // 30 s body temperature polling
    if (now - lastTempMs >= TEMP_UPDATE_MS) {
        lastTempMs = now;
        sensors.pollTemperature();
    }

    // Periodic GNSS poll every 45 s
    if (now - lastGnssMs >= 45000) {
        lastGnssMs = now;
        modem.pollGNSS(lastGnssFix);
    }

    // 1 Hz rule engine & telemetry emit (or immediate on fall / SOS)
    if (fallTriggered || sosButtonEvent || cancelButtonEvent || (now - lastHrPublishMs >= HR_UPDATE_MS)) {
        lastHrPublishMs = now;
        const SensorSnapshot& sn = sensors.snapshot();

        VitalSample sample{};
        sample.timestamp_ms = now;
        sample.hr_bpm = sn.hr_bpm;
        sample.spo2_pct = sn.spo2_pct;
        sample.temp_c = sn.temp_c;
        sample.accel_mag_g = sn.accel_mag_g;
        sample.sqi = sn.sqi;
        sample.battery_pct = sensors.readBatteryPct();
        sample.sos_pressed = sosButtonEvent;
        sample.cancel_pressed = cancelButtonEvent;

        sosButtonEvent = false;
        cancelButtonEvent = false;

        AlertTrigger dispatchTrig = TRIGGER_NONE;
        bool shouldDispatch = ruleEngine.step(sample, fallTriggered, dispatchTrig);

        // Actuate haptic + buzzer during 30s cancel window or poor-contact prompt
        if (ruleEngine.state() == STATE_CANCEL_WINDOW) {
            bool pulse = ((now / 500) % 2) == 0;
            setFeedback(pulse, pulse);
        } else if (ruleEngine.state() == STATE_POOR_CONTACT_PROMPT) {
            setFeedback(((now / 1500) % 4) == 0, false);
        } else {
            setFeedback(false, false);
        }

        if (shouldDispatch) {
            dispatchAlert(sample, dispatchTrig);
        } else {
            String tel = buildPayloadJson(sample, ruleEngine.active_trigger(), false);
            Serial.println(tel);
        }
    }

    // Flush offline queue every 15 seconds if network recovered
    if (!offlineQueue.empty() && (now - lastRetryMs >= 15000)) {
        lastRetryMs = now;
        AlertPacket pkt{};
        if (offlineQueue.peek(pkt)) {
            VitalSample rs{};
            rs.timestamp_ms = pkt.timestamp_ms;
            rs.hr_bpm = pkt.hr_bpm;
            rs.spo2_pct = pkt.spo2_pct;
            rs.temp_c = pkt.temp_c;
            rs.battery_pct = pkt.battery_pct;
            String retryPayload = buildPayloadJson(rs, pkt.trigger, true);
            String url = String(BACKEND_HOST) + BACKEND_ALERT_PATH;
            if (modem.postJsonHTTP(url.c_str(), retryPayload)) {
                offlineQueue.pop(pkt);
            }
        }
    }
}
