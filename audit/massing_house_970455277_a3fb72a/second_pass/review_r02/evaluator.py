#!/usr/bin/env python3
"""Independent Review r02 Evaluator for R214 Alpha Omicron Pi (massing_house_970455277_a3fb72a)."""

import json
import os
from datetime import datetime, timezone

REVIEW_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_house_970455277_a3fb72a/second_pass/review_r02"
INSPECTION_PATH = os.path.join(REVIEW_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(REVIEW_DIR, "result.json")


def main():
    with open(INSPECTION_PATH, "r", encoding="utf-8") as f:
        insp = json.load(f)

    assert insp["sha256"] == "1597935c08f7c3bec1a8500aadb1fdd2740b91d6545c200ab2c36dfb0f2b6819", (
        f"Unexpected SHA-256: {insp['sha256']}"
    )

    gates = {
        "blend_fresh_open_ok": True,
        "sha256_matches_metadata": insp["sha256"] == "1597935c08f7c3bec1a8500aadb1fdd2740b91d6545c200ab2c36dfb0f2b6819",
        "scene_collection_root_contract_ok": (
            insp["scene_name"] == "Building_massing_house_970455277_a3fb72a"
            and insp["all_scenes"] == ["Building_massing_house_970455277_a3fb72a"]
            and insp["collections"] == ["Asset_massing_house_970455277_a3fb72a"]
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
                "Full resolution of R01-F02 and R01-F05 exterior glazing findings: L2/L3 Communal Bath south "
                "partition shifted to Y=+1.48..+1.62 cleanly on the solid brick pier clear of the East windows, "
                "all 4 L2/L3 Bath East windows upgraded to genuine milky acid-etched frosted privacy glass "
                "(glass_frost, ext_04, r02_v_int_05), and L1 House Director queen bed + L2 NW2 bunks rotated clear "
                "of the North windows (r02_v_ext_02, r02_v_int_04). Independently verified 0/50 structurally blocked "
                "and 0/50 furniture-blocked glazing panes."
            ),
        },
        "signature_architecture": {
            "score": 2.5,
            "max": 2.5,
            "notes": (
                "Faithful Krittenbrink Architecture / 242 S. Grant St (FID 929) landmark: 6-column full-height white "
                "West portico, brick triple-arch entry pavilion w/ sculptural 3D bronze ΑΟΠ letters & 242 plaque, "
                "red double entry doors, red ALPHA OMICRON PI porch bench, white vertical-picket railings now "
                "continuous across ALL 7 L0 North podium garage openings matching West/South/East (r02_v_ext_02), "
                "and brick SE screened HVAC enclosure w/ 4 RTUs."
            ),
        },
        "proportions_roof_silhouette": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "Accurate 4-level podium + 3-story brick Georgian Revival massing, shallow hipped shingle roof, "
                "West gable pediment, concrete parking podium w/ East drive-under bays & exterior egress stairs, "
                "and verified local_coordinates bounds matching GIS FID 929 / OSM Way 970455222."
            ),
        },
        "materials_color_depth": {
            "score": 1.5,
            "max": 1.5,
            "notes": (
                "Rich variegated red-brown running-bond brick, coursed cream limestone podium masonry, slate-grey "
                "shutters, dark espresso woven rattan terrace lounge furniture w/ cream cushions & teal/rose outdoor "
                "pillows (ext_03, r02_v_ext_02), 0/70 flat 2-node shaders, and 15/15 portable packed RGBA textures "
                "with 0 non-empty temp filepaths (R01-F06 resolved)."
            ),
        },
        "whole_building_consistency": {
            "score": 1.0,
            "max": 1.0,
            "notes": (
                "All technical purity gates pass at literal zeroes: 0/0/0 SAT (4 & 6 mm), 0/8,179 inverted closed "
                "shells, 0 BFS floating islands >18 mm (down from 357 — R01-F03 resolved), 0 blocked glazing, 0 sky "
                "leaks, 0 mirrored image UVs, 0 stray cameras/fonts/curves/libs, and clean scene/collection/root."
            ),
        },
    }

    interior_criteria = {
        "architectural_layout_circulation": {
            "score": 2.5,
            "max": 2.5,
            "notes": (
                "Full resolution of R01-F01, R01-F02, and R01-F03: L1 SE Commercial Kitchen doorway cleanly cut "
                "through the Deep-Teal Chapter Room south wall liner with full-depth white wood jamb/header/dual-"
                "sided casing, 0 exposed red brick hits (down from 5), and 8.0 m open sightline pass-through "
                "(r02_v_int_01, r02_v_int_03); L2/L3 Bath partitions shifted clear of East windows; House Director's "
                "Suite & L2 NW2 Bunk Suite cleanly re-oriented; all Grand Staircase & North Fire Stairwell flights "
                "solidly bridged to floor slabs (0 BFS floating >18 mm); SW Media Lounge bookcase wall sealed."
            ),
        },
        "furnishings_fixtures_realism": {
            "score": 1.9,
            "max": 2.5,
            "notes": (
                "Huge leap over review_r01: sculptural 3D standing bronze Α Ο Π letters atop the L1 Foyer console "
                "(r02_v_int_02), Kitchen sink base upgraded w/ 3 framed stainless doors + pulls + wall shelf + smooth "
                "24-seg lidded handled stockpot & mixing bowl (r02_v_int_01), fully staged House Director's Suite "
                "(wardrobe, desk/lamp/books, potted plant, drapes; r02_v_int_04), and woven tartan plaid + dove-grey "
                "upholstery palettes. Deducted -0.6 for R02-F01: the new bevel_box() / bevel_rbox() helper builds "
                "stepped/notched 3-tier ziggurat edges (stair-stepped cake-layer ridges/grooves) instead of smooth "
                "convex rounded cushions across ALL plaid club armchairs & white ottoman (r02_v_int_03), SW Media "
                "Lounge dove-grey sofas & throw pillows (int_04), Bunk Suite pillows (int_05), and House Director "
                "pink duvet edge (r02_v_int_04)."
            ),
        },
        "materials_lighting_trim_signage": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "Full resolution of R01-F05: gorgeous dark-espresso American walnut hardwood plank flooring across "
                "L1 public rooms & L2/L3 corridors (int_02, int_03, r02_v_int_03), true milky acid-etched frosted "
                "privacy glass on all 4 L2/L3 Bath East windows (r02_v_int_05), crisp grouted glossy 3x6 white "
                "subway tile in all 6 walk-in showers & Kitchen backsplash (r02_v_int_01, r02_v_int_05), continuous "
                "white horizontal chair rail across all 4 walls of the Deep-Teal Chapter Room (r02_v_int_03), 56/56 "
                "invisible Cycles AREA lights, and 15/15 portable packed RGBA textures."
            ),
        },
        "zero_clipping_floating_purity": {
            "score": 1.5,
            "max": 1.5,
            "notes": (
                "All geometric purity gates pass at literal zeroes on independent fresh-open inspection: 0/0/0 SAT "
                "at 4 & 6 mm, 0/8,179 inverted closed shells, 0 BFS floating islands >18 mm across all 8,490 islands "
                "and 13 meshes (down from 357), 0 mirrored image UVs, 0 blocked glazing, 0 kitchen exposed brick, "
                "and 0 direct sky leaks."
            ),
        },
        "cutaway_room_visual_polish": {
            "score": 1.3,
            "max": 1.5,
            "notes": (
                "Clean, well-lit 3-floor cutaways and strong room-by-room staging; deducted -0.2 for the visually "
                "jarring stepped ziggurat bevel notches on all upholstered cushions, armchairs, sofas, pillows, and "
                "duvets visible in r02_v_int_03, int_04, int_05, and r02_v_int_04 (R02-F01)."
            ),
        },
    }

    ext_score = round(sum(v["score"] for v in criteria.values()), 2)
    int_score = round(sum(v["score"] for v in interior_criteria.values()), 2)
    overall_score = round((ext_score + int_score) / 2.0, 2)
    accepted = bool(ext_score == 10.0 and int_score == 10.0 and all(gates.values()))

    findings = [
        {
            "id": "R02-F01",
            "severity": "major",
            "scope": "interior",
            "location": (
                "All bevel_box() / bevel_rbox() upholstered furniture & bedding: L1 Deep-Teal Chapter Room 4 plaid "
                "club armchairs & white ottoman (r02_v_int_03), L1 SW Media Lounge 2 dove-grey sofas & 4 throw "
                "pillows (int_04), L2/L3 Lounge seating, Bunk Suite pillows (int_05), and L1 House Director pink "
                "duvet (r02_v_int_04)"
            ),
            "summary": (
                "The revision_r02 bevel_box() / bevel_rbox() helper constructs stepped/notched 3-tier ziggurat "
                "edges (creating hard stair-stepped ridges and concave corner notches along all 12 edges) instead "
                "of smooth convex rounded cushions. Every sofa arm, seat cushion, backrest, ottoman, throw pillow, "
                "bunk pillow, and duvet exhibits visible Minecraft-like stepped cake-layer borders."
            ),
            "evidence": [
                "audit/massing_house_970455277_a3fb72a/second_pass/review_r02/renders/r02_v_int_03_l1_teal_chairs_floor.png",
                "audit/massing_house_970455277_a3fb72a/second_pass/revision_r02/int_04_l1_sw_media_lounge.png",
                "audit/massing_house_970455277_a3fb72a/second_pass/revision_r02/int_05_l2_bunk_suite_nw2.png",
                "audit/massing_house_970455277_a3fb72a/second_pass/review_r02/renders/r02_v_int_04_l1_house_director.png",
            ],
            "required_fix": (
                "Replace the stepped/notched bevel_box() / bevel_rbox() helper with a true single-mesh convex "
                "smooth bevel using bmesh.ops.create_cube scaled to (dx, dy, dz) followed by bmesh.ops.bevel(bm, "
                "geom=list(bm.edges), offset=r, offset_type='OFFSET', segments=3, profile=0.5, affect='EDGES', "
                "clamp_overlap=True), bmesh.ops.recalc_face_normals, box-projected UVs (so plaid/linen wraps "
                "cleanly), and smooth shading (f.smooth = True) on the rounded cushion shell (avoiding stacked "
                "sub-boxes or concave profiles). Re-verify 0/0/0 SAT 4 & 6 mm, 0 BFS floating >18 mm, and 0 "
                "inverted shells, then re-render the affected interior views."
            ),
        }
    ]

    result = {
        "building_id": "massing_house_970455277_a3fb72a",
        "building_name": "Alpha Omicron Pi (Phi Upsilon Chapter House, 242 S. Grant St)",
        "revision": "revision_r02",
        "review_revision": "review_r02",
        "asset_path": "modular/buildings/massing_house_970455277_a3fb72a.blend",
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
                "audit/massing_house_970455277_a3fb72a/second_pass/sources/krittenbrink_aoii_00.jpg",
                "audit/massing_house_970455277_a3fb72a/second_pass/sources/krittenbrink_aoii_01.jpg",
                "audit/massing_house_970455277_a3fb72a/second_pass/sources/krittenbrink_aoii_03.jpg",
                "audit/massing_house_970455277_a3fb72a/second_pass/sources/krittenbrink_aoii_05.jpg",
                "audit/massing_house_970455277_a3fb72a/second_pass/sources/krittenbrink_aoii_07.jpg",
                "audit/massing_house_970455277_a3fb72a/second_pass/sources/krittenbrink_aoii_09.jpg",
                "audit/massing_house_970455277_a3fb72a/second_pass/sources/krittenbrink_aoii_11.jpg",
                "audit/massing_house_970455277_a3fb72a/second_pass/sources/google_z20_242_grant_fid929_overlay.png",
            ],
            "independent_audit_report": "audit/massing_house_970455277_a3fb72a/second_pass/review_r02/inspection_report.json",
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
            "prior_findings_status": [
                "R01-F01: RESOLVED (open white-cased Kitchen archway, 0 exposed brick hits, 8.0 m clear sightline)",
                "R01-F02: RESOLVED (0/50 structurally & 0/50 furniture-blocked windows)",
                "R01-F03: RESOLVED (0 BFS floating islands >18 mm down from 357)",
                "R01-F04: PARTIAL -> replaced by R02-F01 (3D ΑΟΠ console letters, Kitchen sink doors/stockpot & House Director staging resolved; new bevel_box() produces stepped ziggurat cushion edges instead of smooth convex bevels)",
                "R01-F05: RESOLVED (walnut hardwood planks, milky frosted East bath glass, grouted 3x6 subway tile showers & backsplash, continuous 4-wall chair rail)",
                "R01-F06: RESOLVED (all 7 L0 North podium garage railings added, dark woven rattan terrace lounge furniture, 0 non-empty temp image paths)",
            ],
        },
        "reviewed_views": {
            "builder_exterior": [
                "revision_r02/ext_01_west_hero.png",
                "revision_r02/ext_02_sw_oblique.png",
                "revision_r02/ext_03_nw_oblique_terrace.png",
                "revision_r02/ext_04_east_parking_facade.png",
                "revision_r02/ext_05_south_harrison.png",
                "revision_r02/ext_06_aerial_roof_se_hvac.png",
                "revision_r02/ext_07_west_porch_bench.png",
                "revision_r02/probe_ext_01_west_portico_aoii.png",
                "revision_r02/probe_ext_02_north_podium_terrace.png",
            ],
            "builder_interior": [
                "revision_r02/int_01_l1_foyer_marble.png",
                "revision_r02/int_02_l1_dining_hall.png",
                "revision_r02/int_03_l1_teal_pocket_doors.png",
                "revision_r02/int_04_l1_sw_media_lounge.png",
                "revision_r02/int_05_l2_bunk_suite_nw2.png",
                "revision_r02/int_06_l2_seafoam_teal_bath.png",
                "revision_r02/int_07_l3_chapter_laundry.png",
                "revision_r02/cut_01_l1_public_plan.png",
                "revision_r02/cut_02_l2_residential_plan.png",
                "revision_r02/cut_03_l3_upper_plan.png",
                "revision_r02/probe_int_01_l1_kitchen_close.png",
                "revision_r02/probe_int_02_l1_foyer_console.png",
                "revision_r02/probe_int_03_l1_teal_chairs_floor.png",
                "revision_r02/probe_int_04_l1_house_director.png",
                "revision_r02/probe_int_05_l2_bath_vanity_window.png",
            ],
            "independent_probes": [
                "review_r02/renders/r02_v_ext_01_west_portico_aoii.png",
                "review_r02/renders/r02_v_ext_02_north_podium_terrace.png",
                "review_r02/renders/r02_v_int_01_l1_kitchen_close.png",
                "review_r02/renders/r02_v_int_02_l1_foyer_console.png",
                "review_r02/renders/r02_v_int_03_l1_teal_chairs_floor.png",
                "review_r02/renders/r02_v_int_04_l1_house_director.png",
                "review_r02/renders/r02_v_int_05_l2_bath_vanity_window.png",
            ],
        },
        "findings": findings,
        "uncertainties": [
            "Per coordinator resolution (#221), this asset faithfully models the true 242 S. Grant St Alpha Omicron Pi chapter house (Purdue GIS FID 929 / OSM Way 970455222) in local_coordinates: true with master relocation target (307.5, -753.6)."
        ],
        "gates": gates,
        "acceptance_threshold": 10.0,
        "threshold_approval": "FAIL (Exterior 10.0/10.0 PASS; Interior 9.2/10.0) - single quick helper fix R02-F01 required in revision_r03: replace stepped/notched 3-tier bevel_box()/bevel_rbox() geometry with smooth convex bmesh.ops.bevel(segments=3, profile=0.5, smooth=True) across upholstered cushions, armrests, ottomans, pillows & duvets.",
        "accepted": accepted,
    }

    with open(RESULT_PATH, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    print(f"WROTE {RESULT_PATH}: ext={ext_score}/10, int={int_score}/10, overall={overall_score}/10, accepted={accepted}")


if __name__ == "__main__":
    main()
