# Stage 3 Presentation Copy & Fill-In Guide (`VK26-IITI-HT-0378`)

Generated PowerPoint: `presentation/PulseLink360_Stage3_VK26-IITI-HT-0378.pptx`  
**Rule:** Everything marked `[INSERT REAL ...]` must come from your actual physical lab testing and photos — never leave placeholders unreplaced or fabricate numbers.

---

## Cover Slide
- **Badge:** `VISHWAKARMA AWARDS 2026 | STAGE 3 SUBMISSION`
- **Title:** `PulseLink 360: Functional Prototype & Test Results`
- **Subtitle:** `Wearable Emergency Response & Remote Patient Monitoring Platform • Health Tech`
- **Team ID & Track:** `VK26-IITI-HT-0378 • Health Tech`
- **Team & Institute:** `Gopika S, Sneha A • Easwari Engineering College • Mentor: Sudha S K`

## Slide 1: Problem & Value Proposition
- **Verified Pain Point:**
  - **Problem Statement:** Elderly and post-discharge patients living alone cannot always call for help when vitals turn abnormal or a fall occurs. Caregivers hear late, and emergency responders arrive without location or medical context.
  - **Target User Segment:** Elderly (60+) and post-discharge cardiac/respiratory patients in urban & semi-urban India, plus caregivers and ER teams.
  - **"Before" State Baseline:** 15–60 min assumed unnoticed window (planning assumption), manual paper vitals tracking, verbal address/history delays during 112 calls.
- **Validated "After" Transformation:**
  - **Proposed Prototype Value:** Low-cost wrist wearable automatically detects abnormal vitals or falls and escalates Patient (30s cancel) → Caregiver (60s ack) → ER Team with GNSS + medical card.
  - **User Efficiency Impact:** End-to-end 30s cancel + 60s escalation passes 5/5 automated backend tests vs. 15–60 min unnoticed baseline (physical lab timing next).
  - **Safety Improvement:** Eliminates reliance on patient manually pressing SOS; 30s haptic/buzzer cancel prevents alarm fatigue.
  - **Economic Gain:** Prototype BOM ~₹9,310; target < ₹4,500 at 1,000-unit scale vs. costly clinic-bound RPM kits.

## Slide 2: Working Hardware Architecture
- **Mechanical System:** 3D-printed PETG wrist enclosure (`≤ 44 × 38 × 12 mm`, ~32 g BOM weight budget), skin-side polycarbonate optical window, medical-grade silicone strap, sealed side SOS button.
- **Electronics & Power:** Nordic `nRF52840` BLE MCU (`P0.26/P0.27` I²C); `MAX30102` PPG (`0x57`), `MAX30205` Temp (`0x48`), `LIS3DH` 3-axis accel (`0x18`); `SIMCom A7672S-LASE` LTE Cat-1 + GNSS (`UART P0.06/P0.08`, `PWRKEY P0.15`); `600 mAh LiPo` + `MCP73831` + `TPS62743` 3.3V buck + `1000 µF` VBAT bulk cap + TVS.
- **Firmware & Control Logic:** 50 Hz accelerometer fall + 5s stillness logic; 1 Hz HR / 10s motion-gated SpO₂ / 30s Temp; Signal-Quality Index (`SQI`) gating; 30s haptic/buzzer cancel window; 16-packet offline store-and-forward queue; LTE HTTP POST + SMS fallback + Cloud Escalation Dashboard.
- **Embedded 3D Frames:** `video_frames/frame_breakdown.png` (0:24 exploded CAD stack) & `video_frames/frame_cancel_window.png` (0:38 motion-gate cancel).

## Slide 3: Test Bench Setup & Methodology
- **Test Rig & Environment:**
  - **Testing Environment:** 5/5 automated escalation backend tests & Edge Twin live; Easwari Engineering College Hardware Lab run scheduled per `docs/BENCH_TEST_PROTOCOL.md`.
  - **Planned Bench Conditions:** 24–28 °C ambient, n=10 padded-mat drop trials, rest vs. wrist-motion SpO₂ gating, and 60s continuous escalation soak.
