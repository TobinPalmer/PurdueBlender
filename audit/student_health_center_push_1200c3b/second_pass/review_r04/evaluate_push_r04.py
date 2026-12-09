import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path("/mnt/c/Users/Tobin/Documents/Blender/PurdueMap")
REV_DIR = ROOT / "audit/massing_student_health_center_push_1200c3b/second_pass/review_r04"
GI = json.loads((REV_DIR / "geometry_inspection.json").read_text())

exterior_criteria = {
    "windows_and_openings": {
        "score": 2.65,
        "max": 3.0,
        "notes": (
            "Exact 16 NE bays, 2+12+2 SW bays, 2-column NW/SE ends, proud 4-sided limestone surrounds, "
            "20x20 cm greenish-grey glass-block stairwell window, attic louver, and Extended Care covered ramp. "
            "Deduction (-0.35): The right-most Bay 3 of the 3 monumental NE glazed entrance bays (ext_ne_entrance_plaza.png) "
            "is visibly backed/blocked by a dark solid brown wall right behind the glass instead of opening brightly into the Main Lobby like Bays 1 & 2 (purdue_push_exterior_2020.jpg)."
        ),
    },
    "signature_architecture": {
        "score": 2.35,
        "max": 2.5,
        "notes": (
            "Excellent sculpted brushed-silver Caduceus, broad plaza steps & white handrails, flat loading canopy w/ yellow dock curb & 3 rubber bumpers, "
            "Extended Care covered ramp, NW stair tower w/ yellow bollards & hipped terracotta cap. "
            "Deduction (-0.15): Overhead directional sign above SW rear entrance canopy shows 4 blank grey bars instead of readable 'PURDUE STUDENT HEALTH / MAIN ENTRANCE' signage (gsv_nw_stadium_ave.jpg)."
        ),
    },
    "proportions_wings_roof_silhouette": {
        "score": 2.0,
        "max": 2.0,
        "notes": (
            "Exact 13-vertex GIS FID 274 footprint preserved in identity campus world coordinates (56.89x71.20x17.44 m), "
            "pixel-faithful match to IGIO Spring 2023 orthophoto (mitered terracotta hipped roof, recessed dark EPDM central roof well w/ 3 monitors, "
            "NW hipped tower cap + red-brick chimney, SE white flat EPDM wing)."
        ),
    },
    "material_color_trim_depth": {
        "score": 1.5,
        "max": 1.5,
        "notes": (
            "Uniform crisp warm Purdue red-brick running bond across all 4 wall orientations, clean buff Indiana limestone belt courses & surrounds, "
            "terracotta clay-tile roof shading, and deep window reveals."
        ),
    },
    "whole_building_consistency": {
        "score": 1.0,
        "max": 1.0,
        "notes": (
            "Zero true 2D in-plane different-material coplanar overlaps, zero leaked objects, zero external dependencies, "
            "and spotless exterior consistency across all 6 independent views."
        ),
    },
}

