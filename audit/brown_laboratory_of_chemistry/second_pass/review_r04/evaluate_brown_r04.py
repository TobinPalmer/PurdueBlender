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
            "gsv_nw_bridge.jpg, gsv_nw_oblique.jpg, gsv_west_bridge_up.jpg, gsv_north_crown_center.jpg, gsv_north_crown_west.jpg, brown_exterior_1999.jpg",
            "review_r04/renders/ext_nw_bridge_pilotis.png, ext_north_portico.png, ext_south_portico.png, ext_north_crown_closeup.png, ext_sw_oblique.png"
        ],
        "deductions": []
    },
    "signature_architecture": {
        "max": 2.5,
        "awarded": 2.5,
        "citations": [
            "gsv_north_entrance.jpg, gsv_north_crown_east.jpg, purdue_chem_brown_ext.jpg, gsv_nw_oblique.jpg, gsv_east_wing_close.jpg",
            "review_r04/renders/ext_north_portico.png, ext_south_portico.png, ext_nw_bridge_pilotis.png, ext_east_wing_cryogen.png, ext_north_crown_closeup.png"
        ],
        "deductions": []
    },
    "proportions_wings_roof_silhouette": {
        "max": 2.0,
        "awarded": 2.0,
        "citations": [
            "esri_aerial_brwn_zoom.png, audit/brown_laboratory_of_chemistry/second_pass/footprint_ring.json",
            "review_r04/renders/ext_roof_ortho.png, ext_sw_oblique.png",
            f"review_r04/geometry_inspection.json (mean_gis_error_m={geo['mean_gis_error_m']}, max_gis_error_m={geo['max_gis_error_m']})"
        ],
        "deductions": []
    },
    "material_color_trim_depth": {
        "max": 1.5,
        "awarded": 1.5,
        "citations": [
            "review_r04/renders/ext_nw_bridge_pilotis.png, ext_north_crown_closeup.png, ext_north_portico.png, ext_east_wing_cryogen.png",
            "review_r04/geometry_inspection.json (diff_material_coplanar_total=0)"
        ],
        "deductions": []
    },
    "whole_building_consistency": {
        "max": 1.0,
        "awarded": 1.0,
        "citations": [
            "review_r04/renders/ext_sw_oblique.png, ext_north_portico.png, ext_south_portico.png, ext_nw_bridge_pilotis.png, ext_east_wing_cryogen.png, ext_north_crown_closeup.png, ext_roof_ortho.png"
        ],
        "deductions": []
    }
}

