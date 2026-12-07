import json, os
from datetime import datetime, timezone

OUT = os.path.abspath("audit/dudley_hall/second_pass/review_r01/result.json")
GA = json.load(open("audit/dudley_hall/second_pass/review_r01/geometry_audit.json"))

ext_criteria = {
    "windows_and_openings": {
        "score": 2.55,
        "max_score": 3.0,
        "notes": "Superb 12-bay sawtooth south curtainwall with accurate 3-tier terracotta louver density gradient, crisp West Cantilever curtainwall, and clean north/west glazing. Deducted -0.45 because the South brick face of the East Grant St Brick Pavilion (next to Bay 12) has a huge 4-story glass window cut out of it, whereas real reference photos (bsa_project_story.pdf pp. 2 & 11) show that South brick face is SOLID brick with only ONE tall recessed vertical glass slot on the East Grant St face, plus minor glass-edge overlaps with Floor 1 slab / EPDM roof."
    },
    "signature_architecture": {
        "score": 2.25,
        "max_score": 2.5,
        "notes": "Iconic SW zinc cantilever, 11 pale zinc vertical sawtooth fins, terracotta brise-soleil, rooftop HVAC duct + 3 exhaust stacks + 2 penthouses, and East Grant St brick volume are immediately recognizable. Deducted -0.25 for two awkward round concrete columns clustered ~1 m apart at the recessed SE corner lobby under the East Brick Pavilion (ext_east_grant_se.png) and slight fascia step mismatch where the Floor 5 setback meets the West Cantilever box."
    },
    "proportions_wings_roof_silhouette": {
        "score": 1.75,
        "max_score": 2.0,
        "notes": "Exact manifest campus world coordinates and strong 5-story + rooftop mechanical proportions. Deducted -0.25 because the Floor 5 setback zinc parapet steps UP higher than the West Cantilever Zinc Box top fascia (in purdue_webcam_south_2023_06_19.jpg they align flush at the same top elevation), red brick bleeds coplanarly through the North roof parapet coping (ext_roof_full.png), and GIS max vertex distance is 5.835 m (mean 0.871 m; verify recessed entry vs upper overhang alignment)."
    },
    "material_color_trim_depth": {
        "score": 1.15,
        "max_score": 1.5,
        "notes": "Crisp pale zinc cladding panels, warm terracotta louvers, and dark bronze/charcoal mullions. Deducted -0.20 for 264 same-facing coplanar different-material Z-fighting overlaps (including zinc fins/curtainwall/brick/EPDM roof coping) and -0.15 because the brick reads overly pale dusty salmon-pink compared to Purdue's richer warm red-brown brick (bsa_project_story.pdf p. 2 & purdue_webcam_south_2023_06_19.jpg)."
    },
    "whole_building_consistency": {
        "score": 0.90,
        "max_score": 1.0,
        "notes": "Highly cohesive across SW, South, NW, NE, and rooftop views; minor deduction (-0.10) for North parapet brick bleed-through in ext_roof_full.png and East Brick Pavilion south-face glazing discrepancy."
    }
}

