"""Independent Second-Pass Evaluator for R134 Martin C. Jischke Hall of BME (review_r01)."""
import datetime
import json
from pathlib import Path

BASE = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
BUILDING_ID = "massing_martin_c_jischke_hall_of_biomedical_engineering_1a34d6a"
REV_DIR = BASE / "audit" / BUILDING_ID / "second_pass" / "revision_r01"
REVIEW_DIR = BASE / "audit" / BUILDING_ID / "second_pass" / "review_r01"
REPORT_PATH = REVIEW_DIR / "inspection_report.json"
RESULT_PATH = REVIEW_DIR / "result.json"

report = json.loads(REPORT_PATH.read_text())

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
    "sha256_verified": report["asset_sha256"] == "ad6021efdecbc6d5fb1a2972e560d7fd3a4b9917d1a0504de8342fc0fee8bb7b",
    "scene_and_collection_contract": bool(c["sole_collection_ok"] and c["root_ok"]),
    "zero_stray_unparented_cameras_fonts_libs": (
        len(c["stray_objects"]) == 0
        and len(c["unparented_objects"]) == 0
        and len(c["camera_objects"]) == 0
        and len(c["font_objects"]) == 0
        and len(c["curve_objects"]) == 0
        and len(c["font_datablocks"]) == 0
        and len(c["external_libraries"]) == 0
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
    "zero_floating_18mm": fl18["floating_count"] == 0,
    "zero_floating_25mm": fl25["floating_count"] == 0,
    "zero_mirrored_uvs": uv["mirrored_uv_face_count"] == 0,
    "zero_led_column_collisions": led_col["count"] == 0,
}

exterior_criteria = {
    "massing_footprint_and_roof_fidelity": {
        "score": 1.6,
        "max": 2.0,
        "notes": (
            "Outstanding dual-grid (0 deg + +7.39 deg + concave West arc) 178-vertex CAD massing, sloping SW brick "
            "blade prow, stepped LiDAR roof tiers, unified mechanical screen w/ twin RTUs, and twin exhaust flues. "
            "-0.4 for gaping unenclosed exterior wall hole at West Main Entry colonnade (r01_probe_ext_01 exposing "
            "interior walnut wall & blue auditorium seating directly to outdoors), gaping vertical exterior slot with "
            "4 horizontal white slab tabs poking through the NW brick blade fin (r01_probe_ext_02), and black slab "
            "gaps in the South expansion slot (r01_probe_ext_03)."
        ),
    },
    "facade_fenestration_and_openings": {
        "score": 1.7,
        "max": 2.0,
        "notes": (
            "Excellent SE cantilevered glass corner box exposing twin 7-tube pendants, West concave curtain wall, "
            "NE 12-col & East 18-col courtyard curtain walls, and NE 1-story glass lounge. -0.3 for South 2006 & 2019 "
            "punched windows modeled noticeably narrower (1-col vertical slits instead of wide paired 2x2 bays per "
            "commons_2019_sw_south_full.jpg & edusnap_05_se_innovation_wing.jpg, r01_probe_ext_03) and missing West "
            "entry porch enclosure."
        ),
    },
    "materials_color_and_surface_craft": {
        "score": 1.8,
        "max": 2.0,
        "notes": (
            "Crisp running-bond brick w/ 2-course reveals, cool-white architectural metal panels, non-TIR Low-E glass, "
            "14/14 portable packed RGBA textures, 0 flat 2-node shaders, 0 Object-coord TexBrick, 0 TEX_WAVE wood. "
            "-0.2 for featureless flat dark-grey NW loading roll-up doors and dark slot gap above loading bay (ext_05)."
        ),
    },
    "architectural_detail_signage_and_site_context": {
        "score": 1.6,
        "max": 2.0,
        "notes": (
            "Crisp 3D brushed-aluminum MARTIN C. JISCHKE / HALL OF / BIOMEDICAL ENGINEERING signage (ext_08), bike "
            "racks, and courtyard walkways. -0.4 for glaring unsmoothed low-poly faceted icosphere bushes and faceted "
            "cone spruces across South/SW/SE/NW facades (ext_01, ext_03, ext_05, ext_08, r01_probe_ext_02/03)."
        ),
    },
    "geometry_cleanliness_and_contract": {
        "score": 1.1,
        "max": 2.0,
        "notes": (
            "Exact world-space placement contract, sole collection Asset_..., AssetRoot at identity, 0/10,007 "
            "centroid-referenced inverted closed shells, 0/3,361 mirrored image UVs, 0 cameras/fonts/curves/libs. "
            "-0.9 for failing strict BVH SAT 4 mm & 6 mm gate (4,682 pairs at 4 mm, 5,103 pairs at 6 mm, including "
            "1.65 m^2 Brick-vs-Concrete, 0.37 m^2 MetalPanel-vs-Concrete, 0.36 m^2 MetalPanel self-overlaps, 372x "
            "Curtainwall mullion & 124x Vision Glass overlaps)."
        ),
    },
}

