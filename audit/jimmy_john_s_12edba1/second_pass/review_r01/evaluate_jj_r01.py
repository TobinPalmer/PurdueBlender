"""Independent second-pass review_r01 evaluator for R141 Jimmy John's Gourmet Sandwiches (massing_jimmy_john_s_12edba1)."""
import datetime
import json
from pathlib import Path

ROOT = Path("/mnt/c/Users/Tobin/Documents/Blender/PurdueMap")
REV_DIR = ROOT / "audit/massing_jimmy_john_s_12edba1/second_pass/review_r01"
INSPECT_PATH = REV_DIR / "inspection_report.json"
RESULT_PATH = REV_DIR / "result.json"

inspect = json.loads(INSPECT_PATH.read_text(encoding="utf-8"))

assert inspect["asset_sha256"] == "ca649c938a588b879757e07e512a33f1ae3fc6157b230a86eaf392e8aafadd36"
assert inspect["scene"] == "Building_massing_jimmy_john_s_12edba1"
assert inspect["collection"] == "Asset_massing_jimmy_john_s_12edba1"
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
    "audit/massing_jimmy_john_s_12edba1/second_pass/sources/gsv_01_north_front_state_st.jpg",
    "audit/massing_jimmy_john_s_12edba1/second_pass/sources/gsv_02_nw_oblique_state_st.jpg",
    "audit/massing_jimmy_john_s_12edba1/second_pass/sources/gsv_03_ne_oblique_state_st.jpg",
    "audit/massing_jimmy_john_s_12edba1/second_pass/sources/gsv_07_south_rear_wood_st.jpg",
    "audit/massing_jimmy_john_s_12edba1/second_pass/sources/esri_z20_footprint_overlay.png",
    # Builder revision_r01 suite (20)
    "audit/massing_jimmy_john_s_12edba1/second_pass/revision_r01/ext_01_north_front_state_st.png",
    "audit/massing_jimmy_john_s_12edba1/second_pass/revision_r01/ext_02_north_closeup_storefront.png",
    "audit/massing_jimmy_john_s_12edba1/second_pass/revision_r01/ext_03_nw_oblique_pylon_west.png",
    "audit/massing_jimmy_john_s_12edba1/second_pass/revision_r01/ext_04_ne_oblique_patio.png",
    "audit/massing_jimmy_john_s_12edba1/second_pass/revision_r01/ext_05_west_driveway_facade.png",
    "audit/massing_jimmy_john_s_12edba1/second_pass/revision_r01/ext_06_sw_oblique_rear.png",
    "audit/massing_jimmy_john_s_12edba1/second_pass/revision_r01/ext_07_south_rear_service.png",
    "audit/massing_jimmy_john_s_12edba1/second_pass/revision_r01/ext_09_east_side_facade.png",
    "audit/massing_jimmy_john_s_12edba1/second_pass/revision_r01/ext_10_aerial_roof_ortho.png",
    "audit/massing_jimmy_john_s_12edba1/second_pass/revision_r01/int_01_dining_hero_counter.png",
    "audit/massing_jimmy_john_s_12edba1/second_pass/revision_r01/int_02_dining_vault_front.png",
    "audit/massing_jimmy_john_s_12edba1/second_pass/revision_r01/int_03_dining_booths_signs.png",
    "audit/massing_jimmy_john_s_12edba1/second_pass/revision_r01/int_04_west_barstools_bev.png",
    "audit/massing_jimmy_john_s_12edba1/second_pass/revision_r01/int_05_order_counter_makeline.png",
    "audit/massing_jimmy_john_s_12edba1/second_pass/revision_r01/int_06_bread_ovens_backline.png",
    "audit/massing_jimmy_john_s_12edba1/second_pass/revision_r01/int_07_ada_restroom_womens.png",
    "audit/massing_jimmy_john_s_12edba1/second_pass/revision_r01/int_08_boh_prep_slicer_sink.png",
    "audit/massing_jimmy_john_s_12edba1/second_pass/revision_r01/int_09_boh_dispatch_racks.png",
    "audit/massing_jimmy_john_s_12edba1/second_pass/revision_r01/plan_01_floor1_cutaway.png",
    # Independent verifier-1 Cycles probes (8)
    "audit/massing_jimmy_john_s_12edba1/second_pass/review_r01/renders/ext_p01_north_front_struts_patio.png",
    "audit/massing_jimmy_john_s_12edba1/second_pass/review_r01/renders/ext_p02_nw_pylon_west_storefront.png",
    "audit/massing_jimmy_john_s_12edba1/second_pass/review_r01/renders/ext_p03_south_rear_doors_bollards.png",
    "audit/massing_jimmy_john_s_12edba1/second_pass/review_r01/renders/int_p01_dining_to_front_glazing.png",
    "audit/massing_jimmy_john_s_12edba1/second_pass/review_r01/renders/int_p02_counter_makeline_menu.png",
    "audit/massing_jimmy_john_s_12edba1/second_pass/review_r01/renders/int_p03_restroom_mens_check.png",
    "audit/massing_jimmy_john_s_12edba1/second_pass/review_r01/renders/int_p04_boh_kitchen_slicer_sink.png",
    "audit/massing_jimmy_john_s_12edba1/second_pass/review_r01/renders/int_p05_boh_dispatch_and_cooler.png",
]

