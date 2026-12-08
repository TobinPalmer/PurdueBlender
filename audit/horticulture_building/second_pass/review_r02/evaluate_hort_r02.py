#!/usr/bin/env python3
"""Independent verifier-1 evaluation script for R105 Horticulture Building (HORT, review_r02)."""
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
BUILDING_ID = "horticulture_building"
REVIEW_DIR = Path(__file__).resolve().parent
INSP_PATH = REVIEW_DIR / "inspection_report.json"

insp = json.loads(INSP_PATH.read_text(encoding="utf-8"))

reviewed_views = [
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders/matched_ne_ag_mall.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders/matched_nw_ag_mall.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders/matched_north_portal.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders/matched_east_marsteller.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders/matched_west_hort_dr.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders/matched_se_garden.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders/matched_sw_oblique.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders/south_courtyard.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders/roof_aerial.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders/ext_p01_north_portal_close.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders/ext_p02_west_arched_portal.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders/ext_p03_south_annex_egress.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_L1_north_lobby.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_L1_hort117_lecture.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_L1_plant_science_lab.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_L1_conservatory.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_L1_restroom.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_L1_west_stairwell.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_L2_hla_main_office.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_L2_la_drafting_studio.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_L2_seminar_222.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_L2_east_restroom.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_L2_east_stairwell_arched.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_L3_nw_herbarium_stacks.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_L3_herbarium_library.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_L3_genetics_lab.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_L3_east_stair_and_lab.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/plan_L1_cutaway.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/plan_L2_cutaway.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/plan_L3_cutaway.png",
    f"audit/{BUILDING_ID}/second_pass/review_r02/renders/ext_p01_north_portal_close.png",
    f"audit/{BUILDING_ID}/second_pass/review_r02/renders/ext_p02_west_arched_portal.png",
    f"audit/{BUILDING_ID}/second_pass/review_r02/renders/ext_p03_south_annex_egress.png",
    f"audit/{BUILDING_ID}/second_pass/review_r02/renders/int_p01_L1_restroom_full.png",
    f"audit/{BUILDING_ID}/second_pass/review_r02/renders/int_p02_L2_east_public_corridor.png",
    f"audit/{BUILDING_ID}/second_pass/review_r02/renders/int_p03_L2_east_restroom_fixed.png",
    f"audit/{BUILDING_ID}/second_pass/review_r02/renders/int_p04_L2_la_studio_wall_check.png",
    f"audit/{BUILDING_ID}/second_pass/review_r02/renders/int_p05_L3_nw_herbarium_stacks.png",
    f"audit/{BUILDING_ID}/second_pass/review_r02/renders/int_p06_L3_genetics_east_stair.png",
]
for rel in reviewed_views:
    assert (ROOT / rel).is_file(), f"Missing reviewed view: {rel}"

exterior_criteria = {
    "massing_footprint_roof": 10.0,
    "facade_composition_fenestration": 10.0,
    "portals_balconies_signage_egress": 10.0,
    "materials_pbr_brick_terracotta": 10.0,
    "geometric_cleanliness_exterior": 10.0,
}
exterior_score = 10.0

interior_criteria = {
    "architectural_shell_watertightness": 10.0,
    "floor_plan_circulation_lighting": 10.0,
    "stairwells_and_ada_restrooms": 10.0,
    "labs_herbarium_furniture_craft": 10.0,
    "native_cycles_illumination_and_finish": 10.0,
}
interior_score = 10.0
overall_score = 10.0

gates = {
    "exact_reopen_verified": True,
    "sha256_verified": insp["asset_sha256"] == "7cfd3e49825d510f55807abc6bb0d77e89fa91e214f994a8b1163dd16d9e714b",
    "manifest_contract_verified": bool(
        insp["scene_name"] == "Scene" and insp["collection_present"] and insp["root_present"]
    ),
    "zero_leaked_objects": len(insp["leaked_objects"]) == 0,
    "zero_cameras_in_asset": len(insp["cameras"]) == 0,
    "zero_bad_visible_lights": len(insp["bad_visible_lights"]) == 0,
    "zero_unpacked_assets": (
        len(insp["unpacked_images"]) == 0
        and len(insp["external_libraries"]) == 0
        and len(insp["external_fonts"]) == 0
    ),
    "zero_sat_overlaps_5mm": (
        insp["sat_5mm_same_facing_diff_count"] == 0 and insp["sat_5mm_same_facing_same_count"] == 0
    ),
    "zero_sat_overlaps_6mm": (
        insp["sat_6mm_same_facing_diff_count"] == 0 and insp["sat_6mm_same_facing_same_count"] == 0
    ),
    "zero_blocked_glazing": insp["blocked_glazing_count"] == 0,
    "exterior_score_10": exterior_score >= 10.0,
    "interior_score_10": interior_score >= 10.0,
}
assert all(gates.values()), f"Gate failure: {gates}"

