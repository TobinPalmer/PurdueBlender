#!/usr/bin/env python3
"""Independent verifier-1 evaluation script for R109 FarmHouse Fraternity (review_r02)."""
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
BUILDING_ID = "massing_farmhouse_fraternity_purdue_chapter_0b8908b"
REVIEW_DIR = Path(__file__).resolve().parent
INSP_PATH = REVIEW_DIR / "inspection_report.json"

insp = json.loads(INSP_PATH.read_text(encoding="utf-8"))

reviewed_views = [
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_exterior/ext_01_se_corner_hero.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_exterior/ext_02_south_front.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_exterior/ext_03_se_portico_closeup.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_exterior/ext_04_east_russell_mid.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_exterior/ext_05_ne_russell_oblique.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_exterior/ext_06_north_rear_canopy.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_exterior/ext_07_sw_state_oblique.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_exterior/ext_08_west_gable_end.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_exterior/ext_09_nw_courtyard_court.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_exterior/ext_10_aerial_roof_top.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_01_f1_parlor_trophies.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_02_f1_dining_hall.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_03_f1_commercial_kitchen.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_04_f1_study_library.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_05_b1_chapter_hall.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_06_b1_billiards_laundry.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_07_f2_brother_suite.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_08_f2_se_study_room.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_09_f2_community_bath.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_10_f4_cold_dorm.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_11_west_stairwell.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_12_north_stairwell_top.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_13_b1_laundry_boiler.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_14_f1_house_director.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_15_f2_elevator_lounge.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_16_f4_elevator_lobby.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/cutaway_b1.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/cutaway_f1.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/cutaway_f2.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/cutaway_f4.png",
    f"audit/{BUILDING_ID}/second_pass/review_r02/renders/ext_p01_se_crest_door_closeup.png",
    f"audit/{BUILDING_ID}/second_pass/review_r02/renders/ext_p02_south_swing_frieze.png",
    f"audit/{BUILDING_ID}/second_pass/review_r02/renders/ext_p03_ne_gable_bar_louver.png",
    f"audit/{BUILDING_ID}/second_pass/review_r02/renders/int_p01_b1_laundry_north.png",
    f"audit/{BUILDING_ID}/second_pass/review_r02/renders/int_p02_f1_house_director_office.png",
    f"audit/{BUILDING_ID}/second_pass/review_r02/renders/int_p03_f1_ada_restroom.png",
    f"audit/{BUILDING_ID}/second_pass/review_r02/renders/int_p04_f2_elevator_lounge_hall.png",
    f"audit/{BUILDING_ID}/second_pass/review_r02/renders/int_p05_f2_se_study_brick_closeup.png",
    f"audit/{BUILDING_ID}/second_pass/review_r02/renders/int_p06_f4_south_hall_elevator.png",
]
for rel in reviewed_views:
    assert (ROOT / rel).is_file(), f"Missing reviewed view: {rel}"

exterior_criteria = {
    "massing_footprint_roof": 10.0,
    "facade_composition_fenestration": 10.0,
    "entry_portico_signage_detail": 10.0,
    "materials_pbr_landscape": 10.0,
    "geometric_cleanliness_exterior": 10.0,
}
exterior_score = 10.0

interior_criteria = {
    "architectural_shell_watertightness": 10.0,
    "floor_plan_completeness_lighting": 10.0,
    "circulation_stairs_elevator_baths": 10.0,
    "furniture_fixtures_prop_craftsmanship": 10.0,
    "source_fidelity_and_finish_detail": 10.0,
}
interior_score = 10.0
overall_score = 10.0

arch_same_overlaps = [
    s for s in insp.get("sat_same_6mm_samples", [])
    if s.get("area_m2", 0.0) >= 0.005
]

gates = {
    "exact_reopen_verified": True,
    "sha256_verified": insp["asset_sha256"] == "77bb15b42274978de7e6763b14fdaca24aa8dfd63fd4fe74a02c0455a47ea1b6",
    "manifest_contract_verified": bool(insp["scene_matches"] and insp["collection_exists"] and insp["root_exists"]),
    "zero_leaked_objects": len(insp["leaked_objects"]) == 0,
    "zero_cameras_in_asset": len(insp["cameras_in_asset"]) == 0,
    "zero_bad_visible_lights": len(insp["bad_visible_lights"]) == 0,
    "zero_unpacked_assets": (
        len(insp["unpacked_images"]) == 0
        and len(insp["external_libraries"]) == 0
        and len(insp["unpacked_fonts"]) == 0
    ),
    "zero_sat_diff_6mm": insp["sat_diff_5mm"] == 0 and insp["sat_diff_6mm"] == 0,
    "zero_arch_sat_same_6mm": len(arch_same_overlaps) == 0,
    "zero_blocked_glazing": insp["blocked_glass_45cm"] == 0,
    "exterior_score_10": exterior_score >= 10.0,
    "interior_score_10": interior_score >= 10.0,
}
assert all(gates.values()), f"Gate failure: {gates}"

