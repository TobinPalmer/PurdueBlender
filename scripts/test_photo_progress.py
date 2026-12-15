"""Regression checks for the photographic progress table."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import update_readme_10_of_10 as progress


class PhotoProgressTests(unittest.TestCase):
    def setUp(self):
        self.digest = hashlib.sha256(b"BLENDER").hexdigest()
        self.entry = dict(exterior=9.1, interior=9.2, asset_sha256=self.digest)

    def test_game_readiness_is_hash_bound(self):
        status = progress.game_status
        row = dict(sha256=self.digest, authored=2, surfaces=3, stale=False)
        records = {"hall": row}
        self.assertEqual(status("missing", self.digest, records), "Untested")
        self.assertEqual(status("hall", "changed", records), "Retest required")
        self.assertEqual(status("hall", self.digest, records), "Partial · 5 tested")
        row.update(authored=0, surfaces=0)
        self.assertEqual(status("hall", self.digest, records), "No targets")
        row.update(stale=True)
        self.assertEqual(status("hall", self.digest, records), "Stale surfaces")

    def test_standalone_counts_and_stale_assets(self):
        text = """<!-- standalone-reviews:start -->
| GIS ID | Library | Owner | Overlap | Grade |
| --- | --- | --- | --- | --- |
| 800 | [Hall](modular/buildings/hall.blend) | Kyle | 99% | old |
<!-- standalone-reviews:end -->"""
        with tempfile.TemporaryDirectory() as tmp, patch.object(progress, "ROOT", Path(tmp)):
            path = Path(tmp) / "modular/buildings/hall.blend"
            path.parent.mkdir(parents=True)
            path.write_bytes(b"BLENDER")
            report = Path(tmp) / "audit/hall/review.json"
            report.parent.mkdir(parents=True)
            report.write_text(json.dumps(self.entry))
            counts = {"All buildings": [2, 1, 2]}
            updated = progress.update_standalone_reviews(text, set(), counts)
            self.assertIn("9.1 ext · 9.2 int · official", updated)
            self.assertEqual(counts, {"Kyle": [1, 1, 1], "All buildings": [3, 2, 3]})
            self.assertEqual(progress.update_standalone_reviews(updated, set(), {}), updated)
            with self.assertRaises(ValueError):
                progress.update_standalone_reviews(text, {"modular/buildings/hall.blend"}, {})
            path.write_bytes(b"changed")
            counts = {}
            self.assertIn("Stale", progress.update_standalone_reviews(updated, set(), counts))
            self.assertEqual(counts["Kyle"], [1, 0, 0])
            report.unlink()
            self.assertIn("Incomplete", progress.update_standalone_reviews(text, set(), {}))

    def test_inclusive_individual_threshold(self):
        for side in ("exterior", "interior"):
            for score in (0, 8.99, None, True, 10.1, float("nan")):
                with self.subTest(side=side, score=score):
                    self.assertFalse(progress.review_state({**self.entry, side: score}, self.digest)[1])
        for side in ("exterior", "interior"):
            self.assertTrue(progress.review_state({**self.entry, side: 9.0}, self.digest)[1])
        self.assertEqual(progress.review_state(self.entry, self.digest), ("official", True))
        self.assertEqual(progress.review_state(self.entry, "changed"), ("stale", False))
        self.assertEqual(progress.review_state(self.entry, ""), ("stale", False))

    def test_lfs_and_materialized_hashes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.blend"
            path.write_bytes(b"BLENDER")
            self.assertEqual(progress.asset_hash(path), self.digest)
            path.write_text(f"version https://git-lfs.github.com/spec/v1\noid sha256:{self.digest}\nsize 7\n")
            self.assertEqual(progress.asset_hash(path), self.digest)

    def test_optional_independent_credit_requires_matching_report(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(progress, "ROOT", Path(tmp)):
            self.entry.update(status="independent", review="review.json")
            path = Path(tmp) / "review.json"
            review = dict(method="photo-v1", reviewer="independent reviewer", accepted=True,
                          gates=dict(identity=True, coverage=True, reopen=True,
                                     portability=True, discrepancies=True),
                          asset_sha256=self.digest, exterior_score=9.1, interior_score=9.2)
            for override in (dict(accepted=False), dict(gates={}), dict(method="legacy"),
                             dict(asset_sha256="changed"), dict(interior_score=9.3)):
                path.write_text(json.dumps({**review, **override}))
                self.assertEqual(progress.review_state(self.entry, self.digest), ("official", True))
            path.write_text(json.dumps(review))
            self.assertEqual(progress.review_state(self.entry, self.digest), ("verified", True))


if __name__ == "__main__":
    unittest.main()
