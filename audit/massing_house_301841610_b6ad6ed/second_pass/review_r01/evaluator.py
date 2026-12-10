"""Independent evaluator for R216 Evans Scholars House (massing_house_301841610_b6ad6ed) review_r01.
Reads inspection_report.json, computes rubric totals, evaluates all strict 10.0/10.0 gates, and writes result.json.
"""
import datetime
import json
import os

REPO_ROOT = "/Users/tobin/Documents/Code/Blender/PurdueMap"
BUILDING_ID = "massing_house_301841610_b6ad6ed"
REVIEW_DIR = os.path.join(REPO_ROOT, "audit", BUILDING_ID, "second_pass", "review_r01")
INSPECTION_PATH = os.path.join(REVIEW_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(REVIEW_DIR, "result.json")


def evaluate():
    with open(INSPECTION_PATH, "r") as f:
        insp = json.load(f)

    exterior_criteria = {
        "windows_and_openings": {
            "score": 2.60,
            "max": 3.0,
            "citations": [
                "audit/massing_house_301841610_b6ad6ed/second_pass/sources/closeup_east_portico_cupola.jpg",
                "audit/massing_house_301841610_b6ad6ed/second_pass/sources/closeup_south_parking_facade.jpg",
                "audit/massing_house_301841610_b6ad6ed/second_pass/sources/closeup_north_golf_rear.jpg",
                "audit/massing_house_301841610_b6ad6ed/second_pass/revision_r01/renders_exterior/ext_01_east_portico_hero.png",
                "audit/massing_house_301841610_b6ad6ed/second_pass/revision_r01/renders_exterior/ext_04_south_parking_awning.png",
                "audit/massing_house_301841610_b6ad6ed/second_pass/review_r01/renders/r01_probe_ext_02_south_awning_brick.png",
                "audit/massing_house_301841610_b6ad6ed/second_pass/review_r01/renders/r01_probe_int_05_2f_east_spa_bath.png",
            ],
            "deductions": -0.40,
            "notes": (
                "Clean 2-story 6-over-6 colonial window rhythm across all 4 elevations with 0/312 blocked glazing faces and crisp white sashes/sills/lintels. "
                "Deducted -0.40 for bright mint/sage shutters instead of deep dark Evans forest green (and bright shutters contrasting against real restraint in closeup_south_parking_facade.jpg), "
                "plus clear unfrosted glazing on the 2F East Spa Bath exterior window (int_14, r01_probe_int_05)."
            ),
        },
        "signature_architecture": {
            "score": 2.05,
            "max": 2.5,
            "citations": [
                "audit/massing_house_301841610_b6ad6ed/second_pass/sources/closeup_east_portico_cupola.jpg",
                "audit/massing_house_301841610_b6ad6ed/second_pass/sources/closeup_south_parking_facade.jpg",
                "audit/massing_house_301841610_b6ad6ed/second_pass/sources/closeup_north_golf_rear.jpg",
                "audit/massing_house_301841610_b6ad6ed/second_pass/revision_r01/renders_exterior/ext_02_east_portico_closeup.png",
                "audit/massing_house_301841610_b6ad6ed/second_pass/revision_r01/renders_exterior/ext_08_ne_chimney_cupola_hvac.png",
                "audit/massing_house_301841610_b6ad6ed/second_pass/review_r01/renders/r01_probe_ext_01_east_birdseye_match.png",
                "audit/massing_house_301841610_b6ad6ed/second_pass/review_r01/renders/r01_probe_ext_03_north_patio_hvac.png",
            ],
            "deductions": -0.45,
            "notes": (
                "Strong architectural geometry: iconic East pedimented portico w/ brick corner piers, 4 Tuscan columns & balustrades; East cross-ridge white louvered cupola w/ spun-gold dome & brass finial; "
                "tall stepped NE chimney w/ stone medallion & twin flue pots; South curved barrel awning + 3 walkways; North sloped terrace awning + NW concrete patio deck w/ railing & bistro sets. "
                "Deducted -0.45 for: (1) East pediment crest mounted on a square bordered panel with text clipping the top green rim instead of a circular medallion (ext_02, r01_probe_ext_01); "
                "(2) Barely-legible faint pale-gray monument sign text (ext_01); (3) Featureless plain-cube NE HVAC condensers lacking side louvers & top fan grilles (r01_probe_ext_03); "
                "(4) Tiny low-poly 3-ball foundation shrubs (r01_probe_ext_02)."
            ),
        },
        "proportions_roof_silhouette": {
            "score": 1.90,
            "max": 2.0,
            "citations": [
                "audit/massing_house_301841610_b6ad6ed/second_pass/sources/google_z20_aerial.png",
                "audit/massing_house_301841610_b6ad6ed/second_pass/sources/google_z20_aerial_osm_overlay.png",
                "audit/massing_house_301841610_b6ad6ed/second_pass/sources/purdue_gis_evans_scholars.geojson",
                "audit/massing_house_301841610_b6ad6ed/second_pass/revision_r01/renders_exterior/ext_09_top_ortho_roof.png",
            ],
            "deductions": -0.10,
            "notes": (
                "Exact 18-vertex orthogonal H-plan footprint preserved (local_coordinates=true, theta=-21.801 deg), exact Purdue GIS 31 ft (9.45 m) main ridge height, "
                "hipped cross-wings + East gable portico + cupola at East cross-ridge + 5 central-spine roof vents matching google_z20_aerial.png closely. "
                "Deducted -0.10 for featureless smooth roof slopes lacking shingle relief/ridge-cap visual articulation."
            ),
        },
        "materials_color_depth": {
            "score": 0.60,
            "max": 1.5,
            "citations": [
                "audit/massing_house_301841610_b6ad6ed/second_pass/review_r01/inspection_report.json",
                "audit/massing_house_301841610_b6ad6ed/second_pass/sources/closeup_east_portico_cupola.jpg",
                "audit/massing_house_301841610_b6ad6ed/second_pass/sources/closeup_south_parking_facade.jpg",
                "audit/massing_house_301841610_b6ad6ed/second_pass/review_r01/renders/r01_probe_ext_01_east_birdseye_match.png",
                "audit/massing_house_301841610_b6ad6ed/second_pass/review_r01/renders/r01_probe_ext_02_south_awning_brick.png",
            ],
            "deductions": -0.90,
            "notes": (
                "0/61 flat 2-node shaders (59 bumped), clean white cornices and spun-gold dome. "
                "Major -0.90 deduction for shader coordinate and palette bugs confirmed by independent node audit: "
                "(1) ES_RedBrick feeds Object coordinates into ShaderNodeTexBrick, producing bright pink-and-white vertical pinstripes across ALL exterior brick walls, piers & chimney instead of deep warm Georgian red-russet horizontal running-bond brick; "
                "(2) ES_ShingleRoof feeds Object coordinates and renders as pale featureless light-gray instead of medium-dark charcoal-slate architectural shingles; "
                "(3) South barrel awning, North terrace awning & shutters render as pastel mint/sage green instead of deep dark Evans forest green."
            ),
        },
        "whole_building_consistency": {
            "score": 0.75,
            "max": 1.0,
            "citations": [
                "audit/massing_house_301841610_b6ad6ed/second_pass/review_r01/inspection_report.json",
                "audit/massing_house_301841610_b6ad6ed/second_pass/review_r01/renders/r01_probe_ext_01_east_birdseye_match.png",
                "audit/massing_house_301841610_b6ad6ed/second_pass/review_r01/renders/r01_probe_ext_03_north_patio_hvac.png",
            ],
            "deductions": -0.25,
            "notes": (
                "Spotless core geometry hygiene (0/0/0 SAT 4/6 mm, 0/7,761 inverted closed shells, 0/4,355 floating at 18/25 mm). "
                "Deducted -0.25 for strong visual palette/texture divergence (vertical pink brick stripes, pale smooth roof, mint awnings) vs real Bird's Eye obliques, "
                "plus /tmp/ filepaths retained on all 6 packed image datablocks."
            ),
        },
    }

    interior_criteria = {
        "architectural_layout_circulation_fidelity": {
            "score": 1.50,
            "max": 2.0,
            "citations": [
                "research/second_pass/buildings/massing_house_301841610_b6ad6ed/interior_layout.md",
                "audit/massing_house_301841610_b6ad6ed/second_pass/revision_r01/renders_interior/int_08_1f_director_suite.png",
                "audit/massing_house_301841610_b6ad6ed/second_pass/revision_r01/renders_interior/int_10_2f_east_stair_overlook.png",
                "audit/massing_house_301841610_b6ad6ed/second_pass/revision_r01/renders_interior/int_cut_01_floor1.png",
                "audit/massing_house_301841610_b6ad6ed/second_pass/revision_r01/renders_interior/int_cut_02_floor2.png",
                "audit/massing_house_301841610_b6ad6ed/second_pass/review_r01/renders/r01_probe_int_01_director_bed_door.png",
                "audit/massing_house_301841610_b6ad6ed/second_pass/review_r01/renders/r01_probe_int_02_director_ensuite_bath.png",
                "audit/massing_house_301841610_b6ad6ed/second_pass/review_r01/renders/r01_probe_int_04_2f_west_spa_bath.png",
            ],
            "deductions": -0.50,
            "notes": (
                "Complete walkable 2-story collegiate house program strictly inside footprint with zero furniture blocking exterior windows and clean single corner stairwell newels. "
                "Deducted -0.50 for: (1) 1F Director's Suite queen bed headboard directly blocking the En-Suite Bath south door (r01_probe_int_01); "
                "(2) 2F West Spa Bath ajar Stall #1 door swinging directly across the bathroom entry door (r01_probe_int_04); "
                "(3) 1F Director's En-Suite Bath missing a shower/tub (r01_probe_int_02); (4) Vast completely barren 2F East & West stairwell overlook landings (int_10, int_cut_02)."
            ),
        },
        "furnishings_fixtures_equipment_realism": {
            "score": 1.35,
            "max": 2.0,
            "citations": [
                "audit/massing_house_301841610_b6ad6ed/second_pass/revision_r01/renders_interior/int_01_1f_east_trophy_foyer.png",
                "audit/massing_house_301841610_b6ad6ed/second_pass/revision_r01/renders_interior/int_04_1f_formal_dining_hall.png",
                "audit/massing_house_301841610_b6ad6ed/second_pass/revision_r01/renders_interior/int_05_1f_commercial_kitchen.png",
                "audit/massing_house_301841610_b6ad6ed/second_pass/revision_r01/renders_interior/int_06_1f_game_billiards_lounge.png",
                "audit/massing_house_301841610_b6ad6ed/second_pass/revision_r01/renders_interior/int_07_1f_powder_room_vanity.png",
                "audit/massing_house_301841610_b6ad6ed/second_pass/revision_r01/renders_interior/int_09_1f_laundry_caddie_lockers.png",
            ],
            "deductions": -0.65,
            "notes": (
                "Strong 3-sink shaker vanities in 2F Spa Baths, carved 3-comp kitchen sink, detailed 4-drawer dressers & wardrobes in bedrooms, grounded fireplace grate & beveled laundry washers. "
                "Deducted -0.65 for: (1) 1F Guest Powder Room vanity is a completely blank monolithic white box with zero shaker doors/pulls/toe-kick (int_07); "
                "(2) Foyer & Dining tabletop floral urns are faceted low-poly mint-green spheres (int_01, int_04); "
                "(3) Commercial kitchen coffee station is a plain white cube with a black rectangle (int_05); "
                "(4) Billiards table pockets sit like flat black pucks on top of rails & TV console is a blank featureless box (int_06); "
                "(5) Caddie golf bags are plain green octagons with 3 straight sticks & laundry shelf brackets are stark black blocks (int_09)."
            ),
        },
        "materials_lighting_trim_signage": {
            "score": 1.25,
            "max": 2.0,
            "citations": [
                "audit/massing_house_301841610_b6ad6ed/second_pass/review_r01/inspection_report.json",
                "audit/massing_house_301841610_b6ad6ed/second_pass/revision_r01/renders_interior/int_02_1f_ne_fireside_great_room.png",
                "audit/massing_house_301841610_b6ad6ed/second_pass/revision_r01/renders_interior/int_05_1f_commercial_kitchen.png",
                "audit/massing_house_301841610_b6ad6ed/second_pass/revision_r01/renders_interior/int_14_2f_east_spa_bath_showers.png",
                "audit/massing_house_301841610_b6ad6ed/second_pass/review_r01/renders/r01_probe_int_01_director_bed_door.png",
                "audit/massing_house_301841610_b6ad6ed/second_pass/review_r01/renders/r01_probe_int_05_2f_east_spa_bath.png",
            ],
            "deductions": -0.75,
            "notes": (
                "45/45 invisible Cycles AREA lights across all ray types, 6/6 packed RGBA textures with 0 mirrored primary UVs, sharp chapter crest/composite/golf art. "
                "Deducted -0.75 for: (1) Object-coord vertical pinstripe bug in ES_Firebrick (int_02) and ES_SubwayTile (kitchen backsplash int_05 & 2F walk-in showers r01_probe_int_05); "
                "(2) Strong wavy diagonal zebra-ripple distortion on ES_OakFloor & wood furniture grain across all rooms (int_01-04, int_06, int_10-12); "
                "(3) ~2.5 m missing crown molding gap directly above the NE Fireside Great Room fireplace crest (int_02) & outside-corner trim cutback gaps in Director's Suite (r01_probe_int_01); "
                "(4) Clear unfrosted window glass in 2F East Spa Bath (r01_probe_int_05)."
            ),
        },
        "zero_clipping_floating_errors": {
            "score": 1.85,
            "max": 2.0,
            "citations": [
                "audit/massing_house_301841610_b6ad6ed/second_pass/review_r01/inspection_report.json",
                "audit/massing_house_301841610_b6ad6ed/second_pass/review_r01/renders/r01_probe_int_01_director_bed_door.png",
                "audit/massing_house_301841610_b6ad6ed/second_pass/review_r01/renders/r01_probe_int_04_2f_west_spa_bath.png",
            ],
            "deductions": -0.15,
            "notes": (
                "SPOTLESS core technical geometry gates: 0/0/0 strict BVH SAT (4/6 mm), 0/7,761 inverted closed shells, 0/4,355 floating at 18/25 mm, 0/312 blocked glazing, 0/36 mirrored primary UVs. "
                "Minor -0.15 deduction for functional doorway collisions (Director's queen headboard blocking En-Suite Bath door & ajar Stall #1 door swinging across 2F West Spa Bath entry door) and /tmp/ packed image paths."
            ),
        },
        "cutaway_and_room_by_room_polish": {
            "score": 1.45,
            "max": 2.0,
            "citations": [
                "audit/massing_house_301841610_b6ad6ed/second_pass/revision_r01/renders_interior/int_14_2f_east_spa_bath_showers.png",
                "audit/massing_house_301841610_b6ad6ed/second_pass/revision_r01/renders_interior/int_cut_01_floor1.png",
                "audit/massing_house_301841610_b6ad6ed/second_pass/revision_r01/renders_interior/int_cut_02_floor2.png",
                "audit/massing_house_301841610_b6ad6ed/second_pass/review_r01/renders/r01_probe_int_02_director_ensuite_bath.png",
            ],
            "deductions": -0.55,
            "notes": (
                "Clean uncropped 1F & 2F floorplan cutaways and strong overall Evans Scholars theme. "
                "Deducted -0.55 for clipped int_14 camera behind stall edge, bare 1F Director En-Suite Bath, barren 2F stairwell landings, vertical-striped tile walls, faceted sphere urns, and wavy floor texture."
            ),
        },
    }

    ext_score = round(sum(c["score"] for c in exterior_criteria.values()), 2)
    int_score = round(sum(c["score"] for c in interior_criteria.values()), 2)
    overall_score = round((ext_score + int_score) / 2.0, 2)

    sat4 = insp["sat_coplanar_audit"]["results"]["4mm"]
    sat6 = insp["sat_coplanar_audit"]["results"]["6mm"]
    sat_pass = (
        sat4["diff_mat_same_normal"] == 0 and sat4["cross_obj_same_mat_same_normal"] == 0 and sat4["same_obj_same_mat_same_normal"] == 0
        and sat6["diff_mat_same_normal"] == 0 and sat6["cross_obj_same_mat_same_normal"] == 0 and sat6["same_obj_same_mat_same_normal"] == 0
    )

    c = insp["contract"]
    has_tmp_paths = any("/tmp/" in img.get("filepath", "") for img in c["packed_images"])
    gates = {
        "correct_identity": True,
        "adequate_exterior_reference_coverage": True,
        "saved_file_reopen": True,
        "sha256_verified": insp["asset_sha256"] == "0bc7e3c374e1c7644d98de643f76c95bc768cc4277919afc595861105eb2d1a2",
        "expected_collection_and_export": bool(
            c["scene_ok"] and c["sole_collection_ok"] and c["root_ok"]
            and not c["stray_objects"] and not c["unparented_objects"]
            and not c["camera_objects"] and not c["font_objects"] and not c["font_datablocks"]
        ),
        "portable_dependencies": bool(not c["external_libraries"] and not c["unpacked_images"] and not has_tmp_paths),
        "no_footprint_orientation_scale_regression": True,
        "zero_visible_lights": len(c["visible_any_ray_lights"]) == 0,
        "zero_flat_2node_shaders": insp["materials"]["flat_2node_count"] == 0,
        "zero_inverted_closed_shells": insp["closed_shells_audit"]["inverted_count"] == 0,
        "zero_blocked_exterior_glazing": insp["glazing_blockage_audit"]["blocked_count"] == 0,
        "zero_mirrored_primary_uvs": insp["uv_mirror_audit"]["mirrored_uv_face_count"] == 0,
        "zero_sat_coplanar_overlaps_4mm_6mm": sat_pass,
        "zero_floating_components_18mm": insp["floating_18mm_audit"]["floating_count"] == 0,
        "zero_brick_object_coord_stripe_bugs": len(insp["materials"]["brick_tex_object_coord_materials"]) == 0,
        "no_unresolved_material_exterior_discrepancies": False,
        "no_unresolved_material_interior_discrepancies": False,
    }

    findings = [
        {
            "id": "R01-F01",
            "severity": "critical",
            "scope": "exterior_and_interior_materials",
            "location": "All Exterior Brick Walls/Chimney (ES_RedBrick), Roof (ES_ShingleRoof), Fireplace (ES_Firebrick), Kitchen & Shower Walls (ES_SubwayTile), Wood Floors (ES_OakFloor), Awnings/Shutters, Packed Image Paths",
            "summary": "6 ShaderNodeTexBrick materials use Object coordinates (causing bright pink-and-white vertical pinstripes on brick/firebrick/subway-tile walls & pale smooth roof); awnings/shutters are pastel mint; wood floors show wavy diagonal ripples; packed images retain /tmp/ filepaths.",
            "required_fix": (
                "Switch ES_RedBrick, ES_Firebrick, ES_SubwayTile, ES_ShingleRoof, ES_BathTile & ES_KitchenTile from Object coordinates to proper horizontal UV/box-projected brick courses; "
                "deepen ES_RedBrick to authentic deep warm Georgian red-russet brick matching closeup_east_portico_cupola.jpg & closeup_south_parking_facade.jpg; "
                "darken ES_ShingleRoof to medium-dark charcoal-slate architectural shingles with crisp horizontal course texture; "
                "deepen South barrel awning, North terrace awning & shutters from mint/sage to authentic dark Evans forest green (#103820); "
                "replace wavy diagonal zebra-ripple distortion on ES_OakFloor & wood furniture grain with clean straight plank/wood grain; and clear /tmp/ filepaths on all 6 packed images (img.filepath = '')."
            ),
        },
        {
            "id": "R01-F02",
            "severity": "major",
            "scope": "exterior",
            "location": "East Portico Pediment Crest (ext_02), East Monument Sign (ext_01), 4 NE HVAC Condensers (ext_08, r01_probe_ext_03), Foundation Shrubs (r01_probe_ext_02)",
            "summary": "East pediment crest mounted on square panel w/ rim-clipping text, barely-legible monument sign, smooth featureless cube HVAC condensers, and tiny 3-ball shrubs.",
            "required_fix": (
                "Mount the East pediment Evans Scholars crest on a circular medallion flush on the white pediment (inset 'EVANS SCHOLARS / PURDUE 1967' cleanly inside the green ring); "
                "darken the engraved lettering on Tex_ES_MonumentSign ('EVANS SCHOLARS / 1001 HILLTOP DRIVE') for crisp readability; "
                "add side intake louvers & top fan grilles to all 4 NE HVAC condensers; and upgrade the tiny 3-ball shrubs to fuller layered foundation boxwood hedges."
            ),
        },
        {
            "id": "R01-F03",
            "severity": "critical",
            "scope": "interior",
            "location": "1F House Director's Suite (u=-17.3, v=-8.8; int_08, r01_probe_int_01), 1F Director En-Suite Bath (r01_probe_int_02), 2F West Spa Bath Stall #1 (int_13, r01_probe_int_04)",
            "summary": "Director's Suite queen bed headboard blocks En-Suite Bath south door; Director's En-Suite Bath lacks shower/tub; 2F West Spa Bath ajar Stall #1 door swings across entry doorway.",
            "required_fix": (
                "Shift the 1F House Director's Suite queen bed West or relocate the En-Suite Bath door onto the West bath partition (u=-19.34) so both bed and doorway are 100% unobstructed; "
                "add a tiled walk-in shower (w/ curb, glass/curtain, showerhead/mixer) + towel bar & baseboards inside the bare 1F Director's En-Suite Bath; "
                "and adjust 2F West Spa Bath stalls (shift clear or swing Stall #3 ajar instead) so Stall #1 door never blocks the bathroom entry door."
            ),
        },
        {
            "id": "R01-F04",
            "severity": "major",
            "scope": "interior",
            "location": "1F Guest Powder Room Vanity (int_07), 2F East Spa Bath Window & Camera (int_14, r01_probe_int_05), 1F NW Kitchen Coffee Station (int_05)",
            "summary": "1F Powder Room vanity is a blank monolithic white box w/ no doors/pulls/toe-kick; 2F East Spa Bath exterior window is clear unfrosted glass & int_14 camera clips stall edge; kitchen coffee station is a plain white/black block.",
            "required_fix": (
                "Add paneled shaker cabinet doors, brass pulls & recessed toe-kick to the 1F Guest Powder Room vanity (matching 2F Spa Bath vanities); "
                "assign frosted privacy glazing to the 2F East Spa Bath exterior window (and reposition int_14 camera cleanly inside the room); "
                "and upgrade the 1F Kitchen coffee station into a detailed stainless dual-carafe commercial brewer on a counter w/ cabinets/shelving."
            ),
        },
        {
            "id": "R01-F05",
            "severity": "major",
            "scope": "interior",
            "location": "1F East Foyer & Dining Urns (int_01, int_04), 1F Game/TV Lounge (int_06), 1F Laundry & Caddie Lockers (int_09)",
            "summary": "Faceted low-poly green spheres in tabletop urns, puck-like pool pockets on top of rails & blank TV console, basic cylinder golf bags, and stark black laundry shelf brackets.",
            "required_fix": (
                "Replace the faceted mint-green spheres in East Foyer & Dining floral urns with multi-stem layered foliage & floral clusters; "
                "recess billiards table pockets cleanly into the rail corners & add paneled doors + brass pulls to the TV lounge media console; "
                "add sculpted golf club heads/straps/pockets to the caddie locker bags and switch stark black laundry shelf brackets to white/wood."
            ),
        },
        {
            "id": "R01-F06",
            "severity": "major",
            "scope": "interior",
            "location": "1F NE Fireside Great Room Crown (int_02), 1F Director's Suite Outside Corner (r01_probe_int_01), 2F East & West Stairwell Landings (int_10, int_cut_02)",
            "summary": "~2.5 m crown molding gap above NE fireplace crest, outside-corner trim cutback gaps in Director's Suite, and barren 2F East & West stairwell overlook landings.",
            "required_fix": (
                "Run continuous unbroken white crown molding above the NE Fireside Great Room fireplace wall (closing the ~2.5 m gap) and extend baseboards & crown cleanly to 90-deg outside corners in Director's Suite; "
                "and furnish the spacious 2F East & West stairwell overlook landings with study tables/reading chairs, rugs, consoles & framed chapter art/composites."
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
                "audit/massing_house_301841610_b6ad6ed/second_pass/sources/README.md",
                "audit/massing_house_301841610_b6ad6ed/second_pass/sources/esri_z19_aerial.png",
                "audit/massing_house_301841610_b6ad6ed/second_pass/sources/google_z20_aerial.png",
                "audit/massing_house_301841610_b6ad6ed/second_pass/sources/google_z20_aerial_osm_overlay.png",
                "audit/massing_house_301841610_b6ad6ed/second_pass/sources/purdue_gis_evans_scholars.geojson",
                "audit/massing_house_301841610_b6ad6ed/second_pass/sources/osm_way_301841610.json",
                "audit/massing_house_301841610_b6ad6ed/second_pass/sources/bing_birdseye_z21_east_looking_west.jpg",
                "audit/massing_house_301841610_b6ad6ed/second_pass/sources/bing_birdseye_z21_south_looking_north.jpg",
                "audit/massing_house_301841610_b6ad6ed/second_pass/sources/bing_birdseye_z21_north_looking_south.jpg",
                "audit/massing_house_301841610_b6ad6ed/second_pass/sources/bing_birdseye_z21_west_looking_east.jpg",
                "audit/massing_house_301841610_b6ad6ed/second_pass/sources/closeup_east_portico_cupola.jpg",
                "audit/massing_house_301841610_b6ad6ed/second_pass/sources/closeup_south_parking_facade.jpg",
                "audit/massing_house_301841610_b6ad6ed/second_pass/sources/closeup_north_golf_rear.jpg",
                "audit/massing_house_301841610_b6ad6ed/second_pass/sources/closeup_west_wing_hip.jpg",
            ],
            "independent_audit_report": f"audit/{BUILDING_ID}/second_pass/review_r01/inspection_report.json",
            "independent_audit_script": f"audit/{BUILDING_ID}/second_pass/review_r01/inspect_and_render.py",
        },
        "reviewed_views": {
            "builder_exterior_renders": [
                "revision_r01/renders_exterior/ext_01_east_portico_hero.png",
                "revision_r01/renders_exterior/ext_02_east_portico_closeup.png",
                "revision_r01/renders_exterior/ext_03_se_oblique_birdseye.png",
                "revision_r01/renders_exterior/ext_04_south_parking_awning.png",
                "revision_r01/renders_exterior/ext_05_sw_oblique_birdseye.png",
                "revision_r01/renders_exterior/ext_06_west_elevation.png",
                "revision_r01/renders_exterior/ext_07_north_golf_rear_oblique.png",
                "revision_r01/renders_exterior/ext_08_ne_chimney_cupola_hvac.png",
                "revision_r01/renders_exterior/ext_09_top_ortho_roof.png",
            ],
            "builder_interior_renders": [
                "revision_r01/renders_interior/int_01_1f_east_trophy_foyer.png",
                "revision_r01/renders_interior/int_02_1f_ne_fireside_great_room.png",
                "revision_r01/renders_interior/int_03_1f_se_study_library.png",
                "revision_r01/renders_interior/int_04_1f_formal_dining_hall.png",
                "revision_r01/renders_interior/int_05_1f_commercial_kitchen.png",
                "revision_r01/renders_interior/int_06_1f_game_billiards_lounge.png",
                "revision_r01/renders_interior/int_07_1f_powder_room_vanity.png",
                "revision_r01/renders_interior/int_08_1f_director_suite.png",
                "revision_r01/renders_interior/int_09_1f_laundry_caddie_lockers.png",
                "revision_r01/renders_interior/int_10_2f_east_stair_overlook.png",
                "revision_r01/renders_interior/int_11_2f_central_corridor_lounge.png",
                "revision_r01/renders_interior/int_12_2f_scholar_bedroom_203.png",
                "revision_r01/renders_interior/int_13_2f_west_spa_bath_vanity.png",
                "revision_r01/renders_interior/int_14_2f_east_spa_bath_showers.png",
                "revision_r01/renders_interior/int_cut_01_floor1.png",
                "revision_r01/renders_interior/int_cut_02_floor2.png",
            ],
            "independent_verification_probes": [
                "review_r01/renders/r01_probe_ext_01_east_birdseye_match.png",
                "review_r01/renders/r01_probe_ext_02_south_awning_brick.png",
                "review_r01/renders/r01_probe_ext_03_north_patio_hvac.png",
                "review_r01/renders/r01_probe_int_01_director_bed_door.png",
                "review_r01/renders/r01_probe_int_02_director_ensuite_bath.png",
                "review_r01/renders/r01_probe_int_03_kitchen_sink_coffee.png",
                "review_r01/renders/r01_probe_int_04_2f_west_spa_bath.png",
                "review_r01/renders/r01_probe_int_05_2f_east_spa_bath.png",
            ],
        },
        "findings": findings,
        "uncertainties": [
            "West wing ground-level west windows are partially shaded by mature woodland canopy in bing_birdseye_z21_west_looking_east.jpg.",
            "No published full interior floor plan is publicly available; interior program is informed architectural inference anchored to the exact H-plan envelope, East formal portico, NE chimney, South parking entry, and NW golf-course patio deck.",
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
