import json, os
from datetime import datetime, timezone

OUT = os.path.abspath("audit/purdue_memorial_union/second_pass/review_r03/result.json")
GA = json.load(open("audit/purdue_memorial_union/second_pass/review_r03/geometry_audit.json"))

ext_criteria = {
    "windows_and_openings": {
        "score": 2.80,
        "max_score": 3.0,
        "notes": "Huge upgrade: curved Gothic cusped tracery on South Tower portal fanlight, Room 320 5-light window, and East Terrace/SW 1F arched windows, plus grouped 3-part double-hung 2F sashes and 2-tier 5-light Great Hall window. Deducted -0.20 for small dark triangular spandrel notches at the upper corners of the East Terrace 1F & SE Gable arched windows (ext_east_terrace_closeup.png) and Room 320 arch corners."
    },
    "signature_architecture": {
        "score": 2.50,
        "max_score": 2.5,
        "notes": "Excellent Collegiate Gothic South Tower with paired figurative relief niches, stepped brick quoins & crenellated finials, fluted black cast-iron 5-globe streetlamps, vertical-ribbed Great Hall parapet screen, charcoal steel vine-wrapped SW pergola, and stepped terrace seating walls."
    },
    "proportions_wings_roof_silhouette": {
        "score": 1.80,
        "max_score": 2.0,
        "notes": "NW white roof wedge eliminated, U-shaped slate ballroom roofs + lightwell + skylight monitor + GIS East Courtyard service bay/loading tower cleanly added (gis_mean_dist_m=0.792 m). Deducted -0.20 for open dark triangular attic gable ends behind the South Tower / central ballroom slate ridges (ext_east_courtyard_oblique.png, ext_nw_oblique.png) and a thin red-brick vertical sliver at the South Tower NE flat-roof junction (ext_roof_full.png)."
    },
    "material_color_trim_depth": {
        "score": 1.50,
        "max_score": 1.5,
        "notes": "Rich Collegiate Gothic brick, Indiana limestone, dark slate, and ZERO same-facing coplanar Z-fighting overlaps across all 151,883 faces!"
    },
    "whole_building_consistency": {
        "score": 0.95,
        "max_score": 1.0,
        "notes": "East Courtyard and NW/SW corners are watertight and cohesive; minor -0.05 for the open attic gable ends and South Tower NE roof junction sliver."
    }
}

