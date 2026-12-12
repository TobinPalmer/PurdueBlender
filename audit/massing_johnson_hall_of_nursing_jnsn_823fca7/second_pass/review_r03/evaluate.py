"""Validate the native Johnson Hall review inputs and report visual grades."""
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

out = Path(__file__).resolve().parent
stage = out.parent
revision = out.name[-3:]
building = "massing_johnson_hall_of_nursing_jnsn_823fca7"
details = {
    "r03": {
        "sha": "230c12dc33ff0dcc31f544c600d20d7defa1285d39aa230ada25fbf492e4cf9a",
        "file": building + "_r03.blend", "meshes": 1116,
        "exterior": [2.36, 1.77, 1.78, .95, .67],
        "interior": [2.24, 1.60, 1.11, .91],
        "photo_views": ["sw", "w", "se"],
    },
    "r04": {
        "sha": "1ee4b5ee8527973f7f672ba4a439e86b8543cfc3bd419bf477ff5f1799e338ba",
        "file": building + ".blend", "meshes": 1226,
        "exterior": [2.36, 1.77, 1.78, 1.25, .67],
        "interior": [2.24, 1.60, 1.33, 1.09],
        "photo_views": ["southwest_street", "northwest_portal", "northeast"],
    },
}[revision]
renders = stage / "audit" / building / "second_pass" / revision
sources = stage / "review_r03" / "sources"

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

reopen = load(out / "reopen.json")
asset = stage / "modular" / "buildings" / details["file"]
digest = hashlib.sha256(asset.read_bytes()).hexdigest()
assert digest == details["sha"] == reopen["asset_sha256"]
assert reopen["blender"] == "5.3.0" and reopen["root_identity"]
assert reopen["active_meshes"] == details["meshes"]
assert not any(reopen[key] for key in ("empty", "missing_materials", "external_images", "linked_libraries"))
assert reopen["gis_fid218"]["vertices"] == 12
assert reopen["gis_fid218"]["max_symmetric_xy_offset_m"] < .00002
stations = [station for flight in reopen["stair_stations"].values() for station in flight]
assert len(stations) == 36
assert all(station["tread"] and station["overhead"] is None
           and abs(station["nominal_z"] - station["tread"]["hit_m"][2]) < .002 for station in stations)

views = []
for folder in ("exterior", "inside"):
    directory = renders / folder
    metadata = load(directory / "render_meta.json")
    assert next(value for key, value in metadata.items() if key in ("asset_sha256", "sha256")) == digest
    for image in sorted(directory.glob("*.jpg")):
        with Image.open(image) as picture:
            picture.verify()
        views.append(folder + "/" + image.name)

w, h = 610, 350
rows = [
    ("Localist | Southwest exterior", "localist_jnsn_ssw_1200x800.jpg", "exterior", details["photo_views"][0]),
    ("Purdue Nursing archive | West entrance", "wb_2006_abouttheschool_johnson_wsw.jpg", "exterior", details["photo_views"][1]),
    ("Purdue Nursing archive | CNES headwall", "purduenurse_2018_cnes_sim_headwall_monitors.jpg", "inside", "sim_2"),
    ("Purdue Nurse Online | CNES training room", "cnes_2017_Content-Larger2.jpg", "inside", "sim_3"),
]
sheet = Image.new("RGB", (w * 2, h * len(rows)), "#eff1f2")
draw = ImageDraw.Draw(sheet)
for row, (source_label, source_name, folder, view) in enumerate(rows):
    for col, (title, path) in enumerate(((source_label, sources / source_name),
                                        (revision.upper() + " | " + view.replace("_", " "), renders / folder / (view + ".jpg")))):
        x, y = col * w, row * h
        draw.text((x + 12, y + 9), title, fill="#152127")
        with Image.open(path) as picture:
            thumb = ImageOps.contain(picture.convert("RGB"), (w - 16, h - 36))
        sheet.paste(thumb, (x + (w - thumb.width) // 2, y + 27 + (h - 27 - thumb.height) // 2))
sheet.save(out / "source_comparison.jpg", quality=90)

def district(awards, names, maximums, findings):
    return {
        "score": round(sum(awards), 2),
        "criteria": {
            name: {"awarded": award, "maximum": maximum, "deducted": round(maximum - award, 2), "finding": finding}
            for name, award, maximum, finding in zip(names, awards, maximums, findings)
        },
    }

exterior = district(details["exterior"], ["massing_and_proportions", "roof_and_silhouette", "facade_and_openings",
    "material_and_detail", "site_and_approaches"], [2.5, 2, 2.5, 2, 1], [
    "The 12-point GIS footprint and main one- and two-story masses are retained.",
    "Major roof and parapet arrangement reads, with generic equipment in LiDAR-documented locations.",
    "The main fins and glazing band read. The southeast end and entrance opening geometry and masonry approaches remain only partially matched.",
    "Brickwork and precast gain joint and aggregate detail in r04; continuous light stringcourses and simplified returns remain." if revision == "r04" else
    "Continuous bright belts, overly uniform brick and smooth slabs depart from photo evidence.",
    "Entry and grade transition details remain generalized and the independent views have minimal site context.",
])
interior = district(details["interior"], ["layout_and_program", "floor_levels_slabs_stairs",
    "finishes_and_fixed_furnishings", "room_detail_and_evidence"], [3, 2.5, 2.5, 2], [
    "Simulation bays and faculty rooms are present. Purdue's documented six patient rooms, three control rooms and ancillary teaching spaces cannot all be accounted for.",
    "All 36 independent sampled tread and clearance rays pass. The below-grade level and exact floor plan are unverified.",
    "Model bedside casework, rails and monitors are more plausible in r04. Equipment, lighting and service geometry remain generalized." if revision == "r04" else
    "Repeated examination beds and sparse carts leave major gaps against the clinical headwall and furnishings evidence.",
    "The official clinical photographs substantiate some finishes and furniture. Repeat room placements and exact faculty and clinical configurations remain unverified.",
])
result = {
    "building_id": building, "revision": revision, "asset_sha256": digest, "asset_path": str(asset.relative_to(stage)),
    "blender_version": reopen["blender"], "reviewed_views": views, "exterior_score": exterior["score"], "interior_score": interior["score"],
    "exterior": exterior, "interior": interior, "accepted": False,
    "gates": {
        "exact_native_asset_reopens": {"pass": True, "evidence": "SHA, Blender 5.3.0, root and expected active asset collection independently verified."},
        "no_footprint_regression": {"pass": True, "evidence": "GIS FID 218, 12 points, maximum symmetric XY deviation 0.00000982 m."},
        "representative_stair_checks": {"pass": True, "evidence": "Independent 36 tread and headroom samples pass across both above-grade stairs."},
        "reference_coverage": {"pass": False, "evidence": "No complete verified interior survey or dimensional room plan. Northeast, southeast entry, site grade and roof details have limited current or comparable evidence."},
        "no_unresolved_material_discrepancy": {"pass": False, "evidence": "Known source mismatches persist at the brick belts, southeast opening set and clinical headwall and supporting rooms."},
    },
}
(out / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(revision, exterior["score"], interior["score"])