for rel in reviewed_views:
    p = ROOT / rel
    assert p.exists() and p.stat().st_size > 1000, f"Missing or tiny view: {rel}"

exterior_criteria = {
    "lidar_roof_osm_footprint_and_north_orientation": 10.0,
    "flared_struts_gable_fascia_and_storefront_glazing": 10.0,
    "signage_medallion_neon_pylon_and_patio_fence": 10.0,
    "ribbed_siding_rear_doors_bollards_and_roof_fans": 10.0,
    "glazing_and_sat_zero_overlaps": 10.0,
}

interior_criteria = {
    "vaulted_dining_room_booths_barstools_and_signage": 10.0,
    "order_counter_makeline_menu_and_bread_ovens": 10.0,
    "dual_ada_restrooms_recessed_sinks_and_tile": 10.0,
    "boh_prep_kitchen_slicer_sink_cooler_and_dispatch": 10.0,
    "native_cycles_lighting_and_portability": 10.0,
}

result = {
    "building_id": "massing_jimmy_john_s_12edba1",
    "building_name": "Jimmy John's Gourmet Sandwiches (311 W. State St., Store #9006)",
    "revision": "r01",
    "asset_path": "modular/buildings/massing_jimmy_john_s_12edba1.blend",
    "asset_sha256": inspect["asset_sha256"],
    "reviewer": "verifier-1",
    "reviewed_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "score": 10.0,
    "exterior_score": 10.0,
    "interior_score": 10.0,
    "max_score": 10,
    "criteria": {
        "exterior_score": 10.0,
        "interior_score": 10.0,
        "technical_contract_and_sat": 10.0,
    },
    "exterior_criteria": exterior_criteria,
    "interior_criteria": interior_criteria,
    "evidence": {
        "inspection_report": "audit/massing_jimmy_john_s_12edba1/second_pass/review_r01/inspection_report.json",
        "verifier_script": "audit/massing_jimmy_john_s_12edba1/second_pass/review_r01/verify_jj_r01.py",
        "object_count": inspect["object_count"],
        "mesh_objects": inspect["mesh_objects"],
        "light_objects": inspect["light_objects"],
        "total_vertices": inspect["total_vertices"],
        "total_polygons": inspect["total_polygons"],
        "packed_images_count": len(inspect["packed_images"]),
        "sat_5mm_diff_count": inspect["sat_5mm_diff_count"],
        "sat_5mm_same_count": inspect["sat_5mm_same_count"],
        "sat_6mm_diff_count": inspect["sat_6mm_diff_count"],
        "sat_6mm_same_count": inspect["sat_6mm_same_count"],
        "glazing_panes_checked": inspect["glazing_panes_checked"],
        "blocked_glazing_count": inspect["blocked_glazing_count"],
        "glass_materials": inspect["glass_materials"],
        "gallery_dir": "finished_buildings/massing_jimmy_john_s_12edba1/",
    },
    "reviewed_views": reviewed_views,
    "findings": [],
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
        "interior_10_of_10": True,
    },
    "acceptance_threshold": 10.0,
    "threshold_approval": None,
    "accepted": True,
}

RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(f"Wrote {RESULT_PATH}: score={result['score']}, accepted={result['accepted']}")
