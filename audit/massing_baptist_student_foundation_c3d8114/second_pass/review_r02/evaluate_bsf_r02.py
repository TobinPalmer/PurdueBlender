import json
import os
from datetime import datetime, timezone

ROOT = os.path.abspath(".")
REV_DIR = "audit/massing_baptist_student_foundation_c3d8114/second_pass/review_r02"
GEOM_PATH = os.path.join(REV_DIR, "inspection_report.json")
OUT_PATH = os.path.join(REV_DIR, "result.json")

with open(GEOM_PATH, "r", encoding="utf-8") as f:
    geom = json.load(f)

assert geom["asset_sha256"] == "93667852398a188444d9dc511d7cb8be9ce1b46e2119fe1a05bdf00832179456"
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
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/review_r02/renders/ext_p01_sw_entry_sign_close.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/review_r02/renders/ext_p03_se_courtyard_close.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/review_r02/renders/ext_p04_ne_north_well_close.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/review_r02/renders/int_p02_vestibule_up_gap.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/review_r02/renders/int_p03_sanctuary_north_back.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/review_r02/renders/int_p05_fellowship_east_wall.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/review_r02/renders/int_p06_coffeehouse_bar.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/review_r02/renders/int_p07_ace_pantry_sw_corner.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/review_r02/renders/int_p08_lower_restroom.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r02/renders/ext_02_sw_corner_entry.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r02/renders/ext_04_south_2nd_east.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r02/renders/ext_06_ne_rear.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r02/renders/ext_11_sw_entry_close.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r02/renders/ext_12_se_courtyard_cl.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r02/renders_interior/int_01_entry_vestibule.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r02/renders_interior/int_02_main_sanctuary.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r02/renders_interior/int_03_main_west_lounge.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r02/renders_interior/int_04_main_fellowship.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r02/renders_interior/int_05_main_pastor_study.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r02/renders_interior/int_06_main_restroom.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r02/renders_interior/int_07_bsm_coffeehouse.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r02/renders_interior/int_08_bsm_ace_pantry.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r02/renders_interior/int_09_bsm_game_lounge.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r02/renders_interior/int_10_sanctuary_north.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r02/renders_interior/int_11_coffeehouse_bar.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r02/renders_interior/int_12_lower_restroom.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r02/renders_interior/cutaway_main_level.png",
    "audit/massing_baptist_student_foundation_c3d8114/second_pass/revision_r02/renders_interior/cutaway_lower_level.png",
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
    "spatial_layout_and_door_circulation": 8.25,
    "architectural_envelope_and_trim": 9.5,
    "furnishings_millwork_and_chairs": 9.0,
    "sanctuary_coffeehouse_and_pantry": 10.0,
    "native_lighting_and_visual_clarity": 10.0,
}

exterior_score = round(sum(exterior_criteria.values()) / len(exterior_criteria), 2)
interior_score = round(sum(interior_criteria.values()) / len(interior_criteria), 2)
overall_score = round(0.5 * exterior_score + 0.5 * interior_score, 2)

