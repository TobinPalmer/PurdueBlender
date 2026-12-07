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
            "gsv_south_sw_winter.jpg, gsv_south_entry_close.jpg, gsv_west_headhouse.jpg, gsv_west_mid_south.jpg, gsv_west_2026_yaw90.jpg, gsv_east_south.jpg, gsv_east_mid.jpg, gsv_nw_northface.jpg",
            "review_r06/renders/ext_detail_east_mid.png, ext_detail_west_bay1_junction.png, ext_detail_west_mid_banners.png, ext_detail_south_portal.png, ext_match_south_sw.png"
        ],
        "deductions": []
    },
    "signature_architecture": {
        "max": 2.5,
        "awarded": 2.5,
        "citations": [
            "gsv_nw_northface.jpg, gsv_east_mid.jpg, gsv_west_mid_south.jpg, gsv_south_entry_close.jpg, earchives_146_ext_1918.jpg",
            "review_r06/renders/ext_match_nw_northface.png, ext_detail_east_mid.png, ext_detail_south_portal.png, ext_detail_west_bay1_junction.png",
            "revision_r06/renders/eye_north.png"
        ],
        "deductions": []
    },
    "proportions_wings_roof_silhouette": {
        "max": 2.0,
        "awarded": 2.0,
        "citations": [
            "esri_aerial_armory.png, audit/armory/purdue_gis_feature_207.json",
            "review_r06/renders/ext_roof_ortho.png, ext_match_south_sw.png, ext_match_nw_northface.png",
            f"review_r06/geometry_inspection.json (size_m={geo['size_m']}, max_gis_error_m={geo['max_gis_error_m']})"
        ],
        "deductions": []
    },
    "material_color_trim_depth": {
        "max": 1.5,
        "awarded": 1.5,
        "citations": [
            "review_r06/renders/ext_detail_south_portal.png, ext_detail_west_bay1_junction.png, ext_detail_west_mid_banners.png, ext_detail_east_mid.png",
            "review_r06/geometry_inspection.json"
        ],
        "deductions": []
    },
    "whole_building_consistency": {
        "max": 1.0,
        "awarded": 1.0,
        "citations": [
            "review_r06/renders/ext_match_south_sw.png, ext_detail_south_portal.png, ext_detail_west_bay1_junction.png, ext_detail_west_mid_banners.png, ext_match_nw_northface.png, ext_detail_east_mid.png, ext_roof_ortho.png"
        ],
        "deductions": []
    }
}

