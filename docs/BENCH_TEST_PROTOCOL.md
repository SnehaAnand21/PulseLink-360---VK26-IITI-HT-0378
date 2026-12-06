# Bench Test Protocol & Maker Journey Evidence Guide

Use this protocol on **Day 5 (Dec 10)** to collect **real empirical measurements** for **Slide 3 (Test Bench Setup & Methodology)** and **Slide 4 (Quantified Test Results)**. Never enter simulated or guessed values in the deck.

---

## 1. Required Reference Equipment
- Commercial fingertip pulse oximeter (reference for HR & SpO₂)
- Digital clinical thermometer (reference for skin/body temperature)
- Stopwatch / phone timer (for alert latency, 30s cancel window, 60s escalation, GNSS TTFF)
- Digital multimeter / USB power meter / oscilloscope (for voltage sag during LTE burst & average current draw)
- Measuring tape / ruler & digital kitchen/lab scale (for enclosure dimensions & total weight)

---

## 2. Test Cases & Target Metrics (Mapped to Round 2 Slide 5)

| # | Parameter | Round 2 Target | Test Procedure (Physical Bench) | How to Record Result |
|---|---|---|---|---|
| 1 | **Heart Rate Accuracy** | `±3 bpm` at rest (1 Hz update) | Volunteer wears PulseLink 360 on wrist + reference oximeter on opposite finger at rest. Log 60 readings over 60 s via `serial_bridge.py`. | Compute Mean Absolute Error (MAE) in bpm vs reference. |
| 2 | **SpO₂ Accuracy** | `±3%` vs reference oximeter | Keep wrist still for 60 s (motion-gated). Compare 6 readings (every 10 s) against reference fingertip oximeter. | Compute max & mean % difference vs reference. |
| 3 | **Body Temperature** | `±0.2 °C` (every 30 s) | Place `MAX30205` skin-contact window on wrist/forearm alongside clinical thermometer for 3 minutes. | Record steady-state delta (°C). |
| 4 | **Fall + Stillness Detection** | `50 Hz` sampling; impact + post-fall stillness | Perform 10 controlled drop/fall tests onto a padded mat (5 real falls with 5s stillness; 5 normal arm-swing / sit-down non-falls). | Record true positive rate, false positive rate, and trigger time (s). |
| 5 | **End-to-End Alert Latency** | `≤ 30 s` alert out | Trigger SOS button (and fall event); start stopwatch when cancel window expires until alert appears on Dashboard. | Record average latency (s) over 5 trials. |
| 6 | **GNSS Time-To-First-Fix** | `≤ 45 s` outdoors | Cold-start `A7672S-LASE` outdoors with clear sky; time until valid NMEA/AT GPS coordinates arrive at dashboard. | Record TTFF (s) and map pin accuracy (m). |
| 7 | **Power / Battery Life** | `≥ 48 h` typical (`600 mAh`) | Measure average current (mA) in idle BLE+sensing mode (`I_idle`) and during LTE alert burst (`I_tx`, `V_min` rail sag). | Projected runtime = `600 mAh / I_avg_mA` (plus continuous test duration run). |
| 8 | **Form Factor & Weight** | `≤ 35 g`; `≤ 44 × 38 × 12 mm` | Weigh assembled unit (PCB + battery + PETG case + strap) on digital scale; measure L × W × H with calipers/ruler. | Record exact mass (g) and dimensions (mm). |
| 9 | **Safety Fail-Safes (Slide 6)** | 30s cancel, 60s ack escalation, WDT, offline queue | (a) Press SOS then cancel within 30s → confirm no caregiver alert.<br>(b) Let 30s expire, ignore Caregiver alert for 60s → confirm auto-escalation to `ER_DISPATCHED`.<br>(c) Disconnect network during alert → confirm stored & delivered on reconnect. | Record Pass/Fail + timestamps in Dashboard audit log. |

---

## 3. Mandatory Maker Journey Evidence Checklist (Template Page 8)
Before finalizing your deck, verify you have captured **all 5 real lab items** inside Easwari Engineering College lab:
1. **Photo 1 — Raw Material Fabrication & Frame:** 3D printing of PETG wrist case / enclosure fitting on lab bench.
2. **Photo 2 — Custom Circuit Assembly & Wiring:** Soldering / wiring of `nRF52840`, sensors (`MAX30102`, `MAX30205`, `LIS3DH`), `A7672S-LASE`, and battery harness.
3. **Video 1 — Unedited Live Test Bench Clip (30–60 s):** Continuous unedited phone video showing hardware power-up, sensor stream, load/fall test, and fail-safe trigger (upload to Drive/YouTube).
4. **Build Log & Fixes:** Exact dates (`DD/MM/YYYY`) for M1 (Frame), M2 (Solder & Firmware), M3 (Bench Test) + 2 real fixes made.
5. **Photo 3 — Authenticity Sign-Off:** Team members (Gopika S, Sneha A) at college lab bench holding **College ID cards + visible date card**.
