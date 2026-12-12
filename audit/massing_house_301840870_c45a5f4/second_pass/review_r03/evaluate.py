"""Produce exact independent grades for the saved ATO r03 asset."""

from fractions import Fraction
from pathlib import Path
import hashlib
import json
import sys

review = Path(__file__).resolve().parent
asset = Path(sys.argv[1])
expected = "093a8feaf55d6633c986df90cc148a25808bcd5118938f9c60609f794348ca5a"
with asset.open("rb") as stream:
    actual = hashlib.file_digest(stream, "sha256").hexdigest()
technical = json.loads((review / "fresh_open_check.json").read_text())
assert actual == technical["blend_sha256"] == expected

exterior = {
    "windows_and_openings": ("3.00", "2.58", "North oriel and dormer are glazed and the new wing sash rhythm is recognizable. Three pane-side probes hit nearby floor geometry; exact alley rhythm and several heritage glazing profiles remain approximate."),
    "signature_features": ("2.50", "2.35", "Historic tower, entrance arch, projecting north bay, chimney, stone surrounds and modern block/parking read distinctly. Entry trim, window inset and accessory details differ in the current views."),
    "proportions_and_roof": ("2.00", "1.75", "Revive 314's flat-roof addition replaces the earlier obsolete wings. Current-era footprint registration and exact alley and roof equipment details remain insufficiently verified."),
    "materials_and_colour": ("1.50", "1.24", "Masonry and limestone are legible, but the bright orange-toned new brick and flat trim/weathering still read differently from the deeper brown-red photographed facade."),
    "consistency": ("1.00", "0.78", "The project now represents a coherent exterior era. The geometry audit flags near-coplanar surfaces and local floor/glass interference requiring cleanup or disposition."),
}
interior = {
    "layout_and_circulation": ("2.00", "1.30", "The historic circulation is recognizable and the addition includes floors and stair runs. Actual apartment plans, separating walls, and complete circulation are absent from much of the new wing."),
    "enclosure": ("2.00", "1.45", "The manor has visible rooms, plaster, trim and separate floors. Exact views show large open addition cells instead of enclosed residential units."),
    "signature_spaces": ("2.50", "1.80", "The real oriel opening, staged foyer, and hearth make the manor recognizable. Newel/turned stairwork, fireplace and paneling remain simplified compared with the historic documentation, and the current Revive apartment fit-out is not modeled."),
    "furniture_and_props": ("1.50", "0.80", "Representative manor furniture is visible. The present rental unit kitchens, cabinetry, seating, bedroom ensembles, and baths evident in the listing are largely absent."),
    "lighting_and_materials": ("1.00", "0.85", "Several historic rooms have coherent lighting and expressive materials. The blank daylight-filled modern volumes do not reproduce the photographed rental finish or fixture palette."),
    "interior_exterior_coherence": ("1.00", "0.80", "The north bay now opens to a genuinely glazed recess. The detailed modern exterior encloses underdeveloped interiors, and three floor/glazing ray hits remain."),
}


def rubric(data):
    assert sum(Fraction(maximum) for maximum, _, _ in data.values()) == 10
    assert all(0 <= Fraction(awarded) <= Fraction(maximum) for maximum, awarded, _ in data.values())
    points = sum(Fraction(awarded) for _, awarded, _ in data.values())
    criteria = {
        name: {"max": float(maximum), "awarded": float(awarded), "finding": finding}
        for name, (maximum, awarded, finding) in data.items()
    }
    return float(points), criteria


ext_score, ext_criteria = rubric(exterior)
int_score, int_criteria = rubric(interior)
result = {
    "building_id": technical["asset_id"],
    "revision": "r03",
    "asset_path": "modular/buildings/massing_house_301840870_c45a5f4.blend",
    "asset_sha256": actual,
    "reviewer": "Independent visual reviewer (Codex availability agent)",
    "reviewed_at": "2026-12-12T04:58:00Z",
    "review_mode": "Current-era exterior and interior",
    "score": ext_score,
    "max_score": 10.0,
    "exterior_score": ext_score,
    "interior_score": int_score,
    "interior": {"score": int_score, "status": "partial", "criteria": int_criteria},
    "criteria": ext_criteria,
    "acceptance_threshold": 10.0,
    "threshold_approval": None,
    "accepted": False,
    "overall_accepted": False,
    "valid": True,
    "technical_check_results": technical["checks"],
    "evidence": {"technical": "fresh_open_check.json", "independent_exact_views": "exact_views/", "comparisons": "comparisons/"},
}
(review / "result.json").write_text(json.dumps(result, indent=2) + "\n")
print(f"Exterior {ext_score:.2f}, interior {int_score:.2f}, accepted false, exact SHA {actual}")
