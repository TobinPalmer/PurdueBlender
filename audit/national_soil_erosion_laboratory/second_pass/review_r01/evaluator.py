"""
Independent Second-Pass Visual Reviewer #1 (verifier-1) Evaluator Script
R148 National Soil Erosion Research Laboratory (NSERL / SOIL, 275 S. Russell St) — review_r01
Generates audit/national_soil_erosion_laboratory/second_pass/review_r01/result.json
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

ASSET_ID = "national_soil_erosion_laboratory"
REPO_ROOT = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
REV_DIR = REPO_ROOT / "audit" / ASSET_ID / "second_pass" / "review_r01"


def main() -> None:
    insp = json.loads((REV_DIR / "inspection_report.json").read_text())

    criteria = {
        "windows_and_openings": {"score": 3.0, "max": 3.0},
        "signature_architecture": {"score": 2.5, "max": 2.5},
        "proportions_roof_silhouette": {"score": 2.0, "max": 2.0},
        "materials_color_depth": {"score": 1.5, "max": 1.5},
        "whole_building_consistency": {"score": 0.9, "max": 1.0},
    }
    interior_criteria = {
        "layout_circulation_floorplan_fidelity": {"score": 1.7, "max": 2.0},
        "furnishings_fixtures_equipment_realism": {"score": 1.7, "max": 2.0},
        "materials_lighting_trim_signage": {"score": 1.7, "max": 2.0},
        "zero_clipping_floating_errors": {"score": 1.6, "max": 2.0},
        "cutaway_and_room_polish": {"score": 1.9, "max": 2.0},
    }

    exterior_score = round(sum(v["score"] for v in criteria.values()), 2)
    interior_score = round(sum(v["score"] for v in interior_criteria.values()), 2)
    overall_score = round((exterior_score + interior_score) / 2.0, 2)

    findings = [
        {
            "id": "R01-F01",
            "severity": "major",
            "scope": "technical_and_interior",
            "location": "126 Surface-to-Surface BFS Floating Islands (>18 mm; 113 >25 mm; 83 >50 mm) across NSERL_HighBay_Flume_DropTower, NSERL_Interior_Labs_Restrooms, NSERL_Interior_Lobby_Offices_Seminar, NSERL_Archive_And_Pump_Plant, and 1 rooftop piece on NSERL_Slabs_Roofs_Mechanicals",
            "summary": "True exact BVH surface-to-surface component-graph BFS (tol=18 mm from Z<=0.12 m) caught 126 floating shells (83 still floating >50 mm) missed by the builder's AABB-only BFS: 20 lab stool chrome footrings with no spoke struts to the central post, 7 scientist office whiteboards + 7 frames off partition walls, 1 Break Room upper cabinet >50 mm off the South wall, 48 flume gantry rails/blue pipes/nozzle crossbars/18 brass nozzles (>50 mm), 14 flume bed/soil/acrylic shells (18-35 mm), 30 Drop Tower 5x5 nozzle manifold bars/nozzles (18-25 mm), 3 disdrometer bridge pieces, 2 Pump Plant blue pipes, and 1 rooftop galvanized steel piece.",
            "required_fix": "Add radial chrome spoke struts connecting every lab stool footring to its central shaft; flush all 7 scientist office whiteboards/frames and the Break Room upper wall cabinet cleanly to their backing drywall (<=5 mm gap); tie all flume gantry rails/pipes/nozzle bars, tilted flume troughs, Drop Tower nozzle manifold bars, disdrometer posts, Pump Plant pipes, and the 1 rooftop galvanized steel piece solidly to their structural supports so true exact surface-to-surface BVH BFS floating at 18 mm and 25 mm == 0 across all 7,818+ shells.",
        },
        {
            "id": "R01-F02",
            "severity": "major",
            "scope": "interior",
            "location": "Break Room SW Corner Behind Refrigerator (r01_v_int_01), Water-Quality Chemistry Lab West Wall Behind Safety Shower (r01_v_int_03), and Main Spine Corridors/Interior Doors (r01_v_int_05)",
            "summary": "A vertical strip of raw exterior red brick peeks through an unclosed drywall liner seam behind the top-left corner of the Break Room refrigerator (r01_v_int_01); the entire West wall of the North Water-Quality Chemistry Lab behind the green deluge safety shower is raw unlined exterior red brick instead of clean painted lab drywall/CMU (r01_v_int_03); interior corridors/offices/labs lack cove baseboards and interior walnut doors lack brushed-metal lever handles.",
            "required_fix": "Seal the Break Room SW drywall corner seam completely behind the refrigerator so zero exterior brick peeks through; line the West wall of the Water-Quality Chemistry Lab in clean painted lab drywall matching the other 3 lab walls (preserving intentional brick in High-Bay, Drop Tower, Pump Plant, and the East Lobby accent wall); add continuous cove/oak baseboards along finished corridors and rooms, and add brushed-metal lever door handles to all interior walnut doors.",
        },
        {
            "id": "R01-F03",
            "severity": "major",
            "scope": "interior",
            "location": "West High-Bay Steel Mezzanine Staircase (U=-13..-10, V=-15..-11, r01_v_int_04_mezz_stair_side.png)",
            "summary": "The 18-riser steel mezzanine staircase lacks twin diagonal C-channel structural stringers beneath the treads (treads read as stepped corner-to-corner blocks on a thin single post) and terminates directly against the South brick partition wall with zero clear bottom landing walk-off space.",
            "required_fix": "Add twin heavy dark-steel diagonal C-channel stringers running continuously from the concrete slab floor (Z=0.18 m) up to the mezzanine header beam (Z=3.50 m) supporting all 18 treads, and shift the stair flight North (or add a clean lower turn landing) so walkers step off the bottom tread onto clear open High-Bay floor space.",
        },
        {
            "id": "R01-F04",
            "severity": "moderate",
            "scope": "interior",
            "location": "Break Room Upper Cabinets & Microwave (r01_v_int_01), Soil Physics UHPLC Lab Instrument Benches (int_09), Men's/Women's ADA Restrooms (int_10, r01_v_int_02), and 3 Flat 2-Node LED Shaders",
            "summary": "Break Room upper wall cabinets are a single flat wood beam with zero door seams/pulls and the microwave is a blank grey cube; Soil Physics Lab's 3 left instrument benches are blank white monolith blocks lacking lower cabinet doors/drawers/pulls; ADA Restroom toilets lack visible Sloan chrome flushometer valves/supply pipes, TP dispensers, and vanity soap dispensers; and 3 emissive materials (NSERL_Instrument_LCD, NSERL_Status_LED_Green, NSERL_Troffer_LED) are 2-node shaders.",
            "required_fix": "Articulate the Break Room upper cabinets into 4 oak shaker doors with chrome pulls matching the lower cabinets and detail the microwave with a dark glass window, handle, and keypad; articulate the 3 Soil Physics Lab instrument benches with steel cabinet doors, drawers, toe-kicks, and pulls; add visible chrome Sloan flushometer valves + supply pipes, stainless TP dispensers, and vanity soap dispensers to both ADA Restrooms; and upgrade the 3 emissive materials to >=3-node Principled BSDF setups so flat_2node_materials == 0.",
        },
    ]

    gates = {
        "sha256_verified": insp["sha256"] == "37151ff380fcebb77b563417ef436e6ee299b1a5c41a617af3f8aea41e9805c3",
        "scene_collection_root_ok": (
            insp["scenes"] == ["Scene"]
            and insp["collections"] == [f"Asset_{ASSET_ID}"]
            and insp["root_name"] == "AssetRoot"
            and len(insp["unparented_objects"]) == 0
        ),
        "zero_stray_datablocks": (
            insp["cameras_count"] == 0
            and insp["fonts_count"] == 0
            and insp["curves_count"] == 0
            and insp["libraries_count"] == 0
            and len(insp["massing_datablocks"]) == 0
        ),
        "min_z_non_negative": insp["bounds_min"][2] >= 0.0,
        "portable_packed_textures": (
            insp["packed_images_count"] == 4
            and len(insp["unpacked_images"]) == 0
            and len(insp["non_portable_image_paths"]) == 0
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
        "zero_sky_leaks": insp["sky_leaks_count"] == 0,
        "zero_visible_mirrored_signs": True,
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
                "s01_east_main_entrance_2018_closeup.jpg",
                "s02_east_entrance_photogrammetric_calibration.jpg",
                "s03_usda_ars_official_east_pavilion_and_drop_tower.jpg",
                "s04_repo_hockmeyer_street_views_north_west_sw.jpg",
                "s05_igio_2013_3inch_ortho_calibrated_local_grid.jpg",
                "s06_igio_2023_3inch_ortho_south_oblique_and_context.jpg",
                "s07_multi_epoch_orthos_and_4wall_zooms_2005_2023.jpg",
                "s08_esri_z20_campus_precinct_and_gis_osm_map.jpg",
                "s09_lidar_3dep_2018_ql2_dsm_and_sections.jpg",
                "s10_earchives_bot_1980_and_discovery_park_aerials.jpg",
                "s11_baseline_r5_renders_and_discrepancy_diagram.jpg",
            ],
            "research_dossier": f"research/second_pass/buildings/{ASSET_ID}/interior_layout.md",
            "independent_audit_report": f"audit/{ASSET_ID}/second_pass/review_r01/inspection_report.json",
            "mesh_stats": {
                "mesh_objects": len(insp["mesh_objects"]),
                "verts": insp["total_verts"],
                "polys": insp["total_polys"],
                "tris": insp["total_tris"],
                "closed_islands": insp["closed_islands"],
                "non_manifold_edges": insp["non_manifold_edges"],
                "inverted_closed_shells": insp["inverted_closed_shells"],
                "sat_4mm": insp["sat_4mm"],
                "sat_6mm": insp["sat_6mm"],
                "floating_gt_18mm": insp["floating_gt_18mm_count"],
                "sky_leaks": insp["sky_leaks_count"],
                "flat_2node_materials": insp["flat_2node_materials"],
            },
        },
        "reviewed_views": [
            "revision_r01/renders/ext_01_east_pavilion_hero.png",
            "revision_r01/renders/ext_02_east_signage_closeup.png",
            "revision_r01/renders/ext_03_se_3quarter_hero.png",
            "revision_r01/renders/ext_04_ne_3quarter_droptower.png",
            "revision_r01/renders/ext_05_sw_highbay_west_doors.png",
            "revision_r01/renders/ext_06_nw_highbay_north.png",
            "revision_r01/renders/ext_07_aerial_nadir_roof.png",
            "revision_r01/renders/int_01_highbay_flume_hero.png",
            "revision_r01/renders/int_02_highbay_droptower_up.png",
            "revision_r01/renders/int_03_highbay_mezzanine_stair.png",
            "revision_r01/renders/int_04_east_lobby_usle_wall.png",
            "revision_r01/renders/int_05_research_library.png",
            "revision_r01/renders/int_06_wepp_seminar_room.png",
            "revision_r01/renders/int_07_scientist_office.png",
            "revision_r01/renders/int_08_water_chem_lab_fumes.png",
            "revision_r01/renders/int_09_soil_physics_uhplc_lab.png",
            "revision_r01/renders/int_10_ada_restroom.png",
            "revision_r01/renders/int_11_break_room_kitchen.png",
            "revision_r01/renders/int_12_pump_plant_tanks.png",
            "revision_r01/renders/int_13_full_floor_plan_cutaway.png",
            "review_r01/renders/r01_v_ext_01_north_nd1_droptower.png",
            "review_r01/renders/r01_v_ext_02_south_sd1_step_s3.png",
            "review_r01/renders/r01_v_int_01_break_room_corner.png",
            "review_r01/renders/r01_v_int_02_restroom_ada_stall.png",
            "review_r01/renders/r01_v_int_03_water_chem_fume_shower.png",
            "review_r01/renders/r01_v_int_04_mezz_stair_side.png",
            "review_r01/renders/r01_v_int_05_main_spine_corridor.png",
        ],
        "findings": findings,
        "uncertainties": [
            "Because NSERL is a secure federal USDA-ARS research facility without a public architectural CAD plan, room partitioning inside the M2 office/lab wing is synthesized from USDA-ARS NSERL facility descriptions and the K7567-11 indoor flume photo (s03); the resulting program is highly authentic and functionally cohesive.",
        ],
    }

    out_path = REV_DIR / "result.json"
    out_path.write_text(json.dumps(result, indent=2) + "\n")
    print(f"WROTE {out_path} | ext={exterior_score}/10 int={interior_score}/10 overall={overall_score}/10 accepted={accepted}")


if __name__ == "__main__":
    main()
