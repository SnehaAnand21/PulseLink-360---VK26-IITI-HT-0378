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
FRAMES_DIR = PRES_DIR / "video_frames"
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
                ("TEAM ID & TRACK", ["VK26-IITI-HT-0378 • Health Tech", "Stage 3: Functional Prototype & Test Results"]),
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
                    "User Efficiency Impact: End-to-end 30s cancel + 60s escalation verified in backend tests (5/5 pytest pass) vs. 15-60 min unnoticed baseline; physical bench timing next.",
                    "Safety Improvement: Eliminates manual SOS dependence during incapacitation; 30s haptic/buzzer cancel reduces false alarms.",
                    "Economic Gain: Prototype BOM ~Rs 9,310; target < Rs 4,500 at 1,000-unit scale vs. costly clinic-bound RPM kits.",
                ], SOFT_BLUE, BLUE),
            ],
        },
        {
            "kind": "cards",
            "num": 2,
            "title": "Slide 2: Working Hardware & Software Architecture",
            "note": "Hardware CAD, sensor bus, LTE+GNSS modem, fail-safe firmware, and live Caregiver/ER web dashboard.",
            "cards": [
                (0.55, 1.42, 3.85, 2.55, "Mechanical & 3D CAD", [
                    "Enclosure: 3D-printed PETG wrist chassis (44 x 38 x 12 mm target, ~32 g BOM budget).",
                    "Optical Window: Polycarbonate skin interface seating MAX30102 + MAX30205.",
                    f"3D CAD Explorer: {LIVE_BASE}/3d_prototype.html",
                ], CARD_BG, BLUE),
                (4.72, 1.42, 3.85, 2.55, "Electronics & Power", [
                    "MCU: nRF52840 BLE 5 Cortex-M4F (I2C P0.26/P0.27); ESP32 Wi-Fi variant ready.",
                    "Sensors: MAX30102 HR/SpO2 (0x57), MAX30205 Temp (0x48), LIS3DH Accel (0x18).",
                    "LTE + Power: SIMCom A7672S-LASE GNSS, 600 mAh LiPo, MCP73831, TPS62743 + 1000 uF.",
                ], CARD_BG, BLUE),
                (8.9, 1.42, 3.88, 2.55, "Firmware & Live Dashboard", [
                    "Loop: 50 Hz fall + 5s stillness, 1 Hz HR, 10s motion-gated SpO2, 30s Temp.",
                    "Fail-Safes: SQI >= 65 gate, 30s haptic/buzzer cancel, 16-pkt offline ring buffer.",
                    f"Live Dashboard: {LIVE_BASE}/ (60s auto-escalation + CSV).",
                ], CARD_BG, BLUE),
            ],
            "images": [
                (1.35, 4.15, 4.48, 2.52, "frame_breakdown.png", "3D Exploded CAD Frame (0:24): Optical Glass, AMOLED, PETG Frame, Main PCB & 600 mAh LiPo"),
                (7.50, 4.15, 4.48, 2.52, "frame_cancel_window.png", "Explainer Frame (0:38): On-Wrist LIS3DH Motion-Gate & 30s Haptic/Buzzer Cancel Window"),
            ],
        },
        {
            "kind": "cards",
            "num": 3,
            "title": "Slide 3: Test Bench Setup & Methodology",
            "note": "Validation protocol uniting automated backend tests, wearable Edge Twin, and scheduled college lab trials.",
            "cards": [
                (0.55, 1.45, 5.8, 2.50, "Test Rig & Validation Status", [
                    "Environment: 5/5 automated escalation tests pass + Edge Twin live; Easwari Hardware Lab bench run scheduled per docs/BENCH_TEST_PROTOCOL.md.",
                    "Planned Bench Conditions: 24-28 C ambient, n=10 padded-mat drop trials, rest vs. wrist-motion SpO2 gating, and 60s escalation soak.",
                ], CARD_BG, BLUE),
                (0.55, 4.10, 5.8, 2.85, "Measured Parameters & Instrumentation", [
                    "Input Variables: Rest vs. wrist motion, padded-mat fall impacts, LTE 2A burst load, offline network disconnect cycles.",
                    "Output Metrics: HR/SpO2 delta vs. finger oximeter, Temp delta, dispatch latency (s), GNSS TTFF (s), VBAT sag (V).",
                    "Tools: Reference finger oximeter, clinical thermometer, stopwatch, multimeter/scope, tools/serial_bridge.py CSV logger.",
                ], CARD_BG, BLUE),
                (6.6, 1.45, 6.18, 1.45, "Escalation Flow & Bench Capture Plan", [
                    "Serial telemetry bridge and web dashboard logging are ready; real lab bench photos will replace this 3D simulation frame once hardware trials complete.",
                ], SOFT_BLUE, BLUE),
            ],
            "images": [
                (6.95, 3.05, 5.48, 3.08, "frame_er_escalation.png", "3D Explainer Simulation Frame (0:48): Caregiver & Hospital ER Alert Escalation Pipeline (Lab bench photo pending)"),
            ],
        },
        {
            "kind": "table",
            "num": 4,
            "title": "Slide 4: Quantified Test Results",
            "note": "Round 2 design targets compared against verified Stage 3 software/CAD checks and pending physical lab runs.",
            "rows": [
                ["Performance Parameter", "Target Metric (Goal)", "Verified Prototype State", "Ref Delta", "Bench Status"],
                ["Heart Rate (Rest, 1 Hz)", "+/- 3 bpm (SQI >= 65)", "SQI filter + CSV logger ready", "TBD vs. Ref", "Lab Bench Pending"],
                ["SpO2 (Motion-Gated)", "+/- 3% vs. Oximeter", "LIS3DH gate suppresses motion", "TBD vs. Ref", "Lab Bench Pending"],
                ["Body Temperature", "+/- 0.2 C (MAX30205)", "30s I2C polling + threshold", "TBD vs. Ref", "Lab Bench Pending"],
                ["Alert Escalation Flow", "<= 30s cancel -> 60s ER", "30s/60s flow passes 5/5 pytest", "0s logic err", "SW Verified / HW Lab"],
                ["GNSS & Offline Queue", "<= 45s fix | 16-pkt buf", "Last-gasp GPS + queue tested", "TBD Outdoors", "Lab Bench Pending"],
                ["Form Factor & Mass", "<= 44x38x12mm | <=35g", "PETG CAD shell (~32 g BOM est.)", "TBD Scale", "CAD Ready / Print Lab"],
            ],
            "takeaway": "End-to-end alert lifecycle (30s patient cancel, 60s Caregiver-to-ER escalation, idempotent dispatch, CSV export) passes 5/5 automated backend tests; physical Easwari lab oximeter & drop accuracy benchmarking is queued next per docs/BENCH_TEST_PROTOCOL.md.",
        },
        {
            "kind": "cards",
            "num": 5,
            "title": "Slide 5: Working Prototype Demonstration",
            "note": "Highlights of the 63.5s 3D explainer video and live public web prototype (no embedded video inside deck).",
            "cards": [
                (0.55, 1.45, 5.8, 5.45, "Working Video & Live Web Prototype", [
                    "Stage 3 Explainer MP4: PulseLink360_Stage3_Explainer_VK26-IITI-HT-0378.mp4 (01:03.50 H.264 + voiceover; within 2:30 submission cap).",
                    "Submission Note: Video uploaded separately in Stage 3 form (or via Drive/YouTube link); no embedded video in PDF/PPTX.",
                    f"Caregiver & ER Dashboard: {LIVE_BASE}/",
                    f"Wearable Edge Twin Tester: {LIVE_BASE}/simulator.html",
                    f"Interactive 3D CAD Explorer: {LIVE_BASE}/3d_prototype.html",
                ], RGBColor(30, 41, 59), RGBColor(56, 189, 248)),
                (6.65, 1.45, 6.1, 1.95, "Explainer Video Timestamps (0:00 - 1:03)", [
                    "0:00 - 0:15: Unnoticed emergency hook + 12G fall kinematics & red force-ripple",
                    "0:15 - 0:32: 5-layer 3D CAD teardown (Crystal, AMOLED, PETG, PCB, LiPo, Sensors)",
                    "0:32 - 1:03: Motion-gate SQI >= 65 -> 30s cancel -> 60s Caregiver to ER triage",
                ], CARD_BG, BLUE),
                (6.65, 5.58, 6.1, 1.32, "Verification & Test Basis", [
                    "Verified via 5/5 pytest backend suite + live Edge Twin; physical Easwari lab oximeter & fall-mat trials scheduled next.",
                ], SOFT_BLUE, BLUE),
            ],
            "images": [
                (6.65, 3.55, 2.96, 1.665, "frame_fall_ripple.png", "0:09 Fall Impact & Force-Ripple"),
                (9.79, 3.55, 2.96, 1.665, "frame_cancel_window.png", "0:38 Motion-Gate & 30s Cancel"),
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
            "title": "Your Maker Journey (Verification & Build Log)",
            "note": "Software, 3D CAD, Edge Twin & 63.5s explainer complete; physical college lab hardware capture scheduled next.",
            "cards": [
                (0.55, 1.45, 3.85, 2.00, "1. 3D CAD & Electronics", [
                    "PETG chassis & optical window modeled in 3D CAD (3d_prototype.html).",
                    "nRF52840 / ESP32 + MAX30102/30205/LIS3DH + A7672S bus finalized.",
                ], CARD_BG, BLUE),
                (4.72, 1.45, 3.85, 2.00, "2. Explainer Video & Edge Twin", [
                    "63.5s 3D explainer MP4 rendered + live Dashboard & Edge Twin deployed.",
                    "30s cancel, 60s ER escalation & 16-pkt offline buffer pass pytest.",
                ], CARD_BG, BLUE),
                (8.9, 1.45, 3.88, 4.25, "3. Build Log & Milestone Status", [
                    "Team: VK26-IITI-HT-0378 | Easwari Engineering College",
                    "M1 CAD, Firmware & Backend: Complete (5/5 pytest, live Pages UI)",
                    "M2 3D Explainer Video: Complete (63.5s MP4 generated & verified)",
                    "M3 Physical Lab Bench: Scheduled at college hardware lab per BENCH_TEST_PROTOCOL.md",
                    "Key Mitigations: (1) SQI >= 65 motion-gate; (2) 1000 uF VBAT cap + SMS fallback.",
                ], CARD_BG, TEAL),
                (0.55, 5.85, 12.23, 1.10, "LAB CAPTURE & AUTHENTICITY STATUS", [
                    "Code, 3D CAD, live web prototypes & explainer video are verified. Next step: capture raw PETG print, soldered PCB harness, unedited bench clip, and Team-in-Lab + ID/Date card photo during the college lab run.",
                ], SOFT_YELLOW, AMBER_TEXT),
            ],
            "images": [
                (0.875, 3.58, 3.20, 1.80, "frame_breakdown.png", "3D CAD Stack Render (Capture real PETG print)"),
                (5.045, 3.58, 3.20, 1.80, "frame_er_escalation.png", "Explainer Frame 0:48 (Capture lab bench run)"),
            ],
        },
        {
            "kind": "cards",
            "num": 8,
            "title": "Slide 7: Technical Obstacles & Iterations",
            "note": "Candidly detail major engineering roadblocks encountered during design & simulation and how we solved them.",
            "cards": [
                (0.55, 1.5, 5.95, 5.2, "Major Challenge 1: PPG Motion Artifact & Fit Drift", [
                    "Obstacle Encountered: Wrist movement and loose strap contact corrupt MAX30102 red/IR PPG waveforms, causing false SpO2 drops during everyday activity.",
                    "Technical Solution Applied: Added LIS3DH 50 Hz accelerometer motion-gating (SpO2 evaluated after 30s low-motion stability) + SQI < 65 alert suppression + gentle haptic strap-adjust prompt.",
                    "Verification Status: Motion-gate & SQI suppression logic implemented in firmware and validated in the live wearable Edge Twin.",
                ], CARD_BG, RGBColor(185, 28, 28)),
                (6.8, 1.5, 5.95, 5.2, "Major Challenge 2: LTE 2A Current Burst & Indoor GNSS", [
                    "Obstacle Encountered: SIMCom A7672S-LASE LTE transmit bursts draw ~2 A peak, risking LiPo voltage sag / MCU brownout, while indoor roofs attenuate cold GNSS locks.",
                    "Technical Solution Applied: Added 1000 uF low-ESR bulk capacitor + TVS on raw VBAT rail, kept modem sleeping until alert/heartbeat, and implemented 16-packet offline ring buffer + last-known GNSS caching + SMS fallback.",
                    "Verification Status: Offline store-and-forward and idempotent Caregiver->ER dispatch pass 5/5 automated backend tests; physical VBAT trace scheduled next.",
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
                    "Pocket-sized sealed wrist wearable running standalone LTE Cat-1 + GNSS + BLE gateway, paired with live Caregiver & Hospital ER Dashboard demonstrated end-to-end on stage at Grand Finale.",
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
            add_card(slide, 0.55, 5.6, 12.23, 1.2, "Validation Takeaway & Next Lab Benchmark", [sp["takeaway"]], SOFT_BLUE, BLUE)
        else:
            for (l, t, w, h, c_title, lines, fill_c, title_c) in sp["cards"]:
                add_card(slide, l, t, w, h, c_title, lines, fill_color=fill_c, title_color=title_c)
                if fill_c in (NAVY, RGBColor(30, 41, 59)):
                    for para in slide.shapes[-1].text_frame.paragraphs[1:]:
                        para.font.color.rgb = WHITE
            for (l, t, w, h, fname, caption) in sp.get("images", []):
                img_path = FRAMES_DIR / fname
                if img_path.exists():
                    slide.shapes.add_picture(str(img_path), Inches(l), Inches(t), width=Inches(w), height=Inches(h))
                    cap_tb = slide.shapes.add_textbox(Inches(l), Inches(t + h + 0.03), Inches(w), Inches(0.24))
                    cap_tf = cap_tb.text_frame
                    cap_tf.word_wrap = True
                    cp = cap_tf.paragraphs[0]
                    cp.text = caption
                    cp.alignment = PP_ALIGN.CENTER
                    cp.font.size = Pt(8.5)
                    cp.font.color.rgb = TEXT_MUTED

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
            draw_card_pdf(0.55, 5.6, 12.23, 1.2, "Validation Takeaway & Next Lab Benchmark", [sp["takeaway"]], SOFT_BLUE, BLUE)
        else:
            for (l, t, w, h, c_title, lines, fill_c, title_c) in sp["cards"]:
                draw_card_pdf(l, t, w, h, c_title, lines, fill_c, title_c)
            for (l, t, w, h, fname, caption) in sp.get("images", []):
                img_path = FRAMES_DIR / fname
                if img_path.exists():
                    ix = l * 72.0
                    iy = y_top(t, h)
                    iw = w * 72.0
                    ih = h * 72.0
                    c.drawImage(str(img_path), ix, iy, width=iw, height=ih, preserveAspectRatio=True, mask="auto")
                    c.setStrokeColor(_rl_color(BORDER))
                    c.setLineWidth(0.8)
                    c.rect(ix, iy, iw, ih, stroke=1, fill=0)
                    c.setFillColor(_rl_color(TEXT_MUTED))
                    c.setFont("Helvetica", 8.2)
                    c.drawCentredString(ix + iw / 2.0, iy - 11, caption)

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
