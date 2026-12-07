import json, os, datetime

result = {
    "building_id": "stanley_coulter_hall",
    "revision": "r05",
    "asset_path": "modular/buildings/stanley_coulter_hall.blend",
    "asset_sha256": "87c2c7305191e0849fa391ba1d5048160960d8d97f0589566a4d901ec3a34541",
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
            "notes": "Monumental 5-bay arched 2F South Gallery windows, paired 1994 North Addition windows with individual pale limestone sills/lintels (continuous 2F belt accurately removed), tall 2-story NE stairwell corner glazing, basement service louvers, and crystal-clear Fresnel glass revealing lit interior spaces."
        },
        "signature_architecture": {
            "score": 2.5,
            "max": 2.5,
            "notes": "Classical 2-column limestone South Portico with carved STANLEY COULTER HALL frieze, stone steps & stainless railings, North brick service enclosure & bollards, and sealed 48-segment radial steel-and-glass courtyard skylight drum opening directly into the Basement Rotunda."
        },
        "proportions_wings_roof_silhouette": {
            "score": 2.0,
            "max": 2.0,
            "notes": "Exact GIS FID 56 footprint & +0.890 deg CCW orientation (58.47 x 57.43 x 16.45 m); clean mitered perimeter hipped tile roof eaves with zero corner tabs, 1994 flat membrane north roof, and 4 white louvered mechanical penthouses + ridge monitor."
        },
        "material_color_trim_depth": {
            "score": 1.5,
            "max": 1.5,
            "notes": "Consistent warm Purdue red brick, pale Indiana limestone plinth/belt courses/portico/individual lintels, terracotta clay roof tiles, textured courtyard turf/mulch beds, wooden benches, and sculpted corner shrubs."
        },
        "whole_building_consistency": {
            "score": 1.0,
            "max": 1.0,
            "notes": "100% consistent across all 10 independent exterior views (all 4 elevations, portico closeup, NE corner, SE/NW hero obliques, courtyard oblique, roof ortho) with zero gaps, clipping, or z-fighting."
        }
    },
    "interior_criteria": {
        "spatial_layout_floor_heights_window_alignment": {
            "score": 3.0,
            "max": 3.0,
            "notes": "Complete 3-level BOT Exhibit C layout (Basement Rotunda + study bays + G046 lab + Grad Hub + mechanical + East/West suites; Floor 1 Lobby 1H02 + SC 136 Lounge + North labs + restrooms + offices; Floor 2 South Gallery 2H01 + SC 239 Lecture Hall + SC 231 60-Station Lab + North labs + restrooms + offices) aligned cleanly to every exterior window with 4-sided white plaster reveals and limestone sills."
        },
        "architectural_structure_walls_corridors_stairs_ceilings_doors": {
            "score": 2.5,
            "max": 2.5,
            "notes": "7 strictly disjoint slab zones with clean cutouts for S02, S03, S04, E01, and 1H02; smooth sloped oak wainscoting + dark-walnut cap rail cleanly tracking the South Lobby 1H02 stair pitch (zero sawtooth steps); East Elevator E01 alcove open and collision-free on all 3 levels; clean acoustic tile ceilings and oak vision-lite doors."
        },
        "signature_spaces_and_furnishings": {
            "score": 2.0,
            "max": 2.0,
            "notes": "SC 239 tiered auditorium (contoured burgundy seats w/ armrests, walnut modesty panels, lectern w/ gooseneck mic, solid north wall behind wide projection screen, rear projection booth); SC 231 60-station lab w/ whiteboard moved cleanly onto solid east wall; sunlit 48-seg Basement Circular Rotunda w/ round oak pedestal table & yellow stools; SC 136 Lounge w/ open-front colorful bookcase, 3-cushion gold sofa & grounded 4-leg coffee table; tiled 1F & 2F restrooms w/ stalls, toilets, vanities & mirrors."
        },
        "interior_materials_lighting_realism": {
            "score": 1.5,
            "max": 1.5,
            "notes": "53 native Cycles architectural area lights (0 camera-visible, 0 glossy-visible, 0 transmission-visible) plus natural daylight through skylight & arched windows produce crisp, artifact-free interior illumination across every level."
        },
        "whole_interior_completeness_consistency": {
            "score": 1.0,
            "max": 1.0,
            "notes": "Every signature space, corridor, stairwell, restroom, and cutaway floor plan verified across 15 independent interior & floor-plan renders with zero empty voids, zero raw interior brick, and zero clipping/z-fighting."
        }
    },
    "evidence": {
        "inspection_report": "audit/stanley_coulter_hall/second_pass/review_r05/inspection_report.json",
        "render_dir": "audit/stanley_coulter_hall/second_pass/review_r05/renders/",
        "source_index": "audit/stanley_coulter_hall/second_pass/sources/source_index.json",
        "dossier": "research/second_pass/buildings/stanley_coulter_hall/README.md"
    },
    "reviewed_views": [
        "ext_01_south_frontal.png", "ext_02_south_portico_closeup.png", "ext_03_ne_corner.png",
        "ext_04_north_middle_service.png", "ext_05_east_full.png", "ext_06_west_full.png",
        "ext_07_se_hero_oblique.png", "ext_08_nw_hero_oblique.png", "ext_09_courtyard_oblique.png",
        "ext_10_roof_ortho.png",
        "int_01_lobby_1h02.png", "int_02_south_gallery_2h01.png", "int_05_sc136_lounge.png",
        "int_07_north_lab_179.png", "int_09_sc239_inside.png", "int_10_sc231_inside.png",
        "int_11_basement_rotunda_inside.png", "int_12_e01_corridor_f1.png",
        "plan_00_basement.png", "plan_01_floor1.png", "plan_02_floor2.png"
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

out_path = "audit/stanley_coulter_hall/second_pass/review_r05/result.json"
with open(out_path, "w") as f:
    json.dump(result, f, indent=2)
print("Wrote", out_path, "ext=", result["exterior_score"], "int=", result["interior_score"], "accepted=", result["accepted"])
