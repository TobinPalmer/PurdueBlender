import json, os
from datetime import datetime, timezone

OUT = os.path.abspath("audit/purdue_memorial_union/second_pass/review_r02/result.json")
GA = json.load(open("audit/purdue_memorial_union/second_pass/review_r02/geometry_audit.json"))

ext_criteria = {
    "windows_and_openings": {
        "score": 2.00,
        "max_score": 3.0,
        "notes": "Good overall multi-wing fenestration rhythm and recessed glazing, but South Tower portal fanlight and Room 320 5-light window lack curved Gothic cusped tracery/lancets (plain rectilinear grids); middle Great Hall window is oversized 3-tier pane rather than 2-tier 5-light window behind the tall carved limestone parapet screen; East Terrace first-floor arched windows lack cream Gothic tracery and second-floor windows use uniform 6x3 grids instead of grouped 3-part double-hung sashes; clipped/flat-topped arch trims with stray corner bars in Room 320 and floating black bar at SW vestibule junction."
    },
    "signature_architecture": {
        "score": 1.70,
        "max_score": 2.5,
        "notes": "South Entrance Tower massing and East Terrace balustrade are recognizable, but paired figurative limestone relief sculptures read as flat tombstones/pins with balls on top instead of carved Collegiate Gothic niches & standing collegiate figures; tower corners lack stepped brick quoins and crenellated limestone finials; twin 5-globe streetlamps are merged white blobby snowmen instead of fluted black cast-iron posts with 4 scrolled side globes + 1 center globe; SW vine pergola uses solid-green rectangular columns instead of dark-charcoal steel posts with trailing vines; terrace walls lack stepped stair/seating transitions."
    },
    "proportions_wings_roof_silhouette": {
        "score": 1.25,
        "max_score": 2.0,
        "notes": "Overall massing follows GIS FID 54 footprint (mean_d=0.92 m), but roof geometry is broken (giant bright-white triangular wedge/hole sticking out of the NW slate roof valley plus two detached narrow slate wall strips floating on the central flat roof instead of U-shaped pitched slate ballroom roofs and recessed lightwells) and GIS max boundary deviation is 7.683 m."
    },
    "material_color_trim_depth": {
        "score": 0.90,
        "max_score": 1.5,
        "notes": "Strong Collegiate Gothic brick/limestone/slate base palette, but 504 same-facing coplanar different-material Z-fighting overlaps (Brick<->Limestone 246, Brick<->Roof_Membrane 53, Brick<->Limestone_Interior 26, Limestone<->Plaza_Concrete 6, etc.) and overly smooth plaza/terrace concrete lacking coping depth."
    },
    "whole_building_consistency": {
        "score": 0.35,
        "max_score": 1.0,
        "notes": "CRITICAL: Wall-thickness-inset corner joins leave thick jet-black vertical corner slits on nearly every exterior corner (South Tower, West Tower NW, East Courtyard, SW vestibule) PLUS two massive full-height open daylight holes straight through the exterior wall envelope (inner East Courtyard corner and SW 4-bay-to-South-Gable junction)."
    }
}

