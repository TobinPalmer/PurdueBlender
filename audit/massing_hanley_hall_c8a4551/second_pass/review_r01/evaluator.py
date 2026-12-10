"""Independent Second-Pass Review Evaluator for R152 Bill and Sally Hanley Hall (review_r01)."""
import json
from datetime import datetime, timezone
from pathlib import Path

BASE = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
BUILDING_ID = "massing_hanley_hall_c8a4551"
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
fl25 = report["floating_audit"]["25mm_ground_12cm"]
uv = report["uv_mirror_audit"]
fr = report["forensic_r152_checks"]

gates = {
    "asset_opens_in_blender_5_3": report["blender_version"].startswith("5.3"),
    "sha256_verified": report["asset_sha256"] == "8ed15ef87c6ad145c34812e4fcb11632a844a869b059b915f45fe15a688eac72",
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
    "zero_f3_hinge_envelope_leaks": fr["f3_hinge_open_exterior_rays"] == 0,
    "zero_f1_ceiling_holes": fr["f1_ceiling_hole_grid_hits"] == 0,
    "stairwells_clear_of_upper_slabs": False,
}

criteria = {
    "massing_silhouette_and_proportions": {
        "score": 8.5,
        "max_score": 10.0,
        "notes": "Major leap resolving DISC-01..07: authentic dual-grid 15-deg hinge, 1-story V3 North playground wing, 5:12 hipped standing-seam roof, recessed 3F clerestory + columns, cantilevered V4/V5 canopies, and walkable V6 Fowler Skybridge collar. Deducted for the wide-open floor-to-ceiling 3F North inside-corner envelope hole (30 exterior leak rays, r01_probe_ext_01, int_09) and full-height vertical cracks/slivers at the West V3/V1a/V1b corners (r01_probe_ext_02).",
    },
    "facade_composition_and_fenestration": {
        "score": 7.5,
        "max_score": 10.0,
        "notes": "Accurate SE cream metal spandrels, slender-pier Indiana limestone accent blocks, blind East Core brick bays, and North V3 storefront + playground alcove. Deducted for missing 2F North Spine window bays above V3 (ext_04/08 vs src_03 showing continuous 2F windows), unguarded 0.55 m concrete landing drop-off outside the West sidelight, and diagonal handrails atop flat horizontal brick cheek walls (r01_probe_ext_02 vs src_05).",
    },
    "materials_and_surface_craft": {
        "score": 8.0,
        "max_score": 10.0,
        "notes": "40 multi-node PBR materials (0 flat 2-node, 0 Obj-TexBrick, 0 TEX_WAVE wood), 8/8 portable packed RGBA (//textures/hnly_*.png), strong warm flashed Purdue brick. Deducted for bright pale-white central recessed EPDM roof well (vs dark charcoal-gray EPDM in src_08/09), smooth ribless triangular hip valley roof facets with 2 stray misaligned ribs (r01_probe_ext_03), and 285 mirrored image-textured UV faces.",
    },
    "architectural_detail_signage_and_site": {
        "score": 7.5,
        "max_score": 10.0,
        "notes": "Crisp 'PURDUE UNIVERSITY - HANLEY HALL' entry signs, stainless ADA bollard, dome sconces, and paired terracotta West louvers. Deducted for West Turnaround stair landing/cheek wall detailing (src_05) and unsealed vertical corner transitions.",
    },
    "technical_mesh_integrity_and_contract": {
        "score": 8.0,
        "max_score": 10.0,
        "notes": "Exact Building_.../Asset_.../AssetRoot_... campus world-space contract (Z_min=0.000, X_max=-752.84), 0 strays/unparented/visible lights/non-manifold/inverted/BFS floating (0/6,527 at 18 & 25mm), 4mm SAT=0/0/0. Deducted for 1 6mm SAT coplanar overlap (4.83mm, 4.41 cm^2 in HNLY_Exterior_LimestoneAndStairs @ [-795.981, -301.235, 0.0]), 30 open 3F hinge leak rays, and 285 mirrored image-textured UV faces.",
    },
}

