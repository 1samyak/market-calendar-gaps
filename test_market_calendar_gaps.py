import unittest
from market_calendar_gaps import audit

class AuditTests(unittest.TestCase):
    def test_all(self):
        result = audit({'sessions': [{'open': '2026-01-02T09:00:00+00:00', 'close': '2026-01-02T09:03:00+00:00'}], 'interval_seconds': 60, 'bars': ['2026-01-02T09:00:00+00:00', '2026-01-02T09:01:00+00:00', '2026-01-02T09:02:00+00:00']})
        self.assertEqual(result["issues"], [])
    def test_missing(self):
        result = audit({'sessions': [{'open': '2026-01-02T09:00:00+00:00', 'close': '2026-01-02T09:03:00+00:00'}], 'interval_seconds': 60, 'bars': ['2026-01-02T09:00:00+00:00', '2026-01-02T09:02:00+00:00']})
        self.assertEqual(result["missing"], 1)
    def test_at_close(self):
        result = audit({'sessions': [{'open': '2026-01-02T09:00:00+00:00', 'close': '2026-01-02T09:03:00+00:00'}], 'interval_seconds': 60, 'bars': ['2026-01-02T09:00:00+00:00', '2026-01-02T09:01:00+00:00', '2026-01-02T09:02:00+00:00', '2026-01-02T09:03:00+00:00']})
        self.assertEqual(result["issues"][0]["type"], 'outside_expected_grid')
    def test_early_close(self):
        result = audit({'sessions': [{'open': '2026-01-02T09:00:00+00:00', 'close': '2026-01-02T09:01:00+00:00'}], 'interval_seconds': 60, 'bars': ['2026-01-02T09:00:00+00:00']})
        self.assertEqual(result["expected"], 1)
    def test_duplicate(self):
        result = audit({'sessions': [{'open': '2026-01-02T09:00:00+00:00', 'close': '2026-01-02T09:03:00+00:00'}], 'interval_seconds': 60, 'bars': ['2026-01-02T09:00:00+00:00', '2026-01-02T09:00:00+00:00', '2026-01-02T09:01:00+00:00', '2026-01-02T09:02:00+00:00']})
        self.assertEqual(result["issues"][0]["type"], 'duplicate_bar')
    def test_overlap(self):
        with self.assertRaises((ValueError, KeyError, TypeError)):
            audit({'sessions': [{'open': '2026-01-02T09:00:00+00:00', 'close': '2026-01-02T09:03:00+00:00'}, {'open': '2026-01-02T09:01:00+00:00', 'close': '2026-01-02T09:03:00+00:00'}], 'interval_seconds': 60, 'bars': []})
    def test_partial(self):
        result = audit({'sessions': [{'open': '2026-01-02T09:00:00+00:00', 'close': '2026-01-02T09:01:30+00:00'}], 'interval_seconds': 60, 'bars': ['2026-01-02T09:00:00+00:00', '2026-01-02T09:01:00+00:00']})
        self.assertEqual(result["expected"], 2)
    def test_bad_interval(self):
        with self.assertRaises((ValueError, KeyError, TypeError)):
            audit({'sessions': [], 'interval_seconds': 0, 'bars': []})

if __name__ == "__main__":
    unittest.main()
