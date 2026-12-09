"""Independent Second-Pass Visual Review Evaluator (review_r01)
Building: R188 First Street Towers, West (FSTW) (massing_first_street_towers_west_fstw_b6c3bbe)
Reviewer: Independent Visual Reviewer #1 (verifier-1, Gemini)
"""

import json
import os
from datetime import datetime, timezone

REVIEW_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_first_street_towers_west_fstw_b6c3bbe/second_pass/review_r01"
RENDERS_DIR = os.path.join(REVIEW_DIR, "renders")
INSPECTION_REPORT_PATH = os.path.join(REVIEW_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(REVIEW_DIR, "result.json")
ASSET_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/massing_first_street_towers_west_fstw_b6c3bbe.blend"


def evaluate():
    with open(INSPECTION_REPORT_PATH) as f:
        insp = json.load(f)

    contract = insp["contract"]
    sat4 = insp["sat_coplanar_audit"]["results"]["4mm"]
    sat6 = insp["sat_coplanar_audit"]["results"]["6mm"]
    norms = insp["normals_centroid_audit"]
    glaz = insp["exterior_glazing_audit"]
    mats = insp["materials_summary"]

    total_inverted = sum(v["closed_inverted"] for v in norms.values())
    sat_zero = (
        sat4["diff_mat"]["same_normal_count"] == 0
        and sat4["cross_obj_same_mat"]["same_normal_count"] == 0
        and sat4["same_obj_same_mat"]["same_normal_count"] == 0
        and sat6["diff_mat"]["same_normal_count"] == 0
        and sat6["cross_obj_same_mat"]["same_normal_count"] == 0
        and sat6["same_obj_same_mat"]["same_normal_count"] == 0
    )
    contract_ok = (
        contract["scene_ok"]
        and contract["sole_collection_ok"]
        and contract["root_ok"]
        and len(contract["stray_objects"]) == 0
        and len(contract["unparented_objects"]) == 0
        and len(contract["cameras"]) == 0
        and len(contract["font_objects"]) == 0
        and len(contract["font_datablocks"]) == 0
        and len(contract["external_fonts"]) == 0
        and len(contract["unpacked_images"]) == 0
        and len(contract["external_libraries"]) == 0
        and len(contract["bad_visible_lights"]) == 0
        and len(contract["fste_leaks"]) == 0
    )

    exterior_criteria = {
        "windows_and_openings": {
            "max": 3.0,
            "awarded": 2.55,
            "citations": [
                "sources/purdue_fst_hero_exterior.jpg",
                "sources/purdue_fst_2009_uns_ext.jpg",
                "review_r01/renders/r01_ext_01_east_courtyard_hero.png",
                "review_r01/renders/r01_ext_03_east_entry_sign_macro.png",
                "review_r01/renders/r01_ext_04_aerial_nw_oblique.png",
                "review_r01/inspection_report.json",
            ],
            "deductions": [
                {"finding_id": "R01-F04", "points": -0.30, "reason": "Faceted bow windows are squat 2x2 squares with thick spandrels instead of real narrow paired vertical ribbon windows; East courtyard inner-corner bays have tiny squat F2-F5 windows below a tall F6 window; several gable slit windows render as solid bright limestone bars."},
                {"finding_id": "R01-F01", "points": -0.15, "reason": "912 same-normal SAT coplanar overlaps in FSTW_ExteriorTrim:FSTW_Window_CreamAlum and 2 blocked interior panes left inside FSTW_Glazing."},
            ],
            "notes": "Overall window grid alignment with 6-story residential bays and wing-end stacked limestone bays is strong, but bow proportions, corner-bay uniformity, gable slits, and window frame SAT overlaps need correction.",
        },
        "signature_architecture": {
            "max": 2.5,
            "awarded": 2.25,
            "citations": [
                "sources/purdue_fst_hero_exterior.jpg",
                "sources/purdue_fst_2009_uns_ext.jpg",
                "review_r01/renders/r01_ext_02_west_courtyard_portal.png",
                "review_r01/renders/r01_ext_03_east_entry_sign_macro.png",
            ],
            "deductions": [
                {"finding_id": "R01-F03", "points": -0.15, "reason": "West entry portal has a ~25 cm raised white limestone threshold step directly across the double entry doors instead of an ADA-flush apron."},
                {"finding_id": "R01-F04", "points": -0.10, "reason": "Faceted limestone bow vertical window proportions and 10 roof/gable brick SAT overlaps."},
            ],
            "notes": "East and West segmental-arched portals, crisp right-reading FSTW plaques/signage (0 FSTE leaks), limestone plinth/cornice bands, and multi-gable limestone copings are well executed.",
        },
        "proportions_wings_roof_silhouette": {
            "max": 2.0,
            "awarded": 1.80,
            "citations": [
                "sources/esri_z19_fstw_aerial.jpg",
                "sources/esri_z18_fst_complex_aerial.jpg",
                "revision_r01/renders_exterior/ext_12_aerial_roof_top.png",
                "review_r01/renders/r01_ext_01_east_courtyard_hero.png",
                "review_r01/renders/r01_ext_04_aerial_nw_oblique.png",
            ],
            "deductions": [
                {"finding_id": "R01-F03", "points": -0.20, "reason": "East courtyard walkways are rigid Y-spokes abruptly dead-ending in grass rather than the curved teardrop walkway loop in esri_z19_fstw_aerial.jpg; courtyard trees are coarse spiky origami triangle clusters."},
            ],
            "notes": "Exact Purdue GIS FID 858 asymmetric H-plan world envelope and 6-story pitched multi-gable roof silhouette match Esri z19 aerial accurately.",
        },
        "materials_color_depth": {
            "max": 1.5,
            "awarded": 1.15,
            "citations": [
                "sources/purdue_fst_hero_exterior.jpg",
                "sources/purdue_fst_2009_uns_ext.jpg",
                "review_r01/renders/r01_ext_03_east_entry_sign_macro.png",
                "review_r01/inspection_report.json",
            ],
            "deductions": [
                {"finding_id": "R01-F02", "points": -0.35, "reason": "Brick shader has overly dark maroon uniform bricks with overly thick stark-white mortar vs warm variegated russet-red Purdue brick; 39/81 flat 2-node untextured shaders including FSTW_Window_CreamAlum, FSTW_Metal_DarkBronze, FSTW_Roof_StandingSeam."},
            ],
            "notes": "14/14 custom RGBA textures are cleanly packed with 0 external paths; brick calibration and procedural surface relief across metal/trim materials are needed.",
        },
        "whole_building_consistency": {
            "max": 1.0,
            "awarded": 0.85,
            "citations": [
                "review_r01/inspection_report.json",
                "review_r01/renders/r01_ext_02_west_courtyard_portal.png",
                "review_r01/renders/r01_ext_04_aerial_nw_oblique.png",
            ],
            "deductions": [
                {"finding_id": "R01-F01", "points": -0.15, "reason": "1,020 inverted closed shells in FSTW_Courtyards, 9 inverted shells in FSTW_ExteriorTrim, and 10 roof/brick SAT overlaps at eaves."},
            ],
            "notes": "Good overall massing cohesion across all 4 elevations; geometry cleanliness and West courtyard landscape finish need polish.",
        },
    }

    interior_criteria = {
        "architectural_layout_circulation_floorplan": {
            "max": 2.5,
            "awarded": 1.55,
            "citations": [
                "review_r01/renders/r01_int_03_laundry_blocks.png",
                "review_r01/renders/r01_int_05_2f_north_open_bedrooms.png",
                "revision_r01/renders_interior/cutaway_f1.png",
                "revision_r01/renders_interior/cutaway_f2.png",
                "revision_r01/renders_interior/cutaway_f3.png",
                "revision_r01/renders_interior/int_10_f2_single_suite_ensuite.png",
            ],
            "deductions": [
                {"finding_id": "R01-F05", "points": -0.50, "reason": "24 bedrooms in North & South terminal wings (4/floor across Floors 1-6) lack enclosing corridor walls and entry doors, sitting completely exposed in the open hallway."},
                {"finding_id": "R01-F06", "points": -0.30, "reason": "Washing machines and a cabinet are parked directly across the only entry door of the 1F Resident Laundry room, completely blocking entry/exit."},
                {"finding_id": "R01-F09", "points": -0.15, "reason": "Private en-suite bathrooms in suites lack door leaves (empty open frames), and 2F-6F south-spine & junction alcoves contain large empty unfurnished voids."},
            ],
            "notes": "Strong overall 6-story program concept (1F Lobby, Titan Club, Kitchenette, Activity/Computer, Music Practice, Laundry, ADA Restrooms, Twin Bow Lounges, 22 suites/floor), but open terminal-wing suites and blocked laundry door are major layout defects.",
        },
        "furnishings_fixtures_equipment_realism": {
            "max": 2.5,
            "awarded": 1.60,
            "citations": [
                "review_r01/renders/r01_int_02_lobby_sofa_pillows.png",
                "review_r01/renders/r01_int_03_laundry_blocks.png",
                "review_r01/renders/r01_int_05_2f_north_open_bedrooms.png",
                "revision_r01/renders_interior/int_08_f1_ada_restroom.png",
                "revision_r01/renders_interior/int_09_f2_east_bow_living_room.png",
            ],
            "deductions": [
                {"finding_id": "R01-F05", "points": -0.40, "reason": "24 terminal-wing beds are floating ~45 cm in mid-air with zero legs and zero headboards."},
                {"finding_id": "R01-F06", "points": -0.20, "reason": "Laundry detergent jugs are un-beveled rectangular blocks with cylinder caps, baskets are sharp hollow boxes, and washer doors are opaque flat gray disks."},
                {"finding_id": "R01-F09", "points": -0.30, "reason": "Lounge sofas feature fried-egg throw pillows (hemisphere jammed in flat square box) and boxy arms/backs; 1F ADA restroom sink has visible gap inside basin wall, unhinged stall door, flange-less grab bar, and blocky toilet tank without flush lever."},
            ],
            "notes": "Reception desk, Brill desks/chairs, ITAP print kiosk, upright piano, and kitchenettes are solid foundations once floating beds, laundry props, ADA restroom fixtures, and sofa/pillow geometry are upgraded.",
        },
        "materials_lighting_trim_signage": {
            "max": 2.0,
            "awarded": 1.20,
            "citations": [
                "review_r01/inspection_report.json",
                "review_r01/renders/r01_int_06_2f_suite_ensuite.png",
                "review_r01/renders/r01_int_08_2f_study_room_probe.png",
                "revision_r01/renders_interior/int_01_f1_grand_lobby_desk.png",
                "revision_r01/renders_interior/int_12_north_fire_stairwell.png",
            ],
            "deductions": [
                {"finding_id": "R01-F02", "points": -0.30, "reason": "39 flat 2-node untextured materials (drywall, ceiling grid, stair concrete, fabrics, linens, metals, porcelain, stall panels) and 63/81 materials lacking bump/normal relief."},
                {"finding_id": "R01-F08", "points": -0.25, "reason": "North fire stairwell is severely underlit and upper-floor residential bedrooms outside the hero render (r01_int_06) are pitch-dark (missing ceiling illumination)."},
                {"finding_id": "R01-F09", "points": -0.25, "reason": "Missing baseboards across 1F Lobby, Titan Club/Kitchenette, Activity/Computer Room, 2F-6F Bow Living Rooms, Corridors, Study Rooms, and suite en-suite bathroom exterior walls."},
            ],
            "notes": "Custom right-reading FSTW signage, Brightspace monitor UI, ME 270/MA 265 whiteboards, and Hail Purdue sheet music are great highlights.",
        },
        "zero_clipping_floating_normals_zfighting": {
            "max": 1.5,
            "awarded": 0.55,
            "citations": [
                "review_r01/inspection_report.json",
                "review_r01/renders/r01_int_01_east_portal_arch_ears.png",
                "review_r01/renders/r01_int_05_2f_north_open_bedrooms.png",
                "revision_r01/renders_interior/int_12_north_fire_stairwell.png",
            ],
            "deductions": [
                {"finding_id": "R01-F01", "points": -0.35, "reason": "2,098 inverted closed shells across F1/F2/F3-F6 furnishings, 744 interior same_obj sameN SAT overlaps, and 4 diff_mat sameN overlaps at lobby desk."},
                {"finding_id": "R01-F05", "points": -0.20, "reason": "24 floating legless beds suspended ~45 cm off the floor."},
                {"finding_id": "R01-F07", "points": -0.20, "reason": "East & West lobby bronze storefront jambs and top header shoot right through the curved segmental arch drywall as protruding ears, plus raised vestibule floor step."},
                {"finding_id": "R01-F08", "points": -0.20, "reason": "Fire stairwell landing wall horizontal gap/slit and overshooting steel handrail colliding through the lower flight railing."},
            ],
            "notes": "Multiple severe geometry defects caught by independent inspection and probes; all are clean, deterministic fixes.",
        },
        "cutaway_and_room_visual_polish": {
            "max": 1.5,
            "awarded": 1.10,
            "citations": [
                "revision_r01/renders_interior/cutaway_f1.png",
                "revision_r01/renders_interior/cutaway_f2.png",
                "revision_r01/renders_interior/cutaway_f3.png",
                "review_r01/renders/r01_int_01_east_portal_arch_ears.png",
                "review_r01/renders/r01_int_05_2f_north_open_bedrooms.png",
            ],
            "deductions": [
                {"finding_id": "R01-F05", "points": -0.25, "reason": "Cutaways clearly reveal the unenclosed open bedrooms in North & South terminal wings and bare unfurnished spine dead zones."},
                {"finding_id": "R01-F07", "points": -0.15, "reason": "Protruding portal frame ears and blocky furnishings detract from room-by-room architectural polish."},
            ],
            "notes": "Ambitious, well-organized 6-story interior layout that will reach 10/10 polish once F01-F09 are resolved.",
        },
    }

    exterior_score = round(sum(c["awarded"] for c in exterior_criteria.values()), 4)
    interior_score = round(sum(c["awarded"] for c in interior_criteria.values()), 4)
    overall_score = round((exterior_score + interior_score) / 2.0, 4)

    findings = [
        {
            "id": "R01-F01",
            "severity": "critical",
            "category": "geometry_sat_normals_glazing",
            "location": "Whole asset (FSTW_Courtyards, FSTW_ExteriorTrim, FSTW_MultiGableRoof, FSTW_F1/F2/F3_F6_Structure & Furnishings, FSTW_Glazing)",
            "summary": "3,127 inverted closed mesh components, 1,682 SAT same-normal coplanar overlaps (4mm/6mm), and 2 blocked interior panes in FSTW_Glazing",
            "detail": "(1) Centroid-referenced signed volume audit found 3,127 closed shells with inward-facing normals (FSTW_Courtyards: 1,020; FSTW_ExteriorTrim: 9; FSTW_F1_Furnishings: 298; FSTW_F2_Furnishings: 360; FSTW_F3_F6_Furnishings: 1,440). Recalculate outward normals on all meshes. (2) SAT coplanar audit found 16 (4mm) / 17 (6mm) diff_mat sameN overlaps (10 slate-vs-brick at roof eaves z~19.65, 4 dark-bronze-vs-brass at lobby desk dxyz=[-0.84, 2.28..3.29, 1.14], 2 courtyard foliage) and 1,665 same_obj sameN overlaps (912 FSTW_ExteriorTrim:FSTW_Window_CreamAlum window/bow frame overlaps; 744 chrome/dark-bronze door/hardware overlaps across F1-F6 structure; 9 courtyard). Eliminate all to 0/0/0 at 4mm & 6mm. (3) 2 interior door vision-lite glass panes (dxyz=[1.64, -14.65, 1.83] and [1.45, -16.50, 1.83]) sit in FSTW_Glazing and are blocked 9/9 by FSTW_F1_Structure drywall 0.12 m away; remove/move interior glazing out of FSTW_Glazing and clear obstruction.",
            "evidence": [INSPECTION_REPORT_PATH],
        },
        {
            "id": "R01-F02",
            "severity": "major",
            "category": "materials_and_shading",
            "location": "Exterior brick (FSTW_Brick_PurdueRed) and 39 flat 2-node untextured materials across exterior/interior",
            "summary": "39/81 flat 2-node untextured shaders (63 lack bump) and overly high-contrast dark maroon brick with thick stark-white mortar",
            "detail": "(1) 39 materials use bare 2-node Principled BSDFs with zero texture/noise/bump (including FSTW_Int_DrywallCream, FSTW_Int_CeilingGrid, FSTW_Int_StairConcrete, FSTW_Fab_*, FSTW_Lin_*, FSTW_Metal_*, FSTW_Window_CreamAlum, FSTW_Fix_Porcelain, FSTW_Fix_StallPanel). Upgrade all opaque shaders with subtle procedural grain/variation and micro-bump so 0 flat 2-node untextured shaders remain. (2) Calibrate FSTW_Brick_PurdueRed in r01_ext_03_east_entry_sign_macro.png to match purdue_fst_hero_exterior.jpg: reduce mortar thickness, soften bright white mortar to warm light-gray mortar, and warm/variegate brick color to authentic russet-red Purdue brick.",
            "evidence": [
                INSPECTION_REPORT_PATH,
                os.path.join(RENDERS_DIR, "r01_ext_03_east_entry_sign_macro.png"),
                "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_first_street_towers_west_fstw_b6c3bbe/second_pass/sources/purdue_fst_hero_exterior.jpg",
            ],
        },
        {
            "id": "R01-F03",
            "severity": "major",
            "category": "exterior_courtyard_landscape_and_threshold",
            "location": "East Courtyard (dx=+5.4..+22.5, dy=-19.6..+19.6) and West Portal/Courtyard (dx=-14.6..-5.4, dy=-13.6..+13.6)",
            "summary": "Spiky low-poly origami courtyard trees, dead-ending Y-spoke walkways vs Esri curved loop, and ~25 cm raised West portal threshold step",
            "detail": "(1) East courtyard trees (r01_ext_01_east_courtyard_hero.png, ext_01, ext_02) are spiky flat-triangle origami clusters; replace with organic multi-clustered broadleaf canopies. (2) East courtyard walkways (ext_12_aerial_roof_top.png) are 3 straight Y-spoke slabs whose diagonal branches dead-end abruptly in grass instead of the smooth curved teardrop walkway loop visible in esri_z19_fstw_aerial.jpg. (3) West portal (r01_ext_02_west_courtyard_portal.png) has a ~25 cm raised white limestone threshold block across the double entry doors instead of an ADA-flush apron, and West courtyard walkways/hedges are bare compared to esri_z19_fstw_aerial.jpg.",
            "evidence": [
                os.path.join(RENDERS_DIR, "r01_ext_01_east_courtyard_hero.png"),
                os.path.join(RENDERS_DIR, "r01_ext_02_west_courtyard_portal.png"),
                "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_first_street_towers_west_fstw_b6c3bbe/second_pass/revision_r01/renders_exterior/ext_12_aerial_roof_top.png",
                "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_first_street_towers_west_fstw_b6c3bbe/second_pass/sources/esri_z19_fstw_aerial.jpg",
            ],
        },
        {
            "id": "R01-F04",
            "severity": "moderate",
            "category": "exterior_windows_and_gables",
            "location": "East & West Central Faceted Limestone Bows, East Courtyard corner columns, and 8 Wing Gables",
            "summary": "Faceted bow window proportions too squat, East corner-bay window heights inconsistent (F2-F5 vs F6), and several gable slits appear solid white",
            "detail": "(1) In purdue_fst_hero_exterior.jpg and purdue_fst_2009_uns_ext.jpg, each angled face of the Floors 2-6 faceted limestone bow has a tall narrow paired vertical ribbon window with slender spandrels, whereas r01_ext_01 & r01_ext_03 show wide squat 2x2 windows with heavy blank spandrels. (2) East courtyard inner corner window columns (r01_ext_01, far-left & far-right beside downspouts) use tiny squat square windows on Floors 2-5 but a full tall window on Floor 6; unify consistently. (3) On r01_ext_04_aerial_nw_oblique.png (and ext_03/ext_07), gable slit windows on SW/NE/North/South gables render as solid bright white limestone bars rather than dark recessed glass slits.",
            "evidence": [
                os.path.join(RENDERS_DIR, "r01_ext_01_east_courtyard_hero.png"),
                os.path.join(RENDERS_DIR, "r01_ext_04_aerial_nw_oblique.png"),
                "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_first_street_towers_west_fstw_b6c3bbe/second_pass/sources/purdue_fst_hero_exterior.jpg",
            ],
        },
        {
            "id": "R01-F05",
            "severity": "critical",
            "category": "interior_layout_and_floating_furniture",
            "location": "North Terminal Wing (dy=+26..+37) and South Terminal Wing (dy=-37..-26), ALL 6 Floors (24 suites)",
            "summary": "24 bedrooms in North & South terminal wings have floating legless/headboardless beds (~45 cm off floor) and NO enclosing corridor walls or doors",
            "detail": "Independently captured in r01_int_05_2f_north_open_bedrooms.png and visible across cutaway_f1, cutaway_f2, cutaway_f3: all 4 terminal-wing suites per floor (24 suites total across Floors 1-6) are completely missing their corridor-facing closing walls and suite entry doors, leaving beds and desks sitting exposed in the open hallway, AND every bed in these terminal suites floats ~45 cm in mid-air with zero bed legs and zero headboards. Add full partition walls, cased suite entry doors with hardware/plaques, and properly grounded beds with legs and headboards.",
            "evidence": [
                os.path.join(RENDERS_DIR, "r01_int_05_2f_north_open_bedrooms.png"),
                "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_first_street_towers_west_fstw_b6c3bbe/second_pass/revision_r01/renders_interior/cutaway_f1.png",
                "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_first_street_towers_west_fstw_b6c3bbe/second_pass/revision_r01/renders_interior/cutaway_f2.png",
            ],
        },
        {
            "id": "R01-F06",
            "severity": "critical",
            "category": "interior_circulation_and_appliances",
            "location": "1F Resident Laundry Room (dx=-4.8..-0.2, dy=-19.8..-13.8, z=0.35)",
            "summary": "Washing machines and cabinet parked directly across the only Resident Laundry entry door + blocky laundry props & opaque washer doors",
            "detail": "Independently exposed in r01_int_03_laundry_blocks.png: on the laundry room entry wall, a commercial washer and a brown cabinet sit smack in front of the oak vision-lite entry door, completely blocking ingress/egress. Additionally, detergent bottles are sharp un-beveled rectangular blocks with cylinder caps, laundry baskets are sharp hollow boxes, and washer doors are opaque gray disks. Clear a >=1.2 m doorway clearance zone by relocating the blocked washer/cabinet, sculpt tapered detergent bottles with curved shoulders/necks/caps/handles, refine baskets, and give washers transparent glass doors with recessed stainless drums.",
            "evidence": [
                os.path.join(RENDERS_DIR, "r01_int_03_laundry_blocks.png"),
                "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_first_street_towers_west_fstw_b6c3bbe/second_pass/revision_r01/renders_interior/int_07_f1_resident_laundry.png",
            ],
        },
        {
            "id": "R01-F07",
            "severity": "major",
            "category": "interior_portal_architecture",
            "location": "1F Grand Lobby East Portal (dx=+5.36, dy=0, z=0.35..3.5) and West Portal (dx=-5.36, dy=0, z=0.35..3.5)",
            "summary": "Dark-bronze storefront vertical jambs and top header shoot through curved segmental arch drywall as protruding ears + vestibule floor step",
            "detail": "Visible in r01_int_01_east_portal_arch_ears.png, r01_int_02_lobby_sofa_pillows.png, and int_02_f1_lobby_to_east_portal.png: on both East and West lobby portals, the outer dark-bronze vertical storefront jambs and horizontal top frame extend past the curved segmental arch opening and clip through the interior drywall above the arch as dark protruding ears. Also, a raised concrete/tile step strip spans the East entry vestibule floor. Trim the storefront perimeter cleanly to the segmental arch curve and make the vestibule threshold flush.",
            "evidence": [
                os.path.join(RENDERS_DIR, "r01_int_01_east_portal_arch_ears.png"),
                os.path.join(RENDERS_DIR, "r01_int_02_lobby_sofa_pillows.png"),
                "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_first_street_towers_west_fstw_b6c3bbe/second_pass/revision_r01/renders_interior/int_02_f1_lobby_to_east_portal.png",
            ],
        },
        {
            "id": "R01-F08",
            "severity": "major",
            "category": "interior_stairs_and_lighting",
            "location": "North & South Fire Stairwells (Floors 1-6) and non-hero Upper-Floor Suites (e.g., NE wing 2F suite in r01_int_06)",
            "summary": "Stairwell upper landing wall gap, colliding/overshooting steel handrails, dim stairwells, and pitch-black unlit bedrooms",
            "detail": "(1) In int_12_north_fire_stairwell.png: a horizontal dark gap/slit spans the upper landing wall below the ceiling; the sloped black steel top rail overshoots past the vertical newel post and collides through the lower flight's railing; stairwell lighting is too dim and lacks wall-mounted handrails. (2) In r01_int_06_2f_suite_ensuite.png: residential suites beyond the single builder hero room are pitch-dark due to missing room ceiling AREA lights. Seal landing seams, terminate handrails cleanly at vertical newels, add wall handrails + stairwell lights, and illuminate all residential bedrooms.",
            "evidence": [
                "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_first_street_towers_west_fstw_b6c3bbe/second_pass/revision_r01/renders_interior/int_12_north_fire_stairwell.png",
                os.path.join(RENDERS_DIR, "r01_int_06_2f_suite_ensuite.png"),
            ],
        },
        {
            "id": "R01-F09",
            "severity": "moderate",
            "category": "interior_millwork_fixtures_and_furniture",
            "location": "1F Lobby, Titan Club, Kitchenette, Activity Room, 1F ADA Restrooms, 2F-6F Bow Living Rooms, Corridors, Study Rooms, and Single Suites",
            "summary": "Missing baseboards across dry interiors, missing en-suite bathroom door leaves, ADA sink basin gap & hardware, and fried-egg sofa pillows",
            "detail": "(1) Add continuous baseboards around all dry interior rooms/corridors/lobby/lounges/kitchenette/study rooms and around en-suite bathroom enclosure exteriors (currently missing in int_01, int_04, int_05, int_09, int_10, int_11, r01_int_08). (2) Install hinged paneled doors with levers on all private en-suite bathroom openings (currently empty doorframes in int_10). (3) Fix 1F ADA Restroom (int_08): close the visible dark horizontal gap inside the left vanity sink basin wall, add hinges to the open stall door, add mounting flanges to ADA grab bars, and add a flush lever to the toilet tank. (4) Replace the 'fried-egg' sofa throw pillows (hemisphere jammed into a flat square board in r01_int_02, int_01, int_09, int_11) with smoothly sculpted rounded pillows, bevel sharp sofa arms/backs into a unified silhouette, and furnish the empty 2F-6F south-spine alcove voids visible in cutaway_f2.",
            "evidence": [
                os.path.join(RENDERS_DIR, "r01_int_02_lobby_sofa_pillows.png"),
                os.path.join(RENDERS_DIR, "r01_int_08_2f_study_room_probe.png"),
                "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_first_street_towers_west_fstw_b6c3bbe/second_pass/revision_r01/renders_interior/int_08_f1_ada_restroom.png",
                "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_first_street_towers_west_fstw_b6c3bbe/second_pass/revision_r01/renders_interior/int_10_f2_single_suite_ensuite.png",
            ],
        },
    ]

    gates = {
        "correct_identity_and_gis_footprint": {
            "passed": True,
            "detail": "Exact Purdue GIS FID 858 asymmetric H-plan world envelope X=[-1005.0167, -967.5346], Y=[-316.8046, -242.2706], Z=[-0.1, 23.996] matches manifest & Esri z19 aerial (note: verify -0.10 m courtyard slab base is intentional).",
        },
        "adequate_reference_coverage": {
            "passed": True,
            "detail": "Esri z19 & z18 aerials, Purdue official exterior & 2009 opening lobby photos, official single-room SVG, Brill desk/dresser engineering drawings, Purdue Housing program HTML, and OSM context.",
        },
        "saved_file_reopen_and_sha256": {
            "passed": bool(insp["sha256_matches_expected"]),
            "detail": f"Fresh-opened in Blender 5.3.1; SHA-256 verified: {insp['sha256']}",
        },
        "expected_collection_export_and_contract": {
            "passed": contract_ok,
            "detail": "Scene Building_massing_first_street_towers_west_fstw_b6c3bbe, sole Collection Asset_massing_first_street_towers_west_fstw_b6c3bbe, identity Root Empty at (0,0,0), 0 stray/unparented/cameras/fonts/FSTE leaks, 202/202 invisible AREA lights.",
        },
        "portable_dependencies": {
            "passed": len(contract["unpacked_images"]) == 0 and len(contract["external_libraries"]) == 0,
            "detail": "14/14 packed RGBA FSTW textures, 0 missing external images, 0 external libraries.",
        },
        "sat_coplanar_overlaps_4mm_and_6mm": {
            "passed": sat_zero,
            "detail": f"FAILED: 4mm diff_mat sameN={sat4['diff_mat']['same_normal_count']}, same_obj sameN={sat4['same_obj_same_mat']['same_normal_count']}; 6mm diff_mat sameN={sat6['diff_mat']['same_normal_count']}, same_obj sameN={sat6['same_obj_same_mat']['same_normal_count']}.",
        },
        "outward_normals_and_mesh_integrity": {
            "passed": total_inverted == 0,
            "detail": f"FAILED: {total_inverted} inverted closed mesh shells across 5 objects (Courtyards: 1020, ExteriorTrim: 9, F1_Furn: 298, F2_Furn: 360, F3_F6_Furn: 1440).",
        },
        "exterior_glazing_unblocked_3x3_raycast": {
            "passed": glaz["blocked_panes_count"] == 0,
            "detail": f"FAILED: {glaz['blocked_panes_count']} blocked interior door panes stored in FSTW_Glazing (out of {glaz['exterior_panes_found']} total panes).",
        },
        "material_realism_and_texturing": {
            "passed": mats["flat_2node_untextured_count"] == 0,
            "detail": f"FAILED: {mats['flat_2node_untextured_count']}/{mats['total_materials']} flat 2-node untextured shaders; only {mats['materials_with_bump_count']} with bump/normal maps.",
        },
        "no_unresolved_material_exterior_discrepancies": {
            "passed": exterior_score == 10.0,
            "detail": "FAILED: Exterior scores 8.6/10.0 (R01-F01, R01-F02, R01-F03, R01-F04).",
        },
        "no_unresolved_material_interior_discrepancies": {
            "passed": interior_score == 10.0,
            "detail": "FAILED: Interior scores 6.0/10.0 (R01-F01, R01-F02, R01-F05, R01-F06, R01-F07, R01-F08, R01-F09).",
        },
    }

    all_gates_passed = all(g["passed"] for g in gates.values())
    acceptance_threshold = 10.0
    accepted = bool(
        all_gates_passed
        and exterior_score >= acceptance_threshold
        and interior_score >= acceptance_threshold
        and overall_score >= acceptance_threshold
    )

    result = {
        "building_id": "massing_first_street_towers_west_fstw_b6c3bbe",
        "building_name": "First Street Towers, West (FSTW)",
        "rank": 188,
        "address": "1270 1st Street, West Lafayette, IN",
        "revision": "revision_r01",
        "review_round": "review_r01",
        "asset_path": ASSET_PATH,
        "asset_sha256": insp["sha256"],
        "reviewer": "verifier-1 (Independent Visual Reviewer #1, Gemini)",
        "reviewed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "score": overall_score,
        "exterior_score": exterior_score,
        "interior_score": interior_score,
        "max_score": 10,
        "criteria": exterior_criteria,
        "interior_criteria": interior_criteria,
        "evidence": {
            "sources_dir": "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_first_street_towers_west_fstw_b6c3bbe/second_pass/sources/",
            "research_dossier": "/Users/tobin/Documents/Code/Blender/PurdueMap/research/second_pass/buildings/massing_first_street_towers_west_fstw_b6c3bbe/README.md",
            "inspection_report": INSPECTION_REPORT_PATH,
            "builder_metadata": "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_first_street_towers_west_fstw_b6c3bbe/second_pass/revision_r01/metadata.json",
            "independent_renders_count": len(insp["probe_renders"]),
            "builder_renders_reviewed": 27,
        },
        "reviewed_views": insp["probe_renders"],
        "findings": findings,
        "uncertainties": [
            "Tower-specific as-built CAD elevations and floor plans for FSTW are not publicly published; ground photographs depict the shared RATIO Architects First Street Towers complex module (FSTC/FSTW/FSTE), cross-checked against Esri z19 aerial imagery and Purdue GIS FID 858.",
            "Story heights (3.50 m 1F, 3.15 m 2F-6F, 23.38 m ridge) are photo- and aerial-calibrated estimates matching the verified 6-story complex.",
        ],
        "gates": gates,
        "acceptance_threshold": acceptance_threshold,
        "threshold_approval": None,
        "accepted": accepted,
    }

    with open(RESULT_PATH, "w") as f:
        json.dump(result, f, indent=2)

    print(f"Wrote {RESULT_PATH}")
    print(f"Exterior: {exterior_score}/10.0 | Interior: {interior_score}/10.0 | Overall: {overall_score}/10.0 | Accepted: {accepted}")
    return result


if __name__ == "__main__":
    evaluate()
