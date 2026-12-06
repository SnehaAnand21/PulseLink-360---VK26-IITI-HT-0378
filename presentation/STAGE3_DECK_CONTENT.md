# Stage 3 Presentation Copy & Fill-In Guide (`VK26-IITI-HT-0378`)

Generated PowerPoint: `presentation/PulseLink360_Stage3_VK26-IITI-HT-0378.pptx`  
**Rule:** Everything marked `[INSERT REAL ...]` must come from your actual physical lab testing and photos — never leave placeholders unreplaced or fabricate numbers.

---

## Cover Slide
- **Badge:** `VISHWAKARMA AWARDS 2026 | STAGE 3 SUBMISSION`
- **Title:** `PulseLink 360: Functional Prototype & Test Results`
- **Subtitle:** `Wearable Emergency Response & Remote Patient Monitoring Platform • Health Tech (IIT Indore Track)`
- **Team ID & Track:** `VK26-IITI-HT-0378 • Health Tech`
- **Team & Institute:** `Gopika S, Sneha A • Easwari Engineering College • Mentor: Sudha S K`

## Slide 1: Problem & Value Proposition
- **Verified Pain Point:**
  - **Problem Statement:** Elderly and post-discharge patients living alone cannot always call for help when vitals turn abnormal or a fall occurs. Caregivers hear late, and emergency responders arrive without location or medical context.
  - **Target User Segment:** Elderly (60+) and post-discharge cardiac/respiratory patients in urban & semi-urban India, plus caregivers and ER teams.
  - **"Before" State Baseline:** 15–60 min assumed unnoticed window (planning assumption), manual paper vitals tracking, verbal address/history delays during 112 calls.
- **Validated "After" Transformation:**
  - **Proposed Prototype Value:** Low-cost wrist wearable automatically detects abnormal vitals or falls and escalates Patient (30s cancel) → Caregiver (60s ack) → ER Team with GNSS + medical card.
  - **User Efficiency Impact:** Target ≤ 30 s alert dispatch vs. 15–60 min unnoticed window; `[INSERT MEASURED LATENCY FROM LAB TEST]`.
  - **Safety Improvement:** Eliminates reliance on patient manually pressing SOS; 30s haptic/buzzer cancel prevents alarm fatigue.
  - **Economic Gain:** Prototype BOM ~₹9,310; target < ₹4,500 at 1,000-unit scale vs. costly clinic-bound RPM kits.

## Slide 2: Working Hardware Architecture
- **Mechanical System:** 3D-printed PETG wrist enclosure (`≤ 44 × 38 × 12 mm`, `[INSERT MEASURED WEIGHT g]`), skin-side polycarbonate optical window, medical-grade silicone strap, sealed side SOS button.
- **Electronics & Power:** Nordic `nRF52840` BLE MCU (`P0.26/P0.27` I²C); `MAX30102` PPG (`0x57`), `MAX30205` Temp (`0x48`), `LIS3DH` 3-axis accel (`0x18`); `SIMCom A7672S-LASE` LTE Cat-1 + GNSS (`UART P0.06/P0.08`, `PWRKEY P0.15`); `600 mAh LiPo` + `MCP73831` + `TPS62743` 3.3V buck + `1000 µF` VBAT bulk cap + TVS.
- **Firmware & Control Logic:** 50 Hz accelerometer fall + 5s stillness logic; 1 Hz HR / 10s motion-gated SpO₂ / 30s Temp; Signal-Quality Index (`SQI`) gating; 30s haptic/buzzer cancel window; 16-packet offline store-and-forward queue; LTE HTTP POST + SMS fallback + Cloud Escalation Dashboard.

## Slide 3: Test Bench Setup & Methodology
- **Test Rig & Environment:**
  - **Testing Location:** Easwari Engineering College Lab Bench (`[CONFIRM LAB ROOM & DATE]`).
  - **Test Conditions:** `[INSERT AMBIENT TEMP °C, NUMBER OF VOLUNTEER TRIALS, FALL MAT TESTS, CONTINUOUS RUNTIME HOURS]`.
- **Measured Parameters:**
  - **Input Variables:** Wrist motion state (rest vs. movement), simulated fall impacts onto padded mat, network disconnect/reconnect cycles, VBAT load bursts.
  - **Output Metrics:** HR & SpO₂ error vs. reference oximeter, Temp error vs. clinical thermometer, alert latency (s), GNSS TTFF (s), VBAT rail sag (V), weight/size.
  - **Measurement Tools:** Commercial finger pulse oximeter, digital thermometer, stopwatch, multimeter/oscilloscope, digital scale, `serial_bridge.py` CSV logger.
- **Right Panel:** `[INSERT HIGH-RES PHOTO OF YOUR ACTUAL LAB TEST BENCH SETUP]`

## Slide 4: Quantified Test Results
*(Populate directly from `bench_results.csv` and `docs/BENCH_TEST_PROTOCOL.md` — leave no `[MEASURED]` tags in final PDF!)*

