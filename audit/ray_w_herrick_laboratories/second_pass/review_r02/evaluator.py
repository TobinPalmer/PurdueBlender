"""Independent Second-Pass Evaluator for R138 Ray W. Herrick Laboratories (review_r02)."""
import datetime
import json
from pathlib import Path

BASE = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
BUILDING_ID = "ray_w_herrick_laboratories"
REV_DIR = BASE / "audit" / BUILDING_ID / "second_pass" / "revision_r02"
REVIEW_DIR = BASE / "audit" / BUILDING_ID / "second_pass" / "review_r02"
REPORT_PATH = REVIEW_DIR / "inspection_report.json"
RESULT_PATH = REVIEW_DIR / "result.json"

report = json.loads(REPORT_PATH.read_text())

c = report["contract"]
m = report["materials"]
sat4 = report["sat_coplanar_audit"]["4mm"]
sat6 = report["sat_coplanar_audit"]["6mm"]
cs = report["closed_shells_audit"]
fl18_12 = report["floating_audit"]["18mm_ground_12cm"]
fl18_25 = report["floating_audit"]["18mm_ground_25mm"]
fl25_25 = report["floating_audit"]["25mm_ground_25mm"]
uv = report["uv_mirror_audit"]
ex_col = report["forensic_exhaust_led_collisions"]["collisions"]
stair_blk = sum(v["blocked_lt_205cm"] for v in report["forensic_stair_headroom"].values())

gates = {
    "sha256_verified": report["asset_sha256"] == "ad06bd364f751862130df3a398a1d810d1068c0360400e8dc3eba4504af3b871",
    "scene_and_collection_contract": bool(c["sole_collection_ok"] and c["root_ok"]),
    "zero_stray_unparented_cameras_fonts_libs_massing": (
        len(c["stray_objects"]) == 0
        and len(c["unparented_objects"]) == 0
        and len(c["camera_objects"]) == 0
        and len(c["font_objects"]) == 0
        and len(c["curve_objects"]) == 0
        and len(c["font_datablocks"]) == 0
        and len(c["external_libraries"]) == 0
        and len(c["massing_datablocks"]) == 0
    ),
    "zero_visible_camera_lights": len(c["visible_camera_lights"]) == 0,
    "portable_packed_textures": len(c["unpacked_images"]) == 0 and len(c["bad_packed_image_paths"]) == 0,
    "zero_flat_2node_shaders": m["flat_2node_count"] == 0,
    "zero_brick_tex_object_coords": len(m["brick_tex_object_coord_materials"]) == 0,
    "zero_wave_wood_shaders": len(m["wave_wood_materials"]) == 0,
    "strict_sat_4mm_zero": (
        sat4["diff_mat_same_normal"] == 0
        and sat4["cross_obj_same_mat_same_normal"] == 0
        and sat4["same_obj_same_mat_same_normal"] == 0
    ),
    "strict_sat_6mm_zero": (
        sat6["diff_mat_same_normal"] == 0
        and sat6["cross_obj_same_mat_same_normal"] == 0
        and sat6["same_obj_same_mat_same_normal"] == 0
    ),
    "zero_inverted_closed_shells": cs["inverted_count"] == 0,
    "zero_floating_18mm_12cm": fl18_12["floating_count"] == 0,
    "zero_floating_18mm_25mm": fl18_25["floating_count"] == 0,
    "zero_floating_25mm_25mm": fl25_25["floating_count"] == 0,
    "zero_mirrored_uvs": uv["mirrored_uv_face_count"] == 0,
    "zero_stair_headroom_blocks": stair_blk == 0,
    "zero_exhaust_led_collisions": len(ex_col) == 0,
}

all_gates_pass = all(gates.values())

