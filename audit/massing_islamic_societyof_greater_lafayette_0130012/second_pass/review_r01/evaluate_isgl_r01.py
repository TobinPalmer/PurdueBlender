import json
import os
from datetime import datetime, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
REV_DIR = os.path.dirname(__file__)
GEOM_PATH = os.path.join(REV_DIR, "geometry_inspection.json")
OUT_PATH = os.path.join(REV_DIR, "result.json")

with open(GEOM_PATH, "r", encoding="utf-8") as f:
    geom = json.load(f)

assert geom["asset_sha256"] == "b095ef8a0c788169d0bced62ced935ee971eda3bf8feb636787726d401bdc400"

exterior_criteria = {
    "windows_and_openings": {
        "score": 2.7,
        "max": 3.0,
        "citations": [
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/sources/sv_west_russell_st.jpg",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/renders/ext_04_west_russell_win.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/renders/ext_02_south_front_close.png"
        ],
        "deductions": [
            "-0.30: 1F West gable window (ext_04_west_russell_win.png lower-right gable window) is directly blocked behind the glass by the L1 Entry Foyer 4-tier walnut shoe cubbies, visually reading as 4 horizontal brown boards behind the pane."
        ],
        "notes": "Accurate window counts, square proportions, dark-bronze frames, sandstone sills, and vertical sandstone window-band pilasters across all 4 facades."
    },
    "signature_architecture": {
        "score": 2.45,
        "max": 2.5,
        "citations": [
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/sources/sv_south_front_first_st.jpg",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/sources/sv_sw_corner_gazebo.jpg",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/sources/sv_se_oblique_first_st.jpg",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/renders/ext_01_sw_gazebo_closeup.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/renders/ext_03_se_east_cupola.png"
        ],
        "deductions": [
            "-0.05: SE white service door and West/North terracotta service doors are flat unpaneled slabs."
        ],
        "notes": "Remarkable photographic fidelity to 1022 First St: SW verdigris-green ribbed domed gazebo w/ silver crescent finial & packed 'GREATER LAFAYETTE ISLAMIC CENTER' hanging sign, 3-stepped buff-sandstone ziggurat entry surround & open-through loggia, East 2x3 louvered mechanical grilles, and buff-tan rooftop Islamic pointed-arch cupola."
    },
    "proportions_wings_roof_silhouette": {
        "score": 2.0,
        "max": 2.0,
        "citations": [
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/sources/esri_aerial_z20_isgl.jpg",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r01/renders/roof.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/geometry_inspection.json"
        ],
        "deductions": [],
        "notes": "Exact 11-vertex Purdue GIS FID 771 footprint in identity campus world space (Z_min=0.000 m), 45-deg NE Qibla chamfered pentagon hip roof, South & West steep cross-gables, and stepped-down NE annex roof matching Esri z20 aerial 1:1."
    },
    "material_color_trim_depth": {
        "score": 1.3,
        "max": 1.5,
        "citations": [
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/sources/sv_south_front_first_st.jpg",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/renders/ext_02_south_front_close.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/renders/ext_03_se_east_cupola.png"
        ],
        "deductions": [
            "-0.20: The 5 foundation shrubs along First St read as cartoon stacked 3-sphere green snowmen rather than organic tapered dark-pine pyramidal arborvitae (ext_02, ext_03 vs sv_south_front_first_st.jpg)."
        ],
        "notes": "Superb neutral-daylight calibrated burnt-orange terracotta running-bond brick, split-face warm sandstone plinth/pilasters, matte charcoal architectural shingles, and 2 crisp self-contained packed RGBA textures."
    },
    "whole_building_consistency": {
        "score": 0.9,
        "max": 1.0,
        "citations": [
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/geometry_inspection.json"
        ],
        "deductions": [
            "-0.10: 3 exact 2D-clipped diff-material SAT coplanar overlaps at <=5.0 mm (2 South gable brick-vs-roof-shingle at 2.92-2.98 mm, 1 East wall brick-vs-plaster at 4.95 mm) and 58 same-material coplanar overlaps."
        ],
        "notes": "0 leaked objects, 0 cameras, 0/20 bad visible lights, 2 self-contained packed RGBA graphics, 0 external links."
    }
}

