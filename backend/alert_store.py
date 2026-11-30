"""Transactional supervisory alert outbox and review history."""
from __future__ import annotations

import hashlib
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

from sqlalchemy import select

from .config import get_local_now, settings
from .db_models import (AuditEvent, Challan, Detection, Evidence, Recognition,
                        RiskAssessment, RiskTask, Sighting, SupervisoryAlert, User)


class AlertStore:
    def _sync_alert_for_sighting(self, session, sighting):
        assessment = session.scalar(select(RiskAssessment).where(RiskAssessment.sighting_id == sighting.id))
        task = session.scalar(select(RiskTask).where(RiskTask.assessment_id == assessment.id)) if assessment else None
        alert = session.scalar(select(SupervisoryAlert).where(SupervisoryAlert.task_id == task.id)) if task else None
        case = session.scalar(select(Challan).where(Challan.sighting_id == sighting.id))
        eligible = bool(task and sighting.status == "VIOLATION" and sighting.department_id and
                        assessment.level in {"HIGH", "CRITICAL"} and task.assigned_role == "Supervisory Officer" and
                        (not case or case.status not in {"APPEALED", "CANCELLED", "REJECTED"}))
        if not eligible:
            if alert and alert.superseded_at is None:
                alert.superseded_at = get_local_now()
                if alert.status in {"QUEUED", "RETRY", "BLOCKED"}:
                    alert.status = "SUPPRESSED"
                session.add(AuditEvent(occurred_at=get_local_now(), actor="system",
                    action="SUPERVISORY_ALERT_SUPERSEDED", entity=str(alert.id),
                    department_id=alert.department_id, details={"sighting_id": sighting.id}))
            return
        snapshot = {"plate_number": sighting.payload.get("plate_number", ""),
                    "department": sighting.payload.get("department", ""),
                    "observed_at": sighting.observed_at.isoformat(),
                    "risk_level": assessment.level, "risk_score": assessment.score,
                    "violation_criteria": sighting.payload.get("violation_criteria", ""),
                    "violation_id": sighting.violation_id or ""}
        if alert:
            if alert.status == "SUPPRESSED" and alert.sent_at is None and alert.acknowledged_at is None:
                alert.status, alert.next_attempt_at = "QUEUED", get_local_now()
            alert.superseded_at = None
            if alert.sent_at is None:
                alert.snapshot = snapshot
            return
        now = get_local_now()
        alert = SupervisoryAlert(task_id=task.id, sighting_id=sighting.id,
            department_id=sighting.department_id, status="QUEUED", attempts=0,
            created_at=now, next_attempt_at=now, last_error="", snapshot=snapshot)
        session.add(alert)
        session.flush()
        session.add(AuditEvent(occurred_at=now, actor="system", action="SUPERVISORY_ALERT_QUEUED",
            entity=str(alert.id), department_id=alert.department_id,
            details={"task_id": task.id, "sighting_id": sighting.id}))

    @staticmethod
    def _alert_row(alert):
        return {"id": alert.id, "task_id": alert.task_id, "sighting_id": alert.sighting_id,
                "department_id": alert.department_id, "status": alert.status,
                "attempts": alert.attempts, "channel": "email",
                "recipient_email": alert.recipient_email or "",
                "created_at": alert.created_at.isoformat(),
                "next_attempt_at": alert.next_attempt_at.isoformat(),
                "sent_at": alert.sent_at.isoformat() if alert.sent_at else None,
                "acknowledged_at": alert.acknowledged_at.isoformat() if alert.acknowledged_at else None,
                "acknowledged_by": alert.acknowledged_by,
                "superseded_at": alert.superseded_at.isoformat() if alert.superseded_at else None,
                "last_error": alert.last_error, **alert.snapshot}

    def list_supervisory_alerts(self, status="ALL", limit=100, offset=0):
        with self._lock as session:
            query = select(SupervisoryAlert).order_by(SupervisoryAlert.id.desc())
            if status != "ALL":
                query = query.where(SupervisoryAlert.status == status)
            return [self._alert_row(row) for row in session.scalars(query.offset(offset).limit(limit))]

    def acknowledge_supervisory_alert(self, alert_id, actor, role):
        with self._lock as session:
            alert = session.get(SupervisoryAlert, alert_id)
            if alert is None:
                return None
            if role not in {"Administrator", "Supervisory Officer"}:
                raise PermissionError("Only supervisors and administrators may acknowledge alerts")
            if alert.acknowledged_at is None:
                alert.acknowledged_by, alert.acknowledged_at = actor, get_local_now()
                if alert.status in {"QUEUED", "RETRY", "BLOCKED"}:
                    alert.status = "SUPPRESSED"
                session.add(AuditEvent(occurred_at=get_local_now(), actor=actor,
                    action="SUPERVISORY_ALERT_ACKNOWLEDGED", entity=str(alert.id),
                    department_id=alert.department_id, details={"task_id": alert.task_id}))
            return self._alert_row(alert)

    def retry_supervisory_alert(self, alert_id, actor, note):
        with self._lock as session:
            alert = session.get(SupervisoryAlert, alert_id)
            if alert is None:
                return None
            if alert.status not in {"BLOCKED", "RETRY"} or alert.acknowledged_at or alert.sent_at or alert.superseded_at:
                raise ValueError("Only unsent, current blocked or retryable alerts can be requeued")
            alert.status, alert.next_attempt_at, alert.last_error = "QUEUED", get_local_now(), ""
            session.add(AuditEvent(occurred_at=get_local_now(), actor=actor,
                action="SUPERVISORY_ALERT_REQUEUED", entity=str(alert.id),
                department_id=alert.department_id, details={"note": note}))
            return self._alert_row(alert)

    @staticmethod
    def _evidence_ready(session, sighting_id):
        sighting = session.get(Sighting, sighting_id)
        detection = session.get(Detection, sighting.detection_id) if sighting and sighting.detection_id else None
        recognition = session.get(Recognition, detection.recognition_id) if detection and detection.recognition_id else None
        if not recognition or recognition.review_status != "ACCEPTED":
            return False
        evidence = session.scalar(select(Evidence).where(Evidence.sighting_id == sighting_id).order_by(Evidence.id.desc()))
        if not evidence or not evidence.full_image or not evidence.full_image_sha256:
            return False
        root = settings.snapshots_dir.resolve()
        path = (root / evidence.full_image).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            return False
        return hashlib.sha256(path.read_bytes()).hexdigest() == evidence.full_image_sha256

    def claim_supervisory_alert(self):
        now = get_local_now()
        with self._lock as session:
            # A process can die after SMTP accepts a message. Never silently resend it.
            expired = session.scalars(select(SupervisoryAlert).where(
                SupervisoryAlert.status == "SENDING", SupervisoryAlert.lease_until < now))
            for stale in expired:
                stale.status, stale.claim_token = "UNCERTAIN", None
                stale.last_error = "Worker stopped during delivery; check the provider before any manual action"
                session.add(AuditEvent(occurred_at=now, actor="system", action="SUPERVISORY_ALERT_UNCERTAIN",
                    entity=str(stale.id), department_id=stale.department_id,
                    details={"reason": "delivery lease expired", "attempts": stale.attempts}))
            alert = session.scalar(select(SupervisoryAlert).where(
                SupervisoryAlert.status.in_(["QUEUED", "RETRY"]),
                SupervisoryAlert.next_attempt_at <= now).order_by(SupervisoryAlert.id).limit(1))
            if alert is None:
                return None
            sighting = session.get(Sighting, alert.sighting_id)
            assessment = session.scalar(select(RiskAssessment).where(RiskAssessment.sighting_id == alert.sighting_id))
            case = session.scalar(select(Challan).where(Challan.sighting_id == alert.sighting_id))
            if (not sighting or sighting.status != "VIOLATION" or not assessment or
                assessment.level not in {"HIGH", "CRITICAL"} or alert.superseded_at or alert.acknowledged_at or
                (case and case.status in {"APPEALED", "CANCELLED", "REJECTED"})):
                alert.status, alert.superseded_at = "SUPPRESSED", now
                alert.last_error = "Violation or case no longer qualifies for dispatch"
                return None
            try:
                self.assert_vehicle_source_reviews_clear(sighting.normalized_plate)
            except ValueError:
                alert.status, alert.last_error = "BLOCKED", "Source correction review is unresolved"
                return None
            if not self._evidence_ready(session, sighting.id):
                alert.attempts += 1
                alert.status = "BLOCKED" if alert.attempts >= 5 else "RETRY"
                alert.next_attempt_at = now + timedelta(seconds=30)
                alert.last_error = "Archived evidence is unavailable or failed integrity check"
                return None
            recipient = session.get(User, alert.recipient_user_id) if alert.recipient_user_id else None
            if not recipient or not recipient.active or recipient.role != "Supervisory Officer" or recipient.department_id != alert.department_id:
                recipient = session.scalar(select(User).where(User.active.is_(True),
                    User.role == "Supervisory Officer", User.department_id == alert.department_id).order_by(User.id).limit(1))
            if not recipient or not recipient.email:
                alert.status, alert.last_error = "BLOCKED", "No active supervisory officer is assigned to this department"
                return None
            alert.recipient_user_id, alert.recipient_email = recipient.id, recipient.email
            alert.status, alert.attempts = "SENDING", alert.attempts + 1
            alert.claim_token, alert.lease_until = uuid4().hex, now + timedelta(seconds=90)
            return {**self._alert_row(alert), "claim_token": alert.claim_token}

    def complete_supervisory_alert(self, alert_id, claim_token, result):
        now = get_local_now()
        with self._lock as session:
            alert = session.get(SupervisoryAlert, alert_id)
            if alert is None or alert.status != "SENDING" or alert.claim_token != claim_token:
                return None
            alert.claim_token, alert.lease_until = None, None
            if result.get("success"):
                alert.status, alert.sent_at, alert.last_error = "SENT", now, ""
            else:
                mode = result.get("mode", "uncertain")
                alert.last_error = str(result.get("error") or "Provider did not confirm delivery")[:500]
                if mode in {"not_configured", "auth_error"}:
                    alert.status = "BLOCKED"
                elif mode == "connect_error" and alert.attempts < 5:
                    alert.status = "RETRY"
                    alert.next_attempt_at = now + timedelta(seconds=min(3600, 30 * 2 ** (alert.attempts - 1)))
                else:
                    alert.status = "UNCERTAIN" if mode not in {"connect_error"} else "BLOCKED"
            session.add(AuditEvent(occurred_at=now, actor="system", action="SUPERVISORY_ALERT_" + alert.status,
                entity=str(alert.id), department_id=alert.department_id,
                details={"attempts": alert.attempts, "channel": "email"}))
            return self._alert_row(alert)
