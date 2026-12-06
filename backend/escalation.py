"""PulseLink 360 escalation state machine and cloud rule evaluator."""

from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from typing import Any


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def parse_iso(ts: str) -> datetime:
    return datetime.fromisoformat(ts)


@dataclass
class PatientProfile:
    patient_id: str = "PAT-VK26-0378"
    name: str = "Bench Volunteer (PulseLink 360)"
    age: int = 66
    conditions: str = "Post-discharge cardiac monitoring, Hypertension"
    allergies: str = "None reported"
    caregiver_name: str = "Primary Caregiver"
    caregiver_phone: str = "+91-90000-00001"
    er_contact: str = "Emergency Triage Desk (112 / Partner Clinic)"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def evaluate_escalation_due(
    status: str,
    created_at_iso: str,
    now_iso: str | None = None,
    ack_timeout_s: int = 60,
) -> bool:
    """Return True if a CAREGIVER_ALERTED incident has exceeded ack_timeout_s."""
    if status != "CAREGIVER_ALERTED":
        return False
    now_dt = parse_iso(now_iso) if now_iso else datetime.now(timezone.utc)
    created_dt = parse_iso(created_at_iso)
    elapsed_s = (now_dt - created_dt).total_seconds()
    return elapsed_s >= ack_timeout_s


def seconds_until_escalation(
    status: str,
    created_at_iso: str,
    now_iso: str | None = None,
    ack_timeout_s: int = 60,
) -> int:
    """Return remaining seconds before auto-escalation to ER_DISPATCHED."""
    if status != "CAREGIVER_ALERTED":
        return 0
    now_dt = parse_iso(now_iso) if now_iso else datetime.now(timezone.utc)
    created_dt = parse_iso(created_at_iso)
    remaining = ack_timeout_s - int((now_dt - created_dt).total_seconds())
    return max(0, remaining)


def build_er_handoff_package(
    profile: PatientProfile,
    alert: dict[str, Any],
) -> dict[str, Any]:
    """Assemble standardized caregiver/ER handoff payload (zero re-explanation)."""
    lat = alert.get("lat")
    lon = alert.get("lon")
    maps_url = (
        f"https://maps.google.com/?q={lat:.6f},{lon:.6f}"
        if lat is not None and lon is not None
        else None
    )
    return {
        "patient_id": profile.patient_id,
        "patient_name": profile.name,
        "age": profile.age,
        "conditions": profile.conditions,
        "allergies": profile.allergies,
        "caregiver": f"{profile.caregiver_name} ({profile.caregiver_phone})",
        "er_contact": profile.er_contact,
        "trigger": alert.get("trigger"),
        "vitals_at_alert": {
            "hr_bpm": alert.get("hr_bpm"),
            "spo2_pct": alert.get("spo2_pct"),
            "temp_c": alert.get("temp_c"),
            "battery_pct": alert.get("battery_pct"),
        },
        "location": {
            "lat": lat,
            "lon": lon,
            "maps_url": maps_url,
        },
        "alert_created_at": alert.get("created_at"),
        "escalated_at": alert.get("escalated_at"),
        "status": alert.get("status"),
    }
