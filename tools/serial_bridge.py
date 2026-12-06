"""USB Serial -> Backend HTTP Bridge & Bench-Test CSV Logger for PulseLink 360."""

from __future__ import annotations

import argparse
import csv
import json
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


def post_json(url: str, payload: dict) -> None:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=4) as resp:
        resp.read()


def process_line(line: str, backend_url: str, csv_writer: csv.writer | None) -> None:
    line = line.strip()
    if not line or not line.startswith("{"):
        return
    try:
        pkt = json.loads(line)
    except json.JSONDecodeError:
        return

    if pkt.get("event") == "BOOT":
        print(f"[BOOT] {pkt}")
        return

    pkt.setdefault("link_type", "USB_BENCH_BRIDGE")
    now_iso = datetime.now(timezone.utc).isoformat(timespec="milliseconds")

    if csv_writer is not None:
        csv_writer.writerow([
            now_iso,
            pkt.get("timestamp_ms"),
            pkt.get("device_id"),
            pkt.get("hr_bpm"),
            pkt.get("spo2_pct"),
            pkt.get("temp_c"),
            pkt.get("accel_mag_g"),
            pkt.get("sqi"),
            pkt.get("battery_pct"),
            pkt.get("state"),
            pkt.get("is_alert"),
            pkt.get("trigger"),
            pkt.get("lat"),
            pkt.get("lon"),
        ])

    endpoint = f"{backend_url.rstrip('/')}/api/v1/telemetry"
    try:
        post_json(endpoint, pkt)
    except Exception as exc:
        print(f"[WARN] Could not reach backend ({endpoint}): {exc}", file=sys.stderr)


def main() -> None:
    parser = argparse.ArgumentParser(description="Bridge nRF52840 JSON serial stream to PulseLink 360 backend")
    parser.add_argument("--port", default="COM3", help="Serial port (e.g., COM3 or /dev/ttyACM0)")
    parser.add_argument("--baud", type=int, default=115200)
    parser.add_argument("--backend", default="http://127.0.0.1:8080")
    parser.add_argument("--csv", default="bench_results.csv", help="Path to append empirical bench-test CSV rows")
    parser.add_argument("--stdin", action="store_true", help="Read JSON lines from stdin instead of COM port")
    args = parser.parse_args()

    csv_path = Path(args.csv)
    is_new = not csv_path.exists()
    with csv_path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if is_new:
            writer.writerow([
                "host_utc", "device_ms", "device_id", "hr_bpm", "spo2_pct",
                "temp_c", "accel_mag_g", "sqi", "battery_pct", "state",
                "is_alert", "trigger", "lat", "lon"
            ])

        if args.stdin:
            print(f"Reading JSON telemetry from stdin -> {args.backend} (logging to {csv_path})")
            for line in sys.stdin:
                process_line(line, args.backend, writer)
                f.flush()
            return

        try:
            import serial  # type: ignore
        except ImportError:
            print("pyserial is not installed. Run: pip install pyserial (or use --stdin).")
            sys.exit(1)

        print(f"Listening on {args.port} @ {args.baud} -> {args.backend} (logging to {csv_path})")
        with serial.Serial(args.port, args.baud, timeout=1) as ser:
            while True:
                raw = ser.readline().decode("utf-8", errors="replace")
                if raw:
                    process_line(raw, args.backend, writer)
                    f.flush()


if __name__ == "__main__":
    main()
