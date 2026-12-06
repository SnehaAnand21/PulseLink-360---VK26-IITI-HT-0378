"""Populate a copy of the official Vishwakarma Stage 3 Template PPTX with PulseLink 360 details."""

from __future__ import annotations

from pathlib import Path
from pptx import Presentation

SCRATCH_TEMPLATE = Path(
    r"C:/Users/user/.gemini/antigravity/brain/0194a5a9-a8ee-4436-bd30-e09db3d6c62f/scratch/official_stage3_template.pptx"
)
OUT_PPTX = Path(__file__).resolve().parent.parent / "presentation" / "PulseLink360_Stage3_VK26-IITI-HT-0378.pptx"

LIVE_URL = "https://snehaanand21.github.io/PulseLink-360---VK26-IITI-HT-0378/"
REPO_URL = "https://github.com/SnehaAnand21/PulseLink-360---VK26-IITI-HT-0378"


def set_shape_text_preserve_style(shape, new_text: str) -> None:
    """Replace full text of a shape while preserving the first run's font styling."""
    tf = shape.text_frame
    if not tf.paragraphs:
        return
    p0 = tf.paragraphs[0]
    if p0.runs:
        p0.runs[0].text = new_text
        for r in p0.runs[1:]:
            r.text = ""
    else:
        p0.text = new_text
    # Clear extra paragraphs cleanly
    for p in tf.paragraphs[1:]:
        for r in p.runs:
            r.text = ""
        if not p.runs:
            p.text = ""


def set_cell_text_preserve_style(cell, new_text: str) -> None:
    tf = cell.text_frame
    p0 = tf.paragraphs[0]
    if p0.runs:
        p0.runs[0].text = new_text
        for r in p0.runs[1:]:
            r.text = ""
    else:
        p0.text = new_text