interior_criteria = {
    "architectural_layout_and_circulation": {
        "score": 1.2,
        "max": 2.0,
        "notes": (
            "Strong 3-story BSA architectural program (edusnap_00-04): SE Lobby airlock vestibule, Active-Learning "
            "Classroom, Graduate Write-Up Bullpens, SE Corner Lounges. -0.8 for SW Feature Stair F2 glass guardrail "
            "running straight across the top stair landing blocking entry + missing mid-landing & upper-flight "
            "guardrails (int_09), completely unwalled MJIS 3001 Boardroom sitting open in a barren hallway (int_12), "
            "pitch-black empty North service/shop rooms, South Brick Fire Stairwell & empty Courtyard Connector across "
            "all 3 floor cutaways (int_cut_01-03), and missing glazed stairwell entry door on SE Lobby slate wall "
            "(int_01 vs edusnap_04)."
        ),
    },
    "furnishings_fixtures_and_equipment": {
        "score": 1.4,
        "max": 2.0,
        "notes": (
            "Standout twin 7-tube glowing pendants in F2/F3 SE Lounges (int_06, int_11), solid lab island benches, "
            "fume hoods, walnut whiteboard walls & frosted-blue bullpen dividers (int_07). -0.6 for barren F1-F3 "
            "Restrooms (int_10, r01_probe_int_03: zero floor/wall tile texture, unarticulated peach-brown stall slabs "
            "with no doors/handles/latches, thin stick faucets, no soap/towel dispensers or ceiling troffers), flat "
            "90-deg L-slab caster chairs across lounges/classrooms/boardroom (compare curved white-shell 4-leg chairs "
            "in edusnap_02/04), and stiff green cylinder pegs in succulent planters (int_06, int_01)."
        ),
    },
    "materials_lighting_trim_and_signage": {
        "score": 1.5,
        "max": 2.0,
        "notes": (
            "Crisp antialiased signage (WELDON SCHOOL, BME 49500, microfluidic whiteboard), authentic terrazzo & navy "
            "geometric carpet, 0/30 camera-visible lights. -0.5 for raw exterior metal-panel seam grids & raw exterior "
            "red brick window jambs exposed inside finished rooms (int_01 right wall, int_05 left wall, int_08 back "
            "wall + vertical sky slit, int_09 right wall) and pitch-black unlit North/Courtyard/South-Stair zones."
        ),
    },
    "zero_clipping_floating_and_errors": {
        "score": 0.9,
        "max": 2.0,
        "notes": (
            "0/10,007 centroid-referenced inverted shells and 0 mirrored image UVs. -1.1 for 26 suspended linear LED "
            "light bars piercing straight through cylindrical structural columns & ceiling-dropped lab utility columns "
            "(r01_probe_int_01, int_01, int_02, int_05, int_08), 26 floating monitor bezels/screens (>18 mm, 2 >25 mm "
            "above F1 West Atrium reception desk at local (17.9, 17.9, 1.42)), and thousands of interior BVH SAT "
            "coplanar overlaps (Lab_Bench_Ivory, Dark_Baseboard vs Drywall, Stairs, chair caster hubs)."
        ),
    },
    "cutaway_and_room_by_room_polish": {
        "score": 1.7,
        "max": 2.0,
        "notes": (
            "Clean uncropped 3-level floor cutaways and high visual fidelity in signature BSA rooms (int_02, int_06, "
            "int_07, int_11). -0.3 for empty dark North/Courtyard rooms and bare restrooms."
        ),
    },
}

