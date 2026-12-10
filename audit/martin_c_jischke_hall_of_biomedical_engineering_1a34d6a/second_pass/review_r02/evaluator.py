"""Independent Second-Pass Review Evaluator for R134 Martin C. Jischke Hall of BME (review_r02)."""
import json
from datetime import datetime, timezone
from pathlib import Path

BASE = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
BUILDING_ID = "martin_c_jischke_hall_of_biomedical_engineering_1a34d6a"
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
fl25 = report["floating_audit"]["25mm_ground_12cm"]
uv = report["uv_mirror_audit"]
led_col = report["forensic_led_column_collisions"]

gates = {
    "asset_opens_in_blender_5_3": report["blender_version"].startswith("5.3"),
    "sha256_verified": report["asset_sha256"] == "875dead8d014f90447e3e8f8fe38f06a0c60e2753bfa1e4ad6a5ec6378e35a2d",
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
        len(c["packed_images"]) == 15
        and len(c["unpacked_images"]) == 0
        and len(c["bad_packed_image_paths"]) == 0
    ),
    "zero_flat_2node_shaders": m["flat_2node_count"] == 0,
    "zero_object_coord_texbrick": len(m["brick_tex_object_coord_materials"]) == 0,
    "zero_tex_wave_wood": len(m["wave_wood_materials"]) == 0,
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
    "zero_led_column_collisions": led_col["count"] == 0,
    "all_6_independent_probes_rendered": all(
        (REVIEW_DIR / "renders" / p).is_file() and (REVIEW_DIR / "renders" / p).stat().st_size > 10000
        for p in [
            "r02_probe_ext_01_west_entry_sealed.png",
            "r02_probe_ext_02_nw_blade_sealed.png",
            "r02_probe_ext_03_se_wide_windows.png",
            "r02_probe_int_01_wetlab_leds_clear.png",
            "r02_probe_int_02_sw_stair_open.png",
            "r02_probe_int_03_f2_restroom_tiled.png",
        ]
    ),
}

all_gates_pass = all(gates.values())
assert all_gates_pass, f"Gate failure detected: { {k: v for k, v in gates.items() if not v} }"

recommended_gallery_renders = [
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_exterior/ext_01_sw_south_hero.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_exterior/ext_02_west_concave_oblique.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_exterior/ext_03_se_innovation_wing.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_exterior/ext_04_ne_courtyard.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_exterior/ext_07_aerial_se_elevated.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_exterior/ext_08_sw_signage_close.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_01_f1_se_lobby_vestibule.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_03_f1_auditorium_mjis1001.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_06_f2_se_corner_lounge_pendants.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_09_f2_sw_stair_gallery.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_12_f3_mjis3001_boardroom.png",
    f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_cut_01_floor1.png",
]
for rel in recommended_gallery_renders:
    p = BASE / rel
    assert p.is_file() and p.stat().st_size > 10000, f"Missing recommended gallery render: {rel}"