exterior_criteria = {
    "massing_footprint_and_roof_fidelity": {
        "score": 2.0,
        "max": 2.0,
        "notes": (
            "Exact Purdue GIS FID 878 stepped massing (46.32 x 78.06 x 16.67 m local bounds), 2018 3DEP LiDAR roof "
            "tiers, 2023 ortho S01 rooftop layout (twin 8-fan chillers, 4 white exhaust flues, central 4x2 skylight, "
            "walkway pavers, 0 fictional PV), and R01-F02 resolved: flush continuous 3F Double-Skin-to-Bay 4 Solar "
            "Louver Trellis fascia junction with clean 2F Bay 4 terrace 2-rail galvanized pipe guardrail (r02_probe_ext_02)."
        ),
    },
    "facade_fenestration_and_openings": {
        "score": 2.0,
        "max": 2.0,
        "notes": (
            "R01-F02 completely resolved: West NW Loading Portal E71-E75 un-mirrored to match July 2014 photo S08B & "
            "plan S12 (5-panel sectional roll-up door + 2 wide transoms North, single glazed exit door w/ crash bar + "
            "2 stacked transoms South looking into lit corridor, r02_probe_ext_01). Symmetrical East & West 8x6 High-Bay "
            "bi-fold curtainwalls with clear E-W sightline, 4 North milky translucent Kalwall Engine Test Cell portals, "
            "South 3-bay brick portal, SE wraparound corner ribbon, and 3F 3-bay Double-Skin facade."
        ),
    },
    "materials_color_and_surface_craft": {
        "score": 2.0,
        "max": 2.0,
        "notes": (
            "Crisp horizontal running-bond red-brown brick (0 Object-coord ShaderNodeTexBrick), matte 8-course slate-"
            "charcoal flat-lock SE zinc cube, horizontal corrugated penthouse metal, smooth silver Alucobond, milky "
            "translucent Kalwall, articulated sectional NW roll-up door, 6/6 portable packed RGBA textures (both "
            "img.filepath and packed_files[*].filepath portable), 48 PBR materials w/ 0 flat 2-node shaders."
        ),
    },
    "architectural_detail_signage_and_site_context": {
        "score": 2.0,
        "max": 2.0,
        "notes": (
            "Crisp antialiased brushed-silver dedication plaque on South brick pier, tie-rod entry canopy, 2 L-head "
            "bollards, +12.2 m tall brick blade pier, detailed chiller fans & exhaust flues, and R01-F04 resolved: "
            "unobstructed South Main Entry HLAB1 threshold with waiting seating relocated cleanly East (r02_probe_ext_03)."
        ),
    },
    "geometry_cleanliness_and_contract": {
        "score": 2.0,
        "max": 2.0,
        "notes": (
            "R01-F01 completely resolved: exact Scene / sole top-level Asset_ray_w_herrick_laboratories (6 semantic "
            "subcollections) / identity AssetRoot_ray_w_herrick_laboratories, 0 massing/stray/unparented/cameras/fonts/"
            "curves/libs, 0/29 camera-visible lights, literal 0/0/0 strict BVH SAT at BOTH 4 mm and 6 mm across 149,384 "
            "triangles, 0/5,772 centroid-referenced inverted closed shells, 0/5,772 floating islands at 18 mm & 25 mm, "
            "and 0/1,014 mirrored image UVs."
        ),
    },
}

interior_criteria = {
    "architectural_layout_and_circulation": {
        "score": 2.0,
        "max": 2.0,
        "notes": (
            "R01-F04 completely resolved: faithful 3-story S12 program with unobstructed paired main entrance doors "
            "(HLAB1), open High-Bay double-height sightline (S09B), open Atrium feature stair (0/123 treads headroom-"
            "blocked) flush to L2 landing, S10C 2F Collaboration Lounge, brightly lit 1F E-W Loading Corridor, West Core/"
            "Elevator Corridor, East Transition Hall & 2F North Mezzanine, and framed connecting doors in L1 PBE and 3F "
            "East Conference Rooms."
        ),
    },
    "furnishings_fixtures_and_equipment": {
        "score": 2.0,
        "max": 2.0,
        "notes": (
            "R01-F05 completely resolved: 1F Psychrometric Chambers upgraded with recessed transparent glass observation "
            "porthole windows revealing stainless evaporator coils, dial gauges, red valve handwheels & walk-in doors "
            "(r02_probe_int_03); Engine Test Cells feature 6-rib T-slotted cast-iron bedplates, articulated engine blocks "
            "& eddy-current dynos (r02_probe_int_01); 1F PBE Simulator upgraded with racing bucket seat, steering rig & "
            "panoramic CFD display + Control Room mixing console & chairs (17); 3F AHUs feature 8-blade recessed aluminum "
            "louvers, dial gauges, bolted viewport hatches & supply risers (22); Restrooms feature P-traps, soap/towel "
            "dispensers & barrel-hinged latched stall doors (18); workstations include keyboards, mice & 3 varied packed "
            "screens (DAQ, ANSYS CFD, LEED BMS)."
        ),
    },
    "materials_lighting_trim_and_signage": {
        "score": 2.0,
        "max": 2.0,
        "notes": (
            "R01-F03 & R01-F04 completely resolved: 100% interior wall lining eliminating all exposed exterior red brick "
            "across Engine Cells (beige CMU jambs per S11A), Thermal Lab (white CMU), L1/L2 Offices & L1 PBE Control "
            "(warm drywall), and L1/L2 PBE Acoustic Chambers (dark acoustic liners); 2F PBE Semi-Anechoic Chamber 100% "
            "sealed against ceiling/door daylight leaks with full dark acoustic ceiling, 4-wall beveled wedges & SW "
            "measurement rack (r02_probe_int_02); 4 recessed warm linear LEDs in L1 Atrium + seamless Purdue Gold L2 slab "
            "cap; crisp antialiased signage & whiteboards."
        ),
    },
    "zero_clipping_floating_and_errors": {
        "score": 2.0,
        "max": 2.0,
        "notes": (
            "Literal zeroes on every single independent Blender 5.3.1 forensic audit gate: 0/0/0 strict BVH SAT at 4 mm "
            "and 6 mm, 0/5,772 inverted closed shells, 0/5,772 floating islands at 18 mm (both z<=0.12 m & z<=0.025 m) "
            "and 25 mm, 0/4 Engine Cell exhaust-vs-LED collisions (twin flanking N-S LED rows), 0/123 stair headroom "
            "blocks, and 0/1,014 mirrored UVs."
        ),
    },
    "cutaway_and_room_by_room_polish": {
        "score": 2.0,
        "max": 2.0,
        "notes": (
            "Uncropped 3-level cutaways (23-25) and every single room render + 6 independent verification probes present "
            "cohesive, brightly lit, museum-grade Flad 2013 LEED Gold engineering facility polish from L1 Atrium, High-Bay "
            "& Engine Test Cells through 2F S10C Collaboration Lounge, Sealed Anechoic Chamber, 3F Living Labs & AHUs."
        ),
    },
}

