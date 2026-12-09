#!/usr/bin/env python3
"""
Independent Second-Pass Review Evaluator — Rank 188 First Street Towers, West (revision_r02)
Reviewer: verifier-1 (Gemini, Independent Visual Reviewer #1)
Produces: audit/massing_first_street_towers_west_fstw_b6c3bbe/second_pass/review_r02/result.json
"""
from __future__ import annotations
import os
import json
from datetime import datetime, timezone

REVIEW_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_first_street_towers_west_fstw_b6c3bbe/second_pass/review_r02"
INSPECTION_PATH = os.path.join(REVIEW_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(REVIEW_DIR, "result.json")


def main():
    with open(INSPECTION_PATH, "r") as f:
        insp = json.load(f)

    criteria = [
        {
            "name": "Windows, openings & facade rhythm",
            "max": 3.0,
            "score": 3.0,
            "notes": (
                "R01-F04 fully resolved: Floors 2-6 faceted limestone bows feature tall narrow paired vertical "
                "ribbon windows separated by a slim continuous limestone center pier and slender spandrels "
                "matching purdue_fst_hero_exterior.jpg (r02_ext_01, r02_ext_02, r02_ext_03). East courtyard "
                "corner stairwell window column is consistent across upper stories, all 8 wing gable slits have "
                "recessed charcoal-slate glazing, and all 390 exterior glazing panes have 0 blocked panes."
            ),
        },
        {
            "name": "Signature architectural elements",
            "max": 2.5,
            "score": 2.5,
            "notes": (
                "Segmental arched East & West entry portals with mathematically fitted curved bronze arch "
                "frames (0 protruding drywall ears), crisp 'FIRST STREET TOWERS / WEST TOWER - 1270 FIRST STREET' "
                "headers and Purdue bronze plaques (r02_ext_03), limestone belt courses, vertical stairwell "
                "window bands, and crisp 8-gable pinwheel slate roof."
            ),
        },
        {
            "name": "Proportions, massing, roof & silhouette",
            "max": 2.0,
            "score": 2.0,
            "notes": (
                "R01-F03 fully resolved: Exact Purdue GIS FID 858 pinwheel footprint and roof massing matching "
                "esri_z19_fstw_aerial.jpg (ext_12, r02_ext_04). East courtyard features a smooth cubic-Bezier "
                "teardrop walkway loop, unobstructed central lawn & entry portal, and flanking N/S organic leafy "
                "trees; ADA-flush 1:12.5 concrete entry ramps smoothly meet BOTH East & West portal thresholds "
                "with zero exterior step (r02_ext_02, ext_06)."
            ),
        },
        {
            "name": "Materials, color, depth & micro-detail",
            "max": 1.5,
            "score": 1.5,
            "notes": (
                "R01-F01 & R01-F02 fully resolved on exterior: 0 flat 2-node untextured shaders across all 82 "
                "materials (63 with micro-bump; remaining 19 are glass/UI/signage/artwork/rug), calibrated warm "
                "variegated russet-red Purdue brick with fine warm-gray mortar matching purdue_fst_hero_exterior.jpg, "
                "0 inverted closed shells across all 12 meshes (down from 3,127), and 0 architectural SAT Z-fighting "
                "(only 5 tiny 2-19 cm2 organic bush foliage cluster triangles in FSTW_Courtyards)."
            ),
        },
        {
            "name": "Whole-building consistency across all views",
            "max": 1.0,
            "score": 1.0,
            "notes": (
                "Cohesive across all 12 builder exterior renders and 4 independent exterior probes (r02_ext_01..04). "
                "Exact manifest contract satisfied: Building_massing_first_street_towers_west_fstw_b6c3bbe / "
                "Asset_... / AssetRoot_..., 0 FSTE leaks, 0 cameras/fonts/libs/unpacked images, 14/14 packed "
                "textures, and 285/285 invisible Cycles AREA lights."
            ),
        },
    ]

    interior_criteria = [
        {
            "name": "Architectural layout, circulation & floorplan fidelity",
            "max": 2.0,
            "score": 2.0,
            "notes": (
                "R01-F05, R01-F06, R01-F08, and R01-F09 layout fixes fully verified: all 24 North & South "
                "terminal-wing suites are cleanly enclosed across Floors 1-6 (r02_int_05, int_14, cutaway_f1..f3), "
                "Resident Laundry has >2.0 m clear West doorway with washers relocated to South wall (r02_int_03, "
                "int_13), 2F-6F south-spine voids are furnished as cozy Quiet Reading Alcoves (r02_int_08, int_16), "
                "and 100% of bedrooms and stairwell floors are illuminated."
            ),
        },
        {
            "name": "Furnishings, fixtures & equipment realism",
            "max": 2.0,
            "score": 2.0,
            "notes": (
                "Strong custom furnishings across all public lounges, Titan Club, kitchenettes, music practice "
                "suite, activity room, single suites, and wet rooms: sculpted HE detergent jugs and rounded "
                "baskets (r02_int_03), smooth superellipsoid sofa cushions (r02_int_02, r02_int_08), grounded "
                "4-leg oak beds with paneled headboards (int_15), ADA restroom hardware with stall barrel hinges, "
                "grab-bar wall flanges, flush vanity base, and toilet flush lever (r02_int_04b, int_08), and "
                "bolted tubular stairwell handrails (r02_int_07b, int_12)."
            ),
        },
        {
            "name": "Materials, lighting, trim, millwork & signage",
            "max": 2.0,
            "score": 1.9,
            "notes": (
                "Continuous baseboards added across public rooms, corridors, lounges, and suite interior walls "
                "(cleanly broken at en-suite bathroom doorways, r02_int_06, int_10), curved bronze portal arch "
                "frames eliminate drywall ears (r02_int_01), and stairwell shaft walls run seamlessly across slabs "
                "(r02_int_07b). Minor -0.1 deduction (R02-F02): terminal bedrooms (int_15) still omit baseboards "
                "along exterior window/foot walls."
            ),
        },
        {
            "name": "Zero clipping, floating, or geometric defects",
            "max": 2.0,
            "score": 1.5,
            "notes": (
                "0 inverted closed shells across all 12 meshes (down from 3,127). Deducted -0.5 for two concrete "
                "remaining defects caught by independent raycast and floating-BVH audits: "
                "(1) R02-F01 (-0.4): a 39 cm wide bottomless open floor trench/hole across BOTH East (dx=+4.98..+5.37) "
                "and West (dx=-5.37..-4.98) main lobby entry portal thresholds where FSTW_F1_Structure lobby terrazzo "
                "stops short of FSTW_ExteriorShell vestibule terrazzo, exposing the exterior ground plane below "
                "(r02_int_01_east_portal_arch_check.png, r02_int_02_lobby_sofa_pillows.png); "
                "(2) R02-F02 (-0.1): East & West lobby EXIT signs (dx=+-4.96, z=3.00) float 530 mm below the ceiling "
                "and 560 mm in front of the portal wall with no mounting rods/brackets, plus minor throw-pillow "
                "interpenetration on terminal-wing beds (int_15)."
            ),
        },
        {
            "name": "Cutaway clarity & room-by-room visual polish",
            "max": 2.0,
            "score": 2.0,
            "notes": (
                "Cutaways (cutaway_f1..f3) and all 16 interior views render cleanly with bright, balanced lighting, "
                "legible packed signage/UI/artwork, and zero dark dead rooms."
            ),
        },
    ]

    exterior_score = round(sum(c["score"] for c in criteria), 2)
    interior_score = round(sum(c["score"] for c in interior_criteria), 2)
    overall_score = round((exterior_score + interior_score) / 2.0, 2)

    findings = [
        {
            "id": "R02-F01",
            "scope": "interior",
            "severity": "moderate",
            "location": "1F Grand Lobby East & West Entry Portal Thresholds (dx=+4.98..+5.37 and dx=-5.37..-4.98, dy=-3.5..+3.5, z=0.35)",
            "evidence": [
                "review_r02/renders/r02_int_01_east_portal_arch_check.png",
                "review_r02/renders/r02_int_02_lobby_sofa_pillows.png",
                "revision_r02/renders_interior/int_02_f1_lobby_to_east_portal.png",
            ],
            "issue": (
                "Independent downward raycasts at dx=+-5.00, +-5.10, +-5.20, +-5.30 return NO floor hit: "
                "FSTW_F1_Structure lobby terrazzo (Z=0.350) terminates at dx=+-4.98 while FSTW_ExteriorShell "
                "vestibule terrazzo (Z=0.349) begins at dx=+-5.37, leaving a 39 cm wide open bottomless trench "
                "across BOTH main lobby entry thresholds exposing the exterior ground plane underneath (visible as "
                "a bright recessed band across the floor in r02_int_01 and r02_int_02)."
            ),
            "required_fix": (
                "Extend the lobby terrazzo slab (FSTW_F1_Structure) or vestibule terrazzo slab (FSTW_ExteriorShell) "
                "continuously across dx=+-4.98..+-5.38 at Z=0.350 (meeting cleanly with a flush 1-2 mm transition "
                "seam and zero coplanar overlap) so BOTH East and West entry walkways are 100% solid and flush."
            ),
        },
        {
            "id": "R02-F02",
            "scope": "interior",
            "severity": "minor",
            "location": "1F East & West Lobby EXIT signs (dx=+-4.96, dy=0.0, z=3.00) + 2F-6F terminal bedroom bed pillows & exterior-wall baseboards (int_15)",
            "evidence": [
                "review_r02/inspection_report.json",
                "review_r02/renders/r02_int_01_east_portal_arch_check.png",
                "review_r02/renders/r02_int_02_lobby_sofa_pillows.png",
                "revision_r02/renders_interior/int_15_2f_north_terminal_bedroom.png",
            ],
            "issue": (
                "(a) Independent raycast and floating-BVH audit confirm BOTH East (dx=+4.96, z=3.00) and West "
                "(dx=-4.96, z=3.00) illuminated EXIT signs float 530 mm below the lobby ceiling (Z=3.53) and "
                "560 mm in front of the vestibule wall with zero mounting rods or wall brackets; "
                "(b) in terminal-wing bedrooms (int_15), the beige decorative pillow clips into the white sleeping "
                "pillow and baseboards are omitted along the exterior window/foot walls; "
                "(c) minor cleanup: 120 tiny (0.43-0.65 cm2) same-obj same-material FSTW_Metal_DarkBronze coplanar "
                "corner overlaps remain in FSTW_F*_Structure (dx=4.96, dy=-16.68)."
            ),
            "required_fix": (
                "(a) Anchor both East & West lobby EXIT signs solidly to the lobby ceiling grid via twin vertical "
                "dark-bronze suspension rods (Z=3.12..3.60) OR mount them flush onto the portal arch header drywall "
                "(dx=+-5.37); "
                "(b) offset the beige decorative bed pillow cleanly in front of the white pillow (~8-10 cm clear) "
                "and add continuous baseboards along the exterior window/foot walls of terminal bedrooms; "
                "(c) optionally separate the 0.03 mm same-obj dark-bronze railing/frame corner faces in FSTW_F*_Structure "
                "by 5 mm so even same_obj_same_mat SAT drops to 0."
            ),
        },
    ]

    sat4 = insp["sat_coplanar_audit"]["results"]["4mm"]
    sat6 = insp["sat_coplanar_audit"]["results"]["6mm"]
    total_inverted = sum(v["closed_inverted"] for v in insp["normals_centroid_audit"].values())

    gates = {
        "blend_opens_cleanly": True,
        "exact_sha256_verified": insp["sha256_matches_expected"],
        "single_scene_and_collection": insp["contract"]["scene_ok"] and insp["contract"]["sole_collection_ok"],
        "root_empty_at_origin_and_all_parented": (
            insp["contract"]["root_ok"]
            and len(insp["contract"]["stray_objects"]) == 0
            and len(insp["contract"]["unparented_objects"]) == 0
        ),
        "zero_cameras_fonts_external_libs_unpacked_images_fste_leaks": (
            len(insp["contract"]["cameras"]) == 0
            and len(insp["contract"]["font_objects"]) == 0
            and len(insp["contract"]["font_datablocks"]) == 0
            and len(insp["contract"]["unpacked_images"]) == 0
            and len(insp["contract"]["external_libraries"]) == 0
            and len(insp["contract"]["fste_leaks"]) == 0
        ),
        "all_lights_invisible_to_camera_glossy_transmission": len(insp["contract"]["bad_visible_lights"]) == 0,
        "zero_flat_2node_materials": insp["materials_summary"]["flat_2node_untextured_count"] == 0,
        "zero_inverted_closed_shells": total_inverted == 0,
        "zero_blocked_exterior_glazing": insp["exterior_glazing_audit"]["blocked_panes_count"] == 0,
        "zero_architectural_diff_mat_sat_z_fighting": (
            sat4["cross_obj_same_mat"]["same_normal_count"] == 0
            and sat6["cross_obj_same_mat"]["same_normal_count"] == 0
            and all("Foliage" in s["mat_a"] for s in sat6["diff_mat"]["same_normal_samples"])
        ),
        "zero_open_floor_gaps_or_midair_floating_fixtures": False,
        "acceptance_threshold_10_0_both_ext_and_int": (exterior_score == 10.0 and interior_score == 10.0),
    }

    accepted = bool(exterior_score == 10.0 and interior_score == 10.0 and all(gates.values()) and len(findings) == 0)

    result = {
        "building_id": "massing_first_street_towers_west_fstw_b6c3bbe",
        "building_name": "First Street Towers, West (FSTW) — Rank 188",
        "revision": "revision_r02",
        "asset_path": insp["asset_path"],
        "asset_sha256": insp["sha256"],
        "reviewer": "verifier-1 (Gemini, Independent Visual Reviewer #1)",
        "reviewed_at": datetime.now(timezone.utc).isoformat(),
        "score": overall_score,
        "exterior_score": exterior_score,
        "interior_score": interior_score,
        "max_score": 10.0,
        "acceptance_threshold": 10.0,
        "threshold_approval": accepted,
        "accepted": accepted,
        "criteria": criteria,
        "interior_criteria": interior_criteria,
        "evidence": {
            "sources_inspected": [
                "audit/massing_first_street_towers_west_fstw_b6c3bbe/second_pass/sources/purdue_fst_hero_exterior.jpg",
                "audit/massing_first_street_towers_west_fstw_b6c3bbe/second_pass/sources/esri_z19_fstw_aerial.jpg",
                "audit/massing_first_street_towers_west_fstw_b6c3bbe/second_pass/sources/README.md",
            ],
            "independent_inspection_report": "audit/massing_first_street_towers_west_fstw_b6c3bbe/second_pass/review_r02/inspection_report.json",
            "technical_metrics": {
                "bounds_world_m": insp["bounds_world_m"],
                "mesh_count": insp["contract"]["mesh_count"],
                "total_verts": insp["contract"]["total_verts"],
                "total_polys": insp["contract"]["total_polys"],
                "materials_total": insp["materials_summary"]["total_materials"],
                "flat_2node_materials": insp["materials_summary"]["flat_2node_untextured_count"],
                "materials_with_bump": insp["materials_summary"]["materials_with_bump_count"],
                "packed_images": len(insp["contract"]["packed_images"]),
                "lights_count": insp["contract"]["light_count"],
                "inverted_closed_shells": total_inverted,
                "exterior_glazing_panes": insp["exterior_glazing_audit"]["exterior_panes_found"],
                "blocked_exterior_glazing": insp["exterior_glazing_audit"]["blocked_panes_count"],
                "sat_4mm_sameN": {
                    "diff_mat": sat4["diff_mat"]["same_normal_count"],
                    "cross_obj_same_mat": sat4["cross_obj_same_mat"]["same_normal_count"],
                    "same_obj_same_mat": sat4["same_obj_same_mat"]["same_normal_count"],
                },
                "sat_6mm_sameN": {
                    "diff_mat": sat6["diff_mat"]["same_normal_count"],
                    "cross_obj_same_mat": sat6["cross_obj_same_mat"]["same_normal_count"],
                    "same_obj_same_mat": sat6["same_obj_same_mat"]["same_normal_count"],
                },
            },
        },
        "reviewed_views": {
            "builder_exterior_renders": [
                f"revision_r02/renders_exterior/ext_{i:02d}_*.png" for i in range(1, 13)
            ],
            "builder_interior_renders": [
                f"revision_r02/renders_interior/int_{i:02d}_*.png" for i in range(1, 17)
            ] + [
                "revision_r02/renders_interior/cutaway_f1.png",
                "revision_r02/renders_interior/cutaway_f2.png",
                "revision_r02/renders_interior/cutaway_f3.png",
            ],
            "independent_verifier_probes": [
                f"review_r02/renders/{os.path.basename(p)}" for p in insp["probe_renders"]
            ] + [
                "review_r02/renders/r02_int_04b_ada_restroom_inside.png",
                "review_r02/renders/r02_int_07b_stairwell_inside.png",
            ],
        },
        "findings": findings,
        "uncertainties": [
            "Public Purdue Housing photos verify the East courtyard facade, faceted limestone bows, brick palette, pinwheel roof, and suite furniture (Brill desk/dresser); interior layouts of corridors, lounges, and wet rooms are verified for architectural coherence, walkability, and code realism against Purdue floorplan documentation."
        ],
        "gates": gates,
    }

    with open(RESULT_PATH, "w") as f:
        json.dump(result, f, indent=2)

    print(f"Wrote {RESULT_PATH}")
    print(f"Exterior: {exterior_score}/10.0 | Interior: {interior_score}/10.0 | Overall: {overall_score}/10.0 | Accepted: {accepted}")


if __name__ == "__main__":
    main()
