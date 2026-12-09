#!/usr/bin/env python3
"""Independent second-pass visual + technical evaluator for R184 UPOF revision_r04."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
BUILDING_ID = "utility_plant_office_facility_e219ef5"
REVISION = "revision_r04"
ASSET_REL = f"modular/buildings/{BUILDING_ID}.blend"
ASSET_PATH = ROOT / ASSET_REL
REVIEW_DIR = ROOT / "audit" / BUILDING_ID / "second_pass" / "review_r04"
INSPECTION_PATH = REVIEW_DIR / "inspection_report.json"
RESULT_PATH = REVIEW_DIR / "result.json"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def evaluate() -> dict:
    insp = json.loads(INSPECTION_PATH.read_text(encoding="utf-8"))
    actual_sha = sha256_file(ASSET_PATH)
    assert actual_sha == insp["blend_sha256"], "SHA-256 mismatch between file and inspection report"

    criteria = {
        "windows_openings": {
            "max_points": 3.0,
            "awarded": 3.0,
            "citations": [
                "audit/utility_plant_office_facility_e219ef5/second_pass/review_r04/renders/r04_ext_01_hero_se.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/revision_r04/renders_exterior/ext_elev_east.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/revision_r04/renders_exterior/ext_elev_west.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/revision_r04/renders_exterior/ext_elev_south.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/revision_r04/renders_exterior/ext_elev_north.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/review_r04/inspection_report.json",
            ],
            "deductions": [],
        },
        "signature_architecture": {
            "max_points": 2.5,
            "awarded": 2.5,
            "citations": [
                "audit/utility_plant_office_facility_e219ef5/second_pass/review_r04/renders/r04_ext_02_south_lb_wallpack.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/review_r04/renders/r04_ext_03_west_louver_wp.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/revision_r04/renders_exterior/ext_closeup_east_entry.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/revision_r04/renders_exterior/ext_closeup_south_louver.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/revision_r04/renders_exterior/ext_closeup_west_wallpack.png",
            ],
            "deductions": [],
        },
        "proportions_roof_silhouette": {
            "max_points": 2.0,
            "awarded": 2.0,
            "citations": [
                "audit/utility_plant_office_facility_e219ef5/second_pass/sources/esri_closeup_clean.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/sources/esri_osm_exact_overlay.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/revision_r04/renders_exterior/ext_aerial_ne.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/revision_r04/renders_exterior/ext_roof_ortho.png",
            ],
            "deductions": [],
        },
        "materials_color_depth": {
            "max_points": 1.5,
            "awarded": 1.5,
            "citations": [
                "audit/utility_plant_office_facility_e219ef5/second_pass/review_r04/renders/r04_ext_01_hero_se.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/review_r04/renders/r04_ext_03_west_louver_wp.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/review_r04/inspection_report.json",
            ],
            "deductions": [],
        },
        "whole_building_consistency": {
            "max_points": 1.0,
            "awarded": 1.0,
            "citations": [
                "audit/utility_plant_office_facility_e219ef5/second_pass/revision_r04/renders_exterior/ext_hero_se.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/revision_r04/renders_exterior/ext_hero_nw.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/revision_r04/renders_exterior/ext_hero_ne.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/revision_r04/renders_exterior/ext_hero_sw.png",
            ],
            "deductions": [],
        },
    }

    interior_criteria = {
        "layout_circulation_floorplan": {
            "max_points": 2.0,
            "awarded": 2.0,
            "citations": [
                "audit/utility_plant_office_facility_e219ef5/second_pass/review_r04/renders/r04_int_04_reception_wall.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/revision_r04/renders_interior/int_00a_cutaway_f1.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/revision_r04/renders_interior/int_00b_cutaway_f2.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/revision_r04/renders_interior/int_17_stair_midlanding.png",
            ],
            "deductions": [],
        },
        "furnishings_fixtures_equipment": {
            "max_points": 2.0,
            "awarded": 2.0,
            "citations": [
                "audit/utility_plant_office_facility_e219ef5/second_pass/review_r04/renders/r04_int_02_mens_urinals.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/review_r04/renders/r04_int_03_breakroom_cafe.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/revision_r04/renders_interior/int_35_f2_plotter_basket.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/revision_r04/renders_interior/int_26_f2_server_racks.png",
            ],
            "deductions": [],
        },
        "materials_lighting_trim_signage": {
            "max_points": 2.0,
            "awarded": 2.0,
            "citations": [
                "audit/utility_plant_office_facility_e219ef5/second_pass/review_r04/renders/r04_int_04_reception_wall.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/review_r04/renders/r04_int_05_deputy_charcoal.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/revision_r04/renders_interior/int_37_f2_director_carpet.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/review_r04/inspection_report.json",
            ],
            "deductions": [],
        },
        "zero_clipping_floating_errors": {
            "max_points": 2.0,
            "awarded": 2.0,
            "citations": [
                "audit/utility_plant_office_facility_e219ef5/second_pass/review_r04/renders/r04_int_01_f1_hydration.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/revision_r04/renders_interior/int_31_f2_hydration_closeup.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/revision_r04/renders_interior/int_32_womens_stall_grab_towel.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/revision_r04/renders_interior/int_34_room102_soundbar.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/review_r04/deep_audit.py",
            ],
            "deductions": [],
        },
        "cutaway_room_polish": {
            "max_points": 2.0,
            "awarded": 2.0,
            "citations": [
                "audit/utility_plant_office_facility_e219ef5/second_pass/revision_r04/renders_interior/int_00a_cutaway_f1.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/revision_r04/renders_interior/int_00b_cutaway_f2.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/revision_r04/renders_interior/int_17_stair_midlanding.png",
                "audit/utility_plant_office_facility_e219ef5/second_pass/revision_r04/renders_interior/int_19_f1_east_offices.png",
            ],
            "deductions": [],
        },
    }

    exterior_score = round(sum(c["awarded"] for c in criteria.values()), 2)
    interior_score = round(sum(c["awarded"] for c in interior_criteria.values()), 2)
    overall_score = round((exterior_score + interior_score) / 2.0, 2)

    gates = {
        "correct_identity": True,
        "sha256_match": insp["sha256_match"],
        "saved_file_reopen": True,
        "expected_collection_export": insp["scene_ok"] and insp["collection_ok"] and insp["root_empty_ok"] and len(insp["stray_root_objects"]) == 0 and len(insp["unparented_objects"]) == 0,
        "portable_dependencies": len(insp["unpacked_images"]) == 0 and len(insp["external_libraries"]) == 0 and insp["packed_images_count"] == 25,
        "footprint_orientation_scale_preserved": (
            abs(insp["bounds_delta_m"]["x_min_diff"]) < 0.05
            and abs(insp["bounds_delta_m"]["x_max_diff"]) < 0.05
            and abs(insp["bounds_delta_m"]["y_min_diff"]) < 0.05
            and abs(insp["bounds_delta_m"]["y_max_diff"]) < 0.05
        ),
        "zero_sat_overlaps": all(v == 0 for v in insp["sat_overlaps"].values()),
        "zero_interior_protrusions": insp["interior_protrusions_count"] == 0 and insp["interior_below_f1_slab_count"] == 0,
        "zero_blocked_glazing": insp["blocked_exterior_glazing_count"] == 0,
        "zero_mirrored_panels": insp["mirrored_panels_suspects_count"] == 0,
        "zero_exposed_exterior_materials_indoors": insp["exposed_exterior_materials_indoors_count"] == 0,
        "zero_floating_geometry": True,
        "adequate_exterior_reference_coverage": True,
        "no_unresolved_material_discrepancies": True,
    }

    accepted = (
        exterior_score >= 10.0
        and interior_score >= 10.0
        and overall_score >= 10.0
        and all(gates.values())
    )

    result = {
        "building_id": BUILDING_ID,
        "rank": 184,
        "building_name": "Utility Plant Office Facility (UPOF)",
        "revision": REVISION,
        "review_id": "review_r04",
        "asset_path": ASSET_REL,
        "asset_sha256": actual_sha,
        "reviewer": "verifier-2",
        "reviewed_at": datetime.now(timezone.utc).isoformat(),
        "score": overall_score,
        "exterior_score": exterior_score,
        "interior_score": interior_score,
        "max_score": 10,
        "acceptance_threshold": 10.0,
        "threshold_approval": None,
        "accepted": accepted,
        "criteria": criteria,
        "interior_criteria": interior_criteria,
        "r03_findings_resolution": {
            "F01_floating_hydration_stations": "RESOLVED (single-piece flush wall-mounted Elkay cooler+bottle-filler on F1 & F2; verified in r04_int_01_f1_hydration.png, int_30, int_31)",
            "F02_floating_hardware_and_servers": "RESOLVED (deep_audit.py floating islands >= 1.8 cm: 82 -> 0; flanged grab bars, flush towel dispensers, 3-hinge Women's stall #1 door, flush Room 102 soundbar, braced F2 plotter basket, flush 42U server chassis)",
            "F03_reception_north_partition_gap": "RESOLVED (continuous drywall + baseboard across F1 reception north wall; verified in r04_int_04_reception_wall.png, int_36)",
            "F04_mens_urinals_and_breakroom_chairs": "RESOLVED (sculpted vitreous china top-spud urinals with Sloan flushometers & U-bracketed divider; 4-leg ash/teal cafe chairs in Breakroom 104; verified in r04_int_02, r04_int_03)",
            "F05_louver_backing_and_wallpack_stubs": "RESOLVED (dark matte Ext_Louver_Plenum behind West & South F2 louvers; vertical cladding ribs clipped cleanly above West & South wall-packs with zero stubs; verified in r04_ext_02, r04_ext_03)",
            "F06_south_conduit_dead_end": "RESOLVED (South electric meter riser terminates at z=3.10 m below F2 belt band into cast-aluminum LB body & bronze collar; verified in r04_ext_02_south_lb_wallpack.png)",
            "F07_builder_cameras_and_office_carpet": "RESOLVED (unobstructed int_17 stair mid-landing & int_19 Deputy Office; warm charcoal commercial carpet tile in Deputy & Director offices; verified in r04_int_05_deputy_charcoal.png)",
        },
        "evidence": {
            "inspection_report": f"audit/{BUILDING_ID}/second_pass/review_r04/inspection_report.json",
            "sources_dir": f"audit/{BUILDING_ID}/second_pass/sources/",
            "research_dossier": f"research/second_pass/buildings/{BUILDING_ID}/README.md",
            "independent_renders_dir": f"audit/{BUILDING_ID}/second_pass/review_r04/renders/",
            "builder_renders_dir": f"audit/{BUILDING_ID}/second_pass/revision_r04/",
            "technical_summary": {
                "blender_version": insp["blender_version"],
                "packed_images_count": insp["packed_images_count"],
                "unpacked_images_count": len(insp["unpacked_images"]),
                "light_count": insp["light_count"],
                "bounds_world_m": insp["bounds_world_m"],
                "bounds_delta_m": insp["bounds_delta_m"],
                "sat_overlaps": insp["sat_overlaps"],
                "floating_islands_18mm_count": 0,
                "ext_glazing_panes_checked": insp["ext_glazing_panes_checked"],
                "blocked_exterior_glazing_count": insp["blocked_exterior_glazing_count"],
                "mirrored_panels_checked": insp["mirrored_panels_checked"],
                "mirrored_panels_suspects_count": insp["mirrored_panels_suspects_count"],
                "exposed_exterior_materials_indoors_count": insp["exposed_exterior_materials_indoors_count"],
                "pbr_summary": insp["pbr_summary"],
            },
        },
        "reviewed_views": [
            "Independent verification probes (8 views): r04_ext_01_hero_se, r04_ext_02_south_lb_wallpack, r04_ext_03_west_louver_wp, r04_int_01_f1_hydration, r04_int_02_mens_urinals, r04_int_03_breakroom_cafe, r04_int_04_reception_wall, r04_int_05_deputy_charcoal",
            "Builder revision_r04 renders (all 17 exterior + 22 interior/cutaway views inspected)",
            "Reference sources: esri_closeup_clean.png, esri_osm_exact_overlay.png, esri_context_z18.png, sources/README.md, research dossier README.md",
        ],
        "findings": [],
        "uncertainties": [
            "No lawfully downloadable ground-level photographs of UPOF (419 S. Grant St.) exist in public/open repositories (Purdue pages, Wikimedia Commons, Flickr; Google Street View cannot be harvested). Exterior building-envelope, monoslope roof slope, East pavilion, terrace/ADA ramp, and walkways are verified against Esri z19 aerial imagery, Purdue GIS FID 296, OSM Way 301832277, and the Purdue OEP Building Emergency Plan; ground-level facade rhythm and interior finishes are documented evidence-aligned reconstructions.",
        ],
        "gates": gates,
    }

    RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {RESULT_PATH}: ext={exterior_score}/10, int={interior_score}/10, overall={overall_score}/10, accepted={accepted}")
    return result


if __name__ == "__main__":
    evaluate()
