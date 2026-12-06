"""Generate editable Stage 3 PowerPoint (.pptx) and matching 16:9 vector PDF (.pdf)."""

from __future__ import annotations

from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
from reportlab.lib import colors as rl_colors
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen import canvas as rl_canvas

PRES_DIR = Path(__file__).resolve().parent.parent / "presentation"
OUT_PPTX = PRES_DIR / "PulseLink360_Stage3_VK26-IITI-HT-0378.pptx"
OUT_PDF = PRES_DIR / "PulseLink360_Stage3_VK26-IITI-HT-0378.pdf"

NAVY = RGBColor(18, 28, 47)
DARK_BG = RGBColor(15, 23, 42)
LIGHT_BG = RGBColor(248, 250, 252)
CARD_BG = RGBColor(255, 255, 255)
SOFT_BLUE = RGBColor(239, 246, 255)
SOFT_YELLOW = RGBColor(254, 249, 195)
SOFT_GREEN = RGBColor(220, 252, 231)
BORDER = RGBColor(203, 213, 225)
BLUE = RGBColor(2, 132, 199)
TEAL = RGBColor(13, 148, 136)
TEXT_DARK = RGBColor(15, 23, 42)
TEXT_MUTED = RGBColor(71, 85, 105)
WHITE = RGBColor(255, 255, 255)
AMBER_TEXT = RGBColor(146, 64, 14)

LIVE_BASE = "https://snehaanand21.github.io/PulseLink-360---VK26-IITI-HT-0378"
REPO_URL = "https://github.com/SnehaAnand21/PulseLink-360---VK26-IITI-HT-0378"


def set_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, title: str, badge: str = "STAGE 3 • VK26-IITI-HT-0378", note: str | None = None) -> None:
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = BLUE
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.25), Inches(9.5), Inches(0.55))
    p = tb.text_frame.paragraphs[0]
    p.text = title
    p.font.size = Pt(26)
    p.font.bold = True
    p.font.color.rgb = TEXT_DARK

    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(10.3), Inches(0.28), Inches(2.5), Inches(0.38))
    pill.fill.solid()
    pill.fill.fore_color.rgb = SOFT_BLUE
    pill.line.color.rgb = BLUE
    pp = pill.text_frame.paragraphs[0]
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
        np = nb.text_frame.paragraphs[0]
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


