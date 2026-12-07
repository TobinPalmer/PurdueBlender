import json, os, datetime

result = {
    "building_id": "class_of_1950",
    "revision": "r03",
    "asset_path": "modular/buildings/class_of_1950.blend",
    "asset_sha256": "fb4b3b07e037d2797eb3ae1ee4d5e8e0f109f1b9bcf1a291758188c7a1d7edb0",
    "reviewer": "verifier-1",
    "reviewed_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "exterior_score": 9.55,
    "interior_score": 9.05,
    "score": 9.05,
    "max_score": 10.0,
    "exterior_criteria": {
        "windows_and_openings": {
            "score": 3.00,
            "max": 3.0,
            "notes": "Exact 7 curved South bays (1+4+4+4+4+4+1 dark-bronze glazing) revealing Level 2 concourse & statue inside; recessed SW/SE triple-door bronze entrances with gold lettering & EXIT signs; punched 2-story East/West stairwell windows; recessed East/West/NW side exits; 3 punched NE clerestories."
        },
        "signature_architecture": {
            "score": 2.20,
            "max": 2.5,
            "notes": "8 full-height cylindrical brick columns w/ limestone plinths & capitals and carved 1992 SW cornerstone match references super well. Deduction (-0.30): circular limestone medallions in the curved South brick attic frieze are placed over the 7 window bay midpoints instead of directly centered above the 8 column axes as shown in both photos on slideshare_slide1.jpg."
        },
        "proportions_wings_roof_silhouette": {
            "score": 2.00,
            "max": 2.0,
            "notes": "Exact GIS FID 230 curved Memorial Mall footprint & 3DEP LiDAR 10.96 m peak (10.17 m main roof, 5.19 m stepped 1-story NW/NE corner wings); spotless white membrane roof w/ twin N-S expansion joints, 6 drains & roof hatch matching aerial_cl50_crop.png."
        },
        "material_color_trim_depth": {
            "score": 1.40,
            "max": 1.5,
            "notes": "Crisp mortar & limestone detailing; minor -0.10 because exterior brick renders pale salmon-pink compared to the warmer Purdue red-brown brick in slideshare_slide1.jpg & earchives_2690_sw_column_1992.jpg."
        },
        "whole_building_consistency": {
            "score": 0.95,
            "max": 1.0,
            "notes": "Consistent across all 8 independent exterior views; minor -0.05 for tiny dark corner sliver where NW 1-story parapet coping meets the tall West brick wall (ext_06_nw_oblique.png)."
        }
    },
    "interior_criteria": {
        "spatial_layout_floor_heights_window_alignment": {
            "score": 3.00,
            "max": 3.0,
            "notes": "Complete, faithful 2-level + stepped-auditorium layout per 2024 Road School plan (CL50 224 giant 14-tier auditorium, sweeping Level 2 curved glass concourse, Level 1 seminar rooms 121/125/129, restrooms, coatroom, Peirce connector, SW/SE switchback stairs, Rear Projection Booth)."
        },
        "architectural_structure_walls_corridors_stairs_ceilings_doors": {
            "score": 1.85,
            "max": 2.5,
            "notes": "Deductions (-0.65): (a) Level 1 red curved-corridor benches sit directly in front of / blocking the closed oak doors into seminar classrooms 121/125/129 (int_05_l1_corridor_plaques.png, plan_01_level1.png); (b) SW grand stairwell shows a pitch-black triangular geometry tear/coplanar artifact at the mid-landing junction and checkerboard floor-tile texture + subtle step ridges on the upper flight underside (int_08_sw_grand_stairwell.png)."
        },
        "signature_spaces_and_furnishings": {
            "score": 1.75,
            "max": 2.0,
            "notes": "Photorealistic CL50 224 auditorium (50-ft chalkboard, dual screens, walnut desks, burgundy seats, oak baffles, 3-window projection booth), sweeping L2 concourse w/ parallel radial LEDs & red benches, bronze Donors Wall, tiled restrooms, and clean seminar 125. Deductions (-0.25): Level 1 President Beering portrait is a crude 3-primitive icon (white oval + gray box + yellow tie); standing male student in 'The Way It Was' statue holds a protruding flat square brown box off his left arm (empty gesturing hands in slideshare_slide4.webp); boxy featureless projector block in projection booth (int_10_projection_booth.png)."
        },
        "interior_materials_lighting_realism": {
            "score": 1.50,
            "max": 1.5,
            "notes": "Super clean 100%-native emissive architectural lighting across every room, corridor, restroom, booth & 14-tier auditorium with 0 leaked lights or cameras."
        },
        "whole_interior_completeness_consistency": {
            "score": 0.95,
            "max": 1.0,
            "notes": "Outstanding architectural section & floor plans; minor -0.05 until bench door-blocking and stairwell soffit tear are resolved."
        }
    },
    "evidence": {
        "inspection_report": "audit/class_of_1950/second_pass/review_r03/inspection_report.json",
        "render_dir": "audit/class_of_1950/second_pass/review_r03/renders/",
        "source_index": "audit/class_of_1950/second_pass/sources/source_index.json",
        "dossier": "research/second_pass/buildings/class_of_1950/README.md"
    },
    "reviewed_views": [
        "ext_01_south_colonnade_sw.png", "ext_02_south_colonnade_se.png", "ext_03_south_full.png",
        "ext_04_sw_column_1992.png", "ext_05_ne_stepped_wings.png", "ext_06_nw_oblique.png",
        "ext_07_west_flank.png", "ext_08_roof_ortho.png",
        "int_01_auditorium_rear.png", "int_02_auditorium_stage.png", "int_03_l2_statue.png",
        "int_04_l2_concourse_benches.png", "int_05_l1_corridor_plaques.png", "int_06_l1_donors_closeup.png",
        "int_07_l1_seminar_125.png", "int_08_sw_grand_stairwell.png", "int_09_l1_restroom.png",
        "int_10_projection_booth.png",
        "plan_01_level1.png", "plan_02_level2.png", "section_ns_auditorium.png"
    ],
    "findings": [
        {"id": "EXT-1", "severity": "moderate", "scope": "exterior", "location": "Curved South attic frieze medallions (ext_01..03 vs slideshare_slide1.jpg)", "description": "Move the circular limestone medallions from the 7 bay midpoints directly onto the 8 cylindrical brick column axes as shown in both photos on slideshare_slide1.jpg."},
        {"id": "EXT-2", "severity": "minor", "scope": "exterior", "location": "Brick albedo & NW 1-story parapet coping corner (ext_01..07)", "description": "Deepen exterior brick albedo slightly to warm Purdue red-brown brick (currently pale salmon-pink), and seal the tiny dark vertical notch where the NW 1-story parapet coping meets the tall West brick wall (ext_06_nw_oblique.png)."},
        {"id": "INT-1", "severity": "material", "scope": "interior", "location": "Level 1 curved corridor benches (int_05_l1_corridor_plaques.png, plan_01_level1.png)", "description": "Red benches sit directly in front of / blocking the closed oak doors into seminar classrooms 121, 125, and 129. Reposition benches strictly onto solid wall piers clear of all doorways."},
        {"id": "INT-2", "severity": "material", "scope": "interior", "location": "SW/SE grand stairwell mid-landing & upper soffit (int_08_sw_grand_stairwell.png)", "description": "Eliminate the pitch-black triangular geometry tear/coplanar overlap at the mid-landing junction, and give the stair flight underside a clean monolithic smooth painted-concrete/plaster soffit (not checkerboard floor tile with step ridges)."},
        {"id": "INT-3", "severity": "minor", "scope": "interior", "location": "Beering portrait, L2 statue & projection booth (int_03, int_05, int_10)", "description": "Upgrade the Level 1 Beering portrait from the 3-primitive oval/box/tie icon to a refined oil-toned portrait/relief; remove the protruding flat square brown box off the standing male student's left arm in 'The Way It Was' (slideshare_slide4.webp shows empty gesturing hands); add lens/vent detail to the Rear Projection Booth projector box."}
    ],
    "uncertainties": [],
    "gates": {
        "identity": True,
        "exterior_reference_coverage": True,
        "interior_reference_coverage": True,
        "no_material_exterior_discrepancies": False,
        "no_material_interior_discrepancies": False,
        "saved_file_reopen": True,
        "expected_collection_export": True,
        "portable_dependencies": True,
        "footprint_orientation_scale_preserved": True,
        "no_clipping_or_zfighting": False
    },
    "acceptance_threshold": 10.0,
    "accepted": False
}

out_path = "audit/class_of_1950/second_pass/review_r03/result.json"
with open(out_path, "w") as f:
    json.dump(result, f, indent=2)
print("Wrote", out_path, "ext=", result["exterior_score"], "int=", result["interior_score"], "accepted=", result["accepted"])
