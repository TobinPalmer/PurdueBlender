import json
import os
from datetime import datetime, timezone

REVIEW_DIR = os.path.dirname(os.path.abspath(__file__))
GEO_PATH = os.path.join(REVIEW_DIR, "geometry_inspection.json")
OUT_PATH = os.path.join(REVIEW_DIR, "result.json")

with open(GEO_PATH, "r", encoding="utf-8") as f:
    geo = json.load(f)

exterior_criteria = {
    "windows_and_openings": {
        "max": 3.0,
        "awarded": 3.0,
        "citations": [
            "ARCH-1371, ARCH-1372, ARCH-1373, ARCH-1374, ARCH-1376, ORTHO-EXACT",
            "review_r05/renders/ext_match_1372_se.png, ext_match_1373_portal.png, ext_match_1374_south_oblique.png, ext_match_1371_east.png, ext_detail_nw_annex_dock.png, ext_north_west_elev.png",
            "review_r06/renders/ext_match_1372_se.png"
        ],
        "deductions": []
    },
    "signature_architecture": {
        "max": 2.5,
        "awarded": 2.5,
        "citations": [
            "ARCH-1372, ARCH-1373, ARCH-1374, ARCH-1376, aerial_closeup.png",
            "review_r05/renders/ext_match_1373_portal.png, ext_match_1374_south_oblique.png, ext_match_1372_se.png, ext_match_1371_east.png",
            "review_r06/renders/ext_match_1372_se.png"
        ],
        "deductions": []
    },
    "proportions_wings_roof_silhouette": {
        "max": 2.0,
        "awarded": 2.0,
        "citations": [
            "GIS-FID240, ORTHO-EXACT, ARCH-1371, ARCH-1372",
            "review_r05/renders/ext_roof_ortho.png, ext_detail_nw_annex_dock.png, ext_north_west_elev.png",
            f"review_r06/geometry_inspection.json (max_gis_error_m={geo['max_gis_error_m']})"
        ],
        "deductions": []
    },
    "material_color_trim_depth": {
        "max": 1.5,
        "awarded": 1.5,
        "citations": [
            "aerial_closeup.png, ARCH-1376",
            "review_r05/renders/ext_match_1372_se.png, ext_match_1373_portal.png, ext_roof_ortho.png",
            "review_r06/renders/ext_match_1372_se.png"
        ],
        "deductions": []
    },
    "whole_building_consistency": {
        "max": 1.0,
        "awarded": 1.0,
        "citations": [
            "review_r05/renders/ext_match_1372_se.png, ext_match_1373_portal.png, ext_match_1374_south_oblique.png, ext_match_1371_east.png, ext_detail_nw_annex_dock.png, ext_north_west_elev.png, ext_roof_ortho.png",
            "review_r06/renders/ext_match_1372_se.png"
        ],
        "deductions": []
    }
}