int_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "score": 2.35,
        "max_score": 3.0,
        "notes": "Faithful 5-floor programmatic zoning aligned to BSA floor plans (West Atrium, Yellow Stair, abp Cafe, High-Bay Construction Lab + green catwalk, East Lobby, F3 Teal Lounge, F4 Learning Factory, F5 Panorama Gallery, West Cantilever labs). Deducted -0.35 for East Lobby Floor 2 door opening straight into the white mezzanine guardrail with only a ~30 cm ledge (probe_east_lobby_f2_door.png), and -0.30 for unsealed black ceiling voids in the West Atrium / stairwell (probe_west_atrium_ceiling.png, probe_yellow_stair_clip.png) plus solid black unmodeled core void blocks in the 5 floor cutaways."
    },
    "architectural_structure": {
        "score": 1.50,
        "max_score": 2.5,
        "notes": "Strong fluted oak elevator cores, structural grid, and glass lab walls, but three major structural/clipping defects: (1) Yellow Monumental Staircase flights & guardrails clip into the yellow core wall and lower landing corners (probe_yellow_stair_clip.png, int_yellow_stair.png); (2) raw exterior red brick is exposed inside F4 Learning Factory and West Atrium perimeter walls instead of crisp white drywall (probe_f4_learning_factory.png, probe_west_atrium_ceiling.png vs bsa_N248.jpg & bsa_N277.jpg); (3) dark teal ceiling baffles in F5 Panorama Gallery clip directly through the concrete columns (probe_f5_panorama.png), and all round concrete columns & ottomans are coarse 12-sided flat-shaded polygons."
    },
    "signature_spaces_and_furnishings": {
        "score": 1.25,
        "max_score": 2.0,
        "notes": "Great coverage of signature spaces, but clear visual gaps against BSA photos: (1) abp Cafe (int_abp_cafe.png vs bsa_N283.jpg) has concrete floor instead of warm wood planks, round cafe tables + lollipop stools instead of rectangular white high-top communal tables + 4-leg molded white stools, and white-with-yellow 'abp' sign instead of bright yellow disk with white 'abp' lettering; (2) Yellow Stair lacks the suspended black rectangular LED halo luminaire (bsa_N286.jpg) and clear floor numeral '1'; (3) F4 Learning Factory CNC machines are plain dark-grey cubes with glowing blue stickers and stick robot arms (probe_f4_learning_factory.png vs bsa_N248.jpg); (4) lounge & lab chairs are rigid L-slabs without curved backs/armrests or desk keyboards/mice (probe_f5_panorama.png, probe_f3_west_cantilever.png vs bsa_N299.jpg)."
    },
    "interior_materials_lighting_realism": {
        "score": 1.00,
        "max_score": 1.5,
        "notes": "16 native interior area lights provide solid general daylight+LED readability. Deducted -0.25 for 264 coplanar Z-fighting overlaps (Concrete_Polished<->Dark_Steel 54, Carpet_Blue<->Dark_Steel 46, Concrete_Polished<->Concrete_Raw 33, Carpet_Blue<->Concrete_Polished 8, etc.), -0.15 for flat-shaded faceted columns/ottomans and pitch-black unsealed ceiling pockets above the West Atrium, and -0.10 for Floor 1 interior glass intersecting a white wall at (236.6, -25.8, 1.97) plus floating translucent panel beside East Lobby Floor 1 door."
    },
    "whole_interior_completeness_walkthrough": {
        "score": 0.75,
        "max_score": 1.0,
        "notes": "All 5 floors are populated and aligned to exterior glass, but the unwalkable East Lobby F2 door-to-guardrail ledge, unsealed West Atrium black ceiling hole, Yellow Stair clipping, and solid black void service cores in floor plans break walkthrough polish."
    }
}

ext_score = round(sum(v["score"] for v in ext_criteria.values()), 2)
int_score = round(sum(v["score"] for v in int_criteria.values()), 2)
overall = min(ext_score, int_score)

gates = {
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
}

accepted = (ext_score == 10.0 and int_score == 10.0 and all(gates.values()))

