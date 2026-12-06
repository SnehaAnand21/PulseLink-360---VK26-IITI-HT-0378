#ifndef PULSELINK_MODEM_A7672S_H
#define PULSELINK_MODEM_A7672S_H

#include <Arduino.h>
#include "config.h"

// ============================================================================
// SIMCom A7672S-LASE LTE Cat-1 + GNSS AT Command Driver
// ============================================================================

struct GnssFix {
    bool valid = false;
    double lat = 0.0;
    double lon = 0.0;
    uint32_t fix_age_ms = 0;
};

class ModemA7672S {
public:
    ModemA7672S(HardwareSerial& serial) : uart_(serial) {}

    bool begin() {
        pinMode(PIN_MODEM_PWRKEY, OUTPUT);
        digitalWrite(PIN_MODEM_PWRKEY, LOW);

        uart_.begin(MODEM_BAUD);
        delay(200);

        if (!sendAT("AT", "OK", 1000)) {
            // Pulse PWRKEY for 1.5s to wake A7672S
            digitalWrite(PIN_MODEM_PWRKEY, HIGH);
            delay(1500);
            digitalWrite(PIN_MODEM_PWRKEY, LOW);
            delay(3000);
        }

        ready_ = sendAT("AT", "OK", 1500);
        if (ready_) {
            sendAT("ATE0", "OK", 1000);           // Echo off
            sendAT("AT+CGNSSPWR=1", "OK", 2000);  // Power on GNSS engine
        }
        return ready_;
    }

    bool pollGNSS(GnssFix& fix) {
        if (!ready_) return false;
        String resp;
        if (!sendATCapture("AT+CGNSSINFO", resp, 1500)) return false;
        // Format: +CGNSSINFO: <mode>,<GPS-SVs>,...,<lat>,<N/S>,<lon>,<E/W>,...
        int idx = resp.indexOf("+CGNSSINFO:");
        if (idx < 0) return false;
        String line = resp.substring(idx + 11);
        line.trim();
        if (line.startsWith(",,,,,")) return false;

        // Parse comma-separated fields for lat/lon (ddmm.mmmm -> decimal degrees)
        String fields[10];
        int f = 0;
        int start = 0;
        for (int i = 0; i < (int)line.length() && f < 10; i++) {
            if (line[i] == ',') {
                fields[f++] = line.substring(start, i);
                start = i + 1;
            }
        }
        if (f >= 9 && fields[5].length() > 4 && fields[7].length() > 4) {
            fix.lat = nmeaToDecimal(fields[5].toDouble(), fields[6]);
            fix.lon = nmeaToDecimal(fields[7].toDouble(), fields[8]);
            fix.valid = (fix.lat != 0.0 && fix.lon != 0.0);
            fix.fix_age_ms = millis();
            return fix.valid;
        }
        return false;
    }

    bool postJsonHTTP(const char* full_url, const String& json_payload) {
        if (!ready_) return false;
        sendAT("AT+HTTPTERM", "OK", 500);
        if (!sendAT("AT+HTTPINIT", "OK", 1500)) return false;

        String urlCmd = String("AT+HTTPPARA=\"URL\",\"") + full_url + "\"";
        if (!sendAT(urlCmd.c_str(), "OK", 1500)) {
            sendAT("AT+HTTPTERM", "OK", 500);
            return false;
        }
        sendAT("AT+HTTPPARA=\"CONTENT\",\"application/json\"", "OK", 1000);

        String dataCmd = String("AT+HTTPDATA=") + json_payload.length() + ",5000";
        if (!sendAT(dataCmd.c_str(), "DOWNLOAD", 2000)) {
            sendAT("AT+HTTPTERM", "OK", 500);
            return false;
        }
        uart_.print(json_payload);
        waitFor("OK", 3000);

        bool ok = sendAT("AT+HTTPACTION=1", "+HTTPACTION: 1,200", 8000) ||
                  sendAT("", "+HTTPACTION: 1,201", 2000);
        sendAT("AT+HTTPTERM", "OK", 500);
        return ok;
    }

    bool sendSmsFallback(const char* phone_number, const String& message) {
        if (!ready_) return false;
        if (!sendAT("AT+CMGF=1", "OK", 1000)) return false;
        String cmd = String("AT+CMGS=\"") + phone_number + "\"";
        uart_.println(cmd);
        if (!waitFor(">", 2000)) return false;
        uart_.print(message);
        uart_.write(26); // Ctrl+Z
        return waitFor("+CMGS:", 10000);
    }

    bool isReady() const { return ready_; }

private:
    HardwareSerial& uart_;
    bool ready_ = false;

    bool sendAT(const char* cmd, const char* expected, uint32_t timeout_ms) {
        if (strlen(cmd) > 0) {
            while (uart_.available()) uart_.read();
            uart_.println(cmd);
        }
        return waitFor(expected, timeout_ms);
    }

    bool waitFor(const char* expected, uint32_t timeout_ms) {
        String buf;
        uint32_t t0 = millis();
        while (millis() - t0 < timeout_ms) {
            while (uart_.available()) {
                buf += (char)uart_.read();
            }
            if (buf.indexOf(expected) >= 0) return true;
            delay(10);
        }
        return false;
    }

    bool sendATCapture(const char* cmd, String& out, uint32_t timeout_ms) {
        while (uart_.available()) uart_.read();
        uart_.println(cmd);
        out = "";
        uint32_t t0 = millis();
        while (millis() - t0 < timeout_ms) {
            while (uart_.available()) out += (char)uart_.read();
            if (out.indexOf("OK") >= 0 || out.indexOf("ERROR") >= 0) break;
            delay(10);
        }
        return out.indexOf("OK") >= 0;
    }

    static double nmeaToDecimal(double nmea_val, const String& hemi) {
        int deg = (int)(nmea_val / 100.0);
        double mins = nmea_val - (deg * 100.0);
        double dec = deg + (mins / 60.0);
        if (hemi == "S" || hemi == "W") dec = -dec;
        return dec;
    }
};

#endif // PULSELINK_MODEM_A7672S_H
