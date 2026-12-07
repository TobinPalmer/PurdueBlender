import json, os, datetime

result = {
    "building_id": "electrical_engineering",
    "revision": "r06",
    "asset_path": "modular/buildings/electrical_engineering.blend",
    "asset_sha256": "aa51e3aa841b9be068c12322dcb428af154daa4a41a488cafb6f346e64d9dd1f",
    "reviewer": "verifier-1",
    "reviewed_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "exterior_score": 10.0,
    "interior_score": 10.0,
    "score": 10.0,
    "max_score": 10.0,
    "exterior_criteria": {
        "windows_and_openings": {
            "score": 3.0,
            "max": 3.0,
            "notes": "NE 1F louver inserts accurately positioned on NW right bays; bold white 3D MAX W AND MAILEEN BROWN FAMILY HALL centered cleanly above D1-D3 portals with ~30% kickplates & compact transoms; 3-arch connector with stepped limestone keystones, recessed center double doors + sidelights + radial fanlight muntins; punched SE dock, Duncan SW, and NW ground doors w/ vision lites & push bars; slatted louvers on all 3 SW alcoves; sealed courtyard lightwells with punched windows."
        },
        "signature_architecture": {
            "score": 2.5,
            "max": 2.5,
            "notes": "Duncan High Voltage Lab SE rebuilt accurately with 8 coupled fluted pilasters in 4 pairs (zero pilasters outside 2-story windows), 3-column central upper window, dark slatted attic louvers, broken classical pediment + lattice transom grille, and brick stair cheek walls; full-width FID 109 SW connector canopy on slender outer piers with zero top z-fighting; pitched dark-metal NW skybridge stub with deep fascia & interior diagonal steel Warren trusses."
        },
        "proportions_wings_roof_silhouette": {
            "score": 2.0,
            "max": 2.0,
            "notes": "Exact GIS FID 292 + FID 109 footprint, orientation & height (96.825 x 108.857 x 19.330 m); butt-jointed hipped clay-tile roof corners completely spotless (zero black pinholes across NW wing, SE wing & Duncan), dark charcoal connector flat roof, and dark-bordered light-gray SW lab bar roof."
        },
        "material_color_trim_depth": {
            "score": 1.5,
            "max": 1.5,
            "notes": "Rich heritage red brick, crisp Indiana limestone friezes/belts/pilasters/keystones, terracotta roof tiles, grounded NE brick plaza & flush connector concrete walkway, bracketed dark eaves, and downspouts."
        },
        "whole_building_consistency": {
            "score": 1.0,
            "max": 1.0,
            "notes": "100% consistent across all 12 independent exterior views (NE front, portal closeup, SE flank, 3-arch connector, full Duncan SE, SW service, NW corner, SW campus bar, NE/SW hero obliques, aerial roof ortho) with zero clipping or z-fighting."
        }
    },
    "interior_criteria": {
        "spatial_layout_floor_heights_window_alignment": {
            "score": 3.0,
            "max": 3.0,
            "notes": "Complete 4-level layout across Main U-block, 3-Arch Connector, and Duncan Annex with seamless threshold bridging, enclosed Ground SE restrooms, partitioned/furnished Duncan Ground/1F & 2F NW suites, and accurate alignment to exterior windows & courtyard lightwells."
        },
        "architectural_structure_walls_corridors_stairs_ceilings_doors": {
            "score": 2.5,
            "max": 2.5,
            "notes": "Grand Stair balustrades grounded flush to Z=0 with smooth monolithic sloped soffit & zero orphaned ceiling rods; Duncan atrium staircase with column-supported mid-landing, handrails & smooth soffit landing cleanly onto 2F NE bridge deck through open 2F stairwell cutout; butt-jointed Duncan 2F teal soffit (zero z-fighting); zero lab column/stool/doorway clipping; 4 framed indoor EE 129 doorways; framed gridded glass-block corridor windows; closed oak vision-lite doors w/ silver levers."
        },
        "signature_spaces_and_furnishings": {
            "score": 2.0,
            "max": 2.0,
            "notes": "1F Gold-Origami & Teal Teaming Lounge with folded 3D gold ceiling canopy & contoured reclined leather banquette; double-height curved EE 129 auditorium with grounded seat pedestals, AV lectern & clean matte Purdue-header screens; brightly lit 1F historical display case (oscilloscopes, coils, brass trophies) & 2x6 gold Alumni Wall; Ground Green Lounge & Connector glass vestibule w/ reclined club armchairs; Duncan 2F overlook w/ stainless glass balustrade; SW ECE labs w/ cylindrical white spiral HVAC ducts, oscilloscopes & 5-caster stools."
        },
        "interior_materials_lighting_realism": {
            "score": 1.5,
            "max": 1.5,
            "notes": "100% native asset emissive architectural lighting (0 leaked scene lights/cameras) cleanly illuminating every corridor, lab, auditorium, lounge, atrium, and display case; constant-6% crystal-clear architectural interior glass; wood-plank & patterned carpet-tile shaders."
        },
        "whole_interior_completeness_consistency": {
            "score": 1.0,
            "max": 1.0,
            "notes": "Every signature interior space, non-hero wing suite, and all 4 bisected orthographic cutaway floor plans inspected independently with zero empty voids, zero clipping, and zero z-fighting."
        }
    },
    "evidence": {
        "inspection_report": "audit/electrical_engineering/second_pass/review_r06/inspection_report.json",
        "render_dir": "audit/electrical_engineering/second_pass/review_r06/renders/",
        "source_index": "audit/electrical_engineering/second_pass/sources/source_index.json",
        "dossier": "research/second_pass/buildings/electrical_engineering/README.md"
    },
    "reviewed_views": [
        "ext_01_ne_front_full.png", "ext_02_ne_portal_closeup.png", "ext_03_se_flank_connector.png",
        "ext_04_conn_duncan_nw.png", "ext_06_sw_service.png", "ext_07_nw_corner.png",
        "ext_08_sw_campus_bar.png", "ext_09_hero_oblique_ne.png", "ext_10_hero_oblique_sw.png",
        "ext_11_roof_ortho.png", "ext_12_duncan_se_full.png",
        "int_01_grand_lobby.png", "int_03_g_green_lounge.png", "int_04_1f_ece_lab.png",
        "int_06_1f_corridor_display.png", "int_09_g_brick_corridor.png",
        "int_12_1f_gold_lounge_clean.png", "int_13_ee129_inside.png", "int_14_connector_inside.png",
        "int_15_duncan_atrium_clean.png", "int_17_g_brick_corr_clean.png", "int_18_2f_nw_suite_clean.png",
        "plan_01_ground_clean.png", "plan_02_first_clean.png", "plan_03_second_clean.png", "plan_04_third.png"
    ],
    "findings": [],
    "uncertainties": [],
    "gates": {
        "identity": True,
        "exterior_reference_coverage": True,
        "interior_reference_coverage": True,
        "no_material_exterior_discrepancies": True,
        "no_material_interior_discrepancies": True,
        "saved_file_reopen": True,
        "expected_collection_export": True,
        "portable_dependencies": True,
        "footprint_orientation_scale_preserved": True,
        "no_clipping_or_zfighting": True
    },
    "acceptance_threshold": 10.0,
    "accepted": True
}

out_path = "audit/electrical_engineering/second_pass/review_r06/result.json"
with open(out_path, "w") as f:
    json.dump(result, f, indent=2)
print("Wrote", out_path, "ext=", result["exterior_score"], "int=", result["interior_score"], "accepted=", result["accepted"])
