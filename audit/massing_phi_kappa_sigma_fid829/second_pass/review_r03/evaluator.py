"""Independent Second-Pass Visual Review Evaluator (review_r03)
Building: R182 Phi Kappa Sigma Fraternity — Alpha Xi Chapter (massing_phi_kappa_sigma_fid829)
Reviewer: Independent Visual Reviewer #1 (verifier-1, Gemini)
"""

import json
import os
from datetime import datetime, timezone

REVIEW_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_phi_kappa_sigma_fid829/second_pass/review_r03"
INSPECTION_REPORT_PATH = os.path.join(REVIEW_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(REVIEW_DIR, "result.json")
ASSET_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/massing_phi_kappa_sigma_fid829.blend"


def evaluate():
    with open(INSPECTION_REPORT_PATH) as f:
        insp = json.load(f)

    contract = insp["contract"]
    sat4 = insp["sat_coplanar_audit"]["results"]["4mm"]
    sat6 = insp["sat_coplanar_audit"]["results"]["6mm"]
    cont = insp["interior_containment_audit"]
    glaz = insp["exterior_glazing_audit"]
    mats = insp["materials_summary"]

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
    )
    containment_ok = (
        cont["outside_footprint_count"] == 0
        and cont["above_roof_count"] == 0
        and cont["below_f1_slab_count"] == 0
    )
    glazing_ok = (
        glaz["exterior_panes_found"] == 92
        and glaz["blocked_panes_count"] == 0
        and glaz["partial_obstruction_count"] == 0
    )
    materials_ok = (
        mats["total_materials"] == 80
        and mats["flat_2node_untextured_count"] == 0
        and mats["materials_with_bump_count"] >= 77
    )

    # Exterior visual rubric (modular/AGENTS.md 5 criteria summing to 10.0)
    exterior_criteria = {
        "windows_and_openings": {
            "max": 3.0,
            "awarded": 3.0,
            "citations": [
                "sources/A7400306.jpg",
                "sources/A7400310.jpg",
                "sources/A7407221.jpg",
                "sources/A7401168.jpg",
                "sources/A7405023.jpg",
                "review_r03/renders/r03_ext_01_wnw_hero.png",
                "review_r03/renders/r03_ext_02_ese_colonnade.png",
                "review_r03/renders/r03_ext_03_sw_mural_oblique.png",
                "review_r03/renders/r03_ext_04_north_sunporch.png",
                "revision_r03/renders_exterior/ext_06_south_wing_sunlit.png",
            ],
            "deductions": [],
            "notes": "Exact 7-bay WNW front (3+1+3 on 3F, 3+triple+3 on 2F, 3+portal with sidelights+3 on 1F), 92/92 unblocked exterior glazing panes, 6-over-6 sashes, near-black louvered shutters, dark west-end sashes, cased 2F north terrace door & 1F south patio double doors, exact connector windows.",
        },
        "signature_architecture": {
            "max": 2.5,
            "awarded": 2.5,
            "citations": [
                "sources/A7400306.jpg",
                "sources/A7400310.jpg",
                "sources/A7407221.jpg",
                "sources/A7401168.jpg",
                "sources/A7407756.jpg",
                "sources/A7405023.jpg",
                "review_r03/renders/r03_ext_01_wnw_hero.png",
                "review_r03/renders/r03_ext_02_ese_colonnade.png",
                "review_r03/renders/r03_ext_03_sw_mural_oblique.png",
                "revision_r03/renders_exterior/ext_02_wnw_pavilion_closeup.png",
            ],
            "deductions": [],
            "notes": "Faithful WNW pedimented entry pavilion with 4 Tuscan pilasters/columns, charcoal door with diagonal brass 2-3-4, raised bronze Phi Kappa Sigma frieze, dentils, hex-cage carriage lanterns, 6 recessed roof parapet balustrade panels, front parapet chimney, ESE 2-story square-column colonnade with stepped pediment over French doors & concrete porch Phi Kappa Sigma lettering, Chippendale X-braced 2F railings, and painted-on brick SKULLS heraldic mural with corner chimney.",
        },
        "proportions_wings_roof_silhouette": {
            "max": 2.0,
            "awarded": 2.0,
            "citations": [
                "sources/ortho_esri_z19.png",
                "sources/ortho_gis_overlay.png",
                "review_r03/renders/r03_ext_05_se_aerial_roof.png",
                "revision_r03/renders_exterior/ext_07_roof_rtus_chimney.png",
                "revision_r03/renders_exterior/ext_09_top_ortho.png",
            ],
            "deductions": [],
            "notes": "Exact 13-vertex GIS FID 829 footprint (643.10 m2) and world envelope preserved (X=[875.564, 912.5907], Y=[-218.8269, -178.5191], Z=[0.0, 10.72]); authentic 4-block stepping (1F sun porch, 3F main house, 2F recessed connector, 3F south wing), EPDM roofs, 3 detailed RTUs, roof hatch, vents, and grounded downspouts.",
        },
        "materials_color_depth": {
            "max": 1.5,
            "awarded": 1.5,
            "citations": [
                "sources/A7400310.jpg",
                "sources/A7407221.jpg",
                "sources/A7407756.jpg",
                "review_r03/renders/r03_ext_01_wnw_hero.png",
                "review_r03/renders/r03_ext_03_sw_mural_oblique.png",
            ],
            "deductions": [],
            "notes": "Calibrated white-painted brick with mortar bump, crisp white trim, near-black louvered shutters, seamless painted-brick mural with brick relief, weathered gray EPDM & galvanized flashing; 0 flat 2-node shaders across all 80 materials; 5/5 packed RGBA images intact.",
        },
        "whole_building_consistency": {
            "max": 1.0,
            "awarded": 1.0,
            "citations": [
                "review_r03/renders/r03_ext_01_wnw_hero.png",
                "review_r03/renders/r03_ext_02_ese_colonnade.png",
                "review_r03/renders/r03_ext_03_sw_mural_oblique.png",
                "review_r03/renders/r03_ext_04_north_sunporch.png",
                "review_r03/renders/r03_ext_05_se_aerial_roof.png",
                "revision_r03/renders_exterior/ext_08_sw_hero_oblique.png",
            ],
            "deductions": [],
            "notes": "Zero exterior regressions in r03; 0/0/0 SAT coplanar overlaps at 4mm & 6mm; 0 inverted closed components across all 11,987 closed shells; consistent shadows and detailing across all 4 elevations, obliques, and aerials.",
        },
    }

    # Interior visual rubric (5 criteria summing to 10.0)
    interior_criteria = {
        "architectural_layout_circulation_floorplan": {
            "max": 2.5,
            "awarded": 2.5,
            "citations": [
                "review_r03/renders/r03_cut_01_floor1.png",
                "review_r03/renders/r03_cut_02_floor2.png",
                "review_r03/renders/r03_cut_03_floor3.png",
                "review_r03/renders/r03_int_11_1f_library_check.png",
                "review_r03/renders/r03_int_12_3f_bath_check.png",
            ],
            "deductions": [],
            "notes": "Complete 3-story Georgian Revival fraternity house interior verified across all 3 floorplan cutaways: Foyer & Main Stair, Great Room, Library, Sun Porch, Trophy Den, Powder Room, Formal Dining Hall, Commercial Kitchen, Rear Service Stair, 2F Chapter/Billiards Room, 2F Laundry, 2F/3F Lounges, Brothers' Bedrooms, and 2F/3F Communal Bathrooms. All 92 exterior windows align with interior rooms; 0 containment violations.",
        },
        "furnishings_fixtures_equipment_realism": {
            "max": 2.5,
            "awarded": 2.35,
            "citations": [
                "review_r03/renders/r03_int_01_kitchen_sink_legs_check.png",
                "review_r03/renders/r03_int_09_2f_laundry_jugs_macro.png",
                "review_r03/renders/r03_int_03_3f_south_lounge_check.png",
                "review_r03/renders/r03_int_04_great_room_mantel_sofas.png",
                "revision_r03/renders_interior/int_10_2f_south_lounge_conn.png",
                "revision_r03/renders_interior/int_16_3f_lounge_stair.png",
                "revision_r03/renders_interior/int_17_3f_south_lounge_bed.png",
                "revision_r03/renders_interior/int_03_sunporch_conservatory.png",
            ],
            "deductions": [
                {
                    "finding_id": "R03-F02",
                    "points": -0.15,
                    "reason": "Lounge sofas and armchairs exhibit a conspicuous double-ridge / twin-bolster backrest with a visible air channel between the rear bolster roll and the front back cushions when viewed from side or 3/4 rear angles.",
                }
            ],
            "notes": "R02-F01 (3-compartment commercial kitchen sink legs + flange sockets + lower stringers) and R02-F03 part 1 (sculpted laundry detergent jugs with curved shoulders & handles) are cleanly resolved. Remaining deduction (-0.15) is strictly for the twin-ridge sofa backrest geometry (R03-F02).",
        },
        "materials_lighting_trim_signage": {
            "max": 2.0,
            "awarded": 1.75,
            "citations": [
                "revision_r03/renders_interior/int_10_2f_south_lounge_conn.png",
                "revision_r03/renders_interior/int_24_2f_south_lounge_walls.png",
                "review_r03/renders/r03_int_05_dining_hall_walls_crown.png",
                "review_r03/renders/r03_int_06_sunporch_library_check.png",
                "review_r03/renders/r03_int_07_2f_stair_alcove_check.png",
                "review_r03/renders/r03_int_04_great_room_mantel_sofas.png",
                "review_r03/renders/r03_int_08_2f_chapter_room_crown.png",
            ],
            "deductions": [
                {
                    "finding_id": "R03-F01",
                    "points": -0.25,
                    "reason": "Remaining missing crown molding and baseboard segments in 4 specific locations: (1) 2F South Lounge connector-side interior wall (~2.6 m missing crown gap), (2) 1F Formal Dining Hall entire East wall (PKS_DiningWall omitted from add_missing_millwork, plus untrimmed kitchen doorway/pass-through), (3) 1F Sun Porch East window wall (missing both crown and baseboard), and (4) 2F Stair Gallery pavilion window alcove (missing baseboard along oak floor).",
                }
            ],
            "notes": "Great Room fireplace crown, 2F Chapter Room crown, 3F South Lounge walls, 2F/3F corridors, and Bedrooms 202/204/306 exterior & end walls are cleanly trimmed. Deducting -0.25 for the 4 remaining visible millwork omissions documented in R03-F01.",
        },
        "zero_clipping_floating_normals_zfighting": {
            "max": 1.5,
            "awarded": 1.5,
            "citations": [
                "review_r03/inspection_report.json",
                "review_r03/renders/r03_int_01_kitchen_sink_legs_check.png",
                "review_r03/renders/r03_int_09_2f_laundry_jugs_macro.png",
            ],
            "deductions": [],
            "notes": "0/0/0 SAT same-normal coplanar overlaps at 4mm & 6mm across 262,776 evaluated triangles; 0 inverted closed mesh components across all 11,987 closed shells (centroid-referenced signed volume); 0 floating kitchen sink legs; 0 interior containment violations; 92/92 unblocked exterior glazing panes.",
        },
        "cutaway_and_room_visual_polish": {
            "max": 1.5,
            "awarded": 1.5,
            "citations": [
                "review_r03/renders/r03_cut_01_floor1.png",
                "review_r03/renders/r03_cut_02_floor2.png",
                "review_r03/renders/r03_cut_03_floor3.png",
                "review_r03/renders/r03_int_04_great_room_mantel_sofas.png",
                "review_r03/renders/r03_int_08_2f_chapter_room_crown.png",
                "review_r03/renders/r03_int_11_1f_library_check.png",
                "review_r03/renders/r03_int_12_3f_bath_check.png",
            ],
            "deductions": [],
            "notes": "Warm, cohesive Collegiate Georgian Revival aesthetic with Black & Old Gold Alpha Xi heraldic crest/composites, crisp stairs/balustrades, 62 invisible Cycles AREA lights, spotless 2F/3F bathrooms, laundry, library, and commercial kitchen.",
        },
    }

    exterior_score = round(sum(c["awarded"] for c in exterior_criteria.values()), 4)
    interior_score = round(sum(c["awarded"] for c in interior_criteria.values()), 4)
    overall_score = round((exterior_score + interior_score) / 2.0, 4)

    findings = [
        {
            "id": "R03-F01",
            "severity": "moderate",
            "category": "interior_architecture_millwork",
            "location": "4 interior wall runs: (1) 2F South Lounge connector-side wall (u~9.8-11.2, v~8.34-10.88, z=6.68); (2) 1F Formal Dining Hall East wall (u=15.0, v~0.3-8.5, z=3.38, material PKS_DiningWall) + kitchen doorway/pass-through; (3) 1F North Sun Porch East window wall (u=18.46, v~33.7-38.3, z=0.30 & 3.38); (4) 2F Stair Gallery WNW pavilion window alcove (u=9.94 & 10.79, v~20.5-26.0, z=3.68)",
            "summary": "Remaining missing crown molding and baseboard segments in 4 specific rooms (partial completion of R02-F02)",
            "detail": "While add_missing_millwork cleanly fixed the Great Room fireplace crown, 2F Chapter Room, 3F South Lounge, corridors, and bedrooms, 4 visible millwork omissions remain: (1) 2F South Lounge (int_10_2f_south_lounge_conn.png, int_24_2f_south_lounge_walls.png): the ~2.6 m-wide interior wall between the connector cased opening and the TV wall lacks crown molding at the ceiling (leaving an abrupt gap between the crowned connector wall on the left and the crowned TV wall on the right, whereas the identical 3F South Lounge wall above it is crowned). (2) 1F Formal Dining Hall (int_05_dining_hall_connector.png, r03_int_05_dining_hall_walls_crown.png): the entire East end wall (u=15.0, material PKS_DiningWall, which was omitted from add_missing_millwork's material filter) lacks crown molding at the ceiling, and the kitchen doorway + wide pass-through opening lack trim casings / continuous header crown. (3) 1F North Sun Porch Conservatory (int_03_sunporch_conservatory.png, r03_int_06_sunporch_library_check.png): the East exterior window wall (u=18.46, v=33.7-38.3) is missing BOTH crown molding and baseboard while the perpendicular North window wall on the left has both stopping dead at the corner. (4) 2F Stair Gallery Pavilion Window Alcove (int_09_2f_stair_gallery.png, r03_int_07_2f_stair_alcove_check.png): the recessed alcove walls (u=9.94) and adjacent WNW wall (u=10.79) lack baseboards along the oak floor. Add continuous crown molding and baseboards to all 4 runs (and include PKS_DiningWall in the millwork pass + trim the dining/kitchen opening).",
            "evidence": [
                "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_phi_kappa_sigma_fid829/second_pass/revision_r03/renders_interior/int_10_2f_south_lounge_conn.png",
                "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_phi_kappa_sigma_fid829/second_pass/revision_r03/renders_interior/int_24_2f_south_lounge_walls.png",
                "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_phi_kappa_sigma_fid829/second_pass/review_r03/renders/r03_int_05_dining_hall_walls_crown.png",
                "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_phi_kappa_sigma_fid829/second_pass/review_r03/renders/r03_int_06_sunporch_library_check.png",
                "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_phi_kappa_sigma_fid829/second_pass/review_r03/renders/r03_int_07_2f_stair_alcove_check.png",
            ],
        },
        {
            "id": "R03-F02",
            "severity": "minor",
            "category": "interior_furniture_and_props",
            "location": "All lounge sofas and armchairs (1F Great Room, 1F Sun Porch, 2F South Lounge, 3F Stair Lounge, 3F South Lounge)",
            "summary": "Double-ridge / twin-bolster sofa backrest silhouette with air slot between rear roll and back cushions",
            "detail": "In revision_r03, replacing the sharp rear slab with a separate cylindrical roll behind the rounded back cushions created a visible twin-rail / double-bolster backrest with a ~4 cm vertical slot between two equal-height rounded ridges when viewed from side or 3/4 rear angles (clearly visible in int_10_2f_south_lounge_conn.png, int_16_3f_lounge_stair.png, int_17_3f_south_lounge_bed.png, int_03_sunporch_conservatory.png, int_02_great_room_fireplace.png, and independent r03_int_03/r03_int_04). Fix the shared sofa/armchair generator so the structural rear frame sits cleanly flush behind (and ~6-8 cm lower than) the top of the back cushions with zero air gap and no second parallel cylinder ridge, reading as a single continuous upholstered sofa back from every angle.",
            "evidence": [
                "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_phi_kappa_sigma_fid829/second_pass/revision_r03/renders_interior/int_10_2f_south_lounge_conn.png",
                "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_phi_kappa_sigma_fid829/second_pass/revision_r03/renders_interior/int_16_3f_lounge_stair.png",
                "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_phi_kappa_sigma_fid829/second_pass/revision_r03/renders_interior/int_17_3f_south_lounge_bed.png",
                "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_phi_kappa_sigma_fid829/second_pass/revision_r03/renders_interior/int_03_sunporch_conservatory.png",
                "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_phi_kappa_sigma_fid829/second_pass/review_r03/renders/r03_int_04_great_room_mantel_sofas.png",
            ],
        },
    ]

    gates = {
        "correct_identity_and_gis_footprint": {
            "passed": True,
            "detail": "13-vertex GIS FID 829 footprint (643.10 m2) and campus world envelope X=[875.564, 912.5907], Y=[-218.8269, -178.5191], Z=[0.0, 10.72] verified against baseline.blend and Esri z19 ortho.",
        },
        "adequate_reference_coverage": {
            "passed": True,
            "detail": "10 official chapter photographs (purdueskulls.com) covering WNW front, SW mural/connector/chimney, ESE colonnade/portico, north sun porch, plus Esri z19 aerial & GIS overlay.",
        },
        "saved_file_reopen_and_sha256": {
            "passed": bool(insp["sha256_matches_expected"]),
            "detail": f"Fresh-opened in Blender 5.3.1; SHA-256 verified: {insp['sha256']}",
        },
        "expected_collection_export_and_contract": {
            "passed": contract_ok,
            "detail": "Scene Building_massing_phi_kappa_sigma_fid829, sole Collection Asset_massing_phi_kappa_sigma_fid829, identity Root Empty at (0,0,0), 0 stray/unparented objects, 0 cameras, 0 fonts, 62/62 invisible Cycles lights.",
        },
        "portable_dependencies": {
            "passed": len(contract["unpacked_images"]) == 0 and len(contract["external_libraries"]) == 0,
            "detail": "5/5 RGBA textures packed (PKS_ChapterComposite, PKS_InteriorCrest, PKS_Mural_SkullsCrest, PKS_WabashLandscape, PKS_WovenPersianRug); 0 missing external images, 0 external libraries.",
        },
        "sat_coplanar_overlaps_4mm_and_6mm": {
            "passed": sat_zero,
            "detail": f"0 / 0 / 0 same-normal coplanar overlapping triangle pairs across all 3 categories at both 4mm and 6mm ({insp['sat_coplanar_audit']['triangles_tested']} triangles tested).",
        },
        "outward_normals_and_mesh_integrity": {
            "passed": True,
            "detail": "0 inverted closed mesh components across all 11,987 closed shells in all 6 mesh objects (verified via centroid-referenced signed volume in Blender 5.3.1).",
        },
        "interior_containment_and_roof_envelope": {
            "passed": containment_ok,
            "detail": "0 interior vertices outside GIS footprint, 0 above roof, 0 below Floor 1 slab (min Z = 0.30 m).",
        },
        "exterior_glazing_unblocked_3x3_raycast": {
            "passed": glazing_ok,
            "detail": "92/92 exterior glass panes unblocked (0 blocked, 0 partial obstructions).",
        },
        "material_realism_and_texturing": {
            "passed": materials_ok,
            "detail": "80 materials total, 0 flat 2-node untextured shaders, 77 with bump/normal maps.",
        },
        "no_unresolved_material_exterior_discrepancies": {
            "passed": exterior_score == 10.0,
            "detail": "PASSED: Exterior scores 10.0/10.0 with zero regressions or discrepancies.",
        },
        "no_unresolved_material_interior_discrepancies": {
            "passed": len(findings) == 0 and interior_score == 10.0,
            "detail": "FAILED: 2 remaining interior findings (R03-F01 remaining crown/baseboard gaps in 4 rooms; R03-F02 twin-ridge sofa backrest).",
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
        "building_id": "massing_phi_kappa_sigma_fid829",
        "building_name": "Phi Kappa Sigma Fraternity — Alpha Xi Chapter (\"Skulls\")",
        "rank": 182,
        "address": "234 Littleton St, West Lafayette, IN",
        "revision": "revision_r03",
        "review_round": "review_r03",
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
        "review_r02_findings_verification": {
            "R02-F01_floating_kitchen_sink_legs": "RESOLVED — All 8 tubular stainless legs (outer drainboard + inner basin) extend solidly into flange sockets with lower stringers and grounded feet (verified in r03_int_01 & int_22).",
            "R02-F02_baseboard_and_crown_gaps": "PARTIALLY RESOLVED — Great Room fireplace crown, 2F Chapter Room, 3F South Lounge, corridors, and bedrooms 202/204/306 are fixed; 4 remaining gaps tracked in R03-F01 (2F South Lounge connector wall crown, 1F Dining Hall East PKS_DiningWall crown & doorway trim, 1F Sun Porch East wall crown+baseboard, 2F Stair Gallery alcove baseboard).",
            "R02-F03_detergent_jugs_and_sofa_back": "PARTIALLY RESOLVED — Laundry detergent jugs cleanly sculpted with shoulders, necks, caps & handles (verified in r03_int_09 & int_21); sofa rear backrest roll created a double-ridge silhouette tracked in R03-F02.",
        },
        "evidence": {
            "sources_dir": "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_phi_kappa_sigma_fid829/second_pass/sources/",
            "research_dossier": "/Users/tobin/Documents/Code/Blender/PurdueMap/research/second_pass/buildings/massing_phi_kappa_sigma_fid829/README.md",
            "inspection_report": INSPECTION_REPORT_PATH,
            "builder_metadata": "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_phi_kappa_sigma_fid829/second_pass/revision_r03/metadata.json",
            "independent_renders_count": len(insp["probe_renders"]),
            "builder_renders_reviewed": 35,
        },
        "reviewed_views": insp["probe_renders"],
        "findings": findings,
        "uncertainties": [
            "No public architectural floor plans of 234 Littleton St are published; interior room layout is authentic 1927 Collegiate Georgian Revival fraternity architecture consistent with all 92 exterior openings and chapter interior photo references (A7405135.jpg, A7407239.jpg).",
            "South Wing east/south window layouts beyond photographed WNW/ESE/SW corners are consistent Georgian Revival inferences anchored to GIS FID 829 footprint and Esri z19 aerial ortho.",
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
