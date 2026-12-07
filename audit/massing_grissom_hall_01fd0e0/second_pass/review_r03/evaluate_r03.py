import json, os
from datetime import datetime, timezone

REV_DIR = "audit/massing_grissom_hall_01fd0e0/second_pass/review_r03"
with open(os.path.join(REV_DIR, "inspection_report.json")) as f:
    insp = json.load(f)

ext_criteria = {
    "windows_and_openings": {
        "score": 2.85, "max": 3.0,
        "notes": "Accurate 3-story multi-pane fenestration across East, South, West, North, and courtyard facades with transparent glazing showing interiors. -0.15 for bare/dark voids visible through 1F East colonnade flank windows and missing top roller shades behind glazing."
    },
    "signature_architecture": {
        "score": 2.20, "max": 2.5,
        "notes": "Strong East 4-column Ionic colonnade (volutes, pedestals, rusticated base, raised tapestry brick panel, hanging bronze lantern, carved GRISSOM HALL limestone portal). -0.30 because 1906 South entrance portico has a flat rectangular doorway instead of its historic round-arched limestone portal and omits the 4 limestone-capped brick pilasters (1+3+1 bay division) documented in Purdue Archives pbuildings_292/293/275.jpg."
    },
    "proportions_wings_roof_silhouette": {
        "score": 1.95, "max": 2.0,
        "notes": "Exact GIS FID 236 L-plan footprint, 2-story West annex, North/SW stair annexes, slate hipped roof, and two brick chimneys matching LiDAR and Esri aerial. -0.05 for blank flat annex roof membranes lacking rooftop RTU/hatch/ballast detail."
    },
    "material_color_trim_depth": {
        "score": 1.45, "max": 1.5,
        "notes": "Crisp multi-tone red brick, Indiana limestone cornices/lintels/sills/plinth, and slate roof texture. -0.05 for uniform flat-grey annex roof membranes."
    },
    "whole_building_consistency": {
        "score": 0.95, "max": 1.0,
        "notes": "Watertight massing, clean joins across all wings and courtyard facades; -0.05 for 1906 South wing corner pilaster omission."
    }
}

int_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "score": 2.75, "max": 3.0,
        "notes": "Accurate 3-story alignment with exterior windows and realistic courtyard sightlines. -0.25 for large under-furnished carpet/tile zones (1F SE/Work Cafe left half, 2F central Grad Hub, 3F South lobby) and 3F faculty corridor terminating in blank drywall instead of North end windows + exposed brick apron (msktd_project-pug-3.jpg)."
    },
    "architectural_structure": {
        "score": 1.95, "max": 2.5,
        "notes": "Clean structural walls, ceilings, stairs, and elevator shaft. -0.25 for hollow open doorways lacking birch door leaves/vision lites/kickplates in 1F corridor (int_03 vs msktd_project-pug-7.jpg); -0.15 for boxy rectangular ceiling ladders under ACT instead of diagonal open-web steel trusses under exposed white deck in 2F Grad Hub (int_06 vs msktd_project-pug-2.jpg); -0.15 for 3F corridor missing exposed white HVAC ductwork, cylindrical pendant lights, and frosted-band sliding glass doors (int_09 vs msktd_project-pug-3.jpg)."
    },
    "signature_interior_spaces_furnishings": {
        "score": 1.25, "max": 2.0,
        "notes": "All major MSKTD spaces are placed and recognizable, but several high-visibility defects need fixes: -0.30 CRITICAL floating detached tablet-arm desks on all GRIS 103 chairs (zero connecting support arms!) + plain beige box podium instead of black/oak rolling AV cart (int_04 vs msktd_project-pug-4.jpg); -0.20 3F faculty offices appear empty through corridor glass (missing oak wall shelving on teal walls, monitors, pedestals, guest chairs) and 1F advising suites are nearly bare (int_02, int_09); -0.15 GRIS 225 shelves hold chunky red/tan/blue toy-like blocks instead of neat black-bound IE dissertations + missing oval-table conference phone console & credenza (int_07 vs msktd_project-pug-5.jpg); -0.10 Student Excellence Center circular ceiling ring is visibly faceted, mosaic columns look washed-out and lack plinth bases/white capitals, outer ceiling baffles are radial instead of parallel linear rows, and curved study bar lacks chartreuse ergonomic stools on its outer arc (int_01 vs msktd_project-pug-f.jpg)."
    },
    "interior_materials_lighting_realism": {
        "score": 1.20, "max": 1.5,
        "notes": "100% native lighting renders cleanly with zero camera/glossy/transmission-visible light leaks. -0.15 for blotchy cloud-noise grey carpet instead of crisp linear striated architectural carpet tile; -0.10 for low-poly 6-8 segment faceted chairs/stools (int_02, int_07, int_08); -0.05 for missing upper window roller shades and clear un-frosted glass on courtyard-facing restroom windows (int_10)."
    },
    "whole_interior_completeness": {
        "score": 0.75, "max": 1.0,
        "notes": "All 3 floors built with stairs, elevator, and restrooms. -0.25 for sparse/barren zones visible in plan_01..03 (1F Work Cafe missing kitchenette counter & glass huddle room; 2F NW offices & West Annex having only 1 bare desk per room; 3F South lobby largely empty; 1F alcove bulkhead missing recessed ceiling LEDs)."
    }
}

