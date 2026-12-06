// ============================================================================
// PulseLink 360 — Fast-Prototyping ESP32 Firmware (Lab-Available Alternative)
// Vishwakarma Awards 2026-27 | Team ID: VK26-IITI-HT-0378
// Supports ESP32 DevKit + MAX30102 (0x57) + MPU6050 (0x68) / LIS3DH (0x18)
// Streams over Wi-Fi HTTP POST directly to backend/server.py AND USB Serial.
// ============================================================================

#include <Arduino.h>
#include <Wire.h>
#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include <MAX30105.h>
#include <heartRate.h>
#include <spo2_algorithm.h>
#include "../pulselink_wearable/rule_engine.h"

// ---- Wi-Fi & Backend Configuration ----
const char* WIFI_SSID = "YOUR_LAB_WIFI";
const char* WIFI_PASS = "YOUR_WIFI_PASSWORD";
const char* BACKEND_URL = "http://192.168.1.100:8080/api/v1/telemetry";

// ---- ESP32 Pinout ----
static const int PIN_SDA = 21;
static const int PIN_SCL = 22;
static const int PIN_SOS_BTN = 14;   // Active LOW (INPUT_PULLUP)
static const int PIN_VIB_MOTOR = 26;
static const int PIN_BUZZER = 27;

// ---- I2C Addresses ----
static const uint8_t ADDR_MAX30102 = 0x57;
static const uint8_t ADDR_MPU6050  = 0x68;
static const uint8_t ADDR_MAX30205 = 0x48;

MAX30105 ppg;
PulseLinkRuleEngine ruleEngine;
OfflineAlertQueue offlineQueue;

bool max30102Ok = false;
bool mpu6050Ok = false;
bool max30205Ok = false;

float currentHr = 0.0f;
float currentSpo2 = 0.0f;
float currentTemp = 36.6f;
float accelMagG = 1.0f;
uint8_t currentSqi = 0;

uint32_t lastBeatMs = 0;
uint32_t lastAccelMs = 0;
uint32_t lastPublishMs = 0;
uint32_t lastSpo2Ms = 0;
uint32_t lastTempMs = 0;
bool prevBtn = HIGH;

static const int SPO2_LEN = 100;
uint32_t irBuf[SPO2_LEN];
uint32_t redBuf[SPO2_LEN];
int bufIdx = 0;

static bool i2cPresent(uint8_t addr) {
    Wire.beginTransmission(addr);
    return Wire.endTransmission() == 0;
}

static float readMpu6050AccelG() {
    Wire.beginTransmission(ADDR_MPU6050);
    Wire.write(0x3B); // ACCEL_XOUT_H
    if (Wire.endTransmission(false) != 0) return 1.0f;
    if (Wire.requestFrom(ADDR_MPU6050, (uint8_t)6) != 6) return 1.0f;
    int16_t ax = (Wire.read() << 8) | Wire.read();
    int16_t ay = (Wire.read() << 8) | Wire.read();
    int16_t az = (Wire.read() << 8) | Wire.read();
    // Default +/-2g -> 16384 LSB/g
    float gx = ax / 16384.0f;
    float gy = ay / 16384.0f;
    float gz = az / 16384.0f;
    return sqrtf(gx * gx + gy * gy + gz * gz);
}

static float readMax30205TempC() {
    Wire.beginTransmission(ADDR_MAX30205);
    Wire.write(0x00);
    if (Wire.endTransmission(false) != 0) return currentTemp;
    if (Wire.requestFrom(ADDR_MAX30205, (uint8_t)2) != 2) return currentTemp;
    int16_t raw = ((int16_t)Wire.read() << 8) | Wire.read();
    return raw * 0.00390625f;
}

static bool postTelemetryJson(const String& json) {
    if (WiFi.status() != WL_CONNECTED) return false;
    HTTPClient http;
    http.begin(BACKEND_URL);
    http.addHeader("Content-Type", "application/json");
    int code = http.POST(json);
    http.end();
    return code >= 200 && code < 300;
}

void setup() {
    Serial.begin(115200);
    pinMode(PIN_SOS_BTN, INPUT_PULLUP);
    pinMode(PIN_VIB_MOTOR, OUTPUT);
    pinMode(PIN_BUZZER, OUTPUT);

    Wire.begin(PIN_SDA, PIN_SCL);
    Wire.setClock(400000);

    max30102Ok = ppg.begin(Wire, I2C_SPEED_FAST, ADDR_MAX30102);
    if (max30102Ok) {
        ppg.setup(0x2F, 4, 2, 100, 411, 4096);
    }

    mpu6050Ok = i2cPresent(ADDR_MPU6050);
    if (mpu6050Ok) {
        Wire.beginTransmission(ADDR_MPU6050);
        Wire.write(0x6B); // PWR_MGMT_1
        Wire.write(0x00); // Wake up MPU6050
        Wire.endTransmission();
    }

    max30205Ok = i2cPresent(ADDR_MAX30205);

    WiFi.begin(WIFI_SSID, WIFI_PASS);
    uint32_t t0 = millis();
    while (WiFi.status() != WL_CONNECTED && millis() - t0 < 6000) {
        delay(250);
    }

    Serial.printf("{\"event\":\"BOOT\",\"board\":\"ESP32\",\"max30102\":%s,\"mpu6050\":%s,\"max30205\":%s,\"wifi\":%s}\n",
                  max30102Ok ? "true" : "false",
                  mpu6050Ok ? "true" : "false",
                  max30205Ok ? "true" : "false",
                  WiFi.status() == WL_CONNECTED ? "true" : "false");
}

