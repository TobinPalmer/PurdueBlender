"""Verify alpha Tau Omega r06 and score the revision against r05."""

from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys

review = Path(__file__).resolve().parent
prior = review.parents[1] / "ato05" / "review_r05"
with Path(sys.argv[1]).open("rb") as blend:
    digest = hashlib.file_digest(blend, "sha256").hexdigest()
before = json.loads((prior / "fresh_open_check.json").read_text())
technical = json.loads((review / "fresh_open_check.json").read_text())
record = json.loads((prior / "result.json").read_text())
old_mesh = json.loads((prior / "fingerprints_r05.json").read_text())
new_mesh = json.loads((review / "fingerprints_r06.json").read_text())
expected = "e5218f8b84f452c4e2423d5e6ec121298fdd0fc79124c100d04fe49fd4c7db20"
assert digest == technical["blend_sha256"] == new_mesh["sha256"] == expected
assert old_mesh["sha256"] == before["blend_sha256"] == record["asset_sha256"]
assert old_mesh["mesh_fingerprints"] == new_mesh["mesh_fingerprints"]
assert technical["shell_bounds_world"] == before["shell_bounds_world"]
assert technical["glazing"]["panes"] == before["glazing"]["panes"] == 808
assert technical["glazing"]["blocked"] == 3 and before["glazing"]["blocked"] == 17
assert technical["glazing"] == json.loads((review.parents[1] / "ato03" / "review_r03" / "fresh_open_check.json").read_text())["glazing"]

outer = record["criteria"]
outer["windows_and_openings"].update({
    "awarded": 2.58,
    "finding": "The same camera shows recovered depth through the east corner windows. All 14 Revive fit-out ray hits from r05 have cleared. Three inherited second-floor hits and reference-fidelity gaps remain.",
})
outer["consistency"].update({
    "awarded": 0.78,
    "finding": "Comparative renders confirm the east corner correction. Near-coplanar candidates remain high at 333 inter-object and 1377 intra-object; current footprint registration and eye-level alley details remain open.",
})
inner = record["interior"]["criteria"]
inner["interior_exterior_coherence"].update({
    "awarded": 0.84,
    "finding": "East corner glazing now reads clear of the representative bath partitions, and the furnished interior is retained. Exact apartment plans remain unavailable and inherited F2 interference persists.",
})
exterior_score = float(sum(Fraction(str(item["awarded"])) for item in outer.values()))
interior_score = float(sum(Fraction(str(item["awarded"])) for item in inner.values()))
record.update({
    "revision": "r06", "asset_sha256": digest, "reviewed_at": "2026-12-12T05:28:00Z",
    "score": exterior_score, "exterior_score": exterior_score, "interior_score": interior_score,
    "accepted": False, "overall_accepted": False, "valid": True,
    "technical_check_results": technical["checks"],
    "evidence": {"technical": "fresh_open_check.json", "same_angle_external": "comparisons/east_glazing_before_after.jpg",
                 "room_photo_comparison": "comparisons/current_bedroom.jpg",
                 "mesh_fingerprints": "fingerprints_r06.json"},
})
record["interior"]["score"] = interior_score
(review / "result.json").write_text(json.dumps(record, indent=2) + "\n")
print(f"Exterior {exterior_score:.2f}, interior {interior_score:.2f}, accepted false; exact SHA {digest}")
