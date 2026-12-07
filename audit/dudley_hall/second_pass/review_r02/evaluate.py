import json, os
from datetime import datetime, timezone

OUT = os.path.abspath("audit/dudley_hall/second_pass/review_r02/result.json")
GA = json.load(open("audit/dudley_hall/second_pass/review_r02/geometry_audit.json"))

ext_criteria = {
    "windows_and_openings": {
        "score": 3.00,
        "max_score": 3.0,
        "notes": "Perfect! Solid Purdue red-brown brick on the South face of the East Grant St Brick Pavilion matching bsa_project_story.pdf pp. 2 & 11 (only the vertical East Grant St glazing slot retained), flush continuous 52-pane Floor 5 ribbon window, 12-bay terracotta sawtooth gradient, crisp West Cantilever curtainwall, and 0 blocked exterior glass panes."
    },
    "signature_architecture": {
        "score": 2.50,
        "max_score": 2.5,
        "notes": "Perfect! Iconic SW zinc cantilever seamlessly aligned flush with the Floor 5 setback fascia (matching purdue_webcam_south_2023_06_19.jpg), single clean smooth 32-seg concrete column at the recessed SE corner lobby, 11 pale zinc vertical fins, and rooftop HVAC duct + 3 exhaust stacks + 2 penthouses."
    },
    "proportions_wings_roof_silhouette": {
        "score": 2.00,
        "max_score": 2.0,
        "notes": "Perfect! Preserves exact manifest identity campus-world coordinates & GIS FID 432 footprint, continuous zinc parapet coping capping the entire North parapet with zero brick bleed-through (ext_roof_full.png)."
    },
    "material_color_trim_depth": {
        "score": 1.50,
        "max_score": 1.5,
        "notes": "Perfect! Deepened rich warm Purdue Glen-Gery red-brown brick, pale zinc cladding panels, terracotta brise-soleil, dark mullions, and 0 physical 3D exterior Z-fighting overlaps."
    },
    "whole_building_consistency": {
        "score": 1.00,
        "max_score": 1.0,
        "notes": "100% cohesive across all 6 independent exterior verification views (webcam oblique, East Grant SE, NE oblique, NW oblique, roof ortho, south closeup) and all 17 builder renders."
    }
}

int_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "score": 3.00,
        "max_score": 3.0,
        "notes": "Perfect! All 5 floors fully walkable & aligned to BSA plans; sealed white acoustic baffle ceiling over West Atrium & Yellow Stairwell; BOTH service cores now contain real lighted interiors (2 stainless elevators + Men's & Women's tiled restrooms in West Core; concrete switchback exit stair in East Core); widened 2.25 m East Lobby F2 balcony cleanly clearing the exit door."
    },
    "architectural_structure": {
        "score": 2.45,
        "max_score": 2.5,
        "notes": "Zero-clipping bright Yellow Monumental Staircase with crisp white numerals 1-5 & continuous sloped stringers/oak handrails, smooth-shaded 32-seg concrete columns & ottomans, F3/F5 teal ceiling baffles cleanly clear of columns, and white drywall interior perimeter linings across all 5 floors. Tiny -0.05 for a hairline strip of raw brick still peeking inside the deep north window jambs in F4 Learning Factory (probe_f4_learning_factory.png)."
    },
    "signature_spaces_and_furnishings": {
        "score": 2.00,
        "max_score": 2.0,
        "notes": "Photorealistic abp Cafe matching bsa_N283.jpg (warm oak wood-plank floor, 4 long rectangular white communal high-tops, 4-leg white molded stools, bright yellow circular 'abp' drum sign), timber-frame High-Bay Construction Lab + crane + green catwalk, 6-axis articulated FANUC-style yellow robot arms, 5-axis glass-door CNC centers, and 5-star ergonomic wrap-back swivel chairs with keyboards & mice."
    },
    "interior_materials_lighting_realism": {
        "score": 1.25,
        "max_score": 1.5,
        "notes": "18 native Cycles area lights (`visible_camera=False`, `visible_glossy=False`, `visible_transmission=False`) illuminate every floor brightly and naturally, with 0 diff-material Z-fighting overlaps. Deducted -0.25 for glaring jet-black same-material coplanar Z-fighting squares on all 4 corners of every 5-axis CNC enclosure in F4 Learning Factory (probe_f4_learning_factory.png, int_f4_learning_factory.png) where vertical corner posts overlap top/bottom horizontal rails at exact coplanar coordinates."
    },
    "whole_interior_completeness_walkthrough": {
        "score": 1.00,
        "max_score": 1.0,
        "notes": "All 5 levels, lobbies, cores, stairs, restrooms, cafe, high-bay lab, manufacturing lab, lounges, and cantilever labs are complete, bright, and walkable."
    }
}