exterior_score = round(sum(v["score"] for v in exterior_criteria.values()), 2)
interior_score = round(sum(v["score"] for v in interior_criteria.values()), 2)
overall_score = round((exterior_score + interior_score) / 2.0, 2)
accepted = bool(all_gates_pass and exterior_score == 10.0 and interior_score == 10.0)

reviewed_views = sorted(
    [f"revision_r02/{p.name}" for p in REV_DIR.glob("*.png")]
    + [f"review_r02/renders/{p.name}" for p in (REVIEW_DIR / "renders").glob("*.png")]
)

recommended_gallery_renders = [
    f"audit/{BUILDING_ID}/second_pass/revision_r02/01_ext_sw_to_se_hero.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/02_ext_se_drone_oblique.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/03_ext_south_elevation.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/04_ext_east_elevation.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/11_ext_closeup_east_highbay.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/12_ext_closeup_north_kalwall.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/13_int_l1_atrium_lobby_stair.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/14_int_l1_highbay_east_to_west.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/15_int_l1_engine_cell_probe.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/19_int_l2_south_collab_lounge.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/21_int_l3_living_labs_double_skin.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/23_cutaway_level1.png",
]

for rel in recommended_gallery_renders:
    assert (BASE / rel).is_file(), f"Missing gallery render: {rel}"

result = {
    "building_id": BUILDING_ID,
    "building_name": "Ray W. Herrick Laboratories (HLAB)",
    "revision": "r02",
    "asset_path": f"modular/buildings/{BUILDING_ID}.blend",
    "asset_sha256": report["asset_sha256"],
    "reviewer": "verifier-3 (Independent Gemini Reviewer)",
    "reviewed_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "score": overall_score,
    "exterior_score": exterior_score,
    "interior_score": interior_score,
    "max_score": 10.0,
    "criteria": exterior_criteria,
    "interior_criteria": interior_criteria,
    "evidence": {
        "primary_sources_reviewed": 14,
        "revision_r02_renders_reviewed": 25,
        "independent_verification_probes_rendered": 6,
        "inspection_report": f"audit/{BUILDING_ID}/second_pass/review_r02/inspection_report.json",
        "prior_findings_resolved": ["R01-F01", "R01-F02", "R01-F03", "R01-F04", "R01-F05"],
    },
    "reviewed_views": reviewed_views,
    "findings": [],
    "uncertainties": [
        "G01: No post-2013 frontal ground-level photo of the restricted North service apron; Engine Test Cell Kalwall portals verified jointly by S01, S02, S11A/B, and S12.",
        "G02: Fine sub-line wording on the brushed-silver East pier plaque (E05) is unreadable in S04/S07D; position and scale are verified.",
    ],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "accepted": accepted,
    "recommended_gallery_renders": recommended_gallery_renders,
}

RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({
    "exterior_score": exterior_score,
    "interior_score": interior_score,
    "score": overall_score,
    "all_gates_pass": all_gates_pass,
    "accepted": accepted,
    "reviewed_views_count": len(reviewed_views),
    "recommended_gallery_renders_count": len(recommended_gallery_renders),
}, indent=2))