interior_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "score": 2.5,
        "max": 3.0,
        "citations": [
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/renders/ext_04_west_russell_win.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/renders/probe_03_L1_wudu_and_restroom.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r01/renders_interior/int_L1_wudu_room.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r01/renders_interior/plan_L1_cutaway.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r01/renders_interior/plan_L2_cutaway.png"
        ],
        "deductions": [
            "-0.25: L1 Entry Foyer walnut shoe cubbies are placed directly across the 1F West gable window (ext_04_west_russell_win.png).",
            "-0.25: L1 Wudu (Ablution) Room layout is functionally backwards — 4 chrome foot-wash spigots stick out of the wall directly over the solid oak-and-granite seating bench with ZERO recessed tiled foot-wash trough, drain grate, or splash curb (probe_03, int_L1_wudu_room.png)."
        ],
        "notes": "Thoughtful 2-level mosque spatial organization matching the 45-deg Qibla orientation, NE Annex Iftar hall, Foyer/stair, and 2F Women's Gallery, classrooms & library."
    },
    "architectural_structure_walls_corridors_stairs_ceilings_doors": {
        "score": 1.8,
        "max": 2.5,
        "citations": [
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/renders/probe_01_L1_foyer_west_nook.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/renders/probe_02_L1_prayer_south_west.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/renders/probe_04_L2_stair_landing_imam.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/renders/probe_05_L2_middle_classroom.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r01/renders_interior/int_L1_main_prayer_hall.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r01/renders_interior/int_L1_annex_iftar_kitchen.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r01/renders_interior/int_L2_womens_gallery.png"
        ],
        "deductions": [
            "-0.30: Exposed dark-walnut ceiling beams on BOTH L1 Main Prayer Hall and L2 Women's Gallery abruptly terminate / float in mid-air across open ceiling instead of spanning wall-to-wall (probe_02, int_L1_main_prayer_hall.png, int_L2_womens_gallery.png).",
            "-0.20: Raw exterior split-face sandstone masonry corner (ISGL_BuffBlock) sticks exposed straight into the SW Foyer interior corner (probe_01, probe_02 doorway), and a narrow vertical dark seam/slit runs down the far-left corner of the NE Annex Iftar Hall (int_L1_annex_iftar_kitchen.png).",
            "-0.20: Missing dark-walnut baseboards across L2 corridor, classrooms, and library (probe_04, probe_05, int_L2_library_imam.png), missing West-wall subway-tile wainscot in Wudu Room (probe_03), and missing lever handles on all interior wooden doors."
        ],
        "notes": "Clean oak foyer staircase with smooth sloped plaster soffit, walnut stringer skirt & dense balustrades; zero raw brick exposed indoors."
    },
    "signature_interior_spaces_furnishings_fixtures": {
        "score": 1.35,
        "max": 2.0,
        "citations": [
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/renders/probe_02_L1_prayer_south_west.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/renders/probe_04_L2_stair_landing_imam.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/renders/probe_06_L2_womens_west_screen.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r01/renders_interior/int_L1_main_prayer_hall.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r01/renders_interior/int_L1_restroom.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r01/renders_interior/int_L1_annex_iftar_kitchen.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r01/renders_interior/int_L2_womens_gallery.png"
        ],
        "deductions": [
            "-0.25: L1 ADA Restroom vanity has a ~10 cm hollow dark air gap between the right-hand oak cabinet top and the cantilevered granite countertop (int_L1_restroom.png far-right), and NE Annex kitchen counter is a blank smooth white monolith slab lacking base cabinet doors/pulls, tile backsplash, and raised-panel upper cabinet detail (int_L1_annex_iftar_kitchen.png).",
            "-0.20: L2 Women's Gallery Mashrabiya screen reads as 8 flat vertical brown bars pasted onto a solid blank wall (probe_06), and the Imam's desk sits alone at the dim dead-end of a long bare L2 corridor without office partitioning, rug, guest chairs, or wall art (probe_04).",
            "-0.20: Prayer Hall carpet uses giant yellow square checkerboard grid lines (reading like large green floor tiles) rather than authentic parallel Qibla-facing horizontal saff prayer rows with subtle arch/medallion motifs."
        ],
        "notes": "Handsome 2-tier brass Islamic chandeliers, crisp 1024x1024 Rub el Hizb Mihrab star medallion, carved walnut Minbar & Rehal, recessed hollow restroom sinks, and stocked walnut bookcases."
    },
    "interior_materials_lighting_realism": {
        "score": 1.25,
        "max": 1.5,
        "citations": [
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/geometry_inspection.json",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/renders/probe_02_L1_prayer_south_west.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/renders/probe_04_L2_stair_landing_imam.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r01/renders_interior/int_L2_womens_gallery.png"
        ],
        "deductions": [
            "-0.15: High-saturation emerald prayer carpet casts a strong neon mint-green GI bounce tint across the entire white plaster ceilings and walls of both L1 Main Prayer Hall and L2 Women's Gallery (probe_02, int_L2_womens_gallery.png).",
            "-0.10: Dim far end of the L2 corridor around the Imam's desk (probe_04)."
        ],
        "notes": "100% native Cycles illumination with 0/20 bad visible lights (visible_camera=visible_glossy=visible_transmission=False on all 20) and crisp classroom/library/annex illumination."
    },
    "whole_interior_completeness_walkthrough_consistency": {
        "score": 0.75,
        "max": 1.0,
        "citations": [
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/renders/probe_01_L1_foyer_west_nook.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/renders/probe_02_L1_prayer_south_west.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/renders/probe_03_L1_wudu_and_restroom.png",
            "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/geometry_inspection.json"
        ],
        "deductions": [
            "-0.25: Floating prayer-hall beams, exposed SW sandstone corner in Foyer, backwards Wudu spigots, restroom vanity air gap, Annex corner slit, and 3 diff-mat SAT overlaps at <=5.0 mm."
        ],
        "notes": "Very strong architectural core and clean layout — fixing these 4 items will cleanly deliver 10.0/10.0 on r02."
    }
}

