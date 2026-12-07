import json, os
from datetime import datetime, timezone

REV_DIR = "audit/krannert_building/second_pass/review_r03"
with open(os.path.join(REV_DIR, "inspection_report.json")) as f:
    insp = json.load(f)

ext_criteria = {
    "windows_and_openings": {
        "score": 3.0, "max": 3.0,
        "notes": "Exact 16 continuous 6-story vertical recessed glazed slots along North Mitch Daniels Blvd, 10 West slots, 9 South courtyard slots, 4 East L-wing slots, 6 South end slots, corner stairwell slots, and wide 1F granite storefront glazing revealing furnished interiors with zero blocked windows."
    },
    "signature_architecture": {
        "score": 2.5, "max": 2.5,
        "notes": "Iconic 17 broad ashlar Indiana limestone piers, honed red-brown granite 1F street base, cantilevered North entry canopy on 4 columns, 2 white mid-century geometric pierced lattice screens, 3D KRANNERT BUILDING lettering, vertical East DANIELS SCHOOL OF BUSINESS banner, and sealed 2F glazed diagonal-truss Rawls Hall skybridge on twin limestone piers."
    },
    "proportions_wings_roof_silhouette": {
        "score": 2.0, "max": 2.0,
        "notes": "Exact GIS FID 54 L-shaped 7-story tower silhouette, accurate 1-story SW loading dock (roll-up door & bollards), 1-story South gallery pavilion, corrugated silver L-shaped mechanical penthouse with 3 dark North louver banks, West louvers, AHUs & exhaust stacks matching 2023 orthophoto & Wikimedia photo."
    },
    "material_color_trim_depth": {
        "score": 1.5, "max": 1.5,
        "notes": "Crisp ashlar Indiana limestone coursing, honed red-brown granite base, dark-bronze mullions/spandrels, corrugated silver mechanical screen, continuous white parapet coping with zero corner artifacts."
    },
    "whole_building_consistency": {
        "score": 1.0, "max": 1.0,
        "notes": "Watertight massing, zero clipping, zero z-fighting, consistent architectural quality across all 8 exterior & roof views."
    }
}

int_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "score": 3.0, "max": 3.0,
        "notes": "Complete walkable 7-story interior (1F-7F) aligned accurately to exterior limestone piers and vertical window slots across Drawing Room, Helical Grand Staircase, double-height Krannert Auditorium, 2F Parrish Library, Bloomberg Lab, Rawls Skybridge, 3F Case-Study Classrooms, 4F-6F Faculty Suites, and 7F Dean's Executive Suite."
    },
    "architectural_structure": {
        "score": 2.05, "max": 2.5,
        "notes": "Clean pier-aligned partitions, 3-car elevator bank, enclosed stairwells, stacked restrooms, unobstructed dual Auditorium stage egress doors, and sealed Rawls Skybridge EXIT bulkhead. -0.30 for flat featureless untextured matte ceilings across Drawing Room, Parrish Library, Bloomberg Lab, Case Classroom & 7F Boardroom lacking ACT ceiling tile grids, recessed coffers/lighting & HVAC diffusers; -0.15 for exposed blocky stepped undersides on the 1F Helical Grand Staircase instead of a smooth curved helical soffit (int_02)."
    },
    "signature_interior_spaces_furnishings": {
        "score": 1.35, "max": 2.0,
        "notes": "Iconic serpentine oak winding study table, circular Info Desk 211, blue/lime booths, and 10-tier Krannert Auditorium are super recognizable. However: -0.30 for staircase-stepped voxel-blocky blue club chairs (with stacked brown brick arms) and rigid 90-degree flat-board window stools in 1F Drawing Room (int_01 vs source_page_6.png); -0.20 for oversized ~30 cm solid-colored toy-cube book blocks and hard sharp-edged daybed blocks + green brick pillows in 2F Parrish Library (int_05 vs source_page_4.png); -0.15 for Bloomberg Lab uniform yellow-striped glowing monitor faces (missing dark financial chart UI & keyboards, int_06), plain box lectern & faceted hexagonal chair backs in 3F Case Classroom (int_08), and sparse 7F Boardroom table/credenza details (int_09)."
    },
    "interior_materials_lighting_realism": {
        "score": 1.20, "max": 1.5,
        "notes": "100% native emissive lighting with zero Blender LIGHT/CAMERA leaks and crisp bright glazing (skybridge int_07 is spotless!). -0.15 for dim ambient lighting in 1F Drawing Room (int_01) & 3F Case Classroom (int_08, only 1 lone strip light); -0.15 for loud uniform checkerboard grey carpet tile on 2F-7F instead of subtle linear striated architectural carpet tile."
    },
    "whole_interior_completeness": {
        "score": 0.85, "max": 1.0,
        "notes": "All 7 floors built and partitioned with stairs, elevators, and restrooms; -0.15 for sparse 3F-7F faculty offices having only 1 bare desk per room without bookshelves, guest chairs, or monitors (plan_03..05)."
    }
}

