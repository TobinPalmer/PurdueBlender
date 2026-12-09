"""Independent evaluator for R194 Delta Delta Delta (massing_house_301841333_affe21e) review_r01.
Reads inspection_report.json, computes rubric totals, evaluates all strict 10.0/10.0 gates, and writes result.json.
"""
import datetime
import json
import os

REPO_ROOT = "/Users/tobin/Documents/Code/Blender/PurdueMap"
BUILDING_ID = "massing_house_301841333_affe21e"
REVIEW_DIR = os.path.join(REPO_ROOT, "audit", BUILDING_ID, "second_pass", "review_r01")
INSPECTION_PATH = os.path.join(REVIEW_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(REVIEW_DIR, "result.json")


def evaluate():
    with open(INSPECTION_PATH, "r") as f:
        insp = json.load(f)

    # Exterior criteria (5 criteria per modular/AGENTS.md, sum = 10.0 max)
    exterior_criteria = {
        "windows_and_openings": {
            "score": 2.15,
            "max": 3.0,
            "citations": [
                "audit/massing_house_301841333_affe21e/second_pass/sources/bing_birdseye_z21_east_closeup.jpg",
                "audit/massing_house_301841333_affe21e/second_pass/sources/bing_birdseye_z21_west_closeup.jpg",
                "audit/massing_house_301841333_affe21e/second_pass/sources/bing_birdseye_z21_south_closeup.jpg",
                "audit/massing_house_301841333_affe21e/second_pass/sources/panhellenic_ddd_exterior_arched_windows.jpg",
                "audit/massing_house_301841333_affe21e/second_pass/revision_r01/renders_exterior/ext_02_south_portico_closeup.png",
                "audit/massing_house_301841333_affe21e/second_pass/revision_r01/renders_exterior/ext_05_east_elevation.png",
                "audit/massing_house_301841333_affe21e/second_pass/revision_r01/renders_exterior/ext_06_west_elevation.png",
                "audit/massing_house_301841333_affe21e/second_pass/review_r01/renders/probe_ext_02_east_birdseye_match.png",
                "audit/massing_house_301841333_affe21e/second_pass/review_r01/renders/probe_ext_03_west_birdseye_match.png",
                "audit/massing_house_301841333_affe21e/second_pass/review_r01/renders/probe_ext_04_courtyard_corner_match.png",
            ],
            "deductions": -0.85,
            "notes": (
                "Strong South courtyard 2+2 central rhythm, clean arched sunburst fanlights, and 0/306 blocked exterior glass faces. "
                "Deducted -0.85 for: (1) East elevation window count mismatches vs bing_birdseye_z21_east_closeup.jpg — SE wing East wall has 2 instead of 3 compact 2F windows and omits the South-bay recessed brick arched niche/doorway, NE wing East wall has 2+2 instead of 3+3 windows, East end bay 1F has a large South window + flush North blue door instead of raised South egress door + small North window; "
                "(2) West elevation NW wing West wall has 2 instead of 3 2F windows vs bing_birdseye_z21_west_closeup.jpg and West end bay 1F uses two large library windows instead of service door + compact window; "
                "(3) All 2F windows across the house are oversized tall rectangles instead of the real building's compact nearly-square upper windows; "
                "(4) 1F arched sunburst windows use a narrower 2x3 lower grid + protruding white limestone keystone sitting higher off the patio vs panhellenic_ddd_exterior_arched_windows.jpg (taller 3x4 lower grid with clean soldier-course brick arch and no white keystone)."
            ),
        },
        "signature_architecture": {
            "score": 1.95,
            "max": 2.5,
            "citations": [
                "audit/massing_house_301841333_affe21e/second_pass/sources/bing_birdseye_z21_south_closeup.jpg",
                "audit/massing_house_301841333_affe21e/second_pass/sources/bing_birdseye_z21_east_closeup.jpg",
                "audit/massing_house_301841333_affe21e/second_pass/sources/bing_birdseye_z21_north_closeup.jpg",
                "audit/massing_house_301841333_affe21e/second_pass/sources/bing_birdseye_z21_west_closeup.jpg",
                "audit/massing_house_301841333_affe21e/second_pass/revision_r01/renders_exterior/ext_02_south_portico_closeup.png",
                "audit/massing_house_301841333_affe21e/second_pass/review_r01/renders/probe_ext_05_portico_steps_closeup.png",
                "audit/massing_house_301841333_affe21e/second_pass/review_r01/renders/probe_ext_06_east_egress_closeup.png",
            ],
            "deductions": -0.55,
            "notes": (
                "Monumental 2-story semicircular 4-column + 2-pilaster classical rotunda portico with dark flat membrane roof, white parapet coping, pure-mesh 3D gleaming gold 'Δ Δ Δ' frieze lettering, double glazed navy front doors, semicircular limestone terrace, iron bistro sets, and North 1-story rear vestibule are very strong. "
                "Deducted -0.55 for: (1) East End brick egress stair enclosure (probe_ext_06) modeled as a half-width flat-topped rectangular box with a flush East blue door instead of the real building's iconic full-width diagonal sloping open-top brick parapet stair descending from a raised South doorway to North grade (bing_birdseye_z21_east_closeup.jpg); "
                "(2) All 6 gables have stark black circular porthole vents mid-tympanum instead of the real building's compact white triangular apex louvers tucked tight under each gable peak (bing_birdseye_z21_*.jpg); "
                "(3) Missing low enclosed SE corner brick terrace wall visible in bing_birdseye_z21_south_closeup.jpg."
            ),
        },
        "proportions_roof_silhouette": {
            "score": 1.80,
            "max": 2.0,
            "citations": [
                "audit/massing_house_301841333_affe21e/second_pass/sources/esri_z19_aerial.png",
                "audit/massing_house_301841333_affe21e/second_pass/sources/esri_z19_gis_overlay.png",
                "audit/massing_house_301841333_affe21e/second_pass/sources/purdue_gis_tridelta.geojson",
                "audit/massing_house_301841333_affe21e/second_pass/revision_r01/renders_exterior/ext_08_top_ortho_roof.png",
                "audit/massing_house_301841333_affe21e/second_pass/review_r01/renders/probe_ext_01_south_birdseye_match.png",
                "audit/massing_house_301841333_affe21e/second_pass/review_r01/renders/probe_ext_02_east_birdseye_match.png",
                "audit/massing_house_301841333_affe21e/second_pass/review_r01/renders/probe_ext_03_west_birdseye_match.png",
            ],
            "deductions": -0.20,
            "notes": (
                "Exact 55-vertex double-cruciform footprint preserved (local_coordinates=true, theta=-4.98 deg), watertight 14-plane double-cross-gabled roof with stepped lower West/East end ridges (9.906 m vs 10.62 m main ridge, matching Purdue GIS Extrution=35 ft / 10.67 m), 8 crisp valleys, and 3 white exhaust fans accurately positioned. "
                "Deducted -0.20 for slightly shallower main gable pitch than the ~32-34 deg triangles in bing_birdseye_z21_south/east/west_closeup.jpg and omitted subtle dark plumbing/attic vents along the north roof slope."
            ),
        },
        "materials_color_depth": {
            "score": 1.15,
            "max": 1.5,
            "citations": [
                "audit/massing_house_301841333_affe21e/second_pass/sources/bing_birdseye_z21_south_closeup.jpg",
                "audit/massing_house_301841333_affe21e/second_pass/sources/bing_birdseye_z21_east_closeup.jpg",
                "audit/massing_house_301841333_affe21e/second_pass/sources/bing_birdseye_z21_west_closeup.jpg",
                "audit/massing_house_301841333_affe21e/second_pass/sources/panhellenic_ddd_exterior_arched_windows.jpg",
                "audit/massing_house_301841333_affe21e/second_pass/review_r01/renders/probe_ext_01_south_birdseye_match.png",
                "audit/massing_house_301841333_affe21e/second_pass/review_r01/renders/probe_ext_03_west_birdseye_match.png",
            ],
            "deductions": -0.35,
            "notes": (
                "0/60 flat 2-node shaders (59 bumped), crisp running-bond masonry relief, clean limestone belt course and sealed corner piers. "
                "Deducted -0.35 for: (1) Roof shingle albedo (DDD_RoofShingle) is far too pale silvery-gray compared to the real building's medium-dark charcoal slate shingles (esri_z19_aerial.png, bing_birdseye_z21_*.jpg); "
                "(2) NW kitchen roof chimney brick is pale cream instead of red-brown terracotta brick (bing_birdseye_z21_west_closeup.jpg); "
                "(3) Brick two-tone contrast on East/North/West lower masonry base walls is too pale/washed out relative to the warmer medium tan-brown lower base visible in bing_birdseye_z21_east_closeup.jpg."
            ),
        },
        "whole_building_consistency": {
            "score": 0.85,
            "max": 1.0,
            "citations": [
                "audit/massing_house_301841333_affe21e/second_pass/review_r01/inspection_report.json",
                "audit/massing_house_301841333_affe21e/second_pass/review_r01/renders/probe_ext_01_south_birdseye_match.png",
                "audit/massing_house_301841333_affe21e/second_pass/review_r01/renders/probe_ext_02_east_birdseye_match.png",
                "audit/massing_house_301841333_affe21e/second_pass/review_r01/renders/probe_ext_03_west_birdseye_match.png",
            ],
            "deductions": -0.15,
            "notes": (
                "Watertight exterior shell, 0 inverted closed shells, 0 exterior SAT defects, clean downspouts/gutters and exact asset contract. "
                "Deducted -0.15 for visual divergence on East/West elevations (window counts, East egress stair, pale roof, black portholes) when matched directly against Bing Bird's Eye z21 obliques."
            ),
        },
    }

    # Interior criteria (5 x 2.0 = 10.0 max)
    interior_criteria = {
        "architectural_layout_circulation_fidelity": {
            "score": 1.45,
            "max": 2.0,
            "citations": [
                "research/second_pass/buildings/massing_house_301841333_affe21e/interior_layout.md",
                "audit/massing_house_301841333_affe21e/second_pass/revision_r01/renders_interior/int_cut_01_floor1.png",
                "audit/massing_house_301841333_affe21e/second_pass/revision_r01/renders_interior/int_cut_02_floor2.png",
                "audit/massing_house_301841333_affe21e/second_pass/review_r01/renders/probe_int_02_1f_central_west_gallery.png",
                "audit/massing_house_301841333_affe21e/second_pass/review_r01/renders/probe_int_04_1f_kitchen_sink_fridges.png",
                "audit/massing_house_301841333_affe21e/second_pass/review_r01/renders/probe_int_05_2f_stair_arrival.png",
                "audit/massing_house_301841333_affe21e/second_pass/review_r01/renders/probe_int_07_2f_east_stair_and_suite.png",
                "audit/massing_house_301841333_affe21e/second_pass/review_r01/renders/probe_int_08_2f_bedroom201_reverse.png",
            ],
            "deductions": -0.55,
            "notes": (
                "Logical 2-story sorority house layout contained strictly within the double-cruciform footprint (1F Foyer, SW Parlor, Library, NW Kitchen, SE Dining, NE Chapter Hall, East Director Suite/Stair; 2F Overlook Gallery, 10 Bedrooms, 2 Communal Spa Baths, Laundry, East Stair). "
                "Deducted -0.55 for: (1) Furniture directly blocking exterior windows in 3 zones — 1F Central-West Gallery tall bookcase blocks 80% of the North window (probe_int_02), 1F NW Kitchen twin refrigerators overlap the North window (probe_int_04), and 2F bedroom headboards block exterior windows (probe_int_08); "
                "(2) 1F Central-West Gallery omits the planned Formal Powder Room & Coat/Composite Gallery (leaving a barren room) and North Rear Vestibule omits planned coat bench & mail cubbies (probe_int_01); "
                "(3) Awkward doubled side-by-side newel posts with cantilevered colliding oak caps at BOTH 2F stairwell landings (probe_int_05, probe_int_07)."
            ),
        },
        "furnishings_fixtures_equipment_realism": {
            "score": 1.30,
            "max": 2.0,
            "citations": [
                "audit/massing_house_301841333_affe21e/second_pass/revision_r01/renders_interior/int_05_1f_nw_commercial_kitchen.png",
                "audit/massing_house_301841333_affe21e/second_pass/revision_r01/renders_interior/int_09_2f_bedroom_201.png",
                "audit/massing_house_301841333_affe21e/second_pass/revision_r01/renders_interior/int_10_2f_spa_bath_west.png",
                "audit/massing_house_301841333_affe21e/second_pass/revision_r01/renders_interior/int_11_2f_laundry_room.png",
                "audit/massing_house_301841333_affe21e/second_pass/revision_r01/renders_interior/int_12_1f_east_tv_lounge.png",
                "audit/massing_house_301841333_affe21e/second_pass/review_r01/renders/probe_int_01_foyer_stair_base.png",
                "audit/massing_house_301841333_affe21e/second_pass/review_r01/renders/probe_int_03_1f_director_suite.png",
                "audit/massing_house_301841333_affe21e/second_pass/review_r01/renders/probe_int_04_1f_kitchen_sink_fridges.png",
            ],
            "deductions": -0.70,
            "notes": (
                "SW Parlor fireplace/sofas/rugs, SE Dining banquet tables/chairs, and West Library table/bookcases look clean. "
                "Deducted -0.70 for: (1) 1F NW Commercial Kitchen 3-compartment sink is a solid flat-topped stainless slab with zero hollowed basins and zero faucet/sprayer, plus empty walls lacking prep counters/shelving (probe_int_04); "
                "(2) 2F Spa Bathrooms have flat un-recessed disc vanity sinks over a featureless monolithic white box with zero cabinet doors/pulls/toe-kick, and bare white shower/toilet stalls (int_10); "
                "(3) 2F Laundry Room has plain white-cube washers with pasted grey discs (no recessed drum doors/controls), blocky towel slabs, and unbracketed shelf (int_11); "
                "(4) All 10 2F bedrooms + 1F Director Suite use completely blank solid-box dressers (zero drawers/pulls/toe-kick), sharp rectangular box beds, and zero nightstands/wardrobes (probe_int_03, int_09); "
                "(5) 1F East TV Lounge sofa sits stranded perpendicular to the TV disconnected from the rug (int_12); Foyer floral arrangement uses flat pastel discs on sticks (probe_int_01)."
            ),
        },
        "materials_lighting_trim_signage": {
            "score": 1.55,
            "max": 2.0,
            "citations": [
                "audit/massing_house_301841333_affe21e/second_pass/review_r01/inspection_report.json",
                "audit/massing_house_301841333_affe21e/second_pass/review_r01/renders/probe_int_01_foyer_stair_base.png",
                "audit/massing_house_301841333_affe21e/second_pass/review_r01/renders/probe_int_06_2f_spa_bath_closeup.png",
                "audit/massing_house_301841333_affe21e/second_pass/review_r01/renders/probe_int_08_2f_bedroom201_reverse.png",
            ],
            "deductions": -0.45,
            "notes": (
                "44/44 invisible native Cycles AREA lights across all ray types, 0/60 flat 2-node shaders, 4/4 packed RGBA textures (Crest, Composite, Landscape, WovenRug) with 0 mirrored primary UVs, warm hardwood & checkered marble floors. "
                "Deducted -0.45 for: (1) Broken/gapped crown molding chopped into disconnected segments above bedroom windows (probe_int_08) and 10-15 cm cutback gaps on both baseboards and crown molding at outside 2F corridor corners (probe_int_06); "
                "(2) Vast barren plaster walls across Grand Foyer East wall, Central-West Gallery, Director's Suite, 2F corridors, and bedrooms lacking wall art, composites, wainscoting, or sconces."
            ),
        },
        "zero_clipping_floating_errors": {
            "score": 1.00,
            "max": 2.0,
            "citations": [
                "audit/massing_house_301841333_affe21e/second_pass/review_r01/inspection_report.json",
            ],
            "deductions": -1.00,
            "notes": (
                "0/6,913 inverted closed shells, 0/306 blocked exterior glazing faces, 0 diff-mat/cross-obj SAT overlaps. "
                "Deducted -1.00 for concrete technical gate failures caught by independent Blender 5.3.1 audit: "
                "(1) 19 islands floating >25 mm (and 296 total >18 mm) — including a ceiling flush-mount light fixture (DDD_Brass + DDD_LampWarm) floating 483.4 mm in mid-air inside the open East Egress Stairwell cutout at uv=(25.2, 2.5), z=3.54..3.694; 10 potted-plant foliage clusters floating 64.5-73.4 mm detached across 5 plants; 2 SW parlor fireplace logs floating 34.3-66.7 mm; 1 3.11 m kitchen range chrome bar floating 44.0 mm with no brackets; 4 twin fridge chrome vertical door handles floating 36.1 mm with no standoffs; plus 277 additional islands floating 18-25 mm (bedroom desk lamps/chairs/cushions); "
                "(2) 11 same-normal coplanar SAT overlaps at BOTH 4 mm & 6 mm in DDD_InteriorFurnishings:DDD_FireLog (dist=0.0 mm, 0.23-0.95 cm2)."
            ),
        },
        "cutaway_and_room_by_room_polish": {
            "score": 1.40,
            "max": 2.0,
            "citations": [
                "audit/massing_house_301841333_affe21e/second_pass/revision_r01/renders_interior/int_cut_01_floor1.png",
                "audit/massing_house_301841333_affe21e/second_pass/revision_r01/renders_interior/int_cut_02_floor2.png",
                "audit/massing_house_301841333_affe21e/second_pass/review_r01/renders/probe_int_02_1f_central_west_gallery.png",
                "audit/massing_house_301841333_affe21e/second_pass/review_r01/renders/probe_int_03_1f_director_suite.png",
                "audit/massing_house_301841333_affe21e/second_pass/review_r01/renders/probe_int_04_1f_kitchen_sink_fridges.png",
            ],
            "deductions": -0.60,
            "notes": (
                "Clean uncropped 1F & 2F floorplan cutaways (int_cut_01/02) and attractive SW Parlor, SE Dining, and 2F Gallery Lounge views. "
                "Deducted -0.60 because unrendered rooms (1F Central-West Gallery, 1F Director Suite, 1F Kitchen sink/fridge wall, 2F East Stairwell) exposed window-blocking furniture, barren expanses, blank box furniture, and floating fixtures when independently probed."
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
        "sha256_verified": insp["asset_sha256"] == "b28a295bcd2f7a9c66726653fe10ac860fb798f9825e8d86481687ca19ee1407",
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
        "no_unresolved_material_exterior_discrepancies": False,
        "no_unresolved_material_interior_discrepancies": False,
    }

    findings = [
        {
            "id": "R01-F01",
            "severity": "critical",
            "scope": "interior_and_technical",
            "location": "1F/2F East Stairwell uv=(25.2,2.5,3.54..3.69), 5 Potted Plants, SW Parlor Fireplace uv=(-16.6,2.9), NW Kitchen Range/Fridges, 2F Bedroom Desks/Chairs",
            "summary": "19 floating islands (>25 mm, up to 483.4 mm) + 296 floating (>18 mm) + 11 same-normal SAT overlaps in DDD_FireLog.",
            "required_fix": (
                "Remove/relocate the ceiling flush-mount light fixture (DDD_Brass + DDD_LampWarm) floating 483.4 mm in mid-air inside the open East Egress Stairwell hole at uv=(25.2, 2.5), z=3.54..3.694; "
                "re-attach detached potted plant foliage clusters (64.5-73.4 mm across 5 plants); add mounting brackets to the 3.11 m kitchen range chrome rail (44.0 mm at uv=(-18.8, 4.42)) and standoffs to all 4 twin fridge chrome handles (36.1 mm at uv=(-12.56..-11.34, 12.7)); "
                "seat & separate SW parlor fireplace logs (currently floating 34.3-66.7 mm AND causing 11 same-normal coplanar SAT overlaps at 4/6 mm); and tighten all remaining 18-25 mm desk/chair/lamp gaps so independent floating audit at 18 mm hits literal 0 and strict 4/6 mm SAT hits 0/0/0."
            ),
        },
        {
            "id": "R01-F02",
            "severity": "major",
            "scope": "exterior",
            "location": "East Elevation (SE/NE wings & East End), West Elevation (NW wing & West End), All 2F Windows, South/SE 1F Arched Sunburst Windows",
            "summary": "East & West elevation window counts, 2F window proportions, and 1F arched sunburst window grids/keystones diverge from real sources.",
            "required_fix": (
                "Per bing_birdseye_z21_east_closeup.jpg & west_closeup.jpg: upgrade SE wing East wall from 2 to 3 compact 2F windows (and add the recessed brick arched opening/niche on the South 1F bay alongside the 2 arched sunburst windows); "
                "upgrade NE wing East wall from 2+2 to 3+3 compact windows; upgrade NW wing West wall from 2 to 3 compact 2F windows; adjust West End Bay 1F to a service door + compact window; "
                "scale all 2F windows house-wide to compact nearly-square proportions tucked close to the cornice (~1.05x1.15 m); and per panhellenic_ddd_exterior_arched_windows.jpg make 1F arched sunburst windows taller/lower toward the patio with a 3-col x 4-row lower muntin grid and clean soldier-course brick arch (remove protruding white limestone keystones)."
            ),
        },
        {
            "id": "R01-F03",
            "severity": "major",
            "scope": "exterior",
            "location": "East End Gable 1F Egress Stair (u=+28.4, v=-4.5..+5.2) & All 6 Triangular Gable Peaks",
            "summary": "East End egress stair modeled as a half-width flat box w/ flush blue door instead of full-width diagonal sloping brick parapet stair; all 6 gables use black circular portholes instead of white triangular apex louvers.",
            "required_fix": (
                "Replace the flat-topped half-width East brick box + flush blue door (probe_ext_06) with the real building's full-width diagonal sloping open-top brick egress stair parapet wall descending from a raised South-side landing door down to North grade (bing_birdseye_z21_east_closeup.jpg, south_closeup.jpg), with a single small North 1F window; "
                "replace all 6 dark circular porthole gable vents with compact white triangular apex louvers tucked tight into each gable peak under the white rakes; and add the low SE South-gable corner brick patio wall visible in bing_birdseye_z21_south_closeup.jpg."
            ),
        },
        {
            "id": "R01-F04",
            "severity": "major",
            "scope": "exterior",
            "location": "Roof Shingles (DDD_Roofs), NW Kitchen Chimney (u~-19, v~+9), Lower Masonry Base",
            "summary": "Roof shingles are far too pale silvery-gray, NW kitchen chimney is cream instead of red-brown terracotta brick, and East/North/West masonry base contrast is too washed out.",
            "required_fix": (
                "Darken DDD_RoofShingle to authentic medium-dark charcoal slate gray matching esri_z19_aerial.png & bing_birdseye_z21_*.jpg, add subtle dark north-slope plumbing/attic vent caps, and slightly refine main roof pitch (~30-33 deg within GIS 35 ft envelope); "
                "re-material the NW kitchen roof chimney to red-brown terracotta brick (bing_birdseye_z21_west_closeup.jpg); and deepen the East/North/West lower masonry base tone while keeping South courtyard brick warm pale cream-buff (panhellenic_ddd_exterior_arched_windows.jpg)."
            ),
        },
        {
            "id": "R01-F05",
            "severity": "major",
            "scope": "interior",
            "location": "1F Central-West Gallery uv=(-7.2,+7.3), 1F NW Kitchen uv=(-12.0,+12.7), 2F Bedrooms (Rm201..210)",
            "summary": "Tall interior furniture directly blocks exterior windows in 3 zones (probe_int_02, probe_int_04, probe_int_08).",
            "required_fix": (
                "Relocate the 1F Central-West Gallery tall bookcase off the North exterior window onto a solid side wall; "
                "relocate the 1F NW Kitchen twin commercial refrigerators clear of the North exterior window onto a solid wall; "
                "and re-orient/reposition all 2F bedroom beds (including Rm201 South-East corner in probe_int_08) so zero headboards overlap or block any exterior window."
            ),
        },
        {
            "id": "R01-F06",
            "severity": "major",
            "scope": "interior",
            "location": "2F Central Stairwell Landing (probe_int_05), 2F East Stairwell Landing (probe_int_07), 2F Bedroom Crown & Corridor Corners (probe_int_06, probe_int_08)",
            "summary": "Doubled side-by-side newel posts with cantilevered colliding oak caps at BOTH 2F stairwell landings, plus segmented/gapped crown molding and cutback corridor-corner trim.",
            "required_fix": (
                "Merge doubled adjacent newel posts at both 2F central and East stairwell landings into single clean corner newel posts where sloped stair rails and horizontal balustrades join seamlessly; "
                "fix segmented/gapped white crown molding above bedroom windows (probe_int_08) and extend baseboards & crown molding cleanly to outside corridor corners (probe_int_06) with zero gaps."
            ),
        },
        {
            "id": "R01-F07",
            "severity": "major",
            "scope": "interior",
            "location": "1F NW Commercial Kitchen (probe_int_04, int_05), 2F West & East Communal Spa Bathrooms (int_10), 2F Chapter Laundry Room (int_11)",
            "summary": "Flat un-recessed solid-slab sinks in Kitchen and 2F Spa Baths, monolithic blank vanity cabinets, and flat-disc cube washers in Laundry Room.",
            "required_fix": (
                "In 1F NW Kitchen: carve true recessed hollowed 3-compartment stainless sink basins with gooseneck pre-rinse sprayer/faucet, add stainless wall shelving, perimeter prep counters, and range control knobs/oven doors; "
                "in BOTH 2F Spa Bathrooms: carve true hollowed recessed porcelain vanity basins with chrome faucets, add shaker vanity cabinet doors/pulls/toe-kick, detailed toilets/paper holders inside stalls, and visible chrome showerheads, mixer valves, glass/curtain rods & niches inside showers (and render inside stalls/showers in revision_r02); "
                "in 2F Laundry: upgrade the 3 washers into realistic washer/dryer units with recessed glass drum doors, control panels, brackets under the detergent shelf, and softer rounded folded towel stacks + baskets."
            ),
        },
        {
            "id": "R01-F08",
            "severity": "major",
            "scope": "interior",
            "location": "1F Central-West Gallery (probe_int_02), 1F Grand Foyer & North Vestibule (probe_int_01), 1F East TV Lounge (int_12), 1F Director Suite (probe_int_03), 2F Bedrooms (int_09, probe_int_08)",
            "summary": "Barren rooms & missing program items (no 1F Powder Room / vestibule bench, awkward TV lounge sofa layout, blank solid-box dressers with zero drawers/pulls, sparse bedroom/foyer walls).",
            "required_fix": (
                "Complete 1F Central-West Gallery per interior_layout.md (add Formal Powder Room with recessed vanity/mirror/toilet + furnished Coat/Composite Gallery) and add coat bench & mail cubbies in the North Rear Vestibule; "
                "re-arrange 1F East TV Lounge sofas naturally facing the media console & TV on the rug; "
                "upgrade ALL dressers in 1F Director Suite & 2F Bedrooms with paneled drawer fronts, brass pulls & toe-kicks, add nightstands w/ lamps, closets/wardrobes, multi-layered bedding (folded duvet, throw, 2 sculpted pillows) & framed wall art; "
                "and enrich 1F Grand Foyer East wall with framed Chapter Composite/Crest, console/bench, and a sculpted organic floral bouquet."
            ),
        },
    ]

    all_gates_pass = all(gates.values())
    accepted = bool(ext_score == 10.0 and int_score == 10.0 and overall_score == 10.0 and all_gates_pass and len(findings) == 0)

    result = {
        "building_id": BUILDING_ID,
        "revision": "revision_r01",
        "review_revision": "review_r01",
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
                "audit/massing_house_301841333_affe21e/second_pass/sources/README.md",
                "audit/massing_house_301841333_affe21e/second_pass/sources/esri_z19_aerial.png",
                "audit/massing_house_301841333_affe21e/second_pass/sources/esri_z19_gis_overlay.png",
                "audit/massing_house_301841333_affe21e/second_pass/sources/osm_way_301841333.json",
                "audit/massing_house_301841333_affe21e/second_pass/sources/purdue_gis_tridelta.geojson",
                "audit/massing_house_301841333_affe21e/second_pass/sources/bing_birdseye_south_looking_north.jpg",
                "audit/massing_house_301841333_affe21e/second_pass/sources/bing_birdseye_z21_south_closeup.jpg",
                "audit/massing_house_301841333_affe21e/second_pass/sources/bing_birdseye_east_looking_west.jpg",
                "audit/massing_house_301841333_affe21e/second_pass/sources/bing_birdseye_z21_east_closeup.jpg",
                "audit/massing_house_301841333_affe21e/second_pass/sources/bing_birdseye_north_looking_south.jpg",
                "audit/massing_house_301841333_affe21e/second_pass/sources/bing_birdseye_z21_north_closeup.jpg",
                "audit/massing_house_301841333_affe21e/second_pass/sources/bing_birdseye_west_looking_east.jpg",
                "audit/massing_house_301841333_affe21e/second_pass/sources/bing_birdseye_z21_west_closeup.jpg",
                "audit/massing_house_301841333_affe21e/second_pass/sources/panhellenic_ddd_collage.jpg",
                "audit/massing_house_301841333_affe21e/second_pass/sources/panhellenic_ddd_exterior_arched_windows.jpg",
            ],
            "research_dossier": [
                "research/second_pass/buildings/massing_house_301841333_affe21e/README.md",
                "research/second_pass/buildings/massing_house_301841333_affe21e/coverage_matrix.md",
                "research/second_pass/buildings/massing_house_301841333_affe21e/interior_layout.md",
                "research/second_pass/buildings/massing_house_301841333_affe21e/discrepancy_checklist.md",
                "research/second_pass/buildings/massing_house_301841333_affe21e/viewpoint_log.json",
            ],
            "independent_audit_report": f"audit/{BUILDING_ID}/second_pass/review_r01/inspection_report.json",
            "independent_audit_script": f"audit/{BUILDING_ID}/second_pass/review_r01/inspect_and_render.py",
        },
        "reviewed_views": {
            "builder_exterior_renders": [
                "revision_r01/renders_exterior/ext_01_south_front_hero.png",
                "revision_r01/renders_exterior/ext_02_south_portico_closeup.png",
                "revision_r01/renders_exterior/ext_03_se_oblique_birdseye.png",
                "revision_r01/renders_exterior/ext_04_sw_oblique_birdseye.png",
                "revision_r01/renders_exterior/ext_05_east_elevation.png",
                "revision_r01/renders_exterior/ext_06_west_elevation.png",
                "revision_r01/renders_exterior/ext_07_north_rear_oblique.png",
                "revision_r01/renders_exterior/ext_08_top_ortho_roof.png",
            ],
            "builder_interior_renders": [
                "revision_r01/renders_interior/int_01_1f_grand_foyer_stair.png",
                "revision_r01/renders_interior/int_02_1f_sw_parlor_fireplace.png",
                "revision_r01/renders_interior/int_03_1f_sw_parlor_arched_win.png",
                "revision_r01/renders_interior/int_04_1f_west_library.png",
                "revision_r01/renders_interior/int_05_1f_nw_commercial_kitchen.png",
                "revision_r01/renders_interior/int_06_1f_se_formal_dining.png",
                "revision_r01/renders_interior/int_07_1f_ne_chapter_hall.png",
                "revision_r01/renders_interior/int_08_2f_central_gallery_lounge.png",
                "revision_r01/renders_interior/int_09_2f_bedroom_201.png",
                "revision_r01/renders_interior/int_10_2f_spa_bath_west.png",
                "revision_r01/renders_interior/int_11_2f_laundry_room.png",
                "revision_r01/renders_interior/int_12_1f_east_tv_lounge.png",
                "revision_r01/renders_interior/int_cut_01_floor1.png",
                "revision_r01/renders_interior/int_cut_02_floor2.png",
            ],
            "independent_verification_probes": [
                "review_r01/renders/probe_ext_01_south_birdseye_match.png",
                "review_r01/renders/probe_ext_02_east_birdseye_match.png",
                "review_r01/renders/probe_ext_03_west_birdseye_match.png",
                "review_r01/renders/probe_ext_04_courtyard_corner_match.png",
                "review_r01/renders/probe_ext_05_portico_steps_closeup.png",
                "review_r01/renders/probe_ext_06_east_egress_closeup.png",
                "review_r01/renders/probe_int_01_foyer_stair_base.png",
                "review_r01/renders/probe_int_02_1f_central_west_gallery.png",
                "review_r01/renders/probe_int_03_1f_director_suite.png",
                "review_r01/renders/probe_int_04_1f_kitchen_sink_fridges.png",
                "review_r01/renders/probe_int_05_2f_stair_arrival.png",
                "review_r01/renders/probe_int_06_2f_spa_bath_closeup.png",
                "review_r01/renders/probe_int_07_2f_east_stair_and_suite.png",
                "review_r01/renders/probe_int_08_2f_bedroom201_reverse.png",
            ],
        },
        "findings": findings,
        "uncertainties": [
            "Lower SW wing West wall ground-floor windows are partially occluded by mature deciduous tree canopy in bing_birdseye_z21_west_closeup.jpg and bing_birdseye_z21_south_closeup.jpg.",
            "No published interior floor plan or chapter room photography beyond a small crop in panhellenic_ddd_collage.jpg is publicly available; interior room layout is evaluated for architectural plausibility, completeness, fixture realism, trim continuity, and zero defects.",
            "Exact Purdue parcel address discrepancy (1200 Tower Dr vs legacy 898 Tower Dr panorama label) remains documented in manifest source_metadata, though building identity (Purdue GIS FID 627 SODDD / OSM Way 301841333) is 100% confirmed.",
        ],
        "gates": gates,
        "acceptance_threshold": 10.0,
        "threshold_approval": None,
        "accepted": accepted,
    }

    with open(RESULT_PATH, "w") as f:
        json.dump(result, f, indent=2)
    print(f"Wrote {RESULT_PATH}: ext={ext_score}/10, int={int_score}/10, overall={overall_score}/10, accepted={accepted}")
    return result


if __name__ == "__main__":
    evaluate()
