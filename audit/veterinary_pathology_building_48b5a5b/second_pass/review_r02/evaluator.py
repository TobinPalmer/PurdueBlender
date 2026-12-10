"""
Independent Second-Pass Visual Reviewer #1 (verifier-1) Evaluator Script
R142 Veterinary Pathology Building (VPTH, 725 Harrison Street) — review_r02
Generates audit/veterinary_pathology_building_48b5a5b/second_pass/review_r02/result.json
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

ASSET_ID = "veterinary_pathology_building_48b5a5b"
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
        "sha256_verified": insp["sha256"] == "fac177dcfe60e9a6fd0599c4026c3774c3b942648f3d836a9575e12692bae147",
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
            insp["packed_images_count"] == 12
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
        "zero_blocked_glazing": (
            insp["blocked_glazing_structural"] == 0
            and insp["blocked_glazing_furniture"] == 0
        ),
        "zero_sky_leaks": insp["sky_leaks_count"] == 0,
        "zero_mirrored_sign_uvs": len(insp["mirrored_sign_uvs"]) == 0,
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
            "R01-F05",
            "R01-F06",
            "R01-F07",
        ],
        "recommended_gallery_renders": [
            "audit/veterinary_pathology_building_48b5a5b/second_pass/revision_r02/renders_exterior/ext_01_ne_hero_s07.png",
            "audit/veterinary_pathology_building_48b5a5b/second_pass/revision_r02/renders_exterior/ext_02_west_panorama_s08.png",
            "audit/veterinary_pathology_building_48b5a5b/second_pass/revision_r02/renders_exterior/ext_03_north_harrison_portal_s10.png",
            "audit/veterinary_pathology_building_48b5a5b/second_pass/revision_r02/renders_exterior/ext_04_se_curved_corridor_s12.png",
            "audit/veterinary_pathology_building_48b5a5b/second_pass/revision_r02/renders_exterior/ext_06_nw_oblique_s11.png",
            "audit/veterinary_pathology_building_48b5a5b/second_pass/revision_r02/renders_exterior/ext_08_east_m4_vestibule_shed.png",
            "audit/veterinary_pathology_building_48b5a5b/second_pass/revision_r02/renders_interior/int_01_f01_classroom_112_s14.png",
            "audit/veterinary_pathology_building_48b5a5b/second_pass/revision_r02/renders_interior/int_06_m2_necropsy_lab_122.png",
            "audit/veterinary_pathology_building_48b5a5b/second_pass/revision_r02/renders_interior/int_07_m2_histopathology_lab_121.png",
            "audit/veterinary_pathology_building_48b5a5b/second_pass/revision_r02/renders_interior/int_15_f02_office_201.png",
            "audit/veterinary_pathology_building_48b5a5b/second_pass/revision_r02/renders_interior/cut_01_f01_plan.png",
            "audit/veterinary_pathology_building_48b5a5b/second_pass/revision_r02/renders_interior/cut_02_f02_plan.png",
        ],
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
            "independent_audit_report": f"audit/{ASSET_ID}/second_pass/review_r02/inspection_report.json",
            "mesh_stats": {
                "mesh_objects": len(insp["mesh_objects"]),
                "verts": insp["total_verts"],
                "polys": insp["total_polys"],
                "tris": insp["total_tris"],
                "islands_total": insp["islands_total"],
                "closed_islands": insp["closed_islands"],
                "non_manifold_edges": insp["non_manifold_edges"],
                "inverted_closed_shells": insp["inverted_closed_shells"],
                "sat_4mm": insp["sat_4mm"],
                "sat_6mm": insp["sat_6mm"],
                "floating_gt_18mm": insp["floating_gt_18mm_count"],
                "floating_gt_25mm": insp["floating_gt_25mm_count"],
                "blocked_glazing_structural": insp["blocked_glazing_structural"],
                "blocked_glazing_furniture": insp["blocked_glazing_furniture"],
                "frosted_glass_faces": insp["frosted_glass_faces"],
                "sky_leaks": insp["sky_leaks_count"],
            },
        },
        "reviewed_views": [
            "revision_r02/renders_exterior/ext_01_ne_hero_s07.png",
            "revision_r02/renders_exterior/ext_02_west_panorama_s08.png",
            "revision_r02/renders_exterior/ext_03_north_harrison_portal_s10.png",
            "revision_r02/renders_exterior/ext_04_se_curved_corridor_s12.png",
            "revision_r02/renders_exterior/ext_05_south_m2_gable_s13.png",
            "revision_r02/renders_exterior/ext_06_nw_oblique_s11.png",
            "revision_r02/renders_exterior/ext_08_east_m4_vestibule_shed.png",
            "revision_r02/renders_exterior/ext_09_m2_west_blind_arches_s08.png",
            "revision_r02/renders_interior/int_01_f01_classroom_112_s14.png",
            "revision_r02/renders_interior/int_02_f01_north_lobby_corridor.png",
            "revision_r02/renders_interior/int_03_f01_cpb_office_101.png",
            "revision_r02/renders_interior/int_04_f01_conference_109.png",
            "revision_r02/renders_interior/int_05_f01_restroom_105_frosted.png",
            "revision_r02/renders_interior/int_06_m2_necropsy_lab_122.png",
            "revision_r02/renders_interior/int_07_m2_histopathology_lab_121.png",
            "revision_r02/renders_interior/int_09_f02_microscopy_lab_212.png",
            "revision_r02/renders_interior/int_10_f02_molecular_core_205.png",
            "revision_r02/renders_interior/int_11_f02_east_stair_1s02.png",
            "revision_r02/renders_interior/int_13_f01_west_stair_1s01.png",
            "revision_r02/renders_interior/int_14_m2_1h04_south_guardrail.png",
            "revision_r02/renders_interior/int_15_f02_office_201.png",
            "revision_r02/renders_interior/int_16_f01_restroom_105_ajar_stall.png",
            "revision_r02/renders_interior/cut_01_f01_plan.png",
            "revision_r02/renders_interior/cut_02_f02_plan.png",
            "review_r02/renders/r02_v_ext_01_north_portal_dormers.png",
            "review_r02/renders/r02_v_ext_02_m2_west_arches_flue.png",
            "review_r02/renders/r02_v_ext_03_m3a_m3b_m4b_east.png",
            "review_r02/renders/r02_v_int_01_stair_1s01_fixed.png",
            "review_r02/renders/r02_v_int_02_1h04_south_guardrail.png",
            "review_r02/renders/r02_v_int_03_restroom_105_ajar_stall.png",
            "review_r02/renders/r02_v_int_04_f02_office_201_furnished.png",
        ],
        "findings": findings,
        "uncertainties": [],
    }

    out_path = REV_DIR / "result.json"
    out_path.write_text(json.dumps(result, indent=2) + "\n")
    print(f"WROTE {out_path} | ext={exterior_score}/10 int={interior_score}/10 overall={overall_score}/10 accepted={accepted}")


if __name__ == "__main__":
    main()