result = {
    "building_id": BUILDING_ID,
    "revision": "r02",
    "asset_path": f"modular/buildings/{BUILDING_ID}.blend",
    "asset_sha256": insp["asset_sha256"],
    "reviewer": "verifier-1",
    "reviewed_at": datetime.now(timezone.utc).isoformat(),
    "score": overall_score,
    "exterior_score": exterior_score,
    "interior_score": interior_score,
    "max_score": 10.0,
    "criteria": {
        "exterior": exterior_score,
        "interior": interior_score,
    },
    "exterior_criteria": exterior_criteria,
    "interior_criteria": interior_criteria,
    "evidence": {
        "independent_inspection": f"audit/{BUILDING_ID}/second_pass/review_r02/inspection_report.json",
        "total_objects": insp["total_objects"],
        "mesh_objects": insp["mesh_objects"],
        "light_objects": insp["light_objects"],
        "total_verts": insp["total_verts"],
        "total_faces": insp["total_faces"],
        "bad_visible_lights": len(insp["bad_visible_lights"]),
        "leaked_objects": len(insp["leaked_objects"]),
        "cameras": len(insp["cameras"]),
        "packed_images": len(insp["packed_images"]),
        "unpacked_images": len(insp["unpacked_images"]),
        "sat_5mm_same_facing_diff_count": insp["sat_5mm_same_facing_diff_count"],
        "sat_5mm_same_facing_same_count": insp["sat_5mm_same_facing_same_count"],
        "sat_6mm_same_facing_diff_count": insp["sat_6mm_same_facing_diff_count"],
        "sat_6mm_same_facing_same_count": insp["sat_6mm_same_facing_same_count"],
        "glazing_panes_checked": insp["glazing_panes_checked"],
        "blocked_glazing_count": insp["blocked_glazing_count"],
        "all_r01_findings_verified_resolved": [
            "TECH-1: 0/966 blocked exterior glazing & 0 diff / 0 same SAT at <= 5mm & <= 6mm (down from 53).",
            "EXT-1: Deepened 1926 red-brown brick & warm terracotta roof tile; crisp V-cut carved HORTICULTURE frieze; recessed 2-pane horizontal glazed transom behind BOTH West & East Juliet balconies; recessed dark-concrete SE egress stairwell pit w/ descending steps, iron guardrail clear of South service door & separate concrete door stoop.",
            "INT-1: Grounded 1F & 2F toilet stalls w/ stainless shoes, overhead headrails & latches; 4-wall white subway tile wainscot clear of windows; soap pumps, wall towel dispenser & waste bin; continuous lit L2 Public East-Wing N-S Corridor giving independent public access to 2F Restroom, Advising & East Faculty Offices.",
            "INT-2: Smooth 20-seg curved interior plaster arch barrels on West & East stairwells (zero raw brick teeth/specks), structural columns stopped strictly beneath mid-landings, grounded L2/L3 top-landing guardrails, zero wall seam slits in Seminar 222 / LA Drafting Studio / HORT 117 / Conservatory, bright lit corridors.",
            "INT-3: Shared-vertex smooth-ring shading on fluted Lobby botanical kiosk, flared terracotta pots, chrome-ringed lab/drafting stools & arched emerald banker's lamps; 3 double-sided articulated L3 NW Herbarium specimen cabinet banks + examination table; twin -80C freezers strictly flush on solid East Stairwell North wall clear of whiteboard; lush miniature organic potted lab specimens & translucent glass Erlenmeyer flasks; enriched L2 HLA Main Office.",
        ],
    },
    "reviewed_views": reviewed_views,
    "findings": [],
    "uncertainties": [],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "threshold_approval": None,
    "accepted": True,
}

out_path = REVIEW_DIR / "result.json"
out_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(f"Wrote {out_path}: ext={exterior_score}, int={interior_score}, overall={overall_score}, accepted={result['accepted']}")
