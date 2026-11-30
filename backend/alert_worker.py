"""Docker worker for at-least-once supervisory email review alerts."""
from __future__ import annotations

from html import escape
import os
import time

from sqlalchemy import select

from .config import get_local_now
from .db_models import AuditEvent, Challan, RiskAssessment, Sighting, SupervisoryAlert, User
from .mailer import send_email_notification


def deliver_one(store, sender=send_email_notification):
    claimed = store.claim_supervisory_alert()
    if not claimed:
        return None
    # The existing transaction lock also protects case transitions. Hold it
    # through the short SMTP call so an appeal cannot race a pending send.
    with store._lock as session:
        alert = session.get(SupervisoryAlert, claimed["id"])
        sighting = session.get(Sighting, claimed["sighting_id"])
        assessment = session.scalar(select(RiskAssessment).where(RiskAssessment.sighting_id == claimed["sighting_id"]))
        case = session.scalar(select(Challan).where(Challan.sighting_id == claimed["sighting_id"]))
        recipient = session.get(User, alert.recipient_user_id) if alert and alert.recipient_user_id else None
        invalid = (not alert or alert.status != "SENDING" or alert.claim_token != claimed["claim_token"] or
                   not sighting or sighting.status != "VIOLATION" or not assessment or
                   assessment.level not in {"HIGH", "CRITICAL"} or alert.superseded_at or alert.acknowledged_at or
                   not recipient or not recipient.active or recipient.role != "Supervisory Officer" or
                   recipient.department_id != claimed["department_id"] or recipient.email != claimed["recipient_email"] or
                   (case and case.status in {"APPEALED", "CANCELLED", "REJECTED"}))
        if invalid:
            if alert and alert.status == "SENDING" and alert.claim_token == claimed["claim_token"]:
                alert.status, alert.claim_token, alert.lease_until = "SUPPRESSED", None, None
                alert.superseded_at = get_local_now()
                alert.last_error = "Alert changed before dispatch"
                session.add(AuditEvent(occurred_at=get_local_now(), actor="system",
                    action="SUPERVISORY_ALERT_SUPPRESSED", entity=str(alert.id),
                    department_id=alert.department_id, details={"reason": "changed before dispatch"}))
            return None
        try:
            store.assert_vehicle_source_reviews_clear(sighting.normalized_plate)
        except ValueError:
            alert.status, alert.claim_token, alert.lease_until = "BLOCKED", None, None
            alert.last_error = "Source correction review changed before dispatch"
            session.add(AuditEvent(occurred_at=get_local_now(), actor="system",
                action="SUPERVISORY_ALERT_SOURCE_BLOCKED", entity=str(alert.id),
                department_id=alert.department_id, details={"reason": alert.last_error}))
            return None
        info = claimed
        subject = f"GovTrack supervisory review: {info['risk_level']} risk, {info['plate_number']}"
        plain = (f"A confirmed government vehicle observation needs supervisory review.\n"
                 f"Vehicle: {info['plate_number']}\nDepartment: {info['department']}\n"
                 f"Observed: {info['observed_at']}\nRisk: {info['risk_level']} ({info['risk_score']}/100)\n"
                 f"Criteria: {info['violation_criteria']}\n\n"
                 "Sign in to GovTrack to review the evidence and acknowledge this alert. "
                 "This is a review request, not an issued penalty.")
        try:
            result = sender(recipient_email=info["recipient_email"], subject=subject,
                html_content="<p>" + escape(plain).replace("\n", "<br>") + "</p>", plain_text=plain)
        except Exception:
            result = {"success": False, "mode": "uncertain", "error": "Sender raised during dispatch; provider outcome is unknown"}
        return store.complete_supervisory_alert(info["id"], info["claim_token"], result)


def main():
    from .storage import DetectionStore
    store = DetectionStore()
    print("Supervisory alert worker started; external delivery requires ALERT_DELIVERY_ENABLED=true", flush=True)
    while True:
        if os.getenv("ALERT_DELIVERY_ENABLED", "false").lower() in {"true", "1", "yes"}:
            try:
                deliver_one(store)
            except Exception as exc:
                print(f"Alert worker cycle failed: {type(exc).__name__}", flush=True)
        time.sleep(5)


if __name__ == "__main__":
    main()
