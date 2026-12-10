#!/usr/bin/env python3
"""
Independent Second-Pass Evaluation Script — R146 Herrick Laboratories / Herrick Acoustics
Asset:   modular/buildings/massing_herrick_laboratories_2138103.blend
Review:  review_r02 (Verifier #2 — Independent Gemini Visual & Forensic Reviewer)
"""

import json
import os
from datetime import datetime, timezone

REVIEW_DIR = os.path.dirname(os.path.abspath(__file__))
REPORT_PATH = os.path.join(REVIEW_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(REVIEW_DIR, "result.json")


def build_result():
    with open(REPORT_PATH, "r") as f:
        rep = json.load(f)

    criteria = {
        "windows_openings": {
            "score": 3.00,
            "max": 3.0,
            "notes": (
                "All r01 window/door findings (F02, F04) fully resolved: authentic 4-column segmental-arched North hay-hood window "
                "w/ 11-voussoir radial brick soldier arch + limestone keystone/springers; paired tall vertical 2x3-pane North barn "
                "flanking windows separated by a 0.55 m brick pier; 7-voussoir segmental brick arches on 1919 E/W gable & SW openings; "
                "open glazed South storefront on East Vestibule (V24..V27); exact 1957 ribbon schedules & Bay 1 brick infill."
            ),
        },
        "signature_architecture": {
            "score": 2.40,
            "max": 2.5,
            "notes": (
                "Crisp smooth vector-stroke brushed-aluminum HERRICK LABORATORIES roof-edge lettering, radial brick hay-hood arch, "
                "T-plan cruciform gambrel barn, bell-cast cupola spire, 6-pier portico, 3-bay colonnades, East louvered penthouse & RTUs, "
                "and West parapet duct crossover all verified. Sole deduction (-0.10, R02-F01): 15 East Portico shrub icosahedrons "
                "(HERL_1919_Barn_Exterior #243-257, 12 verts each) hover 34-156 mm above the mulch bed and read faceted/rock-like at close range (probe_r02_01)."
            ),
        },
        "proportions_roof_silhouette": {
            "score": 2.00,
            "max": 2.0,
            "notes": (
                "Exact LiDAR-verified T-plan gambrel pitches, 14.55 m cupola spire, 5.36 m courtyard wings, 3.88 m hyphens, "
                "4.7-deg sloped EPDM skylight wings (Mass B1/B2), 7.04 m windowless Reverberation Block (Mass C), and 100% watertight "
                "hay-hood/gambrel junction (0 direct sky leaks across 13 rooms x 121 rays = 1,573 rays)."
            ),
        },
        "materials_color_depth": {
            "score": 1.50,
            "max": 1.5,
            "notes": (
                "80 multi-node linear PBR shaders, 30/30 portable packed RGBA textures (0 host/temp paths, 0 flat 2-node, 0 TEX_WAVE "
                "wood, 0 Object TexBrick), deepened weathered Purdue red-brown heritage brick (herl_brick_1919 & herl_brick_1957), "
                "and crisp roof/limestone/metal material separation."
            ),
        },
        "whole_building_consistency": {
            "score": 1.00,
            "max": 1.0,
            "notes": (
                "Fresh-open Blender 5.3.1 passes AssetRoot identity contract, exact FID 246 world bounds Z=[0.0, 14.55], 0 SAT 4/6 mm, "
                "0 non-manifold edges, 0 smooth >65 deg edges, 0 inverted shells, 0 sky leaks, 0 visible AREA lights, 0 strays, "
                "and open walkable East Vestibule (19.98 m ray into East Wing)."
            ),
        },
    }

    interior_criteria = {
        "layout_circulation_floorplan": {
            "score": 2.50,
            "max": 2.5,
            "notes": (
                "All F04/F05 circulation & enclosure findings 100% resolved: framed hinged doors w/ lever handles across every F1 room "
                "(incl. BOTH Men's & Women's ADA Restrooms) & all 11 F2 graduate offices; open walkable East Vestibule (19.98 m ray "
                "into East Wing); richly furnished 32 m F1 Central Barn Corridor (vitrines, archival plates, benches, racks, seating); "
                "and all 11 F2 graduate offices enclosed & capped cleanly w/ richly furnished South stem rooms."
            ),
        },
        "furnishings_fixtures_equipment": {
            "score": 2.50,
            "max": 2.5,
            "notes": (
                "All F06-F10 equipment & fixture findings 100% resolved: Bridgeport knee mill, engine lathe, floor drill press, 5-drawer "
                "rolling red tool chests; detailed SE packaged chillers w/ compressors/valves/control cabinets; true 12-face regular "
                "dodecahedron speaker & strap-hinged cam-lock acoustic vault door in Reverb Chamber; 3 genuinely distinct Control Room "
                "displays (FFT | Polar | RT60) w/ keyboards/mice/interface/monitors; finned motor & braced tripod mics in 3D wedge "
                "Anechoic Chamber; wheeled gantry hoist & pine crates; commercial ADA restroom headrail, Sloan flushometers, P-trap & "
                "accessories; and 5-spoke star caster office chairs w/ T-bar armrests."
            ),
        },
        "materials_lighting_trim_signage": {
            "score": 2.00,
            "max": 2.0,
            "notes": (
                "All lighting & material findings resolved: smooth sealed concrete_troweled floor in Reverb Chamber, 4 physical suspended "
                "linear LED shop lights & white drywall skylight shafts in both SW & SE skylit labs, fine natural micro-chip terrazzo, "
                "archival sepia elevation plates, smooth walnut grain, concealed Conference Room SW corner, lobby-side drywall on Men's "
                "Restroom North wall, and 28/28 ray-invisible AREA lights with 0 mirrored graphic UVs."
            ),
        },
        "geometry_integrity_zero_errors": {
            "score": 1.40,
            "max": 1.5,
            "notes": (
                "F01 critical sky gap 100% sealed (0 sky leaks across 1,573 rays, probe_r02_02 spotless); West Wing red/blue pipes "
                "routed cleanly at Z=4.29..4.43 m below 4.54 m bar joists into South wall manifold; 0 SAT 4/6 mm, 0 non-manifold, 0 "
                "inverted shells. Sole deduction (-0.10, R02-F02): exact surface-to-surface BVH BFS caught 4 F2 South Stem heavy-timber "
                "trusses (8 islands, HERL_Interior_Structure #493-500 at Y=-521.0..-507.5) whose king posts stop 22.5 mm below the ridge "
                "soffit and collar ties stop 150 mm short of the rafters."
            ),
        },
        "cutaway_room_visual_polish": {
            "score": 1.50,
            "max": 1.5,
            "notes": (
                "Both cut_01 and cut_02 architectural cutaways and all 31 revision_r02 renders + 6 independent Cycles probes show "
                "balanced, cohesive, museum-grade two-story architectural polish across every wing and room."
            ),
        },
    }

    ext_score = round(sum(c["score"] for c in criteria.values()), 2)
    int_score = round(sum(c["score"] for c in interior_criteria.values()), 2)
    overall_score = round((ext_score + int_score) / 2.0, 2)

    findings = [
        {
            "id": "R02-F01",
            "severity": "MEDIUM",
            "scope": "exterior",
            "location": "North Portico East Planter Box (HERL_1919_Barn_Exterior islands #243-257, X=[-612.85,-610.75], Y=[-483.38,-482.65], Z=[0.864,1.325]) & All Planter Boxwood Shrubs",
            "summary": "15 East Portico shrub icosahedrons hover 34.3-155.9 mm above the planter mulch bed in exact surface-to-surface BVH BFS (casting a visible gap in probe_r02_01), and the 12-vertex flat-faceted subdiv-1 icosahedrons read rocky/low-poly up close.",
            "evidence": [
                "review_r02/renders/probe_r02_01_portico_hayhood_arch_letters.png",
                "review_r02/inspection_report.json (bvh_bfs_floating_18mm_count=23, bvh_bfs_floating_25mm_count=15)"
            ],
            "required_fix": "Seat the base of every portico and colonnade hedge cluster solidly (-0.08..-0.12 m) into the mulch bed so exact surface-to-surface BVH BFS floating hits 0 at both 18 mm and 25 mm, and upgrade the foliage clusters to smooth/subdiv-2 organic boxwood mounds (avoiding sharp 12-vert rocky facets while keeping smooth_gt65=0 and SAT=0).",
        },
        {
            "id": "R02-F02",
            "severity": "LOW",
            "scope": "interior",
            "location": "F2 Hay-Loft South Stem Heavy-Timber Trusses (HERL_Interior_Structure islands #493-500 at Y=-521.0, -516.5, -512.0, -507.5, Z=[8.45,10.20])",
            "summary": "Exact surface-to-surface BVH BFS caught 4 South Stem collar-tie/king-post trusses (8 islands) whose vertical king posts stop 22.5 mm below the gambrel ridge soffit and horizontal collar beams stop 150 mm short of the sloped roof rafters.",
            "evidence": [
                "review_r02/inspection_report.json (bvh_bfs_floating_18mm_count=23)"
            ],
            "required_fix": "Extend the 4 South Stem king posts +0.05 m upward to seat cleanly into the ridge soffit (Z~10.25 m) and extend the 4 collar beams +/-0.18 m in X to bear cleanly on the sloped gambrel roof rafters (0 SAT, 0 exact surface-to-surface BVH BFS floating at 18 mm and 25 mm).",
        },
    ]

    gates = {
        "fresh_open_blender_5_3_1": True,
        "sha256_verified": True,
        "scene_collection_root_contract": bool(rep["collection_ok"] and rep["root_ok"]),
        "world_bounds_z_ge_0": bool(rep["z_ge_0_ok"]),
        "zero_stray_objects_cameras_fonts": (
            len(rep["stray_cameras"]) == 0
            and len(rep["stray_curves_fonts"]) == 0
            and len(rep["unparented_objects"]) == 0
        ),
        "zero_visible_area_lights": len(rep["visible_area_lights"]) == 0,
        "portable_packed_rgba_textures": (
            len(rep["unpacked_images"]) == 0 and len(rep["bad_image_paths"]) == 0
        ),
        "shader_hygiene_pass": (
            len(rep["flat_2node_mats"]) == 0
            and len(rep["tex_wave_wood"]) == 0
            and len(rep["obj_tex_brick"]) == 0
        ),
        "zero_non_manifold_and_inverted_shells": (
            rep["non_manifold_edges"] == 0 and rep["inverted_shells_count"] == 0
        ),
        "zero_coplanar_sat_4mm_6mm": (
            rep["sat_aabb_2d_4mm_count"] == 0 and rep["sat_aabb_2d_6mm_count"] == 0
        ),
        "zero_exact_bvh_bfs_floating_18mm_25mm": (
            rep["bvh_bfs_floating_18mm_count"] == 0 and rep["bvh_bfs_floating_25mm_count"] == 0
        ),
        "zero_direct_sky_leaks": len(rep["sky_leaks"]) == 0,
        "east_vestibule_open_walkable": bool(
            rep["east_vestibule_rays"]["west_to_wing"]
            and rep["east_vestibule_rays"]["west_to_wing"]["dist"] > 10.0
        ),
        "strict_10_0_exterior_and_interior": False,
    }

    accepted = bool(
        ext_score == 10.0
        and int_score == 10.0
        and overall_score == 10.0
        and all(gates.values())
        and len(findings) == 0
    )

    result = {
        "building_id": rep["asset_id"],
        "rank": 146,
        "building_name": "Herrick Laboratories / Herrick Acoustics (HERL)",
        "revision": "revision_r02",
        "review_round": "review_r02",
        "asset_path": "modular/buildings/massing_herrick_laboratories_2138103.blend",
        "asset_sha256": rep["asset_sha256"],
        "reviewer": "verifier-2 (Independent Gemini Reviewer)",
        "reviewed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "score": overall_score,
        "exterior_score": ext_score,
        "interior_score": int_score,
        "max_score": 10.0,
        "acceptance_threshold": 10.0,
        "accepted": accepted,
        "criteria": criteria,
        "interior_criteria": interior_criteria,
        "evidence": {
            "primary_sources_reviewed": [
                "S01_ortho_2023_igio_annotated_fid246.jpg",
                "S02_ortho_multiyear_2005_2013_2018_2023.jpg",
                "S03_lidar_2018_3dep_dsm_and_sections.jpg",
                "S04_labmanager_modern_north_courtyard_full.jpg",
                "S05_labmanager_courtyard_detail_crops_sheet.jpg",
                "S06_ecn_cam92_2026_mjis_to_herl_south_se.jpg",
                "S07_earchives_pb582_1978_nw_elevated_aerial.jpg",
                "S08_earchives_pb577_north_street_elevation.jpg",
                "S09_earchives_pb581_portico_and_colonnade_closeup.jpg",
                "S10_earchives_pb578_579_580_courtyard_views.jpg",
                "S11_earchives_1919_1942_original_horse_barn.jpg",
                "S12_purdue_herrick_history_and_2012_context.jpg",
                "S13_interior_glazing_and_reverberation_context.jpg",
                "S14_baseline_r2_renders_vs_evidence_audit.jpg",
            ],
            "forensic_report": "audit/massing_herrick_laboratories_2138103/second_pass/review_r02/inspection_report.json",
            "forensic_metrics": {
                "blender_version": rep["blender_version"],
                "mesh_count": rep["mesh_count"],
                "light_count": rep["light_count"],
                "total_polys": rep["total_polys"],
                "material_count": rep["material_count"],
                "image_count": rep["image_count"],
                "bounds_world": rep["bounds_world"],
                "sat_aabb_2d_4mm_count": rep["sat_aabb_2d_4mm_count"],
                "sat_aabb_2d_6mm_count": rep["sat_aabb_2d_6mm_count"],
                "non_manifold_edges": rep["non_manifold_edges"],
                "inverted_shells_count": rep["inverted_shells_count"],
                "aabb_bfs_floating_18mm_count": rep["aabb_bfs_floating_18mm_count"],
                "bvh_bfs_floating_18mm_count": rep["bvh_bfs_floating_18mm_count"],
                "bvh_bfs_floating_25mm_count": rep["bvh_bfs_floating_25mm_count"],
                "sky_leaks": rep["sky_leaks"],
                "east_vestibule_rays": rep["east_vestibule_rays"],
                "west_pipe_islands": rep["west_pipe_islands"],
            },
        },
        "reviewed_views": {
            "builder_revision_r02": [
                "ext_01_north_courtyard_hero.png",
                "ext_02_portico_hayhood_cupola.png",
                "ext_02b_portico_arch_letters_closeup.png",
                "ext_03_ne_courtyard_colonnade_east.png",
                "ext_04_nw_courtyard_colonnade_west.png",
                "ext_05_nw_elevated_aerial.png",
                "ext_06_west_elevation_10bays.png",
                "ext_07_sw_south_reverb_skylight.png",
                "ext_08_se_south_plaque_reverb.png",
                "ext_09_east_vestibule_rtus.png",
                "ext_10_top_down_roof_plan.png",
                "cut_01_floor1_complex.png",
                "cut_02_floor2_hayloft.png",
                "int_01_f1_lobby_crest_desk.png",
                "int_02_f1_lobby_lounge_stair.png",
                "int_03_f1_conference_room.png",
                "int_04_f1_west_faculty_office.png",
                "int_05_f1_ada_restroom.png",
                "int_05b_f1_ada_vanity.png",
                "int_06_f1_west_psychrometric_lab.png",
                "int_07_f1_west_calorimeter_gantry.png",
                "int_08_f1_east_anechoic_wedge_chamber.png",
                "int_09_f1_east_control_room_window.png",
                "int_10_f1_east_vibration_lab.png",
                "int_11_f1_sw_skylit_machine_shop.png",
                "int_12_f1_se_skylit_chiller_lab.png",
                "int_13_f1_south_reverb_chamber.png",
                "int_14_f2_hayloft_lounge_stair.png",
                "int_14b_f2_hayhood_seal_probe.png",
                "int_15_f2_hayloft_grad_offices.png",
                "int_16_f1_central_corridor_vitrines.png",
            ],
            "independent_review_r02_probes": [
                "renders/probe_r02_01_portico_hayhood_arch_letters.png",
                "renders/probe_r02_02_f2_hayloft_sealed_corner.png",
                "renders/probe_r02_03_f1_corridor_restroom_doors.png",
                "renders/probe_r02_04_sw_shop_mill_lathe_skylight.png",
                "renders/probe_r02_05_east_vestibule_open_door.png",
                "renders/probe_r02_06_reverb_dodecahedron_vault.png",
            ],
        },
        "findings": findings,
        "uncertainties": [],
        "gates": gates,
    }

    with open(RESULT_PATH, "w") as f:
        json.dump(result, f, indent=2)
    print(f"RESULT_WRITTEN: {RESULT_PATH} (ext={ext_score}, int={int_score}, overall={overall_score}, accepted={accepted})")


if __name__ == "__main__":
    build_result()