| Performance Parameter | Target Metric (Goal) | Measured Test Result | Variance (%) | Validation Status |
|---|---|---|---|---|
| Heart Rate Accuracy (at rest) | ±3 bpm (1 Hz) | `[INSERT ±X.X bpm]` | `[±X%]` | `[PASSED / EXCEEDED]` |
| SpO₂ Accuracy (motion-gated) | ±3% vs. ref oximeter | `[INSERT ±X.X%]` | `[±X%]` | `[PASSED / EXCEEDED]` |
| Body Temperature Accuracy | ±0.2 °C | `[INSERT ±0.XX °C]` | `[±X%]` | `[PASSED / EXCEEDED]` |
| Alert Dispatch Latency | ≤ 30 s | `[INSERT XX.X s]` | `[±X%]` | `[PASSED / EXCEEDED]` |
| GNSS Time-To-First-Fix (Outdoors) | ≤ 45 s | `[INSERT XX s]` | `[±X%]` | `[PASSED / EXCEEDED]` |
| Assembled Weight | ≤ 35 g | `[INSERT XX g]` | `[±X%]` | `[PASSED / EXCEEDED]` |

- **Data Key Takeaway:** `[Summarize what your measured lab data proves about real-world feasibility, accuracy, and reliability.]`

## Slide 5: Working Prototype Demonstration
- **Main Demo Video (≤ 2m 30s):** `[INSERT DRIVE / YOUTUBE LINK — MAX 2:30]`
- **Video Highlights & Timestamps:**
  - `0:00 – 0:45`: Hardware overview, power-up, & live vitals vs. reference oximeter
  - `0:45 – 1:45`: Motion-gated SpO₂, simulated fall/SOS & 30s false-alarm cancel test
  - `1:45 – 2:25`: Uncancelled alert → LTE/GPS payload → Caregiver 60s → ER auto-escalation & Ack
- **Field Verification Proof:** `[State exact lab bench / volunteer test setup & date]`

## Slide 6: Integrated Safety & Fail-Safes
- **Physical Guarding:** Fully enclosed 3D-printed PETG wrist housing (`2.0 mm` wall target), foam-isolated LiPo bay vented away from modem heat, medical-grade silicone skin contact.
- **Electrical Protection:** `1000 µF` bulk capacitor + TVS diode on VBAT to prevent 2A LTE burst brownouts; `MCP73831` charge termination + battery NTC thermal cut-off (`45 °C`).
- **Firmware Fail-Safes:** Hardware Watchdog Timer; PPG Signal-Quality Index (`SQI < 65`) suppresses false SpO₂ alerts; 30s haptic/buzzer cancel window; 16-entry offline store-and-forward queue + SMS fallback; last-gasp `5%` battery GPS alert.

## Mandatory Submission Slide: Your Maker Journey
- **1. Physical Fabrication Photos:** `[INSERT PHOTO 1: 3D-Printed PETG Case]` & `[INSERT PHOTO 2: Soldered PCB / Sensor Wiring]`
- **2. Live Test Bench Video Container (30–60s Unedited):** `[INSERT YOUTUBE / DRIVE LINK]`
  - Test Environment: `Easwari Engineering College Lab`
  - Key Functions Demonstrated: Power-up & I²C init, live vitals streaming, fall/SOS & dashboard acknowledgement.
- **3. Build Log & Timeline:**
  - `Team ID: VK26-IITI-HT-0378` | `Institute: Easwari Engineering College`
  - `M1: Enclosure Print & Mechanical Fit: [DD/12/2026]`
  - `M2: Sensor Wiring, Modem & Firmware Bring-up: [DD/12/2026]`
  - `M3: Bench Validation & Dashboard Escalation Test: [DD/12/2026]`
  - **Engineering Fixes Made:** `[1. Actual fix made in lab]`, `[2. Actual fix made in lab]`
- **Authenticity Sign-Off:** `[INSERT PHOTO OF GOPIKA S & SNEHA A IN LAB WITH COLLEGE ID + DATE CARD]`

## Slide 7: Technical Obstacles & Iterations
- **Major Challenge 1:** `[Confirm from lab: e.g., PPG Motion Artifact / Fit Sensitivity during Wrist Movement]` → **Solution Applied:** `[Accelerometer motion-gating + SQI < 65 alert suppression + strap prompt]`
- **Major Challenge 2:** `[Confirm from lab: e.g., LTE A7672S Peak Current Voltage Sag / Indoor GNSS Lock]` → **Solution Applied:** `[1000 µF bulk cap + TVS on VBAT + last-known GNSS caching + SMS fallback]`

## Slide 8: Roadmap to Grand Finale
- **Weeks 1 – 2 (Refinement & Custom PCB):** Consolidate breadboard/perfboard wiring onto custom 2–4 layer KiCad carrier PCB with SMD components & clean DRC.
- **Weeks 3 – 4 (Enclosure & Industrial Design):** Finalize ASA splash-resistant (`IP67` target) enclosure with silicone gasket and optical polycarbonate lens.
- **Weeks 5 – 6 (Endurance Testing & Pitch Dry-Run):** 48-hour battery endurance run, 1.2 m 6-face drop test, volunteer false-alarm tuning, & live Grand Finale demo rehearsal.
- **Finale Target Deliverables:** Pocket-sized sealed wrist wearable + standalone LTE/GNSS + live Hospital ER Dashboard demonstrated live on stage.

## Slide 9: Scalability & Post-Competition
- **Sustainability & Eco-design:** Recyclable PETG/ASA casing & modular sensor/battery sub-assemblies; duty-cycled sensing + sleep-mode cellular modem for `≥ 48 h` runtime.
- **Post-Competition Commercialization:** Prototype BOM `₹9,310` → Target `< ₹4,500` at 1,000-unit scale via domestic sourcing; non-diagnostic screening/emergency support positioning under CDSCO Medical Device Rules & DPDP Act 2023 consent compliance; provisional patent / startup incubation evaluation post-Finale.
