"""Score exact Hicks r07 change without replacing the r06 exterior rubric."""

from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys

review = Path(__file__).resolve().parent
prior = review.parent / "review_r06"
asset = Path(sys.argv[1])
with asset.open("rb") as stream:
    digest = hashlib.file_digest(stream, "sha256").hexdigest()
current = json.loads((review / "reopen.json").read_text())
baseline = json.loads((prior / "reopen.json").read_text())
result = json.loads((prior / "result.json").read_text())
expected = "a577ede67cce93496b18b42a4679877ad8f06cd91e9fdaa9736022c94e5ebde1"
assert digest == current["asset_sha256"] == expected
assert current["above_grade_fingerprints"] == baseline["above_grade_fingerprints"]
assert current["roof_world_vertex_digest"] == baseline["roof_world_vertex_digest"]
assert current["storefront_probes"] == baseline["storefront_probes"]
assert current["active_vertex_bounds_m"] == baseline["active_vertex_bounds_m"]
assert current["independent_stair_tread_and_headroom_probes"] == baseline["independent_stair_tread_and_headroom_probes"]
assert current["intermediate_turn_probes"] == baseline["intermediate_turn_probes"]
assert not [failure for key in ("links", "external_images", "materialless") for failure in current[key]]
criteria = result["interior"]["criteria"]
updates = {
    "floor_levels_slabs_stairs": ("2.68", "Prior slab and stair geometry remains. Four Ground probes find the 11 mm carpet finish above the former slab. Secondary exits and service stairs are still incomplete."),
    "evidence_based_layout": ("2.08", "Ground lift cores and ordered study zones improve the plan along the main routes. Most enclosed perimeter and basement service spaces, remote exits, and the Stewart connection are still incomplete."),
    "signature_interior": ("1.93", "Computer pods, chairs and acoustic booths now distinguish the Ground Commons. The photographed angled maple power fins, full mixed seating arrangement, and Basement books and shelving hardware remain missing or simplified."),
    "materials_ceilings_and_glazing": ("1.83", "The carpet layer, visible troffers and contrasting ceiling strips establish the characteristic Ground Commons finish. Carpet texture, ceiling module detail and Basement rails, wood shelf edges and books remain schematic."),
}
for key, (points, finding) in updates.items():
    criteria[key]["awarded"] = float(points)
    criteria[key]["deducted"] = float(Fraction(criteria[key]["max"]) - Fraction(points))
    criteria[key]["finding"] = finding
    criteria[key]["model_views"] = ["commons_source_comparison.jpg", "commons_before_after.jpg", "reopen.json"]
interior_score = float(sum(Fraction(points) for points, _ in updates.values()))
result.update({
    "revision": "r07",
    "asset_sha256": digest,
    "asset_sha256_at_evaluation": digest,
    "reviewed_at": "2026-12-12T04:54:00Z",
    "reviewer": "Independent visual reviewer (Codex availability agent)",
    "interior_score": interior_score,
    "accepted": False,
    "overall_accepted": False,
    "valid": True,
    "evidence": {"review": "review.md", "fresh_reopen": "reopen.json", "ground_commons": "commons_source_comparison.jpg", "before_after": "commons_before_after.jpg"},
    "reviewed_views": ["Exact r07 Ground Commons", "r06 Ground Commons", "Purdue Ground Commons photo", "Purdue Ground egress plan", "Purdue Ground master plan proposed layout", "Prior r06 exterior and Basement evidence with structural no-regression checks"],
})
result["interior"]["score"] = interior_score
result["gates"]["no_footprint_regression"]["evidence"] = "All 30 above-grade mesh hashes, roof vertex hash, active bounds, storefront samples and stair samples match r06."
result["gates"]["no_unresolved_material_discrepancy"]["evidence"] = "Ground furnishings improved. Most enclosed lower rooms and remote circulation remain sparse, and Basement stack banks remain solids."
(review / "result.json").write_text(json.dumps(result, indent=2) + "\n")
print(f"Exterior {result['exterior_score']:.2f}, interior {interior_score:.2f}, accepted false, exact SHA {digest}")
