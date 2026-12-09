"""Independent second-pass visual & geometric evaluator for Pi Kappa Phi (Omega Chapter, 330 N. Grant St) revision r02."""
import json
from datetime import datetime, timezone
from pathlib import Path

REVIEW_DIR = Path(__file__).resolve().parent
BUILDING_ID = "massing_pi_kappa_phi_50e4645"
ASSET_REL = f"modular/buildings/{BUILDING_ID}.blend"


def evaluate():
    geom = json.loads((REVIEW_DIR / "geometry_inspection.json").read_text(encoding="utf-8"))
    assert geom["collection_found"] is True
    assert geom["leaked_objects"] == []
    assert geom["unpacked_external_images"] == []
    assert geom["external_libraries"] == []
    assert geom["blocked_glazing_count"] == 0

    exterior_criteria = {
        "windows_and_openings": {
            "score": 3.0,
            "max": 3.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/sources/chapter_house_front_2019.jpg",
                f"audit/{BUILDING_ID}/second_pass/review_r02/renders/ext_match_V2_west_front.png",
                f"audit/{BUILDING_ID}/second_pass/review_r02/renders/ext_match_V1_entry_closeup.png",
                f"audit/{BUILDING_ID}/second_pass/review_r02/geometry_inspection.json",
            ],
            "deductions": [],
            "notes": "0/110 blocked exterior glazing panes; both 1F flanking Gothic lancets upgraded to true pointed-arch masonry openings w/ arched dark-bronze frames and diamond leaded glass; 2F NW Room 203 cleanly illuminated; bay windows, barrel dormers, and East rear fenestration match sources.",
        },
        "signature_architecture": {
            "score": 2.5,
            "max": 2.5,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/sources/chapter_house_front_2019.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/recruitment_wide_view_2023.jpg",
                f"audit/{BUILDING_ID}/second_pass/review_r02/renders/ext_match_V1_entry_closeup.png",
                f"audit/{BUILDING_ID}/second_pass/review_r02/renders/ext_match_V4_sw_oblique.png",
            ],
            "deductions": [],
            "notes": "Brushed-gold 3D Greek letters mounted cleanly on front oak door; curved dark-bronze drip-edge fascia rims crowning all 3 barrel dormers w/ flush dark cheeks and exact saddle-cut roof intersections (zero rear white corner tabs); 3-arch limestone loggia, carved stone crest, twin steep West gables, and projecting bay windows.",
        },
        "proportions_wings_roof_silhouette": {
            "score": 2.0,
            "max": 2.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/sources/esri_aerial_z19_330_n_grant.jpg",
                f"audit/{BUILDING_ID}/second_pass/review_r02/renders/ext_roof_ortho.png",
                f"audit/{BUILDING_ID}/second_pass/review_r02/renders/ext_nw_oblique.png",
                f"audit/{BUILDING_ID}/second_pass/review_r02/renders/ext_match_V4_sw_oblique.png",
            ],
            "deductions": [],
            "notes": "Exact GIS FID 799 footprint preserved in Purdue campus world space (18.54 x 23.84 x 10.55 m); North/South cross-gables cleanly lowered below twin West gable slopes w/ planar valleys, mitered bargeboards, and zero poking ridge tips; triplanar slope-aligned horizontal shingle courses across every pitched slope.",
        },
        "material_color_trim_depth": {
            "score": 1.25,
            "max": 1.5,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/sources/chapter_house_front_2019.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/esri_aerial_z19_330_n_grant.jpg",
                f"audit/{BUILDING_ID}/second_pass/review_r02/renders/ext_match_V2_west_front.png",
                f"audit/{BUILDING_ID}/second_pass/review_r02/renders/ext_match_V4_sw_oblique.png",
                f"audit/{BUILDING_ID}/second_pass/review_r02/renders/ext_nw_oblique.png",
            ],
            "deductions": [
                "-0.25: Under neutral physical daylight (MULTIPLE_SCATTERING sky, bg=0.16, AgX exposure=0.0), PKP_RoofShingle washes out from dark charcoal-brown into pale sandy taupe-beige and PKP_AshlarStone reads slightly pale against the white limestone entry loggia & dormer trim compared to chapter_house_front_2019.jpg & esri_aerial_z19_330_n_grant.jpg."
            ],
            "notes": "Clean ashlar coursing, triplanar slope-aligned shingle rows, crisp dark-bronze window trim and gold door lettering.",
        },
        "whole_building_consistency": {
            "score": 0.95,
            "max": 1.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/review_r02/geometry_inspection.json",
            ],
            "deductions": [
                "-0.05: 10 exterior/roof/trim true-2D diff-material SAT coplanar overlaps (0.25-3.99 mm plane distance) flagged in review_r02/geometry_inspection.json."
            ],
            "notes": "0 leaked objects, 0 external links, 0/110 blocked glazing panes, 100% portable procedural PBR.",
        },
    }

    interior_criteria = {
        "spatial_layout_floor_heights_window_alignment": {
            "score": 3.0,
            "max": 3.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_L3_barrel_dormer_suite.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/plan_L1_cutaway.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/plan_L2_cutaway.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/plan_L3_cutaway.png",
            ],
            "deductions": [],
            "notes": "L3 barrel-dormer suites 100% sealed in smooth white plaster with zero exterior shingle or trim leaks; coherent 3-story walkable floorplans with all descending staircases visible across L1-L3.",
        },
        "architectural_structure_walls_corridors_stairs_ceilings_doors": {
            "score": 2.5,
            "max": 2.5,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/review_r02/renders/int_L1_foyer_stair.png",
                f"audit/{BUILDING_ID}/second_pass/review_r02/renders/int_L1_chapter_great_room.png",
                f"audit/{BUILDING_ID}/second_pass/review_r02/renders/int_L1_study_library.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/plan_L2_cutaway.png",
            ],
            "deductions": [],
            "notes": "Full 3-sided walnut/dark-oak balustrade + corner newel posts + dark-oak ceiling fascia skirt wrapping L2 Grand Stairwell opening; Great Room & Library walnut beams cleanly seated wall-to-wall with zero beam-underside light strips; continuous baseboards throughout.",
        },
        "signature_interior_spaces_furnishings_fixtures": {
            "score": 1.75,
            "max": 2.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_L1_rec_game_room.png",
                f"audit/{BUILDING_ID}/second_pass/review_r02/renders/int_L1_commercial_kitchen.png",
                f"audit/{BUILDING_ID}/second_pass/review_r02/renders/int_L2_gang_bathroom.png",
                f"audit/{BUILDING_ID}/second_pass/review_r02/renders/int_L2_dorm_suite.png",
                f"audit/{BUILDING_ID}/second_pass/review_r02/renders/int_L1_chapter_great_room.png",
            ],
            "deductions": [
                "-0.25: In int_L1_rec_game_room.png, the cue ball and racked billiard balls on the green felt are flat-topped vertical cylinders rather than true 3D UV-spheres, and the 6 billiard corner/side pockets read as light beige flat discs sitting on the rails rather than recessed dark drop holes."
            ],
            "notes": "Huge upgrades across Commercial Kitchen (mirror-smooth 36-seg stainless stock pot, 6 cast-iron spider range grates, ceiling-ducted hood, dual-door commercial cooler, wall shelves), 2F/3F Gang Bathrooms (white running-bond subway tile wainscot, 3 carved deep recessed porcelain sink basins w/ curved gooseneck faucets, oak vanity doors w/ pulls, floor-pilastered toilet stalls w/ overhead headrail & doors), Great Room (welded Chesterfield leather sofas, upright piano w/ console legs, fireplace grate/logs/embers & Pi Kappa Phi crest), Library, Dining Room, and Dorm Suites.",
        },
        "interior_materials_lighting_realism": {
            "score": 1.3,
            "max": 1.5,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/review_r02/geometry_inspection.json",
                f"audit/{BUILDING_ID}/second_pass/review_r02/renders/int_L1_commercial_kitchen.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/int_L1_dining_room.png",
                f"audit/{BUILDING_ID}/second_pass/review_r02/renders/int_L2_dorm_suite.png",
            ],
            "deductions": [
                "-0.15: PKP_Glass exhibits overly strong interior-side mirror reflection over daylight windows (ghostly interior wall reflection obscuring outdoor daylight in int_L1_commercial_kitchen.png, int_L1_dining_room.png, int_L2_dorm_suite.png).",
                "-0.05: All 35 native Cycles area lights have visible_camera=False and visible_glossy=False, but visible_transmission=True — set visible_transmission=False on all 35 lights for full ray-visibility hygiene.",
            ],
            "notes": "Bright, even 100% native Cycles illumination with zero glowing reflection rectangles in mirrors and smooth welded shading across furniture & fixtures.",
        },
        "whole_interior_completeness_walkthrough_consistency": {
            "score": 0.9,
            "max": 1.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/review_r02/geometry_inspection.json",
            ],
            "deductions": [
                "-0.10: 4 interior true-2D diff-material SAT coplanar overlaps (up to 0.0556 m2 at 1.54-3.70 mm plane distance) flagged in review_r02/geometry_inspection.json."
            ],
            "notes": "Complete, thoroughly furnished 3-story chapter house across all rooms and cutaways.",
        },
    }

    ext_score = round(sum(c["score"] for c in exterior_criteria.values()), 4)
    int_score = round(sum(c["score"] for c in interior_criteria.values()), 4)
    overall_score = round(min(ext_score, int_score), 4)

    reviewed_views = [
        f"audit/{BUILDING_ID}/second_pass/review_r02/renders/{fn}"
        for fn in [
            "ext_match_V2_west_front.png",
            "ext_match_V1_entry_closeup.png",
            "ext_match_V4_sw_oblique.png",
            "ext_nw_oblique.png",
            "ext_se_rear_oblique.png",
            "ext_roof_ortho.png",
            "int_L1_foyer_stair.png",
            "int_L1_chapter_great_room.png",
            "int_L1_study_library.png",
            "int_L1_rec_game_room.png",
            "int_L1_commercial_kitchen.png",
            "int_L2_dorm_suite.png",
            "int_L2_gang_bathroom.png",
            "int_L3_barrel_dormer_suite.png",
        ]
    ] + [
        f"audit/{BUILDING_ID}/second_pass/revision_r02/renders_interior/{fn}"
        for fn in [
            "int_L1_dining_room.png",
            "plan_L1_cutaway.png",
            "plan_L2_cutaway.png",
            "plan_L3_cutaway.png",
        ]
    ]

    findings = [
        "EXT-1 [Neutral-Daylight Roof Shingle & Ashlar Stone Calibration — review_r02/renders/ext_match_V2_west_front.png, ext_match_V4_sw_oblique.png, ext_nw_oblique.png]: Under neutral physical daylight (MULTIPLE_SCATTERING sky, bg=0.16, AgX exposure=0.0), PKP_RoofShingle washes out into pale sandy taupe-beige and PKP_AshlarStone brightens slightly pale against the white limestone entry loggia & dormer trim. Deepen PKP_RoofShingle linear albedo & lower specular/IOR (matte Roughness ~0.92-0.95) so all pitched roofs read rich dark weathered charcoal-brown/gray matching chapter_house_front_2019.jpg & esri_aerial_z19_330_n_grant.jpg, and slightly deepen/variegate PKP_AshlarStone so sunlit stone contrasts crisply against the lighter limestone porch & trim.",
        "INT-1 [Rec Room UV-Sphere Pool Balls/Recessed Pockets & Interior Glass Reflection — int_L1_rec_game_room.png, int_L1_commercial_kitchen.png, int_L1_dining_room.png]: (a) Replace the flat-topped vertical cylinder pool balls on the billiard table with true 3D UV-spheres and give the 6 billiard corner/side pockets dark recessed leather/black drop holes (currently solid light beige discs on top of the rails). (b) Dial back interior-side mirror reflection on PKP_Glass so daylight windows stay clear and transparent from inside without ghostly room reflections obscuring the bright outdoor sky (keeping subtle exterior sky Fresnel tint).",
        "TECH-1 [Zero Exact 2D-Clipped SAT Coplanar Overlaps & visible_transmission=False on 35 Lights — review_r02/geometry_inspection.json]: Offset the 14 remaining true-2D diff-material coplanar overlaps (plane_dist 0.25-3.99 mm, area 0.001-0.0556 m2) by >=6-8 mm so exact 2D-clipped SAT hits 0: (1) 3 PKP_ExtTrim_DarkTrim vs PKP_ExtWall_AshlarStone at (300.981, -71.118, 1.815) [North Gothic lancet frame]; (2) 3 PKP_ExtRoof_DarkTrim vs PKP_ExtRoof_RoofShingle at (303.55, -69.29, 10.34), (303.71, -85.74, 10.34), (300.82, -87.55, 8.34); (3) 2 PKP_ExtTrim_BrassGold vs PKP_ExtTrim_LimestoneTrim at (300.41, -77.549, 5.34/5.42) [West crest brass accent]; (4) 2 PKP_ExtTrim_CeilingWhite vs PKP_ExtTrim_LimestoneTrim at (300.57, -79.11/-77.88, 3.033) [entry porch soffit]; (5) 1 PKP_ExtTrim_DarkTrim vs PKP_IntWall_Plaster at (317.235, -76.597, 1.306) [East rear door frame]; (6) 1 PKP_IntTrim_DarkWood vs PKP_IntTrim_Oak at (306.257, -67.792, 3.667) [0.0556 m2]; (7) 2 PKP_IntTrim_DarkWood vs PKP_IntFurn_Oak at (307.64, -87.08, 6.747) & (307.46, -67.88, 6.747). Also set visible_transmission=False alongside visible_camera=False & visible_glossy=False on all 35 area lights.",
    ]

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
        "native_interior_illumination": True,
    }

    acceptance_threshold = 10.0
    accepted = (
        ext_score >= acceptance_threshold
        and int_score >= acceptance_threshold
        and all(gates.values())
    )

    result = {
        "building_id": BUILDING_ID,
        "revision": "r02",
        "asset_path": ASSET_REL,
        "asset_sha256": geom["asset_sha256"],
        "reviewer": "verifier-1",
        "reviewed_at": datetime.now(timezone.utc).isoformat(),
        "score": overall_score,
        "exterior_score": ext_score,
        "interior_score": int_score,
        "max_score": 10,
        "criteria": {
            "exterior": exterior_criteria,
            "interior": interior_criteria,
        },
        "exterior_criteria": exterior_criteria,
        "interior_criteria": interior_criteria,
        "evidence": {
            "dossier": f"research/second_pass/buildings/{BUILDING_ID}/README.md",
            "inspected_sources": [
                f"audit/{BUILDING_ID}/second_pass/sources/chapter_house_front_2019.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/recruitment_wide_view_2023.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/esri_aerial_z19_330_n_grant.jpg",
            ],
            "geometry_inspection": f"audit/{BUILDING_ID}/second_pass/review_r02/geometry_inspection.json",
            "sha256_match_builder": True,
            "object_count": geom["object_count"],
            "mesh_count": geom["mesh_count"],
            "light_count": geom["light_count"],
            "visible_lights_count": len(geom["visible_lights"]),
            "leaked_objects": geom["leaked_objects"],
            "true_2d_diff_mat_coplanar_total": geom["true_2d_diff_mat_coplanar_total"],
            "blocked_glazing_count": geom["blocked_glazing_count"],
        },
        "reviewed_views": reviewed_views,
        "findings": findings,
        "uncertainties": [],
        "gates": gates,
        "acceptance_threshold": acceptance_threshold,
        "threshold_approval": None,
        "accepted": accepted,
    }

    out_path = REVIEW_DIR / "result.json"
    out_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out_path}: exterior={ext_score}/10.0, interior={int_score}/10.0, overall={overall_score}/10.0, accepted={accepted}")


if __name__ == "__main__":
    evaluate()
