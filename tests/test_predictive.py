import unittest
from datetime import datetime, timedelta, timezone

from backend.predictive import misuse_watch


class MisuseWatchTests(unittest.TestCase):
    def test_distinct_days_and_prior_window(self):
        now = datetime(2026, 12, 7, 12, tzinfo=timezone.utc)
        def row(day, key, criteria=()):
            return {"id": key, "observed_at": now - timedelta(days=day), "criteria": criteria}
        result = misuse_watch([row(1, 1, ["OUTSIDE_GEOFENCE"]), row(1, 1),
                               row(8, 3, ["OUTSIDE_GEOFENCE"]), row(20, 4),
                               row(40, 5), row(70, 7)], now)
        self.assertEqual(result["status"], "WATCH")
        self.assertEqual((result["recent_violation_days"], result["previous_violation_days"]), (3, 1))
        self.assertIn("RECURRING_CRITERIA", [signal["code"] for signal in result["signals"]])
        self.assertEqual(result["recent_incidents"], 3)

    def test_sparse_history_abstains(self):
        now = datetime(2026, 12, 7, 12, tzinfo=timezone.utc)
        result = misuse_watch([{"id": 1, "observed_at": now, "criteria": []}], now)
        self.assertEqual(result["status"], "INSUFFICIENT_HISTORY")


if __name__ == "__main__":
    unittest.main()
