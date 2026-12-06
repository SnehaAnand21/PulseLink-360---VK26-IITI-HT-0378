"""Zero-dependency HTTP + SQLite backend & escalation server for PulseLink 360."""

from __future__ import annotations

import argparse
import csv
import io
import json
import sqlite3
import threading
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

try:
    from backend.escalation import (
        PatientProfile,
        build_er_handoff_package,
        evaluate_escalation_due,
        parse_iso,
        seconds_until_escalation,
        utc_now_iso,
    )
except ImportError:
    from escalation import (
        PatientProfile,
        build_er_handoff_package,
        evaluate_escalation_due,
        parse_iso,
        seconds_until_escalation,
        utc_now_iso,
    )

ROOT_DIR = Path(__file__).resolve().parent.parent
DASHBOARD_HTML = ROOT_DIR / "dashboard" / "index.html"
VIEWER_3D_HTML = ROOT_DIR / "dashboard" / "3d_prototype.html"
SIMULATOR_HTML = ROOT_DIR / "dashboard" / "simulator.html"
ENGINE_JS = ROOT_DIR / "dashboard" / "pulselink_engine.js"
DEFAULT_DB_PATH = ROOT_DIR / "backend" / "pulselink.db"


class PulseLinkStore:
    """Thread-safe SQLite store for telemetry, alerts, and escalation audit logs."""

    def __init__(self, db_path: Path | str, ack_timeout_s: int = 60, offline_timeout_s: int = 90):
        self.db_path = str(db_path)
        self.ack_timeout_s = ack_timeout_s
        self.offline_timeout_s = offline_timeout_s
        self.profile = PatientProfile()
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        with self._lock:
            self._conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS telemetry (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    received_at TEXT NOT NULL,
                    device_id TEXT NOT NULL,
                    hr_bpm REAL,
                    spo2_pct REAL,
                    temp_c REAL,
                    accel_mag_g REAL,
                    sqi INTEGER,
                    battery_pct INTEGER,
                    device_state INTEGER,
                    lat REAL,
                    lon REAL,
                    link_type TEXT DEFAULT 'LTE_CAT1'
                );

                CREATE TABLE IF NOT EXISTS alerts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    device_id TEXT NOT NULL,
                    trigger TEXT NOT NULL,
                    status TEXT NOT NULL,
                    hr_bpm REAL,
                    spo2_pct REAL,
                    temp_c REAL,
                    battery_pct INTEGER,
                    lat REAL,
                    lon REAL,
                    acknowledged_by TEXT,
                    acknowledged_at TEXT,
                    escalated_at TEXT,
                    resolved_at TEXT
                );

                CREATE TABLE IF NOT EXISTS audit_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    detail TEXT NOT NULL
                );
                """
            )
            self._conn.commit()

    def close(self) -> None:
        with self._lock:
            self._conn.close()

    def log_audit(self, event_type: str, detail: str) -> None:
        with self._lock:
            self._conn.execute(
                "INSERT INTO audit_log (timestamp, event_type, detail) VALUES (?, ?, ?)",
                (utc_now_iso(), event_type, detail),
            )
            self._conn.commit()

    def record_telemetry(self, data: dict[str, Any]) -> int:
        now_iso = utc_now_iso()
        with self._lock:
            cur = self._conn.execute(
                """
                INSERT INTO telemetry (
                    received_at, device_id, hr_bpm, spo2_pct, temp_c,
                    accel_mag_g, sqi, battery_pct, device_state, lat, lon, link_type
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    now_iso,
                    data.get("device_id", "PL360-VK26-01"),
                    data.get("hr_bpm"),
                    data.get("spo2_pct"),
                    data.get("temp_c"),
                    data.get("accel_mag_g"),
                    data.get("sqi"),
                    data.get("battery_pct"),
                    data.get("state", 0),
                    data.get("lat"),
                    data.get("lon"),
                    data.get("link_type", "LTE_CAT1"),
                ),
            )
            self._conn.commit()
            return int(cur.lastrowid)

    def create_alert(self, data: dict[str, Any]) -> dict[str, Any]:
        now_iso = utc_now_iso()
        device_id = data.get("device_id", "PL360-VK26-01")
        trigger = str(data.get("trigger", "MANUAL_SOS"))
        with self._lock:
            cur = self._conn.execute(
                """
                INSERT INTO alerts (
                    created_at, device_id, trigger, status,
                    hr_bpm, spo2_pct, temp_c, battery_pct, lat, lon
                ) VALUES (?, ?, ?, 'CAREGIVER_ALERTED', ?, ?, ?, ?, ?, ?)
                """,
                (
                    now_iso,
                    device_id,
                    trigger,
                    data.get("hr_bpm"),
                    data.get("spo2_pct"),
                    data.get("temp_c"),
                    data.get("battery_pct"),
                    data.get("lat"),
                    data.get("lon"),
                ),
            )
            alert_id = int(cur.lastrowid)
            self._conn.execute(
                "INSERT INTO audit_log (timestamp, event_type, detail) VALUES (?, ?, ?)",
                (
                    now_iso,
                    "ALERT_CREATED",
                    f"Alert #{alert_id} [{trigger}] from {device_id} -> CAREGIVER_ALERTED",
                ),
            )
            self._conn.commit()
            row = self._conn.execute("SELECT * FROM alerts WHERE id = ?", (alert_id,)).fetchone()
            return dict(row)

    def ack_alert(self, alert_id: int, responder: str = "Caregiver") -> dict[str, Any] | None:
        now_iso = utc_now_iso()
        with self._lock:
            row = self._conn.execute("SELECT * FROM alerts WHERE id = ?", (alert_id,)).fetchone()
            if not row:
                return None
            self._conn.execute(
                """
                UPDATE alerts
                SET status = 'ACKNOWLEDGED', acknowledged_by = ?, acknowledged_at = ?
                WHERE id = ?
                """,
                (responder, now_iso, alert_id),
            )
            self._conn.execute(
                "INSERT INTO audit_log (timestamp, event_type, detail) VALUES (?, ?, ?)",
                (now_iso, "ALERT_ACKNOWLEDGED", f"Alert #{alert_id} acknowledged by {responder}"),
            )
            self._conn.commit()
            updated = self._conn.execute("SELECT * FROM alerts WHERE id = ?", (alert_id,)).fetchone()
            return dict(updated)

    def resolve_alert(self, alert_id: int, note: str = "Resolved") -> dict[str, Any] | None:
        now_iso = utc_now_iso()
        with self._lock:
            row = self._conn.execute("SELECT * FROM alerts WHERE id = ?", (alert_id,)).fetchone()
            if not row:
                return None
            self._conn.execute(
                "UPDATE alerts SET status = 'RESOLVED', resolved_at = ? WHERE id = ?",
                (now_iso, alert_id),
            )
            self._conn.execute(
                "INSERT INTO audit_log (timestamp, event_type, detail) VALUES (?, ?, ?)",
                (now_iso, "ALERT_RESOLVED", f"Alert #{alert_id} resolved ({note})"),
            )
            self._conn.commit()
            updated = self._conn.execute("SELECT * FROM alerts WHERE id = ?", (alert_id,)).fetchone()
            return dict(updated)

    def run_escalation_sweep(self, now_iso: str | None = None) -> list[int]:
        """Promote unacknowledged alerts older than ack_timeout_s to ER_DISPATCHED."""
        now_str = now_iso or utc_now_iso()
        escalated_ids: list[int] = []
        with self._lock:
            rows = self._conn.execute(
                "SELECT * FROM alerts WHERE status = 'CAREGIVER_ALERTED'"
            ).fetchall()
            for r in rows:
                if evaluate_escalation_due(
                    r["status"], r["created_at"], now_str, ack_timeout_s=self.ack_timeout_s
                ):
                    aid = int(r["id"])
                    self._conn.execute(
                        "UPDATE alerts SET status = 'ER_DISPATCHED', escalated_at = ? WHERE id = ?",
                        (now_str, aid),
                    )
                    self._conn.execute(
                        "INSERT INTO audit_log (timestamp, event_type, detail) VALUES (?, ?, ?)",
                        (
                            now_str,
                            "ESCALATED_TO_ER",
                            f"Alert #{aid} unacknowledged for {self.ack_timeout_s}s -> ER_DISPATCHED",
                        ),
                    )
                    escalated_ids.append(aid)
            if escalated_ids:
                self._conn.commit()
        return escalated_ids

    def get_status(self) -> dict[str, Any]:
        self.run_escalation_sweep()
        now_str = utc_now_iso()
        with self._lock:
            latest_row = self._conn.execute(
                "SELECT * FROM telemetry ORDER BY id DESC LIMIT 1"
            ).fetchone()
            history_rows = self._conn.execute(
                "SELECT * FROM telemetry ORDER BY id DESC LIMIT 60"
            ).fetchall()
            alert_rows = self._conn.execute(
                "SELECT * FROM alerts ORDER BY id DESC LIMIT 20"
            ).fetchall()
            audit_rows = self._conn.execute(
                "SELECT * FROM audit_log ORDER BY id DESC LIMIT 30"
            ).fetchall()

        latest = dict(latest_row) if latest_row else None
        online = False
        if latest and latest.get("received_at"):
            age_s = (parse_iso(now_str) - parse_iso(latest["received_at"])).total_seconds()
            online = age_s <= self.offline_timeout_s

        alerts = []
        active_handoff = None
        for a in alert_rows:
            d = dict(a)
            d["seconds_until_escalation"] = seconds_until_escalation(
                d["status"], d["created_at"], now_str, ack_timeout_s=self.ack_timeout_s
            )
            alerts.append(d)
            if active_handoff is None and d["status"] in ("CAREGIVER_ALERTED", "ER_DISPATCHED", "ACKNOWLEDGED"):
                active_handoff = build_er_handoff_package(self.profile, d)

        return {
            "team_id": "VK26-IITI-HT-0378",
            "server_time": now_str,
            "ack_timeout_s": self.ack_timeout_s,
            "device_online": online,
            "patient_profile": self.profile.to_dict(),
            "latest_telemetry": latest,
            "telemetry_history": [dict(r) for r in reversed(history_rows)],
            "alerts": alerts,
            "active_handoff": active_handoff,
            "audit_log": [dict(r) for r in audit_rows],
        }

    def export_bench_csv(self) -> str:
        with self._lock:
            rows = self._conn.execute(
                "SELECT id, received_at, device_id, hr_bpm, spo2_pct, temp_c, accel_mag_g, sqi, battery_pct, lat, lon, link_type FROM telemetry ORDER BY id ASC"
            ).fetchall()
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(
            ["id", "received_at", "device_id", "hr_bpm", "spo2_pct", "temp_c", "accel_mag_g", "sqi", "battery_pct", "lat", "lon", "link_type"]
        )
        for r in rows:
            writer.writerow(list(r))
        return buf.getvalue()


