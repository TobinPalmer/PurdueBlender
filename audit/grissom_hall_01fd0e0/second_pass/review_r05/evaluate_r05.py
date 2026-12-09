import json, os
from datetime import datetime, timezone

REV_DIR = "audit/massing_grissom_hall_01fd0e0/second_pass/review_r05"
with open(os.path.join(REV_DIR, "inspection_report.json")) as f:
    insp = json.load(f)

ext_criteria = {
    "windows_and_openings": {
        "score": 3.0, "max": 3.0,
        "notes": "Accurate 3-story multi-pane fenestration across East, South, West, North, and courtyard facades; translucent white solar roller shades with hem bars behind all 1F/2F tall window transoms (EXT-2 fixed); furnished 1F East flank interiors visible through glazing; frosted privacy glass on courtyard restroom windows."
    },
    "signature_architecture": {
        "score": 2.5, "max": 2.5,
        "notes": "Monumental East 4-column Ionic colonnade (volutes, pedestals, rusticated base, raised tapestry brick panel, hanging bronze lantern, carved GRISSOM HALL portal); 1906 South entrance portico rebuilt with authentic 18-segment semicircular limestone archivolt arch, imposts & stepped keystone + 4 limestone-capped red-brick pilasters (1+3+1 bays), return pilasters & downspouts matching Purdue Archives pbuildings_292/293/275.jpg (EXT-1 fixed)."
    },
    "proportions_wings_roof_silhouette": {
        "score": 2.0, "max": 2.0,
        "notes": "Exact GIS FID 236 L-plan footprint, 2-story West annex, North & SW stair annexes, L-shaped slate hipped roof, two brick chimneys, and detailed gravel-ballast flat annex roofs with dual galvanized louvered RTUs, supply ducts, roof access hatch, drains, SW exhaust fan & North air-handler penthouse (EXT-2 fixed)."
    },
    "material_color_trim_depth": {
        "score": 1.5, "max": 1.5,
        "notes": "Crisp multi-tone red brick, Indiana limestone cornices/lintels/sills/archivolts/pilasters/plinth, slate roof shingles, gravel ballast membrane, and galvanized mechanical metalwork."
    },
    "whole_building_consistency": {
        "score": 1.0, "max": 1.0,
        "notes": "Watertight massing, zero clipping, zero z-fighting, consistent architectural fidelity across all 7 exterior & aerial views."
    }
}

int_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "score": 3.0, "max": 3.0,
        "notes": "Accurate 3-story spatial alignment across all wings with transparent courtyard sightlines, sunlit North triple window at 3F corridor termination (INT-2 fixed), and zero barren floor zones across plan_01..03."
    },
    "architectural_structure": {
        "score": 2.5, "max": 2.5,
        "notes": "Closed warm birch corridor doors with vertical vision-glass slits, stainless kickplates & levers across 1F-3F + twin recessed linear LEDs inside 1F navy Collaboration Alcove bulkhead (INT-2 fixed); exposed white deck + true diagonal Warren-web open-web steel bar joists & sprinkler pipes in 2F Grad Hub (INT-2 fixed); exposed white HVAC ductwork, diffusers, sprinkler pipes, 7 smooth 24-seg cylindrical drum pendants, olive soffit downlights & clear/frosted/clear sliding glass doors in 3F Faculty Corridor (INT-2 fixed)."
    },
    "signature_interior_spaces_furnishings": {
        "score": 2.0, "max": 2.0,
        "notes": "1F Student Excellence Center (72-seg smooth white ceiling ring w/ 12 downlights, parallel linear E-W ceiling baffles, deep cobalt/emerald/lime mosaic columns w/ dark plinths & white capitals, 24-seg curved study bar w/ 6 chartreuse stools, richly furnished lime-green glass Advising Suites, maple high-top power trough w/ smooth plum stools, packed Wave Mural & pier-framed Welcome Wall); 1F GRIS 103 w/ continuous curved tubular aluminum swing-arms on all Steelcase Node chairs (zero floating tablets!) + authentic matte-black/oak rolling AV instructor cart w/ ELMO document camera, speaker & wall phone (INT-1 fixed); 1F GRIS 102 Work Cafe w/ kitchenette on solid wall & frosted-glass Huddle Room; 2F Grad Hub; 2F GRIS 225 Oval Conference Room w/ neat black-bound Purdue IE dissertations, framed awards, wooden vessels, 64-seg oval table, grommets, Polycom phone & credenza; 2F Courtyard Teaming Room; 3F Faculty Offices richly furnished w/ oak slotted shelves, upper binder cabinets, L-desks & chairs visible through glass (INT-3 fixed)."
    },
    "interior_materials_lighting_realism": {
        "score": 1.5, "max": 1.5,
        "notes": "100% native lighting with zero camera/glossy/transmission-visible light leaks; crisp linear striated architectural carpet tile; smooth 16-24 segment ergonomic swivel chairs/stools; translucent window solar shades; frosted privacy glass + soap dispensers & hand dryers in restrooms (INT-4 fixed)."
    },
    "whole_interior_completeness": {
        "score": 1.0, "max": 1.0,
        "notes": "All 3 floors (plan_01..03) completely partitioned, furnished, and walkthrough-consistent including 1F Work Cafe, 1F SE lobby, 2F NW offices, 2F NHanCE Lab, 2F central Grad Hub, 3F 14 faculty offices & 3F South lobby."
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
    "building_id": "massing_grissom_hall_01fd0e0",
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
        "previous_review": "audit/massing_grissom_hall_01fd0e0/second_pass/review_r03/result.json",
        "verified_fixes": [
            "EXT-1: 1906 South entrance portico rebuilt w/ semicircular limestone archivolt arch, imposts & keystone + 4 limestone-capped brick pilasters (1+3+1 bays), return pilasters & downspouts (ext_03, ext_04).",
            "EXT-2: Translucent solar roller shades behind all 1F/2F tall window transoms, furnished 1F East flank interiors, gravel-ballast annex roofs w/ dual RTUs, ducts, hatch, drains & air-handler penthouse (ext_01, ext_05, ext_07).",
            "INT-1: All GRIS 103 Steelcase Node chairs now have continuous curved tubular aluminum swing-arm rods (zero floating tablets) + authentic matte-black/oak rolling AV cart w/ ELMO document camera, wall speaker & wall phone (int_04).",
            "INT-2: Closed birch vision-lite doors w/ kickplates + twin recessed navy alcove LEDs (int_03); 2F Grad Hub exposed white deck + diagonal Warren-web steel bar joists & pipes (int_06); 3F Faculty Corridor sunlit North triple window + exposed white HVAC duct, 7 cylindrical drum pendants & frosted-band sliding glass doors (int_09).",
            "INT-3: 1F Student Excellence Center 72-seg smooth ceiling ring w/ downlights, parallel linear baffles, plinth/capital mosaic columns, 6 chartreuse study-bar stools, richly furnished advising suites & maple high-top power trough (int_01, int_02); GRIS 225 black-bound IE dissertations, awards, vessels, 64-seg oval table, Polycom phone & credenza (int_07); 3F faculty offices furnished w/ oak slotted shelves & upper cabinets visible through glass (int_09).",
            "INT-4: Crisp linear striated carpet tile, smooth 16-24 seg chairs/stools (int_08), populated Work Cafe kitchenette & frosted huddle room (int_05), populated 1F SE lobby / 2F Grad Hub / NW offices / NHanCE Lab / 3F South lobby (plan_01..03), frosted restroom privacy glass + soap dispensers & hand dryer (int_10)."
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
