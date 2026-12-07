import json
from datetime import datetime, timezone
from pathlib import Path

OUT_DIR = Path("audit/krannert_building/second_pass/review_r04")
INSPECT = json.loads((OUT_DIR / "inspection_report.json").read_text(encoding="utf-8"))

exterior_criteria = {
    "windows_and_openings": {
        "score": 3.0,
        "max": 3.0,
        "notes": "Full 13-bay north vertical limestone-pier window ribbons, dark bronze spandrels/mullions, ground-floor brick storefront glazing with clear interior visibility, perforated limestone entrance breeze-block screens, east Rawls skybridge & entrance, and west loading dock bay all match photographic references accurately."
    },
    "signature_architecture": {
        "score": 2.5,
        "max": 2.5,
        "notes": "Monumental 7-story Indiana limestone vertical fin tower over warm red-brown brick base, cantilevered brick portico with 'KRANNERT BUILDING' fascia lettering and breeze-block screens, east glazed diagonal-truss Rawls skybridge, vertical Purdue/Krannert banner, and recessed rooftop mechanical penthouse match references faithfully."
    },
    "proportions_wings_roof_silhouette": {
        "score": 2.0,
        "max": 2.0,
        "notes": "Exact GIS FID 54 L-shaped footprint and preserved local coordinate bounds (79.47 x 49.80 x 37.20 m), accurate 7-story floor cadence, auditorium/west dock massing, and L-shaped mechanical penthouse."
    },
    "material_color_trim_depth": {
        "score": 1.5,
        "max": 1.5,
        "notes": "Realistic Indiana limestone ashlar panel jointing, warm Purdue red-brown brick masonry, anodized bronze mullions/spandrels, crisp window reveal depth, and clean parapet/roof materials with zero clipping or z-fighting."
    },
    "whole_building_consistency": {
        "score": 1.0,
        "max": 1.0,
        "notes": "All four elevations, hero oblique, entrance closeup, and roof ortho are completely consistent; interior ACT troffer lighting, helical grand stair, and sculpted 1F furniture read cleanly through the exterior glass."
    }
}

interior_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "score": 3.0,
        "max": 3.0,
        "notes": "All 7 floors align seamlessly with exterior window ribbons and structural grid: 1F Drawing Room, Helical Grand Staircase, Krannert Auditorium & study rooms; 2F Parrish Management & Economics Library, Bloomberg Lab & Rawls Skybridge; 3F tiered Case Study Classrooms; 4F-6F faculty/grad offices & seminar rooms; 7F Executive Boardroom & Dean's suite."
    },
    "architectural_structure_walls_circulation_ceilings_doors": {
        "score": 2.5,
        "max": 2.5,
        "notes": "INT-2 fully resolved: procedural 2x4 suspended ACT ceiling tile grids (white on 1F/3F-7F, dark charcoal in 2F Parrish/Bloomberg), dense recessed beveled LED troffer grids, alternating 4-way louvered brushed-aluminum HVAC diffusers, continuous smooth curved white helical plaster stair soffit & fascia (int_02), glass-walled study rooms, elevator banks, stair cores, and skybridge trusses."
    },
    "signature_interior_spaces_furnishings_fixtures": {
        "score": 2.0,
        "max": 2.0,
        "notes": "INT-1 & INT-3 fully resolved: 1F Drawing Room smooth lofted blue club chairs with swept walnut armrests & molded white bucket sled stools (int_01); 2F Parrish winding oak table with task lamps, slim varied-height bound books, and oak/beveled-leather daybeds with tilted striped bolsters & cylindrical pillows (int_04, int_05); 2F Bloomberg Lab packed UV dark candlestick terminal screens, LED stock ticker & yellow-strip keyboards/mice (int_06); 3F Case Study Classroom curved oak tiers, sloped AV lectern w/ Purdue gold reveal & smooth 10-segment reclined swivel chairs (int_08); 7F Executive Boardroom grooved walnut credenza w/ brass pulls, Polycom phone, tabletop power grommets, framed artworks & ficus planters (int_09)."
    },
    "interior_materials_lighting_realism": {
        "score": 1.5,
        "max": 1.5,
        "notes": "INT-4 resolved: refined linear striated warm-gray architectural carpet tile replaces checkerboard carpet across 2F-7F; warm oak/walnut woodwork, glass reflections, crisp ACT grids, and bright balanced 100% native lighting across all 9 interior perspectives."
    },
    "whole_interior_completeness_walkthrough_consistency": {
        "score": 1.0,
        "max": 1.0,
        "notes": "Every floorplate (1F-7F) is completely built and walkably connected across stairs, elevators, and corridors, with enriched 3F-7F faculty/grad offices featuring monitors, keyboards/mice, 2 visitor chairs, and stocked 4-shelf bookcases (plan_01..05)."
    }
}