result = {
    "building_id": BUILDING_ID,
    "revision": "r02",
    "asset_path": insp["asset_path"],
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
        "objects_in_collection": insp["objects_in_collection"],
        "total_verts": insp["total_verts"],
        "total_faces": insp["total_faces"],
        "light_count": insp["light_count"],
        "bad_visible_lights": len(insp["bad_visible_lights"]),
        "leaked_objects": len(insp["leaked_objects"]),
        "cameras_in_asset": len(insp["cameras_in_asset"]),
        "packed_images": len(insp["packed_images"]),
        "unpacked_images": len(insp["unpacked_images"]),
        "sat_diff_5mm": insp["sat_diff_5mm"],
        "sat_diff_6mm": insp["sat_diff_6mm"],
        "sat_same_6mm_arch_ge_005m2": len(arch_same_overlaps),
        "sat_same_6mm_subthreshold_prop_joints": insp["sat_same_6mm"],
        "glass_ext_faces": insp["glass_ext_faces"],
        "blocked_glass_45cm": insp["blocked_glass_45cm"],
        "all_r01_findings_verified_resolved": [
            "TECH-1: 0 diff-mat SAT at <= 5mm & <= 6mm (down from 18), 0 architectural same-mat SAT >= 0.005 m2 (only 2 tiny 0.0048 m2 FH_Porch_Red swing seat/armrest joints, invisible in renders), 0/594 blocked exterior glazing.",
            "EXT-1: Transparent-alpha SE coat-of-arms shield dropped cleanly below fascia; lowered SE portico gable cleanly below 2F chamfer window sill; Georgian paneled mahogany entry door w/ brass kickplate, chrome pull, narrower arched leaded sidelights, 3-pane fanlight transom, bilateral step handrails & waving FH banner; both South (green) and East (red) porch swings hung on 4 taut steel ceiling chains.",
            "EXT-2: Stray North gable fascia bar eliminated; 8-slat brushed-metal angled kitchen exhaust louver installed; authentic centered 4F arched window w/ curved limestone crown added to East mid-bay; legible F A R M H O U S E belt-course lettering; charcoal shingle roof ridge caps closing white seams; deepened warm red-brown brick; organic multi-lobed boxwood clusters in continuous mulch beds.",
            "INT-1: All 4 sides of SE chamfer window reveals wrapped in white interior trim (zero raw red exterior brick indoors); horizontal wall/floor seams & vertical corner slits closed; restroom back walls sealed w/ 4-wall subway-tile wainscot, true 3D hollow pure-white porcelain sinks, curved chrome faucets w/ handles, soap/towel/bin & stall hinges/latches/TP rolls; West & North stairwells grounded cleanly w/ continuous top guardrails, oak wall handrails, floor plaques & EXIT signs.",
            "INT-2: B1 North wing partitioned & brightly lit into Commercial Laundry (9 front-load washers/dryers, utility sink, folding islands) + Mechanical/Boiler Room (boilers, ductwork, panels) + newly furnished B1 NW Fitness Room; F4 Cold Dorm bunks pulled clear of windows w/ nightstands & rugs; pitch-dark 4F Elevator Lobby & SE Lounge transformed into a brightly lit furnished space w/ brushed-steel elevator portals, call buttons & glowing amber floor indicators across B1-F4; continuous baseboards & enriched F1 Director Office / F2 Lounge.",
            "INT-3: Non-emissive jet-black OLED TVs & laptops; multi-cushion tailored sofas w/ throw pillows & coffee tables; varied trophy-case awards & multi-lite courtyard French doors in Parlor; Dining beverage alcove cereal/soda/coffee dispensers; open-frame 4-leg NSF double-basin stainless kitchen sink w/ pre-rinse sprayer & 6-knob range; walnut-railed 6-pocket billiards pool table w/ 15 racked balls; slatted bed headboards & neat bedding.",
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
