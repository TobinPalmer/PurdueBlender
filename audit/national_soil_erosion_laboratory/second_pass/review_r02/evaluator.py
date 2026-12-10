"""
Independent Second-Pass Visual Reviewer #1 (verifier-1) Evaluator Script
R148 National Soil Erosion Research Laboratory (NSERL / SOIL, 275 S. Russell St) — review_r02
Generates audit/national_soil_erosion_laboratory/second_pass/review_r02/result.json
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

ASSET_ID = "national_soil_erosion_laboratory"
REPO_ROOT = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
REV_DIR = REPO_ROOT / "audit" / ASSET_ID / "second_pass" / "review_r02"


def main() -> None:
    insp = json.loads((REV_DIR / "inspection_report.json").read_text())

    criteria = {
        "windows_and_openings": {"score": 3.0, "max": 3.0},
        "signature_architecture": {"score": 2.5, "max": 2.5},
        "proportions_roof_silhouette": {"score": 2.0, "max": 2.0},
        "materials_color_depth": {"score": 1.5, "max": 1.5},
        "whole_building_consistency": {"score": 1.0, "max": 1.0},
    }
    interior_criteria = {
        "layout_circulation_floorplan_fidelity": {"score": 2.0, "max": 2.0},
        "furnishings_fixtures_equipment_realism": {"score": 2.0, "max": 2.0},
        "materials_lighting_trim_signage": {"score": 2.0, "max": 2.0},
        "zero_clipping_floating_errors": {"score": 2.0, "max": 2.0},
        "cutaway_and_room_polish": {"score": 2.0, "max": 2.0},
    }

    exterior_score = round(sum(v["score"] for v in criteria.values()), 2)
    interior_score = round(sum(v["score"] for v in interior_criteria.values()), 2)
    overall_score = round((exterior_score + interior_score) / 2.0, 2)

    findings: list[dict] = []

    gates = {
        "sha256_verified": insp["sha256"] == "ac46ea3c5781ef34386670dee5acb50ff78cfe69d8d68544eb3670db3e1950dc",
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
        "zero_floating_gt_25mm": insp["floating_gt_25mm_count"] == 0,
        "zero_sky_leaks": insp["sky_leaks_count"] == 0,
        "zero_mirrored_image_uvs": insp["mirrored_img_uvs_count"] == 0,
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
        "revision": "revision_r02",
        "review": "review_r02",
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
        "resolved_prior_findings": [
            "R01-F01",
            "R01-F02",
            "R01-F03",
            "R01-F04",
        ],
        "recommended_gallery_renders": [
            "audit/national_soil_erosion_laboratory/second_pass/revision_r02/renders/ext_01_east_pavilion_hero.png",
            "audit/national_soil_erosion_laboratory/second_pass/revision_r02/renders/ext_02_east_signage_closeup.png",
            "audit/national_soil_erosion_laboratory/second_pass/revision_r02/renders/ext_03_se_3quarter_hero.png",
            "audit/national_soil_erosion_laboratory/second_pass/revision_r02/renders/ext_05_sw_highbay_west_doors.png",
            "audit/national_soil_erosion_laboratory/second_pass/revision_r02/renders/ext_07_aerial_nadir_roof.png",
            "audit/national_soil_erosion_laboratory/second_pass/revision_r02/renders/int_01_highbay_flume_hero.png",
            "audit/national_soil_erosion_laboratory/second_pass/revision_r02/renders/int_02_highbay_droptower_up.png",
            "audit/national_soil_erosion_laboratory/second_pass/revision_r02/renders/int_03_highbay_mezzanine_stair.png",
            "audit/national_soil_erosion_laboratory/second_pass/revision_r02/renders/int_04_east_lobby_usle_wall.png",
            "audit/national_soil_erosion_laboratory/second_pass/revision_r02/renders/int_08_water_chem_lab_fumes.png",
            "audit/national_soil_erosion_laboratory/second_pass/revision_r02/renders/int_11_break_room_kitchen.png",
            "audit/national_soil_erosion_laboratory/second_pass/revision_r02/renders/int_13_full_floor_plan_cutaway.png",
        ],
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
            "independent_audit_report": f"audit/{ASSET_ID}/second_pass/review_r02/inspection_report.json",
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
                "floating_gt_25mm": insp["floating_gt_25mm_count"],
                "mirrored_img_uvs": insp["mirrored_img_uvs_count"],
                "sky_leaks": insp["sky_leaks_count"],
                "flat_2node_materials": insp["flat_2node_materials"],
            },
        },
        "reviewed_views": [
            "revision_r02/renders/ext_01_east_pavilion_hero.png",
            "revision_r02/renders/ext_02_east_signage_closeup.png",
            "revision_r02/renders/ext_07_aerial_nadir_roof.png",
            "revision_r02/renders/int_03_highbay_mezzanine_stair.png",
            "revision_r02/renders/int_09_soil_physics_uhplc_lab.png",
            "revision_r02/renders/int_10_ada_restroom.png",
            "revision_r02/renders/int_11_break_room_kitchen.png",
            "revision_r02/renders/int_13_full_floor_plan_cutaway.png",
            "revision_r02/renders/probe_01_break_room_fixed.png",
            "revision_r02/renders/probe_02_water_chem_shower_fixed.png",
            "revision_r02/renders/probe_03_mezz_stair_stringers.png",
            "revision_r02/renders/probe_04_ada_toilet_flushometer.png",
            "revision_r02/renders/probe_05_main_spine_corridor.png",
            "review_r02/renders/r02_v_ext_01_east_signage_check.png",
            "review_r02/renders/r02_v_int_01_break_room_fixed.png",
            "review_r02/renders/r02_v_int_02_water_chem_wall_stools.png",
            "review_r02/renders/r02_v_int_03_mezz_stair_stringers.png",
            "review_r02/renders/r02_v_int_04_ada_restroom_flushometer.png",
            "review_r02/renders/r02_v_int_05_soil_physics_benches.png",
        ],
        "findings": findings,
        "uncertainties": [],
    }

    out_path = REV_DIR / "result.json"
    out_path.write_text(json.dumps(result, indent=2) + "\n")
    print(f"WROTE {out_path} | ext={exterior_score}/10 int={interior_score}/10 overall={overall_score}/10 accepted={accepted}")


if __name__ == "__main__":
    main()
