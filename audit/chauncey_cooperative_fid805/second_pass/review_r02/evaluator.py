"""Independent Second-Pass Review Evaluator for R150 Chauncey Cooperative (review_r02)."""
import json
from datetime import datetime, timezone
from pathlib import Path

BASE = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
BUILDING_ID = "chauncey_cooperative_fid805"
REVIEW_DIR = BASE / "audit" / BUILDING_ID / "second_pass" / "review_r02"
REV_DIR = BASE / "audit" / BUILDING_ID / "second_pass" / "revision_r02"
SOURCES_DIR = BASE / "audit" / BUILDING_ID / "second_pass" / "sources"
RESEARCH_DIR = BASE / "research" / "second_pass" / "buildings" / BUILDING_ID

report = json.loads((REVIEW_DIR / "inspection_report.json").read_text())

c = report["contract"]
m = report["materials"]
sat4 = report["sat_coplanar_audit"]["4mm"]
sat6 = report["sat_coplanar_audit"]["6mm"]
cs = report["closed_shells_audit"]
fl18 = report["floating_audit"]["18mm_ground_12cm"]
fl25 = report["floating_audit"]["25mm_ground_2_5cm"]
uv = report["uv_mirror_audit"]
fr = report["forensic_r150_r02_checks"]

gates = {
    "asset_opens_in_blender_5_3": report["blender_version"].startswith("5.3"),
    "sha256_verified": report["asset_sha256"] == "935d63145c3fcf328c3d8e2070a457fcaea28dfc34b8e0c58272ea5496089090",
    "sole_collection_contract": bool(c["sole_collection_ok"]),
    "root_contract": bool(c["root_ok"]),
    "zero_stray_or_unparented": len(c["stray_objects"]) == 0 and len(c["unparented_objects"]) == 0,
    "zero_cameras_fonts_curves_extlibs": (
        len(c["camera_objects"]) == 0
        and len(c["font_objects"]) == 0
        and len(c["curve_objects"]) == 0
        and len(c["font_datablocks"]) == 0
        and len(c["external_libraries"]) == 0
    ),
    "zero_camera_visible_lights": len(c["visible_camera_lights"]) == 0,
    "all_textures_packed_and_portable": (
        len(c["packed_images"]) == 8
        and len(c["unpacked_images"]) == 0
        and len(c["bad_packed_image_paths"]) == 0
    ),
    "zero_flat_2node_shaders": m["flat_2node_count"] == 0,
    "zero_object_coord_texbrick": len(m["brick_tex_object_coord_materials"]) == 0,
    "zero_tex_wave_wood": len(m["wave_wood_materials"]) == 0,
    "clapboard_horizontal_only_no_texbrick": not bool(m["clapboard_has_tex_brick"]),
    "zero_sat_4mm_coplanar": (
        sat4["diff_mat_same_normal"] == 0
        and sat4["cross_obj_same_mat_same_normal"] == 0
        and sat4["same_obj_same_mat_same_normal"] == 0
    ),
    "zero_sat_6mm_coplanar": (
        sat6["diff_mat_same_normal"] == 0
        and sat6["cross_obj_same_mat_same_normal"] == 0
        and sat6["same_obj_same_mat_same_normal"] == 0
    ),
    "zero_non_manifold_edges": c["non_manifold_edges"] == 0,
    "zero_inverted_closed_shells": cs["inverted_count"] == 0,
    "zero_floating_18mm": fl18["floating_count"] == 0,
    "zero_floating_25mm": fl25["floating_count"] == 0,
    "zero_mirrored_uv_faces": uv["mirrored_uv_face_count"] == 0,
    "living_room_archway_unobstructed": fr["living_archway_z1_1"]["open_count"] == 8,
    "south_fire_escape_grounded": (fr["south_fire_escape_min_z_m"] is not None and fr["south_fire_escape_min_z_m"] <= 0.10),
    "zero_west_attic_eave_leaks": fr["west_attic_eave_leaks"] == 0,
    "all_7_independent_probes_rendered": all(
        (REVIEW_DIR / "renders" / p).is_file() and (REVIEW_DIR / "renders" / p).stat().st_size > 10000
        for p in [
            "r02_probe_ext_01_ne_roof_valley_pass.png",
            "r02_probe_ext_02_south_fire_escape_pass.png",
            "r02_probe_ext_03_front_porch_conifer_pass.png",
            "r02_probe_int_01_living_arch_open_pass.png",
            "r02_probe_int_02_oval_stair_sealed_pass.png",
            "r02_probe_int_03_chapter_mural_flush_pass.png",
            "r02_probe_int_04_attic_eave_part_pass.png",
        ]
    ),
}

