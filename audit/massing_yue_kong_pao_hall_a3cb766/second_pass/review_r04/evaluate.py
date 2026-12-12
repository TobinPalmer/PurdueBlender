"""Verify and score the frozen Pao Hall r04 correction."""
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys

folder = Path(__file__).resolve().parent
with Path(sys.argv[1]).open("rb") as asset:
    digest = hashlib.file_digest(asset, "sha256").hexdigest()
before, current = (
    json.loads((folder / f"r{number:02}/fresh_open.json").read_text())
    for number in (3, 4)
)
assert digest == current["sha256"] == "57ac9e572c0a8450ec638e731befa0e4e065e903633111ab82e124dd57fb6042"
assert all(value is not None for rays in before["shared_wing_room_seam_hits"].values() for value in rays.values())
assert all(value is None for rays in current["shared_wing_room_seam_hits"].values() for value in rays.values())
assert current["theatre_seats_verified"] == before["theatre_seats_verified"]
assert not current["interior_xy_outliers_outside_envelope_75mm"]
assert all(m["nonmanifold_edges"] == 0 for m in current["masonry_shells"].values())
assert not current["external_libraries"] and not current["external_images"]
report = json.loads((folder.parent / "review_r03/result.json").read_text())
grades = report["interior"]["criteria"]
grades["architecture_and_circulation"].update({"awarded": 2.09, "finding": "Both shell dividers are absent at the sampled Mallett and scene-shop room points. The Mallett floor and seating are visible across the continuous room."})
grades["materials_and_lighting"].update({"awarded": 1.36, "finding": "The bright full-height partition has disappeared, restoring the black-box character. Stage and lighting hardware remain representative, and a narrow light strip interrupts the rendered finish."})
grades["whole_interior_completeness"].update({"awarded": 0.69, "finding": "Major public rooms and their main clear volumes are modeled. Below-grade spaces, backstage and technical fit-out, and room-specific photographic coverage remain incomplete."})
score = float(sum(Fraction(str(item["awarded"])) for item in grades.values()))
report["interior"]["score"] = report["interior_score"] = score
report.update({"revision": "r04", "asset_sha256": digest, "reviewed_at": "2026-12-12T05:25:00Z",
               "evidence": {"independent_exact_inspection": "r04/fresh_open.json",
                            "independent_baseline_inspection": "r03/fresh_open.json",
                            "same_camera_comparison": "mallett_seam_before_after.jpg"}})
report["gates"]["no_material_interior_discrepancies"] = "partial"
(folder / "result.json").write_text(json.dumps(report, indent=2) + "\n")
print(f"Exterior {report['exterior_score']:.2f}, interior {score:.2f}, accepted false; exact SHA {digest}")
