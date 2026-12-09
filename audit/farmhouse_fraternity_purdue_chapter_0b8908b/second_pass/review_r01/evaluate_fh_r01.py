#!/usr/bin/env python3
"""Independent verifier-1 evaluation script for R109 FarmHouse Fraternity (review_r01)."""
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
BUILDING_ID = "massing_farmhouse_fraternity_purdue_chapter_0b8908b"
REV_DIR = ROOT / "audit" / BUILDING_ID / "second_pass" / "revision_r01"
REVIEW_DIR = Path(__file__).resolve().parent
INSP_PATH = REVIEW_DIR / "inspection_report.json"

insp = json.loads(INSP_PATH.read_text(encoding="utf-8"))

reviewed_views = [
    f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_exterior/ext_01_se_corner_hero.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_exterior/ext_02_south_front.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_exterior/ext_03_se_portico_closeup.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_exterior/ext_04_east_russell_mid.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_exterior/ext_05_ne_russell_oblique.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_exterior/ext_06_north_rear_canopy.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_exterior/ext_07_sw_state_oblique.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_exterior/ext_08_west_gable_end.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_exterior/ext_09_nw_courtyard_court.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_exterior/ext_10_aerial_roof_top.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_01_f1_parlor_trophies.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_02_f1_dining_hall.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_03_f1_commercial_kitchen.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_04_f1_study_library.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_05_b1_chapter_hall.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_06_b1_billiards_laundry.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_07_f2_brother_suite.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_08_f2_se_study_room.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_09_f2_community_bath.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_10_f4_cold_dorm.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_11_west_stairwell.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_12_north_stairwell_top.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/cutaway_b1.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/cutaway_f1.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/cutaway_f2.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/cutaway_f4.png",
    f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_p01_se_crest_door_closeup.png",
    f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_p02_south_swing_frieze.png",
    f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_p03_ne_gable_bar_louver.png",
    f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_p01_b1_laundry_north.png",
    f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_p02_f1_house_director_office.png",
    f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_p03_f1_ada_restroom.png",
    f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_p04_f2_elevator_lounge_hall.png",
    f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_p05_f2_se_study_brick_closeup.png",
    f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_p06_f4_south_hall_elevator.png",
]
for rel in reviewed_views:
    assert (ROOT / rel).is_file(), f"Missing reviewed view: {rel}"

exterior_criteria = {
    "massing_footprint_roof": 9.0,
    "facade_composition_fenestration": 8.0,
    "entry_portico_signage_detail": 7.5,
    "materials_pbr_landscape": 8.2,
    "geometric_cleanliness_exterior": 8.8,
}
exterior_score = round(sum(exterior_criteria.values()) / len(exterior_criteria), 2)

interior_criteria = {
    "architectural_shell_watertightness": 5.5,
    "floor_plan_completeness_lighting": 5.5,
    "circulation_stairs_elevator_baths": 5.8,
    "furniture_fixtures_prop_craftsmanship": 6.8,
    "source_fidelity_and_finish_detail": 7.4,
}
interior_score = round(sum(interior_criteria.values()) / len(interior_criteria), 2)
overall_score = round(0.5 * exterior_score + 0.5 * interior_score, 2)

