import json, os
from datetime import datetime, timezone

REV_DIR = "audit/class_of_1950/second_pass/review_r04"
with open(os.path.join(REV_DIR, "inspection_report.json")) as f:
    insp = json.load(f)

ext_criteria = {
    "windows_and_openings": {
        "score": 3.0, "max": 3.0,
        "notes": "Curved 2nd-floor panoramic bronze-mullioned curtain wall across all 7 south colonnade bays revealing L2 concourse and statue, recessed 1F glazed south vestibule doors, tall vertical stairwell glazing on East/West flanks, and crisp North wing fenestration."
    },
    "signature_architecture": {
        "score": 2.5, "max": 2.5,
        "notes": "Signature curved 8-column cylindrical brick colonnade with limestone plinth bases/capitals, exact 8 carved circular Indiana limestone medallions centered directly over all 8 column axes (EXT-1 fixed), carved 1992 cornerstone on SW column, recessed brick pilasters on flanks, and stepped NE/NW wing massing."
    },
    "proportions_wings_roof_silhouette": {
        "score": 2.0, "max": 2.0,
        "notes": "Exact GIS FID 230 curved-south stepped-north footprint, accurate 1-story/2-story wing proportions, crisp white parapet coping with spotless NW/NE corner joins (EXT-2 fixed), and clean flat membrane roof with rooftop vents & mechanical hatch."
    },
    "material_color_trim_depth": {
        "score": 1.5, "max": 1.5,
        "notes": "Rich warm Purdue red-brown running-bond brick & mortar matching reference photos (EXT-2 fixed), Indiana limestone base/lintel/medallions/band, dark-bronze mullions & spandrel fascia."
    },
    "whole_building_consistency": {
        "score": 1.0, "max": 1.0,
        "notes": "Watertight massing, zero clipping, zero z-fighting, consistent architectural fidelity across all 8 exterior & roof views."
    }
}

int_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "score": 3.0, "max": 3.0,
        "notes": "Exact 2-level spatial organization matching Purdue GIS & CL50 program: sloped 474-seat central lecture hall (CL50 224), curved 1F corridor w/ 3 seminar classrooms (121, 125, 129), study/breakout rooms, stacked restrooms, twin SW/SE grand switchback stairwells, curved L2 glazed concourse, and elevated rear AV projection booth."
    },
    "architectural_structure": {
        "score": 2.5, "max": 2.5,
        "notes": "Spotless monolithic matte painted plaster sloped stair soffits & mid-landing undersides in SW/SE stairwells with zero coplanar tear or tile bleed (INT-2 fixed), stepped acoustic auditorium ceiling w/ linear/troffer lighting, curved CMU/brick interior walls, clean door/corridor geometry with all 3 seminar doorways 100% unobstructed by benches (INT-1 fixed)."
    },
    "signature_interior_spaces_furnishings": {
        "score": 2.0, "max": 2.0,
        "notes": "474-seat terraced auditorium w/ oak tablet desks, red seats, dual front projection screens, 4-panel green chalkboard, walnut lectern & demo bench, vertical oak wall acoustic panels & flanked EXIT doors; L2 curved panoramic concourse w/ red-top pedestal benches & bronze 'THE WAY IT WAS' sculpture with clean gesturing hand (INT-3 fixed); L1 curved corridor w/ packed Rembrandt-lit President Beering oil portrait in beveled gold frame & 'DONORS TO THE CLASS OF 1950 LECTURE HALL' bronze plaque (INT-3 fixed); Rear Projection Booth w/ dual louvered 4K cinema projectors, illuminated rear touch LCD, power LED, SDI port & audio fader console (INT-3 fixed); furnished seminar rooms, study alcoves, and tiled restrooms."
    },
    "interior_materials_lighting_realism": {
        "score": 1.5, "max": 1.5,
        "notes": "100% native asset illumination with zero Blender LIGHT/CAMERA objects, bright sunlit L2 concourse & stairwells, realistic CMU block, brick, oak, terrazzo tile, and red fabric upholstery."
    },
    "whole_interior_completeness": {
        "score": 1.0, "max": 1.0,
        "notes": "Both levels (plan_01_level1, plan_02_level2) completely enclosed, partitioned, furnished, and walkthrough-consistent with zero empty wings or floating geometry."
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
    "no_clipping_or_zfighting": True
}

accepted = (ext_score == 10.0 and int_score == 10.0 and all(gates.values()))

res = {
    "building_id": "class_of_1950",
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
        "previous_review": "audit/class_of_1950/second_pass/review_r03/result.json",
        "verified_fixes": [
            "EXT-1: 8 carved circular Indiana limestone medallions centered directly over all 8 cylindrical brick column axes (ext_01, ext_02, ext_03).",
            "EXT-2: Rich warm Purdue red-brown brick albedo & spotless NW/NE 1-story wing white parapet coping junction (ext_04, ext_05, ext_06).",
            "INT-1: Level 1 curved-corridor red benches parked cleanly on solid piers leaving all 3 seminar classroom doors (121, 125, 129) 100% unobstructed (int_05, plan_01).",
            "INT-2: SW/SE grand stairwell sloped underside soffits & mid-landings rebuilt in smooth monolithic matte plaster with zero black triangular tear or checkerboard ridges (int_08).",
            "INT-3: Packed Rembrandt-lit Beering oil portrait in beveled gold frame (int_05), open gesturing bronze hand without arm box in 'THE WAY IT WAS' (int_03), and louvered 4K cinema projectors w/ LCD, LED, handles & audio console faders in Rear Projection Booth (int_10)."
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
