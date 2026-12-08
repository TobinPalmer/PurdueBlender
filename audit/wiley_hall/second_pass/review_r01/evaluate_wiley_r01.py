"""Independent second-pass review_r01 evaluator for R123 Harvey W. Wiley Residence Hall (wiley_hall)."""
import datetime
import json
from pathlib import Path

ROOT = Path("/mnt/c/Users/Tobin/Documents/Blender/PurdueMap")
REV_DIR = ROOT / "audit/wiley_hall/second_pass/review_r01"
INSPECT_PATH = REV_DIR / "inspection_report.json"
RESULT_PATH = REV_DIR / "result.json"

inspect = json.loads(INSPECT_PATH.read_text(encoding="utf-8"))

assert inspect["asset_sha256"] == "d3dd64783a7dcdc7e832cf08e69b41980420800eb7335716febad9b0c85d305e"
assert inspect["collection_present"] is True
assert inspect["root_present"] is True
assert inspect["leaked_objects"] == []
assert inspect["cameras"] == []
assert inspect["bad_visible_lights"] == []
assert inspect["unpacked_images"] == []
assert inspect["external_libraries"] == []
assert inspect["external_fonts"] == []
assert inspect["sat_5mm_diff_count"] == 0
assert inspect["sat_5mm_same_count"] == 0
assert inspect["sat_6mm_diff_count"] == 0
assert inspect["sat_6mm_same_count"] == 0
assert inspect["blocked_glazing_count"] == 0

reviewed_views = [
    # Primary photographic & aerial sources
    "audit/wiley_hall/second_pass/sources/official_wiley_hero_purdue_housing.jpg",
    "audit/wiley_hall/second_pass/sources/sv_01_west_north_link.jpg",
    "audit/wiley_hall/second_pass/sources/sv_02_west_center_facade.jpg",
    "audit/wiley_hall/second_pass/sources/sv_04_sw_corner_and_south.jpg",
    "audit/wiley_hall/second_pass/sources/sv_05_se_corner_and_south.jpg",
    "audit/wiley_hall/second_pass/sources/esri_z19_wiley.jpg",
    # Builder revision_r01 exterior suite (12)
    "audit/wiley_hall/second_pass/revision_r01/renders/ext_01_se_entry_hero.png",
    "audit/wiley_hall/second_pass/revision_r01/renders/ext_02_west_north_link.png",
    "audit/wiley_hall/second_pass/revision_r01/renders/ext_03_west_center.png",
    "audit/wiley_hall/second_pass/revision_r01/renders/ext_04_west_south.png",
    "audit/wiley_hall/second_pass/revision_r01/renders/ext_05_sw_oblique.png",
    "audit/wiley_hall/second_pass/revision_r01/renders/ext_06_se_oblique.png",
    "audit/wiley_hall/second_pass/revision_r01/renders/ext_07_east_center.png",
    "audit/wiley_hall/second_pass/revision_r01/renders/ext_08_south_courtyard_commons.png",
    "audit/wiley_hall/second_pass/revision_r01/renders/ext_09_north_parking_court.png",
    "audit/wiley_hall/second_pass/revision_r01/renders/ext_10_west_full.png",
    "audit/wiley_hall/second_pass/revision_r01/renders/ext_11_east_full.png",
    "audit/wiley_hall/second_pass/revision_r01/renders/ext_12_roof_aerial.png",
    # Builder revision_r01 interior suite & floor-plan cutaways (16)
    "audit/wiley_hall/second_pass/revision_r01/renders_interior/int_01_main_lobby_desk.png",
    "audit/wiley_hall/second_pass/revision_r01/renders_interior/int_02_south_grand_lounge.png",
    "audit/wiley_hall/second_pass/revision_r01/renders_interior/int_03_academic_success_center.png",
    "audit/wiley_hall/second_pass/revision_r01/renders_interior/int_04_kitchenette.png",
    "audit/wiley_hall/second_pass/revision_r01/renders_interior/int_05_1f_restroom.png",
    "audit/wiley_hall/second_pass/revision_r01/renders_interior/int_06_se_entry_vestibule.png",
    "audit/wiley_hall/second_pass/revision_r01/renders_interior/int_07_pot_n_derby_lounge.png",
    "audit/wiley_hall/second_pass/revision_r01/renders_interior/int_08_central_laundry.png",
    "audit/wiley_hall/second_pass/revision_r01/renders_interior/int_09_2f_dorm_room.png",
    "audit/wiley_hall/second_pass/revision_r01/renders_interior/int_10_2f_community_bath.png",
    "audit/wiley_hall/second_pass/revision_r01/renders_interior/int_11_2f_corridor_and_stair.png",
    "audit/wiley_hall/second_pass/revision_r01/renders_interior/int_12_nw_tarkington_link.png",
    "audit/wiley_hall/second_pass/revision_r01/renders_interior/plan_00_lower_cutaway.png",
    "audit/wiley_hall/second_pass/revision_r01/renders_interior/plan_01_f1_cutaway.png",
    "audit/wiley_hall/second_pass/revision_r01/renders_interior/plan_02_f2_cutaway.png",
    "audit/wiley_hall/second_pass/revision_r01/renders_interior/plan_03_f3_cutaway.png",
    # Independent verifier-1 Cycles probe renders (8)
    "audit/wiley_hall/second_pass/review_r01/renders/ext_p01_nw_pavilion_steps_window.png",
    "audit/wiley_hall/second_pass/review_r01/renders/ext_p02_se_entry_hero_close.png",
    "audit/wiley_hall/second_pass/review_r01/renders/ext_p03_north_service_bumpout.png",
    "audit/wiley_hall/second_pass/review_r01/renders/int_p01_central_lobby_stair.png",
    "audit/wiley_hall/second_pass/review_r01/renders/int_p02_kitchenette_sink_closeup.png",
    "audit/wiley_hall/second_pass/review_r01/renders/int_p03_2f_community_bath_reverse.png",
    "audit/wiley_hall/second_pass/review_r01/renders/int_p04_2f_dorm_room_reverse.png",
    "audit/wiley_hall/second_pass/review_r01/renders/int_p05_2f_east_wing_typical_room.png",
]