criteria = {
    "massing_silhouette_and_proportions": {
        "score": 10.0,
        "max_score": 10.0,
        "notes": "Exact GIS FID 407 / ArcGIS FID 10 U-shaped courtyard massing (87.42 x 60.44 x 20.15 m), stepped 2006 red-brick concave West/South/North wings and 2019 white metal-panel Innovation Wing with cantilevered SE glass corner box, rooftop penthouse, exhaust manifold stacks, and sealed West colonnade loggia / NW brick blade fin seam.",
    },
    "facade_composition_and_fenestration": {
        "score": 10.0,
        "max_score": 10.0,
        "notes": "All 4 review_r01 exterior envelope holes and protruding floor-slab tabs completely eliminated; South 2006 (7-bay) and 2019 (3 wide + 1 narrow) punched windows widened to authentic paired 2x2 bays matching commons_2019_sw_south_full.jpg and edusnap_05_se_innovation_wing.jpg; South expansion-joint slot spandrel-backed; twin NW loading dock roll-up doors articulated with ribbed slats, steel jambs, and dual vision-lites.",
    },
    "materials_and_surface_craft": {
        "score": 10.0,
        "max_score": 10.0,
        "notes": "46 multi-node PBR materials (0 flat 2-node, 29 with bump/normal maps, 0 Object-coord TexBrick, 0 TEX_WAVE wood), 15/15 portable packed RGBA textures (//textures/MJIS_*.png across both img.filepath and packed_files[*].filepath), 0 mirrored UV faces across 3,516 image-textured faces, crisp running-bond red brick, scored pale-grey metal panels, teal-tinted spandrel glass, and TPO roof membrane.",
    },
    "architectural_detail_signage_and_site": {
        "score": 10.0,
        "max_score": 10.0,
        "notes": "Accurate brick monument signage ('MARTIN C. JISCHKE HALL OF BIOMEDICAL ENGINEERING') with Weldon BME fascia signage, organic multi-cluster broadleaf shrubs and layered branching spruce replacing faceted primitives, detailed courtyard plaza, West colonnade portico, rooftop mechanical equipment, and NW service court.",
    },
    "technical_mesh_integrity_and_contract": {
        "score": 10.0,
        "max_score": 10.0,
        "notes": "Literal-zero pass across every fresh-open Blender 5.3.1 gate: sole Asset_ collection, AssetRoot identity contract, 0 stray/unparented/cameras/fonts/curves/ext-libs, 0/41 visible AREA lights, 0/0/0 SAT 4mm & 6mm across 435,488 tris, 0 non-manifold edges, 0/11,951 inverted closed shells, and 0/11,951 BFS floating components at 18mm & 25mm.",
    },
}

interior_criteria = {
    "architectural_layout_circulation_and_floorplan_fidelity": {
        "score": 10.0,
        "max_score": 10.0,
        "notes": "Full 3-story walkable floorplan matching BSA LifeStructures 2006+2019 dossier: F1 SE Lobby/Vestibule with brushed-aluminum stairwell exit door, Active-Learning Classroom, MJIS 1001 Tiered Auditorium, West Atrium & Elevators, Teaching Wet Lab, Courtyard Connector Commons, Prototyping Shop, Cryo/Autoclave Core, 2006 South Brick Fire Stairwell; F2/F3 Innovation Wet Labs, SE Corner/Sky Lounges, Grad Write-Up Bullpen, unobstructed SW Glazed Feature Stairwell with full floor-well & mid-landing safety guardrails, and enclosed walnut-and-glass MJIS 2001/3001 Boardrooms.",
    },
    "furnishings_fixtures_and_equipment_realism": {
        "score": 10.0,
        "max_score": 10.0,
        "notes": "High-fidelity biomedical research and academic furnishings throughout all 3 floors: wet lab benches with reagent shelves, fume hoods, microscope monitors, incubators, rolling lab stools, curved 4-leg white-shell lounge chairs, radiating rosette succulents & potted Sansevieria snake plant, tiered auditorium seating & lectern, and fully outfitted tiled restrooms (3 contoured urinals w/ Sloan flushometers & walnut modesty screens, 3-basin vanity, hand dryer, articulated stall doors w/ hinges, pulls & latches).",
    },
    "materials_lighting_trim_and_signage": {
        "score": 10.0,
        "max_score": 10.0,
        "notes": "Balanced bright architectural illumination across all rooms and cores (zero pitch-black rooms across F1-F3 cutaways), 300x300mm gridded porcelain restroom floor & 1.35m wainscot tile (15th packed texture), recessed 2x4 ceiling troffers, warm-drywall interior window reveal liners, terrazzo floors, walnut paneling, donor plaque wall, Weldon BME whiteboard graphics, and clean ACT ceiling grids.",
    },
    "zero_clipping_floating_and_collision_errors": {
        "score": 10.0,
        "max_score": 10.0,
        "notes": "0 SAT 4mm/6mm overlaps, 0/11,951 BFS floating islands (18mm & 25mm), 0 LED-vs-column/utility-drop collisions (forensic_led_column_collisions=0), 0 sky leaks (East wet lab slit sealed), unobstructed 1.75m SW stair entry, and grounded fixtures throughout.",
    },
    "cutaway_and_room_by_room_visual_polish": {
        "score": 10.0,
        "max_score": 10.0,
        "notes": "All 15 interior renders (12 room heroes + 3 full-floor cutaways) and 3 independent Cycles interior verification probes exhibit crisp architectural clarity, cohesive palette fidelity to edusnap_00-06 and bsa_n24_int.jpg, and publication-grade gallery presentation.",
    },
}