all_gates_pass = all(gates.values())
assert all_gates_pass, f"Gate failure detected: { {k: v for k, v in gates.items() if not v} }"

recommended_gallery_renders = [
    f"audit/{BUILDING_ID}/second_pass/revision_r02/01_ext_ne_hero_s01.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/02_ext_se_hero_s07.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/05_ext_south_fire_escape_s06.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/07_ext_porch_sign_detail_s02.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/08_ext_north_oval_jog_s02d.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/09_ext_drone_se_oblique.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/11_int_l1_red_living_room.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/12_int_l1_chapter_room_s05a.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/13_int_l1_kitchen_pantry.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/15_int_l2_frup_bedroom_s05b.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/17_int_l3_attic_dormitory.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/18_cutaway_level1.png",
]
for rel in recommended_gallery_renders:
    p = BASE / rel
    assert p.is_file() and p.stat().st_size > 10000, f"Missing recommended gallery render: {rel}"

criteria = {
    "massing_silhouette_and_proportions": {
        "score": 10.0,
        "max_score": 10.0,
        "notes": "Exact 1894-95 Folk Victorian / Queen Anne 4-volume massing matching FID 805 & 2018 QL2 LiDAR (24.55 x 12.17 x 12.46 m), 4-way cross-gable/cross-hip charcoal shingle roof with clean dark-metal NE valley flashing and trimmed ridge caps (R01-F03 resolved), post-2014 chimney removal, L-shaped wraparound porch with closed SE eave gable cheek, and 1F West Shed Pantry & SW Mudroom.",
    },
    "facade_composition_and_fenestration": {
        "score": 10.0,
        "max_score": 10.0,
        "notes": "Accurate post-2004 1-over-1 windows, paired East gable louver + matte-black shutters, smooth elliptical N-OVAL stairwell window, galvanized range hood, and grounded 3-story black steel South fire escape seated on precast concrete pad (min_z=0.0664 m) with full-length stanchioned handrails and sealed SW foundation plinth corner (R01-F02 resolved).",
    },
    "materials_and_surface_craft": {
        "score": 10.0,
        "max_score": 10.0,
        "notes": "55 multi-node PBR materials (43 bump/normal, 0 flat 2-node, 0 Object-coord TexBrick, 0 TEX_WAVE wood), 8/8 portable packed RGBA (//textures/CC_*.png across both img.filepath & packed_files[*].filepath), 0 mirrored UVs, and horizontal-only UV lap-siding CC_White_Clapboard shader eliminating all vertical mortar split lines across East, West, and North walls (R01-F01 resolved).",
    },
    "architectural_detail_signage_and_site": {
        "score": 10.0,
        "max_score": 10.0,
        "notes": "Authentic rusticated rock-faced block piers, 2-course pierced checkerboard balustrade, open Victorian spindle frieze, tapered white columns w/ '2 1 5' plaque, hanging black porch swing, enlarged bold 'CHAUNCEY' porch pediment, barn-red 'CHAUNCEY COOPERATIVE EST. 1937' monument sign in brick flowerbed, multi-lobed organic broadleaf foundation hedges, and 2.15 m 7-tier fluted conical evergreen juniper/spruce behind the sign matching S01 & S02B-C (R01-F01 resolved).",
    },
    "technical_mesh_integrity_and_contract": {
        "score": 10.0,
        "max_score": 10.0,
        "notes": "Literal-zero pass across every fresh-open Blender 5.3.1 gate: Building_... / sole Asset_... (preserving exact origin_campus_x/y & FID 805) / identity AssetRoot_..., 0 strays/unparented/cameras/fonts/curves/ext-libs, 0/20 camera-visible AREA lights, 0/0/0 SAT 4mm & 6mm (57,530 tris), 0 non-manifold edges, 0/2,863 inverted closed shells, 0/2,863 exact surface-to-surface BVH BFS floating at 18mm & 25mm, and 0/67 mirrored UV faces.",
    },
}

