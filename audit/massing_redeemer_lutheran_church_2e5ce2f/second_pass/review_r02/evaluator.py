#!/usr/bin/env python3
"""Independent Second-Pass Visual Review Evaluator — R198 Redeemer Lutheran Church (review_r02)."""
import json
from datetime import datetime, timezone
from pathlib import Path

REVIEW_DIR = Path("/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/review_r02")
REPORT_PATH = REVIEW_DIR / "inspection_report.json"
RESULT_PATH = REVIEW_DIR / "result.json"

def main():
    report = json.loads(REPORT_PATH.read_text(encoding="utf-8"))

    criteria = {
        "windows_openings": {
            "score": 3.0,
            "max": 3.0,
            "notes": "All exterior openings match primary photos (redeemer_blog_DSC00622.jpg, esri_z20_building_zoom.png, redeemer_home_02_2018.jpg, redeemer_services_DSC03193.jpg): faceted SW/South gable stained-glass curtain walls (blue base transitioning to rust/orange/yellow/clear upper panes), dark bronze double doors with vertical pulls and transparent sidelights, 8 vertical stained-glass NE chancel side windows, stepped North Wing multi-bay ribbon windows, North parking canopy entry, East double entry, and SE Annex ribbon/service doors."
        },
        "signature_architecture": {
            "score": 2.5,
            "max": 2.5,
            "notes": "All R01-F03 exterior items resolved cleanly: stepped brick corner quoining on the iconic kite/A-frame SW prow, tapered silver flared cross on SW face, crisp brushed aluminum 'Redeemer / Lutheran / Church' three-line signage on South face, projecting white ridge beam flanked by framed triangular white louvered gable apex vents, cleanly clipped dark ridge cap (no overhanging tab), stepped concrete entry stoops at both SW and South entrances, manicured boxwood hedges in a curbed planter bed at the prow, 3 detailed louvered West HVAC condensers with top fan grilles on concrete pads, and SE Annex rooftop HVAC units."
        },
        "proportions_roof_silhouette": {
            "score": 2.0,
            "max": 2.0,
            "notes": "Exact OSM Way 473799725 footprint (33.3 m x 47.8 m, Z: -0.02..8.18 m), dramatic descending kite sanctuary roof ridge from SW prow to NE chancel apex, and accurate stepped flat-roof North Wing and SE Annex proportions matching Esri z20 and Google/Bing aerials."
        },
        "materials_color_depth": {
            "score": 1.5,
            "max": 1.5,
            "notes": "66 procedural/packed PBR materials with 0 flat 2-node shaders and 5 packed image textures; convincing brick coursing and mortar relief, anodized dark bronze framing, brushed satin aluminum, warm brown asphalt shingles, matte EPDM flat roofs, concrete stoops, and crisp stained-glass/liturgical artwork."
        },
        "whole_building_consistency": {
            "score": 1.0,
            "max": 1.0,
            "notes": "All elevations, aerial, and cutaway agree seamlessly; strict Scene/Collection/Root contract passing, 0 inverted closed shells (0/2893), 0 floating components (>18 mm), 0 diff_mat/cross_obj SAT overlaps (4 mm & 6 mm), 0 direct sky leaks, 0 missing/unpacked textures."
        },
    }

    interior_criteria = {
        "architectural_layout_circulation_floorplan": {
            "score": 2.0,
            "max": 2.0,
            "notes": "R01-F01 completely resolved: SW Choir/AV Balcony staircase relocated cleanly clear of all Sanctuary pew rows with grounded stringers, continuous treads, vertical balusters on both sides, newel posts, and handrail opening cleanly into the balcony. Narthex, Sanctuary, Choir Balcony, Fellowship Hall, Commercial Kitchen (with serving pass-through), Preschool, Pastor's Study, Men's & Women's ADA Restrooms, and SE Sacristy are accurately laid out and connected."
        },
        "furnishings_fixtures_equipment_realism": {
            "score": 2.0,
            "max": 2.0,
            "notes": "R01-F04, R01-F05, and R01-F06 furnishings all resolved: split double-door commercial stainless fridge with top compressor louvers, 6-burner commercial range with cast-iron grates/knobs/twin ovens/riser shelf, stainless baffle range hood with recessed lights, white subway tile backsplash, hollow recessed double stainless sink, shaker cabinets, stainless prep island with stockpot & cutting board; Sanctuary altar with purple Luther Rose paraments, open Bible, lance-leaf peace lilies, candlesticks, angled pulpit Bible with red & gold ribbons + gooseneck mic, chevron pews, 4 liturgical banners, TVs, keyboard, guitar; Pastor's Study bookshelf with colorful books, twin 4-drawer steel filing cabinets, framed liturgical art, desk/PC; Fellowship Hall buffet with coffee urns & whiteboard; Preschool play rug, labeled cubby bins, framed art; both ADA restrooms with ceramic tile, hollow sink vanities, framed mirrors & sconces, ADA stalls; SE Sacristy 4-door vestment cabinet."
        },
        "materials_lighting_trim_signage": {
            "score": 1.9,
            "max": 2.0,
            "notes": "Cased interior windows, baseboards, warm glulam A-frame ceiling, vertical-course brick chancel apse, and balanced lighting across every room (including both ADA restrooms and SE Sacristy). Minor -0.1 deduction for F02: ADA restroom baseboards stop ~30 cm short of the inside corner behind the stall (r02_int_10_ada_restroom.png), and tiny ~2 cm dark corner shadow notches appear at the Pastor's Study upper-left stepped-wall ceiling junction (r02_int_09_pastor_study.png) and Kitchen hood duct top-left (r02_int_06_kitchen.png)."
        },
        "zero_clipping_floating_errors": {
            "score": 1.9,
            "max": 2.0,
            "notes": "All R01 floating items fixed (4 -> 0 >18 mm), both direct sky leaks sealed (2 -> 0), SE Sacristy door/floor trench fixed flush, Narthex columns moved clear of entry door sidelights, 0 inverted normals (0/2893), 0 diff_mat/cross_obj SAT overlaps. Minor -0.1 deduction for F01: a 7.0 cm wide floor-to-ceiling vertical gap in the NW Sanctuary interior drywall liner at (-17.543, 2083.771) to (-17.571, 2083.835), Z=0.0..3.6 m exposes exterior red brick (RLC_Brick_Exterior) directly into the Sanctuary interior (clearly visible in r02_v_int_01_balcony_stair.png)."
        },
        "cutaway_room_by_room_visual_polish": {
            "score": 1.9,
            "max": 2.0,
            "notes": "Near-10/10 room-by-room presentation across all 11 interior rooms and cutaway; minor -0.1 deduction for the visible 7 cm vertical exterior-brick seam stripe on the NW Sanctuary drywall wall (r02_v_int_01_balcony_stair.png) and incomplete baseboard corner miter in the ADA restroom."
        },
    }

    exterior_score = round(sum(v["score"] for v in criteria.values()), 2)
    interior_score = round(sum(v["score"] for v in interior_criteria.values()), 2)
    overall_score = round((exterior_score + interior_score) / 2.0, 2)

    findings = [
        {
            "id": "F01",
            "severity": "minor",
            "scope": "interior",
            "location": "Sanctuary NW interior wall junction at (-17.543, 2083.771) to (-17.571, 2083.835), Z = 0.0..3.6 m (just left of the NW glulam beam and Christian flag)",
            "description": "A 7.0 cm wide floor-to-ceiling vertical gap between the NW Sanctuary drywall liner and the adjacent North Wing connecting interior wall (RLC_Int_Structure) exposes the exterior red brick masonry (RLC_Brick_Exterior) directly into the Sanctuary interior, clearly visible in independent verification probe review_r02/renders/r02_v_int_01_balcony_stair.png.",
            "required_fix": "Extend the NW Sanctuary interior drywall liner and wood baseboard across the 7.0 cm vertical seam so the two interior wall liners meet cleanly at the inside corner with zero exterior brick visible from inside the Sanctuary."
        },
        {
            "id": "F02",
            "severity": "minor",
            "scope": "interior",
            "location": "ADA Restroom inside corner behind stall (r02_int_10_ada_restroom.png), Pastor's Study upper-left stepped-wall ceiling corner (r02_int_09_pastor_study.png), and Commercial Kitchen range hood duct upper-left (r02_int_06_kitchen.png)",
            "description": "Minor interior trim continuity gaps remain: (a) the wood baseboards on both walls behind the ADA restroom stall terminate ~30 cm short of the inside corner; (b) tiny ~2 cm dark shadow notches appear at the Pastor's Study upper-left step-out wall/ceiling junction and the top-left of the Kitchen exhaust hood duct.",
            "required_fix": "Extend the ADA restroom baseboards to miter cleanly into the inside corner behind the stall, and close the ~2 cm ceiling/wall/duct corner pockets in the Pastor's Study and Commercial Kitchen flush."
        }
    ]

    gates = {
        "blend_opens_cleanly_blender_5_3": True,
        "sha256_verified": report["sha256_matches_expected"],
        "scene_collection_root_contract": report["contract"]["root_ok"] and len(report["contract"]["unparented"]) == 0 and len(report["contract"]["stray"]) == 0,
        "zero_missing_or_unpacked_textures": len(report["contract"]["unpacked_imgs"]) == 0,
        "zero_flat_2node_materials": len(report["flat_2node_materials"]) == 0,
        "zero_visible_area_lights": len(report["contract"]["bad_lights"]) == 0,
        "zero_inverted_closed_shells": report["normals"]["inverted_total"] == 0,
        "zero_floating_components_gt_18mm": report["floating"]["floating_gt_18mm"] == 0,
        "zero_diff_mat_sat_overlaps_4mm_6mm": report["sat"]["results"]["4mm"]["diff_mat"]["sameN"] == 0 and report["sat"]["results"]["6mm"]["diff_mat"]["sameN"] == 0,
        "zero_cross_obj_sat_overlaps_4mm_6mm": report["sat"]["results"]["4mm"]["cross_obj_same_mat"]["sameN"] == 0 and report["sat"]["results"]["6mm"]["cross_obj_same_mat"]["sameN"] == 0,
        "zero_direct_sky_leaks": report["glazing_uvs_and_sky"]["direct_sky_leaks_count"] == 0,
        "exterior_10_of_10": exterior_score == 10.0,
        "interior_10_of_10": interior_score == 10.0,
        "zero_remaining_material_findings": len(findings) == 0,
    }

    accepted = bool(exterior_score == 10.0 and interior_score == 10.0 and overall_score == 10.0 and all(gates.values()))

    result = {
        "building_id": report["building_id"],
        "revision": "revision_r02",
        "asset_path": "modular/buildings/massing_redeemer_lutheran_church_2e5ce2f.blend",
        "asset_sha256": report["asset_sha256"],
        "reviewer": "verifier-2",
        "reviewed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "score": overall_score,
        "exterior_score": exterior_score,
        "interior_score": interior_score,
        "max_score": 10.0,
        "criteria": criteria,
        "interior_criteria": interior_criteria,
        "evidence": {
            "primary_sources": [
                "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/sources/redeemer_blog_DSC00622.jpg",
                "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/sources/esri_z20_building_zoom.png",
                "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/sources/redeemer_home_02_2018.jpg",
                "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/sources/redeemer_services_DSC03193.jpg",
                "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/sources/redeemer_sermons_Pulpit1.jpg",
                "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/sources/redeemer_home_01_DSC03217.jpg"
            ],
            "inspection_report": "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/review_r02/inspection_report.json",
            "metrics_summary": {
                "mesh_count": report["contract"]["mesh_count"],
                "total_verts": report["contract"]["total_verts"],
                "materials_total": report["materials_total"],
                "packed_imgs": len(report["contract"]["packed_imgs"]),
                "sat_4mm_diff_cross_same": [
                    report["sat"]["results"]["4mm"]["diff_mat"]["sameN"],
                    report["sat"]["results"]["4mm"]["cross_obj_same_mat"]["sameN"],
                    report["sat"]["results"]["4mm"]["same_obj_same_mat"]["sameN"],
                ],
                "inverted_closed_shells": report["normals"]["inverted_total"],
                "closed_shells_total": report["normals"]["closed_total"],
                "floating_gt_18mm": report["floating"]["floating_gt_18mm"],
                "direct_sky_leaks": report["glazing_uvs_and_sky"]["direct_sky_leaks_count"],
                "nw_sanctuary_brick_seam_width_cm": 6.97,
            },
        },
        "reviewed_views": [
            "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/revision_r02/renders/r02_ext_01_sw_prow_hero.png",
            "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/revision_r02/renders/r02_ext_02_west_salisbury.png",
            "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/revision_r02/renders/r02_ext_03_south_lindberg.png",
            "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/revision_r02/renders/r02_ext_04_ne_chancel.png",
            "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/revision_r02/renders/r02_ext_05_north_parking.png",
            "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/revision_r02/renders/r02_ext_06_aerial_top.png",
            "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/revision_r02/renders/r02_cut_01_plan_cutaway.png",
            "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/revision_r02/renders/r02_int_01_sanctuary_hero.png",
            "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/revision_r02/renders/r02_int_02_altar_closeup.png",
            "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/revision_r02/renders/r02_int_03_pulpit_reverse.png",
            "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/revision_r02/renders/r02_int_04_narthex_balcony.png",
            "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/revision_r02/renders/r02_int_05_fellowship_hall.png",
            "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/revision_r02/renders/r02_int_06_kitchen.png",
            "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/revision_r02/renders/r02_int_07_preschool.png",
            "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/revision_r02/renders/r02_int_08_balcony_stair.png",
            "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/revision_r02/renders/r02_int_09_pastor_study.png",
            "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/revision_r02/renders/r02_int_10_ada_restroom.png",
            "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/revision_r02/renders/r02_int_11_se_sacristy.png",
            "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/review_r02/renders/r02_v_ext_01_sw_prow_hero.png",
            "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/review_r02/renders/r02_v_ext_02_west_condensers.png",
            "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/review_r02/renders/r02_v_int_01_balcony_stair.png",
            "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/review_r02/renders/r02_v_int_02_choir_balcony_eave.png",
            "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/review_r02/renders/r02_v_int_03_kitchen_detail.png",
            "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/review_r02/renders/r02_v_int_04_ada_restroom.png",
            "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/review_r02/renders/r02_v_int_05_se_sacristy.png",
            "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/review_r02/renders/r02_v_int_06_pastor_study.png",
        ],
        "findings": findings,
        "uncertainties": [
            "Only primary public exterior/sanctuary photography and aerial imagery exist for Redeemer Lutheran Church; North Wing secondary room finishes (Fellowship Hall, Kitchen, Preschool, Pastor's Study, ADA Restrooms, SE Sacristy) are evaluated against realistic mid-century church/commercial interior architecture standards rather than interior photographs."
        ],
        "gates": gates,
        "acceptance_threshold": 10.0,
        "accepted": accepted,
    }

    RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {RESULT_PATH} | ext={exterior_score} int={interior_score} overall={overall_score} accepted={accepted}")

if __name__ == "__main__":
    main()
