"""Independent Second-Pass Review Evaluator for R150 Chauncey Cooperative (review_r01)."""
import json
from datetime import datetime, timezone
from pathlib import Path

BASE = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
BUILDING_ID = "massing_chauncey_cooperative_fid805"
REVIEW_DIR = BASE / "audit" / BUILDING_ID / "second_pass" / "review_r01"
REV_DIR = BASE / "audit" / BUILDING_ID / "second_pass" / "revision_r01"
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
fr = report["forensic_r150_checks"]

gates = {
    "asset_opens_in_blender_5_3": report["blender_version"].startswith("5.3"),
    "sha256_verified": report["asset_sha256"] == "b59ce854228c689e8dc438d4c53145f3817a2d51c832dff79d3ed14e09e03c01",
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
    "living_room_archway_unobstructed": fr["doorway_connectivity"]["1F_hall_to_living_X_pos2_85_z1_1_sofa"]["open_count"] > 0,
    "south_fire_escape_grounded": (fr["south_fire_escape_min_z_m"] is not None and fr["south_fire_escape_min_z_m"] <= 0.15),
    "zero_visual_envelope_or_interior_defects": False,
}

criteria = {
    "massing_silhouette_and_proportions": {
        "score": 9.0,
        "max_score": 10.0,
        "notes": "Correctly reverses baseline 180-deg E-W error and decomposes FID 805 into authentic 4-volume 1894-95 Folk Victorian massing with 4-way cross-gable/cross-hip roof (12.46 m peak), L-shaped wraparound porch, and West/SW 1F rear additions. Deducted for protruding bright-white diagonal wedge/fascia strip along the NE roof valley seam (r01_probe_ext_01, 09, 10) and open dark triangular void under the SE porch roof eave (r01_probe_ext_02).",
    },
    "facade_composition_and_fenestration": {
        "score": 8.5,
        "max_score": 10.0,
        "notes": "Accurate post-2004 1-over-1 windows, paired East attic louver + shutters, molded exterior N-OVAL window, galvanized range exhaust hood, and pierced checkerboard porch balustrade. Deducted because the South fire escape lower flight ends in mid-air at Z=1.086 m above grade with half-length postless handrails (r01_probe_ext_02, 05) and a small foundation corner notch exists at the SW cross-gable plinth.",
    },
    "materials_and_surface_craft": {
        "score": 8.5,
        "max_score": 10.0,
        "notes": "50 multi-node PBR shaders (38 bump/normal), 0 flat 2-node, 0 Object-coord TexBrick, 0 TEX_WAVE wood, 8/8 portable packed RGBA (//textures/CC_*.png), 0 mirrored UVs. Deducted because CC_White_Clapboard uses finite-width TexBrick producing visible dark vertical mortar seam lines splitting the East (03), West (06), and North (08) clapboard facades.",
    },
    "architectural_detail_signage_and_site": {
        "score": 6.0,
        "max_score": 10.0,
        "notes": "Strong rusticated block piers, spindle frieze, hanging porch swing, 2-1-5 column plaque, and barn-red EST. 1937 lawn monument sign. Heavily deducted because ALL foundation shrubs are smooth plastic green bread-loaf/cube boxes instead of organic multi-cluster foliage + a ~2.1 m layered conical evergreen behind the monument sign (s01, s02B/C, r01_probe_ext_03), and the 'CHAUNCEY' porch pediment lettering is undersized/faint compared to s02B.",
    },
    "technical_mesh_integrity_and_contract": {
        "score": 10.0,
        "max_score": 10.0,
        "notes": "All technical geometry/packing/contract gates pass at literal zero: Building_... / sole Asset_... (preserving origin_campus_x/y & FID 805) / identity AssetRoot_..., 0 strays/unparented/cams/fonts/curves/ext-libs, 0/19 camera-visible lights, 8/8 portable packed RGBA, 0/0/0 SAT 4mm & 6mm (51,032 tris), 0 non-manifold edges, 0/2,621 inverted closed shells, 0/2,621 exact surface-to-surface BVH BFS floating at 18mm & 25mm, 0/72 mirrored UVs.",
    },
}

