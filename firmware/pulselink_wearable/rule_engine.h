#ifndef PULSELINK_RULE_ENGINE_H
#define PULSELINK_RULE_ENGINE_H

#include <stdint.h>
#include <math.h>
#include <string.h>

// ============================================================================
// Pure C++ Edge Rule Engine, Fall Detector, 30s Cancel Window & Offline Queue
// Hardware-independent so it can run both on nRF52840 and host unit tests.
// ============================================================================

enum AlertTrigger {
    TRIGGER_NONE = 0,
    TRIGGER_MANUAL_SOS,
    TRIGGER_FALL_DETECTED,
    TRIGGER_ABNORMAL_HR,
    TRIGGER_LOW_SPO2,
    TRIGGER_ABNORMAL_TEMP,
    TRIGGER_LOW_BATTERY_CRITICAL
};

enum DeviceAlertState {
    STATE_NORMAL = 0,
    STATE_CANCEL_WINDOW,      // 30 s haptic + buzzer countdown
    STATE_ALERT_ACTIVE,       // Escalated to backend / SMS fallback
    STATE_POOR_CONTACT_PROMPT // Suppress SpO2/HR alert, prompt strap adjust
};

struct VitalSample {
    uint32_t timestamp_ms;
    float hr_bpm;
    float spo2_pct;
    float temp_c;
    float accel_mag_g;
    uint8_t sqi;          // Signal Quality Index 0..100
    uint8_t battery_pct;
    bool sos_pressed;
    bool cancel_pressed;
};

struct AlertPacket {
    uint32_t timestamp_ms;
    AlertTrigger trigger;
    float hr_bpm;
    float spo2_pct;
    float temp_c;
    uint8_t battery_pct;
    double lat;
    double lon;
    bool valid;
};

class OfflineAlertQueue {
public:
    OfflineAlertQueue() : head_(0), tail_(0), count_(0) {
        memset(buf_, 0, sizeof(buf_));
    }

    bool push(const AlertPacket& pkt) {
        if (count_ >= CAPACITY) {
            // Overwrite oldest entry to keep newest emergency packet
            head_ = (head_ + 1) % CAPACITY;
            count_--;
        }
        buf_[tail_] = pkt;
        buf_[tail_].valid = true;
        tail_ = (tail_ + 1) % CAPACITY;
        count_++;
        return true;
    }

    bool peek(AlertPacket& out) const {
        if (count_ == 0) return false;
        out = buf_[head_];
        return true;
    }

    bool pop(AlertPacket& out) {
        if (count_ == 0) return false;
        out = buf_[head_];
        buf_[head_].valid = false;
        head_ = (head_ + 1) % CAPACITY;
        count_--;
        return true;
    }

    int size() const { return count_; }
    bool empty() const { return count_ == 0; }

private:
    static const int CAPACITY = 16;
    AlertPacket buf_[CAPACITY];
    int head_;
    int tail_;
    int count_;
};

class PulseLinkRuleEngine {
public:
    PulseLinkRuleEngine()
        : state_(STATE_NORMAL),
          active_trigger_(TRIGGER_NONE),
          cancel_start_ms_(0),
          impact_detected_(false),
          impact_ms_(0),
          still_start_ms_(0),
          abnormal_hr_streak_(0),
          low_spo2_streak_(0),
          abnormal_temp_streak_(0) {}

    DeviceAlertState state() const { return state_; }
    AlertTrigger active_trigger() const { return active_trigger_; }

    // Evaluate 50 Hz accelerometer sample for impact + post-fall stillness
    bool evaluateFall50Hz(float accel_mag_g, uint32_t now_ms) {
        if (accel_mag_g >= 2.60f) {
            impact_detected_ = true;
            impact_ms_ = now_ms;
            still_start_ms_ = 0;
            return false;
        }

        if (impact_detected_) {
            // Timeout impact window after 12 seconds if person keeps moving
            if (now_ms - impact_ms_ > 12000) {
                impact_detected_ = false;
                still_start_ms_ = 0;
                return false;
            }
            float delta_from_1g = fabsf(accel_mag_g - 1.0f);
            if (delta_from_1g <= 0.18f) {
                if (still_start_ms_ == 0) {
                    still_start_ms_ = now_ms;
                } else if (now_ms - still_start_ms_ >= 5000) {
                    impact_detected_ = false;
                    still_start_ms_ = 0;
                    return true;
                }
            } else {
                still_start_ms_ = 0;
            }
        }
        return false;
    }

