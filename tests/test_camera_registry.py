import unittest
from datetime import timedelta
from unittest.mock import patch

import httpx
import numpy as np
from sqlalchemy import select, func

from backend import main
from backend.config import get_local_now
from backend.db_models import VideoImport, VehicleEvent, Evidence, Recognition
from backend.storage import DetectionStore
from db_support import make_test_engine, authenticated_headers, register_test_camera


class Capture:
    def __init__(self):
        self.index = -1

    def isOpened(self):
        return True

    def read(self):
        self.index += 1
        return (True, np.zeros((80, 160, 3), dtype=np.uint8)) if self.index < 2 else (False, None)

    def get(self, prop):
        return self.index * 1000

    def release(self):
        pass


DETECTIONS = ([{"label": "car", "confidence": .99, "bbox": [0, 0, 150, 70]}],
              [{"plate_number": "AJK123", "confidence": .99, "bbox": [20, 20, 60, 40]}])


class CameraRegistryTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.store = DetectionStore(make_test_engine())
        self.patch = patch.object(main, "store", self.store)
        self.patch.start()
        self.client = httpx.AsyncClient(transport=httpx.ASGITransport(app=main.app, raise_app_exceptions=False), base_url="http://test")
        self.admin = authenticated_headers(self.store, "Administrator", "camera-admin@test")
        self.other = authenticated_headers(self.store, "Administrator", "other-admin@test")
        self.camera = register_test_camera(self.store, "CAM-TEST", "camera-admin@test")

    async def asyncTearDown(self):
        await self.client.aclose()
        self.patch.stop()
        self.store.engine.dispose()

    async def upload(self, **changes):
        data = dict(camera_id="CAM-TEST", camera_area="Mzd. Division", sample_every_n_frames="1", max_analyzed_frames="2")
        data.update(changes)
        return await self.client.post("/api/camera/analyze-video", headers=self.admin,
            data=data, files={"file": ("clip.mp4", b"synthetic camera replay", "video/mp4")})

    def counts(self):
        with self.store._lock as session:
            return [session.scalar(select(func.count()).select_from(model)) for model in (VehicleEvent, Recognition, Evidence)]

    async def test_completed_replay_returns_same_ids_and_skips_inference(self):
        with patch.object(main.cv2, "VideoCapture", side_effect=lambda _: Capture()), patch.object(main.detectors, "detect", return_value=DETECTIONS):
            first = await self.upload()
        self.assertEqual(first.status_code, 200, first.text)
        counts = self.counts()
        with patch.object(main.detectors, "detect", side_effect=AssertionError("Replay inferred again")):
            second = await self.upload()
        self.assertEqual(second.status_code, 200, second.text)
        self.assertTrue(second.json()["replayed"])
        self.assertEqual(first.json()["events"], second.json()["events"])
        self.assertEqual(self.counts(), counts)
        recognition = first.json()["events"][0]["plates"][0]["recognition_id"]
        reviewed = await self.client.patch(f"/api/anpr/recognitions/{recognition}", headers=self.admin,
            json={"status": "ACCEPTED", "corrected_text": "AJK123", "notes": "Synthetic visual review"})
        self.assertEqual(reviewed.status_code, 200, reviewed.text)
        self.assertFalse(reviewed.json()["enforcement"]["saved"])
        self.assertEqual(self.store.latest_government_sightings(), [])
        self.assertEqual((await self.upload(recording_start="2020-01-01T00:00:00Z")).status_code, 409)

    async def test_failed_upload_resumes_only_unsaved_frames(self):
        class ReversedPTS(Capture):
            def get(self, prop):
                return 1000 if self.index == 0 else 500

        with patch.object(main.cv2, "VideoCapture", side_effect=lambda _: ReversedPTS()), patch.object(main.detectors, "detect", side_effect=[DETECTIONS, RuntimeError("Interrupted")]):
            response = await self.upload()
        self.assertEqual(response.status_code, 500)
        self.assertEqual(self.counts(), [1, 1, 1])
        with patch.object(main.cv2, "VideoCapture", side_effect=lambda _: ReversedPTS()), patch.object(main.detectors, "detect", return_value=DETECTIONS) as detect:
            response = await self.upload()
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(detect.call_count, 1)
        self.assertEqual(self.counts(), [2, 2, 2])
        self.assertIsNone(response.json()["events"][1]["frame_offset_ms"])

    async def test_failed_evidence_transaction_does_not_leave_partial_records(self):
        with patch.object(main.cv2, "VideoCapture", side_effect=lambda _: Capture()), patch.object(main.detectors, "detect", return_value=DETECTIONS), patch.object(self.store, "save_evidence", side_effect=RuntimeError("Archive failed")):
            self.assertEqual((await self.upload()).status_code, 500)
        self.assertEqual(self.counts(), [0, 0, 0])
        with self.store._lock as session:
            self.assertEqual(session.scalar(select(VideoImport)).frames, {})

    async def test_admission_and_area_spoofing_block_before_inference(self):
        with patch.object(main.detectors, "detect", side_effect=AssertionError("Admission failed")):
            self.assertEqual((await self.upload(camera_id="UNKNOWN")).status_code, 403)
            self.assertEqual((await self.upload(camera_area="Poonch Division")).status_code, 422)
            for path in ("/camera/frame", "/api/camera/analyze", "/api/camera/analyze-video"):
                response = await self.client.post(path, headers=self.other, data={"camera_id": "CAM-TEST", "camera_area": "Mzd. Division"}, files={"file": ("clip.mp4", b"test", "video/mp4")})
                self.assertEqual(response.status_code, 403, response.text)
        self.assertEqual(self.counts(), [0, 0, 0])

    async def test_registry_roles_revision_validation_and_disabled_camera(self):
        officer = authenticated_headers(self.store, "Transport Officer", "officer@test")
        self.assertEqual((await self.client.get("/api/camera-registry", headers=officer)).status_code, 403)
        body = {key: value for key, value in self.camera.items() if key not in {"camera_id", "revision"}}
        body.update(expected_revision=0, active=False)
        self.assertEqual((await self.client.put("/api/camera-registry/CAM-TEST", headers=self.admin, json=body)).status_code, 409)
        body["expected_revision"] = 1
        self.assertEqual((await self.client.put("/api/camera-registry/CAM-TEST", headers=self.admin, json=body)).status_code, 200)
        self.assertEqual((await self.upload()).status_code, 403)

    async def test_processing_lease_and_restart_preserve_frames(self):
        claim = self.store.claim_video("a" * 64, {"camera": "test"})
        with self.assertRaises(main.HTTPException) as caught:
            self.store.claim_video("a" * 64, {"camera": "test"})
        self.assertEqual(caught.exception.status_code, 409)
        with self.store._lock as session:
            row = session.get(VideoImport, "a" * 64)
            row.lease_until = get_local_now() - timedelta(minutes=1)
            row.frames = {"0": {"event_id": "existing"}}
        restarted = DetectionStore(self.store.engine)
        resumed = restarted.claim_video("a" * 64, {"camera": "test"})
        self.assertNotEqual(claim["token"], resumed["token"])
        self.assertEqual(resumed["frames"]["0"]["event_id"], "existing")
        with self.assertRaises(main.HTTPException):
            self.store.finish_video("a" * 64, claim["token"], {})
