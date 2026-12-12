"""Validate the frozen Hicks r05 evidence and total the independent visual awards."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

out = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--asset", type=Path, default=out.parent / "r05/modular/buildings/hicks_library.blend")
parser.add_argument("--renders", type=Path, default=out.parent / "r05/audit/hicks_library/second_pass/r05")
parser.add_argument("--prior", type=Path, default=out.parent / "review_r04")
parser.add_argument("--sources", type=Path, default=Path("audit/hicks_library/second_pass/sources"))
args = parser.parse_args()
digest = hashlib.sha256(args.asset.read_bytes()).hexdigest()
assert digest == "6778b8e563c809fb1509f6e872fc7b1c62d5d66c4bc3cc275a1fe695cace5a23"

def read(directory, filename):
    return json.loads((directory / filename).read_text(encoding="utf-8"))

reopen = read(out, "reopen.json")
assert reopen["asset_sha256"] == digest and reopen["blender"] == "5.3.0"
assert reopen["active_vertex_bounds_m"] == read(args.prior, "reopen.json")["active_vertex_bounds_m"]
assert not any(reopen[key] for key in ("links", "external_images", "materialless", "stair_column_intrusions"))
assert reopen["east_fixed_frame_low_edges_m"] == [0.66]
assert all(hit["z"] == -5.304 for hit in reopen["floor_probes"]["lower_vestibule_shoulder"])

views = []
for group in ("exterior", "interior", "supplemental"):
    directory = out / group if group == "supplemental" else args.renders / group
    extension = "jpg" if group == "supplemental" else "png"
    metadata = read(directory, "render_settings.json")
    assert metadata["asset_sha256"] == digest
    for name, definition in metadata["views"].items():
        with Image.open(directory / f"{name}.{extension}") as image:
            if group != "supplemental":
                assert image.size == tuple(definition["resolution"]), name
            image.verify()
        views.append(f"{group}/{name}.{extension}")

refs = args.prior / "references"
ex = args.renders / "exterior"
interior = args.renders / "interior"
supplement = out / "supplemental"

def sheet(filename, rows):
    width, height = 620, 350
    image = Image.new("RGB", (2 * width, len(rows) * height), "#edf0f1")
    draw = ImageDraw.Draw(image)
    for row, (source, model, label) in enumerate(rows):
        y = row * height
        for column, (path, role) in enumerate(((source, "SOURCE"), (model, "R05"))):
            x = column * width
            with Image.open(path) as original:
                panel = original.convert("RGB")
            if path.name == "pass2_r03_fixes_evidence_sheet.jpg":
                panel = panel.crop((5, 28, 678, 490))
            panel = ImageOps.contain(panel, (width - 18, height - 34))
            draw.text((x + 11, y + 9), f"{role} | {label}", fill="#152127")
            image.paste(panel, (x + (width - panel.width) // 2, y + 23 + (height - 23 - panel.height) // 2))
    image.save(out / filename, quality=91)

sheet("exterior_comparison.jpg", [
    (refs / "wilcox15_ne_1920x1278.jpg", ex / "phys23.png", "2015 northeast berm, parapet and recess"),
    (refs / "pass2_r03_fixes_evidence_sheet.jpg", ex / "east_storefront.png", "2005 East entrance, four fixed bays and sill"),
    (refs / "lib17_west_1200x1200.jpg", ex / "west_entrance.png", "2017 West storefront and southwest slot"),
    (args.sources / "earchives_pulibraries_198.jpg", ex / "southeast.png", "Archival South and East slots"),
    (args.sources / "esri_aerial_crop_z20.jpg", ex / "roof.png", "Aerial roof and hardscape boundary"),
])
sheet("interior_comparison.jpg", [
    (refs / "earchives_pulibraries_233_east_stair_mural.jpg", interior / "foyer_east.png", "Archival East foyer and railing"),
    (refs / "earchives_pulibraries_240_275_stair_flights.jpg", supplement / "stair_shell_detail.jpg", "Archival East switchback"),
    (refs / "purdue_hiks_g_ees_2026.jpg", interior / "ground_entry.png", "2026 Ground plan and local Ground link"),
    (refs / "purdue_lib25_ground_commons.jpg", supplement / "ground_legacy_commons.jpg", "2025 Ground commons versus modeled core"),
    (refs / "purdue_stories22_compact_stacks.jpg", supplement / "partial_basement.jpg", "2022 basement repository versus modeled core"),
    (refs / "purdue_hiks_b_ees_2026.jpg", supplement / "partial_basement.jpg", "2026 basement plan and incomplete model"),
])

def criterion(maximum, award, finding, sources, model_views):
    assert 0 <= award <= maximum
    return {"max": maximum, "awarded": award, "deducted": round(maximum - award, 2),
            "finding": finding, "source_ids": sources, "model_views": model_views}

exterior = {
    "windows_and_openings": criterion(3, 2.88,
        "East and West have four fixed lights with brick sills and a south door pair. The East division is shifted about 0.18 m relative to the dossier's approximate reading. The North 3/4/3 groups and South 2/door/2 arrangement are coherent, with modern verification incomplete.",
        ["FL05_EAST_OBLIQUE", "FL05_EAST_FRONTAL", "WILCOX15_NE", "LIB17_WEST", "EA198_SE", "EA150_S_AERIAL"],
        ["exterior/east_storefront.png", "exterior/west_entrance.png", "exterior/north.png", "exterior/south.png"]),
    "signature_architecture": criterion(2.5, 2.44,
        "All four low recesses have the flush soldier header, dark reveal, horizontal soffit and integrated toe stone. Fine coping laps and flashing remain approximate.",
        ["WILCOX15_NE", "LIB17_WEST", "EA198_SE"], ["exterior/phys23.png", "exterior/northeast_toe.png", "exterior/southeast.png", "exterior/southwest.png"]),
    "proportions_massing_roof": criterion(2, 1.95,
        "The low flat roof, 4.80 m coping and four berms agree with the photos and orthophoto. Fine roof drains and the transition to the south sunken court remain unresolved.",
        ["WILCOX15_NE", "EA150_S_AERIAL", "ESRI_Z20_Z21"], ["exterior/roof.png", "exterior/northeast.png", "exterior/southwest.png"]),
    "materials_and_colour": criterion(1.5, 1.37,
        "Brown running bond, bronze glazing and buff terracotta pavers match the documented material families. Berm pavers read paler and less varied than the Northeast source, with subdued joint depth and runoff variation.",
        ["WILCOX15_NE", "LIB17_WEST"], ["exterior/phys23.png", "exterior/northeast_toe.png", "exterior/west_entrance.png"]),
    "whole_building_consistency": criterion(1, .95,
        "The East sill now matches the West family, and all four obliques read coherently. Current North/South eye-level detail remains less well evidenced. The four cardinal review renders expose several below-grade objects under the stage.",
        ["WILCOX15_NE", "LIB17_WEST", "EA150_S_AERIAL", "EA198_SE"], ["exterior/northeast.png", "exterior/northwest.png", "exterior/southeast.png", "exterior/southwest.png", "exterior/east.png", "exterior/north.png", "exterior/south.png", "exterior/west.png"]),
}
interior_criteria = {
    "floor_levels_slabs_stairs": criterion(3, 2.35,
        "Four clear switchback flights, six turn samples and the continuous Ground threshold pass. The documented Ground and basement datums are present, but only 1/9 and 1/7 corresponding plan sample points hit the intended slabs.",
        ["EA240_275_STAIR_FLIGHTS", "HIKS_EES_2026", "HIKS_B_EES_2026"], ["interior/east_stair_from_g.png", "interior/west_stair_from_1f.png", "interior/ground_entry.png", "supplemental/stair_shell_detail.jpg"]),
    "evidence_based_layout": criterion(3, 1.58,
        "Bridge, three entries, paired wells, core and local Ground link are readable. Both underground wings and the east/west exits, the Stewart connection, the south court and many documented rooms are absent.",
        ["HIKS_EES_2026", "HIKS_B_EES_2026", "MASTERPLAN23", "EA150_S_AERIAL"], ["interior/bridge.png", "interior/south_vestibule.png", "interior/ground_entry.png", "supplemental/ground_legacy_commons.jpg", "supplemental/partial_basement.jpg"]),
    "signature_interior": criterion(2, 1.62,
        "The paired switchbacks and heavy oak/bronze rails compare well with Purdue's archive. The mural walls are plain and current mural survival is undocumented. The modern commons and compact repository remain incomplete.",
        ["EA233_EAST_STAIR_MURAL", "EA240_275_STAIR_FLIGHTS", "LIB25_GROUND_COMMONS", "STORIES22_STACKS"], ["interior/foyer_east.png", "interior/foyer_west.png", "supplemental/stair_shell_detail.jpg", "supplemental/ground_legacy_commons.jpg", "supplemental/partial_basement.jpg"]),
    "materials_ceilings_and_glazing": criterion(2, 1.48,
        "Pavilion quarry tile, deep oak rails, exposed brick, glazing and troffers are legible. Ground fit-out and continuous commons lighting remain schematic. Dark triangular seams are conspicuous in the basement slab.",
        ["EA233_EAST_STAIR_MURAL", "LIB25_GROUND_COMMONS", "STORIES22_STACKS"], ["interior/foyer_east.png", "interior/bridge.png", "supplemental/ground_legacy_commons.jpg", "supplemental/partial_basement.jpg"]),
}
assert all(view in views for criteria in (exterior, interior_criteria) for item in criteria.values() for view in item["model_views"])

def total(criteria):
    return round(sum(item["awarded"] for item in criteria.values()), 2)

def gate(status, evidence):
    return {"status": status, "evidence": evidence}

gates = {
    "identity": gate("pass", "Exact SHA-256 and independently opened Blender 5.3.0 file."),
    "reference_coverage": gate("fail", "Contemporary eye-level North/South and approximate East divider and roof detail lack sufficient coverage for perfect exterior verification. Contemporary 1F interior and architectural sections remain unavailable."),
    "no_unresolved_material_discrepancy": gate("fail", "East knee wall passes, while the plan and photos document missing underground wings and fixtures, and the exact basement render shows triangular slab seams."),
    "reopen": gate("pass", "Expected scene and collection independently opened with 332 active material-assigned meshes."),
    "collection": gate("pass", "Asset_hicks_library and identity AssetRoot_hicks_library present."),
    "portability": gate("pass", "No external images or linked libraries were found."),
    "no_footprint_regression": gate("pass", "Active geometry bounds match the prior independent r04 reopen; the r05 roof extent is coherent with its aerial reference."),
}
summary = {
    "building_id": "hicks_library", "building_name": "Hicks Undergraduate Library", "rank": 28, "revision": "r05",
    "asset_path": "modular/buildings/hicks_library.blend", "asset_sha256": digest,
    "review_type": "primary", "mode": "exterior_and_interior", "review_mode": "exterior_and_interior",
    "reviewer": "Independent Codex second-pass reviewer",
    "reviewed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "score": total(exterior), "exterior_score": total(exterior), "max_score": 10.0,
    "criteria": exterior, "exterior_accepted_10": False,
    "interior_score": total(interior_criteria), "interior_status": "partial",
    "interior": {"score": total(interior_criteria), "max_score": 10.0, "scored": True,
                 "status": "partial", "criteria": interior_criteria},
    "gates": gates, "failed_gates": [name for name, result in gates.items() if result["status"] == "fail"],
    "reviewed_views": views, "reopen": "reopen.json", "notes": "review.md", "acceptance_threshold": 10.0,
    "accepted": False, "overall_accepted": False,
}
(out / "result.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
print(f"Hicks r05 | exterior {summary['exterior_score']:.2f} | interior {summary['interior_score']:.2f} | {len(views)} images")
