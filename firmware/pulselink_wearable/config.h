#ifndef PULSELINK_CONFIG_H
#define PULSELINK_CONFIG_H

// ============================================================================
// PulseLink 360 Hardware Pinout & Constants (Matches Round 2 Slide 5 & 7)
// Team ID: VK26-IITI-HT-0378
// ============================================================================

#define DEVICE_ID               "PL360-VK26-01"
#define TEAM_ID                 "VK26-IITI-HT-0378"

// I2C Bus (nRF52840 P0.26 / P0.27)
#define PIN_I2C_SDA             26   // P0.26
#define PIN_I2C_SCL             27   // P0.27

// I2C Sensor Addresses
#define I2C_ADDR_MAX30102       0x57 // HR + SpO2 PPG
#define I2C_ADDR_MAX30205       0x48 // Clinical-grade body temp
#define I2C_ADDR_LIS3DH         0x18 // 3-axis accelerometer

// SIMCom A7672S-LASE LTE Cat-1 + GNSS UART (nRF52840 P0.06 / P0.08 / P0.15)
#define PIN_MODEM_TX            6    // P0.06 -> Modem RXD
#define PIN_MODEM_RX            8    // P0.08 <- Modem TXD
#define PIN_MODEM_PWRKEY        15   // P0.15
#define MODEM_BAUD              115200

// User I/O & Actuation
#define PIN_SOS_BUTTON          11   // P0.11 (Active LOW with internal pull-up)
#define PIN_VIBRATION_MOTOR     13   // P0.13 (Active HIGH via MOSFET driver)
#define PIN_BUZZER              14   // P0.14 (PWM / Active HIGH)

// Power & Safety Monitoring
#define PIN_VBAT_ADC            2    // P0.02 / AIN0 (1:1 resistor divider from VBAT)
#define PIN_NTC_ADC             3    // P0.03 / AIN1 (Battery thermistor)

// Sampling & Timing Intervals (ms)
#define ACCEL_SAMPLE_MS         20      // 50 Hz LIS3DH sampling
#define HR_UPDATE_MS            1000    // 1 Hz HR & telemetry publish
#define SPO2_UPDATE_MS          10000   // 10 s SpO2 evaluation window
#define TEMP_UPDATE_MS          30000   // 30 s body temp polling
#define HEARTBEAT_MS            60000   // 60 s normal cloud heartbeat
#define CANCEL_WINDOW_MS        30000   // 30 s patient cancel window
#define POST_FALL_STILL_MS      5000    // 5 s post-impact stillness verification
#define WATCHDOG_TIMEOUT_S      5       // Hardware WDT timeout (seconds)

// Physiological & Safety Thresholds (Configurable per-patient from cloud)
#define HR_MIN_BPM              45.0f
#define HR_MAX_BPM              130.0f
#define SPO2_MIN_PCT            90.0f
#define TEMP_MIN_C              35.0f
#define TEMP_MAX_C              38.5f
#define FALL_IMPACT_G           2.60f   // > 2.6 g vector magnitude spike
#define FALL_STILL_DELTA_G      0.18f   // < 0.18 g variation around 1 g after impact
#define MIN_SQI_THRESHOLD       65      // Minimum PPG signal quality index (0-100)
#define BATTERY_LOW_PCT         20
#define BATTERY_CRITICAL_PCT    5
#define MAX_OFFLINE_QUEUE       16

// Backend Endpoint (update to your laptop IP or deployed HTTPS URL for Stage 3)
#define BACKEND_HOST            "http://192.168.1.100:8080"
#define BACKEND_TELEMETRY_PATH  "/api/v1/telemetry"
#define BACKEND_ALERT_PATH      "/api/v1/alerts"
#define CAREGIVER_PHONE         "+910000000000"

#endif // PULSELINK_CONFIG_H