ext_score = round(sum(v["score"] for v in ext_criteria.values()), 2)
int_score = round(sum(v["score"] for v in int_criteria.values()), 2)
score = min(ext_score, int_score)

gates = {
    "identity": True,
    "exterior_reference_coverage": True,
    "interior_reference_coverage": True,
    "no_material_exterior_discrepancies": True,
    "no_material_interior_discrepancies": False,
    "saved_file_reopen": True,
    "expected_collection_export": insp["expected_collection_present"] and len(insp["stray_objects_outside_collection"]) == 0,
    "portable_dependencies": len(insp["unpacked_images"]) == 0 and len(insp["external_libraries"]) == 0 and len(insp["text_scripts"]) == 0,
    "footprint_orientation_scale_preserved": True,
    "no_clipping_or_zfighting": True
}

accepted = (ext_score == 10.0 and int_score == 10.0 and all(gates.values()))

res = {
    "building_id": "krannert_building",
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
            "audit/krannert_building/second_pass/sources/photos/Krannert_School_of_Management.JPG",
            "audit/batch2_krannert/source_page_0.png",
            "audit/batch2_krannert/source_page_4.png",
            "audit/batch2_krannert/source_page_5.png",
            "audit/batch2_krannert/source_page_6.png",
            "audit/batch2_krannert/krannert_2023_orthophoto_footprint_overlay_r7.png"
        ],
        "inspection_report": os.path.join(REV_DIR, "inspection_report.json")
    },
    "reviewed_views": sorted(os.listdir(os.path.join(REV_DIR, "renders"))),
    "findings": [
        "INT-1 (-0.50): Smooth out staircase-stepped voxel-blocky blue club chairs (replace stacked brown brick arms with smooth curved shells & continuous walnut arm caps) and upgrade 90-degree flat-board window stools to curved molded shells on chrome sled legs w/ footrests in 1F Drawing Room (int_01 vs source_page_6.png); replace oversized ~30 cm toy-cube book blocks on 2F Parrish Library oak shelves with varied-height slim books and soften/bevel the oak/leather lounge daybeds w/ plump striped bolsters (int_05 vs source_page_4.png).",
        "INT-2 (-0.45): Add 2x2/2x4 ACT ceiling tile grids, recessed coffers/brighter lighting panels & HVAC ceiling diffusers across Drawing Room, Parrish Library, Bloomberg Lab, 3F Case Classroom & 7F Boardroom (currently flat featureless matte ceilings, dim in int_01 & int_08); smooth the exposed stepped boxy undersides of the 1F Helical Grand Staircase into a clean curved helical soffit (int_02).",
        "INT-3 (-0.35): Upgrade Bloomberg Lab glowing yellow-striped screens to realistic dark-theme financial chart/terminal displays + keyboards/mice (int_06); upgrade 3F Case Classroom lectern & faceted 4-seg swivel chair backs + add 4-6 ceiling lights (int_08); detail 7F Executive Boardroom w/ conference phone, table grommets, credenza doors/pulls, framed art & plush leather executive chairs (int_09).",
        "INT-4 (-0.25): Replace uniform grey checkerboard carpet on 2F-7F with subtle linear striated architectural carpet tile; enrich 3F-7F faculty/grad offices w/ bookshelves, guest chairs & monitors (plan_03..05)."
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
