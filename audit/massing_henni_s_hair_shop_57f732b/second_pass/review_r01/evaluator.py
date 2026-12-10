#!/usr/bin/env python3
"""Independent visual review evaluator for R136 Henni's Hair Shop (massing_henni_s_hair_shop_57f732b) review_r01."""

import json
import os
from datetime import datetime, timezone

REVIEW_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_henni_s_hair_shop_57f732b/second_pass/review_r01"
REPORT_PATH = os.path.join(REVIEW_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(REVIEW_DIR, "result.json")


def main():
    with open(REPORT_PATH, "r", encoding="utf-8") as f:
        rep = json.load(f)

    assert rep["sha256_matches_expected"] is True, "Asset SHA-256 mismatch!"

    criteria = {
        "windows_openings": {
            "score": 2.5,
            "max": 3.0,
            "notes": (
                "Excellent flush coplanar black-bronze East storefront, clear glazing revealing salon depth, "
                "North 2.35 m alley return window, 3F attic window, West rear openings with frosted 2F bath glass, "
                "and cut-through skylights; deducted -0.5 (F02) because both East 2F segmental-arched windows "
                "(Win E2_S, Win E2_N) have only a horizontal meeting rail and are missing the real prominent white "
                "vertical center mullion shown in S05-B and discrepancy_checklist #6."
            ),
        },
        "signature_architecture": {
            "score": 2.5,
            "max": 2.5,
            "notes": (
                "Outstanding streetfront fidelity to 121 Northwestern Ave (S04/S05): open-truss sloped black fabric "
                "awning exposing 7 cream steel triangular trusses and 6 drum soffit lights with complete right-reading "
                "valance text, double-sided backlit 'henni's / hairshop' blade sign with crimson bar/brackets/J-conduit "
                "at exact center-south position, red & amber Paul Mitchell 'the color' banners, glowing neon OPEN oval, "
                "right-reading alpha-vinyl door text & lower black service bands, protruding louvered AC unit on brackets, "
                "and classical boxed gable eave returns."
            ),
        },
        "proportions_roof_silhouette": {
            "score": 1.8,
            "max": 2.0,
            "notes": (
                "Exact OSM way/116427257 world placement and 2018 3DEP LiDAR gable pitch/ridge (+9.22 m) with "
                "accurate 2 skylights, 3 ridge vent pipes, and 6 static box vents; deducted -0.2 (F01/F02) for "
                "1 coplanar roof vent flashing SAT overlap (0.0 mm) and roof panel UV seams/shingle jumps at skylight cutouts."
            ),
        },
        "materials_color_depth": {
            "score": 1.2,
            "max": 1.5,
            "notes": (
                "Strong warm cream/buff running-bond front masonry, beveled 5-in cream lap siding, dark charcoal "
                "rowlock sills, 61/61 non-flat PBR shaders, 0 Object-coord TexBrick, and 23/23 packed RGBA textures; "
                "deducted -0.3 (F02) for visible vertical UV seam lines and misaligned shingle courses around the "
                "North/South skylights on both roof slopes."
            ),
        },
        "whole_building_consistency": {
            "score": 0.9,
            "max": 1.0,
            "notes": (
                "Correctly fixes mirrored baseline N/S side facades (blank South party wall, 2.35 m North brick/awning "
                "return + single 2F window), 0 inverted shells, 0 non-manifold edges, 0 floating >18 mm; deducted -0.1 "
                "(F01) for 1 diff_mat 0.0 mm coplanar SAT overlap on NW static roof vent flashing."
            ),
        },
    }

    interior_criteria = {
        "layout_circulation_floorplan": {
            "score": 1.2,
            "max": 2.0,
            "notes": (
                "Faithful 1F Henni's Hairshop salon program matching S06-A/B/C (NE waiting lounge, SE reception/retail, "
                "6 styling stations, central Paul Mitchell kiosk, backwash/dryer/color zone, SW ADA restroom) and "
                "thoughtful vaulted skylit 2F loft; deducted -0.8 (F03 & F04) because the West-most shampoo chair "
                "severely obstructs the SW ADA restroom doorway (~0.40 m clearance) and the 2F SW private bedroom "
                "doorway has no door leaf."
            ),
        },
        "furnishings_fixtures_equipment": {
            "score": 1.8,
            "max": 2.5,
            "notes": (
                "Rich 1F salon equipment (smooth hydraulic chairs, backlit mirrors, stocked retail wall, hollow black "
                "shampoo bowls, hooded dryers, hollow stainless/porcelain sinks) and 2F kitchen/bedroom; deducted -0.7 "
                "(F05) because F1 ADA grab bars are flat rectangular wall-glued bars visually resting atop the toilet "
                "tank lid, and 2F living room sofa/armchair/throw pillows & dining chairs read noticeably blocky."
            ),
        },
        "materials_lighting_trim_signage": {
            "score": 1.6,
            "max": 2.0,
            "notes": (
                "Crisp honey-oak flooring, right-reading hanging price board & ADA plaque, clean 13/13 invisible AREA "
                "lights, and 0 TEX_WAVE wood striping; deducted -0.4 (F05) because Floor 2 drywall walls lack "
                "perimeter baseboards (0 F2 wall baseboards vs crisp espresso baseboards on Floor 1)."
            ),
        },
        "zero_clipping_floating_integrity": {
            "score": 1.6,
            "max": 2.0,
            "notes": (
                "0/1,542 inverted shells, 0 non-manifold edges, 0/1,542 BFS floating >18 mm, 0 direct sky leaks, and "
                "0 stairwell headroom blocks; deducted -0.4 (F04) because the sloped walnut stair handrail cuts across "
                "the Floor 2 guardrail balusters and protrudes awkwardly past the East end post into mid-air."
            ),
        },
        "cutaway_room_visual_polish": {
            "score": 1.3,
            "max": 1.5,
            "notes": (
                "Bright, clean, well-proportioned cutaway plans and room views across both stories; deducted -0.2 "
                "reflecting the ADA doorway obstruction, protruding stair handrail, missing bedroom door, and F2 trim/seating polish."
            ),
        },
    }

    exterior_score = round(sum(v["score"] for v in criteria.values()), 2)
    interior_score = round(sum(v["score"] for v in interior_criteria.values()), 2)
    overall_score = round((exterior_score + interior_score) / 2.0, 2)

    s4 = rep["sat"]["results"]["4mm"]
    s6 = rep["sat"]["results"]["6mm"]
    gates = {
        "sha256_verified": rep["sha256_matches_expected"],
        "scene_collection_root_contract": (
            rep["contract"]["scene"] == "Building_massing_henni_s_hair_shop_57f732b"
            and rep["contract"]["sole_collection"] == "Asset_massing_henni_s_hair_shop_57f732b"
            and rep["contract"]["root_ok"]
            and len(rep["contract"]["unparented"]) == 0
            and rep["contract"]["cameras"] == 0
            and rep["contract"]["fonts"] == 0
            and rep["contract"]["curves"] == 0
            and rep["contract"]["libs"] == 0
        ),
        "packed_textures_and_no_tmp_paths": (
            rep["contract"]["packed_imgs"] == 23
            and len(rep["forensic"]["unpacked_imgs"]) == 0
            and len(rep["forensic"]["tmp_image_paths"]) == 0
        ),
        "invisible_area_lights": len(rep["contract"]["bad_lights"]) == 0,
        "no_flat_2node_materials": len(rep["forensic"]["flat_2node_materials"]) == 0,
        "no_object_coord_texbrick": len(rep["forensic"]["object_coord_texbrick"]) == 0,
        "no_wave_wood_shaders": len(rep["forensic"]["wave_wood_shaders"]) == 0,
        "frosted_bath_glass_present": "HENNI_Frosted_Privacy_Glass" in rep["forensic"]["frosted_glass_materials"],
        "sat_4mm_zero": (s4["diff_mat"] + s4["cross_obj"] + s4["same_obj"]) == 0,
        "sat_6mm_zero": (s6["diff_mat"] + s6["cross_obj"] + s6["same_obj"]) == 0,
        "zero_inverted_and_non_manifold": (
            rep["integrity_and_floating"]["inverted_total"] == 0
            and rep["integrity_and_floating"]["non_manifold_edges"] == 0
        ),
        "zero_floating_gt_18mm": rep["integrity_and_floating"]["floating_gt_18mm"] == 0,
        "zero_direct_sky_leaks": rep["forensic"]["direct_sky_leaks_count"] == 0,
    }

    findings = [
        {
            "id": "F01",
            "severity": "Minor (Technical Gate Failure)",
            "scope": "Exterior / Roof",
            "location": "HENNI_Roof_And_Fixtures NW static box vent flashing at local uvz=(1.489, 4.383, 8.608)",
            "description": (
                "Independent 2D-clipped same-facing BVH SAT detects 1 diff_mat coplanar overlap (dist_mm=0.0, area=0.12 cm^2) "
                "between HENNI_Roof_Shingles and HENNI_Roof_Vent_Dark at both 4 mm and 6 mm thresholds."
            ),
            "required_fix": (
                "Offset all roof static box vent base flanges >= 6 mm normal off the shingle deck plane (or bevel/seat "
                "the flange underside cleanly off-plane) so both 4 mm and 6 mm SAT gates pass at literal 0/0/0."
            ),
        },
        {
            "id": "F02",
            "severity": "Major",
            "scope": "Exterior (East 2F Windows & Roof Shingles)",
            "location": "East 2F arched windows Win E2_S & Win E2_N (u=11.77, z=5.13..6.75); North & South roof slopes",
            "description": (
                "(1) Real photo S05-B and discrepancy_checklist #6 clearly show a prominent white vertical center mullion "
                "dividing each 2F East segmental-arched window into 2 tall vertical lites; revision_r01 models only a "
                "horizontal meeting rail with no vertical center mullion (r01_v_ext_01_east_2f_arches_blade.png). "
                "(2) Both asphalt shingle roof slopes show visible ridge-to-eave vertical UV panel seams and shifted/misaligned "
                "shingle courses directly above and below both skylights (r01_v_ext_02_roof_skylights_seams.png, ext_09)."
            ),
            "required_fix": (
                "(1) Add the vertical white center mullion splitting both Win E2_S and Win E2_N into 2-lite vertical "
                "sashes matching S05-B (removing or matching the horizontal rail to S05-B). "
                "(2) Project one continuous slope-aligned world UV coordinate (u, slope_dist) across all quads/strips "
                "of each roof slope so shingle courses flow seamlessly around both skylights with zero vertical seams."
            ),
        },
        {
            "id": "F03",
            "severity": "Major",
            "scope": "Interior (Floor 1 SW ADA Restroom Circulation)",
            "location": "Floor 1 SW ADA restroom doorway (u=1.98, v=0.72..1.58) vs West-most shampoo station (u=2.38..2.95, v=0.31..1.81)",
            "description": (
                "The West-most reclining shampoo chair and black porcelain bowl sit only ~0.40 m east of the SW ADA "
                "restroom doorway, blocking roughly half the door width in elevation (r01_v_int_01_f1_ada_door_clearance.png, "
                "int_06, cut_01) and preventing realistic door operation or ADA wheelchair access."
            ),
            "required_fix": (
                "Shift both South-wall shampoo chairs, bowls, and towel shelves eastward by ~0.65-0.75 m (tightening "
                "spacing slightly toward the 3 South styling stations where generous circulation space exists) to leave "
                ">= 1.10 m of clear, unobstructed floor clearance directly in front of the SW ADA restroom door."
            ),
        },
        {
            "id": "F04",
            "severity": "Major",
            "scope": "Interior (Floor 2 Stairwell Handrail & SW Bedroom Door)",
            "location": "F2 guardrail East end (u=5.487, v=5.16..5.33, z=4.82) & F2 SW private bedroom doorway (u=3.53..3.65, v=2.65..3.48)",
            "description": (
                "(1) The sloped walnut stair handrail (u=2.280..5.502, z=1.007..4.823) slices diagonally across the Floor 2 "
                "guardrail balusters and protrudes awkwardly past the East end post into mid-air, with truncated stair "
                "balusters terminating behind the guardrail mid-rail (r01_v_int_03_f2_stair_handrail_protrude.png, int_09). "
                "(2) The Floor 2 SW private bedroom doorway has a dark espresso frame but no door leaf (int_11, cut_02)."
            ),
            "required_fix": (
                "(1) Terminate the sloped stair handrail cleanly into the East guardrail vertical newel post (u <= 5.47 m, "
                "zero protrusion past the post) and integrate/remove overlapping stair balusters above Z=3.85 m so all "
                "guardrail & stair balusters join cleanly into their rails. "
                "(2) Install a matching warm-walnut door leaf with brushed-stainless lever handle (closed or swung ~25 deg "
                "into the bedroom) in the F2 SW private bedroom doorway."
            ),
        },
        {
            "id": "F05",
            "severity": "Moderate",
            "scope": "Interior (F1 ADA Grab Bars, F2 Baseboards & 2F Seating Polish)",
            "location": "F1 SW ADA Restroom (u=0.26..1.17, v=0.26..1.21, z=0.92..0.96); F2 drywall perimeter; F2 living/dining seating",
            "description": (
                "(1) F1 ADA grab bars are flat rectangular bar beams glued flush to the tile wall with no stand-off flanges, "
                "and the rear grab bar (z=0.92..0.955) visually rests directly atop the toilet tank lid (z=0.895) "
                "(r01_v_int_02_f1_ada_grabbar_toilet.png, int_07). "
                "(2) Floor 2 drywall walls lack perimeter baseboards (int_09..12), leaving raw wall-to-oak seams. "
                "(3) F2 living room slate sofa, mustard armchair, upright brick-like throw pillows, and sharp-slab dining "
                "chairs read noticeably blockier than Floor 1's polished salon seating (int_10, int_11)."
            ),
            "required_fix": (
                "(1) Rebuild both F1 ADA grab bars as cylindrical (38 mm dia) brushed-stainless tubes with 40 mm stand-off "
                "wall escutcheon flanges and raise the rear bar cleanly to Z=1.00-1.02 m clear of the toilet tank lid. "
                "(2) Add continuous perimeter baseboards along all Floor 2 drywall walls (cleanly broken at doorways & bath tile). "
                "(3) Upgrade the F2 sofa, armchair, throw pillows, and dining chair backs/seats with realistic beveled, "
                "contoured upholstered forms (matching the polish of Floor 1's salon chairs)."
            ),
        },
    ]

    accepted = bool(exterior_score == 10.0 and interior_score == 10.0 and all(gates.values()) and len(findings) == 0)

    result = {
        "building_id": "massing_henni_s_hair_shop_57f732b",
        "rank": "R136",
        "building_name": "Henni's Hair Shop",
        "revision": "revision_r01",
        "review_round": "review_r01",
        "asset_path": "modular/buildings/massing_henni_s_hair_shop_57f732b.blend",
        "asset_bytes": rep["asset_bytes"],
        "asset_sha256": rep["asset_sha256"],
        "reviewer": "verifier-2",
        "reviewed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "blender_version": rep["blender_version"],
        "score": overall_score,
        "exterior_score": exterior_score,
        "interior_score": interior_score,
        "max_score": 10.0,
        "acceptance_threshold": 10.0,
        "accepted": accepted,
        "criteria": criteria,
        "interior_criteria": interior_criteria,
        "gates": gates,
        "evidence": {
            "inspection_report": "audit/massing_henni_s_hair_shop_57f732b/second_pass/review_r01/inspection_report.json",
            "sources_checked": [
                "audit/massing_henni_s_hair_shop_57f732b/second_pass/sources/s01_esri_2023_z20_ortho_and_footprint_overlay.jpg",
                "audit/massing_henni_s_hair_shop_57f732b/second_pass/sources/s02_lidar_3dep_2018_dsm_and_sections.jpg",
                "audit/massing_henni_s_hair_shop_57f732b/second_pass/sources/s03_igio_multiyear_orthos_2005_2013_2018_2023.jpg",
                "audit/massing_henni_s_hair_shop_57f732b/second_pass/sources/s04_official_2025_se_oblique_storefront_closeup.jpg",
                "audit/massing_henni_s_hair_shop_57f732b/second_pass/sources/s05_ne_oblique_2022_gable_sign_and_north_alley.jpg",
                "audit/massing_henni_s_hair_shop_57f732b/second_pass/sources/s06_official_glazing_and_interior_context_sheet.jpg",
                "audit/massing_henni_s_hair_shop_57f732b/second_pass/sources/s07_wikimedia_100block_northwestern_context.jpg",
                "audit/massing_henni_s_hair_shop_57f732b/second_pass/sources/s08_first_pass_baseline_and_discrepancy_plate.jpg",
            ],
            "metrics": {
                "mesh_count": rep["contract"]["mesh_count"],
                "total_verts": rep["contract"]["total_verts"],
                "triangles_tested": rep["sat"]["triangles_tested"],
                "materials_total": rep["materials_total"],
                "lights_count": rep["contract"]["lights_count"],
                "packed_imgs": rep["contract"]["packed_imgs"],
                "closed_shells": rep["integrity_and_floating"]["closed_total"],
                "grounded_components": rep["integrity_and_floating"]["grounded_components"],
                "floating_gt_18mm": rep["integrity_and_floating"]["floating_gt_18mm"],
                "sat_4mm_diff_mat": s4["diff_mat"],
                "sat_6mm_diff_mat": s6["diff_mat"],
            },
        },
        "reviewed_views": [
            "audit/massing_henni_s_hair_shop_57f732b/second_pass/revision_r01/ext_01_se_storefront_hero.png",
            "audit/massing_henni_s_hair_shop_57f732b/second_pass/revision_r01/ext_02_ne_gable_blade_hero.png",
            "audit/massing_henni_s_hair_shop_57f732b/second_pass/revision_r01/ext_03_east_frontal.png",
            "audit/massing_henni_s_hair_shop_57f732b/second_pass/revision_r01/ext_04_north_alley_elevation.png",
            "audit/massing_henni_s_hair_shop_57f732b/second_pass/revision_r01/ext_05_south_party_oblique.png",
            "audit/massing_henni_s_hair_shop_57f732b/second_pass/revision_r01/ext_06_west_rear_oblique.png",
            "audit/massing_henni_s_hair_shop_57f732b/second_pass/revision_r01/ext_07_awning_truss_closeup.png",
            "audit/massing_henni_s_hair_shop_57f732b/second_pass/revision_r01/ext_08_blade_arch_ac_closeup.png",
            "audit/massing_henni_s_hair_shop_57f732b/second_pass/revision_r01/ext_09_aerial_topdown_roof.png",
            "audit/massing_henni_s_hair_shop_57f732b/second_pass/revision_r01/ext_10_aerial_ne_iso.png",
            "audit/massing_henni_s_hair_shop_57f732b/second_pass/revision_r01/int_01_f1_ne_waiting_lounge.png",
            "audit/massing_henni_s_hair_shop_57f732b/second_pass/revision_r01/int_02_f1_se_reception_retail.png",
            "audit/massing_henni_s_hair_shop_57f732b/second_pass/revision_r01/int_03_f1_salon_floor_west.png",
            "audit/massing_henni_s_hair_shop_57f732b/second_pass/revision_r01/int_04_f1_styling_stations.png",
            "audit/massing_henni_s_hair_shop_57f732b/second_pass/revision_r01/int_05_f1_backwash_color_bar.png",
            "audit/massing_henni_s_hair_shop_57f732b/second_pass/revision_r01/int_06_f1_ada_restroom_door.png",
            "audit/massing_henni_s_hair_shop_57f732b/second_pass/revision_r01/int_07_f1_ada_restroom_inside.png",
            "audit/massing_henni_s_hair_shop_57f732b/second_pass/revision_r01/int_08_f1_staircase_climbing.png",
            "audit/massing_henni_s_hair_shop_57f732b/second_pass/revision_r01/int_09_f2_stair_landing_rail.png",
            "audit/massing_henni_s_hair_shop_57f732b/second_pass/revision_r01/int_10_f2_east_living_office.png",
            "audit/massing_henni_s_hair_shop_57f732b/second_pass/revision_r01/int_11_f2_kitchen_dining_sky.png",
            "audit/massing_henni_s_hair_shop_57f732b/second_pass/revision_r01/int_12_f2_bedroom_and_bath.png",
            "audit/massing_henni_s_hair_shop_57f732b/second_pass/revision_r01/int_13_f2_nw_bath_shower.png",
            "audit/massing_henni_s_hair_shop_57f732b/second_pass/revision_r01/cut_01_floor1_salon.png",
            "audit/massing_henni_s_hair_shop_57f732b/second_pass/revision_r01/cut_02_floor2_loft.png",
            "audit/massing_henni_s_hair_shop_57f732b/second_pass/review_r01/renders/r01_v_ext_01_east_2f_arches_blade.png",
            "audit/massing_henni_s_hair_shop_57f732b/second_pass/review_r01/renders/r01_v_ext_02_roof_skylights_seams.png",
            "audit/massing_henni_s_hair_shop_57f732b/second_pass/review_r01/renders/r01_v_int_01_f1_ada_door_clearance.png",
            "audit/massing_henni_s_hair_shop_57f732b/second_pass/review_r01/renders/r01_v_int_02_f1_ada_grabbar_toilet.png",
            "audit/massing_henni_s_hair_shop_57f732b/second_pass/review_r01/renders/r01_v_int_03_f2_stair_handrail_protrude.png",
            "audit/massing_henni_s_hair_shop_57f732b/second_pass/review_r01/renders/r01_v_int_04_f2_bath_vanity_door_clip.png",
        ],
        "findings": findings,
        "uncertainties": [],
    }

    with open(RESULT_PATH, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)

    print(
        f"R136 review_r01 saved -> {RESULT_PATH} | "
        f"ext={exterior_score}/10 int={interior_score}/10 overall={overall_score}/10 accepted={accepted}"
    )


if __name__ == "__main__":
    main()