    // Main 1 Hz / event step; returns true on the exact tick a confirmed alert must be dispatched
    bool step(const VitalSample& s, bool fall_triggered, AlertTrigger& dispatch_trigger) {
        dispatch_trigger = TRIGGER_NONE;

        // Handle active 30-second patient cancel window first
        if (state_ == STATE_CANCEL_WINDOW) {
            if (s.cancel_pressed) {
                state_ = STATE_NORMAL;
                active_trigger_ = TRIGGER_NONE;
                abnormal_hr_streak_ = 0;
                low_spo2_streak_ = 0;
                return false;
            }
            if (s.timestamp_ms - cancel_start_ms_ >= 30000) {
                state_ = STATE_ALERT_ACTIVE;
                dispatch_trigger = active_trigger_;
                return true;
            }
            return false;
        }

        // Manual SOS enters 30s cancel window (or immediate if already pressed twice)
        if (s.sos_pressed && state_ != STATE_ALERT_ACTIVE) {
            enterCancelWindow(TRIGGER_MANUAL_SOS, s.timestamp_ms);
            return false;
        }

        if (fall_triggered && state_ != STATE_ALERT_ACTIVE) {
            enterCancelWindow(TRIGGER_FALL_DETECTED, s.timestamp_ms);
            return false;
        }

        // Critical battery last-gasp alert (<= 5%) bypasses cancel window
        if (s.battery_pct <= 5 && state_ == STATE_NORMAL) {
            state_ = STATE_ALERT_ACTIVE;
            active_trigger_ = TRIGGER_LOW_BATTERY_CRITICAL;
            dispatch_trigger = TRIGGER_LOW_BATTERY_CRITICAL;
            return true;
        }

        // Motion & Signal-Quality Gate: suppress PPG alerts on poor contact or heavy motion
        bool is_still = fabsf(s.accel_mag_g - 1.0f) <= 0.20f;
        if (s.sqi < 65) {
            abnormal_hr_streak_ = 0;
            low_spo2_streak_ = 0;
            if (state_ == STATE_NORMAL) {
                state_ = STATE_POOR_CONTACT_PROMPT;
            }
            return false;
        } else if (state_ == STATE_POOR_CONTACT_PROMPT) {
            state_ = STATE_NORMAL;
        }

        // Multi-sample persistence to cut spurious transient alarms
        if (s.hr_bpm > 0.0f && (s.hr_bpm < 45.0f || s.hr_bpm > 130.0f)) {
            abnormal_hr_streak_++;
        } else {
            abnormal_hr_streak_ = 0;
        }

        if (is_still && s.spo2_pct > 0.0f && s.spo2_pct < 90.0f) {
            low_spo2_streak_++;
        } else if (s.spo2_pct >= 90.0f) {
            low_spo2_streak_ = 0;
        }

        if (s.temp_c > 0.0f && (s.temp_c < 35.0f || s.temp_c > 38.5f)) {
            abnormal_temp_streak_++;
        } else {
            abnormal_temp_streak_ = 0;
        }

        if (state_ == STATE_NORMAL) {
            if (abnormal_hr_streak_ >= 5) {
                enterCancelWindow(TRIGGER_ABNORMAL_HR, s.timestamp_ms);
            } else if (low_spo2_streak_ >= 2) {
                enterCancelWindow(TRIGGER_LOW_SPO2, s.timestamp_ms);
            } else if (abnormal_temp_streak_ >= 2) {
                enterCancelWindow(TRIGGER_ABNORMAL_TEMP, s.timestamp_ms);
            }
        }
        return false;
    }

    void acknowledgeFromCloud() {
        state_ = STATE_NORMAL;
        active_trigger_ = TRIGGER_NONE;
        abnormal_hr_streak_ = 0;
        low_spo2_streak_ = 0;
        abnormal_temp_streak_ = 0;
    }

    uint32_t cancelRemainingMs(uint32_t now_ms) const {
        if (state_ != STATE_CANCEL_WINDOW) return 0;
        uint32_t elapsed = now_ms - cancel_start_ms_;
        return (elapsed >= 30000) ? 0 : (30000 - elapsed);
    }

    static const char* triggerName(AlertTrigger t) {
        switch (t) {
            case TRIGGER_MANUAL_SOS: return "MANUAL_SOS";
            case TRIGGER_FALL_DETECTED: return "FALL_DETECTED";
            case TRIGGER_ABNORMAL_HR: return "ABNORMAL_HR";
            case TRIGGER_LOW_SPO2: return "LOW_SPO2";
            case TRIGGER_ABNORMAL_TEMP: return "ABNORMAL_TEMP";
            case TRIGGER_LOW_BATTERY_CRITICAL: return "LOW_BATTERY_CRITICAL";
            default: return "NONE";
        }
    }

private:
    void enterCancelWindow(AlertTrigger t, uint32_t now_ms) {
        state_ = STATE_CANCEL_WINDOW;
        active_trigger_ = t;
        cancel_start_ms_ = now_ms;
    }

    DeviceAlertState state_;
    AlertTrigger active_trigger_;
    uint32_t cancel_start_ms_;

    bool impact_detected_;
    uint32_t impact_ms_;
    uint32_t still_start_ms_;

    uint8_t abnormal_hr_streak_;
    uint8_t low_spo2_streak_;
    uint8_t abnormal_temp_streak_;
};

#endif // PULSELINK_RULE_ENGINE_H
