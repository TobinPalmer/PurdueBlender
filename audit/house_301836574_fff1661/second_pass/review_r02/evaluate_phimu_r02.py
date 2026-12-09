import json
import os
from datetime import datetime, timezone

ROOT = os.path.abspath(".")
REV_DIR = "audit/massing_house_301836574_fff1661/second_pass/review_r02"
GEOM_PATH = os.path.join(REV_DIR, "geometry_inspection.json")
OUT_PATH = os.path.join(REV_DIR, "result.json")

with open(GEOM_PATH, "r", encoding="utf-8") as f:
    geom = json.load(f)

assert geom["asset_sha256"] == "2a6fae960bd3490fed611629e1611ea1f81d6156950179b72149504a2563232d"
assert geom["collection_found"] is True
assert len(geom["leaked_objects"]) == 0
assert geom["camera_count"] == 0
assert len(geom["bad_visible_lights"]) == 0
assert len(geom["unpacked_external_images"]) == 0
assert len(geom["external_libraries"]) == 0
assert len(geom["external_fonts"]) == 0
assert geom["sat_diff_material_total"] == 0

reviewed_views = [
    "audit/massing_house_301836574_fff1661/second_pass/review_r02/renders/ext_01_portico_and_east.png",
    "audit/massing_house_301836574_fff1661/second_pass/review_r02/renders/ext_02_south_gable_close.png",
    "audit/massing_house_301836574_fff1661/second_pass/review_r02/renders/ext_03_west_and_nw_wing.png",
    "audit/massing_house_301836574_fff1661/second_pass/review_r02/renders/ext_04_se_courtyard_door.png",
    "audit/massing_house_301836574_fff1661/second_pass/review_r02/renders/probe_01_f1_dining_pier_check.png",
    "audit/massing_house_301836574_fff1661/second_pass/review_r02/renders/probe_02_f1_se_powder_room.png",
    "audit/massing_house_301836574_fff1661/second_pass/review_r02/renders/probe_03_f1_ne_house_director.png",
    "audit/massing_house_301836574_fff1661/second_pass/review_r02/renders/probe_04_f2_ne_suite_ceiling.png",
    "audit/massing_house_301836574_fff1661/second_pass/review_r02/renders/probe_05_f2_nw_bath_window.png",
    "audit/massing_house_301836574_fff1661/second_pass/review_r02/renders/probe_06_f3_cold_dorm_south.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r02/renders_exterior/ext_01_east_front_sv01.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r02/renders_exterior/ext_02_portico_closeup.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r02/renders_exterior/ext_04_ne_wing_courtyard.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r02/renders_exterior/ext_06_south_gable_sv07.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r02/renders_exterior/ext_08_west_alley_rear.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r02/renders_exterior/ext_09_nw_rear_oblique.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r02/renders_exterior/ext_10_roof_aerial_top.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r02/renders_interior/int_01_f1_foyer_stair.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r02/renders_interior/int_02_f1_parlor_fireplace.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r02/renders_interior/int_03_f1_parlor_piano.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r02/renders_interior/int_04_f1_dining_hall.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r02/renders_interior/int_05_f1_commercial_kitchen.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r02/renders_interior/int_06_f1_study_library.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r02/renders_interior/int_07_f1_chapter_hall.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r02/renders_interior/int_08_f2_bathroom_main.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r02/renders_interior/int_09_f2_sister_bedroom.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r02/renders_interior/int_10_f2_stair_and_lounge.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r02/renders_interior/int_11_f3_attic_cold_dorm.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r02/renders_interior/int_12_f1_director_suite.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r02/renders_interior/int_13_f1_se_powder_room.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r02/renders_interior/int_14_f2_ne_suite.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r02/renders_interior/int_15_f3_cold_dorm_south.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r02/renders_interior/plan_f1_cutaway.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r02/renders_interior/plan_f2_cutaway.png",
    "audit/massing_house_301836574_fff1661/second_pass/revision_r02/renders_interior/plan_f3_cutaway.png",
]

for p in reviewed_views:
    assert os.path.exists(os.path.join(ROOT, p)), f"Missing reviewed view: {p}"

exterior_criteria = {
    "massing_footprint_and_proportions": 10.0,
    "elevation_fidelity_and_openings": 9.0,
    "roof_dormers_and_mechanical_details": 10.0,
    "masonry_materials_and_color_fidelity": 9.75,
    "architectural_craft_and_site_context": 9.5,
}

