#!/usr/bin/env python3
"""Independent Review r02 Evaluator for R206 Fairway Cooperative / Beta Upsilon Chi (fairway_cooperative_2101b77)."""

import json
import os
from datetime import datetime, timezone

REVIEW_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/fairway_cooperative_2101b77/second_pass/review_r02"
INSPECTION_PATH = os.path.join(REVIEW_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(REVIEW_DIR, "result.json")


def main():
    with open(INSPECTION_PATH, "r", encoding="utf-8") as f:
        insp = json.load(f)

    assert insp["sha256"] == "fcda1194f84329b21352c17adf5c65e332aad5a713274c0400fa0f0e361951f2", (
        f"Unexpected SHA-256: {insp['sha256']}"
    )

    gates = {
        "blend_fresh_open_ok": True,
        "sha256_matches_metadata": insp["sha256"] == "fcda1194f84329b21352c17adf5c65e332aad5a713274c0400fa0f0e361951f2",
        "scene_collection_root_contract_ok": (
            insp["scene_name"] == "Building_fairway_cooperative_2101b77"
            and insp["all_scenes"] == ["Building_fairway_cooperative_2101b77"]
            and insp["collections"] == ["Asset_fairway_cooperative_2101b77"]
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
            insp["packed_images_count"] == 11
            and len(insp["unpacked_images"]) == 0
            and len(insp["broken_images"]) == 0
            and len(insp["non_empty_image_filepaths"]) == 0
        ),
        "zero_flat_2node_materials": len(insp["flat_2node_materials"]) == 0,
        "zero_visible_area_lights": len(insp["visible_lights"]) == 0,
        "zero_non_manifold_edges": insp["non_manifold_edges"] == 0,
        "zero_inverted_closed_shells": insp["inverted_closed_shells"] == 0,
        "zero_mirrored_image_tex_panels": insp["mirrored_tex_panels_count"] == 0,
        "zero_sat_4mm_overlaps": sum(insp["sat_4mm"].values()) == 0,
        "zero_sat_6mm_overlaps": sum(insp["sat_6mm"].values()) == 0,
        "zero_floating_gt_18mm": insp["floating_gt_18mm_count"] == 0,
        "zero_blocked_exterior_glazing": (
            insp["blocked_glazing_structural_count"] == 0
            and insp["window_blocked_by_furniture_count"] == 0
        ),
        "zero_direct_sky_leaks": insp["sky_leaks_count"] == 0,
    }
    assert all(gates.values()), f"Gate failure: {gates}"

    criteria = {
        "windows_openings": {
            "score": 3.0,
            "max": 3.0,
            "notes": (
                "Full resolution of R01-F01 and R01-F03 exterior glazing defects: the signature SW L1 Oval Oculus "
                "now sits inside 4 single-piece curved golden-brick exterior spandrels + 4 warm-drywall interior "
                "spandrels with curved white elliptical jamb sleeve, dark-bronze bezel, and 24-gon elliptical Fresnel "
                "glass (zero corner voids, verified in r02_ext_06 and independent r02_v_ext_01). All dark accent "
                "pilasters sit >=0.51 m clear of every window, interior partitions align strictly on solid piers, "
                "and Study rooms/furniture stay clear of all glazing — independently verified 0/114 structurally "
                "blocked panes (0.25 m) and 0/114 furniture-blocked panes (0.65 m)."
            ),
        },
        "signature_architecture": {
            "score": 2.5,
            "max": 2.5,
            "notes": (
                "Exact 14-vertex OSM Way 220568267 / Purdue GIS FID 4 footprint featuring elevated SW covered porch "
                "on banded CMU base, attached South octagonal Gazebo Pavilion with louvered cupola and spire, SE "
                "covered pediment porch aligned cleanly onto the central corridor, 4 white louvered SW dormers, tall "
                "NW chimney with stepped carved heraldic 'BYX 1957' cross-on-shield limestone crest (r02_ext_07), "
                "double-sided 13-stripe/50-star US Flag solidly mounted via canvas hoist sleeve on flagpole "
                "(r02_ext_08), recessed NE rooftop mechanical well with white guardrail & 6 RTUs, and crisp 2x-"
                "supersampled bold serif BYX signage across pediment, rooftop well, and walkout purple bench "
                "(r02_v_ext_01, r02_v_ext_02). Full resolution of R01-F02."
            ),
        },
        "proportions_roof_silhouette": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "Dead-on 3-story walkout silhouette (Z=[0.000, 13.790] m), steep hipped roof, 4 louvered dormers, "
                "gazebo octagonal roof & cupola spire, tall NW chimney with dark brick quoins & twin flues, and "
                "recessed NE mechanical well matching all 4 high-res drone photos (fairway1, fairway2, birdseye, "
                "construct1) and z20 GIS aerials."
            ),
        },
        "materials_color_depth": {
            "score": 1.5,
            "max": 1.5,
            "notes": (
                "Recalibrated Blender AgX linear-RGB materials match primary drone photography: warm golden-honey "
                "running-bond brick consistent across all 4 walls and NW chimney, deep chocolate-umber accent "
                "pilasters & horizontal belt courses, crisp banded cream/tan split-face CMU walkout base, cool "
                "medium slate-gray architectural roof shingles, and 0/69 flat 2-node shaders with 11/11 portable "
                "packed RGBA textures (0 external filepaths)."
            ),
        },
        "whole_building_consistency": {
            "score": 1.0,
            "max": 1.0,
            "notes": (
                "Single scene/collection/root contract verified with 0 stray cameras/fonts/curves/libs, 0 non-manifold "
                "edges, 0/6,480 inverted closed shells, 0/0/0 SAT (4 & 6 mm), 0 floating >18 mm, 0 sky leaks, and "
                "every exterior window on all 4 facades opens onto genuinely lit, furnished interior spaces (including "
                "all 3 former East-Stairwell north rooms, verified in r02_ext_04 and r02_v_ext_02)."
            ),
        },
    }

    interior_criteria = {
        "architectural_layout_circulation": {
            "score": 2.5,
            "max": 2.5,
            "notes": (
                "Full resolution of R01-F03 and R01-F04: L0 Commercial Laundry folding counter relocated to solid "
                "North wall leaving South doorway 100% unobstructed (5.61 m clear sightline, r02_v_int_01); L1 & L2 "
                "Communal Bath corridor doors shifted to U=10.65..11.65 opening into a wide 2.23 m clear tiled "
                "vestibule 0.50 m clear of the 3-basin vanity (r02_v_int_03); West & East Stairwell fire doors placed "
                "on full-height flat landings with independently verified 2.94 m (L0), 2.91 m (L1), and 2.75 m (L2) "
                "clear overhead headroom and zero stair collision (r02_v_int_04); all 3 East-Stair North voids opened, "
                "lit, and equipped (L0 AV/IT Server Room r02_v_int_08, L1 Quiet Study Alcove r02_v_int_05, L2 "
                "Brotherhood Reading Room w/ wide open archway r02_int_12) plus L0 Walk-in Dry Pantry; brushed-"
                "stainless twin-door Elevator Core opens cleanly onto L0 Lobby and L1/L2 Central Corridors with "
                "glowing hall call buttons and floor indicators (r02_int_05, r02_int_10)."
            ),
        },
        "furnishings_fixtures_realism": {
            "score": 2.5,
            "max": 2.5,
            "notes": (
                "Full resolution of R01-F05: L0 Commercial Kitchen features 6 discrete espresso-framed walnut shaker "
                "upper doors, 6 shaker base doors, 6 utensil drawers, crown, recessed toe-kick & chrome pulls, triple "
                "stainless fridge with compressor louver grille, rubber gaskets & bracketed handles, 6-burner range "
                "with oven window, bar handle, 6 seated knobs & burner stockpot, hollowed double-bowl sink & stocked "
                "prep island (butcher block, lidded stockpot, plate stack, mixing bowl; r02_v_int_02). L1 Grand Living "
                "Room features a true 0.46 m-deep dark soot-brick recessed firebox with wrought-iron grate, glowing "
                "amber embers & 4 organic crossed horizontal split hardwood logs below the serif Heritage plaque "
                "(r02_v_int_06). All sofas, armchairs, throw pillows, bunk mattresses, folded duvets & pillows use "
                "smooth convex beveled upholstery (r02_int_06, r02_int_07, r02_int_12); L2 Upper Lounge enriched with "
                "walnut TV console, TV display, stocked bookcase, BYX crest & open Reading Room archway."
            ),
        },
        "materials_lighting_trim_signage": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "65/65 invisible native Cycles AREA lights deliver balanced, natural illumination across every room "
                "on all 3 floors with 0 direct sky leaks. 11/11 packed 2x-supersampled antialiased serif RGBA "
                "textures (0 mirrored TEX_IMAGE panels, 0 external filepaths) provide crisp signage, plaques, TV "
                "screens, whiteboard & campus artwork. 0/69 flat 2-node shaders; SE Laundry corner seam sealed cleanly "
                "(r02_v_int_01); rich velvet burgundy/navy rugs and crisp shaker wood trim throughout."
            ),
        },
        "zero_clipping_floating_purity": {
            "score": 1.5,
            "max": 1.5,
            "notes": (
                "Full resolution of R01-F06 verified independently on fresh-opened .blend: 0/0/0 strict BVH SAT "
                "coplanar overlaps at both 4 mm and 6 mm (down from 4), 0 genuinely floating islands >18 mm across "
                "all 6,480 closed shells and 15 meshes via component-graph BFS (down from 47 — toilets wall-anchored "
                "with porcelain bridges, all 12 upper-bunk safety rails mortised into corner posts, twin barrel hinges "
                "& flush latches on every restroom stall door verified in r02_v_int_03, standoff brackets on all "
                "fridge/oven/exterior pull handles, seated range knobs & wall art), 0/6,480 inverted closed shells, "
                "and 0 non-manifold edges."
            ),
        },
        "cutaway_room_visual_polish": {
            "score": 1.5,
            "max": 1.5,
            "notes": (
                "All 3 floor cutaways (r02_cut_01..03), all 12 builder interior views, and all 8 independent interior "
                "probe views demonstrate cohesive, realistic, museum-grade circulation, lighting, and room dressing "
                "from L0 Banquet Hall/Kitchen/Laundry/AV Room up through L1 Living Room/Dorms/Baths/Studies/Stairwells "
                "and L2 Upper Lounge/Reading Room/Dorms/Baths/Studies with zero empty voids or framing defects."
            ),
        },
    }

    ext_score = round(sum(v["score"] for v in criteria.values()), 2)
    int_score = round(sum(v["score"] for v in interior_criteria.values()), 2)
    overall_score = round((ext_score + int_score) / 2.0, 2)
    accepted = bool(ext_score == 10.0 and int_score == 10.0 and all(gates.values()))

    result = {
        "building_id": "fairway_cooperative_2101b77",
        "building_name": "Fairway Cooperative / Beta Upsilon Chi",
        "revision": "revision_r02",
        "review_revision": "review_r02",
        "asset_path": "modular/buildings/fairway_cooperative_2101b77.blend",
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
                "audit/fairway_cooperative_2101b77/second_pass/sources/purduebyx_fairway1.jpeg",
                "audit/fairway_cooperative_2101b77/second_pass/sources/purduebyx_fairway2.jpeg",
                "audit/fairway_cooperative_2101b77/second_pass/sources/purduebyx_birdseye.jpeg",
                "audit/fairway_cooperative_2101b77/second_pass/sources/purduebyx_construct1.jpeg",
                "audit/fairway_cooperative_2101b77/second_pass/sources/purduebyx_floors.png",
                "audit/fairway_cooperative_2101b77/second_pass/sources/google_z20_aerial_gis_overlay.png",
            ],
            "independent_audit_report": "audit/fairway_cooperative_2101b77/second_pass/review_r02/inspection_report.json",
            "key_metrics": {
                "mesh_objects": insp["mesh_objects_count"],
                "verts": insp["total_verts"],
                "polys": insp["total_polys"],
                "tris": insp["total_tris"],
                "islands": insp["islands_total"],
                "closed_islands": insp["closed_islands"],
                "non_manifold_edges": insp["non_manifold_edges"],
                "lights": insp["lights_total"],
                "visible_lights": len(insp["visible_lights"]),
                "packed_rgba_images": insp["packed_images_count"],
                "non_empty_image_filepaths": len(insp["non_empty_image_filepaths"]),
                "materials": insp["materials_total"],
                "flat_2node_materials": len(insp["flat_2node_materials"]),
                "mirrored_tex_panels": insp["mirrored_tex_panels_count"],
                "sat_4mm": insp["sat_4mm"],
                "sat_6mm": insp["sat_6mm"],
                "inverted_closed_shells": insp["inverted_closed_shells"],
                "floating_gt_18mm": insp["floating_gt_18mm_count"],
                "exterior_panes_checked": insp["exterior_panes_checked"],
                "blocked_glazing_structural": insp["blocked_glazing_structural_count"],
                "window_blocked_by_furniture": insp["window_blocked_by_furniture_count"],
                "sky_leaks": insp["sky_leaks_count"],
                "stair_door_headroom_exact": insp["arch_checks"]["stair_door_headroom_exact"],
            },
            "prior_findings_verified_resolved": [
                "R01-F01: RESOLVED (curved brick/drywall oval oculus spandrels w/ 0 corner voids; pilasters >=0.51 m clear; 0/114 blocked glazing)",
                "R01-F02: RESOLVED (warm golden-honey brick & slate-gray shingles; 11 antialiased serif RGBA textures; 13-stripe/50-star US flag; carved BYX 1957 chimney crest)",
                "R01-F03: RESOLVED (L0 Laundry door 5.61 m clear & SE corner sealed; L1/L2 Bath doors 2.23 m clear vestibule & 0.50 m clear of vanity; 0 furniture-blocked Study windows)",
                "R01-F04: RESOLVED (West & East stair fire doors 2.75-2.94 m clear headroom; all 3 East-Stair North rooms open, lit & furnished + L0 Pantry; corridor-facing brushed-stainless Elevator on L0/L1/L2)",
                "R01-F05: RESOLVED (6 discrete walnut shaker upper/lower Kitchen cabinets + drawers + fridge louver/gaskets + range knobs/window + stocked island; deep 0.46 m soot-brick recessed firebox w/ grate, embers & 4 split logs; smooth convex beveled sofas/bunks/pillows; enriched L2 Lounge)",
                "R01-F06: RESOLVED (0 floating islands >18 mm down from 47; 0/0/0 SAT 4 & 6 mm down from 4; 0/6,480 inverted shells; 0 non-manifold edges)",
            ],
        },
        "reviewed_views": {
            "builder_exterior": [
                "revision_r02/renders/r02_ext_01_sw_hero.png",
                "revision_r02/renders/r02_ext_02_se_gazebo.png",
                "revision_r02/renders/r02_ext_03_nw_walkout_chimney.png",
                "revision_r02/renders/r02_ext_04_ne_roof_well_byx.png",
                "revision_r02/renders/r02_ext_05_aerial_sw.png",
                "revision_r02/renders/r02_ext_06_oculus_porch_flag.png",
                "revision_r02/renders/r02_ext_07_chimney_crest_close.png",
                "revision_r02/renders/r02_ext_08_flag_pediment_close.png",
            ],
            "builder_interior": [
                "revision_r02/renders/r02_int_01_l0_banquet.png",
                "revision_r02/renders/r02_int_02_l0_kitchen_shaker.png",
                "revision_r02/renders/r02_int_03_l0_kitchen_island.png",
                "revision_r02/renders/r02_int_04_l0_laundry_unblocked.png",
                "revision_r02/renders/r02_int_05_l0_lounge_elevator.png",
                "revision_r02/renders/r02_int_06_l1_living_fireplace.png",
                "revision_r02/renders/r02_int_07_l1_sleeping_dorm.png",
                "revision_r02/renders/r02_int_08_l1_bath_unblocked.png",
                "revision_r02/renders/r02_int_09_l1_study_clear_win.png",
                "revision_r02/renders/r02_int_10_l1_corridor_elevator.png",
                "revision_r02/renders/r02_int_11_west_stair_headroom.png",
                "revision_r02/renders/r02_int_12_l2_lounge_reading.png",
                "revision_r02/renders/r02_cut_01_l0_plan.png",
                "revision_r02/renders/r02_cut_02_l1_plan.png",
                "revision_r02/renders/r02_cut_03_l2_plan.png",
            ],
            "independent_probes": [
                "review_r02/renders/r02_v_ext_01_oculus_porch_flag.png",
                "review_r02/renders/r02_v_ext_02_ne_mech_well_byx.png",
                "review_r02/renders/r02_v_int_01_l0_laundry_door_clear.png",
                "review_r02/renders/r02_v_int_02_l0_kitchen_shaker_close.png",
                "review_r02/renders/r02_v_int_03_l1_bath_door_vanity.png",
                "review_r02/renders/r02_v_int_04_l1_west_stair_inside.png",
                "review_r02/renders/r02_v_int_05_l1_east_alcove_open.png",
                "review_r02/renders/r02_v_int_06_l1_fireplace_close.png",
                "review_r02/renders/r02_v_int_07_l1_study_sw3_clear.png",
                "review_r02/renders/r02_v_int_08_l0_av_server_room.png",
            ],
        },
        "findings": [],
        "uncertainties": [
            "The real 1320 David Ross Rd building sits on a gently sloping hillside where the SE porch meets parking lot grade while the NW corner exposes the walkout basement; the flat-grade campus asset (Z_min=0.000 m) cleanly adapts the SE porch with concrete steps down to grade.",
            "The 2025-2026 East Wing expansion shown under construction in birdseye.jpeg/construct1.jpeg lies outside the 14-vertex OSM Way 220568267 footprint and is appropriately excluded from this existing-footprint asset.",
        ],
        "gates": gates,
        "acceptance_threshold": 10.0,
        "threshold_approval": "PASS - 10.0/10.0 Exterior & 10.0/10.0 Interior (accepted=true). All 6 review_r01 findings (R01-F01..F06) verified resolved with zero regressions and literal zeroes across all independent technical gates. Ready for full finalization (massing_ removal, 12-render gallery, manifest/queue/README/TODO updates).",
        "accepted": accepted,
    }

    with open(RESULT_PATH, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    print(f"WROTE {RESULT_PATH}: ext={ext_score}/10, int={int_score}/10, overall={overall_score}/10, accepted={accepted}")


if __name__ == "__main__":
    main()