ext_score = round(sum(v["score"] for v in exterior_criteria.values()), 2)
int_score = round(sum(v["score"] for v in interior_criteria.values()), 2)
overall = min(ext_score, int_score)

reviewed_views = [
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/renders/ext_01_sw_gazebo_closeup.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/renders/ext_02_south_front_close.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/renders/ext_03_se_east_cupola.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/renders/ext_04_west_russell_win.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/renders/probe_01_L1_foyer_west_nook.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/renders/probe_02_L1_prayer_south_west.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/renders/probe_03_L1_wudu_and_restroom.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/renders/probe_04_L2_stair_landing_imam.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/renders/probe_05_L2_middle_classroom.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/renders/probe_06_L2_womens_west_screen.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r01/renders/matched_south_front.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r01/renders/matched_sw_gazebo.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r01/renders/matched_se_oblique.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r01/renders/matched_west_russell.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r01/renders/matched_nw_oblique.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r01/renders/roof.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r01/renders_interior/int_L1_foyer_shoe_stair.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r01/renders_interior/int_L1_main_prayer_hall.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r01/renders_interior/int_L1_wudu_room.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r01/renders_interior/int_L1_restroom.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r01/renders_interior/int_L1_annex_iftar_kitchen.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r01/renders_interior/int_L2_womens_gallery.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r01/renders_interior/int_L2_classroom.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r01/renders_interior/int_L2_library_imam.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r01/renders_interior/plan_L1_cutaway.png",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/revision_r01/renders_interior/plan_L2_cutaway.png"
]

