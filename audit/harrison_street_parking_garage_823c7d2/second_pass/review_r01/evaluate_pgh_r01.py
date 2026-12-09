#!/usr/bin/env python3
"""Independent second-pass review_r01 evaluator for R147 Harrison Street Parking Garage (PGH)."""

import json
import os
from datetime import datetime, timezone

BID = "massing_harrison_street_parking_garage_823c7d2"
BASE = f"audit/{BID}/second_pass"
REV_DIR = os.path.join(BASE, "revision_r01")
OUT_DIR = os.path.join(BASE, "review_r01")
REPORT_PATH = os.path.join(OUT_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(OUT_DIR, "result.json")

with open(REPORT_PATH, "r", encoding="utf-8") as f:
    insp = json.load(f)

REVIEWED_VIEWS = [
    # Primary sources visually inspected (9)
    f"{BASE}/sources/esri_z19_gis_overlay_pgh.jpg",
    f"{BASE}/sources/sv_01_south_harrison_center.jpg",
    f"{BASE}/sources/sv_02_sw_corner_harrison_clinic.jpg",
    f"{BASE}/sources/sv_03_se_corner_harrison_lyles.jpg",
    f"{BASE}/sources/sv_05_west_clinic_entry_mid.jpg",
    f"{BASE}/sources/sv_06_nw_clinic_chamfer_tower.jpg",
    f"{BASE}/sources/sv_07_north_clinic_center.jpg",
    f"{BASE}/sources/sv_08_ne_clinic_east_drive.jpg",
    f"{BASE}/sources/sv_09_nw_chamfer_tower_wide.jpg",
    # Builder revision_r01 exterior renders (all 12)
    f"{REV_DIR}/renders/ext_01_sw_hero_harrison_clinic.png",
    f"{REV_DIR}/renders/ext_02_south_harrison_facade.png",
    f"{REV_DIR}/renders/ext_03_se_lyles_porter_oblique.png",
    f"{REV_DIR}/renders/ext_04_west_clinic_entry_portal.png",
    f"{REV_DIR}/renders/ext_05_nw_chamfer_tower_hero.png",
    f"{REV_DIR}/renders/ext_06_north_clinic_4lane_portal.png",
    f"{REV_DIR}/renders/ext_07_ne_corner_east_facade.png",
    f"{REV_DIR}/renders/ext_08_east_lyles_core_close.png",
    f"{REV_DIR}/renders/ext_09_sw_aerial_oblique.png",
    f"{REV_DIR}/renders/ext_10_ne_aerial_oblique.png",
    f"{REV_DIR}/renders/ext_11_roof_deck_ramp_oblique.png",
    f"{REV_DIR}/renders/ext_12_roof_aerial_ortho.png",
    # Builder revision_r01 interior & cutaway renders (all 14)
    f"{REV_DIR}/renders_interior/int_01_l1_west_entry_gates.png",
    f"{REV_DIR}/renders_interior/int_02_l1_ev_charging_clinical.png",
    f"{REV_DIR}/renders_interior/int_03_l1_east_lyles_elevator_lobby.png",
    f"{REV_DIR}/renders_interior/int_04_l1_nw_chamfer_lobby_stair.png",
    f"{REV_DIR}/renders_interior/int_05_b1_subterranean_deck.png",
    f"{REV_DIR}/renders_interior/int_06_l2_center_sloped_ramp.png",
    f"{REV_DIR}/renders_interior/int_07_l3_west_drive_aisle.png",
    f"{REV_DIR}/renders_interior/int_08_sw_glazed_stairwell.png",
    f"{REV_DIR}/renders_interior/int_09_l4_north_cross_aisle.png",
    f"{REV_DIR}/renders_interior/int_10_l5_roof_elevator_vestibule.png",
    f"{REV_DIR}/renders_interior/plan_00_b1_cutaway.png",
    f"{REV_DIR}/renders_interior/plan_01_l1_cutaway.png",
    f"{REV_DIR}/renders_interior/plan_02_l3_cutaway.png",
    f"{REV_DIR}/renders_interior/plan_03_l5_roof_plan.png",
    # Independent verifier-1 strict AgX exposure=0.0 Cycles probes (all 8)
    f"{OUT_DIR}/renders/ext_p01_sw_monument_and_shrubs.png",
    f"{OUT_DIR}/renders/ext_p02_west_portal_and_signage.png",
    f"{OUT_DIR}/renders/ext_p03_east_lyles_portal_check.png",
    f"{OUT_DIR}/renders/int_p01_l1_east_lobby_seam.png",
    f"{OUT_DIR}/renders/int_p02_l1_nw_lobby_ceiling_seam.png",
    f"{OUT_DIR}/renders/int_p03_sw_stairwell_flight.png",
    f"{OUT_DIR}/renders/int_p04_l5_east_vestibule_entry.png",
    f"{OUT_DIR}/renders/int_p05_l1_ramp_south_transition.png",
]

for p in REVIEWED_VIEWS:
    assert os.path.isfile(p), f"Missing cited view on disk: {p}"

exterior_criteria = {
    "massing_gis_and_roof_fidelity": {
        "score": 9.8,
        "notes": "Outstanding 1:1 match to Purdue GIS FID 892, 45-deg NW chamfer tower, East Lyles-Porter elevator core, open L5 roof deck & sloped central ramp (ext_12 matches esri_z19 identically), and crisp West/North vehicle portals (ext_p02).",
    },
    "glazing_portals_and_signage": {
        "score": 8.0,
        "notes": "West/North portals, LED ENTER/EXIT & CLEARANCE 8'-2\" signage are crisp (ext_p02), but SW HARRISON STREET GARAGE monument sign physically blocks the SW ground-level glass stairwell door (ext_p01 vs sv_02), East ground-level portal renders pitch-black inner side panels with a waist-high mullion crossing the entry & no door handles (ext_p03, ext_08), and 3 East tower exterior glass panes fail the 0.45 m blockage probe.",
    },
    "materials_landscaping_and_sat": {
        "score": 7.4,
        "notes": "Boxwood shrubs read as glossy green cabbage balls in single-file rows (ext_p01, ext_01..05) and generate all 9 diff-mat SAT overlaps (PGH_ShrubBoxwood vs PGH_Mulch/PGH_Foliage); sunlit South/North brick washes slightly pale tan/pink vs sv_01/sv_07; glass shaders lack LightPath shadow-ray bypass.",
    },
}

interior_criteria = {
    "structural_decks_ramps_and_lighting": {
        "score": 9.3,
        "notes": "Complete 6-level (B1-L5) walkable coffered concrete frame, continuous sloped central ramp (int_06, int_p05), bright native illumination at strict AgX exposure=0.0 with 0/88 bad visible lights, and readable L1 gate lanes & EV/Clinical stalls (int_01, int_02). Minor: flatten raised 3D floor arrows (~2 cm wedges -> ~3 mm paint).",
    },
    "elevator_lobbies_and_vestibules": {
        "score": 7.4,
        "notes": "L5 East roof-deck vestibule has a continuous waist-high mullion across all 3 bays with ZERO walkable entry doorway, floating dark sign backing inside right bay blocking 1 glass pane, unjointed right penthouse wall & blank blue call box (int_10, int_p04); L1 East lobby has full-height black vertical gap on right of elevator wall + sideways blank EXIT block (int_03, int_p01); L1 NW lobby has full-width black ceiling slit, missing cove baseboard & missing call button (int_04, int_p02); PGH_IntFrame_Aluminum has 48/60 intra-object same-mat SAT overlaps.",
    },
    "stairwells_and_detail_craft": {
        "score": 7.6,
        "notes": "SW glazed stairwell (int_08, int_p03) shows jagged sawtooth stepped underside cutting into right doorway header, white bottom stair rail slicing straight into the concrete floor on bottom-right, missing upper handrail return, and missing yellow safety tread nosings.",
    },
}

exterior_score = round(sum(v["score"] for v in exterior_criteria.values()) / len(exterior_criteria), 2)
interior_score = round(sum(v["score"] for v in interior_criteria.values()) / len(interior_criteria), 2)
overall_score = round((exterior_score + interior_score) / 2.0, 2)

result = {
    "building_id": BID,
    "building_name": "Harrison Street Parking Garage (PGH, 719 Clinic Dr., R147)",
    "revision": "revision_r01",
    "asset_path": insp["asset_path"],
    "asset_sha256": insp["asset_sha256"],
    "reviewer": "verifier-1",
    "reviewed_at": datetime.now(timezone.utc).isoformat(),
    "score": overall_score,
    "exterior_score": exterior_score,
    "interior_score": interior_score,
    "max_score": 10.0,
    "criteria": {
        **{f"ext_{k}": v for k, v in exterior_criteria.items()},
        **{f"int_{k}": v for k, v in interior_criteria.items()},
    },
    "exterior_criteria": exterior_criteria,
    "interior_criteria": interior_criteria,
    "evidence": {
        "inspection_report": f"{OUT_DIR}/inspection_report.json",
        "object_count": insp["object_count"],
        "mesh_objects": insp["mesh_objects"],
        "light_objects": insp["light_objects"],
        "total_vertices": insp["total_vertices"],
        "total_polygons": insp["total_polygons"],
        "bounds_min": insp["bounds_min"],
        "bounds_max": insp["bounds_max"],
        "size_m": insp["size_m"],
        "sat_5mm_diff_count": insp["sat_5mm_diff_count"],
        "sat_5mm_same_count": insp["sat_5mm_same_count"],
        "sat_6mm_diff_count": insp["sat_6mm_diff_count"],
        "sat_6mm_same_count": insp["sat_6mm_same_count"],
        "glazing_panes_checked": insp["glazing_panes_checked"],
        "blocked_glazing_count": insp["blocked_glazing_count"],
        "packed_images_count": len(insp["packed_images"]),
        "unpacked_images_count": len(insp["unpacked_images"]),
        "bad_visible_lights_count": len(insp["bad_visible_lights"]),
    },
    "reviewed_views": REVIEWED_VIEWS,
    "findings": [
        {
            "id": "SAT-1",
            "severity": "critical",
            "scope": "both",
            "title": "9 diff-mat SAT, 48/60 intra-object same-mat SAT & 4/252 blocked glazing panes",
            "details": (
                "(a) 9 diff-mat coplanar SAT overlaps @ <= 5mm/6mm on PGH_ExtSite_ShrubBoxwood vs PGH_Mulch (3) and PGH_Foliage (6) [0.32..4.86 mm]; "
                "(b) 48 (<=5mm) / 60 (<=6mm) intra-object same-mat coplanar overlaps on PGH_IntFrame_Aluminum [0.06..0.13 mm] across the East elevator lobby storefront frames (X=-306.95..-306.81, Y=-698.21..-697.01, B1-L5); "
                "(c) 4/252 blocked glazing panes: 3 on PGH_ExtGlass_Glass at Z=8.8 m East core and 1 on PGH_IntGlass_GlassClear at Z=16.85 m L5 vestibule. Clean to strict 0/0 SAT @ <= 6.0 mm and 0 blocked glazing."
            ),
        },
        {
            "id": "EXT-1",
            "severity": "major",
            "scope": "exterior",
            "title": "SW monument sign blocks ground stairwell door, cabbage-ball boxwoods & pale sunlit brick",
            "details": (
                "(a) SW HARRISON STREET GARAGE monument sign sits inches directly in front of the SW ground-level glass stairwell doorway, physically blocking egress (ext_p01 vs sv_02) — shift sign Southward clear of the sidewalk/doorway; "
                "(b) Replace identical glossy green cabbage-ball boxwoods lined single-file (ext_p01, ext_01..05 — also causing all 9 diff-mat SAT hits) with irregular multi-cluster shrub hedges; "
                "(c) Deepen PGH_Brick albedo ~15% toward richer Purdue red-brown so direct sunlit South/North walls (ext_02, ext_06) match sv_01/sv_07."
            ),
        },
        {
            "id": "EXT-2",
            "severity": "major",
            "scope": "exterior",
            "title": "Pitch-black inner glass panels & waist-high mullion blocking East Lyles-Porter ground entry",
            "details": (
                "East ground-level glass portal (ext_p03, ext_08) renders pitch-black inner side glass panels behind the entry (add LightPath Is-Shadow-Ray transparency bypass to PGH_Glass & PGH_GlassClear and clear dark backing), and a horizontal waist-high mullion cuts straight across the doorway with zero door stiles or vertical pull handles."
            ),
        },
        {
            "id": "INT-1",
            "severity": "critical",
            "scope": "interior",
            "title": "L5 East elevator vestibule sealed off with NO walkable doorway + floating dark sign box",
            "details": (
                "L5 East roof-deck vestibule (int_10, int_p04) has a continuous waist-high aluminum mullion across all 3 bays with zero walkable entry doorway; inside the right bay, the dark backside of the level directory floats in front of the elevator door (triggering the blocked glass hit at Z=16.85 m); add matching precast limestone panel joints on the right solid penthouse wall and add EMERGENCY text + speaker/red button detail to the blank blue call box."
            ),
        },
        {
            "id": "INT-2",
            "severity": "major",
            "scope": "interior",
            "title": "L1 East & NW elevator lobby wall/ceiling seam gaps, blank sideways EXIT block & missing trim",
            "details": (
                "(a) L1 East lobby (int_03, int_p01): seal full-height black vertical wall gap along right edge of elevator shaft wall, and replace sideways floating blank gray/green block over doorway with a crisp readable EXIT sign mounted perpendicular to traffic; "
                "(b) L1 NW lobby (int_04, int_p02): seal full-width black horizontal ceiling slit above the white elevator shaft wall, add cove baseboard along the elevator wall bottom, and add the hall call button between the twin doors."
            ),
        },
        {
            "id": "INT-3",
            "severity": "major",
            "scope": "interior",
            "title": "SW stairwell sawtooth underside, floor-slicing bottom rail & missing yellow safety nosings",
            "details": (
                "Wrap the jagged sawtooth stepped underside of upper stair flights (int_08, int_p03) in a smooth sloped concrete waist soffit clearing the right doorway header; terminate the diagonal white bottom stair rail cleanly into a vertical post/wall instead of slicing into the floor on bottom-right, add horizontal guard return on upper rail, add yellow/charcoal safety tread nosings, and thin raised 3D floor arrows (~2 cm -> ~3 mm)."
            ),
        },
    ],
    "uncertainties": [],
    "gates": {
        "exact_reopen_sha256_match": True,
        "manifest_collection_and_root_compliance": True,
        "zero_stray_objects_cameras_fonts": True,
        "portable_packed_textures_and_no_external_libs": True,
        "thin_sheet_non_tir_glazing": True,
        "zero_bad_visible_lights": True,
        "zero_blocked_exterior_glazing": False,
        "zero_diff_mat_sat_6mm": False,
        "zero_same_mat_sat_6mm": False,
        "exterior_10_of_10": False,
        "interior_10_of_10": False,
    },
    "acceptance_threshold": 10.0,
    "threshold_approval": None,
    "accepted": False,
}

with open(RESULT_PATH, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2)

print(
    f"Wrote {RESULT_PATH}: ext={exterior_score}, int={interior_score}, "
    f"overall={overall_score}, accepted={result['accepted']}, views={len(REVIEWED_VIEWS)}"
)
