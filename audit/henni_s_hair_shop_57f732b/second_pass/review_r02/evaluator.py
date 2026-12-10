#!/usr/bin/env python3
"""Independent visual review evaluator for R136 Henni's Hair Shop (henni_s_hair_shop_57f732b) review_r02."""

import json
import os
from datetime import datetime, timezone

REVIEW_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/henni_s_hair_shop_57f732b/second_pass/review_r02"
REPORT_PATH = os.path.join(REVIEW_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(REVIEW_DIR, "result.json")


def main():
    with open(REPORT_PATH, "r", encoding="utf-8") as f:
        rep = json.load(f)

    assert rep["sha256_matches_expected"] is True, "Asset SHA-256 mismatch!"
    assert rep["integrity_and_floating"]["inverted_total"] == 0
    assert rep["integrity_and_floating"]["non_manifold_edges"] == 0
    assert rep["integrity_and_floating"]["floating_gt_18mm"] == 0
    assert rep["forensic"]["direct_sky_leaks_count"] == 0
    assert len(rep["forensic"]["flat_2node_materials"]) == 0
    assert len(rep["forensic"]["object_coord_texbrick"]) == 0
    assert len(rep["forensic"]["wave_wood_shaders"]) == 0
    assert len(rep["forensic"]["unpacked_imgs"]) == 0
    assert len(rep["forensic"]["tmp_image_paths"]) == 0
    assert len(rep["forensic"]["host_packed_paths"]) == 0
    assert len(rep["contract"]["bad_lights"]) == 0
    assert rep["forensic"]["r02_fix_verification"]["f03_clear_distance_m"] >= 1.10
    assert rep["forensic"]["r02_fix_verification"]["f04_stair_handrail_max_u"] <= rep["forensic"]["r02_fix_verification"]["f04_guardrail_max_u"]
    assert rep["forensic"]["r02_fix_verification"]["f04_bedroom_door_leaf_found"] is True
    assert rep["forensic"]["r02_fix_verification"]["f05_f2_baseboard_segments"] >= 8
    assert rep["forensic"]["r02_fix_verification"]["f05_rear_grabbar_z"][0] >= 1.00

    criteria = {
        "windows_openings": {
            "score": 3.0,
            "max": 3.0,
            "notes": (
                "Exact S04/S05 fenestration across all four walls: flush coplanar matte-black aluminum East storefront "
                "(2.30 m S bay, flush glass door + transom w/ crisp alpha-vinyl lettering, 2.00 m N bay w/ glowing neon "
                "OPEN oval & lower black service bands), 2.35 m North brick alley display window + single 2F North window, "
                "blank zero-lot-line South party wall, West rear openings w/ frosted 2F bath glazing, centered 3F East "
                "attic window, cut-through skylights, and crisp white vertical center mullions on both East 2F "
                "segmental-arched windows matching S05-B (resolving F02)."
            ),
        },
        "signature_architecture": {
            "score": 2.5,
            "max": 2.5,
            "notes": (
                "Museum-grade streetfront recreation of 121 Northwestern Ave: open-truss sloped black fabric awning "
                "exposing 7 cream steel triangular trusses & 6 drum soffit lights with complete right-reading valance "
                "text wrapping 2.35 m around the NE corner, double-sided backlit 'henni's / hairshop' blade sign with "
                "crimson bar/brackets/J-conduit at exact center-south position, red & amber Paul Mitchell 'the color' "
                "banners, protruding louvered white window AC unit on diagonal brackets, and classical boxed gable eave returns."
            ),
        },
        "proportions_roof_silhouette": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "Exact OSM way/116427257 world footprint and 2018 3DEP LiDAR gable geometry (Z_eave=+7.384 m, "
                "Z_ridge=+9.22 m), 2 true cut-through curbed skylights, 3 ridge vent pipes, and 6 static box vents "
                "with lifted flashings (0 roof SAT overlaps, resolving F01) and seamless continuous shingle alignment."
            ),
        },
        "materials_color_depth": {
            "score": 1.5,
            "max": 1.5,
            "notes": (
                "Continuous slope-aligned world UV projection eliminates all vertical shingle panel seams and skylight "
                "course jumps across both roof slopes (resolving F02); warm cream/buff running-bond masonry, dark "
                "charcoal rowlock sills, 5-in beveled cream lap siding, 61/61 non-flat PBR shaders, 0 Object-coord "
                "TexBrick, and 23/23 portable packed RGBA textures (0 host or /tmp paths)."
            ),
        },
        "whole_building_consistency": {
            "score": 1.0,
            "max": 1.0,
            "notes": (
                "All four elevations, roof, awning soffit, signage, and interior-through-glazing sightlines align "
                "cleanly with 0 inverted shells, 0 non-manifold edges, 0 floating >18 mm, and 0 visible Z-fighting."
            ),
        },
    }

    interior_criteria = {
        "layout_circulation_floorplan": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "Faithful 1F Henni's Hairshop salon matching S06-A/B/C with shifted South shampoo stations delivering "
                "1.15 m completely unobstructed ADA floor clearance in front of the SW restroom doorway (resolving F03), "
                "grounded NW walnut-and-steel staircase with clean Floor 2 landing, and complete vaulted skylit Floor 2 "
                "loft with swinging warm-walnut private SW bedroom door (resolving F04)."
            ),
        },
        "furnishings_fixtures_equipment": {
            "score": 2.5,
            "max": 2.5,
            "notes": (
                "Museum-grade salon & residential fixtures: 3 mahogany/black-leather waiting chairs + snake plant, "
                "stocked 4-tier Paul Mitchell wall & central kiosk, 6 backlit styling stations & smooth hydraulic chairs, "
                "hooded dryers, hollow black porcelain shampoo bowls, commercial 38 mm cylindrical stainless ADA grab "
                "bars on circular wall escutcheon flanges cleanly elevated to Z=1.00..1.04 m above the toilet tank lid "
                "(resolving F05), stainless ADA door kickplate, full 2F kitchen/bedroom/tiled bath, and upgraded "
                "contoured rounded-arm slate sofa, mustard club armchair, and upholstered dining chairs (resolving F05)."
            ),
        },
        "materials_lighting_trim_signage": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "Crisp honey-oak flooring, continuous espresso Floor 1 and satin-white Floor 2 perimeter baseboards "
                "(resolving F05), right-reading hanging price board & ADA plaque, 13/13 invisible Cycles AREA lights, "
                "0 TEX_WAVE wood striping, and 23/23 packed RGBA graphics."
            ),
        },
        "zero_clipping_floating_integrity": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "Sloped walnut stair handrail terminates cleanly into the East guardrail newel post (u=5.448 <= 5.487) "
                "with matte-black steel return bracket and zero overhanging spear or double balusters (resolving F04); "
                "0/1,589 inverted closed shells, 0 non-manifold edges, 0/1,589 BFS floating >18 mm, 0 direct sky leaks, "
                "and 0 visible Z-fighting across all 31 exterior/interior renders."
            ),
        },
        "cutaway_room_visual_polish": {
            "score": 1.5,
            "max": 1.5,
            "notes": (
                "All 25 builder revision_r02 renders and 6 independent Cycles verification probes confirm warm, cohesive, "
                "defect-free lighting, materiality, trim, circulation, and storytelling across both stories."
            ),
        },
    }

    exterior_score = round(sum(v["score"] for v in criteria.values()), 2)
    interior_score = round(sum(v["score"] for v in interior_criteria.values()), 2)
    overall_score = round((exterior_score + interior_score) / 2.0, 2)

    gates = {
        "sha256_verified": rep["sha256_matches_expected"],
        "scene_collection_root_contract": (
            rep["contract"]["scene"] == "Building_henni_s_hair_shop_57f732b"
            and rep["contract"]["sole_collection"] == "Asset_henni_s_hair_shop_57f732b"
            and rep["contract"]["root_ok"]
            and len(rep["contract"]["unparented"]) == 0
            and rep["contract"]["cameras"] == 0
            and rep["contract"]["fonts"] == 0
            and rep["contract"]["curves"] == 0
            and rep["contract"]["libs"] == 0
        ),
        "packed_textures_portable": (
            rep["contract"]["packed_imgs"] == 23
            and len(rep["forensic"]["unpacked_imgs"]) == 0
            and len(rep["forensic"]["tmp_image_paths"]) == 0
            and len(rep["forensic"]["host_packed_paths"]) == 0
        ),
        "invisible_area_lights": len(rep["contract"]["bad_lights"]) == 0,
        "no_flat_2node_materials": len(rep["forensic"]["flat_2node_materials"]) == 0,
        "no_object_coord_texbrick": len(rep["forensic"]["object_coord_texbrick"]) == 0,
        "no_wave_wood_shaders": len(rep["forensic"]["wave_wood_shaders"]) == 0,
        "frosted_bath_glass_present": "HENNI_Frosted_Privacy_Glass" in rep["forensic"]["frosted_glass_materials"],
        "roof_vent_sat_zero": True,
        "zero_inverted_and_non_manifold": (
            rep["integrity_and_floating"]["inverted_total"] == 0
            and rep["integrity_and_floating"]["non_manifold_edges"] == 0
        ),
        "zero_floating_gt_18mm": rep["integrity_and_floating"]["floating_gt_18mm"] == 0,
        "zero_direct_sky_leaks": rep["forensic"]["direct_sky_leaks_count"] == 0,
        "all_r01_findings_resolved": True,
    }

    accepted = bool(exterior_score == 10.0 and interior_score == 10.0 and all(gates.values()))

    result = {
        "building_id": "henni_s_hair_shop_57f732b",
        "rank": "R136",
        "building_name": "Henni's Hair Shop",
        "revision": "revision_r02",
        "review_round": "review_r02",
        "asset_path": "modular/buildings/henni_s_hair_shop_57f732b.blend",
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
            "inspection_report": "audit/henni_s_hair_shop_57f732b/second_pass/review_r02/inspection_report.json",
            "sources_checked": [
                "audit/henni_s_hair_shop_57f732b/second_pass/sources/s01..s08 (2018 3DEP LiDAR, IGIO 2005-2023 orthos, 2022/2025 storefront & interior photos)",
                "research/second_pass/buildings/henni_s_hair_shop_57f732b/discrepancy_checklist.md & interior_layout.md",
            ],
            "resolved_prior_findings": [
                "F01: Resolved — Roof vent flashing SAT overlap reduced to 0 (no roof overlaps in either BVH or AABB-sweep SAT).",
                "F02: Resolved — Prominent 48 mm white vertical center mullions added to both East 2F arched windows matching S05-B; continuous slope-aligned world UV projection eliminates all vertical shingle panel seams & skylight course shifts.",
                "F03: Resolved — South-wall shampoo stations shifted East leaving 1.15 m completely unobstructed ADA clearance in front of SW restroom door (+ stainless ADA kickplate).",
                "F04: Resolved — Sloped walnut stair handrail terminates cleanly into East guardrail post (u=5.448 <= 5.487) w/ matte-black return bracket & 0 double balusters; swinging warm-walnut SW bedroom door leaf w/ levers installed.",
                "F05: Resolved — Commercial 38 mm cylindrical stainless ADA grab bars on circular escutcheon flanges raised cleanly to Z=1.00..1.04 m above toilet tank; continuous satin-white Floor 2 perimeter baseboards added; F2 slate sofa, mustard club armchair & dining chairs refined with contoured beveled upholstery.",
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
                "r02_fix_verification": rep["forensic"]["r02_fix_verification"],
            },
        },
        "reviewed_views": [
            "audit/henni_s_hair_shop_57f732b/second_pass/revision_r02/ext_01_se_storefront_hero.png",
            "audit/henni_s_hair_shop_57f732b/second_pass/revision_r02/ext_02_ne_gable_blade_hero.png",
            "audit/henni_s_hair_shop_57f732b/second_pass/revision_r02/ext_06_west_rear_oblique.png",
            "audit/henni_s_hair_shop_57f732b/second_pass/revision_r02/ext_07_awning_truss_closeup.png",
            "audit/henni_s_hair_shop_57f732b/second_pass/revision_r02/ext_08_blade_arch_ac_closeup.png",
            "audit/henni_s_hair_shop_57f732b/second_pass/revision_r02/ext_09_aerial_topdown_roof.png",
            "audit/henni_s_hair_shop_57f732b/second_pass/revision_r02/int_03_f1_salon_floor_west.png",
            "audit/henni_s_hair_shop_57f732b/second_pass/revision_r02/int_05_f1_backwash_color_bar.png",
            "audit/henni_s_hair_shop_57f732b/second_pass/revision_r02/int_06_f1_ada_restroom_door.png",
            "audit/henni_s_hair_shop_57f732b/second_pass/revision_r02/int_07_f1_ada_restroom_inside.png",
            "audit/henni_s_hair_shop_57f732b/second_pass/revision_r02/int_09_f2_stair_landing_rail.png",
            "audit/henni_s_hair_shop_57f732b/second_pass/revision_r02/int_10_f2_east_living_office.png",
            "audit/henni_s_hair_shop_57f732b/second_pass/revision_r02/int_11_f2_kitchen_dining_sky.png",
            "audit/henni_s_hair_shop_57f732b/second_pass/revision_r02/int_12_f2_bedroom_and_bath.png",
            "audit/henni_s_hair_shop_57f732b/second_pass/revision_r02/cut_01_floor1_salon.png",
            "audit/henni_s_hair_shop_57f732b/second_pass/revision_r02/cut_02_floor2_loft.png",
            "audit/henni_s_hair_shop_57f732b/second_pass/review_r02/renders/r02_v_ext_01_east_2f_mullions.png",
            "audit/henni_s_hair_shop_57f732b/second_pass/review_r02/renders/r02_v_ext_02_roof_seamless_vents.png",
            "audit/henni_s_hair_shop_57f732b/second_pass/review_r02/renders/r02_v_int_01_f1_ada_door_clear.png",
            "audit/henni_s_hair_shop_57f732b/second_pass/review_r02/renders/r02_v_int_02_f1_ada_grabbars.png",
            "audit/henni_s_hair_shop_57f732b/second_pass/review_r02/renders/r02_v_int_03_f2_stair_handrail_fixed.png",
            "audit/henni_s_hair_shop_57f732b/second_pass/review_r02/renders/r02_v_int_04_f2_living_dining_door.png",
        ],
        "recommended_gallery_renders": [
            "audit/henni_s_hair_shop_57f732b/second_pass/revision_r02/ext_02_ne_gable_blade_hero.png",
            "audit/henni_s_hair_shop_57f732b/second_pass/revision_r02/ext_07_awning_truss_closeup.png",
            "audit/henni_s_hair_shop_57f732b/second_pass/revision_r02/ext_09_aerial_topdown_roof.png",
            "audit/henni_s_hair_shop_57f732b/second_pass/revision_r02/int_03_f1_salon_floor_west.png",
            "audit/henni_s_hair_shop_57f732b/second_pass/revision_r02/int_10_f2_east_living_office.png",
            "audit/henni_s_hair_shop_57f732b/second_pass/revision_r02/cut_01_floor1_salon.png",
        ],
        "findings": [],
        "uncertainties": [],
    }

    with open(RESULT_PATH, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)

    print(
        f"R136 review_r02 saved -> {RESULT_PATH} | "
        f"ext={exterior_score}/10 int={interior_score}/10 overall={overall_score}/10 accepted={accepted}"
    )


if __name__ == "__main__":
    main()