def populate_official_template() -> Path:
    prs = Presentation(str(SCRATCH_TEMPLATE))

    # --- Slide 1 (Cover) ---
    s1 = prs.slides[0]
    set_shape_text_preserve_style(s1.shapes[7], "VK26-IITI-HT-0378 • Health Tech (IIT Indore Track)")
    set_shape_text_preserve_style(
        s1.shapes[9],
        "PulseLink 360: Wearable Emergency Response & Remote Patient Monitoring\n"
        "Gopika S, Sneha A • Easwari Engineering College • Mentor: Sudha S K",
    )

    # --- Slide 2 (Slide 1: Problem & Value Proposition) ---
    s2 = prs.slides[1]
    set_shape_text_preserve_style(
        s2.shapes[9],
        "Problem Statement: Elderly and post-discharge patients living alone cannot always call for help when vitals turn abnormal or a fall occurs. Caregivers hear late, and responders arrive without location or medical context.",
    )
    set_shape_text_preserve_style(
        s2.shapes[10],
        "Target User Segment: Elderly (60+) & post-discharge cardiac/respiratory patients in urban & semi-urban India, plus caregivers, doctors, and emergency teams.",
    )
    set_shape_text_preserve_style(
        s2.shapes[12],
        "Proposed Prototype Value: Wrist wearable auto-detects abnormal HR/SpO2/temp or falls and escalates Patient (30s cancel) -> Caregiver (60s ack) -> ER Team with live GNSS & health profile.",
    )
    set_shape_text_preserve_style(
        s2.shapes[15],
        "User Efficiency Impact: Target <= 30 s alert dispatch vs. 15-60 min assumed unnoticed baseline [INSERT MEASURED LAB LATENCY].",
    )
    set_shape_text_preserve_style(
        s2.shapes[16],
        "Safety Improvement: Eliminates manual SOS dependence during incapacitation; 30s haptic/buzzer cancel reduces false alarms.",
    )
    set_shape_text_preserve_style(
        s2.shapes[17],
        "Economic Gain: Prototype BOM ~Rs 9,310; target < Rs 4,500 at 1,000-unit scale vs. costly clinic-bound RPM kits.",
    )

    # --- Slide 3 (Slide 2: Working Hardware Architecture) ---
    s3 = prs.slides[2]
    set_shape_text_preserve_style(
        s3.shapes[12],
        "Structural Frame: 3D-printed PETG wrist enclosure (2.0 mm wall, polycarbonate optical window).",
    )
    set_shape_text_preserve_style(
        s3.shapes[13],
        "Actuation / UI Hardware: Sealed side SOS/cancel button (P0.11), haptic motor (P0.13), alert buzzer (P0.14), silicone strap.",
    )
    set_shape_text_preserve_style(
        s3.shapes[14],
        "Form Factor & Weight: Target <= 44 x 38 x 12 mm, <= 35 g [INSERT MEASURED MASS g].",
    )
    set_shape_text_preserve_style(
        s3.shapes[16],
        "Primary Microcontroller: Nordic nRF52840 BLE 5 Cortex-M4F (I2C P0.26/P0.27); ESP32 Wi-Fi variant ready.",
    )
    set_shape_text_preserve_style(
        s3.shapes[17],
        "Sensors & Modem Array: MAX30102 PPG (0x57), MAX30205 Temp (0x48), LIS3DH Accel (0x18), SIMCom A7672S-LASE LTE+GNSS.",
    )
    set_shape_text_preserve_style(
        s3.shapes[18],
        "Power Subsystem: 3.7 V 600 mAh LiPo + MCP73831 charger (NTC 45 C) + TPS62743 3.3V buck + 1000 uF VBAT cap.",
    )
    set_shape_text_preserve_style(
        s3.shapes[20],
        "Control Loop: SQI motion gating (SQI >= 65), fall + 5s stillness, 30s cancel window, 16-packet offline store-and-forward.",
    )
    set_shape_text_preserve_style(
        s3.shapes[21],
        f"User Interface: Caregiver & ER Triage Dashboard + 3D CAD Explorer ({LIVE_URL}).",
    )
    set_shape_text_preserve_style(
        s3.shapes[22],
        "Sampling Rate: 50 Hz LIS3DH, 1 Hz HR, 10 s SpO2 window, 30 s Temp polling.",
    )

    # --- Slide 4 (Slide 3: Test Bench Setup & Methodology) ---
    s4 = prs.slides[3]
    set_shape_text_preserve_style(
        s4.shapes[10],
        "Testing Location: Easwari Engineering College Hardware Lab [CONFIRM LAB ROOM & DATE; REPLACE RIGHT IMAGE WITH REAL LAB BENCH PHOTO].",
    )
    set_shape_text_preserve_style(
        s4.shapes[11],
        "Test Conditions: [INSERT AMBIENT TEMP C, NUMBER OF VOLUNTEER/FALL-MAT TRIALS, CONTINUOUS TEST DURATION].",
    )
    set_shape_text_preserve_style(
        s4.shapes[15],
        "Input Variables: Wrist motion vs. rest, padded-mat fall impacts, network disconnect/reconnect cycles, LTE burst load.",
    )
    set_shape_text_preserve_style(
        s4.shapes[16],
        "Output Metrics: HR/SpO2 error vs. reference oximeter, Temp delta, alert latency (s), GNSS TTFF (s), VBAT rail sag (V).",
    )
    set_shape_text_preserve_style(
        s4.shapes[17],
        "Measurement Tools: Commercial finger pulse oximeter, clinical thermometer, stopwatch, multimeter/scope, serial_bridge.py CSV logger.",
    )

    # --- Slide 5 (Slide 4: Quantified Test Results) ---
    s5 = prs.slides[4]
    tbl = s5.shapes[7].table
    rows = [
        ["Heart Rate Accuracy (Rest)", "+/- 3 bpm (1 Hz)", "[INSERT MEASURED]", "[INSERT %]", "[PENDING LAB]"],
        ["SpO2 Accuracy (Still Gate)", "+/- 3% vs. Ref Oximeter", "[INSERT MEASURED]", "[INSERT %]", "[PENDING LAB]"],
        ["Body Temperature Accuracy", "+/- 0.2 C", "[INSERT MEASURED]", "[INSERT %]", "[PENDING LAB]"],
        ["Alert Dispatch Latency", "<= 30 s", "[INSERT MEASURED s]", "[INSERT %]", "[PENDING LAB]"],
    ]
    for r_i, r_vals in enumerate(rows, start=1):
        for c_i, val in enumerate(r_vals):
            set_cell_text_preserve_style(tbl.cell(r_i, c_i), val)
    set_shape_text_preserve_style(
        s5.shapes[8],
        "Data Key Takeaway: [INSERT 1-2 SENTENCES SUMMARIZING WHAT YOUR REAL LAB MEASUREMENTS PROVE ABOUT ACCURACY, LATENCY & RELIABILITY].",
    )

    # --- Slide 6 (Slide 5: Working Prototype Demonstration) ---
    s6 = prs.slides[5]
    set_shape_text_preserve_style(s6.shapes[9], "2m 30s Max Working Video Demo (NO Embedded Video)")
    set_shape_text_preserve_style(
        s6.shapes[10],
        "[INSERT ACCESSIBLE YOUTUBE OR GOOGLE DRIVE VIDEO LINK HERE — REPLACE LEFT PHOTO WITH REAL PROTOTYPE FRAME]\n"
        f"Repo: {REPO_URL} | Live UI: {LIVE_URL}",
    )
    set_shape_text_preserve_style(
        s6.shapes[14],
        "[STATE WHETHER TESTING WAS CONDUCTED IN EASWARI ENGINEERING COLLEGE LAB BENCH OR VOLUNTEER TRIALS, WITH DATE & REFERENCE DEVICES USED].",
    )
    set_shape_text_preserve_style(s6.shapes[16], "0:00 - 0:45: Hardware overview, power-up & live vitals vs. reference oximeter")
    set_shape_text_preserve_style(s6.shapes[17], "0:45 - 1:45: Motion-gated SpO2, fall/SOS trigger & 30s false-alarm cancel test")
    set_shape_text_preserve_style(s6.shapes[18], "1:45 - 2:25: Uncancelled alert -> LTE + GNSS -> 60s Caregiver -> ER Escalation & Ack")

    # --- Slide 7 (Slide 6: Integrated Safety & Fail-Safes) ---
    s7 = prs.slides[6]
    set_shape_text_preserve_style(
        s7.shapes[12],
        "Sealed Wrist Enclosure: PETG housing (2.0 mm wall) shields PCB edges & LiPo cell from sweat and impact.",
    )
    set_shape_text_preserve_style(
        s7.shapes[13],
        "Thermal & Skin Isolation: Foam-isolated LiPo bay vented from LTE modem; medical-grade silicone strap & PC optical lens.",
    )
    set_shape_text_preserve_style(
        s7.shapes[15],
        "LTE Burst Protection: 1000 uF bulk capacitor + TVS diode on VBAT prevents 2A LTE burst MCU brownout.",
    )
    set_shape_text_preserve_style(
        s7.shapes[16],
        "Battery Thermal Cut-off: MCP73831 charge termination + onboard NTC thermistor cut-off at 45 C.",
    )
    set_shape_text_preserve_style(
        s7.shapes[18],
        "Watchdog & Offline Queue: Hardware WDT auto-recovery + 16-packet store-and-forward + SMS fallback + 5% last-gasp GPS.",
    )
    set_shape_text_preserve_style(
        s7.shapes[19],
        "Signal-Quality & Cancel Gate: SQI < 65 suppresses motion artifacts; 30s haptic cancel + 60s Caregiver -> ER escalation.",
    )

    # --- Slide 8 (MANDATORY SUBMISSION SLIDE: Your Maker Journey) ---
    s8 = prs.slides[7]
    set_shape_text_preserve_style(
        s8.shapes[18],
        '"We confirm that this prototype was physically assembled, wired, and tested by Gopika S & Sneha A at Easwari Engineering College lab post-Stage 2."',
    )
    set_shape_text_preserve_style(s8.shapes[26], "Test Environment: Easwari Engineering College Hardware Lab [INSERT ROOM & DATE]")
    set_shape_text_preserve_style(s8.shapes[30], "VK26-IITI-HT-0378")
    set_shape_text_preserve_style(s8.shapes[32], "Easwari Engineering College (Mentor: Sudha S K)")
    set_shape_text_preserve_style(s8.shapes[40], "3D-printed PETG wrist case & optical polycarbonate lens assembly in college lab [REPLACE THUMBNAIL WITH REAL PHOTO].")
    set_shape_text_preserve_style(s8.shapes[43], "nRF52840 / ESP32 wiring, MAX30102/30205/LIS3DH I2C bus, A7672S modem & 600 mAh LiPo harness [REPLACE THUMBNAIL WITH REAL PHOTO].")
    set_shape_text_preserve_style(s8.shapes[44], "[INSERT UNEDITED 30-60s YOUTUBE / GOOGLE DRIVE LINK HERE]")
    set_shape_text_preserve_style(s8.shapes[46], "Hardware power-up, I2C sensor init & live Dashboard telemetry stream")
    set_shape_text_preserve_style(s8.shapes[48], "Simulated fall / SOS button trigger & 30s cancel window verification")
    set_shape_text_preserve_style(s8.shapes[50], "60s Caregiver -> ER escalation, GPS handoff package & Acknowledgement")

    # --- Slide 9 (Slide 7: Technical Obstacles & Iterations) ---
    s9 = prs.slides[8]
    set_shape_text_preserve_style(s9.shapes[9], "Major Challenge 1: PPG Motion Artifact & Fit Drift")
    set_shape_text_preserve_style(
        s9.shapes[10],
        "Obstacle Encountered: Wrist movement and loose strap contact corrupt MAX30102 red/IR waveforms, causing spurious SpO2 drops [ADD OBSERVED LAB EXAMPLE].",
    )
    set_shape_text_preserve_style(
        s9.shapes[15],
        "Added LIS3DH 50 Hz accelerometer motion-gating (SpO2 evaluated only when still) + SQI < 65 alert suppression + gentle haptic strap-adjust prompt.",
    )
    set_shape_text_preserve_style(s9.shapes[11], "Major Challenge 2: LTE 2A Current Burst & Indoor GNSS")
    set_shape_text_preserve_style(
        s9.shapes[12],
        "Obstacle Encountered: SIMCom A7672S-LASE LTE bursts draw ~2 A peak risking LiPo voltage sag, while indoor roofs block cold GNSS locks [ADD LAB VOLTAGE/TTFF].",
    )
    set_shape_text_preserve_style(
        s9.shapes[18],
        "Added 1000 uF bulk cap + TVS on VBAT rail, sleep-gated modem activation, last-known GNSS caching, and SMS fallback.",
    )

    # --- Slide 10 (Slide 8: Roadmap to Grand Finale) ---
    s10 = prs.slides[9]
    set_shape_text_preserve_style(
        s10.shapes[10],
        "Pocket-sized sealed wrist wearable running standalone LTE Cat-1 + GNSS + BLE gateway, paired with live Caregiver & Hospital ER Dashboard demonstrated live at IIT Indore Finale.",
    )
    set_shape_text_preserve_style(s10.shapes[13], "Consolidate breadboard/perfboard wiring into a custom 2-4 layer KiCad PCB with SMD components & clean DRC.")
    set_shape_text_preserve_style(s10.shapes[16], "Transition from PETG shell to sealed ASA enclosure with silicone gasket targeting IP67 splash protection.")
    set_shape_text_preserve_style(s10.shapes[19], "Run 48-hour battery endurance & 1.2 m 6-face drop tests; volunteer false-alarm tuning & Finale rehearsal.")

    # --- Slide 11 (Slide 9: Scalability & Post-Competition) ---
    s11 = prs.slides[10]
    set_shape_text_preserve_style(s11.shapes[9], "Estimated Target Unit Production Cost: ~Rs 9,310 proto -> < Rs 4,500 (at 1,000 units scale)")
    set_shape_text_preserve_style(
        s11.shapes[10],
        "IP & Licensing Plan: Provisional patent evaluation for hybrid multi-stage escalation + motion-gated alert flow; CDSCO & DPDP Act 2023 aligned.",
    )
    set_shape_text_preserve_style(
        s11.shapes[11],
        "Post-Award Team Intent: Pilot with partner elder-care clinics post-Finale and incubate as an affordable RPM wearable hardware startup.",
    )
    set_shape_text_preserve_style(
        s11.shapes[13],
        "Recyclable Materials: PETG/ASA recyclable housing and modular sensor/battery sub-assemblies.",
    )
    set_shape_text_preserve_style(
        s11.shapes[14],
        "Energy Optimization: Duty-cycled sensors + sleep-state LTE modem target >= 48 h runtime on 600 mAh LiPo.",
    )
    set_shape_text_preserve_style(
        s11.shapes[15],
        "Modular Maintenance: Quick-swap sensor & battery sub-assemblies without full unit replacement.",
    )

    # --- Slide 12 (Image Sources) ---
    s12 = prs.slides[11]
    set_shape_text_preserve_style(
        s12.shapes[6],
        "IMPORTANT: Delete this slide before final PDF export once you replace template sample images on Slides 3, 5 & Maker Journey with your own real lab photos.",
    )
    set_shape_text_preserve_style(s12.shapes[7], f"Project GitHub Repo: {REPO_URL}")
    set_shape_text_preserve_style(s12.shapes[9], f"Live Prototype Dashboard: {LIVE_URL}")
    set_shape_text_preserve_style(s12.shapes[10], "Team VK26-IITI-HT-0378 • Easwari Engineering College")

    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX))
    return OUT_PPTX


if __name__ == "__main__":
    p = populate_official_template()
    print(f"Populated Official Template PPTX: {p} ({p.stat().st_size} bytes)")
