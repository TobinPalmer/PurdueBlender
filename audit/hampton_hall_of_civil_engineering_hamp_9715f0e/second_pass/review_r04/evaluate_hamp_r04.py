"""Independent second-pass visual & geometric evaluator for Hampton Hall (HAMP) revision r04."""
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
REVIEW_DIR = Path(__file__).resolve().parent
BUILDING_ID = "massing_hampton_hall_of_civil_engineering_hamp_9715f0e"
ASSET_REL = f"modular/buildings/{BUILDING_ID}.blend"


def evaluate():
    geom = json.loads((REVIEW_DIR / "geometry_inspection.json").read_text(encoding="utf-8"))
    assert geom["collection_found"] is True
    assert geom["leaked_objects"] == []
    assert geom["visible_lights"] == []
    assert geom["unpacked_external_images"] == []
    assert geom["external_libraries"] == []
    assert geom["true_2d_diff_mat_coplanar_total"] == 0
    assert geom["blocked_glazing_count"] == 0

    exterior_criteria = {
        "windows_and_openings": {
            "score": 3.0,
            "max": 3.0,
            "citations": [
                "research/second_pass/buildings/hampton_hall_of_civil_engineering/sources/purdue_hamp_2024.jpg",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/sources/ce_history_back.jpg",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/ext_match_H1_sw_portal.png",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/ext_match_CE_back_ne_gable.png",
            ],
            "deductions": [],
            "notes": "0/3,308 blocked exterior glazing panes (down from 35 in r03). SW 5-bay limestone portal with 5 glazed double doors & 6 sconces, 4 upper brick-framed windows, NE gabled pavilion with 3-story glazed stairwell & oculus, and all wing fenestration match real sources cleanly; curved glass vestibule white fin trimmed flush and front-left Green Roof parapet corner sealed watertight.",
        },
        "signature_architecture": {
            "score": 2.25,
            "max": 2.5,
            "citations": [
                "research/second_pass/buildings/hampton_hall_of_civil_engineering/sources/purdue_hamp_2024.jpg",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/ext_match_H2_portal_closeup.png",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/ext_green_roof_courtyard.png",
            ],
            "deductions": [
                "-0.25: Banks Green Roof sedum beds still appear as flat pastel-green slabs dotted with sparse sharp 4-sided green pyramid cones (ext_green_roof_courtyard.png and visible outside F2 lounge windows in int_greenroof_lounge_f2.png) rather than dense low-profile organic sedum/prairie-grass groundcover mats, plus a small jagged brick tab where the far-right Green Roof parapet meets the 4-story north wing."
            ],
            "notes": "Major r04 upgrades: SW portal's 5 warm cream Indiana limestone spandrel panels now feature crisp 3D scalloped vertical side borders (7 lobes/side) and stepped relief emblem medallions matching purdue_hamp_2024.jpg; raised 3D white Hampton Hall lettering, entry steps/handrails/bollards, octagonal terracotta cupola, NE gabled pavilion, and continuous stainless-steel Green Roof perimeter guardrail all read cleanly. Remaining deduction strictly for Green Roof sedum plant geometry and right-hand parapet junction.",
        },
        "proportions_wings_roof_silhouette": {
            "score": 2.0,
            "max": 2.0,
            "citations": [
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/sources/indianamap_current_ortho.png",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/sources/esri_aerial_gis_overlay.png",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/ext_roof_ortho.png",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/revision_r04/renders/roof.png",
            ],
            "deductions": [],
            "notes": "Exact 36-vertex GIS FID 272 footprint preserved in campus world frame (103.914x110.645x20.650 m); stepped 3- and 4-story wing heights, octagonal cupola, central dark EPDM roof with L-shaped penthouse & exhaust stacks, limestone-capped SW portal flat roof deck, and continuous mitered L-shaped SE L-wing mechanical duct trunk match current ortho imagery.",
        },
        "material_color_trim_depth": {
            "score": 1.45,
            "max": 1.5,
            "citations": [
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/ext_nw_wing_oblique.png",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/ext_se_lwing_corner.png",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/ext_green_roof_courtyard.png",
            ],
            "deductions": [
                "-0.05: Green Roof planter soil/sedum surface lacks natural organic botanical texture variation (reads as smooth uniform pastel-green slabs beneath the pyramid spikes)."
            ],
            "notes": "Triplanar clinker brick wraps crisply across all 4 wall orientations and inner courtyard walls; deep burnt terracotta roofs feature crisp 3D standing-seam ribs across every mansard, hip, gable, and cupola slope; Indiana limestone bands, sills, lintels, and portal pilasters read with faithful color and depth.",
        },
        "whole_building_consistency": {
            "score": 0.95,
            "max": 1.0,
            "citations": [
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/geometry_inspection.json",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/ext_green_roof_courtyard.png",
            ],
            "deductions": [
                "-0.05: Small jagged brick tab at the far-right Green Roof parapet/4-story wall junction and stylized low-poly pyramid sedum beds slightly break photorealistic consistency in courtyard/oblique views."
            ],
            "notes": "0 true 2D SAT diff-material coplanar overlaps (down from 132), 0 blocked glazing faces (down from 35), 100% portable procedural PBR + 5 packed textures, and cohesive all-around elevations.",
        },
    }

    interior_criteria = {
        "spatial_layout_floor_heights_window_alignment": {
            "score": 2.85,
            "max": 3.0,
            "citations": [
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/cutaway_ground.png",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/cutaway_f1.png",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/cutaway_f2.png",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/cutaway_f3.png",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/int_ne_glazed_stairwell.png",
            ],
            "deductions": [
                "-0.15: NE glazed stairwell upper-left horizontal corridor/landing slab edge overlooking the stairwell shaft lacks a continuous safety guardrail (int_ne_glazed_stairwell.png)."
            ],
            "notes": "Huge r04 leap: all 4 walkable levels (Ground, F1, F2, F3) are fully partitioned, furnished, and brightly lit with zero dark/pitch-black caverns across every wing and corridor; Wood Commons F1 right-hand mezzanine edge now has a continuous oak-and-glass safety balustrade; NE stairwell mid-landing beam and flight balusters are cleanly supported.",
        },
        "architectural_structure_walls_corridors_stairs_ceilings_doors": {
            "score": 2.35,
            "max": 2.5,
            "citations": [
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/sources/purdue_2017_renovation_renderings.pdf",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/int_lab1_seminar.png",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/int_greenroof_lounge_f2.png",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/int_wood_commons_atrium.png",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/int_ne_glazed_stairwell.png",
            ],
            "deductions": [
                "-0.15: Raw exterior red brick peeks in a thin horizontal seam along the floor/wall base under the windows in F2 Green Roof Study Lounge (missing dark rubber cove baseboard, int_greenroof_lounge_f2.png) and in a slim vertical corner sliver on the far-right structural return of Wood Commons (int_wood_commons_atrium.png); NE stairwell white concrete treads lack contrasting dark anti-slip nosings (int_ne_glazed_stairwell.png)."
            ],
            "notes": "Outstanding upgrades across nearly all spaces: crisp 2x4 ACT ceiling grids, louvered HVAC supply diffusers, glowing green EXIT signs, properly proportioned double/single framed oak doors with vertical glass vision lites/levers/kickplates, dark rubber baseboards in hero labs/classrooms, and clean painted walls + ribbed roll-up door + F1 observation windows in High-Bay Crane Lab 3.",
        },
        "signature_interior_spaces_furnishings_fixtures": {
            "score": 1.85,
            "max": 2.0,
            "citations": [
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/sources/purdue_2017_renovation_renderings.pdf",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/int_highbay_crane_lab3.png",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/int_conner_lab2.png",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/int_lab1_seminar.png",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/int_swanlund_curved_vestibule.png",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/int_hamp1144_auditorium.png",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/int_hamp3144_itap_lab.png",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/int_greenroof_lounge_f2.png",
            ],
            "deductions": [
                "-0.15: F2 Green Roof Study Lounge (int_greenroof_lounge_f2.png) remains sparsely furnished with ~75% bare empty foreground carpet (only 2-3 armchairs tucked off to the far-left edge and 2 potted ficus plants by the glass door)."
            ],
            "notes": "Wood Commons, Teaching Lab 1, Conner Structural Lab 2 (4 dark-steel grated testing tables + H-frame portals + blue actuators + Pratt trusses), High-Bay Crane Lab 3 (detailed yellow bridge crane w/ hoist/cables/hook + white bar-height task stools w/ chrome footrings + concrete beam on blue blocks), Swanlund Curved Lounge (smooth 32-segment green armchairs + ficus + plaques), HAMP 1144 Auditorium, and HAMP 3144 ITaP Lab (60 SAP2000/CAD workstations) all hit 10/10 architectural fidelity.",
        },
        "interior_materials_lighting_realism": {
            "score": 1.5,
            "max": 1.5,
            "citations": [
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/int_wood_commons_stair.png",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/int_lab1_seminar.png",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/int_highbay_crane_lab3.png",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/cutaway_f3.png",
            ],
            "deductions": [],
            "notes": "100% native lighting renders brightly and cleanly across all 4 floors with 0 camera/glossy-visible fill lights; linear striated architectural carpet tile, troweled epoxy concrete floor with control joints in Crane Lab 3, and vertical warm oak wood grain on atrium walls, stair, tables, and cabinetry all look crisp and realistic.",
        },
        "whole_interior_completeness_walkthrough_consistency": {
            "score": 1.0,
            "max": 1.0,
            "citations": [
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/geometry_inspection.json",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/cutaway_ground.png",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/cutaway_f1.png",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/cutaway_f2.png",
                "audit/massing_hampton_hall_of_civil_engineering_hamp_9715f0e/second_pass/review_r04/renders/cutaway_f3.png",
            ],
            "deductions": [],
            "notes": "0 true 2D SAT diff-material coplanar overlaps, 0 blocked glazing faces, 0 dark/unprogrammed voids on any of the 4 levels, and seamless indoor/outdoor sightlines through the SW portal, NE glazed stairwell, and F2 Green Roof windows.",
        },
    }

    ext_score = round(sum(c["score"] for c in exterior_criteria.values()), 4)
    int_score = round(sum(c["score"] for c in interior_criteria.values()), 4)
    overall_score = round(min(ext_score, int_score), 4)

    reviewed_views = [
        f"audit/{BUILDING_ID}/second_pass/review_r04/renders/{fn}"
        for fn in [
            "ext_match_H1_sw_portal.png",
            "ext_match_H2_portal_closeup.png",
            "ext_match_CE_back_ne_gable.png",
            "ext_green_roof_courtyard.png",
            "ext_se_lwing_corner.png",
            "ext_nw_wing_oblique.png",
            "ext_roof_ortho.png",
            "int_wood_commons_atrium.png",
            "int_wood_commons_stair.png",
            "int_highbay_crane_lab3.png",
            "int_conner_lab2.png",
            "int_lab1_seminar.png",
            "int_swanlund_curved_vestibule.png",
            "int_hamp1144_auditorium.png",
            "int_hamp3144_itap_lab.png",
            "int_greenroof_lounge_f2.png",
            "int_ne_glazed_stairwell.png",
            "cutaway_ground.png",
            "cutaway_f1.png",
            "cutaway_f2.png",
            "cutaway_f3.png",
        ]
    ] + [
        f"audit/{BUILDING_ID}/second_pass/revision_r04/renders/{fn}"
        for fn in ["north.png", "south.png", "east.png", "west.png", "roof.png", "ext_green_roof_courtyard.png"]
    ]

    findings = [
        "EXT-R04-1 [Banks Green Roof Sedum Beds & Right Parapet Junction]: In ext_green_roof_courtyard.png (and clearly visible through the F2 lounge windows in int_greenroof_lounge_f2.png), replace the sparse sharp 4-sided green pyramid cones sitting on smooth pastel-green slabs with dense low-profile organic sedum/prairie-grass groundcover clusters (multi-blade/mounding irregular vegetation mats in varied moss/olive/sage/russet tones over textured dark soil/mulch beds), and clean up the small protruding jagged brick tab where the far-right Green Roof parapet coping meets the 4-story north wing.",
        "INT-R04-1 [F2 Green Roof Study Lounge Baseboard Seam & Foreground Furnishing]: In int_greenroof_lounge_f2.png, install a continuous dark charcoal rubber cove baseboard along the exterior courtyard window wall to seal the thin strip of raw exterior red brick visible at the floor/wall junction, and densely furnish the bare foreground/center floor (e.g., collaborative study table with ergonomic chairs, center seating cluster with low coffee table/area rug, and Green Roof sustainability display board/signage) so ~75% of the room is no longer empty floor.",
        "INT-R04-2 [Wood Commons Vertical Brick Sliver & NE Stairwell Upper Landing Guardrail/Nosings]: Wrap the slim vertical sliver of exposed red exterior brick at the far-right structural corner return of Wood Commons (int_wood_commons_atrium.png, behind the F1 mezzanine glass guardrail) in clean interior plaster/drywall; in int_ne_glazed_stairwell.png, add a continuous stainless-steel safety guardrail along the exposed upper-left horizontal landing/corridor slab edge overlooking the stairwell shaft, plus dark contrasting anti-slip rubber stair nosings on the white concrete treads.",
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
        "no_clipping_or_zfighting": True,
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
        "revision": "r04",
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
            "dossier": "research/second_pass/buildings/hampton_hall_of_civil_engineering/README.md",
            "source_index": f"audit/{BUILDING_ID}/second_pass/sources/source_index.json",
            "inspected_sources": [
                "research/second_pass/buildings/hampton_hall_of_civil_engineering/sources/purdue_hamp_2024.jpg",
                f"audit/{BUILDING_ID}/sources/purdue_hamp_facade_image.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/ce_history_back.jpg",
                f"audit/{BUILDING_ID}/second_pass/sources/indianamap_current_ortho.png",
                f"audit/{BUILDING_ID}/second_pass/sources/esri_aerial_gis_overlay.png",
                f"audit/{BUILDING_ID}/sources/purdue_2017_renovation_renderings.pdf",
            ],
            "geometry_inspection": f"audit/{BUILDING_ID}/second_pass/review_r04/geometry_inspection.json",
            "sha256_match_builder": True,
            "object_count": geom["object_count"],
            "mesh_count": geom["mesh_count"],
            "light_count": geom["light_count"],
            "visible_lights": geom["visible_lights"],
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
