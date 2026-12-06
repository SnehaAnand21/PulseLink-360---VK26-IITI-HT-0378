"""Automated unit, store, serial-bridge, and HTTP integration tests for PulseLink 360."""

from __future__ import annotations

import csv
import io
import json
import tempfile
import threading
import unittest
import urllib.request
from datetime import datetime, timedelta, timezone
from http.server import ThreadingHTTPServer
from pathlib import Path

from backend.escalation import (
    PatientProfile,
    build_er_handoff_package,
    evaluate_escalation_due,
    seconds_until_escalation,
)
from backend.server import PulseLinkStore, make_handler
from tools.serial_bridge import process_line


class EscalationUnitTests(unittest.TestCase):
    def test_escalation_timer_thresholds(self) -> None:
        t0 = datetime(2026, 12, 6, 12, 0, 0, tzinfo=timezone.utc)
        t_59 = t0 + timedelta(seconds=59)
        t_60 = t0 + timedelta(seconds=60)

        self.assertFalse(evaluate_escalation_due("CAREGIVER_ALERTED", t0.isoformat(), t_59.isoformat(), 60))
        self.assertEqual(seconds_until_escalation("CAREGIVER_ALERTED", t0.isoformat(), t_59.isoformat(), 60), 1)
        self.assertTrue(evaluate_escalation_due("CAREGIVER_ALERTED", t0.isoformat(), t_60.isoformat(), 60))
        self.assertFalse(evaluate_escalation_due("ACKNOWLEDGED", t0.isoformat(), t_60.isoformat(), 60))

    def test_handoff_package_maps_url(self) -> None:
        pkg = build_er_handoff_package(
            PatientProfile(),
            {
                "trigger": "FALL_DETECTED",
                "hr_bpm": 118,
                "spo2_pct": 93,
                "temp_c": 37.1,
                "battery_pct": 84,
                "lat": 13.0319,
                "lon": 80.1812,
                "status": "ER_DISPATCHED",
            },
        )
        self.assertEqual(pkg["trigger"], "FALL_DETECTED")
        self.assertIn("13.031900,80.181200", pkg["location"]["maps_url"])


class StoreAndBridgeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.store = PulseLinkStore(Path(self.tmp.name) / "store.db", ack_timeout_s=2)

    def tearDown(self) -> None:
        self.store.close()
        self.tmp.cleanup()

    def test_store_lifecycle_and_csv(self) -> None:
        tid = self.store.record_telemetry(
            {
                "device_id": "PL360-STORE",
                "hr_bpm": 74.0,
                "spo2_pct": 98.0,
                "temp_c": 36.8,
                "accel_mag_g": 1.0,
                "sqi": 94,
                "battery_pct": 91,
                "lat": 13.0319,
                "lon": 80.1812,
            }
        )
        self.assertGreater(tid, 0)

        a1 = self.store.create_alert({"device_id": "PL360-STORE", "trigger": "MANUAL_SOS"})
        self.assertEqual(a1["status"], "CAREGIVER_ALERTED")
        acked = self.store.ack_alert(a1["id"], "Caregiver Sneha")
        self.assertEqual(acked["status"], "ACKNOWLEDGED")
        resolved = self.store.resolve_alert(a1["id"], "Checked OK")
        self.assertEqual(resolved["status"], "RESOLVED")

        a2 = self.store.create_alert({"device_id": "PL360-STORE", "trigger": "FALL_DETECTED"})
        future_iso = (datetime.now(timezone.utc) + timedelta(seconds=5)).isoformat(timespec="seconds")
        escalated = self.store.run_escalation_sweep(future_iso)
        self.assertIn(a2["id"], escalated)

        status = self.store.get_status()
        self.assertTrue(status["device_online"])
        self.assertEqual(status["active_handoff"]["status"], "ER_DISPATCHED")
        self.assertIn("PL360-STORE", self.store.export_bench_csv())

    def test_serial_bridge_csv_logging(self) -> None:
        buf = io.StringIO()
        writer = csv.writer(buf)
        sample_json = json.dumps(
            {
                "device_id": "PL360-BRIDGE",
                "timestamp_ms": 1200,
                "hr_bpm": 78,
                "spo2_pct": 97,
                "temp_c": 36.6,
                "accel_mag_g": 1.02,
                "sqi": 90,
                "battery_pct": 85,
                "state": 0,
                "is_alert": False,
                "trigger": "NONE",
            }
        )
        # Port 9 is discard/closed; verifies CSV logging still succeeds even if backend is offline
        process_line(sample_json, "http://127.0.0.1:9", writer)
        out = buf.getvalue()
        self.assertIn("PL360-BRIDGE", out)
        self.assertIn(",78,97,36.6,", out)


class BackendHttpIntegrationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp.name) / "test.db"
        self.store = PulseLinkStore(self.db_path, ack_timeout_s=2)
        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(self.store))
        self.port = self.httpd.server_address[1]
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self) -> None:
        self.httpd.shutdown()
        self.httpd.server_close()
        self.store.close()
        self.tmp.cleanup()

    def _req(self, path: str, payload: dict | None = None) -> dict | str:
        url = f"http://127.0.0.1:{self.port}{path}"
        if payload is not None:
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
        else:
            req = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(req, timeout=5) as resp:
            raw = resp.read().decode("utf-8")
            ctype = resp.headers.get("Content-Type", "")
            return json.loads(raw) if "application/json" in ctype else raw

    def test_telemetry_alert_ack_escalation_and_csv(self) -> None:
        html = self._req("/")
        self.assertIn("PulseLink 360", html)

        viewer_3d = self._req("/3d")
        self.assertIn("Interactive 3D CAD", viewer_3d)

        sim_html = self._req("/simulator")
        self.assertIn("Wearable Edge Twin", sim_html)

        engine_js = self._req("/pulselink_engine.js")
        self.assertIn("PulseLinkEngine", engine_js)

        res = self._req(
            "/api/v1/telemetry",
            {
                "device_id": "PL360-TEST",
                "hr_bpm": 76.0,
                "spo2_pct": 98.0,
                "temp_c": 36.7,
                "accel_mag_g": 1.01,
                "sqi": 95,
                "battery_pct": 88,
                "lat": 13.0319,
                "lon": 80.1812,
                "is_alert": False,
            },
        )
        self.assertTrue(res["ok"])

        al = self._req(
            "/api/v1/alerts",
            {
                "device_id": "PL360-TEST",
                "trigger": "MANUAL_SOS",
                "hr_bpm": 124.0,
                "spo2_pct": 92.0,
                "temp_c": 37.2,
                "battery_pct": 87,
                "lat": 13.0319,
                "lon": 80.1812,
            },
        )
        aid = al["alert"]["id"]
        self.assertEqual(al["alert"]["status"], "CAREGIVER_ALERTED")

        ack = self._req(f"/api/v1/alerts/{aid}/ack", {"responder": "Caregiver Gopika"})
        self.assertEqual(ack["alert"]["status"], "ACKNOWLEDGED")

        csv_text = self._req("/api/v1/export/bench.csv")
        self.assertIn("PL360-TEST", csv_text)
        self.assertIn("76.0", csv_text)


if __name__ == "__main__":
    unittest.main()
