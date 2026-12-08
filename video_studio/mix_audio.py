"""Mix narration voiceover (vo.wav) with subtle telemetry & fall-impact SFX cues."""

from __future__ import annotations

import math
import struct
import subprocess
import wave
from pathlib import Path

import numpy as np

AUDIO_DIR = Path(__file__).resolve().parent / "audio"
VO_WAV = AUDIO_DIR / "vo.wav"
MIX_WAV = AUDIO_DIR / "mixed_audio.wav"
FFMPEG = str(
    Path(__file__).resolve().parent.parent / ".agents" / "kit" / "bin" / "ffmpeg.exe"
)
SR = 44100


def read_wav_mono(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        frames = wf.readframes(wf.getnframes())
        data = np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0
    return data


def write_wav_mono(path: Path, samples: np.ndarray) -> None:
    clipped = np.clip(samples, -0.98, 0.98)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def add_tone(buf: np.ndarray, t_start: float, freq: float, dur: float, amp: float = 0.08) -> None:
    i0 = int(t_start * SR)
    n = int(dur * SR)
    if i0 >= len(buf):
        return
    n = min(n, len(buf) - i0)
    t = np.arange(n, dtype=np.float32) / SR
    env = np.exp(-t * (6.0 / max(dur, 0.05))) * np.minimum(1.0, t / 0.008)
    buf[i0 : i0 + n] += amp * env * np.sin(2.0 * math.pi * freq * t)


def add_thud(buf: np.ndarray, t_start: float, dur: float = 0.45, amp: float = 0.25) -> None:
    i0 = int(t_start * SR)
    n = min(int(dur * SR), len(buf) - i0)
    if n <= 0 or i0 < 0:
        return
    t = np.arange(n, dtype=np.float32) / SR
    freq = 110.0 * np.exp(-t * 5.0) + 38.0
    phase = 2.0 * math.pi * np.cumsum(freq) / SR
    env = np.exp(-t * 7.5) * np.minimum(1.0, t / 0.006)
    buf[i0 : i0 + n] += amp * env * np.sin(phase)


def main() -> None:
    vo = read_wav_mono(VO_WAV)
    sfx = np.zeros_like(vo)

    # 1. Soft PPG heartbeat clicks in Shot 1 (0 -> 6.5s)
    t = 0.4
    while t < 6.4:
        add_tone(sfx, t, 880.0, 0.045, amp=0.04)
        t += 0.72 if t < 3.5 else 0.48

    # 2. Fall impact thud in Shot 2 (6.86 + 2.10 = 8.96s)
    add_thud(sfx, 8.96, dur=0.5, amp=0.30)
    add_tone(sfx, 9.15, 520.0, 0.25, amp=0.06)

    # 3. Hardware reveal shimmer at Breakdown entry (14.95s)
    add_tone(sfx, 14.95, 587.3, 0.22, amp=0.05)
    add_tone(sfx, 15.10, 880.0, 0.28, amp=0.05)

    # 4. Haptic / buzzer pulses during 30s cancel window (35.3 -> 41.5s)
    for k in range(8):
        add_tone(sfx, 35.4 + k * 0.78, 1320.0, 0.09, amp=0.045)

    # 5. Caregiver alert chime (42.35s) & ER escalation dual-tone (46.85s)
    add_tone(sfx, 42.35, 987.8, 0.16, amp=0.06)
    add_tone(sfx, 42.50, 1318.5, 0.20, amp=0.06)
    add_tone(sfx, 46.85, 1174.7, 0.16, amp=0.07)
    add_tone(sfx, 47.02, 1568.0, 0.24, amp=0.07)

    # 6. Loop-closed acknowledgement chime (53.6s)
    add_tone(sfx, 53.60, 784.0, 0.18, amp=0.05)
    add_tone(sfx, 53.76, 1046.5, 0.26, amp=0.05)

    mixed = vo * 0.92 + sfx
    raw_mix = AUDIO_DIR / "mixed_raw.wav"
    write_wav_mono(raw_mix, mixed)

    subprocess.run(
        [
            FFMPEG, "-y", "-v", "error",
            "-i", str(raw_mix),
            "-af", "loudnorm=I=-16:TP=-1.5",
            "-ar", "44100", "-ac", "1",
            str(MIX_WAV),
        ],
        check=True,
    )
    print(f"Mixed audio ready: {MIX_WAV} ({len(vo)/SR:.2f}s)")


if __name__ == "__main__":
    main()
