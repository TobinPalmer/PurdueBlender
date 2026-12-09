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
            "msktd_exterior_design_article.jpg, purdue_dsai_photo_7235.jpg, schleman_green_roof_north_2019.jpg, schleman_hall_pre_renovation_events_exterior.jpg",
            "review_r02/renders/ext_match_west_corner.png, ext_detail_sw_portal.png, ext_match_nw_junction.png, ext_match_se_canopy.png, ext_match_greenroof.png, ext_match_ne_1929.png"
        ],
        "deductions": []
    },
    "signature_architecture": {
        "max": 2.5,
        "awarded": 2.45,
        "citations": [
            "schleman_green_roof_north_2019.jpg",
            "review_r02/renders/ext_match_greenroof.png, ext_detail_sw_portal.png, ext_match_ne_1929.png"
        ],
        "deductions": [
            "-0.05: Green Roof sedum planters are composed of flat-topped stepped hexagonal cylinder drums rather than organic rounded/mounded sedum foliage tufts (ext_match_greenroof.png vs schleman_green_roof_north_2019.jpg)."
        ]
    },
    "proportions_wings_roof_silhouette": {
        "max": 2.0,
        "awarded": 2.0,
        "citations": [
            "esri_aerial_z19_gis_overlay.png, msktd_exterior_design_article.jpg, schleman_hall_pre_renovation_events_exterior.jpg",
            "review_r02/renders/ext_match_se_canopy.png, ext_match_west_corner.png, ext_roof_ortho.png"
        ],
        "deductions": []
    },
    "material_color_trim_depth": {
        "max": 1.5,
        "awarded": 1.3,
        "citations": [
            "purdue_dsai_photo_7235.jpg",
            "review_r02/renders/ext_match_nw_junction.png"
        ],
        "deductions": [
            "-0.20: The 1929 NW wing Level 3 exterior brick wall (above the L2/L3 limestone belt course on the NW end wall, upper-left of ext_match_nw_junction.png) STILL renders as smooth flat salmon-pink without running-bond brick/mortar texture, contrasting starkly with the crisp brick courses on L1 & L2 directly below it."
        ]
    },
    "whole_building_consistency": {
        "max": 1.0,
        "awarded": 0.95,
        "citations": [
            "review_r02/renders/ext_match_nw_junction.png, ext_match_west_corner.png, ext_match_se_canopy.png, ext_match_ne_1929.png"
        ],
        "deductions": [
            "-0.05: Untextured smooth 1929 NW wing Level 3 brick band breaks material consistency at the NW junction."
        ]
    }
}

interior_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "max": 3.0,
        "awarded": 2.7,
        "citations": [
            "msktd_blog_03.jpg, msktd_partII_image10.jpg, board_floorplan-10/11/12.png",
            "review_r02/renders/int_datacenter_l1.png, int_east_stair_l3.png, cutaway_l1.png, cutaway_l2.png, cutaway_l3.png"
        ],
        "deductions": [
            "-0.20: L1 Data Center grey NEMA electrical switchgear cabinets are mounted directly across the exterior west windows, visibly blocking window glazing behind them (int_datacenter_l1.png).",
            "-0.10: L3 East Historic Stairwell ceiling skylight opening does not transmit daylight cleanly down into the stairwell well (renders as a dark rectangle in int_east_stair_l3.png)."
        ]
    },
    "architectural_structure_walls_corridors_stairs_ceilings_doors": {
        "max": 2.5,
        "awarded": 2.25,
        "citations": [
            "msktd_partII_image10.jpg",
            "review_r02/renders/int_east_stair_l3.png, int_neighborhood_l2.png",
            "review_r02/geometry_inspection.json"
        ],
        "deductions": [
            "-0.15: L3 East Stairwell skylight shaft appears blocked/dark overhead and an unexplained freestanding beige partition slab stands in the left foreground of L3 East Lounge (int_east_stair_l3.png); minor exposed beige/limestone vertical strip at far-right interior corner of L2 Research Neighborhood (int_neighborhood_l2.png).",
            "-0.10: 785 diff-material coplanar pairs remain at slab/ceiling-deck/wall-liner boundaries (e.g. DSAI_IntCeilDeck vs DSAI_IntFloorL2/L3 and DSAI_IntWall_WhiteWall vs DSAI_ExtTrim_Limestone) that should be cleanly offset >=3-5 mm."
        ]
    },
    "signature_interior_spaces_furnishings_fixtures": {
        "max": 2.0,
        "awarded": 1.5,
        "citations": [
            "msktd_blog_11.jpg, msktd_partII_image12.jpg, msktd_exterior_wide.jpg, msktd_blog_08.jpg",
            "review_r02/renders/int_greenroof_lounge.png, int_work_cafe_l3.png, int_native_lobby.png, int_colloquium_doors.png"
        ],
        "deductions": [
            "-0.30: Cafe chairs in L2 Green Roof Lounge and L3 Work Cafe are clunky 90-degree flat white boards on thick rectangular oak plank legs with corner block artifacts at the seat-back junction (int_greenroof_lounge.png, int_work_cafe_l3.png vs sleek curved molded white shells on slender tapered splayed oak legs in msktd_blog_11.jpg & msktd_exterior_wide.jpg).",
            "-0.20: L1 Lobby foreground right teal armchair is still a sharp 90-degree boxy cube (int_native_lobby.png vs curved teal high-back lounge chair on thin wireframe base in msktd_exterior_wide.jpg), and Colloquium navy wingbacks show a harsh stepped horizontal split between upper wings and lower armrests (int_colloquium_doors.png)."
        ]
    },
    "interior_materials_lighting_realism": {
        "max": 1.5,
        "awarded": 1.35,
        "citations": [
            "msktd_partII_image10.jpg",
            "review_r02/renders/int_east_stair_l3.png, int_native_lobby.png, int_amphitheater_stair.png"
        ],
        "deductions": [
            "-0.15: L3 East Historic Stairwell and its skylight shaft render noticeably dark/shadowed under 100% native lighting (int_east_stair_l3.png) compared to the bright daylight-flooded white stairwell well in msktd_partII_image10.jpg."
        ]
    },
    "whole_interior_completeness_walkthrough_consistency": {
        "max": 1.0,
        "awarded": 0.95,
        "citations": [
            "review_r02/renders/int_east_stair_l3.png, int_datacenter_l1.png, int_work_cafe_l3.png"
        ],
        "deductions": [
            "-0.05: Dark East Stairwell skylight shaft and window-blocking Data Center electrical cabinets prevent final 10/10 walkthrough polish."
        ]
    }
}

