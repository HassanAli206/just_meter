import unittest
from backend.observation import parse_recording_start, provenance, review_only


class ObservationTimeTests(unittest.TestCase):
    def test_missing_start_does_not_use_processing_time(self):
        record = provenance("RECORDED_VIDEO", offset_ms=2000)
        self.assertIsNone(record["captured_at"])
        self.assertEqual(record["time_trust"], "UNKNOWN")
        self.assertTrue(review_only(record))

    def test_invalid_or_naive_recording_start_is_rejected(self):
        for value in ("invalid", "2020-01-01T12:00:00", "2999-01-01T12:00:00Z"):
            with self.assertRaises(ValueError):
                parse_recording_start(value)

    def test_unavailable_or_invalid_pts_does_not_invent_capture_time(self):
        for offset in (None, float("nan"), -1):
            record = provenance("RECORDED_VIDEO", recording_start=parse_recording_start("2020-01-01T12:00:00Z"), offset_ms=offset)
            self.assertIsNone(record["captured_at"])

    def test_live_receipt_is_explicitly_an_estimate(self):
        record = provenance("LIVE_FRAME")
        self.assertEqual(record["time_trust"], "SERVER_RECEIPT_ESTIMATE")
        self.assertIsNone(record["captured_at"])
        self.assertFalse(review_only(record))
