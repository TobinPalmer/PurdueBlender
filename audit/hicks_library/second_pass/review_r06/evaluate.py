"""Verify the exact saved Hicks r06 and calculate the independent follow-up awards."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

out = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--asset", type=Path, default=out.parent / "r06/modular/buildings/hicks_library.blend")
parser.add_argument("--evidence", type=Path, default=out.parent / "r06/audit/hicks_library/second_pass/r06")
parser.add_argument("--prior", type=Path, default=out.parent / "review_r05")
parser.add_argument("--sources", type=Path, default=out.parent / "review_r04/references")
args = parser.parse_args()
def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

digest = hashlib.sha256(args.asset.read_bytes()).hexdigest()
reopen = load(out / "reopen.json")
previous_open = load(out / "baseline_reopen.json")
assert digest == reopen["asset_sha256"] == "6d80cb7a800f68d5ed7f95d20b41a8cfc39d25acef2052de5c55813071615c8b"
assert reopen["blender"] == "5.3.0" and not any(reopen[k] for k in ("links", "external_images", "materialless"))
previous = load(args.prior / "result.json")
assert previous["asset_sha256"] == previous_open["asset_sha256"]
assert reopen["roof_world_vertex_digest"] == previous_open["roof_world_vertex_digest"]
baseline_active = dict(previous_open["above_grade_fingerprints"])
del baseline_active["HIKS_Subterranean_Foundation_Walls"]
assert baseline_active == reopen["above_grade_fingerprints"] and len(baseline_active) == 30
for scope, z, count in (("public_ground", -5.304, 9), ("basement", -9.449, 7), ("lower_vestibule_shoulder", -5.304, 24)):
    hits = reopen["floor_probes"][scope]
    assert len(hits) == count and all(hit["z"] == z for hit in hits)

views = []
for label, directory in (("lower", args.evidence / "lower"), ("supplemental", out / "supplemental"), ("exterior", out / "exterior")):
    metadata_path = directory / "render_settings.json"
    if label == "exterior" and not metadata_path.exists():
        continue
    metadata = load(metadata_path)
    assert metadata["asset_sha256"] == digest
    for name, view in metadata["views"].items():
        image_path = directory / f"{name}.png"
        with Image.open(image_path) as screenshot:
            expected = (1240, 640) if label == "lower" and name.endswith("_plan") else tuple(view["resolution"])
            assert screenshot.size == expected
            screenshot.verify()
        views.append(f"{label}/{name}.png")

lower = args.evidence / "lower"
rows = [
    (args.sources / "purdue_hiks_g_ees_2026.jpg", lower / "ground_plan.png", "Ground floor plan"),
    (args.sources / "purdue_lib25_ground_commons.jpg", lower / "ground_from_west.png", "Ground commons"),
    (args.sources / "purdue_hiks_b_ees_2026.jpg", lower / "basement_plan.png", "Basement plan"),
    (args.sources / "purdue_stories22_compact_stacks.jpg", out / "supplemental/basement_stacks.png", "Compact repository"),
]
sw, sh = 600, 330
sheet = Image.new("RGB", (sw*2, sh*len(rows)), "#edf0f1")
labels = ImageDraw.Draw(sheet)
for row, (source, model, name) in enumerate(rows):
    for col, (picture, role) in enumerate(((source, "SOURCE"), (model, "R06"))):
        x, y = col*sw, row*sh
        labels.text((x+12,y+8), f"{role} | {name}", fill="#152127")
        with Image.open(picture) as original:
            panel = ImageOps.contain(original.convert("RGB"),(sw-16,sh-34))
        sheet.paste(panel,(x+(sw-panel.width)//2,y+23+(sh-23-panel.height)//2))
sheet.save(out / "interior_comparison.jpg", quality=91)

def award(maximum, score, finding, source_ids, model_views):
    assert 0 <= score <= maximum
    return {"max": maximum, "awarded": score, "deducted": round(maximum-score, 2), "finding": finding,
            "source_ids": source_ids, "model_views": model_views}

interior = {
    "floor_levels_slabs_stairs": award(3, 2.68, "Broad Ground and Basement slabs now hit the correct datums at all tested extent locations. The pavilion stair system still passes. Secondary exit stairs and interlevel routes are not all represented.",
        ["HIKS_EES_2026","HIKS_B_EES_2026","EA240_275_STAIR_FLIGHTS"], ["lower/ground_plan.png","lower/basement_plan.png"]),
    "evidence_based_layout": award(3, 2, "Stepped lower envelopes and some Ground partitions are present. Most perimeter study rooms and institutional suites, tunnel connections, South light court, Basement service rooms and exits remain absent or schematic.",
        ["HIKS_EES_2026","HIKS_B_EES_2026","MASTERPLAN23"], ["lower/ground_plan.png","lower/basement_plan.png"]),
    "signature_interior": award(2, 1.79, "Pavilion switchbacks remain coherent. Representative study seating and two compact stack banks give the Ground and Basement recognizable major uses. Commons computers, 2013 lounge and service areas, books and shelf hardware remain underrepresented.",
        ["EA240_275_STAIR_FLIGHTS","LIB25_GROUND_COMMONS","STORIES22_STACKS"], ["lower/ground_from_west.png","supplemental/basement_stacks.png"]),
    "materials_ceilings_and_glazing": award(2, 1.66, "Former Basement slab seams are gone in the supplemental view. The Ground and Basement are materially schematic. Ground carpet, visible ceiling troffer runs and maple power fins and Basement tracks and actual shelving detail are limited.",
        ["LIB25_GROUND_COMMONS","STORIES22_STACKS"], ["lower/ground_commons.png","lower/ground_from_west.png","supplemental/basement_stacks.png"]),
}
exterior = previous["criteria"]
exterior["whole_building_consistency"]["finding"] = "The verified standing pavilion, roofing, four oblique relationships and storefront widths are inherited unchanged. Current North and South eye-level evidence remains limited."
gates = previous["gates"]
gates["identity"]["evidence"] = "Exact independent SHA check and Blender 5.3.0 reopen."
gates["reopen"]["evidence"] = "Expected asset, collection and identity root reopened with no active meshes lacking materials."
gates["no_footprint_regression"]["evidence"] = "All 30 active standing pavilion mesh fingerprints match r05, including the roof. The only omitted crossing mesh is a hidden legacy foundation. Bounds expanded below grade for the plan-backed wings."
gates["no_unresolved_material_discrepancy"]["evidence"] = "Ground room partitions, connects and fit-out remain sparse, and Basement stacks remain solid proxies versus photographed shelving."
score = lambda criteria: round(sum(c["awarded"] for c in criteria.values()), 2)
result = {**previous, "revision":"r06", "asset_sha256":digest,
    "reviewed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "score":score(exterior),
    "exterior_score":score(exterior), "criteria":exterior, "interior_score":score(interior),
    "interior":{"score":score(interior),"status":"partial","scored":True,"max_score":10.0,"criteria":interior},
    "reviewed_views":views, "inherited_exterior_review":"r05 validated by comparison of standing mesh fingerprints and roof digest",
    "gates":gates, "failed_gates":[name for name, g in gates.items() if g["status"]=="fail"],
    "accepted":False, "overall_accepted":False,
}
(out / "result.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
print(f"Hicks r06 exterior {result['exterior_score']:.2f}, interior {result['interior_score']:.2f}")