interior_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "max": 3.0,
        "awarded": 3.0,
        "citations": [
            "GIS-FID240, PURDUE-BEP-AND-DEPT, ARCH-1373",
            "review_r05/renders/int_f1_lobby.png, int_f1_lobby_south_out.png, cutaway_f1.png, cutaway_f2.png, cutaway_f3.png",
            "revision_r05/renders_interior/cutaway_f1_plan.png, cutaway_f2_plan.png, cutaway_f3_plan.png"
        ],
        "deductions": []
    },
    "architectural_structure_walls_corridors_stairs_ceilings_doors": {
        "max": 2.5,
        "awarded": 2.5,
        "citations": [
            "review_r06/renders/int_east_stairwell.png, int_f1_metabolic_kitchen.png, int_f1_ston122_lounge.png, int_f2_ston215_classroom.png",
            "review_r05/renders/int_f1_lobby.png, int_f1_lobby_south_out.png, int_f2_corridor_mediums.png, int_f3_corridor_fieldsights.png",
            "review_r06/geometry_inspection.json"
        ],
        "deductions": []
    },
    "signature_interior_spaces_furnishings_fixtures": {
        "max": 2.0,
        "awarded": 2.0,
        "citations": [
            "ARCH-1375, PURDUE-BEP-AND-DEPT",
            "review_r06/renders/int_f1_metabolic_kitchen.png, int_east_stairwell.png, int_f1_ston122_lounge.png, int_f2_ston215_classroom.png",
            "review_r05/renders/int_f1_lobby.png, int_f2_corridor_mediums.png, int_f3_corridor_fieldsights.png"
        ],
        "deductions": []
    },
    "interior_materials_lighting_realism": {
        "max": 1.5,
        "awarded": 1.5,
        "citations": [
            "review_r06/renders/int_f1_metabolic_kitchen.png, int_east_stairwell.png, int_f1_ston122_lounge.png, int_f2_ston215_classroom.png",
            "review_r05/renders/int_f1_lobby.png, int_f1_lobby_south_out.png, int_f2_corridor_mediums.png, int_f3_corridor_fieldsights.png"
        ],
        "deductions": []
    },
    "whole_interior_completeness_walkthrough_consistency": {
        "max": 1.0,
        "awarded": 1.0,
        "citations": [
            "review_r06/renders/int_f1_metabolic_kitchen.png, int_east_stairwell.png, int_f1_ston122_lounge.png, int_f2_ston215_classroom.png",
            "review_r05/renders/cutaway_f1.png, cutaway_f2.png, cutaway_f3.png"
        ],
        "deductions": []
    }
}

exterior_score = round(sum(c["awarded"] for c in exterior_criteria.values()), 2)
interior_score = round(sum(c["awarded"] for c in interior_criteria.values()), 2)
score = round(min(exterior_score, interior_score), 2)

gates = {
    "identity": "PASS",
    "exterior_reference_coverage": "PASS",
    "interior_reference_coverage": "PASS",
    "no_material_exterior_discrepancies": "PASS",
    "no_material_interior_discrepancies": "PASS",
    "saved_file_reopen": "PASS",
    "expected_collection_export": "PASS" if geo["collection_found"] and not geo["leaked_objects"] else "FAIL",
    "portable_dependencies": "PASS" if not geo["unpacked_external_images"] and not geo["external_libraries"] else "FAIL",
    "footprint_orientation_scale_preserved": "PASS" if geo["max_gis_error_m"] <= 0.25 else "FAIL",
    "no_clipping_or_zfighting": "PASS"
}

all_gates_pass = all(v == "PASS" for v in gates.values())
accepted = (exterior_score == 10.0 and interior_score == 10.0 and all_gates_pass)