interior_criteria = {
    "architectural_layout_circulation_and_floorplan_fidelity": {
        "score": 6.0,
        "max_score": 10.0,
        "notes": "Great program anchors (1F East Lobby SP-SRC-07, MCDLS classrooms, Observation Corridor, walkable V6 Skybridge, 3F Clerestory), but critically deducted for: uncut 2F oak floor slab sealing/clipping the top of the East Core switchback stairwell (r01_probe_int_05), pitch-black 1F corridor ceiling hole (r01_probe_int_02, int_03), massive 14-18m barren empty oak floor wedges with floating stub corridor walls on all 3 floors (int_cut_01..03), and sealed doorless rooms North of 2F/3F restrooms (Copy Room max_ray=0.69m, Coding Lab & 3F Aging Lounge).",
    },
    "furnishings_fixtures_and_equipment_realism": {
        "score": 6.5,
        "max_score": 10.0,
        "notes": "Strong oak slat dedication wall, elevator fixtures, colorful MCDLS cubbies, bookcases with individual books, and 4-door credenzas. Deducted for the 3-tier stacked pyramid cone ficus tree (r01_probe_int_03), rigid Minecraft-box leather club armchairs (int_01), sharp 90-deg flat-slab grey office chairs throughout, blank smooth desk pedestals (int_08/10), flat closed laptop pads (int_06/09), and plain blank restroom vanity box (int_04).",
    },
    "materials_lighting_trim_and_signage": {
        "score": 7.5,
        "max_score": 10.0,
        "notes": "Bright even illumination and crisp plaques/elevator displays. Deducted for untiled plain white drywall walls in ADA Restrooms (int_04), blank single-line HDFS lobby poster (r01_probe_int_03), duplicate MFRI bar chart reused in 3F Executive Boardroom (int_09), bare wood flooring in 1F West Mechanical Room/Kitchen, and exposed red-brick vertical jamb sliver in int_02.",
    },
    "zero_clipping_floating_and_collision_errors": {
        "score": 7.0,
        "max_score": 10.0,
        "notes": "0/6,527 BFS floating islands and 0 inverted shells, but East Core switchback stairwell steel guardrail clips straight into the uncut underside of the 2F oak floor slab (r01_probe_int_05), severely blocking stairwell headroom.",
    },
    "cutaway_and_room_by_room_visual_polish": {
        "score": 7.0,
        "max_score": 10.0,
        "notes": "Strong architectural clarity and lighting foundation, held back by the 3F open sky hole visible in int_09, black ceiling gap in int_03, massive unfurnished central-east wedges across int_cut_01..03, blocky chairs/ficus, and cramped int_04 restroom camera framing.",
    },
}

