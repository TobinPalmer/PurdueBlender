#!/usr/bin/env python3
"""Independent second-pass visual + technical evaluator for R184 UPOF revision_r03."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
BUILDING_ID = "massing_utility_plant_office_facility_e219ef5"
REVISION = "revision_r03"
ASSET_REL = f"modular/buildings/{BUILDING_ID}.blend"
ASSET_PATH = ROOT / ASSET_REL
REVIEW_DIR = ROOT / "audit" / BUILDING_ID / "second_pass" / "review_r03"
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
            "awarded": 2.8,
            "citations": [
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/x03_east_elev.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/x04_west_elev.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/x05_south_elev.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/x06_north_elev.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/i02_vestibule_planters_f05.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/sources/README.md",
            ],
            "deductions": [
                "-0.2: Exact ground-level window rhythm/counts remain photo-unverified due to absence of lawfully obtainable street-level photos (aerial/GIS/BEP-backed reconstruction)."
            ],
        },
        "signature_architecture": {
            "max_points": 2.5,
            "awarded": 2.2,
            "citations": [
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/x09_east_sign_ramp.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/x11_west_service_close.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/revision_r03/renders_exterior/ext_closeup_west_louver.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/revision_r03/renders_exterior/ext_closeup_south_louver.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/revision_r03/renders_exterior/ext_closeup_south_meter.png",
            ],
            "deductions": [
                "-0.15: F2 West and South wall louvers use bright silver Ext_Metal_Rib backing showing through the dark-bronze slats instead of a dark recessed plenum box.",
                "-0.10: South electric meter conduit crosses through the dark-bronze F2 belt band and dead-ends into blank F2 siding with no LB penetration body or weatherhead.",
                "-0.05: Orphaned ~5 cm vertical cladding rib stubs protrude directly beneath both West and South door wall-pack light housings.",
            ],
        },
        "proportions_roof_silhouette": {
            "max_points": 2.0,
            "awarded": 2.0,
            "citations": [
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/sources/esri_closeup_clean.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/sources/esri_osm_exact_overlay.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/x07_aerial_ne.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/x08_roof_rtu_close.png",
            ],
            "deductions": [],
        },
        "materials_color_depth": {
            "max_points": 1.5,
            "awarded": 1.4,
            "citations": [
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/x01_hero_se.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/x02_hero_nw.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/inspection_report.json",
            ],
            "deductions": [
                "-0.1: Bright silver louver backplate material mismatch (Ext_Metal_Rib) and unverified ground-level cladding hue."
            ],
        },
        "whole_building_consistency": {
            "max_points": 1.0,
            "awarded": 1.0,
            "citations": [
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/x01_hero_se.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/x02_hero_nw.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/x07_aerial_ne.png",
            ],
            "deductions": [],
        },
    }

    interior_criteria = {
        "layout_circulation_floorplan": {
            "max_points": 2.0,
            "awarded": 1.8,
            "citations": [
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/i01_vestibule_display_f01.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/c01_f2_cutaway_iso.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/revision_r03/renders_interior/int_16_f1_corridor.png",
            ],
            "deductions": [
                "-0.2: Full-height 14.2 cm wide x 14 cm deep vertical partition gap/slot with broken baseboard at the F1 reception north wall T-junction (u=[12.799, 12.941], v=[13.201, 13.341])."
            ],
        },
        "furnishings_fixtures_equipment": {
            "max_points": 2.0,
            "awarded": 1.7,
            "citations": [
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/i05_mens_urinals_closeup.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/i07_breakroom_f06.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/i03_reception_lounge_f02.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/i08_f2_scada_wall.png",
            ],
            "deductions": [
                "-0.2: Men's urinals remain crude open cylindrical buckets + cones on flat boards with flush pipes running across the front face into the open rim, and wall-hung privacy divider lacks mounting brackets.",
                "-0.1: Rolling 5-star office task chairs placed around breakroom cafe tables instead of cafe/dining chairs.",
            ],
        },
        "materials_lighting_trim_signage": {
            "max_points": 2.0,
            "awarded": 2.0,
            "citations": [
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/i01_vestibule_display_f01.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/i06_room102_soundbar_chairs.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/i08_f2_scada_wall.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/inspection_report.json",
            ],
            "deductions": [],
        },
        "zero_clipping_floating_errors": {
            "max_points": 2.0,
            "awarded": 1.2,
            "citations": [
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/i04_f1_hydration_closeup.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/i09_f2_corridor_art_hydration.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/i06_room102_soundbar_chairs.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/deep_audit.py",
            ],
            "deductions": [
                "-0.5: F1 (u=7.795..8.100, v=9.71..10.19) and F2 (u=7.795..8.100, v=21.36..21.84) corridor hydration stations are split into 3 completely floating horizontal pieces (3 cm gap above cabinet, 8 cm gap below bottle-filler head, 4.1-7.1 cm off wall with no backplate, 2 cm floating sensor bar).",
                "-0.3: Additional floating interior components verified by deep_audit.py: restroom ADA grab bars (4.3-7.7 cm off wall, no flanges), Men's paper towel dispenser (4.7 cm off wall), Women's stall #1 open door (4.3 cm from pilaster, no hinges), Room 102 soundbar (4.1 cm off north wall), and F2 Plan Archive plotter catch-basket sling (11.0 cm from plotter frame).",
            ],
        },
        "cutaway_room_polish": {
            "max_points": 2.0,
            "awarded": 1.9,
            "citations": [
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/c01_f2_cutaway_iso.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/revision_r03/renders_interior/int_17_stair_midlanding.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/revision_r03/renders_interior/int_19_f1_east_offices.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/revision_r03/renders_interior/int_07_deputy_office_10007.png",
            ],
            "deductions": [
                "-0.1: Builder's int_17_stair_midlanding.png renders solid black and int_19_f1_east_offices.png shows stairwell instead of east offices; bright salmon-pink carpet in Deputy/Director offices clashes mildly with institutional utility palette."
            ],
        },
    }

    exterior_score = round(sum(c["awarded"] for c in criteria.values()), 2)
    interior_score = round(sum(c["awarded"] for c in interior_criteria.values()), 2)
    overall_score = round((exterior_score + interior_score) / 2.0, 2)

    findings = [
        {
            "id": "F01",
            "severity": "major",
            "scope": "interior",
            "category": "floating_geometry",
            "location": "F1 Corridor West Wall (u=7.795..8.100, v=9.710..10.190, z=0.890..1.420) & F2 Corridor West Wall (u=7.795..8.100, v=21.360..21.840, z=4.740..5.270)",
            "summary": "Both F1 and F2 corridor hydration stations / bottle-fillers are broken into 3 disconnected floating horizontal components: a 3.0 cm air gap separates the lower chiller cabinet from the basin tray (which floats 7.1 cm off the wall at u=7.779), an 8.0 cm air gap separates the tray from the bottle-filler head (floating 4.1 cm off the wall with no vertical backplate/alcove), and the sensor bar floats 2.0 cm in front of the head.",
            "evidence": [
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/i04_f1_hydration_closeup.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/i09_f2_corridor_art_hydration.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/revision_r03/renders_interior/int_28_f1_door_plates.png",
            ],
            "fix": "Connect the lower cabinet, basin tray, recessed bottle-filler alcove backplate, upper dispenser head, and sensor bar into a single continuous wall-mounted stainless-steel unit flush against u=7.779 with zero air gaps.",
        },
        {
            "id": "F02",
            "severity": "moderate",
            "scope": "interior",
            "category": "floating_geometry",
            "location": "SW F1 Restrooms, Room 102 North Wall (u=13.9..15.3, v=6.52..6.60), and F2 Plan Archive (u=6.75..7.13, v=6.68..7.72)",
            "summary": "Multiple interior hardware elements float detached from their host walls/frames: Women's & Men's ADA grab bars float 4.3-7.7 cm off walls with no mounting flanges; Men's paper towel dispenser (u=4.148..4.262, v=3.95..4.30) floats 4.7 cm off the wall; Women's stall #1 open door (u=2.299..3.181, v=0.77..1.39) floats 4.3 cm from the pilaster with no hinges; Room 102 soundbar floats 4.1 cm off the north wall; F2 Plan Archive plotter catch-basket sling floats 11.0 cm away from the plotter legs/frame.",
            "evidence": [
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/deep_audit.py",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/i06_room102_soundbar_chairs.png",
            ],
            "fix": "Add wall-mounting standoffs/flanges to all ADA grab bars, mount the Men's towel dispenser and Room 102 soundbar flush to their walls, add hinge brackets attaching Women's stall #1 door to its pilaster, and connect the F2 plotter catch-basket sling to its side support arms.",
        },
        {
            "id": "F03",
            "severity": "moderate",
            "scope": "interior",
            "category": "architectural_enclosure",
            "location": "F1 Reception / Corridor North Partition T-Junction (u=[12.799, 12.941], v=[13.201, 13.341], z=[0.200, 3.300])",
            "summary": "The east-west drywall partition stops at u=12.799 and resumes at u=12.941 while the perpendicular stairwell partition ends at v=13.341, leaving a full-height 14.2 cm wide x 14 cm deep open vertical recess/slot with broken baseboard directly visible in reception and corridor views.",
            "evidence": [
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/i01_vestibule_display_f01.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/revision_r03/renders_interior/int_16_f1_corridor.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/revision_r03/renders_interior/int_20_lobby_display_wall.png",
            ],
            "fix": "Close the T-junction cleanly by extending the drywall partition continuously across u=[12.799, 12.941] at v=[13.201, 13.341] (or extending the stairwell wall south to v=13.201) and run the baseboard continuously across the junction.",
        },
        {
            "id": "F04",
            "severity": "moderate",
            "scope": "interior",
            "category": "fixtures_realism",
            "location": "F1 SW Men's Restroom Urinals (u=4.12..4.60, v=1.0..2.8) & F1 Breakroom Cafe Tables",
            "summary": "Men's urinals read as open cylindrical buckets + bottom cones attached to a flat rectangular board and circular disc, with the chrome flushometer pipe dropping straight down across the front face into the open rim; the cantilevered privacy screen lacks wall brackets. In Breakroom 104, rolling 5-star office task chairs are used around the round cafe tables instead of cafe/dining chairs.",
            "evidence": [
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/i05_mens_urinals_closeup.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/i07_breakroom_f06.png",
            ],
            "fix": "Sculpt a realistic wall-hung vitreous china urinal with integrated hooded back/rim and top-spud flushometer inlet (pipe entering the top spud, not crossing the open front), add 2 stainless mounting brackets to the privacy screen, and swap Breakroom cafe seating to clean 4-leg cafe chairs.",
        },
        {
            "id": "F05",
            "severity": "moderate",
            "scope": "exterior",
            "category": "facade_detail",
            "location": "West F2 Louver (u=0.065..0.154, v=4.40..5.10, z=5.10..6.30), South F2 Louver (u=7.05..7.56, v=0.065..0.161, z=5.20..6.20), and West/South Door Wall-Packs",
            "summary": "Both F2 wall louvers have backing plates assigned bright silver Ext_Metal_Rib (with vertical ribs meeting the blades) so bright silver cladding shines directly through the dark-bronze horizontal slats instead of a dark recessed intake plenum. Additionally, vertical cladding ribs continue through both the West and South door wall-pack fixtures leaving orphaned ~5 cm rib stubs below each light.",
            "evidence": [
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/revision_r03/renders_exterior/ext_closeup_west_louver.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/revision_r03/renders_exterior/ext_closeup_south_louver.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/x11_west_service_close.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/revision_r03/renders_exterior/ext_closeup_south_door.png",
            ],
            "fix": "Assign a dark matte plenum/shadow-box material behind both F2 louvers (suppressing cladding ribs inside louver bounds) and terminate the vertical rib cleanly above each wall-pack light so no orphaned stub protrudes beneath the fixture.",
        },
        {
            "id": "F06",
            "severity": "minor",
            "scope": "exterior",
            "category": "facade_detail",
            "location": "South Facade Electric Meter & Conduit (u=9.8..10.9, v=0.08..0.15, z=0.0..4.9)",
            "summary": "The vertical electrical conduit rising from the F1 South electric meter cuts across the dark-bronze F2 horizontal belt band and dead-ends into blank F2 metal siding with no LB penetration body, junction box, or weatherhead.",
            "evidence": [
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/revision_r03/renders_exterior/ext_elev_south.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/revision_r03/renders_exterior/ext_closeup_south_meter.png",
            ],
            "fix": "Terminate the meter conduit neatly into an LB wall-penetration body below the F2 belt band (e.g., z~2.8-3.4 m) or route cleanly into the disconnect enclosure with no dangling mid-wall dead-end on Floor 2.",
        },
        {
            "id": "F07",
            "severity": "minor",
            "scope": "interior",
            "category": "presentation_and_finish",
            "location": "Builder r03 render cameras (int_17, int_19) & NE Executive Offices (100.07, F2 Director)",
            "summary": "Builder's int_17_stair_midlanding.png renders solid black (camera occluded) and int_19_f1_east_offices.png shows the stairwell rather than east offices. In NE executive offices (100.07 & F2 Director), the saturated salmon-pink carpet slightly clashes with the institutional Purdue utility palette.",
            "evidence": [
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/revision_r03/renders_interior/int_17_stair_midlanding.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/revision_r03/renders_interior/int_19_f1_east_offices.png",
                "audit/massing_utility_plant_office_facility_e219ef5/second_pass/review_r03/renders/c01_f2_cutaway_iso.png",
            ],
            "fix": "Reposition the r04 render cameras for stair mid-landing and east offices so none are occluded/mislabeled, and tone executive office carpet to a grounded institutional charcoal, slate-blue, or warm taupe/burgundy wool.",
        },
    ]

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
        "zero_floating_geometry": False,
        "adequate_exterior_reference_coverage": False,
        "no_unresolved_material_discrepancies": False,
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
        "review_id": "review_r03",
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
        "r02_findings_resolution": {
            "F01_mirrored_vestibule_display": "RESOLVED (0 mirrored panels across all image-textured faces; verified in i01, i03, i06, i08)",
            "F02_blocky_chairs_and_urinals": "PARTIALLY RESOLVED (lounge & task chairs substantially upgraded; Men's urinals still bucket-on-board with exposed front pipe and unbracketed divider -> r03 F04)",
            "F03_clipart_wall_art_and_books": "RESOLVED (5 custom utility/Purdue wall art prints + varied multi-height/color books)",
            "F04_uniform_interior_finishes": "RESOLVED (distinct flooring/wainscot/plates per zone: porcelain lobby, wood LVT + teal wainscot corridors, blue carpet Room 102, terracotta breakroom, sage F2 studio, slate office)",
            "F05_east_pavilion_planter_glazing": "RESOLVED (0/171 glazing panes blocked within 0.45 m; verified in i02)",
            "F06_breakroom_exterior_limestone_indoors": "RESOLVED (0 exposed exterior materials indoors; verified in i07)",
            "F07_plain_facade_detail": "PARTIALLY RESOLVED WITH MINOR REGRESSIONS (added louvers, meter/disconnect, Knox box, wall-packs, junction box; louvers have silver rib backing, wall-packs have orphaned rib stubs, south conduit dead-ends on F2 -> r03 F05, F06)",
            "F08_ground_level_photo_references": "UNRESOLVED EXTERNAL LIMITATION (honestly disclosed in sources/README.md and independently confirmed via web search: no public/openly licensed ground-level photos of 419 S. Grant St. exist; Street View cannot be harvested)",
        },
        "evidence": {
            "inspection_report": f"audit/{BUILDING_ID}/second_pass/review_r03/inspection_report.json",
            "sources_dir": f"audit/{BUILDING_ID}/second_pass/sources/",
            "research_dossier": f"research/second_pass/buildings/{BUILDING_ID}/README.md",
            "independent_renders_dir": f"audit/{BUILDING_ID}/second_pass/review_r03/renders/",
            "builder_renders_dir": f"audit/{BUILDING_ID}/second_pass/revision_r03/",
            "technical_summary": {
                "blender_version": insp["blender_version"],
                "packed_images_count": insp["packed_images_count"],
                "unpacked_images_count": len(insp["unpacked_images"]),
                "light_count": insp["light_count"],
                "bounds_world_m": insp["bounds_world_m"],
                "bounds_delta_m": insp["bounds_delta_m"],
                "sat_overlaps": insp["sat_overlaps"],
                "ext_glazing_panes_checked": insp["ext_glazing_panes_checked"],
                "blocked_exterior_glazing_count": insp["blocked_exterior_glazing_count"],
                "mirrored_panels_checked": insp["mirrored_panels_checked"],
                "mirrored_panels_suspects_count": insp["mirrored_panels_suspects_count"],
                "exposed_exterior_materials_indoors_count": insp["exposed_exterior_materials_indoors_count"],
                "pbr_summary": insp["pbr_summary"],
            },
        },
        "reviewed_views": [
            "Independent exterior probes (11 views): x01_hero_se, x02_hero_nw, x03_east_elev, x04_west_elev, x05_south_elev, x06_north_elev, x07_aerial_ne, x08_roof_rtu_close, x09_east_sign_ramp, x10_south_service_close, x11_west_service_close",
            "Independent interior & cutaway probes (10 views): i01_vestibule_display_f01, i02_vestibule_planters_f05, i03_reception_lounge_f02, i04_f1_hydration_closeup, i05_mens_urinals_closeup, i06_room102_soundbar_chairs, i07_breakroom_f06, i08_f2_scada_wall, i09_f2_corridor_art_hydration, c01_f2_cutaway_iso",
            "Builder revision_r03 renders (all 22 exterior + 31 interior/cutaway views inspected, ignoring '* 2.png' duplicates)",
            "Reference sources: esri_closeup_clean.png, esri_osm_exact_overlay.png, esri_context_z18.png, sources/README.md, research dossier README.md",
        ],
        "findings": findings,
        "uncertainties": [
            "No lawfully downloadable ground-level photographs of UPOF (419 S. Grant St.) exist in public/open repositories (Purdue pages, Wikimedia Commons, Flickr); facade window spacing, cladding shade, and interior finishes remain evidence-informed architectural reconstructions anchored to Esri z19 aerials, Purdue GIS FID 296, OSM Way 301832277, and the Purdue OEP Building Emergency Plan. Coordinator/user decision needed on whether aerial+GIS+BEP constitutes sufficient exterior coverage for 10.0/10.0 once F01-F07 are fixed.",
            "Interior program matches Purdue OEP BEP (Room 102, Deputy Office 100.07, SW restrooms, 2 stories, no elevator, F2 BAS/Utility Engineering), while detailed room dimensions and finishes are plausible reconstructions.",
        ],
        "gates": gates,
    }

    RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {RESULT_PATH}: ext={exterior_score}/10, int={interior_score}/10, overall={overall_score}/10, accepted={accepted}")
    return result


if __name__ == "__main__":
    evaluate()
