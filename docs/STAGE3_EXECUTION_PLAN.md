# Stage 3 Execution Plan (Dec 6 – Dec 13, 2026)

**Team ID:** `VK26-IITI-HT-0378` | **Project:** PulseLink 360  
**Target:** Functional Working Prototype + Empirical Lab Test Data + **≤ 2m 30s** Video + Stage 3 Deck  
**Hard Deadline:** **13 December 2026, 11:59 PM**

---

## Critical Constraints from Stage 3 Email & Template
1. **No simulations in Slides 3–5:** Judges check for real bench/lab measurements, raw fabrication photos, and unedited test-bench footage.
2. **Video duration limit:** Email/Form requires **max 2 minutes 30 seconds** (`2:30`). Template Slide 5 says "3-Minute", so keep your main demo video **2:15–2:25** to satisfy both safely.
3. **Mandatory Maker Journey Slide:** Requires post-Stage 2 physical evidence inside your college lab (**Team in Lab + ID/Date Card**, raw frame/enclosure photo, circuit soldering/wiring photo, and a **30–60s unedited lab bench video link**).
4. **7-Day Reality Check:** Your Round 2 deck had a 4-month roadmap (Nov 2026 – Feb 2027). Compress to a **Minimum Viable Working Hardware Prototype** on dev boards / carrier protoboard + 3D-printed PETG shell so every core loop works end-to-end by **Dec 11**.

---

## Day-by-Day Schedule

### Day 1 — Sun, Dec 6 (Today): Scope Lock & Hardware Inventory
- [ ] Inventory all components on hand: nRF52840 board (XIAO nRF52840 / Feather / DK), `MAX30102`, `MAX30205` (or fallback skin-temp sensor if imported IC hasn't arrived — document substitution on Slide 7!), `LIS3DH`, `SIMCom A7672S-LASE` module + active IoT SIM + LTE/GNSS antennas, `600 mAh LiPo`, `MCP73831`, `TPS62743` (or 3.3 V LDO/buck module), push-button, vibration motor, piezo buzzer.
- [ ] Verify I²C addresses on breadboard (`0x57` MAX30102, `0x48` MAX30205, `0x18` LIS3DH).
- [ ] Run `python backend/server.py` and verify the Caregiver/ER Dashboard on laptop (`http://127.0.0.1:8080`).
- [ ] **Photo Checkpoint 1:** Capture team unpacking/testing components on college lab bench with ID cards.

### Day 2 — Mon, Dec 7: Firmware Bring-Up & Power Rail Verification
- [ ] Flash `firmware/pulselink_wearable` onto nRF52840 using PlatformIO / Arduino IDE.
- [ ] Verify 1 Hz HR, 10 s SpO₂, 30 s Temp, and 50 Hz LIS3DH stream over USB Serial -> `tools/serial_bridge.py` -> Live Dashboard.
- [ ] Test **1000 µF bulk capacitor + TVS diode** on `VBAT` rail during A7672S LTE burst (check for MCU brownout with multimeter/oscilloscope).
- [ ] **Photo Checkpoint 2:** Capture oscilloscope/multimeter power-rail test and wiring harness.

### Day 3 — Tue, Dec 8: Cellular LTE + GNSS + Enclosure Print
- [ ] Insert activated IoT SIM into `A7672S-LASE`; test UART AT commands (`AT+CSQ`, `AT+CGNSSPWR=1`, `AT+HTTPACTION=1`) and SMS fallback (`AT+CMGS`).
- [ ] Start **3D printing PETG wrist enclosure** (bottom sensor window cutout, top SOS button & buzzer port, strap lugs).
- [ ] Test **30-second cancel window** (haptic + buzzer prompt) and **60-second Caregiver → ER auto-escalation** on the live dashboard.

### Day 4 — Wed, Dec 9: Mechanical Assembly & Fail-Safe Integration
- [ ] Solder/consolidate breadboard wiring onto perfboard/carrier PCB; mount `600 mAh LiPo` + `MCP73831` charger + NTC thermal cut-off.
- [ ] Assemble electronics inside PETG wrist case with silicone strap and optical polycarbonate window.
- [ ] Verify hardware watchdog reset and offline store-and-forward queue when LTE/Wi-Fi is disconnected.
- [ ] **Photo Checkpoint 3 (Mandatory Maker Journey):** High-res photos of (1) 3D-printed frame/enclosure, (2) soldered PCB/wiring harness, (3) **Team + Faculty Mentor Sudha S K in lab holding ID/Date Card**.

### Day 5 — Thu, Dec 10: Empirical Lab & Bench Testing (Data for Slides 3 & 4)
- [ ] Execute every test in `docs/BENCH_TEST_PROTOCOL.md` with reference devices (commercial finger pulse oximeter, clinical thermometer, stopwatch, USB power meter/multimeter).
- [ ] Record measured values, variance %, and pass/exceeded status into `bench_results.csv` (exported from `serial_bridge.py` + manual stopwatch/meter sheet).
- [ ] Log **2+ real engineering obstacles** encountered and exact fixes applied (for **Slide 7** and **Maker Journey Engineering Fixes**).

### Day 6 — Fri, Dec 11: Video Recording & Editing
- [ ] Record the **30–60s unedited live test-bench clip** (single continuous take on lab bench showing power-up, sensor reading, alert & fail-safe).
- [ ] Record scenes for the **≤ 2m 30s Working Prototype Demo Video** following `docs/VIDEO_SCRIPT_2M30S.md` (with voiceover/captions and dashboard screen recording).
- [ ] Upload both videos to Google Drive / YouTube (Unlisted, link sharing ON) and verify playback in an incognito browser.

### Day 7 — Sat, Dec 12 (Buffer Day before Dec 13, 11:59 PM)
- [ ] Insert real lab photos, measured Slide 4 metrics, video links, timestamps, and Maker Journey sign-off into `presentation/PulseLink360_Stage3_VK26-IITI-HT-0378.pptx`.
- [ ] Export final presentation to PDF; verify all links are clickable and video duration is **≤ 2:30**.
- [ ] **Submit on the Stage 3 Submission Form by Dec 12 night** (leaving Dec 13 strictly for emergencies).
