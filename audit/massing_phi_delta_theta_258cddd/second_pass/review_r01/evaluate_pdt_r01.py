"""Independent second-pass visual & geometric evaluator for Phi Delta Theta (PDT) revision r01."""
import json
from datetime import datetime, timezone
from pathlib import Path

REVIEW_DIR = Path(__file__).resolve().parent
BUILDING_ID = "massing_phi_delta_theta_258cddd"
ASSET_REL = f"modular/buildings/{BUILDING_ID}.blend"


def evaluate():
    geom = json.loads((REVIEW_DIR / "geometry_inspection.json").read_text(encoding="utf-8"))
    assert geom["collection_found"] is True
    assert geom["leaked_objects"] == []
    assert geom["unpacked_external_images"] == []
    assert geom["external_libraries"] == []
    assert geom["true_2d_diff_mat_coplanar_total"] == 0
    assert geom["blocked_glazing_count"] == 0

    exterior_criteria = {
        "windows_and_openings": {
            "score": 2.9,
            "max": 3.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/sources/phi_delta_state_street_front_2017.jpg",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_match_V1_north.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_portico_closeup.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_west_tower.png",
            ],
            "deductions": [
                "-0.10: 3F exterior shutters on West wing & South facade read as flat unlouvered dark slabs (ext_west_tower.png, ext_south_rear.png)."
            ],
            "notes": "0/183 blocked glass panes; accurate classical fenestration across North main house, 2-bay portico flanking windows, 3F attic windows, 4-bay West Addition Wing, NW stair tower vertical slot, and East/South elevations.",
        },
        "signature_architecture": {
            "score": 2.45,
            "max": 2.5,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/sources/phi_delta_state_street_front_2017.jpg",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_portico_closeup.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_west_tower.png",
            ],
            "deductions": [
                "-0.05: Minor stepped flashing wedge protruding left of West chimney on South roof junction (ext_south_rear.png)."
            ],
            "notes": "Iconic 4 fluted white classical columns, PHI DELTA THETA frieze, royal-blue double doors w/ spoked semicircular fanlight, cantilevered 2F Juliet balcony, 3F portico balustrade, red-brick pediment w/ raking dentils & circular louvered oculus, stepped white end-gable parapet coping w/ finials, twin brick chimneys, and 3-story brick NW stair tower w/ vertical 3D Φ Δ Θ.",
        },
        "proportions_wings_roof_silhouette": {
            "score": 1.9,
            "max": 2.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/sources/esri_full_roof_z20.png",
                f"audit/{BUILDING_ID}/second_pass/sources/gis_footprint_imagery_overlay.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_roof_ortho.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_south_rear.png",
            ],
            "deductions": [
                "-0.10: Small dark triangular flashing/valley wedge protrudes immediately left of the West brick chimney on the South slope junction (ext_south_rear.png), and F3 NW stair tower upper enclosure exhibits missing/open corner walls in cutaway_f3.png."
            ],
            "notes": "Exact GIS FID 796 identity world bounds (43.59x26.62x15.41 m); crisp main cross-gable + West wing + 2-story rear service wing + 1-story rear porch silhouette matching Esri aerial A1.",
        },
        "material_color_trim_depth": {
            "score": 1.2,
            "max": 1.5,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/sources/phi_delta_state_street_front_2017.jpg",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_match_V1_north.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_west_tower.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_south_rear.png",
            ],
            "deductions": [
                "-0.30: Sunlit slate roof slopes wash out into smooth flat pale-tan/beige matte paper at oblique/eye-level viewing angles (ext_match_V1_north.png, ext_west_tower.png, ext_south_rear.png) instead of retaining rich dark charcoal-slate color & horizontal shingle-course contrast matching V1."
            ],
            "notes": "Crisp 3D triplanar red-brown running-bond brick and white horizontal clapboard siding across all elevations.",
        },
        "whole_building_consistency": {
            "score": 0.95,
            "max": 1.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/review_r01/geometry_inspection.json",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/ext_roof_ortho.png",
            ],
            "deductions": [
                "-0.05: Oblique roof sheen mismatch vs top-down roof render and minor South chimney-valley flashing wedge."
            ],
            "notes": "0 true-2D SAT diff-mat coplanar overlaps, 0/183 blocked glass panes, 0 leaked objects, 3 self-contained packed PNG textures, 0 external links.",
        },
    }

    interior_criteria = {
        "spatial_layout_floor_heights_window_alignment": {
            "score": 2.25,
            "max": 3.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_f1_chapter_room.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_f1_grand_stair.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_f2_corridor_stair.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/cutaway_f3.png",
            ],
            "deductions": [
                "-0.40: Giant floating dark-charcoal slab/box intrudes straight through the North wall of the Formal Chapter Room, blocking ~80% of the left window (int_f1_chapter_room.png).",
                "-0.35: 2F stairwell opening overlooking the Grand Staircase lacks a safety guardrail (int_f1_grand_stair.png), F3 Grand Stairwell shaft appears as an unguarded open black void in cutaway_f3.png, and NW Stair Tower F3 walls appear incomplete in cutaway_f3.png.",
            ],
            "notes": "Comprehensive 3-story chapter house layout with Foyer, Great Room, Library, Dining Hall, Kitchen, Chapter Room, Rec Lounge, 32 student suites, 4 bathrooms, and F2 quiet study.",
        },
        "architectural_structure_walls_corridors_stairs_ceilings_doors": {
            "score": 1.65,
            "max": 2.5,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_f1_grand_stair.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_f2_corridor_stair.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_f3_portico_suite.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_f2_student_suite.png",
            ],
            "deductions": [
                "-0.45: Grand Oak Staircase handrails are broken disconnected T-shaped crosses stacked on individual vertical balusters ('T T T T T') rather than continuous sloped oak handrails (int_f1_grand_stair.png, int_f2_corridor_stair.png), and the underside of the upper stair flight is a raw blocky stepped sawtooth.",
                "-0.40: F2/F3 corridors have unframed raw wall cutouts for dorm doorways with zero oak casings or doors (int_f2_corridor_stair.png), and F2/F3 student suites & F1 Kitchen lack baseboards, ceiling trim, and physical ceiling light fixtures.",
            ],
            "notes": "Clean interior plaster walls with zero raw exterior brick bleed, attractive coffered oak beams in Great Room, and authentic dark oak wainscot + crimson upper walls in Dining Hall.",
        },
        "signature_interior_spaces_furnishings_fixtures": {
            "score": 1.35,
            "max": 2.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_f2_marble_bath.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_f1_commercial_kitchen.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_f1_great_room.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_f1_foyer_armstrong.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_f3_portico_suite.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/int_f1_rec_billiards.png",
            ],
            "deductions": [
                "-0.25: F2 Marble Bathroom sinks are flat solid white plates sitting on top of a blank featureless white box vanity with zero recessed basins, drains, doors, or toe-kick, and a stretched-marble partition blocks ~45% of the frame (int_f2_marble_bath.png); F1 Commercial Kitchen sink is a flat black plate on a blank box w/ 90-degree stick faucet, range lacks cast-iron grates/knobs/oven doors, and bowl is coarse-faceted (int_f1_commercial_kitchen.png).",
                "-0.40: Blocky wooden-crate sofas w/ foam-brick cushions in Great Room (int_f1_great_room.png); barren sparsely furnished F2/F3 student suites (missing rugs, wardrobes/dressers, desk lamps, wall art, ceiling luminaires; rigid plank blankets & rectangular brick pillows); primitive cone+cylinder contents in Neil Armstrong vitrine (int_f1_foyer_armstrong.png); faceted octagonal dining plates & cylindrical pool balls without pocket cutouts/cues.",
            ],
            "notes": "Strong thematic chapter-house spaces including Neil Armstrong memorial vitrine & plaque, crisp packed composite portraits & Phi Delta Theta banner, stocked library bookcases, and 1910 Scroll Dining Hall.",
        },
        "interior_materials_lighting_realism": {
            "score": 1.35,
            "max": 1.5,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/review_r01/geometry_inspection.json",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_f2_marble_bath.png",
                f"audit/{BUILDING_ID}/second_pass/review_r01/renders/int_f1_great_room.png",
            ],
            "deductions": [
                "-0.15: All 38 native Cycles area lights have visible_glossy=True (should be False on camera/glossy/transmission); marble texture stretches vertically on bath partition; flat untextured solid orange/blue rugs lack woven fabric detail."
            ],
            "notes": "Bright, even 100%-native interior illumination across all 3 levels with warm hardwood plank flooring and crisp packed signage textures.",
        },
        "whole_interior_completeness_walkthrough_consistency": {
            "score": 0.85,
            "max": 1.0,
            "citations": [
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/cutaway_f1.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/cutaway_f2.png",
                f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/cutaway_f3.png",
            ],
            "deductions": [
                "-0.15: Chapter Room North-wall intruding box, broken T-post stair handrails, missing F2/F3 stairwell guardrails, and unframed corridor doors."
            ],
            "notes": "0 true-2D diff-mat coplanar overlaps, 0 blocked windows, complete 3-floor walkthrough layout.",
        },
    }

    ext_score = round(sum(c["score"] for c in exterior_criteria.values()), 4)
    int_score = round(sum(c["score"] for c in interior_criteria.values()), 4)
    overall_score = round(min(ext_score, int_score), 4)

    reviewed_views = [
        f"audit/{BUILDING_ID}/second_pass/review_r01/renders/{fn}"
        for fn in [
            "ext_match_V1_north.png",
            "ext_portico_closeup.png",
            "ext_west_tower.png",
            "ext_south_rear.png",
            "ext_roof_ortho.png",
            "int_f1_foyer_armstrong.png",
            "int_f1_great_room.png",
            "int_f1_dining_hall.png",
            "int_f1_commercial_kitchen.png",
            "int_f2_marble_bath.png",
            "int_f3_portico_suite.png",
        ]
    ] + [
        f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_matched/{fn}"
        for fn in ["match_east_marsteller.png"]
    ] + [
        f"audit/{BUILDING_ID}/second_pass/revision_r01/renders_interior/{fn}"
        for fn in [
            "int_f1_grand_stair.png",
            "int_f1_library.png",
            "int_f1_chapter_room.png",
            "int_f1_rec_billiards.png",
            "int_f2_student_suite.png",
            "int_f2_corridor_stair.png",
            "cutaway_f1.png",
            "cutaway_f2.png",
            "cutaway_f3.png",
        ]
    ]

    findings = [
        "EXT-1 [Oblique Charcoal-Slate Roof Albedo/Roughness & South Valley Wedge]: Deepen the charcoal-slate roof shingle albedo/bump and eliminate grazing sheen so sunlit oblique slopes (ext_match_V1_north.png, ext_west_tower.png, ext_south_rear.png) read as crisp dark charcoal-slate shingles matching phi_delta_state_street_front_2017.jpg rather than smooth pale-tan paper; remove the small dark triangular flashing wedge protruding left of the West brick chimney on the South slope junction (ext_south_rear.png), and add louvered/paneled relief to the flat 3F shutters.",
        "INT-1 [Broken T-Post Stair Handrails & Unguarded F2/F3 Stairwells]: Replace the disconnected horizontal 'T'-cross handrail segments on the Grand Oak Staircase (int_f1_grand_stair.png, int_f2_corridor_stair.png) with continuous sloped oak handrails & stringers + smooth sloped drywall/oak soffit underneath the upper flight; add continuous oak guardrails around the F2 and F3 Grand Stairwell openings (fixing the open black void in cutaway_f3.png) and close/finish the NW Stair Tower F3 landing walls.",
        "INT-2 [Remove Giant Intruding Box in Formal Chapter Room]: Eliminate the massive floating dark-charcoal slab/box protruding through the North wall of the Formal Chapter Room and blocking ~80% of the left window (int_f1_chapter_room.png).",
        "INT-3 [Set visible_glossy=False on All 38 Native Lights]: Set visible_camera=False, visible_glossy=False, visible_transmission=False on all 38 native Cycles area lights (geometry_inspection.json flagged 38/38 with visible_glossy=True).",
        "INT-4 [F2 Marble Bathroom & F1 Commercial Kitchen Fixtures]: In int_f2_marble_bath.png, carve real recessed porcelain sink basins w/ chrome drains & curved gooseneck faucets (currently flat raised white plates), add vanity cabinet doors/pulls/toe-kick, fix vertical marble stretching on the stall partition, and move the bath camera clear of the foreground partition; in int_f1_commercial_kitchen.png, replace the flat black plate sink w/ a true recessed stainless double-basin sink + gooseneck sprayer, add cast-iron burner grates, control knobs & stainless oven doors to the range, smooth-shade cookware, and add a commercial refrigerator, upper shelving & cove baseboards.",
        "INT-5 [Corridor Doors/Trim, Upper-Floor Suite Furnishing & F1 Furniture Sculpting]: Add oak door casings, paneled oak doors & continuous baseboards along F2/F3 corridors (int_f2_corridor_stair.png); add physical ceiling luminaires, baseboards, area rugs, wardrobes/dressers, desk lamps, wall art, rounded pillows & folded bedding in F2/F3 student suites (int_f2_student_suite.png, int_f3_portico_suite.png); replace blocky wooden-crate Great Room sofas w/ sculpted upholstered leather/fabric sofas & glowing hearth fire + woven patterned rugs (int_f1_great_room.png); detail the Neil Armstrong vitrine Saturn V model & Apollo plaque stand (int_f1_foyer_armstrong.png); smooth octagonal dining plates w/ silverware/goblets (int_f1_dining_hall.png); and upgrade Rec Room pool table w/ spherical racked balls, pocket cutouts, cue sticks & wall cue rack (int_f1_rec_billiards.png).",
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
        "native_interior_illumination": False,
    }

    acceptance_threshold = 10.0
    accepted = (
        ext_score >= acceptance_threshold
        and int_score >= acceptance_threshold
        and all(gates.values())
    )

    result = {
        "building_id": BUILDING_ID,
        "revision": "r01",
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
            "dossier": "research/second_pass/buildings/massing_phi_delta_theta_258cddd/README.md",
            "source_index": f"audit/{BUILDING_ID}/second_pass/sources/source_index.json",
            "inspected_sources": [
                f"audit/{BUILDING_ID}/second_pass/sources/phi_delta_state_street_front_2017.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/scroll_1910_chapter_house_upright.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/esri_full_roof_z20.png",
                f"audit/{BUILDING_ID}/second_pass/sources/gis_footprint_imagery_overlay.png",
            ],
            "geometry_inspection": f"audit/{BUILDING_ID}/second_pass/review_r01/geometry_inspection.json",
            "sha256_match_builder": True,
            "object_count": geom["object_count"],
            "mesh_count": geom["mesh_count"],
            "light_count": geom["light_count"],
            "visible_lights_count": len(geom["visible_lights"]),
            "leaked_objects": geom["leaked_objects"],
            "packed_images": geom["packed_images"],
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