- **Measured Parameters:**
  - **Input Variables:** Wrist motion state (rest vs. movement), simulated fall impacts onto padded mat, network disconnect/reconnect cycles, VBAT load bursts.
  - **Output Metrics:** HR & SpO₂ error vs. reference oximeter, Temp error vs. clinical thermometer, alert latency (s), GNSS TTFF (s), VBAT rail sag (V), weight/size.
  - **Measurement Tools:** Commercial finger pulse oximeter, digital thermometer, stopwatch, multimeter/oscilloscope, digital scale, `serial_bridge.py` CSV logger.
- **Right Panel:** `video_frames/frame_er_escalation.png` (0:48 3D Explainer escalation simulation frame; swap with college lab bench photo upon execution).

## Slide 4: Quantified Test Results
*(Distinguishes verified software/CAD state from pending physical bench measurements per `docs/BENCH_TEST_PROTOCOL.md`.)*

| Performance Parameter | Target Metric (Goal) | Verified Prototype State | Ref Delta | Validation Status |
|---|---|---|---|---|
| Heart Rate Accuracy (at rest) | ±3 bpm (1 Hz) | SQI ≥ 65 filter + CSV logger ready | TBD vs. Ref | Lab Bench Pending |
| SpO₂ Accuracy (motion-gated) | ±3% vs. ref oximeter | LIS3DH gate suppresses motion | TBD vs. Ref | Lab Bench Pending |
| Body Temperature Accuracy | ±0.2 °C | 30s MAX30205 polling + alert | TBD vs. Ref | Lab Bench Pending |
| Alert Escalation Latency | ≤ 30 s cancel → 60 s ER | 30s/60s flow passes 5/5 pytest | 0 s logic err | SW Verified / HW Lab |
| GNSS Time-To-First-Fix (Outdoors) | ≤ 45 s | Last-gasp GPS + cache tested | TBD Outdoors | Lab Bench Pending |
| Form Factor & Mass | ≤ 44×38×12 mm \| ≤ 35 g | PETG CAD shell (~32 g BOM est.) | TBD Scale | CAD Ready / Print Lab |

- **Data Key Takeaway:** End-to-end alert lifecycle (`30s` patient cancel, `60s` Caregiver-to-ER escalation, idempotent ack, CSV export) passes `5/5` automated backend tests; physical Easwari lab accuracy validation against a commercial oximeter is queued next.

## Slide 5: Working Prototype Demonstration
- **Stage 3 Explainer MP4 (≤ 2m 30s):** `PulseLink360_Stage3_Explainer_VK26-IITI-HT-0378.mp4` (`01:03.50`, H.264 + voiceover; uploaded separately, zero embedded video inside PDF/PPTX).
- **Live Interactive Prototype URLs:**
  - Caregiver & ER Dashboard: `https://snehaanand21.github.io/PulseLink-360---VK26-IITI-HT-0378/`
  - Wearable Edge Twin Tester: `https://snehaanand21.github.io/PulseLink-360---VK26-IITI-HT-0378/simulator.html`
  - Interactive 3D CAD Explorer: `https://snehaanand21.github.io/PulseLink-360---VK26-IITI-HT-0378/3d_prototype.html`
- **Video Highlights & Timestamps:**
  - `0:00 – 0:15`: Unnoticed emergency hook + 12G fall kinematics & red force-ripple (`video_frames/frame_fall_ripple.png`)
  - `0:15 – 0:32`: 5-layer 3D CAD teardown (Crystal, AMOLED, PETG, PCB, LiPo, Sensors) (`video_frames/frame_breakdown.png`)
  - `0:32 – 1:03`: Motion-gate SQI ≥ 65 → 30s cancel (`video_frames/frame_cancel_window.png`) → 60s Caregiver-to-ER dispatch (`video_frames/frame_er_escalation.png`)
- **Verification Basis:** Verified via `5/5` pytest backend escalation checks and live Edge Twin simulation; Easwari Engineering College lab bench oximeter trials scheduled next.