findings = [
    {
        "id": "INT-1",
        "severity": "blocker",
        "scope": "interior",
        "location": "Main Level — Leadership Seminar Room Door (U=13.40, V=16.30..16.44) vs Main-Level ADA Restroom North Wall (U=11.82..16.58, V=13.84..16.28)",
        "issue": "Relocating the Main-Level ADA Restroom to U=11.82..16.58, V=13.84..16.28 placed it directly in front of the Leadership Seminar Room's only door at U=13.40, V=16.30..16.44. As visibly confirmed in revision_r02/renders_interior/int_06_main_restroom.png (far-right wall above the subway tile) and cutaway_main_level.png, the Seminar Room has zero access from the Main Cross-Corridor and its closed oak door & frame are buried directly behind the Main Restroom's 1.25 m subway-tile wainscot.",
        "fix": "Shift the Main Restroom West partition slightly East (e.g. U=12.10..12.24, keeping the restroom U=12.24..16.58) and move the Seminar Room entry door on the V=16.30..16.44 corridor wall from U=13.40 to U=11.35 (width 0.96 m -> 10.87..11.83), opening cleanly from the Main Cross-Corridor strictly between the Pastor's Study wall (10.67) and Restroom West wall (12.10), leaving the Main Restroom North wall solid white plaster + subway tile.",
    },
    {
        "id": "INT-2",
        "severity": "moderate",
        "scope": "interior",
        "location": "Curved-Back Dining/Study/Coffeehouse Chairs (int_p05_fellowship_east_wall.png, int_p06_coffeehouse_bar.png, int_05_main_pastor_study.png) & Entry Vestibule Top-Right Landing Notch (int_p02_vestibule_up_gap.png)",
        "issue": "(a) Moving the twin vertical black steel chair-backrest rods behind the backrest shell eliminated clipping, but because the outer curved backrest wings bend forward toward the sitter, the two outer vertical rods now stand 2-3 cm behind the backrest wings in empty air (clearly visible on the blue Fellowship chairs in int_p05_fellowship_east_wall.png and red Coffeehouse chairs in int_p06_coffeehouse_bar.png). (b) In int_p02_vestibule_up_gap.png, a tiny ~2 cm dark notch remains right under the rightmost edge of the top UP stair landing slab beneath the Sanctuary doorway threshold.",
        "fix": "(a) Either move the two vertical backrest support rods inward (e.g. +-0.10..0.11 m instead of +-0.17 m) so they seat flush against the rear curve of the backrest shell with zero air gap, OR add short horizontal steel mounting lugs attaching the vertical rods cleanly into the backrest shell. (b) Close the tiny 2 cm underside return gap at the top-right edge of the Entry Vestibule UP stair landing.",
    },
]

result = {
    "building_id": "massing_baptist_student_foundation_c3d8114",
    "revision": "revision_r02",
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
        "verification_script": os.path.join(REV_DIR, "verify_bsf_r02.py"),
        "evaluator_script": os.path.join(REV_DIR, "evaluate_bsf_r02.py"),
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
        "r01_findings_verified_resolved": [
            "TECH-1: 0/42 blocked exterior glazing at 0.45 m; ACE Campus Food Pantry banner moved cleanly to solid SE wall bay clear of both South basement windows.",
            "EXT-1: Warm medium golden-tan honey brick and rich oxblood-maroon doors look 10.0/10.0 under neutral physical daylight.",
            "EXT-2: SE mini-splits shifted >1 m clear of red door w/ fan grilles, plump rounded arborvitae bushes, crisp 3-line dark bronze BAPTIST/STUDENT/FOUNDATION lettering, and concrete window-well curb + recessed pit + iron grate beneath NE guardrail.",
            "INT-1: Upper-West Sanctuary plaster extended cleanly to cedar ceiling (zero black slit, zero raw brick), SE chimney cleanly cased in plaster (Sanctuary) and slate-blue CMU (Coffeehouse), and Entry Vestibule right baseboard trimmed cleanly.",
            "INT-2 (partial): Main ADA Restroom isolated from Fellowship Hall behind solid wall + corridor door, and Lower Restroom oak vanity end panels fully enclosed.",
            "INT-3: Sanctuary baseboards added, 9 individual framed B&W photos directly on continuous slate-blue CMU Coffeehouse walls, detailed dual-group chrome espresso machine + clear glass pastry case, flush 0 mm ping-pong lines + dark mesh net, glossy TV glass, softened armchair & muted book spines.",
        ],
    },
    "reviewed_views": reviewed_views,
    "findings": findings,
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
        "walkable_door_circulation_and_chair_brackets": False,
        "exterior_10_of_10": True,
        "interior_10_of_10": False,
    },
    "acceptance_threshold": 10.0,
    "threshold_approval": None,
    "accepted": False,
}

with open(OUT_PATH, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2)

print(f"WROTE {OUT_PATH} | score={overall_score} (ext={exterior_score}, int={interior_score}) | accepted={result['accepted']}")