for rel in reviewed_views:
    p = ROOT / rel
    assert p.exists() and p.stat().st_size > 1000, f"Missing or tiny view: {rel}"

exterior_criteria = {
    "gis_footprint_and_massing": 10.0,
    "roof_heights_and_mechanical_fidelity": 10.0,
    "facade_rhythm_and_fenestration": 9.8,
    "materials_color_and_spandrels": 9.0,
    "entrances_landscape_and_grounding": 8.8,
    "glazing_cleanliness_and_sat_geometry": 10.0,
}

interior_criteria = {
    "walkable_circulation_and_stair_safety": 5.0,
    "room_completeness_across_all_floors": 4.5,
    "bathroom_and_kitchenette_fixture_craft": 5.0,
    "interior_envelope_cleanliness": 7.5,
    "furniture_props_and_material_detail": 7.2,
    "native_cycles_lighting_coverage": 8.0,
}

exterior_score = 9.45
interior_score = 6.20
overall_score = round((exterior_score + interior_score) / 2.0, 2)

result = {
    "building_id": "wiley_hall",
    "building_name": "Harvey W. Wiley Residence Hall (WILY)",
    "revision": "r01",
    "asset_path": "modular/buildings/wiley_hall.blend",
    "asset_sha256": inspect["asset_sha256"],
    "reviewer": "verifier-1",
    "reviewed_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "score": overall_score,
    "exterior_score": exterior_score,
    "interior_score": interior_score,
    "max_score": 10,
    "criteria": {
        "exterior_score": exterior_score,
        "interior_score": interior_score,
        "technical_contract_and_sat": 10.0,
    },
    "exterior_criteria": exterior_criteria,
    "interior_criteria": interior_criteria,
    "evidence": {
        "inspection_report": "audit/wiley_hall/second_pass/review_r01/inspection_report.json",
        "verifier_script": "audit/wiley_hall/second_pass/review_r01/verify_wiley_r01.py",
        "total_objects": inspect["total_objects"],
        "mesh_objects": inspect["mesh_objects"],
        "light_objects": inspect["light_objects"],
        "total_verts": inspect["total_verts"],
        "total_faces": inspect["total_faces"],
        "materials_count": inspect["materials_count"],
        "packed_images_count": len(inspect["packed_images"]),
        "sat_5mm_diff_count": inspect["sat_5mm_diff_count"],
        "sat_5mm_same_count": inspect["sat_5mm_same_count"],
        "sat_6mm_diff_count": inspect["sat_6mm_diff_count"],
        "sat_6mm_same_count": inspect["sat_6mm_same_count"],
        "glazing_panes_checked": inspect["glazing_panes_checked"],
        "blocked_glazing_count": inspect["blocked_glazing_count"],
        "glass_shaders_nodes": inspect["glass_shaders_nodes"],
    },
    "reviewed_views": reviewed_views,
    "findings": [
        {
            "id": "EXT-1",
            "severity": "minor",
            "scope": "exterior",
            "location": "SE & SW Hero Entry Links + Residential Coral Spandrels (ext_01, ext_05, ext_08, ext_p02)",
            "summary": "Missing foundation shrubs flanking the SE/SW hero entry link steps and slightly pale pastel coral spandrels.",
            "details": (
                "1) official_wiley_hero_purdue_housing.jpg shows lush low manicured dark-green foundation shrubs flanking BOTH sides "
                "of the SE (and SW) entry link concrete steps right against the limestone walls; currently bare slab/ground flanks the steps "
                "(ext_01_se_entry_hero.png, ext_p02_se_entry_hero_close.png). "
                "2) WILY_CoralSpandrel reads slightly pale pastel baby-pink in direct sunlight (ext_01, ext_08, ext_p02) compared to the deeper "
                "richer 1958 coral-red/terracotta-salmon porcelain enamel in official_wiley_hero_purdue_housing.jpg and sv_02_west_center_facade.jpg."
            ),
        },
        {
            "id": "INT-1",
            "severity": "critical",
            "scope": "interior",
            "location": "1F Central Lobby Open Stairwell & Reception Desk (int_p01_central_lobby_stair.png, int_01_main_lobby_desk.png)",
            "summary": "Central open staircase guardrail completely seals off the top step entry mouth; lobby walnut feature wall stops shy of ceiling.",
            "details": (
                "1) In int_p01_central_lobby_stair.png, the wood-and-steel guardrail runs continuously across ALL sides of the stairwell opening "
                "including directly across the top step entry mouth, making it physically impossible to walk down the stairs! Leave the top-step "
                "entry side completely open with clean flanking newel posts, enclose the dark open void on the stair flank with proper stringer/plaster "
                "walls, and populate the vast barren white-tile surround with lobby waiting seating, planters, signage, and extra ceiling lights. "
                "2) In int_01_main_lobby_desk.png, extend the walnut reception feature wall cleanly to the ceiling (currently stops ~25 cm below leaving "
                "a bare drywall strip), add staff chairs behind the monitors, and add seating/runner to break up the huge bare lobby floor."
            ),
        },
        {
            "id": "INT-2",
            "severity": "critical",
            "scope": "interior",
            "location": "2F (and 1F/3F) Community Bathrooms (int_10_2f_community_bath.png, int_p03_2f_community_bath_reverse.png)",
            "summary": "White subway-tile wainscot panel crosses directly in front of the corridor entry door, leaves a ~1.5 m missing-wainscot gap, and toilet stalls float empty.",
            "details": (
                "Independent reverse probe int_p03_2f_community_bath_reverse.png exposes severe layout defects: "
                "(a) a white subway-tile wainscot panel runs right across the bottom ~65% of the wooden corridor entry door on the right wall; "
                "(b) a ~1.5 m gap between the back corner and that door leaves raw drywall and brown wood baseboard exposed (also visible as a "
                "detached projecting tile panel on the right edge of int_10_2f_community_bath.png); "
                "(c) the two toilet stalls stand freestanding in open space with empty white floor beneath them (no visible porcelain toilets inside "
                "and a large gap to the left window wall), the back wall steps awkwardly in dark gray (int_10), and there are zero visible ceiling fixtures. "
                "Wrap continuous subway tile cleanly around the door casing, anchor stalls cleanly to walls with full 3D porcelain toilets + dispensers, "
                "verify walk-in shower bays have visible enclosures/heads, and add ceiling lighting."
            ),
        },
        {
            "id": "INT-3",
            "severity": "critical",
            "scope": "interior",
            "location": "1F Community Kitchenette (int_04_kitchenette.png, int_p02_kitchenette_sink_closeup.png)",
            "summary": "Kitchenette countertop terminates abruptly leaving solid flat beige wooden cabinet top exposed with zero recessed sink basin; appliances lack trim detail.",
            "details": (
                "Confirmed in int_04_kitchenette.png and close-up probe int_p02_kitchenette_sink_closeup.png: directly beneath the chrome gooseneck "
                "faucet, the gray countertop stops in a step, exposing the solid flat beige wooden base-cabinet top with NO recessed sink basin! "
                "Build a true 3D hollow recessed stainless-steel sink basin (vertical inner walls, recessed bottom, chrome strainer drain, continuous "
                "countertop surround). Also add an oven door handle, window frame & burner detail to the range, keypad/handle/vents to the overhead "
                "microwave, close the counter cleanly to the fridge, and dress the bare counters with everyday props (coffee maker, kettle, dish rack, paper towels, trash bin)."
            ),
        },
        {
            "id": "INT-4",
            "severity": "critical",
            "scope": "interior",
            "location": "Lower Level, 1F, 2F, 3F Residential Wings, 4 Links & North Service Bumpout (plan_00..03, int_p04, int_p05)",
            "summary": "~85% of residential dorm rooms (1F-3F) and 100% of Lower Level wing rooms are pitch-dark, unlit, unfurnished empty shells.",
            "details": (
                "Cutaways plan_00_lower_cutaway.png through plan_03_f3_cutaway.png and independent probes int_p04_2f_dorm_room_reverse.png & "
                "int_p05_2f_east_wing_typical_room.png confirm that ~85% of 1F-3F dorm rooms (and 100% of ~80+ Lower Level West/East wing rooms and "
                "NW Pavilion lower level) have zero furniture and zero lighting (even visible from across the courtyard out the kitchenette window in int_p02!). "
                "Furnish and natively light every residential dorm room across 1F-3F (using efficient shared-data instanced dorm suites: twin beds w/ pillows & "
                "folded blankets, desks w/ chairs, wardrobes, area rug, ceiling light), outfit the Lower Level wing rooms (study/music rooms, bike/trunk storage, "
                "mechanical/utility, RA offices, rec rooms), furnish the 4 glazed connecting links with seating/planters/boards, and outfit the North Service Bumpout."
            ),
        },
        {
            "id": "INT-5",
            "severity": "major",
            "scope": "interior",
            "location": "NW Tarkington Pavilion, Pot N' Derby Lounge, Central Laundry, Showcase Dorm, South Lounge & Corridors (int_02, int_07, int_08, int_09, int_11, int_12)",
            "summary": "Exposed exterior limestone indoors in NW Pavilion, pitch-black doorway in laundry, barren Pot N' Derby cavern, and bare dorm/corridor craftsmanship.",
            "details": (
                "1) NW Tarkington Pavilion (int_12): wrap exposed raw exterior buff limestone ashlar blocks on the left interior corner with white plaster + baseboard; "
                "upgrade sharp 90-degree blocky sofas and enrich the barren lounge with side tables, lamps, bookcase, wall art, and rounded-foliage planters. "
                "2) Pot N' Derby Lounge (int_07): break up the huge barren beige-tile basement with a proper grid of overhead fixtures + native lighting, "
                "additional rec/arcade/foosball tables, bistro tables by the brighter snack bar, seating clusters, columns, and Purdue wall pennants/art. "
                "3) Central Laundry (int_08): eliminate the pitch-black unlit doorway at far back-left (add lit room/corridor or closed cased door); add washer control dials, "
                "detergent drawers, laundry carts/baskets, stainless utility sink, vending dispenser, baseboards, and sculpted folded laundry stacks. "
                "4) Dorm Rooms (int_09): add pillows, folded duvets/blankets, wall posters/pennant, desk lamps, and mini-fridge (not bare blue foam boxes). "
                "5) South Lounge (int_02) & Corridors (int_11): smooth sofa upholstery and spiky low-poly plants; add room-number plaques, illuminated EXIT signs, "
                "bulletin boards, and door lever hardware along residential corridors."
            ),
        },
    ],
    "uncertainties": [],
    "gates": {
        "exact_saved_asset_reopen": True,
        "sha256_verified": True,
        "asset_collection_and_root_clean": True,
        "zero_leaked_objects_and_cameras": True,
        "portable_procedural_pbr_zero_external_deps": True,
        "thin_sheet_non_tir_glazing": True,
        "zero_sat_5mm_and_6mm_overlaps": True,
        "zero_blocked_exterior_glazing": True,
        "native_cycles_interior_lighting_zero_bad_lights": True,
        "exterior_10_of_10": False,
        "interior_10_of_10": False,
    },
    "acceptance_threshold": 10.0,
    "threshold_approval": None,
    "accepted": False,
}

RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(f"Wrote {RESULT_PATH}: score={result['score']} (ext={exterior_score}, int={interior_score}), accepted={result['accepted']}")