exterior_score = round(sum(c["awarded"] for c in exterior_criteria.values()), 2)
interior_score = round(sum(c["awarded"] for c in interior_criteria.values()), 2)
score = round(min(exterior_score, interior_score), 2)

gates = {
    "identity": "PASS",
    "exterior_reference_coverage": "PASS",
    "interior_reference_coverage": "PASS",
    "no_material_exterior_discrepancies": "FAIL",
    "no_material_interior_discrepancies": "FAIL",
    "saved_file_reopen": "PASS",
    "expected_collection_export": "PASS" if geo["collection_found"] and not geo["leaked_objects"] else "FAIL",
    "portable_dependencies": "PASS" if not geo["unpacked_external_images"] and not geo["external_libraries"] else "FAIL",
    "footprint_orientation_scale_preserved": "PASS",
    "no_clipping_or_zfighting": "FAIL"
}

all_gates_pass = all(v == "PASS" for v in gates.values())
accepted = (exterior_score == 10.0 and interior_score == 10.0 and all_gates_pass)

result = {
    "building_id": "massing_hall_of_data_science_and_ai_dsai_c8a41cc",
    "revision": "r02",
    "asset_path": "modular/buildings/massing_hall_of_data_science_and_ai_dsai_c8a41cc.blend",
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
        "source_index": "audit/massing_hall_of_data_science_and_ai_dsai_c8a41cc/second_pass/sources/source_index.json",
        "verified_sources_inspected": [
            "esri_aerial_z19_gis_overlay.png",
            "msktd_exterior_design_article.jpg, purdue_dsai_photo_7235.jpg",
            "schleman_hall_pre_renovation_events_exterior.jpg, schleman_green_roof_north_2019.jpg",
            "board_floorplan-10.png, board_floorplan-11.png, board_floorplan-12.png",
            "msktd_exterior_wide.jpg, msktd_stair_landing.jpg, msktd_blog_08.jpg, msktd_blog_11.jpg",
            "msktd_partII_image10.jpg, msktd_partII_image12.jpg, msktd_partII_image13.jpg, msktd_blog_03.jpg",
            "purdue_arcgis_FID196.json"
        ],
        "geometry_inspection": "audit/massing_hall_of_data_science_and_ai_dsai_c8a41cc/second_pass/review_r02/geometry_inspection.json",
        "object_count": geo["object_count"],
        "mesh_count": geo["mesh_count"],
        "light_count": geo["light_count"],
        "total_verts": geo["total_verts"],
        "total_faces": geo["total_faces"],
        "bounds_min": geo["bounds_min"],
        "bounds_max": geo["bounds_max"],
        "size_m": geo["size_m"],
        "packed_images": geo["packed_images"],
        "same_normal_coplanar_total": geo["same_normal_coplanar_total"],
        "diff_material_coplanar_total": geo["diff_material_coplanar_total"],
        "glazing_checked": geo["glazing_checked"],
        "blocked_glazing_count": geo["blocked_glazing_count"]
    },
    "reviewed_views": [
        "review_r02/renders/ext_match_west_corner.png",
        "review_r02/renders/ext_detail_sw_portal.png",
        "review_r02/renders/ext_match_nw_junction.png",
        "review_r02/renders/ext_match_se_canopy.png",
        "review_r02/renders/ext_match_greenroof.png",
        "review_r02/renders/ext_match_ne_1929.png",
        "review_r02/renders/ext_roof_ortho.png",
        "review_r02/renders/int_native_lobby.png",
        "review_r02/renders/int_amphitheater_stair.png",
        "review_r02/renders/int_colloquium_doors.png",
        "review_r02/renders/int_datacenter_l1.png",
        "review_r02/renders/int_greenroof_lounge.png",
        "review_r02/renders/int_neighborhood_l2.png",
        "review_r02/renders/int_work_cafe_l3.png",
        "review_r02/renders/int_east_stair_l3.png",
        "review_r02/renders/cutaway_l1.png",
        "review_r02/renders/cutaway_l2.png",
        "review_r02/renders/cutaway_l3.png"
    ],
    "findings": [
        "EXT-R02-1 (-0.25 ext): Fix the untextured smooth salmon-pink brick band on the 1929 NW wing Level 3 exterior wall (above the L2/L3 limestone belt course on the NW end wall, upper-left of ext_match_nw_junction.png) so it displays crisp running-bond red brick matching L1 & L2 directly below it (purdue_dsai_photo_7235.jpg).",
        "EXT-R02-2 (-0.05 ext): Soften the Green Roof sedum planters from flat-topped stepped hexagonal cylinder drums to organic rounded/mounded foliage clusters (ext_match_greenroof.png vs schleman_green_roof_north_2019.jpg).",
        "INT-R02-1 (-0.40 int — L3 East Historic Stairwell skylight & lounge): Cut DSAI_IntCeilDeck cleanly around the East Stairwell skylight shaft, make the roof skylight glazing pass shadow/daylight rays cleanly (Is Shadow Ray -> Transparent BSDF) with bright white reflective skylight-well walls + a dedicated native daylight/warm area light inside the skylight shaft so the stairwell matches the sunlit white well in msktd_partII_image10.jpg (currently dark black skylight rectangle in int_east_stair_l3.png); remove/replace the awkward freestanding tan partition slab in the left foreground of L3 East Lounge.",
        "INT-R02-2 (-0.25 int — L1 Data Center electrical switchgear placement): Relocate the 3 grey NEMA switchgear cabinets & silver EMT conduit runs off the west exterior windows onto a solid interior wall (or solid brick wall piers strictly between windows) so they never block exterior window glazing (int_datacenter_l1.png); add panel door seam/breaker detail per msktd_blog_03.jpg.",
        "INT-R02-3 (-0.50 int — Cafe & lounge chair sculpting): Rebuild the L2 Green Roof Lounge & L3 Work Cafe chairs from sharp 90-degree flat boards on thick square plank legs (with seat-corner step artifacts in int_greenroof_lounge.png & int_work_cafe_l3.png) into smooth curved molded white shells on slender tapered splayed oak legs (matching msktd_blog_11.jpg & msktd_exterior_wide.jpg); replace the sharp boxy teal cube armchair in L1 Lobby right foreground (int_native_lobby.png) with a curved high-back teal lounge chair on thin wireframe legs (msktd_exterior_wide.jpg); smooth the stepped seam between upper wings and lower arms on Colloquium navy wingbacks (int_colloquium_doors.png).",
        "INT-R02-4 (-0.10 int — Interior corner trim & coplanar deck offsets): Seal the minor vertical beige/limestone strip at the far-right interior corner of L2 Research Neighborhood (int_neighborhood_l2.png) with white drywall liner, and offset remaining diff-material coplanar slab/ceiling-deck/wall pairs (785 pairs) by >=3-5 mm."
    ],
    "uncertainties": [
        "No direct street-level photograph of the NE 1929 facade facing the Engineering Fountain was available; evaluated against GIS FID 196 portal vertices, 2021 BOT floor plans, Esri Z19 aerial, and verified 1929 NW/SW vocabulary.",
        "Subterranean Level 0 is omitted below Z=0.0 to preserve campus grade datum (mn.z=0.0), with its signature spaces integrated into L1-L3 as documented."
    ],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "accepted": accepted
}

with open(OUT_PATH, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2)

print(f"Wrote {OUT_PATH}")
print(f"exterior_score={exterior_score}, interior_score={interior_score}, score={score}, accepted={accepted}")