inspected_sources = [
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/sources/esri_aerial_z20_isgl.jpg",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/sources/sv_south_front_first_st.jpg",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/sources/sv_sw_corner_gazebo.jpg",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/sources/sv_se_oblique_first_st.jpg",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/sources/sv_west_russell_st.jpg",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/sources/sv_nw_oblique_russell_st.jpg"
]

findings = [
    "EXT-1 [West 1F Shoe-Cubby Blocking Exterior Window, First St Pyramidal Arborvitae & Service Door Relief — ext_02_south_front_close.png, ext_03_se_east_cupola.png, ext_04_west_russell_win.png vs sv_south_front_first_st.jpg, sv_west_russell_st.jpg]: (a) Relocate the L1 Entry Foyer 4-tier walnut shoe cubbies off the 1F West gable window (uvz=[0.14,9.24,1.65]) onto a solid wall section so the 4 horizontal brown shelves NO LONGER block the exterior glazing from Russell St (ext_04). (b) Replace the 5 smooth stacked-3-sphere snowman shrubs along First St with tapered organic dark-pine pyramidal arborvitae foliage tufts (sv_south_front_first_st.jpg). (c) Add subtle recessed panel relief & frames/handles to the flat SE white and West/North terracotta service doors.",
    "INT-1 [CRITICAL — Floating Prayer Hall Ceiling Beams, Exposed SW Sandstone Corner Indoors, Backwards Wudu Room, Restroom Vanity Gap & Annex Corner Slit — probe_01..03, int_L1_main_prayer_hall, int_L1_wudu_room, int_L1_restroom, int_L1_annex_iftar_kitchen, int_L2_womens_gallery]: (a) Extend ALL exposed walnut ceiling beams on BOTH L1 Main Prayer Hall and L2 Women's Gallery cleanly wall-to-wall (currently beams abruptly terminate/float in mid-air across open ceiling in probe_02, int_L1_main_prayer_hall, int_L2_womens_gallery). (b) Wrap the exposed exterior buff sandstone corner block (ISGL_BuffBlock) sticking into the SW Foyer interior corner in smooth white plaster + baseboard (probe_01, probe_02 doorway). (c) Rebuild L1 Wudu Room so the 4 chrome foot-wash spigots discharge into a real recessed tiled foot-wash trough + stainless floor drain grate + splash curb (currently pouring directly onto the solid oak/granite seating bench in probe_03 & int_L1_wudu_room!) with seated benches/stools facing the trough, and continue subway-tile wainscot around the West window wall below sill. (d) Close the ~10 cm hollow dark air gap between the right-hand oak vanity cabinet top and cantilevered granite countertop in L1 Restroom (int_L1_restroom far-right), and seal the narrow vertical dark seam/slit at the far-left corner of the NE Annex Iftar Hall (int_L1_annex_iftar_kitchen).",
    "INT-2 [Prayer Carpet Saff Rows & Green Bounce Cast, L2 Mashrabiya Screen, Annex Cabinetry, Imam's Office & Baseboards/Door Handles — probe_02, probe_04..06, int_L1_annex_iftar_kitchen, int_L1_main_prayer_hall, int_L2_womens_gallery]: (a) Replace the giant yellow square checkerboard grid on L1/L2 Prayer Hall carpets with authentic parallel Qibla-facing horizontal saff rows (no perpendicular grid bars) AND deepen/desaturate emerald wool albedo slightly so it stops casting a bright mint-green GI tint across the white plaster ceilings & walls. (b) Upgrade the L2 Women's Gallery Mashrabiya (probe_06: currently 8 flat vertical bars pasted onto solid drywall) into a crisp geometric carved-walnut lattice screen framing an open/glazed gallery window or recessed niche with baseboard & Qur'an shelf. (c) Add recessed paneled base cabinet doors/pulls, tile backsplash & raised-panel upper cabinet detail to the currently blank white monolith Annex kitchen counter (int_L1_annex_iftar_kitchen). (d) Partition/dress the dim dead-end L2 Imam's desk area (probe_04: rug, guest chairs, framed calligraphy, warm ceiling light), add continuous dark-walnut baseboards across L2 corridor/classrooms/library, and add lever handles to all interior wooden doors.",
    "TECH-1 [Zero Exact 2D-Clipped Diff-Material SAT Overlaps at <=5.0 mm — review_r01/geometry_inspection.json]: Offset the 3 residual diff-material SAT overlaps caught at <=5.0 mm (area >=0.005 m^2) by >=8 mm: (1-2) ISGL_ExtWall_Brick:ISGL_Brick vs ISGL_ExtRoof_RoofShingle:ISGL_RoofShingle at uvz=[8.65,0.11,7.88] & [11.75,0.11,7.88] (2.92-2.98 mm, 0.90 m^2, South gable rake); (3) ISGL_ExtWall_Brick:ISGL_Brick vs ISGL_IntWall_Plaster:ISGL_Plaster at uvz=[21.05,11.15,2.17] (4.95 mm, 1.29 m^2, East wall plaster liner). Also tidy the 58 same-material overlaps (incl. 2.27 m^2 roof shingle overlap)."
]

