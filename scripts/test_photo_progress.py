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

    def test_strict_individual_threshold(self):
        for side in ("exterior", "interior"):
            for score in (0, 8.99, 9.0, None, True, 10.1, float("nan")):
                with self.subTest(side=side, score=score):
                    self.assertFalse(progress.review_state({**self.entry, side: score}, self.digest)[1])
        self.assertEqual(progress.review_state(self.entry, self.digest), ("provisional", True))
        self.assertEqual(progress.review_state(self.entry, "changed"), ("stale", False))
        self.assertEqual(progress.review_state(self.entry, ""), ("stale", False))

    def test_lfs_and_materialized_hashes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.blend"
            path.write_bytes(b"BLENDER")
            self.assertEqual(progress.asset_hash(path), self.digest)
            path.write_text(f"version https://git-lfs.github.com/spec/v1\noid sha256:{self.digest}\nsize 7\n")
            self.assertEqual(progress.asset_hash(path), self.digest)

    def test_acceptance_requires_matching_independent_report(self):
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
                self.assertEqual(progress.review_state(self.entry, self.digest), ("provisional", True))
            path.write_text(json.dumps(review))
            self.assertEqual(progress.review_state(self.entry, self.digest), ("verified", True))


if __name__ == "__main__":
    unittest.main()