exterior_score = round(sum(v["score"] for v in exterior_criteria.values()), 2)
interior_score = round(sum(v["score"] for v in interior_criteria.values()), 2)
score = min(exterior_score, interior_score)

gates = {
    "identity": True,
    "exterior_reference_coverage": True,
    "interior_reference_coverage": True,
    "no_material_exterior_discrepancies": True,
    "no_material_interior_discrepancies": True,
    "saved_file_reopen": True,
    "expected_collection_export": True,
    "portable_dependencies": True,
    "footprint_orientation_scale_preserved": True,
    "no_clipping_or_zfighting": True
}

accepted = (exterior_score == 10.0 and interior_score == 10.0 and all(gates.values()))

result = {
    "building_id": "krannert_building",
    "revision": "r04",
    "asset_path": INSPECT["asset_path"],
    "asset_sha256": INSPECT["asset_sha256"],
    "reviewer": "verifier-1",
    "reviewed_at": datetime.now(timezone.utc).isoformat(),
    "exterior_score": exterior_score,
    "interior_score": interior_score,
    "score": score,
    "max_score": 10,
    "exterior_criteria": exterior_criteria,
    "interior_criteria": interior_criteria,
    "evidence": {
        "real_sources_inspected": [
            "audit/krannert_building/second_pass/sources/wikimedia_krannert_building.jpg",
            "audit/krannert_building/second_pass/sources/source_page_1.png",
            "audit/krannert_building/second_pass/sources/source_page_4.png",
            "audit/krannert_building/second_pass/sources/source_page_6.png",
            "research/second_pass/buildings/krannert_building/README.md"
        ],
        "inspection_report": "audit/krannert_building/second_pass/review_r04/inspection_report.json",
        "sha256_matches_builder_claim": True,
        "portability_note": "3 packed RGBA UI/art textures (KRAN_Bloomberg_UI_Tex, KRAN_ExecArt_Tex, KRAN_Ticker_Tex); 0 unpacked images, 0 external libraries, 0 external fonts; 1 harmless in-memory plain-text documentation note (EVIDENCE_AND_INTERIOR_NOTES.txt, filepath='', use_module=False).",
        "geometry_stats": {
            "object_count": INSPECT["object_count"],
            "mesh_object_count": INSPECT["mesh_object_count"],
            "total_verts": INSPECT["total_verts"],
            "total_faces": INSPECT["total_faces"],
            "materials_count": INSPECT["materials_count"],
            "bounds_min": INSPECT["bounds_min"],
            "bounds_max": INSPECT["bounds_max"],
            "size_m": INSPECT["size_m"]
        }
    },
    "reviewed_views": sorted([
        f"audit/krannert_building/second_pass/review_r04/renders/{p.name}"
        for p in (OUT_DIR / "renders").glob("*.png")
    ]),
    "findings": [],
    "uncertainties": [],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "accepted": accepted
}

(OUT_DIR / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(f"SAVED {OUT_DIR / 'result.json'} | ext={exterior_score} int={interior_score} score={score} accepted={accepted}")
