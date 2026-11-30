import copy
import unittest
from unittest.mock import patch

import httpx
import numpy as np
from sqlalchemy import select

from backend import main
from backend.access import principal_context
from backend.compliance_engine import evaluate_compliance
from backend.db_models import SourceReassessment, SourceReassessmentReview, Sighting, Vehicle, Department
from backend.duty_verification import merge_duty
from backend.reconciliation import Resolution
from backend.storage import DetectionStore
from db_support import make_test_engine, authenticated_headers
from test_duty_verification import example, apply, confirm, CAPTURE
from test_challan_workflow import prepare, act, principal


class SourceReassessmentTests(unittest.TestCase):
    def setUp(self):
        self.store = DetectionStore(make_test_engine())
        self.data = example()
        apply(self.store, self.data)
        confirm(self.store)
        vehicle = self.store.find_approved_vehicle("AJK123")
        base = evaluate_compliance(vehicle, "Mzd. Division", CAPTURE)
        decision = merge_duty(base, self.store.verify_vehicle_duty("AJK123", CAPTURE, "Mzd. Division"))
        self.store.save(np.zeros((80, 160, 3), dtype=np.uint8),
            {"plate_number": "AJK123", "confidence": .99, "bbox": [1, 1, 90, 30]},
            None, None, None, "car", "Mzd. Division", vehicle, decision, CAPTURE)
        with self.store._lock as session:
            self.sighting = session.scalar(select(Sighting)).id
            self.original = copy.deepcopy(session.get(Sighting, self.sighting).payload)

    def tearDown(self):
        self.store.engine.dispose()

    def change(self):
        self.data["batch_id"] = "late-correction"
        self.data["exported_at"] = "2026-10-07T13:00:00+05:00"
        self.data["duty_slips"][0]["status"] = "CANCELLED"
        return apply(self.store, self.data)

    def decide(self, row, decision="KEEP_ORIGINAL"):
        return self.store.review_source_reassessment(row["id"], Resolution(basis_digest=row["basis_digest"],
            decision=decision, notes="Reviewed original evidence and later source changes"), "supervisor@test")

    def test_late_change_queues_without_rewriting_original_and_replay_is_idempotent(self):
        self.change()
        rows = self.store.source_reassessments()["items"]
        self.assertEqual(len(rows), 1)
        self.assertTrue(any(change["after"].get("status") == "CANCELLED" for change in rows[0]["snapshot"]["later_changes"]))
        self.assertEqual(rows[0]["snapshot"]["original"], self.original)
        self.assertEqual(self.store.duty_observation(self.sighting)["current"], self.original)
        apply(self.store, self.data)
        self.assertEqual(len(self.store.source_reassessment_history(self.sighting)), 1)

    def test_coverage_refresh_appends_and_rejects_stale_decisions(self):
        self.change()
        old = self.store.source_reassessments()["items"][0]
        confirm(self.store, revision=2)
        with self.assertRaisesRegex(ValueError, "changed"):
            self.decide(old)
        history = self.store.source_reassessment_history(self.sighting)
        self.assertEqual(len(history), 2)
        self.assertTrue(history[0]["stale"])
        self.assertFalse(history[1]["stale"])
        result = self.decide(history[1], "REQUEST_CORRECTION")
        self.assertEqual(result["status"], "REQUEST_CORRECTION")
        with self.store._lock as session:
            with self.assertRaisesRegex(ValueError, "unresolved"):
                self.store.assert_source_reviews_clear(session, [session.get(Sighting, self.sighting)])

    def test_reviews_and_snapshots_are_append_only_and_cannot_be_resubmitted(self):
        self.change()
        row = self.store.source_reassessments()["items"][0]
        self.decide(row)
        self.assertEqual(self.store.source_reassessments()["total"], 0)
        with self.assertRaisesRegex(ValueError, "immutable"):
            self.decide(row)
        for model in (SourceReassessment, SourceReassessmentReview):
            with self.assertRaisesRegex(ValueError, "cannot be changed"):
                with self.store._lock as session:
                    session.delete(session.scalar(select(model)))

    def test_manual_warning_dispatch_is_held_before_provider_calls(self):
        from backend.models import ViolationNotificationRequest
        self.change()
        with patch.object(main, "store", self.store):
            with self.assertRaises(main.HTTPException) as caught:
                main._dispatch_violation_notification(ViolationNotificationRequest(plate_number="AJK123", channel="email"))
        self.assertEqual(caught.exception.status_code, 409)
        self.assertIn("Source correction", caught.exception.detail)

    def test_failed_or_preview_import_does_not_queue(self):
        from backend.vims_schema import VimsBatch
        self.data["batch_id"] = "preview"
        self.data["exported_at"] = "2026-10-07T13:00:00+05:00"
        self.store.vims_sync(VimsBatch.model_validate(self.data), "admin", preview=True)
        self.assertEqual(self.store.source_reassessments()["total"], 0)
        with self.assertRaises(ValueError):
            self.store.vims_sync(VimsBatch.model_validate(self.data), "admin", expected_revision=0)
        self.assertEqual(self.store.source_reassessments()["total"], 0)


