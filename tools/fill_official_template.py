"""Populate a copy of the official Vishwakarma Stage 3 Template PPTX with PulseLink 360 details."""

from __future__ import annotations

from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

SCRATCH_TEMPLATE = Path(
    r"C:/Users/user/.gemini/antigravity/brain/0194a5a9-a8ee-4436-bd30-e09db3d6c62f/scratch/official_stage3_template.pptx"
)
PRES_DIR = Path(__file__).resolve().parent.parent / "presentation"
FRAMES_DIR = PRES_DIR / "video_frames"
OUT_PPTX = PRES_DIR / "PulseLink360_Stage3_VK26-IITI-HT-0378.pptx"

LIVE_URL = "https://snehaanand21.github.io/PulseLink-360---VK26-IITI-HT-0378/"
EDGE_TWIN_URL = f"{LIVE_URL}simulator.html"
CAD_URL = f"{LIVE_URL}3d_prototype.html"


def remove_shapes_by_idx(slide, indices: list[int]) -> None:
    """Remove shapes cleanly in reverse index order to preserve earlier indices."""
    for idx in sorted(set(indices), reverse=True):
        if 0 <= idx < len(slide.shapes):
            sp = slide.shapes[idx]._element
            sp.getparent().remove(sp)


def add_caption_box(slide, left_in: float, top_in: float, width_in: float, text: str, font_pt: float = 8.5, color: RGBColor = RGBColor(71, 85, 105), align=PP_ALIGN.CENTER) -> None:
    tb = slide.shapes.add_textbox(Inches(left_in), Inches(top_in), Inches(width_in), Inches(0.28))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.alignment = align
    p.font.size = Pt(font_pt)
    p.font.color.rgb = color