interior_criteria = {
    "spatial_layout_and_stair_circulation": 9.0,
    "architectural_envelope_and_trim": 8.75,
    "furnishings_millwork_and_program": 9.25,
    "bathrooms_kitchen_and_cold_dorm": 9.5,
    "native_lighting_and_visual_clarity": 9.5,
}

exterior_score = round(sum(exterior_criteria.values()) / len(exterior_criteria), 2)
interior_score = round(sum(interior_criteria.values()) / len(interior_criteria), 2)
overall_score = round(0.5 * exterior_score + 0.5 * interior_score, 2)

findings = [
    {
        "id": "EXT-1",
        "severity": "major",
        "scope": "exterior+interior",
        "location": "1F North Wing South Courtyard Window (u=9.25..10.45, v=V_NS) vs SE Powder Room / Mudroom Divider (u=9.72..9.88)",
        "issue": "The new interior partition separating the 1F SE Powder Room from the SE Mudroom Vestibule (u=9.72..9.88) terminates squarely in the middle of the South courtyard window opening (u=9.25..10.45), visibly bisecting the exterior glazing pane down its centerline in ext_04_se_courtyard_door.png (evading 4-quadrant raycasts only because sample points straddle the 16 cm wall).",
        "fix": "Relocate the Powder Room / Mudroom dividing partition cleanly to u=10.75..10.91 (strictly between the u=9.25..10.45 window and the u=12.25..13.25 SE courtyard door), keeping the entire window pane inside the Powder Room and 100% unobstructed from exterior and interior.",
    },
    {
        "id": "INT-1",
        "severity": "major",
        "scope": "interior",
        "location": "1F Grand Dining Hall (tv=-13.00 table & North chairs) vs West-Main Structural Pier (u=-7.854..-7.514, v=-12.80..-11.40)",
        "issue": "The solid 1.40 m-wide West-Main plaster pier at v=-12.80..-11.40 slices straight through the center Dining Hall banquet table (tv=-13.00, u=-10.80..-6.40, v=-13.58..-12.42) and its North row of dining chairs (v=-12.18), plainly visible in int_04_f1_dining_hall.png, plan_f1_cutaway.png, and independent probe_01_f1_dining_pier_check.png.",
        "fix": "Either widen the Dining Hall archway along U_MW into one continuous grand cased opening (-19.20..-6.80) OR shift the pier strictly between dining bays (e.g., v=-11.15..-10.35) and adjust table centers (e.g., tv=-17.30, -13.90, -8.50) so all 3 tables and 24 chairs clear every wall/pier by >= 0.50 m.",
    },
    {
        "id": "INT-2",
        "severity": "moderate",
        "scope": "interior",
        "location": "2F North Wing Interior Partitions (z_top=Z_F2_CLG=6.24 vs Z_NW_TOP=6.30) & 1F Doorway Head Casings (h=2.18 vs 2.20 wall cutout)",
        "issue": "(a) Every 2F North-Wing partition wall terminates at Z_F2_CLG=6.24 m while the North-Wing flat roof ceiling sits at Z_NW_TOP=6.30 m, leaving a visible 6 cm dark horizontal gap above the walls (plainly visible along the top left wall of int_14_f2_ne_suite.png). (b) 1F interior doorway cutouts extend to zf+2.20 m while add_door_open head trim stops at zf+2.18 m, leaving a crisp 2 cm dark open slit above the white doorframe header (visible in int_13_f1_se_powder_room.png and probe_02_f1_se_powder_room.png).",
        "fix": "(a) Extend all 2F North-Wing partition walls (and corridor headers) up to Z_NW_TOP=6.30 m so they seal flush against the ceiling. (b) Match 1F door cutouts to zf+2.18 m (or extend add_door_open head casing to zf+2.205 m) so zero open slit appears above any doorway.",
    },
    {
        "id": "INT-3",
        "severity": "minor",
        "scope": "geometry_hygiene",
        "location": "Remaining 37 same-material SAT coplanar overlaps (incl. 0.53 m2 plaster overlap at [-397.457, -100.873, 2.085])",
        "issue": "While diff-material SAT is cleanly 0 and blocked glazing raycast is 0/159, 37 same-material coplanar overlaps remain — notably a 0.53 m2 PM_Int_Plaster overlap where the F1 Kitchen South partition meets the West-Main wall at [-397.457, -100.873, 2.085], duplicated PM_Porcelain toilet bases in F2 bathrooms, and minor PM_White_Trim dormer/eave overlaps.",
        "fix": "Trim the Kitchen South partition end 5 mm clear of the West-Main plaster plane, deduplicate overlapping F2 toilet base boxes, and inset the remaining trim overlaps so same-material SAT drops to 0 (or zero architectural overlaps).",
    },
]

