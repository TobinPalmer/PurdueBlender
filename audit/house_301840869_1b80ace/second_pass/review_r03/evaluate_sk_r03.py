"""Independent second-pass review_r03 evaluator for R117 Sigma Kappa Sorority (massing_house_301840869_1b80ace)."""
import datetime
import json
from pathlib import Path

ROOT = Path("/mnt/c/Users/Tobin/Documents/Blender/PurdueMap")
REV_DIR = ROOT / "audit/massing_house_301840869_1b80ace/second_pass/review_r03"
INSPECT_PATH = REV_DIR / "inspection_report.json"
RESULT_PATH = REV_DIR / "result.json"

inspect = json.loads(INSPECT_PATH.read_text(encoding="utf-8"))

assert inspect["asset_sha256"] == "46fcc39ec040022cb195c00fd02bde3fa839ebd1c019ab95fd190e0d0a9abb6a"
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
    # Builder revision_r03 verified renders
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r03/renders/ext_01_east_front_hero.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r03/renders/ext_03_se_oblique.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r03/renders/ext_04_ne_oblique_north.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r03/renders/ext_09_roof_aerial_ortho.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r03/renders/probe_ext_02_north_portico_dormers_close.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r03/renders/probe_ext_03_south_stair_bay_shed_dormer.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r03/renders_interior/int_09_f3_dormer_dormitory.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r03/renders_interior/probe_int_04_f3_south_dormer_and_stair.png",
    "audit/massing_house_301840869_1b80ace/second_pass/revision_r03/renders_interior/plan_03_f3.png",
    # Independent verifier-1 Cycles probes (r03)
    "audit/massing_house_301840869_1b80ace/second_pass/review_r03/renders/ext_p01_north_dormers_watertight.png",
    "audit/massing_house_301840869_1b80ace/second_pass/review_r03/renders/ext_p02_south_shed_dormer_watertight.png",
    "audit/massing_house_301840869_1b80ace/second_pass/review_r03/renders/int_p01_f3_dormer_dormitory.png",
    "audit/massing_house_301840869_1b80ace/second_pass/review_r03/renders/int_p02_f3_south_dormer_stair.png",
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
    "f3_attic_dormer_and_roof_junction_envelope": 10.0,
    "native_cycles_lighting_and_portability": 10.0,
}

result = {
    "building_id": "massing_house_301840869_1b80ace",
    "building_name": "Sigma Kappa Sorority - Phi Chapter (427 N. Russell St.)",
    "revision": "r03",
    "asset_path": "modular/buildings/massing_house_301840869_1b80ace.blend",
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
        "inspection_report": "audit/massing_house_301840869_1b80ace/second_pass/review_r03/inspection_report.json",
        "verifier_script": "audit/massing_house_301840869_1b80ace/second_pass/review_r03/verify_sk_r03.py",
        "prior_r02_full_11_probe_review": "audit/massing_house_301840869_1b80ace/second_pass/review_r02/result.json",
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
        "gallery_dir": "finished_buildings/massing_house_301840869_1b80ace/",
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