findings = [
    {
        "id": "R01-F01",
        "severity": "critical",
        "scope": "exterior+interior",
        "title": "4,682 (4 mm) / 5,103 (6 mm) strict BVH SAT coplanar overlaps and 26 floating monitor parts (>18 mm, 2 >25 mm)",
        "location": (
            "MJIS_Exterior_Masonry_Panels, MJIS_Structural_Slabs_Ceilings_Columns, MJIS_Exterior_CurtainWalls_Glazing, "
            "MJIS_Interior_F1/F2/F3_Furnishings (monitors @ local (17.9,17.9,1.42), (30.5..46.6,6.98,1.07), "
            "(30.8..44.1,6.68,6.54)), MJIS_Vertical_Circulation_Stairs_Elevators, MJIS_Interior_F2/F3_Walls_Trim"
        ),
        "required_fix": (
            "Eliminate all strict same-facing coplanar overlaps (>=0.1 cm^2 at 4 mm & 6 mm) including Brick/MetalPanel "
            "vs Concrete_Walk (up to 1.65 m^2), MetalPanel self-overlaps, Curtainwall aluminum mullion & Vision Glass "
            "overlaps, Lab_Bench_Ivory overlaps, Dark_Baseboard vs Drywall, Stairs, and chair caster hubs so 3-category "
            "SAT hits literal 0/0/0 at BOTH 4 mm and 6 mm. Seat all 26 floating monitor bezels & screens cleanly onto "
            "their desk stands (0 floating at 18 mm & 25 mm)."
        ),
    },
    {
        "id": "R01-F02",
        "severity": "critical",
        "scope": "exterior",
        "title": "Gaping unenclosed West Main Entry porch wall hole, open NW blade slot with 4 protruding slab tabs, and South slot holes",
        "location": (
            "West Main Entry colonnade (local x=10..15, y=15..18, r01_probe_ext_01); NW cantilevered glass box / brick "
            "blade fin (local x=6..8, y=46..48, r01_probe_ext_02); South expansion slot (local x=59..61, r01_probe_ext_03); "
            "East 2F Wet Lab vertical sky slit (r01_probe_int_01)"
        ),
        "required_fix": (
            "Close the gaping wall hole at the West Main Entry porch with the real pale-grey metal-panel back wall & "
            "glazed entry doors per purdue_events_west_oblique.jpg & commons_2012_nw_service_court.jpg (and seal the "
            "black soffit gap above the West glass canopy). Close the open vertical gap between the NW cantilevered "
            "glass box and NW red-brick blade fin and trim the 4 horizontal white floor-slab tabs poking through the "
            "brick fin. Seal the black horizontal slab gaps in the South expansion slot and the open exterior sky slit "
            "in the F2/F3 East Innovation Wet Lab."
        ),
    },
    {
        "id": "R01-F03",
        "severity": "high",
        "scope": "exterior",
        "title": "Low-poly faceted icosphere shrubs/spruces, narrow South 1-col slit windows (vs wide 2x2 bays), and flat NW roll-up doors",
        "location": (
            "South/SW/SE/NW landscaping (ext_01, ext_03, ext_05, ext_08, r01_probe_ext_02/03); 2006 & 2019 South "
            "punched windows (ext_01, ext_03); NW loading dock doors (ext_05)"
        ),
        "required_fix": (
            "Replace all unsmoothed faceted icosphere bushes and faceted cone spruces with organic multi-cluster/branched "
            "foliage. Widen the 2006 & 2019 South white-panel punched windows to match the real wide paired 2x2 bays "
            "in commons_2019_sw_south_full.jpg & edusnap_05_se_innovation_wing.jpg. Articulate the twin NW loading dock "
            "roll-up doors with horizontal sectional slats/frames and seal the black parapet slot above the loading bay."
        ),
    },
    {
        "id": "R01-F04",
        "severity": "critical",
        "scope": "interior",
        "title": "26 suspended linear LED light bars pierce straight through columns & ceiling-dropped lab utility drops",
        "location": (
            "F1 SE Lobby (int_01), F1 Active-Learning Classroom (int_02), F1 Teaching Wet Labs (int_05), F2/F3 Main "
            "& Innovation Wet Labs (int_08, r01_probe_int_01 — 26 total BVH overlaps)"
        ),
        "required_fix": (
            "Offset or split suspended linear LED fixtures cleanly clear of all cylindrical structural columns and "
            "ceiling-dropped grey lab utility service columns across F1, F2, and F3 (compare edusnap_00 & edusnap_03 "
            "where linear LED runs flank the utility drops and columns cleanly) so forensic LED-column collisions hit 0."
        ),
    },
    {
        "id": "R01-F05",
        "severity": "critical",
        "scope": "interior",
        "title": "SW Feature Stair F2 glass guardrail blocks stair entry + missing mid-landing/upper guardrails; unwalled MJIS 3001 Boardroom & unlit empty North/Courtyard cores",
        "location": (
            "F2 SW Feature Stairwell (int_09, r01_probe_int_02); F3 MJIS 3001 Boardroom (int_12); F1-F3 North Service/"
            "Shop Rooms, South Brick Fire Stairwell & Courtyard Connector (int_cut_01-03); F1 SE Lobby stairwell door (int_01)"
        ),
        "required_fix": (
            "Open the F2 glass guardrail cleanly at the SW Feature Stair landing entry so people can step onto/off the "
            "stair, and add continuous guardrails/handrails along the exposed mid-height switchback landing and upper "
            "flight. Enclose MJIS 3001 Boardroom (and MJIS 2001) with architectural glass/drywall partitions & doors. "
            "Light and furnish/equip the pitch-black North service/prototyping rooms, South Brick Fire Stairwell, and "
            "Courtyard Connector lounges across F1-F3, and add the glazed aluminum stairwell door + snake plant on the "
            "F1 SE Lobby slate wall per edusnap_04."
        ),
    },
    {
        "id": "R01-F06",
        "severity": "moderate",
        "scope": "interior",
        "title": "Barren F1-F3 Restrooms, exposed exterior metal/brick jambs inside finished rooms, flat L-slab chairs & cylinder succulent pegs",
        "location": (
            "F1-F3 Restrooms (int_10, r01_probe_int_03); F1 SE Lobby right wall (int_01), F1 Teaching Lab window jambs "
            "(int_05), F2 SW Stairwell wall (int_09); SE Lounge chairs & succulent planters (int_06, int_11)"
        ),
        "required_fix": (
            "Upgrade F1-F3 Restrooms with gridded ceramic floor/wall tile, articulated stall doors with gaps/barrel "
            "hinges/latches, contoured toilets, curved gooseneck faucets, soap & paper towel dispensers, and ceiling "
            "troffers. Line interior window jambs and lobby/stairwell walls with warm drywall (no exterior metal-panel "
            "seam grids or raw exterior brick window sills inside finished labs/lobbies; keep the real exposed red-brick "
            "east pier in F2/F3 SE Lounges per edusnap_02). Soften/contour the flat L-slab seating (curved white-shell "
            "4-leg lounge chairs per edusnap_02/04) and replace stiff green cylinder pegs in planters with clustered "
            "rosette foliage."
        ),
    },
]

