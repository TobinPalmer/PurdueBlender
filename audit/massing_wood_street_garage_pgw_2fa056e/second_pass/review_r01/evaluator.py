#!/usr/bin/env python3
"""Independent visual review evaluator for R144 Wood Street Parking Garage (PGW) review_r01."""

import json
import os
from datetime import datetime, timezone

REVIEW_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_wood_street_garage_pgw_2fa056e/second_pass/review_r01"
REPORT_PATH = os.path.join(REVIEW_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(REVIEW_DIR, "result.json")


def main():
    with open(REPORT_PATH, "r", encoding="utf-8") as f:
        rep = json.load(f)

    assert rep["sha256_matches_expected"] is True, "Asset SHA-256 mismatch!"

    criteria = {
        "windows_openings": {
            "score": 2.7,
            "max": 3.0,
            "notes": (
                "Exact 13-bay column rhythm, 1.35 m recessed spandrels, 2-bay clear-span N/S ends, all 4 verified "
                "vehicular portals, and smoked-bronze tower curtainwall slots on T1/T2/T3; deducted -0.3 (F04) because "
                "Mat_Glass_ClearLobby has Roughness=0.50 making all T1/T2/T3 ground storefront doors read as frosted "
                "opaque pale white/grey panels instead of clear dark-glazed doors, plus a narrow dark gap beside T3's West door jamb."
            ),
        },
        "signature_architecture": {
            "score": 2.3,
            "max": 2.5,
            "notes": (
                "Outstanding reproduction of PGW's iconic antisymmetric 3.33% split-sloped double-helix massing, "
                "G06/G09 1-story parapet steps, T2 +27.83 m NW twin-panel overrun core with 35-deg raked shoulder, "
                "T1 Mid-West & T3 SW glazed towers, solid SW retaining wall, and Deck 8 bollards/guardwalls/light poles; "
                "deducted -0.2 (F04) for the empty, featureless freestanding SE exit booth lacking window mullions, "
                "sliding cashier window, door, and visible interior."
            ),
        },
        "proportions_roof_silhouette": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "Exact 18-vertex GIS FID 254 perimeter on 179.52-deg bearing (X=[-19.39, +19.42], Y=[-60.45, +60.46], "
                "Z=[0.00, +27.95]), exact 24'/32' imperial column spacing, bare weathered light-grey concrete Deck 8 "
                "roof matching S06/S07/S10/S13."
            ),
        },
        "materials_color_depth": {
            "score": 1.4,
            "max": 1.5,
            "notes": (
                "Calibrated warm sand-buff precast concrete, smoked-bronze curtainwall glazing, crisp 2x RGBA portal "
                "signage, 27/27 non-flat PBR shaders, 0 Object-coord TexBrick, 0 TEX_WAVE wood, and 5/5 portable packed "
                "RGBA textures; deducted -0.1 (F04) for frosty 0.50-roughness lobby door glazing."
            ),
        },
        "whole_building_consistency": {
            "score": 1.0,
            "max": 1.0,
            "notes": (
                "Impeccable quantitative mesh hygiene: 0/0/0 true AABB-sweep 2D-clipped SAT at 4 mm and 6 mm (49,752 tris), "
                "0/3,794 inverted closed shells, 0 non-manifold edges, 0/3,794 BFS floating >18 mm, 64/64 invisible AREA lights."
            ),
        },
    }

    interior_criteria = {
        "layout_circulation_floorplan": {
            "score": 1.6,
            "max": 2.0,
            "notes": (
                "Authentic clear-span transverse double-tee split-sloped circulation decks, 4 entry/exit ramps, "
                "T2 elevator lobbies (Levels 1-8), and T1/T2/T3 full-height switchback stairwells; deducted -0.4 (F03) "
                "because the T2 ground stair opens directly beside the Bay W01 active drive lane without an enclosing "
                "door/pedestrian guardrail, and the 3 ADA stalls sit directly inside the W01 entry throat."
            ),
        },
        "furnishings_fixtures_equipment": {
            "score": 1.5,
            "max": 2.5,
            "notes": (
                "Good hanging clearance bars, barrier gate arms, spine column bumpers, wheel stops, and readable level "
                "plaques/directory; deducted -1.0 (F01, F03, F05) for code-deficient stair guardrails missing intermediate "
                "rails/pickets & landing returns + unbracketed bare red standpipe, unmarked solid-blue ADA rectangles "
                "without wheelchair ISA symbols/cross-hatched loading aisles/signs, blank grey elevator hall call box "
                "& featureless lanterns, and blank kiosk faceplates."
            ),
        },
        "materials_lighting_trim_signage": {
            "score": 1.2,
            "max": 2.0,
            "notes": (
                "Crisp packed RGBA portal/wayfinding/level/directory graphics and 64/64 invisible AREA lights; deducted "
                "-0.8 (F02) because covered garage decks (Deck 1-7) are severely under-lit with dark concrete slabs "
                "and double-tee soffits reading like pitch-black asphalt tunnels (r01_v_int_01, int_04, int_05 vs S08)."
            ),
        },
        "zero_clipping_floating_integrity": {
            "score": 1.7,
            "max": 2.0,
            "notes": (
                "Literal zeroes across true AABB-sweep SAT (4 mm & 6 mm = 0/0/0), inverted shells (0), non-manifold "
                "edges (0), and BFS floating >18 mm (0/3,794); deducted -0.3 (F01) because vertical stair guardrail "
                "posts poke above the sloped handrail bar, landing handrail turns leave unjoined overhanging sticks, "
                "and stepped concrete stair undersides show horizontal block seams (r01_v_int_02, int_08)."
            ),
        },
        "cutaway_room_visual_polish": {
            "score": 1.2,
            "max": 1.5,
            "notes": (
                "Uncropped floor cutaways and Deck 8 roof view look strong; deducted -0.3 reflecting the gloomy dark "
                "covered deck aisles, incomplete stair guardrails, blank lobby call plates, and unmarked ADA stalls."
            ),
        },
    }

    exterior_score = round(sum(v["score"] for v in criteria.values()), 2)
    interior_score = round(sum(v["score"] for v in interior_criteria.values()), 2)
    overall_score = round((exterior_score + interior_score) / 2.0, 2)

    s4 = rep["sat"]["results"]["4mm"]
    s6 = rep["sat"]["results"]["6mm"]
    gates = {
        "sha256_verified": rep["sha256_matches_expected"],
        "scene_collection_root_contract": (
            rep["contract"]["scene"] == "Building_massing_wood_street_garage_pgw_2fa056e"
            and rep["contract"]["sole_collection"] == "Asset_massing_wood_street_garage_pgw_2fa056e"
            and rep["contract"]["root_ok"]
            and len(rep["contract"]["unparented"]) == 0
            and rep["contract"]["cameras"] == 0
            and rep["contract"]["fonts"] == 0
            and rep["contract"]["curves"] == 0
            and rep["contract"]["libs"] == 0
        ),
        "packed_textures_portable": (
            rep["contract"]["packed_imgs"] == 5
            and len(rep["forensic"]["unpacked_imgs"]) == 0
            and len(rep["forensic"]["tmp_image_paths"]) == 0
            and len(rep["forensic"]["host_packed_paths"]) == 0
        ),
        "invisible_area_lights": len(rep["contract"]["bad_lights"]) == 0,
        "no_flat_2node_materials": len(rep["forensic"]["flat_2node_materials"]) == 0,
        "no_object_coord_texbrick": len(rep["forensic"]["object_coord_texbrick"]) == 0,
        "no_wave_wood_shaders": len(rep["forensic"]["wave_wood_shaders"]) == 0,
        "aabb_sweep_sat_4mm_zero": (s4["diff_mat"] + s4["cross_obj"] + s4["same_obj"]) == 0,
        "aabb_sweep_sat_6mm_zero": (s6["diff_mat"] + s6["cross_obj"] + s6["same_obj"]) == 0,
        "zero_inverted_and_non_manifold": (
            rep["integrity_and_floating"]["inverted_total"] == 0
            and rep["integrity_and_floating"]["non_manifold_edges"] == 0
        ),
        "zero_floating_gt_18mm": rep["integrity_and_floating"]["floating_gt_18mm"] == 0,
    }

    findings = [
        {
            "id": "F01",
            "severity": "Major",
            "scope": "Interior (T1/T2/T3 Glazed Stairwells)",
            "location": "PGW_Tower_Stairs & PGW_Lighting_LifeSafety across T1 Mid-West, T2 NW, and T3 SW stair towers",
            "description": (
                "(1) Vertical steel guardrail posts poke visibly above the top sloped handrail bar (r01_v_int_02_t1_stair_handrail_gap.png). "
                "(2) Stair flights have only a single top rail on widely spaced (~1.2 m) posts with ZERO intermediate horizontal "
                "guard bars or vertical code pickets, and lower/upper flight handrails do not join around the landing turn "
                "(int_08), leaving cantilevered sticks and open fall gaps. "
                "(3) Red fire standpipes run vertically through the open central stair gap with zero wall mounting brackets, "
                "hose valves, or gauges, and sloped stair undersides show horizontal step-block seam creases."
            ),
            "required_fix": (
                "Cap guardrail posts cleanly under the continuous sloped top rail (zero protruding post tips), connect "
                "landing turn handrails continuously, add 2-3 parallel intermediate guard rails (or vertical pickets at <=12 cm "
                "spacing), mount red fire standpipes neatly along a corner shaft wall with steel clamps and brass landing hose "
                "valves, and smooth the concrete stair waist-slab soffits cleanly."
            ),
        },
        {
            "id": "F02",
            "severity": "Major",
            "scope": "Interior (Covered Decks 1-7 Lighting & Concrete Albedo)",
            "location": "Covered parking decks (Decks 1-7 West & East clear-span aisles and N/S turnarounds)",
            "description": (
                "Covered interior decks render gloomily charcoal-black with harsh isolated bright puddles under widely spaced "
                "180-260 W AREA lights, making the concrete slabs and double-tee ceilings look like pitch-black asphalt tunnels "
                "rather than bright weathered concrete decks matching S08 (r01_v_int_01_deck3_lighting_check.png, int_04, int_05, int_01)."
            ),
            "required_fix": (
                "Increase covered deck luminaire count and broad soft overhead AREA fill energy (~2.5-3.5x along West/East "
                "aisles, crossovers & portals) with glowing linear LED ceiling fixtures, and lighten Mat_Deck_Concrete and "
                "Mat_Soffit_Concrete albedo so covered decks read cleanly as well-lit light-grey concrete matching S08 and Deck 8."
            ),
        },
        {
            "id": "F03",
            "severity": "Major",
            "scope": "Interior (Bay W01 Grant St Portal Circulation & ADA Stalls)",
            "location": "West Bay W01 vehicular portal (X=-19..-10, Y=+49..+57, Z=0..3)",
            "description": (
                "(1) On the left of Bay W01, the open T2 concrete stair drops directly beside the active vehicular entry lane "
                "with no glazed stairwell partition/door or protective pedestrian guardrail/curb return (r01_v_int_04_w01_ada_and_stair_open.png). "
                "(2) On the right, the 3 ADA stalls are bare solid-blue rectangles sitting right in the vehicular entry throat "
                "with zero white wheelchair ISA icons, zero cross-hatched van-accessible loading aisles, and zero upright ADA signs."
            ),
            "required_fix": (
                "Enclose or guard the T2 ground stair/lobby edge along the Bay W01 drive lane with a glazed door frame or "
                "protective pipe guardrail + safety-yellow curb stripe; upgrade the ADA spaces with crisp white wheelchair "
                "ISA symbols, diagonal cross-hatched accessible loading aisles, and upright ADA RESERVED PARKING signs "
                "(positioned cleanly clear of the entry throat)."
            ),
        },
        {
            "id": "F04",
            "severity": "Moderate",
            "scope": "Exterior + Interior (T1/T2/T3 Ground Storefront Doors & SE Exit Booth)",
            "location": "T1/T2/T3 ground pedestrian doors (Mat_Glass_ClearLobby) & freestanding SE exit booth (+16.5, -60.0)",
            "description": (
                "(1) Mat_Glass_ClearLobby uses Roughness=0.50 (inspection_report.json), causing all ground entrance doors on "
                "T3 SW, T2 NW (PGW1), and T1 Mid-West to render as opaque frosty white/grey slabs instead of clear dark-framed "
                "glazed doors matching S01 (r01_v_ext_01_sw_t3_door_and_booth.png, ext_07); a narrow dark vertical slit also "
                "appears beside T3's West door jamb. "
                "(2) The freestanding white SE exit booth is a blank brown-pane box with no window mullions, sliding payment "
                "window, access door, or interior cashier desk/monitor/light (r01_v_ext_02_se_exit_booth_close.png)."
            ),
            "required_fix": (
                "(1) Set Mat_Glass_ClearLobby roughness to 0.04-0.06 with clean dark-bronze aluminum door stiles, rails, "
                "push/pull hardware, and visible lit lobby/stair interior (plus PGW1 signage at NW T2), and close the dark "
                "vertical slit at T3's West jamb. "
                "(2) Articulate the SE exit booth with dark-bronze corner/window mullions, sliding attendant window + stainless "
                "transaction shelf, rear/side door, and lit interior cashier counter/monitor/stool visible through clear glass."
            ),
        },
        {
            "id": "F05",
            "severity": "Moderate",
            "scope": "Interior (T2 Elevator Lobbies & Portal Ticket Kiosks)",
            "location": "T2 NW elevator lobbies (Levels 1-8) & South ENTER/EXIT ticket kiosks",
            "description": (
                "(1) The T2 elevator hall call station below the directory plaque is a featureless blank grey rectangle (no "
                "illuminated UP/DOWN buttons or fire key switch), overhead hall lanterns are plain white boxes without "
                "directional arrows/floor indicators, and the raised lobby slab has an abrupt unmarked drop curb "
                "(r01_v_int_03_t2_elevator_lobby_close.png, int_06). "
                "(2) South ENTER/EXIT ticket kiosks show plain blank glowing white squares without screen graphics, card readers, "
                "or ticket slots (int_01, int_02)."
            ),
            "required_fix": (
                "Add circular illuminated UP/DOWN call buttons + fire key switch to the brushed-stainless hall call plate, "
                "framed directional arrow/floor graphics to the overhead elevator lanterns, and a safety-yellow beveled curb "
                "nosing on the T2 lobby step; add a crisp packed kiosk faceplate texture (screen prompt, card tap pad, ticket "
                "slot) to all South ENTER/EXIT kiosks."
            ),
        },
    ]

    accepted = bool(exterior_score == 10.0 and interior_score == 10.0 and all(gates.values()) and len(findings) == 0)

    result = {
        "building_id": "massing_wood_street_garage_pgw_2fa056e",
        "rank": "R144",
        "building_name": "Wood Street Parking Garage (PGW)",
        "revision": "revision_r01",
        "review_round": "review_r01",
        "asset_path": "modular/buildings/massing_wood_street_garage_pgw_2fa056e.blend",
        "asset_bytes": rep["asset_bytes"],
        "asset_sha256": rep["asset_sha256"],
        "reviewer": "verifier-2",
        "reviewed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "blender_version": rep["blender_version"],
        "score": overall_score,
        "exterior_score": exterior_score,
        "interior_score": interior_score,
        "max_score": 10.0,
        "acceptance_threshold": 10.0,
        "accepted": accepted,
        "criteria": criteria,
        "interior_criteria": interior_criteria,
        "gates": gates,
        "evidence": {
            "inspection_report": "audit/massing_wood_street_garage_pgw_2fa056e/second_pass/review_r01/inspection_report.json",
            "sources_checked": [
                "audit/massing_wood_street_garage_pgw_2fa056e/second_pass/sources/s01..s13 (Purdue SW/NW photos, dusk views, roof deck, interior double-tees, 2005-2023 IGIO orthos, 13-bay column calibration, 2018 3DEP LiDAR DSM)",
                "research/second_pass/buildings/massing_wood_street_garage_pgw_2fa056e/discrepancy_checklist.md & interior_layout.md",
            ],
            "metrics": {
                "mesh_count": rep["contract"]["mesh_count"],
                "total_verts": rep["contract"]["total_verts"],
                "triangles_tested": rep["sat"]["triangles_tested"],
                "materials_total": rep["materials_total"],
                "lights_count": rep["contract"]["lights_count"],
                "packed_imgs": rep["contract"]["packed_imgs"],
                "closed_shells": rep["integrity_and_floating"]["closed_total"],
                "grounded_components": rep["integrity_and_floating"]["grounded_components"],
                "floating_gt_18mm": rep["integrity_and_floating"]["floating_gt_18mm"],
                "aabb_sweep_sat_4mm": s4["diff_mat"] + s4["cross_obj"] + s4["same_obj"],
                "aabb_sweep_sat_6mm": s6["diff_mat"] + s6["cross_obj"] + s6["same_obj"],
            },
        },
        "reviewed_views": [
            "audit/massing_wood_street_garage_pgw_2fa056e/second_pass/revision_r01/renders_exterior/ext_01_sw_hero_s01.png",
            "audit/massing_wood_street_garage_pgw_2fa056e/second_pass/revision_r01/renders_exterior/ext_02_nw_core_grant_s02.png",
            "audit/massing_wood_street_garage_pgw_2fa056e/second_pass/revision_r01/renders_exterior/ext_03_nw_dusk_glow_s03.png",
            "audit/massing_wood_street_garage_pgw_2fa056e/second_pass/revision_r01/renders_exterior/ext_04_west_elevation_g06_step.png",
            "audit/massing_wood_street_garage_pgw_2fa056e/second_pass/revision_r01/renders_exterior/ext_05_east_elevation_g09_step.png",
            "audit/massing_wood_street_garage_pgw_2fa056e/second_pass/revision_r01/renders_exterior/ext_06_south_portals_wood_st.png",
            "audit/massing_wood_street_garage_pgw_2fa056e/second_pass/revision_r01/renders_exterior/ext_07_north_core_rawls.png",
            "audit/massing_wood_street_garage_pgw_2fa056e/second_pass/revision_r01/renders_exterior/ext_08_aerial_sw_iso.png",
            "audit/massing_wood_street_garage_pgw_2fa056e/second_pass/revision_r01/renders_exterior/ext_09_roof_deck8_plan_s10.png",
            "audit/massing_wood_street_garage_pgw_2fa056e/second_pass/revision_r01/renders_interior/int_01_south_enter_portal_gates.png",
            "audit/massing_wood_street_garage_pgw_2fa056e/second_pass/revision_r01/renders_interior/int_02_south_exit_portal_booth.png",
            "audit/massing_wood_street_garage_pgw_2fa056e/second_pass/revision_r01/renders_interior/int_03_west_w01_grant_portal.png",
            "audit/massing_wood_street_garage_pgw_2fa056e/second_pass/revision_r01/renders_interior/int_04_deck3_west_clearspan_aisle.png",
            "audit/massing_wood_street_garage_pgw_2fa056e/second_pass/revision_r01/renders_interior/int_05_deck4_crown_crossover.png",
            "audit/massing_wood_street_garage_pgw_2fa056e/second_pass/revision_r01/renders_interior/int_06_t2_nw_elevator_lobby.png",
            "audit/massing_wood_street_garage_pgw_2fa056e/second_pass/revision_r01/renders_interior/int_07_t3_sw_glazed_stairwell.png",
            "audit/massing_wood_street_garage_pgw_2fa056e/second_pass/revision_r01/renders_interior/int_08_t1_midwest_glazed_stairwell.png",
            "audit/massing_wood_street_garage_pgw_2fa056e/second_pass/revision_r01/renders_interior/int_09_deck8_roof_bollards_poles_s06.png",
            "audit/massing_wood_street_garage_pgw_2fa056e/second_pass/revision_r01/renders_interior/int_cut_01_ground_level.png",
            "audit/massing_wood_street_garage_pgw_2fa056e/second_pass/revision_r01/renders_interior/int_cut_02_mid_deck4.png",
            "audit/massing_wood_street_garage_pgw_2fa056e/second_pass/review_r01/renders/r01_v_ext_01_sw_t3_door_and_booth.png",
            "audit/massing_wood_street_garage_pgw_2fa056e/second_pass/review_r01/renders/r01_v_ext_02_se_exit_booth_close.png",
            "audit/massing_wood_street_garage_pgw_2fa056e/second_pass/review_r01/renders/r01_v_int_01_deck3_lighting_check.png",
            "audit/massing_wood_street_garage_pgw_2fa056e/second_pass/review_r01/renders/r01_v_int_02_t1_stair_handrail_gap.png",
            "audit/massing_wood_street_garage_pgw_2fa056e/second_pass/review_r01/renders/r01_v_int_03_t2_elevator_lobby_close.png",
            "audit/massing_wood_street_garage_pgw_2fa056e/second_pass/review_r01/renders/r01_v_int_04_w01_ada_and_stair_open.png",
        ],
        "findings": findings,
        "uncertainties": [],
    }

    with open(RESULT_PATH, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)

    print(
        f"R144 review_r01 saved -> {RESULT_PATH} | "
        f"ext={exterior_score}/10 int={interior_score}/10 overall={overall_score}/10 accepted={accepted}"
    )


if __name__ == "__main__":
    main()