interior_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "score": 2.70,
        "max": 3.0,
        "notes": (
            "Complete 3-floor walkable clinical layout (unified SE Main Lobby w/ steps & ADA ramp, F1 Spine Corridor & Primary/Urgent Care exam rooms, "
            "Radiology/X-Ray + Control Room, Labcorp & Pharmacy, F2 CAPS Suite 224 + counseling offices, F3 Boardroom & Specialty Medicine, restrooms, elevators & twin stairwells). "
            "Deductions (-0.30): Labcorp black/white countertop runs straight across the lower third of the right exterior window opening (int_se_labcorp_pharmacy.png); "
            "NE Entrance Bay 3 is blocked by the NW interior corner wall behind the glass."
        ),
    },
    "architectural_structure_walls_corridors_stairs_ceilings_doors": {
        "score": 2.25,
        "max": 2.5,
        "notes": (
            "Spotless F1 Spine Corridor (doorway-aware oak bumper rails, baseboards, framed vision-lite doors, plaques, ACT 2x2 ceilings, EXIT signs) "
            "and gorgeous NW glass-block stairwell w/ smooth monolithic terrazzo soffits. "
            "Deductions (-0.25): Raw exterior red brick is exposed inside the left corner of the Main Lobby (left of navy accent wall in int_se_main_lobby.png) "
            "and inside interior window jamb reveals (int_se_main_lobby.png, int_f2_caps_lounge.png); minor thin vertical white seam artifact next to Radiology door vision lite."
        ),
    },
    "signature_interior_spaces_furnishings_fixtures": {
        "score": 1.55,
        "max": 2.0,
        "notes": (
            "Strong clinical storytelling across Lobby, Exam Room, Radiology X-Ray suite, Labcorp/Pharmacy, CAPS Suite 224 & F3 Boardroom. "
            "Deductions (-0.45): Blank unlabeled gold/yellow signage bars on Main Lobby navy accent wall & Pharmacy bulkhead plus blank white exam-room chart; "
            "rigid 90-degree flat-plank lounge armchairs (Lobby, CAPS, Labcorp) & sharp plank boardroom chairs; "
            "seamless tan upper exam-room cabinet lacks vertical door seams/pulls; long blank left wall in CAPS Suite 224 lounge needs framed art/plants."
        ),
    },
    "interior_materials_lighting_realism": {
        "score": 1.45,
        "max": 1.5,
        "notes": (
            "100% native lighting (0 visible-to-camera/glossy area lights) illuminates all 8 views and all 3 floor cutaways brightly and cleanly. "
            "Minor deduction (-0.05): Add subtle wood grain to oak cabinetry/desks/slats."
        ),
    },
    "whole_interior_completeness_walkthrough_consistency": {
        "score": 1.0,
        "max": 1.0,
        "notes": (
            "Zero true 2D in-plane different-material coplanar overlaps, zero dark voids across all 3 orthographic floor cutaways (cutaway_floor_1..3.png), "
            "and strong walkable continuity throughout."
        ),
    },
}

ext_score = round(sum(c["score"] for c in exterior_criteria.values()), 2)
int_score = round(sum(c["score"] for c in interior_criteria.values()), 2)
score = min(ext_score, int_score)

gates = {
    "identity": True,
    "exterior_reference_coverage": True,
    "interior_reference_coverage": True,
    "no_material_exterior_discrepancies": False,
    "no_material_interior_discrepancies": False,
    "saved_file_reopen": True,
    "expected_collection_export": True,
    "portable_dependencies": True,
    "footprint_orientation_scale_preserved": True,
    "no_clipping_or_zfighting": False,
}

accepted = (ext_score == 10.0 and int_score == 10.0 and all(gates.values()))