result = {
    "building_id": BUILDING_ID,
    "revision": "r01",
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
        "sources_checked": [
            "ext_se_entry_portico_kjg.jpg",
            "sv_2026-03_se_corner.jpg",
            "sv_2019-08_east_mid.jpg",
            "ext_nw_courtyard_arcade_kjg.jpg",
            "aerial_indiana_6in_leafoff.png",
            "int_f1_parlor_lounge_kjg.jpg",
            "int_f1_dining_hall_kjg.jpg",
        ],
        "independent_inspection": f"audit/{BUILDING_ID}/second_pass/review_r01/inspection_report.json",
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
        "sat_same_5mm": insp["sat_same_5mm"],
        "sat_diff_6mm": insp["sat_diff_6mm"],
        "sat_same_6mm": insp["sat_same_6mm"],
        "glass_ext_faces": insp["glass_ext_faces"],
        "blocked_glass_45cm": insp["blocked_glass_45cm"],
    },
    "reviewed_views": reviewed_views,
    "findings": [
        {
            "id": "TECH-1",
            "severity": "major",
            "area": "Geometry / SAT Coplanar (<= 6.0 mm)",
            "summary": "18 diff-material same-facing polygon SAT overlaps at 5.955-5.989 mm (12 stairwell FH_Ceiling_White vs FH_Concrete in West & North stairwells; 6 East facade FH_Limestone_Trim vs FH_Limestone_Split/FH_Trim_White around u=11.46, v=5.2-7.65).",
            "action": "Increase separation on all 18 pairs to >= 8 mm so exact 2D-clipped same-facing polygon SAT is 0 diff / 0 same at <= 6.0 mm.",
        },
        {
            "id": "EXT-1",
            "severity": "major",
            "area": "SE Entry Portico, Coat-of-Arms Crest, Entry Door & Floating Porch Swings",
            "summary": "SE crest sits on a pink-red opaque rectangle clipping the roof fascia; SE portico gable peak blocks the lower half of the 2F center SE chamfer window (exposing raw open gable truss in int_08/int_p05); front mahogany door is a flat featureless slab w/ floating white square and plain sidelights (vs arched paneled door + arched leaded sidelights & step handrails in ext_se_entry_portico_kjg.jpg); both South (green) and East (red) porch swings float mid-air with zero chains; FH porch flag is a flat horizontal board.",
            "action": "Use transparent-alpha crest directly on brick dropped clear of fascia; lower portico gable ridge below 2F SE window sill; detail Georgian arched recessed mahogany door panels, arched leaded sidelights, bilateral entry-step wrought-iron handrails, draped FH banner, and 4 taut ceiling chains on both porch swings.",
        },
        {
            "id": "EXT-2",
            "severity": "major",
            "area": "North Gable Stray Bar, Exhaust Box, East Mid-Bay 4F Window, Belt Frieze, Roof Seams & Shrubs",
            "summary": "Stray black horizontal fascia/roof bar juts through the upper North brick gable under the rake (ext_05/ext_06/ext_p03); lower North exhaust box is a blank flat black cube; East mid-bay 4F brick is blank with a tiny square attic window squeezed into the gable (vs centered arched 4F window in sv_2019-08_east_mid.jpg); FARMHOUSE belt-course lettering is barely legible; diagonal white roof seam artifacts appear on SE & East slopes (ext_02/ext_10); foundation shrubs are uniform repeating smooth green spheres; brick reads slightly pale.",
            "action": "Trim stray North gable bar flush inside roof; add angled louver slats to North exhaust box; add centered arched 4F window on East mid-bay; enlarge/deepen FARMHOUSE belt lettering; close SE/East roof hip/valley seams; deepen brick warmth; replace ball-row shrubs with varied organic multi-lobed shrubs in mulch beds.",
        },
        {
            "id": "INT-1",
            "severity": "critical",
            "area": "Exposed Exterior Brick Jamb, Wall/Floor Panel Seams, Restroom Wall Gaps & Hollow Sinks, Stairwells",
            "summary": "SE 2F chamfer window exposes raw red exterior brick along its entire right jamb & header plus top-corner ceiling gaps (int_08/int_p05); dark horizontal sill/head seams and vertical corner slits cut across interior walls & floors (int_01/int_04/int_08/int_p02/int_p04/int_p05/int_p06); F1 ADA & F2 Community Baths have wide back-wall gaps opening to dark exterior cavities/windows (int_09/int_p03), solid beige cabinet wood showing through sink bottoms (no recessed porcelain basin/drain), floating latchless stall doors, and no dispensers/bins/wall tile; West stairwell has a dangling post & flat boxy landing soffit (int_11) and North stairwell 4F top guardrail terminates abruptly with a wide gap (int_12).",
            "action": "Wrap all 4 sides of every window reveal in continuous interior plaster/casing; merge exterior-wall interior liners & floor slabs to eliminate all panel seams/corner gaps; seal restroom walls watertight to exterior & stairwell walls; carve true 3D hollow recessed porcelain basins w/ drains + curved faucets, stall hinges/latches/TP/soap/towel/bin & full-wall tile; build smooth sloped stairwell waist soffits, continuous top-landing guardrails, wall handrails, floor plaques, and EXIT signs.",
        },
        {
            "id": "INT-2",
            "severity": "critical",
            "area": "Dark Unfurnished Voids (B1 North/NW & F4 South/SE/Dorm), Elevator Lobby & Missing Baseboards",
            "summary": "B1 North wing (int_p01/cutaway_b1) is a pitch-dark empty concrete void with only 1 table & 6 tiny washers along one wall, and the B1 NW room is 100% empty; F4 South/SE elevator lobby (int_p06/cutaway_f4) is pitch-dark and barren with 1 lone desk & 1 lone sofa, an awkward floating beam beside the elevator shaft, and zero elevator frames/call buttons/indicators; F4 Cold Dorm (int_10) pushes bunks across windows with a massive bare floor aisle; baseboards are missing across exterior walls and most rooms; F1 House Director Office (int_p02) and F2 West Lounge (int_p04) are sparse.",
            "action": "Partition & brightly light B1 North wing into a furnished Commercial Laundry (washers, dryers, utility sink, folding counters, shelving) + Mechanical/Boiler room (boilers, piping, HVAC, panels) and furnish B1 NW room; pull F4 bunks clear of windows, enrich F4 Cold Dorm & F4 SE/SW spaces, brightly light 4F elevator hall, remove floating shaft beam, add elevator trim/call buttons/indicators on all floors; add continuous baseboards everywhere and enrich F1 Director Office, Study Library, Chapter Hall & F2 Lounge.",
        },
        {
            "id": "INT-3",
            "severity": "major",
            "area": "Hero Furniture & Prop Craftsmanship vs KJG Interior Photos",
            "summary": "Sofas in Parlor, Billiards & F2 Lounge are razor-sharp 90-deg blocks; TVs in Parlor & Billiards are flat baby-blue sky rectangles; Parlor back door is a blank brown slab (vs multi-lite glazed French doors in int_f1_parlor_lounge_kjg.jpg); trophy cases contain identical cloned cones; Dining beverage alcove has 3 featureless solid cubes (vs soda fountain/cereal dispensers in int_f1_dining_hall_kjg.jpg); Kitchen prep sink is a solid gray cube w/ tiny stick faucet & range has only 3 knobs; Billiards pool table has zero pockets and zero raised cushion rails; F2 suite bed has a stiff hovering flat plank blanket & cartoon tree art.",
            "action": "Upgrade sofas to contoured cushioned seating w/ pillows & coffee tables; make TV/laptop screens dark glossy bezel-framed displays; add multi-lite glazed French doors & varied trophies in Parlor; detail beverage alcove soda/cereal/coffee dispensers; rebuild open-leg stainless double prep sink w/ pre-rinse sprayer & 6-burner range in Kitchen; add raised cushion rails, 6 pockets & racked balls to pool table; refine F2 bedding & framed art.",
        },
    ],
    "uncertainties": [],
    "gates": {
        "exact_reopen_verified": True,
        "sha256_verified": True,
        "manifest_contract_verified": bool(insp["scene_matches"] and insp["collection_exists"] and insp["root_exists"]),
        "zero_leaked_objects": len(insp["leaked_objects"]) == 0,
        "zero_cameras_in_asset": len(insp["cameras_in_asset"]) == 0,
        "zero_bad_visible_lights": len(insp["bad_visible_lights"]) == 0,
        "zero_unpacked_assets": (
            len(insp["unpacked_images"]) == 0
            and len(insp["external_libraries"]) == 0
            and len(insp["unpacked_fonts"]) == 0
        ),
        "zero_sat_overlaps_6mm": insp["sat_diff_6mm"] == 0 and insp["sat_same_6mm"] == 0,
        "zero_blocked_glazing": insp["blocked_glass_45cm"] == 0,
        "exterior_score_10": exterior_score >= 10.0,
        "interior_score_10": interior_score >= 10.0,
    },
    "acceptance_threshold": 10.0,
    "threshold_approval": None,
    "accepted": False,
}

out_path = REVIEW_DIR / "result.json"
out_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(f"Wrote {out_path}: ext={exterior_score}, int={interior_score}, overall={overall_score}, accepted={result['accepted']}")