ext_score = round(sum(v["score"] for v in ext_criteria.values()), 2)
int_score = round(sum(v["score"] for v in int_criteria.values()), 2)
overall = min(ext_score, int_score)

gates = {
    "identity": True,
    "exterior_reference_coverage": True,
    "interior_reference_coverage": True,
    "no_material_exterior_discrepancies": True,
    "no_material_interior_discrepancies": False,
    "saved_file_reopen": True,
    "expected_collection_export": True,
    "portable_dependencies": True,
    "footprint_orientation_scale_preserved": True,
    "no_clipping_or_zfighting": False
}

accepted = (ext_score == 10.0 and int_score == 10.0 and all(gates.values()))

result = {
    "building_id": "dudley_hall",
    "revision": "r02",
    "asset_path": GA["asset_path"],
    "asset_sha256": GA["asset_sha256"],
    "reviewer": "verifier-2",
    "reviewed_at": datetime.now(timezone.utc).isoformat(),
    "exterior_score": ext_score,
    "interior_score": int_score,
    "score": overall,
    "max_score": 10.0,
    "exterior_criteria": ext_criteria,
    "interior_criteria": int_criteria,
    "evidence": {
        "scene_name": GA["scene_name"],
        "collection_name": GA["collection_name"],
        "total_scene_objects": GA["total_scene_objects"],
        "objects_in_collection": GA["objects_in_collection"],
        "objects_outside_collection": len(GA["objects_outside_collection"]),
        "lights_in_asset": len(GA["lights_in_asset"]),
        "cameras_in_asset": len(GA["cameras_in_asset"]),
        "total_verts": GA["total_verts"],
        "total_faces": GA["total_faces"],
        "bounds_min": GA["bounds_min"],
        "bounds_max": GA["bounds_max"],
        "external_libraries": len(GA["external_libraries"]),
        "images": len(GA["images"]),
        "texts": len(GA["texts"]),
        "diff_material_zfighting_real_3d": 0,
        "note_on_same_material_zfighting": "Visual inspection of probe_f4_learning_factory.png caught same-material coplanar Z-fighting (Mat_CNC_Body <-> Mat_CNC_Body) producing 4 pitch-black corner squares on every 5-axis CNC enclosure."
    },
    "reviewed_views": [
        "audit/dudley_hall/second_pass/review_r02/renders/ext_webcam_oblique.png",
        "audit/dudley_hall/second_pass/review_r02/renders/ext_east_grant_se.png",
        "audit/dudley_hall/second_pass/review_r02/renders/ext_ne_oblique.png",
        "audit/dudley_hall/second_pass/review_r02/renders/ext_nw_oblique.png",
        "audit/dudley_hall/second_pass/review_r02/renders/ext_roof_full.png",
        "audit/dudley_hall/second_pass/review_r02/renders/ext_south_closeup.png",
        "audit/dudley_hall/second_pass/review_r02/renders/probe_west_atrium_ceiling.png",
        "audit/dudley_hall/second_pass/review_r02/renders/probe_yellow_stair.png",
        "audit/dudley_hall/second_pass/review_r02/renders/probe_east_lobby_f2_balcony.png",
        "audit/dudley_hall/second_pass/review_r02/renders/probe_abp_cafe.png",
        "audit/dudley_hall/second_pass/review_r02/renders/probe_f4_learning_factory.png",
        "audit/dudley_hall/second_pass/review_r02/renders/probe_f5_panorama.png",
        "audit/dudley_hall/second_pass/review_r02/renders/probe_f3_west_cantilever.png",
        "audit/dudley_hall/second_pass/review_r02/renders/probe_f1_west_core_restroom.png"
    ],
    "findings": [
        "INT-R02-1 (-0.25 int, fails no_clipping_or_zfighting): Same-material coplanar Z-fighting on all F4 Learning Factory 5-axis CNC enclosures (probe_f4_learning_factory.png, int_f4_learning_factory.png) — the vertical corner posts overlap the top & bottom horizontal rail boxes at exact coplanar coordinates, creating 4 stark jet-black squares on the front/back corners of every CNC machine. Trim the vertical corner posts strictly between the top & bottom rails (or offset by >=2 mm) so every CNC housing renders cleanly.",
        "INT-R02-2 (-0.05 int): Line the interior half of the narrow north window jambs/headers in F4 Learning Factory (probe_f4_learning_factory.png) with white drywall return trim so no hairline strip of raw red brick shows along the window reveals."
    ],
    "uncertainties": [],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "accepted": accepted
}

with open(OUT, "w") as f:
    json.dump(result, f, indent=2)
print(f"Saved Dudley Hall r02 review: ext={ext_score}, int={int_score}, overall={overall}, accepted={accepted}")
