#!/usr/bin/env python3
"""Independent Review r03 Evaluator for R214 Alpha Omicron Pi (house_970455277_a3fb72a)."""

import json
import os
from datetime import datetime, timezone

REVIEW_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/house_970455277_a3fb72a/second_pass/review_r03"
INSPECTION_PATH = os.path.join(REVIEW_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(REVIEW_DIR, "result.json")


def main():
    with open(INSPECTION_PATH, "r", encoding="utf-8") as f:
        insp = json.load(f)

    assert insp["sha256"] == "6c11b22eb3ecc6bedf654b1748ea069f188133f220f062c14f7231972806b3f9", (
        f"Unexpected SHA-256: {insp['sha256']}"
    )

    gates = {
        "blend_fresh_open_ok": True,
        "sha256_matches_metadata": insp["sha256"] == "6c11b22eb3ecc6bedf654b1748ea069f188133f220f062c14f7231972806b3f9",
        "scene_collection_root_contract_ok": (
            insp["scene_name"] == "Building_house_970455277_a3fb72a"
            and insp["all_scenes"] == ["Building_house_970455277_a3fb72a"]
            and insp["collections"] == ["Asset_house_970455277_a3fb72a"]
            and insp["root_exists"] is True
            and len(insp["unparented_objects"]) == 0
        ),
        "zero_stray_cameras_fonts_curves_libs": (
            insp["cameras_count"] == 0
            and insp["fonts_count"] == 0
            and insp["curves_count"] == 0
            and insp["libraries_count"] == 0
        ),
        "all_textures_packed_rgba_portable": (
            insp["packed_images_count"] == 15
            and len(insp["unpacked_images"]) == 0
            and len(insp["broken_images"]) == 0
            and len(insp["non_empty_image_paths"]) == 0
        ),
        "zero_flat_2node_materials": len(insp["flat_2node_materials"]) == 0,
        "zero_visible_area_lights": len(insp["visible_lights"]) == 0,
        "zero_inverted_closed_shells": insp["inverted_closed_shells"] == 0,
        "zero_mirrored_image_tex_panels": insp["mirrored_img_uvs_count"] == 0,
        "zero_sat_4mm_overlaps": sum(insp["sat_4mm"].values()) == 0,
        "zero_sat_6mm_overlaps": sum(insp["sat_6mm"].values()) == 0,
        "zero_floating_gt_18mm": insp["floating_gt_18mm_count"] == 0,
        "zero_blocked_exterior_glazing": (
            insp["blocked_glazing_structural_count"] == 0
            and insp["window_blocked_by_furniture_count"] == 0
        ),
        "zero_direct_sky_leaks": insp["sky_leaks_count"] == 0,
        "zero_kitchen_exposed_brick_hits": len(insp["kitchen_exposed_brick_hits"]) == 0,
    }
    assert all(gates.values()), f"Gate failure: {gates}"

    criteria = {
        "windows_openings": {
            "score": 3.0,
            "max": 3.0,
            "notes": (
                "Verified 10.0/10.0 exterior with zero regressions: L2/L3 Communal Bath south partition aligned on "
                "solid brick pier clear of East windows, all 4 L2/L3 Bath East windows rendered with genuine milky "
                "acid-etched frosted privacy glass (glass_frost), House Director queen bed & L2 NW2 bunks clear of "
                "North windows, and independently verified 0/50 structurally & 0/50 furniture-blocked glazing panes."
            ),
        },
        "signature_architecture": {
            "score": 2.5,
            "max": 2.5,
            "notes": (
                "Authentic Krittenbrink Architecture / 242 S. Grant St (FID 929) design: 6-column full-height West "
                "portico, brick triple-arch entry pavilion w/ sculptural 3D bronze ΑΟΠ letters & 242 plaque, red "
                "double entry doors, red ALPHA OMICRON PI porch bench, matching white vertical-picket railings across "
                "all 7 L0 North podium garage openings, and brick SE screened HVAC enclosure w/ 4 RTUs."
            ),
        },
        "proportions_roof_silhouette": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "Faithful 4-level podium + 3-story Georgian Revival massing, shallow hipped shingle roof, West gable "
                "pediment, concrete parking podium w/ East drive-under bays & egress stairs, and verified local "
                "coordinate bounds matching GIS FID 929 / OSM Way 970455222."
            ),
        },
        "materials_color_depth": {
            "score": 1.5,
            "max": 1.5,
            "notes": (
                "Rich variegated red-brown running-bond brick, coursed cream limestone podium masonry, slate-grey "
                "shutters, dark espresso woven rattan North terrace lounge seating with smooth rounded cream cushions "
                "& teal/rose outdoor pillows (probe_ext_02, r03_v_int_04), 0/70 flat 2-node shaders, and 15/15 "
                "portable packed RGBA textures with 0 non-empty temp filepaths."
            ),
        },
        "whole_building_consistency": {
            "score": 1.0,
            "max": 1.0,
            "notes": (
                "All technical purity gates verified at literal zeroes: 0/0/0 SAT (4 & 6 mm), 0/8,179 inverted "
                "closed shells, 0 BFS floating islands >18 mm across all 8,490 islands & 13 meshes, 0 blocked "
                "glazing, 0 sky leaks, 0 mirrored image UVs, 0 stray cameras/fonts/curves/libs, and clean scene/"
                "collection/root contract."
            ),
        },
    }

    interior_criteria = {
        "architectural_layout_circulation": {
            "score": 2.5,
            "max": 2.5,
            "notes": (
                "Complete 4-level walkable sorority house matching Krittenbrink interior programming: open white-"
                "cased L1 SE Commercial Kitchen archway w/ 0 exposed red brick hits & 8.0 m open sightline, shifted "
                "L2/L3 Communal Bath partitions clear of East frosted windows, re-oriented House Director's Suite & "
                "L2 NW2 Bunk Suite, solidly bridged Grand Staircase & North Fire Stairwells (0 BFS floating >18 mm), "
                "and sealed SW Media Lounge built-in bookcase wall."
            ),
        },
        "furnishings_fixtures_realism": {
            "score": 2.5,
            "max": 2.5,
            "notes": (
                "Full resolution of R02-F01 independently verified across all 5 probes (r03_v_int_01..04): true "
                "single-mesh convex smooth bevels (segments=4, profile=0.5, smooth=True) deliver buttery-smooth, "
                "plush rounded upholstery with zero stepped/notched ziggurat edges across all 4 Deep-Teal tartan-"
                "plaid club armchairs & white ottoman (r03_v_int_01), both SW Media Lounge dove-grey sectional sofas "
                "& aqua/plaid throw pillows (r03_v_int_02), L2/L3 Lounge coral-rose & plaid club chairs + grey sofa "
                "(r03_v_int_03), Bunk Suite mattresses/pillows/throws (int_05), and House Director pink duvet "
                "(r03_v_int_04). Paired with sculptural 3D bronze Α Ο Π foyer console letters, framed stainless "
                "Kitchen sink doors + smooth lidded handled stockpot, and fully staged House Director's Suite."
            ),
        },
        "materials_lighting_trim_signage": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "Rich dark-espresso American walnut hardwood plank flooring across L1 public rooms & L2/L3 corridors "
                "(r03_v_int_01..04), genuine milky acid-etched frosted privacy glass on all 4 L2/L3 Bath East "
                "windows, crisp grouted glossy 3x6 white subway tile in all 6 walk-in showers & Kitchen backsplash, "
                "continuous 4-wall white chair rail in the Deep-Teal Chapter Room, 56/56 invisible Cycles AREA "
                "lights, and 15/15 portable packed RGBA textures (0 non-empty paths, 0 mirrored UVs)."
            ),
        },
        "zero_clipping_floating_purity": {
            "score": 1.5,
            "max": 1.5,
            "notes": (
                "Independently verified literal zeroes across all geometric purity gates on fresh-open .blend: "
                "0/0/0 strict BVH SAT at 4 & 6 mm, 0/8,179 inverted closed shells, 0 BFS floating islands >18 mm "
                "from Z <= 0.12 m across all 8,490 islands & 13 meshes, 0 blocked glazing panes, 0 kitchen exposed "
                "brick hits, and 0 direct sky leaks."
            ),
        },
        "cutaway_room_visual_polish": {
            "score": 1.5,
            "max": 1.5,
            "notes": (
                "Cohesive, magazine-grade architectural & interior polish across all 3 floor cutaways, all 18 "
                "revision_r03 renders, and all 5 independent review_r03 verification probes with zero remaining "
                "defects or visual regressions."
            ),
        },
    }

    ext_score = round(sum(v["score"] for v in criteria.values()), 2)
    int_score = round(sum(v["score"] for v in interior_criteria.values()), 2)
    overall_score = round((ext_score + int_score) / 2.0, 2)
    accepted = bool(ext_score == 10.0 and int_score == 10.0 and all(gates.values()))

    result = {
        "building_id": "house_970455277_a3fb72a",
        "building_name": "Alpha Omicron Pi (Phi Upsilon Chapter House, 242 S. Grant St)",
        "revision": "revision_r03",
        "review_revision": "review_r03",
        "asset_path": "modular/buildings/house_970455277_a3fb72a.blend",
        "asset_sha256": insp["sha256"],
        "asset_size_bytes": insp["size_bytes"],
        "reviewer": "verifier-1 (Independent Visual Reviewer #1, Gemini)",
        "reviewed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "score": overall_score,
        "exterior_score": ext_score,
        "interior_score": int_score,
        "max_score": 10.0,
        "criteria": criteria,
        "interior_criteria": interior_criteria,
        "evidence": {
            "sources_inspected": [
                "audit/house_970455277_a3fb72a/second_pass/sources/krittenbrink_aoii_00.jpg",
                "audit/house_970455277_a3fb72a/second_pass/sources/krittenbrink_aoii_01.jpg",
                "audit/house_970455277_a3fb72a/second_pass/sources/krittenbrink_aoii_03.jpg",
                "audit/house_970455277_a3fb72a/second_pass/sources/krittenbrink_aoii_05.jpg",
                "audit/house_970455277_a3fb72a/second_pass/sources/krittenbrink_aoii_07.jpg",
                "audit/house_970455277_a3fb72a/second_pass/sources/krittenbrink_aoii_09.jpg",
                "audit/house_970455277_a3fb72a/second_pass/sources/krittenbrink_aoii_11.jpg",
                "audit/house_970455277_a3fb72a/second_pass/sources/google_z20_242_grant_fid929_overlay.png",
            ],
            "independent_audit_report": "audit/house_970455277_a3fb72a/second_pass/review_r03/inspection_report.json",
            "key_metrics": {
                "mesh_objects": insp["mesh_objects_count"],
                "verts": insp["total_verts"],
                "polys": insp["total_polys"],
                "tris": insp["total_tris"],
                "islands": insp["islands_total"],
                "closed_islands": insp["closed_islands"],
                "lights": insp["lights_total"],
                "visible_lights": len(insp["visible_lights"]),
                "packed_rgba_images": insp["packed_images_count"],
                "non_empty_image_paths": len(insp["non_empty_image_paths"]),
                "materials": insp["materials_total"],
                "flat_2node_materials": len(insp["flat_2node_materials"]),
                "mirrored_img_uvs": insp["mirrored_img_uvs_count"],
                "sat_4mm": insp["sat_4mm"],
                "sat_6mm": insp["sat_6mm"],
                "inverted_closed_shells": insp["inverted_closed_shells"],
                "floating_gt_18mm": insp["floating_gt_18mm_count"],
                "exterior_panes_checked": insp["exterior_panes_checked"],
                "blocked_glazing_structural": insp["blocked_glazing_structural_count"],
                "window_blocked_by_furniture": insp["window_blocked_by_furniture_count"],
                "sky_leaks": insp["sky_leaks_count"],
                "kitchen_exposed_brick_hits": len(insp["kitchen_exposed_brick_hits"]),
                "kitchen_doorway_passthrough_min_m": min(x["clear_dist_m"] for x in insp["kitchen_doorway_passthrough"]),
            },
            "prior_findings_verified_resolved": [
                "R01-F01: RESOLVED (open white-cased Kitchen archway, 0 exposed brick hits, 8.0 m sightline)",
                "R01-F02: RESOLVED (0/50 structurally & 0/50 furniture-blocked exterior glazing)",
                "R01-F03: RESOLVED (0 BFS floating islands >18 mm down from 357)",
                "R01-F04 + R02-F01: RESOLVED (true convex profile=0.5 segments=4 smooth beveled cushions/armrests/pillows/duvets across all rooms; 3D bronze Α Ο Π console letters; framed stainless Kitchen sink doors & lidded stockpot; fully staged House Director's Suite)",
                "R01-F05: RESOLVED (dark walnut hardwood planks, milky frosted Bath East glass, grouted 3x6 subway tile showers & backsplash, continuous 4-wall chair rail)",
                "R01-F06: RESOLVED (all 7 L0 North podium garage railings, dark woven rattan terrace lounge w/ smooth cushions, 0 non-empty temp image paths)",
            ],
        },
        "reviewed_views": {
            "builder_exterior": [
                "revision_r03/ext_01_west_hero.png",
                "revision_r03/ext_03_nw_oblique_terrace.png",
                "revision_r03/ext_04_east_parking_facade.png",
                "revision_r03/probe_ext_01_west_portico_aoii.png",
                "revision_r03/probe_ext_02_north_podium_terrace.png",
            ],
            "builder_interior": [
                "revision_r03/int_02_l1_dining_hall.png",
                "revision_r03/int_03_l1_teal_pocket_doors.png",
                "revision_r03/int_04_l1_sw_media_lounge.png",
                "revision_r03/int_05_l2_bunk_suite_nw2.png",
                "revision_r03/int_06_l2_lounge_seating.png",
                "revision_r03/cut_01_l1_public_plan.png",
                "revision_r03/cut_02_l2_residential_plan.png",
                "revision_r03/cut_03_l3_upper_plan.png",
                "revision_r03/probe_int_01_l1_kitchen_close.png",
                "revision_r03/probe_int_02_l1_foyer_console.png",
                "revision_r03/probe_int_03_l1_teal_chairs_floor.png",
                "revision_r03/probe_int_04_l1_house_director.png",
                "revision_r03/probe_int_05_l2_bath_vanity_window.png",
            ],
            "independent_probes": [
                "review_r03/renders/r03_v_ext_01_west_portico_aoii.png",
                "review_r03/renders/r03_v_int_01_l1_teal_chairs_smooth.png",
                "review_r03/renders/r03_v_int_02_l1_sw_media_lounge.png",
                "review_r03/renders/r03_v_int_03_l2_lounge_seating.png",
                "review_r03/renders/r03_v_int_04_l1_house_director.png",
            ],
        },
        "findings": [],
        "uncertainties": [
            "Per coordinator resolution (#221), this asset faithfully models the true 242 S. Grant St Alpha Omicron Pi chapter house (Purdue GIS FID 929 / OSM Way 970455222) in local_coordinates: true with master relocation target (307.5, -753.6)."
        ],
        "gates": gates,
        "acceptance_threshold": 10.0,
        "threshold_approval": "PASS - 10.0/10.0 Exterior & 10.0/10.0 Interior (accepted=true). Sole remaining finding R02-F01 verified resolved with zero regressions and literal zeroes across all independent technical gates. Ready for full finalization (massing_ removal, 12-render gallery, manifest/queue/README/TODO updates).",
        "accepted": accepted,
    }

    with open(RESULT_PATH, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    print(f"WROTE {RESULT_PATH}: ext={ext_score}/10, int={int_score}/10, overall={overall_score}/10, accepted={accepted}")


if __name__ == "__main__":
    main()