class ReassessmentCaseTests(unittest.TestCase):
    def setUp(self):
        self.store = DetectionStore(make_test_engine())
        self.vehicle = prepare(self.store)
        self.draft = self.store.create_challan_draft(self.vehicle, "preparer@test")
        self.approved = act(self.store, self.draft, "approve")
        self.issued = act(self.store, self.approved, "issue", principal("Transport Officer", "issuer@test"))
        self.document = self.store.challan_document(self.issued["id"])

    def tearDown(self):
        self.store.engine.dispose()

    def test_no_source_change_preserves_legacy_approval_fingerprint(self):
        from backend.db_models import Challan
        from backend.challan_store import fingerprint
        with self.store._lock as session:
            case = session.get(Challan, self.issued["id"])
            legacy = dict(case.snapshot)
            legacy.pop("source_reviews", None)
            case.snapshot, case.fingerprint = legacy, fingerprint(legacy)
        self.assertFalse(self.store.challan_detail(self.issued["id"])["changed_since_approval"])

    def test_import_holds_formal_dispatch_but_preserves_archive_and_cancel_path(self):
        data = example()
        data["vehicles"][0]["link_existing"] = True
        apply(self.store, data)
        self.assertEqual(self.store.source_reassessments()["total"], 4)
        self.assertIsNone(self.store.issued_challan_data("AJK123", self.issued["reference"]))
        self.assertIsNone(self.store.issued_challan_data("AJK123"))
        self.assertEqual(self.store.challan_document(self.issued["id"]), self.document)
        current = self.store.challan_detail(self.issued["id"])
        self.assertTrue(current["changed_since_approval"])
        cancelled = act(self.store, current, "cancel")
        self.assertEqual(cancelled["status"], "CANCELLED")

    def test_source_change_blocks_approval_and_clearing_still_requires_new_fingerprint(self):
        # Start a separate approved case without changing its evidence basis.
        from backend.db_models import Challan
        with self.store._lock as session:
            case = session.get(Challan, self.issued["id"])
            case.status = "APPROVED"
        data = example(); data["vehicles"][0]["link_existing"] = True
        apply(self.store, data)
        current = self.store.challan_detail(self.issued["id"])
        with self.assertRaisesRegex(ValueError, "unresolved"):
            act(self.store, current, "issue")
        for row in self.store.source_reassessments()["items"]:
            self.store.review_source_reassessment(row["id"], Resolution(basis_digest=row["basis_digest"],
                decision="KEEP_ORIGINAL", notes="Independent review retained the original conclusion"), "other@test")
        with self.assertRaisesRegex(ValueError, "Approved case data changed"):
            act(self.store, self.store.challan_detail(current["id"]), "issue")


class ReassessmentAccessTests(unittest.IsolatedAsyncioTestCase):
    async def test_department_isolation_and_review_roles(self):
        store = DetectionStore(make_test_engine())
        try:
            vehicle = prepare(store)
            data = example(); data["vehicles"][0]["link_existing"] = True
            data["departments"][0].update(name="Original department", link_existing=True)
            apply(store, data)
            with store._lock as session:
                item = session.get(Vehicle, vehicle)
                other = Department(name="Other department"); session.add(other); session.flush()
                own_id, other_id = item.department_id, other.id
            admin = authenticated_headers(store, "Administrator", "admin-review@test")
            wrong = authenticated_headers(store, "Supervisory Officer", "wrong@test", other_id)
            own = authenticated_headers(store, "Supervisory Officer", "own@test", own_id)
            transport = authenticated_headers(store, "Transport Officer", "transport@test", own_id)
            with patch.object(main, "store", store):
                async with httpx.AsyncClient(transport=httpx.ASGITransport(app=main.app), base_url="http://test") as client:
                    rows = (await client.get("/api/source-reassessments", headers=admin)).json()["items"]
                    self.assertEqual((await client.get("/api/source-reassessments", headers=wrong)).json()["total"], 0)
                    row = rows[0]
                    body = {"basis_digest": row["basis_digest"], "decision": "KEEP_ORIGINAL", "notes": "Supporting evidence reviewed by the officer"}
                    path = f"/api/source-reassessments/{row['id']}/review"
                    self.assertEqual((await client.post(path, headers=wrong, json=body)).status_code, 404)
                    self.assertEqual((await client.post(path, headers=transport, json=body)).status_code, 403)
                    self.assertEqual((await client.post(path, headers=own, json=body)).status_code, 200)
                    self.assertEqual((await client.post(path, headers=own, json=body)).status_code, 409)
        finally:
            store.engine.dispose()