int_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "score": 2.75,
        "max_score": 3.0,
        "notes": "Complete walkable 4-level interior including finished Ground NW wing, Rack & Roll 10 bowling lanes, cut stairwell openings across F1/F2, Great Hall, Ballrooms, 8Eleven Bar, Degas Corridor, and Room 320. Deducted -0.25 for the daylight sky gap leaking along both upper eaves of the Great Hall coffered ceiling (probe_great_hall_ne_gap.png, int_great_hall_north.png) and tiny sky sliver at top of Main Lounge SW re-entrant pier (probe_east_main_lounge.png)."
    },
    "architectural_structure": {
        "score": 2.00,
        "max_score": 2.5,
        "notes": "Massive upgrade: continuous sloped oak stringers/bronze handrails, pierced Art Deco bronze mezzanine railings, oak wainscot + warm plaster across Ballrooms, 8Eleven, Degas Corridor, Hail Purdue, and Room 320. Deducted -0.35 for the raw exterior red brick corner pier with a full-height vertical black slit AND upper horizontal raw brick strip still exposed inside the Main Lounge (probe_east_main_lounge.png), -0.10 for top-corner arch spandrel cutouts inside Room 320 (probe_f3_tower_room320.png), and -0.05 for Ground NW corridor doors swinging out into the hallway (int_ground_nw_rooms.png)."
    },
    "signature_spaces_and_furnishings": {
        "score": 1.75,
        "max_score": 2.0,
        "notes": "Wonderful North Ballroom (oak planks, pleated linen tables, slim chairs), illuminated mirrored 8Eleven Boiler Bar w/ 45 colored bottles, 16-building Campus Scale Model, walnut Great Hall clock dial, Ground Stained Glass inside limestone arch, recessed hearths, paneled oak columns w/ marble plinths, and 10 bowling lanes. Deducted -0.15 for bare dark Marketplace food stalls lacking counter equipment/illuminated menu boards (probe_ground_fireside_market.png) and -0.10 for jagged stair-stepped hanging flags in Great Hall (probe_great_hall_ne_gap.png)."
    },
    "interior_materials_lighting_realism": {
        "score": 1.30,
        "max_score": 1.5,
        "notes": "44 native Cycles lights with zero visible light cards, checkered terrazzo, oak plank ballrooms, and 0 coplanar z-fighting overlaps. Deducted -0.20 because the Ground Floor Marketplace food stalls & menu boards render very dark/shadowed under 100% native lighting (probe_ground_fireside_market.png)."
    },
    "whole_interior_completeness_walkthrough": {
        "score": 0.90,
        "max_score": 1.0,
        "notes": "Huge leap to near-complete walkthrough consistency; deducted -0.10 for the Great Hall eave sky slits and Main Lounge SW brick pier/black slit."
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
    "building_id": "purdue_memorial_union",
    "revision": "r03",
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
        "gis_max_dist_m": GA["gis_max_dist_m"],
        "gis_mean_dist_m": GA["gis_mean_dist_m"],
        "same_facing_zfighting_total": GA["same_facing_zfighting_total"],
        "external_libraries": len(GA["external_libraries"]),
        "images": len(GA["images"]),
        "texts": len(GA["texts"])
    },
    "reviewed_views": [
        "audit/purdue_memorial_union/second_pass/review_r03/renders/ext_roof_full.png",
        "audit/purdue_memorial_union/second_pass/review_r03/renders/ext_south_tower_closeup.png",
        "audit/purdue_memorial_union/second_pass/review_r03/renders/ext_east_terrace_closeup.png",
        "audit/purdue_memorial_union/second_pass/review_r03/renders/ext_sw_oblique_closeup.png",
        "audit/purdue_memorial_union/second_pass/review_r03/renders/ext_east_courtyard_oblique.png",
        "audit/purdue_memorial_union/second_pass/review_r03/renders/ext_nw_oblique.png",
        "audit/purdue_memorial_union/second_pass/review_r03/renders/probe_great_hall_ne_gap.png",
        "audit/purdue_memorial_union/second_pass/review_r03/renders/probe_grand_stair_mezzanine.png",
        "audit/purdue_memorial_union/second_pass/review_r03/renders/probe_east_main_lounge.png",
        "audit/purdue_memorial_union/second_pass/review_r03/renders/probe_ground_fireside_market.png",
        "audit/purdue_memorial_union/second_pass/review_r03/renders/probe_ground_hail_purdue.png",
        "audit/purdue_memorial_union/second_pass/review_r03/renders/probe_north_ballroom.png",
        "audit/purdue_memorial_union/second_pass/review_r03/renders/probe_8eleven_boiler_bar.png",
        "audit/purdue_memorial_union/second_pass/review_r03/renders/probe_f2_degas_corridor.png",
        "audit/purdue_memorial_union/second_pass/review_r03/renders/probe_f3_tower_room320.png"
    ],
    "findings": [
        "EXT-R03-1 (-0.25 ext): Seal open dark triangular attic gable ends behind the South Tower / South-Central slate roof and on the South-facing ends of the two central ballroom slate ridges (ext_east_courtyard_oblique.png, ext_nw_oblique.png), plus close the thin red-brick vertical sliver at the South Tower NE flat-roof junction (ext_roof_full.png).",
        "EXT-R03-2 (-0.20 ext / -0.10 int): Fill the tiny dark triangular corner notches at the arch springlines of the East Terrace 1F & SE Gable arched windows (ext_east_terrace_closeup.png) and the matching top-left/top-right rectangular interior spandrel pockets behind Room 320's arched window (probe_f3_tower_room320.png).",
        "INT-R03-1 (-0.50 int): In Main Lounge (probe_east_main_lounge.png, x ~ -11, y ~ -40), seal the tiny sky sliver & full-height vertical pitch-black slit on the SW re-entrant corner pier and clad both that raw red brick pier AND the horizontal raw red brick strip above the 4-bay window plaster wall in smooth warm plaster + oak wainscoting.",
        "INT-R03-2 (-0.35 int): Seal the blue daylight sky gap leaking along both upper eaves between the Great Hall coffered ceiling and limestone arcade walls (probe_great_hall_ne_gap.png, int_great_hall_north.png), and smooth the jagged stair-stepped US & Indiana hanging flags into clean fabric banners.",
        "INT-R03-3 (-0.45 int): Brighten Ground Floor Marketplace food stalls under 100% native lighting with warm under-canopy task lights, illuminated menu boards, and counter displays/equipment (probe_ground_fireside_market.png); swing Ground NW corridor doors inward into rooms so the hallway is clear (int_ground_nw_rooms.png)."
    ],
    "uncertainties": [],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "accepted": accepted
}

with open(OUT, "w") as f:
    json.dump(result, f, indent=2)
print(f"Saved PMU r03 review: ext={ext_score}, int={int_score}, overall={overall}, accepted={accepted}")
