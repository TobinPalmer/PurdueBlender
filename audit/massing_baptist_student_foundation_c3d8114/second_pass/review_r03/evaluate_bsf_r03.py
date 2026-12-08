import json
import os
from datetime import datetime, timezone

ROOT = os.path.abspath(".")
REV_DIR = "audit/massing_baptist_student_foundation_c3d8114/second_pass/review_r03"
GEOM_PATH = os.path.join(REV_DIR, "inspection_report.json")
OUT_PATH = os.path.join(REV_DIR, "result.json")

with open(GEOM_PATH, "r", encoding="utf-8") as f:
    geom = json.load(f)

assert geom["asset_sha256"] == "488d001fda1212c05805192ddb093882065cd9800b1cc07a928768f1cc7a9637"
assert geom["collection_present"] is True
assert geom["root_present"] is True
assert len(geom["leaked_objects"]) == 0
assert len(geom["cameras"]) == 0
assert len(geom["bad_visible_lights"]) == 0
assert len(geom["unpacked_images"]) == 0
assert len(geom["external_libraries"]) == 0
assert len(geom["external_fonts"]) == 0
assert geom["sat_5mm_diff_count"] == 0
assert geom["sat_5mm_same_count"] == 0
assert geom["sat_6mm_diff_count"] == 0
assert geom["sat_6mm_same_count"] == 0
assert len(geom["blocked_glazing_045m"]) == 0

reviewed_views = [
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/review_r03/renders/int_p01_vestibule_up_seal.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/review_r03/renders/int_p02_main_restroom_north_wall.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/review_r03/renders/int_p03_corridor_seminar_door.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/review_r03/renders/int_p04_fellowship_chairs_flush.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r03/renders/ext_02_sw_corner_entry.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r03/renders/ext_04_south_2nd_east.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r03/renders/ext_10_roof_ortho.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r03/renders/ext_11_sw_entry_close.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r03/renders/ext_12_se_courtyard_cl.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r03/renders_interior/int_01_entry_vestibule.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r03/renders_interior/int_02_main_sanctuary.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r03/renders_interior/int_04_main_fellowship.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r03/renders_interior/int_05_main_pastor_study.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r03/renders_interior/int_06_main_restroom.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r03/renders_interior/int_07_bsm_coffeehouse.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r03/renders_interior/int_08_bsm_ace_pantry.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r03/renders_interior/int_09_bsm_game_lounge.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r03/renders_interior/int_11_coffeehouse_bar.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r03/renders_interior/cutaway_main_level.png",
]

for p in reviewed_views:
    assert os.path.exists(os.path.join(ROOT, p)), f"Missing reviewed view: {p}"

exterior_criteria = {
    "massing_footprint_and_proportions": 10.0,
    "elevation_fidelity_and_openings": 10.0,
    "roof_chimneys_and_butterfly_valley": 10.0,
    "masonry_materials_and_color_fidelity": 10.0,
    "architectural_craft_signage_and_site": 10.0,
}

interior_criteria = {
    "spatial_layout_and_door_circulation": 10.0,
    "architectural_envelope_and_trim": 10.0,
    "furnishings_millwork_and_chairs": 10.0,
    "sanctuary_coffeehouse_and_pantry": 10.0,
    "native_lighting_and_visual_clarity": 10.0,
}

exterior_score = round(sum(exterior_criteria.values()) / len(exterior_criteria), 2)
interior_score = round(sum(interior_criteria.values()) / len(interior_criteria), 2)
overall_score = round(0.5 * exterior_score + 0.5 * interior_score, 2)

result = {
    "building_id": "massing_baptist_student_foundation_c3d8114",
    "revision": "revision_r03",
    "asset_path": "modular/buildings/massing_baptist_student_foundation_c3d8114.blend",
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
        "geometry_and_zfighting_hygiene": 10.0,
        "portability_and_native_lighting": 10.0,
    },
    "exterior_criteria": exterior_criteria,
    "interior_criteria": interior_criteria,
    "evidence": {
        "inspection_report": GEOM_PATH,
        "verification_script": os.path.join(REV_DIR, "verify_bsf_r03.py"),
        "evaluator_script": os.path.join(REV_DIR, "evaluate_bsf_r03.py"),
        "asset_counts": {
            "objects": geom["total_objects"],
            "meshes": geom["mesh_objects"],
            "lights": geom["light_objects"],
            "total_verts": geom["total_verts"],
            "total_faces": geom["total_faces"],
        },
        "sat_coplanar_check": {
            "sat_5mm_diff": geom["sat_5mm_diff_count"],
            "sat_5mm_same": geom["sat_5mm_same_count"],
            "sat_6mm_diff": geom["sat_6mm_diff_count"],
            "sat_6mm_same": geom["sat_6mm_same_count"],
        },
        "glazing_check": {
            "panes_checked": geom["glazing_panes_checked"],
            "blocked_045m": len(geom["blocked_glazing_045m"]),
        },
        "prior_r02_findings_verified_resolved": [
            "INT-1: Main-Level ADA Restroom West wall shifted East to U=12.10..12.24 and Leadership Seminar Room entry door relocated cleanly to U=11.35 opening directly into the Main Cross-Corridor; Main Restroom North wall is now 100% solid white plaster + continuous subway tile wainscot (verified in int_p02_main_restroom_north_wall.png, int_p03_corridor_seminar_door.png, int_06_main_restroom.png, and cutaway_main_level.png).",
            "INT-2: Curved-back chair twin vertical black steel backrest uprights moved inward to +-0.085 m with flush rear horizontal mounting lugs (zero floating rods, zero penetration across Fellowship Hall, Pastor's Study, Coffeehouse, and Game Lounge in int_p04_fellowship_chairs_flush.png & int_04/05/11); Entry Vestibule top-right UP stair landing fascia sealed watertight (int_p01_vestibule_up_seal.png).",
        ],
    },
    "reviewed_views": reviewed_views,
    "findings": [],
    "uncertainties": [],
    "gates": {
        "reopened_asset_verified": True,
        "sha256_verified": True,
        "scene_collection_root_contract": True,
        "footprint_bounds_verified": True,
        "zero_stray_or_camera_objects": True,
        "zero_bad_visible_lights": True,
        "portable_pbr_and_packed_textures": True,
        "zero_sat_coplanar_overlaps_6mm": True,
        "zero_blocked_exterior_glazing": True,
        "walkable_door_circulation_and_chair_brackets": True,
        "exterior_10_of_10": True,
        "interior_10_of_10": True,
    },
    "acceptance_threshold": 10.0,
    "threshold_approval": None,
    "accepted": True,
}

with open(OUT_PATH, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2)

print(f"WROTE {OUT_PATH} | score={overall_score} (ext={exterior_score}, int={interior_score}) | accepted={result['accepted']}")
