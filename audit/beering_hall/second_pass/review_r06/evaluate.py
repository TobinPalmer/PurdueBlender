import json, os
from datetime import datetime, timezone

OUT = os.path.abspath("audit/beering_hall/second_pass/review_r06/result.json")
GA = json.load(open("audit/beering_hall/second_pass/review_r06/geometry_audit.json"))

ext_criteria = {
    "windows_and_openings": {
        "score": 3.00,
        "max_score": 3.0,
        "notes": "Perfect! Continuous 4-story South Office Bar glazed bays with dark spandrel panels & bronze transoms, 0/510 blocked exterior glass panes, widely separated Central Tower F6 West flanking windows, centered recessed East F6/F7 windows with finished plaster alcoves, 3-bay East tower clerestory louvers, and crisp cross-medallion small windows."
    },
    "signature_architecture": {
        "score": 2.50,
        "max_score": 2.5,
        "notes": "Perfect! Smooth 96-segment white Rotunda inset cleanly inside the curved SE brick bay coping with overhanging fascia crown, crisp 3D extruded gold South/North portal lettering with double stepped piers & vertical lanterns, clean 3-pilaster Central Tower limestone frame with zero horizontal crossbars, and pale precast 7F penthouse with vertical panel joints & angled downspout elbows."
    },
    "proportions_wings_roof_silhouette": {
        "score": 2.00,
        "max_score": 2.0,
        "notes": "Perfect! Exact GIS FID 251 footprint & +0.29 deg orientation (mean=0.222 m, max=0.968 m) and 2018 Indiana LiDAR peak (36.15 m); seamless unified Semicircle+Courtyard Connector TPO roof; sealed 4-sided West Roof flat well with flush recessed mechanical louver grate; cleanly mitered West Wing eave corners."
    },
    "material_color_trim_depth": {
        "score": 1.50,
        "max_score": 1.5,
        "notes": "Perfect! Exact Purdue brick, Indiana limestone band count (including Floor 3 West Wing lintel band below eave and refined Semicircle F2 band), terracotta hipped tile roofs, dark bronze glazing frames, and zero visible exterior z-fighting."
    },
    "whole_building_consistency": {
        "score": 1.00,
        "max_score": 1.0,
        "notes": "100% cohesive across all 8 independent exterior verification views (roof ortho, SE/Rotunda, Tower SW, Penthouse East, South Portal, SW Wing, Courtyard Connector, NE Oblique) and all 25 builder renders."
    }
}

