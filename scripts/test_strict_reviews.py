"""Regression tests for the strict queue and the primary grading table."""
import json
import unittest
from copy import deepcopy

import run_strict_top50 as queue
import update_readme_10_of_10 as progress


class StrictReviewTests(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads(queue.OUT.read_text())["records"]

    def test_published_scores_and_queued_rows(self):
        for row in self.rows:
            with self.subTest(rank=row["rank"]):
                if row["status"] == "queued":
                    self.assertFalse(any(row["gates"].values()))
                    self.assertIsNone(row["strict_combined"])
                elif row.get("strict_report"):
                    data = json.loads((queue.ROOT / row["strict_report"]).read_text())
                    queue.validate_review(data, row)
                    for key in ("exterior", "interior", "combined"):
                        self.assertEqual(data[key], row["strict_" + key])
                    self.assertEqual(progress.strict_public_grade(row["asset"], "stale"), "—")
                    self.assertEqual(progress.strict_public_grade(row["asset"], row["asset_sha256"]),
                                     row["strict_cell"])

    def test_rejects_stale_incomplete_or_inconsistent_report(self):
        row = next(r for r in self.rows if r.get("strict_report"))
        data = json.loads((queue.ROOT / row["strict_report"]).read_text())
        for change in ({"asset_sha256": "stale"}, {"gates": {}}, {"sources": {}},
                       {"combined": -1}, {"interior": -1}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                queue.validate_review({**data, **change}, row)
        broken = deepcopy(data)
        next(iter(broken["criteria"]["exterior"].values()))["views"] = ["missing"]
        with self.assertRaises(ValueError):
            queue.validate_review(broken, row)


if __name__ == "__main__":
    unittest.main()
