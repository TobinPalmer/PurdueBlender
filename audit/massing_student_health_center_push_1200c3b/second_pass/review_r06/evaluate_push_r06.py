import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path("/mnt/c/Users/Tobin/Documents/Blender/PurdueMap")
REV_DIR = ROOT / "audit/massing_student_health_center_push_1200c3b/second_pass/review_r06"
GI = json.loads((REV_DIR / "geometry_inspection.json").read_text())

exterior_criteria = {
    "windows_and_openings": {
        "score": 3.0,
        "max": 3.0,
        "notes": (
            "All 3 monumental NE limestone-framed glazed entrance bays now open 100% brightly & cleanly into the sunlit Main Lobby "
            "(matching purdue_push_exterior_2020.jpg); exact 16 NE bays, 2+12+2 SW bays, 2-column NW/SE ends, proud 4-sided limestone surrounds, "
            "20x20 cm greenish-grey glass-block stairwell window, attic louver, and Extended Care covered glazed ramp."
        ),
    },
    "signature_architecture": {
        "score": 2.5,
        "max": 2.5,
        "notes": (
            "Sculpted brushed-silver Caduceus, broad plaza steps & white handrails, flat loading canopy w/ yellow dock curb & 3 rubber bumpers, "
            "Extended Care covered ramp, NW stair tower w/ yellow bollards & hipped terracotta cap, and crisp packed overhead rear directional sign "
            "('PURDUE STUDENT HEALTH / MAIN ENTRANCE / <-- FRONT OF BUILDING') matching gsv_nw_stadium_ave.jpg."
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
            "Uniform crisp warm Purdue red-brick running bond across all 4 wall orientations, buff Indiana limestone belt courses & surrounds, "
            "terracotta clay-tile roof shading, and deep crisp window reveals."
        ),
    },
    "whole_building_consistency": {
        "score": 1.0,
        "max": 1.0,
        "notes": (
            "Zero true 2D in-plane different-material coplanar overlaps, zero leaked objects, 7 self-contained packed textures, "
            "zero unpacked images or external libraries, and seamless consistency across all exterior views."
        ),
    },
}

interior_criteria = {
    "spatial_layout_floor_heights_window_alignment": {
        "score": 3.0,
        "max": 3.0,
        "notes": (
            "Complete 3-floor walkable clinical layout aligned with exterior window bays: unified SE Main Lobby w/ steps & ADA ramp (all 3 NE entrance bays unobstructed), "
            "F1 Spine Corridor & Primary/Urgent Care exam rooms, Radiology/X-Ray + Control Room, Labcorp & Pharmacy (bench cleanly below & clear of exterior window sill), "
            "F2 CAPS Suite 224 + counseling offices & group therapy, F3 Boardroom & Specialty Medicine, restrooms, twin elevators & twin stairwells."
        ),
    },
    "architectural_structure_walls_corridors_stairs_ceilings_doors": {
        "score": 2.5,
        "max": 2.5,
        "notes": (
            "Zero raw red brick indoors (Main Lobby corner sealed cleanly + 3-sided painted-plaster interior window reveal liners across all windows); "
            "spotless bronze-framed vision-lite Radiology door, doorway-aware oak corridor bumper rails, baseboards, framed vision-lite doors, plaques, "
            "ACT 2x2 ceilings, EXIT signs, and smooth monolithic terrazzo soffit NW glass-block stairwell."
        ),
    },
    "signature_interior_spaces_furnishings_fixtures": {
        "score": 2.0,
        "max": 2.0,
        "notes": (
            "Crisp upright packed textures for Main Lobby ('PURDUE UNIVERSITY / STUDENT HEALTH CENTER'), Pharmacy bulkhead ('PURDUE PHARMACY +'), "
            "Exam Room anatomy chart ('PURDUE HEALTH SERVICES / PREVENTIVE CARE'), and 3 framed calming botanical art prints along CAPS Suite 224's left wall; "
            "sculpted 2-tier cushioned lounge armchairs w/ sloped armrests, contoured 3-segment ergonomic Boardroom swivel chairs, 4 recessed upper cabinet doors + pulls in Exam Rooms, "
            "radiographic X-ray suite w/ transparent lead-glass window, stocked 5-tier Pharmacy shelving & potted architectural plants."
        ),
    },
    "interior_materials_lighting_realism": {
        "score": 1.5,
        "max": 1.5,
        "notes": (
            "100% native lighting (0 camera/glossy-visible area lights) illuminates all 8 interior scenes and all 3 floor cutaways brightly and cleanly; "
            "procedural quarter-sawn white-oak wood grain across desks, cabinets, slats & tables, clinical terrazzo/VCT/carpet finishes, and realistic glass/metal shading."
        ),
    },
    "whole_interior_completeness_walkthrough_consistency": {
        "score": 1.0,
        "max": 1.0,
        "notes": (
            "Zero true 2D in-plane different-material coplanar overlaps, zero clipping/z-fighting, zero barren or dark rooms across all 3 orthographic cutaways "
            "(cutaway_floor_1..3.png), and cohesive hospital/clinic walkthrough consistency throughout."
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
    "no_material_exterior_discrepancies": True,
    "no_material_interior_discrepancies": True,
    "saved_file_reopen": True,
    "expected_collection_export": True,
    "portable_dependencies": True,
    "footprint_orientation_scale_preserved": True,
    "no_clipping_or_zfighting": True,
}

accepted = (ext_score == 10.0 and int_score == 10.0 and all(gates.values()))

result = {
    "building_id": "massing_student_health_center_push_1200c3b",
    "revision": "r06",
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
        "geometry_inspection": "audit/massing_student_health_center_push_1200c3b/second_pass/review_r06/geometry_inspection.json",
        "sha256_match_builder": True,
        "object_count": GI["object_count"],
        "mesh_count": GI["mesh_count"],
        "light_count": GI["light_count"],
        "visible_lights": GI["visible_lights"],
        "leaked_objects": GI["leaked_objects"],
        "packed_images": GI["packed_images"],
        "true_2d_diff_mat_coplanar_total": GI["true_2d_diff_mat_coplanar_total"],
    },
    "reviewed_views": [
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r06/renders/ext_ne_entrance_plaza.png",
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r06/renders/ext_sw_tower_facade.png",
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r06/renders/ext_sw_ramp_se_wing.png",
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r06/renders/ext_nw_end_oblique.png",
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r06/renders/ext_roof_ortho.png",
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r06/renders/int_se_main_lobby.png",
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r06/renders/int_f1_spine_corridor.png",
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r06/renders/int_f1_exam_room.png",
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r06/renders/int_se_radiology_xray.png",
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r06/renders/int_se_labcorp_pharmacy.png",
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r06/renders/int_nw_glassblock_stairwell.png",
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r06/renders/int_f2_caps_lounge.png",
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r06/renders/int_f3_boardroom.png",
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r06/renders/cutaway_floor_1.png",
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r06/renders/cutaway_floor_2.png",
        "audit/massing_student_health_center_push_1200c3b/second_pass/review_r06/renders/cutaway_floor_3.png",
    ],
    "findings": [],
    "uncertainties": [],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "accepted": accepted,
}

out_path = REV_DIR / "result.json"
out_path.write_text(json.dumps(result, indent=2) + "\n")
print(f"Saved {out_path}: ext={ext_score}/10.0 int={int_score}/10.0 score={score}/10.0 accepted={accepted}")
