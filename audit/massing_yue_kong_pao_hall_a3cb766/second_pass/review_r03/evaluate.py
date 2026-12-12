"""Grade and identify the frozen Pao Hall r03 Blender asset."""

from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys

folder = Path(__file__).resolve().parent
with Path(sys.argv[1]).open("rb") as asset:
    digest = hashlib.file_digest(asset, "sha256").hexdigest()
check = json.loads((folder / "fresh_open.json").read_text())
assert digest == check["sha256"] == "9c4e63cd6d162bd1f1473e74c74249f0d860ae8087c4e6b3685c56adcb58e130"
assert check["theatre_seats_verified"] == {"Hansen": {"pans": 287, "backs": 287},
                                         "Mallett": {"pans": 120, "backs": 120}}
assert check["collection_reachable"] and check["root_identity"]
assert all(item["nonmanifold_edges"] == 0 for item in check["masonry_shells"].values())
assert not (check["external_libraries"] or check["external_images"] or
            check["interior_xy_outliers_outside_envelope_75mm"])

ext = {
    "windows_and_openings": ("3.00", "2.82", "The seven tall south bays, door groups, rear loading openings and tower glazing are recognizable. Visible interior lighting, mullion and reflectance details and current coverage on minor facades leave uncertainty."),
    "signature_architecture": ("2.50", "2.33", "Curved perimeter, projecting box volumes, tall fly tower and south inscription read clearly. Some jamb, brick movement-joint, entry, and finish transitions appear more schematic than the photographed building."),
    "proportions_roof_and_mass": ("2.00", "1.94", "Multiple roof volumes and loading structures agree broadly with the imagery, LiDAR, and floor composites. Small rooftop equipment shapes and several fine transitions are estimated."),
    "materials_and_colour": ("1.50", "1.36", "The photographed tan-brown brick, gray volumes and blue-green facade are present. Modeled masonry and glazing are more uniform and reflective brightness is stronger in places."),
    "whole_exterior_consistency": ("1.00", "0.91", "No sampled shell manifold issues or interior envelope overrun beyond 75 mm. Curtainwall transmission and some rear/east close detailing remain visually simplified."),
}
inner = {
    "layout_elevations_and_partitions": ("3.00", "2.52", "The main above-grade hall organization, vertical double-height spaces and theatre position are recognizable against Purdue plans. Most backstage/private detailed partitions and the basement programme remain incomplete."),
    "architecture_and_circulation": ("2.50", "1.93", "The split central stair, atrium and seating tiers are modeled. An internal shell divider still enters the Mallett and nearby shop volumes. Mallett has a conspicuous white full-height surface unlike the documented black-box envelope."),
    "signature_spaces_and_furnishings": ("2.00", "1.67", "Hansen tiers, rear booth and red chairs, Mallett thrust arrangement, blue drum and Rueff galleries are recognizable. Seat upholstery, technical rigging, bust and displays are simplified or substitutes."),
    "materials_and_lighting": ("1.50", "1.30", "Theatre palettes and fixtures and gallery track lights read coherently. Materials and rigging lack photograph-specific detail, and the Mallett bright wall contradicts its dark reference."),
    "whole_interior_completeness": ("1.00", "0.63", "Major public rooms are present but full basement, lab/support fit-out, theatre technical detail and room-specific proof are missing. Unresolved internal interference is materially visible."),
}


def grade(criteria):
    assert sum(Fraction(maximum) for maximum, _, _ in criteria.values()) == 10
    assert all(0 <= Fraction(award) <= Fraction(maximum) for maximum, award, _ in criteria.values())
    total = sum(Fraction(award) for _, award, _ in criteria.values())
    return float(total), {
        name: {"max": float(maximum), "awarded": float(award), "finding": note}
        for name, (maximum, award, note) in criteria.items()
    }


exterior, criteria = grade(ext)
interior, interior_criteria = grade(inner)
report = {
    "building_id": "massing_yue_kong_pao_hall_a3cb766",
    "revision": "r03",
    "asset_path": "modular/buildings/massing_yue_kong_pao_hall_a3cb766.blend",
    "asset_sha256": digest,
    "reviewer": "Independent visual reviewer (Codex availability agent)",
    "reviewed_at": "2026-12-12T05:23:00Z",
    "score": exterior, "exterior_score": exterior, "criteria": criteria, "max_score": 10,
    "interior_score": interior, "interior": {"score": interior, "status": "partial", "criteria": interior_criteria},
    "acceptance_threshold": 10.0, "threshold_approval": None,
    "accepted": False, "overall_accepted": False, "valid": True,
    "gates": {
        "identity": "pass", "collection": "pass", "reopen": "pass", "portability": "pass",
        "masonry_manifold": "pass", "interior_envelope_75mm": "pass",
        "no_material_interior_discrepancies": "fail", "interior_completeness": "fail",
    },
    "evidence": {
        "inspection": "fresh_open.json", "comparisons": "comparisons/",
        "official_venue_description": "https://cla.purdue.edu/academic/rueffschool/theatre/visit/index.html",
        "official_gallery_plan_listing": "https://www.cla.purdue.edu/academic/rueffschool/rueffgalleries/Requests/index.html",
    },
}
(folder / "result.json").write_text(json.dumps(report, indent=2) + "\n")
print(f"Exterior {exterior:.2f}, interior {interior:.2f}, accepted false; exact SHA {digest}")
