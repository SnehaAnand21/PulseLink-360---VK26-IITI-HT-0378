# Stage 3 Video Scripts (`VK26-IITI-HT-0378` — PulseLink 360)

You need **two** videos for Stage 3:
1. **Main Working Prototype Demo Video:** **Max 2 minutes 30 seconds (`≤ 2:30`)** — submitted on the Stage 3 Form and linked on **Slide 5**. *(Aim for **2:15–2:25** so you never exceed 2:30.)*
2. **Unedited Live Test Bench Proof:** **30–60 seconds** — single continuous unedited take linked on the **Mandatory Maker Journey Slide**.

---

## Video 1: Main Working Prototype Demo (`2:20` Target)

| Timestamp | Visual / Screen | Voiceover / On-Screen Caption |
|---|---|---|
| **0:00 – 0:20** | Title card (`PulseLink 360 • VK26-IITI-HT-0378`) → Cut to Gopika/Sneha wearing the assembled wrist unit at the lab bench. | *"Elderly and post-discharge patients living alone often cannot press an SOS button during a cardiac or fall emergency. PulseLink 360 closes the loop automatically."* |
| **0:20 – 0:45** | Close-up of open/exploded hardware on bench: `nRF52840`, `MAX30102`, `MAX30205`, `LIS3DH`, `SIMCom A7672S-LASE` LTE+GNSS, `600 mAh LiPo`, PETG enclosure. Show power-on LED & serial/BLE initialization. | *"Built around an ultra-low-power nRF52840 MCU, PulseLink 360 integrates PPG heart rate and SpO₂, skin temperature, a 50 Hz accelerometer, and standalone LTE Cat-1 with GNSS."* |
| **0:45 – 1:15** | Side-by-side: Wrist worn by volunteer + commercial finger oximeter + Live Dashboard showing real-time HR, SpO₂, Temp, and Signal Quality Index. | *"Here is live bench verification: wrist HR and SpO₂ readings track closely against a reference pulse oximeter, while motion-gating filters out movement artifacts."* |
| **1:15 – 1:45** | Volunteer simulates a fall onto padded mat (or triggers abnormal HR/SOS). Show wrist unit vibrating/buzzing during the **30-second cancel window**. First demonstrate **cancelling a false alarm**; then trigger a real uncancelled alert. | *"To prevent alarm fatigue, a 30-second haptic and buzzer prompt lets the patient cancel false alarms. If uncancelled, the alert routes over LTE Cat-1 with live GPS."* |
| **1:45 – 2:10** | Split screen: Dashboard transitions `CAREGIVER_ALERTED` → 60s countdown (speed up or show timer) → auto-escalates to `ER_DISPATCHED` with GPS coordinates + medical profile card → click **Acknowledge**. Show SMS fallback arriving on phone. | *"When the caregiver does not acknowledge within 60 seconds, PulseLink 360 auto-escalates to the emergency response dashboard with GPS location and pre-loaded medical history until acknowledged."* |
| **2:10 – 2:25** | Summary card showing your real measured Slide 4 table metrics + team in lab with ID cards. | *"Tested in our college lab with verified latency, fail-safe recovery, and offline store-and-forward—PulseLink 360, ready for Stage 4."* |

---

## Video 2: Unedited Live Test Bench Proof (`0:45` Target — Maker Journey Slide)
- **Rule:** **No cuts, no background music, no speed-ups.** Hold phone steady (tripod preferred) showing both the **physical prototype** and the **laptop dashboard/serial monitor** in one continuous frame:
  - `0:00 – 0:10`: Power on the unit; show LED/serial boot & sensor I²C initialization.
  - `0:10 – 0:25`: Place finger/wrist on sensor; show live HR/SpO₂/Temp updating on screen.
  - `0:25 – 0:45`: Trigger SOS / fall event; show buzzer/vibration activate, wait for alert packet to arrive on the dashboard with GPS & timestamp, then click **Acknowledge**.