def slide_specs() -> list[dict]:
    """Structured content shared cleanly by both PPTX and PDF generators."""
    return [
        {
            "kind": "cover",
            "badge": "VISHWAKARMA AWARDS 2026-27  |  STAGE 3 SUBMISSION",
            "title": "PulseLink 360: Functional Prototype & Test Results",
            "subtitle": (
                "Wearable Emergency Response & Remote Patient Monitoring Platform\n"
                "Empirical Field/Lab Testing Data, Hardware Verification & Working Demo Proof"
            ),
            "cards": [
                ("TEAM ID & TRACK", ["VK26-IITI-HT-0378 • Health Tech", "Mentor Institute: IIT Indore", f"Repo: {REPO_URL}"]),
                ("TEAM & LIVE PROTOTYPE", ["Gopika S, Sneha A | Mentor: Sudha S K", "Easwari Engineering College", f"Live UI: {LIVE_BASE}/"]),
            ],
        },
        {
            "kind": "two_col",
            "num": 1,
            "title": "Slide 1: Problem & Value Proposition",
            "note": "2-minute recap of the core problem and validated end-user transformation.",
            "cards": [
                (0.55, 1.5, 5.95, 5.2, "Verified Pain Point", [
                    "Problem Statement: Elderly and post-discharge patients living alone cannot always call for help when vitals turn abnormal or a fall occurs. Responders arrive late without location or medical context.",
                    "Target User Segment: Elderly (60+) & post-discharge cardiac/respiratory patients in urban & semi-urban India, caregivers, and emergency teams.",
                    "\"Before\" State Baseline: 15-60 min assumed unnoticed window (planning assumption); manual paper vitals logs; verbal address/history delays on 112 calls.",
                ], CARD_BG, RGBColor(185, 28, 28)),
                (6.8, 1.5, 5.95, 5.2, "Validated \"After\" Transformation", [
                    "Proposed Prototype Value: Wrist wearable auto-detects abnormal HR/SpO2/temp or falls and escalates Patient (30s cancel) -> Caregiver (60s ack) -> ER Team with live GNSS & health profile.",
                    "User Efficiency Impact: Target <= 30 s alert dispatch vs. 15-60 min unnoticed baseline [INSERT MEASURED LAB LATENCY].",
                    "Safety Improvement: Eliminates manual SOS dependence during incapacitation; 30s haptic/buzzer cancel reduces false alarms.",
                    "Economic Gain: Prototype BOM ~Rs 9,310; target < Rs 4,500 at 1,000-unit scale vs. costly clinic-bound RPM kits.",
                ], SOFT_BLUE, BLUE),
            ],
        },
        {
            "kind": "cards",
            "num": 2,
            "title": "Slide 2: Working Hardware & Software Architecture",
            "note": "Physical hardware subsystems, sensors, modem, firmware, and live dashboard integrated into the prototype.",
            "cards": [
                (0.55, 1.5, 3.85, 5.2, "Mechanical & 3D CAD", [
                    "Structural Frame: 3D-printed PETG wrist enclosure (target <= 44 x 38 x 12 mm).",
                    "Sensor Interface: Bottom optical polycarbonate window for MAX30102 + skin-contact MAX30205.",
                    f"3D CAD Explorer: {LIVE_BASE}/3d_prototype.html | [INSERT MEASURED WEIGHT g].",
                ], CARD_BG, BLUE),
                (4.72, 1.5, 3.85, 5.2, "Electronics & Power", [
                    "Primary MCU: Nordic nRF52840 BLE 5 Cortex-M4F (I2C SDA P0.26 / SCL P0.27); ESP32 Wi-Fi firmware variant ready.",
                    "Sensors Array: MAX30102 HR/SpO2 (0x57), MAX30205 Temp (0x48), LIS3DH 3-axis Accel (0x18).",
                    "Connectivity & Power: SIMCom A7672S-LASE LTE Cat-1 + GNSS (UART P0.06/P0.08); 600 mAh LiPo + MCP73831 + TPS62743 + 1000 uF cap.",
                ], CARD_BG, BLUE),
                (8.9, 1.5, 3.88, 5.2, "Firmware & Live Dashboard", [
                    "Sampling Loop: 50 Hz LIS3DH fall + 5s stillness; 1 Hz HR; 10s motion-gated SpO2; 30s Temp.",
                    "Rule Engine: SQI gating (SQI >= 65), 30s haptic (P0.13) + buzzer (P0.14) cancel window, 16-packet offline queue.",
                    f"Caregiver/ER Dashboard: {LIVE_BASE}/ (60s auto-escalation + CSV export).",
                ], CARD_BG, BLUE),
            ],
        },
        {
            "kind": "cards",
            "num": 3,
            "title": "Slide 3: Test Bench Setup & Methodology",
            "note": "Explain how you conducted physical field or lab testing (no simulations!).",
            "cards": [
                (0.55, 1.5, 5.8, 2.35, "Test Rig & Environment", [
                    "Testing Location: Easwari Engineering College Hardware Lab [CONFIRM ROOM & TEST DATE].",
                    "Test Conditions: [INSERT AMBIENT TEMP C, VOLUNTEER/FALL-MAT TRIALS, CONTINUOUS TEST HOURS].",
                ], CARD_BG, BLUE),
                (0.55, 4.05, 5.8, 2.75, "Measured Parameters", [
                    "Input Variables: Rest vs. wrist motion, padded-mat fall impacts, LTE burst load, network disconnect cycles.",
                    "Output Metrics: HR/SpO2 error vs. reference oximeter, Temp delta, alert latency (s), GNSS TTFF (s), VBAT sag (V).",
                    "Measurement Tools: Commercial finger oximeter, clinical thermometer, stopwatch, multimeter/scope, serial_bridge.py CSV logger.",
                ], CARD_BG, BLUE),
                (6.6, 1.5, 6.18, 5.3, "Lab Test Bench Photo (INSERT REAL PHOTO)", [
                    "[REPLACE THIS BOX WITH HIGH-RESOLUTION PHOTO OF YOUR PHYSICAL TEST BENCH SETUP]",
                    "Include: Assembled PulseLink 360 prototype, reference finger oximeter, laptop showing live Dashboard/Serial CSV, and multimeter.",
                ], SOFT_YELLOW, AMBER_TEXT),
            ],
        },
        {
            "kind": "table",
            "num": 4,
            "title": "Slide 4: Quantified Test Results",
            "note": "Present actual empirical lab data comparing Round 2 target goals against measured prototype results.",
            "rows": [
                ["Performance Parameter", "Target Metric (Goal)", "Measured Test Result", "Variance (%)", "Validation Status"],
                ["Heart Rate Accuracy (Rest)", "+/- 3 bpm (1 Hz)", "[INSERT MEASURED]", "[INSERT %]", "[PASSED / EXCEEDED]"],
                ["SpO2 Accuracy (Still Gate)", "+/- 3% vs. Ref Oximeter", "[INSERT MEASURED]", "[INSERT %]", "[PASSED / EXCEEDED]"],
                ["Body Temperature Accuracy", "+/- 0.2 C", "[INSERT MEASURED]", "[INSERT %]", "[PASSED / EXCEEDED]"],
                ["Alert Dispatch Latency", "<= 30 s", "[INSERT MEASURED s]", "[INSERT %]", "[PASSED / EXCEEDED]"],
                ["GNSS Time-To-First-Fix", "<= 45 s (Outdoors)", "[INSERT MEASURED s]", "[INSERT %]", "[PASSED / EXCEEDED]"],
                ["Assembled Mass & Runtime", "<= 35 g | >= 48 h est.", "[INSERT g | h]", "[INSERT %]", "[PASSED / EXCEEDED]"],
            ],
            "takeaway": "[INSERT 1-2 SENTENCES SUMMARIZING WHAT YOUR EMPIRICAL BENCH RESULTS PROVE ABOUT REAL-WORLD FEASIBILITY & RELIABILITY.]",
        },
        {
            "kind": "cards",
            "num": 5,
            "title": "Slide 5: Working Prototype Demonstration",
            "note": "Highlight key operational features shown in your submitted max 2m 30s working prototype video.",
            "cards": [
                (0.55, 1.5, 5.8, 5.2, "Working Video Demo (Max 2m 30s)", [
                    "[INSERT UNLISTED YOUTUBE / GOOGLE DRIVE HYPERLINK HERE]",
                    "Duration Check: Keep strictly <= 2:30 (recommended 2:15 - 2:25) to satisfy Stage 3 submission form.",
                    f"Live Public Prototype URL: {LIVE_BASE}/",
                    f"Edge Twin Tester: {LIVE_BASE}/simulator.html",
                ], RGBColor(30, 41, 59), RGBColor(56, 189, 248)),
                (6.65, 1.5, 6.1, 2.7, "Video Highlights & Timestamps", [
                    "0:00 - 0:45: Hardware overview, power-up & live vitals vs. reference oximeter",
                    "0:45 - 1:45: Motion-gated SpO2, fall/SOS trigger & 30s false-alarm cancel demo",
                    "1:45 - 2:25: Uncancelled alert -> LTE + GNSS -> 60s Caregiver -> ER Escalation & Ack",
                ], CARD_BG, BLUE),
                (6.65, 4.4, 6.1, 2.3, "Field / Lab Verification Proof", [
                    "[STATE WHETHER TESTING WAS CONDUCTED IN EASWARI ENGINEERING COLLEGE LAB BENCH OR VOLUNTEER TRIALS, WITH DATE & REFERENCE DEVICES USED.]",
                ], SOFT_BLUE, BLUE),
            ],
        },
        {
            "kind": "cards",
            "num": 6,
            "title": "Slide 6: Integrated Safety & Fail-Safes",
            "note": "Highlight physical hardware, electrical, and firmware safety mechanisms built into the prototype.",
            "cards": [
                (0.55, 1.5, 3.85, 5.2, "Physical Guarding", [
                    "Sealed Wrist Enclosure: PETG housing shields PCB edges & LiPo cell from sweat and impact.",
                    "Thermal & Ergonomic Isolation: LiPo bay foam-isolated & vented away from LTE modem.",
                    "Skin-Safe Contact: Medical-grade silicone strap and smooth polycarbonate optical lens.",
                ], CARD_BG, BLUE),
                (4.72, 1.5, 3.85, 5.2, "Electrical Protection", [
                    "LTE Burst Protection: 1000 uF bulk capacitor + TVS diode on VBAT prevents 2A burst MCU brownout.",
                    "Battery Safety: MCP73831 constant-current/voltage termination + NTC thermal cut-off at 45 C.",
                    "Power Rail Isolation: TPS62743 regulated 3.3V rail isolates MCU & sensors from raw VBAT.",
                ], CARD_BG, BLUE),
                (8.9, 1.5, 3.88, 5.2, "Firmware Fail-Safes", [
                    "Signal-Quality Gate: Suppresses SpO2/HR alerts when SQI < 65; prompts strap adjustment.",
                    "30s Cancel + 60s Escalation: Prevents alarm fatigue while guaranteeing Caregiver -> ER escalation.",
                    "Watchdog & Offline Queue: Hardware WDT auto-recovery + 16-packet store-and-forward + SMS fallback + 5% last-gasp GPS.",
                ], CARD_BG, BLUE),
            ],
        },
        {
            "kind": "cards",
            "num": 7,
            "badge": "MANDATORY SLIDE",
            "title": "Your Maker Journey (Mandatory Verification)",
            "note": "Raw fabrication, test bench setup & physical hardware proof captured in college lab post-Stage 2.",
            "cards": [
                (0.55, 1.5, 3.85, 4.25, "1. Physical Fabrication Photos", [
                    "[INSERT PHOTO 1: Raw Material / 3D-Printed PETG Wrist Enclosure in college lab]",
                    "[INSERT PHOTO 2: Custom Circuit Soldering, Sensor Wiring & Battery Harness]",
                ], SOFT_YELLOW, AMBER_TEXT),
                (4.72, 1.5, 3.85, 4.25, "2. Live Test Bench Video (30-60s)", [
                    "[INSERT UNEDITED 30-60s YOUTUBE / DRIVE LINK HERE]",
                    "Test Environment: Easwari Engineering College Lab",
                    "Demonstrates: (1) Power-up & I2C init, (2) Live vitals & fall test, (3) Alert dispatch & Dashboard Ack.",
                ], CARD_BG, BLUE),
                (8.9, 1.5, 3.88, 4.25, "3. Build Log & Timeline", [
                    "Team: VK26-IITI-HT-0378 | Easwari Engineering College",
                    "M1 Frame Print: [DD/12/2026]",
                    "M2 Circuit & Firmware: [DD/12/2026]",
                    "M3 Bench & Escalation Test: [DD/12/2026]",
                    "Engineering Fixes: [1. Fix applied] | [2. Fix applied]",
                ], CARD_BG, TEAL),
                (0.55, 5.9, 12.23, 1.05, "AUTHENTICITY SIGN-OFF [INSERT PHOTO: TEAM IN LAB + COLLEGE ID / DATE CARD]", [
                    "\"We confirm that this prototype was physically assembled, wired, and tested by Gopika S & Sneha A at Easwari Engineering College lab post-Stage 2.\"",
                ], NAVY, RGBColor(56, 189, 248)),
            ],
        },
        {
            "kind": "cards",
            "num": 8,
            "title": "Slide 7: Technical Obstacles & Iterations",
            "note": "Candidly detail major engineering roadblocks encountered during fabrication and how your team solved them.",
            "cards": [
                (0.55, 1.5, 5.95, 5.2, "Major Challenge 1: PPG Motion Artifact & Fit Drift", [
                    "Obstacle Encountered: Wrist movement and loose strap contact corrupt MAX30102 red/IR PPG waveforms, causing spurious SpO2 drops [ADD OBSERVED LAB EXAMPLE].",
                    "Technical Solution Applied: Added LIS3DH 50 Hz accelerometer motion-gating (SpO2 evaluated only when still) + SQI < 65 alert suppression + gentle haptic strap-adjust prompt.",
                ], CARD_BG, RGBColor(185, 28, 28)),
                (6.8, 1.5, 5.95, 5.2, "Major Challenge 2: LTE 2A Current Burst & Indoor GNSS", [
                    "Obstacle Encountered: SIMCom A7672S-LASE LTE transmit bursts draw ~2 A peak, risking LiPo sag / MCU reset, while indoor lab roofs block cold GNSS locks [ADD OBSERVED LAB VOLTAGE/TTFF].",
                    "Technical Solution Applied: Added 1000 uF bulk capacitor + TVS on raw VBAT rail, kept modem sleeping until alert/heartbeat, and implemented last-known GNSS caching + SMS fallback.",
                ], CARD_BG, AMBER_TEXT),
            ],
        },
        {
            "kind": "cards",
            "num": 9,
            "title": "Slide 8: Roadmap to Grand Finale",
            "note": "Outline engineering work remaining between Stage 3 selection and the Grand Finale demo day.",
            "cards": [
                (0.55, 1.5, 3.85, 3.2, "Weeks 1 - 2: Custom PCB", [
                    "Consolidate breadboard/perfboard wiring into a custom 2-4 layer KiCad PCB with SMD passives and clean DRC.",
                    "Validate antenna matching and VBAT burst stability.",
                ], CARD_BG, BLUE),
                (4.72, 1.5, 3.85, 3.2, "Weeks 3 - 4: Industrial Enclosure", [
                    "Transition from 3D-printed PETG shell to ASA/sealed gasket enclosure targeting IP67 splash protection.",
                    "Improve wrist ergonomics and optical lens retention.",
                ], CARD_BG, BLUE),
                (8.9, 1.5, 3.88, 3.2, "Weeks 5 - 6: Endurance & Dry-Run", [
                    "Run 48-hour continuous battery endurance & 1.2 m 6-face drop tests.",
                    "Volunteer false-alarm tuning & live Grand Finale stage rehearsal.",
                ], CARD_BG, BLUE),
                (0.55, 4.95, 12.23, 1.75, "Finale Target Deliverables", [
                    "Pocket-sized sealed wrist wearable running standalone LTE Cat-1 + GNSS + BLE gateway, paired with live Caregiver & Hospital ER Dashboard demonstrated end-to-end on stage at IIT Indore Finale.",
                ], SOFT_BLUE, BLUE),
            ],
        },
        {
            "kind": "cards",
            "num": 10,
            "title": "Slide 9: Scalability & Post-Competition",
            "note": "Detail sustainability features, commercial scaling plans, and post-award continuation.",
            "cards": [
                (0.55, 1.5, 5.95, 5.2, "Sustainability & Eco-Design", [
                    "Recyclable Housing & Modular Repair: PETG/ASA enclosure and modular sensor/battery sub-assemblies allow quick component swap without discarding the whole unit.",
                    "Energy Optimization: Duty-cycled sensors and sleep-state LTE modem (active only on alert/heartbeat) target >= 48 h runtime on a compact 600 mAh cell.",
                    "Non-Diagnostic Safety Positioning: Supports emergency detection and caregiver coordination; avoids diagnostic claims.",
                ], SOFT_GREEN, TEAL),
                (6.8, 1.5, 5.95, 5.2, "Post-Competition Commercialization", [
                    "Target Unit Cost: Prototype BOM ~Rs 9,310 -> Target < Rs 4,500 at 1,000-unit volume via domestic PCB & sensor sourcing.",
                    "Regulatory & Data Compliance: Aligned with CDSCO Medical Device Rules 2017 (classification review) and India DPDP Act 2023 (explicit consent & encrypted transit).",
                    "IP & Incubation Intent: Evaluate provisional patent on hybrid multi-stage escalation + motion-gated alert flow; pilot with partner elder-care clinics post-Finale.",
                ], SOFT_BLUE, BLUE),
            ],
        },
    ]


