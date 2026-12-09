import json
import os
from datetime import datetime, timezone

REVIEW_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/chi_psi/second_pass/review_r01"
INSPECT_PATH = os.path.join(REVIEW_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(REVIEW_DIR, "result.json")

with open(INSPECT_PATH, "r") as f:
    insp = json.load(f)

ext_criteria = {
    "windows_openings": {"score": 3.0, "max": 3.0, "notes": "Exact 8-bay NW front rhythm, white casings, limestone sills, dark 1-over-1 sashes, 4 solid white semicircular arched lunettes, right-gable white vertical spandrel panels, SE French doors, 0/170 blocked exterior glazing panes."},
    "signature_architecture": {"score": 2.5, "max": 2.5, "notes": "Verified true NW +Y (+147.740 deg) orientation, twin +1.35 m projecting cross-gables w/ eave returns, white pedimented classical portico on twin tan columns w/ dark medallion, golden-ochre 6-panel door w/ transom & twin lanterns, 3 parallel steel pipe handrails on steps, pure-mesh 3D brushed-gold staggered X Psi + CHI PSI lettering (0 FONT/CURVE), front slat bench/rack, SE rear concrete patio w/ picnic table, firepit & twin louvered HVAC condensers."},
    "proportions_roof_silhouette": {"score": 2.0, "max": 2.0, "notes": "Watertight manifold 4-slope espresso-brown shingle hipped main roof (Z_eave=7.05m, Z_ridge=10.65m) intersected cleanly by twin cross-gables (Z_peak=9.18m), gutters, 4 downspouts, exact 12 evenly spaced SE roof box vents & 3 NE plumbing stacks matching google_z20_aerial.png, exact local_coordinates=true frame & Z_min=0.000m."},
    "materials_color_depth": {"score": 1.3, "max": 1.5, "notes": "Strong warm russet brick, espresso shingle, limestone, brushed-gold lettering, and 16/16 packed RGBA textures (0/47 flat 2-node shaders). Deducted -0.2 for smooth single-lobe green clay/potato boxwood shrub blobs (R01-F06) and clear instead of frosted privacy glass on the 3 exterior 2F Communal Bathroom windows."},
    "whole_building_consistency": {"score": 0.9, "max": 1.0, "notes": "Clean 4-facade & roof harmony, 0 massing leaks, 0 SAT 4/6mm overlaps, 0 inverted closed shells, 0 negative UVs, 0 sky leaks; minor deduction (-0.1) for boxwood foliage simplification & clear bath glazing (R01-F06)."},
}

int_criteria = {
    "architectural_layout_circulation": {"score": 1.2, "max": 2.5, "notes": "Strong 2-story fraternity lodge zoning (10 furnished bedrooms, Great Hall, Billiards Bay, Library, Dining Hall, Kitchen, Pantry, Laundry, Powder Room, 2F Spa Bath, Study Nook). Deducted -1.3 for Butler's Pantry south doorway into Commercial Kitchen completely sealed by the kitchen north counter/backsplash/upper cabinet (R01-F01), 1F SE Egress Stairwell cutting diagonally across the NE window + empty dark 1F SE dead-end alcove (R01-F05), and a floor-to-ceiling vertical open wall slit at the 2F East Corridor corner (R01-F04)."},
    "furnishings_fixtures_realism": {"score": 1.4, "max": 2.5, "notes": "Good Chi Psi crest/rug/composite, hollowed double-bowl kitchen sink & 3 hollowed 2F bath sinks, recessed firebox w/ logs/embers, billiards table, and 4 front-load washers/dryers. Deducted -1.1 for monolithic ~6m doorless floor-plank upper kitchen cabinet box, exhaust hood overlapping SE window casing, bare cylinder stockpot & detergent jugs, floor-plank-wrapped solid box Laundry folding table & Dining pedestals, plain box boiler (R01-F03), and Pantry coat bench shelf clipping dry-goods shelving upright (R01-F01)."},
    "materials_lighting_trim_signage": {"score": 1.6, "max": 2.0, "notes": "Bright, even illumination from 26/26 invisible native Cycles AREA lights, 16/16 packed RGBA textures, 0/47 flat shaders, zero raw brick indoors. Deducted -0.4 for discontinuous crown molding & baseboard gaps on solid walls (R01-F04), clear instead of frosted 2F bathroom exterior windows (R01-F06), and oak floor-plank texture wrapped across cabinet/furniture boxes (R01-F03)."},
    "zero_clipping_floating_purity": {"score": 1.2, "max": 1.5, "notes": "Zero SAT 4/6mm overlaps (0/0/0), 0/3,323 inverted closed shells, 0 negative UVs, 0/170 blocked exterior glazing, 0 direct sky leaks. Deducted -0.3 for 14 genuinely floating islands >18mm (30-135mm 1F Laundry overhead shelf, 3 brackets & 4 jugs; 28-48mm 2F Communal Bath 3 toilet stall doors & 3 latches, R01-F02) plus Pantry bench-to-shelf clipping (R01-F01)."},
    "cutaway_room_visual_polish": {"score": 1.4, "max": 1.5, "notes": "Clean uncropped floor cutaways and well-composed interior vistas. Deducted -0.1 for 2F Stair Gallery duplicate parallel corner newels / cramped stub railing (R01-F04) and bare 1F SE stair alcove (R01-F05)."},
}

exterior_score = round(sum(c["score"] for c in ext_criteria.values()), 2)
interior_score = round(sum(c["score"] for c in int_criteria.values()), 2)
overall_score = round((exterior_score + interior_score) / 2.0, 2)

findings = [
    {
        "id": "R01-F01",
        "severity": "critical",
        "scope": "interior",
        "location": "1F Butler's Pantry (UVZ ~ (-5.95, 0.0, 1.5)) & Commercial Kitchen North Wall (V ~ -1.8 m)",
        "summary": "Commercial Kitchen north cabinets, countertop, and subway-tile backsplash run straight across and completely seal off the Butler's Pantry south doorway into the Kitchen; Pantry coat bench upper shelf also clips into the wooden dry-goods shelving upright.",
        "evidence": ["review_r01/renders/r01_v_int_04_1f_pantry.png", "revision_r01/renders_interior/int_cut_01_floor1.png", "review_r01/inspection_report.json (pantry_access_scan U=-7.0 -V hits ChiPsi_Bath_Tile at 1.824m)"],
        "required_fix": "Split or terminate the Kitchen north base cabinets, countertop, tile backsplash, and upper cabinets cleanly clear of the Butler's Pantry south doorway so full unobstructed circulation exists between Pantry and Kitchen; shorten or shift the Pantry coat bench upper shelf cleanly clear of the dry-goods shelving upright."
    },
    {
        "id": "R01-F02",
        "severity": "critical",
        "scope": "interior",
        "location": "1F Laundry East Wall (U ~ -8.915..-8.94, V ~ 1.76..4.72, Z ~ 1.87..2.37) & 2F Communal Spa Bath Toilet Stalls (U ~ -10.76, V ~ -5.64/-4.80/-3.96, Z ~ 4.17..5.87)",
        "summary": "Independent component-graph connectivity audit detected 14 genuinely floating islands >18 mm (up to 135 mm): the 1F Laundry overhead oak shelf and all 3 wrought-iron wall brackets float 30.0 mm off the east wall (leaving 4 detergent cylinders disconnected at 135 mm), and all 3 walnut 2F toilet stall doors float 28.0 mm in mid-air between pilasters with zero hinge hardware (leaving 3 stainless latches at 48 mm).",
        "evidence": ["review_r01/renders/r01_v_int_09_1f_laundry_shelf_gap.png", "review_r01/renders/r01_v_int_05_2f_bath_stalls_windows.png", "review_r01/inspection_report.json (floating_gt_18mm_count=14)"],
        "required_fix": "Seat the Laundry shelf & 3 iron brackets flush against the east wall (<=5 mm gap); add upper/lower steel barrel hinges connecting each of the 3 toilet stall doors solidly to its adjacent aluminum pilaster (<=5 mm contact); verify 0 floating islands >18 mm via full component-graph BFS from Z<=0.12 m."
    },
    {
        "id": "R01-F03",
        "severity": "major",
        "scope": "interior",
        "location": "1F Commercial Kitchen (U ~ -12.1..-3.4, V ~ -9.2..-1.8), 1F Laundry (U ~ -12.1..-8.6, V ~ 1.8..7.9) & 1F Dining Hall",
        "summary": "Commercial Kitchen upper cabinet is a single ~6 m unbroken floor-plank-textured wood box with zero cabinet doors, divisions, or handles; stainless exhaust hood juts across/overlaps the edge of the SE rear window casing; prep island stockpot and 4 Laundry detergent jugs are bare uncapped cylinders; Laundry folding table is a solid plank-wrapped box block; hydronic boiler is a plain dark-grey box with 2 pipes; horizontal oak floor-plank texture is mapped across furniture/cabinet boxes.",
        "evidence": ["review_r01/renders/r01_v_int_03_1f_kitchen_wide.png", "revision_r01/renders_interior/int_06_1f_commercial_kitchen.png", "revision_r01/renders_interior/int_07_1f_laundry_powder.png", "review_r01/renders/r01_v_int_09_1f_laundry_shelf_gap.png", "revision_r01/renders_interior/int_05_1f_dining_hall.png"],
        "required_fix": "Rebuild upper kitchen cabinets as discrete framed shaker doors with pulls (clear of the Pantry doorway); shift/compact the range & hood cleanly clear of the SE window trim; add lid/knob/handles to the stockpot, necks/caps/handles to the detergent jugs, proper legs/doors to the Laundry folding table, gauges/manifold valves to the boiler, and non-floorboard wood cabinetry UVs on cabinets/tables."
    },
    {
        "id": "R01-F04",
        "severity": "major",
        "scope": "interior",
        "location": "2F East Corridor corner (U ~ 8.5..9.5, V ~ 1.0), 1F Great Hall (right of Dining archway & left of Fireplace), 1F Pantry back wall, 2F Rm210 & 2F Main Stair Gallery",
        "summary": "Floor-to-ceiling vertical open wall slit at the 2F East Corridor corner looks straight into the adjacent NE bedroom window; thin vertical seam left of Great Hall fireplace; visible missing segments/gaps in crown molding & baseboards on solid walls (Great Hall right wall, Pantry back wall, Rm210 right wall); 2F Stair Gallery guardrail uses duplicate parallel corner newel posts separated by a ~2 cm slit plus a cramped stub railing alongside the upper flight handrail.",
        "evidence": ["review_r01/renders/r01_v_int_06_2f_se_stair_rm210.png", "review_r01/renders/r01_v_int_02_1f_fireplace_trim.png", "revision_r01/renders_interior/int_02_1f_great_hall_fireplace.png", "review_r01/renders/r01_v_int_04_1f_pantry.png", "review_r01/renders/r01_v_int_08_2f_rm210_interior.png", "review_r01/renders/r01_v_int_01_2f_stair_top_egress.png"],
        "required_fix": "Close all interior wall corner junctions watertightly (zero vertical slits); make baseboards and crown molding continuous across every solid wall span; unify each 2F Stair Gallery guardrail corner into a single clean shared newel post and merge the upper flight handrail cleanly into the gallery landing post."
    },
    {
        "id": "R01-F05",
        "severity": "moderate",
        "scope": "interior",
        "location": "1F SE Egress Stairwell & Rear Alcove (U ~ 9.4..12.15, V ~ -9.2..-1.6, Z ~ 0.48..3.70)",
        "summary": "Upper flight of the 1F SE Egress Stairwell cuts diagonally across the upper corner of the NE exterior window, the lower flight lacks a handrail/guardrail, and the ~2.5 x 2.0 m alcove south of the stair mid-landing (V ~ -7.0..-9.2) is an empty, dark, unfurnished dead-end recess.",
        "evidence": ["review_r01/renders/r01_v_int_07_1f_se_stair.png", "revision_r01/renders_interior/int_cut_01_floor1.png"],
        "required_fix": "Adjust the SE Egress Stairwell geometry/landing so the stair soffit clears the NE window cleanly, add continuous handrails along both flights, and finish/furnish the 1F SE rear alcove (e.g. boot bench/coat hooks/utility shelving & lighting)."
    },
    {
        "id": "R01-F06",
        "severity": "minor",
        "scope": "exterior_and_interior",
        "location": "NW/SE Foundation Perimeter (11 boxwood shrubs) & 2F Communal Spa Bathroom Exterior Windows (SW V=-6.8/-2.8, SE U=-10.1)",
        "summary": "The 11 foundation boxwood shrubs render as smooth single-lobe green clay/potato blobs rather than multi-lobe textured broadleaf evergreen shrubs; the 3 exterior windows in the 2F Communal Spa Bathroom use clear transparent glass instead of frosted privacy glass (contradicting changelog.md).",
        "evidence": ["review_r01/renders/r01_v_ext_01_nw_front_close.png", "revision_r01/renders_exterior/ext_01_nw_front_hero.png", "review_r01/renders/r01_v_int_05_2f_bath_stalls_windows.png"],
        "required_fix": "Upgrade the 11 foundation shrubs to multi-lobe leafy/bumped broadleaf boxwood clusters with natural foliage variation, and assign ChiPsi_Frosted_Glass to the 3 exterior 2F Communal Spa Bathroom windows."
    }
]

gates = {
    "blend_fresh_open_ok": True,
    "sha256_matches_metadata": insp["sha256"] == "255a83228f7afe95d623ab480af9bf79d277477c53b8652ee11591fabd2191bd",
    "scene_collection_contract_ok": insp["scene_name"] == "Building_chi_psi" and insp["collections"] == ["Asset_chi_psi"],
    "zero_massing_datablock_leaks": len(insp["massing_leaks"]) == 0,
    "zero_stray_cameras_fonts_curves_libs": insp["cameras_count"] == 0 and insp["fonts_count"] == 0 and insp["curves_count"] == 0 and insp["libraries_count"] == 0,
    "all_textures_packed_rgba": len(insp["unpacked_images"]) == 0 and len(insp["broken_images"]) == 0 and insp["packed_images_count"] == 16,
    "zero_flat_2node_materials": len(insp["flat_2node_materials"]) == 0,
    "zero_visible_area_lights": len(insp["visible_lights"]) == 0,
    "zero_inverted_closed_shells": insp["inverted_closed_shells"] == 0,
    "zero_visible_mirrored_uvs": insp["neg_uv_visible_count"] == 0,
    "zero_sat_4mm_overlaps": sum(insp["sat_4mm"].values()) == 0,
    "zero_sat_6mm_overlaps": sum(insp["sat_6mm"].values()) == 0,
    "zero_floating_gt_18mm": insp["floating_gt_18mm_count"] == 0,
    "zero_blocked_exterior_glazing": insp["blocked_glazing_count"] == 0,
    "zero_direct_sky_leaks": insp["sky_leaks_count"] == 0,
}

all_gates_pass = all(gates.values())
accepted = (exterior_score == 10.0 and interior_score == 10.0 and all_gates_pass and len(findings) == 0)

result = {
    "building_id": "chi_psi",
    "building_name": "Chi Psi Fraternity Lodge (Alpha Epsilon Tau)",
    "revision": "revision_r01",
    "review_revision": "review_r01",
    "asset_path": "modular/buildings/chi_psi.blend",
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
            "audit/chi_psi/second_pass/sources/chipsi_lodge_front_2024_native.jpg",
            "audit/chi_psi/second_pass/sources/chipsi_lodge_front_2024_crop.png",
            "audit/chi_psi/second_pass/sources/esri_z20_aerial_gis_overlay.png",
            "audit/chi_psi/second_pass/sources/google_z20_aerial.png",
            "audit/chi_psi/second_pass/sources/bing_z19_aerial.png",
            "audit/chi_psi/second_pass/sources/README.md",
            "research/second_pass/buildings/chi_psi/discrepancy_checklist.md",
            "research/second_pass/buildings/chi_psi/interior_layout.md"
        ],
        "independent_audit_report": "audit/chi_psi/second_pass/review_r01/inspection_report.json",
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
            "neg_uv_visible": insp["neg_uv_visible_count"],
            "floating_gt_18mm": insp["floating_gt_18mm_count"],
            "blocked_exterior_glazing": insp["blocked_glazing_count"],
            "sky_leaks": insp["sky_leaks_count"]
        }
    },
    "reviewed_views": {
        "builder_exterior": [
            "revision_r01/renders_exterior/ext_01_nw_front_hero.png",
            "revision_r01/renders_exterior/ext_02_nw_portico_signage_close.png",
            "revision_r01/renders_exterior/ext_03_nw_ne_oblique.png",
            "revision_r01/renders_exterior/ext_04_nw_sw_oblique.png",
            "revision_r01/renders_exterior/ext_05_se_rear_patio.png",
            "revision_r01/renders_exterior/ext_06_top_ortho_roof.png",
            "revision_r01/renders_exterior/ext_07_aerial_elevated.png"
        ],
        "builder_interior": [
            "revision_r01/renders_interior/int_01_1f_grand_foyer_stair.png",
            "revision_r01/renders_interior/int_02_1f_great_hall_fireplace.png",
            "revision_r01/renders_interior/int_03_1f_billiards_bay.png",
            "revision_r01/renders_interior/int_04_1f_library_study.png",
            "revision_r01/renders_interior/int_05_1f_dining_hall.png",
            "revision_r01/renders_interior/int_06_1f_commercial_kitchen.png",
            "revision_r01/renders_interior/int_07_1f_laundry_powder.png",
            "revision_r01/renders_interior/int_08_1f_powder_room.png",
            "revision_r01/renders_interior/int_09_2f_stair_gallery.png",
            "revision_r01/renders_interior/int_10_2f_gable_bedroom.png",
            "revision_r01/renders_interior/int_11_2f_communal_bath.png",
            "revision_r01/renders_interior/int_cut_01_floor1.png",
            "revision_r01/renders_interior/int_cut_02_floor2.png"
        ],
        "independent_probes": [
            "review_r01/renders/r01_v_ext_01_nw_front_close.png",
            "review_r01/renders/r01_v_ext_02_se_rear_vents_patio.png",
            "review_r01/renders/r01_v_int_01_2f_stair_top_egress.png",
            "review_r01/renders/r01_v_int_02_1f_fireplace_trim.png",
            "review_r01/renders/r01_v_int_03_1f_kitchen_wide.png",
            "review_r01/renders/r01_v_int_04_1f_pantry.png",
            "review_r01/renders/r01_v_int_05_2f_bath_stalls_windows.png",
            "review_r01/renders/r01_v_int_06_2f_se_stair_rm210.png",
            "review_r01/renders/r01_v_int_07_1f_se_stair.png",
            "review_r01/renders/r01_v_int_08_2f_rm210_interior.png",
            "review_r01/renders/r01_v_int_09_1f_laundry_shelf_gap.png"
        ]
    },
    "findings": findings,
    "uncertainties": [
        "Real-world interior room layout of 950 David Ross Rd is inferred from exterior window bays, aerial footprint, and standard fraternity lodge programming; grading evaluates architectural realism, circulation validity, craftsmanship, and zero-defect execution.",
        "The real lodge sits on a sloped embankment above the David Ross Rd parking lot requiring ~8 entrance steps; the flat-grade modular campus asset (Z_min=0.000 m, 1F floor 0.48 m) appropriately adapts the 3-rail entrance flight to 3-4 steps."
    ],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "threshold_approval": "FAIL - requires revision_r02 resolving R01-F01..F06 (zero floating >18mm, unobstructed Pantry->Kitchen doorway, shaker upper kitchen cabinets & window-clear hood, watertight corridor corner & continuous trim, SE stair clearance, frosted 2F bath windows & leafy boxwoods).",
    "accepted": accepted
}

with open(RESULT_PATH, "w") as f:
    json.dump(result, f, indent=2)

print(f"WROTE {RESULT_PATH}: ext={exterior_score}/10, int={interior_score}/10, overall={overall_score}/10, accepted={accepted}")
