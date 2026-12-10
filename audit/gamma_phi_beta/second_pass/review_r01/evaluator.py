#!/usr/bin/env python3
"""Independent Second-Pass Visual Review Evaluator — R212 Gamma Phi Beta (review_r01)."""
import json
from datetime import datetime, timezone
from pathlib import Path

REVIEW_DIR = Path("/Users/tobin/Documents/Code/Blender/PurdueMap/audit/gamma_phi_beta/second_pass/review_r01")
REPORT_PATH = REVIEW_DIR / "inspection_report.json"
RESULT_PATH = REVIEW_DIR / "result.json"


def main():
    report = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
    if_rep = report["integrity_and_floating"]
    forensic = report["forensic"]

    criteria = {
        "windows_openings": {
            "score": 2.7,
            "max": 3.0,
            "notes": "Accurate 18 continuous 2-story recessed vertical window slots with dark spandrels aligned with L1 masonry windows and stair-tower slit windows. -0.3 deduction for F03: both 2F and 3F Communal Spa Bathroom exterior WSW windows use crystal-clear glass (Mat_Glass_Arch, frosted_glass_materials=[]) instead of frosted privacy glass (r01_v_ext_02_wsw_bath_windows.png, r01_v_int_05_2f_bath_exterior_window.png)."
        },
        "signature_architecture": {
            "score": 2.1,
            "max": 2.5,
            "notes": "Faithful 1979 Drogo G. Panich architecture matching official_delta_iota_house_fall_1979.jpg: 1.02 m cantilevered bright aluminized-silver vertically ribbed roof fascia crown, twin rising fluted brick/steel stair towers extending onto the roof deck, tucked matching ribbed silver entry canopies, hand-carved walnut double front door, milk-glass entry globe, crisp bronze 810 plaque, and sculptural 3D gold serif 'Γ Φ Β' on standoff pins. -0.4 deduction for F02: foundation shrubs are smooth glossy plastic-looking round spheres with ping-pong ball flower blobs (r01_v_ext_01_nnw_entry_shrubs_color.png), including 23 disconnected floating shrub/flower spheres."
        },
        "proportions_roof_silhouette": {
            "score": 2.0,
            "max": 2.0,
            "notes": "Exact 12-vertex Purdue GIS FID 759 footprint (20.19 x 32.27 m main bar + twin projecting stair towers), accurate 3-story proportions, standing-seam aluminized silver roof deck, and 3 grouped WSW rooftop HVAC units matching Google z20 and Bing z19 aerials."
        },
        "materials_color_depth": {
            "score": 1.0,
            "max": 1.5,
            "notes": "All 5 ShaderNodeTexBrick materials use UV coordinates (0 Object-coord brick shaders), 12/12 packed RGBA images with 0 /tmp paths, and 68 non-flat PBR materials. -0.5 deduction for F02: sunlit vertical-ribbed cladding and L1 brick read noticeably pale milk-chocolate/warm-tan/pale-grey (ext_01, ext_04, r01_v_ext_01, r01_v_ext_02) rather than the authentic rich deep chocolate-bronze / espresso seen in official_delta_iota_house_fall_1979.jpg and panhellenic_gpb_2026.png, plus glossy bubble-sphere shrubs."
        },
        "whole_building_consistency": {
            "score": 0.6,
            "max": 1.0,
            "notes": "Clean Building_gamma_phi_beta / Asset_gamma_phi_beta / AssetRoot_gamma_phi_beta contract (0 massing datablocks), 0/0/0 strict BVH SAT (4 & 6 mm), 0/10,077 inverted closed shells, and 0 non-manifold edges. -0.4 deduction for 23 floating exterior shrub/flower islands (>18 mm) in GPB_Site_Landscape and exterior finish/glazing findings (F02, F03)."
        },
    }

    interior_criteria = {
        "architectural_layout_circulation_floorplan": {
            "score": 1.8,
            "max": 2.0,
            "notes": "Strong 3-story walkable sorority layout matching Fall 1979 The Crescent: Entry Foyer, Formal Lounge w/ recessed fireplace, Sunlit Piano Conservatory, Wisteria Mural Dining Hall, Commercial Kitchen, Study Library, Laundry, Powder Room, Director's Suite, 20 numbered bedrooms (201-210, 301-310), 2 upper Study Lounges, 2 Communal Spa Baths, and open twin NNW/SSE switchback stair towers (0 stairwell slab blocks). -0.2 deduction for F06: House Director's En-Suite Bath entrance is a wide uncased raw wall cutout with no casing or hinged privacy door (r01_v_int_03_director_ensuite_bath.png, int_08)."
        },
        "furnishings_fixtures_equipment_realism": {
            "score": 1.4,
            "max": 2.0,
            "notes": "Standout curved glossy-ebony Baby Grand Piano (int_03), Wisteria Mural Dining Hall (int_04), stocked Study Library (int_07), and true 3D hollow recessed sinks in Kitchen & Spa Baths (int_06, int_11). -0.6 deduction for F05 (Commercial Kitchen reach-in coolers have blank solid grey top bars without louvers and no vertical center door seams; bare monolithic sink cabinet front) and F06 (smooth pink billiard-ball floral centerpieces on dining & coffee tables in int_02/int_04/r01_v_int_01, solid white brick-on-stick banker's lamps in int_07, drawerless solid cube nightstands in int_08/int_10, and sharp 90-degree boxy armchairs/sofas in int_01/int_02/r01_v_int_06)."
        },
        "materials_lighting_trim_signage": {
            "score": 1.3,
            "max": 2.0,
            "notes": "Crisp packed-RGBA Wisteria mural, Bell Tower oil, Crescent Crest, sheet music, Marimekko prints & right-reading room plaques (201-310), 0 sky leaks, 53/53 invisible AREA lights. -0.7 deduction for F04 (high-contrast procedural TEX_WAVE zebra stripes running across every oak/walnut baseboard, door/window casing, headboard, cabinet, stair rim, table & floor), F03 (clear exterior windows in 2F/3F Communal Spa Baths), and F05 (zero visible ceiling light fixtures in the Commercial Kitchen in r01_v_int_02_kitchen_cooler_ceiling.png)."
        },
        "zero_clipping_floating_errors": {
            "score": 0.7,
            "max": 2.0,
            "notes": "Strict BVH SAT 4 & 6 mm = 0/0/0, inverted closed shells = 0/10,077, non-manifold = 0, sky leaks = 0, stairwell slab blocks = 0. -1.3 deduction for F01 (Critical Gate Fail): full component-graph BFS from grade detects 242 genuinely floating islands >18 mm (219 interior + 23 exterior), including 207 chandelier radial arms/cups/bulbs detached 49.8 mm from their central brass hubs across L1-L3 and 12 2F/3F Communal Bath toilet stall doors & chrome latches floating 20.0 mm off pilasters with zero barrel hinges (r01_v_int_05_2f_bath_exterior_window.png)."
        },
        "cutaway_room_by_room_visual_polish": {
            "score": 1.4,
            "max": 2.0,
            "notes": "Impressive architectural concept and custom artwork across all 3 floor cutaways, held back by floating chandelier arms & stall doors (F01), heavy zebra-stripe wood grain (F04), unlit Kitchen ceiling/cooler boxes (F05), clear bath windows (F03), and bubble-sphere floral centerpieces (F06)."
        },
    }

    exterior_score = round(sum(v["score"] for v in criteria.values()), 2)
    interior_score = round(sum(v["score"] for v in interior_criteria.values()), 2)
    overall_score = round((exterior_score + interior_score) / 2.0, 2)

    findings = [
        {
            "id": "F01",
            "severity": "critical",
            "scope": "exterior+interior",
            "location": "L1/L2/L3 brass chandeliers (GPB_Int_L1_Public, L2_Living, L3_Living: 207 islands), 2F/3F Communal Bath stall doors & latches (GPB_Int_L2_Living, L3_Living: 12 islands), and exterior foundation shrubs/flowers (GPB_Site_Landscape: 23 islands)",
            "description": f"Independent component-graph BFS grounding audit from grade (Z <= 0.12 m, 18 mm threshold) detected {if_rep['floating_gt_18mm']} genuinely floating mesh islands >18 mm: (1) 207 chandelier radial arms, candle cups & bulbs float 49.8 mm detached from the central brass hub/stem across L1, L2 & L3; (2) all 6 toilet stall doors and 6 chrome latches on 2F & 3F Communal Spa Baths float 20.0 mm off their pilasters with zero barrel hinges (r01_v_int_05_2f_bath_exterior_window.png); and (3) 23 outer shrub/flower spheres in GPB_Site_Landscape float 68.1-299.0 mm disconnected from the ground/bushes.",
            "required_fix": "Extend every chandelier arm cleanly into the central brass hub/collar so arms, cups & bulbs connect continuously to the ceiling rod; add brushed-chrome barrel hinges connecting all 6 2F/3F toilet stall doors directly to their pilasters; and ground/connect all exterior shrub & floral clusters so full BFS floating >18 mm reaches literal 0."
        },
        {
            "id": "F02",
            "severity": "major",
            "scope": "exterior",
            "location": "Foundation planter beds (r01_v_ext_01_nnw_entry_shrubs_color.png, ext_03) & sunlit chocolate-bronze ribbed steel / L1 brick facades (ext_01, ext_02, ext_04, r01_v_ext_02)",
            "description": "Exterior foundation shrubs read as smooth glossy plastic spheres (bowling balls) with round pink/white ping-pong ball blobs on top; additionally, the sunlit L2-L3 vertical-ribbed cladding and L1 brick read noticeably pale warm-tan / light-grey rather than the rich deep chocolate-bronze / espresso documented in official_delta_iota_house_fall_1979.jpg and panhellenic_gpb_2026.png.",
            "required_fix": "Rebuild foundation landscaping as organic multi-stem, flat/jagged broadleaf evergreen shrubs with realistic botanical carnation/hydrangea floral clusters (grounded at 0 floating islands); deepen the base albedo of the L2-L3 vertical-ribbed steel cladding and L1 dark-bronze brick so sunlit facades hold rich deep espresso-bronze contrast against the bright aluminized-silver roof fascia and cream corner trim."
        },
        {
            "id": "F03",
            "severity": "major",
            "scope": "exterior+interior",
            "location": "2F & 3F Communal Spa Bathroom WSW exterior windows (r01_v_int_05_2f_bath_exterior_window.png, r01_v_ext_02_wsw_bath_windows.png)",
            "description": "Both 2F and 3F Communal Spa Bathroom exterior windows use crystal-clear glass (Mat_Glass_Arch; frosted_glass_materials=[]) directly opposite the toilet stalls and vanity sinks, providing zero privacy.",
            "required_fix": "Assign a genuine milky acid-etched frosted privacy glass shader (translucent/rough milky glass passing diffuse daylight while obscuring direct sightlines) to both 2F and 3F Communal Spa Bathroom exterior windows."
        },
        {
            "id": "F04",
            "severity": "major",
            "scope": "interior",
            "location": "All oak/walnut trim, baseboards, door/window casings, floors, stair fascia, vanities, headboards & tables (Mat_Int_OakTrim, Mat_Int_OakFloor, Mat_Int_Walnut; int_01..12, r01_v_int_01..06)",
            "description": "High-contrast procedural TEX_WAVE stripes map perpendicular to horizontal baseboards, casings, headboards, stair rim fascia, and cabinet fronts, producing distracting vertical zebra stripes across almost every interior room and heavy uniform striped bars on hardwood floors and library tables.",
            "required_fix": "Replace the harsh high-contrast Wave stripes on Mat_Int_OakTrim, Mat_Int_OakFloor, and Mat_Int_Walnut with subtle, low-contrast fine-joinery wood grain aligned along the plank/molding length (or clean satin painted off-white/cream trim where appropriate) so baseboards, casings, cabinetry, and floors read realistically."
        },
        {
            "id": "F05",
            "severity": "major",
            "scope": "interior",
            "location": "1F Commercial Kitchen (r01_v_int_02_kitchen_cooler_ceiling.png, int_05, int_06)",
            "description": "The Commercial Kitchen ceiling has zero visible light fixtures (blank empty ceiling plane); the twin stainless reach-in coolers have blank solid grey top rectangles instead of slatted compressor louvers and lack vertical center door seams between the twin handles; and the stainless sink cabinet front is a featureless monolithic box.",
            "required_fix": "Add recessed LED ceiling troffers in the Commercial Kitchen ceiling; add real horizontal compressor louver slats and a recessed vertical center door seam + toe-kick to both reach-in coolers; and add recessed stainless cabinet doors/pulls (or open stainless undershelf) below the double commercial sinks."
        },
        {
            "id": "F06",
            "severity": "moderate",
            "scope": "interior",
            "location": "1F House Director's Suite En-Suite Bath opening (r01_v_int_03_director_ensuite_bath.png, int_08), nightstands (int_08, int_10), floral centerpieces (int_02, int_04, r01_v_int_01), Study Library banker's lamps (int_07), and lounge seating (int_01, int_02, r01_v_int_06)",
            "description": "(a) The House Director's En-Suite Bath opening is a wide uncased raw wall cutout with no door jamb/casing or privacy door; (b) bedroom & Director nightstands are plain drawerless solid wood cubes; (c) dining table and Formal Lounge coffee table floral centerpieces are smooth pink spheres on white cups; (d) 1F Study Library banker's lamps are solid white rectangular bricks on sticks; and (e) lounge armchairs & sofas have razor-sharp 90-degree un-beveled block arms and cushions.",
            "required_fix": "Frame the Director's En-Suite Bath doorway with a proper cased jamb and hinged 6-panel privacy door; add recessed drawer fronts & brass pulls to nightstands; replace smooth pink sphere centerpieces with multi-stem botanical carnation & leaf sprigs; upgrade the Library banker's lamps with angled emerald-green or brass shades & stepped bases; and bevel/soften sofa and armchair cushions/arms."
        },
    ]

    gates = {
        "blend_opens_cleanly_blender_5_3": True,
        "sha256_verified": report["sha256_matches_expected"],
        "scene_collection_root_contract": (
            report["contract"]["scene"] == "Building_gamma_phi_beta"
            and report["contract"]["sole_collection"] == "Asset_gamma_phi_beta"
            and report["contract"]["root_ok"]
            and len(report["contract"]["unparented"]) == 0
            and report["contract"]["cameras"] == 0
            and report["contract"]["fonts"] == 0
            and report["contract"]["curves"] == 0
            and report["contract"]["libs"] == 0
            and report["contract"]["massing_datablocks"] == 0
        ),
        "zero_missing_or_unpacked_textures": len(report["contract"]["unpacked_imgs"]) == 0,
        "zero_tmp_image_paths": len(forensic["tmp_image_paths"]) == 0,
        "zero_object_coord_texbrick": forensic["object_coord_texbrick_count"] == 0,
        "zero_flat_2node_materials": len(report["flat_2node_materials"]) == 0,
        "zero_visible_area_lights": len(report["contract"]["bad_lights"]) == 0,
        "zero_inverted_closed_shells": if_rep["inverted_total"] == 0,
        "zero_non_manifold_edges": if_rep["non_manifold_edges"] == 0,
        "zero_sat_overlaps_4mm_6mm": (
            report["sat"]["results"]["4mm"]["diff_mat"] == 0
            and report["sat"]["results"]["4mm"]["cross_obj"] == 0
            and report["sat"]["results"]["4mm"]["same_obj"] == 0
            and report["sat"]["results"]["6mm"]["diff_mat"] == 0
            and report["sat"]["results"]["6mm"]["cross_obj"] == 0
            and report["sat"]["results"]["6mm"]["same_obj"] == 0
        ),
        "zero_bfs_floating_gt_18mm": if_rep["floating_gt_18mm"] == 0,
        "zero_direct_sky_leaks": forensic["direct_sky_leaks_count"] == 0,
        "zero_stairwell_slab_blocks": len(forensic["stairwell_slab_blocks"]) == 0,
        "frosted_communal_bath_glazing": len(forensic["frosted_glass_materials"]) > 0,
        "exterior_10_of_10": exterior_score == 10.0,
        "interior_10_of_10": interior_score == 10.0,
        "zero_remaining_material_findings": len(findings) == 0,
    }

    accepted = bool(exterior_score == 10.0 and interior_score == 10.0 and overall_score == 10.0 and all(gates.values()))

    result = {
        "building_id": "gamma_phi_beta",
        "revision": "revision_r01",
        "asset_path": "modular/buildings/gamma_phi_beta.blend",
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
                "audit/gamma_phi_beta/second_pass/sources/official_delta_iota_house_fall_1979.jpg",
                "audit/gamma_phi_beta/second_pass/sources/crescent_fall_1979_p3-03.png",
                "audit/gamma_phi_beta/second_pass/sources/panhellenic_gpb_2026.png",
                "audit/gamma_phi_beta/second_pass/sources/google_z20_aerial_gis_overlay.png",
                "audit/gamma_phi_beta/second_pass/sources/bing_z19_aerial.png",
            ],
            "inspection_report": "audit/gamma_phi_beta/second_pass/review_r01/inspection_report.json",
            "metrics_summary": {
                "mesh_count": report["contract"]["mesh_count"],
                "total_verts": report["contract"]["total_verts"],
                "materials_total": report["materials_total"],
                "packed_imgs": report["contract"]["packed_imgs"],
                "sat_4mm_6mm": "0/0/0 & 0/0/0",
                "inverted_closed_shells": if_rep["inverted_total"],
                "closed_shells_total": if_rep["closed_total"],
                "non_manifold_edges": if_rep["non_manifold_edges"],
                "bfs_floating_gt_18mm": if_rep["floating_gt_18mm"],
                "direct_sky_leaks": forensic["direct_sky_leaks_count"],
                "stairwell_slab_blocks": len(forensic["stairwell_slab_blocks"]),
                "object_coord_texbrick": forensic["object_coord_texbrick_count"],
                "tmp_image_paths": len(forensic["tmp_image_paths"]),
                "frosted_glass_materials": forensic["frosted_glass_materials"],
            },
        },
        "reviewed_views": [
            "audit/gamma_phi_beta/second_pass/revision_r01/renders_exterior/ext_01_nnw_front_hero.png",
            "audit/gamma_phi_beta/second_pass/revision_r01/renders_exterior/ext_02_archival_1979_angle.png",
            "audit/gamma_phi_beta/second_pass/revision_r01/renders_exterior/ext_03_nnw_entry_closeup.png",
            "audit/gamma_phi_beta/second_pass/revision_r01/renders_exterior/ext_04_ene_long_elevation.png",
            "audit/gamma_phi_beta/second_pass/revision_r01/renders_exterior/ext_05_sse_parking_oblique.png",
            "audit/gamma_phi_beta/second_pass/revision_r01/renders_exterior/ext_06_wsw_long_elevation.png",
            "audit/gamma_phi_beta/second_pass/revision_r01/renders_exterior/ext_07_aerial_roof_hero.png",
            "audit/gamma_phi_beta/second_pass/revision_r01/renders_exterior/ext_08_nnw_signage_canopy.png",
            "audit/gamma_phi_beta/second_pass/revision_r01/renders_interior/int_01_1f_entry_foyer.png",
            "audit/gamma_phi_beta/second_pass/revision_r01/renders_interior/int_02_1f_formal_lounge_hearth.png",
            "audit/gamma_phi_beta/second_pass/revision_r01/renders_interior/int_03_1f_piano_conservatory.png",
            "audit/gamma_phi_beta/second_pass/revision_r01/renders_interior/int_04_1f_wisteria_dining_hall.png",
            "audit/gamma_phi_beta/second_pass/revision_r01/renders_interior/int_05_1f_commercial_kitchen.png",
            "audit/gamma_phi_beta/second_pass/revision_r01/renders_interior/int_06_1f_kitchen_sink_range.png",
            "audit/gamma_phi_beta/second_pass/revision_r01/renders_interior/int_07_1f_study_library.png",
            "audit/gamma_phi_beta/second_pass/revision_r01/renders_interior/int_08_1f_director_suite_powder.png",
            "audit/gamma_phi_beta/second_pass/revision_r01/renders_interior/int_09_2f_corridor_plaques.png",
            "audit/gamma_phi_beta/second_pass/revision_r01/renders_interior/int_10_2f_bedroom_marimekko.png",
            "audit/gamma_phi_beta/second_pass/revision_r01/renders_interior/int_11_2f_communal_spa_bath.png",
            "audit/gamma_phi_beta/second_pass/revision_r01/renders_interior/int_12_nnw_stairwell_tower.png",
            "audit/gamma_phi_beta/second_pass/revision_r01/renders_interior/int_cut_01_floor1.png",
            "audit/gamma_phi_beta/second_pass/revision_r01/renders_interior/int_cut_02_floor2.png",
            "audit/gamma_phi_beta/second_pass/revision_r01/renders_interior/int_cut_03_floor3.png",
            "audit/gamma_phi_beta/second_pass/review_r01/renders/r01_v_ext_01_nnw_entry_shrubs_color.png",
            "audit/gamma_phi_beta/second_pass/review_r01/renders/r01_v_ext_02_wsw_bath_windows.png",
            "audit/gamma_phi_beta/second_pass/review_r01/renders/r01_v_int_01_dining_centerpieces.png",
            "audit/gamma_phi_beta/second_pass/review_r01/renders/r01_v_int_02_kitchen_cooler_ceiling.png",
            "audit/gamma_phi_beta/second_pass/review_r01/renders/r01_v_int_03_director_ensuite_bath.png",
            "audit/gamma_phi_beta/second_pass/review_r01/renders/r01_v_int_04_1f_powder_and_laundry.png",
            "audit/gamma_phi_beta/second_pass/review_r01/renders/r01_v_int_05_2f_bath_exterior_window.png",
            "audit/gamma_phi_beta/second_pass/review_r01/renders/r01_v_int_06_2f_study_lounge.png",
        ],
        "findings": findings,
        "uncertainties": [
            "Archival Fall 1979 The Crescent p. 3 documents the exterior, Wisteria Dining Hall mural/chandeliers, and decor palette; secondary rooms (kitchen, bedrooms, spa baths, study library, laundry, director's suite) are graded against sorority/commercial architectural and furnishing realism standards."
        ],
        "gates": gates,
        "acceptance_threshold": 10.0,
        "accepted": accepted,
    }

    RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {RESULT_PATH} | ext={exterior_score} int={interior_score} overall={overall_score} accepted={accepted}")


if __name__ == "__main__":
    main()
