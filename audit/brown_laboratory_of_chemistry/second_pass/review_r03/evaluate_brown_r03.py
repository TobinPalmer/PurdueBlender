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
        "awarded": 2.25,
        "citations": [
            "gsv_nw_bridge.jpg, gsv_nw_oblique.jpg, gsv_west_bridge_up.jpg, gsv_north_crown_center.jpg, gsv_north_crown_west.jpg, brown_exterior_1999.jpg",
            "review_r03/renders/ext_nw_bridge_pilotis.png, ext_north_portico.png, ext_south_portico.png, ext_north_crown_closeup.png"
        ],
        "deductions": [
            "-0.35: West Wetherill Bridge 3 east slots (adjacent to brick West stairwell) are solid opaque grey concrete walls instead of full-height dark-bronze glazed window slots (ext_nw_bridge_pilotis.png vs gsv_nw_oblique.jpg), and the west end lacks the second pier-aligned pilotis bay + 3 west glazed slots (gsv_west_bridge_up.jpg).",
            "-0.25: Missing Ground Floor exterior red-brick wall piers behind the left 5-slot concrete arcade screen on both North & South facades, leaving a gaping wide-open glass storefront opening into a lab (ext_north_portico.png, ext_south_portico.png vs gsv_north_crown_center.jpg & gsv_north_crown_west.jpg).",
            "-0.15: Missing signature full-height recessed dark-bronze corner glazing/spandrel slots tucked directly flanking both sides of all 10 projecting precast concrete exhaust piers (ext_north_crown_closeup.png vs brown_exterior_1999.jpg & gsv_north_crown_west.jpg)."
        ]
    },
    "signature_architecture": {
        "max": 2.5,
        "awarded": 2.05,
        "citations": [
            "gsv_north_entrance.jpg, gsv_north_crown_east.jpg, purdue_chem_brown_ext.jpg, gsv_nw_oblique.jpg, gsv_east_wing_close.jpg",
            "review_r03/renders/ext_north_portico.png, ext_south_portico.png, ext_nw_bridge_pilotis.png, ext_east_wing_cryogen.png"
        ],
        "deductions": [
            "-0.20: Unverified dark 'BROWN LAB' 3D text mounted on North & South precast portico lintels (gsv_north_entrance.jpg & purdue_chem_brown_ext.jpg show blank pale precast concrete beams), and awkward cramped 2-slot right-side arcade screen.",
            "-0.15: West Wetherill Bridge underside soffit renders pitch black with 8 floating bright white light stickers instead of a pale precast concrete soffit supported on pier-aligned pilotis columns (ext_nw_bridge_pilotis.png vs gsv_nw_oblique.jpg).",
            "-0.10: NE brick-walled cryogen yard contains a low flat grey rectangle box instead of the white horizontal cylindrical LN2 storage tank rising slightly above the enclosure wall (ext_east_wing_cryogen.png vs gsv_east_wing_close.jpg)."
        ]
    },
    "proportions_wings_roof_silhouette": {
        "max": 2.0,
        "awarded": 2.0,
        "citations": [
            "esri_aerial_brwn_zoom.png, audit/brown_laboratory_of_chemistry/second_pass/footprint_ring.json",
            "review_r03/renders/ext_roof_ortho.png, ext_sw_oblique.png",
            f"review_r03/geometry_inspection.json (mean_gis_error_m={geo['mean_gis_error_m']}, max_gis_error_m={geo['max_gis_error_m']})"
        ],
        "deductions": []
    },
    "material_color_trim_depth": {
        "max": 1.5,
        "awarded": 1.15,
        "citations": [
            "review_r03/renders/ext_nw_bridge_pilotis.png, ext_north_crown_closeup.png",
            "review_r03/geometry_inspection.json"
        ],
        "deductions": [
            "-0.20: Pitch-black bridge underside soffit material and 180+ exterior diff-material coplanar pairs (Brick vs Int_CMU, Precast vs Precast_Light, Concrete_Base vs Int_CMU).",
            "-0.15: Missing recessed glazing slots flanking the 10 projecting concrete piers reduce shadow depth vs brown_exterior_1999.jpg."
        ]
    },
    "whole_building_consistency": {
        "max": 1.0,
        "awarded": 0.65,
        "citations": [
            "review_r03/renders/ext_nw_bridge_pilotis.png, ext_north_portico.png, ext_south_portico.png, ext_east_wing_cryogen.png"
        ],
        "deductions": [
            "-0.35: Opaque east bridge bays, pitch-black bridge soffit, and missing ground-floor brick piers behind North/South portico arcade screens break 360-degree architectural consistency."
        ]
    }
}

