"""Compute visual review grades for the exact Triangle chapter-house asset."""
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys

review = Path(__file__).resolve().parent
with Path(sys.argv[1]).open("rb") as asset:
    digest = hashlib.file_digest(asset, "sha256").hexdigest()
inspection = json.loads((review / "fresh_open.json").read_text())
assert digest == inspection["sha256"] == "9c752149213e05162de9d28ce356661879dc19dc1c252bcac145c8afbadeb18b"
assert inspection["bounds_min"][2] == 0
assert inspection["collection_reachable"] and inspection["root_transform_is_identity"]
assert len(inspection["shell_topology"]) == 4
assert not any(shell["nonmanifold_edges"] for shell in inspection["shell_topology"].values())
assert not inspection["external_libraries"] and not inspection["unpacked_image_paths"]
assert not inspection["interior_footprint_outliers_75mm"]

exterior = {
    "windows_and_openings": ("3.00", "2.82", "Eight courtyard bays and the post-refresh NorthWing window strips are evident. Precise rear opening counts and finishes are inferred; glazing effects differ in places."),
    "signature_architecture": ("2.50", "2.32", "Courtyard terrace, raised entry, black pilasters, diagonal letters and Delta mark distinguish the exterior. The photographed Delta's lamp and fine face details and terrace fixtures are simplified."),
    "proportions_and_roof": ("2.00", "1.90", "LiDAR and photo-led roof heights, wing masses and garage are legible. Fine roof and grade transitions are simplified, and the sunken walkout is omitted."),
    "materials_and_colour": ("1.50", "1.35", "Buff masonry, charcoal painted brick, pale window panels and cedar are differentiated. The wall texture and opening contrast remain more uniform than shown in current photographs."),
    "cross_view_consistency": ("1.00", "0.89", "Previously visible table penetrations are gone and no interior outliers remain above 75 mm. Close current rear coverage is limited."),
}
interior = {
    "spatial_layout_levels": ("3.00", "2.46", "Ground communal room shapes and split wing levels are supported by photos and mapped elevations. Private layouts and stairs are schematic and below-grade rooms are omitted."),
    "structure_and_circulation": ("2.50", "2.02", "The physical portals, slabs, workshop and stair volumes are present. Exact upper-floor connectivity, service circulation and finishing remain unverified."),
    "signature_spaces_and_furniture": ("2.00", "1.70", "The 2026 ivory sectionals, ottomans, bookcase and fireplace read distinctly. The seating silhouettes, fireplace and cabinetry details, foyer artwork and props remain simplified."),
    "materials_and_lighting": ("1.50", "1.25", "The charcoal tray, pale surround, pendant bars, pale wood border and furnishing palettes compare usefully. The references show richer surface texture, more distinct fixture profiles and more detailed wall treatment."),
    "interior_completeness": ("1.00", "0.62", "Representative private rooms and workshop support the global building reading. No public measured plans substantiate that fit-out and documented basement spaces remain unmodeled."),
}


def grade(criteria):
    assert sum(Fraction(maximum) for maximum, _, _ in criteria.values()) == 10
    total = sum(Fraction(award) for _, award, _ in criteria.values())
    return float(total), {name: {"max": float(maximum), "awarded": float(award), "finding": note}
                          for name, (maximum, award, note) in criteria.items()}


exterior_score, outer_criteria = grade(exterior)
interior_score, inner_criteria = grade(interior)
record = {
    "building_id": "massing_triangle_fraternity_8477ad9", "revision": "r02",
    "asset_path": "modular/buildings/massing_triangle_fraternity_8477ad9.blend",
    "asset_sha256": digest, "reviewed_at": "2026-12-12T05:40:00Z",
    "reviewer": "Independent visual reviewer (Codex availability agent)",
    "score": exterior_score, "exterior_score": exterior_score,
    "max_score": 10, "criteria": outer_criteria,
    "interior_score": interior_score,
    "interior": {"score": interior_score, "status": "partial", "criteria": inner_criteria},
    "acceptance_threshold": 10.0, "threshold_approval": None,
    "accepted": False, "overall_accepted": False, "valid": True,
    "gates": {
        "identity": "pass", "reopen": "pass", "collection": "pass", "portability": "pass",
        "shell_manifold": "pass", "grade_datum": "pass",
        "interior_envelope_75mm": "pass", "interior_completeness": "fail",
    },
    "evidence": {"fresh_reopen": "fresh_open.json", "initial_inspection": "initial_inspection.json",
                 "comparisons": "comparisons/", "source": "https://www.purduetriangle.com/about"},
}
(review / "result.json").write_text(json.dumps(record, indent=2) + "\n")
print(f"Exterior {exterior_score:.2f}, interior {interior_score:.2f}, accepted false; exact SHA {digest}")
