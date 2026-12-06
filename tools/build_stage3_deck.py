"""Generate an editable Stage 3 PowerPoint deck matching the Vishwakarma 2026 Template."""

from __future__ import annotations

from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

OUT_PATH = Path(__file__).resolve().parent.parent / "presentation" / "PulseLink360_Stage3_VK26-IITI-HT-0378.pptx"

NAVY = RGBColor(18, 28, 47)
DARK_BG = RGBColor(15, 23, 42)
LIGHT_BG = RGBColor(248, 250, 252)
CARD_BG = RGBColor(255, 255, 255)
SOFT_BLUE = RGBColor(239, 246, 255)
SOFT_YELLOW = RGBColor(254, 249, 195)
SOFT_RED = RGBColor(254, 226, 226)
SOFT_GREEN = RGBColor(220, 252, 231)
BORDER = RGBColor(203, 213, 225)
BLUE = RGBColor(2, 132, 199)
TEAL = RGBColor(13, 148, 136)
TEXT_DARK = RGBColor(15, 23, 42)
TEXT_MUTED = RGBColor(71, 85, 105)
WHITE = RGBColor(255, 255, 255)
AMBER_TEXT = RGBColor(146, 64, 14)


def set_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, title: str, badge: str = "STAGE 3 • VK26-IITI-HT-0378", note: str | None = None) -> None:
    # Top accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = BLUE
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.25), Inches(9.5), Inches(0.55))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(26)
    p.font.bold = True
    p.font.color.rgb = TEXT_DARK

    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(10.3), Inches(0.28), Inches(2.5), Inches(0.38))
    pill.fill.solid()
    pill.fill.fore_color.rgb = SOFT_BLUE
    pill.line.color.rgb = BLUE
    ptf = pill.text_frame
    pp = ptf.paragraphs[0]
    pp.text = badge
    pp.alignment = PP_ALIGN.CENTER
    pp.font.size = Pt(10)
    pp.font.bold = True
    pp.font.color.rgb = BLUE

    if note:
        nb = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(0.88), Inches(12.23), Inches(0.42))
        nb.fill.solid()
        nb.fill.fore_color.rgb = SOFT_YELLOW
        nb.line.color.rgb = RGBColor(250, 204, 21)
        ntf = nb.text_frame
        np = ntf.paragraphs[0]
        np.text = f"Instructions / Note: {note}"
        np.font.size = Pt(11)
        np.font.color.rgb = AMBER_TEXT


def add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str,
    lines: list[str],
    fill_color: RGBColor = CARD_BG,
    title_color: RGBColor = BLUE,
) -> None:
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.fill.solid()
    box.fill.fore_color.rgb = fill_color
    box.line.color.rgb = BORDER

    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.22)
    tf.margin_right = Inches(0.22)
    tf.margin_top = Inches(0.18)

    p0 = tf.paragraphs[0]
    p0.text = title
    p0.font.size = Pt(15)
    p0.font.bold = True
    p0.font.color.rgb = title_color
    p0.space_after = Pt(8)

    for line in lines:
        p = tf.add_paragraph()
        p.text = f"• {line}"
        p.font.size = Pt(12.5)
        p.font.color.rgb = TEXT_DARK
        p.space_after = Pt(6)


def add_footer(slide, num: int) -> None:
    tb = slide.shapes.add_textbox(Inches(0.55), Inches(7.08), Inches(12.23), Inches(0.3))
    p = tb.text_frame.paragraphs[0]
    p.text = f"PulseLink 360  |  Vishwakarma Awards 2026-27 Stage 3  |  Team ID: VK26-IITI-HT-0378  |  Easwari Engineering College  |  Slide {num}"
    p.font.size = Pt(9.5)
    p.font.color.rgb = TEXT_MUTED