def build_pptx(specs: list[dict]) -> Path:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    for sp in specs:
        slide = prs.slides.add_slide(blank)
        if sp["kind"] == "cover":
            set_bg(slide, DARK_BG)
            top_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.1))
            top_bar.fill.solid()
            top_bar.fill.fore_color.rgb = BLUE
            top_bar.line.fill.background()

            tag = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(3.8), Inches(1.25), Inches(5.73), Inches(0.42))
            tag.fill.solid()
            tag.fill.fore_color.rgb = RGBColor(20, 45, 72)
            tag.line.color.rgb = BLUE
            tp = tag.text_frame.paragraphs[0]
            tp.text = sp["badge"]
            tp.alignment = PP_ALIGN.CENTER
            tp.font.size = Pt(11.5)
            tp.font.bold = True
            tp.font.color.rgb = RGBColor(56, 189, 248)

            tb = slide.shapes.add_textbox(Inches(0.9), Inches(1.95), Inches(11.53), Inches(1.9))
            tf = tb.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.text = sp["title"]
            p.alignment = PP_ALIGN.CENTER
            p.font.size = Pt(36)
            p.font.bold = True
            p.font.color.rgb = WHITE

            p2 = tf.add_paragraph()
            p2.text = sp["subtitle"]
            p2.alignment = PP_ALIGN.CENTER
            p2.font.size = Pt(15)
            p2.font.color.rgb = RGBColor(148, 163, 184)
            p2.space_before = Pt(12)

            c1, c2 = sp["cards"]
            add_card(slide, 0.85, 4.35, 5.6, 1.8, c1[0], c1[1], fill_color=RGBColor(26, 36, 56), title_color=RGBColor(148, 163, 184))
            add_card(slide, 6.88, 4.35, 5.6, 1.8, c2[0], c2[1], fill_color=RGBColor(26, 36, 56), title_color=RGBColor(56, 189, 248))
            for idx in (len(slide.shapes) - 2, len(slide.shapes) - 1):
                for para in slide.shapes[idx].text_frame.paragraphs[1:]:
                    para.font.color.rgb = WHITE
            continue

        set_bg(slide, LIGHT_BG)
        add_header(slide, sp["title"], badge=sp.get("badge", "STAGE 3 • VK26-IITI-HT-0378"), note=sp.get("note"))

        if sp["kind"] == "table":
            rows_data = sp["rows"]
            tbl_shape = slide.shapes.add_table(len(rows_data), 5, Inches(0.55), Inches(1.5), Inches(12.23), Inches(3.9))
            tbl = tbl_shape.table
            for i, w in enumerate([Inches(3.2), Inches(2.6), Inches(2.5), Inches(1.7), Inches(2.23)]):
                tbl.columns[i].width = w
            for r_idx, row in enumerate(rows_data):
                for c_idx, val in enumerate(row):
                    cell = tbl.cell(r_idx, c_idx)
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = NAVY if r_idx == 0 else (WHITE if r_idx % 2 == 1 else RGBColor(241, 245, 249))
                    p = cell.text_frame.paragraphs[0]
                    p.text = val
                    p.font.size = Pt(12 if r_idx > 0 else 12.5)
                    p.font.bold = (r_idx == 0)
                    p.font.color.rgb = WHITE if r_idx == 0 else TEXT_DARK
            add_card(slide, 0.55, 5.6, 12.23, 1.2, "Data Key Takeaway (Populate After Bench Testing)", [sp["takeaway"]], SOFT_BLUE, BLUE)
        else:
            for (l, t, w, h, c_title, lines, fill_c, title_c) in sp["cards"]:
                add_card(slide, l, t, w, h, c_title, lines, fill_color=fill_c, title_color=title_c)
                if fill_c in (NAVY, RGBColor(30, 41, 59)):
                    for para in slide.shapes[-1].text_frame.paragraphs[1:]:
                        para.font.color.rgb = WHITE

        add_footer(slide, sp["num"])

    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX))
    return OUT_PPTX


