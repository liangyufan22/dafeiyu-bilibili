import tempfile
import unittest
from pathlib import Path
import dafeiyu_bilibili as mod


class BilibiliTest(unittest.TestCase):
    def test_parse_bvid(self):
        self.assertEqual(mod.parse_bvid("看 BV1xx411c7mD 好看"), "BV1xx411c7mD")
        self.assertIsNone(mod.parse_bvid("没有视频号"))

    def test_watchlist_persistence_and_diff(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "w.json"
            w = mod.Watchlist(path)
            w.add_up("42", "up")
            cur = [{"bvid": "BV1xx411c7mD", "title": "new"}]
            self.assertEqual(len(w.diff("42", cur)), 1)
            w.mark_seen("42", "BV1xx411c7mD")
            self.assertEqual(w.diff("42", cur), [])
            w2 = mod.Watchlist(path)
            self.assertIn("42", w2.data["ups"])


if __name__ == "__main__":
    unittest.main()
