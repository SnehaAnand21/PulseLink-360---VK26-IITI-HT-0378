#ifndef PULSELINK_SENSORS_H
#define PULSELINK_SENSORS_H

#include <Arduino.h>
#include <Wire.h>
#include <MAX30105.h>
#include <heartRate.h>
#include <spo2_algorithm.h>
#include <Adafruit_LIS3DH.h>
#include <Adafruit_Sensor.h>
#include "config.h"

// ============================================================================
// Sensor Abstraction for MAX30102 (0x57), MAX30205 (0x48), LIS3DH (0x18)
// ============================================================================

struct SensorSnapshot {
    float hr_bpm = 0.0f;
    float spo2_pct = 0.0f;
    float temp_c = 0.0f;
    float accel_x_g = 0.0f;
    float accel_y_g = 0.0f;
    float accel_z_g = 1.0f;
    float accel_mag_g = 1.0f;
    uint8_t sqi = 0; // Signal Quality Index 0..100
    bool max30102_ok = false;
    bool max30205_ok = false;
    bool lis3dh_ok = false;
};

class PulseLinkSensors {
public:
    bool begin() {
        Wire.begin();
        Wire.setClock(400000);

        // 1. MAX30102 PPG (0x57)
        snap_.max30102_ok = ppg_.begin(Wire, I2C_SPEED_FAST, I2C_ADDR_MAX30102);
        if (snap_.max30102_ok) {
            ppg_.setup(0x2F, 4, 2, 100, 411, 4096); // LED power, avg=4, Red+IR, 100Hz
            ppg_.setPulseAmplitudeRed(0x24);
            ppg_.setPulseAmplitudeIR(0x24);
        }

        // 2. MAX30205 Body Temp (0x48) - verify I2C ACK
        Wire.beginTransmission(I2C_ADDR_MAX30205);
        snap_.max30205_ok = (Wire.endTransmission() == 0);
        if (snap_.max30205_ok) {
            Wire.beginTransmission(I2C_ADDR_MAX30205);
            Wire.write(0x01); // Configuration register
            Wire.write(0x00); // Continuous normal mode
            Wire.endTransmission();
        }

        // 3. LIS3DH 3-axis Accelerometer (0x18)
        snap_.lis3dh_ok = accel_.begin(I2C_ADDR_LIS3DH);
        if (snap_.lis3dh_ok) {
            accel_.setRange(LIS3DH_RANGE_8_G);
            accel_.setDataRate(LIS3DH_DATARATE_50_HZ);
        }

        return snap_.max30102_ok || snap_.max30205_ok || snap_.lis3dh_ok;
    }

    // Call at 50 Hz
    void pollAccel() {
        if (!snap_.lis3dh_ok) return;
        sensors_event_t ev;
        accel_.getEvent(&ev);
        const float G = 9.80665f;
        snap_.accel_x_g = ev.acceleration.x / G;
        snap_.accel_y_g = ev.acceleration.y / G;
        snap_.accel_z_g = ev.acceleration.z / G;
        snap_.accel_mag_g = sqrtf(
            snap_.accel_x_g * snap_.accel_x_g +
            snap_.accel_y_g * snap_.accel_y_g +
            snap_.accel_z_g * snap_.accel_z_g
        );
    }

    // Call continuously in loop() to feed beat & SpO2 buffers
    void pollPPG() {
        if (!snap_.max30102_ok) return;
        uint32_t ir = ppg_.getIR();
        uint32_t red = ppg_.getRed();

        // Simple skin-contact & perfusion SQI heuristic
        if (ir < 20000) {
            snap_.sqi = 15; // Finger/wrist lifted or poor contact
            return;
        } else if (ir < 45000) {
            snap_.sqi = 60;
        } else {
            snap_.sqi = 92;
        }

        if (checkForBeat(ir)) {
            uint32_t delta = millis() - last_beat_ms_;
            last_beat_ms_ = millis();
            float bpm = 60.0f / (delta / 1000.0f);
            if (bpm > 35.0f && bpm < 220.0f) {
                rates_[rate_spot_++ % RATE_SIZE] = (uint8_t)bpm;
                float sum = 0.0f;
                for (uint8_t i = 0; i < RATE_SIZE; i++) sum += rates_[i];
                snap_.hr_bpm = sum / RATE_SIZE;
            }
        }

        // Fill 100-sample SpO2 buffer when still
        if (ppg_buf_idx_ < SPO2_BUF_LEN) {
            ir_buf_[ppg_buf_idx_] = ir;
            red_buf_[ppg_buf_idx_] = red;
            ppg_buf_idx_++;
        }
    }

    // Call every 10 seconds to compute screening-grade SpO2
    void computeSpO2() {
        if (!snap_.max30102_ok || ppg_buf_idx_ < SPO2_BUF_LEN) return;
        int32_t spo2 = 0;
        int8_t valid_spo2 = 0;
        int32_t hr = 0;
        int8_t valid_hr = 0;
        maxim_heart_rate_and_oxygen_saturation(
            ir_buf_, SPO2_BUF_LEN, red_buf_, &spo2, &valid_spo2, &hr, &valid_hr
        );
        if (valid_spo2 && spo2 >= 70 && spo2 <= 100) {
            snap_.spo2_pct = (float)spo2;
        }
        ppg_buf_idx_ = 0;
    }

    // Call every 30 seconds for MAX30205 body temperature (0.00390625 C/LSB)
    void pollTemperature() {
        if (!snap_.max30205_ok) return;
        Wire.beginTransmission(I2C_ADDR_MAX30205);
        Wire.write(0x00); // Temperature register
        if (Wire.endTransmission(false) != 0) return;
        if (Wire.requestFrom((uint8_t)I2C_ADDR_MAX30205, (uint8_t)2) == 2) {
            int16_t raw = ((int16_t)Wire.read() << 8) | Wire.read();
            snap_.temp_c = raw * 0.00390625f;
        }
    }

    uint8_t readBatteryPct() const {
        int raw = analogRead(PIN_VBAT_ADC);
        // 12-bit ADC (0..4095), 3.3V ref, 1:1 divider -> VBAT = raw * 6.6 / 4095
        float vbat = (raw * 6.6f) / 4095.0f;
        if (vbat >= 4.15f) return 100;
        if (vbat <= 3.30f) return 5;
        return (uint8_t)(((vbat - 3.30f) / (4.15f - 3.30f)) * 95.0f + 5.0f);
    }

    const SensorSnapshot& snapshot() const { return snap_; }

private:
    MAX30105 ppg_;
    Adafruit_LIS3DH accel_;
    SensorSnapshot snap_;

    static const uint8_t RATE_SIZE = 4;
    uint8_t rates_[RATE_SIZE] = {72, 72, 72, 72};
    uint8_t rate_spot_ = 0;
    uint32_t last_beat_ms_ = 0;

    static const int SPO2_BUF_LEN = 100;
    uint32_t ir_buf_[SPO2_BUF_LEN];
    uint32_t red_buf_[SPO2_BUF_LEN];
    int ppg_buf_idx_ = 0;
};

#endif // PULSELINK_SENSORS_H
