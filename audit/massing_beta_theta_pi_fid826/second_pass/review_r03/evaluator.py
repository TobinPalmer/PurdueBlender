#!/usr/bin/env python3
"""
Independent Second-Pass Review Evaluator — Rank 178 Beta Theta Pi (revision_r03)
Reviewer: verifier-1 (Gemini, Independent Visual Reviewer #1)
Produces: audit/massing_beta_theta_pi_fid826/second_pass/review_r03/result.json
"""
from __future__ import annotations
import os
import json
from datetime import datetime, timezone

REVIEW_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_beta_theta_pi_fid826/second_pass/review_r03"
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
                "Authentic 7-spoke Georgian radial sunburst fanlight with inner semicircular arc ring, "
                "twin identical 4-panel molded mahogany double doors, brass pulls, 13 voussoirs, and crisp "
                "'BETA THETA PI' / '150' / Beta Mu shields (r03_ext_03_portal_macro.png). All 86 window panes "
                "show 0 inward obstruction and clear interior visibility."
            ),
        },
        {
            "name": "Signature architectural elements",
            "max": 2.5,
            "score": 2.5,
            "notes": (
                "Central steep Tudor gable now has continuous mitered limestone raking coping meeting cleanly "
                "at Z=15.00 m with zero apex gap; 3-story projecting rusticated limestone arched bay, 2-tier "
                "chamfered limestone quoins, twin 3-pot stone-capped brick chimneys, boxed Tudor eave cornices "
                "with dark-bronze gutters, and gable dormers with exposed charcoal-slate cheeks and lead flashing."
            ),
        },
        {
            "name": "Proportions, massing, roof & silhouette",
            "max": 2.0,
            "score": 1.4,
            "notes": (
                "Exact 19-vertex Purdue GIS FID 826 wall footprint fidelity (0.07 mm max deviation) and strong "
                "aerial roof silhouette agreement with Esri z19/z20 imagery. Deducted -0.6 for R03-F01: at u=-4.20 "
                "on the south slope of the central west Tudor gable (v=17.54..20.63), the steep front gable roof "
                "(z=9.36..14.80) steps abruptly to a shallower-pitched connector roof (u=-4.20..0.18, z=10.08..13.70) "
                "with no vertical cheek/flashing closure, tearing open a glaring pitch-black triangular hole into "
                "the unenclosed attic (r03_ext_01_west_hero.png, r03_ext_02_gable_bay_macro.png), plus a brick "
                "seam line along u=-4.20, the south gable gutter colliding into the limestone bay parapet corner, "
                "and a narrow shadow recess along the east limestone bay roof parapet edge."
            ),
        },
        {
            "name": "Materials, color, depth & micro-detail",
            "max": 1.5,
            "score": 1.5,
            "notes": (
                "71 well-structured procedural and packed materials (0 flat 2-node materials), realistic red-brick "
                "coursing and roughness/bump, warm Indiana limestone, unified matte charcoal-slate roof shingles, "
                "0 SAT coplanar Z-fighting pairs at 4mm and 6mm, and 0 inverted normals across 9,067 closed shells."
            ),
        },
        {
            "name": "Whole-building consistency across all views",
            "max": 1.0,
            "score": 1.0,
            "notes": (
                "Cohesive detailing across all exterior elevations, rear chimneys/dormers, roof overviews, and "
                "north-up Esri z20 aerial comparison; unavailable street-level photos (403 on purduebeta.com, "
                "0 KartaView captures) are honestly documented in sources/README.md and uncertainties."
            ),
        },
    ]

    interior_criteria = [
        {
            "name": "Architectural layout, circulation & floorplan fidelity",
            "max": 2.0,
            "score": 1.1,
            "notes": (
                "1F public rooms (Foyer, Great Room, Library, Dining Hall, Commercial Kitchen, Chapter Room) are "
                "well-proportioned and richly zoned. Deducted -0.9 for two major floorplan/circulation defects "
                "exposed by uncropped portrait cutaways (r03_int_06/07/08) and inside-room probe (r03_int_09): "
                "(1) R03-F02: BOTH 2F and 3F contain a completely pitch-black, empty, unlit enclosed room "
                "(u=4.7..7.9, v=13.0..18.2, ~16.6 m2/floor) between the Main Staircase and East Bedroom B4, plus "
                "a dark unlit unfurnished dead alcove directly above the 1F Foyer (u=0.0..3.4, v=9.2..15.0); "
                "(2) R03-F03: The North Stairwell (v=33.0..35.0) spans wall-to-wall across the narrow north wing "
                "on ALL 3 floors with zero corridor bypass, isolating 1F Laundry & Powder Rooms from the Chapter "
                "Room and isolating 2F/3F northmost bedroom B7 (v=35.0..39.5) from the North Corridor."
            ),
        },
        {
            "name": "Furnishings, fixtures & equipment realism",
            "max": 2.0,
            "score": 1.8,
            "notes": (
                "Excellent bespoke furnishings in Foyer, Great Room, Dining Hall, Commercial Kitchen, Communal "
                "Baths, Laundry, and Bedrooms, plus 8 crisp packed chapter artworks. Deducted -0.2 (R03-F06): "
                "Library banker's lamps (r03_int_03_1f_library_trim_lamps.png) have sharp rectangular green-block "
                "shades on thin sticks instead of beveled/curved classic banker's glass shades."
            ),
        },
        {
            "name": "Materials, lighting, trim, millwork & signage",
            "max": 2.0,
            "score": 1.4,
            "notes": (
                "Warm lighting, rich oak flooring, checkered marble foyer, wainscot in public rooms, and crisp "
                "sub-tile/fixtures in wet rooms. Deducted -0.6 for R03-F04: interior partition trim cuts door-width "
                "gaps out of BOTH crown molding and picture rails, leaving broken floating stub bars above every "
                "2F/3F bedroom and corridor door (r03_int_01_2f_bedroom_crown.png, r03_int_02_2f_corridor_rails.png); "
                "additionally, exterior window walls across 1F Library, 1F Chapter Room, 2F/3F Bedrooms, and 2F/3F "
                "Corridors completely lack baseboards and crown molding (r03_int_03, r03_int_04)."
            ),
        },
        {
            "name": "Zero clipping, floating, or geometric defects",
            "max": 2.0,
            "score": 1.7,
            "notes": (
                "0 SAT Z-fighting pairs at 4mm/6mm and 0 inverted normals across 9,067 closed shells. Deducted -0.3 "
                "for R03-F05 & R03-F06: (1) R03-F05: 1F Chapter Room middle west-side wooden/leather chair clips "
                "directly into the angled west oriel plaster wall corner (u=-4.52..-4.74, v=27.23..27.45, 2.6 mm "
                "penetration, clearly visible in r03_int_04_1f_chapter_chair_trim.png & r03_int_06_full_cutaway_1f.png); "
                "(2) R03-F06: 8 wall-mounted artworks/sconces/panels float 19.1-114.2 mm off their walls (notably "
                "BT_ArtBellTower at 114.2 mm, BT_ArtComposite2026 at 58.9 mm, BT_ArtCrest at 43.3 mm, Powder vanity "
                "sconce at 41.7 mm, and attic gable ceiling lamp at 22.0 mm)."
            ),
        },
        {
            "name": "Cutaway clarity & room-by-room visual polish",
            "max": 2.0,
            "score": 2.0,
            "notes": (
                "Finished rooms render cleanly with crisp AgX tonemapping, readable packed chapter artwork, and "
                "well-balanced daylight/warm-interior lighting (builder cutaways int_15/16/17 were cropped at "
                "north/south ends; uncropped portrait cutaways are recommended in revision_r04 alongside a clear "
                "3F stair landing camera)."
            ),
        },
    ]

    exterior_score = round(sum(c["score"] for c in criteria), 2)
    interior_score = round(sum(c["score"] for c in interior_criteria), 2)
    overall_score = round((exterior_score + interior_score) / 2.0, 2)

    findings = [
        {
            "id": "R03-F01",
            "scope": "exterior",
            "severity": "major",
            "location": "Central West Tudor Gable south roof valley (u=-4.20, v=17.54..20.63, z=9.36..14.80) & limestone bay roof parapet edge",
            "evidence": [
                "review_r03/renders/r03_ext_01_west_hero.png",
                "review_r03/renders/r03_ext_02_gable_bay_macro.png",
            ],
            "issue": (
                "The steep front Tudor gable south roof plane (u=-8.11..-4.20, z=9.36..14.80) abruptly steps at "
                "u=-4.20 to a shallower-pitched connector roof (u=-4.20..0.18, z=10.08..13.70) with no vertical "
                "cheek/flashing closure, tearing open a glaring pitch-black triangular hole into the unenclosed "
                "attic and exposing a vertical orange-brick seam along u=-4.20. At the base of the same junction, "
                "the south gable eave gutter collides with the limestone bay parapet corner, and the dark flat bay "
                "roof deck leaves a narrow shadow gap along the east parapet edge."
            ),
            "required_fix": (
                "Run the central west cross-gable roof planes continuously at matching pitch/ridge into the main "
                "north-south roof valley (or seal u=-4.20 completely with properly flashed slate/lead step cheeks "
                "and continuous valley flashing so zero dark attic void or brick edge is visible from any angle), "
                "trim/terminate the gable eave gutter cleanly clear of the limestone bay parapet, and extend the "
                "flat limestone bay roof membrane flush under all four parapet inner faces."
            ),
        },
        {
            "id": "R03-F02",
            "scope": "interior",
            "severity": "major",
            "location": "2F & 3F East-Center Enclosed Room (u=4.7..7.9, v=13.0..18.2) & 2F/3F Above-Foyer Alcove (u=0.0..3.4, v=9.2..15.0)",
            "evidence": [
                "review_r03/renders/r03_int_07_full_cutaway_2f.png",
                "review_r03/renders/r03_int_08_full_cutaway_3f.png",
                "review_r03/renders/r03_int_09_2f_dark_void_probe.png",
            ],
            "issue": (
                "Both 2F and 3F have a completely pitch-black, empty, unfurnished, unlit enclosed room (~16.6 m2 "
                "per floor) between the Main Staircase and East Bedroom B4, plus a dark, bare, unlit dead alcove "
                "directly above the 1F Foyer with no ceiling light, rug, or furniture."
            ),
            "required_fix": (
                "Convert BOTH spaces on 2F and 3F into properly lit, furnished, purposeful fraternity rooms: "
                "(a) furnish and light the East-Center room (u=4.7..7.9, v=13.0..18.2) as a bedroom/study suite "
                "or linen/house-manager office with ceiling fixture + invisible AREA light, rug, desk/bed/shelving, "
                "and wall art; (b) add ceiling lighting, area rug, study table/bookshelves/reading chairs to the "
                "2F & 3F above-foyer alcove (u=0.0..3.4, v=9.2..15.0) so zero dark dead voids appear on cutaways."
            ),
        },
        {
            "id": "R03-F03",
            "scope": "interior",
            "severity": "major",
            "location": "North Wing Stairwell across ALL 3 floors (u=-5.8..-0.9, v=33.0..35.0)",
            "evidence": [
                "review_r03/renders/r03_int_06_full_cutaway_1f.png",
                "review_r03/renders/r03_int_07_full_cutaway_2f.png",
                "review_r03/renders/r03_int_08_full_cutaway_3f.png",
            ],
            "issue": (
                "The North Stairwell spans wall-to-wall across the full width of the north wing on 1F, 2F, and 3F "
                "with zero corridor bypass, physically cutting off 1F Laundry & Powder Rooms from the Chapter Room "
                "and sealing off 2F/3F northmost bedroom B7 (v=35.0..39.5) from the North Corridor."
            ),
            "required_fix": (
                "Reconfigure the North Stairwell footprint so a continuous walkable east-side hallway (~1.1-1.2 m "
                "wide along u~-2.4..-1.1) bypasses the stair flight on all 3 floors (or switch to a compact L/dogleg "
                "stair on the west side with clear landing doors), connecting 1F Chapter Room -> Laundry & Powder "
                "Rooms and connecting 2F/3F North Corridor directly to Bedroom B7 with real doors and clear passage."
            ),
        },
        {
            "id": "R03-F04",
            "scope": "interior",
            "severity": "major",
            "location": "2F/3F Bedrooms & Corridors (interior partitions above doors) + 1F Library, 1F Chapter Room, 2F/3F exterior window walls",
            "evidence": [
                "review_r03/renders/r03_int_01_2f_bedroom_crown.png",
                "review_r03/renders/r03_int_02_2f_corridor_rails.png",
                "review_r03/renders/r03_int_03_1f_library_trim_lamps.png",
                "review_r03/renders/r03_int_04_1f_chapter_chair_trim.png",
            ],
            "issue": (
                "(a) Interior partition trim breaks crown molding and picture rails across door openings, leaving "
                "disconnected floating stub bars with ~1.5 m missing holes directly above every bedroom and corridor "
                "door; (b) exterior window walls across 1F Library, 1F Chapter Room, 2F/3F Bedrooms, and 2F/3F "
                "Corridors completely lack baseboards and crown molding where plaster meets hardwood floor and ceiling."
            ),
            "required_fix": (
                "(a) Never split crown molding or picture rails at door openings — run both continuously from corner "
                "to corner above door headers (only baseboards and chair rails break at door casings); "
                "(b) add matching perimeter baseboards and continuous crown molding along ALL exterior window walls "
                "in 1F Library, 1F Chapter Room, 1F Foyer/Great Room/Dining non-wainscoted faces, 2F/3F Bedrooms, "
                "and 2F/3F Corridors."
            ),
        },
        {
            "id": "R03-F05",
            "scope": "interior",
            "severity": "moderate",
            "location": "1F Chapter Room west-side conference chair at angled oriel corner (u=-4.52..-4.74, v=27.23..27.45)",
            "evidence": [
                "review_r03/renders/r03_int_04_1f_chapter_chair_trim.png",
                "review_r03/renders/r03_int_06_full_cutaway_1f.png",
                "review_r03/inspection_report.json",
            ],
            "issue": (
                "The middle west-side wooden/leather conference chair physically clips/penetrates directly into the "
                "angled plaster corner of the west oriel bay (2.6 mm wall intersection measured in BVH audit and "
                "visibly embedded in the wall corner in r03_int_04)."
            ),
            "required_fix": (
                "Shift the Chapter Room conference table + chair set east (+u by ~0.35-0.45 m) and/or adjust chair "
                "spacing so every chair backrest and leg clears all walls and corners by at least 0.30 m."
            ),
        },
        {
            "id": "R03-F06",
            "scope": "interior",
            "severity": "minor",
            "location": "8 floating wall-mounted art frames/sconces/panels (19-114 mm gaps) + 1F Library banker's lamps",
            "evidence": [
                "review_r03/inspection_report.json",
                "review_r03/renders/r03_int_03_1f_library_trim_lamps.png",
            ],
            "issue": (
                "(a) Independent BVH floating-group check detected 9 Int_Furnishings groups >18 mm off backing walls/ceilings: "
                "BT_ArtBellTower at (-6.051, 23.09, 2.276) floating 114.2 mm, BT_ArtComposite2026 at (-1.191, 32.15, 2.316) "
                "floating 58.9 mm, BT_ArtCrest at (7.669, 4.85, 2.556) floating 43.3 mm, Powder vanity sconce at (-3.114, 36.22, 2.149) "
                "floating 41.7 mm, BT_ArtComposite2026 at (4.02, 0.39, 2.316) floating 31.2 mm, oak panels/consoles at "
                "(7.633, 9.81, 1.027) & (7.11, 0.446, 1.009) floating 28.0 mm, BT_ArtComposite at (7.69, 9.75, 2.332) floating "
                "19.1 mm, and attic gable lamp at (-6.808, 20.559, 12.14) floating 22.0 mm; "
                "(b) 1F Library banker's lamps have sharp flat rectangular green-box shades on thin vertical sticks."
            ),
            "required_fix": (
                "(a) Project/snap every wall-mounted artwork frame, vanity sconce, console/panel, and attic lamp flush onto "
                "its exact backing wall/ceiling plane (<= 5 mm gap, accounting for angled GIS perimeter walls); "
                "(b) replace the rectangular-box banker's lamp shades in 1F Library with curved/tapered beveled classic green "
                "glass banker's shades and articulated brass arms."
            ),
        },
    ]

    gates = {
        "blend_opens_cleanly": True,
        "exact_sha256_verified": insp["asset_sha256"] == "4727f06805ed74188a0dff2c39991f816db52ae2ef761e8149d35a5ec23c8466",
        "single_scene_and_collection": (
            insp["contract"]["scenes"] == ["Building_massing_beta_theta_pi_fid826"]
            and insp["contract"]["collections"] == ["Asset_massing_beta_theta_pi_fid826"]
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
        "zero_exterior_roof_shell_gaps": False,
        "zero_interior_clipping_or_dead_unlit_rooms": False,
        "acceptance_threshold_10_0_both_ext_and_int": (exterior_score == 10.0 and interior_score == 10.0),
    }

    all_gates_pass = all(gates.values())
    accepted = bool(exterior_score == 10.0 and interior_score == 10.0 and all_gates_pass and len(findings) == 0)

    result = {
        "building_id": "massing_beta_theta_pi_fid826",
        "building_name": "Beta Theta Pi Fraternity (Beta Mu Chapter) — Rank 178",
        "revision": "revision_r03",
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
                "audit/massing_beta_theta_pi_fid826/second_pass/sources/README.md",
                "audit/massing_beta_theta_pi_fid826/second_pass/sources/esri_world_imagery_z19_aerial.png",
                "audit/massing_beta_theta_pi_fid826/second_pass/sources/esri_world_imagery_z20_aerial.png",
                "audit/massing_beta_theta_pi_fid826/second_pass/sources/gis_footprint_aerial_overlay.png",
                "audit/massing_beta_theta_pi_fid826/second_pass/sources/aerial_vs_r03_comparison.png",
                "research/second_pass/buildings/massing_beta_theta_pi_fid826/README.md",
            ],
            "independent_inspection_report": "audit/massing_beta_theta_pi_fid826/second_pass/review_r03/inspection_report.json",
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
                "glazing_inward_near_blocked": insp["glazing"]["blocked_inward_near_lt45cm_count"],
            },
        },
        "reviewed_views": {
            "builder_exterior_renders": [
                f"revision_r03/renders_exterior/{f}" for f in [
                    "ext_01_west_front_hero.png", "ext_02_sw_oblique.png", "ext_03_nw_oblique.png",
                    "ext_04_east_rear_oblique.png", "ext_05_se_rear_oblique.png", "ext_06_portal_signage_close.png",
                    "ext_07_limestone_bay_close.png", "ext_08_gable_roof_eaves_close.png", "ext_09_oriel_north_eave_close.png",
                    "ext_10_rear_chimney_dormer_close.png", "ext_11_west_wing_eave_close.png",
                    "ext_12_roof_overview_sw.png", "ext_13_roof_overview_ne.png", "ext_14_aerial_topdown_north.png",
                ]
            ],
            "builder_interior_renders": [
                f"revision_r03/renders_interior/{f}" for f in [
                    "int_01_foyer_entry_door_back.png", "int_02_foyer_staircase.png", "int_03_great_room_fireplace.png",
                    "int_03b_great_room_sofa_art.png", "int_04_library_limestone_bay.png", "int_05_dining_hall.png",
                    "int_06_kitchen_range_hood.png", "int_07_kitchen_sink_coolers.png", "int_08_chapter_room_fireplace.png",
                    "int_09_laundry_room.png", "int_10_powder_room.png", "int_11_2f_communal_bath_stalls.png",
                    "int_11b_2f_communal_bath_vanity.png", "int_12_2f_bedroom_suite.png", "int_13_2f_north_corridor.png",
                    "int_14_3f_stair_landing.png", "int_15_cutaway_1f.png", "int_16_cutaway_2f.png", "int_17_cutaway_3f.png",
                ]
            ],
            "independent_verifier_probes": [
                f"review_r03/renders/{os.path.basename(p)}" for p in insp["probes_rendered"]
            ],
        },
        "findings": findings,
        "uncertainties": [
            "Public street-level photographs of 150 Littleton St remain unavailable in sources/ (purduebeta.com returned HTTP 403 and KartaView has 0 captures on Littleton St). Exterior grading relies on verified Esri World Imagery z19/z20 aerials, exact 19-vertex Purdue GIS FID 826 footprint alignment, and documented 1927 Collegiate Georgian/Tudor Revival architectural history per Coordinator #77 policy.",
            "Interior room assignments on 2F/3F are inferred from historic fraternity chapter house typologies and window bay alignments; once the unlit dead voids and north-stair circulation are resolved, the architectural layout will be fully coherent.",
        ],
        "gates": gates,
    }

    with open(RESULT_PATH, "w") as f:
        json.dump(result, f, indent=2)

    print(f"Wrote {RESULT_PATH}")
    print(f"Exterior: {exterior_score}/10.0 | Interior: {interior_score}/10.0 | Overall: {overall_score}/10.0 | Accepted: {accepted}")


if __name__ == "__main__":
    main()