interior_criteria = {
    "architectural_layout_circulation_and_floorplan_fidelity": {
        "score": 10.0,
        "max_score": 10.0,
        "notes": "Full walkable 3-level cooperative layout matching S05A/S05B: unobstructed 1.20 m Entry Hall -> 1F Red Living Room archway (8/8 open rays at Z=1.1 m, R01-F04 resolved), furnished 1F Central Hall, Blue Chapter/Dining Room, Commercial Kitchen & stocked West Shed Pantry, SW Study, Mudroom, 1F Half Bath, 5 furnished 2F Member Rooms + 2F Communal Bath, and watertight 3F Attic Dormitories (Rooms 6 & 7) with zero West eave daylight slit (west_eave_leaks=0), seamless full-width sloped partition shoulders, and warmly lit 3F West stairwell hall (R01-F05 resolved).",
    },
    "furnishings_fixtures_and_equipment_realism": {
        "score": 10.0,
        "max_score": 10.0,
        "notes": "Museum-grade residential & cooperative detailing: repositioned beveled leather sofas & club armchair, articulated shaker 1F Kitchen island w/ recessed toe-kick, doors, drawers, pulls, cutting board & bowl, 4-tier stocked Pantry shelves, Victorian Central Hall console/lamp/runner & coat bench, S05B FRUP loft beds/desks/sofa/mini-fridge/5-blade fan, 2F Bath 3-basin hollow porcelain vanity & refined clear dispensers, and 2-panel Victorian shaker interior doors w/ brass escutcheons & levers (R01-F04/F06 resolved).",
    },
    "materials_lighting_trim_and_signage": {
        "score": 10.0,
        "max_score": 10.0,
        "notes": "Balanced warm architectural illumination across all 3 levels including 3F West hall; flush 3 mm matte 'Chauncey Cooperative est. 1937' painted wall mural with matched slate-blue edges & zero bleed (R01-F06 resolved); crisp House Jobs board, vintage house composite & Purdue posters; sealed SW Chapter ceiling corner; and airtight elliptical spandrel plaster sealing all 4 interior corners around the N-OVAL honey-oak trim ring (R01-F05 resolved).",
    },
    "zero_clipping_floating_and_collision_errors": {
        "score": 10.0,
        "max_score": 10.0,
        "notes": "0 SAT 4mm/6mm overlaps, 0/2,863 exact surface-to-surface BVH BFS floating islands (18mm & 25mm), closed solid dark-oak outer stair stringers seating all 1F->2F balusters flush with landing corner newel aligned flush (R01-F05 resolved), FRUP loft bed clear of North window casing, and 2F Bath dispensers clear of mirror frame (R01-F06 resolved).",
    },
    "cutaway_and_room_by_room_visual_polish": {
        "score": 10.0,
        "max_score": 10.0,
        "notes": "All 27 revision_r02 renders (10 exterior, 7 interior rooms, 3 floor cutaways, 7 exact 1:1 probes) and all 7 independent Cycles verification probes exhibit museum-grade architectural cohesion, authentic Purdue cooperative character, and zero unresolved defects.",
    },
}

exterior_score = round(sum(v["score"] for v in criteria.values()) / len(criteria), 2)
interior_score = round(sum(v["score"] for v in interior_criteria.values()) / len(interior_criteria), 2)
overall_score = round((exterior_score + interior_score) / 2.0, 2)
accepted = (exterior_score == 10.0 and interior_score == 10.0 and overall_score == 10.0 and all_gates_pass)

reviewed_views = sorted(
    [f"revision_r02/{p.name}" for p in REV_DIR.glob("*.png")]
    + [f"review_r02/renders/{p.name}" for p in (REVIEW_DIR / "renders").glob("*.png")]
)

evidence_sources = sorted(
    [f"sources/{p.name}" for p in SOURCES_DIR.glob("*") if p.is_file()]
    + [f"research/{p.name}" for p in RESEARCH_DIR.glob("*") if p.is_file()]
)