findings = [
    {
        "id": "R01-F01",
        "severity": "critical",
        "domain": "exterior",
        "location": "3F North 15-deg inside corner (X=-765.5, Y=-291.0, Z=9.55..13.45 m), 2F North brick corner, 3F SW Nose NW corner & West V3/V1a/V1b corners (X=-796, Y=-303)",
        "evidence": ["r01_probe_ext_01_north_kink_3f_gap.png", "r01_probe_ext_02_west_entry_corner_stairs.png", "ext_04_north_playground_src03.png", "ext_05_west_turnaround_stairs_src05.png", "int_09_f3_clerestory_boardroom.png", "inspection_report.json"],
        "summary": "Wide open floor-to-ceiling exterior envelope hole at the 3F North inside corner (30 direct exterior leak rays straight out to sky/horizon) plus vertical brick/drywall cracks at the 2F North corner and both West Turnaround entry inside corners.",
        "required_fix": "Close the 3F North 15-deg inside corner completely watertight with mitered clerestory glazing/mullion corner post & roof soffit return (f3_hinge_open_exterior_rays == 0), seal the 2F brick corner crack directly below it, close the 3F SW Nose NW corner notch, and seal both full-height vertical corner cracks/white drywall slivers flanking the West Turnaround entry (V3/V1a and V1a/V1b).",
    },
    {
        "id": "R01-F02",
        "severity": "high",
        "domain": "exterior",
        "location": "West Turnaround Entry stairs & landing (X=-801..-795, Y=-305..-299, Z=0.0..0.9 m) and 2F North Main Spine wall above V3 (X=-782..-766, Z=4.85..9.40 m)",
        "evidence": ["r01_probe_ext_02_west_entry_corner_stairs.png", "ext_04_north_playground_src03.png", "ext_05_west_turnaround_stairs_src05.png", "ext_08_aerial_nw_iso.png", "inspection_report.json"],
        "summary": "West Turnaround landing has an unguarded 0.55 m drop-off outside the sidelight and diagonal handrails mounted atop flat horizontal brick cheek walls; 1 6mm SAT coplanar overlap at [-795.981, -301.235, 0.0]; 2F North Spine omits the East-half punched windows shown in src_03.",
        "required_fix": "Add a black steel perimeter guardrail along the open 0.55 m West concrete landing drop-off and slope the limestone-coped brick stair cheek walls cleanly parallel to the stair/handrails (src_05). Resolve the 6mm SAT overlap (4.83 mm, 4.41 cm^2 in HNLY_Exterior_LimestoneAndStairs @ [-795.981, -301.235, 0.0]) so SAT 4mm & 6mm are both 0/0/0. Add the missing 2F North Main Spine punched window bays matching src_03 above the V3 EPDM roof.",
    },
    {
        "id": "R01-F03",
        "severity": "moderate",
        "domain": "exterior",
        "location": "Standing-seam hipped roof valley triangles (NE & NW), recessed central EPDM well V1c (Z=15.20 m) & UV layouts across 4 image-textured materials",
        "evidence": ["r01_probe_ext_03_roof_ribless_triangles_epdm.png", "ext_08_aerial_nw_iso.png", "ext_09_top_down_roof_plan_src08.png", "inspection_report.json"],
        "summary": "NE and NW triangular valley roof facets lack standing-seam ribs (with 2 stray misaligned ribs on the NE triangle); central recessed EPDM roof well V1c is pale white/light-gray instead of dark charcoal-gray EPDM (src_08/09); 285 image-textured faces have negative/mirrored UVs.",
        "required_fix": "Generate strictly parallel perpendicular-to-eave standing-seam ribs across both NE and NW triangular roof valley facets (removing stray misaligned ribs), darken the central recessed mechanical roof well V1c to dark charcoal-gray EPDM matching src_08/09, and fix all 285 mirrored UV faces (Mat_Brick_Hanley [185], Mat_Int_OakPlank [66], Mat_Int_ACT_Ceil [28], Mat_Int_RestroomTile [6]) so mirrored_uv_face_count == 0.",
    },
    {
        "id": "R01-F04",
        "severity": "critical",
        "domain": "interior",
        "location": "East Core switchback stairwell 2F/3F slab openings (X=-760..-756, Y=-298..-293, Z=4.55..4.85 & 9.25..9.55) and 1F V3/Spine/East Lobby ceiling junction (X=-765..-757, Y=-298..-292, Z=3.55..3.85)",
        "evidence": ["r01_probe_int_05_f1_east_stairwell_interior.png", "r01_probe_int_02_f1_corridor_ceiling_hole.png", "int_03_f1_observation_corridor.png", "inspection_report.json"],
        "summary": "Uncut 2F oak floor slab extends directly over the East Core switchback stairwell flight, colliding with the steel guardrail and blocking vertical headroom; a pitch-black rectangular ceiling gap opens at the 1F V3/East Lobby corridor ceiling junction (f1_ceiling_hole_grid_hits=3).",
        "required_fix": "Cut full-footprint stairwell openings cleanly through BOTH 2F (Z=4.55..4.85) and 3F (Z=9.25..9.55) slabs over both the East Core and SW Fire Stairwells so every tread and landing has >=2.4 m unobstructed headroom and zero guardrail/slab collisions. Seal the 1F corridor/V3 ACT ceiling step bulkhead completely watertight (f1_ceiling_hole_grid_hits == 0).",
    },
    {
        "id": "R01-F05",
        "severity": "critical",
        "domain": "interior",
        "location": "East-Central Spine wedges on Floors 1, 2 & 3 (X=-778..-765, Y=-309..-290), 2F Research Coding Lab / Copy Room, 3F Center on Aging Lounge, 1F Mechanical Room & Prep Kitchen",
        "evidence": ["int_cut_01_floor1.png", "int_cut_02_floor2.png", "int_cut_03_floor3.png", "r01_probe_int_02_f1_corridor_ceiling_hole.png", "int_06_f2_mfri_210_conference.png", "inspection_report.json"],
        "summary": "Massive 14-18m barren empty oak floor wedges occupy the East-Central third of all 3 floors with floating stub corridor walls leaving 2F MFRI 210 & 3F Boardroom open-sided; 2F Coding Lab, 2F Copy Room (max_ray=0.69m), and 3F Center on Aging Lounge are walled-in with no doorways.",
        "required_fix": "Extend corridor partitions cleanly to the East Wing with framed glass storefronts/doors enclosing 2F MFRI Room 210 & 3F Executive Boardroom, and program/furnish the East-Central zones on 1F (MCDLS family/parent lounge & stroller bay), 2F (HDFS advising/collaborative commons & MFRI offices), and 3F (Center for Families / grad collaborative lounge). Cut cased ajar doorways into 2F Coding Lab, 2F Copy Room, and 3F Center on Aging Lounge. Finish 1F Mechanical Room & Prep Kitchen with sealed epoxy/tile floors and articulated equipment.",
    },
    {
        "id": "R01-F06",
        "severity": "high",
        "domain": "interior",
        "location": "1F East Lobby (ficus planter, leather club chairs, HDFS poster), all 1F/2F/3F office chairs, walnut desks, conference laptops & 3F Executive Boardroom display",
        "evidence": ["r01_probe_int_03_f1_lobby_cone_ficus_box_chair.png", "int_01_f1_east_lobby_src07.png", "int_03_f1_observation_corridor.png", "int_06_f2_mfri_210_conference.png", "int_08_f2_faculty_office.png", "int_09_f3_clerestory_boardroom.png", "int_10_f3_grad_commons_rm336.png"],
        "summary": "1F Lobby uses a low-poly 3-tier pyramid cone ficus, sharp rigid box leather armchairs, and a blank single-line HDFS chart; office chairs are sharp 90-deg flat grey slabs; walnut desk pedestals lack drawer fronts/pulls; conference laptops are flat closed pads; 3F Boardroom duplicates the 2F MFRI screen.",
        "required_fix": "Replace the cone ficus with an organic multi-cluster leafy indoor ficus tree; replace box club armchairs with beveled cushioned leather lounge chairs; upgrade office chairs to contoured/beveled ergonomic chairs; add recessed drawer fronts & brass pulls to walnut desk pedestals; open laptop screens on conference tables; upgrade the 1F HDFS poster to a detailed multi-figure research poster and give 3F Executive Boardroom a distinct Center for Families / HHS Strategic Plan display.",
    },
    {
        "id": "R01-F07",
        "severity": "moderate",
        "domain": "interior",
        "location": "1F/2F/3F ADA Restrooms (int_04) and 1F NE MCDLS Classroom corner window jamb (int_02)",
        "evidence": ["int_04_f1_ada_restroom.png", "r01_probe_int_04_f1_restroom_wide_vanity.png", "int_02_f1_mcdls_classroom.png"],
        "summary": "ADA Restrooms have untiled plain white drywall walls and a flat blank beige vanity slab (with cramped int_04 framing); 1F MCDLS Classroom has a thin vertical exposed red-brick sliver inside one corner window jamb.",
        "required_fix": "Line all ADA Restroom walls with 1.35 m gridded ceramic porcelain wainscot tile (hnly_restroom_tile.png), articulate the vanity base with shaker cabinet doors/pulls/toe-kick, and frame int_04 cleanly showing vanity, mirror, dispensers & ADA stall. Seal the thin exposed red-brick jamb sliver in the 1F NE MCDLS classroom corner window with warm ivory drywall.",
    },
]

exterior_score = round(sum(v["score"] for v in criteria.values()) / len(criteria), 2)
interior_score = round(sum(v["score"] for v in interior_criteria.values()) / len(interior_criteria), 2)
overall_score = round((exterior_score + interior_score) / 2.0, 2)
accepted = (exterior_score == 10.0 and interior_score == 10.0 and overall_score == 10.0 and all(gates.values()))

reviewed_views = sorted(
    [f"revision_r01/renders_exterior/{p.name}" for p in (REV_DIR / "renders_exterior").glob("*.png")]
    + [f"revision_r01/renders_interior/{p.name}" for p in (REV_DIR / "renders_interior").glob("*.png")]
    + [f"review_r01/renders/{p.name}" for p in (REVIEW_DIR / "renders").glob("*.png")]
)

evidence_sources = sorted(
    [f"sources/{p.name}" for p in SOURCES_DIR.glob("*") if p.is_file()]
    + [f"research/{p.name}" for p in RESEARCH_DIR.glob("*") if p.is_file()]
)

result = {
    "building_id": BUILDING_ID,
    "building_name": "Bill and Sally Hanley Hall (HNLY)",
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
        "revision_renders_inspected": 22,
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
