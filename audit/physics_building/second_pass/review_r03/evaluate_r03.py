import json, os, datetime

result = {
    "building_id": "physics_building",
    "revision": "r03",
    "asset_path": "modular/buildings/physics_building_phys_3bf42f3.blend",
    "asset_sha256": "5cbc704d0dd7eb82d9208963659f312e56fed5ba074ba6f2d890bbf9a1aa48f7",
    "reviewer": "verifier-1",
    "reviewed_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "exterior_score": 9.05,
    "interior_score": 8.40,
    "score": 8.40,
    "max_score": 10.0,
    "exterior_criteria": {
        "windows_and_openings": {
            "score": 2.65,
            "max": 3.0,
            "notes": "19-bay NE facade (8+3+8), 3 soaring glass-block towers, 15-bay SE elevation & punched courtyard windows are super strong. Deductions (-0.35): SW low pavilion white concrete entrance canopy slices horizontally across the lower third of the 1F windows (ext_06_sw_mall_full.png, ext_08_hero_oblique_sw.png); bright sky/void peeks through the top-story right corner window of the NW wing SW wall (ext_06_sw_mall_full.png)."
        },
        "signature_architecture": {
            "score": 2.30,
            "max": 2.5,
            "notes": "Carved PHYSICS frieze, 4 stepped Art Deco limestone crests, 4 Greek-key plaques, 3 fluted door hoods, verdigris copper dentil cornice, and glazed diagonal-truss MSEE skybridge match wiki_phys_2016_01.jpg & henneman_2019_phys.jpg closely. Deduction (-0.20): far SE end of the 2F MSEE skybridge is an open hollow walk-off tunnel into thin air with no glazed bulkhead/door cap (ext_04_se_full.png, int_05_2f_msee_skybridge.png)."
        },
        "proportions_wings_roof_silhouette": {
            "score": 2.00,
            "max": 2.0,
            "notes": "Exact GIS FID 273 footprint & LiDAR 19.91 m height; unified 12-vertex mitered hipped clay-tile roof, NW penthouse, lower PHYS 112/114 flat roof, central courtyard, and stepped SW wing match Esri aerial imagery accurately."
        },
        "material_color_trim_depth": {
            "score": 1.15,
            "max": 1.5,
            "notes": "Crisp brick & limestone trim on NE/SE 1941 facades. Deduction (-0.35): brick material on the NW 1960s wing, SW low pavilion, and SW PHYS 112/114 block renders smooth flat brown without visible horizontal brick/mortar courses (ext_05_nw_corner.png, ext_06_sw_mall_full.png, ext_08_hero_oblique_sw.png)."
        },
        "whole_building_consistency": {
            "score": 0.95,
            "max": 1.0,
            "notes": "Strong overall massing & 0 duplicate bounds; minor -0.05 for brick UV inconsistency and open skybridge end."
        }
    },
    "interior_criteria": {
        "spatial_layout_floor_heights_window_alignment": {
            "score": 2.75,
            "max": 3.0,
            "notes": "Well-organized 4-level layout across 1941 U-block, PHYS 112/114, and 1960s NW wing (plan_01..plan_04). Deduction (-0.25): empty Ground NE bay of NW wing beside PRIME Lab (plan_01_ground.png top-right) and narrow slit corridor in NW wing."
        },
        "architectural_structure_walls_corridors_stairs_ceilings_doors": {
            "score": 1.85,
            "max": 2.5,
            "notes": "Deductions (-0.65): (a) 3 linear ceiling LEDs clip directly into the partition wall in 1F NW Optics Lab (int_07_1f_nw_optics_lab.png); (b) Grand Lobby 2F->3F stair flight overhangs without guardrail/structural beam on its left edge and foreground concrete newel post is detached from stair handrail (int_01_grand_lobby.png); (c) PHYS 112 missing visible framed entrance/exit doors (int_02_phys112_hall.png); (d) open walk-off SE end of 2F MSEE skybridge (int_05_2f_msee_skybridge.png)."
        },
        "signature_spaces_and_furnishings": {
            "score": 1.65,
            "max": 2.0,
            "notes": "Great 3F 12-sector CERN CMS mural, 4-bay illuminated walnut display case, ribbed red-orange Tandem Accelerator, and 12-tier PHYS 112/114 seating. Deductions (-0.35): tall oak acoustic panels in PHYS 112 overlap/partially block the upper exterior brick windows (int_02_phys112_hall.png); right half of PRIME Lab vault is blank concrete floor lacking workbench/pegboard/control racks per primelab_interior_w2.jpg (int_03_primelab.png)."
        },
        "interior_materials_lighting_realism": {
            "score": 1.25,
            "max": 1.5,
            "notes": "Clean 100%-native emissive lighting with 0 leaked lights/cameras. Deduction (-0.25): exterior & skybridge glass turns pitch-black at grazing angles from inside (int_05_2f_msee_skybridge.png, int_06_2f_help_center.png, int_04_1f_commons_display.png)."
        },
        "whole_interior_completeness_consistency": {
            "score": 0.90,
            "max": 1.0,
            "notes": "Very thorough programmatic coverage; -0.10 until ceiling LED clipping, blocked PHYS 112 windows, skybridge end cap, and empty Ground NW shop room are resolved."
        }
    },
    "evidence": {
        "inspection_report": "audit/physics_building/second_pass/review_r03/inspection_report.json",
        "render_dir": "audit/physics_building/second_pass/review_r03/renders/",
        "source_index": "audit/physics_building/second_pass/sources/source_index.json",
        "dossier": "research/second_pass/buildings/physics_building/README.md"
    },
    "reviewed_views": [
        "ext_01_ne_portal_closeup.png", "ext_02_ne_front_full.png", "ext_03_se_skybridge_hero.png",
        "ext_04_se_full.png", "ext_05_nw_corner.png", "ext_06_sw_mall_full.png",
        "ext_07_hero_oblique_ne.png", "ext_08_hero_oblique_sw.png", "ext_09_aerial_roof.png",
        "int_01_grand_lobby.png", "int_02_phys112_hall.png", "int_03_primelab.png",
        "int_04_1f_commons_display.png", "int_05_2f_msee_skybridge.png", "int_06_2f_help_center.png",
        "int_07_1f_nw_optics_lab.png", "int_08_3f_cms_mural.png",
        "plan_01_ground.png", "plan_02_first.png", "plan_03_second.png", "plan_04_third.png"
    ],
    "findings": [
        {"id": "EXT-1", "severity": "moderate", "scope": "exterior", "location": "SW low entrance canopy (ext_06_sw_mall_full.png, ext_08_hero_oblique_sw.png)", "description": "White concrete entrance canopy slices horizontally across the lower third of the 1F windows. Align canopy cleanly above the doorway and clear of upper windows."},
        {"id": "EXT-2", "severity": "moderate", "scope": "exterior", "location": "NW 1960s wing & SW PHYS 112/114 block (ext_05_nw_corner.png, ext_06_sw_mall_full.png)", "description": "Brick renders smooth flat brown without visible horizontal running-bond mortar courses on NW/SW walls. Fix brick UV/axis projection so crisp brick courses wrap all facades uniformly."},
        {"id": "EXT-3", "severity": "moderate", "scope": "exterior", "location": "2F MSEE skybridge SE end & NW wing SW upper corner window (ext_04_se_full.png, ext_06_sw_mall_full.png)", "description": "Close the open hollow SE end of the MSEE skybridge with a glazed bulkhead/double-door cap; seal the interior ceiling/wall behind the NW wing top-story SW corner bay where sky leaks through."},
        {"id": "INT-1", "severity": "material", "scope": "interior", "location": "1F NW Optics Lab ceiling LEDs (int_07_1f_nw_optics_lab.png)", "description": "3 linear ceiling LED fixtures clip directly into the drywall partition wall. Center all ceiling LED bars strictly inside room/corridor ceilings clear of partitions."},
        {"id": "INT-2", "severity": "material", "scope": "interior", "location": "PHYS 112/114 acoustic panels & doors (int_02_phys112_hall.png)", "description": "Tall vertical oak acoustic panels on the right brick wall overlap and partially block exterior windows; no visible entrance/exit doors. Keep acoustic panels strictly on solid brick piers clear of windows and add framed double exit doors."},
        {"id": "INT-3", "severity": "moderate", "scope": "interior", "location": "Grand Lobby upper stair landing & foreground newel (int_01_grand_lobby.png)", "description": "Upper right 2F->3F stair flight overhangs without a guardrail/structural support along its left edge; freestanding square tan newel post at bottom center sits detached from the black stair handrail."},
        {"id": "INT-4", "severity": "moderate", "scope": "interior", "location": "Exterior/skybridge glass, PRIME Lab vault & Ground NW wing (int_03, int_05, int_06, plan_01)", "description": "Cap grazing-angle Fresnel reflectance on exterior/skybridge glass so windows do not turn pitch-black from inside; populate right side of PRIME Lab vault (workbench/pegboard/control racks per primelab_interior_w2.jpg) and furnish the empty Ground NE room of NW wing (Physics Machine Shop)."}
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

out_path = "audit/physics_building/second_pass/review_r03/result.json"
with open(out_path, "w") as f:
    json.dump(result, f, indent=2)
print("Wrote", out_path, "ext=", result["exterior_score"], "int=", result["interior_score"], "accepted=", result["accepted"])