result = {
    "building_id": "massing_student_health_center_push_1200c3b",
    "revision": "r04",
    "asset_path": "modular/buildings/massing_student_health_center_push_1200c3b.blend",
    "asset_sha256": GI["asset_sha256"],
    "reviewer": "verifier-3",
    "reviewed_at": datetime.now(timezone.utc).isoformat(),
    "exterior_score": ext_score,
    "interior_score": int_score,
    "score": score,
    "max_score": 10,
    "exterior_criteria": exterior_criteria,
    "interior_criteria": interior_criteria,
    "evidence": {
        "dossier": "research/second_pass/buildings/massing_student_health_center_push_1200c3b/README.md",
        "source_index": "audit/massing_student_health_center_push_1200c3b/second_pass/sources/source_index.json",
        "inspected_sources": [
            "audit/massing_student_health_center_push_1200c3b/second_pass/sources/purdue_push_exterior_2020.jpg",
            "audit/massing_student_health_center_push_1200c3b/second_pass/sources/indiana_2023_push_orthophoto.jpg",
            "audit/massing_student_health_center_push_1200c3b/second_pass/sources/gsv_nw_stadium_ave.jpg",
            "audit/massing_student_health_center_push_1200c3b/second_pass/sources/gsv_sw_ramp_closeup.jpg",
            "audit/massing_student_health_center_push_1200c3b/second_pass/sources/gsv_ne_nw_end.jpg",
            "audit/massing_student_health_center_push_1200c3b/second_pass/sources/gsv_nw_end_closeup.jpg",
            "audit/massing_student_health_center_push_1200c3b/second_pass/sources/gsv_sw_univ_south.jpg",
        ],
        "geometry_inspection": "audit/massing_student_health_center_push_1200c3b/second_pass/review_r04/geometry_inspection.json",
        "sha256_match_builder": True,
        "object_count": GI["object_count"],
        "mesh_count": GI["mesh_count"],
        "light_count": GI["light_count"],
        "visible_lights": GI["visible_lights"],
        "leaked_objects": GI["leaked_objects"],
        "true_2d_diff_mat_coplanar_total": GI["true_2d_diff_mat_coplanar_total"],
    },
    "reviewed_views": [
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r04/renders/ext_ne_entrance_plaza.png",
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r04/renders/ext_sw_tower_facade.png",
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r04/renders/ext_sw_ramp_se_wing.png",
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r04/renders/ext_nw_end_oblique.png",
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r04/renders/ext_se_oblique_full.png",
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r04/renders/ext_roof_ortho.png",
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r04/renders/int_se_main_lobby.png",
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r04/renders/int_f1_spine_corridor.png",
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r04/renders/int_f1_exam_room.png",
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r04/renders/int_se_radiology_xray.png",
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r04/renders/int_se_labcorp_pharmacy.png",
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r04/renders/int_nw_glassblock_stairwell.png",
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r04/renders/int_f2_caps_lounge.png",
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r04/renders/int_f3_boardroom.png",
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r04/renders/cutaway_floor_1.png",
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r04/renders/cutaway_floor_2.png",
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r04/renders/cutaway_floor_3.png",
    ],
    "findings": [
        "EXT-1 [Unblock NE Entrance Bay 3]: Clear the dark brown brick/solid interior wall sitting directly behind the right-most Bay 3 of the 3 monumental NE entrance glazed bays (ext_ne_entrance_plaza.png) so all 3 entrance bays open brightly into the unified Main Lobby per purdue_push_exterior_2020.jpg.",
        "EXT-2 [SW Rear Directional Sign]: Replace the 4 blank grey bars on the overhead sign above the SW rear canopy (ext_sw_tower_facade.png) with a crisp packed texture reading 'PURDUE STUDENT HEALTH / MAIN ENTRANCE / FRONT OF BUILDING <-' per gsv_nw_stadium_ave.jpg.",
        "INT-1 [Eliminate Raw Brick Inside Lobby & Window Reveals + Labcorp Window Overlap]: Seal the vertical strip of raw exterior red brick visible at the left corner of the Main Lobby (left of navy accent wall in int_se_main_lobby.png) and line all interior window jamb reveals in white drywall/trim (eliminating raw red brick visible in window reveals of int_se_main_lobby.png & int_f2_caps_lounge.png); keep the Labcorp bench/countertop cleanly clear of the right exterior window opening (currently cutting across the lower third of the window in int_se_labcorp_pharmacy.png); clean the thin vertical white seam next to the Radiology door vision lite.",
        "INT-2 [Packed Signage & Clinical Graphics]: Replace blank solid-color signage bars in Main Lobby ('PURDUE UNIVERSITY STUDENT HEALTH CENTER' on navy wall), Pharmacy bulkhead ('PHARMACY'), and Exam Room framed chart (clinical anatomical/health diagram) with crisp packed procedural textures.",
        "INT-3 [Sculpted Chairs, Cabinet Seams & CAPS Wall Decor]: Upgrade sharp 90-degree flat-plank lounge armchairs (Main Lobby, CAPS, Labcorp) and flat-plank F3 Boardroom chairs with gently angled/beveled cushions and contoured armrests; add vertical door-seam grooves & pulls to Exam Room upper cabinets; add framed art/potted plants along the long blank left wall of CAPS Suite 224 lounge and subtle wood grain to oak surfaces.",
    ],
    "uncertainties": [],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "accepted": accepted,
}

out_path = REV_DIR / "result.json"
out_path.write_text(json.dumps(result, indent=2) + "\n")
print(f"Saved {out_path}: ext={ext_score}/10.0 int={int_score}/10.0 score={score}/10.0 accepted={accepted}")
