import json, os, datetime

result = {
    "building_id": "university_hall",
    "revision": "r06",
    "asset_path": "modular/buildings/university_hall.blend",
    "asset_sha256": "bafb27ff805809caf4eb288acdb509c15c9a5326dc47b13bcc4d9ba37761e02e",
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
            "notes": "Accurate arched/rectangular fenestration rhythm across all 4 elevations; East twin spire lancets closed symmetrically with diamond lozenge; bright white/cream 3D spire dormer louver slats; matte off-white classroom projection screens with zero interior blue window glow."
        },
        "signature_architecture": {
            "score": 2.5,
            "max": 2.5,
            "notes": "SE spire tower brick gables now sealed 100% watertight into overhanging white raking cornice soffits (zero daylight slit in ext_02_detail_spire_tower.png); South blind red-brick pointed arch cleanly above South hip roof; wrought-iron finial, copper ridges, stone entrance stairs, lanterns, and rusticated limestone plinth."
        },
        "proportions_wings_roof_silhouette": {
            "score": 2.0,
            "max": 2.0,
            "notes": "Exact GIS FID 213 match (~1.5 cm plinth accuracy) and Indiana 3DEP LiDAR 30.45 m peak; stepped projecting pavilions, low-hip end wings, central mansard + 4 arched dormers, 3 tall pavilion mansards, and SE spire tower."
        },
        "material_color_trim_depth": {
            "score": 1.5,
            "max": 1.5,
            "notes": "Crisp red brick, rusticated limestone base, patterned slate diamonds, copper ridge caps, cream paired cornice brackets, and white spire louvers."
        },
        "whole_building_consistency": {
            "score": 1.0,
            "max": 1.0,
            "notes": "100% consistent across all 9 r05 + 3 r06 independent exterior views with zero gaps, clipping, or z-fighting."
        }
    },
    "interior_criteria": {
        "spatial_layout_floor_heights_window_alignment": {
            "score": 3.0,
            "max": 3.0,
            "notes": "Complete 4-floor architectural layout (Ground Student Services + Restrooms + Advising; 1F/2F 2-story Student Commons + Gallery Overlook + 8 Classrooms + Seminar Rooms 245/235; 3F CLA Dean's Suite + Conference 345 + Executive Offices) aligned accurately to every exterior window with white drywall reveals and zero raw exterior brick inside rooms."
        },
        "architectural_structure_walls_corridors_stairs_ceilings_doors": {
            "score": 2.5,
            "max": 2.5,
            "notes": "1F South classroom doorways and 1F North gallery portal now 100% open and unobstructed to the marble corridor floor (int_02_south_classroom_1f.png, plan_01_first.png); Ground Men's & Women's restrooms both have clean oak-framed entry doors; curved 3D oval wrought-iron stairwell & balcony rings; framed clear glass storefronts with pull handles; natural Nero Marquina marble baseboards."
        },
        "signature_spaces_and_furnishings": {
            "score": 2.0,
            "max": 2.0,
            "notes": "2-story reclaimed-timber art wall & charcoal coffered gallery ceiling; travertine historic 1877 columns; 5-caster ergonomic classroom & brass-trimmed conference chairs, 4-leg desks, curved tub chairs, dual monitors on stands; unified stadium-extruded curved ochre & cobalt sofas completely spotless (zero coplanar black crescents in int_01_student_commons.png, plan_01_first.png, plan_03_third.png); fully detailed Ground Men's & Women's restrooms with individual hinged/latched stall doors, sculpted toilets/urinals, marble vanities, porcelain basins, chrome gooseneck faucets, and black-framed mirrors (int_04/05_ground_restroom)."
        },
        "interior_materials_lighting_realism": {
            "score": 1.5,
            "max": 1.5,
            "notes": "40 calibrated native Cycles architectural area lights (all camera-invisible) evenly illuminate every floor, classroom, corridor, stairwell, restroom, and office with realistic reflections and zero artifacts."
        },
        "whole_interior_completeness_consistency": {
            "score": 1.0,
            "max": 1.0,
            "notes": "Full 4-floor walkthrough consistency verified across all r05 + r06 independent interior eye-level views and cutaway floor plans with zero voids, zero clipping, and zero z-fighting."
        }
    },
    "evidence": {
        "inspection_report": "audit/university_hall/second_pass/review_r06/inspection_report.json",
        "render_dir": "audit/university_hall/second_pass/review_r06/renders/",
        "prior_full_render_dir": "audit/university_hall/second_pass/review_r05/renders/",
        "source_index": "audit/university_hall/second_pass/sources/source_index.json",
        "dossier": "research/second_pass/buildings/university_hall/README.md"
    },
    "reviewed_views": [
        "ext_01_se_oblique.png", "ext_02_detail_spire_tower.png", "ext_03_spire_gable_sw_close.png",
        "int_01_student_commons.png", "int_02_south_classroom_1f.png", "int_03_north_gallery_portal_1f.png",
        "int_04_ground_restroom_n.png", "int_05_ground_restroom_s.png",
        "plan_00_ground.png", "plan_01_first.png", "plan_03_third.png"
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

out_path = "audit/university_hall/second_pass/review_r06/result.json"
with open(out_path, "w") as f:
    json.dump(result, f, indent=2)
print("Wrote", out_path, "ext=", result["exterior_score"], "int=", result["interior_score"], "accepted=", result["accepted"])
