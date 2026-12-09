#!/usr/bin/env python3
"""Independent second-pass review_r01 evaluator for R137 Maclure Cooperative (maclure_cooperative)."""

import json
import os
from datetime import datetime, timezone

BASE = "audit/maclure_cooperative/second_pass"
REV_DIR = os.path.join(BASE, "revision_r01")
OUT_DIR = os.path.join(BASE, "review_r01")
REPORT_PATH = os.path.join(OUT_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(OUT_DIR, "result.json")

with open(REPORT_PATH, "r", encoding="utf-8") as f:
    insp = json.load(f)

REVIEWED_VIEWS = [
    # Primary sources visually inspected
    f"{BASE}/sources/esri_z20_fid822_overlay.png",
    f"{BASE}/sources/tour/35_EXT_img-8619.jpg",
    f"{BASE}/sources/tour/36_EXT_img-6426.jpg",
    f"{BASE}/sources/tour/37_EXT_img-6427.jpg",
    f"{BASE}/sources/tour/04_1F_img-8289.jpg",
    f"{BASE}/sources/tour/28_CAD_img-0228-orig.jpg",
    f"{BASE}/sources/tour/30_BSM_img-8303.jpg",
    # Builder revision_r01 exterior renders (all 10)
    f"{REV_DIR}/renders_exterior/ext_01_south_hero_sw.png",
    f"{REV_DIR}/renders_exterior/ext_02_south_front_straight.png",
    f"{REV_DIR}/renders_exterior/ext_03_se_porch_boulder_closeup.png",
    f"{REV_DIR}/renders_exterior/ext_04_sw_deck_swing_closeup.png",
    f"{REV_DIR}/renders_exterior/ext_05_west_chauncey_elev.png",
    f"{REV_DIR}/renders_exterior/ext_06_nw_corner.png",
    f"{REV_DIR}/renders_exterior/ext_07_north_rear_parking.png",
    f"{REV_DIR}/renders_exterior/ext_08_east_elev.png",
    f"{REV_DIR}/renders_exterior/ext_09_aerial_sw.png",
    f"{REV_DIR}/renders_exterior/ext_10_aerial_ne.png",
    # Builder revision_r01 interior & cutaway renders (all 16)
    f"{REV_DIR}/renders_interior/int_01_1f_foyer_entry.png",
    f"{REV_DIR}/renders_interior/int_02_1f_living_fireplace_piano.png",
    f"{REV_DIR}/renders_interior/int_03_1f_living_sofa_windows.png",
    f"{REV_DIR}/renders_interior/int_04_1f_study_dining_pocket.png",
    f"{REV_DIR}/renders_interior/int_05_1f_kitchen_remodel.png",
    f"{REV_DIR}/renders_interior/int_06_1f_office_guest.png",
    f"{REV_DIR}/renders_interior/int_07_2f_the_tea_sw.png",
    f"{REV_DIR}/renders_interior/int_08_2f_yeehaw_se.png",
    f"{REV_DIR}/renders_interior/int_09_2f_community_bath.png",
    f"{REV_DIR}/renders_interior/int_10_3f_cad_dorm.png",
    f"{REV_DIR}/renders_interior/int_11_bsm_bum_lounge.png",
    f"{REV_DIR}/renders_interior/int_12_bsm_laundry.png",
    f"{REV_DIR}/renders_interior/plan_00_bsm_cutaway.png",
    f"{REV_DIR}/renders_interior/plan_01_1f_cutaway.png",
    f"{REV_DIR}/renders_interior/plan_02_2f_cutaway.png",
    f"{REV_DIR}/renders_interior/plan_03_3f_cad_cutaway.png",
    # Independent verifier-1 Cycles probes (all 8)
    f"{OUT_DIR}/renders/ext_p01_south_deck_swing_boulder.png",
    f"{OUT_DIR}/renders/ext_p02_east_recess_roof_junction.png",
    f"{OUT_DIR}/renders/ext_p03_north_backdoor_stoop.png",
    f"{OUT_DIR}/renders/int_p01_1f_kitchen_sink_ranges.png",
    f"{OUT_DIR}/renders/int_p02_2f_hall_and_stair.png",
    f"{OUT_DIR}/renders/int_p03_2f_community_bath_check.png",
    f"{OUT_DIR}/renders/int_p04_3f_cad_dorm_reverse.png",
    f"{OUT_DIR}/renders/int_p05_bsm_bum_and_boiler.png",
]

for p in REVIEWED_VIEWS:
    assert os.path.isfile(p), f"Missing cited view on disk: {p}"

exterior_criteria = {
    "massing_footprint_gis_alignment": {
        "score": 8.5,
        "notes": "Matches Purdue GIS FID 822 footprint & 2.5-story Queen Anne/Gable-and-Wing massing on South/West, but NE roof wing/gable geometry detaches past the North wall and creates an open trench across the East cross-gable (ext_07, ext_08, ext_10, ext_p03, plan_03).",
    },
    "roof_gable_envelope_watertightness": {
        "score": 5.5,
        "notes": "Multiple severe roof/gable junction defects: disconnected NE half-gable ear sticking past North wall (ext_p03, ext_07, ext_10), wide diagonal black slit under North attic gable (ext_p03, ext_07), open black roof trench + vertical white triangular fin on East cross-gable (ext_08, plan_03), black square hole under left eave of East gable (ext_p02), brown strip poking through middle of West shingle slope (ext_06, ext_09), and ridge tabs poking past gable peaks.",
    },
    "facade_architectural_detail_and_porch": {
        "score": 8.8,
        "notes": "South raised wrap-around terracotta deck with porch swing, picnic table, lattice skirt, perimeter white brick retaining wall, garden plantings, bay window, and MACLURE est. 1966 boulder read strongly against 35_EXT..37_EXT.",
    },
    "materials_color_and_glazing_fidelity": {
        "score": 7.6,
        "notes": "Thin-sheet non-TIR MC_Glass_Exterior passes 0/64 blocked glazing; 8/8 textures packed; however, burgundy shutters read washed-out salmon/dusty pink in sunlight (ext_p01..03 vs 35_EXT/36_EXT), boulder looks faceted/smooth gray, and MC_Boulder_Stone has 2 intra-object coplanar SAT overlaps (0.36/0.38 mm).",
    },
}

interior_criteria = {
    "envelope_watertightness_and_safety": {
        "score": 4.8,
        "notes": "Multiple open envelope defects caught: bright exterior daylight hole & open black attic void at 3F CAD South end (int_p04); full-height vertical wall slit straight through 2F hall wall between NW & NE doors (int_p02); zero guardrails around open basement stair pit on 1F (plan_01) and 1F->2F stair pit on 2F (plan_02); slanted North wall vs orthogonal interior slabs leaving black ceiling/baseboard gaps (int_03, int_06, int_07, int_08, int_09, int_p01, int_p03); floor hole beside left basement brick pier (int_11, int_p05); orange oak strips bleeding along edges of 2F bath floor (int_09, int_p03).",
    },
    "stairs_and_spatial_clearance": {
        "score": 6.0,
        "notes": "Exposed sawtooth undersides on 1F->2F stair (int_04, int_p02) and BSM->1F stair (int_12); 1F kitchen stainless range hood directly clips into North window casing (int_05, int_p01), upper-right cabinet clips West sink window casing (int_p01), and Basement Laundry overhead beige pipe collides with ceiling troffer (int_12).",
    },
    "furniture_fixtures_and_photo_craft": {
        "score": 6.2,
        "notes": "3F CAD pedestal fans are solid white ping-pong spheres on sticks and bunk ladder rungs float without vertical side stiles (int_10, int_p04); 1F fireplace firebox is a solid flat gray rectangle on flat tile with a bare gray block atop the mantel; upright piano lacks black keys, pedals, and music desk (int_02); 1F kitchen lacks recessed 3D hollow sink basin (int_05, int_p01); 2F Yeehaw dresser is a blank brown monolith and desk chair lacks backrest (int_08); 2F doors lack handles/relief (int_p02); 2F bath shows giant blank white shower boxes & no vanity view (int_09, int_p03); Basement Bum Room windows are flat white wall tiles and Laundry washers/fridge are blank white cubes (int_11, int_12).",
    },
    "lighting_layout_and_custom_graphics": {
        "score": 7.8,
        "notes": "Complete 4-level layout (BSM, 1F, 2F, 3F CAD) with 26 invisible native Cycles AREA lights (0 bad visible lights) and 8 packed custom graphics (composite plaque, dinner menu chalkboard, welcome board, foyer M inlay).",
    },
}

exterior_score = round(sum(v["score"] for v in exterior_criteria.values()) / len(exterior_criteria), 2)
interior_score = round(sum(v["score"] for v in interior_criteria.values()) / len(interior_criteria), 2)
overall_score = round((exterior_score + interior_score) / 2.0, 2)

result = {
    "building_id": "maclure_cooperative",
    "building_name": "Maclure Cooperative (128 Wiggins St., R137)",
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
        "sat_6mm_same_pairs": insp["sat_6mm_same_pairs"],
        "glazing_panes_checked": insp["glazing_panes_checked"],
        "blocked_glazing_count": insp["blocked_glazing_count"],
        "packed_images_count": len(insp["packed_images"]),
        "unpacked_images_count": len(insp["unpacked_images"]),
        "bad_visible_lights_count": len(insp["bad_visible_lights"]),
    },
    "reviewed_views": REVIEWED_VIEWS,
    "findings": [
        {
            "id": "EXT-1",
            "severity": "critical",
            "scope": "exterior",
            "title": "Severe roof & North/East gable geometry detachments, slits, and protrusions",
            "details": (
                "(a) NE half-gable roof sticks out past the North wall like a chopped-off vertical cliff ear (ext_p03, ext_07, ext_10, plan_03); "
                "(b) Wide dark diagonal gap between North 2F wall and North attic gable across the right half of North facade (ext_p03, ext_07); "
                "(c) East cross-gable has an open black trench across its roof and a sharp white vertical triangular fin sticking up through its right rake (ext_08, plan_03); "
                "(d) Black square hole/notch directly under the left eave of East cross-gable (ext_p02) + thin vertical corner slit in East recess (ext_10); "
                "(e) Thin brown horizontal strip pokes directly through the middle of the West shingle roof slope (ext_06, ext_09); "
                "(f) Dark ridge-cap tabs poke slightly past South/North gable peaks (ext_05, ext_07)."
            ),
        },
        {
            "id": "EXT-2",
            "severity": "major",
            "scope": "exterior",
            "title": "2 intra-object same-material coplanar SAT overlaps on MC_Boulder_Stone",
            "details": (
                "Independent polygon SAT audit at <= 5.0 mm and <= 6.0 mm caught 2 intra-object same-material overlaps on "
                "MC_Site_Boulder_And_Garden (MC_Boulder_Stone) at (2.988, -12.324, 0.519) [0.36 mm] and (3.589, -12.868, 0.525) [0.38 mm]. "
                "Must reach strict 0/0 at <= 6.0 mm."
            ),
        },
        {
            "id": "EXT-3",
            "severity": "moderate",
            "scope": "exterior",
            "title": "Shutter burgundy albedo too pale/salmon in direct sun & boulder shading polish",
            "details": (
                "In neutral daylight (ext_p01..03, ext_01..03), shutters read pale salmon/dusty pink rather than the deep burgundy/oxblood "
                "seen in 35_EXT_img-8619.jpg and 36_EXT_img-6426.jpg; refine MC_Boulder_Stone roughness/bump/displacement to read as rough "
                "mottled Indiana limestone (37_EXT_img-6427.jpg) rather than smooth faceted gray polygons."
            ),
        },
        {
            "id": "INT-1",
            "severity": "critical",
            "scope": "interior",
            "title": "Open exterior daylight hole in 3F CAD, full-height 2F hall wall slit, unguarded 1F/2F stair pits & slanted-wall seam gaps",
            "details": (
                "(a) 3F Cold Air Dorm South end (int_p04): bright exterior daylight leaks directly through an open SW roof/wall/floor gap beside the chimney chase, and an unsealed pitch-black attic void sits behind the chimney; "
                "(b) 2F Hallway (int_p02): full-height open vertical gap straight through the wall between the NW and NE bedroom doorways; "
                "(c) 1F & 2F stair floor openings (plan_01, plan_02): zero guardrails/balustrades around the open basement stair cutout on 1F or 1F->2F stair cutout on 2F; "
                "(d) Slanted North exterior wall vs orthogonal interior floor/ceiling slabs leaves black ceiling-to-wall slits (int_08, int_09, int_p01, int_p03), ceiling corner holes (int_03, int_07, int_09, int_p03), floor/baseboard corner gaps (int_03, int_06, and floor hole beside left brick pier in int_11/int_p05), and orange oak floor strips peeking along both edges of the 2F bathroom floor (int_09, int_p03)."
            ),
        },
        {
            "id": "INT-2",
            "severity": "major",
            "scope": "interior",
            "title": "Exposed sawtooth stair undersides & kitchen/laundry geometry collisions",
            "details": (
                "(a) Wrap undersides of 1F->2F stair (int_04, int_p02) and BSM->1F stair (int_12) in smooth sloped white plaster waist soffits; "
                "(b) 1F Kitchen stainless range hood directly clips into the top-right casing of the North window (int_05, int_p01) and the upper-right cabinet clips into the West sink window casing (int_p01); "
                "(c) Basement Laundry overhead beige pipe runs directly into/through the ceiling LED light fixture (int_12)."
            ),
        },
        {
            "id": "INT-3",
            "severity": "major",
            "scope": "interior",
            "title": "Blocky/incomplete hero furniture & fixtures across 1F, 2F, 3F CAD, and Basement",
            "details": (
                "(a) 3F CAD (int_10, int_p04 vs 28_CAD): pedestal fans are solid opaque white spheres on sticks (replace with open wire-ring cages + 3 blades + hub) and bunk bed ladder rungs float cantilevered in air with no vertical side stiles; "
                "(b) 1F Living (int_02, int_03 vs 04_1F): fireplace firebox is a solid flat dark-gray rectangle on flat tile with a stray gray block sitting on top of the walnut mantel (recess firebox + add Victorian arched cast-iron grate + hearth); upright piano needs black sharp/flat keys, fallboard, music desk, and brass pedals; replace voxel-cube flowers and soften razor-sharp 90° sofa/dining chair geometry; "
                "(c) 1F Kitchen (int_05, int_p01): add a true recessed 3D hollow stainless sink basin under the faucet and tile/LVT plank floor texture; "
                "(d) 2F Suites & Community Bath (int_07, int_08, int_09, int_p02, int_p03): add drawer faces/pulls to Yeehaw dresser (currently a blank brown block), fix missing backrest on Yeehaw swivel chair (int_08), add door handles/panel relief to 2F doors (int_p02), replace giant blank white shower boxes with tiled/curtained shower stalls + trim overhanging top partition rail + provide a clean camera view showing the 2F vanity sinks/mirror/lighting; "
                "(e) Basement (int_11, int_12, int_p05 vs 30_BSM): replace flat white wall-tile 'windows' in Bum Room with recessed framed hopper windows, add rug/media/lounge props, and add control panels/lids/handles/baskets to Laundry washers and fridge."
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
        "zero_blocked_exterior_glazing": True,
        "zero_diff_mat_sat_6mm": True,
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
