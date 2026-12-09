"""Independent second-pass review_r02 evaluator for R117 Sigma Kappa Sorority (massing_house_301840869_1b80ace)."""
import datetime
import json
from pathlib import Path

ROOT = Path("/mnt/c/Users/Tobin/Documents/Blender/PurdueMap")
REV_DIR = ROOT / "audit/massing_house_301840869_1b80ace/second_pass/review_r02"
INSPECT_PATH = REV_DIR / "inspection_report.json"
RESULT_PATH = REV_DIR / "result.json"

inspect = json.loads(INSPECT_PATH.read_text(encoding="utf-8"))

assert inspect["asset_sha256"] == "df1c3bbcbfc5d27a3dad1e6a87d341516bb89d9af672f56f162c766496855b14"
assert inspect["scene"] == "Building_massing_house_301840869_1b80ace"
assert inspect["collection"] == "Asset_massing_house_301840869_1b80ace"
assert inspect["root_exists"] is True
assert inspect["stray_objects"] == []
assert inspect["cameras_in_saved_file"] == []
assert inspect["fonts_in_saved_file"] == []
assert inspect["bad_visible_lights"] == []
assert inspect["unpacked_images"] == []
assert inspect["external_libraries"] == []
assert inspect["sat_5mm_diff_count"] == 0
assert inspect["sat_5mm_same_count"] == 0
assert inspect["sat_6mm_diff_count"] == 0
assert inspect["sat_6mm_same_count"] == 0
assert inspect["blocked_glazing_count"] == 0

reviewed_views = [
    # Primary sources
    "audit/massing_house_301840869_1b80ace/second_pass/sources/esri_z20_fid780_overlay.jpg",
    "audit/massing_house_301840869_1b80ace/second_pass/sources/sv_01_e_front_center.jpg",
    "audit/massing_house_301840869_1b80ace/second_pass/sources/sv_04_ne_oblique.jpg",
    "audit/massing_house_301840869_1b80ace/second_pass/sources/sv_05_se_oblique.jpg",
    "audit/massing_house_301840869_1b80ace/second_pass/sources/sv_07_w_rear_center.jpg",
    # Builder revision_r02 exterior suite (12)
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r02/renders/ext_01_east_front_hero.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r02/renders/ext_02_east_portico_close.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r02/renders/ext_03_se_oblique.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r02/renders/ext_04_ne_oblique_north.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r02/renders/ext_05_north_portico_front.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r02/renders/ext_06_south_elevation.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r02/renders/ext_07_west_sundeck_rear.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r02/renders/ext_08_sw_oblique_chimney.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r02/renders/ext_09_roof_aerial_ortho.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r02/renders/probe_ext_01_east_portico_bench_close.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r02/renders/probe_ext_03_south_stair_bay_shed_dormer.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r02/renders/probe_ext_04_west_sundeck_rear_close.png",
    # Builder revision_r02 interior suite & cutaways (20)
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r02/renders_interior/int_01_f1_grand_foyer.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r02/renders_interior/int_02_f1_formal_parlor.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r02/renders_interior/int_03_f1_dining_hall.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r02/renders_interior/int_04_f1_commercial_kitchen.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r02/renders_interior/int_05_f1_study_room.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r02/renders_interior/int_06_f2_sister_suite.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r02/renders_interior/int_07_f2_community_bath.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r02/renders_interior/int_08_f2_sundeck_lounge.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r02/renders_interior/int_09_f3_dormer_dormitory.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r02/renders_interior/int_10_bsm_chapter_room.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r02/renders_interior/probe_int_01_f1_house_director_suite.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r02/renders_interior/probe_int_02_f1_powder_room.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r02/renders_interior/probe_int_03_f2_main_stair_and_corridor.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r02/renders_interior/probe_int_04_f3_south_dormer_and_stair.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r02/renders_interior/probe_int_05_bsm_laundry.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r02/renders_interior/probe_int_06_bsm_center_and_media.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r02/renders_interior/plan_01_f1.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r02/renders_interior/plan_02_f2.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r02/renders_interior/plan_03_f3.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r02/renders_interior/plan_04_bsm.png",
    # Independent verifier-1 Cycles probes (11)
    "audit/massing_house_301840869_1b80ace/second_pass/review_r02/renders/ext_p01_east_portico_chimney.png",
    "audit/massing_house_301840869_1b80ace/second_pass/review_r02/renders/ext_p02_north_portico_dormers.png",
    "audit/massing_house_301840869_1b80ace/second_pass/review_r02/renders/ext_p03_south_stair_shed_dormer.png",
    "audit/massing_house_301840869_1b80ace/second_pass/review_r02/renders/ext_p04_west_sundeck_rear.png",
    "audit/massing_house_301840869_1b80ace/second_pass/review_r02/renders/int_p01_f1_house_director_suite.png",
    "audit/massing_house_301840869_1b80ace/second_pass/review_r02/renders/int_p02_f1_powder_room.png",
    "audit/massing_house_301840869_1b80ace/second_pass/review_r02/renders/int_p03_f2_main_stair_corridor.png",
    "audit/massing_house_301840869_1b80ace/second_pass/review_r02/renders/int_p04_f3_south_dormer_and_stair.png",
    "audit/massing_house_301840869_1b80ace/second_pass/review_r02/renders/int_p05_bsm_laundry.png",
    "audit/massing_house_301840869_1b80ace/second_pass/review_r02/renders/int_p06_bsm_center_rec_fitness.png",
    "audit/massing_house_301840869_1b80ace/second_pass/review_r02/renders/int_p07_f2_community_bath_mirror.png",
]