int_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "score": 1.60,
        "max_score": 3.0,
        "notes": "Four programmatic floors with recognizable major rooms, but two full-height open exterior wall holes show outside sky/ground directly from inside Great Hall NE arch/mezzanine and East Main Lounge; Ground Floor NW wing is a pitch-black unlit void missing Rack & Roll/NW rooms from the 2026 official PMU Ground Floor map; Ground Floor Marketplace is a vast barren white plane with 6 glowing white stall boxes; secondary stairs (Hail Purdue & F2 Degas) climb straight into solid un-cut ceiling slabs."
    },
    "architectural_structure": {
        "score": 1.00,
        "max_score": 2.5,
        "notes": "Broken stairs & railings across levels: Grand Double Staircase has disconnected vertical sticks with no continuous sloped handrail, crooked chunky F3 bars, and plain wooden fence pickets instead of pierced Art Deco bronze mezzanine railings; Ground Hail Purdue and F2 Degas stairs have floating treads with horizontal black bars poking across steps into thin air. Raw exterior red brick is exposed on interior walls across North Ballroom, East/West Main Lounges, 8Eleven Bistro, F2 Anniversary/Corridor, Room 320, Ground Fireside, and Great Hall blind arch instead of oak wainscot/plaster/limestone. Stark black vertical corner gaps inside Vaulted Concourse and F2 Degas corridor; bare wall cutouts lacking door frames/leaves."
    },
    "signature_spaces_and_furnishings": {
        "score": 0.90,
        "max_score": 2.0,
        "notes": "Crude placeholder landmarks and Minecraft-block furniture: Ground stained glass is a flat pastel Voronoi rectangle protruding above its black arch frame with no 'PURDUE UNIVERSITY FOUNDED 1869' carved limestone base; Great Hall clock is a blank glowing cube, flags are rigid boards, and Campus Scale Model is 5 red cubes on a green slab; Fireside and Main Lounge fireplaces are solid boxes with no firebox/hearth/fire; lounge sofas/armchairs are 4-cube blocks; Ballroom chairs have 25 cm thick solid cube backs around opaque drum tables; 8Eleven bar has no back-bar bottles/shelving/lighting; Hail Purdue Stage is a dark glossy box."
    },
    "interior_materials_lighting_realism": {
        "score": 0.55,
        "max_score": 1.5,
        "notes": "20 native lights exist but illumination is wildly uneven (pitch-black Ground NW rooms, dark/underlit Hail Purdue, 8Eleven bar, and F2 Degas corridor vs blown-out flat white ceiling boxes and East Terrace column bands); mirror-gloss plastic floors instead of checkered slate/terrazzo borders and hardwood ballroom planks; East Terrace columns lack paneled oak bases and dark marble plinths; coplanar interior Z-fighting (Limestone_Interior<->Warm_Plaster 30, Limestone_Interior<->Quarter_Oak 15, Quarter_Oak<->Warm_Plaster 11)."
    },
    "whole_interior_completeness_walkthrough": {
        "score": 0.35,
        "max_score": 1.0,
        "notes": "Open sky/ground wall holes visible from inside hero rooms, solid ceilings capping stairs, pitch-black unlit Ground NW wing, barren Marketplace, and raw brick interiors break walkthrough realism immediately outside select Great Hall hero angles."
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
    "footprint_orientation_scale_preserved": False,
    "no_clipping_or_zfighting": False
}

accepted = (ext_score == 10.0 and int_score == 10.0 and all(gates.values()))

