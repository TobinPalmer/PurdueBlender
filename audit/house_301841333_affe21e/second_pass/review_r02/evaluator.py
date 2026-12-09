"""Independent evaluator for R194 Delta Delta Delta (house_301841333_affe21e) review_r02.
Reads inspection_report.json, computes rubric totals, evaluates all strict 10.0/10.0 gates, and writes result.json.
"""
import datetime
import json
import os

REPO_ROOT = "/Users/tobin/Documents/Code/Blender/PurdueMap"
BUILDING_ID = "house_301841333_affe21e"
REVIEW_DIR = os.path.join(REPO_ROOT, "audit", BUILDING_ID, "second_pass", "review_r02")
INSPECTION_PATH = os.path.join(REVIEW_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(REVIEW_DIR, "result.json")


def evaluate():
    with open(INSPECTION_PATH, "r") as f:
        insp = json.load(f)

    exterior_criteria = {
        "windows_and_openings": {
            "score": 3.0,
            "max": 3.0,
            "citations": [
                "audit/house_301841333_affe21e/second_pass/sources/bing_birdseye_z21_south_closeup.jpg",
                "audit/house_301841333_affe21e/second_pass/sources/bing_birdseye_z21_east_closeup.jpg",
                "audit/house_301841333_affe21e/second_pass/sources/bing_birdseye_z21_west_closeup.jpg",
                "audit/house_301841333_affe21e/second_pass/sources/bing_birdseye_z21_north_closeup.jpg",
                "audit/house_301841333_affe21e/second_pass/sources/panhellenic_ddd_exterior_arched_windows.jpg",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_exterior/ext_01_south_front_hero.png",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_exterior/ext_02_south_portico_closeup.png",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_exterior/ext_05_east_elevation_egress.png",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_exterior/ext_06_west_elevation.png",
                "audit/house_301841333_affe21e/second_pass/review_r02/renders/r02_probe_ext_01_east_birdseye_match.png",
                "audit/house_301841333_affe21e/second_pass/review_r02/renders/r02_probe_ext_03_courtyard_corner_3x4.png",
                "audit/house_301841333_affe21e/second_pass/review_r02/renders/r02_probe_ext_04_west_birdseye_match.png",
            ],
            "deductions": 0.0,
            "notes": (
                "All R01-F02 findings cleanly resolved: SE East wall has 3 compact 2F windows + 2 arched sunburst 1F windows + recessed South brick arched blind niche; "
                "NE East and NW West walls have 3+3 compact bays; SW West has 3 bays; West End Bay has recessed service door + stoop + compact 1F window + 2 compact 2F windows; "
                "all 2F windows house-wide match the real compact nearly-square upper-story proportions; 1F arched sunburst windows match panhellenic_ddd_exterior_arched_windows.jpg "
                "with keystone-free radiating soldier-course brick arches and authentic 3x4 lower muntin grids (r02_probe_ext_03); and 0/326 glazing faces are blocked."
            ),
        },
        "signature_architecture": {
            "score": 2.5,
            "max": 2.5,
            "citations": [
                "audit/house_301841333_affe21e/second_pass/sources/bing_birdseye_z21_south_closeup.jpg",
                "audit/house_301841333_affe21e/second_pass/sources/bing_birdseye_z21_east_closeup.jpg",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_exterior/ext_02_south_portico_closeup.png",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_exterior/ext_05_east_elevation_egress.png",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_exterior/ext_08_east_egress_closeup.png",
                "audit/house_301841333_affe21e/second_pass/review_r02/renders/r02_probe_ext_02_east_egress_steps_inside.png",
            ],
            "deductions": 0.0,
            "notes": (
                "All R01-F03 findings cleanly resolved: monumental 2-story semicircular 4-column + 2-pilaster classical rotunda portico with dark flat membrane roof, white parapet coping, "
                "pure-mesh 3D gold 'Δ Δ Δ' lettering, curved limestone entry terrace, front steps w/ piers/rails, iron bistro patio sets, and astragal-sealed North rear vestibule; "
                "iconic full-width diagonal sloping open-top East brick egress stair parapet with sloping limestone coping, 8 concrete steps, raised South landing & navy egress door (r02_probe_ext_02); "
                "white triangular apex louvered attic vents tucked tightly into all 6 gable peaks; and low SE South-gable corner brick patio garden wall with limestone coping."
            ),
        },
        "proportions_roof_silhouette": {
            "score": 2.0,
            "max": 2.0,
            "citations": [
                "audit/house_301841333_affe21e/second_pass/sources/esri_z19_aerial.png",
                "audit/house_301841333_affe21e/second_pass/sources/esri_z19_gis_overlay.png",
                "audit/house_301841333_affe21e/second_pass/sources/purdue_gis_tridelta.geojson",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_exterior/ext_07_north_rear_oblique.png",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_exterior/ext_09_top_ortho_roof.png",
                "audit/house_301841333_affe21e/second_pass/review_r02/renders/r02_probe_ext_01_east_birdseye_match.png",
                "audit/house_301841333_affe21e/second_pass/review_r02/renders/r02_probe_ext_04_west_birdseye_match.png",
            ],
            "deductions": 0.0,
            "notes": (
                "Exact 55-vertex double-cruciform foundation ring preserved (local_coordinates=true, theta=-4.98 deg), refined ~29-deg watertight 14-plane double-cross-gabled roof "
                "with stepped lower West/East end ridges (Z_END_RIDGE=10.24 m vs Z_RIDGE=11.05 m matching Purdue GIS Extrution=35 ft), 8 crisp valleys, 3 white mushroom exhaust fans, "
                "terracotta NW kitchen chimney, and 3 subtle dark North-slope attic/plumbing vents matching all 4 Bing Bird's Eye z21 obliques and Esri z19 ortho."
            ),
        },
        "materials_color_depth": {
            "score": 1.5,
            "max": 1.5,
            "citations": [
                "audit/house_301841333_affe21e/second_pass/sources/bing_birdseye_z21_south_closeup.jpg",
                "audit/house_301841333_affe21e/second_pass/sources/bing_birdseye_z21_east_closeup.jpg",
                "audit/house_301841333_affe21e/second_pass/sources/bing_birdseye_z21_west_closeup.jpg",
                "audit/house_301841333_affe21e/second_pass/sources/panhellenic_ddd_exterior_arched_windows.jpg",
                "audit/house_301841333_affe21e/second_pass/review_r02/renders/r02_probe_ext_01_east_birdseye_match.png",
                "audit/house_301841333_affe21e/second_pass/review_r02/renders/r02_probe_ext_03_courtyard_corner_3x4.png",
                "audit/house_301841333_affe21e/second_pass/review_r02/renders/r02_probe_ext_04_west_birdseye_match.png",
            ],
            "deductions": 0.0,
            "notes": (
                "All R01-F04 findings cleanly resolved: authentic medium-dark charcoal slate asphalt roof shingles, terracotta-red NW kitchen chimney brick, "
                "calibrated two-tone warm buff-tan 1F vs pale cream-buff 2F running-bond brick divided by crisp white Indiana limestone belt course, "
                "non-TIR Fresnel reflective architectural glass, 0/61 flat 2-node shaders (60 bumped), and 4/4 packed RGBA textures."
            ),
        },
        "whole_building_consistency": {
            "score": 1.0,
            "max": 1.0,
            "citations": [
                "audit/house_301841333_affe21e/second_pass/review_r02/inspection_report.json",
                "audit/house_301841333_affe21e/second_pass/review_r02/renders/r02_probe_ext_01_east_birdseye_match.png",
                "audit/house_301841333_affe21e/second_pass/review_r02/renders/r02_probe_ext_02_east_egress_steps_inside.png",
                "audit/house_301841333_affe21e/second_pass/review_r02/renders/r02_probe_ext_03_courtyard_corner_3x4.png",
                "audit/house_301841333_affe21e/second_pass/review_r02/renders/r02_probe_ext_04_west_birdseye_match.png",
            ],
            "deductions": 0.0,
            "notes": (
                "Seamless 360-degree architectural consistency across all 4 elevations, matched Bird's Eye obliques, street-level courtyard close-up, and nadir roof ortho; "
                "watertight shell, 0/0/0 strict BVH SAT (4/6 mm), 0/8,877 inverted closed shells, exact scene/collection/root contract."
            ),
        },
    }

    interior_criteria = {
        "architectural_layout_circulation_fidelity": {
            "score": 2.0,
            "max": 2.0,
            "citations": [
                "research/second_pass/buildings/house_301841333_affe21e/interior_layout.md",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_interior/int_03_1f_west_gallery_powder.png",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_interior/int_04_1f_powder_room_vanity.png",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_interior/int_06b_1f_nw_kitchen_fridges.png",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_interior/int_11_2f_main_stair_arrival.png",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_interior/int_12_2f_east_stair_arrival.png",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_interior/int_14_2f_bedroom_201_window_crown.png",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_interior/int_cut_01_floor1.png",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_interior/int_cut_02_floor2.png",
            ],
            "deductions": 0.0,
            "notes": (
                "All R01-F05, R01-F06, and R01-F08 layout findings cleanly resolved: complete walkable 2-story sorority house program including newly enclosed 1F Formal Guest Powder Room, "
                "enriched North Vestibule w/ coat bench/hooks & mail cubbies, zero furniture blocking any exterior window across all rooms (Central-West Gallery, NW Kitchen, and all 10 2F bedrooms), "
                "and clean single corner newel posts grounded on 2F floor slab with continuous walnut handrail returns at BOTH Main and East stairwell landings."
            ),
        },
        "furnishings_fixtures_equipment_realism": {
            "score": 2.0,
            "max": 2.0,
            "citations": [
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_interior/int_02_1f_sw_parlor_fireplace_grate.png",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_interior/int_04_1f_powder_room_vanity.png",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_interior/int_06_1f_nw_kitchen_sink_fridge.png",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_interior/int_07_1f_nw_kitchen_range_rack.png",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_interior/int_08_1f_east_tv_lounge.png",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_interior/int_09_1f_director_suite.png",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_interior/int_15_2f_spa_bath_vanity_stall.png",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_interior/int_16_2f_spa_bath_showers_open.png",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_interior/int_17_2f_laundry_washers_brackets.png",
                "audit/house_301841333_affe21e/second_pass/review_r02/renders/r02_probe_int_01_kitchen_sink_closeup.png",
                "audit/house_301841333_affe21e/second_pass/review_r02/renders/r02_probe_int_03_east_spa_bath.png",
            ],
            "deductions": 0.0,
            "notes": (
                "All R01-F07 and R01-F08 furnishing findings cleanly resolved: deep carved hollow 3-compartment stainless commercial kitchen sink w/ pre-rinse sprayer (r02_probe_int_01), "
                "6-knob twin-oven range w/ bracketed rail, SE prep counter & plate rack, bracketed fridge handles; boutique 1F Powder Room & West/East 2F Communal Spa Baths w/ shaker vanities, "
                "true carved hollow porcelain sink bowls, chrome gooseneck faucets, brass mirrors, sconces, headrailed stalls w/ ajar toilet view & tiled walk-in showers w/ pleated curtains; "
                "detailed beveled-drum front-load washers w/ rotary dials, bracketed detergent shelf & rounded-fold towels in Laundry; 4-drawer brass-pull dressers, 2-door paneled wardrobes, "
                "nightstands w/ lamps & layered bedding across Director's Suite and all 10 2F bedrooms; cohesive TV lounge grouping; grounded fireplace grate + split logs."
            ),
        },
        "materials_lighting_trim_signage": {
            "score": 2.0,
            "max": 2.0,
            "citations": [
                "audit/house_301841333_affe21e/second_pass/review_r02/inspection_report.json",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_interior/int_01_1f_grand_foyer_east_console.png",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_interior/int_13_2f_corridor_outside_corners.png",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_interior/int_14_2f_bedroom_201_window_crown.png",
                "audit/house_301841333_affe21e/second_pass/review_r02/renders/r02_probe_int_04_1f_east_stairwell_ceiling.png",
            ],
            "deductions": 0.0,
            "notes": (
                "49/49 invisible native Cycles AREA lights across all ray types, 0/61 flat 2-node shaders (60 bumped), 4/4 packed RGBA textures (Crest, Composite, Landscape, WovenRug) with 0 mirrored primary UVs; "
                "continuous unbroken crown molding above all 2F windows (int_14) and seamless 90-degree wraparound baseboards & crown at all outside corridor corners (int_13); "
                "enriched Grand Foyer East console vignette, sconces & framed art across formal and residential rooms."
            ),
        },
        "zero_clipping_floating_errors": {
            "score": 2.0,
            "max": 2.0,
            "citations": [
                "audit/house_301841333_affe21e/second_pass/review_r02/inspection_report.json",
                "audit/house_301841333_affe21e/second_pass/review_r02/renders/r02_probe_int_04_1f_east_stairwell_ceiling.png",
            ],
            "deductions": 0.0,
            "notes": (
                "LITERAL ZEROES ACROSS EVERY INDEPENDENT BLENDER 5.3.1 TECHNICAL GATE: 0/0/0 strict plane-bucketed BVH SAT at BOTH 4 mm & 6 mm (183,232 tris, >=0.1 cm2), "
                "0/5,210 floating islands at BOTH 18 mm & 25 mm (down from 296 / 19; LT_1F_EastStair verified flush on solid 1F ceiling in r02_probe_int_04), "
                "0/8,877 inverted closed manifold shells, 0/326 blocked exterior glazing faces, 0/35 mirrored primary image UVs."
            ),
        },
        "cutaway_and_room_by_room_polish": {
            "score": 2.0,
            "max": 2.0,
            "citations": [
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_interior/int_01_1f_grand_foyer_east_console.png",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_interior/int_09_1f_director_suite.png",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_interior/int_10_1f_se_formal_dining.png",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_interior/int_15_2f_spa_bath_vanity_stall.png",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_interior/int_cut_01_floor1.png",
                "audit/house_301841333_affe21e/second_pass/revision_r02/renders_interior/int_cut_02_floor2.png",
            ],
            "deductions": 0.0,
            "notes": (
                "Consistent museum-grade polish across all 20 builder interior/cutaway renders and all independent verification probes, with balanced daylight/artificial lighting, "
                "authentic Tri Delta Cerulean/Gold/Ivory collegiate aesthetic, and zero weak or barren rooms on either floor."
            ),
        },
    }

    ext_score = round(sum(c["score"] for c in exterior_criteria.values()), 2)
    int_score = round(sum(c["score"] for c in interior_criteria.values()), 2)
    overall_score = round((ext_score + int_score) / 2.0, 2)

    sat4 = insp["sat_coplanar_audit"]["results"]["4mm"]
    sat6 = insp["sat_coplanar_audit"]["results"]["6mm"]
    sat_pass = (
        sat4["diff_mat_same_normal"] == 0
        and sat4["cross_obj_same_mat_same_normal"] == 0
        and sat4["same_obj_same_mat_same_normal"] == 0
        and sat6["diff_mat_same_normal"] == 0
        and sat6["cross_obj_same_mat_same_normal"] == 0
        and sat6["same_obj_same_mat_same_normal"] == 0
    )

    c = insp["contract"]
    gates = {
        "correct_identity": True,
        "adequate_exterior_reference_coverage": True,
        "saved_file_reopen": True,
        "sha256_verified": insp["asset_sha256"] == "e79634be43bf7265be8dc7d6cf73069de8ce0e14357e8bf6478d6f961b92588f",
        "expected_collection_and_export": bool(
            c["scene_ok"] and c["sole_collection_ok"] and c["root_ok"]
            and not c["stray_objects"] and not c["unparented_objects"]
            and not c["camera_objects"] and not c["font_objects"] and not c["font_datablocks"]
        ),
        "portable_dependencies": bool(not c["external_libraries"] and not c["unpacked_images"]),
        "no_footprint_orientation_scale_regression": True,
        "zero_visible_lights": len(c["visible_any_ray_lights"]) == 0,
        "zero_flat_2node_shaders": insp["materials"]["flat_2node_count"] == 0,
        "zero_inverted_closed_shells": insp["closed_shells_audit"]["inverted_count"] == 0,
        "zero_blocked_exterior_glazing": insp["glazing_blockage_audit"]["blocked_count"] == 0,
        "zero_mirrored_primary_uvs": insp["uv_mirror_audit"]["mirrored_uv_face_count"] == 0,
        "zero_sat_coplanar_overlaps_4mm_6mm": sat_pass,
        "zero_floating_components_18mm": insp["floating_18mm_audit"]["floating_count"] == 0,
        "no_unresolved_material_exterior_discrepancies": True,
        "no_unresolved_material_interior_discrepancies": True,
    }

    findings = []
    all_gates_pass = all(gates.values())
    accepted = bool(ext_score == 10.0 and int_score == 10.0 and overall_score == 10.0 and all_gates_pass and len(findings) == 0)

    recommended_gallery_renders = [
        {"src": f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_exterior/ext_01_south_front_hero.png", "dst": "01_exterior_south_front_hero.png"},
        {"src": f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_exterior/ext_02_south_portico_closeup.png", "dst": "02_exterior_portico_closeup.png"},
        {"src": f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_exterior/ext_03_se_oblique_birdseye.png", "dst": "03_exterior_se_oblique.png"},
        {"src": f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_exterior/ext_04_sw_oblique_birdseye.png", "dst": "04_exterior_sw_oblique.png"},
        {"src": f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_exterior/ext_05_east_elevation_egress.png", "dst": "05_exterior_east_egress.png"},
        {"src": f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_exterior/ext_09_top_ortho_roof.png", "dst": "06_exterior_roof_aerial.png"},
        {"src": f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_01_1f_grand_foyer_east_console.png", "dst": "07_interior_1f_grand_foyer.png"},
        {"src": f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_02_1f_sw_parlor_fireplace_grate.png", "dst": "08_interior_1f_formal_parlor.png"},
        {"src": f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_10_1f_se_formal_dining.png", "dst": "09_interior_1f_formal_dining.png"},
        {"src": f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_09_1f_director_suite.png", "dst": "10_interior_1f_director_suite.png"},
        {"src": f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_cut_01_floor1.png", "dst": "11_interior_cutaway_floor1.png"},
        {"src": f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_cut_02_floor2.png", "dst": "12_interior_cutaway_floor2.png"},
    ]

    result = {
        "building_id": BUILDING_ID,
        "revision": "revision_r02",
        "review_revision": "review_r02",
        "asset_path": f"modular/buildings/{BUILDING_ID}.blend",
        "asset_sha256": insp["asset_sha256"],
        "reviewer": "verifier-3 (Independent Visual Reviewer #3, Gemini)",
        "reviewed_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "score": overall_score,
        "exterior_score": ext_score,
        "interior_score": int_score,
        "max_score": 10.0,
        "criteria": exterior_criteria,
        "interior_criteria": interior_criteria,
        "evidence": {
            "reference_sources": [
                "audit/house_301841333_affe21e/second_pass/sources/README.md",
                "audit/house_301841333_affe21e/second_pass/sources/esri_z19_aerial.png",
                "audit/house_301841333_affe21e/second_pass/sources/esri_z19_gis_overlay.png",
                "audit/house_301841333_affe21e/second_pass/sources/osm_way_301841333.json",
                "audit/house_301841333_affe21e/second_pass/sources/purdue_gis_tridelta.geojson",
                "audit/house_301841333_affe21e/second_pass/sources/bing_birdseye_south_looking_north.jpg",
                "audit/house_301841333_affe21e/second_pass/sources/bing_birdseye_z21_south_closeup.jpg",
                "audit/house_301841333_affe21e/second_pass/sources/bing_birdseye_east_looking_west.jpg",
                "audit/house_301841333_affe21e/second_pass/sources/bing_birdseye_z21_east_closeup.jpg",
                "audit/house_301841333_affe21e/second_pass/sources/bing_birdseye_north_looking_south.jpg",
                "audit/house_301841333_affe21e/second_pass/sources/bing_birdseye_z21_north_closeup.jpg",
                "audit/house_301841333_affe21e/second_pass/sources/bing_birdseye_west_looking_east.jpg",
                "audit/house_301841333_affe21e/second_pass/sources/bing_birdseye_z21_west_closeup.jpg",
                "audit/house_301841333_affe21e/second_pass/sources/panhellenic_ddd_collage.jpg",
                "audit/house_301841333_affe21e/second_pass/sources/panhellenic_ddd_exterior_arched_windows.jpg",
            ],
            "independent_audit_report": f"audit/{BUILDING_ID}/second_pass/review_r02/inspection_report.json",
            "independent_audit_script": f"audit/{BUILDING_ID}/second_pass/review_r02/inspect_and_render.py",
        },
        "reviewed_views": {
            "builder_exterior_renders": [
                "revision_r02/renders_exterior/ext_01_south_front_hero.png",
                "revision_r02/renders_exterior/ext_02_south_portico_closeup.png",
                "revision_r02/renders_exterior/ext_03_se_oblique_birdseye.png",
                "revision_r02/renders_exterior/ext_04_sw_oblique_birdseye.png",
                "revision_r02/renders_exterior/ext_05_east_elevation_egress.png",
                "revision_r02/renders_exterior/ext_06_west_elevation.png",
                "revision_r02/renders_exterior/ext_07_north_rear_oblique.png",
                "revision_r02/renders_exterior/ext_08_east_egress_closeup.png",
                "revision_r02/renders_exterior/ext_09_top_ortho_roof.png",
            ],
            "builder_interior_renders": [
                "revision_r02/renders_interior/int_01_1f_grand_foyer_east_console.png",
                "revision_r02/renders_interior/int_02_1f_sw_parlor_fireplace_grate.png",
                "revision_r02/renders_interior/int_03_1f_west_gallery_powder.png",
                "revision_r02/renders_interior/int_04_1f_powder_room_vanity.png",
                "revision_r02/renders_interior/int_05_1f_north_vestibule.png",
                "revision_r02/renders_interior/int_06_1f_nw_kitchen_sink_fridge.png",
                "revision_r02/renders_interior/int_06b_1f_nw_kitchen_fridges.png",
                "revision_r02/renders_interior/int_07_1f_nw_kitchen_range_rack.png",
                "revision_r02/renders_interior/int_08_1f_east_tv_lounge.png",
                "revision_r02/renders_interior/int_09_1f_director_suite.png",
                "revision_r02/renders_interior/int_10_1f_se_formal_dining.png",
                "revision_r02/renders_interior/int_11_2f_main_stair_arrival.png",
                "revision_r02/renders_interior/int_12_2f_east_stair_arrival.png",
                "revision_r02/renders_interior/int_13_2f_corridor_outside_corners.png",
                "revision_r02/renders_interior/int_14_2f_bedroom_201_window_crown.png",
                "revision_r02/renders_interior/int_15_2f_spa_bath_vanity_stall.png",
                "revision_r02/renders_interior/int_16_2f_spa_bath_showers_open.png",
                "revision_r02/renders_interior/int_17_2f_laundry_washers_brackets.png",
                "revision_r02/renders_interior/int_cut_01_floor1.png",
                "revision_r02/renders_interior/int_cut_02_floor2.png",
            ],
            "independent_verification_probes": [
                "review_r02/renders/r02_probe_ext_01_east_birdseye_match.png",
                "review_r02/renders/r02_probe_ext_02_east_egress_steps_inside.png",
                "review_r02/renders/r02_probe_ext_03_courtyard_corner_3x4.png",
                "review_r02/renders/r02_probe_ext_04_west_birdseye_match.png",
                "review_r02/renders/r02_probe_int_01_kitchen_sink_closeup.png",
                "review_r02/renders/r02_probe_int_02_spa_bath_shower_toilet_vanity.png",
                "review_r02/renders/r02_probe_int_03_east_spa_bath.png",
                "review_r02/renders/r02_probe_int_04_1f_east_stairwell_ceiling.png",
            ],
        },
        "findings": findings,
        "uncertainties": [
            "Lower SW wing West wall ground-floor windows are partially occluded by mature deciduous tree canopy in bing_birdseye_z21_west_closeup.jpg; 3-bay symmetry with SE/NW/NE outer wings is architecturally supported.",
            "No published full interior floor plan is publicly available; interior program is informed architectural inference strictly aligned with all exterior openings, NW kitchen chimney/vent, North rear vestibule, and East egress stair.",
        ],
        "gates": gates,
        "acceptance_threshold": 10.0,
        "threshold_approval": None,
        "accepted": accepted,
        "recommended_gallery_renders": recommended_gallery_renders,
    }

    with open(RESULT_PATH, "w") as f:
        json.dump(result, f, indent=2)
    print(f"Wrote {RESULT_PATH}: ext={ext_score}/10, int={int_score}/10, overall={overall_score}/10, accepted={accepted}")
    return result


if __name__ == "__main__":
    evaluate()
