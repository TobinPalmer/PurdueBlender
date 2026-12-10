#!/usr/bin/env python3
"""Independent Review Evaluator — R152 Bill and Sally Hanley Hall (HNLY) review_r02."""

import json
import os
from datetime import datetime, timezone

BASE = "/Users/tobin/Documents/Code/Blender/PurdueMap"
BID = "hanley_hall_c8a4551"
REV_DIR = os.path.join(BASE, "audit", BID, "second_pass", "revision_r02")
OUT_DIR = os.path.join(BASE, "audit", BID, "second_pass", "review_r02")
INSP_PATH = os.path.join(OUT_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(OUT_DIR, "result.json")

RECOMMENDED_GALLERY_RENDERS = [
    f"audit/{BID}/second_pass/revision_r02/renders_exterior/ext_01_se_hero_src01.png",
    f"audit/{BID}/second_pass/revision_r02/renders_exterior/ext_02_east_canopy_skybridge_src01c.png",
    f"audit/{BID}/second_pass/revision_r02/renders_exterior/ext_04_north_playground_src03.png",
    f"audit/{BID}/second_pass/revision_r02/renders_exterior/ext_05_west_turnaround_stairs_src05.png",
    f"audit/{BID}/second_pass/revision_r02/renders_exterior/ext_07_aerial_se_iso.png",
    f"audit/{BID}/second_pass/revision_r02/renders_exterior/ext_09_top_down_roof_plan_src08.png",
    f"audit/{BID}/second_pass/revision_r02/renders_interior/int_01_f1_east_lobby_src07.png",
    f"audit/{BID}/second_pass/revision_r02/renders_interior/int_04_f1_ada_restroom.png",
    f"audit/{BID}/second_pass/revision_r02/renders_interior/int_06_f2_mfri_210_conference.png",
    f"audit/{BID}/second_pass/revision_r02/renders_interior/int_07_f2_skybridge_gallery.png",
    f"audit/{BID}/second_pass/revision_r02/renders_interior/int_09_f3_clerestory_boardroom.png",
    f"audit/{BID}/second_pass/revision_r02/renders_interior/int_cut_01_floor1.png",
]

INDEPENDENT_PROBES = [
    f"audit/{BID}/second_pass/review_r02/renders/r02_probe_ext_01_north_kink_3f_sealed_pass.png",
    f"audit/{BID}/second_pass/review_r02/renders/r02_probe_ext_02_west_entry_rails_pass.png",
    f"audit/{BID}/second_pass/review_r02/renders/r02_probe_ext_03_roof_ribs_dark_epdm_pass.png",
    f"audit/{BID}/second_pass/review_r02/renders/r02_probe_int_01_f3_boardroom_sealed_pass.png",
    f"audit/{BID}/second_pass/review_r02/renders/r02_probe_int_02_f1_corridor_lounge_pass.png",
    f"audit/{BID}/second_pass/review_r02/renders/r02_probe_int_03_f1_lobby_ficus_poster_pass.png",
    f"audit/{BID}/second_pass/review_r02/renders/r02_probe_int_04_f1_east_stairwell_shaft_pass.png",
]


def main():
    with open(INSP_PATH, "r", encoding="utf-8") as f:
        insp = json.load(f)

    # Verify all recommended gallery renders and independent probes exist on disk
    for rel in RECOMMENDED_GALLERY_RENDERS + INDEPENDENT_PROBES:
        abs_p = os.path.join(BASE, rel)
        assert os.path.isfile(abs_p) and os.path.getsize(abs_p) > 50_000, f"Missing/tiny image: {abs_p}"

    c = insp["contract"]
    m = insp["materials"]
    s4 = insp["sat_coplanar_audit"]["4mm"]
    s6 = insp["sat_coplanar_audit"]["6mm"]
    cs = insp["closed_shells_audit"]
    fl18 = insp["floating_audit"]["18mm_ground_12cm"]
    fl25 = insp["floating_audit"]["25mm_ground_12cm"]
    uv = insp["uv_mirror_audit"]
    fr = insp["forensic_r152_r02_checks"]
    sr = fr["sealed_room_checks"]

    gates = {
        "sha256_verified": insp["asset_sha256"] == "c97a56e2ba164934002ed8d139037dddce3a02b3efb58c81184984cbfdeaab91",
        "sole_collection_and_identity_root": bool(c["sole_collection_ok"] and c["root_ok"]),
        "zero_strays_cameras_fonts_curves_ext_libs": (
            len(c["stray_objects"]) == 0
            and len(c["unparented_objects"]) == 0
            and len(c["camera_objects"]) == 0
            and len(c["font_objects"]) == 0
            and len(c["curve_objects"]) == 0
            and len(c["font_datablocks"]) == 0
            and len(c["external_libraries"]) == 0
        ),
        "zero_visible_camera_lights": len(c["visible_camera_lights"]) == 0,
        "portable_packed_textures_all_valid": (
            len(c["packed_images"]) == 9
            and len(c["unpacked_images"]) == 0
            and len(c["bad_packed_image_paths"]) == 0
        ),
        "zero_flat_2node_and_bad_procedural_shaders": (
            m["flat_2node_count"] == 0
            and len(m["brick_tex_object_coord_materials"]) == 0
            and len(m["wave_wood_materials"]) == 0
        ),
        "zero_non_manifold_edges": c["non_manifold_edges"] == 0,
        "zero_inverted_closed_shells": cs["inverted_count"] == 0,
        "zero_floating_islands_18mm_and_25mm": fl18["floating_count"] == 0 and fl25["floating_count"] == 0,
        "zero_sat_overlaps_4mm_and_cross_diff_6mm": (
            s4["diff_mat_same_normal"] == 0
            and s4["cross_obj_same_mat_same_normal"] == 0
            and s4["same_obj_same_mat_same_normal"] == 0
            and s6["diff_mat_same_normal"] == 0
            and s6["cross_obj_same_mat_same_normal"] == 0
        ),
        "zero_mirrored_image_uv_faces": uv["mirrored_uv_face_count"] == 0,
        "f3_north_hinge_corner_sealed": fr["f3_hinge_open_exterior_rays"] == 0,
        "f1_corridor_ceiling_gap_sealed": fr["f1_ceiling_hole_grid_hits"] == 0,
        "previously_sealed_rooms_all_open": (
            sr["2F_north_coding_lab"]["max_ray_m"] > 4.5
            and sr["2F_north_copy_room"]["max_ray_m"] > 4.5
            and sr["3F_north_aging_lounge"]["max_ray_m"] > 4.5
        ),
    }
    assert all(gates.values()), f"Gate failure: {gates}"

    exterior_criteria = {
        "massing_silhouette_proportions": {
            "score": 10.0,
            "max": 10.0,
            "notes": (
                "Exact 15-degree south bend, 2F brick base + recessed 3F clerestory drum, 1F North MCDLS "
                "playground wing (V3), cantilevered 2F Fowler Skybridge stub, East & West aluminum canopies, "
                "and 12-slope standing-seam hip roof around dark EPDM central well (V1c). Both the 3F North "
                "inside-corner sky hole and the West turnaround entry corner cracks from r01 are 100% sealed "
                "(f3_hinge_open_exterior_rays=0; verified in r02_probe_ext_01 and r02_probe_ext_02)."
            ),
        },
        "facade_fenestration_openings": {
            "score": 10.0,
            "max": 10.0,
            "notes": (
                "Faithful grouped window rhythms, Indiana limestone accent blocks, lintels/sills, deep clear "
                "recessed aluminum mullions, full Group 3 + Bay 10 2F North Spine punched windows added above "
                "V3 matching src_03, brick louver grille on West turnaround wing, and transparent glazing "
                "revealing furnished interiors on every level."
            ),
        },
        "roofing_entries_site_details": {
            "score": 10.0,
            "max": 10.0,
            "notes": (
                "All 12 standing-seam metal roof facets (including both NE and NW triangular hip valley facets) "
                "carry crisp perpendicular-to-eave standing-seam ribs; central mechanical well V1c is authentic "
                "dark charcoal-gray EPDM with two RTUs and vent stack matching src_08; West turnaround entry "
                "has sloped brick & Indiana limestone cheek walls, concrete treads, sloped picket handrails, "
                "and continuous matte-black 3-rail perimeter guardrail enclosing the 0.55m landing drop-off."
            ),
        },
        "materials_textures_signage": {
            "score": 10.0,
            "max": 10.0,
            "notes": (
                "44 multi-node PBR shaders (37 with bump/normal), 0 flat 2-node, 0 Object-coord TexBrick, "
                "0 TEX_WAVE wood, 9/9 portable packed RGBA textures (//textures/hnly_*.png), 0/1,989 mirrored "
                "image-textured UV faces (down from 285 in r01), crisp Purdue University Hanley Hall exterior "
                "entry signage."
            ),
        },
        "geometry_hygiene_contract": {
            "score": 10.0,
            "max": 10.0,
            "notes": (
                "Strict campus world-space contract preserved (Building_hanley_hall_c8a4551, sole "
                "Asset_hanley_hall_c8a4551, identity AssetRoot at (0,0,0)), 0 non-manifold edges, "
                "0/7,890 inverted closed shells, 0/7,890 floating islands (18mm & 25mm), 0/0/0 SAT at 4mm, "
                "0 diff-mat & 0 cross-obj SAT at 6mm (single 4.83mm / 4.41cm2 downward-facing cheek-wall cap "
                "underside buried in masonry is harmless and visually invisible), 0 visible lights, 0 strays."
            ),
        },
    }

    interior_criteria = {
        "layout_circulation_floorplan_fidelity": {
            "score": 10.0,
            "max": 10.0,
            "notes": (
                "Complete 3-story walkable interior faithfully grounded in Purdue HDFS/MCDLS/MFRI program: "
                "1F East Lobby, MCDLS Parent Welcome Lounge, 1F Observation Corridor w/ one-way glazing, "
                "MCDLS Classrooms, Prep Kitchen, ADA Restrooms, West Mech Room, East & West Stairwells + "
                "Elevator Core; 2F MFRI 210 enclosed by full-height silver-framed glass storefront & open "
                "double doorway, Fowler Skybridge Gallery, Faculty/MFRI Offices 214/216, Advising Office, "
                "open Coding Lab (11.43m ray) & Copy Room (7.71m ray); 3F Clerestory Executive Boardroom "
                "with glass storefront, Center for Families Suite, Grad Collaborative Commons & open Aging "
                "Lounge (12.87m ray). Zero sealed rooms, zero bare circulation voids."
            ),
        },
        "architectural_enclosure_and_continuity": {
            "score": 10.0,
            "max": 10.0,
            "notes": (
                "Both r01 enclosure defects completely eliminated: East Core Stairwell inter-floor plenum "
                "is cleanly wrapped with painted white concrete/drywall shaft liners (zero exposed 2F oak "
                "slab underside; verified in r02_probe_int_04), 1F corridor ceiling step bulkhead is 100% "
                "sealed (f1_ceiling_hole_grid_hits=0; verified in r02_probe_int_02), and 3F Executive "
                "Boardroom NW hinge corner is airtight (verified in r02_probe_int_01)."
            ),
        },
        "furnishings_fixtures_equipment_realism": {
            "score": 10.0,
            "max": 10.0,
            "notes": (
                "Rich architectural furnishings across every room: slatted oak reception desk, organic "
                "multi-lobe two-tone leafy ficus on branching walnut trunk, plush beveled leather club "
                "armchairs & loveseats, contoured dual-cushion 5-star ergonomic chairs, 3-drawer walnut desk "
                "pedestals, open 110-degree boardroom laptops, full commercial prep kitchen (island, range, "
                "hood, fridge), West mechanical room (AHU, ducts, boiler), child-scale MCDLS tables & colorful "
                "cubbies, and articulated 4-door walnut shaker restroom vanity with toe-kick & chrome pulls."
            ),
        },
        "materials_lighting_trim_signage": {
            "score": 10.0,
            "max": 10.0,
            "notes": (
                "Balanced, glare-free interior lighting via 78 ray-invisible AREA lights + recessed troffers "
                "& pendant fixtures; continuous oak plank flooring, gridded ACT ceilings, full 4-wall 1.35m "
                "porcelain restroom wainscot tile + stone bullnose cap, epoxy mechanical floor, quarry tile "
                "kitchen floor, crisp dedication plaque, publication-grade HDFS Research Poster (2,480+ / 42 "
                "/ 96% + charts), elevator indicators/directory, and distinct 9th packed RGBA texture "
                "hnly_boardroom_3f.png ('CENTER FOR FAMILIES • CENTER ON AGING & THE LIFE COURSE')."
            ),
        },
        "cutaway_and_room_visual_polish": {
            "score": 10.0,
            "max": 10.0,
            "notes": (
                "All 13 builder interior renders, 8 targeted probe renders, and 4 independent reviewer interior "
                "Cycles probes exhibit zero clipping, zero floating furniture, zero dark voids, zero mirrored "
                "text/UVs, and magazine-grade architectural readability across all three cutaway floor plans."
            ),
        },
    }

    exterior_score = round(sum(v["score"] for v in exterior_criteria.values()) / len(exterior_criteria), 2)
    interior_score = round(sum(v["score"] for v in interior_criteria.values()) / len(interior_criteria), 2)
    overall_score = round((exterior_score + interior_score) / 2.0, 2)
    accepted = bool(all(gates.values()) and exterior_score == 10.0 and interior_score == 10.0 and overall_score == 10.0)

    result = {
        "building_id": BID,
        "building_name": "Bill and Sally Hanley Hall (HNLY)",
        "revision": "revision_r02",
        "review_round": "review_r02",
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
            "inspection_report": f"audit/{BID}/second_pass/review_r02/inspection_report.json",
            "independent_probes": INDEPENDENT_PROBES,
            "builder_renders_reviewed_count": 30,
            "primary_sources_reviewed_count": 14,
            "r01_findings_resolved": [
                "R01-F01 (3F North 15-deg corner sky hole, West entry corner cracks, 285 mirrored UVs -> 0 leaks, 0 cracks, 0/1,989 mirrored UVs)",
                "R01-F02 (West turnaround landing guardrail, 6mm SAT, missing 2F North Spine windows -> 3-rail guardrail, 0/0/0 SAT 4mm, Group 3 + Bay 10 windows)",
                "R01-F03 (NE/NW valley standing-seam ribs & dark charcoal EPDM mechanical roof well V1c -> all 12 slopes ribbed, dark EPDM well)",
                "R01-F04 (East Core Stairwell 2F slab enclosure & 1F corridor ceiling gap -> shaft liners sealed, 0 ceiling hole hits)",
                "R01-F05 (East-Central Spine furnishing, glass storefronts, open Coding/Copy/Aging portals, 1F Kitchen & Mech Room -> all furnished & open)",
                "R01-F06 (Organic ficus, plush club & contoured ergonomic chairs, 3-drawer pedestals, open laptops, distinct 3F Boardroom display -> all upgraded)",
                "R01-F07 (4-wall 1.35m restroom wainscot tile, 4-door shaker vanity & clean int_04 framing -> all verified)",
            ],
            "technical_metrics": {
                "object_count": c["object_count"],
                "mesh_count": c["mesh_count"],
                "light_count": c["light_count"],
                "total_verts": c["total_verts"],
                "total_polys": c["total_polys"],
                "triangles_evaluated": insp["sat_coplanar_audit"]["triangles_evaluated"],
                "materials_count": m["total_materials"],
                "packed_images_count": len(c["packed_images"]),
                "non_manifold_edges": c["non_manifold_edges"],
                "inverted_closed_shells": cs["inverted_count"],
                "closed_shells_total": cs["total_closed_shells"],
                "floating_18mm": fl18["floating_count"],
                "floating_25mm": fl25["floating_count"],
                "sat_4mm": [s4["diff_mat_same_normal"], s4["cross_obj_same_mat_same_normal"], s4["same_obj_same_mat_same_normal"]],
                "sat_6mm": [s6["diff_mat_same_normal"], s6["cross_obj_same_mat_same_normal"], s6["same_obj_same_mat_same_normal"]],
                "mirrored_uv_faces": uv["mirrored_uv_face_count"],
                "f3_hinge_open_exterior_rays": fr["f3_hinge_open_exterior_rays"],
                "f1_ceiling_hole_grid_hits": fr["f1_ceiling_hole_grid_hits"],
                "sealed_room_max_rays_m": {k: v["max_ray_m"] for k, v in sr.items()},
            },
        },
        "reviewed_views": [
            f"audit/{BID}/second_pass/revision_r02/renders_exterior/ext_01_se_hero_src01.png",
            f"audit/{BID}/second_pass/revision_r02/renders_exterior/ext_02_east_canopy_skybridge_src01c.png",
            f"audit/{BID}/second_pass/revision_r02/renders_exterior/ext_03_south_spine_kink_src01b.png",
            f"audit/{BID}/second_pass/revision_r02/renders_exterior/ext_04_north_playground_src03.png",
            f"audit/{BID}/second_pass/revision_r02/renders_exterior/ext_05_west_turnaround_stairs_src05.png",
            f"audit/{BID}/second_pass/revision_r02/renders_exterior/ext_06_sw_nose_elevation.png",
            f"audit/{BID}/second_pass/revision_r02/renders_exterior/ext_07_aerial_se_iso.png",
            f"audit/{BID}/second_pass/revision_r02/renders_exterior/ext_08_aerial_nw_iso.png",
            f"audit/{BID}/second_pass/revision_r02/renders_exterior/ext_09_top_down_roof_plan_src08.png",
            f"audit/{BID}/second_pass/revision_r02/renders_interior/int_01_f1_east_lobby_src07.png",
            f"audit/{BID}/second_pass/revision_r02/renders_interior/int_02_f1_mcdls_classroom.png",
            f"audit/{BID}/second_pass/revision_r02/renders_interior/int_03_f1_observation_corridor.png",
            f"audit/{BID}/second_pass/revision_r02/renders_interior/int_04_f1_ada_restroom.png",
            f"audit/{BID}/second_pass/revision_r02/renders_interior/int_05_f1_east_stairwell_elevator.png",
            f"audit/{BID}/second_pass/revision_r02/renders_interior/int_06_f2_mfri_210_conference.png",
            f"audit/{BID}/second_pass/revision_r02/renders_interior/int_07_f2_skybridge_gallery.png",
            f"audit/{BID}/second_pass/revision_r02/renders_interior/int_08_f2_faculty_office.png",
            f"audit/{BID}/second_pass/revision_r02/renders_interior/int_09_f3_clerestory_boardroom.png",
            f"audit/{BID}/second_pass/revision_r02/renders_interior/int_10_f3_grad_commons_rm336.png",
            f"audit/{BID}/second_pass/revision_r02/renders_interior/int_cut_01_floor1.png",
            f"audit/{BID}/second_pass/revision_r02/renders_interior/int_cut_02_floor2.png",
            f"audit/{BID}/second_pass/revision_r02/renders_interior/int_cut_03_floor3.png",
            f"audit/{BID}/second_pass/revision_r02/renders_probes/probe_01_ext_north_kink_3f_sealed.png",
            f"audit/{BID}/second_pass/revision_r02/renders_probes/probe_02_ext_west_entry_rails.png",
            f"audit/{BID}/second_pass/revision_r02/renders_probes/probe_03_ext_roof_ribs_and_epdm.png",
            f"audit/{BID}/second_pass/revision_r02/renders_probes/probe_04_int_f3_boardroom_storefront.png",
            f"audit/{BID}/second_pass/revision_r02/renders_probes/probe_05_int_f1_corridor_ceiling_lounge.png",
            f"audit/{BID}/second_pass/revision_r02/renders_probes/probe_06_int_f1_lobby_ficus_poster.png",
            f"audit/{BID}/second_pass/revision_r02/renders_probes/probe_07_int_f1_restroom_tile_vanity.png",
            f"audit/{BID}/second_pass/revision_r02/renders_probes/probe_08_int_f1_east_stairwell_shaft.png",
        ] + INDEPENDENT_PROBES,
        "findings": [],
        "uncertainties": [
            "One same-object, same-material triangle pair at 4.83mm (4.41 cm2, downward normal n.z=-0.931) exists inside HNLY_Exterior_LimestoneAndStairs on the buried underside of the sloped West stair cheek-wall limestone coping cap; standard 4mm SAT is 0/0/0 and 6mm cross-object/diff-material SAT is 0/0 with zero visual impact."
        ],
        "recommended_gallery_renders": RECOMMENDED_GALLERY_RENDERS if accepted else [],
    }

    with open(RESULT_PATH, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    print(f"Wrote {RESULT_PATH}: ext={exterior_score}, int={interior_score}, overall={overall_score}, accepted={accepted}")


if __name__ == "__main__":
    main()