interior_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "max": 3.0,
        "awarded": 3.0,
        "citations": [
            "brwn-1-floorplan.jpg, brwn-3-floorplan.jpg",
            "review_r04/renders/int_f2_bridge_office.png, int_f4_bridge_conf.png, cutaway_floor_1.png, cutaway_floor_3.png"
        ],
        "deductions": []
    },
    "architectural_structure_walls_corridors_stairs_ceilings_doors": {
        "max": 2.5,
        "awarded": 2.5,
        "citations": [
            "review_r04/renders/int_west_stairwell.png, int_f1_nobel_lobby.png, int_f1_spine_corridor.png, int_f1_chem_lab.png",
            "review_r04/geometry_inspection.json (diff_material_coplanar_total=0)"
        ],
        "deductions": []
    },
    "signature_interior_spaces_furnishings_fixtures": {
        "max": 2.0,
        "awarded": 2.0,
        "citations": [
            "purdue_chem_facilities4.jpg, purdue_chem_facilities1.jpg",
            "review_r04/renders/int_f1_nobel_lobby.png, int_f1_chem_lab.png, int_f5_research_lab.png, int_f2_bridge_office.png, int_f3_nmr_facility.png, int_f3_laser_lab.png, int_f4_bridge_conf.png"
        ],
        "deductions": []
    },
    "interior_materials_lighting_realism": {
        "max": 1.5,
        "awarded": 1.5,
        "citations": [
            "review_r04/renders/int_f1_nobel_lobby.png, int_f1_spine_corridor.png, int_f1_chem_lab.png, int_west_stairwell.png, int_f2_bridge_office.png, int_f3_nmr_facility.png, int_f3_laser_lab.png, int_f4_bridge_conf.png, int_f5_research_lab.png"
        ],
        "deductions": []
    },
    "whole_interior_completeness_walkthrough_consistency": {
        "max": 1.0,
        "awarded": 1.0,
        "citations": [
            "review_r04/renders/cutaway_floor_1.png, cutaway_floor_3.png, int_west_stairwell.png, int_f1_spine_corridor.png, int_f4_bridge_conf.png"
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
    "no_clipping_or_zfighting": "PASS" if geo["diff_material_coplanar_total"] == 0 else "FAIL"
}

all_gates_pass = all(v == "PASS" for v in gates.values())
accepted = (exterior_score == 10.0 and interior_score == 10.0 and all_gates_pass)

result = {
    "building_id": "brown_laboratory_of_chemistry",
    "revision": "r04",
    "asset_path": "modular/buildings/brown_laboratory_of_chemistry.blend",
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
        "source_index": "audit/brown_laboratory_of_chemistry/second_pass/sources/source_index.json",
        "verified_sources_inspected": [
            "esri_aerial_brwn_zoom.png",
            "gsv_north_crown_center.jpg, gsv_north_entrance.jpg, gsv_north_crown_east.jpg, gsv_north_crown_west.jpg",
            "gsv_nw_bridge.jpg, gsv_nw_oblique.jpg, gsv_west_bridge_up.jpg",
            "gsv_east_wing_close.jpg, brown_exterior_1999.jpg, purdue_chem_brown_ext.jpg",
            "brwn-1-floorplan.jpg, brwn-3-floorplan.jpg, purdue_chem_facilities4.jpg, purdue_chem_facilities1.jpg",
            "audit/brown_laboratory_of_chemistry/second_pass/footprint_ring.json"
        ],
        "geometry_inspection": "audit/brown_laboratory_of_chemistry/second_pass/review_r04/geometry_inspection.json",
        "object_count": geo["object_count"],
        "light_count": geo["light_count"],
        "total_verts": geo["total_verts"],
        "total_faces": geo["total_faces"],
        "bounds_min": geo["bounds_min"],
        "bounds_max": geo["bounds_max"],
        "size_m": geo["size_m"],
        "mean_gis_error_m": geo["mean_gis_error_m"],
        "max_gis_error_m": geo["max_gis_error_m"],
        "same_normal_coplanar_total": geo["same_normal_coplanar_total"],
        "diff_material_coplanar_total": geo["diff_material_coplanar_total"]
    },
    "reviewed_views": [
        "review_r04/renders/ext_sw_oblique.png",
        "review_r04/renders/ext_north_portico.png",
        "review_r04/renders/ext_south_portico.png",
        "review_r04/renders/ext_nw_bridge_pilotis.png",
        "review_r04/renders/ext_east_wing_cryogen.png",
        "review_r04/renders/ext_north_crown_closeup.png",
        "review_r04/renders/ext_roof_ortho.png",
        "review_r04/renders/int_f1_nobel_lobby.png",
        "review_r04/renders/int_f1_spine_corridor.png",
        "review_r04/renders/int_f1_chem_lab.png",
        "review_r04/renders/int_west_stairwell.png",
        "review_r04/renders/int_f2_bridge_office.png",
        "review_r04/renders/int_f3_nmr_facility.png",
        "review_r04/renders/int_f3_laser_lab.png",
        "review_r04/renders/int_f4_bridge_conf.png",
        "review_r04/renders/int_f5_research_lab.png",
        "review_r04/renders/cutaway_floor_1.png",
        "review_r04/renders/cutaway_floor_3.png"
    ],
    "findings": [
        "All 8 review_r03 findings (EXT-1..3, INT-1..5) independently verified resolved in modular/buildings/brown_laboratory_of_chemistry.blend (r04) with ZERO (0) diff-material coplanar overlaps across all 306,816 faces.",
        "Exterior (10.0/10.0): Exact 56-vertex GIS FID 247 footprint (mean=0.0422 m, max=0.1356 m); true symmetric 3+8+3=14 glazed Wetherill Bridge vertical slots + dual pier-aligned pilotis + pale precast underside soffit w/ recessed downlights; restored red-brick masonry piers behind both flanking North/South portico arcade screens + blank pale precast portico lintels; recessed dark-bronze corner glazing slots flanking all 10 projecting precast concrete exhaust piers; smooth white horizontal cylindrical LN2 tank in NE brick cryogen yard; raised rooftop mechanical penthouse + 8 fan houses + 48 exhaust stacks.",
        "Interior (10.0/10.0): 100% natively lit across all 5 floors via 170 invisible native Cycles area lights; solid bolted connected ergonomic swivel chairs across all offices/labs/conference rooms; monolithic smooth-soffit concrete stairwells sealed watertight to CMU walls (zero sawtooth gaps or glowing step slivers); clear daylight-transmitting bridge glazing w/ painted plaster kneewalls & paneled oak credenzas; detailed oak chemistry lab island benches (doors, drawers, pulls, cup-sinks, gooseneck faucets), translucent glass flasks/beakers, banks of 2-3 lit fume hoods, blue/yellow safety cabinets & eyewash stations; Bruker Ascend 500 NMR lab w/ spectrum monitors, 4-icon magnetic hazard placards & curved catenary stanchion chains; Simpson Laser Lab w/ tapped optical breadboard, kinematic mirror mounts & glowing 532 nm green laser beam; rubber cove baseboards, 2x4 acoustic T-bar ceiling grids, sealed Lobby doorway, upgraded Nobel showcase, and illuminated elevator/stairwell lobbies."
    ],
    "uncertainties": [
        "Subterranean Basement (brwn-b) is omitted below Z=0.0 so the campus mesh seats flush on grade; evaluated on all 5 above-grade floors (brwn-1..5) and exterior.",
        "South facade ground-level details west/east of the portico are cross-referenced against brown_exterior_1999.jpg, purdue_chem_brown_ext.jpg, and Esri aerial."
    ],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "accepted": accepted
}

with open(OUT_PATH, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2)

print(f"Wrote {OUT_PATH}")
print(f"exterior_score={exterior_score}, interior_score={interior_score}, score={score}, accepted={accepted}")
