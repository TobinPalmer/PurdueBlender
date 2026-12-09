#!/usr/bin/env python3
"""Independent visual review evaluator for WALC (review_r01)."""
import datetime
import hashlib
import json
import os

REPO_ROOT = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"
ASSET_REL = "modular/buildings/walc.blend"
ASSET_ABS = os.path.join(REPO_ROOT, ASSET_REL)
OUT_DIR = os.path.join(REPO_ROOT, "audit/walc/second_pass/review_r01")

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def score_criterion(max_pts, deductions):
    ded = round(sum(d["points"] for d in deductions), 4)
    return round(max(0.0, max_pts - ded), 2)

def evaluate():
    asset_sha = sha256_file(ASSET_ABS)
    asset_size = os.path.getsize(ASSET_ABS)
    inspect_path = os.path.join(OUT_DIR, "fresh_open_inspect.json")
    with open(inspect_path, "r") as f:
        insp = json.load(f)

    ext_criteria = {
        "windows_openings": {
            "label": "Window/opening placement, counts, rhythm, proportions, frames and glazing divisions on all elevations",
            "max": 3.0,
            "deductions": [
                {
                    "id": "E-W1",
                    "points": 0.35,
                    "reason": "West reading-room upper window divisions use a dense 8x7 jail-bar lattice at a 50/50 split instead of the real 65/35 lower-to-upper proportion with clean 2x4 upper panes and 4 tall lower panes separated by a central mullion.",
                    "evidence": "V01 bsa_exterior.webp, V04 purdue_2022_student_life.jpg, V07 purdue_2026_entry.png",
                    "view": "audit/walc/second_pass/review_r01/renders/cal_05_det_west_entry.png",
                },
                {
                    "id": "E-W2",
                    "points": 0.35,
                    "reason": "All exterior glazing (WALC_SP_Glass) is 100% opaque metallic black mirror (metallic=0.75, transmission=0.0, alpha=1.0), completely blocking daylight interior readability through the 7 reading-room bays and ground-floor storefronts.",
                    "evidence": "V04 purdue_2022_student_life.jpg, V07 purdue_2026_entry.png, V06 wegiel_blue_hour.jpg",
                    "view": "audit/walc/second_pass/review_r01/renders/cal_05_det_west_entry.png",
                },
                {
                    "id": "E-W3",
                    "points": 0.35,
                    "reason": "North elevation has 7 uniform tall 2-story window strips running all the way to both corners, omitting the NW corner brick bay with stacked small single windows on L2/L3 and the adjacent recessed vertical stair slot shown in V02.",
                    "evidence": "V02 purdue_2018_facade.jpg",
                    "view": "audit/walc/second_pass/review_r01/renders/ext_09_elev_north.png, cal_02_obl_nw_hero.png",
                },
                {
                    "id": "E-W4",
                    "points": 0.35,
                    "reason": "South elevation SW canted bay is a nearly blank brick bunker with only one narrow slit instead of multi-face curtain-wall glazing; main south wing uses an invented alternating narrow/wide rhythm instead of the 6 regular narrow vertical windows + SE paired corner windows and stepped retaining wall shown in V09.",
                    "evidence": "V09 gallery_southeast_dean_2021.png, V10 aerial_world_imagery.png",
                    "view": "audit/walc/second_pass/review_r01/renders/ext_10_elev_south.png, cal_03_obl_se_hero.png",
                },
                {
                    "id": "E-W5",
                    "points": 0.40,
                    "reason": "East elevation SE wing has 5 uniform single windows instead of the 1-3-1 grouping + recessed ground-floor doorway + 3-story glazed stair tower seen in V09; the east entrance canopy is mounted over a solid blank brick wall with NO doorway underneath.",
                    "evidence": "V09 gallery_southeast_dean_2021.png",
                    "view": "audit/walc/second_pass/review_r01/renders/ext_08_elev_east.png, ext_13_det_se_bay_east.png",
                },
            ],
        },
        "signature_architecture": {
            "label": "Signature architecture: arches, entrances, columns, towers, ornament and other defining details",
            "max": 2.5,
            "deductions": [
                {
                    "id": "E-S1",
                    "points": 0.30,
                    "reason": "West entrance suspended glass canopies are opaque flat green-gray slabs (transmission=0.0, alpha=1.0) missing translucent laminated glass and under-slung outrigger/purlin/tie-rod framing; gray interior booth blocks poke out through the glass into the outdoor west arcade.",
                    "evidence": "V01 bsa_exterior.webp, V07 purdue_2026_entry.png",
                    "view": "audit/walc/second_pass/review_r01/renders/cal_05_det_west_entry.png, int_03_west_commons_L1.png",
                },
                {
                    "id": "E-S2",
                    "points": 0.25,
                    "reason": "West reading-room projecting shadow-box window frames are pale tan/beige and recessed between limestone piers rather than bold, forward-projecting dark olive-bronze metal shadow boxes.",
                    "evidence": "V01 bsa_exterior.webp, V04 purdue_2022_student_life.jpg, V07 purdue_2026_entry.png",
                    "view": "audit/walc/second_pass/review_r01/renders/cal_05_det_west_entry.png",
                },
                {
                    "id": "E-S3",
                    "points": 0.30,
                    "reason": "Severe roof-parapet geometry artifacts: notched brick battlement/crenellation teeth poke up under the NE and SE east eaves, and a stray vertical brick tab + floating dark strip mar the top of the SW canted bay.",
                    "evidence": "V09 gallery_southeast_dean_2021.png",
                    "view": "audit/walc/second_pass/review_r01/renders/cal_03_obl_se_hero.png, ext_04_obl_ne_hero.png, ext_10_elev_south.png",
                },
                {
                    "id": "E-S4",
                    "points": 0.25,
                    "reason": "East ground-floor entrance canopy projects from an unbroken solid brick wall with no recessed doorway, glazing, or entry stoop/steps.",
                    "evidence": "V09 gallery_southeast_dean_2021.png",
                    "view": "audit/walc/second_pass/review_r01/renders/ext_13_det_se_bay_east.png, ext_08_elev_east.png",
                },
            ],
        },
        "proportions_wings_roof": {
            "label": "Overall proportions, wings/setbacks, roof form and silhouette",
            "max": 2.0,
            "deductions": [
                {
                    "id": "E-R1",
                    "points": 0.25,
                    "reason": "Visible open dark triangular gaps and awkward miter intersections where the central west reading-room roof valley meets the North and South hip roofs.",
                    "evidence": "V10 aerial_world_imagery.png, V03 purdue_2017_day.jpg",
                    "view": "audit/walc/second_pass/review_r01/renders/cal_06_top_ortho_v10.png, cal_04_elevated_west_v03.png",
                },
                {
                    "id": "E-R2",
                    "points": 0.20,
                    "reason": "Central flat roof and clerestory monitor read as stark, featureless light-gray boxes rather than dark charcoal EPDM membrane with perimeter coping, drainage crickets, and rooftop details visible in V10.",
                    "evidence": "V10 aerial_world_imagery.png",
                    "view": "audit/walc/second_pass/review_r01/renders/cal_06_top_ortho_v10.png, ext_14_det_roof_monitor.png",
                },
                {
                    "id": "E-R3",
                    "points": 0.15,
                    "reason": "Entire terracotta roof mesh (WALC_SP_Roofs_roof) has only 18 vertices / 10 flat polygons with no hip/ridge caps, valley flashing, or tile relief.",
                    "evidence": "V03 purdue_2017_day.jpg, V10 aerial_world_imagery.png",
                    "view": "audit/walc/second_pass/review_r01/renders/cal_04_elevated_west_v03.png, fresh_open_inspect.json",
                },
            ],
        },
        "materials_color_depth": {
            "label": "Material/color fidelity, surface scale, trim and facade depth",
            "max": 1.5,
            "deductions": [
                {
                    "id": "E-M1",
                    "points": 0.35,
                    "reason": "Exterior brick (WALC_SP_Brick_Running & Basketweave) renders washed-out pastel pink in neutral daylight due to overly bright, wide white mortar joints in the packed textures, instead of WALC's rich deep reddish-brown variegated Purdue brick.",
                    "evidence": "V01 bsa_exterior.webp, V02 purdue_2018_facade.jpg, V04 purdue_2022_student_life.jpg, V09 gallery_southeast_dean_2021.png",
                    "view": "audit/walc/second_pass/review_r01/renders/cal_01_obl_sw_hero.png, cal_02_obl_nw_hero.png, ext_12_det_nw_wing.png",
                },
                {
                    "id": "E-M2",
                    "points": 0.20,
                    "reason": "Terracotta roof tile reads pale dusty mauve-pink instead of rich warm burnt terracotta red-orange.",
                    "evidence": "V03 purdue_2017_day.jpg, V10 aerial_world_imagery.png",
                    "view": "audit/walc/second_pass/review_r01/renders/cal_04_elevated_west_v03.png, cal_06_top_ortho_v10.png",
                },
                {
                    "id": "E-M3",
                    "points": 0.15,
                    "reason": "Indiana limestone (WALC_SP_Limestone) is a single flat untextured RGB color with zero ashlar block joints, tonal variation, or stone micro-bump.",
                    "evidence": "V01 bsa_exterior.webp, V07 purdue_2026_entry.png",
                    "view": "audit/walc/second_pass/review_r01/renders/cal_05_det_west_entry.png",
                },
                {
                    "id": "E-M4",
                    "points": 0.25,
                    "reason": "Opaque metallic-mirror glass, opaque matte canopy slabs, and overly pale beige reading-room frames degrade material realism and depth.",
                    "evidence": "V01 bsa_exterior.webp, V04 purdue_2022_student_life.jpg, V07 purdue_2026_entry.png",
                    "view": "audit/walc/second_pass/review_r01/renders/cal_05_det_west_entry.png",
                },
            ],
        },
        "whole_building_consistency": {
            "label": "Whole-building visual consistency across all elevations and matched oblique views",
            "max": 1.0,
            "deductions": [
                {
                    "id": "E-C1",
                    "points": 0.45,
                    "reason": "Severe quality dropoff on North, South, and East elevations (blank canted bay, missing east entrance door under canopy, brick battlement teeth under eaves, roof valley gaps, opaque glass) breaks visual fidelity across views.",
                    "evidence": "V01-V10",
                    "view": "audit/walc/second_pass/review_r01/renders/cal_01..cal_06, ext_07..ext_14",
                },
            ],
        },
    }

    int_criteria = {
        "floor_levels_slabs": {
            "label": "Floor levels and slabs agree with openings and floor counts",
            "max": 3.0,
            "deductions": [
                {
                    "id": "I-F1",
                    "points": 0.75,
                    "reason": "Central atrium concrete columns are broken into floating disconnected octagonal cylinders with ~30-50 cm empty air gaps between floors, and one column terminates mid-air under the L2->L3 stair stringer.",
                    "evidence": "Turner turner_002.jpg, turner_003.jpg",
                    "view": "audit/walc/second_pass/review_r01/renders/int_02_atrium_L2.png, int_05_L3_walkway_rooms.png",
                },
                {
                    "id": "I-F2",
                    "points": 0.50,
                    "reason": "Level 1 upholstered lounge booths (WALC_SP_Interior_fabric, X=[-8.54,-6.74]) clip straight through the exterior west glazing (X=-7.47) and protrude into the outdoor west arcade.",
                    "evidence": "V07 purdue_2026_entry.png, turner_003.jpg",
                    "view": "audit/walc/second_pass/review_r01/renders/cal_05_det_west_entry.png, int_03_west_commons_L1.png",
                },
                {
                    "id": "I-F3",
                    "points": 0.45,
                    "reason": "Stray vertical pole stands on Hiler Theater stage in front of curtain; exterior red brick bleeds through theater interior corner walls; East L1 tiered active-learning classroom rows float disconnected without solid stepped riser tiers.",
                    "evidence": "Turner turner_005.jpg",
                    "view": "audit/walc/second_pass/review_r01/renders/int_04_hiler_theater.png, cut_04_section_EW.png",
                },
            ],
        },
        "layout_evidence": {
            "label": "Layout follows evidence (estimates plausible, consistent and labelled)",
            "max": 3.0,
            "deductions": [
                {
                    "id": "I-L1",
                    "points": 0.45,
                    "reason": "Core public circulation elements missing: no elevator lobby (twin dark-framed elevator doors clearly visible at end of atrium in turner_002.jpg), no restrooms, and missing framed interior doors/hardware between rooms and corridors.",
                    "evidence": "Turner turner_002.jpg",
                    "view": "audit/walc/second_pass/review_r01/renders/cut_01_plan_L1.png, cut_02_plan_L2.png, cut_03_plan_L3.png",
                },
                {
                    "id": "I-L2",
                    "points": 0.50,
                    "reason": "Atrium east walls have only a tiny isolated slit window instead of the continuous floor-to-ceiling dark-framed interior glass curtain walls into L2 library stacks and L3 colorful orange/lime classrooms seen in turner_002.jpg; missing L2 atrium computer workstation rows.",
                    "evidence": "Turner turner_002.jpg",
                    "view": "audit/walc/second_pass/review_r01/renders/int_02_atrium_L2.png, int_05_L3_walkway_rooms.png",
                },
                {
                    "id": "I-L3",
                    "points": 0.35,
                    "reason": "No interior layout brief or coverage matrix (interior_layout.md / coverage_matrix.md) documenting verified vs estimated spaces; audit/walc/second_pass/sources/interior/ is empty.",
                    "evidence": "modular/AGENTS.md evidence standard",
                    "view": "audit/walc/second_pass/ directory inspection",
                },
                {
                    "id": "I-L4",
                    "points": 0.30,
                    "reason": "Level 1 West Commons furniture mispositioned outdoors into arcade and omits the heritage display wall, modular banquette lounge groups, and service/cafe zone shown in turner_003.jpg.",
                    "evidence": "Turner turner_003.jpg",
                    "view": "audit/walc/second_pass/review_r01/renders/cut_01_plan_L1.png, int_03_west_commons_L1.png",
                },
            ],
        },
        "signature_spaces": {
            "label": "Signature interior spaces",
            "max": 2.0,
            "deductions": [
                {
                    "id": "I-S1",
                    "points": 0.55,
                    "reason": "Central 3-story Clerestory Atrium fails recognition: the iconic 2-story historic Heating & Power Plant mural is rendered as a giant beige brick wall (TEX_BRICK), glass guardrails are opaque solid gray walls, columns are floating faceted octagons, clerestory glass is opaque, and L3 walkway lacks glass-walled study rooms/lounge seating from turner_004.jpg.",
                    "evidence": "Turner turner_002.jpg, turner_004.jpg",
                    "view": "audit/walc/second_pass/review_r01/renders/int_02_atrium_L2.png, int_05_L3_walkway_rooms.png",
                },
                {
                    "id": "I-S2",
                    "points": 0.45,
                    "reason": "Hiler Theater (WALC 1055) is pitch-dark with a circular ceiling shadow artifact, a 6-poly flat box pretending to be the draped golden curtain, a pole standing on stage, brick wall bleed, and zero recessed linear LED ceiling coffers, projectors, acoustic wall panels, or lectern from turner_005.jpg.",
                    "evidence": "Turner turner_005.jpg",
                    "view": "audit/walc/second_pass/review_r01/renders/int_04_hiler_theater.png",
                },
                {
                    "id": "I-S3",
                    "points": 0.30,
                    "reason": "Grand Reading Room (L2-L3) has opaque black-mirror west windows reflecting bright spheres, crude L-slab block chairs with no legs, flat 8-poly ceiling plane with brick-node stripes, and a featureless brown rectangle for the end-wall mural/painting.",
                    "evidence": "V07 purdue_2026_entry.png, Google Maps gallery reading-room thumbnails",
                    "view": "audit/walc/second_pass/review_r01/renders/int_01_reading_room.png",
                },
                {
                    "id": "I-S4",
                    "points": 0.25,
                    "reason": "Level 1 West Commons lacks the signature wood-slat acoustic ceiling panels with track spotlights, sculpted red curved acoustic pod chairs, and wood heritage display wall shown in turner_003.jpg.",
                    "evidence": "Turner turner_003.jpg",
                    "view": "audit/walc/second_pass/review_r01/renders/cut_01_plan_L1.png, cut_04_section_EW.png",
                },
            ],
        },
        "materials_lighting_glazing": {
            "label": "Interior materials, ceilings and lighting; nothing wrong through glazing",
            "max": 2.0,
            "deductions": [
                {
                    "id": "I-M1",
                    "points": 0.65,
                    "reason": "All glazing (WALC_SP_Glass, WALC_SP_Rail_Glass) is 100% opaque (transmission=0.0, alpha=1.0), turning windows, clerestory monitors, interior partitions, and glass railings into opaque mirrors/solid walls and blocking natural daylight.",
                    "evidence": "Turner turner_002..004.jpg, V07 purdue_2026_entry.png",
                    "view": "audit/walc/second_pass/review_r01/renders/int_01_reading_room.png, int_02_atrium_L2.png, int_05_L3_walkway_rooms.png",
                },
                {
                    "id": "I-M2",
                    "points": 0.35,
                    "reason": "Procedural TEX_BRICK shaders misused for the Boilerhouse heritage mural (looks like giant stone/brick blocks) and carpet (looks like blue-grout bathroom tiles rather than striped commercial carpet with teal/lime accent tiles).",
                    "evidence": "Turner turner_002.jpg, turner_003.jpg",
                    "view": "audit/walc/second_pass/review_r01/renders/int_01_reading_room.png, int_02_atrium_L2.png",
                },
                {
                    "id": "I-M3",
                    "points": 0.30,
                    "reason": "Missing ceiling detailing and poor interior illumination: Hiler Theater is dark with ceiling artifact, corridors/classrooms lack acoustic ceiling grids & linear LED strips, and L1 commons lacks wood-slat ceiling bays.",
                    "evidence": "Turner turner_003..005.jpg",
                    "view": "audit/walc/second_pass/review_r01/renders/int_04_hiler_theater.png, int_05_L3_walkway_rooms.png",
                },
                {
                    "id": "I-M4",
                    "points": 0.25,
                    "reason": "Severe through-glazing and wall-boundary clipping: L1 booths protrude outdoors into west arcade and exterior brick bleeds inside Hiler Theater walls.",
                    "evidence": "V07 purdue_2026_entry.png, turner_005.jpg",
                    "view": "audit/walc/second_pass/review_r01/renders/cal_05_det_west_entry.png, int_04_hiler_theater.png",
                },
            ],
        },
    }

    for c in ext_criteria.values():
        c["awarded"] = score_criterion(c["max"], c["deductions"])
    for c in int_criteria.values():
        c["awarded"] = score_criterion(c["max"], c["deductions"])

    ext_score = round(sum(c["awarded"] for c in ext_criteria.values()), 2)
    int_score = round(sum(c["awarded"] for c in int_criteria.values()), 2)

    all_ext_findings = [
        {"criterion": k, **d} for k, v in ext_criteria.items() for d in v["deductions"]
    ]
    all_int_findings = [
        {"criterion": k, **d} for k, v in int_criteria.items() for d in v["deductions"]
    ]

    gates = {
        "correct_identity": {
            "result": "pass",
            "evidence": f"Real {asset_size:,}-byte .blend (not LFS pointer), SHA-256 {asset_sha}, Building_walc / Asset_walc / AssetRoot_walc identity transform. Note: build_walc_second_pass.py was edited Dec 8 14:48 while walc.blend on disk is from Dec 7 16:01; graded exact saved walc.blend.",
        },
        "adequate_reference_coverage": {
            "result": "fail",
            "evidence": "Strong exterior + interior photos exist in research/second_pass/buildings/walc/sources/ (V01-V10 + turner_002..005.jpg), but audit/walc/second_pass/sources/ is empty and no coverage_matrix.md or interior_layout.md documents per-face opening schedules or verified vs estimated interior zones.",
        },
        "no_unresolved_material_discrepancy": {
            "result": "fail",
            "evidence": f"{len(all_ext_findings)} material exterior findings and {len(all_int_findings)} material interior findings remain unresolved (including opaque mirror glass, pastel-pink brick, missing east entrance door under canopy, brick battlement teeth under eaves, roof valley gaps, floating atrium columns, brick-textured heritage mural, booths protruding into outdoor west arcade, dark broken Hiler Theater).",
        },
        "saved_file_reopen": {
            "result": "pass",
            "evidence": f"Fresh-opened cleanly in Blender {insp['blender_version']} (51 objects, 49 meshes, 89,312 polys, 34 materials, 0 errors).",
        },
        "expected_collection_export": {
            "result": "pass",
            "evidence": "Collection Asset_walc, Scene Building_walc, AssetRoot_walc identity transform (50 child objects) match modular/manifest.json.",
        },
        "portable_dependencies": {
            "result": "pass",
            "evidence": "0 linked libraries, 0 unpacked external images, 0 missing images, 0 objects without material or UVMap. Two 1024x1024 brick PNGs are packed (note: stored original path strings reference C:\\Users\\gotse\\... — recommend resetting to project-relative paths when repacking).",
        },
        "no_footprint_scale_regression": {
            "result": "pass",
            "evidence": "Wall bounds X=[-17.06, 42.10], Y=[-44.30, 44.06], roof max Z=22.40 m match Purdue GIS FID906 (footprint_local.json X=[-16.86, 42.06], Y=[-44.27, 43.9 main north wall]) and 2018 Indiana LiDAR (p99=22.00 m). Basement extends to Z=-5.05 m (below grade).",
        },
    }

    failed_gates = [k for k, v in gates.items() if v["result"] != "pass"]

    result = {
        "building_id": "walc",
        "building_name": "Thomas S. and Harvey D. Wilmeth Active Learning Center",
        "rank": 1,
        "revision": "r01_saved_dec07",
        "review_round": "review_r01",
        "review_mode": "exterior_and_interior",
        "asset_path": ASSET_REL,
        "asset_sha256": asset_sha,
        "asset_size_bytes": asset_size,
        "reviewer": "walc-grader (independent visual reviewer)",
        "reviewed_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "score": ext_score,
        "exterior_score": ext_score,
        "interior_score": int_score,
        "combined_average_score": round((ext_score + int_score) / 2.0, 2),
        "max_score": 10,
        "criteria": ext_criteria,
        "interior": {
            "score": int_score,
            "max_score": 10,
            "criteria": int_criteria,
            "findings": all_int_findings,
            "accepted": int_score >= 10.0 and len(all_int_findings) == 0,
        },
        "evidence": [
            "research/second_pass/buildings/walc/README.md",
            "research/second_pass/buildings/walc/lidar_measurement_notes.json",
            "research/second_pass/buildings/walc/lidar_plan_observations.png",
            "research/second_pass/buildings/walc/sources/bsa_exterior.webp",
            "research/second_pass/buildings/walc/sources/purdue_2018_facade.jpg",
            "research/second_pass/buildings/walc/sources/purdue_2017_day.jpg",
            "research/second_pass/buildings/walc/sources/purdue_2022_student_life.jpg",
            "research/second_pass/buildings/walc/sources/purdue_2026_entry.png",
            "research/second_pass/buildings/walc/sources/wegiel_blue_hour.jpg",
            "research/second_pass/buildings/walc/sources/gallery_southeast_dean_2021.png",
            "research/second_pass/buildings/walc/sources/aerial_world_imagery.png",
            "research/second_pass/buildings/walc/sources/turner_002.jpg",
            "research/second_pass/buildings/walc/sources/turner_003.jpg",
            "research/second_pass/buildings/walc/sources/turner_004.jpg",
            "research/second_pass/buildings/walc/sources/turner_005.jpg",
            "audit/walc/second_pass/footprint_local.json",
            "audit/walc/second_pass/review_r01/fresh_open_inspect.json",
        ],
        "reviewed_views": [
            "audit/walc/second_pass/review_r01/renders/cal_01_obl_sw_hero.png",
            "audit/walc/second_pass/review_r01/renders/cal_02_obl_nw_hero.png",
            "audit/walc/second_pass/review_r01/renders/cal_03_obl_se_hero.png",
            "audit/walc/second_pass/review_r01/renders/cal_04_elevated_west_v03.png",
            "audit/walc/second_pass/review_r01/renders/cal_05_det_west_entry.png",
            "audit/walc/second_pass/review_r01/renders/cal_06_top_ortho_v10.png",
            "audit/walc/second_pass/review_r01/renders/ext_07_elev_west.png",
            "audit/walc/second_pass/review_r01/renders/ext_08_elev_east.png",
            "audit/walc/second_pass/review_r01/renders/ext_09_elev_north.png",
            "audit/walc/second_pass/review_r01/renders/ext_10_elev_south.png",
            "audit/walc/second_pass/review_r01/renders/ext_12_det_nw_wing.png",
            "audit/walc/second_pass/review_r01/renders/ext_13_det_se_bay_east.png",
            "audit/walc/second_pass/review_r01/renders/ext_14_det_roof_monitor.png",
            "audit/walc/second_pass/review_r01/renders/int_01_reading_room.png",
            "audit/walc/second_pass/review_r01/renders/int_02_atrium_L2.png",
            "audit/walc/second_pass/review_r01/renders/int_03_west_commons_L1.png",
            "audit/walc/second_pass/review_r01/renders/int_04_hiler_theater.png",
            "audit/walc/second_pass/review_r01/renders/int_05_L3_walkway_rooms.png",
            "audit/walc/second_pass/review_r01/renders/cut_01_plan_L1.png",
            "audit/walc/second_pass/review_r01/renders/cut_02_plan_L2.png",
            "audit/walc/second_pass/review_r01/renders/cut_03_plan_L3.png",
            "audit/walc/second_pass/review_r01/renders/cut_04_section_EW.png",
            "audit/walc/second_pass/review_r01/renders/cut_05_section_NS.png",
        ],
        "findings": all_ext_findings,
        "uncertainties": [
            "Full frontal views of the East central courtyard recess and NE/far-East ground service doors remain partially unphotographed in the current dossier (only V09 SE corner and V10 aerial cover East/South).",
            "Basement (Level B, Z=-5.0 m) has no interior reference photos in the dossier and should be clearly documented as an estimate (or verified whether below-zero geometry is desired vs sp_render ground-plane convention).",
        ],
        "gates": gates,
        "failed_gates": failed_gates,
        "acceptance_threshold": 10.0,
        "threshold_approval": null_val() if False else None,
        "accepted": False,
        "overall_accepted": False,
    }

    out_json = os.path.join(OUT_DIR, "result.json")
    with open(out_json, "w") as f:
        json.dump(result, f, indent=2)
    print(f"Saved {out_json}: Exterior={ext_score}/10.0, Interior={int_score}/10.0, Failed gates={failed_gates}")

if __name__ == "__main__":
    evaluate()