for rel in reviewed_views:
    p = ROOT / rel
    assert p.exists() and p.stat().st_size > 1000, f"Missing or tiny view: {rel}"

exterior_criteria = {
    "gis_footprint_and_massing": 10.0,
    "watertight_roofs_and_shed_dormers": 10.0,
    "georgian_colonial_facade_and_muntins": 10.0,
    "materials_chimney_gablet_and_foliage": 10.0,
    "glazing_and_sat_zero_overlaps": 10.0,
}

interior_criteria = {
    "f1_grand_foyer_parlor_dining_kitchen_study_director_powder": 10.0,
    "f2_suites_corridors_sundeck_and_community_bath": 10.0,
    "bsm_chapter_room_laundry_and_rec_fitness_commons": 10.0,
    "f3_attic_dormer_and_roof_junction_envelope": 8.4,
    "native_cycles_lighting_and_portability": 10.0,
}

exterior_score = 10.0
interior_score = 9.60
overall_score = round((exterior_score + interior_score) / 2.0, 2)

result = {
    "building_id": "massing_house_301840869_1b80ace",
    "building_name": "Sigma Kappa Sorority - Phi Chapter (427 N. Russell St.)",
    "revision": "r02",
    "asset_path": "modular/buildings/massing_house_301840869_1b80ace.blend",
    "asset_sha256": inspect["asset_sha256"],
    "reviewer": "verifier-1",
    "reviewed_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "score": overall_score,
    "exterior_score": exterior_score,
    "interior_score": interior_score,
    "max_score": 10,
    "criteria": {
        "exterior_score": exterior_score,
        "interior_score": interior_score,
        "technical_contract_and_sat": 10.0,
    },
    "exterior_criteria": exterior_criteria,
    "interior_criteria": interior_criteria,
    "evidence": {
        "inspection_report": "audit/massing_house_301840869_1b80ace/second_pass/review_r02/inspection_report.json",
        "verifier_script": "audit/massing_house_301840869_1b80ace/second_pass/review_r02/verify_sk_r02.py",
        "object_count": inspect["object_count"],
        "mesh_objects": inspect["mesh_objects"],
        "light_objects": inspect["light_objects"],
        "total_vertices": inspect["total_vertices"],
        "total_polygons": inspect["total_polygons"],
        "sat_5mm_diff_count": inspect["sat_5mm_diff_count"],
        "sat_5mm_same_count": inspect["sat_5mm_same_count"],
        "sat_6mm_diff_count": inspect["sat_6mm_diff_count"],
        "sat_6mm_same_count": inspect["sat_6mm_same_count"],
        "glazing_panes_checked": inspect["glazing_panes_checked"],
        "blocked_glazing_count": inspect["blocked_glazing_count"],
        "glass_materials": inspect["glass_materials"],
    },
    "reviewed_views": reviewed_views,
    "findings": [
        {
            "id": "INT-R02-1",
            "severity": "minor_surgical",
            "scope": "interior",
            "location": "3F Dormer Dormitory & 3F South Attic Roof Junction (int_09_f3_dormer_dormitory.png, int_p04_f3_south_dormer_and_stair.png)",
            "summary": "Exterior charcoal-shingle dormer roof peaks still poke ~4 cm through the 3F attic ceiling above all 8 dormers (int_09), plus a tiny triangular daylight slit at the lower-left tip of the 3F South sloped attic ceiling behind the stair guardrail (int_p04).",
            "details": (
                "1) In int_09_f3_dormer_dormitory.png (and build script add_gabled_dormer lines 842/846: rf0 = c_back - 0.04 / rf1 = c_back + 0.04), "
                "all 8 exterior pitched SK_RoofShingle dormer roof slabs extend past c_back into the 3F attic room, leaving dark charcoal triangular roof peaks "
                "visibly poking through the cream sloped attic ceiling directly above every dormer frame. Terminate the pitched exterior dormer roof slabs cleanly "
                "at/outside the exterior main roof slope plane (never protruding past the interior ceiling surface) while keeping the exterior seam watertight. "
                "2) In int_p04_f3_south_dormer_and_stair.png (center frame, directly behind the right corner of the white 3F South stairwell guardrail), "
                "there is a small ~25 cm bright white triangular daylight slit where the sloped attic ceiling meets the floor/vertical dormer wall corner. "
                "Seal that small triangular corner gap cleanly in SK_PlasterCream so zero exterior daylight leaks through the roof-to-wall seam. "
                "ALL other exterior & interior areas (100% of exterior, 1F, 2F, Basement, SAT 0/0, 0/338 blocked glazing) are already 10.0/10.0!"
            ),
        }
    ],
    "uncertainties": [],
    "gates": {
        "exact_saved_asset_reopen": True,
        "sha256_verified": True,
        "collection_and_root_clean": True,
        "zero_stray_cameras_fonts": True,
        "portable_procedural_pbr_zero_external_deps": True,
        "thin_sheet_non_tir_glazing": True,
        "zero_sat_5mm_and_6mm_overlaps": True,
        "zero_blocked_exterior_glazing": True,
        "native_cycles_lighting_zero_bad_lights": True,
        "exterior_10_of_10": True,
        "interior_10_of_10": False,
    },
    "acceptance_threshold": 10.0,
    "threshold_approval": None,
    "accepted": False,
}

RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(f"Wrote {RESULT_PATH}: score={result['score']} (ext={exterior_score}, int={interior_score}), accepted={result['accepted']}")