interior_criteria = {
    "architectural_layout_circulation_and_floorplan_fidelity": {
        "score": 7.0,
        "max_score": 10.0,
        "notes": "Authentic 3-level cooperative layout grounded in S05A/S05B, with all 1F/2F rooms provided doors. Deducted because the Red Living Room West sofa sits dead across the 1.20 m Entry Hall archway blocking 100% of walk-through circulation (open_count=0 at Z=1.1 m, r01_probe_int_01), the 3F attic has a continuous horizontal daylight slit across the West eave floor joint + open notched partition shoulders + unlit West hall (r01_probe_int_05), and the 1F Central Hall is bare.",
    },
    "furnishings_fixtures_and_equipment_realism": {
        "score": 7.5,
        "max_score": 10.0,
        "notes": "Great beveled brown leather sofas, S05B FRUP loft beds/desks/ceiling fan, carved hollow porcelain & stainless sinks, 6-burner range, and cooperative dining tables. Deducted for the completely blank featureless tan-box Kitchen prep island (13), flat panel-less beige interior doors (15, 12), and boxy silver bath dispensers crowding the mirror frame (16).",
    },
    "materials_lighting_trim_and_signage": {
        "score": 7.5,
        "max_score": 10.0,
        "notes": "Cohesive warm interior lighting and faithful S05A/S05B finishes & packed signage. Deducted because the Blue Chapter Room 'Chauncey Cooperative est. 1937' mural is a thick protruding 3D slab with yellow-gold edge-wrap texture bleed (r01_probe_int_03, 12), 4 dark rectangular corner cutout voids peek behind the interior N-OVAL oval trim ring (r01_probe_int_02), and the Chapter Room ceiling has an unsealed corner step gap (r01_probe_int_03).",
    },
    "zero_clipping_floating_and_collision_errors": {
        "score": 7.5,
        "max_score": 10.0,
        "notes": "Zero technical SAT/BFS floating defects, but visual architectural overlaps/collisions remain: 1F->2F stair balusters hang below the open sawtooth stair edge with an overhanging landing newel post (r01_probe_int_02, 14), the North FRUP loft bed post crowds/overlaps the East window oak casing trim (15), and the 2F Bath paper-towel/soap dispenser clips the mirror frame corner (16).",
    },
    "cutaway_and_room_by_room_visual_polish": {
        "score": 7.5,
        "max_score": 10.0,
        "notes": "Strong foundation across all 10 interior & cutaway views, held back from gallery perfection by the blocked Living Room doorway, 3F West eave daylight slit & notched partition, N-OVAL interior square corner voids, hanging stair balusters, blank Kitchen island, and protruding Chapter mural slab.",
    },
}

