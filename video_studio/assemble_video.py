"""Assemble Part 1 (Hook+Twist), Part 2 (/breakdown 3D Teardown), Part 3 (Mechanism+Escalation+Payoff), and mixed audio."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
STUDIO = ROOT / "video_studio"
FFMPEG = str(ROOT / ".agents" / "kit" / "bin" / "ffmpeg.exe")

PART1 = STUDIO / "pulselink_explainer" / "part1.mp4"
PART2_RAW = STUDIO / "breakdown_pulselink" / "pulselink.breakdown.mp4"
PART2_COMP = STUDIO / "part2_breakdown_720p.mp4"
PART3 = STUDIO / "pulselink_explainer" / "part3.mp4"
AUDIO_WAV = STUDIO / "audio" / "mixed_audio.wav"
OUT_FINAL = ROOT / "presentation" / "PulseLink360_Stage3_Explainer_VK26-IITI-HT-0378.mp4"


def make_breakdown_backdrop(out_png: Path) -> None:
    """Create 1280x720 studio backdrop with right-hand Stage 2 target spec panel."""
    img = Image.new("RGB", (1280, 720), (8, 13, 24))
    draw = ImageDraw.Draw(img)

    # Subtle header + divider
    draw.rectangle([480, 42, 1236, 560], fill=(15, 23, 42), outline=(35, 51, 80), width=2)
    f_tag = ImageFont.load_default(size=15)
    f_head = ImageFont.load_default(size=28)
    f_sub = ImageFont.load_default(size=18)
    f_body = ImageFont.load_default(size=16)
    f_foot = ImageFont.load_default(size=13)

    draw.text((512, 66), "STAGE 2 HARDWARE ARCHITECTURE • VK26-IITI-HT-0378", fill=(56, 189, 248), font=f_tag)
    draw.text((512, 92), "PulseLink 360 Wrist Wearable", fill=(248, 250, 252), font=f_head)

    specs = [
        ("Core MCU", "Nordic nRF52840 BLE 5 (Cortex-M4F)"),
        ("Vitals Sensors", "MAX30102 (HR/SpO2) + MAX30205 (Temp ±0.2°C)"),
        ("Fall Detection", "LIS3DH 50 Hz 3-axis accel + stillness logic"),
        ("Cellular + GNSS", "SIMCom A7672S-LASE LTE Cat-1 + built-in GPS"),
        ("Power & Safety", "600 mAh LiPo + MCP73831 + TPS62743 + 1000 uF cap"),
        ("Design Targets", "<= 35 g • 44x38x12 mm • >= 48 h • <= 30 s alert"),
    ]
    for i, (k, v) in enumerate(specs):
        y = 152 + i * 64
        draw.rounded_rectangle([512, y, 1204, y + 52], radius=8, fill=(11, 18, 32), outline=(30, 41, 59), width=1)
        draw.text((528, y + 7), k.upper(), fill=(56, 189, 248), font=f_tag)
        draw.text((528, y + 26), v, fill=(226, 232, 240), font=f_body)

    draw.text(
        (512, 686),
        "Illustrative 3D breakdown of Stage-2 design targets; not empirical lab test results.",
        fill=(148, 163, 184),
        font=f_foot,
    )
    img.save(str(out_png))


def write_part2_ass(ass_path: Path) -> None:
    """Create ASS subtitles for the 14.92s -> 31.79s breakdown segment (shifted to 0..16.87s)."""
    caps = json.loads((STUDIO / "captions.generated.json").read_text(encoding="utf-8"))
    t_start = 14.92
    t_end = 31.79
    seg_caps = [c for c in caps if t_start - 0.1 <= c[0] < t_end]

    def fmt_t(sec: float) -> str:
        sec = max(0.0, sec)
        h = int(sec // 3600)
        m = int((sec % 3600) // 60)
        s = sec % 60
        return f"{h}:{m:02d}:{s:05.2f}"

    lines = [
        "[Script Info]",
        "ScriptType: v4.00+",
        "PlayResX: 1280",
        "PlayResY: 720",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: Cap,Arial,40,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,2.5,1.5,2,460,40,48,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    for idx, c in enumerate(seg_caps):
        s = c[0] - t_start
        e = (seg_caps[idx + 1][0] - t_start) if idx + 1 < len(seg_caps) else (t_end - t_start - 0.1)
        lines.append(f"Dialogue: 0,{fmt_t(s)},{fmt_t(e)},Cap,,0,0,0,,{c[1]}")
    ass_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    bg_png = STUDIO / "breakdown_backdrop.png"
    ass_path = STUDIO / "part2_caps.ass"
    make_breakdown_backdrop(bg_png)
    write_part2_ass(ass_path)

    # Composite 1080x1920 breakdown onto left side of 1280x720 backdrop + burn synced captions
    ass_escaped = str(ass_path).replace("\\", "/").replace(":", "\\:")
    subprocess.run(
        [
            FFMPEG, "-y", "-v", "error",
            "-loop", "1", "-i", str(bg_png),
            "-i", str(PART2_RAW),
            "-filter_complex",
            f"[1:v]scale=405:720:flags=lanczos[bd];[0:v][bd]overlay=36:0:shortest=1,ass='{ass_escaped}'[out]",
            "-map", "[out]",
            "-t", "16.87",
            "-r", "24", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
            str(PART2_COMP),
        ],
        check=True,
    )

    concat_txt = STUDIO / "video_concat.txt"
    concat_txt.write_text(
        f"file '{PART1.as_posix()}'\n"
        f"file '{PART2_COMP.as_posix()}'\n"
        f"file '{PART3.as_posix()}'\n",
        encoding="utf-8",
    )

    silent_full = STUDIO / "silent_full.mp4"
    subprocess.run(
        [
            FFMPEG, "-y", "-v", "error",
            "-f", "concat", "-safe", "0", "-i", str(concat_txt),
            "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
            str(silent_full),
        ],
        check=True,
    )

    subprocess.run(
        [
            FFMPEG, "-y", "-v", "error",
            "-i", str(silent_full),
            "-i", str(AUDIO_WAV),
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy",
            "-c:a", "aac", "-b:a", "192k",
            "-shortest",
            str(OUT_FINAL),
        ],
        check=True,
    )
    print(f"Final video ready: {OUT_FINAL} ({OUT_FINAL.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
