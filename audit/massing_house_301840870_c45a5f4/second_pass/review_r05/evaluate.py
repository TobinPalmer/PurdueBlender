"""Verify alpha Tau Omega r05 and score the revision against r04."""

from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys

review = Path(__file__).resolve().parent
prior = review.parents[1] / "ato04" / "review_r04"
with Path(sys.argv[1]).open("rb") as blend:
    digest = hashlib.file_digest(blend, "sha256").hexdigest()
before = json.loads((prior / "fresh_open_check.json").read_text())
technical = json.loads((review / "fresh_open_check.json").read_text())
record = json.loads((prior / "result.json").read_text())
old_mesh = json.loads((prior / "fingerprints_r04.json").read_text())
new_mesh = json.loads((review / "fingerprints_r05.json").read_text())
expected = "e9b5dfa81843c97bdccc1e1581ede8886c66ade47a7e51026694ceb03e6db1ed"
assert digest == technical["blend_sha256"] == new_mesh["sha256"] == expected
assert old_mesh["sha256"] == before["blend_sha256"] == record["asset_sha256"]
assert old_mesh["mesh_fingerprints"] == new_mesh["mesh_fingerprints"]
assert technical["shell_bounds_world"] == before["shell_bounds_world"]
assert technical["glazing"]["panes"] == before["glazing"]["panes"] == 808
assert technical["glazing"]["blocked"] == 17 and before["glazing"]["blocked"] == 57

outer = record["criteria"]
outer["windows_and_openings"].update({
    "awarded": 2.54,
    "finding": "Same camera shows recovered depth through multiple west windows. The technical test drops to 17 near-pane hits versus 57 in r04, with west panes in the reviewed patch clear of the former liner. Residual F2 and Revive unit geometry and older source gaps prevent full marks.",
})
outer["consistency"].update({
    "awarded": 0.74,
    "finding": "The most visible west regression is substantially corrected. Near-coplanar test candidates remain high at 320 inter-object and 1433 intra-object; current footprint registration and eye-level alley details remain open.",
})
inner = record["interior"]["criteria"]
inner["interior_exterior_coherence"].update({
    "awarded": 0.74,
    "finding": "West glazing now lights the same furnished kitchen. Interior layout and room finish remain representative, with residual east/south near-pane rays and unresolved apartment/circulation details.",
})
exterior_score = float(sum(Fraction(str(item["awarded"])) for item in outer.values()))
interior_score = float(sum(Fraction(str(item["awarded"])) for item in inner.values()))
record.update({
    "revision": "r05", "asset_sha256": digest, "reviewed_at": "2026-12-12T05:15:00Z",
    "score": exterior_score, "exterior_score": exterior_score, "interior_score": interior_score,
    "accepted": False, "overall_accepted": False, "valid": True,
    "technical_check_results": technical["checks"],
    "evidence": {"technical": "fresh_open_check.json", "same_angle_external": "comparisons/west_glazing_recovery.jpg",
                 "same_camera_kitchen": "comparisons/kitchen_daylight.jpg",
                 "mesh_fingerprints": "fingerprints_r05.json"},
})
record["interior"]["score"] = interior_score
(review / "result.json").write_text(json.dumps(record, indent=2) + "\n")
print(f"Exterior {exterior_score:.2f}, interior {interior_score:.2f}, accepted false; exact SHA {digest}")