findings = [
    {
        "id": "R01-F01",
        "severity": "high",
        "domain": "exterior",
        "location": "East front porch/lawn (X=+10.2..+12.0, Y=-7.5..+2.0), North wall (Y=+3.4), East porch pediment & all clapboard facades",
        "evidence": ["r01_probe_ext_03_front_porch_shrubs_sign.png", "01_ext_ne_hero_s01.png", "03_ext_east_front_elevation.png", "06_ext_west_rear_additions.png", "07_ext_porch_sign_detail_s02.png", "08_ext_north_oval_jog_s02d.png"],
        "summary": "Smooth plastic green bread-loaf/cube shrubs, undersized/faint 'CHAUNCEY' pediment text, and vertical TexBrick mortar seam splitting clapboard walls.",
        "required_fix": "Replace all smooth rounded rectangular loaf shrubs with organic multi-cluster broadleaf evergreen hedges AND a ~2.1 m layered conical evergreen juniper/spruce directly behind the barn-red 'CHAUNCEY COOPERATIVE EST. 1937' monument sign (s01, s02B/C). Enlarge and bolden 'CHAUNCEY' across CC_Porch_Pediment.png to match s02B/s03C. Remove vertical mortar joints from CC_White_Clapboard (switch from finite-width TexBrick to horizontal-only Z lap-siding wave/modulo) so East, West, and North clapboard walls have zero vertical split lines.",
    },
    {
        "id": "R01-F02",
        "severity": "high",
        "domain": "exterior",
        "location": "South Cross-Gable fire escape (X=-1.9..+1.9, Y=-6.98..-6.39, Z=0.0..4.3 m), SW plinth corner (X=-2.03, Y=-6.41, Z=0.65) & SE porch eave (X=+2.84, Y=-5.25, Z=3.5)",
        "evidence": ["r01_probe_ext_02_south_fire_escape_lower.png", "05_ext_south_fire_escape_s06.png", "inspection_report.json"],
        "summary": "South fire escape lower flight ends in mid-air at Z=1.086 m with half-length postless handrails; minor SW foundation corner gap & dark open triangular SE porch eave void.",
        "required_fix": "Extend the lower 2F->1F South fire escape flight cleanly to a grounded concrete pad at Z=0.0 m (or model a complete counterweighted drop-ladder frame) with full-length handrails anchored by vertical stanchions down to the bottom tread. Seal the small pink/tan top-course corner gap on the SW concrete-block plinth and close the dark triangular eave void where the SE porch roof meets the South clapboard wall.",
    },
    {
        "id": "R01-F03",
        "severity": "moderate",
        "domain": "exterior",
        "location": "NE roof valley junction (X=+1.5..+2.95, Y=-1.56..+2.07, Z=7.38..12.46 m)",
        "evidence": ["r01_probe_ext_01_ne_roof_valley_seam.png", "09_ext_drone_se_oblique.png", "10_ext_roof_ortho_s09.png"],
        "summary": "Wide bright-white diagonal wedge/fascia strip protrudes along the NE roof valley seam between the East front gable north slope and North cross-hip roof.",
        "required_fix": "Miter the East gable north slope and North cross-hip slope cleanly into a tight charcoal-grey shingle / dark metal valley flashing seam matching s01 & s09, and trim the tiny protruding ridge-cap tail behind the top hip junction.",
    },
    {
        "id": "R01-F04",
        "severity": "critical",
        "domain": "interior",
        "location": "1F Red Living Room Entry Archway (X=+2.85, Y=-0.45..+0.60, Z=0.72..2.8), 1F Kitchen Island (X=-5.5..-3.5) & 1F Central Hall",
        "evidence": ["r01_probe_int_01_living_sofa_blocks_arch.png", "11_int_l1_red_living_room.png", "13_int_l1_kitchen_pantry.png", "18_cutaway_level1.png", "inspection_report.json"],
        "summary": "1F Red Living Room West leather sofa sits dead across the 1.20 m Entry Hall archway blocking 100% of walk-through circulation (open_count=0 at Z=1.1 m); Kitchen island is a blank tan box and 1F Central Hall is bare.",
        "required_fix": "Reposition the Red Living Room sofas (e.g., against the North & East/South walls) so the Entry Hall archway has a completely unobstructed >=1.2 m walk-through path. Articulate the 1F Kitchen prep island with recessed shaker cabinet doors/drawers, chrome pulls, toe-kick, and overhanging butcher-block countertop. Furnish the bare 1F Central Hall with a Victorian hall bench/console table, coat hooks, and woven runner rug, and make Pantry shelving visible through the Pantry archway.",
    },
    {
        "id": "R01-F05",
        "severity": "critical",
        "domain": "interior",
        "location": "1F->2F Grand Stairwell & N-OVAL interior wall (X=-5.0..-3.0, Y=+1.4..+3.2, Z=0.72..4.5) and 3F Attic (X=-7.5..+6.8, Y=-5.9..+3.0, Z=7.30..12.10)",
        "evidence": ["r01_probe_int_02_stair_blocks_oval_window.png", "r01_probe_int_05_attic_partition_roof_gap.png", "14_int_l1_stair_oval_window.png", "17_int_l3_attic_dormitory.png", "20_cutaway_level3_attic.png"],
        "summary": "4 dark square corner cutout voids peek behind the interior N-OVAL oval trim ring; 1F->2F stair balusters hang past open sawtooth steps with overhanging landing newel; 3F Attic has a continuous horizontal daylight slit across the West floor-to-roof eave joint, open notched partition shoulders, and an unlit West stairwell hall.",
        "required_fix": "Replace the rectangular interior wall opening behind N-OVAL with a true elliptical plaster cutout (or wider molded elliptical flange) eliminating all 4 dark corner voids. Add a clean closed outer oak stringer seating all 1F->2F balusters flush and center the landing newel post cleanly on the mid-landing corner. Seal the 3F West attic knee-wall/eave joint watertight to eliminate the horizontal daylight slit, extend the 3F Room 6/7 partition flush into the sloped cathedral ceiling & knee walls (zero notched shoulder gaps or top-left light leak), and add warm lighting/trim to the 3F West stairwell landing.",
    },
    {
        "id": "R01-F06",
        "severity": "moderate",
        "domain": "interior",
        "location": "1F Blue Chapter Room (X=-2.0..+7.5, Y=-6.2..-3.4), 2F Communal Bath (X=+0.4..+2.85, Y=+0.1..+3.2), 2F FRUP (X=+2.85..+7.55) & interior bedroom/bath doors",
        "evidence": ["r01_probe_int_03_chapter_mural_slab_ceiling.png", "12_int_l1_chapter_room_s05a.png", "15_int_l2_frup_bedroom_s05b.png", "16_int_l2_communal_bath.png"],
        "summary": "Blue Chapter Room 'Chauncey Cooperative est. 1937' mural is a thick protruding 3D slab with yellow-gold texture wrap bleed on its right edge plus an unsealed ceiling corner step; 2F Bath dispenser clips mirror edge; FRUP loft bed post overlaps East window trim; closed interior doors are flat blank rectangles.",
        "required_fix": "Make the Chapter Room mural a flush 2-3 mm matte painted wall graphic with 2% UV inset (zero shadow-casting thickness or right-edge texture bleed) matching s05A, and seal the dark ceiling corner step at X=+2.85, Y=-5.25, Z=3.72. Move the 2F Bath paper-towel/soap dispensers clear of the mirror frame edge and detail their housings. Nudge the North FRUP loft bed ~12 cm North clear of the East window oak casing. Articulate all flat closed interior doors with recessed shaker panels and escutcheons.",
    },
]

