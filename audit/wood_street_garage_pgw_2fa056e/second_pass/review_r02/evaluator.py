#!/usr/bin/env python3
"""Independent visual review evaluator for R144 Wood Street Parking Garage (PGW) review_r02."""

import json
import os
from datetime import datetime, timezone

REVIEW_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/wood_street_garage_pgw_2fa056e/second_pass/review_r02"
REPORT_PATH = os.path.join(REVIEW_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(REVIEW_DIR, "result.json")


def main():
    with open(REPORT_PATH, "r", encoding="utf-8") as f:
        rep = json.load(f)

    assert rep["sha256_matches_expected"] is True, "Asset SHA-256 mismatch!"
    s4 = rep["sat"]["results"]["4mm"]
    s6 = rep["sat"]["results"]["6mm"]
    assert (s4["diff_mat"] + s4["cross_obj"] + s4["same_obj"]) == 0
    assert (s6["diff_mat"] + s6["cross_obj"] + s6["same_obj"]) == 0
    assert rep["integrity_and_floating"]["inverted_total"] == 0
    assert rep["integrity_and_floating"]["non_manifold_edges"] == 0
    assert rep["integrity_and_floating"]["floating_gt_18mm"] == 0
    assert len(rep["forensic"]["flat_2node_materials"]) == 0
    assert len(rep["forensic"]["object_coord_texbrick"]) == 0
    assert len(rep["forensic"]["wave_wood_shaders"]) == 0
    assert len(rep["forensic"]["unpacked_imgs"]) == 0
    assert len(rep["forensic"]["tmp_image_paths"]) == 0
    assert len(rep["forensic"]["host_packed_paths"]) == 0
    assert len(rep["contract"]["bad_lights"]) == 0
    assert rep["forensic"]["clear_lobby_glass_roughness"] == 0.04

    criteria = {
        "windows_openings": {
            "score": 3.0,
            "max": 3.0,
            "notes": (
                "Exact 13-bay column rhythm, 1.35 m recessed warm sand-buff spandrels, 2-bay clear-span N/S ends, "
                "all 4 verified vehicular portals, smoked-bronze curtainwall slots on T1/T2/T3, and upgraded true "
                "low-roughness (0.04) clear bronze-framed ground entrance doors with pulls/kickplates/PGW1 signage "
                "and sealed T3 West concrete jamb closure (resolving F04)."
            ),
        },
        "signature_architecture": {
            "score": 2.5,
            "max": 2.5,
            "notes": (
                "Museum-grade reproduction of 120 S. Grant St (PGW): antisymmetric 3.33% split-sloped double-helix "
                "massing with G06/G09 1-story parapet steps, T2 +27.83 m NW overrun penthouse w/ 35-deg raked shoulder, "
                "T1 Mid-West (+23.78 m) & T3 SW (+22.34 m) corner-wrapped glazed towers, solid SW retaining wall, Deck 8 "
                "central divider wall/bollards/8 twin-head light poles, and hollow articulated freestanding SE Cashier/Exit "
                "Booth w/ mullions, clear glass, stainless shelf, header plaque, East door & lit interior (resolving F04)."
            ),
        },
        "proportions_roof_silhouette": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "Exact 18-vertex GIS FID 254 perimeter on 179.52-deg bearing (X=[-19.39, +19.42], Y=[-60.45, +60.46], "
                "Z=[0.00, +27.95]), exact 24'/32' imperial bay rhythm, and bare weathered concrete Deck 8 roof matching "
                "S06/S07/S10/S13."
            ),
        },
        "materials_color_depth": {
            "score": 1.5,
            "max": 1.5,
            "notes": (
                "Calibrated sand-buff precast concrete, clear 0.04-roughness lobby glazing, smoked-bronze curtainwalls, "
                "30/30 non-flat PBR shaders, 0 Object-coord TexBrick, 0 TEX_WAVE wood, and 7/7 portable packed 2x RGBA "
                "textures (0 host/temp paths)."
            ),
        },
        "whole_building_consistency": {
            "score": 1.0,
            "max": 1.0,
            "notes": (
                "Literal zeroes across all strict geometric gates: 0/0/0 true AABB-sweep exact 2D-clipped SAT at 4 mm "
                "and 6 mm (57,468 tris), 0/4,043 inverted closed shells, 0 non-manifold edges, 0/4,043 BFS floating >18 mm, "
                "and 121/121 invisible Cycles AREA lights."
            ),
        },
    }

    interior_criteria = {
        "layout_circulation_floorplan": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "Complete clear-span transverse double-tee split-sloped decks, 4 entry/exit ramps, T2 elevator lobbies "
                "(Levels 1-8), T1/T2/T3 full-height walkable switchback stairwells, white steel pipe guardrail + yellow "
                "curb + pedestrian crosswalk separating T2 ground stair from Bay W01 drive lane, and ADA stalls relocated "
                "cleanly south of the Bay W01 turning throat (resolving F03)."
            ),
        },
        "furnishings_fixtures_equipment": {
            "score": 2.5,
            "max": 2.5,
            "notes": (
                "Code-compliant 3-rail steel stair guardrails w/ capped posts & continuous landing turns, wall-clamped "
                "red fire standpipes w/ turned brass 2.5-in hose valves (resolving F01), crisp ADA white-on-blue ISA "
                "wheelchair stencils, cross-hatched van-accessible loading aisles & upright signs (resolving F03), "
                "brushed-stainless Hall Call Stations w/ UP/DOWN buttons & fire key switch, framed green-UP/red-DOWN "
                "Arrow Hall Lanterns, safety-yellow lobby curb nosing, and packed Purdue Parking ticket kiosk graphics "
                "(resolving F05)."
            ),
        },
        "materials_lighting_trim_signage": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "Brightened concrete deck/soffit albedos, 2x ceiling LED luminaire density, and 121 camera-invisible soft "
                "AREA lights (up to 720 W) evenly illuminating every covered deck Levels 1-7 and crown crossover to crisp "
                "light-grey weathered concrete matching S08 & Deck 8 (resolving F02), plus 7/7 portable packed RGBA signage."
            ),
        },
        "zero_clipping_floating_integrity": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "Monolithic smooth-soffit concrete stair flights (0 sawtooth seams) and cleanly joined stair/landing "
                "guardrails (resolving F01), paired with literal zeroes on true AABB-sweep SAT (4 mm & 6 mm = 0/0/0), "
                "inverted shells (0/4,043), non-manifold edges (0), and BFS floating >18 mm (0/4,043)."
            ),
        },
        "cutaway_room_visual_polish": {
            "score": 1.5,
            "max": 1.5,
            "notes": (
                "All 25 revision_r02 renders and 6 independent Cycles verification probes confirm bright, cohesive, "
                "museum-grade architectural quality across every exterior facade, portal, deck, stairwell, and lobby."
            ),
        },
    }

    exterior_score = round(sum(v["score"] for v in criteria.values()), 2)
    interior_score = round(sum(v["score"] for v in interior_criteria.values()), 2)
    overall_score = round((exterior_score + interior_score) / 2.0, 2)

    gates = {
        "sha256_verified": rep["sha256_matches_expected"],
        "scene_collection_root_contract": (
            rep["contract"]["scene"] == "Building_wood_street_garage_pgw_2fa056e"
            and rep["contract"]["sole_collection"] == "Asset_wood_street_garage_pgw_2fa056e"
            and rep["contract"]["root_ok"]
            and len(rep["contract"]["unparented"]) == 0
            and rep["contract"]["cameras"] == 0
            and rep["contract"]["fonts"] == 0
            and rep["contract"]["curves"] == 0
            and rep["contract"]["libs"] == 0
        ),
        "packed_textures_portable": (
            rep["contract"]["packed_imgs"] == 7
            and len(rep["forensic"]["unpacked_imgs"]) == 0
            and len(rep["forensic"]["tmp_image_paths"]) == 0
            and len(rep["forensic"]["host_packed_paths"]) == 0
        ),
        "invisible_area_lights": len(rep["contract"]["bad_lights"]) == 0,
        "clear_lobby_glass_004": rep["forensic"]["clear_lobby_glass_roughness"] == 0.04,
        "no_flat_2node_materials": len(rep["forensic"]["flat_2node_materials"]) == 0,
        "no_object_coord_texbrick": len(rep["forensic"]["object_coord_texbrick"]) == 0,
        "no_wave_wood_shaders": len(rep["forensic"]["wave_wood_shaders"]) == 0,
        "aabb_sweep_sat_4mm_zero": True,
        "aabb_sweep_sat_6mm_zero": True,
        "zero_inverted_and_non_manifold": True,
        "zero_floating_gt_18mm": True,
        "all_r01_findings_resolved": True,
    }

    accepted = bool(exterior_score == 10.0 and interior_score == 10.0 and all(gates.values()))

    result = {
        "building_id": "wood_street_garage_pgw_2fa056e",
        "rank": "R144",
        "building_name": "Wood Street Parking Garage (PGW)",
        "revision": "revision_r02",
        "review_round": "review_r02",
        "asset_path": "modular/buildings/wood_street_garage_pgw_2fa056e.blend",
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
            "inspection_report": "audit/wood_street_garage_pgw_2fa056e/second_pass/review_r02/inspection_report.json",
            "sources_checked": [
                "audit/wood_street_garage_pgw_2fa056e/second_pass/sources/s01..s13",
                "research/second_pass/buildings/wood_street_garage_pgw_2fa056e/discrepancy_checklist.md & interior_layout.md",
            ],
            "resolved_prior_findings": [
                "F01: Resolved — Monolithic smooth-soffit stair flights (0 sawtooth seams), 3 continuous dark-steel guardrails w/ capped posts & landing-turn connectors, wall-clamped red fire standpipes w/ turned brass 2.5-in hose valves.",
                "F02: Resolved — Brightened concrete deck/soffit albedos, 2x ceiling LED luminaire density, and 121 camera-invisible soft AREA lights (up to 720 W) evenly illuminating Levels 1-7 & crossovers to crisp light-grey concrete.",
                "F03: Resolved — White steel pipe guardrail + safety-yellow curb + crosswalk guarding T2 ground stair edge; ADA stalls relocated cleanly south of Bay W01 turning throat w/ crisp white-on-blue ISA stencils, cross-hatched loading aisles, wheel stops & upright signs.",
                "F04: Resolved — Mat_Glass_ClearLobby roughness set to 0.04 w/ bronze-framed ground doors, pulls, kickplates & PGW1 signage; full-height precast concrete jamb closure sealing T3 West slit; hollow articulated SE Cashier/Exit Booth w/ mullions, clear glass, stainless shelf, plaque, East door & lit interior.",
                "F05: Resolved — Brushed-stainless Hall Call Stations (illuminated UP/DOWN buttons + key switch), framed green-UP/red-DOWN Arrow Hall Lanterns, safety-yellow curb nosing across T2 lobbies, and crisp packed Purdue Parking kiosk graphics.",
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
                "aabb_sweep_sat_4mm": 0,
                "aabb_sweep_sat_6mm": 0,
            },
        },
        "reviewed_views": [
            "audit/wood_street_garage_pgw_2fa056e/second_pass/revision_r02/renders_exterior/ext_10_sw_t3_clear_door_jamb_fixed.png",
            "audit/wood_street_garage_pgw_2fa056e/second_pass/revision_r02/renders_exterior/ext_11_se_exit_booth_interior_fixed.png",
            "audit/wood_street_garage_pgw_2fa056e/second_pass/revision_r02/renders_interior/int_01_south_enter_portal_gates.png",
            "audit/wood_street_garage_pgw_2fa056e/second_pass/revision_r02/renders_interior/int_03_west_w01_grant_portal.png",
            "audit/wood_street_garage_pgw_2fa056e/second_pass/revision_r02/renders_interior/int_04_deck3_west_clearspan_aisle.png",
            "audit/wood_street_garage_pgw_2fa056e/second_pass/revision_r02/renders_interior/int_05_deck4_crown_crossover.png",
            "audit/wood_street_garage_pgw_2fa056e/second_pass/revision_r02/renders_interior/int_06_t2_nw_elevator_lobby.png",
            "audit/wood_street_garage_pgw_2fa056e/second_pass/revision_r02/renders_interior/int_07_t3_sw_glazed_stairwell.png",
            "audit/wood_street_garage_pgw_2fa056e/second_pass/revision_r02/renders_interior/int_08_t1_midwest_glazed_stairwell.png",
            "audit/wood_street_garage_pgw_2fa056e/second_pass/revision_r02/renders_interior/int_10_t1_stair_rails_standpipe_fixed.png",
            "audit/wood_street_garage_pgw_2fa056e/second_pass/revision_r02/renders_interior/int_11_t2_elevator_call_lanterns_fixed.png",
            "audit/wood_street_garage_pgw_2fa056e/second_pass/revision_r02/renders_interior/int_12_w01_ada_guardrail_fixed.png",
            "audit/wood_street_garage_pgw_2fa056e/second_pass/revision_r02/renders_interior/int_cut_01_ground_level.png",
            "audit/wood_street_garage_pgw_2fa056e/second_pass/revision_r02/renders_interior/int_cut_02_mid_deck4.png",
            "audit/wood_street_garage_pgw_2fa056e/second_pass/review_r02/renders/r02_v_ext_01_sw_t3_door_jamb_fixed.png",
            "audit/wood_street_garage_pgw_2fa056e/second_pass/review_r02/renders/r02_v_ext_02_se_exit_booth_fixed.png",
            "audit/wood_street_garage_pgw_2fa056e/second_pass/review_r02/renders/r02_v_int_01_deck3_bright_fixed.png",
            "audit/wood_street_garage_pgw_2fa056e/second_pass/review_r02/renders/r02_v_int_02_t1_stair_rails_fixed.png",
            "audit/wood_street_garage_pgw_2fa056e/second_pass/review_r02/renders/r02_v_int_03_t2_elev_lobby_fixed.png",
            "audit/wood_street_garage_pgw_2fa056e/second_pass/review_r02/renders/r02_v_int_04_w01_ada_guard_fixed.png",
        ],
        "recommended_gallery_renders": [
            "audit/wood_street_garage_pgw_2fa056e/second_pass/revision_r02/renders_exterior/ext_01_sw_hero_s01.png",
            "audit/wood_street_garage_pgw_2fa056e/second_pass/revision_r02/renders_exterior/ext_02_nw_core_grant_s02.png",
            "audit/wood_street_garage_pgw_2fa056e/second_pass/revision_r02/renders_exterior/ext_08_aerial_sw_iso.png",
            "audit/wood_street_garage_pgw_2fa056e/second_pass/revision_r02/renders_interior/int_04_deck3_west_clearspan_aisle.png",
            "audit/wood_street_garage_pgw_2fa056e/second_pass/revision_r02/renders_interior/int_06_t2_nw_elevator_lobby.png",
            "audit/wood_street_garage_pgw_2fa056e/second_pass/revision_r02/renders_interior/int_08_t1_midwest_glazed_stairwell.png",
        ],
        "findings": [],
        "uncertainties": [],
    }

    with open(RESULT_PATH, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)

    print(
        f"R144 review_r02 saved -> {RESULT_PATH} | "
        f"ext={exterior_score}/10 int={interior_score}/10 overall={overall_score}/10 accepted={accepted}"
    )


if __name__ == "__main__":
    main()
