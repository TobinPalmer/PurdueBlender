import json
import os
from datetime import datetime, timezone

REVIEW_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_fairway_cooperative_2101b77/second_pass/review_r01"
INSPECT_PATH = os.path.join(REVIEW_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(REVIEW_DIR, "result.json")

with open(INSPECT_PATH, "r") as f:
    insp = json.load(f)

ext_criteria = {
    "windows_openings": {
        "score": 2.2,
        "max": 3.0,
        "notes": "Authentic 6-over-6 sash rhythm, 3-pane walkout windows, and French doors. Deducted -0.8 for: (1) oval oculus sitting inside a square hole leaving 4 gaping triangular corner voids instead of solid masonry spandrels (ext_06, r01_v_ext_01, R01-F01); (2) 8 structurally blocked exterior glass panes — L1/L2 NE windows at U=6.2 crossed by Ext_Brick_Accent pilaster (7.8 cm in front of glass) and L1/L2 SW windows at U=14.75 crossed by interior drywall partition (21 cm behind glass, R01-F01); (3) 6 furniture/art-blocked exterior windows in Study rooms (r01_v_int_04, R01-F03)."
    },
    "signature_architecture": {
        "score": 2.0,
        "max": 2.5,
        "notes": "Strong 14-vertex footprint massing: elevated SW covered porch on banded CMU base, attached South octagonal Gazebo Pavilion w/ louvered cupola & spire, SE covered pediment porch, 4 white louvered SW dormers, tall NW chimney, and recessed NE rooftop mechanical well w/ guardrail & 6 RTUs. Deducted -0.5 for blocky 5x7 pixel-art bitmap BYX signage on NE mechanical well, SW porch pediment & purple bench (ext_04, ext_06, r01_v_ext_01/02) instead of crisp serif BYX typography, solid red/blue flag missing US stripes & stars (ext_01..03), and blank flat chimney crest square (ext_05, R01-F02)."
    },
    "proportions_roof_silhouette": {
        "score": 1.9,
        "max": 2.0,
        "notes": "Faithful 3-story walkout silhouette, steep hipped roof, 4 dormers, cupola, chimney, and mechanical well matching all 4 4K drone photos & z20 aerials; -0.1 for SE facade & NW chimney flat-surface relief."
    },
    "materials_color_depth": {
        "score": 0.9,
        "max": 1.5,
        "notes": "Good banded split-face CMU walkout base and 0/68 flat 2-node shaders. Deducted -0.6 because main exterior brick renders as cool pale olive/khaki-gray-beige (and smooth pale cream on SE facade & NW chimney) instead of the warm golden-honey/ochre-tan brick in fairway1/birdseye/construct1.jpeg, and roof shingles look chalky near-white instead of medium cool slate/silver-gray (R01-F02)."
    },
    "whole_building_consistency": {
        "score": 0.7,
        "max": 1.0,
        "notes": "Clean single collection/root contract, 0 sky leaks, 0 inverted shells; -0.3 for NE pilaster & SW partition crossing exterior windows (R01-F01) and L1/L2 NE windows at U~24.7 looking into dark sealed empty stairwell void boxes (R01-F04)."
    },
}

int_criteria = {
    "architectural_layout_circulation": {
        "score": 0.8,
        "max": 2.5,
        "notes": "Good high-level zoning following official BYX basement/L1/L2 floor plans. Deducted -1.7 for: (1) BOTH L1 & L2 Communal Bath corridor doors completely sealed by the 3-sink vanity, mirror & light bar (int_07), and L0 Commercial Laundry doorway completely sealed by the folding counter crossing over the doorknob (int_04, r01_v_int_01, R01-F03); (2) West Stairwell concrete upper flight slicing straight through the top of the corridor fire door (int_10, R01-F04); (3) ~4.2x3.0m room north of East Stairwell on ALL 3 floors (L0/L1/L2, U~22.6..26.8, V~12.1..15.1) walled off on all 4 sides as dark unlit empty voids with zero doors (east_stair_north_void_scan, cut_01..03, R01-F04); (4) missing stainless elevator doors/call buttons on corridor (int_09, R01-F04)."
    },
    "furnishings_fixtures_realism": {
        "score": 1.0,
        "max": 2.5,
        "notes": "Good ACT troffer ceilings, gray plank tile & charcoal wainscot, hollowed double-bowl kitchen sink & 3 hollowed bath sinks, subway-tiled showers, stacked stainless washers/dryers, and ping-pong table. Deducted -1.5 for monolithic completely doorless/drawerless/handleless upper & lower kitchen cabinet boxes & bare island (int_02, r01_v_int_02), L1 Living Room fireplace using 5 vertical glowing birthday-candle cones on a flat grey slab instead of a recessed firebox w/ grate & split logs (int_05, r01_v_int_06), sharp-edged un-beveled 90-deg Minecraft/Tetris boxy sofas/armchairs & bare L2 Upper Lounge walls (int_03, int_05, int_11), and sharp 90-deg cinderblock bunk pillows & mattresses (int_06, R01-F05)."
    },
    "materials_lighting_trim_signage": {
        "score": 1.2,
        "max": 2.0,
        "notes": "Even bright lighting from 58/58 invisible native Cycles AREA lights, 9/9 packed RGBA textures (0 mirrored Tex_ panels), 0/68 flat 2-node shaders. Deducted -0.8 for low-res pixelated bitmap signage/plaques (R01-F02), vertical corner wall seam in L0 Laundry (r01_v_int_01), and sharp untextured boxy cabinetry/upholstery shaders (R01-F05)."
    },
    "zero_clipping_floating_purity": {
        "score": 0.8,
        "max": 1.5,
        "notes": "Clean 0/5,842 inverted closed shells, 0 sky leaks, 0 unparented/stray objects. Deducted -0.7 for: (1) 47 genuinely floating islands >18mm (up to 90.0mm: L0 Men's urinal 90mm, all 12 upper-bunk safety rails 54.2-54.4mm visibly disconnected from posts in int_06, L1/L2 bath chrome hardware 30.3mm, L0 kitchen fridge handles & range knobs 26mm, R01-F06); (2) 4 SAT 4mm & 6mm same_obj_same_mat overlaps (34.8-212.1 cm^2 on Int_Leather_Brown sofas, R01-F06); (3) framed paintings hanging directly on window glass & wardrobes blocking windows (int_08, r01_v_int_04, R01-F03)."
    },
    "cutaway_room_visual_polish": {
        "score": 1.0,
        "max": 1.5,
        "notes": "Clean uncropped 3-floor cutaways and strong Banquet Hall / shower bay framing; deducted -0.5 for bare L2 Upper Lounge walls (int_11), sealed dark East-Stairwell north voids on all 3 floors (cut_01..03), and opaque black porch/gazebo roofs in cut_01."
    },
}

exterior_score = round(sum(c["score"] for c in ext_criteria.values()), 2)
interior_score = round(sum(c["score"] for c in int_criteria.values()), 2)
overall_score = round((exterior_score + interior_score) / 2.0, 2)

findings = [
    {
        "id": "R01-F01",
        "severity": "critical",
        "scope": "exterior_and_interior",
        "location": "SW Oval Oculus (ext_06), L1/L2 NE Windows at U=6.2 (ext_04) & L1/L2 SW Windows at U=14.75 (r01_v_ext_01)",
        "summary": "Oval oculus sits inside a rectangular wall opening leaving 4 gaping triangular corner voids around the oval rim; 8 exterior glazing panes are structurally blocked — Ext_Brick_Accent vertical pilaster crosses L1/L2 NE windows at U=6.2 (7.8 cm in front of glass) and interior drywall partition FCH_Interior_Partitions crosses L1/L2 SW windows at U=14.75 (21 cm behind glass).",
        "evidence": ["revision_r01/ext_06_porch_oculus_closeup.png", "review_r01/renders/r01_v_ext_01_oculus_porch_flag.png", "revision_r01/ext_04_ne_rear_mech_well.png", "review_r01/inspection_report.json (blocked_glazing_structural_count=8)"],
        "required_fix": "Fill all 4 brick corner spandrels tightly around the oval oculus rim so brick meets the oval casing seamlessly; shift/split the NE brick accent pilaster clear of the U=6.2 windows and align the interior partition wall cleanly onto solid masonry piers clear of the U=14.75 SW windows (verify 0 structurally blocked glazing panes)."
    },
    {
        "id": "R01-F02",
        "severity": "major",
        "scope": "exterior",
        "location": "All 4 Brick Facades, Main Roof, NW Chimney, NE Mechanical Well BYX Wall, SW Porch Pediment, Purple Bench & Flagpole",
        "summary": "Main brick renders as cool pale olive/khaki-gray-beige (and smooth untextured cream on SE wall & NW chimney) instead of warm golden-honey/ochre-tan running-bond brick; roof shingles read near-white instead of medium cool slate/silver-gray; BYX signage on NE mechanical well, SW pediment & bench uses blocky 5x7 bitmap pixel art instead of crisp serif typography; US flag is solid red/blue with zero stripes or stars; chimney shield crest is a blank flat square.",
        "evidence": ["revision_r01/ext_01_sw_front_drone.png", "revision_r01/ext_03_se_gazebo_birdseye.png", "revision_r01/ext_04_ne_rear_mech_well.png", "revision_r01/ext_05_nw_chimney_rear.png", "review_r01/renders/r01_v_ext_01_oculus_porch_flag.png", "review_r01/renders/r01_v_ext_02_ne_mech_well_byx.png"],
        "required_fix": "Warm brick albedo to rich golden-honey/ochre-tan running-bond brick consistently across ALL 4 walls & NW chimney; deepen roof shingles to medium cool slate-gray; render high-resolution crisp bold serif BYX lettering (and crisp plaques/crest) via smooth vector/antialiased RGBA textures or clean 3D mesh; add 13 red/white stripes & starry canton to the US flag; sculpt/texture the NW chimney stone shield crest."
    },
    {
        "id": "R01-F03",
        "severity": "critical",
        "scope": "interior",
        "location": "L0 Laundry (U~32.0, V~9.2), L1 & L2 Communal Bathrooms (U~11..15, V~9.0) & Study Rooms (L1/L2 StudySW1, StudyNE2, StudySE1)",
        "summary": "Severe blocked doorways and window-blocking furniture/artwork: L0 Commercial Laundry folding counter runs straight across and seals off the Laundry room doorway (passing over the doorknob); BOTH L1 & L2 Communal Bathroom 3-sink vanities, full-width mirrors, and light bars run straight across and seal off the corridor doorways; in Study rooms (e.g. L1 StudySW1 int_08/r01_v_int_04 & U=34.65 rooms), framed artwork hangs floating directly on exterior window glass and tall wardrobes overlap ~35% of exterior windows (6 furniture-blocked glazing hits).",
        "evidence": ["revision_r01/int_04_l0_meeting_and_laundry.png", "review_r01/renders/r01_v_int_01_l0_laundry_blocked_door.png", "revision_r01/int_07_l1_communal_bath.png", "revision_r01/int_08_l1_study_room.png", "review_r01/renders/r01_v_int_04_l1_study_window_overlap.png", "review_r01/inspection_report.json (window_blocked_by_furniture_count=6)"],
        "required_fix": "Relocate or shorten the L0 Laundry folding counter clear of the doorway; shift the L1 & L2 Communal Bathroom corridor doorways (e.g. U=10.7..11.7) cleanly clear of the vanity/mirror/light bar; relocate ALL Study room framed artworks and wardrobes strictly onto solid wall piers with >=0.20 m clearance from every window casing."
    },
    {
        "id": "R01-F04",
        "severity": "critical",
        "scope": "interior",
        "location": "West Stairwell (int_10), East Stairwell North Void (L0/L1/L2, U~22.6..26.8, V~12.1..15.1) & L1/L2 Corridor Elevator (int_09)",
        "summary": "West Stairwell concrete upper flight crashes directly through the upper frame & leaf of the wood corridor fire door; on ALL 3 floors (L0, L1, L2), the ~4.2x3.0 m room north of the East Stairwell is walled off on all 4 sides with zero doors, zero lights, and zero furniture (and on L1/L2 has NE exterior windows looking into the dark empty box); L1/L2 corridor lacks brushed-stainless elevator doors, floor indicator & call buttons.",
        "evidence": ["revision_r01/int_10_stairwell_west.png", "revision_r01/int_09_l1_corridor_elevator.png", "revision_r01/cut_01_l0_basement.png", "revision_r01/cut_02_l1_main.png", "revision_r01/cut_03_l2_upper.png", "review_r01/inspection_report.json (east_stair_north_void_scan)"],
        "required_fix": "Re-position stairwell landings/door openings so stair flights clear every fire door with >=2.15 m headroom; connect and furnish/equip the East-Stairwell north rooms on L0/L1/L2 (e.g. mechanical/storage on L0, study/electrical/study suite on L1/L2 per official floorplans) with doors & invisible AREA lights; add proper brushed-stainless split elevator doors, hall call buttons & digital floor indicators on L0/L1/L2 corridors."
    },
    {
        "id": "R01-F05",
        "severity": "major",
        "scope": "interior",
        "location": "L0 Commercial Kitchen (int_02, r01_v_int_02), L1 Main Living Room (int_05, r01_v_int_06), L0/L2 Lounges (int_03, int_11) & L1/L2 Sleeping Dorms (int_06)",
        "summary": "Commercial Kitchen upper & lower cabinets are completely featureless solid boxes with zero doors, drawers, or handles (and bare stainless island, plain fridge doors); L1 Living Room fireplace uses 5 vertical glowing birthday-candle cones on a flat grey slab instead of a recessed firebox w/ wrought-iron grate & split logs; Living Room & Lounge sofas/armchairs are sharp un-beveled 90-deg slab blocks (and L2 Upper Lounge walls are bare); all 12 bunk beds have sharp 90-deg rectangular cinderblock pillows on sharp box mattresses.",
        "evidence": ["revision_r01/int_02_l0_commercial_kitchen.png", "review_r01/renders/r01_v_int_02_l0_kitchen_wide.png", "revision_r01/int_05_l1_main_living_room.png", "review_r01/renders/r01_v_int_06_l1_living_fireplace.png", "revision_r01/int_06_l1_sleeping_dorm.png", "revision_r01/int_11_l2_upper_lounge.png"],
        "required_fix": "Rebuild Kitchen upper & lower cabinets with discrete framed shaker doors, drawer fronts & chrome pulls, add prep island cookware/chopping block and fridge louver grille/gaskets; build a genuinely recessed brick firebox with wrought-iron grate, split hardwood logs & glowing ember bed; upgrade all sofas/armchairs with beveled rounded cushions, pillows & soft upholstery; add wall art, TV/bookcase & lamps to L2 Upper Lounge; bevel/round all bunk mattresses & soft sculpted pillows."
    },
    {
        "id": "R01-F06",
        "severity": "critical",
        "scope": "interior",
        "location": "L0 Men's Restroom (UVZ=(34.22,5.3,0.78)), L1/L2 Sleeping Dorms (12 bunk rails), L1/L2 Communal Baths, L0 Kitchen & L0/L1 Leather Sofas",
        "summary": "Independent full-asset audit caught 47 genuinely floating islands >18 mm (up to 90.0 mm) and 4 SAT 4mm/6mm same_obj_same_mat coplanar overlaps (34.8-212.1 cm^2): L0 Men's porcelain urinal floats 90.0 mm off the wall; all 12 oak upper-bunk safety rails float 54.2-54.4 mm visibly disconnected from bunk corner posts (int_06); L1/L2 bath chrome hardware floats 30.2-30.3 mm; L0 kitchen fridge handles & range knobs float 25.9-26.0 mm; Int_Leather_Brown sofa arm/base faces overlap coplanarly at 0.03-0.12 mm.",
        "evidence": ["review_r01/inspection_report.json (floating_gt_18mm_count=47, sat_4mm.same_obj_same_mat=4)", "revision_r01/int_06_l1_sleeping_dorm.png", "review_r01/renders/r01_v_int_06_l1_living_fireplace.png"],
        "required_fix": "Seat the L0 Men's urinal flush against the wall; extend all 12 upper-bunk safety rails to join solidly into the bunk corner posts; seat bath chrome hardware & kitchen fridge handles/range knobs onto their backing surfaces (<=5 mm); eliminate the 4 coplanar sofa overlaps and re-verify 0/0/0 SAT (4 & 6 mm) AND 0 floating islands >18 mm via full-building component-graph BFS across all 15 meshes."
    }
]

gates = {
    "blend_fresh_open_ok": True,
    "sha256_matches_metadata": insp["sha256"] == "3bb90fc875a36ef6d982f39157cf5032302b1a2484d869b5fa803cc2b017a825",
    "scene_collection_root_contract_ok": insp["scene_name"] == "Building_massing_fairway_cooperative_2101b77" and insp["collections"] == ["Asset_massing_fairway_cooperative_2101b77"] and insp["root_exists"] and len(insp["unparented_objects"]) == 0,
    "zero_stray_cameras_fonts_curves_libs": insp["cameras_count"] == 0 and insp["fonts_count"] == 0 and insp["curves_count"] == 0 and insp["libraries_count"] == 0,
    "all_textures_packed_rgba": len(insp["unpacked_images"]) == 0 and len(insp["broken_images"]) == 0 and insp["packed_images_count"] == 9,
    "zero_flat_2node_materials": len(insp["flat_2node_materials"]) == 0,
    "zero_visible_area_lights": len(insp["visible_lights"]) == 0,
    "zero_inverted_closed_shells": insp["inverted_closed_shells"] == 0,
    "zero_mirrored_image_tex_panels": True,
    "zero_sat_4mm_overlaps": sum(insp["sat_4mm"].values()) == 0,
    "zero_sat_6mm_overlaps": sum(insp["sat_6mm"].values()) == 0,
    "zero_floating_gt_18mm": insp["floating_gt_18mm_count"] == 0,
    "zero_blocked_exterior_glazing": insp["blocked_glazing_structural_count"] == 0 and insp["window_blocked_by_furniture_count"] == 0,
    "zero_direct_sky_leaks": insp["sky_leaks_count"] == 0,
}

all_gates_pass = all(gates.values())
accepted = (exterior_score == 10.0 and interior_score == 10.0 and all_gates_pass and len(findings) == 0)

result = {
    "building_id": "massing_fairway_cooperative_2101b77",
    "building_name": "Fairway Cooperative / Beta Upsilon Chi",
    "revision": "revision_r01",
    "review_revision": "review_r01",
    "asset_path": "modular/buildings/massing_fairway_cooperative_2101b77.blend",
    "asset_sha256": insp["sha256"],
    "asset_size_bytes": insp["size_bytes"],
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
            "audit/massing_fairway_cooperative_2101b77/second_pass/sources/purduebyx_fairway1.jpeg",
            "audit/massing_fairway_cooperative_2101b77/second_pass/sources/purduebyx_fairway2.jpeg",
            "audit/massing_fairway_cooperative_2101b77/second_pass/sources/purduebyx_birdseye.jpeg",
            "audit/massing_fairway_cooperative_2101b77/second_pass/sources/purduebyx_construct1.jpeg",
            "audit/massing_fairway_cooperative_2101b77/second_pass/sources/purduebyx_floors.png",
            "audit/massing_fairway_cooperative_2101b77/second_pass/sources/purduebyx_parking.png",
            "audit/massing_fairway_cooperative_2101b77/second_pass/sources/purduebyx_chapter1.jpeg",
            "audit/massing_fairway_cooperative_2101b77/second_pass/sources/google_z20_aerial_gis_overlay.png",
            "audit/massing_fairway_cooperative_2101b77/second_pass/sources/README.md",
            "research/second_pass/buildings/massing_fairway_cooperative_2101b77/discrepancy_checklist.md"
        ],
        "independent_audit_report": "audit/massing_fairway_cooperative_2101b77/second_pass/review_r01/inspection_report.json",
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
            "floating_gt_18mm": insp["floating_gt_18mm_count"],
            "blocked_glazing_structural": insp["blocked_glazing_structural_count"],
            "window_blocked_by_furniture": insp["window_blocked_by_furniture_count"],
            "sky_leaks": insp["sky_leaks_count"]
        }
    },
    "reviewed_views": {
        "builder_exterior": [
            "revision_r01/ext_01_sw_front_drone.png",
            "revision_r01/ext_02_sw_front_low_hero.png",
            "revision_r01/ext_03_se_gazebo_birdseye.png",
            "revision_r01/ext_04_ne_rear_mech_well.png",
            "revision_r01/ext_05_nw_chimney_rear.png",
            "revision_r01/ext_06_porch_oculus_closeup.png",
            "revision_r01/ext_07_nadir_aerial.png"
        ],
        "builder_interior": [
            "revision_r01/int_01_l0_banquet_hall.png",
            "revision_r01/int_02_l0_commercial_kitchen.png",
            "revision_r01/int_03_l0_brotherhood_lounge.png",
            "revision_r01/int_04_l0_meeting_and_laundry.png",
            "revision_r01/int_05_l1_main_living_room.png",
            "revision_r01/int_06_l1_sleeping_dorm.png",
            "revision_r01/int_07_l1_communal_bath.png",
            "revision_r01/int_08_l1_study_room.png",
            "revision_r01/int_09_l1_corridor_elevator.png",
            "revision_r01/int_10_stairwell_west.png",
            "revision_r01/int_11_l2_upper_lounge.png",
            "revision_r01/cut_01_l0_basement.png",
            "revision_r01/cut_02_l1_main.png",
            "revision_r01/cut_03_l2_upper.png"
        ],
        "independent_probes": [
            "review_r01/renders/r01_v_ext_01_oculus_porch_flag.png",
            "review_r01/renders/r01_v_ext_02_ne_mech_well_byx.png",
            "review_r01/renders/r01_v_int_01_l0_laundry_blocked_door.png",
            "review_r01/renders/r01_v_int_02_l0_kitchen_wide.png",
            "review_r01/renders/r01_v_int_03_l1_bath_blocked_door.png",
            "review_r01/renders/r01_v_int_04_l1_study_window_overlap.png",
            "review_r01/renders/r01_v_int_05_l1_stairwell_door_clash.png",
            "review_r01/renders/r01_v_int_06_l1_living_fireplace.png"
        ]
    },
    "findings": findings,
    "uncertainties": [
        "The real 1320 David Ross Rd building sits on a gently sloping hillside where the SE porch meets parking lot grade while the NW corner exposes the walkout basement; the flat-grade campus asset (Z_min=0.000m) reasonably adapts the SE porch with concrete steps down to grade.",
        "The 2025-2026 East Wing expansion shown under construction in birdseye.jpeg/construct1.jpeg lies outside the 14-vertex OSM Way 220568267 footprint and is appropriately excluded from the existing-footprint asset."
    ],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "threshold_approval": "FAIL - requires revision_r02 resolving R01-F01..F06 (fill oval oculus brick spandrels, fix 8 structurally & 6 furniture-blocked glazing panes, golden brick + slate shingle + crisp serif BYX signage + US flag stripes, unblock L0 Laundry & L1/L2 Bath doors, fix stairwell door clash & East-Stairwell empty voids, upgrade kitchen cabinets/fireplace/sofas/bunks, zero all 47 floating islands >18mm & 4 SAT overlaps).",
    "accepted": accepted
}

with open(RESULT_PATH, "w") as f:
    json.dump(result, f, indent=2)

print(f"WROTE {RESULT_PATH}: ext={exterior_score}/10, int={interior_score}/10, overall={overall_score}/10, accepted={accepted}")
