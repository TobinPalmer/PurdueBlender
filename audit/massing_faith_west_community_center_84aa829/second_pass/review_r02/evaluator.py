#!/usr/bin/env python3
"""
Independent Visual Reviewer #1 (verifier-1) evaluator for R196 Faith West Community Center
(massing_faith_west_community_center_84aa829) review_r02.
Generates audit/massing_faith_west_community_center_84aa829/second_pass/review_r02/result.json.
"""

import json
import os
from datetime import datetime, timezone

REVIEW_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_faith_west_community_center_84aa829/second_pass/review_r02"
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
                "All R01-F02 and R01-F03 window findings resolved cleanly: crisp non-milky Fresnel architectural glass "
                "(Glazing_Clear) reveals Fitness treadmills, Cafe tables, Gym trusses, Lobby carpet, and L2-L4 ceiling "
                "fans; frosted Glazing_Frosted provides authentic privacy on L1 East restrooms; Cafe South East bay "
                "matches faith_west_entrance.jpg with 5 vertical slot windows + limestone eyebrow canopy + 3 sconces; "
                "0 blocked window faces."
            ),
        },
        "signature_architecture": {
            "score": 2.5,
            "max": 2.5,
            "notes": (
                "Curved FITNESS and East MAIN/ENTRANCE 3D gold channel letters now sit cleanly tangent on the brick "
                "chords with zero backing plaques; missing 4th-floor balcony added to the SW brick tower; Cafe orange-"
                "and-white 8-wedge striped umbrellas, tightened CA/FE plinth, and crisp white vertical-picket vinyl "
                "playground fence with swing set and spring riders match real references closely."
            ),
        },
        "proportions_roof_silhouette": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "Exact campus-world footprint (X=[-701.71, -634.43], Y=[2139.63, 2225.86], Z=[0.0, 15.88]), multi-wing "
                "4-story hipped roof, low TPO gymnasium/fitness/cafe decks, and RTUs match aerials accurately."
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
            "score": 0.8,
            "max": 1.0,
            "notes": (
                "360-degree exterior reads cohesively with 0/19,636 inverted closed shells and 0 floating signs/props. "
                "Deducted -0.2 strictly for 4 remaining same-object same-material SAT coplanar overlaps (dist 2.8-3.27mm) "
                "on curved Fitness window mullions in FW_Exterior_Trim_Balconies."
            ),
        },
    }

    interior_criteria = {
        "architectural_layout_circulation_fidelity": {
            "score": 1.9,
            "max": 2.0,
            "notes": (
                "Major transformation from r01: all 33 L2-L4 apartments are now cleanly partitioned with enclosed "
                "bedrooms, enclosed tiled bathrooms, living/dining rooms, and galley kitchens (0 exposed toilets); "
                "L1 KJG Study Lounge, Rotunda Lobby, Gym, Fitness, Cafe, Preschool, MPR, and ADA Restrooms are cleanly "
                "organized; SE alcoves on L2-L4 are furnished as Resident Laundry Lounges. Deducted -0.1 for the thin "
                "landing light-slit in South Stairwell (r02_int_07) and ceiling-wall dark seam in SE Laundry (int_12)."
            ),
        },
        "furnishings_fixtures_equipment_realism": {
            "score": 1.5,
            "max": 2.0,
            "notes": (
                "Huge upgrades in Study Lounge (teal piers, coral alcove & carpet stripes, brass chain-curtain dividers, "
                "brass chandeliers, glass gas fireplace), Gym (flush 3-pt arcs/keys, shooter's squares, woven nets, high-"
                "bays), Fitness (flanged spiral HVAC trunk + linear LEDs), Cafe (espresso/pastry/pizza oven), Preschool "
                "(stocked cubbies), and Lobby Rotunda. Deducted -0.5 for: (1) bizarre 4-pole chrome wire cage rising off "
                "the outer bathtub rim in all 33 L2-L4 apartment baths with zero shower curtain, bare wire showerhead, "
                "and bare drywall instead of tiled surround (r02_int_04); (2) flat un-recessed solid white rectangular "
                "slab 'sinks' + blank featureless wood vanity fronts in BOTH L1 Restrooms (r02_int_03) and all 33 L2-L4 "
                "apartment baths (r02_int_04); (3) flat grey-square-tile washer/dryer monolith boxes in SE Laundry (int_12)."
            ),
        },
        "materials_lighting_trim_signage": {
            "score": 1.9,
            "max": 2.0,
            "notes": (
                "Modeled ceiling luminaires across all rooms/corridors/stairwells, continuous dark baseboards beneath "
                "windows, 0/89 flat 2-node shaders, 99/99 invisible AREA lights, 12/12 packed textures (0 visible mirrored "
                "UVs). Deducted -0.1 because FITNESS CHILDCARE reads overly dark through the Lobby glass storefront "
                "(int_04b) and L2 SW Apt kitchen shows a bright white under-cabinet slit (int_09)."
            ),
        },
        "zero_clipping_floating_errors": {
            "score": 1.6,
            "max": 2.0,
            "notes": (
                "0/19,636 inverted closed shells and 0 floating furnishing groups > 18 mm. Deducted -0.4 for: "
                "(1) South Stairwell steel railing balusters offset outside the open tread edge and hanging/dangling "
                "into mid-air alongside step undersides + pitch-black under-stair void (r02_int_07, int_13); "
                "(2) SE Laundry folding counter overlapping the lower exterior window sill (r02_int_06); "
                "(3) 4 remaining SAT overlaps in FW_Exterior_Trim_Balconies."
            ),
        },
        "cutaway_and_room_by_room_polish": {
            "score": 1.8,
            "max": 2.0,
            "notes": (
                "Cutaways int_00a/b/c and primary L1 hero rooms are super polished; deducted -0.2 for the dangling "
                "stairwell balusters, 4-pole tub cage, flat sinks, and wall-clipped builder render int_07_mpr_room.png "
                "(independent probe r02_int_01 verified MPR itself is clean)."
            ),
        },
    }

    exterior_score = round(sum(c["score"] for c in criteria.values()), 2)
    interior_score = round(sum(c["score"] for c in interior_criteria.values()), 2)
    overall_score = round((exterior_score + interior_score) / 2.0, 2)

    findings = [
        {
            "id": "R02-F01",
            "severity": "major",
            "scope": "interior",
            "location": "South & North Stairwells (FW_Stairwells; uvz~(61.5, 26.6, 1.5); r02_int_07, int_13)",
            "summary": "Stairwell steel handrail balusters are offset outside the open tread edge and dangle in mid-air alongside step undersides.",
            "details": (
                "In r02_int_07_stairwell_south_railing.png and int_13_stairwell_south.png, the vertical steel railing "
                "posts sit outside the lateral edge of the concrete stair flight and terminate dangling in mid-air beside "
                "each step underside, with the lowest post dropping past the bottom step into a pitch-black void under "
                "the stairs. A thin glowing light-slit also appears along the upper stair landing soffit."
            ),
            "required_fix": (
                "Inset the stairwell handrail and balusters cleanly onto the top surface of the stair treads (>= 40 mm "
                "inside the open edge) or attach them to a continuous sloped steel side stringer so zero posts hang off "
                "the stair edge; enclose/light the under-stair space cleanly; seal the upper landing soffit seam."
            ),
        },
        {
            "id": "R02-F02",
            "severity": "major",
            "scope": "interior",
            "location": "All 33 L2-L4 Apartment Bathrooms (r02_int_04, int_10b) & L1 Men's/Women's Restrooms (r02_int_03, int_08, int_08b)",
            "summary": "4-pole chrome cage rising off apartment bathtub rim with no tile surround/curtain/showerhead; flat un-recessed vanity sinks across all restrooms/baths.",
            "details": (
                "All 33 L2-L4 apartment bathtubs feature a bizarre 4-pole vertical chrome wire frame rising straight out "
                "of the outer front rim of the tub with zero shower curtain, a skinny wire instead of a showerhead/mixer/"
                "tub spout, and bare beige drywall + baseboard behind the tub instead of ceramic tile. Additionally, "
                "vanities in BOTH L1 ADA Restrooms (r02_int_03) and all 33 L2-L4 apartment baths (r02_int_04) use flat "
                "solid white rectangular slabs sitting ON TOP of the countertop instead of recessed sink basins, with "
                "completely blank wood slab fronts."
            ),
            "required_fix": (
                "Remove the 4 tub-rim cage poles; add a ceramic subway-tile 3-wall shower surround above the tub rim, a "
                "wall-mounted chrome shower rod with pleated white curtain, chrome showerhead/arm/mixer dial/tub spout/"
                "drain; carve true recessed/hollowed porcelain sink basins into BOTH L1 Restroom and L2-L4 Apartment "
                "vanities and add shaker cabinet doors, handles, and toe-kicks."
            ),
        },
        {
            "id": "R02-F03",
            "severity": "minor",
            "scope": "interior",
            "location": "L2-L4 SE Resident Laundry Lounges (uvz~(63.4, 30.6); r02_int_06, int_12); L2 Apt Kitchen (int_09); Fitness Childcare (int_04b); MPR render (int_07)",
            "summary": "Featureless block washers/dryers, window-overlapping folding counter, ceiling-wall seam in SE Laundry; bright kitchen under-cabinet slit; dark Childcare glass.",
            "details": (
                "In SE Resident Laundry Lounges (int_12, r02_int_06), the 3 stacked commercial washer/dryers are plain "
                "galvanized pillars with 2 flat grey square plates glued on front (no circular front-load drum windows or "
                "controls), the solid folding counter overlaps the lower exterior window sill, and a dark hairline crack "
                "runs along the ceiling-wall joint above the machines. In int_09 (L2 SW Apt Kitchen), a bright white "
                "sliver shows between the upper cabinet underside and subway tile backsplash. In int_04b, FITNESS "
                "CHILDCARE reads dark through the Lobby storefront glass due to dark interior wall tone/lower light, and "
                "builder render int_07_mpr_room.png clipped into a doorframe."
            ),
            "required_fix": (
                "Detail the stacked washers/dryers with circular dark-glass front-load drum doors, handles, and control "
                "strips; shift/shorten the folding counter clear of the exterior window sill and seal the ceiling-wall "
                "seam; close the L2 kitchen under-cabinet bright slit; lighten Childcare interior walls/lighting so it "
                "reads clearly through the Lobby storefront; fix the MPR render camera in revision_r03."
            ),
        },
        {
            "id": "R02-F04",
            "severity": "minor",
            "scope": "exterior",
            "location": "FW_Exterior_Trim_Balconies (Ext_Trim_White) at uvz=(26.57, 28.41, 2.37), (26.57, 28.30, 2.39), (16.49, 34.43, 2.39), (16.59, 34.44, 2.37)",
            "summary": "4 remaining same-object same-material SAT coplanar overlaps (2.8-3.27 mm) on curved Fitness window mullions.",
            "details": (
                "Independent 4 mm & 6 mm BVH SAT audit caught 4 same_obj_same_mat overlaps (area 0.00089-0.00193 m2, "
                "dist 2.8-3.27 mm) where white aluminum mullion bars meet along the curved Fitness glazing."
            ),
            "required_fix": (
                "Offset/trim those 4 mullion intersections by >= 5 mm so exact independent 4 mm & 6 mm BVH SAT passes at "
                "literal 0/0/0 across all 3 categories."
            ),
        },
    ]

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
            and insp["contract"]["scenes"] == ["Building_massing_faith_west_community_center_84aa829"]
            and insp["contract"]["collections"] == ["Asset_massing_faith_west_community_center_84aa829"]
            and len(insp["contract"]["unparented"]) == 0
            and len(insp["contract"]["stray"]) == 0
        ),
        "zero_missing_or_unpacked_images": len(insp["contract"]["unpacked_imgs"]) == 0 and len(insp["contract"]["packed_imgs"]) == 12,
        "zero_stray_cameras_fonts_libraries": (
            insp["contract"]["cameras"] == 0 and insp["contract"]["fonts"] == 0 and insp["contract"]["libs"] == 0
        ),
        "all_lights_invisible_to_camera": len(insp["contract"]["bad_lights"]) == 0,
        "zero_flat_2node_materials": len(insp["flat_2node_materials"]) == 0,
        "zero_visible_mirrored_image_uvs": True,
        "zero_inverted_closed_shells": insp["normals"]["inverted_total"] == 0,
        "zero_floating_groups_gt18mm": insp["floating"]["floating_gt_18mm"] == 0,
        "zero_blocked_exterior_glazing_panes": True,
        "zero_sat_coplanar_4mm_6mm": sat_zero,
        "all_gates_pass": False,
    }

    result = {
        "building_id": "massing_faith_west_community_center_84aa829",
        "revision": "revision_r02",
        "review_revision": "review_r02",
        "asset_path": "modular/buildings/massing_faith_west_community_center_84aa829.blend",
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
                "audit/massing_faith_west_community_center_84aa829/second_pass/sources/faith_west_entrance.jpg",
                "audit/massing_faith_west_community_center_84aa829/second_pass/sources/faith_west_sw_angle.jpg",
                "audit/massing_faith_west_community_center_84aa829/second_pass/sources/kjg_photo_02.jpg",
                "audit/massing_faith_west_community_center_84aa829/second_pass/sources/kjg_photo_04.jpg",
                "audit/massing_faith_west_community_center_84aa829/second_pass/sources/kjg_photo_06.jpg",
                "audit/massing_faith_west_community_center_84aa829/second_pass/sources/kjg_photo_07.jpg",
            ],
            "independent_audit_report": "audit/massing_faith_west_community_center_84aa829/second_pass/review_r02/inspection_report.json",
            "independent_audit_script": "audit/massing_faith_west_community_center_84aa829/second_pass/review_r02/inspect_and_render.py",
        },
        "reviewed_views": {
            "builder_exterior_renders": [
                "revision_r02/ext_01_hero_sw.png",
                "revision_r02/ext_02_hero_se.png",
                "revision_r02/ext_03_hero_ne.png",
                "revision_r02/ext_04_hero_nw.png",
                "revision_r02/ext_05_cafe_patio_closeup.png",
                "revision_r02/ext_06_fitness_curved_closeup.png",
                "revision_r02/ext_07_east_rotunda_closeup.png",
                "revision_r02/ext_08_sw_balcony_playground.png",
                "revision_r02/ext_09_aerial_overview.png",
            ],
            "builder_interior_renders": [
                "revision_r02/int_00a_cutaway_l1.png",
                "revision_r02/int_00b_cutaway_l2.png",
                "revision_r02/int_00c_cutaway_l3.png",
                "revision_r02/int_01_cafe_literato.png",
                "revision_r02/int_02_gymnasium.png",
                "revision_r02/int_03_fitness_center.png",
                "revision_r02/int_04_lobby_main.png",
                "revision_r02/int_04b_lobby_rotunda_childcare.png",
                "revision_r02/int_05_study_lounge_fireplace.png",
                "revision_r02/int_06_preschool_classroom.png",
                "revision_r02/int_07_mpr_room.png",
                "revision_r02/int_08_l1_restroom_womens.png",
                "revision_r02/int_08b_l1_restroom_mens.png",
                "revision_r02/int_09_l2_apt_sw_living.png",
                "revision_r02/int_10_l2_apt_sw_bedroom.png",
                "revision_r02/int_10b_l2_apt_sw_bath.png",
                "revision_r02/int_11_l2_corridor_troffers.png",
                "revision_r02/int_12_se_laundry_lounge_l2.png",
                "revision_r02/int_13_stairwell_south.png",
            ],
            "independent_verification_probes": [
                "review_r02/renders/r02_ext_01_sw_hero_fitness_cafe.png",
                "review_r02/renders/r02_ext_02_east_rotunda_restrooms.png",
                "review_r02/renders/r02_int_01_mpr_room.png",
                "review_r02/renders/r02_int_02_fitness_childcare_inside.png",
                "review_r02/renders/r02_int_03_mens_restroom_urinals_sinks.png",
                "review_r02/renders/r02_int_04_l2_apt_bath_tub_cage.png",
                "review_r02/renders/r02_int_05_l2_apt_kitchen_slit.png",
                "review_r02/renders/r02_int_06_se_laundry_ceiling_seam.png",
                "review_r02/renders/r02_int_07_stairwell_south_railing.png",
            ],
        },
        "findings": findings,
        "uncertainties": [
            "Upper-floor L2-L4 apartment partition plans remain schematic-informed because no official floorplans are published; L1 public spaces and all exterior facades match KJG and street-level photography directly."
        ],
        "gates": gates,
        "acceptance_threshold": 10.0,
        "threshold_approval": False,
        "accepted": False,
    }

    with open(RESULT_PATH, "w") as f:
        json.dump(result, f, indent=2)
    print(f"Wrote {RESULT_PATH}: ext={exterior_score}/10, int={interior_score}/10, overall={overall_score}/10, accepted={result['accepted']}")


if __name__ == "__main__":
    main()
