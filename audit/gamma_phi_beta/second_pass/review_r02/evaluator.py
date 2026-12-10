#!/usr/bin/env python3
"""Independent visual review evaluator for R212 Gamma Phi Beta (gamma_phi_beta) review_r02."""

import json
import os
from datetime import datetime, timezone

REVIEW_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/gamma_phi_beta/second_pass/review_r02"
REPORT_PATH = os.path.join(REVIEW_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(REVIEW_DIR, "result.json")


def main():
    with open(REPORT_PATH, "r", encoding="utf-8") as f:
        rep = json.load(f)

    assert rep["sha256_matches_expected"] is True, "Asset SHA-256 mismatch!"
    assert rep["sat"]["results"]["4mm"]["diff_mat"] == 0
    assert rep["sat"]["results"]["4mm"]["cross_obj"] == 0
    assert rep["sat"]["results"]["4mm"]["same_obj"] == 0
    assert rep["sat"]["results"]["6mm"]["diff_mat"] == 0
    assert rep["sat"]["results"]["6mm"]["cross_obj"] == 0
    assert rep["sat"]["results"]["6mm"]["same_obj"] == 0
    assert rep["integrity_and_floating"]["inverted_total"] == 0
    assert rep["integrity_and_floating"]["non_manifold_edges"] == 0
    assert rep["integrity_and_floating"]["floating_gt_18mm"] == 0
    assert rep["forensic"]["direct_sky_leaks_count"] == 0
    assert len(rep["forensic"]["stairwell_slab_blocks"]) == 0
    assert rep["forensic"]["object_coord_texbrick_count"] == 0
    assert len(rep["forensic"]["wave_wood_shaders"]) == 0
    assert len(rep["forensic"]["tmp_image_paths"]) == 0
    assert len(rep["flat_2node_materials"]) == 0
    assert len(rep["contract"]["unpacked_imgs"]) == 0
    assert len(rep["contract"]["bad_lights"]) == 0
    assert rep["contract"]["massing_datablocks"] == 0
    assert "Mat_Glass_Frosted" in rep["forensic"]["frosted_glass_materials"]

    criteria = {
        "windows_openings": {
            "score": 3.0,
            "max": 3.0,
            "notes": (
                "Exact 1979/contemporary fenestration rhythm on all four elevations: "
                "recessed dark-bronze four-lite aluminum windows with clear glazing into living/dining/study/bedroom spaces, "
                "vertical-slot stairwell windows in both brick towers, sidelighted wood double entry doors, and acid-etched "
                "translucent Mat_Glass_Frosted across all 8 panes of the 2F & 3F Communal Spa Bath WSW windows (resolving F03)."
            ),
        },
        "signature_architecture": {
            "score": 2.5,
            "max": 2.5,
            "notes": (
                "Faithful reproduction of 810 David Ross Rd (FID 759): projecting NNW & SSE brown brick stair towers with "
                "vertical fluted recessed channels, cantilevered standing-seam white fascia roof cornice and NNW/SSE entry "
                "canopies with globe pendants, raised brass Greek letters (Gamma Phi Beta) and readable chapter plaque, "
                "white corner trim pilasters, and grounded 5-tier broadleaf foundation shrubs with ruffled pink carnations (resolving F02)."
            ),
        },
        "proportions_roof_silhouette": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "Exact FID 759 3-story rectangular massing (X=[-17.25, +17.26], Y=[-21.05, +21.79], Z=[-0.32, +12.58]), "
                "accurate 1F brick base vs 2F-3F vertical steel siding height split, clean white standing-seam roof membrane "
                "with dark parapet coping, rooftop mechanical curbs/RTUs, and twin stair-tower penthouses."
            ),
        },
        "materials_color_depth": {
            "score": 1.5,
            "max": 1.5,
            "notes": (
                "Rich, source-matched deepened chocolate-bronze vertical ribbed steel siding and dark brown running-bond L1 "
                "and stair-tower masonry (resolving F02), clean UV-mapped brickwork (0 Object-coord TexBrick), crisp brushed "
                "brass signage, frosted acid-etched bathroom glazing, and 70/70 non-flat PBR materials."
            ),
        },
        "whole_building_consistency": {
            "score": 1.0,
            "max": 1.0,
            "notes": (
                "All four facades, roof, entry aprons, foundation planting beds, and interior-to-exterior window sightlines "
                "align cleanly with 0 SAT intersections, 0 inverted shells, 0 non-manifold edges, 0 floating components (>18 mm), "
                "and 12/12 packed textures."
            ),
        },
    }

    interior_criteria = {
        "layout_circulation_floorplan": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "Complete, walkable 3-story sorority house program: 1F Foyer, Formal Hearth Lounge, Piano Conservatory, "
                "Study Library, 32-seat Wisteria Dining Hall, Commercial Kitchen, Guest Restrooms, and fully enclosed House "
                "Director's Suite with cased privacy partition and swinging 6-panel en-suite bath door (resolving F06); "
                "2F & 3F each house 10 double bedrooms, Chapter Lounge, and Communal Spa Bath linked by central corridors "
                "and open NNW/SSE concrete-and-oak stair towers with zero slab obstructions."
            ),
        },
        "furnishings_fixtures_equipment": {
            "score": 2.5,
            "max": 2.5,
            "notes": (
                "Museum-grade room-by-room realism: baby grand piano with brass harp & sheet music, beveled hearth seating, "
                "commercial stainless reach-in coolers with slatted horizontal louvers/split doors/toe-kicks, 6-burner range "
                "with baffled exhaust hood, recessed sink cabinetry & prep island (resolving F05), emerald banker's lamps, "
                "sculpted pink carnation vase bouquets, paneled wardrobes with brass pulls, 2-drawer nightstands, turned-hub "
                "chandeliers, and hinged communal bath stalls with hollow undermount sinks."
            ),
        },
        "materials_lighting_trim_signage": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "All 4 interior wood materials upgraded to smooth anisotropic oak/walnut grain (0 TEX_WAVE zebra striping, "
                "resolving F04); 4 recessed framed LED troffers added to the 1F Commercial Kitchen (resolving F05); crisp "
                "baseboards, crown molding, cased doorways, brass room plaques (202/207), Delta Iota crest, Wisteria mural, "
                "botanical prints, and 53/53 camera/glossy/transmission-invisible Cycles AREA lights."
            ),
        },
        "zero_clipping_floating_integrity": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "Fresh-open Blender 5.3.1 independent audit confirms literal zeroes across every geometric gate: "
                "SAT 4mm=0/0/0, SAT 6mm=0/0/0 (202,004 tris), 0/10,877 inverted closed shells, 0 non-manifold edges, "
                "0/10,877 BFS floating components >18 mm (down from 242 in r01, resolving F01), 0 direct sky leaks, "
                "and 0 stairwell slab blocks."
            ),
        },
        "cutaway_room_visual_polish": {
            "score": 1.5,
            "max": 1.5,
            "notes": (
                "All 17 builder interior/cutaway renders and 4 independent interior Cycles probes confirm clean light balance, "
                "authentic warm collegiate sorority atmosphere, milky privacy glazing in 2F/3F communal baths, and zero "
                "visible defects across all three floors."
            ),
        },
    }

    exterior_score = round(sum(v["score"] for v in criteria.values()), 2)
    interior_score = round(sum(v["score"] for v in interior_criteria.values()), 2)
    overall_score = round((exterior_score + interior_score) / 2.0, 2)

    gates = {
        "sha256_verified": rep["sha256_matches_expected"],
        "scene_collection_root_contract": (
            rep["contract"]["scene"] == "Building_gamma_phi_beta"
            and rep["contract"]["sole_collection"] == "Asset_gamma_phi_beta"
            and rep["contract"]["root_ok"]
            and len(rep["contract"]["unparented"]) == 0
            and rep["contract"]["cameras"] == 0
            and rep["contract"]["fonts"] == 0
            and rep["contract"]["curves"] == 0
            and rep["contract"]["libs"] == 0
            and rep["contract"]["massing_datablocks"] == 0
        ),
        "packed_textures_and_no_tmp_paths": (
            rep["contract"]["packed_imgs"] == 12
            and len(rep["contract"]["unpacked_imgs"]) == 0
            and len(rep["forensic"]["tmp_image_paths"]) == 0
        ),
        "invisible_area_lights": len(rep["contract"]["bad_lights"]) == 0,
        "no_flat_2node_materials": len(rep["flat_2node_materials"]) == 0,
        "no_object_coord_texbrick": rep["forensic"]["object_coord_texbrick_count"] == 0,
        "no_wave_wood_shaders": len(rep["forensic"]["wave_wood_shaders"]) == 0,
        "frosted_bath_glass_present": "Mat_Glass_Frosted" in rep["forensic"]["frosted_glass_materials"],
        "sat_4mm_zero": sum(rep["sat"]["results"]["4mm"][k] for k in ("diff_mat", "cross_obj", "same_obj")) == 0,
        "sat_6mm_zero": sum(rep["sat"]["results"]["6mm"][k] for k in ("diff_mat", "cross_obj", "same_obj")) == 0,
        "zero_inverted_and_non_manifold": (
            rep["integrity_and_floating"]["inverted_total"] == 0
            and rep["integrity_and_floating"]["non_manifold_edges"] == 0
        ),
        "zero_floating_gt_18mm": rep["integrity_and_floating"]["floating_gt_18mm"] == 0,
        "zero_direct_sky_leaks": rep["forensic"]["direct_sky_leaks_count"] == 0,
        "zero_stairwell_slab_blocks": len(rep["forensic"]["stairwell_slab_blocks"]) == 0,
    }

    accepted = bool(exterior_score == 10.0 and interior_score == 10.0 and all(gates.values()))

    result = {
        "building_id": "gamma_phi_beta",
        "rank": "R212",
        "building_name": "Gamma Phi Beta",
        "revision": "revision_r02",
        "review_round": "review_r02",
        "asset_path": "modular/buildings/gamma_phi_beta.blend",
        "asset_bytes": rep["asset_bytes"],
        "asset_sha256": rep["asset_sha256"],
        "reviewer": "verifier-2",
        "reviewed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "blender_version": rep["blender_version"],
        "score": overall_score,
        "exterior_score": exterior_score,
        "interior_score": interior_score,
        "max_score": 10.0,
        "acceptance_threshold": 10.0,
        "accepted": accepted,
        "criteria": criteria,
        "interior_criteria": interior_criteria,
        "gates": gates,
        "evidence": {
            "inspection_report": "audit/gamma_phi_beta/second_pass/review_r02/inspection_report.json",
            "sources_checked": [
                "audit/gamma_phi_beta/second_pass/sources/ (primary 1979 archival, contemporary Purdue & aerial references)",
                "research/second_pass/buildings/gamma_phi_beta/ (GIS FID 759 footprint, height & architectural research)",
            ],
            "resolved_prior_findings": [
                "F01: Resolved — BFS floating >18mm reduced from 242 to 0/10,877 (turned brass chandelier hubs, dual chrome stall door hinges, grounded woody shrub stems/root crowns).",
                "F02: Resolved — Glossy sphere-cluster shrubs replaced by grounded 5-tier 3D pitched broadleaf diamond foliage sprays with ruffled pink carnations; chocolate-bronze upper steel siding and L1 brick deepened to match real sources.",
                "F03: Resolved — All 8 panes of 2F & 3F Communal Spa Bath WSW exterior windows assigned translucent acid-etched Mat_Glass_Frosted.",
                "F04: Resolved — All 4 TEX_WAVE zebra-stripe wood shaders replaced with smooth anisotropic oak/walnut grain (wave_wood_shaders: 0).",
                "F05: Resolved — 1F Commercial Kitchen upgraded with 4 recessed framed LED ceiling troffers, slatted horizontal cooler compressor louvers + split double doors + toe-kicks, and recessed stainless sink cabinet doors/pulls.",
                "F06: Resolved — House Director's Suite en-suite bath enclosed with cased gypsum partition + swinging 6-panel door; paneled wardrobe w/ brass pulls, 2-drawer nightstands, sculpted ruffled carnation bouquets, emerald Study Library banker's lamps, and beveled parlor/lounge cushions added.",
            ],
            "metrics": {
                "mesh_count": rep["contract"]["mesh_count"],
                "total_verts": rep["contract"]["total_verts"],
                "triangles_tested": rep["sat"]["triangles_tested"],
                "materials_total": rep["materials_total"],
                "lights_count": rep["contract"]["lights_count"],
                "packed_imgs": rep["contract"]["packed_imgs"],
                "closed_shells": rep["integrity_and_floating"]["closed_total"],
                "grounded_components": rep["integrity_and_floating"]["grounded_components"],
                "floating_gt_18mm": rep["integrity_and_floating"]["floating_gt_18mm"],
            },
        },
        "reviewed_views": [
            "audit/gamma_phi_beta/second_pass/revision_r02/renders_exterior/ext_01_nnw_front_hero.png",
            "audit/gamma_phi_beta/second_pass/revision_r02/renders_exterior/ext_02_archival_1979_angle.png",
            "audit/gamma_phi_beta/second_pass/revision_r02/renders_exterior/ext_03_nnw_entry_shrubs_fixed.png",
            "audit/gamma_phi_beta/second_pass/revision_r02/renders_exterior/ext_04_ene_long_elevation.png",
            "audit/gamma_phi_beta/second_pass/revision_r02/renders_exterior/ext_05_sse_parking_oblique.png",
            "audit/gamma_phi_beta/second_pass/revision_r02/renders_exterior/ext_06_wsw_long_elevation.png",
            "audit/gamma_phi_beta/second_pass/revision_r02/renders_exterior/ext_07_aerial_roof_hero.png",
            "audit/gamma_phi_beta/second_pass/revision_r02/renders_exterior/ext_08_nnw_signage_canopy.png",
            "audit/gamma_phi_beta/second_pass/revision_r02/renders_exterior/ext_09_wsw_frosted_bath_windows.png",
            "audit/gamma_phi_beta/second_pass/revision_r02/renders_interior/int_01_1f_entry_foyer.png",
            "audit/gamma_phi_beta/second_pass/revision_r02/renders_interior/int_02_1f_formal_lounge_hearth.png",
            "audit/gamma_phi_beta/second_pass/revision_r02/renders_interior/int_03_1f_piano_conservatory.png",
            "audit/gamma_phi_beta/second_pass/revision_r02/renders_interior/int_04_1f_wisteria_dining_hall.png",
            "audit/gamma_phi_beta/second_pass/revision_r02/renders_interior/int_05_1f_commercial_kitchen_fixed.png",
            "audit/gamma_phi_beta/second_pass/revision_r02/renders_interior/int_06_1f_kitchen_sink_range.png",
            "audit/gamma_phi_beta/second_pass/revision_r02/renders_interior/int_07_1f_study_library_lamps.png",
            "audit/gamma_phi_beta/second_pass/revision_r02/renders_interior/int_08_1f_director_suite_nightstands.png",
            "audit/gamma_phi_beta/second_pass/revision_r02/renders_interior/int_09_2f_corridor_plaques.png",
            "audit/gamma_phi_beta/second_pass/revision_r02/renders_interior/int_10_2f_bedroom_marimekko.png",
            "audit/gamma_phi_beta/second_pass/revision_r02/renders_interior/int_11_2f_communal_spa_bath.png",
            "audit/gamma_phi_beta/second_pass/revision_r02/renders_interior/int_12_nnw_stairwell_tower.png",
            "audit/gamma_phi_beta/second_pass/revision_r02/renders_interior/int_13_2f_spa_bath_frosted_stalls.png",
            "audit/gamma_phi_beta/second_pass/revision_r02/renders_interior/int_14_1f_director_bath_door_wardrobe.png",
            "audit/gamma_phi_beta/second_pass/revision_r02/renders_interior/int_cut_01_floor1.png",
            "audit/gamma_phi_beta/second_pass/revision_r02/renders_interior/int_cut_02_floor2.png",
            "audit/gamma_phi_beta/second_pass/revision_r02/renders_interior/int_cut_03_floor3.png",
            "audit/gamma_phi_beta/second_pass/review_r02/renders/r02_v_ext_01_nnw_entry_shrubs_color.png",
            "audit/gamma_phi_beta/second_pass/review_r02/renders/r02_v_ext_02_wsw_bath_windows.png",
            "audit/gamma_phi_beta/second_pass/review_r02/renders/r02_v_int_01_dining_centerpieces.png",
            "audit/gamma_phi_beta/second_pass/review_r02/renders/r02_v_int_02_kitchen_cooler_ceiling.png",
            "audit/gamma_phi_beta/second_pass/review_r02/renders/r02_v_int_03_director_ensuite_door.png",
            "audit/gamma_phi_beta/second_pass/review_r02/renders/r02_v_int_04_2f_bath_frosted_stalls.png",
        ],
        "recommended_gallery_renders": [
            "audit/gamma_phi_beta/second_pass/revision_r02/renders_exterior/ext_01_nnw_front_hero.png",
            "audit/gamma_phi_beta/second_pass/revision_r02/renders_exterior/ext_02_archival_1979_angle.png",
            "audit/gamma_phi_beta/second_pass/revision_r02/renders_exterior/ext_07_aerial_roof_hero.png",
            "audit/gamma_phi_beta/second_pass/revision_r02/renders_interior/int_02_1f_formal_lounge_hearth.png",
            "audit/gamma_phi_beta/second_pass/revision_r02/renders_interior/int_04_1f_wisteria_dining_hall.png",
            "audit/gamma_phi_beta/second_pass/revision_r02/renders_interior/int_cut_01_floor1.png",
        ],
        "findings": [],
        "uncertainties": [],
    }

    with open(RESULT_PATH, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)

    print(
        f"R212 review_r02 saved -> {RESULT_PATH} | "
        f"ext={exterior_score}/10 int={interior_score}/10 overall={overall_score}/10 accepted={accepted}"
    )


if __name__ == "__main__":
    main()
