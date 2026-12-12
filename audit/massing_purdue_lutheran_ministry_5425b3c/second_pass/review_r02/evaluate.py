"""Check review artifact provenance and record independent PLM r02 ratings."""
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

out = Path(__file__).resolve().parent
base = out.parent
builder = base / "r02"
sources = out / "sources"
asset = base / "massing_purdue_lutheran_ministry_5425b3c.blend"

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

digest = hashlib.sha256(asset.read_bytes()).hexdigest()
reopen = load(out / "reopen.json")
assert digest == reopen["sha256"] == "62025910b0fb1be509807ee069ebf00b274c222ffa2cea3941631ff72e939c8f"
assert reopen["blender"] == "5.3.0"
assert not any(reopen[k] for k in ("material_gaps", "external_images", "libraries"))
assert reopen["active_meshes"] == 178 and reopen["bounds_m"][0][2] == 0.0
assert reopen["stair_pass_counts"] == {"south_entry": 18, "interior": 48, "rear": 60}
assert all(reopen["transition_samples"][key] is None for key in (
    "interior_foyer", "interior_upper_landing", "vestibule_passage", "dining_to_pantry",
    "rear_landing_outboard_guard", "rear_landing_west_guard", "upper_stair_west_guard_south", "upper_stair_west_guard_north",
))
assert reopen["transition_samples"]["rear_door"]["name"] == "Upper deck door"

all_views = {}
for review, directory in (("independent", out), ("builder", builder)):
    metadata = load(directory / "render_meta.json")
    assert metadata["sha256"] == digest
    all_views[review] = sorted(metadata["views"])
    for view in all_views[review]:
        assert metadata["views"][view]["cutaway"] is False
        with Image.open(directory / (view + ".jpg")) as image:
            image.verify()
assert len(all_views["independent"]) == 5 and len(all_views["builder"]) == 11

