import json
import os
from datetime import datetime, timezone

REVIEW_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_house_970455277_a3fb72a/second_pass/review_r01"
INSPECT_PATH = os.path.join(REVIEW_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(REVIEW_DIR, "result.json")

with open(INSPECT_PATH, "r") as f:
    insp = json.load(f)

ext_criteria = {
    "windows_openings": {
        "score": 2.4,
        "max": 3.0,
        "notes": "Authentic 5-bay West fenestration (L1 limestone-trimmed unshuttered, L2/L3 charcoal-shuttered w/ keystones & paired center windows), 4 East L1 French patio door pairs, 6-bay East L2/L3 windows, cardinal-red double doors w/ transom, triple-arch pavilion openings. Deducted -0.6 for: (1) all 4 L2/L3 Communal Bath East windows using clear transparent glass instead of frosted privacy glass (r01_v_int_05, R01-F05); (2) 2 structurally blocked East windows at X=7.09, Y=2.28, Z=7.88/11.08 crossed by wall_butter partitions 23 cm behind glass (R01-F02); (3) 2 furniture-blocked North windows at X=-4.8, Y=14.09, Z=4.68/7.88 (L1 House Director headboard & L2 NW2 bunk, r01_v_ext_02, r01_v_int_04, R01-F02)."
    },
    "signature_architecture": {
        "score": 2.4,
        "max": 2.5,
        "notes": "Outstanding 1:1 Krittenbrink Architecture fidelity (242 S. Grant St / FID 929): rusticated cream-limestone parking podium w/ 2 East garage bays, parking apron w/ wheel stops, bollards, hydrant & SE/NE stairs, West brick triple-arch pavilion w/ crisp right-reading 3D dark-bronze A O Pi & gold-bordered 242 plaque, twin brick cheek-wall staircases, monumental 6-column Tuscan portico ([1]-[2]-[2]-[1]) w/ recessed downlights, 1-story SE brick mechanical wing screening 4 rooftop HVAC units, North wicker terrace, and bright-red ALPHA OMICRON PI porch bench. Deducted -0.1 for 6 L0 North podium garage openings missing the white vertical-picket railings present on West/South/East (r01_v_ext_02, R01-F06) and boxy sharp-edged terrace wicker chairs."
    },
    "proportions_roof_silhouette": {
        "score": 2.0,
        "max": 2.0,
        "notes": "Exact stepped Neo-Georgian silhouette, stepped outer West corners w/ downspouts, watertight charcoal-brown shingle hipped roof w/ central West white triangular gable pediment & twin vent stacks, exact local_coordinates=true frame matching FID 929 (996.58 m^2, 18.7 x 34.5 m)."
    },
    "materials_color_depth": {
        "score": 1.4,
        "max": 1.5,
        "notes": "Rich multi-tone Indiana russet running-bond brick, cream rusticated limestone, crisp charcoal shutters, warm architectural shingle roof, 0/70 flat 2-node shaders, 11/11 packed RGBA textures (0 mirrored TEX_IMAGE UVs). Deducted -0.1 for non-portable /var/folders/.../T/ temp filepaths retained on all 11 packed image datablocks (R01-F06) and optically clear 2F/3F bath windows (R01-F05)."
    },
    "whole_building_consistency": {
        "score": 0.9,
        "max": 1.0,
        "notes": "Superb 360-deg Krittenbrink architectural consistency, 0/0/0 BVH SAT (4 & 6 mm), 0/7,454 inverted shells, 0 sky leaks; -0.1 for North podium railing omission & East/North window clashes (R01-F02, R01-F06)."
    },
}

int_criteria = {
    "architectural_layout_circulation": {
        "score": 1.1,
        "max": 2.5,
        "notes": "Extraordinary Krittenbrink interior zoning (Carrara-marble antique-mirror Foyer, Sky-Blue Coffered Dining Hall, 15-Lite Sliding Pocket Doors into 4-Wall Deep-Teal Chapter Study, SW Lounge, 54-slot Mailroom, SE Kitchen, L2/L3 Built-In Bunk Suites, Seafoam-Teal Hex-Tile Baths, Laundry). Deducted -1.4 for: (1) L1 SE Commercial Kitchen doorway COMPLETELY WALLED SHUT by the Deep-Teal Chapter Room's solid teal south drywall panel AND exposing raw exterior red brick along the doorway top/left jambs (5 brick hits, r01_v_int_01, cutaway_l1, R01-F01); (2) ENTIRE L1->L2 & L2->L3 Grand Staircases (356 islands) floating 10.0 cm past the Y=-4.000 floor slab edge over open stairwell void (R01-F03); (3) 2 structurally blocked East windows & 2 furniture-blocked North windows (R01-F02)."
    },
    "furnishings_fixtures_realism": {
        "score": 1.3,
        "max": 2.5,
        "notes": "Standout antique-mirror foyer divider, hollow open-filigree gold drum chandeliers, brass lantern cages, 54-slot mail cubbies, built-in white bunk suites w/ ladders & diamond floor tiles, hollowed stainless kitchen sink & 4 hollowed bath undermount sinks, 4 front-load washers & utility sink. Deducted -1.2 for: (1) L1 Foyer black console holding 3 solid blank rectangular brown blocks instead of standing bronze A O Pi letters (r01_v_int_02 vs krittenbrink_aoii_04); (2) all 4 plaid armchairs (r01_v_int_03), SW Lounge grey L-sectional (int_06) & L2/L3 Lounge sofas/chairs (int_11) built as razor-sharp un-beveled 90-deg flat white/pink Lego cubes w/ zero plaid pattern & zero throw pillows; (3) Kitchen blank featureless white sink cabinet box & faceted flat-top cylinder stockpot (r01_v_int_01); (4) sparse L1 House Director's Suite w/ pillow-less bed blocking North window, zero nightstand/lamp/wardrobe (r01_v_int_04), and sharp 90-deg brick bunk pillows + bare bunk desks (int_09, R01-F04)."
    },
    "materials_lighting_trim_signage": {
        "score": 1.2,
        "max": 2.0,
        "notes": "Bright even illumination (56/56 invisible AREA lights), veined Carrara marble & glossy seafoam-teal hex tile, crisp packed art (0 mirrored UVs), 0/70 flat shaders. Deducted -0.8 for: (1) flat featureless uniform tan L1 floor with zero hardwood plank lines/grain (int_03..07, r01_v_int_03 vs dark-walnut planks in krittenbrink_aoii_05..08); (2) clear transparent glass instead of frosted privacy glass on all 4 L2/L3 Bath East windows + flat un-tiled shower stall & kitchen backsplash walls (r01_v_int_05, r01_v_int_01); (3) white chair rail stopping abruptly ~2 m short of the corner in the Deep-Teal Chapter Room (r01_v_int_03 upper-right, R01-F05)."
    },
    "zero_clipping_floating_purity": {
        "score": 0.8,
        "max": 1.5,
        "notes": "Spotless 0/0/0 strict BVH SAT (4 & 6 mm), 0/7,454 inverted closed shells, 0 sky leaks, 0 mirrored image UVs. Deducted -0.7 for 357 floating islands >18 mm via component-graph BFS (the entire L1->L2 & L2->L3 Grand Staircases detached 100 mm past the Y=-4.000 floor slab edge, R01-F03), exposed exterior brick in Kitchen doorway (R01-F01), and 4 blocked exterior windows (R01-F02)."
    },
    "cutaway_room_visual_polish": {
        "score": 1.2,
        "max": 1.5,
        "notes": "Excellent 4-level isometric cutaways and magazine-worthy hero staging; deducted -0.3 for sealed-off Kitchen, bare House Director's Suite, and sharp Lego sofas/flat L1 floor."
    },
}

exterior_score = round(sum(c["score"] for c in ext_criteria.values()), 2)
interior_score = round(sum(c["score"] for c in int_criteria.values()), 2)
overall_score = round((exterior_score + interior_score) / 2.0, 2)

findings = [
    {
        "id": "R01-F01",
        "severity": "critical",
        "scope": "interior",
        "location": "L1 SE Commercial Kitchen North Doorway (X ~ 1.5..3.5, Y ~ -14.0, Z ~ 3.05..5.65)",
        "summary": "L1 SE Commercial Kitchen doorway into the Deep-Teal Chapter Room is COMPLETELY WALLED SHUT by the solid peacock-teal drywall liner on the Chapter Room side (making the Kitchen 100% unreachable!), and raw exterior red brick is exposed along the top & left edges of the cut-out opening (5 brick hits in inspection_report.json).",
        "evidence": ["review_r01/renders/r01_v_int_01_l1_kitchen_close.png", "revision_r01/renders_interior/int_08_l1_se_commercial_kitchen.png", "revision_r01/renders_interior/cutaway_l1.png", "review_r01/inspection_report.json (kitchen_exposed_brick_hits=5)"],
        "required_fix": "Cut a clean full-height framed doorway opening through BOTH the Deep-Teal south drywall liner and the main south brick wall, wrap all 4 sides of the deep doorway jamb/header in white wood/drywall trim (0 exposed indoor brick!), and shift/compact the Kitchen prep island clear of the doorway swing."
    },
    {
        "id": "R01-F02",
        "severity": "critical",
        "scope": "exterior_and_interior",
        "location": "L2/L3 East Windows at (7.09, 2.28, 7.88/11.08) & L1/L2 North Windows at (-4.8, 14.09, 4.68/7.88)",
        "summary": "2 East exterior windows (L2 & L3 at Y=2.28) are structurally blocked by interior wall_butter partition walls crossing 23 cm behind the glass; 2 North exterior windows (L1 & L2 at X=-4.8) are blocked by interior furniture — L1 House Director's dark-walnut bed headboard covers half the North window (r01_v_ext_02, r01_v_int_04) and L2 NW2 white bunk overlaps the North window.",
        "evidence": ["review_r01/inspection_report.json (blocked_glazing_structural_count=2, window_blocked_by_furniture_count=2)", "review_r01/renders/r01_v_ext_02_north_podium_terrace.png", "review_r01/renders/r01_v_int_04_l1_house_director.png"],
        "required_fix": "Align the L2/L3 Communal Bath south partition wall onto the solid East brick pier strictly clear of the Y=2.28 East windows; rotate/relocate the L1 House Director's bed & L2 NW2 bunk cleanly onto solid walls with >=0.25 m clearance from every North window casing (verify 0 structurally or furniture-blocked glazing panes)."
    },
    {
        "id": "R01-F03",
        "severity": "critical",
        "scope": "interior",
        "location": "L1->L2 & L2->L3 Grand Staircase (X ~ -4.3..-3.1, Y = -4.000..-3.900, Z = 3.05..9.45)",
        "summary": "Independent full-building component-graph BFS from Z<=0.12 m detected 357 floating islands >18 mm: both L1 (Z=3.050) and L2 (Z=6.250) floor slabs terminate at Y=-4.000 m while the Grand Staircase bottom steps begin at Y=-3.900 m — leaving a 10.0 cm (100 mm) open chasm that disconnects all 178 + 178 = 356 treads, risers, stringers, balusters & handrails on Floors 1 & 2 from the building structure.",
        "evidence": ["review_r01/inspection_report.json (floating_gt_18mm_count=357)"],
        "required_fix": "Extend the L1 & L2 floor slabs/stairwell headers (or shift the Grand Staircase starter treads/stringers south to Y=-4.000 m) so both L1->L2 and L2->L3 staircases bear solidly on the floor slabs with <=5 mm contact at bottom and top landings, and verify 0 floating islands >18 mm via full-building component-graph BFS from Z<=0.12 m."
    },
    {
        "id": "R01-F04",
        "severity": "major",
        "scope": "interior",
        "location": "L1 Foyer Console (r01_v_int_02), L1 Deep-Teal Study & SW Lounge (r01_v_int_03, int_06), L2/L3 Lounges (int_11), L1 Kitchen (r01_v_int_01), L1 House Director's Suite (r01_v_int_04) & Bunk Suites (int_09)",
        "summary": "Foyer black console displays 3 solid blank rectangular brown blocks instead of standing bronze A O Pi letters (krittenbrink_aoii_04); all 4 plaid armchairs (r01_v_int_03), SW Lounge grey L-sectional (int_06) & L2/L3 Lounge sofas/chairs (int_11) are razor-sharp un-beveled 90-deg flat white/pink Lego cubes with zero plaid texture & zero throw pillows; Kitchen sink base is a blank featureless white box & stockpot is a faceted flat-top cylinder; L1 House Director's Suite has a bare pillow-less bed blocking the window with no nightstand, lamp, or wardrobe; Bunk Suites have sharp 90-deg brick pillows & bare study desks.",
        "evidence": ["review_r01/renders/r01_v_int_02_l1_foyer_console.png", "review_r01/renders/r01_v_int_03_l1_teal_chairs_floor.png", "revision_r01/renders_interior/int_06_l1_residential_lounge_stair.png", "revision_r01/renders_interior/int_11_l2_study_lounge_stairwell.png", "review_r01/renders/r01_v_int_01_l1_kitchen_close.png", "review_r01/renders/r01_v_int_04_l1_house_director.png", "revision_r01/renders_interior/int_09_l2_builtin_bunk_suite.png"],
        "required_fix": "Replace the 3 blank console blocks with genuine 3D standing bronze A O Pi letters; add beveled/rounded cushions, patterned plaid upholstery on the 4 Teal Room armchairs, warm grey upholstery + throw pillows on the SW L-sectional, and rounded cushions/pillows on L2/L3 Lounge seating; add framed cabinet doors/pulls & lidded handled stockpot in Kitchen; furnish L1 House Director's Suite cleanly clear of windows w/ pillows, nightstand/lamp, dresser/wardrobe & art; round bunk pillows and add desk lamps/books on bunk study desks."
    },
    {
        "id": "R01-F05",
        "severity": "major",
        "scope": "exterior_and_interior",
        "location": "L1 Hardwood Floors (int_03..07, r01_v_int_03), L2/L3 Communal Bath East Windows & Showers (r01_v_int_05), L1 Kitchen Backsplash (r01_v_int_01) & Deep-Teal Room Chair Rail (r01_v_int_03)",
        "summary": "L1 hardwood floors render as a completely flat uniform tan slab with zero wood plank lines or grain (krittenbrink_aoii_05..08 have rich dark-walnut plank hardwood); all 4 L2/L3 Communal Bath East exterior windows use optically clear transparent glass showing blue horizon instead of milky frosted privacy glass; the 3 walk-in showers & Kitchen backsplash appear flat white with zero visible subway-tile grout relief; the Deep-Teal Chapter Room white chair rail stops abruptly ~2 m short of the corner (r01_v_int_03 upper-right).",
        "evidence": ["review_r01/renders/r01_v_int_03_l1_teal_chairs_floor.png", "review_r01/renders/r01_v_int_05_l2_bath_vanity_window.png", "review_r01/renders/r01_v_int_01_l1_kitchen_close.png"],
        "required_fix": "Add packed-RGBA or crisp UV-mapped walnut hardwood plank flooring across L1 Dining/Chapter Study/SW Lounge/Mailroom; upgrade L2/L3 Communal Bath East windows to true milky acid-etched frosted privacy glass (Translucent + micro-bumped Glossy + IsShadowRay->Transparent); add visible crisp grout relief to shower & kitchen subway tiles (plus chrome showerheads/mixing valves); complete the white chair rail continuously around all 4 walls of the Deep-Teal Chapter Room."
    },
    {
        "id": "R01-F06",
        "severity": "minor",
        "scope": "exterior",
        "location": "L0 North Podium Openings (r01_v_ext_02), North Wicker Terrace (ext_06) & All 11 Packed Image Datablocks",
        "summary": "All 6 L0 North rusticated-limestone podium garage openings are missing the white vertical-picket railings present on West, South & East; North terrace wicker chairs are sharp-edged tan blocks; all 11 packed RGBA images retain non-portable macOS /var/folders/.../T/ temp filepaths.",
        "evidence": ["review_r01/renders/r01_v_ext_02_north_podium_terrace.png", "revision_r01/renders_exterior/ext_06_closeup_north_wicker_terrace.png", "review_r01/inspection_report.json (packed_images filepaths)"],
        "required_fix": "Add matching white vertical-picket railings across all 6 L0 North podium garage openings, refine North wicker lounge chairs with woven dark-espresso wicker texture & beveled cushions, and clear img.filepath = '' on all packed image datablocks before saving."
    }
]

gates = {
    "blend_fresh_open_ok": True,
    "sha256_matches_metadata": insp["sha256"] == "24380275a455dc421bed93df2778203d5e9281d46f81202b6bab3f143112f74e",
    "scene_collection_root_contract_ok": insp["scene_name"] == "Building_massing_house_970455277_a3fb72a" and insp["collections"] == ["Asset_massing_house_970455277_a3fb72a"] and insp["root_exists"] and len(insp["unparented_objects"]) == 0,
    "zero_stray_cameras_fonts_curves_libs": insp["cameras_count"] == 0 and insp["fonts_count"] == 0 and insp["curves_count"] == 0 and insp["libraries_count"] == 0,
    "all_textures_packed_rgba_portable": len(insp["unpacked_images"]) == 0 and len(insp["broken_images"]) == 0 and insp["packed_images_count"] == 11 and all("/var/folders" not in (p.get("filepath") or "") for p in insp["packed_images"]),
    "zero_flat_2node_materials": len(insp["flat_2node_materials"]) == 0,
    "zero_visible_area_lights": len(insp["visible_lights"]) == 0,
    "zero_inverted_closed_shells": insp["inverted_closed_shells"] == 0,
    "zero_mirrored_image_tex_uvs": insp["mirrored_img_uvs_count"] == 0,
    "zero_sat_4mm_overlaps": sum(insp["sat_4mm"].values()) == 0,
    "zero_sat_6mm_overlaps": sum(insp["sat_6mm"].values()) == 0,
    "zero_floating_gt_18mm_bfs": insp["floating_gt_18mm_count"] == 0,
    "zero_blocked_exterior_glazing": insp["blocked_glazing_structural_count"] == 0 and insp["window_blocked_by_furniture_count"] == 0,
    "zero_direct_sky_leaks": insp["sky_leaks_count"] == 0,
    "zero_kitchen_exposed_brick": len(insp["kitchen_exposed_brick_hits"]) == 0,
}

all_gates_pass = all(gates.values())
accepted = (exterior_score == 10.0 and interior_score == 10.0 and all_gates_pass and len(findings) == 0)

result = {
    "building_id": "massing_house_970455277_a3fb72a",
    "building_name": "Alpha Omicron Pi — Phi Upsilon Chapter House (242 S. Grant St, FID 929)",
    "revision": "revision_r01",
    "review_revision": "review_r01",
    "asset_path": "modular/buildings/massing_house_970455277_a3fb72a.blend",
    "asset_sha256": insp["sha256"],
    "asset_size_bytes": insp["size_bytes"],
    "relocation_target_campus_xy": [307.5, -753.6],
    "reviewer": "verifier-1 (Independent Visual Reviewer #1, Gemini)",
    "reviewed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "score": overall_score,
    "exterior_score": exterior_score,
    "interior_score": interior_score,
    "max_score": 10.0,
    "criteria": ext_criteria,
    "interior_criteria": int_criteria,
    "evidence": {
        "sources_inspected": [
            "audit/massing_house_970455277_a3fb72a/second_pass/sources/krittenbrink_aoii_00_1-GRN7972-HDR-Dark-Pavement.jpg",
            "audit/massing_house_970455277_a3fb72a/second_pass/sources/krittenbrink_aoii_01_3-GRN8025-HDR-Dark-Pavement.jpg",
            "audit/massing_house_970455277_a3fb72a/second_pass/sources/krittenbrink_aoii_02_4-GRN7999-HDR.jpg",
            "audit/massing_house_970455277_a3fb72a/second_pass/sources/krittenbrink_aoii_03_5-DSC-5988.jpg",
            "audit/massing_house_970455277_a3fb72a/second_pass/sources/krittenbrink_aoii_04_8-DSC-5789.jpg",
            "audit/massing_house_970455277_a3fb72a/second_pass/sources/krittenbrink_aoii_05_11-DSC-5740.jpg",
            "audit/massing_house_970455277_a3fb72a/second_pass/sources/krittenbrink_aoii_06_13-DSC-5971.jpg",
            "audit/massing_house_970455277_a3fb72a/second_pass/sources/krittenbrink_aoii_07_14-SC-5819.jpg",
            "audit/massing_house_970455277_a3fb72a/second_pass/sources/krittenbrink_aoii_08_16-DSC-6060.jpg",
            "audit/massing_house_970455277_a3fb72a/second_pass/sources/krittenbrink_aoii_09_17-GRN7953-HDR.jpg",
            "audit/massing_house_970455277_a3fb72a/second_pass/sources/krittenbrink_aoii_10_19-GRN7944-HDR.jpg",
            "audit/massing_house_970455277_a3fb72a/second_pass/sources/krittenbrink_aoii_11_20-DSC-5917.jpg",
            "audit/massing_house_970455277_a3fb72a/second_pass/sources/google_z20_242_grant_fid929_overlay.png",
            "audit/massing_house_970455277_a3fb72a/second_pass/sources/aoii_official_01.jpg",
            "audit/massing_house_970455277_a3fb72a/second_pass/sources/README.md"
        ],
        "independent_audit_report": "audit/massing_house_970455277_a3fb72a/second_pass/review_r01/inspection_report.json",
        "key_metrics": {
            "mesh_objects": insp["mesh_objects_count"],
            "verts": insp["total_verts"],
            "polys": insp["total_polys"],
            "islands": insp["islands_total"],
            "lights": insp["lights_total"],
            "packed_rgba_images": insp["packed_images_count"],
            "materials": insp["materials_total"],
            "sat_4mm": insp["sat_4mm"],
            "sat_6mm": insp["sat_6mm"],
            "inverted_closed_shells": insp["inverted_closed_shells"],
            "mirrored_img_uvs": insp["mirrored_img_uvs_count"],
            "floating_gt_18mm_bfs": insp["floating_gt_18mm_count"],
            "blocked_glazing_structural": insp["blocked_glazing_structural_count"],
            "window_blocked_by_furniture": insp["window_blocked_by_furniture_count"],
            "sky_leaks": insp["sky_leaks_count"],
            "kitchen_exposed_brick_hits": len(insp["kitchen_exposed_brick_hits"])
        }
    },
    "reviewed_views": {
        "builder_exterior": [f"revision_r01/renders_exterior/{f}" for f in [
            "ext_01_west_front_hero.png", "ext_02_sw_oblique_hero.png", "ext_03_se_east_parking_deck.png",
            "ext_04_nw_oblique_wicker_terrace.png", "ext_05_closeup_portico_aoii_arches.png",
            "ext_06_closeup_north_wicker_terrace.png", "ext_07_closeup_west_red_bench.png",
            "ext_08_aerial_sw.png", "ext_09_aerial_ne.png", "ext_10_aerial_nadir_top.png"
        ]],
        "builder_interior": [f"revision_r01/renders_interior/{f}" for f in [
            "cutaway_l0.png", "cutaway_l1.png", "cutaway_l2.png", "cutaway_l3.png",
            "int_01_l0_grade_vestibule_garage.png", "int_02_l1_grand_marble_foyer.png",
            "int_03_l1_coffered_dining_hall.png", "int_04_l1_pocket_doors_teal_room.png",
            "int_05_l1_deep_teal_chapter_lounge.png", "int_06_l1_residential_lounge_stair.png",
            "int_07_l1_mailroom_mudroom.png", "int_08_l1_se_commercial_kitchen.png",
            "int_09_l2_builtin_bunk_suite.png", "int_10_l2_teal_hex_bathroom.png",
            "int_11_l2_study_lounge_stairwell.png", "int_12_l3_laundry_room.png"
        ]],
        "independent_probes": [
            "review_r01/renders/r01_v_ext_01_west_portico_aoii.png",
            "review_r01/renders/r01_v_ext_02_north_podium_terrace.png",
            "review_r01/renders/r01_v_int_01_l1_kitchen_close.png",
            "review_r01/renders/r01_v_int_02_l1_foyer_console.png",
            "review_r01/renders/r01_v_int_03_l1_teal_chairs_floor.png",
            "review_r01/renders/r01_v_int_04_l1_house_director.png",
            "review_r01/renders/r01_v_int_05_l2_bath_vanity_window.png"
        ]
    },
    "findings": findings,
    "uncertainties": [
        "Per coordinator direction (#221), building the true 242 S. Grant St (Purdue GIS FID 929 / OSM Way 970455222) house in local_coordinates=true inside massing_house_970455277_a3fb72a.blend with master relocation target (307.5, -753.6) is the approved resolution of the R214 location conflict."
    ],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "threshold_approval": "FAIL - requires revision_r02 resolving R01-F01..F06 (open & trim walled-shut L1 SE Kitchen doorway w/ 0 exposed brick, fix 2 East & 2 North blocked windows, anchor floating L1/L2 Grand Staircases solidly onto Y=-4.000 floor slabs for 0 BFS floating >18mm, replace Foyer console blocks w/ 3D A O Pi + upgrade Lego sofas/Kitchen cabinets/House Director Suite/bunk pillows, add walnut plank L1 floor + true frosted L2/L3 bath windows + subway tile grout + continuous Teal Room chair rail, add L0 North podium railings & clear temp image filepaths).",
    "accepted": accepted
}

with open(RESULT_PATH, "w") as f:
    json.dump(result, f, indent=2)

print(f"WROTE {RESULT_PATH}: ext={exterior_score}/10, int={interior_score}/10, overall={overall_score}/10, accepted={accepted}")