all_paths = list(reviewed_views) + list(inspected_sources) + [
    "research/second_pass/buildings/massing_islamic_societyof_greater_lafayette_0130012/README.md",
    "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/geometry_inspection.json"
]
for crit_map in (exterior_criteria, interior_criteria):
    for item in crit_map.values():
        all_paths.extend(item["citations"])
missing = [p for p in sorted(set(all_paths)) if not os.path.exists(os.path.join(ROOT, p))]
assert not missing, f"Missing cited files: {missing}"

result = {
    "building_id": "massing_islamic_societyof_greater_lafayette_0130012",
    "revision": "r01",
    "asset_path": "modular/buildings/massing_islamic_societyof_greater_lafayette_0130012.blend",
    "asset_sha256": geom["asset_sha256"],
    "reviewer": "verifier-1",
    "reviewed_at": datetime.now(timezone.utc).isoformat(),
    "score": overall,
    "exterior_score": ext_score,
    "interior_score": int_score,
    "max_score": 10,
    "criteria": {
        "exterior": exterior_criteria,
        "interior": interior_criteria
    },
    "exterior_criteria": exterior_criteria,
    "interior_criteria": interior_criteria,
    "evidence": {
        "dossier": "research/second_pass/buildings/massing_islamic_societyof_greater_lafayette_0130012/README.md",
        "inspected_sources": inspected_sources,
        "geometry_inspection": "audit/massing_islamic_societyof_greater_lafayette_0130012/second_pass/review_r01/geometry_inspection.json",
        "sha256_match_builder": True,
        "object_count": geom["object_count"],
        "mesh_count": geom["mesh_count"],
        "light_count": geom["light_count"],
        "bad_visible_lights": geom["bad_visible_lights"],
        "leaked_objects": geom["leaked_objects"],
        "packed_images": geom["packed_images"],
        "sat_diff_material_total": geom["sat_diff_material_total"],
        "sat_same_material_total": geom["sat_same_material_total"],
        "glazing_checked": geom["glazing_checked"],
        "blocked_glazing_note": "1F West gable window visually blocked behind glass by L1 walnut shoe cubbies (ext_04_west_russell_win.png); remaining ray hits in geometry_inspection.json were thin glass-box edge faces hitting adjacent DarkBronze jambs at 5.6 cm."
    },
    "reviewed_views": reviewed_views,
    "findings": findings,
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
        "no_clipping_or_zfighting": False,
        "native_interior_illumination": True
    },
    "acceptance_threshold": 10.0,
    "threshold_approval": None,
    "accepted": False
}

with open(OUT_PATH, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2)

print(f"Wrote {OUT_PATH}: ext={ext_score}, int={int_score}, overall={overall}, accepted={result['accepted']}")