result = {
    "building_id": "dudley_hall",
    "revision": "r01",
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
        "objects_in_collection": GA["objects_in_collection"],
        "objects_outside_collection": len(GA["objects_outside_collection"]),
        "lights_in_asset": len(GA["lights_in_asset"]),
        "cameras_in_asset": len(GA["cameras_in_asset"]),
        "total_verts": GA["total_verts"],
        "total_faces": GA["total_faces"],
        "bounds_min": GA["bounds_min"],
        "bounds_max": GA["bounds_max"],
        "gis_max_dist_m": GA["gis_max_dist_m"],
        "gis_mean_dist_m": GA["gis_mean_dist_m"],
        "same_facing_zfighting_total": GA["same_facing_zfighting_total"],
        "same_facing_zfighting_top_pairs": dict(list(GA["same_facing_zfighting_pairs"].items())[:10]),
        "blocked_glass_count": GA["blocked_glass_count"],
        "glass_checked": GA["glass_checked"],
        "external_libraries": len(GA["external_libraries"]),
        "images": len(GA["images"]),
        "texts": len(GA["texts"])
    },
    "reviewed_views": [
        "audit/dudley_hall/second_pass/review_r01/renders/ext_sw_hero.png",
        "audit/dudley_hall/second_pass/review_r01/renders/ext_webcam_oblique.png",
        "audit/dudley_hall/second_pass/review_r01/renders/ext_south_closeup.png",
        "audit/dudley_hall/second_pass/review_r01/renders/ext_east_grant_se.png",
        "audit/dudley_hall/second_pass/review_r01/renders/ext_ne_oblique.png",
        "audit/dudley_hall/second_pass/review_r01/renders/ext_nw_oblique.png",
        "audit/dudley_hall/second_pass/review_r01/renders/ext_roof_full.png",
        "audit/dudley_hall/second_pass/review_r01/renders/probe_west_atrium_ceiling.png",
        "audit/dudley_hall/second_pass/review_r01/renders/probe_yellow_stair_clip.png",
        "audit/dudley_hall/second_pass/review_r01/renders/probe_east_lobby_f2_door.png",
        "audit/dudley_hall/second_pass/review_r01/renders/probe_highbay_catwalk.png",
        "audit/dudley_hall/second_pass/review_r01/renders/probe_f4_learning_factory.png",
        "audit/dudley_hall/second_pass/review_r01/renders/probe_f5_panorama.png",
        "audit/dudley_hall/second_pass/review_r01/renders/probe_f3_west_cantilever.png"
    ],
    "findings": [
        "HIGH [EXT]: East Grant St Brick Pavilion South face (ext_east_grant_se.png vs bsa_project_story.pdf pp. 2 & 11) should be SOLID brick next to sawtooth Bay 12 — remove the huge 4-story glass window cut out of the South brick face (keep only the single tall recessed glass bay on the East Grant St face); clean up the two awkwardly clustered round columns at the recessed SE corner; deepen pale salmon-pink brick to Purdue's warmer red-brown brick.",
        "MEDIUM [EXT]: Align the Floor 5 setback zinc fascia flush with the top band of the West Cantilever Zinc Box (ext_webcam_oblique.png vs purdue_webcam_south_2023_06_19.jpg) rather than stepping higher; fix red brick coplanar bleed-through on the North roof parapet coping (ext_roof_full.png).",
        "CRITICAL [INT]: Seal pitch-black unmodeled ceiling voids in the West Atrium & above Yellow Stairwell (probe_west_atrium_ceiling.png, probe_yellow_stair_clip.png) with the finished white acoustic baffle ceiling grid (bsa_N277.jpg), and enclose/finish the black void service/restroom cores visible in all 5 floor plans.",
        "CRITICAL [INT]: Fix Yellow Monumental Staircase flight/guardrail/core-wall clipping (probe_yellow_stair_clip.png, int_yellow_stair.png), add the suspended black rectangular LED halo luminaire (bsa_N286.jpg), and make floor numeral '1' cleanly visible.",
        "CRITICAL [INT]: Fix East Lobby Floor 2 door-to-guardrail collision (probe_east_lobby_f2_door.png — oak door opens straight into the mezzanine guardrail on a ~30 cm ledge; widen the landing/reposition door) and remove the stray translucent panel beside the Floor 1 door below it.",
        "HIGH [INT]: Remove raw exterior red brick from interior walls in F4 Learning Factory & West Atrium (probe_f4_learning_factory.png, probe_west_atrium_ceiling.png vs crisp white drywall in bsa_N248.jpg & bsa_N277.jpg).",
        "HIGH [INT]: Fix dark teal acoustic ceiling baffles clipping straight through concrete columns in F5 Panorama Gallery (probe_f5_panorama.png), and upgrade all round concrete columns & ottomans from coarse 12-sided flat-shaded meshes to smooth-shaded >= 32-segment cylinders.",
        "HIGH [INT]: Match abp Cafe to bsa_N283.jpg (warm wood plank floor instead of concrete, long rectangular white high-top communal tables + 4-leg white molded stools instead of round tables/lollipop pucks, bright yellow circular disk with white 'abp' lettering instead of white disk with yellow text).",
        "HIGH [INT]: Upgrade F4 Learning Factory CNC machines & robot arms beyond plain dark cubes/yellow sticks (probe_f4_learning_factory.png vs bsa_N248.jpg) and replace flat L-slab lounge/lab chairs with curved ergonomic/swivel seating + desk keyboards/mice (bsa_N299.jpg).",
        "HIGH [EXT+INT]: Eliminate all 264 same-facing coplanar different-material Z-fighting overlaps (Concrete_Polished<->Dark_Steel 54, Carpet_Blue<->Dark_Steel 46, Concrete_Polished<->Concrete_Raw 33, Concrete_Raw<->Curtainwall_Frame 17, Concrete_Polished<->Zinc_Cladding 15, Concrete_Polished<->Purdue_Brick 13, etc.) and resolve the 17 blocked/intersecting glass edges (including Floor 1 glass hitting Mat_Wall_White at (236.6, -25.8, 1.97))."
    ],
    "uncertainties": [
        "GIS FID 432 max vertex distance is 5.835 m (mean 0.871 m) at Z in [0.5, 3.5] m; likely reflects the cantilevered West Zinc Box & recessed ground-floor entries relative to the roof-outline GIS polygon, while overall world-coordinate bounds match modular/manifest.json."
    ],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "accepted": accepted
}

with open(OUT, "w") as f:
    json.dump(result, f, indent=2)
print(f"Saved Dudley Hall r01 review result: ext={ext_score}, int={int_score}, overall={overall}, accepted={accepted}")
