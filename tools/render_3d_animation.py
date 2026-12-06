"""Render a 15-second 3D CAD exploded-view & signal-flow MP4 animation for PulseLink 360."""

from __future__ import annotations

import math
import subprocess
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT_MP4 = Path(__file__).resolve().parent.parent / "presentation" / "pulselink360_3d_architecture.mp4"
WIDTH, HEIGHT = 1280, 720
FPS = 30
DURATION_S = 15
TOTAL_FRAMES = FPS * DURATION_S


def rot_point(x: float, y: float, z: float, yaw: float, pitch: float) -> tuple[float, float, float]:
    cy, sy = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    x1 = x * cy - z * sy
    z1 = x * sy + z * cy
    y2 = y * cp - z1 * sp
    z2 = y * sp + z1 * cp
    return x1, y2, z2


def project(pt: tuple[float, float, float], scale: float, cx: float, cy: float) -> tuple[float, float, float]:
    fov = 560.0
    k = fov / (fov + pt[2] + 240.0)
    return cx + pt[0] * scale * k, cy - pt[1] * scale * k, pt[2]


def make_box(
    cx: float, cy: float, cz: float,
    sx: float, sy: float, sz: float,
    top_col: tuple[int, int, int],
    side_col: tuple[int, int, int],
    dark_col: tuple[int, int, int],
    yaw: float, pitch: float,
    label: str | None = None,
):
    hx, hy, hz = sx / 2, sy / 2, sz / 2
    verts = [
        (cx - hx, cy - hy, cz - hz), (cx + hx, cy - hy, cz - hz),
        (cx + hx, cy + hy, cz - hz), (cx - hx, cy + hy, cz - hz),
        (cx - hx, cy - hy, cz + hz), (cx + hx, cy - hy, cz + hz),
        (cx + hx, cy + hy, cz + hz), (cx - hx, cy + hy, cz + hz),
    ]
    defs = [
        ([3, 2, 6, 7], top_col, label),
        ([0, 1, 5, 4], dark_col, None),
        ([4, 5, 6, 7], side_col, None),
        ([0, 1, 2, 3], dark_col, None),
        ([1, 2, 6, 5], side_col, None),
        ([0, 3, 7, 4], dark_col, None),
    ]
    faces = []
    for idx, col, lbl in defs:
        pts = [rot_point(*verts[i], yaw, pitch) for i in idx]
        avg_z = sum(p[2] for p in pts) / 4.0
        faces.append((avg_z, pts, col, lbl))
    return faces


