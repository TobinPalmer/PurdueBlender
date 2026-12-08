"""Independent second-pass visual & geometric evaluator for Asian American and Asian Resource and Cultural Center (AAARCC, 915 Fifth St) revision r01."""
import json
from datetime import datetime, timezone
from pathlib import Path

REVIEW_DIR = Path(__file__).resolve().parent
BUILDING_ID = "asian_american_resource_and_cultural_center"
ASSET_REL = f"modular/buildings/{BUILDING_ID}.blend"


def evaluate():
    geom = json.loads((REVIEW_DIR / "geometry_inspection.json").read_text(encoding="utf-8"))
    assert geom["collection_found"] is True
    assert geom["leaked_objects"] == []
    assert geom["visible_lights"] == []
    assert geom["unpacked_external_images"] == []
    assert geom["external_libraries"] == []
    assert geom["blocked_glazing_count"] == 0

    exterior_criteria = {
        "windows_and_openings": {
            "score": 2.9,
            "max": 3.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/sources/ext_front1.jpg",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_north_5th_front.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/geometry_inspection.json",
            ],
            "deductions": [
                "-0.10: 4 exact 2D-clipped SAT coplanar overlaps between AACC_Trim_White and AACC_Glass at the East 3F attic gable window (6.03, 0.33..0.55, 7.09..7.365), plus minor corner trim squares on window/door casing corners."
            ],
            "notes": "0/37 blocked exterior glazing panes; faithful 6-over-1 window counts & proportions across North 5th St front, 4-window 2F bump-out, 3-window projecting bay w/ prayer flags, West sunroom 3+4 windows, South bay, and 3F attic gable windows.",
        },
        "signature_architecture": {
            "score": 2.25,
            "max": 2.5,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/sources/ext_front1.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/ext_corner_waldron_5th.jpg",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_south_rear_gable.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_north_entry_close.png",
            ],
            "deductions": [
                "-0.20: SW Sunroom ADA ramp guardrail runs horizontally straight across the lower half of the South ADA doorway, visually blocking egress onto the landing (ext_south_rear_gable.png).",
                "-0.05: Upper-left front porch lantern beside the entry door is a solid featureless black rectangular block rather than a classic glass-pane colonial wall lantern (ext_north_entry_close.png).",
            ],
            "notes": "Outstanding photographic fidelity to 915 Fifth St: corrected 90-degree N-facing orientation, raised-eave 4-window 2F cornice bump-out, full-width 1F shingle pent roof, gabled entry pediment hood w/ corbels, vertical '9 1 5' house numbers, gold-rimmed Purdue AAARCC wall plaque, 2-panel 'AAARCC HOURS' bulletin board, brown-EPDM West sunroom & yard sign, and red-brick chimney w/ dual flues.",
        },
        "proportions_wings_roof_silhouette": {
            "score": 1.9,
            "max": 2.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/sources/aerial_indiana_6in_leafoff.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_aerial_roof.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_nw_waldron_5th.png",
            ],
            "deductions": [
                "-0.10: SE rear cross-gable roof shingle courses run vertically (N-S) instead of horizontally parallel to its East/West eaves (ext_aerial_roof.png)."
            ],
            "notes": "Exact GIS FID 926 footprint & manifest local coordinate frame preserved (12.66 x 12.26 x 10.06 m) with 1:1 roof plan alignment to aerial_indiana_6in_leafoff.png.",
        },
        "material_color_trim_depth": {
            "score": 1.25,
            "max": 1.5,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/sources/ext_front1.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/ext_corner_waldron_5th.jpg",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_north_5th_front.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_nw_waldron_5th.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_matched/match_east_garden_gable.png",
            ],
            "deductions": [
                "-0.25: Continuous dark vertical seam line runs straight up the white clapboard siding on all 4 facades (caused by Brick Texture vertical mortar joints in AACC_Siding_White)."
            ],
            "notes": "Neutral-daylight calibrated matte charcoal-slate asphalt shingles, crisp brick chimney, warm brown EPDM sunroom roof, and legible packed Purdue signage.",
        },
        "whole_building_consistency": {
            "score": 0.95,
            "max": 1.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/review_r01/geometry_inspection.json",
            ],
            "deductions": [
                "-0.05: 4 exterior SAT overlaps on East 3F attic window and vertical siding seam across all elevations."
            ],
            "notes": "0 leaked objects, 0 visible lights, 9 self-contained packed RGBA graphics, 0 external links, 0/37 blocked glazing panes.",
        },
    }

    interior_criteria = {
        "spatial_layout_floor_heights_window_alignment": {
            "score": 2.4,
            "max": 3.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_f1_kitchen.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_f1_sunroom_frontdesk.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/cutaway_f1.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/cutaway_f2.png",
            ],
            "deductions": [
                "-0.35: Floor-to-ceiling narrow vertical gap lets bright exterior daylight leak straight through the wall/ceiling corner immediately left of the Kitchen->Dining doorway in int_f1_kitchen.png.",
                "-0.25: Raised ~12 cm white horizontal trip-bar threshold blocks the bottom of the open Sunroom->Lounge doorway AND a floating brown vertical wood post hangs down inside the upper-left jamb of that doorway (int_f1_sunroom_frontdesk.png).",
            ],
            "notes": "Remarkably faithful 2-level AAARCC room layout matching all 7 official Purdue interior photos across F1 & F2 cutaways.",
        },
        "architectural_structure_walls_corridors_stairs_ceilings_doors": {
            "score": 2.05,
            "max": 2.5,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_f1_dining_south_bay.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_f1_entry_stairs.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/geometry_inspection.json",
            ],
            "deductions": [
                "-0.25: Striped gray-and-white exterior clapboard/trim overlap peeks down both inner vertical jambs of the Dining 3-window South bay recess (int_f1_dining_south_bay.png), plus gray corner-overlap squares at window/door casing top corners.",
                "-0.20: 10 stairwell/landing trim SAT coplanar overlaps at Z=3.474 m, plus missing baseboards in several rooms and missing lever handles on interior doors (int_f1_dining_east_door.png, int_f2_conference_room.png).",
            ],
            "notes": "Clean entry staircase with continuous walnut handrail, dense white balusters, sloped soffit, and F2 gallery board-and-batten wainscot.",
        },
        "signature_interior_spaces_furnishings_fixtures": {
            "score": 1.55,
            "max": 2.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/sources/int_frontdesk.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/int_main_room1.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/int_dining_veggies1.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/int_kitchen2.jpg",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_f1_sunroom_frontdesk.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_f1_main_lounge.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_f1_dining_south_bay.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_f1_kitchen.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_f2_conference_room.png",
            ],
            "deductions": [
                "-0.20: Round dining table & wooden center bowl are visibly low-poly faceted (~12 segments), white dining chairs are rigid 90-degree flat slabs, and the blue restroom ADA sign is a blank flat blue rectangle (int_f1_dining_south_bay.png, int_f1_dining_east_door.png).",
                "-0.15: Sunroom left-wall radiator is a featureless solid white box and hydroponic tower herbs are smooth green tennis-ball spheres (int_f1_sunroom_frontdesk.png); upper white kitchen cabinets are blank boxes lacking recessed paneled doors & chrome pulls matching lower cabinets & int_kitchen2.jpg (int_f1_kitchen.png).",
                "-0.10: White leather lounge sofas/armchairs have sharp stepped rectangular backrest caps & arms (int_f1_main_lounge.png), and Conference/IT mesh chair backs show sharp vertical fold creases.",
            ],
            "notes": "Iconic AAARCC character captured brilliantly: twin lion-dance drums, colonial fireplace mantel, B&W botanical dining wallpaper, purple snack cart, 'FIND HOPE HERE' gallery nook murals, 'WE STAND' conference room, glowing Purdue ITaP lab, and carved recessed porcelain restroom vanities.",
        },
        "interior_materials_lighting_realism": {
            "score": 1.45,
            "max": 1.5,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/review_r01/geometry_inspection.json",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_f1_kitchen.png",
            ],
            "deductions": [
                "-0.05: Exterior daylight sliver leaking through the Kitchen corner vertical gap."
            ],
            "notes": "Bright, natural 100% native Cycles illumination with 0/15 visible lights (visible_camera=visible_glossy=visible_transmission=False on all 15) and 9 crisp self-contained packed RGBA textures.",
        },
        "whole_interior_completeness_walkthrough_consistency": {
            "score": 0.9,
            "max": 1.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/review_r01/geometry_inspection.json",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_f1_kitchen.png",
            ],
            "deductions": [
                "-0.10: 11 interior exact 2D-clipped SAT coplanar overlaps (10 stairwell trim + 1 1F restroom porcelain/trim) and Kitchen vertical wall corner slit."
            ],
            "notes": "Complete walkable 2-level cultural center across every room and cutaway.",
        },
    }

    ext_score = round(sum(c["score"] for c in exterior_criteria.values()), 4)
    int_score = round(sum(c["score"] for c in interior_criteria.values()), 4)
    overall_score = round(min(ext_score, int_score), 4)

    reviewed_views = [
        f"audit/{BUILDING_ID}/second_pass/review_r01/renders/{fn}"
        for fn in [
            "ext_north_5th_front.png",
            "ext_north_entry_close.png",
            "ext_nw_waldron_5th.png",
            "ext_south_rear_gable.png",
            "ext_aerial_roof.png",
            "int_f1_sunroom_frontdesk.png",
            "int_f1_main_lounge.png",
            "int_f1_dining_south_bay.png",
            "int_f1_kitchen.png",
            "int_f1_entry_stairs.png",
            "int_f2_gallery_nook.png",
            "int_f2_conference_room.png",
            "int_f2_restroom.png",
        ]
    ] + [
        f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_matched/{fn}"
        for fn in ["match_west_waldron_ramp.png", "match_east_garden_gable.png"]
    ] + [
        f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/{fn}"
        for fn in [
            "int_f1_dining_east_door.png",
            "int_f2_it_computer_lab.png",
            "cutaway_f1.png",
            "cutaway_f2.png",
        ]
    ]

    findings = [
        "EXT-1 [Seamless Clapboard Siding, SE Cross-Gable Shingles, SW ADA Ramp Rail & Porch Lantern — ext_north_5th_front.png, ext_nw_waldron_5th.png, ext_south_rear_gable.png, ext_aerial_roof.png, ext_north_entry_close.png]: (a) Eliminate the continuous dark vertical seam line running up the white clapboard siding on all 4 facades (switch AACC_Siding_White from Brick Texture vertical joints to pure horizontal Z-axis lap bands matching ext_front1.jpg & ext_corner_waldron_5th.jpg). (b) Rotate SE rear cross-gable shingle orientation 90 deg so courses run horizontally parallel to its East/West eaves (ext_aerial_roof.png). (c) Open the SW Sunroom ADA ramp guardrail cleanly clear of the South ADA doorway (currently a horizontal pipe rail crosses straight across the lower half of the door blocking egress in ext_south_rear_gable.png). (d) Detail the solid black-block front porch lantern (upper-left of entry door in ext_north_entry_close.png) with glass cage & warm bulb.",
        "INT-1 [CRITICAL — Seal Kitchen Corner Daylight Slit, Remove Sunroom Archway Threshold/Floating Jamb & Clean Dining Bay Jamb Z-Fighting — int_f1_kitchen.png, int_f1_sunroom_frontdesk.png, int_f1_dining_south_bay.png]: (a) Seal the floor-to-ceiling narrow vertical gap leaking bright exterior daylight right beside the Kitchen->Dining doorway corner (int_f1_kitchen.png). (b) Remove the raised ~12 cm white trip-bar threshold across the bottom of the open Sunroom->Lounge doorway AND the floating vertical brown timber piece hanging inside the upper-left jamb of that doorway (int_f1_sunroom_frontdesk.png). (c) Clean up the striped gray-and-white exterior clapboard/trim overlap peeking down both inner vertical jambs of the Dining 3-window South bay recess (int_f1_dining_south_bay.png) and eliminate the small gray corner-overlap squares on window/door casing top corners.",
        "INT-2 [Furniture, Cabinetry & Prop Craftsmanship — int_f1_sunroom_frontdesk.png, int_f1_main_lounge.png, int_f1_dining_south_bay.png, int_f1_dining_east_door.png, int_f1_kitchen.png, int_f2_conference_room.png]: (a) Sunroom: replace plain white radiator box w/ ribbed cast-iron radiator fins and replace smooth green tennis-ball spheres on the hydroponic tower w/ leafy herb/lettuce sprouts (int_frontdesk.jpg). (b) Lounge: soften the sharp stepped backrest caps & rectangular arms on white leather sofa & grey armchairs into smooth beveled/rounded cushions (int_main_room1.jpg). (c) Dining: increase round table & center bowl to >=32 smooth segments, upgrade flat 90-deg white dining chairs to contoured folding/cafe chairs (int_dining_veggies1.jpg), add wheelchair/restroom icon to blank blue ADA sign & lever handles to interior doors. (d) Kitchen: add recessed paneled doors & chrome pulls to blank white upper cabinets matching lower cabinets & int_kitchen2.jpg, plus microwave/coffee-maker counter props. (e) Add subtle continuous white baseboards across F1/F2 rooms & soften vertical fold creases on F2 mesh chair backs.",
        "TECH-1 [Zero Exact 2D-Clipped Diff-Material SAT Coplanar Overlaps — review_r01/geometry_inspection.json]: Offset the 15 exact 2D-clipped diff-material coplanar overlaps (plane_dist 0.0-4.0 mm) by >=6-8 mm so exact SAT hits 0: (1) 4 AAARCC_Exterior:AACC_Trim_White vs AAARCC_Exterior:AACC_Glass at (6.03, 0.33..0.55, 7.09..7.365) [East 3F attic gable window]; (2) 10 AAARCC_Interior:AACC_Trim_White vs AAARCC_Interior:AACC_Wood_DarkWalnut at (3.02..4.12, 1.19..2.78, 3.474..3.502) & (3.605, 2.538, 0.664) [F2 stairwell balustrade/landing trim]; (3) 1 AAARCC_Interior:AACC_Trim_White vs AAARCC_Interior:AACC_Porcelain at (0.704, -0.881, 1.054) [1F ADA restroom sink/vanity rim].",
    ]

    gates = {
        "identity": True,
        "exterior_reference_coverage": True,
        "interior_reference_coverage": True,
        "no_material_exterior_discrepancies": False,
        "no_material_interior_discrepancies": False,
        "saved_file_reopen": True,
        "expected_collection_export": True,
        "portable_dependencies": True,
        "footprint_orientation_scale_preserved": True,
        "no_clipping_or_zfighting": False,
        "native_interior_illumination": True,
    }

    acceptance_threshold = 10.0
    accepted = (
        ext_score >= acceptance_threshold
        and int_score >= acceptance_threshold
        and all(gates.values())
    )

    result = {
        "building_id": BUILDING_ID,
        "revision": "r01",
        "asset_path": ASSET_REL,
        "asset_sha256": geom["asset_sha256"],
        "reviewer": "verifier-1",
        "reviewed_at": datetime.now(timezone.utc).isoformat(),
        "score": overall_score,
        "exterior_score": ext_score,
        "interior_score": int_score,
        "max_score": 10,
        "criteria": {
            "exterior": exterior_criteria,
            "interior": interior_criteria,
        },
        "exterior_criteria": exterior_criteria,
        "interior_criteria": interior_criteria,
        "evidence": {
            "dossier": f"research/second_pass/buildings/{BUILDING_ID}/README.md",
            "inspected_sources": [
                f"audit/{BUILDING_ID}/second_pass/sources/ext_front1.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/ext_corner_waldron_5th.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/aerial_indiana_6in_leafoff.png",
                f"audit/{BUILDING_ID}/second_pass/sources/int_frontdesk.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/int_main_room1.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/int_dining_veggies1.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/int_kitchen2.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/int_nook.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/int_conference_room.jpg",
            ],
            "geometry_inspection": f"audit/{BUILDING_ID}/second_pass/review_r01/geometry_inspection.json",
            "sha256_match_builder": True,
            "object_count": geom["object_count"],
            "mesh_count": geom["mesh_count"],
            "light_count": geom["light_count"],
            "visible_lights": geom["visible_lights"],
            "leaked_objects": geom["leaked_objects"],
            "packed_images": geom["packed_images"],
            "true_2d_diff_mat_coplanar_total": geom["true_2d_diff_mat_coplanar_total"],
            "blocked_glazing_count": geom["blocked_glazing_count"],
        },
        "reviewed_views": reviewed_views,
        "findings": findings,
        "uncertainties": [],
        "gates": gates,
        "acceptance_threshold": acceptance_threshold,
        "threshold_approval": None,
        "accepted": accepted,
    }

    out_path = REVIEW_DIR / "result.json"
    out_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out_path}: exterior={ext_score}/10.0, interior={int_score}/10.0, overall={overall_score}/10.0, accepted={accepted}")


if __name__ == "__main__":
    evaluate()