pairs = [
    ("V1 | Fowler from south", sources / "streetview_p96xZR5Qx7JJ1MCKPoKlpQ_yaw0.jpg", "Independent street", out / "independent_street.jpg"),
    ("P1 | Archived frontage | former signage", sources / "P1_plm_archived_south_closeup_2017.jpg", "Exact south entry", builder / "south_entry.jpg"),
    ("V2 | West facade", sources / "streetview_Ss1pkaQoKLWinLtzPWBBxA_yaw90.jpg", "Exact northwest side", builder / "northwest_deck.jpg"),
    ("D1 | LiDAR profile", sources / "D1_lidar_2018_roof_planes_and_zones.jpg", "Exact roof", builder / "roof.jpg"),
    ("IN4 | Dining looking north", sources / "IN4_plm_nw_dining_united_by_faith_north_view_2024.jpg", "Independent dining", out / "independent_dining.jpg"),
    ("IN8 | Lounge looking south", sources / "IN8_plm_east_lounge_south_view_grid_ceiling_2024.jpg", "Independent lounge", out / "independent_lounge.jpg"),
    ("IN12 | Reconstructed plan and section", sources / "IN12_plm_interior_floorplans_and_section_diagram.jpg", "Independent upper landing", out / "independent_upper_landing.jpg"),
]
w, h = 610, 355
sheet = Image.new("RGB", (w * 2, h * len(pairs)), "#eff1f2")
draw = ImageDraw.Draw(sheet)
for row, (source_title, source_path, model_title, model_path) in enumerate(pairs):
    for col, (title, path) in enumerate(((source_title, source_path), (model_title, model_path))):
        x, y = col * w, row * h
        draw.text((x+10, y+7), title, fill="#161c20")
        with Image.open(path) as picture:
            thumb = ImageOps.contain(picture.convert("RGB"), (w-18,h-30))
        sheet.paste(thumb, (x+(w-thumb.width)//2, y+22+(h-22-thumb.height)//2))
sheet.save(out / "source_comparison.jpg", quality=90)

def score(criteria):
    return {
        "score": round(sum(value[0] for value in criteria.values()), 2),
        "criteria": {
            name: {"awarded": award, "maximum": total, "deducted": round(total-award, 2), "finding": finding}
            for name,(award,total,finding) in criteria.items()
        },
    }

exterior = score({
    "proportions_massing_roof": (1.89, 2, "The volume splits, eave, ridge, chimney and rear deck match the documented dimensions. Main hip slopes are 32.81–33.90 degrees against 34.1–34.8 degrees in the LiDAR interpretation."),
    "signature_architecture": (2.00, 2.5, "The raised glazed vestibule, four-light box, six-riser entry and raised rear deck read. Both boards lack the source graphics, and two sides of the rear stair landing lack rails."),
    "windows_and_openings": (2.46, 3, "West one-over-one sash schedule and shutters, front bay and sidelight read. Both upper south sashes lack shutters visible across multiple sources, and a full north and upper east opening survey is absent."),
    "materials_and_colour": (.99, 1.5, "Butter-yellow siding, pale trim and charcoal base read. The shingle field and mortar are weak, the chimney appears light against direct red-brown evidence, and the blinds read densely patterned and opaque."),
    "consistency": (.84, 1, "Forms read across the principal sides. Staged ground plane is presentation only. Front patio detail and rear approaches remain incomplete."),
})
interior = score({
    "layout_and_program": (2.30, 3, "Floor 1 public room groupings read, with observable lounge and dining relationships. The pantry doorway is offset, the office and restroom fit-outs are schematic, and Floor 2 partitions remain estimated."),
    "elevations_slabs_and_stairs": (1.83, 2.5, "Raised floors at 1.08 and 3.92 m, drop ceilings and sampled circulation are present. The upper stair has a bare west edge and its route and dimensions are architectural estimates."),
    "finishes_and_fixtures": (1.58, 2.5, "Room grids, some boards, casework and carpet are recognizable. Exposed yellow horizontal shell facing inside rooms, weak light panels and schematic fittings differ from reference."),
    "room_detail_and_evidence": (1.31, 2, "Public room views show source anchors. Layout, furniture density, media wall detail and finishing vary from IN4 and IN8. The unfinished cellar is intentionally outside the above-grade scope."),
})
result = {
    "building_id": asset.stem, "revision": "r02", "asset_sha256": digest, "blender_version": reopen["blender"],
    "exterior_score": exterior["score"], "interior_score": interior["score"], "exterior": exterior,
    "interior": interior, "accepted": False, "reviewed_views": all_views,
    "gates": {
        "exact_native_asset_reopens": {"pass": True, "evidence": "SHA, Blender 5.3.0, expected scene/collection, root identity and material assignment independently verified."},
        "self_contained": {"pass": True, "evidence": "No unpacked external file images or linked libraries."},
        "no_footprint_regression": {"pass": True, "evidence": "No unexplained footprint change. Documented volume corrections keep main width 8.31 m and local root; front toe gain to -8.95 m and north stair landing to +7.30 m are explicit measured-evidence-related changes outside the original rectangle."},
        "representative_stair_checks": {"pass": True, "evidence": "18 entry, 48 interior and 60 rear modeled tread and overhead samples pass."},
        "complete_modeled_circulation": {"pass": False, "evidence": "Two free edges of rear landing and west edge of upper stair void lack guard geometry."},
        "reference_coverage": {"pass": False, "evidence": "Rear and upper east openings, Floor 1 enclosed rooms and complete Floor 2 fit-out remain incompletely photographed. IN2 and IN7 unavailable for independent inspection."},
        "no_unresolved_material_discrepancy": {"pass": False, "evidence": "South shutters, sign graphics, chimney and room finishes differ from evidence."},
    },
}
(out / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(f"PLM r02 {exterior['score']:.2f} exterior, {interior['score']:.2f} interior")