result = {
    "building_id": "purdue_memorial_union",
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
        "external_libraries": len(GA["external_libraries"]),
        "images": len(GA["images"]),
        "texts": len(GA["texts"]),
        "note_on_glass_raycast": "45/389 glass centers hit limestone mullions at 17.5-37.5 mm in front of continuous window glass panes (mullion placement, not brick blockage)."
    },
    "reviewed_views": [
        "audit/purdue_memorial_union/second_pass/review_r02/renders/ext_roof_full.png",
        "audit/purdue_memorial_union/second_pass/review_r02/renders/ext_south_tower_closeup.png",
        "audit/purdue_memorial_union/second_pass/review_r02/renders/ext_east_terrace_closeup.png",
        "audit/purdue_memorial_union/second_pass/review_r02/renders/ext_sw_oblique_closeup.png",
        "audit/purdue_memorial_union/second_pass/review_r02/renders/ext_east_courtyard_oblique.png",
        "audit/purdue_memorial_union/second_pass/review_r02/renders/ext_nw_oblique.png",
        "audit/purdue_memorial_union/second_pass/review_r02/renders/probe_great_hall_ne_gap.png",
        "audit/purdue_memorial_union/second_pass/review_r02/renders/probe_grand_stair_mezzanine.png",
        "audit/purdue_memorial_union/second_pass/review_r02/renders/probe_east_main_lounge.png",
        "audit/purdue_memorial_union/second_pass/review_r02/renders/probe_ground_fireside_market.png",
        "audit/purdue_memorial_union/second_pass/review_r02/renders/probe_ground_hail_purdue.png",
        "audit/purdue_memorial_union/second_pass/review_r02/renders/probe_north_ballroom.png",
        "audit/purdue_memorial_union/second_pass/review_r02/renders/probe_8eleven_boiler_bar.png",
        "audit/purdue_memorial_union/second_pass/review_r02/renders/probe_f2_degas_corridor.png",
        "audit/purdue_memorial_union/second_pass/review_r02/renders/probe_f3_tower_room320.png",
        "audit/purdue_memorial_union/second_pass/review_r02/renders/probe_ground_nw_rooms.png"
    ],
    "findings": [
        "CRITICAL [EXT+INT]: Full-height open wall holes straight to outside sky/ground at inner East Courtyard corner (visible in ext_east_courtyard_oblique.png, probe_great_hall_ne_gap.png, and Great Hall upper mezzanine) and SW 4-bay-to-South-Gable junction (ext_sw_oblique_closeup.png & probe_east_main_lounge.png), plus jet-black vertical corner gaps on nearly all exterior & interior wall corners (South Tower, West Tower NW, Vaulted Concourse, F2 Degas corridor).",
        "CRITICAL [EXT]: Broken roof geometry in ext_roof_full.png & ext_nw_oblique.png — giant bright-white triangular wedge/hole protruding from NW slate roof valley and two detached floating narrow slate strips on the central flat roof instead of PMU's U-shaped pitched slate ballroom roofs and recessed lightwells (aerial_world_imagery.png).",
        "HIGH [EXT+INT]: 504 same-facing coplanar different-material Z-fighting overlaps (Brick<->Limestone: 246, Brick<->Roof_Membrane: 53, Limestone_Interior<->Warm_Plaster: 30, Brick<->Limestone_Interior: 26, Limestone_Interior<->Quarter_Oak: 15, etc.); GIS max boundary deviation is 7.683 m (mean 0.92 m).",
        "HIGH [EXT]: South Tower signature details inaccurate vs purdue_2025_RJR6756-1.jpg & dd_02.jpg — paired limestone reliefs look like tombstones/pins with balls, portal fanlight & Room 320 5-light window lack curved Gothic cusped tracery, middle Great Hall window is oversized 3-tier instead of 2-tier 5-light behind a tall carved limestone parapet screen, twin 5-globe streetlamps are merged white blobby snowmen, and tower corners lack stepped brick quoins & limestone finials.",
        "HIGH [EXT]: East Terrace 5-bay arched windows lack cream Gothic tracery, second-floor windows use uniform 6x3 grids instead of grouped 3-part double-hung sashes (rea_main.jpg), SW vine pergola uses solid-green rectangular posts instead of charcoal steel with trailing vines (purdue_Purdue_32.jpg), and terrace retaining walls lack stepped stair/seating transitions.",
        "CRITICAL [INT]: Broken staircases & railings — Grand Double Staircase has disconnected vertical sticks with no sloped handrail, crooked F3 bars, and plain wood fence pickets instead of pierced Art Deco bronze railings (dd_05.jpg); Ground Hail Purdue stair and F2 Degas stair have floating steps with horizontal black bars poking into thin air AND climb directly into solid un-cut ceiling slabs.",
        "CRITICAL [INT]: Raw exterior red brick exposed on interior walls throughout North Ballroom, East/West Main Lounges, 8Eleven Bistro, F2 Anniversary/Corridor, Room 320, Ground Fireside, and Great Hall blind arch instead of oak wainscoting, warm plaster, and Indiana limestone trim (dd_03.jpg).",
        "HIGH [INT]: Placeholder landmarks & Minecraft-block furniture — Ground stained glass is a flat Voronoi pastel rectangle sticking above its arch frame with no 'PURDUE UNIVERSITY FOUNDED 1869' carved limestone base (workshop_02.jpg); Great Hall clock is a glowing white cube, flags are rigid boards, Campus Scale Model is 5 red cubes; fireplaces are solid boxes with no firebox/hearth/flame; sofas/armchairs are 4-cube blocks; Ballroom chairs have 25 cm cube backs around opaque cylindrical drum tables; 8Eleven bar lacks back-bar shelves/bottles/mirrors/lighting; Hail Purdue Stage is an unlit dark box.",
        "HIGH [INT]: Unfinished/unlit zones & plastic materials — Ground Floor NW wing is a pitch-black void (probe_ground_nw_rooms.png), Marketplace is a barren white floor with 6 glowing white stall boxes (cutaway_ground_floor.png), Hail Purdue/8Eleven/F2 Degas are dim/underlit while East Terrace column bands blow out to flat white, and floors are featureless mirror-gloss plastic instead of checkered slate/terrazzo borders and oak plank ballrooms."
    ],
    "uncertainties": [
        "Hotel separation along the eastern boundary of GIS FID 54 may explain part of the 7.683 m max GIS vertex distance; builder should confirm exact East/NE perimeter alignment against GIS FID 54."
    ],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "accepted": accepted
}

with open(OUT, "w") as f:
    json.dump(result, f, indent=2)
print(f"Saved PMU review result: ext={ext_score}, int={int_score}, overall={overall}, accepted={accepted}")
