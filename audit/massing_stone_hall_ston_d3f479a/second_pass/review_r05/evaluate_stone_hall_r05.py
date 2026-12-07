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
            "review_r05/renders/ext_match_1372_se.png, ext_match_1373_portal.png, ext_match_1374_south_oblique.png, ext_match_1371_east.png, ext_detail_nw_annex_dock.png, ext_north_west_elev.png"
        ],
        "deductions": []
    },
    "signature_architecture": {
        "max": 2.5,
        "awarded": 2.5,
        "citations": [
            "ARCH-1372, ARCH-1373, ARCH-1374, ARCH-1376, aerial_closeup.png",
            "review_r05/renders/ext_match_1373_portal.png, ext_match_1374_south_oblique.png, ext_match_1372_se.png, ext_match_1371_east.png"
        ],
        "deductions": []
    },
    "proportions_wings_roof_silhouette": {
        "max": 2.0,
        "awarded": 2.0,
        "citations": [
            "GIS-FID240, ORTHO-EXACT, ARCH-1371, ARCH-1372",
            "review_r05/renders/ext_roof_ortho.png, ext_detail_nw_annex_dock.png, ext_north_west_elev.png",
            f"review_r05/geometry_inspection.json (max_gis_error_m={geo['max_gis_error_m']})"
        ],
        "deductions": []
    },
    "material_color_trim_depth": {
        "max": 1.5,
        "awarded": 1.5,
        "citations": [
            "aerial_closeup.png, ARCH-1376",
            "review_r05/renders/ext_match_1372_se.png, ext_match_1373_portal.png, ext_roof_ortho.png"
        ],
        "deductions": []
    },
    "whole_building_consistency": {
        "max": 1.0,
        "awarded": 1.0,
        "citations": [
            "review_r05/renders/ext_match_1372_se.png, ext_match_1373_portal.png, ext_match_1374_south_oblique.png, ext_match_1371_east.png, ext_detail_nw_annex_dock.png, ext_north_west_elev.png, ext_roof_ortho.png"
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
        "awarded": 2.25,
        "citations": [
            "review_r05/renders/int_east_stairwell.png, int_f1_metabolic_kitchen.png",
            "review_r05/geometry_inspection.json"
        ],
        "deductions": [
            "-0.15: East stairwell still shows a tiny raw exterior red brick patch peeking out at the lower-right corner below the mid-landing and a thin dark horizontal seam along the upper landing soffit/ceiling edge (int_east_stairwell.png).",
            "-0.10: Metabolic Kitchen ceiling troffer and circular HVAC diffuser clip directly into the top of the hanging stainless exhaust hoods/ducts (int_f1_metabolic_kitchen.png), and 220 diff-material coplanar pairs remain at whiteboard/plaster, STON 122 birch/radiator-grille, and slab/ceiling-cavity faces."
        ]
    },
    "signature_interior_spaces_furnishings_fixtures": {
        "max": 2.0,
        "awarded": 1.85,
        "citations": [
            "review_r05/renders/int_f1_metabolic_kitchen.png, int_east_stairwell.png, int_f1_lobby.png, int_f1_ston122_lounge.png, int_f2_ston215_classroom.png"
        ],
        "deductions": [
            "-0.15: Metabolic Kitchen exhaust hoods clip ceiling troffer/diffuser and lack recessed under-hood commercial task lighting strips; East Stairwell wall-mounted stainless handrails terminate with open dark end-caps instead of neat wall returns."
        ]
    },
    "interior_materials_lighting_realism": {
        "max": 1.5,
        "awarded": 1.2,
        "citations": [
            "review_r05/renders/int_f1_metabolic_kitchen.png, int_f1_lobby.png, int_f1_ston122_lounge.png, int_f2_ston215_classroom.png"
        ],
        "deductions": [
            "-0.30: Under 100% native asset lighting (zero injected helper fill lights), the PCRC Metabolic Kitchen renders very dark/shadowed across both cooking islands and range tops because ceiling troffers sit blocked above the wide solid exhaust hoods and the hoods lack recessed under-hood task light strips (review_r05/renders/int_f1_metabolic_kitchen.png)."
        ]
    },
    "whole_interior_completeness_walkthrough_consistency": {
        "max": 1.0,
        "awarded": 0.9,
        "citations": [
            "review_r05/renders/int_f1_metabolic_kitchen.png, int_east_stairwell.png"
        ],
        "deductions": [
            "-0.10: Metabolic Kitchen hood-vs-troffer clipping + dark native kitchen lighting and East Stairwell lower-right brick corner patch are the final items preventing 10/10 walkthrough polish."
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
    "no_material_exterior_discrepancies": "PASS",
    "no_material_interior_discrepancies": "FAIL",
    "saved_file_reopen": "PASS",
    "expected_collection_export": "PASS" if geo["collection_found"] and not geo["leaked_objects"] else "FAIL",
    "portable_dependencies": "PASS" if not geo["unpacked_external_images"] and not geo["external_libraries"] else "FAIL",
    "footprint_orientation_scale_preserved": "PASS" if geo["max_gis_error_m"] <= 0.25 else "FAIL",
    "no_clipping_or_zfighting": "FAIL"
}

all_gates_pass = all(v == "PASS" for v in gates.values())
accepted = (exterior_score == 10.0 and interior_score == 10.0 and all_gates_pass)

result = {
    "building_id": "massing_stone_hall_ston_d3f479a",
    "revision": "r05",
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
        "geometry_inspection": "audit/massing_stone_hall_ston_d3f479a/second_pass/review_r05/geometry_inspection.json",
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
        "blocked_exterior_glazing": 0,
        "blocked_glazing_note": "All 7 raycast hits in geometry_inspection.json are interior wall-mounted 2F Mediums vitrine / vestibule display glass fronts mounted 0.14-0.17 m off interior walls; 0 exterior windows are blocked."
    },
    "reviewed_views": [
        "review_r05/renders/ext_match_1372_se.png",
        "review_r05/renders/ext_match_1373_portal.png",
        "review_r05/renders/ext_match_1374_south_oblique.png",
        "review_r05/renders/ext_match_1371_east.png",
        "review_r05/renders/ext_detail_nw_annex_dock.png",
        "review_r05/renders/ext_north_west_elev.png",
        "review_r05/renders/ext_roof_ortho.png",
        "review_r05/renders/int_f1_lobby.png",
        "review_r05/renders/int_f1_lobby_south_out.png",
        "review_r05/renders/int_f1_ston122_lounge.png",
        "review_r05/renders/int_f1_metabolic_kitchen.png",
        "review_r05/renders/int_f2_ston215_classroom.png",
        "review_r05/renders/int_f2_corridor_mediums.png",
        "review_r05/renders/int_f3_corridor_fieldsights.png",
        "review_r05/renders/int_east_stairwell.png",
        "review_r05/renders/cutaway_f1.png",
        "review_r05/renders/cutaway_f2.png",
        "review_r05/renders/cutaway_f3.png"
    ],
    "findings": [
        "EXTERIOR = 10.0/10.0! All 5 review_r02 exterior findings (EXT-1..EXT-5) are cleanly resolved: exact 3-peak portal chevrons, blank brick flanking South portal, split entrance steps + widened pier balustrades + boxwood beds, sealed Inner L-Crook charcoal roof w/ limestone coping, 2-story limestone-framed W_crook bay, clean NW annex dock & junction, rich warm brick/terracotta colors, and 0.0669 m max GIS error across all 12 vertices.",
        "INT-R05-1 (-0.50 int — Metabolic Kitchen native lighting & hood-vs-troffer clipping): In our 100%-native lighting render (review_r05/renders/int_f1_metabolic_kitchen.png, zero helper fill lights), the kitchen cooking islands & range tops are very dark because ceiling troffers & a circular diffuser sit blocked/clipping right into the tops of BOTH solid hanging exhaust hoods/ducts. Shift kitchen ceiling troffers & diffusers cleanly into the open aisles clear of both hoods/ducts (zero clipping) and add bright emissive commercial under-hood LED task light strips recessed under BOTH exhaust hoods so the kitchen is brightly & evenly lit natively.",
        "INT-R05-2 (-0.20 int — East Stairwell lower-right brick corner & soffit seam): In review_r05/renders/int_east_stairwell.png, extend the interior plaster dado/jamb liner down to cover the small raw red brick patch still visible at the lower-right corner below the mid-landing, seal the thin dark horizontal seam along the upper landing soffit/ceiling edge, and cap/return the wall-mounted stainless handrail ends cleanly into the wall.",
        "INT-R05-3 (-0.10 int — Coplanar offset hygiene): Offset the 4 classroom whiteboards +5 mm off plaster walls, STON 122 birch/dark-metal under-window radiator grilles +3 mm, and ceiling-to-slab cavity interfaces -5 mm to clear the remaining diff-material coplanar pairs (220 pairs in geometry_inspection.json)."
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