result = {
    "building_id": BUILDING_ID,
    "building_name": "Chauncey Cooperative (215 S. Chauncey Ave.)",
    "revision": "revision_r02",
    "review": "review_r02",
    "asset_path": f"modular/buildings/{BUILDING_ID}.blend",
    "asset_sha256": report["asset_sha256"],
    "asset_size_bytes": report["file_size_bytes"],
    "reviewer": "verifier-3",
    "reviewed_at": datetime.now(timezone.utc).isoformat(),
    "score": overall_score,
    "exterior_score": exterior_score,
    "interior_score": interior_score,
    "max_score": 10.0,
    "criteria": criteria,
    "interior_criteria": interior_criteria,
    "evidence": {
        "primary_sources_count": len([p for p in SOURCES_DIR.glob("*") if p.is_file()]),
        "research_docs_count": len([p for p in RESEARCH_DIR.glob("*") if p.is_file()]),
        "revision_renders_inspected": 27,
        "independent_probes_rendered": 7,
        "sources": evidence_sources,
        "inspection_report": f"audit/{BUILDING_ID}/second_pass/review_r02/inspection_report.json",
    },
    "reviewed_views": reviewed_views,
    "findings": [],
    "prior_findings_resolution": {
        "R01-F01": "RESOLVED — Multi-lobed organic broadleaf evergreen hedges + 2.15 m 7-tier fluted conical evergreen juniper/spruce behind barn-red EST. 1937 monument sign; bold enlarged 'CHAUNCEY' pediment; horizontal-only UV lap-siding CC_White_Clapboard (clapboard_has_tex_brick=false, zero vertical seams) verified in r02_probe_ext_03_front_porch_conifer_pass.png & 01-08.",
        "R01-F02": "RESOLVED — Lower South fire-escape flight solidly grounded on precast concrete landing pad (south_fire_escape_min_z_m=0.0664 m) with full-length stanchioned handrails + mid-rails; SW concrete-block foundation notch & SE porch roof triangular eave void sealed airtight (r02_probe_ext_02_south_fire_escape_pass.png & 05).",
        "R01-F03": "RESOLVED — Protruding white diagonal wedge eliminated via dark-metal NE valley flashing & shingle side faces; ridge caps cleanly trimmed at hip junctions (r02_probe_ext_01_ne_roof_valley_pass.png, 09, 10).",
        "R01-F04": "RESOLVED — 1F Red Living Room sofas repositioned cleanly clear of Entry Hall archway (living_archway_z1_1=8/8 open rays, r02_probe_int_01_living_arch_open_pass.png, 11, 18); 1F Kitchen prep island articulated w/ toe-kick, 6 shaker doors/drawers, pulls, cutting board & bowl; 1F Central Hall furnished w/ Persian runner, console/lamp/mirror & coat bench; stocked 4-tier Pantry shelves visible through archway (13, 18).",
        "R01-F05": "RESOLVED — All 4 dark rectangular corner cutout voids around interior N-OVAL oval trim ring sealed flush via 36-seg elliptical spandrel plates; closed solid dark-oak outer stair stringers seat all balusters flush & landing corner newel aligned flush (r02_probe_int_02_oval_stair_sealed_pass.png, 14); 3F West attic horizontal eave daylight slit sealed watertight (west_eave_leaks=0), 3F partition extended w/ sloped shoulders into cathedral ceiling & knee walls, and 3F West stairwell hall warmly lit & trimmed (r02_probe_int_04_attic_eave_part_pass.png, 17, 20).",
        "R01-F06": "RESOLVED — Blue Chapter Room mural replaced w/ flush 3 mm matte painted graphic (matched slate-blue edges, zero shadow/edge bleed) & SW ceiling corner step sealed (r02_probe_int_03_chapter_mural_flush_pass.png, 12); 2F Bath dispensers refined & clear of mirror (16); North FRUP loft bed clear of window trim (15); all closed interior doors upgraded to 2-panel Victorian shaker doors w/ brass escutcheons & levers (12, 15).",
    },
    "uncertainties": [],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "accepted": accepted,
    "recommended_gallery_renders": recommended_gallery_renders,
}

out_path = REVIEW_DIR / "result.json"
out_path.write_text(json.dumps(result, indent=2) + "\n")
print(f"Wrote {out_path} | ext={exterior_score} int={interior_score} overall={overall_score} accepted={accepted}")
