"""Generate PulseLink 360 narration audio (vo.wav) + exact word timings via edge-tts."""

from __future__ import annotations

import asyncio
import json
import subprocess
import sys
from pathlib import Path

import edge_tts

OUT_DIR = Path(__file__).resolve().parent / "audio"
SCRIPT_PATH = Path(__file__).resolve().parent / "script.json"
FFMPEG = str(
    Path(__file__).resolve().parent.parent / ".agents" / "kit" / "bin" / "ffmpeg.exe"
)

SEGMENTS = [
    {
        "id": "shot1_hook",
        "text": "If an elderly patient collapses alone at home, some people think a smartwatch or manual SOS button is enough.",
        "pause_after": 0.45,
    },
    {
        "id": "shot2_twist",
        "text": "But during a cardiac event or sudden fall, they cannot press a button. Every minute without help cuts survival by up to ten percent.",
        "pause_after": 0.55,
    },
    {
        "id": "shot3_breakdown",
        "text": "That is why we designed PulseLink 360: a sub thirty-five gram wrist wearable combining an nRF52840 controller, heart rate, SpO2, skin temperature, fifty-hertz fall sensing, and standalone LTE Cat-1 with GPS.",
        "pause_after": 0.55,
    },
    {
        "id": "shot4_mechanism",
        "text": "Motion gating suppresses false readings while moving. On a real fall or abnormal vitals, a thirty-second haptic and buzzer window lets the patient cancel false alarms.",
        "pause_after": 0.50,
    },
    {
        "id": "shot5_escalation",
        "text": "If uncancelled, PulseLink 360 alerts the caregiver with live GPS. After sixty seconds with no acknowledgement, it auto-escalates to the emergency team with medical history ready.",
        "pause_after": 0.50,
    },
    {
        "id": "shot6_payoff",
        "text": "With SMS and store-and-forward fallback, PulseLink 360 turns unnoticed emergencies into a thirty-second closed-loop response.",
        "pause_after": 1.80,
    },
]


async def synth_segment(seg_id: str, text: str, voice: str, out_mp3: Path) -> list[dict]:
    comm = edge_tts.Communicate(text, voice=voice, rate="+4%", boundary="WordBoundary")
    words: list[dict] = []
    with out_mp3.open("wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                start_s = chunk["offset"] / 10_000_000.0
                dur_s = chunk["duration"] / 10_000_000.0
                words.append(
                    {
                        "word": chunk["text"],
                        "start": round(start_s, 3),
                        "end": round(start_s + dur_s, 3),
                    }
                )
    return words


def probe_duration(path: Path) -> float:
    ffprobe_cmd = [FFMPEG, "-i", str(path)]
    res = subprocess.run(ffprobe_cmd, capture_output=True, text=True)
    for line in res.stderr.splitlines():
        if "Duration:" in line:
            part = line.split("Duration:")[1].split(",")[0].strip()
            h, m, s = part.split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    return 0.0


async def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    voice = sys.argv[1] if len(sys.argv) > 1 else "en-US-AndrewNeural"

    concat_list = OUT_DIR / "concat.txt"
    timeline_segments: list[dict] = []
    all_words: list[dict] = []
    cursor = 0.0

    concat_entries: list[str] = []
    for idx, seg in enumerate(SEGMENTS):
        mp3_path = OUT_DIR / f"{seg['id']}.mp3"
        wav_path = OUT_DIR / f"{seg['id']}.wav"
        sil_path = OUT_DIR / f"{seg['id']}_sil.wav"

        words = await synth_segment(seg["id"], seg["text"], voice, mp3_path)
        subprocess.run(
            [FFMPEG, "-y", "-v", "error", "-i", str(mp3_path), "-ac", "1", "-ar", "44100", str(wav_path)],
            check=True,
        )
        dur = probe_duration(wav_path)
        for w in words:
            all_words.append(
                {
                    "word": w["word"],
                    "start": round(cursor + w["start"], 3),
                    "end": round(cursor + w["end"], 3),
                    "segment": seg["id"],
                }
            )
        timeline_segments.append(
            {
                "id": seg["id"],
                "start": round(cursor, 3),
                "speech_end": round(cursor + dur, 3),
                "end": round(cursor + dur + seg["pause_after"], 3),
                "text": seg["text"],
            }
        )
        concat_entries.append(f"file '{wav_path.name}'")

        # Exact silence pad after segment
        subprocess.run(
            [
                FFMPEG, "-y", "-v", "error",
                "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
                "-t", f"{seg['pause_after']:.3f}",
                str(sil_path),
            ],
            check=True,
        )
        concat_entries.append(f"file '{sil_path.name}'")
        cursor += dur + seg["pause_after"]

    concat_list.write_text("\n".join(concat_entries) + "\n", encoding="utf-8")
    vo_wav = OUT_DIR / "vo.wav"
    subprocess.run(
        [FFMPEG, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_list), "-c", "copy", str(vo_wav)],
        check=True,
    )

    meta = {
        "voice": voice,
        "total_duration": round(cursor, 3),
        "segments": timeline_segments,
        "words": all_words,
    }
    (OUT_DIR / "vo.words.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    SCRIPT_PATH.write_text(json.dumps([s["text"] for s in SEGMENTS], indent=2), encoding="utf-8")
    print(f"Generated voiceover: {vo_wav} ({cursor:.2f}s, {len(all_words)} words)")
    for s in timeline_segments:
        print(f"  {s['id']:16s}: {s['start']:6.2f}s -> {s['end']:6.2f}s")


if __name__ == "__main__":
    asyncio.run(main())
