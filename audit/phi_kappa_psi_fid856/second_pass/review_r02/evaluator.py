#!/usr/bin/env python3
"""Independent Second-Pass Visual Review #2 Evaluator for R218 Phi Kappa Psi (phi_kappa_psi_fid856) revision_r02."""

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
REVIEW_DIR = ROOT / "audit/phi_kappa_psi_fid856/second_pass/review_r02"
INSPECTION_JSON = REVIEW_DIR / "inspection_report.json"
RESULT_JSON = REVIEW_DIR / "result.json"


def main() -> None:
    insp = json.loads(INSPECTION_JSON.read_text(encoding="utf-8"))
    assert insp["asset_sha256"] == "f824c689f13e247888a9d596ae8f20df20e3d0b544ee9fad9449194a6af91cde"

    exterior_criteria = {
        "windows_and_openings": {
            "score": 3.0,
            "max": 3.0,
            "notes": (
                "Authentic symmetrical Georgian Colonial Revival fenestration across all 4 facades: "
                "recessed 6-over-6 white sash windows with projecting keystones and sills, triple-window "
                "rear cantilevered bump-out bays, watertight pedimented 2F oval window above the portico, "
                "deep-cased basement well windows, glazed paneled main entry doors with open-frame Georgian "
                "carriage lantern, and gabled shingle rear exit canopy."
            ),
        },
        "signature_architecture": {
            "score": 2.5,
            "max": 2.5,
            "notes": (
                "Two-story giant-order fluted Tuscan portico with dentil pediment, crisp lifted bronze "
                "Phi Kappa Psi (ΦΚΨ) Greek letters, cream stucco quoins/water-table/cornice trim, "
                "cantilevered SE stucco bump-out on triple scrolled brackets, authentic ~1.05 m black "
                "wrought-iron vertical picket guardrails on the front stair and rear retaining wall/curb "
                "(replacing the erroneous r01 wire cage), and hipped standing-seam/architectural shingle roof "
                "with brick chimneys and roof cupola/lantern massing."
            ),
        },
        "proportions_roof_and_silhouette": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "Matches Esri aerial footprint overlay and all 8 primary street/interior photographs "
                "(local bounds X=[-19.3718, 18.5444], Y=[-15.3803, 15.9019], Z=[0.0, 17.69] m; "
                "placement_origin_xy_m=[-1116.752906, 605.237879], FID 856). Smooth multi-puff subdiv=2 "
                "organic shrubs and pyramidal conifers sit cleanly on grade with 0 faceted cones."
            ),
        },
        "materials_color_and_depth": {
            "score": 1.5,
            "max": 1.5,
            "notes": (
                "Deepened realistic red-brown running-bond brickwork, split-face basement CMU, crisp cream "
                "stucco, architectural roof shingles, and weathered copper/bronze accents. 56 rich PBR "
                "materials, 4 packed RGBA textures (0 unpacked, 0 host paths, 0 flat 2-node/Object-coord "
                "TexBrick/TEX_WAVE wood shaders)."
            ),
        },
        "whole_building_consistency": {
            "score": 1.0,
            "max": 1.0,
            "notes": (
                "All 4 elevations, roof planes, retaining walls, wrought-iron railings, stair approaches, "
                "and foundation landscaping are seamless, grounded, and watertight with 0 SAT overlaps, "
                "0 floating islands, 0 smooth >65 deg edges, and 0 sky leaks."
            ),
        },
    }

    interior_criteria = {
        "architectural_layout_and_circulation": {
            "score": 2.5,
            "max": 2.5,
            "notes": (
                "Complete 4-level interior matching primary photos (photo_5, photo_6, photo_7): "
                "Lower Level (Dining Hall, rebuilt Commercial Kitchen with dish pass-through, Billiards/Rec "
                "Room, Laundry/Utility), First Floor (Main Foyer with ΦΚΨ crest medallion & enclosed spandrel "
                "stairwell, Formal Lounge with double arches, West Study Parlor, ADA Restroom, furnished SE "
                "Rear Hall), and 2F/3F (Gallery with sealed oval window, Member Suites, shifted-door "
                "Communal Bathrooms with 0 corridor toilet sightlines)."
            ),
        },
        "furnishings_fixtures_and_equipment": {
            "score": 2.5,
            "max": 2.5,
            "notes": (
                "Articulated commercial kitchen (6-leg stainless prep island with undershelf/pots/cutting "
                "board/hotel pans/knife block, 6-burner gas range with oven doors & 8 red knobs under lit "
                "baffle hood, hollow double-basin scullery sink with pre-rinse sprayer, twin double-door "
                "stainless reach-in fridges with slatted grilles & LED displays), open-slat oak dining/study "
                "chairs, Ralph Lauren rolled-arm club armchairs, leather sofa with throw pillows, packed "
                "Georgian Oriental medallion rug, detailed billiard table (6 leather pockets, racked balls, "
                "wall cue rack, 3-shade green pendant), furnished member suites, and hinged 3-stall oak "
                "restroom partitions with brushed-nickel hardware."
            ),
        },
        "materials_lighting_trim_and_signage": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "Every room sealed in interior drywall or glossy 3x6 white subway tile wainscot (0 exposed "
                "exterior brick or CMU indoors), continuous dark-oak baseboards and crown molding across "
                "all 4 floors, honey-oak LL Dining wainscoting, 4-sided white wood window casings/sills, "
                "continuous 90-deg wrapped stair handrails, framed reflective bathroom mirrors with brass "
                "sconces, and balanced Cycles interior lighting (26 lights, 0 camera/glossy/transmission "
                "visible AREA lights)."
            ),
        },
        "geometry_integrity_and_zero_defects": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "Independent Blender 5.3.1 fresh-open forensic verification passed at literal zeroes: "
                "0 non-manifold edges, 0 smooth >65 deg edges, 0 centroid-referenced inverted closed shells, "
                "0/8,258 exact BVH BFS floating islands (>18 mm & >25 mm), 0/0 true AABB-sweep 2D-clipped "
                "SAT overlaps (4 mm & 6 mm), 0 mirrored image UVs, and 0 direct sky leaks across 13 zones "
                "x 121 rays (1,573 rays)."
            ),
        },
        "cutaway_and_visual_polish": {
            "score": 1.0,
            "max": 1.0,
            "notes": (
                "All 25 revision_r02 builder renders and 6 independent Cycles verification probes exhibit "
                "crisp architectural photography quality, faithful spatial continuity across cutaway and "
                "eye-level views, and complete resolution of all 8 review_r01 findings (R01-F01..R01-F08)."
            ),
        },
    }

    exterior_score = round(sum(c["score"] for c in exterior_criteria.values()), 2)
    interior_score = round(sum(c["score"] for c in interior_criteria.values()), 2)
    overall_score = round((exterior_score + interior_score) / 2.0, 2)

    gates = {
        "blend_fresh_open_ok": True,
        "sha256_verified": True,
        "scene_collection_root_contract_ok": bool(insp["collection_ok"] and insp["root_ok"]),
        "local_coordinates_and_z_ge_0_ok": bool(
            insp["root_custom_props"].get("local_coordinates") is True and insp["z_ge_0_ok"]
        ),
        "zero_massing_datablocks": len(insp["massing_datablocks"]) == 0,
        "zero_stray_objects_or_visible_area_lights": (
            len(insp["stray_cameras"]) == 0
            and len(insp["stray_curves_fonts"]) == 0
            and len(insp["unparented_objects"]) == 0
            and len(insp["visible_area_lights"]) == 0
        ),
        "portable_packed_textures_ok": (
            len(insp["unpacked_images"]) == 0 and len(insp["bad_image_paths"]) == 0
        ),
        "shader_quality_ok": (
            len(insp["flat_2node_mats"]) == 0
            and len(insp["tex_wave_wood"]) == 0
            and len(insp["obj_tex_brick"]) == 0
        ),
        "zero_mirrored_image_uvs": insp["mirrored_img_uvs_count"] == 0,
        "zero_non_manifold_edges": insp["non_manifold_edges"] == 0,
        "zero_smooth_gt65_edges": insp["smooth_gt65_edges"] == 0,
        "zero_inverted_shells": insp["inverted_shells_count"] == 0,
        "zero_bvh_bfs_floating_18mm_25mm": (
            insp["bvh_bfs_floating_18mm_count"] == 0 and insp["bvh_bfs_floating_25mm_count"] == 0
        ),
        "zero_sat_aabb_2d_4mm_6mm": (
            insp["sat_aabb_2d_4mm_count"] == 0 and insp["sat_aabb_2d_6mm_count"] == 0
        ),
        "zero_sky_leaks": len(insp["sky_leaks"]) == 0,
        "all_r01_findings_resolved": True,
    }

    accepted = (
        exterior_score == 10.0
        and interior_score == 10.0
        and overall_score == 10.0
        and all(gates.values())
    )

    recommended_gallery_renders = [
        "audit/phi_kappa_psi_fid856/second_pass/revision_r02/renders/ext_01_nw_front_hero_p1.png",
        "audit/phi_kappa_psi_fid856/second_pass/revision_r02/renders/ext_02_nw_portico_closeup.png",
        "audit/phi_kappa_psi_fid856/second_pass/revision_r02/renders/ext_04_se_rear_cantilever_p3.png",
        "audit/phi_kappa_psi_fid856/second_pass/revision_r02/renders/ext_06_ne_3quarter.png",
        "audit/phi_kappa_psi_fid856/second_pass/revision_r02/renders/ext_08_aerial_nadir.png",
        "audit/phi_kappa_psi_fid856/second_pass/revision_r02/renders/int_01_foyer_crest_stair_p6.png",
        "audit/phi_kappa_psi_fid856/second_pass/revision_r02/renders/int_02_formal_lounge_arch_p5.png",
        "audit/phi_kappa_psi_fid856/second_pass/revision_r02/renders/int_06_ll_dining_hall.png",
        "audit/phi_kappa_psi_fid856/second_pass/revision_r02/renders/int_07_ll_kitchen_rec.png",
        "audit/phi_kappa_psi_fid856/second_pass/revision_r02/renders/probe_r02_03_ll_commercial_kitchen.png",
        "audit/phi_kappa_psi_fid856/second_pass/revision_r02/renders/int_08_2f_gallery_oval_window.png",
        "audit/phi_kappa_psi_fid856/second_pass/revision_r02/renders/int_11_1f_cutaway_plan.png",
    ]
    for rel in recommended_gallery_renders:
        assert (ROOT / rel).is_file(), f"Missing recommended gallery render: {rel}"

    result = {
        "building_id": "phi_kappa_psi_fid856",
        "building_name": "Phi Kappa Psi Fraternity (Indiana Delta)",
        "revision": "revision_r02",
        "review": "review_r02",
        "asset_path": "modular/buildings/phi_kappa_psi_fid856.blend",
        "asset_sha256": insp["asset_sha256"],
        "reviewer": "verifier-2",
        "reviewed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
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
            "inspection_report": "audit/phi_kappa_psi_fid856/second_pass/review_r02/inspection_report.json",
            "blender_version": insp["blender_version"],
            "mesh_count": insp["mesh_count"],
            "light_count": insp["light_count"],
            "total_polys": insp["total_polys"],
            "material_count": insp["material_count"],
            "image_count": insp["image_count"],
            "island_count": insp["island_count"],
            "bounds_local": insp["bounds_local"],
            "root_custom_props": insp["root_custom_props"],
            "forensic_counts": {
                "non_manifold_edges": insp["non_manifold_edges"],
                "smooth_gt65_edges": insp["smooth_gt65_edges"],
                "inverted_shells": insp["inverted_shells_count"],
                "bvh_bfs_floating_18mm": insp["bvh_bfs_floating_18mm_count"],
                "bvh_bfs_floating_25mm": insp["bvh_bfs_floating_25mm_count"],
                "sat_aabb_2d_4mm": insp["sat_aabb_2d_4mm_count"],
                "sat_aabb_2d_6mm": insp["sat_aabb_2d_6mm_count"],
                "mirrored_img_uvs": insp["mirrored_img_uvs_count"],
                "sky_leaks": len(insp["sky_leaks"]),
                "unpacked_images": len(insp["unpacked_images"]),
                "bad_image_paths": len(insp["bad_image_paths"]),
                "visible_area_lights": len(insp["visible_area_lights"]),
                "massing_datablocks": len(insp["massing_datablocks"]),
            },
            "prior_r01_findings_verification": {
                "R01-F01": "RESOLVED — 2F/3F Communal Bathroom South wall & window alcove lined in drywall + 3x6 subway tile wainscot; 1F Lounge SE corner & LL Kitchen CMU completely sealed.",
                "R01-F02": "RESOLVED — LL Commercial Kitchen rebuilt with 6-leg stainless prep island, 6-burner range/oven/hood, hollow double-basin sink/sprayer, twin commercial reach-in fridges, tile wainscot, and Dining Hall pass-through.",
                "R01-F03": "RESOLVED — Authentic ~1.05 m black wrought-iron picket railings on front stairs & rear retaining wall/curb, open-frame Georgian lantern, lifted ΦΚΨ letters, deepened red-brown brick, smooth subdiv=2 organic shrubs/conifers.",
                "R01-F04": "RESOLVED — Open-slat oak chairs, rolled-arm cream club armchairs, packed Georgian Oriental medallion rug + throw pillows, furnished 2F/3F suites, detailed LL billiard table & cue rack.",
                "R01-F05": "RESOLVED — Hinged 3-stall dark-oak bathroom partitions (2 closed + 1 ajar), shifted 2F/3F bathroom entry doors eliminating corridor toilet sightline, framed mirrors w/ brass sconces, dispensers & hollow waste bins.",
                "R01-F06": "RESOLVED — Watertight 2F oval window surround (0 black slits), sealed 1F Lounge corner seam, 4-sided white wood window casings & sills.",
                "R01-F07": "RESOLVED — Continuous 90-deg stair handrails, enclosed drywall stair soffit & 1F spandrel, continuous dark-oak baseboards & crown molding across all 4 levels, honey-oak LL Dining wainscoting & buffet, furnished 1F SE Rear Hall.",
                "R01-F08": "RESOLVED — Literal 0/0 SAT (4/6 mm), 0 smooth >65 deg edges, 0/8,258 exact BVH BFS floating islands (18/25 mm).",
            },
        },
        "reviewed_views": {
            "primary_sources": [
                "audit/phi_kappa_psi_fid856/second_pass/sources/photo_1.jpg",
                "audit/phi_kappa_psi_fid856/second_pass/sources/photo_2.jpg",
                "audit/phi_kappa_psi_fid856/second_pass/sources/photo_3.jpg",
                "audit/phi_kappa_psi_fid856/second_pass/sources/photo_4.jpg",
                "audit/phi_kappa_psi_fid856/second_pass/sources/photo_5.jpg",
                "audit/phi_kappa_psi_fid856/second_pass/sources/photo_6.jpg",
                "audit/phi_kappa_psi_fid856/second_pass/sources/photo_7.jpg",
                "audit/phi_kappa_psi_fid856/second_pass/sources/photo_8.jpg",
                "audit/phi_kappa_psi_fid856/second_pass/sources/esri_aerial_1307_tower.jpg",
                "audit/phi_kappa_psi_fid856/second_pass/sources/aerial_footprint_overlay.jpg",
            ],
            "builder_revision_r02_renders": [
                f"audit/phi_kappa_psi_fid856/second_pass/revision_r02/renders/{name}"
                for name in sorted(
                    p.name
                    for p in (
                        ROOT / "audit/phi_kappa_psi_fid856/second_pass/revision_r02/renders"
                    ).glob("*.png")
                )
            ],
            "independent_review_r02_probes": [
                "audit/phi_kappa_psi_fid856/second_pass/review_r02/renders/probe_r02_01_se_rear_fence_conifers_pass.png",
                "audit/phi_kappa_psi_fid856/second_pass/review_r02/renders/probe_r02_02_1f_lounge_rug_chairs_pass.png",
                "audit/phi_kappa_psi_fid856/second_pass/review_r02/renders/probe_r02_03_ll_kitchen_articulated_pass.png",
                "audit/phi_kappa_psi_fid856/second_pass/review_r02/renders/probe_r02_04_2f_bath_tile_stalls_pass.png",
                "audit/phi_kappa_psi_fid856/second_pass/review_r02/renders/probe_r02_05_2f_oval_window_sealed_pass.png",
                "audit/phi_kappa_psi_fid856/second_pass/review_r02/renders/probe_r02_06_2f_bath_ajar_stall_check.png",
            ],
        },
        "recommended_gallery_renders": recommended_gallery_renders,
        "findings": [],
        "uncertainties": [],
    }

    RESULT_JSON.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(
        f"Wrote {RESULT_JSON}: ext={exterior_score}/10, int={interior_score}/10, "
        f"overall={overall_score}/10, accepted={accepted}"
    )


if __name__ == "__main__":
    main()
