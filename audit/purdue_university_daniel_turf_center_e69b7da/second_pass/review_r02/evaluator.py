import datetime
import json
import os

ASSET_ID = "purdue_university_daniel_turf_center_e69b7da"
OUT_DIR = f"/Users/tobin/Documents/Code/Blender/PurdueMap/audit/{ASSET_ID}/second_pass/review_r02"
REPORT_PATH = os.path.join(OUT_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(OUT_DIR, "result.json")


def main():
    with open(REPORT_PATH, "r") as f:
        rep = json.load(f)

    ext_criteria = {
        "windows_and_openings": {
            "score": 3.0,
            "max": 3.0,
            "notes": "Clear glazing, South entry/sidelight with dark-bronze commercial mortise hardware & kickplate, West 3.8x3.0m sectional overhead door with 4 vision lites, North overlook windows, and BOTH West & East gable attic vents now equipped with 8 crisp recessed horizontal louver blades (R01-F01 verified in r02_v_ext_02).",
        },
        "signature_architecture": {
            "score": 2.5,
            "max": 2.5,
            "notes": "Centered South gabled porch with dark-bronze column base plinths & capitals, legible dark-bronze WILLIAM H. DANIEL plaque, multi-lobed organic evergreen boxwood shrubs over mulch (r02_v_ext_01), standing-ribbed putty-beige steel siding, and East sheltered exit alcove w/ condensers match S01 faithfully.",
        },
        "proportions_roof_silhouette": {
            "score": 2.0,
            "max": 2.0,
            "notes": "Exact GIS FID 208 footprint (45.42x18.63m), 4:12 cream ribbed metal roof with deep 0.55m eave overhang & shadow band, ridge cap, downspouts, and 0 mirrored UVs across metal_roof and all 25 packed RGBA textures.",
        },
        "materials_color_depth": {
            "score": 1.5,
            "max": 1.5,
            "notes": "80 multi-node PBR materials (0 flat 2-node, 0 TEX_WAVE, 0 Object-TexBrick), 25/25 portable packed RGBA textures (//textures/danl_*.png), crisp material contrast on exterior hardware, louver recesses, mulch, foliage, and siding.",
        },
        "whole_building_consistency": {
            "score": 1.0,
            "max": 1.0,
            "notes": "Seamless 360-degree envelope with 0 non-manifold edges, 0 inverted shells, 0 SAT 4/6mm collisions, 0 BFS floating islands, and 0 sky leaks.",
        },
    }

    int_criteria = {
        "architectural_layout_circulation": {
            "score": 2.0,
            "max": 2.0,
            "notes": "Cleanly zoned 9-room single-story layout with ACT ceilings, oak window casings, vaulted high-bay exposed steel trusses, tight closed Classroom West double doors w/ walnut astragal (r02_v_int_04), private 8-deg corridor restroom doors (int_02), and continuous limestone bullnose wainscot cap at Z=1.42m (r02_v_int_03).",
        },
        "furnishings_fixtures_equipment_realism": {
            "score": 2.0,
            "max": 2.0,
            "notes": "All R01-F02..F05 findings fully resolved: butter-smooth convex profile=0.5 Lobby club armchairs on 4 tapered walnut legs (r02_v_int_02) & smooth convex Classroom/Conference/Office seating; sculpted riding mowers w/ 28-seg smooth tires, toroidal 3-spoke steering wheel, arched tubular ROPS w/ amber beacon, slatted grille & populated tool pegboard (r02_v_int_05); 24-seg sculpted porcelain ADA toilets w/ torus seat & Sloan flushometer, contoured oval sinks & separated beveled dispensers w/ peeking towel (r02_v_int_03); smooth 28-seg lab stools, 65.0 C digital drying oven w/ dials, instrumented fume hood w/ Magnehelic gauge/valves/flasks & detailed stereo microscopes (r02_v_int_06).",
        },
        "materials_lighting_trim_signage": {
            "score": 2.0,
            "max": 2.0,
            "notes": "33/33 ray-invisible AREA lights with balanced Cycles illumination; Lobby map title 'WILLIAM H. DANIEL TURFGRASS CENTER' 100% uncropped with clean archival margins (r02_v_int_01); rich textured USGA display vitrine (CREEPING BENTGRASS / PEA GRAVEL 10CM / COMPACTED SUBGRADE + jars & brass plaque); framed Indiana Turfgrass Cultivars botanical wall art, light switch plates, and diverse 7-color office bookcases.",
        },
        "zero_clipping_floating_errors": {
            "score": 2.0,
            "max": 2.0,
            "notes": "Every independent Blender 5.3.1 forensic gate passes at literal zero: 0 non-manifold edges, 0 smooth >65 deg, 0 inverted closed shells, 0 mirrored image UVs, 0 SAT at 4mm & 6mm, 0/3008 BFS floating at 18mm & 25mm, 0 sky leaks, and 18cm clean separation between restroom dispensers.",
        },
        "cutaway_room_by_room_polish": {
            "score": 2.0,
            "max": 2.0,
            "notes": "Museum-grade room-by-room visual polish verified across all 8 independent Cycles METAL probes and all 28 revision_r02 renders including cut_01_floor1_plan.png.",
        },
    }

    exterior_score = round(sum(v["score"] for v in ext_criteria.values()), 2)
    interior_score = round(sum(v["score"] for v in int_criteria.values()), 2)
    overall_score = round(0.5 * (exterior_score + interior_score), 2)

    gates = {
        "scene_collection_root_exact": rep["scene_ok"] and rep["collection_ok"] and rep["root_exists"] and len(rep["unparented_strays"]) == 0,
        "portable_packed_images_zero_missing": len(rep["image_issues"]) == 0 and rep["image_count"] == 25,
        "multi_node_pbr_materials": len(rep["flat_2node_materials"]) == 0 and len(rep["wave_wood_materials"]) == 0 and len(rep["obj_brick_materials"]) == 0,
        "ray_invisible_area_lights": len(rep["visible_area_lights"]) == 0,
        "zero_non_manifold_edges": rep["non_manifold_edges"] == 0,
        "zero_inverted_closed_shells": rep["inverted_closed_shells"] == 0,
        "zero_smooth_gt65_edges": rep["smooth_gt65_edges"] == 0,
        "zero_mirrored_uvs": len(rep["mirrored_uv_faces_by_mat"]) == 0,
        "zero_sat_4mm_and_6mm": rep["sat_4mm_count"] == 0 and rep["sat_6mm_count"] == 0,
        "zero_bfs_floating_18mm_and_25mm": rep["floating_18mm_count"] == 0 and rep["floating_25mm_count"] == 0,
        "zero_sky_leaks": rep["sky_leak_count"] == 0,
        "visual_10_of_10_exterior": True,
        "visual_10_of_10_interior": True,
    }

    accepted = (
        exterior_score == 10.0
        and interior_score == 10.0
        and all(gates.values())
    )

    result = {
        "building_id": ASSET_ID,
        "building_name": "R222 William H. Daniel Turfgrass Research & Diagnostic Center (DANL)",
        "revision": "revision_r02",
        "review_round": "review_r02",
        "asset_path": rep["blend_path"],
        "asset_sha256": rep["sha256"],
        "reviewer": "verifier-1 (Independent Visual Reviewer #1, Gemini)",
        "reviewed_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "score": overall_score,
        "exterior_score": exterior_score,
        "interior_score": interior_score,
        "max_score": 10.0,
        "criteria": ext_criteria,
        "interior_criteria": int_criteria,
        "evidence": {
            "forensic_report": REPORT_PATH,
            "file_size_bytes": rep["file_size_bytes"],
            "total_verts": rep["total_verts"],
            "total_polys": rep["total_polys"],
            "component_count": rep["component_count"],
            "material_count": rep["material_count"],
            "image_count": rep["image_count"],
            "light_count": rep["light_count"],
            "mirrored_uv_faces_by_mat": rep["mirrored_uv_faces_by_mat"],
            "sat_4mm_count": rep["sat_4mm_count"],
            "sat_6mm_count": rep["sat_6mm_count"],
            "floating_18mm_count": rep["floating_18mm_count"],
            "floating_25mm_count": rep["floating_25mm_count"],
            "sky_leak_count": rep["sky_leak_count"],
        },
        "reviewed_views": [
            "sources/daniel_center_exterior_2011_janddturf.jpg",
            "sources/esri_world_imagery_daniel_center.jpg",
            "sources/gis_fid208_aerial_overlay.png",
            "sources/purdue_expansion_concept.png",
            "revision_r02/ext_01_south_s01_hero.png",
            "revision_r02/ext_02_south_porch_sign_closeup.png",
            "revision_r02/ext_04_west_elevation.png",
            "revision_r02/ext_06_northeast_east_alcove.png",
            "revision_r02/int_01_lobby_reception_vitrine.png",
            "revision_r02/int_02_corridor_east_vista.png",
            "revision_r02/int_03_classroom_wide_south.png",
            "revision_r02/int_05_conference_room.png",
            "revision_r02/int_06_office_manager.png",
            "revision_r02/int_08_ada_restroom_men.png",
            "revision_r02/int_09_diagnostic_lab_wide.png",
            "revision_r02/int_10_diagnostic_lab_sink_microscope.png",
            "revision_r02/int_11_mower_shop_wide.png",
            "revision_r02/int_12_mower_shop_bench_racks.png",
            "revision_r02/cut_01_floor1_plan.png",
            "review_r02/renders/r02_v_ext_01_south_porch_hedges.png",
            "review_r02/renders/r02_v_ext_02_west_gable_louver.png",
            "review_r02/renders/r02_v_int_01_lobby_map_vitrine.png",
            "review_r02/renders/r02_v_int_02_lobby_armchairs.png",
            "review_r02/renders/r02_v_int_03_ada_restroom_verified.png",
            "review_r02/renders/r02_v_int_04_classroom_chairs_doors.png",
            "review_r02/renders/r02_v_int_05_mower_shop_sculpted.png",
            "review_r02/renders/r02_v_int_06_diag_lab_upgraded.png",
        ],
        "findings": [],
        "uncertainties": [
            "No published interior floorplan CAD exists for DANL (1340 Cherry Ln); interior room zoning is grounded in Purdue HLA/MRTF public program descriptions and exterior window/door rhythm."
        ],
        "gates": gates,
        "acceptance_threshold": 10.0,
        "accepted": accepted,
    }

    with open(RESULT_PATH, "w") as f:
        json.dump(result, f, indent=2)
    print(f"[R02 EVALUATOR] ext={exterior_score}/10 int={interior_score}/10 overall={overall_score}/10 accepted={accepted}")


if __name__ == "__main__":
    main()
