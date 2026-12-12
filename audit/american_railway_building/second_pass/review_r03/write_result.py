import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

out = Path(__file__).resolve().parent
root = out.parent
reopen = json.loads((out / "reopen.json").read_text())
manifest = json.loads((root / "r03/capture_manifest.json").read_text())
digest = hashlib.sha256((root / "american_railway_building.blend").read_bytes()).hexdigest()
assert digest == reopen["asset_sha256"] == manifest["asset_sha256"]
for relative, fields in manifest["captures"].items():
    path = root / "r03" / relative
    assert hashlib.sha256(path.read_bytes()).hexdigest() == fields["sha256"], path
    with Image.open(path) as image:
        assert list(image.size) == fields["dimensions_px"], path
supplemental = json.loads((out / "supplemental/render_settings.json").read_text())
assert supplemental["asset_sha256"] == digest

canvas = Image.new("RGB", (1200, 1050), "#edf0f1")
draw = ImageDraw.Draw(canvas)
for column, (title, path) in enumerate((
    ("S24 | Reconstructed post-renovation plans and section", root / "references/diagram_asbuilt_2017_interior_floorplans.jpg"),
    ("R03 | First floor", root / "r03/interior/first_floor_cut.jpg"),
    ("R03 | Second floor", root / "r03/interior/second_floor_cut.jpg"),
)):
    if column == 0:
        x, y, size = 5, 16, (588, 1015)
    else:
        x, y, size = 602, 16 + (column - 1) * 505, (590, 480)
    draw.text((x+5, y), title, fill="#172021")
    canvas.paste(ImageOps.contain(Image.open(path).convert("RGB"), size), (x, y + 18))
canvas.crop((0, 0, 1200, 935)).save(out / "interior_layout_comparison.jpg", quality=91)

def criterion(maximum, awarded, evidence, finding):
    return {
        "max": maximum,
        "awarded": awarded,
        "deducted": round(maximum - awarded, 2),
        "citations": evidence,
        "finding": finding,
    }

exterior = {
    "windows_and_openings": criterion(3.0, 2.89, ["S05", "S11", "exterior_comparison.jpg"], "SW upper light glazing improved; pale shade/reads and lower NE and NW 1–4 coverage remain."),
    "signature_architecture": criterion(2.50, 2.45, ["S03", "S11", "exterior_comparison.jpg"], "Compact lamps, tablet joints and continuous friezes verified; SW inner surround and coverage remain."),
    "proportions_massing_roof": criterion(2.0, 1.95, ["S14", "reopen.json", "exterior_all_views.jpg"], "GIS footprint and coping retained; roof vent heights and concealed yard detail inferred."),
    "materials_and_colour": criterion(1.50, 1.39, ["S05", "S11", "exterior_comparison.jpg"], "Better flash range; lighter/salmon brick in diffuse view and muted limestone weathering/joints."),
    "whole_building_consistency": criterion(1.0, .94, ["exterior_all_views.jpg", "exterior_comparison.jpg"], "Coherent elevations, but partial yard evidence and bright shade/light coherence through arches."),
}
interior = {
    "floor_levels_slabs_and_stairs": criterion(3.0, 2.95, ["S21d", "S24", "reopen.json"], "Checked both slab heights and the entire sampled switchback; hidden slab build-up inferred."),
    "evidence_based_layout": criterion(3.0, 2.73, ["S21c", "S22", "S24", "S25", "interior_layout_comparison.jpg"], "Confirmed visible zones and desk count; F2 two-bank center break and internally hidden allocations remain."),
    "signature_interior": criterion(2.0, 1.78, ["S21", "S22", "interior_comparison.jpg", "supplemental/upper_stair_arrival.jpg"], "Confirmed shaft, stair rails, pods and café; fixture, glazing slider and furniture elaboration remains."),
    "materials_ceilings_glazing": criterion(2.0, 1.64, ["S21", "S22", "interior_comparison.jpg"], "Verified main palette and ceiling types; glazing, baffles, services, light and carpet visibly differ."),
}
gates = {
    "identity": "Hash independently verified against exact r03 reopen and checked capture manifest.",
    "reference_coverage": "S03, S05, S11 and S14 exterior; S21, S22, S24 and S25 interior. Coverage gaps are quantified in both scores.",
    "no_unresolved_material_discrepancy": "Required frieze and storefront topology are retained and reviewed, with finish residuals deducted.",
    "reopen": "Independent Blender 5.3 reopen, all floor and stair ray samples verified.",
    "collection": "Expected scene and collection, identity AssetRoot and no active mesh without a material assignment.",
    "portability": "No external images or linked libraries.",
    "no_footprint_regression": "Checked matching bounds and builder comparison of inherited exterior geometry.",
}

def score(criteria):
    return round(sum(row["awarded"] for row in criteria.values()), 2)

result = {
    "building_id": "american_railway_building",
    "building_name": "American Railway Building",
    "rank": 22,
    "revision": "r03",
    "asset_path": "modular/buildings/american_railway_building.blend",
    "asset_sha256": digest,
    "reviewed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "reviewer": "Independent Codex second-pass reviewer",
    "review_type": "primary",
    "mode": "exterior_and_interior",
    "review_mode": "exterior_and_interior",
    "score": score(exterior),
    "exterior_score": score(exterior),
    "max_score": 10.0,
    "criteria": exterior,
    "exterior_accepted_10": False,
    "interior_score": score(interior),
    "interior_status": "scored_pending_refinement",
    "interior": {
        "scored": True,
        "score": score(interior),
        "max_score": 10.0,
        "status": "scored_pending_refinement",
        "criteria": interior,
    },
    "gates": {key: {"status": "pass", "evidence": value} for key, value in gates.items()},
    "failed_gates": [],
    "reviewed_views": list(manifest["captures"]) + [f"supplemental/{name}.jpg" for name in supplemental["cameras"]],
    "reopen": "reopen.json",
    "notes": "review.md",
    "acceptance_threshold": 10.0,
    "threshold_approval": "Campus model acceptance requires both exterior and interior to earn independently verified 10.0.",
    "accepted": False,
    "overall_accepted": False,
}
(out / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