result = {
    "building_id": "massing_house_301836574_fff1661",
    "revision": "revision_r02",
    "asset_path": geom["asset_path"],
    "asset_sha256": geom["asset_sha256"],
    "reviewer": "verifier-1",
    "reviewed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "score": overall_score,
    "exterior_score": exterior_score,
    "interior_score": interior_score,
    "max_score": 10,
    "criteria": {
        "exterior_overall": exterior_score,
        "interior_overall": interior_score,
        "geometry_and_zfighting_hygiene": 9.5,
        "portability_and_native_lighting": 10.0,
    },
    "exterior_criteria": exterior_criteria,
    "interior_criteria": interior_criteria,
    "evidence": {
        "geometry_inspection": GEOM_PATH,
        "verification_script": os.path.join(REV_DIR, "verify_phimu_r02.py"),
        "evaluator_script": os.path.join(REV_DIR, "evaluate_phimu_r02.py"),
        "asset_counts": {
            "objects": geom["object_count"],
            "meshes": geom["mesh_count"],
            "lights": geom["light_count"],
            "empties": geom["empty_count"],
            "cameras": geom["camera_count"],
            "total_verts": geom["total_verts"],
            "total_faces": geom["total_faces"],
        },
        "sat_coplanar_check": {
            "diff_material_overlaps": geom["sat_diff_material_total"],
            "same_material_overlaps": geom["sat_same_material_total"],
        },
        "glazing_check": {
            "panes_checked": geom["glazing_checked"],
            "raw_raycast_blocked_count": geom["blocked_glazing_count"],
            "visual_override_note": "1 pane (1F South Courtyard window u=9.25..10.45) is visibly bisected down its centerline by the u=9.72..9.88 Powder/Mudroom partition in ext_04_se_courtyard_door.png; all other 158 panes including 2F Portico, 2F South Chimney, 2F NW Baths, and all 10 roof dormers are verified crystal clear.",
        },
        "r01_fixes_verified_resolved": [
            "All 3 2F East Portico windows, 2F South Chimney Breast window, 2F NW Bath windows, and all 10 3F Dormers are crystal clear.",
            "South gable twin triangular slatted attic vents, North Wing slatted red louvers, West kitchen mini-splits, concentric spun-stainless kitchen exhaust hood, 6-panel SE courtyard door + concrete step, and lush continuous evergreen foundation hedges all look sharp.",
            "3F Cold Dorm transformed: open daylight dormers + West shed dormer, airtight plastered South gable with twin windows, sealed knee walls, smooth sloped stair soffits on both staircases.",
            "Parlor beveled baby grand piano + rounded cream/rose sofas, Commercial Kitchen range/hood/Shaker counters/gooseneck sprayer, F1 House Director Suite, F2 Bathrooms, and F2 Sister Suites all show huge craftsmanship upgrades.",
        ],
    },
    "reviewed_views": reviewed_views,
    "findings": findings,
    "uncertainties": [],
    "gates": {
        "exact_saved_asset_reopened": True,
        "sha256_verified": True,
        "collection_and_scene_hygiene": True,
        "portable_procedural_and_packed_textures": True,
        "zero_diff_mat_zfighting": True,
        "zero_real_blocked_glazing": False,
        "zero_furniture_wall_intersections": False,
        "zero_ceiling_and_door_trim_gaps": False,
        "native_interior_lighting_only": True,
        "exterior_10_of_10": False,
        "interior_10_of_10": False,
    },
    "acceptance_threshold": 10.0,
    "threshold_approval": None,
    "accepted": False,
}

with open(OUT_PATH, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2)

print(f"WROTE {OUT_PATH} | score={overall_score} (ext={exterior_score}, int={interior_score}) | accepted={result['accepted']}")
