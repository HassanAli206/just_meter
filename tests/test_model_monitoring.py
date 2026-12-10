from datetime import timedelta
import unittest
from unittest.mock import patch

import httpx
from sqlalchemy.orm import Session

from backend import main
from backend.config import get_local_now
from backend.db_models import Recognition, VehicleEvent
from backend.model_monitoring import model_monitoring_snapshot
from backend.storage import DetectionStore
from db_support import authenticated_headers, make_test_engine


class ModelMonitoringTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.store = DetectionStore(make_test_engine())
        self.patch = patch.object(main, "store", self.store)
        self.patch.start()
        self.client = httpx.AsyncClient(transport=httpx.ASGITransport(app=main.app), base_url="http://testserver")

    async def asyncTearDown(self):
        await self.client.aclose()
        self.patch.stop()
        self.store.engine.dispose()

    def seed(self):
        now = get_local_now() - timedelta(hours=1)
        with Session(self.store.engine) as session:
            session.add_all([
                Recognition(record_key="ANPR-A", payload={"camera_id": "CAM-001", "ocr_model": "ocr-v1",
                            "reviewer": "reviewer@test", "normalized_text": "AJK123", "final_text": "AJK128"},
                            observed_at=now, plate_number="AJK128", confidence=.91, review_status="ACCEPTED"),
                Recognition(record_key="ANPR-B", payload={"camera_id": "CAM-001", "ocr_model": "ocr-v1"},
                            observed_at=now, plate_number="ABC123", confidence=.61, review_status="REVIEW_REQUIRED"),
                Recognition(record_key="ANPR-C", payload={"camera_id": "CAM-002", "ocr_model": "ocr-v2",
                            "reviewer": "reviewer@test"}, observed_at=now, plate_number="XYZ123",
                            confidence=.4, review_status="REJECTED"),
                VehicleEvent(record_key="DET-A", payload={"model_name": "yolo11n.pt", "model_version": "YOLO11"},
                             observed_at=now, camera_id="CAM-001", vehicle_count=2),
                VehicleEvent(record_key="DET-B", payload={"model_name": "yolo11n.pt", "model_version": "YOLO11"},
                             observed_at=now, camera_id="CAM-002", vehicle_count=1),
            ])
            session.commit()

    async def test_counts_filters_and_accuracy_boundary(self):
        self.seed()
        data = model_monitoring_snapshot(self.store.engine)
        self.assertEqual(data["recognitions"]["count"], 3)
        self.assertEqual([band["count"] for band in data["recognitions"]["confidence"]["bands"]], [1, 1, 0, 1])
        self.assertEqual(data["recognitions"]["human_reviewed"], 2)
        self.assertEqual(data["recognitions"]["human_corrected"], 1)
        self.assertEqual(data["detection"]["frames"], 2)
        self.assertEqual(data["detection"]["vehicle_boxes"], 3)
        self.assertEqual(data["accuracy"]["status"], "NOT_MEASURED")
        filtered = model_monitoring_snapshot(self.store.engine, camera_id="CAM-001")
        self.assertEqual(filtered["recognitions"]["count"], 2)
        self.assertEqual(filtered["detection"]["frames"], 1)
        self.assertEqual(len(filtered["cameras"]), 1)
        self.assertEqual(filtered["cameras"][0]["frames"], 1)

    async def test_api_authorization_and_window_validation(self):
        self.assertEqual((await self.client.get("/api/model-monitoring")).status_code, 401)
        officer = authenticated_headers(self.store, "Transport Officer", "officer@monitor.test")
        self.assertEqual((await self.client.get("/api/model-monitoring", headers=officer)).status_code, 403)
        auditor = authenticated_headers(self.store, "Auditor", "auditor@monitor.test")
        self.assertEqual((await self.client.get("/api/model-monitoring", headers=auditor)).status_code, 200)
        self.assertEqual((await self.client.get("/api/model-monitoring?days=8", headers=auditor)).status_code, 400)
