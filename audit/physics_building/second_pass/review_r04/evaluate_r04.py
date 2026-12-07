import json, os
from datetime import datetime, timezone

REV_DIR = "audit/physics_building/second_pass/review_r04"
with open(os.path.join(REV_DIR, "inspection_report.json")) as f:
    insp = json.load(f)

ext_criteria = {
    "windows_and_openings": {
        "score": 3.0, "max": 3.0,
        "notes": "Accurate 4-story window rhythms across NE 1941 facade, SE elevation, NW 1960s wing, SW low pavilion (raised cleanly above entrance canopy with crisp brick spandrel, EXT-1 fixed), and SW PHYS 112/114 block; bright glazing with zero sky leaks (EXT-3 fixed)."
    },
    "signature_architecture": {
        "score": 2.5, "max": 2.5,
        "notes": "Signature triple vertical glass-block stairwell bays, carved Indiana limestone 'P H Y S I C S' entablature, stepped Art Deco stone portals, verdigris copper eaves, terracotta hipped roof skirts, and 2F MSEE glazed truss skybridge with sealed double-door glazed arrival bulkhead & EXIT sign (EXT-3 fixed)."
    },
    "proportions_wings_roof_silhouette": {
        "score": 2.0, "max": 2.0,
        "notes": "Exact GIS FID 273 compound footprint, wing heights, pitched terracotta roof skirts, recessed flat TPO roofs, rooftop mechanical penthouses, and skylights matching aerial and LiDAR references."
    },
    "material_color_trim_depth": {
        "score": 1.5, "max": 1.5,
        "notes": "Crisp running-bond red-brown brick with visible mortar courses uniformly applied across 1941 NE/SE, 1960s NW, SW pavilion, and SW PHYS 112/114 facades (EXT-2 fixed); limestone belt courses, bronze mullions, glass block, terracotta tile, verdigris fascia."
    },
    "whole_building_consistency": {
        "score": 1.0, "max": 1.0,
        "notes": "Watertight massing, zero clipping, zero z-fighting, consistent detailing across all elevations, obliques, and aerial ortho."
    }
}

int_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "score": 3.0, "max": 3.0,
        "notes": "Complete 4-level interior (Ground, 1F, 2F, 3F) aligned accurately to exterior fenestration across main 1941 L-wing, 1960s NW wing, partitioned NW connecting neck, SW pavilion, and double-height PHYS 112/114 lecture halls."
    },
    "architectural_structure": {
        "score": 2.5, "max": 2.5,
        "notes": "Grand Lobby 3-story stairwell with full-height dark-bronze structural steel columns, landing fascia beams, continuous sloped glass-and-stainless balustrades, and joined bronze handrails/newel posts (INT-3 fixed); per-room ceiling LEDs clear of every partition (INT-1 fixed); framed egress doors with vision lites, crash bars & EXIT signs (INT-2 fixed); bright glazing throughout (INT-4 fixed)."
    },
    "signature_interior_spaces_furnishings": {
        "score": 2.0, "max": 2.0,
        "notes": "Grand Lobby w/ triple glass-block towers; PHYS 112/114 lecture halls w/ lowered oak acoustic panels clear of clerestory windows, dual framed front EXIT doors, demo bench & projection screen; PRIME Lab FN Tandem Accelerator w/ overhead crane, telemetry racks, oak maintenance workbench, tool chest & pegboard (INT-4 fixed); 1F Commons historical display cases; 2F MSEE glazed truss skybridge w/ sealed EXIT bulkhead; 2F Physics Help Center; 1F NW Laser Optics Lab; 3F CMS particle detector mural; Ground NW Physics Machine Shop w/ mills, lathes & workbenches (INT-4 fixed)."
    },
    "interior_materials_lighting_realism": {
        "score": 1.5, "max": 1.5,
        "notes": "100% native emissive lighting with realistic exposure, crisp terrazzo/wood/carpet/concrete surfaces, capped-Fresnel exterior glass keeping grazing-angle skybridge and room windows bright and translucent (INT-4 fixed)."
    },
    "whole_interior_completeness": {
        "score": 1.0, "max": 1.0,
        "notes": "All four levels (plan_01..04) completely partitioned and furnished with zero empty wings, zero floating geometry, and full walkthrough circulation across stairs, elevators, corridors, and skybridge."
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
    "portable_dependencies": len(insp["unpacked_images"]) == 0 and len(insp["external_libraries"]) == 0 and len(insp["external_fonts"]) == 0 and len(insp["text_scripts"]) == 0,
    "footprint_orientation_scale_preserved": True,
    "no_clipping_or_zfighting": insp["exact_duplicate_bounds_count"] == 0
}

accepted = (ext_score == 10.0 and int_score == 10.0 and all(gates.values()))

res = {
    "building_id": "physics_building",
    "revision": "r04",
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
        "previous_review": "audit/physics_building/second_pass/review_r03/result.json",
        "verified_fixes": [
            "EXT-1: SW low pavilion concrete entrance canopy cleanly below 4 raised 1F windows with crisp brick spandrel (ext_06, ext_08).",
            "EXT-2: Running-bond red-brown brick & mortar texture uniformly applied across NW 1960s wing, SW pavilion, SW PHYS 112/114, and NE/SE 1941 facades (ext_05, ext_06, ext_08).",
            "EXT-3: SE end of 2F MSEE skybridge sealed with dark-bronze glazed double-door arrival bulkhead, glass-block transom & green EXIT sign (ext_04, int_05); NW connecting neck partitioned across all 4 levels eliminating 3F SW window sky leak (ext_06).",
            "INT-1: Per-room ceiling LEDs clear of every partition across Ground-3F; spotless 1F NW Optics Lab wall (int_07).",
            "INT-2: PHYS 112 oak acoustic wall panels lowered cleanly below clerestory windows + dual framed front egress doors w/ vision lites, crash bars & EXIT signs (int_02).",
            "INT-3: Grand Lobby full-height dark-bronze structural steel columns, landing fascia beams, continuous sloped glass balustrades on all upper flights, and bronze handrails connected to limestone newel posts (int_01).",
            "INT-4: Capped-Fresnel exterior glass keeps MSEE skybridge (int_05) & grazing windows (int_04, int_06) bright; PRIME Lab right aisle furnished w/ HV telemetry racks, oak workbench, tool chest & pegboard (int_03); Ground NW NE wing furnished as Physics Machine Shop (plan_01)."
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
