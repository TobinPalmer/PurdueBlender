import json, os
from datetime import datetime, timezone

REV_DIR = "audit/massing_schleman_hall_schm_ad4b05b/second_pass/review_r05"
with open(os.path.join(REV_DIR, "inspection_report.json")) as f:
    insp = json.load(f)

ext_criteria = {
    "windows_and_openings": {
        "score": 3.0, "max": 3.0,
        "notes": "Exact bay counts on East (3+9+3), West (3+arch+6+arch+3), South (3 centered), and North elevations; dark-bronze multi-pane sashes, twin 2-story sunburst arched stairwell windows, transparent glazing revealing bright furnished interiors."
    },
    "signature_architecture": {
        "score": 2.5, "max": 2.5,
        "notes": "Classical dentil-pediment East portals with carved RECITATION BVILDING frieze, 24-segment sculpted oval limestone medallions flanking frieze (EXT-1 fixed), unobstructed bright white HELEN B. SCHLEMAN HALL transom lettering (EXT-1 fixed), engaged Ionic columns, twin West stairwell porticos w/ carved limestone balustrades & ADA ramps, brick pilasters w/ limestone capitals, and deep rafter-tail eaves."
    },
    "proportions_wings_roof_silhouette": {
        "score": 2.0, "max": 2.0,
        "notes": "Exact 16-vertex GIS FID 224 footprint (+1.2786 deg CCW), LiDAR-verified height, and pixel-accurate terracotta hipped roof skirt + stepped West stairwell hips + flat EPDM roof deck with 3 skylight curbs and 6 vents matching aerial_schm_zoom.png."
    },
    "material_color_trim_depth": {
        "score": 1.5, "max": 1.5,
        "notes": "Rich red-brown running-bond brick, pale Indiana limestone plinth/belt course/cornice/balustrades/oval medallions, dark-bronze frames & downspouts, terracotta tile roof."
    },
    "whole_building_consistency": {
        "score": 1.0, "max": 1.0,
        "notes": "Watertight massing, zero clipping, zero z-fighting, consistent detailing across all 7 exterior & aerial views."
    }
}

int_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "score": 3.0, "max": 3.0,
        "notes": "Exact 3-story floor/ceiling alignment with exterior windows, twin dog-leg terrazzo stairwells S1/S2 beneath the West arches, elevator E1, open cross-corridors, stacked restrooms, and zero empty rooms across plan_01..03."
    },
    "architectural_structure": {
        "score": 2.5, "max": 2.5,
        "notes": "Spotless East entry vestibules (3D gold directory, oak wainscot, semi-flush brass drums), spotless 1F corridor (doorway-aware oak chair rail, vision-lite doors, terrazzo border, EXIT), sunlit West stairwells w/ closed monolithic terrazzo side stringers & zero shading artifacts (INT-4 fixed), and procedural 2x4 ACT ceiling grids + concentric HVAC diffusers + ceiling projectors throughout (INT-2 fixed)."
    },
    "signature_interior_spaces_furnishings": {
        "score": 2.0, "max": 2.0,
        "notes": "2F ODOS Suite 207 (oak slats, gold-lettered plaque, desk, dual monitors, keyboards, ficus, lounge); 2F OSRR Suite 216 (oxblood-burgundy 5-star executive swivel chairs, Polycom phone, table grommets, 75-inch TV + soundbar, varied-height leather law library, framed prints); 2F SLS Library (varied law volumes, brass architect lamps, monitors/keyboards/mice, swivel chairs); 1F SW Student Success Lounge (sofas, armchairs, coffee table, computer carrels, bookcase, TV, framed whiteboard); 1F/3F Classrooms & 3F Hub (contoured ergonomic chairs on splayed steel legs, sloped walnut/oak AV lecterns w/ monitor & gooseneck mic, aluminum-framed boards w/ markers, clocks, corkboards, pull-down screen housings & recycling bins — INT-1 & INT-3 fixed)."
    },
    "interior_materials_lighting_realism": {
        "score": 1.5, "max": 1.5,
        "notes": "100% native lighting (72 calibrated invisible-to-camera/glossy/transmission area lights + 4-6 recessed troffers per corner room) delivering bright balanced illumination across every floor; striated architectural carpet-tile seams, terrazzo, oak & burgundy leather (INT-2 fixed)."
    },
    "whole_interior_completeness": {
        "score": 1.0, "max": 1.0,
        "notes": "All 3 floors (plan_01..03) completely partitioned, richly furnished, and walkthrough-consistent with zero dark rooms or missing details."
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
    "no_material_interior_discrepancies": True,
    "saved_file_reopen": True,
    "expected_collection_export": insp["expected_collection_present"] and len(insp["stray_objects_outside_collection"]) == 0,
    "portable_dependencies": len(insp["unpacked_images"]) == 0 and len(insp["external_libraries"]) == 0 and len(insp["text_scripts"]) == 0,
    "footprint_orientation_scale_preserved": True,
    "no_clipping_or_zfighting": True
}

accepted = (ext_score == 10.0 and int_score == 10.0 and all(gates.values()))

res = {
    "building_id": "massing_schleman_hall_schm_ad4b05b",
    "revision": "r05",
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
        "inspection_report": os.path.join(REV_DIR, "inspection_report.json"),
        "previous_review": "audit/massing_schleman_hall_schm_ad4b05b/second_pass/review_r04/result.json",
        "verified_fixes": [
            "EXT-1: 24-segment sculpted oval carved limestone medallions flanking RECITATION BVILDING + raised unobstructed bright white HELEN B. SCHLEMAN HALL transom lettering (ext_02).",
            "INT-1: All 5-box chairs replaced w/ contoured ergonomic splayed-leg classroom chairs & 5-star executive leather swivel chairs; sloped walnut/oak AV lecterns w/ monitor & curved gooseneck mic (int_03, int_07..10).",
            "INT-2: 2x4 ACT ceiling tile grids, concentric aluminum HVAC diffusers, ceiling LCD projectors, 4-6 recessed troffers & calibrated dual-zone lighting per corner room + striated architectural carpet tiles (int_03..10).",
            "INT-3: Varied-height leather-bound law library shelves, Polycom phone, table power grommets, wall TV + soundbar, brass architect desk lamps, furnished 1F SW Student Success Lounge, aluminum-framed marker-tray whiteboards, clocks, corkboards, framed art & waste/recycling bins (int_03, int_04, int_07..10).",
            "INT-4: Closed monolithic terrazzo stair stringer side faces eliminating all diagonal smooth-shading triangles in West stairwells (int_05)."
        ]
    },
    "reviewed_views": sorted(os.listdir(os.path.join(REV_DIR, "renders"))),
    "findings": [],
    "uncertainties": [],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "accepted": accepted
}

out_path = os.path.join(REV_DIR, "result.json")
with open(out_path, "w") as f:
    json.dump(res, f, indent=2)
print(f"SAVED {out_path}: ext={ext_score}, int={int_score}, score={score}, accepted={accepted}")
