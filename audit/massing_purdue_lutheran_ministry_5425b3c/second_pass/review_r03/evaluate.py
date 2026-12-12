"""Check review artifact provenance and record independent PLM r03 ratings."""
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

out = Path(__file__).resolve().parent
base = out.parent
builder = base / "r03"
sources = base / "review_r02" / "sources"
asset = builder / "massing_purdue_lutheran_ministry_5425b3c.blend"

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

digest = hashlib.sha256(asset.read_bytes()).hexdigest()
reopen = load(out / "reopen.json")
assert digest == reopen["sha256"] == "ddfdd16f67453ab9c1dcf98bc69bd7e2b82c3f403441ee6a903a3846400fa923"
assert reopen["blender"] == "5.3.0"
assert not any(reopen[k] for k in ("material_gaps", "external_images", "libraries"))
assert reopen["active_meshes"] == 195 and reopen["bounds_m"][0][2] == 0.0
assert reopen["packed_sign_px"] == [995, 336] and reopen["south_shutter_pair_meshes"] == 2
assert all(reopen["brick_uv_layers"].values())
assert len(reopen["guard_probes"]) == 3 and all(len(rows) == 5 and all(row and "fall guard" in row["name"] for row in rows) for rows in reopen["guard_probes"].values())
assert reopen["stair_pass_counts"] == {"south_entry": 18, "interior": 48, "rear": 60}
assert all(reopen["transition_samples"][key] is None for key in (
    "interior_foyer", "interior_upper_landing", "vestibule_passage", "dining_to_pantry",
))
assert reopen["transition_samples"]["rear_door"]["name"] == "Upper deck door"
assert reopen["prop_probes"]["dining_pantry"]["name"] == "Coffee Station nameplate"
assert reopen["prop_probes"]["lounge_south"]["name"] == "Black Purdue lounge pennant"

all_views = {}
for review, directory in (("independent", out), ("builder", builder)):
    metadata = load(directory / "render_meta.json")
    assert metadata["sha256"] == digest
    all_views[review] = sorted(metadata["views"])
    for view in all_views[review]:
        assert metadata["views"][view]["cutaway"] is False
        with Image.open(directory / (view + ".jpg")) as image:
            image.verify()
assert len(all_views["independent"]) == 5 and len(all_views["builder"]) == 6

pairs = [
    ("V1 | Fowler from south", sources / "streetview_p96xZR5Qx7JJ1MCKPoKlpQ_yaw0.jpg", "Independent street", out / "independent_street.jpg"),
    ("P1 | Archived frontage | former signage", sources / "P1_plm_archived_south_closeup_2017.jpg", "Exact south entry", builder / "south_entry.jpg"),
    ("V2 | West facade", sources / "streetview_Ss1pkaQoKLWinLtzPWBBxA_yaw90.jpg", "Exact northwest side", builder / "northwest_deck.jpg"),
    ("P3 | Current sign artwork", sources / "P3_plm_live_rebranded_logo_2025.jpg", "Exact front sign", builder / "south_entry.jpg"),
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
    "signature_architecture": (2.23, 2.5, "The raised glazed vestibule, four-light box, six-riser entry and guarded rear deck read. The correct current artwork is packed on the south board. West board still has plain text and no rose."),
    "windows_and_openings": (2.70, 3, "West and south one-over-one sashes and shutters, front bay and sidelight read. A full north and upper east opening survey is absent."),
    "materials_and_colour": (1.14, 1.5, "Butter-yellow siding, pale trim and cleaner charcoal base read. The chimney now reads as red-brown brick. The shingle field still reads smooth and the blinds densely patterned."),
    "consistency": (.85, 1, "Forms read across the principal sides. Staged ground plane is presentation only. Front patio detail and rear approaches remain incomplete."),
})
interior = score({
    "layout_and_program": (2.30, 3, "Floor 1 public room groupings read, with observable lounge and dining relationships. The pantry doorway is offset, the office and restroom fit-outs are schematic, and Floor 2 partitions remain estimated."),
    "elevations_slabs_and_stairs": (2.14, 2.5, "Raised floors at 1.08 and 3.92 m, drop ceilings and sampled circulation are present. Guards are present on both sides of the upper stairwell. Actual stair location and dimensions are architectural estimates."),
    "finishes_and_fixtures": (1.88, 2.5, "Painted linings and lit troffers improve the public rooms. Closely documented trim, panel grooves, pantry fittings, and furniture remain schematic."),
    "room_detail_and_evidence": (1.31, 2, "Public room views show source anchors. The pantry sign and lounge pennant extend across portions of open doorways. The furniture and fuller decor vary from IN4 and IN8. The unfinished cellar is intentionally outside the above-grade scope."),
})
result = {
    "building_id": asset.stem, "revision": "r03", "asset_sha256": digest, "blender_version": reopen["blender"],
    "exterior_score": exterior["score"], "interior_score": interior["score"], "exterior": exterior,
    "interior": interior, "accepted": False, "reviewed_views": all_views,
    "gates": {
        "exact_native_asset_reopens": {"pass": True, "evidence": "SHA, Blender 5.3.0, expected scene/collection, root identity and material assignment independently verified."},
        "self_contained": {"pass": True, "evidence": "No unpacked external file images or linked libraries."},
        "no_footprint_regression": {"pass": True, "evidence": "No unexplained footprint change. Documented volume corrections keep main width 8.31 m and local root; The stair toe reaches -8.95 m as in r02. The added rear guard cap extends the overall bounds to +7.316 m at the landing."},
        "representative_stair_checks": {"pass": True, "evidence": "18 entry, 48 interior and 60 rear modeled tread and overhead samples pass."},
        "sampled_modeled_guards": {"pass": True, "evidence": "15 rail-height rays hit the three edge guards added at the upper stair and rear landing."},
        "reference_coverage": {"pass": False, "evidence": "Rear and upper east openings, Floor 1 enclosed rooms and complete Floor 2 fit-out remain incompletely photographed. IN2 and IN7 unavailable for independent inspection."},
        "no_unresolved_material_discrepancy": {"pass": False, "evidence": "West sign, roof surface, room fittings and decor remain discrepant. Two added wall objects overlap door apertures."},
    },
}
(out / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(f"PLM r03 {exterior['score']:.2f} exterior, {interior['score']:.2f} interior")