interior_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "max": 3.0,
        "awarded": 2.6,
        "citations": [
            "brwn-1-floorplan.jpg, brwn-3-floorplan.jpg",
            "review_r03/renders/int_f2_bridge_office.png, int_f4_bridge_conf.png, cutaway_floor_1.png, cutaway_floor_3.png, cutaway_floor_4.png"
        ],
        "deductions": [
            "-0.25: Wetherill Bridge exterior windows render nearly pitch-black from inside (int_f2_bridge_office.png, int_f4_bridge_conf.png) instead of admitting bright natural daylight into the sunlit bridge offices & conference room, with awkward protruding white window sill shelves.",
            "-0.15: Center freight elevator shaft G and East stairwell lobby appear as dark unlit pockets in floor cutaways (cutaway_floor_1/3/4.png)."
        ]
    },
    "architectural_structure_walls_corridors_stairs_ceilings_doors": {
        "max": 2.5,
        "awarded": 1.65,
        "citations": [
            "review_r03/renders/int_west_stairwell.png, int_f1_nobel_lobby.png, int_f1_spine_corridor.png",
            "review_r03/geometry_inspection.json"
        ],
        "deductions": [
            "-0.35: Stairwell flights have jagged stair-stepped underside slabs creating sawtooth wall gaps and a bright glowing white sliver cutting across the 4th step underside on the left (int_west_stairwell.png) instead of monolithic smooth sloped concrete stair soffits.",
            "-0.25: Missing rubber cove baseboards along CMU corridor/lobby/lab walls, flat featureless white ceilings lacking 2x4 acoustic T-bar grid lines, and a vertical dark-grey wall sliver inside the right edge of the Lobby bronze doorway frame (int_f1_nobel_lobby.png, int_f1_spine_corridor.png).",
            "-0.25: 437 diff-material coplanar overlaps across exterior/interior meshes (153 BRWN_Int_CMU_Wall vs BRWN_Lab_Floor_Tile, 100 Brick vs Int_CMU, 30 Int_Plaster vs Precast_Concrete)."
        ]
    },
    "signature_interior_spaces_furnishings_fixtures": {
        "max": 2.0,
        "awarded": 0.95,
        "citations": [
            "purdue_chem_facilities4.jpg, purdue_chem_facilities1.jpg",
            "review_r03/renders/int_f2_bridge_office.png, int_f4_bridge_conf.png, int_f3_nmr_facility.png, int_f1_chem_lab.png, int_f5_research_lab.png, int_f3_laser_lab.png, int_f1_nobel_lobby.png"
        ],
        "deductions": [
            "-0.45: EVERY office & conference swivel chair has a detached grey rectangular backrest slab floating in mid-air behind the seat with zero connecting spine/bracket (int_f2_bridge_office.png, int_f3_nmr_facility.png, int_f4_bridge_conf.png).",
            "-0.30: Chemistry lab island benches are plain smooth brown boxes with zero cabinet doors, drawers, pulls, or sinks; glassware consists of ~5 solid opaque pastel cones instead of transparent glass flasks/beakers/reagent bottles; only 1 fume hood per huge research lab; solid featureless beige credenza blocks in Bridge Office (int_f1_chem_lab.png, int_f5_research_lab.png, int_f2_bridge_office.png).",
            "-0.30: Simpson Laser Lab optical table has only a plain black box with a red stripe & 4 tiny pegs (int_f3_laser_lab.png); NMR workstation monitors are blank bright-white slabs, NMR placards are plain red/yellow bars with rigid straight yellow sticks instead of draped chains (int_f3_nmr_facility.png vs purdue_chem_facilities4.jpg); Nobel showcase contains solid opaque cones."
        ]
    },
    "interior_materials_lighting_realism": {
        "max": 1.5,
        "awarded": 0.95,
        "citations": [
            "review_r03/renders/int_f2_bridge_office.png, int_f4_bridge_conf.png, int_f1_chem_lab.png, int_f5_research_lab.png, cutaway_floor_1.png"
        ],
        "deductions": [
            "-0.30: Pitch-black interior bridge glazing blocks daylight in Bridge Office & Conference Room, while chemistry lab back corners around fume hoods and elevator/east-stairwell alcoves render dim/shadowed under native lighting.",
            "-0.25: Flat untextured acoustic ceilings and opaque cone glassware reduce material realism."
        ]
    },
    "whole_interior_completeness_walkthrough_consistency": {
        "max": 1.0,
        "awarded": 0.6,
        "citations": [
            "review_r03/renders/int_west_stairwell.png, int_f2_bridge_office.png, int_f4_bridge_conf.png, int_f1_chem_lab.png"
        ],
        "deductions": [
            "-0.40: Floating detached chair backs, jagged stair flight undersides with glowing step sliver, pitch-black bridge windows, and 437 diff-material coplanar overlaps prevent 10/10 walkthrough polish."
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
    "footprint_orientation_scale_preserved": "PASS" if geo["max_gis_error_m"] <= 0.5 else "FAIL",
    "no_clipping_or_zfighting": "FAIL"
}

all_gates_pass = all(v == "PASS" for v in gates.values())
accepted = (exterior_score == 10.0 and interior_score == 10.0 and all_gates_pass)

result = {
    "building_id": "brown_laboratory_of_chemistry",
    "revision": "r03",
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
        "geometry_inspection": "audit/brown_laboratory_of_chemistry/second_pass/review_r03/geometry_inspection.json",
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
        "review_r03/renders/ext_sw_oblique.png",
        "review_r03/renders/ext_north_portico.png",
        "review_r03/renders/ext_south_portico.png",
        "review_r03/renders/ext_nw_bridge_pilotis.png",
        "review_r03/renders/ext_east_wing_cryogen.png",
        "review_r03/renders/ext_north_crown_closeup.png",
        "review_r03/renders/ext_roof_ortho.png",
        "review_r03/renders/int_f1_nobel_lobby.png",
        "review_r03/renders/int_f1_spine_corridor.png",
        "review_r03/renders/int_f1_chem_lab.png",
        "review_r03/renders/int_west_stairwell.png",
        "review_r03/renders/int_f2_bridge_office.png",
        "review_r03/renders/int_f3_nmr_facility.png",
        "review_r03/renders/int_f3_laser_lab.png",
        "review_r03/renders/int_f4_bridge_conf.png",
        "review_r03/renders/int_f5_research_lab.png",
        "review_r03/renders/cutaway_floor_1.png",
        "review_r03/renders/cutaway_floor_3.png",
        "review_r03/renders/cutaway_floor_4.png"
    ],
    "findings": [
        "EXT-1 (Wetherill Bridge glazing slots, pilotis & soffit): Glaze all 3 east vertical bridge slots (currently solid opaque concrete in ext_nw_bridge_pilotis.png vs gsv_nw_oblique.jpg); align the second west projecting concrete pier down to ground as the west pilotis column with 3 west glazed slots per gsv_west_bridge_up.jpg; change the pitch-black bridge underside soffit to pale precast concrete with subtle recessed soffit lights (eliminating the 8 stark white stickers on black).",
        "EXT-2 (North & South Entrance Porticos & ground-floor arcade brick wall): Restore the Ground Floor red-brick masonry piers behind the 5-slot precast concrete arcade screens on both North & South facades so they no longer expose a gaping brick-less open glass hole into the lab bay (ext_north_portico.png, ext_south_portico.png vs gsv_north_crown_center.jpg & gsv_north_crown_west.jpg); remove the unverified dark 'BROWN LAB' lintel text (blank precast concrete in gsv_north_entrance.jpg & purdue_chem_brown_ext.jpg) and balance the flanking concrete screens cleanly.",
        "EXT-3 (Pier-flanking recessed glazing slots & NE cryogen tank): Add the signature full-height recessed dark-bronze glazing/spandrel slots tucked directly flanking BOTH sides of all 10 projecting precast concrete exhaust piers (brown_exterior_1999.jpg, gsv_north_crown_west.jpg); replace the flat grey box inside the NE brick cryogen enclosure with the white horizontal cylindrical LN2 storage tank rising slightly above the brick wall (gsv_east_wing_close.jpg).",
        "INT-1 (CRITICAL — Detached floating chair backrests): Fix ALL swivel office & conference chairs across Floors 2-4 (int_f2_bridge_office.png, int_f3_nmr_facility.png, int_f4_bridge_conf.png) where the grey rectangular backrest slab floats completely detached in mid-air behind the seat with no spine/connector. Build a clean connected ergonomic backrest spine, contoured seat/back, and proper armrests.",
        "INT-2 (CRITICAL — Jagged stairwell undersides & glowing white step sliver): Replace stepped individual concrete tread undersides in all 3 stairwells (H/J/K) with smooth monolithic sloped concrete stair soffits sealed watertight to the CMU walls, eliminating the sawtooth wall gaps and bright glowing white step-sliver artifact in int_west_stairwell.png.",
        "INT-3 (Bridge daylight glazing, sills & office furniture): Fix the Wetherill Bridge window glazing so bridge rooms look out through clear daylight-transmitting glass instead of pitch-black windows (int_f2_bridge_office.png, int_f4_bridge_conf.png); refine protruding window sills; upgrade solid monolithic beige credenza blocks in Bridge Office into paneled cabinets/shelves with handles and add whiteboard tray + table pedestal refinement in Room 4100.",
        "INT-4 (Chemistry Labs, NMR Facility & Simpson Laser Lab realism): Detail chemistry lab island benches with recessed cabinet doors, drawers, silver pulls, knee spaces & gooseneck sinks; replace solid opaque pastel cone 'glassware' with translucent glass flasks/beakers/reagent bottles; add banks of 2-3 lit fume hoods (with sash handles & bright interior task lights) + yellow flammable/blue acid safety cabinets & eyewash stations per major lab and brighten dim lab back corners; upgrade NMR monitor screens (scientific spectrum UI instead of blank white slabs), magnetic-field hazard placards & curved stanchion chains (purdue_chem_facilities4.jpg); enrich Simpson Laser Lab optical table with breadboard grid, mirror mounts/posts, beam optics & electronics rack.",
        "INT-5 (Baseboards, ceiling grids, Lobby doorway & coplanar cleanup): Add dark rubber cove baseboards along CMU lobby/corridor/lab walls and subtle 2x4 acoustic T-bar grid texture on ceilings; fix the vertical dark-grey wall sliver inside the right edge of the Lobby bronze doorway frame & upgrade Nobel showcase items (framed Nobel portrait/plaques + glass flasks); illuminate dark elevator/east-stairwell alcoves in cutaways; offset the 437 diff-material coplanar pairs (153 CMU-vs-floor-tile, 100 Brick-vs-CMU, 30 Plaster-vs-Precast) by >=3-5 mm."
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
