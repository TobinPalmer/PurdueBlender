"""
Independent Second-Pass Visual Reviewer #1 (verifier-1) Evaluator Script
R142 Veterinary Pathology Building (VPTH, 725 Harrison Street) — review_r01
Generates audit/massing_veterinary_pathology_building_48b5a5b/second_pass/review_r01/result.json
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

ASSET_ID = "massing_veterinary_pathology_building_48b5a5b"
REPO_ROOT = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
REV_DIR = REPO_ROOT / "audit" / ASSET_ID / "second_pass" / "review_r01"


def main() -> None:
    insp = json.loads((REV_DIR / "inspection_report.json").read_text())

    criteria = {
        "windows_and_openings": {"score": 2.6, "max": 3.0},
        "signature_architecture": {"score": 2.0, "max": 2.5},
        "proportions_roof_silhouette": {"score": 1.8, "max": 2.0},
        "materials_color_depth": {"score": 1.2, "max": 1.5},
        "whole_building_consistency": {"score": 0.9, "max": 1.0},
    }
    interior_criteria = {
        "layout_circulation_floorplan_fidelity": {"score": 1.2, "max": 2.0},
        "furnishings_fixtures_equipment_realism": {"score": 1.1, "max": 2.0},
        "materials_lighting_trim_signage": {"score": 1.1, "max": 2.0},
        "zero_clipping_floating_errors": {"score": 1.3, "max": 2.0},
        "cutaway_and_room_polish": {"score": 1.1, "max": 2.0},
    }

    exterior_score = round(sum(v["score"] for v in criteria.values()), 2)
    interior_score = round(sum(v["score"] for v in interior_criteria.values()), 2)
    overall_score = round((exterior_score + interior_score) / 2.0, 2)

    findings = [
        {
            "id": "R01-F01",
            "severity": "major",
            "scope": "exterior",
            "location": "M1 North Harrison Portal (M1a), 3 North Hipped Dormers, M1 F01/F02 Window Jack Arches, M1/M2 Standing-Seam Metal Roof",
            "summary": "Exterior architectural & material discrepancies vs primary photos S04/S07/S08/S10/S11: monolithic white limestone M1a portal, boxy white North dormers with shallow caps, 5-block comb jack arches instead of 3-stone triple-keyed jack arches, and washed-out glare-prone smooth roof metal.",
            "required_fix": "Rebuild M1a North portal as a red-brick projecting bay with rusticated alternating limestone quoins around the round arch and limestone cornice cap (S10/S11); give all 3 North dormers tall terracotta-red hip roofs with overhanging white eaves and dark recessed cheeks (S04/S07/S10/S11); replace 5-stone comb lintels with crisp 3-stone triple-keyed splayed jack arches (left/center/right limestone blocks, S07/S08/S10); calibrate roof_metal to matte terracotta-red Kynar (#8B4038, Metallic<=0.08, Roughness~0.62) with raised 3D/relief standing-seam ribs clearly visible in sunlight (S08).",
        },
        {
            "id": "R01-F02",
            "severity": "major",
            "scope": "exterior",
            "location": "M2 West Blind Arches & Chimney/Flue (S08), M3a SE Tower North Face (ext_08), M3b Porch, M4 Vestibule Door, M4b Utility Shed, M2 South Upper Gable Loft (ext_05)",
            "summary": "Secondary exterior elevation defects: M2 West blind arches read as faint flat-topped rectangles instead of recessed curved segmental arches; M2 West round flue is a stub inside the chimney top instead of a separate vertical pipe immediately North of the brick stack (S08); M3a North upper louver displays as a dark brown box; M4b shed lacks a pitched hip roof and service door; M2 South upper gable windows look into an unlit dark void.",
            "required_fix": "Sculpt 4 unmistakable curved segmental blind arches recessed ~0.10-0.12 m with limestone sills on M2 West and place a tall vertical round metal flue immediately North of the brick chimney stack (S08); fix M3a North louver to show crisp recessed horizontal aluminum blades matching E/S; give M4b a pitched terracotta-red hip roof and exterior service door; add lintel/threshold surround to M4 North vestibule door and articulated concrete treads/coping/pipe rails to M3b steps; light and furnish the M2 South upper Archive Loft behind the 2 gable windows (ext_05).",
        },
        {
            "id": "R01-F03",
            "severity": "critical",
            "scope": "interior",
            "location": "West Stairwell 1S01 (r01_v_int_02), East Stairwell 1S02 Eyebrow Pocket (int_11), M2 South Corridor 1H04 (r01_v_int_03), Open Frames (112/212) & M3b/1E01 Doorway (int_07)",
            "summary": "Severe circulation collisions and safety hazards exposed by independent interior probes: 1S01 ascending stair flight slices diagonally across an un-openable left-wall door AND a stray guardrail bar + baluster impales the 2nd stair tread; M2 South Corridor 1H04 has an unguarded open floor hole dropping to the South exit stairs with a side door opening onto the drop edge; 1S02 eyebrow pocket shows corner roof/brick gaps; Classroom 112/Lab 212 frames lack ajar door leaves; Lab 121 -> M3b doorway opens onto a raw brick floor strip and dark unlit vestibule.",
            "required_fix": "Remove the stray guardrail/baluster impaling the 1S01 stair tread, relocate/remove the colliding left-wall door, line the West M1b entry surround in drywall/oak trim (zero interior raw brick), and enclose the stair soffit smoothly; seal top corner gaps in the 1S02 eyebrow light-well pocket; enclose/guard the M2 1H04 stair opening with a continuous guardrail/partition wall + handrail and shift the adjacent lab door North clear of the stair head, adding a level interior landing inside the South exit door; add ajar door leaves to open frames; replace the brick threshold at Lab 121 -> M3b with terrazzo/oak, brighten M3b vestibule, and add brushed-stainless elevator doors/cab inside 1E01.",
        },
        {
            "id": "R01-F04",
            "severity": "major",
            "scope": "interior",
            "location": "All Interior Window Reveals (M1 & M2), Oak Plank Floors (101/102/109/201-203/211), Baseboards/Wainscot, Interior Doors & Ceiling Light Fixtures",
            "summary": "Exposed exterior red brick appears inside window jambs/reveals (112, 121, 122, 201, 212, 1S01); tex_vpth_oak_plank.png has cartoon-thick black outlines resembling orange floor tiles; baseboards and chair rails are missing across rooms and terminate abruptly in 1H01; subway tile stops abruptly at the Restroom 105 vanity corner; flat slab interior doors lack paneling/hardware/room numbers; and multiple rooms (101, 109, 105, 201-203, 205, Alcove) have zero visible ceiling light fixtures.",
            "required_fix": "Line every interior window reveal/jamb/head/sill with warm drywall and painted/oak interior casings (zero exposed brick indoors); replace tex_vpth_oak_plank.png with realistic long narrow staggered quarter-sawn oak hardwood strips with subtle seams; add continuous baseboards/cove base across all rooms and corridors (continuing 1H01 oak trim throughout) and wrap 3x6 subway tile around all 4 walls of Restrooms 105/110/205R/210; upgrade interior doors to paneled oak with lever handles, kickplates, and room plaques + mount visible illuminated EXIT signs in 1H01/1H03/1H04; add recessed LED troffers/downlights to every room aligned with its ray-invisible AREA lights.",
        },
        {
            "id": "R01-F05",
            "severity": "major",
            "scope": "interior",
            "location": "Multi-Stall Restrooms 105, 110, 205R, 210 (int_05, r01_v_int_01)",
            "summary": "Restroom 105 stall partition headrail collides into the entrance door frame; all stall doors are closed opaque hiding toilets/fixtures; vanity is a blank monolith lacking soap/towel dispensers and waste bin.",
            "required_fix": "Pull stall partition headrail >=0.15 m clear of the Restroom 105 entrance door frame; leave at least one stall door ajar 45-50 deg on twin chrome barrel hinges revealing a smooth contoured 24-segment commercial toilet with torus seat, Sloan chrome flushometer, TP dispenser, and stainless ADA grab bars; articulate vanity fronts and add wall-mounted soap dispensers, paper towel dispenser, and brushed-steel trash receptacle across all 4 restrooms.",
        },
        {
            "id": "R01-F06",
            "severity": "major",
            "scope": "interior",
            "location": "F02 Faculty Offices (201/202/203/211, r01_v_int_04, cut_02), Office 101 (int_03), Conference 109 (int_04), Clinical & Research Labs (121-128, 205, 207, 212)",
            "summary": "Severe under-furnishing in F02 faculty offices (single bare table + 1 armless dining chair per room) and simplified blocky props in Conference 109, Office 101, and wet/necropsy labs (solid slab necropsy legs, featureless fume hood bases/sashes, plain white-box -80C freezers, 4-legged dining chairs used in labs/conference room, flat-slab refreshment counter without visible recessed sink, rainbow-grid bookcases, repetitive wall posters).",
            "required_fix": "Fully furnish all 4 F02 offices (desk w/ monitor/keyboard/mouse/lamp + 5-star swivel chair, 2 guest chairs, varied-height muted-spine walnut bookcase, filing cabinet, rug, art/whiteboard); upgrade Office 101 reception desk & Conference 109 (5-star executive armchairs, conference props, true hollowed 3D stainless sink basin + cabinet doors/pulls + coffee brewer on SW refreshment counter); upgrade Necropsy tables to articulated stainless pedestals/plumbing + instrument cart/scrub sink/floor drain/wall cabinets; add chrome door pulls, sash handles/glass frames, airflow gauges & internal glassware to all fume hoods; use rolling 5-star lab stools/chairs in labs; stock lab islands with slide trays, reagent bottles, pipettes & recessed lab sinks; add digital -80C readouts/latches/louvers to upright freezers; and vary framed veterinary signage/charts.",
        },
        {
            "id": "R01-F07",
            "severity": "major",
            "scope": "technical",
            "location": "6 Mesh Objects: VPTH_Exterior_Glazing (420), VPTH_Roofs_And_Corridor_Slabs (144), VPTH_L1_Structure_And_Stairs (112), VPTH_L1_Furnishings_And_Labs (20), VPTH_L2_Furnishings_And_Labs (12), VPTH_Exterior_Limestone_And_Trim (4)",
            "summary": "Independent Blender 5.3.1 mesh audit detected 712 non-manifold edges (181 open/non-manifold shells out of 5,091 islands), violating the zero non-manifold edges watertight geometry standard.",
            "required_fix": "Give all glazing panes, roof planes, slabs, trim, and furnishing pieces closed watertight manifold thickness so non_manifold_edges == 0 across all meshes while preserving 0/0/0 SAT 4/6 mm, 0 inverted closed shells, 0 BFS floating >18 mm, 0 blocked glazing, and 0 sky leaks.",
        },
    ]

    # Note: '//textures/...' is Blender's valid portable relative path prefix; verify 0 actual host/abs paths
    actual_host_paths = [
        p for p in insp["host_or_abs_image_paths"]
        if not p["path"].startswith("//")
    ]

    gates = {
        "sha256_verified": insp["sha256"] == "4663c47993e45961df2f452ee185795cbbe88d15a16ce60a46cb36380edcda19",
        "scene_collection_root_ok": (
            insp["scenes"] == [f"Building_{ASSET_ID}"]
            and insp["collections"] == [f"Asset_{ASSET_ID}"]
            and insp["root_present"]
            and len(insp["unparented_objects"]) == 0
        ),
        "zero_stray_datablocks": (
            insp["cameras_count"] == 0
            and insp["fonts_count"] == 0
            and insp["curves_count"] == 0
            and insp["libraries_count"] == 0
        ),
        "min_z_non_negative": insp["bounds_min"][2] >= 0.0,
        "portable_packed_textures": (
            insp["packed_images_count"] == 10
            and len(insp["unpacked_images"]) == 0
            and len(actual_host_paths) == 0
            and len(insp["non_portable_packed_filepaths"]) == 0
        ),
        "zero_flat_or_bad_shaders": (
            len(insp["flat_2node_materials"]) == 0
            and len(insp["obj_coord_tex_brick"]) == 0
            and len(insp["wave_wood_shaders"]) == 0
        ),
        "zero_visible_area_lights": len(insp["visible_lights"]) == 0,
        "zero_sat_4mm": all(v == 0 for v in insp["sat_4mm"].values()),
        "zero_sat_6mm": all(v == 0 for v in insp["sat_6mm"].values()),
        "zero_non_manifold_edges": insp["non_manifold_edges"] == 0,
        "zero_inverted_closed_shells": insp["inverted_closed_shells"] == 0,
        "zero_floating_gt_18mm": insp["floating_gt_18mm_count"] == 0,
        "zero_blocked_glazing": (
            insp["blocked_glazing_structural"] == 0
            and insp["blocked_glazing_furniture"] == 0
        ),
        "zero_sky_leaks": insp["sky_leaks_count"] == 0,
        "zero_mirrored_sign_uvs": len(insp["mirrored_sign_uvs"]) == 0,
        "zero_visual_collisions_or_hazards": False,
        "exterior_10_of_10": exterior_score == 10.0,
        "interior_10_of_10": interior_score == 10.0,
    }

    accepted = bool(
        exterior_score == 10.0
        and interior_score == 10.0
        and all(gates.values())
        and len(findings) == 0
    )

    result = {
        "building_id": ASSET_ID,
        "revision": "revision_r01",
        "review": "review_r01",
        "asset_path": f"modular/buildings/{ASSET_ID}.blend",
        "asset_sha256": insp["sha256"],
        "asset_size_bytes": insp["size_bytes"],
        "reviewer": "verifier-1 (Independent Visual Reviewer #1, Gemini)",
        "reviewed_at": datetime.now(timezone.utc).isoformat(),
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
            "primary_sources_reviewed": [
                "S01_ortho_2023_z20_leafoff.jpg",
                "S02_gis_footprint_m1_m4_decomposition.jpg",
                "S03_lidar_2018_dsm_and_roof_sections.jpg",
                "S04_ortho_2013_igio_3in_offnadir.jpg",
                "S05_purdue_bep_2026_floor1_cad_plan.jpg",
                "S06_purdue_bep_2026_campus_context_map.jpg",
                "S07_events_purdue_ne_facade_closeup.jpg",
                "S08_cpb_west_facade_and_south_wing.jpg",
                "S09_wayback_2007_ne_corner_and_se_tower.jpg",
                "S10_earchives_pbuildings_801_1916_ne.jpg",
                "S11_earchives_pbuildings_2111_north_aerial.jpg",
                "S12_earchives_799_800_east_corridor_and_tower.jpg",
                "S13_earchives_2088_1978_south_gable_aerial.jpg",
                "S14_cpb_classroom_112_interior_presence.jpg",
            ],
            "research_dossier": f"research/second_pass/buildings/{ASSET_ID}/interior_layout.md",
            "independent_audit_report": f"audit/{ASSET_ID}/second_pass/review_r01/inspection_report.json",
            "mesh_stats": {
                "mesh_objects": len(insp["mesh_objects"]),
                "verts": insp["total_verts"],
                "polys": insp["total_polys"],
                "tris": insp["total_tris"],
                "islands_total": insp["islands_total"],
                "closed_islands": insp["closed_islands"],
                "non_manifold_edges": insp["non_manifold_edges"],
                "non_manifold_by_obj": insp["non_manifold_by_obj"],
                "sat_4mm": insp["sat_4mm"],
                "sat_6mm": insp["sat_6mm"],
                "floating_gt_18mm": insp["floating_gt_18mm_count"],
                "inverted_closed_shells": insp["inverted_closed_shells"],
                "sky_leaks": insp["sky_leaks_count"],
            },
        },
        "reviewed_views": [
            "revision_r01/renders_exterior/ext_01_ne_hero_s07.png",
            "revision_r01/renders_exterior/ext_02_west_panorama_s08.png",
            "revision_r01/renders_exterior/ext_03_north_harrison_portal_s10.png",
            "revision_r01/renders_exterior/ext_04_se_curved_corridor_s12.png",
            "revision_r01/renders_exterior/ext_05_south_m2_gable_s13.png",
            "revision_r01/renders_exterior/ext_06_nw_oblique_s11.png",
            "revision_r01/renders_exterior/ext_07_aerial_nadir_s01.png",
            "revision_r01/renders_exterior/ext_08_east_m4_vestibule_shed.png",
            "revision_r01/renders_interior/int_01_f01_classroom_112_s14.png",
            "revision_r01/renders_interior/int_02_f01_north_lobby_corridor.png",
            "revision_r01/renders_interior/int_03_f01_cpb_office_101.png",
            "revision_r01/renders_interior/int_04_f01_conference_109.png",
            "revision_r01/renders_interior/int_05_f01_restroom_105_frosted.png",
            "revision_r01/renders_interior/int_06_m2_necropsy_lab_122.png",
            "revision_r01/renders_interior/int_07_m2_histopathology_lab_121.png",
            "revision_r01/renders_interior/int_08_m4_curved_corridor.png",
            "revision_r01/renders_interior/int_09_f02_microscopy_lab_212.png",
            "revision_r01/renders_interior/int_10_f02_molecular_core_205.png",
            "revision_r01/renders_interior/int_11_f02_east_stair_1s02.png",
            "revision_r01/renders_interior/int_12_f02_balconette_alcove.png",
            "revision_r01/renders_interior/cut_01_f01_plan.png",
            "revision_r01/renders_interior/cut_02_f02_plan.png",
            "review_r01/renders/r01_v_ext_01_north_portal_dormers.png",
            "review_r01/renders/r01_v_ext_02_m2_west_arches_chimney.png",
            "review_r01/renders/r01_v_ext_03_m3a_m3b_m4b_east.png",
            "review_r01/renders/r01_v_int_01_restroom_105_stalls.png",
            "review_r01/renders/r01_v_int_02_stair_1s01_flights.png",
            "review_r01/renders/r01_v_int_03_m2_1h04_south_loft.png",
            "review_r01/renders/r01_v_int_04_f02_office_201.png",
        ],
        "findings": findings,
        "uncertainties": [
            "Floor 2 room partitioning is inferred logically from S05 Floor 1 structural bays and Purdue CPB directory records since only the Floor 1 BEP CAD plan (S05) is publicly archived.",
            "Exact interior appearance of the M2 South upper archive loft behind the 2 gable windows is not photographed; a cleanly lit, truss-and-shelving attic archive meets full architectural fidelity.",
        ],
    }

    out_path = REV_DIR / "result.json"
    out_path.write_text(json.dumps(result, indent=2) + "\n")
    print(f"WROTE {out_path} | ext={exterior_score}/10 int={interior_score}/10 overall={overall_score}/10 accepted={accepted}")


if __name__ == "__main__":
    main()
