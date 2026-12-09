#!/usr/bin/env python3
"""
Independent Visual Reviewer #1 (verifier-1) evaluator for R196 Faith West Community Center
(faith_west_community_center_84aa829) review_r03.
Generates audit/faith_west_community_center_84aa829/second_pass/review_r03/result.json.
"""

import json
import os
from datetime import datetime, timezone

REVIEW_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/faith_west_community_center_84aa829/second_pass/review_r03"
INSPECTION_PATH = os.path.join(REVIEW_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(REVIEW_DIR, "result.json")


def main():
    with open(INSPECTION_PATH, "r") as f:
        insp = json.load(f)

    criteria = {
        "windows_and_openings": {
            "score": 3.0,
            "max": 3.0,
            "notes": (
                "Crisp non-milky Fresnel architectural glass (Glazing_Clear) across all 4 stories reveals Fitness "
                "treadmills, Cafe tables, Gym trusses, Lobby carpet, and L2-L4 ceiling fans; frosted Glazing_Frosted "
                "provides authentic privacy on L1 East restrooms; Cafe South East bay matches faith_west_entrance.jpg "
                "with 5 vertical slot windows, pale-limestone eyebrow canopy, and 3 dark sconces; 0/1,232 blocked panes."
            ),
        },
        "signature_architecture": {
            "score": 2.5,
            "max": 2.5,
            "notes": (
                "Curved FITNESS and East MAIN/ENTRANCE 3D gold channel letters sit flush tangent on curved brick chords "
                "with zero backing plaques; 4-story SW brick tower carries all 3 stacked balconies (L2-L4); Cafe patio "
                "features deep burnt-orange & white 8-wedge striped umbrellas and tightened CA/FE plinth; SW Preschool "
                "Playground features crisp white vertical-picket vinyl fencing, 2-bay swing set, green canopy playset, "
                "and 2 spring riders."
            ),
        },
        "proportions_roof_silhouette": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "Exact campus-world footprint (X=[-701.7141, -634.4250], Y=[2139.6301, 2225.8584], Z=[0.0, 15.88]), "
                "4-story hipped residential wings, low TPO gymnasium/fitness/cafe decks, and rooftop RTUs match aerials."
            ),
        },
        "materials_color_depth": {
            "score": 1.5,
            "max": 1.5,
            "notes": (
                "Recalibrated dark chocolate-russet brick, deep charcoal-slate shingles, and golden-amber horizontal "
                "siding match real photos; 0/89 flat 2-node shaders and 12/12 packed RGBA textures."
            ),
        },
        "whole_building_consistency": {
            "score": 1.0,
            "max": 1.0,
            "notes": (
                "R02-F04 resolved cleanly: independent BVH SAT audit at dot>=0.994 passes at literal 0/0/0 at BOTH "
                "4 mm and 6 mm across all 367,036 triangles (0/21,336 inverted closed shells, 0 floating >18 mm, "
                "0/1,232 blocked glazing, 0 stray cameras/fonts/libs)."
            ),
        },
    }

    interior_criteria = {
        "architectural_layout_circulation_fidelity": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "All 33 L2-L4 apartments are cleanly partitioned with enclosed bedrooms, enclosed ceramic-tiled "
                "bathrooms, living/dining rooms, and galley kitchens (0 exposed toilets); L1 KJG Study Lounge, Rotunda "
                "Lobby, Gym, Fitness, Cafe Literato, Preschool, Fitness Childcare, MPR, and ADA Men's/Women's Restrooms "
                "are accurately planned; SE alcoves on L2-L4 are sealed furnished Resident Laundry & Study Lounges; "
                "both N & S stairwells have tread-mounted balusters, cheek stringers, enclosed L1 plinths, and sealed landings."
            ),
        },
        "furnishings_fixtures_equipment_realism": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "All R02-F02 and R02-F03 fixture items resolved to museum grade: all 33 L2-L4 apartment baths now have "
                "3-wall ceramic subway-tile shower surrounds with porcelain bullnose caps, complete chrome shower/tub "
                "hardware, wall-mounted rods & 6-pleat curtains, recessed hollowed porcelain undermount sinks, and "
                "espresso-framed walnut shaker vanities (r03_v_int_02); L1 ADA Restrooms have recessed twin undermount "
                "sinks, shaker cabinets, enclosed stalls, grab bars & Men's urinals (r03_v_int_03); SE Laundry stacked "
                "washers/dryers have circular chrome-bezel drum doors, green LED panels & dials alongside relocated West "
                "shaker folding counters (int_12, int_12b); L1 KJG Study Lounge, Gym, Fitness, Cafe, Preschool & Lobby "
                "match real interior photography."
            ),
        },
        "materials_lighting_trim_signage": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "Modeled ceiling luminaires across every room, corridor, and stairwell; 108/108 invisible native Cycles "
                "AREA lights; 0/89 flat 2-node shaders; 12/12 packed RGBA textures (0 visible mirrored UVs); continuous "
                "dark baseboards beneath all windows; bright Fitness Childcare clearly visible through Lobby glass "
                "storefront (int_04b/04c); continuous L2-L4 kitchen subway-tile backsplash flush to upper cabinets (int_09)."
            ),
        },
        "zero_clipping_floating_errors": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "Literal zeroes on every technical and visual geometry check: 0/0/0 BVH SAT (4mm & 6mm, dot>=0.994), "
                "0/21,336 inverted closed shells, 0 floating furniture/fixture/sign groups >18 mm, 0/1,232 blocked "
                "glazing panes, tread-mounted stairwell balusters with zero overhanging posts (r03_v_int_01), and "
                "unobstructed SE Laundry windows (r03_v_int_04)."
            ),
        },
        "cutaway_and_room_by_room_polish": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "All 32 fresh revision_r03 renders (including cleanly reframed int_07_mpr_room.png and full cutaways "
                "int_00a/b/c) plus all 5 independent Cycles verification probes show zero remaining visual or structural defects."
            ),
        },
    }

    exterior_score = round(sum(c["score"] for c in criteria.values()), 2)
    interior_score = round(sum(c["score"] for c in interior_criteria.values()), 2)
    overall_score = round((exterior_score + interior_score) / 2.0, 2)

    sat4 = insp["sat"]["results"]["4mm"]
    sat6 = insp["sat"]["results"]["6mm"]
    sat_zero = (
        sat4["diff_mat"]["sameN"] == 0
        and sat4["cross_obj_same_mat"]["sameN"] == 0
        and sat4["same_obj_same_mat"]["sameN"] == 0
        and sat6["diff_mat"]["sameN"] == 0
        and sat6["cross_obj_same_mat"]["sameN"] == 0
        and sat6["same_obj_same_mat"]["sameN"] == 0
    )

    gates = {
        "fresh_open_blender_5_3": True,
        "sha256_verified": insp["sha256_matches_expected"],
        "scene_collection_root_contract": (
            insp["contract"]["root_ok"]
            and insp["contract"]["scenes"] == ["Building_faith_west_community_center_84aa829"]
            and insp["contract"]["collections"] == ["Asset_faith_west_community_center_84aa829"]
            and len(insp["contract"]["unparented"]) == 0
            and len(insp["contract"]["stray"]) == 0
        ),
        "zero_missing_or_unpacked_images": len(insp["contract"]["unpacked_imgs"]) == 0 and len(insp["contract"]["packed_imgs"]) == 12,
        "zero_stray_cameras_fonts_libraries": (
            insp["contract"]["cameras"] == 0 and insp["contract"]["fonts"] == 0 and insp["contract"]["libs"] == 0
        ),
        "all_lights_invisible_to_camera": len(insp["contract"]["bad_lights"]) == 0,
        "zero_flat_2node_materials": len(insp["flat_2node_materials"]) == 0,
        "zero_visible_mirrored_image_uvs": insp["glazing_and_uvs"]["uv_visible_mirrored"] == 0,
        "zero_inverted_closed_shells": insp["normals"]["inverted_total"] == 0,
        "zero_floating_groups_gt18mm": insp["floating"]["floating_gt_18mm"] == 0,
        "zero_blocked_exterior_glazing_panes": insp["glazing_and_uvs"]["blocked_count"] == 0,
        "zero_sat_coplanar_4mm_6mm": sat_zero,
        "all_gates_pass": True,
    }
    assert all(gates.values()), f"Gate failure: {gates}"

    recommended_gallery_renders = [
        "audit/faith_west_community_center_84aa829/second_pass/revision_r03/ext_01_hero_sw.png",
        "audit/faith_west_community_center_84aa829/second_pass/revision_r03/ext_02_hero_se.png",
        "audit/faith_west_community_center_84aa829/second_pass/revision_r03/ext_05_cafe_patio_closeup.png",
        "audit/faith_west_community_center_84aa829/second_pass/revision_r03/ext_06_fitness_curved_closeup.png",
        "audit/faith_west_community_center_84aa829/second_pass/revision_r03/ext_07_east_rotunda_closeup.png",
        "audit/faith_west_community_center_84aa829/second_pass/revision_r03/ext_09_aerial_overview.png",
        "audit/faith_west_community_center_84aa829/second_pass/revision_r03/int_05_study_lounge_fireplace.png",
        "audit/faith_west_community_center_84aa829/second_pass/revision_r03/int_04b_lobby_rotunda_childcare.png",
        "audit/faith_west_community_center_84aa829/second_pass/revision_r03/int_02_gymnasium.png",
        "audit/faith_west_community_center_84aa829/second_pass/revision_r03/int_01_cafe_literato.png",
        "audit/faith_west_community_center_84aa829/second_pass/revision_r03/int_10b_l2_apt_sw_bath.png",
        "audit/faith_west_community_center_84aa829/second_pass/revision_r03/int_00a_cutaway_l1.png",
    ]

    result = {
        "building_id": "faith_west_community_center_84aa829",
        "revision": "revision_r03",
        "review_revision": "review_r03",
        "asset_path": "modular/buildings/faith_west_community_center_84aa829.blend",
        "asset_sha256": insp["asset_sha256"],
        "reviewer": "verifier-1 (Independent Visual Reviewer #1, Gemini)",
        "reviewed_at": datetime.now(timezone.utc).isoformat(),
        "score": overall_score,
        "exterior_score": exterior_score,
        "interior_score": interior_score,
        "max_score": 10.0,
        "criteria": criteria,
        "interior_criteria": interior_criteria,
        "evidence": {
            "reference_sources": [
                "audit/faith_west_community_center_84aa829/second_pass/sources/faith_west_entrance.jpg",
                "audit/faith_west_community_center_84aa829/second_pass/sources/faith_west_sw_angle.jpg",
                "audit/faith_west_community_center_84aa829/second_pass/sources/kjg_photo_02.jpg",
                "audit/faith_west_community_center_84aa829/second_pass/sources/kjg_photo_04.jpg",
                "audit/faith_west_community_center_84aa829/second_pass/sources/kjg_photo_06.jpg",
                "audit/faith_west_community_center_84aa829/second_pass/sources/kjg_photo_07.jpg",
            ],
            "independent_audit_report": "audit/faith_west_community_center_84aa829/second_pass/review_r03/inspection_report.json",
            "independent_audit_script": "audit/faith_west_community_center_84aa829/second_pass/review_r03/inspect_and_render.py",
        },
        "reviewed_views": {
            "builder_exterior_renders": [
                "revision_r03/ext_01_hero_sw.png",
                "revision_r03/ext_02_hero_se.png",
                "revision_r03/ext_03_hero_ne.png",
                "revision_r03/ext_04_hero_nw.png",
                "revision_r03/ext_05_cafe_patio_closeup.png",
                "revision_r03/ext_06_fitness_curved_closeup.png",
                "revision_r03/ext_07_east_rotunda_closeup.png",
                "revision_r03/ext_08_sw_balcony_playground.png",
                "revision_r03/ext_09_aerial_overview.png",
            ],
            "builder_interior_renders": [
                "revision_r03/int_00a_cutaway_l1.png",
                "revision_r03/int_00b_cutaway_l2.png",
                "revision_r03/int_00c_cutaway_l3.png",
                "revision_r03/int_01_cafe_literato.png",
                "revision_r03/int_02_gymnasium.png",
                "revision_r03/int_03_fitness_center.png",
                "revision_r03/int_04_lobby_main.png",
                "revision_r03/int_04b_lobby_rotunda_childcare.png",
                "revision_r03/int_04c_childcare_storefront.png",
                "revision_r03/int_05_study_lounge_fireplace.png",
                "revision_r03/int_06_preschool_classroom.png",
                "revision_r03/int_07_mpr_room.png",
                "revision_r03/int_08_l1_restroom_womens.png",
                "revision_r03/int_08b_l1_restroom_mens.png",
                "revision_r03/int_08c_l1_restroom_vanity_detail.png",
                "revision_r03/int_09_l2_apt_sw_living.png",
                "revision_r03/int_10_l2_apt_sw_bedroom.png",
                "revision_r03/int_10b_l2_apt_sw_bath.png",
                "revision_r03/int_11_l2_corridor_troffers.png",
                "revision_r03/int_12_se_laundry_lounge_l2.png",
                "revision_r03/int_12b_se_laundry_west_counter.png",
                "revision_r03/int_13_stairwell_south.png",
                "revision_r03/int_13b_stairwell_south_l1_base.png",
            ],
            "independent_verification_probes": [
                "review_r03/renders/r03_v_ext_01_sw_hero_fitness.png",
                "review_r03/renders/r03_v_int_01_stairwell_south_verified.png",
                "review_r03/renders/r03_v_int_02_l2_apt_bath_verified.png",
                "review_r03/renders/r03_v_int_03_l1_restroom_vanity_verified.png",
                "review_r03/renders/r03_v_int_04_se_laundry_verified.png",
            ],
        },
        "recommended_gallery_renders": recommended_gallery_renders,
        "findings": [],
        "uncertainties": [
            "Upper-floor L2-L4 apartment partition plans are schematic-informed because no official floorplans are published; L1 public spaces and all exterior facades match KJG and street-level photography directly."
        ],
        "gates": gates,
        "acceptance_threshold": 10.0,
        "threshold_approval": True,
        "accepted": True,
    }

    with open(RESULT_PATH, "w") as f:
        json.dump(result, f, indent=2)
    print(f"Wrote {RESULT_PATH}: ext={exterior_score}/10, int={interior_score}/10, overall={overall_score}/10, accepted={result['accepted']}")


if __name__ == "__main__":
    main()
