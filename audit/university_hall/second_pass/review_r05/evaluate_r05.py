import json, os, datetime

result = {
    "building_id": "university_hall",
    "revision": "r05",
    "asset_path": "modular/buildings/university_hall.blend",
    "asset_sha256": "28655f4ea92146be166e51190e5fcf3c313721d1531bfd079f4aabdb8180a22a",
    "reviewer": "verifier-1",
    "reviewed_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "exterior_score": 9.85,
    "interior_score": 9.20,
    "score": 9.20,
    "max_score": 10.0,
    "exterior_criteria": {
        "windows_and_openings": {
            "score": 3.00,
            "max": 3.0,
            "notes": "All r03 exterior opening issues resolved: East twin spire lancets closed symmetrically with diamond lozenge; bright white/cream spire dormer louver slats; matte off-white classroom screens eliminate exterior blue window glow; accurate arched/rectangular rhythm across all 4 elevations."
        },
        "signature_architecture": {
            "score": 2.40,
            "max": 2.5,
            "notes": "SE spire tower South blind red-brick pointed arch now sits cleanly above the South hip roof with zero slate clipping; wrought-iron finial, copper ridges, stone stairs, and limestone plinth are crisp. Deduction (-0.10): in ext_07_detail_spire_tower.png, a ~12 cm daylight slit is visible between the top of the SE tower brick gable triangle (Z_TWR_GABLE) and the overhanging white raking cornice (starts at Z_TWR_GABLE + 0.12)."
        },
        "proportions_wings_roof_silhouette": {
            "score": 2.00,
            "max": 2.0,
            "notes": "Exact GIS FID 213 match (~1.5 cm accuracy), stepped projecting pavilions, low-hip end wings, central mansard + 4 curved dormers, 3 tall pavilion mansards, and SE spire tower silhouette."
        },
        "material_color_trim_depth": {
            "score": 1.50,
            "max": 1.5,
            "notes": "Crisp red brick, rusticated limestone base, slate diamonds, copper ridges, cream paired brackets, and bright white spire louvers."
        },
        "whole_building_consistency": {
            "score": 0.95,
            "max": 1.0,
            "notes": "Consistent across all 9 independent exterior views; minor -0.05 for the unsealed daylight gap beneath the SE spire tower gable cornice."
        }
    },
    "interior_criteria": {
        "spatial_layout_floor_heights_window_alignment": {
            "score": 2.85,
            "max": 3.0,
            "notes": "All 4 floors align tightly to exterior windows with crisp white drywall reveals and zero exposed exterior red brick inside rooms. Deduction (-0.15): on Ground floor (plan_00_ground.png), the North restroom (Y=-0.25..+2.65) is completely walled shut with zero entry door (East wall door is only at Y=-4.40 into the South restroom, and the dividing wall at Y=-0.40..-0.25 is solid)."
        },
        "architectural_structure_walls_corridors_stairs_ceilings_doors": {
            "score": 2.25,
            "max": 2.5,
            "notes": "Seminar 245 wall alignment, framed clear glass storefront doors, curved 3D oval stairwell rings, Nero Marquina marble baseboards, and 3F glass office pier are all cleanly resolved. Deduction (-0.25): in int_09_south_classroom_1f.png, a continuous corridor oak wainscot & marble base strip (build_first_and_second_floors, yc=-8.94..+8.94) runs straight across the lower half of the 1F South classroom doorways (and 1F North gallery portal), physically obstructing the openings."
        },
        "signature_spaces_and_furnishings": {
            "score": 1.75,
            "max": 2.0,
            "notes": "Huge upgrade: 5-caster ergonomic classroom & conference chairs, 4-leg desks, curved tub chairs, dual monitors on stands, 2-story timber art wall, travertine historic columns, and furnished 3F offices. Deductions (-0.25): (a) both curved sofas (1F ochre in int_02_student_commons.png & plan_01_first.png, 3F cobalt in plan_03_third.png) show stark pitch-black coplanar z-fighting crescents on top of the seat cushion where the rectangular seat box and curved end cylinders share exact coplanar Z=z0+0.23..z0+0.43 caps; (b) Ground North restroom (int_10_ground_restroom_spot.png) mixes a restroom vanity/mirror with a giant featureless dark-gray box on a counter and has no stalls/fixtures, while South restroom stalls have a single unbroken front sheet without stall doors and plain block toilets."
        },
        "interior_materials_lighting_realism": {
            "score": 1.45,
            "max": 1.5,
            "notes": "40 native Cycles lights (all camera-invisible) evenly illuminate every floor, classroom, corridor, stairwell, and office; Nero Marquina baseboard looks natural. Minor -0.05 for the black coplanar Cycles shading artifact on both curved sofas."
        },
        "whole_interior_completeness_consistency": {
            "score": 0.90,
            "max": 1.0,
            "notes": "Near-complete 4-floor architectural walkthrough; -0.10 until the blocked 1F doorway wainscot, un-doored Ground North restroom, and sofa coplanar z-fighting are cleaned up."
        }
    },
    "evidence": {
        "inspection_report": "audit/university_hall/second_pass/review_r05/inspection_report.json",
        "render_dir": "audit/university_hall/second_pass/review_r05/renders/",
        "source_index": "audit/university_hall/second_pass/sources/source_index.json",
        "dossier": "research/second_pass/buildings/university_hall/README.md"
    },
    "reviewed_views": [
        "ext_01_ne_oblique.png", "ext_02_se_oblique.png", "ext_03_east_frontal.png",
        "ext_04_west_frontal.png", "ext_05_north_end.png", "ext_06_south_end.png",
        "ext_07_detail_spire_tower.png", "ext_08_detail_ne_portal.png", "ext_09_roof_ortho.png",
        "int_01_gallery_overlook.png", "int_02_student_commons.png", "int_03_ground_reception.png",
        "int_04_seminar_245_corridor.png", "int_05_classroom_1f.png", "int_06_south_stairwell.png",
        "int_07_deans_conference_345.png", "int_08_deans_reception_3f.png",
        "int_09_south_classroom_1f.png", "int_10_ground_restroom_spot.png",
        "plan_00_ground.png", "plan_01_first.png", "plan_02_second.png", "plan_03_third.png"
    ],
    "findings": [
        {
            "id": "EXT-R05-1",
            "severity": "minor",
            "scope": "exterior",
            "location": "SE Spire Tower gable eaves (ext_07_detail_spire_tower.png)",
            "description": "Small ~12 cm daylight slit visible between the top of the SE tower brick gable triangle (peak Z_TWR_GABLE) and the overhanging white raking cornice (starts at Z_TWR_GABLE + 0.12). Seal brick gable peak into the cornice soffit so no sky leaks through."
        },
        {
            "id": "INT-R05-1",
            "severity": "material",
            "scope": "interior",
            "location": "1F South classroom doorways & 1F North gallery portal (int_09_south_classroom_1f.png)",
            "description": "Unbroken corridor oak wainscoting + black marble baseboard strip (lines 2750-2751, yc in (-8.94, 8.94)) spans straight across the lower half of the 1F South classroom doorways and 1F North gallery portal. Remove those redundant strips (add_int_wall_with_door already builds doorway-aware wainscoting)."
        },
        {
            "id": "INT-R05-2",
            "severity": "material",
            "scope": "interior",
            "location": "1F Student Commons ochre sofa & 3F West Lounge cobalt sofa (int_02_student_commons.png, plan_01_first.png, plan_03_third.png)",
            "description": "Stark pitch-black coplanar z-fighting crescents on top of both curved sofas where add_sofa() overlaps rectangular seat box (z0+0.23..0.43) and curved end cylinders (z0+0.23..0.43) at identical Z caps. Build a single clean stadium/pill extrusion or eliminate coplanar overlap."
        },
        {
            "id": "INT-R05-3",
            "severity": "moderate",
            "scope": "interior",
            "location": "Ground floor restrooms (int_10_ground_restroom_spot.png, plan_00_ground.png)",
            "description": "Ground North restroom (Y=-0.25..+2.65) has no doorway on its East corridor wall (completely sealed off) and mixes a vanity/mirror with a giant featureless dark-gray box on a counter; South restroom has an unbroken metal front sheet across all 3 stalls with no doors and boxy block toilets. Add a clean doorway into the North restroom, furnish both restrooms consistently (stalls with individual door panels/gaps, sculpted toilets, faucets on vanity basins), and remove the giant gray block."
        }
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

out_path = "audit/university_hall/second_pass/review_r05/result.json"
with open(out_path, "w") as f:
    json.dump(result, f, indent=2)
print("Wrote", out_path, "ext=", result["exterior_score"], "int=", result["interior_score"], "accepted=", result["accepted"])