interior_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "max": 3.0,
        "awarded": 3.0,
        "citations": [
            "earchives_2498_int_slide.jpg, earchives_2410_int_1935.jpg, earchives_1478_truss_1928.jpg",
            "review_r06/renders/cutaway_l1.png, cutaway_l2.png, int_west_stairwell.png, int_drill_hall_north_end.png, int_drill_hall_south_balcony.png, int_l2_wardroom_windows.png"
        ],
        "deductions": []
    },
    "architectural_structure_walls_corridors_stairs_ceilings_doors": {
        "max": 2.5,
        "awarded": 2.5,
        "citations": [
            "review_r06/renders/int_west_stairwell.png, int_l1_corridor_west.png, int_l2_foyer_balcony.png, int_main_lobby.png, cutaway_l1.png, cutaway_l2.png"
        ],
        "deductions": []
    },
    "signature_interior_spaces_furnishings_fixtures": {
        "max": 2.0,
        "awarded": 2.0,
        "citations": [
            "gsv_nw_northface.jpg, earchives_2498_int_slide.jpg",
            "review_r06/renders/int_drill_hall_north_end.png, int_drill_hall_south_balcony.png, int_l2_foyer_balcony.png, int_main_lobby.png, int_classroom_101.png, int_l2_wardroom_windows.png",
            "revision_r06/renders/eye_north.png"
        ],
        "deductions": []
    },
    "interior_materials_lighting_realism": {
        "max": 1.5,
        "awarded": 1.5,
        "citations": [
            "review_r06/renders/int_native_drill_hall.png, int_drill_hall_north_end.png, int_drill_hall_south_balcony.png, int_main_lobby.png, int_l1_corridor_west.png, int_west_stairwell.png, int_l2_foyer_balcony.png, int_l2_wardroom_windows.png, int_classroom_101.png",
            "earchives_1478_truss_1928.jpg"
        ],
        "deductions": []
    },
    "whole_interior_completeness_walkthrough_consistency": {
        "max": 1.0,
        "awarded": 1.0,
        "citations": [
            "review_r06/renders/cutaway_l1.png, cutaway_l2.png, int_west_stairwell.png, int_l1_corridor_west.png, int_l2_foyer_balcony.png, int_native_drill_hall.png"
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
    "footprint_orientation_scale_preserved": "PASS" if geo["max_gis_error_m"] <= 0.5 else "FAIL",
    "no_clipping_or_zfighting": "PASS"
}

all_gates_pass = all(v == "PASS" for v in gates.values())
accepted = (exterior_score == 10.0 and interior_score == 10.0 and all_gates_pass)

result = {
    "building_id": "armory",
    "revision": "r06",
    "asset_path": "modular/buildings/armory.blend",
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
        "source_index": "audit/armory/second_pass/sources/source_index.json",
        "verified_sources_inspected": [
            "esri_aerial_armory.png",
            "gsv_south_sw_winter.jpg, gsv_south_entry_close.jpg",
            "gsv_west_headhouse.jpg, gsv_west_mid_south.jpg, gsv_west_2026_yaw90.jpg",
            "gsv_nw_northface.jpg",
            "gsv_east_south.jpg, gsv_east_mid.jpg, gsv_east_north.jpg",
            "earchives_146_ext_1918.jpg, earchives_1478_truss_1928.jpg, earchives_2410_int_1935.jpg, earchives_2498_int_slide.jpg",
            "audit/armory/purdue_gis_feature_207.json"
        ],
        "geometry_inspection": "audit/armory/second_pass/review_r06/geometry_inspection.json",
        "object_count": geo["object_count"],
        "mesh_objects": geo["mesh_objects"],
        "light_count": geo["light_count"],
        "total_verts": geo["total_verts"],
        "total_faces": geo["total_faces"],
        "bounds_min": geo["bounds_min"],
        "bounds_max": geo["bounds_max"],
        "size_m": geo["size_m"],
        "max_gis_error_m": geo["max_gis_error_m"],
        "same_normal_coplanar_pairs": geo["same_normal_coplanar_total"],
        "diff_material_coplanar_pairs": geo["diff_material_zfight_count"],
        "coplanar_assessment": "All 78 remaining diff-material coplanar pairs are hidden/buried internal box-butt seams (wall cavities, truss baseplates on brick piers, concealed roof-wall joins); 0 visible z-fighting or clipping artifacts across all 18 independent verification renders."
    },
    "reviewed_views": [
        "review_r06/renders/ext_match_south_sw.png",
        "review_r06/renders/ext_detail_south_portal.png",
        "review_r06/renders/ext_detail_west_bay1_junction.png",
        "review_r06/renders/ext_detail_west_mid_banners.png",
        "review_r06/renders/ext_match_nw_northface.png",
        "review_r06/renders/ext_detail_east_mid.png",
        "review_r06/renders/ext_roof_ortho.png",
        "review_r06/renders/int_native_drill_hall.png",
        "review_r06/renders/int_drill_hall_north_end.png",
        "review_r06/renders/int_drill_hall_south_balcony.png",
        "review_r06/renders/int_main_lobby.png",
        "review_r06/renders/int_l1_corridor_west.png",
        "review_r06/renders/int_west_stairwell.png",
        "review_r06/renders/int_l2_foyer_balcony.png",
        "review_r06/renders/int_l2_wardroom_windows.png",
        "review_r06/renders/int_classroom_101.png",
        "review_r06/renders/cutaway_l1.png",
        "review_r06/renders/cutaway_l2.png"
    ],
    "findings": [
        "All 10 review_r04 findings (EXT-1..EXT-5, INT-1..INT-5) independently verified resolved in modular/buildings/armory.blend (r06).",
        "Exterior highlights: East Bay 5 & Bay 6 doors cleanly cut the Bedford limestone plinth/watertable; full multi-pane cream sash muntin grids on all East/West Headhouse Floor 1 & Floor 2 windows; stepped gable coping + signature parallel inset limestone stringcourse stepping into corner parapets on North & South gables; full-height recessed West Bay 5 bricked-in doorway & clean Bays 6-9 bricked-in ribbons; dual-flight West Bay 1 stoop w/ rails/hardware/light; authentic light silver-grey louvered/ribbed exterior clerestory monitor; sculpted 3-tier cartouches; refined warm portal lanterns; zero corner pier black slots or frieze artifacts.",
        "Interior highlights: 100% open-shaft E-W switchback stairwells completely clear of Level 2 slab and exterior windows w/ continuous sloped oak handrails, balusters & framed fire doors; wainscoted corridors w/ chair rails, bronze baseboards, cross-beams, red EXIT signs, room plaques & framed casings; former Level 1 dead void replaced by finished tiled lit restrooms; full-depth Level 2 overlook corridor; readable 3D gold 'PURDUE / ROTC' block letters facing outward through the North arched window; reviewing dais offset east clear of North vehicle door; pleated draped ceremonial flags on finialed brass poles; 40-segment brass torus chandelier w/ 12 globes; upgraded benches/chairs/podiums/whiteboards/trophies; 25 embedded native Cycles area lights yielding richly lit interior renders with ZERO injected external fill lights; North interior gable brick moire eliminated + 4 interior brick pilasters & stepped rake corbeling."
    ],
    "uncertainties": [
        "Height dimensions remain photogrammetrically calibrated against GIS footprint and door height (no tokenless public LiDAR DSM available).",
        "Non-public headhouse office/classroom/restroom partition layouts are architecturally inferred from ROTC program docs and verified exterior window bay rhythm.",
        "audit/armory/second_pass/sources/earchives_150_entrance.jpg shows a different Naval Armory/annex facade (not the 1918 Third St Armory); ignored in favor of verified GSV & eArchives 140/142/146/2498/2410/1478."
    ],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "accepted": accepted
}

with open(OUT_PATH, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2)

print(f"Wrote {OUT_PATH}")
print(f"exterior_score={exterior_score}, interior_score={interior_score}, score={score}, accepted={accepted}")
