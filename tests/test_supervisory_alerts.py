"""Durable supervisory alerts, safe retries and department-scoped APIs."""
import hashlib
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import Mock, patch

import httpx
import numpy as np
from sqlalchemy import func, select

from backend import main
from backend.alert_worker import deliver_one
from backend.config import get_local_now, settings
from backend.db_models import (AuditEvent, Challan, Detection, Sighting,
                               SupervisoryAlert, User)
from backend.storage import DetectionStore
from db_support import authenticated_headers, make_test_engine


class SupervisoryAlertTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.original = {name: getattr(settings, name) for name in
                         ("snapshots_dir", "plate_crops_dir", "evidence_images_dir")}
        root = Path(self.temp.name)
        for name, child in (("snapshots_dir", "images"), ("plate_crops_dir", "images/plates"),
                            ("evidence_images_dir", "images/evidence")):
            object.__setattr__(settings, name, root / child)
        self.store = DetectionStore(make_test_engine())
        self.vehicles = {}
        self.departments = {}
        for code, department in (("A", "Alpha"), ("B", "Beta")):
            vehicle = {"plate_number": f"AJ{code}123", "vehicle_id": code,
                       "department": department, "authorized_areas": "Mzd. Division",
                       "duty_schedule": "24/7", "risk_context": "STANDARD"}
            self.store.add_approved_vehicle(vehicle)
            self.vehicles[code] = vehicle
            with self.store._lock as session:
                self.departments[code] = session.scalar(select(main.Department.id).where(main.Department.name == department))
        self.admin = authenticated_headers(self.store, "Administrator", "alert-admin@test")
        self.supervisor_a = authenticated_headers(self.store, "Supervisory Officer", "alert-a@test", self.departments["A"])
        self.supervisor_b = authenticated_headers(self.store, "Supervisory Officer", "alert-b@test", self.departments["B"])
        self.transport = authenticated_headers(self.store, "Transport Officer", "alert-transport@test", self.departments["A"])
        self.patch_store = patch.object(main, "store", self.store)
        self.patch_store.start()
        self.client = httpx.AsyncClient(transport=httpx.ASGITransport(app=main.app), base_url="http://test")

    async def asyncTearDown(self):
        await self.client.aclose()
        self.patch_store.stop()
        self.store.engine.dispose()
        for name, value in self.original.items():
            object.__setattr__(settings, name, value)
        self.temp.cleanup()

    def capture(self, code="A", key="one", evidence=True, criteria="OUTSIDE_GEOFENCE|OUTSIDE_DUTY_HOURS",
                status="VIOLATION"):
        vehicle = self.vehicles[code]
        when = datetime(2026, 11, 15, 12, tzinfo=timezone.utc) + timedelta(hours=len(key))
        self.store._append("vehicle_events_path", {"event_id": f"event-{key}", "camera_id": "TEST",
            "timestamp": when.isoformat(), "vehicle_count": 1})
        self.store._append("plate_recognition_path", {"recognition_id": f"rec-{key}",
            "detection_event_id": f"event-{key}", "final_text": vehicle["plate_number"],
            "review_status": "ACCEPTED", "confidence": .95, "timestamp": when.isoformat()})
        frame = np.zeros((80, 160, 3), dtype=np.uint8)
        saved, reason = self.store.save(frame, {"plate_number": vehicle["plate_number"],
            "recognition_id": f"rec-{key}", "confidence": .95, "bbox": [1, 1, 40, 20]},
            None, None, None, "car", "Poonch Division", vehicle,
            {"status": status, "violation_criteria": criteria}, when)
        self.assertTrue(saved, reason)
        with self.store._lock as session:
            sighting = session.scalar(select(Sighting).where(Sighting.record_key == f"rec-{key}"))
            sighting_id = sighting.id
            violation_id = sighting.violation_id
            image = sighting.payload["image"]
        if evidence:
            path = settings.snapshots_dir / image
            self.store._append("evidence_path", {"evidence_id": f"evd-{key}",
                "department": vehicle["department"], "related_violation_id": violation_id,
                "full_image": image, "full_image_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "review_status": "CAPTURED"})
        return sighting_id

    async def test_atomic_queue_and_duplicate_capture(self):
        sighting_id = self.capture()
        with self.store._lock as session:
            self.store._sync_alert_for_sighting(session, session.get(Sighting, sighting_id))
        rows = self.store.list_supervisory_alerts()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["status"], "QUEUED")
        with self.store._lock as session:
            self.assertEqual(session.scalar(select(func.count()).select_from(SupervisoryAlert)), 1)
        with patch.object(self.store, "_sync_alert_for_sighting", side_effect=RuntimeError("queue failure")):
            with self.assertRaises(RuntimeError):
                self.capture("B", "rollback", evidence=False)
        with self.store._lock as session:
            self.assertIsNone(session.scalar(select(Detection).where(Detection.record_key == "rec-rollback")))
        self.assertEqual(len(self.store.list_supervisory_alerts()), 1)

    async def test_low_risk_and_review_only_do_not_queue(self):
        self.capture("A", "low", evidence=False, criteria="OUTSIDE_DUTY_HOURS")
        self.capture("B", "review", evidence=False, status="REVIEW_REQUIRED")
        self.assertEqual(self.store.list_supervisory_alerts(), [])

    async def test_sent_once_and_acknowledged_separately(self):
        self.capture()
        sender = Mock(return_value={"success": True, "mode": "smtp_live"})
        delivered = deliver_one(self.store, sender)
        self.assertEqual(delivered["status"], "SENT")
        self.assertEqual(sender.call_count, 1)
        self.assertEqual(sender.call_args.kwargs["recipient_email"], "alert-a@test")
        self.assertIn("review request, not an issued penalty", sender.call_args.kwargs["plain_text"])
        self.assertIsNone(deliver_one(self.store, sender))
        self.assertEqual(sender.call_count, 1)
        response = await self.client.patch(f"/api/alerts/{delivered['id']}/acknowledge", headers=self.supervisor_a)
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["acknowledged_by"], "alert-a@test")
        self.assertEqual(response.json()["status"], "SENT")
        with self.store._lock as session:
            actions = list(session.scalars(select(AuditEvent.action).where(AuditEvent.action.like("SUPERVISORY_ALERT_%"))))
        self.assertIn("SUPERVISORY_ALERT_SENT", actions)
        self.assertIn("SUPERVISORY_ALERT_ACKNOWLEDGED", actions)

    async def test_source_change_between_claim_and_delivery_blocks_sender(self):
        self.capture()
        sender = Mock(return_value={"success": True})
        with patch.object(self.store, "assert_vehicle_source_reviews_clear", side_effect=[None, ValueError("Source changed")]):
            self.assertIsNone(deliver_one(self.store, sender))
        sender.assert_not_called()
        self.assertEqual(self.store.list_supervisory_alerts()[0]["status"], "BLOCKED")

    async def test_missing_or_tampered_evidence_never_sends(self):
        sighting_id = self.capture(evidence=False)
        sender = Mock(return_value={"success": True})
        self.assertIsNone(deliver_one(self.store, sender))
        sender.assert_not_called()
        row = self.store.list_supervisory_alerts()[0]
        self.assertEqual(row["status"], "RETRY")
        with self.store._lock as session:
            sighting = session.get(Sighting, sighting_id)
            image = sighting.payload["image"]
            (settings.snapshots_dir / image).write_bytes(b"changed after capture")
            session.get(SupervisoryAlert, row["id"]).next_attempt_at = get_local_now()
        self.store._append("evidence_path", {"evidence_id": "evd-tampered", "department": "Alpha",
            "related_violation_id": f"VIOL-rec-one", "full_image": image,
            "full_image_sha256": "0" * 64, "review_status": "CAPTURED"})
        self.assertIsNone(deliver_one(self.store, sender))
        sender.assert_not_called()

    async def test_safe_retry_restart_and_uncertain_lease(self):
        self.capture()
        first = deliver_one(self.store, Mock(return_value={"success": False, "mode": "connect_error", "error": "offline"}))
        self.assertEqual(first["status"], "RETRY")
        with self.store._lock as session:
            session.get(SupervisoryAlert, first["id"]).next_attempt_at = get_local_now()
        restarted = DetectionStore(self.store.engine)
        second = deliver_one(restarted, Mock(return_value={"success": True}))
        self.assertEqual(second["status"], "SENT")
        self.assertEqual(second["id"], first["id"])
        self.capture("B", "uncertain")
        claimed = self.store.claim_supervisory_alert()
        self.assertEqual(claimed["status"], "SENDING")
        with self.store._lock as session:
            session.get(SupervisoryAlert, claimed["id"]).lease_until = get_local_now() - timedelta(seconds=1)
        sender = Mock(return_value={"success": True})
        self.assertIsNone(deliver_one(self.store, sender))
        sender.assert_not_called()
        self.assertEqual(self.store.list_supervisory_alerts()[0]["status"], "UNCERTAIN")

    async def test_case_appeal_and_reclassification_suppress_pending(self):
        sighting_id = self.capture()
        with self.store._lock as session:
            sighting = session.get(Sighting, sighting_id)
            session.add(Challan(reference="TEST-APPEAL", vehicle_id=sighting.vehicle_id,
                sighting_id=sighting.id, department_id=sighting.department_id, status="APPEALED",
                version=1, fine_amount=0, created_at=get_local_now(), created_by="test",
                prepared_by="test", snapshot={}))
        sender = Mock(return_value={"success": True})
        self.assertIsNone(deliver_one(self.store, sender))
        sender.assert_not_called()
        self.assertEqual(self.store.list_supervisory_alerts()[0]["status"], "SUPPRESSED")
        self.capture("B", "reviewed")
        with self.store._lock as session:
            b = session.scalar(select(Sighting).where(Sighting.record_key == "rec-reviewed"))
            b.status = "LAWFUL"
            self.store._sync_alert_for_sighting(session, b)
        self.assertEqual(self.store.list_supervisory_alerts()[0]["status"], "SUPPRESSED")

    async def test_department_scope_and_role_permissions(self):
        self.capture("A", "alpha")
        self.capture("B", "beta")
        a = (await self.client.get("/api/alerts", headers=self.supervisor_a)).json()
        b = (await self.client.get("/api/alerts", headers=self.supervisor_b)).json()
        all_rows = (await self.client.get("/api/alerts", headers=self.admin)).json()
        self.assertEqual([row["department"] for row in a], ["Alpha"])
        self.assertEqual([row["department"] for row in b], ["Beta"])
        self.assertEqual(len(all_rows), 2)
        self.assertEqual((await self.client.get("/api/alerts", headers=self.transport)).status_code, 403)
        self.assertEqual((await self.client.get("/api/alerts")).status_code, 401)
        self.assertEqual((await self.client.patch(f"/api/alerts/{b[0]['id']}/acknowledge", headers=self.supervisor_a)).status_code, 404)
        self.assertEqual((await self.client.post(f"/api/alerts/{a[0]['id']}/retry", headers=self.supervisor_a,
            json={"note": "Checked SMTP configuration"})).status_code, 403)
        with self.store._lock as session:
            session.get(SupervisoryAlert, a[0]["id"]).status = "BLOCKED"
        response = await self.client.post(f"/api/alerts/{a[0]['id']}/retry", headers=self.admin,
            json={"note": "Checked SMTP configuration"})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["status"], "QUEUED")
