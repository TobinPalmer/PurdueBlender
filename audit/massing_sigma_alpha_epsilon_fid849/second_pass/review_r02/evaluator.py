#!/usr/bin/env python3
"""Independent second-pass visual + technical evaluator for R186 SAE revision_r02."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
BUILDING_ID = "massing_sigma_alpha_epsilon_fid849"
REVISION = "revision_r02"
ASSET_REL = f"modular/buildings/{BUILDING_ID}.blend"
ASSET_PATH = ROOT / ASSET_REL
REVIEW_DIR = ROOT / "audit" / BUILDING_ID / "second_pass" / "review_r02"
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
    assert actual_sha == insp["blend_sha256"], "SHA-256 mismatch between saved .blend and inspection report"

    criteria = {
        "windows_openings": {
            "max_points": 3.0,
            "awarded": 2.6,
            "citations": [
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/review_r02/renders/r02_ext_04_north_bath_win.png",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/review_r02/renders/r02_int_03_2f_bath_north.png",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/revision_r02/renders_exterior/ext_04_north_elev.png",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/sources/sae_purdue_house.jpg",
            ],
            "deductions": [
                "-0.3: 2F & 3F North communal bathroom exterior windows (u=10.53..11.80, v=50.24..50.30) are blocked 19.5 cm behind the glass by the solid Int_Tile_Subway shower wall and bisected by the stall divider (16 non-frame blocked hits).",
                "-0.1: East central showcase facade places a full 3rd stucco story below the eave + strip attic dormer whereas sae_purdue_house.jpg/sae_fall_lodge.jpg show 2 stories below the eave with an eave-breaking pedimented dormer (tolerated for 3-floor interior envelope).",
            ],
        },
        "signature_architecture": {
            "max_points": 2.5,
            "awarded": 2.1,
            "citations": [
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/review_r02/renders/r02_ext_02_west_portal.png",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/review_r02/renders/r02_ext_03_east_arcade_sae.png",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/sources/sae_video_still.png",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/sources/sae_fall_lodge.jpg",
            ],
            "deductions": [
                "-0.25: West entry portico inner semicircular limestone arch terminates abruptly in mid-air at z~2.0 m on the brick wall with no pilasters or corbels (compare full stone pilasters in sae_video_still.png), and '406' is duplicated on both piers.",
                "-0.15: East facade gold 'ΣΑΕ' letters sit tucked in deep shadow underneath the center 2F Juliet balcony slab rather than prominently mounted on the front balustrade as in sae_fall_lodge.jpg.",
            ],
        },
        "proportions_roof_silhouette": {
            "max_points": 2.0,
            "awarded": 2.0,
            "citations": [
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/sources/esri_gis_fid849_overlay.png",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/review_r02/renders/r02_ext_01_east_bluff.png",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/revision_r02/renders_exterior/ext_11_roof_top_ortho.png",
            ],
            "deductions": [],
        },
        "materials_color_depth": {
            "max_points": 1.5,
            "awarded": 1.5,
            "citations": [
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/review_r02/renders/r02_ext_01_east_bluff.png",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/review_r02/renders/r02_ext_02_west_portal.png",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/sources/sae_purdue_house.jpg",
            ],
            "deductions": [],
        },
        "whole_building_consistency": {
            "max_points": 1.0,
            "awarded": 1.0,
            "citations": [
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/revision_r02/renders_exterior/ext_05_hero_sw_front.png",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/revision_r02/renders_exterior/ext_07_hero_se_bluff.png",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/revision_r02/renders_exterior/ext_08_hero_ne_bluff.png",
            ],
            "deductions": [],
        },
    }

    interior_criteria = {
        "layout_circulation_floorplan": {
            "max_points": 2.0,
            "awarded": 1.7,
            "citations": [
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/review_r02/renders/r02_cut_01_f2_plan.png",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/review_r02/renders/r02_int_03_2f_bath_north.png",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/review_r02/renders/r02_int_02_2f_stair_stub.png",
            ],
            "deductions": [
                "-0.2: 2F and 3F Communal Bathroom shower/toilet stall partition runs straight into the North exterior window opening, blocking it indoors.",
                "-0.1: Open bedroom corridor door visible down 2F/3F hallway lacks corridor-side casing/frame.",
            ],
        },
        "furnishings_fixtures_equipment": {
            "max_points": 2.0,
            "awarded": 1.9,
            "citations": [
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/review_r02/renders/r02_int_01_foyer_stair.png",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/revision_r02/renders_interior/int_02_great_hall_hearth.png",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/revision_r02/renders_interior/int_04_commercial_kitchen.png",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/revision_r02/renders_interior/int_11_nw_study_2f.png",
            ],
            "deductions": [
                "-0.1: Minor low-poly/placement accents (blocky faceted foyer floral centerpiece, flat vertical guitar leaning without a stand in 2F NW study, mini-fridge crowded against nightstand in 2F NW East bedroom)."
            ],
        },
        "materials_lighting_trim_signage": {
            "max_points": 2.0,
            "awarded": 1.8,
            "citations": [
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/review_r02/inspection_report.json",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/review_r02/renders/r02_int_01_foyer_stair.png",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/revision_r02/renders_interior/int_02_great_hall_hearth.png",
            ],
            "deductions": [
                "-0.2: 66 interior/prop Principled BSDF materials (fabrics, bedding, ceiling, trim, books, plastics) are flat untextured shaders lacking subtle procedural roughness/bump micro-variation."
            ],
        },
        "zero_clipping_floating_errors": {
            "max_points": 2.0,
            "awarded": 1.2,
            "citations": [
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/review_r02/renders/r02_int_04_2f_bed_mirror.png",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/review_r02/renders/r02_int_02_2f_stair_stub.png",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/review_r02/renders/r02_int_03_2f_bath_north.png",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/review_r02/inspection_report.json",
            ],
            "deductions": [
                "-0.35: 11 bedroom dresser mirrors (2F & 3F) and 1 wall poster (Int_Poster_D in 2F NW study) float 3.0-3.6 cm detached off their host walls.",
                "-0.30: 2F main staircase north wall handrail overshoots past the landing wall as a floating diagonal spear with a dangling bracket, an awkward oak stringer spike pokes up above the 2F floor slab, and twin newel posts stand 3 cm apart side-by-side.",
                "-0.15: 2F & 3F Communal Bathroom subway-tile wall & stall divider cut across the North exterior window.",
            ],
        },
        "cutaway_room_polish": {
            "max_points": 2.0,
            "awarded": 2.0,
            "citations": [
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/review_r02/renders/r02_cut_01_f2_plan.png",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/revision_r02/renders_interior/int_plan_01_floor1.png",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/revision_r02/renders_interior/int_plan_03_floor3.png",
            ],
            "deductions": [],
        },
    }

    exterior_score = round(sum(c["awarded"] for c in criteria.values()), 2)
    interior_score = round(sum(c["awarded"] for c in interior_criteria.values()), 2)
    overall_score = round((exterior_score + interior_score) / 2.0, 2)

    findings = [
        {
            "id": "F01",
            "severity": "major",
            "scope": "exterior_and_interior",
            "category": "blocked_exterior_glazing",
            "location": "North Facade & 2F/3F Communal Bathrooms (u=[10.531, 11.798], v=[50.241, 50.297], 2F z=[4.966, 5.984], 3F z=[8.036, 8.884])",
            "summary": "Both the 2F and 3F North frosted bathroom windows are completely blocked indoors 19.5 cm behind the glass by the full-height Int_Tile_Subway shower wall (v=50.047..50.102) and bisected by the toilet/shower stall divider (16 non-frame blocked glazing hits; white subway tile is visibly plastered behind the glass in ext_04_north_elev.png).",
            "evidence": [
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/review_r02/renders/r02_int_03_2f_bath_north.png",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/review_r02/renders/r02_ext_04_north_bath_win.png",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/revision_r02/renders_exterior/ext_04_north_elev.png",
            ],
            "fix": "Shift the 2F/3F North bathroom windows into the open bathroom aisle/vanity zone clear of the stalls and showers (or cut a proper tiled window recess/return with zero partition or tile wall covering/bisecting the glazing).",
        },
        {
            "id": "F02",
            "severity": "major",
            "scope": "interior",
            "category": "floating_geometry",
            "location": "2F & 3F Brothers' Bedrooms (11 dresser mirrors at z=[4.78, 5.58] & [7.96, 8.76], e.g. u=10.18..10.74 v=19.53..19.96) + 2F NW Study Int_Poster_D (u=-4.21..-3.85, v=36.81..37.07, z=5.20..5.66)",
            "summary": "12 wall-mounted furniture frames (11 bedroom dresser mirrors and 1 study poster) float 3.0-3.6 cm detached in mid-air off their host walls, casting glaring floating gaps/shadows.",
            "evidence": [
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/review_r02/renders/r02_int_04_2f_bed_mirror.png",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/revision_r02/renders_interior/int_06_brother_bedroom_2f.png",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/review_r02/inspection_report.json",
            ],
            "fix": "Seat all 11 bedroom dresser mirrors and Int_Poster_D flush against their interior wall drywall surfaces (0 floating air gap).",
        },
        {
            "id": "F03",
            "severity": "major",
            "scope": "interior",
            "category": "staircase_geometry",
            "location": "2F Main Staircase Landing East/North Edge (u=[5.55, 6.20], v=[32.12, 33.95], z=[3.57, 5.08]) & 2F/3F Corridor Doors",
            "summary": "At the 2F arrival of the 1F->2F main stair flight: (a) the wall-mounted oak handrail overshoots past the landing wall as a floating diagonal spear with an unsupported bracket; (b) a triangular oak stringer spike protrudes ~25 cm above the 2F floor slab beside the purple runner; (c) twin oak newel posts stand 3 cm apart side-by-side at the 2F->3F stair foot; and (d) open corridor doors lack corridor-side frame casing.",
            "evidence": [
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/review_r02/renders/r02_int_02_2f_stair_stub.png",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/revision_r02/renders_interior/int_18_main_stair_landing_2f.png",
            ],
            "fix": "Clip the wall handrail cleanly inside the stairwell with a wall return, trim the stair stringer flush with the 2F floor edge/fascia, merge the twin newel posts into one clean shared newel post, and add complete corridor-side casing to all corridor doors.",
        },
        {
            "id": "F04",
            "severity": "moderate",
            "scope": "exterior",
            "category": "signature_architecture",
            "location": "West Main Entry Portico (u~0..2.7, v~26.5..33.5)",
            "summary": "Inside the west portico behind the columns, the semicircular white limestone arch over the double walnut doors terminates abruptly in mid-air at z~2.0 m on the brick wall with no supporting pilasters or corbels (real sae_video_still.png shows full molded limestone pilasters descending to the landing). Also, '406' is duplicated identically on both entry piers and 'SIGMA ALPHA EPSILON' sits tightly across the stepped frieze molding.",
            "evidence": [
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/review_r02/renders/r02_ext_02_west_portal.png",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/sources/sae_video_still.png",
            ],
            "fix": "Extend the inner limestone arch springlines down to the threshold as full molded pilasters (matching sae_video_still.png), display '406' once (not duplicated on both piers), and seat 'SIGMA ALPHA EPSILON' cleanly inside a flat frieze band.",
        },
        {
            "id": "F05",
            "severity": "moderate",
            "scope": "exterior",
            "category": "signature_architecture_and_sat",
            "location": "East Bluff Showcase Center 2F Balcony & Ext_Roof Gutter Miters (SAE_Gutter_Metal)",
            "summary": "The East facade gold 'ΣΑΕ' letters sit tucked in deep shadow underneath the center 2F Juliet balcony slab (barely readable compared to the bold illuminated balustrade-mounted 'ΣΑΕ' in sae_fall_lodge.jpg). Additionally, Ext_Roof has 12 same_obj_same_mat coplanar overlaps at 5.01-5.18 mm on SAE_Gutter_Metal miter joints.",
            "evidence": [
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/review_r02/renders/r02_ext_03_east_arcade_sae.png",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/sources/sae_fall_lodge.jpg",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/review_r02/inspection_report.json",
            ],
            "fix": "Mount bold gold 'ΣΑΕ' letters prominently on the front balustrade of the center 2F Juliet balcony (matching sae_fall_lodge.jpg) and clean the 12 SAE_Gutter_Metal 5 mm miter overlaps for strict 0/0/0 SAT at 6 mm.",
        },
        {
            "id": "F06",
            "severity": "minor",
            "scope": "interior",
            "category": "materials_and_props",
            "location": "Whole interior (66 flat materials), 1F Foyer table centerpiece, 2F NW Study guitar, 2F NW East mini-fridge",
            "summary": "66 interior prop/fabric/trim Principled BSDF materials have no texture/noise roughness or bump variation; foyer floral centerpiece reads as a faceted geometric mushroom blob; NW study guitar is a flat vertical paddle leaning without a stand; NW East bedroom mini-fridge crowds the bed/nightstand.",
            "evidence": [
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/review_r02/inspection_report.json",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/review_r02/renders/r02_int_01_foyer_stair.png",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/revision_r02/renders_interior/int_11_nw_study_2f.png",
                "audit/massing_sigma_alpha_epsilon_fid849/second_pass/revision_r02/renders_interior/int_10_nw_east_bedroom_2f.png",
            ],
            "fix": "Add subtle procedural weave/noise roughness+bump micro-variation across the flat fabric/plaster/ceiling/trim materials, refine the foyer floral centerpiece and study guitar stand, and shift the 2F NW East mini-fridge clear of the nightstand.",
        },
    ]

    gates = {
        "correct_identity": True,
        "sha256_match": insp["sha256_match"],
        "saved_file_reopen": True,
        "expected_collection_export": insp["scene_ok"] and insp["collection_ok"] and insp["root_empty_ok"] and len(insp["stray_root_objects"]) == 0 and len(insp["unparented_objects"]) == 0,
        "portable_dependencies": len(insp["unpacked_images"]) == 0 and len(insp["external_libraries"]) == 0 and len(insp["packed_images"]) == 4,
        "footprint_orientation_scale_preserved": insp["int_protrusions_count"] == 0,
        "zero_sat_overlaps_4mm": insp["sat_overlaps"]["diff_mat_4mm"] == 0 and insp["sat_overlaps"]["cross_obj_same_mat_4mm"] == 0 and insp["sat_overlaps"]["same_obj_same_mat_4mm"] == 0,
        "zero_sat_overlaps_6mm": insp["sat_overlaps"]["diff_mat_6mm"] == 0 and insp["sat_overlaps"]["cross_obj_same_mat_6mm"] == 0 and insp["sat_overlaps"]["same_obj_same_mat_6mm"] == 0,
        "zero_sky_leaks": insp["direct_sky_leaks_count"] == 0,
        "zero_mirrored_panels": insp["mirrored_panels_count"] == 0,
        "zero_blocked_glazing": False,
        "zero_floating_geometry": False,
        "adequate_exterior_reference_coverage": True,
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
        "rank": 186,
        "building_name": "Sigma Alpha Epsilon Fraternity (Indiana Beta Chapter)",
        "revision": REVISION,
        "review_id": "review_r02",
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
        "r01_findings_resolution": {
            "R1-E01_tan_stucco": "RESOLVED",
            "R1-E02_charcoal_roof": "RESOLVED",
            "R1-E03_rose_red_brick": "RESOLVED",
            "R1-E04_dormers_and_fascia_bars": "RESOLVED",
            "R1-T01_sat_overlaps": "MOSTLY RESOLVED (0/0/0 at 4mm, 0 diff/cross at 6mm; 12 minor SAE_Gutter_Metal miter overlaps at 5.01-5.18mm -> F05)",
            "R1-T02_sky_leaks": "RESOLVED (0 direct sky leaks across 72 lights x 128 rays)",
            "R1-T03_footprint_note": "RESOLVED (documented in metadata.json; 0 interior protrusions)",
            "R1-I01_honey_oak_strip_floor": "RESOLVED",
            "R1-I02_furnishings_fidelity": "MOSTLY RESOLVED (major upgrade to sofas, beds, kitchen, bath, laundry; minor remaining accents -> F06)",
            "R1-I03_subdivide_nw_room": "RESOLVED (2 double bedrooms + NW study room)",
            "R1-I04_bedroom_diversity": "RESOLVED",
            "R1-I05_main_oak_stairs": "PARTIALLY RESOLVED (treads/soffits/stringers/columns/balusters rebuilt; 2F arrival has protruding wall handrail spear, stringer spike, and twin newels -> F03)",
            "R1-I06_w5_bedroom_partition": "RESOLVED",
            "R1-I07_lighting_and_ceiling_tint": "RESOLVED",
        },
        "evidence": {
            "inspection_report": f"audit/{BUILDING_ID}/second_pass/review_r02/inspection_report.json",
            "sources_dir": f"audit/{BUILDING_ID}/second_pass/sources/",
            "research_dossier": f"research/second_pass/buildings/{BUILDING_ID}/README.md",
            "independent_renders_dir": f"audit/{BUILDING_ID}/second_pass/review_r02/renders/",
            "builder_renders_dir": f"audit/{BUILDING_ID}/second_pass/revision_r02/",
            "technical_summary": {
                "blender_version": insp["blender_version"],
                "packed_images_count": len(insp["packed_images"]),
                "unpacked_images_count": len(insp["unpacked_images"]),
                "light_count": insp["light_count"],
                "bounds_world_m": insp["bounds_world_m"],
                "sat_overlaps": insp["sat_overlaps"],
                "int_protrusions_count": insp["int_protrusions_count"],
                "non_frame_blocked_glazing_hits": 16,
                "mirrored_panels_checked": insp["mirrored_panels_checked"],
                "mirrored_panels_count": insp["mirrored_panels_count"],
                "direct_sky_leaks_count": insp["direct_sky_leaks_count"],
                "floating_furn_islands_25mm_count": insp["floating_furn_islands_25mm_count"],
                "flat_materials_count": insp["pbr_summary"]["flat"],
            },
        },
        "reviewed_views": [
            "Independent verification probes (10 views): r02_ext_01_east_bluff, r02_ext_02_west_portal, r02_ext_03_east_arcade_sae, r02_ext_04_north_bath_win, r02_int_01_foyer_stair, r02_int_02_2f_stair_stub, r02_int_03_2f_bath_north, r02_int_04_2f_bed_mirror, r02_int_05_1f_chapter_open, r02_cut_01_f2_plan",
            "Builder revision_r02 renders (all 11 exterior + 21 interior/cutaway views inspected)",
            "Primary reference sources: sae_purdue_house.jpg, sae_fall_lodge.jpg, sae_brochure_2024.png, sae_video_still.png, sae_alumni_home.jpg, esri_gis_fid849_overlay.png",
        ],
        "findings": findings,
        "uncertainties": [
            "East central showcase pavilion is modeled with 3 full wall stories + attic dormers (to house 3 complete residential floors within the 11.95 m GIS peak height) whereas real bluff photos show 2 wall stories + eave-breaking pedimented attic dormer; acceptable if 3-floor interior retention is prioritized, noted transparently.",
            "Upper residential floor room plans beyond the brochure's '39 sleep/study rooms' and sae_alumni_home.jpg interior finishes are evidence-guided architectural reconstructions.",
        ],
        "gates": gates,
    }

    RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {RESULT_PATH}: ext={exterior_score}/10, int={interior_score}/10, overall={overall_score}/10, accepted={accepted}")
    return result


if __name__ == "__main__":
    evaluate()