void loop() {
    uint32_t now = millis();

    if (max30102Ok) {
        uint32_t ir = ppg.getIR();
        uint32_t red = ppg.getRed();
        currentSqi = (ir < 20000) ? 15 : (ir < 45000 ? 60 : 92);
        if (checkForBeat(ir)) {
            uint32_t dt = now - lastBeatMs;
            lastBeatMs = now;
            float bpm = 60.0f / (dt / 1000.0f);
            if (bpm > 35.0f && bpm < 220.0f) {
                currentHr = bpm;
            }
        }
        if (bufIdx < SPO2_LEN) {
            irBuf[bufIdx] = ir;
            redBuf[bufIdx] = red;
            bufIdx++;
        }
    }

    bool btn = digitalRead(PIN_SOS_BTN);
    bool sosEvt = false, cancelEvt = false;
    if (prevBtn == HIGH && btn == LOW) {
        if (ruleEngine.state() == STATE_CANCEL_WINDOW) cancelEvt = true;
        else sosEvt = true;
    }
    prevBtn = btn;

    bool fallTriggered = false;
    if (now - lastAccelMs >= 20) {
        lastAccelMs = now;
        if (mpu6050Ok) accelMagG = readMpu6050AccelG();
        if (ruleEngine.evaluateFall50Hz(accelMagG, now)) fallTriggered = true;
    }

    if (now - lastSpo2Ms >= 10000 && max30102Ok && bufIdx >= SPO2_LEN) {
        lastSpo2Ms = now;
        int32_t spo2 = 0, hr = 0;
        int8_t vSpo2 = 0, vHr = 0;
        maxim_heart_rate_and_oxygen_saturation(irBuf, SPO2_LEN, redBuf, &spo2, &vSpo2, &hr, &vHr);
        if (vSpo2 && spo2 >= 70 && spo2 <= 100) currentSpo2 = (float)spo2;
        bufIdx = 0;
    }

    if (now - lastTempMs >= 30000 && max30205Ok) {
        lastTempMs = now;
        currentTemp = readMax30205TempC();
    }

    if (fallTriggered || sosEvt || cancelEvt || (now - lastPublishMs >= 1000)) {
        lastPublishMs = now;
        VitalSample s{};
        s.timestamp_ms = now;
        s.hr_bpm = currentHr;
        s.spo2_pct = currentSpo2;
        s.temp_c = currentTemp;
        s.accel_mag_g = accelMagG;
        s.sqi = currentSqi;
        s.battery_pct = 90;
        s.sos_pressed = sosEvt;
        s.cancel_pressed = cancelEvt;

        AlertTrigger trig = TRIGGER_NONE;
        bool dispatch = ruleEngine.step(s, fallTriggered, trig);

        bool pulse = (ruleEngine.state() == STATE_CANCEL_WINDOW) && (((now / 500) % 2) == 0);
        digitalWrite(PIN_VIB_MOTOR, pulse ? HIGH : LOW);
        digitalWrite(PIN_BUZZER, pulse ? HIGH : LOW);

        JsonDocument doc;
        doc["device_id"] = "PL360-ESP32-01";
        doc["timestamp_ms"] = now;
        doc["hr_bpm"] = s.hr_bpm;
        doc["spo2_pct"] = s.spo2_pct;
        doc["temp_c"] = s.temp_c;
        doc["accel_mag_g"] = s.accel_mag_g;
        doc["sqi"] = s.sqi;
        doc["battery_pct"] = s.battery_pct;
        doc["state"] = (int)ruleEngine.state();
        doc["is_alert"] = dispatch;
        doc["trigger"] = PulseLinkRuleEngine::triggerName(dispatch ? trig : ruleEngine.active_trigger());
        doc["link_type"] = "ESP32_WIFI";
        String out;
        serializeJson(doc, out);

        Serial.println(out);
        if (!postTelemetryJson(out) && dispatch) {
            AlertPacket pkt{};
            pkt.timestamp_ms = now;
            pkt.trigger = trig;
            pkt.hr_bpm = s.hr_bpm;
            pkt.spo2_pct = s.spo2_pct;
            pkt.temp_c = s.temp_c;
            pkt.battery_pct = s.battery_pct;
            offlineQueue.push(pkt);
        }
    }
}
