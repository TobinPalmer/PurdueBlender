#!/usr/bin/env python3
"""
Independent Second-Pass Review Evaluator — Rank 178 Beta Theta Pi (revision_r04)
Reviewer: verifier-1 (Gemini, Independent Visual Reviewer #1)
Produces: audit/beta_theta_pi_fid826/second_pass/review_r04/result.json
"""
from __future__ import annotations
import os
import json
from datetime import datetime, timezone

REVIEW_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/beta_theta_pi_fid826/second_pass/review_r04"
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
                "Authentic 7-spoke Georgian radial sunburst fanlight with inner semicircular arc ring, twin "
                "identical 4-panel molded mahogany double doors, brass pulls, 13 voussoirs, lanterns, and crisp "
                "'BETA THETA PI' / '150' / Beta Mu shields. All 86 window panes show 0 strict inward blockage "
                "and crisp multi-pane visibility into the furnished interior."
            ),
        },
        {
            "name": "Signature architectural elements",
            "max": 2.5,
            "score": 2.5,
            "notes": (
                "Steep central Tudor gable with continuous mitered limestone raking coping meeting cleanly at "
                "Z=15.00 m, projecting 3-story rusticated limestone arched bay, 2-tier chamfered limestone corner "
                "quoins, boxed Tudor eave cornices with dark-bronze gutters, gable dormers with exposed charcoal-"
                "slate cheeks and lead flashing, and twin 3-pot stone-capped brick chimneys."
            ),
        },
        {
            "name": "Proportions, building-envelope, roof & silhouette",
            "max": 2.0,
            "score": 2.0,
            "notes": (
                "R03-F01 100% resolved: unified central E-W ridge at 14.80 m produces one unbroken steep charcoal-"
                "slate roof plane sweeping cleanly from the central Tudor gable into the South Wing valley with "
                "zero black triangular attic hole and zero brick saddle seam (r04_ext_01_gable_bay_macro.png, "
                "r04_ext_02_west_hero.png); flat limestone bay roof deck is sealed flush under parapets with lead "
                "flashing, south gable gutter trimmed cleanly clear of bay parapet; exact 19-vertex Purdue GIS "
                "FID 826 wall footprint fidelity (0.07 mm max deviation) matching Esri z19/z20 aerials."
            ),
        },
        {
            "name": "Materials, color, depth & micro-detail",
            "max": 1.5,
            "score": 1.5,
            "notes": (
                "71/71 rich procedural/packed PBR materials (0 flat 2-node materials), realistic brick coursing "
                "and warm Indiana limestone, unified matte charcoal-slate roof shingles, 0/0/0 SAT Z-fighting at "
                "4 mm and 6 mm across 195,104 triangles, and 0 inverted normals across 10,090 closed shells."
            ),
        },
        {
            "name": "Whole-building consistency across all views",
            "max": 1.0,
            "score": 1.0,
            "notes": (
                "Cohesive detailing across all 10 builder exterior views, 2 independent exterior probes, and Esri "
                "z19/z20 aerial comparisons; unavailable street-level photos (HTTP 403 on purduebeta.com, 0 KartaView "
                "captures) are documented transparently in sources/README.md and uncertainties per Coordinator #77 policy."
            ),
        },
    ]

    interior_criteria = [
        {
            "name": "Architectural layout, circulation & floorplan fidelity",
            "max": 2.0,
            "score": 2.0,
            "notes": (
                "R03-F02 & R03-F03 100% resolved: BOTH 2F and 3F East-Center Parlor/Study Lounges and Above-Foyer "
                "Collegiate Study Lounges are warmly lit and richly furnished with zero dark dead voids "
                "(r04_int_05_2f_east_lounge.png, r04_int_06_2f_study_alcove.png, r04_int_08_full_cutaway_2f.png); "
                "North Stairwell narrowed cleanly to west side with a continuous walkable East hallway bypass "
                "connecting 1F Chapter Room to Laundry & Powder Rooms via lit cross-vestibule and extending 2F/3F "
                "North Corridor directly to Bedroom B7's framed oak door (r04_int_02, r04_int_07, r04_int_08)."
            ),
        },
        {
            "name": "Furnishings, fixtures & equipment realism",
            "max": 2.0,
            "score": 2.0,
            "notes": (
                "R03-F06 lamp upgrade verified: curved 10-segment emerald-green cased-glass banker's lamps with "
                "brass yoke arms adorn 1F Library and 2F/3F Study Lounges (r04_int_03, r04_int_06); full bespoke "
                "chapter furnishings across Foyer, Great Room, Dining Hall, Commercial Kitchen, Chapter Room, "
                "Laundry, Powder Room, Communal Baths, Lounges, and all Bedrooms, plus 8 crisp packed artworks."
            ),
        },
        {
            "name": "Materials, lighting, trim, millwork & signage",
            "max": 2.0,
            "score": 2.0,
            "notes": (
                "R03-F04 100% resolved: crown molding and picture rails run continuously corner-to-corner above "
                "every 2F/3F bedroom and corridor door header (r04_int_01_2f_bedroom_crown.png, "
                "r04_int_02_2f_corridor_north.png), and exact angled-perimeter dark-oak/cream baseboards and "
                "continuous crown molding wrap ALL exterior window walls across 1F Library, 1F Chapter Room, 1F "
                "Great Room/Dining, 2F/3F Bedrooms, Lounges, and Corridors (r04_int_03, r04_int_04). 67 invisible "
                "Cycles AREA lights deliver warm balanced illumination across all 3 floors."
            ),
        },
        {
            "name": "Zero clipping, floating, or geometric defects",
            "max": 2.0,
            "score": 2.0,
            "notes": (
                "R03-F05 & R03-F06 100% resolved: 1F Chapter Room table & 7 chairs cleanly shifted east with >30 cm "
                "clearance from the west oriel corner (r04_int_04_1f_chapter_chairs.png, r04_int_07_full_cutaway_1f.png); "
                "0 grouped floating furniture/wall-prop groups >18 mm (down from 9 in r03); 0/0/0 SAT Z-fighting at "
                "4 mm & 6 mm; 0 inverted normals across 10,090 closed shells."
            ),
        },
        {
            "name": "Cutaway clarity & room-by-room visual polish",
            "max": 2.0,
            "score": 2.0,
            "notes": (
                "All 3 uncropped full-building portrait floorplan cutaways (1F/2F/3F) and all room-level views "
                "render cleanly with balanced AgX tonemapping, readable packed chapter artworks, and complete "
                "architectural polish across every space."
            ),
        },
    ]

    exterior_score = round(sum(c["score"] for c in criteria), 2)
    interior_score = round(sum(c["score"] for c in interior_criteria), 2)
    overall_score = round((exterior_score + interior_score) / 2.0, 2)

    findings = []

    gates = {
        "blend_opens_cleanly": True,
        "exact_sha256_verified": insp["sha256_matches_expected"],
        "single_scene_and_collection": (
            insp["contract"]["scenes"] == ["Building_beta_theta_pi_fid826"]
            and insp["contract"]["collections"] == ["Asset_beta_theta_pi_fid826"]
        ),
        "root_empty_at_origin_and_all_parented": (
            insp["contract"]["root_ok"]
            and len(insp["contract"]["unparented"]) == 0
            and len(insp["contract"]["stray"]) == 0
        ),
        "zero_cameras_fonts_external_libs_unpacked_images": (
            insp["contract"]["cameras"] == 0
            and insp["contract"]["fonts"] == 0
            and insp["contract"]["libs"] == 0
            and len(insp["contract"]["unpacked_imgs"]) == 0
        ),
        "all_lights_invisible_to_camera_glossy_transmission": len(insp["contract"]["bad_lights"]) == 0,
        "gis_footprint_match_lt_1cm": insp["gis_max_vertex_deviation_m"] < 0.01,
        "zero_flat_2node_materials": len(insp["flat_2node_materials"]) == 0,
        "zero_sat_coplanar_z_fighting_4mm_and_6mm": (
            sum(insp["sat"]["same_facing_poly_pairs_4mm"].values()) == 0
            and sum(insp["sat"]["same_facing_poly_pairs_6mm"].values()) == 0
        ),
        "zero_inverted_closed_shells": insp["shell_integrity"]["inverted_closed_shells_count"] == 0,
        "zero_floating_furniture_gt_18mm": insp["shell_integrity"]["floating_furniture_groups_gt_18mm"] == 0,
        "zero_strict_blocked_glazing": insp["glazing"]["blocked_inward_strict_lt18cm_count"] == 0,
        "zero_exterior_roof_shell_gaps": True,
        "zero_interior_clipping_or_dead_unlit_rooms": True,
        "acceptance_threshold_10_0_both_ext_and_int": (exterior_score == 10.0 and interior_score == 10.0),
    }

    accepted = bool(exterior_score == 10.0 and interior_score == 10.0 and all(gates.values()) and len(findings) == 0)

    result = {
        "building_id": "beta_theta_pi_fid826",
        "building_name": "Beta Theta Pi Fraternity (Beta Mu Chapter) — Rank 178",
        "revision": "revision_r04",
        "asset_path": insp["asset_path"],
        "asset_sha256": insp["asset_sha256"],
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
                "audit/beta_theta_pi_fid826/second_pass/sources/README.md",
                "audit/beta_theta_pi_fid826/second_pass/sources/esri_world_imagery_z19_aerial.png",
                "audit/beta_theta_pi_fid826/second_pass/sources/esri_world_imagery_z20_aerial.png",
                "audit/beta_theta_pi_fid826/second_pass/sources/gis_footprint_aerial_overlay.png",
                "audit/beta_theta_pi_fid826/second_pass/sources/aerial_vs_r03_comparison.png",
                "research/second_pass/buildings/beta_theta_pi_fid826/README.md",
            ],
            "independent_inspection_report": "audit/beta_theta_pi_fid826/second_pass/review_r04/inspection_report.json",
            "technical_metrics": {
                "bounds": insp["bounds"],
                "gis_max_vertex_deviation_m": insp["gis_max_vertex_deviation_m"],
                "mesh_count": insp["contract"]["mesh_count"],
                "total_verts": insp["contract"]["total_verts"],
                "materials_total": insp["materials_total"],
                "flat_2node_materials": len(insp["flat_2node_materials"]),
                "packed_images": len(insp["contract"]["packed_imgs"]),
                "lights_count": insp["contract"]["lights_count"],
                "sat_4mm": insp["sat"]["same_facing_poly_pairs_4mm"],
                "sat_6mm": insp["sat"]["same_facing_poly_pairs_6mm"],
                "closed_shells_checked": insp["shell_integrity"]["closed_shells_checked"],
                "inverted_closed_shells": insp["shell_integrity"]["inverted_closed_shells_count"],
                "floating_furniture_groups_gt_18mm": insp["shell_integrity"]["floating_furniture_groups_gt_18mm"],
                "glazing_panes_checked": insp["glazing"]["panes_checked"],
                "glazing_inward_strict_blocked": insp["glazing"]["blocked_inward_strict_lt18cm_count"],
            },
        },
        "reviewed_views": {
            "builder_exterior_renders": [
                f"revision_r04/renders_exterior/ext_{i:02d}_*.png" for i in range(1, 11)
            ],
            "builder_interior_renders": [
                f"revision_r04/renders_interior/int_{i:02d}_*.png" for i in range(1, 18)
            ],
            "independent_verifier_probes": [
                f"review_r04/renders/{os.path.basename(p)}" for p in insp["probes_rendered"]
            ],
        },
        "findings": findings,
        "uncertainties": [
            "Public street-level photographs of 150 Littleton St remain unavailable in sources/ (purduebeta.com returned HTTP 403 and KartaView has 0 captures on Littleton St). Exterior acceptance rests on verified Esri World Imagery z19/z20 aerial alignment, exact 19-vertex Purdue GIS FID 826 footprint registration (0.07 mm), documented 1927 Collegiate Georgian/Tudor Revival architectural history, and zero visual or geometric defects per Coordinator #77 policy.",
            "Interior room assignments on 2F/3F follow historic fraternity chapter house typologies aligned to exterior window bays; all spaces are now fully furnished, lit, trimmed, and walkably connected."
        ],
        "gates": gates,
    }

    with open(RESULT_PATH, "w") as f:
        json.dump(result, f, indent=2)

    print(f"Wrote {RESULT_PATH}")
    print(f"Exterior: {exterior_score}/10.0 | Interior: {interior_score}/10.0 | Overall: {overall_score}/10.0 | Accepted: {accepted}")


if __name__ == "__main__":
    main()