exterior_score = round(sum(v["score"] for v in criteria.values()) / len(criteria), 2)
interior_score = round(sum(v["score"] for v in interior_criteria.values()) / len(interior_criteria), 2)
overall_score = round((exterior_score + interior_score) / 2.0, 2)
accepted = (exterior_score == 10.0 and interior_score == 10.0 and overall_score == 10.0 and all(gates.values()))

reviewed_views = sorted(
    [f"revision_r01/{p.name}" for p in REV_DIR.glob("*.png")]
    + [f"review_r01/renders/{p.name}" for p in (REVIEW_DIR / "renders").glob("*.png")]
)

evidence_sources = sorted(
    [f"sources/{p.name}" for p in SOURCES_DIR.glob("*") if p.is_file()]
    + [f"research/{p.name}" for p in RESEARCH_DIR.glob("*") if p.is_file()]
)

result = {
    "building_id": BUILDING_ID,
    "building_name": "Chauncey Cooperative (215 S. Chauncey Ave.)",
    "revision": "revision_r01",
    "review": "review_r01",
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
        "revision_renders_inspected": 20,
        "independent_probes_rendered": 8,
        "sources": evidence_sources,
        "inspection_report": f"audit/{BUILDING_ID}/second_pass/review_r01/inspection_report.json",
    },
    "reviewed_views": reviewed_views,
    "findings": findings,
    "uncertainties": [],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "accepted": accepted,
}

out_path = REVIEW_DIR / "result.json"
out_path.write_text(json.dumps(result, indent=2) + "\n")
print(f"Wrote {out_path} | ext={exterior_score} int={interior_score} overall={overall_score} accepted={accepted}")