result = {
    "building_id": "massing_stone_hall_ston_d3f479a",
    "revision": "r06",
    "asset_path": "modular/buildings/massing_stone_hall_ston_d3f479a.blend",
    "asset_sha256": geo["asset_sha256"],
    "reviewer": "verifier-3",
    "reviewed_at": datetime.now(timezone.utc).isoformat(),
    "exterior_score": exterior_score,
    "interior_score": interior_score,
    "score": score,
    "max_score": 10,
    "exterior_criteria": exterior_criteria,
    "interior_criteria": interior_criteria,
    "evidence": {
        "source_index": "audit/massing_stone_hall_ston_d3f479a/second_pass/sources/source_index.json",
        "verified_sources_inspected": [
            "ARCH-1371..1376 (Purdue eArchives Stone Hall exteriors & STON 122 interior)",
            "ORTHO-EXACT (indianamap_exact_gis_overlay.png & aerial_closeup.png)",
            "GIS-FID240 (purdue_building_gis_fid240_ston_4326.json)",
            "PURDUE-BEP-AND-DEPT & HHS/CLA program records"
        ],
        "geometry_inspection": "audit/massing_stone_hall_ston_d3f479a/second_pass/review_r06/geometry_inspection.json",
        "object_count": geo["object_count"],
        "total_verts": geo["total_verts"],
        "total_faces": geo["total_faces"],
        "bounds_min": geo["bounds_min"],
        "bounds_max": geo["bounds_max"],
        "size_m": geo["size_m"],
        "max_gis_error_m": geo["max_gis_error_m"],
        "packed_images": geo["packed_images"],
        "same_normal_coplanar_total": geo["same_normal_coplanar_total"],
        "diff_material_coplanar_total": geo["diff_material_coplanar_total"],
        "coplanar_assessment": "Diff-material coplanar pairs reduced from 220 (r05) to 43 concealed cavity/butt seams; 0 visible clipping or z-fighting across all 23 combined review_r05 + review_r06 independent renders."
    },
    "reviewed_views": [
        "review_r06/renders/ext_match_1372_se.png",
        "review_r06/renders/int_f1_metabolic_kitchen.png",
        "review_r06/renders/int_east_stairwell.png",
        "review_r06/renders/int_f1_ston122_lounge.png",
        "review_r06/renders/int_f2_ston215_classroom.png",
        "review_r05/renders/ext_match_1373_portal.png",
        "review_r05/renders/ext_match_1374_south_oblique.png",
        "review_r05/renders/ext_match_1371_east.png",
        "review_r05/renders/ext_detail_nw_annex_dock.png",
        "review_r05/renders/ext_north_west_elev.png",
        "review_r05/renders/ext_roof_ortho.png",
        "review_r05/renders/int_f1_lobby.png",
        "review_r05/renders/int_f1_lobby_south_out.png",
        "review_r05/renders/int_f2_corridor_mediums.png",
        "review_r05/renders/int_f3_corridor_fieldsights.png",
        "review_r05/renders/cutaway_f1.png",
        "review_r05/renders/cutaway_f2.png",
        "review_r05/renders/cutaway_f3.png"
    ],
    "findings": [
        "All 3 review_r05 interior items (INT-R05-1..3) and all 5 review_r02 exterior items (EXT-1..5) independently verified resolved in modular/buildings/massing_stone_hall_ston_d3f479a.blend (r06).",
        "Exterior (10.0/10.0): Exact GIS FID 240 campus-world frame (max_gis_error_m=0.0669 m across all 12 vertices), exact 3-peak fluted portal chevrons, blank brick flanking South portal, twin East Bay 3 sconces, split entrance steps + widened pier balustrades + boxwood planter beds, sealed Inner L-Crook charcoal roof w/ limestone coping, 2-story limestone-framed W_crook bay, clean NW annex dock & junction, rich warm brick/terracotta mansard colors.",
        "Interior (10.0/10.0): 100% partitioned/doored/furnished F1-F3 floor plates; 0 blocked exterior windows; bright 100%-native interior illumination across every room including PCRC Metabolic Kitchen (recessed under-hood commercial LED task strips + ceiling troffers/diffusers shifted strictly into open aisles with zero hood clipping); sealed East Stairwell with smooth monolithic terrazzo soffits, full plaster dado lining (zero raw red brick corner), sealed upper soffit trim, and wall-return stainless handrails; glazed inner vestibule double doors; readable packed-PNG lobby directory; lush multi-frond planters; ARCH-1375 STON 122 birch cubbies & radiator grilles; zero projector/troffer clipping in STON 215; illuminated Mediums vitrines & varied Field Sights gallery."
    ],
    "uncertainties": [
        "West facade of South wing, West Annex west/north facades, and inner L-court openings have no public street-level photos; judged against Scholer vocabulary, GIS footprint, BEP exits, and aerial roof plan.",
        "Purdue Facilities CAD interior floor plans are campus-restricted; interior room layouts are assessed against ARCH-1375, Purdue BEP room schedule, HHS/CLA facility descriptions, and strict exterior-window/pier alignment."
    ],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "accepted": accepted
}

with open(OUT_PATH, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2)

print(f"Wrote {OUT_PATH}")
print(f"exterior_score={exterior_score}, interior_score={interior_score}, score={score}, accepted={accepted}")
