from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys

review = Path(__file__).resolve().parent
with Path(sys.argv[1]).open("rb") as blend:
    digest = hashlib.file_digest(blend, "sha256").hexdigest()
prior = review.parents[1] / "ato03" / "review_r03"
record = json.loads((prior / "result.json").read_text())
technical = json.loads((review / "fresh_open_check.json").read_text())
baseline = json.loads((prior / "fresh_open_check.json").read_text())
expected = "da5f90564fc41b86c29248da3e58cd17b02343c318926088103e3d37edd48aed"
assert digest == technical["blend_sha256"] == expected
assert technical["shell_bounds_world"] == baseline["shell_bounds_world"]
old, new = (json.loads((review / f"fingerprints_r{revision:02}.json").read_text()) for revision in (3, 4))
assert old["mesh_fingerprints"] == new["mesh_fingerprints"]
assert old["sha256"] == record["asset_sha256"] and new["sha256"] == digest

ext = record["criteria"]
interior = record["interior"]["criteria"]
ext["windows_and_openings"].update({"awarded": 2.43, "finding": "Exterior mesh and pane geometry match r03. New nearby opaque room geometry shows through a large share of the west windows. The pane-side test flags 57 hits versus 3 in r03."})
ext["consistency"].update({"awarded": 0.66, "finding": "Same-angle exterior images confirm a through-glazing visual regression. Near-coplanarity candidates also increased from 125 to 322 inter-object and 513 to 1449 intra-object."})
updates = {
    "layout_and_circulation": (1.52, "Four above-grade levels receive representative units and demising walls. Exact current boundaries and service circulation remain unverified; some rendered circulation still adjoins open space."),
    "enclosure": (1.61, "Renders confirm enclosed furnished unit examples, but continuous room and circulation fit-out remain incomplete."),
    "signature_spaces": (1.96, "Added kitchens, living areas, bedrooms and bathroom geometry improve current-era representation. Exact unit arrangements remain unknown."),
    "furniture_and_props": (1.02, "Beds, cabinets, appliances, seating and tables distinguish units. Furniture shapes, placement and styling still simplify the listing photographs."),
    "lighting_and_materials": (0.90, "Pale walls and new laminate, wood and cabinetry cues are recognizable. Finishes, floor texture and fixture detail differ from the photographed units."),
    "interior_exterior_coherence": (0.64, "New walls produce visible white planes behind multiple windows, breaking through-glazing consistency even though the glazing mesh itself matches r03."),
}
for key, (score, finding) in updates.items():
    interior[key].update({"awarded": score, "finding": finding})
ext_score = float(sum(Fraction(str(entry["awarded"])) for entry in ext.values()))
int_score = float(sum(Fraction(str(entry["awarded"])) for entry in interior.values()))
record.update({
    "revision": "r04", "asset_sha256": digest, "reviewed_at": "2026-12-12T05:09:00Z",
    "score": ext_score, "exterior_score": ext_score, "interior_score": int_score,
    "accepted": False, "overall_accepted": False, "valid": True,
    "technical_check_results": technical["checks"],
    "evidence": {"technical": "fresh_open_check.json", "comparison_images": "comparisons/",
                 "same_angle_exact_views": ["r03/revive_west_facade.png", "r04/revive_west_facade.png"],
                 "exterior_mesh_fingerprints": ["fingerprints_r03.json", "fingerprints_r04.json"]},
})
record["interior"]["score"] = int_score
(review / "result.json").write_text(json.dumps(record, indent=2) + "\n")
print(f"Exterior {ext_score:.2f}, interior {int_score:.2f}, accepted false; exact SHA {digest}")
