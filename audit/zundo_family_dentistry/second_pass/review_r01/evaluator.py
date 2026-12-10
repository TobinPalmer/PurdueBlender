#!/usr/bin/env python3
"""Independent Review Evaluator — R224 Zundo Family Dentistry (zundo_family_dentistry) review_r01."""

import json
import os
from datetime import datetime, timezone

BASE = "/Users/tobin/Documents/Code/Blender/PurdueMap"
BID = "zundo_family_dentistry"
MANIFEST_ID = "massing_zundo_family_dentistry_f840e2b"
OUT_DIR = os.path.join(BASE, "audit", BID, "second_pass", "review_r01")
INSP_PATH = os.path.join(OUT_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(OUT_DIR, "result.json")

INDEPENDENT_PROBES = [
    f"audit/{BID}/second_pass/review_r01/renders/r01_probe_ext_01_se_valley_porch_sign.png",
    f"audit/{BID}/second_pass/review_r01/renders/r01_probe_ext_02_sw_porch_west_hvac.png",
    f"audit/{BID}/second_pass/review_r01/renders/r01_probe_ext_03_ne_monument_lindberg.png",
    f"audit/{BID}/second_pass/review_r01/renders/r01_probe_int_01_reception_arch_nook.png",
    f"audit/{BID}/second_pass/review_r01/renders/r01_probe_int_02_op1_chair_window.png",
    f"audit/{BID}/second_pass/review_r01/renders/r01_probe_int_03_steril_cbct_corridor.png",
    f"audit/{BID}/second_pass/review_r01/renders/r01_probe_int_04_ada_restroom_closeup.png",
]


def main():
    with open(INSP_PATH, "r", encoding="utf-8") as f:
        insp = json.load(f)

    for rel in INDEPENDENT_PROBES:
        abs_p = os.path.join(BASE, rel)
        assert os.path.isfile(abs_p) and os.path.getsize(abs_p) > 40_000, f"Missing/tiny probe: {abs_p}"

    c = insp["contract"]
    m = insp["materials"]
    s4 = insp["sat_coplanar_audit"]["4mm"]
    s6 = insp["sat_coplanar_audit"]["6mm"]
    ts = insp["topology_and_shells_audit"]
    fl18 = insp["floating_audit"]["18mm_ground_12cm"]
    fl25 = insp["floating_audit"]["25mm_ground_12cm"]
    uv = insp["uv_mirror_audit"]

    gates = {
        "sha256_verified": insp["asset_sha256"] == "17eb9f1bf2d93be53d211ee63f855c564d93b74a59e51a796099f10ca09a8a7f",
        "sole_collection_and_identity_root": bool(c["sole_collection_ok"] and c["root_ok"]),
        "min_z_ge_0": bool(insp["bounds_local_m"]["min_z_ge_0"]),
        "zero_strays_cameras_fonts_curves_ext_libs": (
            len(c["unparented_objects"]) == 0
            and len(c["camera_objects"]) == 0
            and len(c["font_objects"]) == 0
            and len(c["curve_objects"]) == 0
            and len(c["font_datablocks"]) == 0
            and len(c["external_libraries"]) == 0
        ),
        "zero_visible_camera_lights": len(c["visible_camera_lights"]) == 0,
        "portable_packed_textures_all_valid": (
            len(c["packed_images"]) == 11
            and len(c["unpacked_images"]) == 0
            and len(c["bad_packed_image_paths"]) == 0
        ),
        "zero_flat_2node_and_bad_procedural_shaders": (
            m["flat_2node_count"] == 0
            and len(m["brick_tex_object_coord_materials"]) == 0
            and len(m["wave_wood_materials"]) == 0
        ),
        "zero_non_manifold_and_smooth_gt65_edges": ts["non_manifold_edges"] == 0 and ts["smooth_gt65_edges"] == 0,
        "zero_inverted_closed_shells": ts["inverted_count"] == 0,
        "zero_floating_islands_18mm_and_25mm": fl18["floating_count"] == 0 and fl25["floating_count"] == 0,
        "zero_mirrored_image_uv_faces": uv["mirrored_uv_face_count"] == 0,
        "zero_sat_overlaps_4mm_and_6mm": (
            s4["diff_mat_same_normal"] == 0
            and s4["cross_obj_same_mat_same_normal"] == 0
            and s4["same_obj_same_mat_same_normal"] == 0
            and s6["diff_mat_same_normal"] == 0
            and s6["cross_obj_same_mat_same_normal"] == 0
            and s6["same_obj_same_mat_same_normal"] == 0
        ),
        "zero_visual_and_architectural_defects": False,
    }

    exterior_criteria = {
        "massing_silhouette_proportions": {
            "score": 8.2,
            "max": 10.0,
            "notes": (
                "T-shaped 5:12 cross-gable roof massing, 45-deg valleys, twin West rooftop vents, and SE/South "
                "porches match S02 aerials well. Deducted for SE Patient Porch sign crashing up into the main "
                "roof eave/gutter & valley and pitch-black open triangular void notches at all 6 gable rake/eave returns."
            ),
        },
        "facade_fenestration_openings": {
            "score": 8.6,
            "max": 10.0,
            "notes": (
                "15 real punched divided-lite windows with drywall reveals & white wood casings, buff brick wainscot, "
                "limestone water-table, and cream clapboard siding. Deducted for open gable corner soffit returns "
                "and bright washed-out monument sign contrast."
            ),
        },
        "roofing_entries_site_details": {
            "score": 6.6,
            "max": 10.0,
            "notes": (
                "Major visual defects: SE Porch header sign penetrates main roof eave/gutter (dark backing pokes "
                "above canopy in ext_02), all 6 gable rake/eave corners show pitch-black hollow triangular gaps, "
                "and all foundation boxwood shrubs are identical smooth pale-green gumdrop half-sphere blobs."
            ),
        },
        "materials_textures_signage": {
            "score": 7.4,
            "max": 10.0,
            "notes": (
                "56 multi-node PBR shaders, 11/11 portable packed RGBA textures, 0 mirrored UVs. Deducted because "
                "tex_zundo_brand_sign.png clips '18' and 'R' off the subtitle at the border frame and its thin "
                "crescent-smile 'u' washes out in sunlight so outdoor signs read 'Z ndo'."
            ),
        },
        "geometry_hygiene_contract": {
            "score": 6.2,
            "max": 10.0,
            "notes": (
                "Contract, min_z=0.0, 0 non-manifold, 0 smooth >65 deg, 0 inverted, and 0/2,364 BFS floating are "
                "clean, but independent exact 2D-clipped SAT found 279 diff-mat + 73 same-obj overlaps at 4mm "
                "(402 + 111 at 6mm), including literal 0.0mm coplanar glass/chrome, autoclave slate/chrome, "
                "roof flashing, and limestone water-table corners missed by the builder's audit."
            ),
        },
    }

    interior_criteria = {
        "layout_circulation_floorplan_fidelity": {
            "score": 8.6,
            "max": 10.0,
            "notes": (
                "All 11 clinic zones present and walkable with logical clinical spine circulation. Deducted for "
                "Staff Breakroom 112 door swinging into kitchenette counter, missing 4-bay staff lockers per "
                "interior_layout.md, and Doctors' Office 111 blue guest armchair shoved directly into the bookcase."
            ),
        },
        "architectural_enclosure_and_continuity": {
            "score": 6.8,
            "max": 10.0,
            "notes": (
                "Ceilings and window reveals are generally clean, but BOTH T-junction inside corners expose vertical "
                "exterior wall strips with hairline corner cracks inside ADA Restroom 104 (X=+3.37, Y=-4.11) and "
                "Staff Breakroom 112 (X=+3.37, Y=+5.47); Restroom 104 tile has a dark vertical seam at the window "
                "jamb; and Compressor Room 105 vertical suction pipe crosses straight in front of the South window."
            ),
        },
        "furnishings_fixtures_equipment_realism": {
            "score": 6.8,
            "max": 10.0,
            "notes": (
                "Good hollowed sinks, reception armchairs, spoked stools, and 24-seg toilet/Sloan/grab bars. Deducted "
                "for dead-flat horizontal dental patient chairs, blocky autoclave/cassette/CBCT/compressor primitives, "
                "floating black slab on breakroom fridge, solid opaque waste bin block, missing CBCT desk chair & "
                "keyboard/mouse, and rectangular prism door levers."
            ),
        },
        "materials_lighting_trim_signage": {
            "score": 7.0,
            "max": 10.0,
            "notes": (
                "Even glare-free interior lighting and clean oak/VCT/subway textures, but Reception logo sign clips "
                "'18' and 'R' at border edges, all clinical corridor room plaques are blank solid-blue squares, "
                "Restroom 104 mirror is frameless with no vanity light, and interior geometry has large SAT overlaps "
                "(90 at 5mm door kickplates 856cm2, 9 at 2mm cabinet-baseboard 635cm2, 34 at 1.9-3mm books/walnut)."
            ),
        },
        "cutaway_and_room_visual_polish": {
            "score": 6.8,
            "max": 10.0,
            "notes": (
                "Clean floorplan overview, but sterile blank white clinical corridor & bare Reception-archway vista, "
                "no visible patient X-ray/education monitor in Op 1/Op 3 renders, plus exposed corner seams and "
                "equipment blockiness."
            ),
        },
    }

    findings = [
        {
            "id": "R01-F01",
            "severity": "CRITICAL",
            "scope": "exterior",
            "location": "SE Patient Entry Porch canopy (X=+4.5..+8.2, Y=-4.3..-5.8, Z=3.0..3.6) & all 6 gable rake/eave corners",
            "summary": "SE Porch shingled canopy roof slab slices horizontally straight through the middle of the 'Zundo Family Dentistry' sign text while crashing into main roof eave/valley; pitch-black open triangular gaps at all 6 gable rake/eave returns.",
            "required_fix": (
                "Mount the SE Porch Zundo header sign cleanly in front of (or on the vertical fascia face of) the SE porch "
                "canopy with zero canopy-roof intersection through the sign face and >=80mm vertical clearance below the "
                "main roof overhang/gutter/valley. Seal all 6 gable-to-eave overhang corners (East N/S, South E/W, North "
                "E/W) with solid watertight white boxed eave return enclosures."
            ),
        },
        {
            "id": "R01-F02",
            "severity": "CRITICAL",
            "scope": "exterior+interior",
            "location": "Global mesh set (Zundo_Exterior_Trim_Porches_And_Site, Zundo_Exterior_Glazing, Zundo_CrossGable_Shingle_Roof, Zundo_Interior_Clinical_And_Furnishings, Zundo_Interior_Structure_And_Doors)",
            "summary": "279 diff-mat + 73 same-obj strict 2D-clipped SAT overlaps at 4mm (402 + 111 at 6mm), including literal 0.0mm coplanar overlaps missed by builder audit.",
            "required_fix": (
                "Resolve every coplanar/near-coplanar face overlap to achieve literal 0/0/0 strict 2D-clipped SAT at "
                "both 4mm and 6mm: storefront door chrome pushbars vs glass (24 at 0.0mm), autoclave chrome vs slate-blue "
                "(16 at 0.0mm), roof flashing (12 at 0.0mm), limestone water-table corners (8 at 0.0mm), eave soffit vs "
                "white trim (39 at 2.0mm), clinical cabinets vs slate baseboard (9 at 2.0mm, 635 cm2), books vs walnut "
                "bookcase shelves/backs (34 at 1.9-3.0mm), door kickplates vs oak doors (90 at 5.0mm, 856 cm2), door "
                "walnut panels vs oak rails (14 at 6.0mm, 2,081 cm2), and cabinet pulls/trim offsets (40+29+28 at 4.0mm)."
            ),
        },
        {
            "id": "R01-F03",
            "severity": "HIGH",
            "scope": "exterior+interior",
            "location": "//textures/tex_zundo_brand_sign.png (Reception feature wall, SE Porch sign, East Monument sign)",
            "summary": "Subtitle text clipped at left/right border edges ('27 NORTHWESTERN AVE ... SAUTTE'); thin crescent-smile 'u' vanishes in sunlight ('Z ndo'); monument sign overly bright.",
            "required_fix": (
                "Re-render tex_zundo_brand_sign.png with generous horizontal margins so '1827 NORTHWESTERN AVE • DR. ERIK "
                "ZUNDO • DR. SARAH SAUTTER' fits completely inside the frame with zero clipping; thicken/darken the S07 "
                "crescent-smile 'u' stroke and subtitle contrast so 'Zundo Family Dentistry' reads crisply outdoors and "
                "indoors; tone down East monument sign stone/stucco albedo to prevent solar blow-out."
            ),
        },
        {
            "id": "R01-F04",
            "severity": "HIGH",
            "scope": "exterior",
            "location": "East, South, and SE foundation mulch beds",
            "summary": "All foundation boxwood shrubs are identical smooth pale-green gumdrop half-sphere blobs.",
            "required_fix": (
                "Replace smooth dome blobs with organic multi-clustered leafy evergreen boxwoods (14-22 overlapping "
                "varied foliage clusters per shrub in 2-3 natural deep/olive evergreen shades with bump relief and "
                "varied heights/widths) rooted cleanly in dark textured mulch beds with crisp edging."
            ),
        },
        {
            "id": "R01-F05",
            "severity": "HIGH",
            "scope": "interior",
            "location": "ADA Restroom 104 NE corner (X=+3.37, Y=-4.11) & Staff Breakroom 112 SE corner (X=+3.37, Y=+5.47)",
            "summary": "Exposed vertical exterior wall strips & hairline corner cracks at BOTH T-junction inside corners; vertical tile seam at Restroom 104 East window jamb.",
            "required_fix": (
                "Extend interior drywall and tile wainscot seamlessly through both T-junction inside corners "
                "(X=+3.37, Y=-4.11 and X=+3.37, Y=+5.47) so zero exterior siding/framing strips or vertical cracks "
                "appear indoors, and seal the vertical subway-tile seam at the Restroom 104 East window jamb."
            ),
        },
        {
            "id": "R01-F06",
            "severity": "MEDIUM",
            "scope": "interior",
            "location": "Operatories Op1-Op4 (106-109), Sterilization (102), CBCT (103), Doctors' Office (111), Breakroom (112), Compressor Room (105)",
            "summary": "Flat slab dental chairs, blocky autoclaves/cassettes/CBCT/compressor, fridge slab & door clash, armchair-in-bookcase collision, suction pipe blocking Room 105 window, missing monitors/lockers/levers.",
            "required_fix": (
                "Recline Operatory dental chair backrests ~25-35 deg with sculpted ergonomic contour & mount visible "
                "wall/swing-arm digital X-ray/patient displays in Op1-Op4; upgrade door handles to contoured brushed-chrome "
                "levers w/ roses; articulate Sterilization autoclaves (beveled door, recessed screen, gauge, latch) & "
                "open slotted stainless cassette rack + wall glove dispenser; refine CBCT gantry/chin-rest & add rolling "
                "stool + keyboard/mouse at control desk; separate Doctors' Office 111 blue armchair from walnut bookcase; "
                "fix Breakroom 112 door swing, recessed stainless fridge dispenser/French-door handles, add coffee maker & "
                "4-bay staff lockers; reroute Compressor Room 105 vertical suction pipe off the South window onto interior wall."
            ),
        },
        {
            "id": "R01-F07",
            "severity": "MEDIUM",
            "scope": "interior",
            "location": "Central Clinical Spine Corridor (100H) & ADA Restroom (104)",
            "summary": "Blank solid-blue corridor room plaques, sterile bare corridor & Reception-archway vista, solid opaque Restroom waste bin & frameless mirror.",
            "required_fix": (
                "Texture all corridor room plaques with crisp legible room numbers/labels (101-112, Op 1-4) and add "
                "framed dental/botanical artwork or warm oak chair-rail trim along the clinical spine (especially facing "
                "the Reception archway); replace Restroom 104 solid gray waste block with a hollowed open-top stainless "
                "waste bin and add a framed vanity mirror + warm vanity sconce light."
            ),
        },
    ]

    exterior_score = round(sum(v["score"] for v in exterior_criteria.values()) / len(exterior_criteria), 2)
    interior_score = round(sum(v["score"] for v in interior_criteria.values()) / len(interior_criteria), 2)
    overall_score = round((exterior_score + interior_score) / 2.0, 2)
    accepted = False

    result = {
        "building_id": BID,
        "manifest_id": MANIFEST_ID,
        "building_name": "Zundo Family Dentistry (1827 Northwestern Ave)",
        "revision": "revision_r01",
        "review_round": "review_r01",
        "asset_path": f"modular/buildings/{BID}.blend",
        "asset_sha256": insp["asset_sha256"],
        "file_size_bytes": insp["file_size_bytes"],
        "reviewer": "verifier-3 (Independent Visual Reviewer #3, Gemini)",
        "reviewed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "blender_version": insp["blender_version"],
        "score": overall_score,
        "exterior_score": exterior_score,
        "interior_score": interior_score,
        "max_score": 10.0,
        "acceptance_threshold": 10.0,
        "accepted": accepted,
        "criteria": exterior_criteria,
        "interior_criteria": interior_criteria,
        "gates": gates,
        "evidence": {
            "inspection_report": f"audit/{BID}/second_pass/review_r01/inspection_report.json",
            "independent_probes": INDEPENDENT_PROBES,
            "builder_renders_reviewed_count": 22,
            "primary_sources_reviewed_count": 7,
            "technical_metrics": {
                "object_count": c["object_count"],
                "mesh_count": c["mesh_count"],
                "light_count": c["light_count"],
                "total_verts": c["total_verts"],
                "total_polys": c["total_polys"],
                "triangles_evaluated": insp["sat_coplanar_audit"]["triangles_evaluated"],
                "materials_count": m["total_materials"],
                "packed_images_count": len(c["packed_images"]),
                "non_manifold_edges": ts["non_manifold_edges"],
                "smooth_gt65_edges": ts["smooth_gt65_edges"],
                "inverted_closed_shells": ts["inverted_count"],
                "floating_18mm": fl18["floating_count"],
                "floating_25mm": fl25["floating_count"],
                "sat_4mm": [s4["diff_mat_same_normal"], s4["cross_obj_same_mat_same_normal"], s4["same_obj_same_mat_same_normal"]],
                "sat_6mm": [s6["diff_mat_same_normal"], s6["cross_obj_same_mat_same_normal"], s6["same_obj_same_mat_same_normal"]],
                "mirrored_uv_faces": uv["mirrored_uv_face_count"],
            },
        },
        "reviewed_views": [
            f"audit/{BID}/second_pass/revision_r01/renders_exterior/ext_01_se_hero_entry_sign.png",
            f"audit/{BID}/second_pass/revision_r01/renders_exterior/ext_02_east_northwestern_monument.png",
            f"audit/{BID}/second_pass/revision_r01/renders_exterior/ext_03_south_parking_porch_gable.png",
            f"audit/{BID}/second_pass/revision_r01/renders_exterior/ext_04_west_operatories_hvac.png",
            f"audit/{BID}/second_pass/revision_r01/renders_exterior/ext_05_north_lindberg_gable.png",
            f"audit/{BID}/second_pass/revision_r01/renders_exterior/ext_06_ne_oblique.png",
            f"audit/{BID}/second_pass/revision_r01/renders_exterior/ext_07_sw_oblique.png",
            f"audit/{BID}/second_pass/revision_r01/renders_exterior/ext_08_aerial_nadir_s02.png",
            f"audit/{BID}/second_pass/revision_r01/renders_interior/int_01_reception_logo_waiting.png",
            f"audit/{BID}/second_pass/revision_r01/renders_interior/int_02_reception_kids_nook_bar.png",
            f"audit/{BID}/second_pass/revision_r01/renders_interior/int_03_clinical_corridor_spine.png",
            f"audit/{BID}/second_pass/revision_r01/renders_interior/int_04_operatory_1_dental_chair.png",
            f"audit/{BID}/second_pass/revision_r01/renders_interior/int_05_operatory_3_rear_sink_xray.png",
            f"audit/{BID}/second_pass/revision_r01/renders_interior/int_06_sterilization_bay_autoclaves.png",
            f"audit/{BID}/second_pass/revision_r01/renders_interior/int_07_cbct_panoramic_xray_alcove.png",
            f"audit/{BID}/second_pass/revision_r01/renders_interior/int_08_ada_restroom_104_ajar.png",
            f"audit/{BID}/second_pass/revision_r01/renders_interior/int_08b_ada_restroom_104_toilet.png",
            f"audit/{BID}/second_pass/revision_r01/renders_interior/int_09_consult_room_110.png",
            f"audit/{BID}/second_pass/revision_r01/renders_interior/int_10_doctors_office_111.png",
            f"audit/{BID}/second_pass/revision_r01/renders_interior/int_11_staff_breakroom_112.png",
            f"audit/{BID}/second_pass/revision_r01/renders_interior/int_12_mech_compressor_105.png",
            f"audit/{BID}/second_pass/revision_r01/renders_interior/cut_01_full_clinic_floorplan.png",
        ] + INDEPENDENT_PROBES,
        "findings": findings,
        "uncertainties": [
            "Automated center-ray glazing check hit the 2x2 divided-lite central muntin bar 2mm from face centers (17 windows), and a 25-deg low-elevation East sky ray passed through the clear Breakroom window; visual inspection across all 29 renders confirms 0 blocked windows and 0 roof/ceiling sky leaks."
        ],
    }

    with open(RESULT_PATH, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    print(f"Wrote {RESULT_PATH}: ext={exterior_score}, int={interior_score}, overall={overall_score}, accepted={accepted}")


if __name__ == "__main__":
    main()