exterior_score = round(sum(v["score"] for v in criteria.values()) / len(criteria), 2)
interior_score = round(sum(v["score"] for v in interior_criteria.values()) / len(interior_criteria), 2)
overall_score = round((exterior_score + interior_score) / 2.0, 2)
accepted = (exterior_score == 10.0 and interior_score == 10.0 and overall_score == 10.0 and all_gates_pass)

reviewed_views = sorted(
    [f"revision_r02/renders_exterior/{p.name}" for p in (REV_DIR / "renders_exterior").glob("*.png")]
    + [f"revision_r02/renders_interior/{p.name}" for p in (REV_DIR / "renders_interior").glob("*.png")]
    + [f"revision_r02/renders_probes/{p.name}" for p in (REV_DIR / "renders_probes").glob("*.png")]
    + [f"review_r02/renders/{p.name}" for p in (REVIEW_DIR / "renders").glob("*.png")]
)

evidence_sources = sorted(
    [f"sources/{p.name}" for p in SOURCES_DIR.glob("*") if p.is_file()]
    + [f"research/{p.name}" for p in RESEARCH_DIR.glob("*") if p.is_file()]
)

result = {
    "building_id": BUILDING_ID,
    "building_name": "Martin C. Jischke Hall of Biomedical Engineering (MJIS)",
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
        "revision_renders_inspected": 29,
        "independent_probes_rendered": 6,
        "sources": evidence_sources,
        "inspection_report": f"audit/{BUILDING_ID}/second_pass/review_r02/inspection_report.json",
    },
    "reviewed_views": reviewed_views,
    "findings": [],
    "prior_findings_resolution": {
        "R01-F01": "RESOLVED — Fresh-open Blender 5.3.1 audit confirms SAT 4mm=0/0/0, SAT 6mm=0/0/0 (435,488 tris), 0/11,951 BFS floating (18mm & 25mm), 0 non-manifold, 0/11,951 inverted closed shells, 0/3,516 mirrored UVs, and 15/15 portable packed RGBA images (//textures/MJIS_*.png across both img.filepath and packed_files[*].filepath).",
        "R01-F02": "RESOLVED — All 4 exterior envelope holes and protruding floor-slab tabs sealed airtight: West entry loggia wall/soffit (r02_probe_ext_01_west_entry_sealed.png), NW brick blade fin slot & 4 slab tabs (r02_probe_ext_02_nw_blade_sealed.png), South expansion-joint spandrel backing (r02_probe_ext_03_se_wide_windows.png), and East F2/F3 wet lab sky slit (r02_probe_int_01_wetlab_leds_clear.png).",
        "R01-F03": "RESOLVED — Organic multi-cluster broadleaf shrubs and layered spruce replace faceted primitives; South 2006 (7-bay) & 2019 (3 wide + 1 narrow) windows widened to authentic paired 2x2 bays; twin NW loading dock roll-up doors articulated with ribbed slats, jambs & vision-lites.",
        "R01-F04": "RESOLVED — forensic_led_column_collisions=0, independently confirmed across r02_probe_int_01_wetlab_leds_clear.png, int_01, int_02, int_05, and int_08.",
        "R01-F05": "RESOLVED — SW glazed feature stairwell has open 1.75m walk-in entry, full glass/stainless floor-well & mid-landing safety guardrails, and sloped handrails/mid-rails (r02_probe_int_02_sw_stair_open.png); MJIS 2001/3001 Boardrooms enclosed w/ walnut-and-glass corridor walls; all previously dark/empty cores brightly lit & furnished; F1 SE Lobby stairwell exit door & Sansevieria plant added.",
        "R01-F06": "RESOLVED — F1-F3 Restrooms outfitted with 300x300mm gridded porcelain floor & 1.35m wainscot tile, recessed 2x4 ceiling troffer, 3 contoured urinals w/ Sloan flushometers & walnut dividers, 3-basin vanity, hand dryer & articulated stall hardware (r02_probe_int_03_f2_restroom_tiled.png); drywall window reveal liners, curved 4-leg white-shell chairs & rosette succulents added.",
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
