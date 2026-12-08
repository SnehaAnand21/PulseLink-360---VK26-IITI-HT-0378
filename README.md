# PulseLink 360 — Stage 3 Prototype Package (`VK26-IITI-HT-0378`)

**Theme:** Health Tech (*Emergency Response & Remote Monitoring*) — Vishwakarma Awards 2026–27 (Mentor Institute: IIT Indore)  
**Team:** Gopika S, Sneha A — Easwari Engineering College | **Mentor:** Sudha S K  
**Stage 3**

---

## Live Public Prototype & Stage 3 Deck

- **Caregiver & Hospital ER Dashboard:** https://snehaanand21.github.io/PulseLink-360---VK26-IITI-HT-0378/
- **Wearable Edge Twin & Fail-Safe Tester:** https://snehaanand21.github.io/PulseLink-360---VK26-IITI-HT-0378/simulator.html
- **Interactive 3D CAD Explorer:** https://snehaanand21.github.io/PulseLink-360---VK26-IITI-HT-0378/3d_prototype.html
- **Stage 3 3D Explainer Video (`63.5s`, with voiceover):** https://github.com/SnehaAnand21/PulseLink-360---VK26-IITI-HT-0378/blob/main/presentation/PulseLink360_Stage3_Explainer_VK26-IITI-HT-0378.mp4
- **Stage 3 Presentation (PPTX):** https://github.com/SnehaAnand21/PulseLink-360---VK26-IITI-HT-0378/blob/main/presentation/PulseLink360_Stage3_VK26-IITI-HT-0378.pptx
- **Stage 3 Presentation (PDF):** https://github.com/SnehaAnand21/PulseLink-360---VK26-IITI-HT-0378/blob/main/presentation/PulseLink360_Stage3_VK26-IITI-HT-0378.pdf
- **Stage 2 Presentation (PPTX):** https://github.com/SnehaAnand21/PulseLink-360---VK26-IITI-HT-0378/blob/main/presentation/PulseLink360_Stage2_VK26-IITI-HT-0378.pptx
- **Stage 2 Presentation (PDF):** https://github.com/SnehaAnand21/PulseLink-360---VK26-IITI-HT-0378/blob/main/presentation/PulseLink360_Stage2_VK26-IITI-HT-0378.pdf

---

## Repository Contents

| Path | Purpose |
|---|---|
| `docs/STAGE3_EXECUTION_PLAN.md` | Day-by-day 7-day plan (Dec 6 – Dec 13, 2026) to complete hardware, testing, videos, and deck |
| `docs/BENCH_TEST_PROTOCOL.md` | Step-by-step lab/bench test procedures & Maker Journey evidence checklist (Slides 3, 4, & Mandatory Slide) |
| `docs/VIDEO_SCRIPT_2M30S.md` | Shot-by-shot script for the **≤ 2m 30s** working demo video + **30–60s** unedited bench clip |
| `firmware/` | nRF52840 wearable firmware (`MAX30102`, `MAX30205`, `LIS3DH`, `A7672S-LASE` LTE+GNSS, SOS, haptic/buzzer, 30s cancel window, offline queue) |
| `backend/` | Zero-dependency Python HTTP + SQLite backend & Escalation Engine (`NORMAL → CANCEL_WINDOW → CAREGIVER_ALERTED → ER_DISPATCHED → ACKNOWLEDGED`) |
| `dashboard/index.html` | Live Caregiver & Hospital ER Dashboard with vitals, GPS location, medical handoff card, ack/resolve controls, and CSV bench-log export |
| `tools/serial_bridge.py` | Connects a USB-plugged nRF52840 prototype directly to the backend & records bench-test CSV logs |
| `tools/build_stage3_deck.py` | Generates the editable Stage 3 PowerPoint deck in `presentation/` |
| `presentation/STAGE3_DECK_CONTENT.md` | Complete slide-by-slide copy matching the 12-page Stage 3 Submission Template |

---

## Quick Start (Zero External Dependencies for Backend & Dashboard)

1. **Launch the Full-Stack Prototype (Dashboard + 3D CAD Viewer + Wearable Edge Twin):**
   ```powershell
   python run_prototype.py
   ```
   - Caregiver & ER Dashboard: `http://127.0.0.1:8080/`
   - 3D CAD Exploded Viewer: `http://127.0.0.1:8080/3d`
   - Software Wearable Edge Twin: `http://127.0.0.1:8080/simulator`

2. **Run Automated Backend & Escalation Tests:**
   ```powershell
   python -m unittest discover -s backend -p "test_*.py" -v
   ```

3. **Connect Physical Hardware via USB Serial (Optional during bench bring-up before LTE SIM is active):**
   ```powershell
   python tools/serial_bridge.py --port COM3 --baud 115200 --csv bench_results.csv
   ```

4. **Generate / Rebuild the Stage 3 PowerPoint Deck:**
   ```powershell
   python tools/build_stage3_deck.py
   ```