int_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "score": 2.95,
        "max_score": 3.0,
        "notes": "All 7 floors cleanly partitioned, furnished, and aligned to BOT Oct 2022 plans & exterior glazing (0/510 blocked glass; full BRNG 2290, BRNG 2280, F1 SE Classroom 1260, Restrooms, NE Classrooms, Copy/Break Lounges, hollowed 7F Central Tower Dean offices & elevator lobby). Tiny -0.05 for the small unsealed black ceiling notch at Vision 21 NW corner beside the cherry door frame (probe_f7_rotunda_floor_door.png)."
    },
    "architectural_structure": {
        "score": 2.15,
        "max_score": 2.5,
        "notes": "Enclosed lit stairwells with cut floor/ceiling slabs & continuous sloped stainless rails, brushed stainless 4-elevator core, inward-swinging doors, enclosed F1 semicircular advising offices, sealed BRNG 2280 chord wall, and split painted-plaster window reveals across classrooms/offices. Deducted -0.25 for the stark black triangular ceiling & carpet floor sliver where the Office Bar meets the Curved SE Conference Room arc (probe_f4_se_curved_suite.png), and -0.10 for exposed raw exterior red brick above/flanking the West portal wall at the end of the 7F Penthouse Gallery (probe_f7_corridor_west.png)."
    },
    "signature_spaces_and_furnishings": {
        "score": 2.00,
        "max_score": 2.0,
        "notes": "Outstanding! Main Lobby 3D extruded gold lettering + curved oak desk + slim LCD monitors + wainscoting; Vision 21 spotless navy carpet + 12 sculpted 5-star executive leather chairs + cherry/inlaid-brass table + brass ring chandelier; BRNG 2280 & BRNG 2290 sculpted cherry AV lecterns, chalkboards/whiteboards, dual screens, 64-batten acoustic walls."
    },
    "interior_materials_lighting_realism": {
        "score": 1.45,
        "max_score": 1.5,
        "notes": "100% pure native emissive lighting renders brightly and evenly across lobbies, corridors, classrooms, auditoriums, conference rooms, stairwells, and Vision 21 with zero added lights. Deducted -0.05 for raw brick material showing on the 7F Executive Gallery West portal header wall."
    },
    "whole_interior_completeness_walkthrough": {
        "score": 0.90,
        "max_score": 1.0,
        "notes": "Virtually spotless across all 7 floors; deducted -0.10 for the curved SE conference suite floor/ceiling triangular gap (probe_f4_se_curved_suite.png) and tiny Vision 21 NW corner soffit notch."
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
    "building_id": "beering_hall",
    "revision": "r06",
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
        "cameras_in_asset": len(GA["cameras_in_asset"]),
        "lights_in_asset": len(GA["lights_in_asset"]),
        "total_verts": GA["total_verts"],
        "total_faces": GA["total_faces"],
        "bounds_min": GA["bounds_min"],
        "bounds_max": GA["bounds_max"],
        "gis_max_dist_m": GA["gis_max_dist_m"],
        "gis_mean_dist_m": GA["gis_mean_dist_m"],
        "ext_glass_checked": GA["ext_glass_checked"],
        "blocked_ext_glass_count": GA["blocked_ext_glass_count"],
        "external_libraries": len(GA["external_libraries"]),
        "images": len(GA["images"]),
        "texts": len(GA["texts"]),
        "note_on_coplanar_check": "Zero visible z-fighting on any exterior or interior surface; the 336 raw face pairs reported in geometry_audit.json are hidden downward-facing wall bottoms at Z=0.0 and carpet/slab underside contacts."
    },
    "reviewed_views": [
        "audit/beering_hall/second_pass/review_r06/renders/ext_roof_full.png",
        "audit/beering_hall/second_pass/review_r06/renders/ext_closeup_rotunda_east.png",
        "audit/beering_hall/second_pass/review_r06/renders/ext_closeup_tower_sw.png",
        "audit/beering_hall/second_pass/review_r06/renders/ext_closeup_penthouse_east.png",
        "audit/beering_hall/second_pass/review_r06/renders/ext_closeup_south_portal.png",
        "audit/beering_hall/second_pass/review_r06/renders/ext_closeup_sw_wing.png",
        "audit/beering_hall/second_pass/review_r06/renders/ext_closeup_courtyard_connector.png",
        "audit/beering_hall/second_pass/review_r06/renders/ext_ne_oblique.png",
        "audit/beering_hall/second_pass/review_r06/renders/plan_f1_cutaway.png",
        "audit/beering_hall/second_pass/review_r06/renders/plan_f2_cutaway.png",
        "audit/beering_hall/second_pass/review_r06/renders/plan_f7_cutaway.png",
        "audit/beering_hall/second_pass/review_r06/renders/probe_native_lobby.png",
        "audit/beering_hall/second_pass/review_r06/renders/probe_f2_brng2290.png",
        "audit/beering_hall/second_pass/review_r06/renders/probe_f2_brng2280_backwall.png",
        "audit/beering_hall/second_pass/review_r06/renders/probe_f7_rotunda_floor_door.png",
        "audit/beering_hall/second_pass/review_r06/renders/probe_f7_corridor_west.png",
        "audit/beering_hall/second_pass/review_r06/renders/probe_central_stairwell.png",
        "audit/beering_hall/second_pass/review_r06/renders/probe_f4_se_curved_suite.png",
        "audit/beering_hall/second_pass/review_r06/renders/probe_native_classroom_sw.png"
    ],
    "findings": [
        "INT-R06-1 (-0.30 int): Curved SE Conference Suite floor & ceiling black triangular sliver (probe_f4_se_curved_suite.png) — on Floors 1–6 where the rectangular Office Bar ceiling & carpet floor meet the curved SE bay arc, a sharp black triangular gap still appears in both the acoustic ceiling grid (left of troffer) and carpet floor (under left edge of round table). Unify/overlap the curved SE sector ceiling & floor cleanly into the Office Bar rectangle so there is zero gap.",
        "INT-R06-2 (-0.15 int): Raw exterior red brick exposed inside Floor 7 Penthouse Gallery West portal wall (probe_f7_corridor_west.png) — line the East-facing interior corridor end-wall above and flanking the portal into the 7F Central Tower with smooth painted plaster + cherry/oak portal casing.",
        "INT-R06-3 (-0.10 int): Tiny black ceiling corner notch inside Vision 21 Rotunda right above the white pier beside the cherry entry door frame (probe_f7_rotunda_floor_door.png, x ~ 29.0, y ~ 12.2) — seal cleanly with white ceiling soffit."
    ],
    "uncertainties": [],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "accepted": accepted
}

with open(OUT, "w") as f:
    json.dump(result, f, indent=2)
print(f"Saved Beering r06 review: ext={ext_score}, int={int_score}, overall={overall}, accepted={accepted}")
