"""Read-only monitoring of stored inference and ANPR review metadata."""
from __future__ import annotations

from collections import Counter, defaultdict
from datetime import timedelta
from statistics import mean

from sqlalchemy import select
from sqlalchemy.orm import Session

from .config import get_local_now
from .db_models import Recognition, VehicleEvent


MAX_ROWS = 20_000
CONFIDENCE_BANDS = (
    ("Below 50%", 0.0, 0.5),
    ("50–69%", 0.5, 0.7),
    ("70–84%", 0.7, 0.85),
    ("85–100%", 0.85, 1.000001),
)


def _confidence_summary(values: list[float]) -> dict:
    bands = [{"label": label, "count": sum(low <= value < high for value in values)}
             for label, low, high in CONFIDENCE_BANDS]
    return {"count": len(values), "mean": round(mean(values), 3) if values else None,
            "bands": bands}


def model_monitoring_snapshot(engine, days: int = 30, camera_id: str = "") -> dict:
    """Summarize a bounded recent window; no confidence value is treated as accuracy."""
    now = get_local_now()
    start = now - timedelta(days=days)
    camera_id = camera_id.strip()
    with Session(engine) as session:
        recognition_query = select(Recognition).where(
            Recognition.observed_at >= start, Recognition.observed_at <= now,
        ).order_by(Recognition.observed_at.desc(), Recognition.id.desc()).limit(MAX_ROWS + 1)
        event_query = select(VehicleEvent).where(
            VehicleEvent.observed_at >= start, VehicleEvent.observed_at <= now,
        ).order_by(VehicleEvent.observed_at.desc(), VehicleEvent.id.desc()).limit(MAX_ROWS + 1)
        if camera_id:
            recognition_query = recognition_query.where(Recognition.payload["camera_id"].as_string() == camera_id)
            event_query = event_query.where(VehicleEvent.camera_id == camera_id)
        recognition_rows = list(session.scalars(recognition_query))
        event_rows = list(session.scalars(event_query))

    limited = len(recognition_rows) > MAX_ROWS or len(event_rows) > MAX_ROWS
    recognitions = recognition_rows[:MAX_ROWS]
    events = event_rows[:MAX_ROWS]
    confidence = []
    status_counts = Counter()
    ocr_models = Counter()
    cameras = defaultdict(lambda: {"frames": 0, "vehicle_boxes": 0, "recognitions": 0,
                                   "review_required": 0, "mean_confidence": None, "scores": []})
    human_reviewed = corrected = 0
    for row in recognitions:
        payload = row.payload or {}
        status = row.review_status or "UNKNOWN"
        status_counts[status] += 1
        model = str(payload.get("ocr_model") or "Unknown")
        ocr_models[model] += 1
        camera = str(payload.get("camera_id") or "Unknown")
        cameras[camera]["recognitions"] += 1
        if status == "REVIEW_REQUIRED":
            cameras[camera]["review_required"] += 1
        if row.confidence is not None and 0 <= row.confidence <= 1:
            confidence.append(float(row.confidence))
            cameras[camera]["scores"].append(float(row.confidence))
        if payload.get("reviewer"):
            human_reviewed += 1
            if status == "ACCEPTED" and payload.get("final_text") and payload.get("normalized_text") != payload.get("final_text"):
                corrected += 1

    for values in cameras.values():
        values["mean_confidence"] = round(mean(values["scores"]), 3) if values["scores"] else None
        del values["scores"]

    vehicle_models = Counter()
    vehicle_count = 0
    for row in events:
        payload = row.payload or {}
        model = f"{payload.get('model_name') or 'Unknown'} / {payload.get('model_version') or 'Unknown'}"
        vehicle_models[model] += 1
        vehicle_count += row.vehicle_count or 0
        camera = str(row.camera_id or "Unknown")
        cameras[camera]["frames"] += 1
        cameras[camera]["vehicle_boxes"] += row.vehicle_count or 0

    return {
        "period_days": days, "window_start": start.isoformat(), "window_end": now.isoformat(),
        "camera_id": camera_id, "sample_limited": limited, "sample_limit": MAX_ROWS,
        "recognitions": {
            "count": len(recognitions), "confidence": _confidence_summary(confidence),
            "review_status": {key: status_counts[key] for key in ("ACCEPTED", "REVIEW_REQUIRED", "REJECTED", "UNKNOWN")},
            "human_reviewed": human_reviewed, "human_corrected": corrected,
            "ocr_models": [{"name": name, "count": count} for name, count in sorted(ocr_models.items())],
        },
        "detection": {"frames": len(events), "vehicle_boxes": vehicle_count,
                      "models": [{"name": name, "count": count} for name, count in sorted(vehicle_models.items())]},
        "cameras": [{"camera_id": name, **values} for name, values in sorted(cameras.items())],
        "accuracy": {"status": "NOT_MEASURED", "reason": "No independently labelled ground-truth set is connected."},
    }