def render_video() -> Path:
    OUT_MP4.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ffmpeg_exe, "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{WIDTH}x{HEIGHT}", "-pix_fmt", "rgb24",
        "-r", str(FPS), "-i", "-",
        "-an", "-vcodec", "libx264", "-pix_fmt", "yuv420p",
        "-crf", "20", str(OUT_MP4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    font_title = ImageFont.load_default(size=26)
    font_sub = ImageFont.load_default(size=16)
    font_lbl = ImageFont.load_default(size=14)

    for frame_idx in range(TOTAL_FRAMES):
        t = frame_idx / FPS
        yaw = 0.55 + t * 0.42
        pitch = 0.42

        # Smooth explode curve: assembled (0-2.5s) -> exploded (4-10s) -> reassemble (11.5-15s)
        if t < 2.5:
            ex = 0.0
        elif t < 4.5:
            ex = 0.5 - 0.5 * math.cos(math.pi * (t - 2.5) / 2.0)
        elif t < 10.5:
            ex = 1.0
        elif t < 12.5:
            ex = 0.5 + 0.5 * math.cos(math.pi * (t - 10.5) / 2.0)
        else:
            ex = 0.0

        img = Image.new("RGB", (WIDTH, HEIGHT), (10, 18, 34))
        draw = ImageDraw.Draw(img)

        # Header
        draw.rectangle([0, 0, WIDTH, 66], fill=(16, 28, 48))
        draw.text((32, 12), "PulseLink 360 — 3D CAD Exploded Architecture", fill=(240, 246, 255), font=font_title)
        draw.text((32, 42), "VK26-IITI-HT-0378 • Health Tech • Concept CAD Visualization (Not Lab Footage)", fill=(148, 163, 184), font=font_sub)

        gap = ex * 40.0
        scale = 2.65
        cx, cy = WIDTH * 0.46, HEIGHT * 0.53

        faces = []
        # Silicone strap wings
        faces += make_box(-78, -gap * 1.4 - 14, 0, 72, 4, 34, (51, 65, 85), (30, 41, 59), (15, 23, 42), yaw, pitch)
        faces += make_box(78, -gap * 1.4 - 14, 0, 72, 4, 34, (51, 65, 85), (30, 41, 59), (15, 23, 42), yaw, pitch)

        # Layer 4: Bottom Case + PC Lens
        y_bot = -gap * 1.35 - 12
        faces += make_box(0, y_bot, 0, 88, 8, 76, (30, 58, 95), (23, 37, 84), (15, 23, 42), yaw, pitch, "Bottom Case + PC Optical Lens")
        faces += make_box(0, y_bot - 4.5, 0, 26, 2, 26, (56, 189, 248), (2, 132, 199), (3, 105, 161), yaw, pitch)

        # Layer 3: LiPo
        y_bat = -gap * 0.45 - 2
        faces += make_box(0, y_bat, 0, 62, 10, 50, (245, 158, 11), (217, 119, 6), (146, 64, 14), yaw, pitch, "600 mAh LiPo")

        # Layer 2: Main PCB + ICs
        y_pcb = gap * 0.45 + 6
        faces += make_box(0, y_pcb, 0, 78, 4, 66, (5, 150, 105), (4, 120, 87), (6, 78, 59), yaw, pitch, "Main PCB")
        faces += make_box(-16, y_pcb + 4, -8, 22, 4, 22, (30, 41, 59), (15, 23, 42), (2, 6, 23), yaw, pitch, "nRF52840")
        faces += make_box(18, y_pcb + 4.5, 4, 26, 5, 24, (220, 38, 38), (153, 27, 27), (127, 29, 29), yaw, pitch, "A7672S LTE")
        faces += make_box(-18, y_pcb + 3.5, 18, 12, 3, 10, (2, 132, 199), (3, 105, 161), (12, 74, 110), yaw, pitch)
        faces += make_box(2, y_pcb + 3.5, 18, 10, 3, 10, (14, 165, 233), (2, 132, 199), (12, 74, 110), yaw, pitch)

        # Layer 1: Top Cover + SOS
        y_top = gap * 1.45 + 16
        faces += make_box(0, y_top, 0, 88, 10, 76, (29, 78, 216), (30, 64, 175), (23, 37, 84), yaw, pitch, "PETG Top Shell")
        faces += make_box(32, y_top + 6, -20, 14, 5, 14, (239, 68, 68), (185, 28, 28), (127, 29, 29), yaw, pitch, "SOS")

        faces.sort(key=lambda f: f[0], reverse=True)
        for _, pts, col, lbl in faces:
            poly = [project(p, scale, cx, cy)[:2] for p in pts]
            draw.polygon(poly, fill=col, outline=(200, 220, 245))
            if lbl and ex > 0.35:
                lx = sum(p[0] for p in poly) / 4.0
                ly = sum(p[1] for p in poly) / 4.0
                draw.text((lx - len(lbl) * 3.5, ly - 7), lbl, fill=(255, 255, 255), font=font_lbl)

        # Right-side callout panel
        draw.rounded_rectangle([880, 96, 1248, 635], radius=14, fill=(18, 28, 47), outline=(35, 51, 80), width=2)
        draw.text((902, 116), "LAYER STACK & FLOW", fill=(56, 189, 248), font=font_sub)
        callouts = [
            ("1. PETG/ASA Top Cover", "Side SOS (P0.11) + Buzzer (P0.14)", (125, 211, 252)),
            ("2. Main Carrier PCB", "nRF52840 + MAX30102/30205 + LIS3DH", (52, 211, 153)),
            ("3. LTE + GNSS Modem", "SIMCom A7672S + 1000 uF VBAT cap", (248, 113, 113)),
            ("4. 600 mAh LiPo + NTC", "MCP73831 charger + TPS62743 3.3V", (251, 191, 36)),
            ("5. Bottom PC Lens", "660/880 nm optical sensor window", (192, 132, 252)),
        ]
        for idx, (head, desc, col) in enumerate(callouts):
            y0 = 158 + idx * 78
            draw.text((902, y0), head, fill=col, font=font_sub)
            draw.text((902, y0 + 22), desc, fill=(203, 213, 225), font=font_lbl)

        # Animated escalation phase badge during reassembly (t >= 11.5s)
        if t >= 11.5:
            phase = (t - 11.5) * 1.5 % 1.0
            rad = int(30 + phase * 110)
            px, py, _ = project(rot_point(18, y_top + 6, 4, yaw, pitch), scale, cx, cy)
            draw.ellipse([px - rad, py - rad, px + rad, py + rad], outline=(239, 68, 68), width=4)
            draw.rounded_rectangle([902, 560, 1226, 612], radius=8, fill=(127, 29, 29), outline=(239, 68, 68))
            draw.text((918, 578), "ALERT: 30s Cancel -> LTE -> ER", fill=(255, 255, 255), font=font_lbl)

        # Bottom disclaimer bar
        draw.rectangle([0, HEIGHT - 42, WIDTH, HEIGHT], fill=(16, 28, 48))
        draw.text((32, HEIGHT - 30), "3D CAD Engineering Visualization • Supplement to Physical Bench Testing • PulseLink 360", fill=(253, 230, 138), font=font_lbl)

        proc.stdin.write(np.asarray(img, dtype=np.uint8).tobytes())

    proc.stdin.close()
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"ffmpeg exited with code {ret}")
    return OUT_MP4


if __name__ == "__main__":
    out = render_video()
    print(f"Rendered 3D animation: {out} ({out.stat().st_size} bytes)")