def _rl_color(c: RGBColor) -> rl_colors.Color:
    return rl_colors.Color(c[0] / 255.0, c[1] / 255.0, c[2] / 255.0)


def build_pdf(specs: list[dict]) -> Path:
    """Render an identical 16:9 widescreen vector PDF alongside the PPTX."""
    W = 13.333 * 72.0
    H = 7.5 * 72.0
    c = rl_canvas.Canvas(str(OUT_PDF), pagesize=(W, H))

    def y_top(inches_top: float, inches_h: float = 0.0) -> float:
        return H - (inches_top + inches_h) * 72.0

    def draw_card_pdf(l: float, t: float, w: float, h: float, title: str, lines: list[str], fill_c: RGBColor, title_c: RGBColor) -> None:
        x = l * 72.0
        y = y_top(t, h)
        pw = w * 72.0
        ph = h * 72.0
        c.setFillColor(_rl_color(fill_c))
        c.setStrokeColor(_rl_color(BORDER))
        c.setLineWidth(0.8)
        c.roundRect(x, y, pw, ph, 8, stroke=1, fill=1)

        dark_card = fill_c in (NAVY, RGBColor(30, 41, 59), RGBColor(26, 36, 56))
        c.setFillColor(_rl_color(title_c))
        c.setFont("Helvetica-Bold", 13.5)
        cy = y + ph - 22
        c.drawString(x + 14, cy, title)
        cy -= 18

        c.setFillColor(rl_colors.white if dark_card else _rl_color(TEXT_DARK))
        c.setFont("Helvetica", 10.8)
        max_w = pw - 28
        for item in lines:
            wrapped = simpleSplit(f"• {item}", "Helvetica", 10.8, max_w)
            fixed_lines: list[str] = []
            for wl in wrapped:
                if c.stringWidth(wl, "Helvetica", 10.8) <= max_w:
                    fixed_lines.append(wl)
                else:
                    cur = ""
                    for ch in wl:
                        if c.stringWidth(cur + ch, "Helvetica", 10.8) <= max_w:
                            cur += ch
                        else:
                            fixed_lines.append(cur)
                            cur = ch
                    if cur:
                        fixed_lines.append(cur)
            for wl in fixed_lines:
                if cy < y + 10:
                    break
                c.drawString(x + 14, cy, wl)
                cy -= 14
            cy -= 4

    for sp in specs:
        if sp["kind"] == "cover":
            c.setFillColor(_rl_color(DARK_BG))
            c.rect(0, 0, W, H, stroke=0, fill=1)
            c.setFillColor(_rl_color(BLUE))
            c.rect(0, H - 7, W, 7, stroke=0, fill=1)

            c.setFillColor(_rl_color(RGBColor(20, 45, 72)))
            c.setStrokeColor(_rl_color(BLUE))
            c.roundRect(3.8 * 72, y_top(1.25, 0.42), 5.73 * 72, 0.42 * 72, 6, stroke=1, fill=1)
            c.setFillColor(_rl_color(RGBColor(56, 189, 248)))
            c.setFont("Helvetica-Bold", 10.5)
            c.drawCentredString(W / 2, y_top(1.52), sp["badge"])

            c.setFillColor(rl_colors.white)
            c.setFont("Helvetica-Bold", 30)
            c.drawCentredString(W / 2, y_top(2.35), sp["title"])

            c.setFillColor(_rl_color(RGBColor(148, 163, 184)))
            c.setFont("Helvetica", 13.5)
            for idx, subline in enumerate(sp["subtitle"].split("\n")):
                c.drawCentredString(W / 2, y_top(2.9 + idx * 0.32), subline)

            c1, c2 = sp["cards"]
            draw_card_pdf(0.85, 4.35, 5.6, 1.85, c1[0], c1[1], RGBColor(26, 36, 56), RGBColor(148, 163, 184))
            draw_card_pdf(6.88, 4.35, 5.6, 1.85, c2[0], c2[1], RGBColor(26, 36, 56), RGBColor(56, 189, 248))
            c.showPage()
            continue

        c.setFillColor(_rl_color(LIGHT_BG))
        c.rect(0, 0, W, H, stroke=0, fill=1)
        c.setFillColor(_rl_color(BLUE))
        c.rect(0, H - 6, W, 6, stroke=0, fill=1)

        c.setFillColor(_rl_color(TEXT_DARK))
        c.setFont("Helvetica-Bold", 22)
        c.drawString(0.55 * 72, y_top(0.58), sp["title"])

        c.setFillColor(_rl_color(SOFT_BLUE))
        c.setStrokeColor(_rl_color(BLUE))
        c.roundRect(10.3 * 72, y_top(0.28, 0.36), 2.5 * 72, 0.36 * 72, 6, stroke=1, fill=1)
        c.setFillColor(_rl_color(BLUE))
        c.setFont("Helvetica-Bold", 9.5)
        c.drawCentredString(11.55 * 72, y_top(0.51), sp.get("badge", "STAGE 3 • VK26-IITI-HT-0378"))

        if sp.get("note"):
            c.setFillColor(_rl_color(SOFT_YELLOW))
            c.setStrokeColor(_rl_color(RGBColor(250, 204, 21)))
            c.roundRect(0.55 * 72, y_top(0.88, 0.38), 12.23 * 72, 0.38 * 72, 5, stroke=1, fill=1)
            c.setFillColor(_rl_color(AMBER_TEXT))
            c.setFont("Helvetica", 10)
            c.drawString(0.7 * 72, y_top(1.12), f"Instructions / Note: {sp['note']}")

        if sp["kind"] == "table":
            col_ws = [3.2 * 72, 2.6 * 72, 2.5 * 72, 1.7 * 72, 2.23 * 72]
            row_h = 0.54 * 72
            x0 = 0.55 * 72
            for r_idx, row in enumerate(sp["rows"]):
                y = y_top(1.5 + r_idx * 0.54, 0.54)
                cx_pos = x0
                for c_idx, val in enumerate(row):
                    cw = col_ws[c_idx]
                    c.setFillColor(_rl_color(NAVY if r_idx == 0 else (WHITE if r_idx % 2 == 1 else RGBColor(241, 245, 249))))
                    c.setStrokeColor(_rl_color(BORDER))
                    c.rect(cx_pos, y, cw, row_h, stroke=1, fill=1)
                    c.setFillColor(rl_colors.white if r_idx == 0 else _rl_color(TEXT_DARK))
                    c.setFont("Helvetica-Bold" if r_idx == 0 else "Helvetica", 10.5)
                    c.drawString(cx_pos + 8, y + row_h / 2 - 4, val)
                    cx_pos += cw
            draw_card_pdf(0.55, 5.6, 12.23, 1.2, "Data Key Takeaway (Populate After Bench Testing)", [sp["takeaway"]], SOFT_BLUE, BLUE)
        else:
            for (l, t, w, h, c_title, lines, fill_c, title_c) in sp["cards"]:
                draw_card_pdf(l, t, w, h, c_title, lines, fill_c, title_c)

        c.setFillColor(_rl_color(TEXT_MUTED))
        c.setFont("Helvetica", 9)
        c.drawString(
            0.55 * 72,
            y_top(7.24),
            f"PulseLink 360  |  Vishwakarma Awards 2026-27 Stage 3  |  Team ID: VK26-IITI-HT-0378  |  Easwari Engineering College  |  Slide {sp['num']}",
        )
        c.showPage()

    c.save()
    return OUT_PDF


def build_deck() -> tuple[Path, Path]:
    specs = slide_specs()
    return build_pptx(specs), build_pdf(specs)


if __name__ == "__main__":
    pptx_path, pdf_path = build_deck()
    print(f"Generated PPTX: {pptx_path} ({pptx_path.stat().st_size} bytes)")
    print(f"Generated PDF : {pdf_path} ({pdf_path.stat().st_size} bytes)")