def build_deck() -> Path:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # --- COVER SLIDE ---
    s0 = prs.slides.add_slide(blank)
    set_bg(s0, DARK_BG)
    top_bar = s0.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.1))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = BLUE
    top_bar.line.fill.background()

    tag = s0.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(4.0), Inches(1.45), Inches(5.33), Inches(0.42))
    tag.fill.solid()
    tag.fill.fore_color.rgb = RGBColor(20, 45, 72)
    tag.line.color.rgb = BLUE
    tp = tag.text_frame.paragraphs[0]
    tp.text = "VISHWAKARMA AWARDS 2026-27  |  STAGE 3 SUBMISSION"
    tp.alignment = PP_ALIGN.CENTER
    tp.font.size = Pt(11.5)
    tp.font.bold = True
    tp.font.color.rgb = RGBColor(56, 189, 248)

    tb = s0.shapes.add_textbox(Inches(1.0), Inches(2.2), Inches(11.33), Inches(1.8))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "PulseLink 360: Functional Prototype & Test Results"
    p.alignment = PP_ALIGN.CENTER
    p.font.size = Pt(38)
    p.font.bold = True
    p.font.color.rgb = WHITE

    p2 = tf.add_paragraph()
    p2.text = "Wearable Emergency Response & Remote Patient Monitoring Platform\nEmpirical Field/Lab Testing Data, Hardware Verification & Working Demo Proof"
    p2.alignment = PP_ALIGN.CENTER
    p2.font.size = Pt(16)
    p2.font.color.rgb = RGBColor(148, 163, 184)
    p2.space_before = Pt(12)

    add_card(
        s0, 2.3, 4.45, 4.1, 1.25, "TEAM ID & TRACK",
        ["VK26-IITI-HT-0378 • Health Tech", "Mentor Institute: IIT Indore"],
        fill_color=RGBColor(26, 36, 56), title_color=RGBColor(148, 163, 184),
    )
    add_card(
        s0, 6.9, 4.45, 4.1, 1.25, "TEAM & INSTITUTE",
        ["Gopika S, Sneha A | Mentor: Sudha S K", "Easwari Engineering College"],
        fill_color=RGBColor(26, 36, 56), title_color=RGBColor(56, 189, 248),
    )
    for idx in (len(s0.shapes) - 2, len(s0.shapes) - 1):
        for para in s0.shapes[idx].text_frame.paragraphs[1:]:
            para.font.color.rgb = WHITE

    # --- SLIDE 1: PROBLEM & VALUE PROPOSITION ---
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, LIGHT_BG)
    add_header(s1, "Slide 1: Problem & Value Proposition", note="2-minute recap of the core problem and validated end-user transformation.")
    add_card(
        s1, 0.55, 1.5, 5.95, 5.2, "Verified Pain Point",
        [
            "Problem Statement: Elderly and post-discharge patients living alone cannot always call for help when vitals turn abnormal or a fall occurs. Responders arrive late without location or medical context.",
            "Target User Segment: Elderly (60+) & post-discharge cardiac/respiratory patients in urban & semi-urban India, caregivers, and emergency teams.",
            "\"Before\" State Baseline: 15–60 min assumed unnoticed window (planning assumption); manual paper vitals logs; verbal address/history delays on 112 calls.",
        ],
        fill_color=CARD_BG, title_color=RGBColor(185, 28, 28),
    )
    add_card(
        s1, 6.8, 1.5, 5.95, 5.2, "Validated \"After\" Transformation",
        [
            "Proposed Prototype Value: Wrist wearable auto-detects abnormal HR/SpO2/temp or falls and escalates Patient (30s cancel) -> Caregiver (60s ack) -> ER Team with live GNSS & health profile.",
            "User Efficiency Impact: Target <= 30 s alert dispatch vs. 15-60 min unnoticed baseline [INSERT MEASURED LAB LATENCY].",
            "Safety Improvement: Eliminates manual SOS dependence during incapacitation; 30s haptic/buzzer cancel reduces false alarms.",
            "Economic Gain: Prototype BOM ~Rs 9,310; target < Rs 4,500 at 1,000-unit scale vs. costly clinic-bound RPM kits.",
        ],
        fill_color=SOFT_BLUE, title_color=BLUE,
    )
    add_footer(s1, 1)

    # --- SLIDE 2: WORKING HARDWARE ARCHITECTURE ---
    s2 = prs.slides.add_slide(blank)
    set_bg(s2, LIGHT_BG)
    add_header(s2, "Slide 2: Working Hardware Architecture", note="Physical hardware subsystems, sensors, modem, and firmware integrated into the prototype.")
    add_card(
        s2, 0.55, 1.5, 3.85, 5.2, "Mechanical System",
        [
            "Structural Frame: 3D-printed PETG wrist enclosure (target <= 44 x 38 x 12 mm).",
            "Sensor Interface: Bottom optical polycarbonate window for MAX30102 + skin-contact MAX30205.",
            "User Controls & Weight: Medical-grade silicone strap, sealed side SOS button; [INSERT MEASURED WEIGHT g].",
        ],
    )
    add_card(
        s2, 4.72, 1.5, 3.85, 5.2, "Electronics & Power",
        [
            "Primary MCU: Nordic nRF52840 BLE 5 Cortex-M4F (I2C SDA P0.26 / SCL P0.27).",
            "Sensors Array: MAX30102 HR/SpO2 (0x57), MAX30205 Temp (0x48), LIS3DH 3-axis Accel (0x18).",
            "Connectivity & Power: SIMCom A7672S-LASE LTE Cat-1 + GNSS (UART P0.06/P0.08, PWRKEY P0.15); 600 mAh LiPo + MCP73831 + TPS62743 3.3V buck + 1000 uF cap.",
        ],
    )
    add_card(
        s2, 8.9, 1.5, 3.88, 5.2, "Firmware & Control Logic",
        [
            "Sampling Loop: 50 Hz LIS3DH fall + 5s stillness; 1 Hz HR; 10s motion-gated SpO2; 30s Temp.",
            "Rule Engine & Actuation: SQI gating (SQI >= 65), 30s haptic (P0.13) + buzzer (P0.14) cancel window.",
            "Cloud & Fallback: LTE HTTP POST -> SMS fallback -> 16-packet offline queue -> Caregiver/ER Dashboard.",
        ],
    )
    add_footer(s2, 2)

    # --- SLIDE 3: TEST BENCH SETUP & METHODOLOGY ---
    s3 = prs.slides.add_slide(blank)
    set_bg(s3, LIGHT_BG)
    add_header(s3, "Slide 3: Test Bench Setup & Methodology", note="Explain how you conducted physical field or lab testing (no simulations!).")
    add_card(
        s3, 0.55, 1.5, 5.8, 2.35, "Test Rig & Environment",
        [
            "Testing Location: Easwari Engineering College Hardware Lab [CONFIRM ROOM & TEST DATE].",
            "Test Conditions: [INSERT AMBIENT TEMP C, NUMBER OF VOLUNTEER/FALL-MAT TRIALS, CONTINUOUS TEST HOURS].",
        ],
    )
    add_card(
        s3, 0.55, 4.05, 5.8, 2.75, "Measured Parameters",
        [
            "Input Variables: Rest vs. wrist motion, padded-mat fall impacts, LTE burst load, network disconnect cycles.",
            "Output Metrics: HR/SpO2 error vs. reference oximeter, Temp delta, alert latency (s), GNSS TTFF (s), VBAT sag (V).",
            "Measurement Tools: Commercial finger oximeter, clinical thermometer, stopwatch, multimeter/scope, serial_bridge.py CSV logger.",
        ],
    )
    add_card(
        s3, 6.6, 1.5, 6.18, 5.3, "Lab Test Bench Photo (INSERT REAL PHOTO)",
        [
            "[REPLACE THIS BOX WITH HIGH-RESOLUTION PHOTO OF YOUR PHYSICAL TEST BENCH SETUP]",
            "Include: Assembled PulseLink 360 prototype, reference finger oximeter, laptop showing live Dashboard/Serial CSV, and multimeter.",
        ],
        fill_color=SOFT_YELLOW, title_color=AMBER_TEXT,
    )
    add_footer(s3, 3)

    # --- SLIDE 4: QUANTIFIED TEST RESULTS ---
    s4 = prs.slides.add_slide(blank)
    set_bg(s4, LIGHT_BG)
    add_header(s4, "Slide 4: Quantified Test Results", note="Present actual empirical lab data comparing Round 2 target goals against measured prototype results.")
    rows_data = [
        ["Performance Parameter", "Target Metric (Goal)", "Measured Test Result", "Variance (%)", "Validation Status"],
        ["Heart Rate Accuracy (Rest)", "+/- 3 bpm (1 Hz)", "[INSERT MEASURED]", "[INSERT %]", "[PASSED / EXCEEDED]"],
        ["SpO2 Accuracy (Still Gate)", "+/- 3% vs. Ref Oximeter", "[INSERT MEASURED]", "[INSERT %]", "[PASSED / EXCEEDED]"],
        ["Body Temperature Accuracy", "+/- 0.2 C", "[INSERT MEASURED]", "[INSERT %]", "[PASSED / EXCEEDED]"],
        ["Alert Dispatch Latency", "<= 30 s", "[INSERT MEASURED s]", "[INSERT %]", "[PASSED / EXCEEDED]"],
        ["GNSS Time-To-First-Fix", "<= 45 s (Outdoors)", "[INSERT MEASURED s]", "[INSERT %]", "[PASSED / EXCEEDED]"],
        ["Assembled Mass & Runtime", "<= 35 g | >= 48 h est.", "[INSERT g | h]", "[INSERT %]", "[PASSED / EXCEEDED]"],
    ]
    tbl_shape = s4.shapes.add_table(len(rows_data), 5, Inches(0.55), Inches(1.5), Inches(12.23), Inches(3.9))
    tbl = tbl_shape.table
    col_widths = [Inches(3.2), Inches(2.6), Inches(2.5), Inches(1.7), Inches(2.23)]
    for i, w in enumerate(col_widths):
        tbl.columns[i].width = w
    for r_idx, row in enumerate(rows_data):
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx, c_idx)
            cell.fill.solid()
            if r_idx == 0:
                cell.fill.fore_color.rgb = NAVY
            elif r_idx % 2 == 1:
                cell.fill.fore_color.rgb = WHITE
            else:
                cell.fill.fore_color.rgb = RGBColor(241, 245, 249)
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.size = Pt(12 if r_idx > 0 else 12.5)
            p.font.bold = (r_idx == 0)
            p.font.color.rgb = WHITE if r_idx == 0 else TEXT_DARK

    add_card(
        s4, 0.55, 5.6, 12.23, 1.2, "Data Key Takeaway (Populate After Bench Testing)",
        ["[INSERT 1-2 SENTENCES SUMMARIZING WHAT YOUR EMPIRICAL BENCH RESULTS PROVE ABOUT REAL-WORLD FEASIBILITY & RELIABILITY.]"],
        fill_color=SOFT_BLUE, title_color=BLUE,
    )
    add_footer(s4, 4)

    # --- SLIDE 5: WORKING PROTOTYPE DEMONSTRATION ---
    s5 = prs.slides.add_slide(blank)
    set_bg(s5, LIGHT_BG)
    add_header(s5, "Slide 5: Working Prototype Demonstration", note="Highlight key operational features shown in your submitted max 2m 30s working prototype video.")
    add_card(
        s5, 0.55, 1.5, 5.8, 5.2, "Working Video Demo (Max 2m 30s)",
        [
            "[INSERT UNLISTED YOUTUBE / GOOGLE DRIVE HYPERLINK HERE]",
            "Duration Check: Keep strictly <= 2:30 (recommended 2:15 - 2:25) to satisfy Stage 3 submission form.",
            "[REPLACE THIS CARD BACKGROUND OR PASTE A VIDEO THUMBNAIL SCREENSHOT FROM YOUR REAL RECORDING]",
        ],
        fill_color=RGBColor(30, 41, 59), title_color=RGBColor(56, 189, 248),
    )
    for para in s5.shapes[-1].text_frame.paragraphs[1:]:
        para.font.color.rgb = WHITE

    add_card(
        s5, 6.65, 1.5, 6.1, 2.7, "Video Highlights & Timestamps",
        [
            "0:00 - 0:45: Hardware overview, power-up & live vitals vs. reference oximeter",
            "0:45 - 1:45: Motion-gated SpO2, fall/SOS trigger & 30s false-alarm cancel demo",
            "1:45 - 2:25: Uncancelled alert -> LTE + GNSS -> 60s Caregiver -> ER Escalation & Ack",
        ],
    )
    add_card(
        s5, 6.65, 4.4, 6.1, 2.3, "Field / Lab Verification Proof",
        [
            "[STATE WHETHER TESTING WAS CONDUCTED IN EASWARI ENGINEERING COLLEGE LAB BENCH OR VOLUNTEER TRIALS, WITH DATE & REFERENCE DEVICES USED.]",
        ],
        fill_color=SOFT_BLUE, title_color=BLUE,
    )
    add_footer(s5, 5)

    # --- SLIDE 6: INTEGRATED SAFETY & FAIL-SAFES ---
    s6 = prs.slides.add_slide(blank)
    set_bg(s6, LIGHT_BG)
    add_header(s6, "Slide 6: Integrated Safety & Fail-Safes", note="Highlight physical hardware, electrical, and firmware safety mechanisms built into the prototype.")
    add_card(
        s6, 0.55, 1.5, 3.85, 5.2, "Physical Guarding",
        [
            "Sealed Wrist Enclosure: PETG housing shields PCB edges & LiPo cell from sweat and impact.",
            "Thermal & Ergonomic Isolation: LiPo bay foam-isolated & vented away from LTE modem.",
            "Skin-Safe Contact: Medical-grade silicone strap and smooth polycarbonate optical lens.",
        ],
    )
    add_card(
        s6, 4.72, 1.5, 3.85, 5.2, "Electrical Protection",
        [
            "LTE Burst Protection: 1000 uF bulk capacitor + TVS diode on VBAT prevents 2A burst MCU brownout.",
            "Battery Safety: MCP73831 constant-current/voltage termination + NTC thermal cut-off at 45 C.",
            "Power Rail Isolation: TPS62743 regulated 3.3V rail isolates MCU & sensors from raw VBAT.",
        ],
    )
    add_card(
        s6, 8.9, 1.5, 3.88, 5.2, "Firmware Fail-Safes",
        [
            "Signal-Quality Gate: Suppresses SpO2/HR alerts when SQI < 65; prompts strap adjustment.",
            "30s Cancel + 60s Escalation: Prevents alarm fatigue while guaranteeing Caregiver -> ER escalation.",
            "Watchdog & Offline Queue: Hardware WDT auto-recovery + 16-packet store-and-forward + SMS fallback + 5% last-gasp GPS.",
        ],
    )
    add_footer(s6, 6)

    # --- MANDATORY SUBMISSION SLIDE: YOUR MAKER JOURNEY ---
    sm = prs.slides.add_slide(blank)
    set_bg(sm, LIGHT_BG)
    add_header(sm, "Your Maker Journey (Mandatory Verification)", badge="MANDATORY SLIDE", note="Raw fabrication, test bench setup & physical hardware proof captured in college lab post-Stage 2.")
    add_card(
        sm, 0.55, 1.5, 3.85, 4.25, "1. Physical Fabrication Photos",
        [
            "[INSERT PHOTO 1: Raw Material / 3D-Printed PETG Wrist Enclosure in college lab]",
            "[INSERT PHOTO 2: Custom Circuit Soldering, Sensor Wiring & Battery Harness]",
        ],
        fill_color=SOFT_YELLOW, title_color=AMBER_TEXT,
    )
    add_card(
        sm, 4.72, 1.5, 3.85, 4.25, "2. Live Test Bench Video (30-60s)",
        [
            "[INSERT UNEDITED 30-60s YOUTUBE / DRIVE LINK HERE]",
            "Test Environment: Easwari Engineering College Lab",
            "Demonstrates: (1) Power-up & I2C init, (2) Live vitals & fall test, (3) Alert dispatch & Dashboard Ack.",
        ],
        fill_color=CARD_BG, title_color=BLUE,
    )
    add_card(
        sm, 8.9, 1.5, 3.88, 4.25, "3. Build Log & Timeline",
        [
            "Team: VK26-IITI-HT-0378 | Easwari Engineering College",
            "M1 Frame Print: [DD/12/2026]",
            "M2 Circuit & Firmware: [DD/12/2026]",
            "M3 Bench & Escalation Test: [DD/12/2026]",
            "Engineering Fixes: [1. Fix applied] | [2. Fix applied]",
        ],
        fill_color=CARD_BG, title_color=TEAL,
    )
    add_card(
        sm, 0.55, 5.9, 12.23, 1.05, "AUTHENTICITY SIGN-OFF [INSERT PHOTO: TEAM IN LAB + COLLEGE ID / DATE CARD]",
        ["\"We confirm that this prototype was physically assembled, wired, and tested by Gopika S & Sneha A at Easwari Engineering College lab post-Stage 2.\""],
        fill_color=NAVY, title_color=RGBColor(56, 189, 248),
    )
    sm.shapes[-1].text_frame.paragraphs[1].font.color.rgb = WHITE
    add_footer(sm, 7)

    # --- SLIDE 7: TECHNICAL OBSTACLES & ITERATIONS ---
    s7 = prs.slides.add_slide(blank)
    set_bg(s7, LIGHT_BG)
    add_header(s7, "Slide 7: Technical Obstacles & Iterations", note="Candidly detail major engineering roadblocks encountered during fabrication and how your team solved them.")
    add_card(
        s7, 0.55, 1.5, 5.95, 5.2, "Major Challenge 1: PPG Motion Artifact & Fit Drift",
        [
            "Obstacle Encountered: Wrist movement and loose strap contact corrupt MAX30102 red/IR PPG waveforms, causing spurious SpO2 drops [ADD OBSERVED LAB EXAMPLE].",
            "Technical Solution Applied: Added LIS3DH 50 Hz accelerometer motion-gating (SpO2 evaluated only when still) + SQI < 65 alert suppression + gentle haptic strap-adjust prompt.",
        ],
        fill_color=CARD_BG, title_color=RGBColor(185, 28, 28),
    )
    add_card(
        s7, 6.8, 1.5, 5.95, 5.2, "Major Challenge 2: LTE 2A Current Burst & Indoor GNSS",
        [
            "Obstacle Encountered: SIMCom A7672S-LASE LTE transmit bursts draw ~2 A peak, risking LiPo sag / MCU reset, while indoor lab roofs block cold GNSS locks [ADD OBSERVED LAB VOLTAGE/TTFF].",
            "Technical Solution Applied: Added 1000 uF bulk capacitor + TVS on raw VBAT rail, kept modem sleeping until alert/heartbeat, and implemented last-known GNSS caching + SMS fallback.",
        ],
        fill_color=CARD_BG, title_color=AMBER_TEXT,
    )
    add_footer(s7, 8)

    # --- SLIDE 8: ROADMAP TO GRAND FINALE ---
    s8 = prs.slides.add_slide(blank)
    set_bg(s8, LIGHT_BG)
    add_header(s8, "Slide 8: Roadmap to Grand Finale", note="Outline engineering work remaining between Stage 3 selection and the Grand Finale demo day.")
    add_card(
        s8, 0.55, 1.5, 3.85, 3.2, "Weeks 1 - 2: Custom PCB",
        [
            "Consolidate breadboard/perfboard wiring into a custom 2-4 layer KiCad PCB with SMD passives and clean DRC.",
            "Validate antenna matching and VBAT burst stability.",
        ],
    )
    add_card(
        s8, 4.72, 1.5, 3.85, 3.2, "Weeks 3 - 4: Industrial Enclosure",
        [
            "Transition from 3D-printed PETG shell to ASA/sealed gasket enclosure targeting IP67 splash protection.",
            "Improve wrist ergonomics and optical lens retention.",
        ],
    )
    add_card(
        s8, 8.9, 1.5, 3.88, 3.2, "Weeks 5 - 6: Endurance & Dry-Run",
        [
            "Run 48-hour continuous battery endurance & 1.2 m 6-face drop tests.",
            "Volunteer false-alarm tuning & live Grand Finale stage rehearsal.",
        ],
    )
    add_card(
        s8, 0.55, 4.95, 12.23, 1.75, "Finale Target Deliverables",
        [
            "Pocket-sized sealed wrist wearable running standalone LTE Cat-1 + GNSS + BLE gateway, paired with live Caregiver & Hospital ER Dashboard demonstrated end-to-end on stage at IIT Indore Finale.",
        ],
        fill_color=SOFT_BLUE, title_color=BLUE,
    )
    add_footer(s8, 9)

    # --- SLIDE 9: SCALABILITY & POST-COMPETITION ---
    s9 = prs.slides.add_slide(blank)
    set_bg(s9, LIGHT_BG)
    add_header(s9, "Slide 9: Scalability & Post-Competition", note="Detail sustainability features, commercial scaling plans, and post-award continuation.")
    add_card(
        s9, 0.55, 1.5, 5.95, 5.2, "Sustainability & Eco-Design",
        [
            "Recyclable Housing & Modular Repair: PETG/ASA enclosure and modular sensor/battery sub-assemblies allow quick component swap without discarding the whole unit.",
            "Energy Optimization: Duty-cycled sensors and sleep-state LTE modem (active only on alert/heartbeat) target >= 48 h runtime on a compact 600 mAh cell.",
            "Non-Diagnostic Safety Positioning: Supports emergency detection and caregiver coordination; avoids diagnostic claims.",
        ],
        fill_color=SOFT_GREEN, title_color=TEAL,
    )
    add_card(
        s9, 6.8, 1.5, 5.95, 5.2, "Post-Competition Commercialization",
        [
            "Target Unit Cost: Prototype BOM ~Rs 9,310 -> Target < Rs 4,500 at 1,000-unit volume via domestic PCB & sensor sourcing.",
            "Regulatory & Data Compliance: Aligned with CDSCO Medical Device Rules 2017 (classification review) and India DPDP Act 2023 (explicit consent & encrypted transit).",
            "IP & Incubation Intent: Evaluate provisional patent on hybrid multi-stage escalation + motion-gated alert flow; pilot with partner elder-care clinics post-Finale.",
        ],
        fill_color=SOFT_BLUE, title_color=BLUE,
    )
    add_footer(s9, 10)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PATH))
    return OUT_PATH


if __name__ == "__main__":
    p = build_deck()
    print(f"Generated Stage 3 PPTX: {p}")