ext_score = round(sum(v["score"] for v in ext_criteria.values()), 2)
int_score = round(sum(v["score"] for v in int_criteria.values()), 2)
score = min(ext_score, int_score)

gates = {
    "identity": True,
    "exterior_reference_coverage": True,
    "interior_reference_coverage": True,
    "no_material_exterior_discrepancies": False,
    "no_material_interior_discrepancies": False,
    "saved_file_reopen": True,
    "expected_collection_export": insp["expected_collection_present"] and len(insp["stray_objects_outside_collection"]) == 0,
    "portable_dependencies": len(insp["unpacked_images"]) == 0 and len(insp["external_libraries"]) == 0 and len(insp["text_scripts"]) == 0,
    "footprint_orientation_scale_preserved": True,
    "no_clipping_or_zfighting": False
}

accepted = (ext_score == 10.0 and int_score == 10.0 and all(gates.values()))

res = {
    "building_id": "massing_grissom_hall_01fd0e0",
    "revision": "r03",
    "asset_path": insp["asset_path"],
    "asset_sha256": insp["asset_sha256"],
    "reviewer": "verifier-1",
    "reviewed_at": datetime.now(timezone.utc).isoformat(),
    "exterior_score": ext_score,
    "interior_score": int_score,
    "score": score,
    "max_score": 10,
    "exterior_criteria": ext_criteria,
    "interior_criteria": int_criteria,
    "evidence": {
        "reference_sources": [
            "audit/massing_grissom_hall_01fd0e0/sources/purdue_exterior_g1.jpg",
            "audit/massing_grissom_hall_01fd0e0/second_pass/sources/earchives/pbuildings_1115.jpg",
            "audit/massing_grissom_hall_01fd0e0/second_pass/sources/earchives/pbuildings_292.jpg",
            "audit/massing_grissom_hall_01fd0e0/second_pass/sources/earchives/pbuildings_293.jpg",
            "audit/massing_grissom_hall_01fd0e0/second_pass/sources/earchives/pbuildings_274.jpg",
            "audit/massing_grissom_hall_01fd0e0/second_pass/sources/earchives/pbuildings_275.jpg",
            "audit/massing_grissom_hall_01fd0e0/second_pass/sources/Re-Envisioning_p6_img1_Im0.jpg",
            "audit/massing_grissom_hall_01fd0e0/second_pass/sources/Re-Envisioning_p7_img1_Im0.jpg",
            "audit/massing_grissom_hall_01fd0e0/sources/msktd_project-pug-f.jpg",
            "audit/massing_grissom_hall_01fd0e0/sources/msktd_project-pug-1.jpg",
            "audit/massing_grissom_hall_01fd0e0/sources/msktd_project-pug-2.jpg",
            "audit/massing_grissom_hall_01fd0e0/sources/msktd_project-pug-3.jpg",
            "audit/massing_grissom_hall_01fd0e0/sources/msktd_project-pug-4.jpg",
            "audit/massing_grissom_hall_01fd0e0/sources/msktd_project-pug-5.jpg",
            "audit/massing_grissom_hall_01fd0e0/sources/msktd_project-pug-6.jpg",
            "audit/massing_grissom_hall_01fd0e0/sources/msktd_project-pug-7.jpg",
            "audit/massing_grissom_hall_01fd0e0/sources/msktd_project-pug-8.jpg"
        ],
        "inspection_report": os.path.join(REV_DIR, "inspection_report.json")
    },
    "reviewed_views": sorted(os.listdir(os.path.join(REV_DIR, "renders"))),
    "findings": [
        "EXT-1 (-0.35): 1906 South entrance portico uses flat rectangular lintel doorway instead of historic round-arched limestone portal, and 1906 South facade lacks the 4 limestone-capped brick pilasters (1+3+1 bays) shown in pbuildings_292/293/275.jpg.",
        "EXT-2 (-0.25): Blank/dark voids visible behind 1F East colonnade flank windows (ext_01), missing upper window roller shades behind glazing, and plain untextured flat annex roofs lacking rooftop RTU/hatch/ballast detail (ext_07).",
        "INT-1 (-0.30, fails no_clipping_or_zfighting): CRITICAL floating detached tablet-arm desks on all GRIS 103 Steelcase Node chairs (zero connecting support arms) + plain beige box podium instead of black/oak rolling AV cart with document camera (int_04 vs msktd_project-pug-4.jpg).",
        "INT-2 (-0.55): Hollow frameless corridor doorways missing birch door leaves/vision lites/kickplates + missing alcove ceiling LEDs (int_03 vs pug-7); 2F Grad Hub uses boxy rectangular ceiling ladders under ACT instead of diagonal open-web steel trusses under exposed deck (int_06 vs pug-2); 3F corridor dead-ends at blank drywall instead of North end triple windows + exposed brick apron and lacks exposed white HVAC ductwork, cylindrical pendant lights, and frosted-band sliding glass doors (int_09 vs pug-3).",
        "INT-3 (-0.55): 3F faculty offices appear empty through glass (missing oak wall shelving on teal walls, monitors, pedestals, guest chairs) and 1F advising suites nearly bare (int_02, int_09); GRIS 225 wall shelves hold chunky multicolored toy blocks instead of neat black-bound Purdue IE dissertations + missing oval-table Polycom/power console & credenza (int_07 vs pug-5); Student Excellence Center ceiling ring visibly faceted, mosaic columns washed-out without plinth/capitals, outer baffles radial instead of parallel linear rows, curved study bar sparse (int_01 vs pug-f).",
        "INT-4 (-0.70): Barren floor zones in plan_01..03 (1F Work Cafe missing coffee kitchenette counter & frosted glass huddle room with TV per pug-8; 2F central Grad Hub, 2F NW offices & 2F West Annex sparse; 3F South lobby sparse); blotchy cloud-noise carpet instead of crisp linear striated carpet tile; low-poly 6-8 segment chairs/stools (int_02, int_07, int_08); un-frosted courtyard-facing restroom windows + missing restroom accessories (int_10)."
    ],
    "uncertainties": [],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "accepted": accepted
}

out_path = os.path.join(REV_DIR, "result.json")
with open(out_path, "w") as f:
    json.dump(res, f, indent=2)
print(f"SAVED {out_path}: ext={ext_score}, int={int_score}, score={score}, accepted={accepted}")