exterior_score = round(sum(v["score"] for v in exterior_criteria.values()), 2)
interior_score = round(sum(v["score"] for v in interior_criteria.values()), 2)
overall_score = round((exterior_score + interior_score) / 2.0, 2)
accepted = bool(all(gates.values()) and exterior_score == 10.0 and interior_score == 10.0)

reviewed_views = sorted(
    [f"revision_r01/renders_exterior/{p.name}" for p in (REV_DIR / "renders_exterior").glob("*.png")]
    + [f"revision_r01/renders_interior/{p.name}" for p in (REV_DIR / "renders_interior").glob("*.png")]
    + [f"review_r01/renders/{p.name}" for p in (REVIEW_DIR / "renders").glob("*.png")]
)

result = {
    "building_id": BUILDING_ID,
    "building_name": "Martin C. Jischke Hall of Biomedical Engineering (MJIS)",
    "revision": "r01",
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
        "primary_sources_reviewed": 19,
        "revision_r01_renders_reviewed": 23,
        "independent_verification_probes_rendered": 6,
        "inspection_report": f"audit/{BUILDING_ID}/second_pass/review_r01/inspection_report.json",
    },
    "reviewed_views": reviewed_views,
    "findings": findings,
    "uncertainties": [
        "Below-grade basement (B = -5.49 m) is intentionally excluded per campus Z >= 0.00 m contract.",
        "Secondary interior back-of-house rooms not directly photographed in BSA/Education Snapshots sources follow verified exterior fenestration and Weldon School program layout.",
    ],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "accepted": accepted,
}

RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({
    "exterior_score": exterior_score,
    "interior_score": interior_score,
    "score": overall_score,
    "accepted": accepted,
    "gates_failed": [k for k, v in gates.items() if not v],
    "findings_count": len(findings),
    "reviewed_views_count": len(reviewed_views),
}, indent=2))