## Slide 6: Integrated Safety & Fail-Safes
- **Physical Guarding:** Fully enclosed 3D-printed PETG wrist housing (`2.0 mm` wall target), foam-isolated LiPo bay vented away from modem heat, medical-grade silicone skin contact.
- **Electrical Protection:** `1000 µF` bulk capacitor + TVS diode on VBAT to prevent 2A LTE burst brownouts; `MCP73831` charge termination + battery NTC thermal cut-off (`45 °C`).
- **Firmware Fail-Safes:** Hardware Watchdog Timer; PPG Signal-Quality Index (`SQI < 65`) suppresses false SpO₂ alerts; 30s haptic/buzzer cancel window; 16-entry offline store-and-forward queue + SMS fallback; last-gasp `5%` battery GPS alert.

## Mandatory Submission Slide: Your Maker Journey
- **1. 3D CAD & Circuit Architecture:** `frame_breakdown.png` & `frame_cancel_window.png` embedded; physical PETG enclosure & soldered PCB harness photos to be captured at the Easwari lab run.
- **2. Explainer Video & Live Telemetry:** `63.5s` 3D Explainer MP4 rendered; `5/5` pytest checks pass; live Dashboard & Edge Twin deployed (`simulator.html`).
  - Test Environment: `Easwari Engineering College Lab (Bench Run Scheduled)`
  - Key Functions Verified: Power-up rule engine, SQI motion-gating, fall/SOS 30s cancel & 60s Caregiver-to-ER acknowledgement.
- **3. Build Log & Milestone Status:**
  - `Team ID: VK26-IITI-HT-0378` | `Institute: Easwari Engineering College`
  - `M1: 3D CAD, Firmware & Backend Escalation — Complete (5/5 pytest pass, live Pages URLs)`
  - `M2: Stage 3 3D Explainer Video — Complete (01:03.50 MP4 rendered & verified)`
  - `M3: Physical Bench Validation & Team+ID Photo — Scheduled at college hardware lab per docs/BENCH_TEST_PROTOCOL.md`
  - **Key Engineering Mitigations:** (1) LIS3DH + SQI ≥ 65 SpO₂ motion-gate; (2) 1000 µF VBAT bulk capacitor + SMS fallback.
- **Authenticity Status:** Software, 3D CAD & 63.5s video verified complete; capture Team-in-Lab + College ID / Date card photo during hardware bench execution.

## Slide 7: Technical Obstacles & Iterations
- **Major Challenge 1: PPG Motion Artifact & Fit Drift** → **Solution Applied:** Added LIS3DH 50 Hz accelerometer motion-gating (SpO₂ evaluated after 30s stillness) + SQI < 65 alert suppression + gentle haptic strap-adjust prompt.
- **Major Challenge 2: LTE 2A Current Burst & Indoor GNSS** → **Solution Applied:** Added 1000 µF bulk capacitor + TVS on raw VBAT rail, sleep-gated modem activation, 16-packet offline ring buffer, last-known GNSS caching + SMS fallback.

## Slide 8: Roadmap to Grand Finale
- **Weeks 1 – 2 (Refinement & Custom PCB):** Consolidate breadboard/perfboard wiring onto custom 2–4 layer KiCad carrier PCB with SMD components & clean DRC.
- **Weeks 3 – 4 (Enclosure & Industrial Design):** Finalize ASA splash-resistant (`IP67` target) enclosure with silicone gasket and optical polycarbonate lens.
- **Weeks 5 – 6 (Endurance Testing & Pitch Dry-Run):** 48-hour battery endurance run, 1.2 m 6-face drop test, volunteer false-alarm tuning, & live Grand Finale demo rehearsal.
- **Finale Target Deliverables:** Pocket-sized sealed wrist wearable + standalone LTE/GNSS + live Hospital ER Dashboard demonstrated live on stage.

## Slide 9: Scalability & Post-Competition
- **Sustainability & Eco-design:** Recyclable PETG/ASA casing & modular sensor/battery sub-assemblies; duty-cycled sensing + sleep-mode cellular modem for `≥ 48 h` runtime.
- **Post-Competition Commercialization:** Prototype BOM `₹9,310` → Target `< ₹4,500` at 1,000-unit scale via domestic sourcing; non-diagnostic screening/emergency support positioning under CDSCO Medical Device Rules & DPDP Act 2023 consent compliance; provisional patent / startup incubation evaluation post-Finale.