def make_handler(store: PulseLinkStore):
    class PulseLinkHandler(BaseHTTPRequestHandler):
        server_version = "PulseLink360/1.0"

        def log_message(self, fmt: str, *args: Any) -> None:
            return  # Keep terminal output clean

        def _send_json(self, code: int, payload: Any) -> None:
            body = json.dumps(payload).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(body)

        def _read_json(self) -> dict[str, Any] | None:
            try:
                length = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(length) if length > 0 else b"{}"
                return json.loads(raw.decode("utf-8"))
            except (ValueError, json.JSONDecodeError):
                return None

        def do_OPTIONS(self) -> None:
            self.send_response(HTTPStatus.NO_CONTENT)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.end_headers()

        def do_GET(self) -> None:
            path = urlparse(self.path).path
            if path in ("/", "/index.html"):
                if not DASHBOARD_HTML.exists():
                    self.send_error(HTTPStatus.NOT_FOUND, "dashboard/index.html missing")
                    return
                data = DASHBOARD_HTML.read_bytes()
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return

            if path in ("/3d", "/3d_prototype.html"):
                if not VIEWER_3D_HTML.exists():
                    self.send_error(HTTPStatus.NOT_FOUND, "dashboard/3d_prototype.html missing")
                    return
                data = VIEWER_3D_HTML.read_bytes()
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return

            if path in ("/simulator", "/simulator.html"):
                if not SIMULATOR_HTML.exists():
                    self.send_error(HTTPStatus.NOT_FOUND, "dashboard/simulator.html missing")
                    return
                data = SIMULATOR_HTML.read_bytes()
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return

            if path == "/pulselink_engine.js":
                if not ENGINE_JS.exists():
                    self.send_error(HTTPStatus.NOT_FOUND, "dashboard/pulselink_engine.js missing")
                    return
                data = ENGINE_JS.read_bytes()
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "application/javascript; charset=utf-8")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return

            if path == "/api/v1/status":
                self._send_json(HTTPStatus.OK, store.get_status())
                return

            if path == "/api/v1/export/bench.csv":
                csv_data = store.export_bench_csv().encode("utf-8")
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/csv; charset=utf-8")
                self.send_header("Content-Disposition", "attachment; filename=pulselink360_bench_log.csv")
                self.send_header("Content-Length", str(len(csv_data)))
                self.end_headers()
                self.wfile.write(csv_data)
                return

            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})

        def do_POST(self) -> None:
            path = urlparse(self.path).path
            data = self._read_json()
            if data is None:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Invalid JSON"})
                return

            if path == "/api/v1/telemetry":
                row_id = store.record_telemetry(data)
                alert_created = None
                if data.get("is_alert"):
                    alert_created = store.create_alert(data)
                self._send_json(
                    HTTPStatus.CREATED,
                    {"ok": True, "telemetry_id": row_id, "alert": alert_created},
                )
                return

            if path == "/api/v1/alerts":
                alert = store.create_alert(data)
                self._send_json(HTTPStatus.CREATED, {"ok": True, "alert": alert})
                return

            parts = [p for p in path.split("/") if p]
            # /api/v1/alerts/<id>/<action>
            if len(parts) == 5 and parts[:3] == ["api", "v1", "alerts"]:
                try:
                    alert_id = int(parts[3])
                except ValueError:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Invalid alert ID"})
                    return
                action = parts[4]
                if action == "ack":
                    updated = store.ack_alert(alert_id, str(data.get("responder", "Caregiver")))
                elif action == "resolve":
                    updated = store.resolve_alert(alert_id, str(data.get("note", "Resolved")))
                else:
                    self._send_json(HTTPStatus.NOT_FOUND, {"error": "Unknown alert action"})
                    return
                if not updated:
                    self._send_json(HTTPStatus.NOT_FOUND, {"error": "Alert not found"})
                    return
                self._send_json(HTTPStatus.OK, {"ok": True, "alert": updated})
                return

            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})

    return PulseLinkHandler


def start_escalation_worker(store: PulseLinkStore, stop_event: threading.Event) -> threading.Thread:
    def _loop() -> None:
        while not stop_event.is_set():
            store.run_escalation_sweep()
            stop_event.wait(1.0)

    t = threading.Thread(target=_loop, daemon=True)
    t.start()
    return t


def main() -> None:
    parser = argparse.ArgumentParser(description="PulseLink 360 Cloud Backend & Dashboard Server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8080)
    parser.add_argument("--db", default=str(DEFAULT_DB_PATH))
    parser.add_argument("--ack-timeout", type=int, default=60, help="Seconds before CAREGIVER_ALERTED escalates to ER")
    args = parser.parse_args()

    store = PulseLinkStore(args.db, ack_timeout_s=args.ack_timeout)
    stop_event = threading.Event()
    start_escalation_worker(store, stop_event)

    httpd = ThreadingHTTPServer((args.host, args.port), make_handler(store))
    print(f"PulseLink 360 Backend running on http://{args.host}:{args.port} (ack timeout={args.ack_timeout}s)")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down PulseLink 360 Backend...")
    finally:
        stop_event.set()
        httpd.server_close()
        store.close()


if __name__ == "__main__":
    main()