def add_plain_textbox(slide, left_in: float, top_in: float, width_in: float, height_in: float, text: str, font_pt: float = 9.0, color: RGBColor = RGBColor(30, 41, 59)) -> None:
    tb = slide.shapes.add_textbox(Inches(left_in), Inches(top_in), Inches(width_in), Inches(height_in))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_pt)
    p.font.color.rgb = color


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
    set_shape_text_preserve_style(s1.shapes[7], "VK26-IITI-HT-0378 • Health Tech")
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
        "User Efficiency Impact: End-to-end 30s cancel + 60s escalation passes 5/5 backend tests vs. 15-60 min unnoticed baseline (hardware bench timing queued next).",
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
        f"Form Factor & Weight: Target <= 44 x 38 x 12 mm, ~32 g BOM budget (<= 35 g target); CAD viewer: {CAD_URL} (lab scale weigh-in pending print).",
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
        "Testing Environment: 5/5 automated escalation tests & Edge Twin live; Easwari Engineering College Hardware Lab run scheduled per docs/BENCH_TEST_PROTOCOL.md.",
    )
    set_shape_text_preserve_style(
        s4.shapes[11],
        "Planned Bench Conditions: 24-28 C ambient, n=10 padded-mat drop trials, rest vs. wrist-motion SpO2 gating, and 60s continuous escalation soak.",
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
        ["Heart Rate (Rest, 1 Hz)", "+/- 3 bpm (SQI >= 65)", "SQI filter + CSV logger ready", "TBD vs. Ref", "Lab Bench Pending"],
        ["SpO2 (Motion-Gated)", "+/- 3% vs. Oximeter", "LIS3DH gate suppresses motion", "TBD vs. Ref", "Lab Bench Pending"],
        ["Body Temperature", "+/- 0.2 C (MAX30205)", "30s I2C polling + threshold", "TBD vs. Ref", "Lab Bench Pending"],
        ["Alert Escalation Flow", "<= 30s cancel -> 60s ER", "30s/60s flow passes 5/5 pytest", "0s logic err", "SW Verified / HW Lab"],
    ]
    for r_i, r_vals in enumerate(rows, start=1):
        for c_i, val in enumerate(r_vals):
            set_cell_text_preserve_style(tbl.cell(r_i, c_i), val)
    set_shape_text_preserve_style(
        s5.shapes[8],
        "Data Key Takeaway: End-to-end alert dispatch, 30s patient cancel, 60s Caregiver-to-ER escalation, and idempotent ack pass 5/5 automated backend tests; Easwari hardware bench comparison vs. reference oximeter is next per docs/BENCH_TEST_PROTOCOL.md.",
    )

    # --- Slide 6 (Slide 5: Working Prototype Demonstration) ---
    s6 = prs.slides[5]
    set_shape_text_preserve_style(s6.shapes[9], "63.5s 3D Explainer MP4 & Live Web UI (No Embedded Video)")
    set_shape_text_preserve_style(
        s6.shapes[10],
        "Explainer MP4: PulseLink360_Stage3_Explainer_VK26-IITI-HT-0378.mp4 (01:03.50, uploaded separately)\n"
        f"Live Dashboard: {LIVE_URL}  |  Edge Twin: {EDGE_TWIN_URL}",
    )
    set_shape_text_preserve_style(
        s6.shapes[14],
        "Verified via 5/5 pytest backend escalation suite, interactive Edge Twin, and 3D CAD Explorer; Easwari Engineering College hardware bench trials vs. reference oximeter queued next.",
    )
    set_shape_text_preserve_style(s6.shapes[16], "0:00 - 0:15: Unnoticed emergency hook + 12G fall kinematics & red force-ripple")
    set_shape_text_preserve_style(s6.shapes[17], "0:15 - 0:32: 5-layer 3D CAD teardown (Crystal, AMOLED, PETG, PCB, LiPo, Sensors)")
    set_shape_text_preserve_style(s6.shapes[18], "0:32 - 1:03: Motion-gate SQI >= 65 -> 30s cancel -> 60s Caregiver to ER triage")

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
        '"Software, 3D CAD, Edge Twin & 63.5s Explainer complete; Easwari Hardware Lab assembly & bench verification queued next per BENCH_TEST_PROTOCOL.md."',
    )
    set_shape_text_preserve_style(s8.shapes[26], "Test Environment: Easwari Hardware Lab (5/5 pytest + Edge Twin live; bench run queued)")
    set_shape_text_preserve_style(s8.shapes[30], "VK26-IITI-HT-0378")
    set_shape_text_preserve_style(s8.shapes[32], "Easwari Engineering College (Mentor: Sudha S K)")
    set_shape_text_preserve_style(s8.shapes[37], "Software & 3D CAD Verified (Add Team + ID/Date photo at bench run)")
    set_shape_text_preserve_style(s8.shapes[40], "PETG wrist chassis & polycarbonate lens modeled in 3D CAD (capture raw lab print photo at bench run).")
    set_shape_text_preserve_style(s8.shapes[43], "nRF52840/ESP32, MAX30102/30205/LIS3DH, A7672S & 600 mAh LiPo architecture (capture harness photo).")
    set_shape_text_preserve_style(s8.shapes[44], f"Explainer MP4 (63.5s) rendered; Edge Twin live at {EDGE_TWIN_URL}")
    set_shape_text_preserve_style(s8.shapes[46], "Hardware power-up, I2C sensor init & live Dashboard telemetry stream")
    set_shape_text_preserve_style(s8.shapes[48], "Simulated fall / SOS button trigger & 30s cancel window verification")
    set_shape_text_preserve_style(s8.shapes[50], "60s Caregiver -> ER escalation, GPS handoff package & Acknowledgement")

    # --- Slide 9 (Slide 7: Technical Obstacles & Iterations) ---
    s9 = prs.slides[8]
    set_shape_text_preserve_style(s9.shapes[9], "Major Challenge 1: PPG Motion Artifact & Fit Drift")
    set_shape_text_preserve_style(
        s9.shapes[10],
        "Obstacle Encountered: Wrist movement and loose strap contact corrupt MAX30102 red/IR waveforms, causing false SpO2 drops during everyday ambulation.",
    )
    set_shape_text_preserve_style(
        s9.shapes[15],
        "Added LIS3DH 50 Hz accelerometer motion-gating (SpO2 evaluated after 30s stillness) + SQI < 65 alert suppression + gentle haptic strap-adjust prompt.",
    )
    set_shape_text_preserve_style(s9.shapes[11], "Major Challenge 2: LTE 2A Current Burst & Indoor GNSS")
    set_shape_text_preserve_style(
        s9.shapes[12],
        "Obstacle Encountered: SIMCom A7672S-LASE LTE bursts draw ~2 A peak risking LiPo voltage sag, while indoor roofs attenuate cold GNSS satellite locks.",
    )
    set_shape_text_preserve_style(
        s9.shapes[18],
        "Added 1000 uF bulk cap + TVS on VBAT rail, sleep-gated modem activation, 16-pkt offline buffer, last-known GNSS cache & SMS fallback.",
    )

    # --- Slide 10 (Slide 8: Roadmap to Grand Finale) ---
    s10 = prs.slides[9]
    set_shape_text_preserve_style(
        s10.shapes[10],
        "Pocket-sized sealed wrist wearable running standalone LTE Cat-1 + GNSS + BLE gateway, paired with live Caregiver & Hospital ER Dashboard demonstrated live at Grand Finale.",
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

    # --- Slide 12 (Visual Credits & Submission Assets) ---
    s12 = prs.slides[11]
    set_shape_text_preserve_style(
        s12.shapes[6],
        "Original 3D CAD & Explainer Frames: Extracted from PulseLink360_Stage3_Explainer_VK26-IITI-HT-0378.mp4 (0:09, 0:24, 0:38, 0:48).",
    )
    set_shape_text_preserve_style(s12.shapes[7], "Rendered in Three.js CAD & Animation Studio (Stage 3 Prototype Assets)")
    set_shape_text_preserve_style(s12.shapes[9], f"Live Prototype Dashboard: {LIVE_URL}")
    set_shape_text_preserve_style(s12.shapes[10], "Team VK26-IITI-HT-0378 • Easwari Engineering College (Swap with lab photos once captured)")

    # --- Replace stock template images cleanly AFTER all text edits ---
    f_break = FRAMES_DIR / "frame_breakdown.png"
    f_er = FRAMES_DIR / "frame_er_escalation.png"
    f_fall = FRAMES_DIR / "frame_fall_ripple.png"
    f_cancel = FRAMES_DIR / "frame_cancel_window.png"

    # Slide 4 right preview panel: swap stock photo (idx 7) for stacked 3D explainer frames
    if f_break.exists() and f_er.exists():
        remove_shapes_by_idx(s4, [7])
        s4.shapes.add_picture(str(f_break), Inches(7.90), Inches(1.26), width=Inches(4.40), height=Inches(2.475))
        s4.shapes.add_picture(str(f_er), Inches(7.90), Inches(3.84), width=Inches(4.40), height=Inches(2.475))
        add_caption_box(s4, 7.48, 6.33, 5.24, "3D CAD & Explainer Simulation Frames (Lab bench photo pending)", font_pt=8.5)

    # Slide 6 left video preview card: swap stock overlay/photo (idx 1, 7, 8) for key demo frames
    if f_fall.exists() and f_cancel.exists():
        remove_shapes_by_idx(s6, [1, 7, 8])
        s6.shapes.add_picture(str(f_fall), Inches(1.36), Inches(1.23), width=Inches(4.32), height=Inches(2.43))
        s6.shapes.add_picture(str(f_cancel), Inches(1.36), Inches(3.74), width=Inches(4.32), height=Inches(2.43))
        add_caption_box(s6, 0.62, 6.18, 5.80, "Stage 3 3D Explainer Stills (0:09 & 0:38) — Full 63.5s MP4 attached", font_pt=8.5)

    # Slide 8 Maker Journey: swap sample thumbnails (idx 35, 38, 41) and rasterized placeholder lines (idx 8, 12, 13, 14)
    remove_shapes_by_idx(s8, [8, 12, 13, 14, 35, 38, 41])
    if f_break.exists():
        s8.shapes.add_picture(str(f_break), Inches(0.65), Inches(1.98), width=Inches(0.89), height=Inches(0.50))
    if f_cancel.exists():
        s8.shapes.add_picture(str(f_cancel), Inches(0.65), Inches(2.94), width=Inches(0.89), height=Inches(0.50))
    add_plain_textbox(
        s8,
        9.00,
        2.38,
        3.78,
        0.72,
        "• M1 CAD, Firmware & Backend: Done (5/5 pytest)\n• M2 63.5s 3D Explainer MP4: Done\n• M3 Easwari Lab Bench Run: Scheduled",
        font_pt=8.5,
    )
    add_plain_textbox(
        s8,
        9.00,
        3.22,
        3.78,
        0.52,
        "1. LIS3DH + SQI >= 65 SpO2 motion-gate\n2. 1000 uF VBAT bulk cap + SMS fallback",
        font_pt=8.5,
    )

    # Slide 12 Image Credits: remove third-party stock thumbnails (idx 5, 8) and show our stills
    remove_shapes_by_idx(s12, [5, 8])
    if f_break.exists():
        s12.shapes.add_picture(str(f_break), Inches(0.57), Inches(1.31), width=Inches(0.94), height=Inches(0.53))
    if f_fall.exists():
        s12.shapes.add_picture(str(f_fall), Inches(0.57), Inches(2.16), width=Inches(0.94), height=Inches(0.53))

    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX))
    return OUT_PPTX


if __name__ == "__main__":
    p = populate_official_template()
    print(f"Populated Official Template PPTX: {p} ({p.stat().st_size} bytes)")
