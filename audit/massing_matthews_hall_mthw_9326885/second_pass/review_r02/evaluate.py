from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys

folder = Path(__file__).resolve().parent
with Path(sys.argv[1]).open("rb") as asset:
    digest = hashlib.file_digest(asset, "sha256").hexdigest()
inspection = json.loads((folder / "fresh_open.json").read_text())
assert digest == inspection["sha256"] == "9021cad91bf2678bab76a605856231fb5892b3136ed8fb77e001e0f83739850b"
assert inspection["collection_reachable"]
assert inspection["auditorium_fixed_seats_verified"] == 220
assert all(item["nonmanifold_edges"] == 0 for item in inspection["masonry_shell_topology"].values())
assert not (inspection["external_libraries"] or inspection["external_images"])

exterior = {
    "windows_and_openings": ("3.00", "2.78", "The model retains the five south upper bays and east opening rhythm and now opens the masonry. Some sash hierarchy and glazing variation differ from photos; current western and north wing coverage is incomplete."),
    "signature_features": ("2.50", "2.30", "The two limestone portals, east arch and bracketed eaves identify the building. Full relief profiles, dark diamond grilles, column capitals and the fine patterned soffit read more simply than the south photographs."),
    "proportions_and_roof": ("2.00", "1.92", "Orthos and LiDAR support the hip envelope, shorter wing and roof deck. Smaller roof equipment forms and heights remain estimated."),
    "materials_and_colour": ("1.50", "1.35", "Brick, warm limestone, timber and tile are differentiated. The masonry and glazing are more uniform, and eave shadows and east portal glazing differ from the photographed facade."),
    "consistency": ("1.00", "0.93", "A coherent solid-to-hollow conversion; three wall mesh checks and sampled aperture/pier agree. Extremely bright East portal reflections and insufficient modern close western/rear comparisons limit verification."),
}
interior = {
    "spatial_layout_and_levels": ("3.00", "2.55", "The F2 corridor, instructor rooms, cores and auditorium location agree topologically with the authentic schematic event plan. F1/F3 dimensions, stair riser specifications, and some F2 details remain inferred. Basement omitted."),
    "architectural_structure_and_circulation": ("2.50", "2.03", "Real door openings, the glazed east stair foreground, stairs and lift cores give the interior continuity. Exact landings, accessibility geometry, partitions and below-grade connections remain incomplete or unverified."),
    "signature_spaces": ("2.00", "1.56", "The actual mesh contains 220 auditorium seats with the documented row counts. Room 302 lettering compares well; room fit-out and auditorium finishes are inferred, and the entrance portrait is an original silhouette."),
    "materials_and_lighting": ("1.50", "1.28", "Warm walls, grid ceiling, terrazzo/oak cues and interior lighting are present. Rooms have generic finishes and the portrait corner is dark in the independent eye-level view."),
    "completeness": ("1.00", "0.73", "Three occupied modeled floors and key room groups are present. Numerous sparse or shell rooms, missing below-grade spaces, and limited room-specific interior source coverage prevent whole-building verification."),
}


def grade(rubric):
    assert sum(Fraction(maximum) for maximum, _, _ in rubric.values()) == 10
    return (
        float(sum(Fraction(points) for _, points, _ in rubric.values())),
        {name: {"max": float(maximum), "awarded": float(points), "finding": note}
         for name, (maximum, points, note) in rubric.items()},
    )


exterior_score, exterior_criteria = grade(exterior)
interior_score, interior_criteria = grade(interior)
result = {
    "building_id": "massing_matthews_hall_mthw_9326885",
    "revision": "r02",
    "asset_path": "modular/buildings/massing_matthews_hall_mthw_9326885.blend",
    "asset_sha256": digest,
    "reviewer": "Independent visual reviewer (Codex availability agent)",
    "reviewed_at": "2026-12-12T05:05:00Z",
    "score": exterior_score,
    "exterior_score": exterior_score,
    "max_score": 10,
    "criteria": exterior_criteria,
    "interior_score": interior_score,
    "interior": {"score": interior_score, "status": "partial", "criteria": interior_criteria},
    "acceptance_threshold": 10.0,
    "threshold_approval": None,
    "accepted": False,
    "overall_accepted": False,
    "gates": {
        "identity": "pass",
        "reopen": "pass",
        "collection": "pass",
        "portable_dependencies": "pass",
        "sampled_hollow_shell": "pass",
        "floor_plan_authentic": "pass",
        "plan_reuse_license": "unverified",
        "complete_visual_reference_coverage": "fail",
        "full_interior_coverage": "fail",
    },
    "sources": {
        "road_school_official": "https://roadschool.purdue.edu/maps/2024%20Matthew%20Hall.pdf",
        "conference_program_page": "https://roadschool.purdue.edu/pdf/2024_RS_Program.pdf#page=142",
        "registrar": "https://www.purdue.edu/registrar/faculty-staff/scheduling/seating-charts/mthw-210/",
        "emergency_preparedness": "https://www.purdue.edu/operations/emergency-preparedness/mthw/",
        "plan_document_sha256": "703128ab2014c88cc6579bda8216d87745e396a75910ee4c7cbb28f31453c041",
    },
}
(folder / "result.json").write_text(json.dumps(result, indent=2) + "\n")
print(f"Exterior {exterior_score:.2f}, interior {interior_score:.2f}, accepted false; exact SHA {digest}")
