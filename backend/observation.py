"""Explicit provenance for observations; declared upload times are not trusted clocks."""
from datetime import datetime, timedelta
import math

from .config import get_local_now

FIELDS = ("captured_at", "received_at", "processed_at", "time_trust", "source_type",
          "source_trust", "frame_offset_ms", "time_basis", "source_digest", "camera_registration")


def parse_recording_start(value):
    if not value:
        return None
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result.tzinfo is None:
        raise ValueError("Recording start must include a timezone offset")
    if result > get_local_now():
        raise ValueError("Recording start cannot be in the future")
    return result


def provenance(source_type, received_at=None, recording_start=None, offset_ms=None):
    now = get_local_now().isoformat()
    valid_offset = offset_ms is not None and math.isfinite(offset_ms) and offset_ms >= 0
    captured = recording_start + timedelta(milliseconds=offset_ms) if recording_start and valid_offset else None
    live = source_type == "LIVE_FRAME"
    return dict(captured_at=captured.isoformat() if captured else None,
                received_at=received_at or now, processed_at=now,
                time_trust="SERVER_RECEIPT_ESTIMATE" if live else "DECLARED" if captured else "UNKNOWN",
                source_type=source_type, source_trust="USER_SUBMITTED",
                frame_offset_ms=offset_ms if valid_offset else None,
                time_basis="SERVER_RECEIPT" if live else "DECLARED_START_PLUS_PTS" if captured else "UNKNOWN")


def review_only(record):
    return record.get("source_type") == "RECORDED_VIDEO" or record.get("time_trust") in {"UNKNOWN", "DECLARED"}


def insufficient_time():
    return {"status": "REVIEW_REQUIRED", "violation_criteria": "", "risk_score": 0,
            "risk_level": "PENDING_REVIEW", "risk_factors": [],
            "decision_reason": "Capture time/source requires verification; identity review does not authorize compliance assessment.",
            "rules": [{"rule_id": "OBSERVATION_TIME", "outcome": "REVIEW",
                       "message": "Insufficient information: capture time is not trusted"}]}
