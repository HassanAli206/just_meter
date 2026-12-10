"""Explainable early-warning signals from human-confirmed incidents only."""
from collections import Counter
from datetime import datetime, timedelta

from .config import LOCAL_TZ


def misuse_watch(incidents, as_of: datetime):
    as_of = as_of.astimezone(LOCAL_TZ)
    cutoff = as_of - timedelta(days=60)
    days = {"recent": set(), "previous": set()}
    recent_incidents = {}
    for incident in incidents:
        when = incident["observed_at"]
        if when is None:
            continue
        when = (when if when.tzinfo else when.replace(tzinfo=LOCAL_TZ)).astimezone(LOCAL_TZ)
        if not cutoff <= when <= as_of:
            continue
        bucket = "recent" if when >= as_of - timedelta(days=30) else "previous"
        days[bucket].add(when.date().isoformat())
        if bucket == "recent":
            item = recent_incidents.setdefault(incident["id"], {"incident_id": incident["id"],
                "observed_at": when.isoformat(), "criteria": set()})
            item["criteria"].update(incident.get("criteria") or [])
    recent, previous = len(days["recent"]), len(days["previous"])
    counts = Counter(criterion for item in recent_incidents.values() for criterion in item["criteria"])
    recurring = sorted(criterion for criterion, count in counts.items() if count >= 2)
    signals = []
    if recent >= 3:
        signals.append({"code": "REPEATED_DAYS", "detail": f"Confirmed incidents on {recent} distinct days in the recent 30 days"})
    if recent >= 3 and recent > previous:
        signals.append({"code": "RISING_TREND", "detail": f"Confirmed-incident days rose from {previous} to {recent} across consecutive windows"})
    if recurring:
        signals.append({"code": "RECURRING_CRITERIA", "detail": "Repeated confirmed criteria: " + ", ".join(recurring)})
    status = "WATCH" if len(signals) >= 2 else "REVIEW" if signals else "INSUFFICIENT_HISTORY" if len(recent_incidents) < 2 else "NO_ELEVATED_PATTERN"
    evidence = sorted(recent_incidents.values(), key=lambda item: item["observed_at"], reverse=True)[:10]
    for item in evidence:
        item["criteria"] = sorted(item["criteria"])
    return {"status": status, "horizon_days": 30, "method": "confirmed_incident_patterns_v2",
            "recent_incidents": len(recent_incidents), "recent_violation_days": recent,
            "previous_violation_days": previous, "signals": signals, "evidence": evidence,
            "note": "Review signal only. No calibrated probability or enforcement decision is inferred; camera coverage and incident review affect the result."}
