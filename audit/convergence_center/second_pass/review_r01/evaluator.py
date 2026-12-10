#!/usr/bin/env python3
"""Independent Second-Pass Visual Review Evaluator — R208 Convergence Center (review_r01)."""
import json
from datetime import datetime, timezone
from pathlib import Path

REVIEW_DIR = Path("/Users/tobin/Documents/Code/Blender/PurdueMap/audit/convergence_center/second_pass/review_r01")
REPORT_PATH = REVIEW_DIR / "inspection_report.json"
RESULT_PATH = REVIEW_DIR / "result.json"


def main():
    report = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
    f = report["forensic_checks"]

    criteria = {
        "windows_openings": {
            "score": 2.7,
            "max": 3.0,
            "notes": "Accurate 4-pane punched window counts and dark-bronze mullions across North (6), West (11+3), East (12+3), and South (8+3) facades plus double-height SW glass atrium curtain wall. -0.3 deduction for F04: both West and East 4-story Recessed Connector notches (L2-L5) lack the signature translucent white-silver perforated metal veil screen grid seen in sv_06_W_south_portal.jpg, sv_07_SW_plaza_corner.jpg, and sv_10_E_facade_from_SE.jpg (r01_v_ext_02_west_connector_veil.png shows bare open glazing)."
        },
        "signature_architecture": {
            "score": 2.1,
            "max": 2.5,
            "notes": "Strong iconic cantilevered white ACM SW 2-story L-Portal, 4-story backlit NW 'DISCOVERY PARK DISTRICT' corner tower, L1 brick piers + projecting silver canopy, L2-L4 smooth ACM + L5 dark ribbed metal + South Wing light ribbed metal, and South Plaza monument layout. -0.4 deduction for F05 (chunky flat-shaded low-poly faceted icosphere plaza trees with downward-hanging branch stubs and faceted boulder-like shrubs in r01_v_ext_01_sw_plaza_trees_monument.png) and F06 (East Kohler backup generator is a bare blank featureless box with arborvitaes only on its short North end instead of screening the long East side per sv_11_E_facade_from_NE.jpg; plus low-contrast vertical monument lettering)."
        },
        "proportions_roof_silhouette": {
            "score": 2.0,
            "max": 2.0,
            "notes": "Exact Purdue GIS FID 946 3-zone stepped footprint (North Wing, Recessed Connector, South Wing), accurate 5-story heights (Z=0.0..23.45 m), flat white TPO roof with dark parapet coping, and accurate large centered rectangular louvered mechanical screen enclosing twin rows of packaged AHUs."
        },
        "materials_color_depth": {
            "score": 1.2,
            "max": 1.5,
            "notes": "59 non-flat PBR materials and 26 packed RGBA textures with convincing ACM panel joints, ribbed metal, russet brick piers, and reflective glazing. -0.3 deduction for missing perforated metal veil material on the Connector notches (F04), flat-shaded low-poly foliage (F05), and bare blank generator enclosure (F06)."
        },
        "whole_building_consistency": {
            "score": 0.8,
            "max": 1.0,
            "notes": "Strict Scene/Collection/Root/CustomProps contract passing with 0 massing datablocks, 0/0/0 strict BVH SAT (4 & 6 mm), 0/11,233 inverted closed shells, and 0 non-manifold edges. -0.2 deduction for remaining exterior site/connector discrepancies (F04-F06)."
        },
    }

    interior_criteria = {
        "architectural_layout_circulation_floorplan": {
            "score": 1.0,
            "max": 2.0,
            "notes": "Good overall 5-story spatial zoning matching CSO Architects' 1F Atrium, SW Glass Conference Room, 2F Mezzanine Overlook, and 5-story Central Core. -1.0 deduction for F01 (Critical: uncut 1F ACT ceiling slab at Z=4.10 m seals shut the Connector Feature Stair with 7/15 treads having <2.0 m headroom down to 0.23 m; 2F stairwell opening has 0 safety guardrails and its floor is visibly sealed by white ACT ceiling tiles in r01_v_int_02_2f_stair_opening_unguarded.png; AND all 8/8 floor transitions in BOTH Central and North Fire Stairwells are blocked by uncut CONV_Acoustic_Ceiling slabs at Z=4.10, 8.10, 12.15, 16.20 m!) and F07 (Restroom entrances lack doors/privacy screens & Men's/Women's ADA plaques, exposing urinals directly to the main corridor in r01_v_int_05_1f_restroom_access_core.png)."
        },
        "furnishings_fixtures_equipment_realism": {
            "score": 1.2,
            "max": 2.0,
            "notes": "Strong CSO-matched 1F Atrium lounge & fluted CONVERGENCE reception desks, SW Conference Room tables/columns, 3-car stainless elevator bank, and restroom hollow recessed porcelain sinks & stalls. -0.8 deduction for F02 (2F-5F breakroom kitchenettes use a monolithic blank grey cube refrigerator and monolithic doorless brown blocks for upper/lower cabinets with zero doors, pulls, sink, faucet, or appliances in r01_v_int_03_2f_kitchenette_monoliths.png), F03 (NW Foundry Cafe has a blank opaque white box pastry case occluding the PURDUE FOUNDRY artwork and a bare grey box espresso machine in r01_v_int_04_foundry_cafe_clip.png), and F08 (barren, sparse secondary rooms on 1F Carr Coworking, 3F-5F Boardrooms, and 2F-5F Open Suites/Offices with solitary identical desks spaced 4 m apart and bare boardroom tables without AV displays, credenzas, acoustic panels, rugs, plants, or storage)."
        },
        "materials_lighting_trim_signage": {
            "score": 1.3,
            "max": 2.0,
            "notes": "Crisp terrazzo/herringbone carpet/slatted wood in the Atrium & Conference Room and clear digital elevator floor displays. -0.7 deduction for missing visible ceiling luminaires and dim/unlit rooms (NW Foundry Cafe int_04, 1F Carr Coworking int_05, 3F Boardroom int_08, Restrooms int_10, dark perimeter offices in int_07/int_09), missing restroom doors & ADA wayfinding plaques (F07), and missing soap/towel dispensers & wall baseboards in restrooms/boardrooms."
        },
        "zero_clipping_floating_errors": {
            "score": 1.4,
            "max": 2.0,
            "notes": "Automated BVH SAT (0/0/0 at 4 & 6 mm), inverted closed shells (0/11,233), and non-manifold edges (0) pass cleanly. -0.6 deduction for F01: the 1F Connector Feature Stair floats 150 mm above the floor with zero steel stringers/carriage beams (r01_v_int_01_connector_stair_blocked.png) while its upper treads and handrails stab straight through the uncut 1F ACT ceiling slab, plus 8/8 ceiling-sliced fire stairwell flights."
        },
        "cutaway_room_by_room_visual_polish": {
            "score": 1.5,
            "max": 2.0,
            "notes": "Excellent Atrium & SW Conference Room hero views (int_01, int_02), reduced by the unguarded/ceiling-blocked 2F stairwell opening (r01_v_int_02), monolithic breakroom kitchenettes (r01_v_int_03), occluded Cafe artwork (r01_v_int_04), and sparse upper-floor office plates (int_05, int_08, int_12)."
        },
    }

    exterior_score = round(sum(v["score"] for v in criteria.values()), 2)
    interior_score = round(sum(v["score"] for v in interior_criteria.values()), 2)
    overall_score = round((exterior_score + interior_score) / 2.0, 2)

    findings = [
        {
            "id": "F01",
            "severity": "critical",
            "scope": "interior",
            "location": "1F->2F Connector Feature Stair (X=5..13, Y=-25..-21, Z=0.10..5.50 m) AND both enclosed Fire Stairwells (Central X=-5.5..-3.0, Y=-10..-6; North X=1.5..4.5, Y=30..35; Floors 1-5)",
            "description": f"Three compounding vertical-circulation geometry defects verified via raycast & independent probes (r01_v_int_01_connector_stair_blocked.png, r01_v_int_02_2f_stair_opening_unguarded.png): (1) The 1F Connector Feature Stair floats {f['feature_stair_lowest_tread_gap_above_floor_m']*1000:.0f} mm above the 1F floor with zero steel stringer/carriage beams supporting the oak treads; (2) the 1F CONV_Acoustic_Ceiling slab at Z=4.10 m was never cut out over the stairwell ({f['feature_stair_treads_blocked_by_ceiling_count']}/15 treads blocked with headroom dropping to 0.23 m), visibly sealing the bottom of the 2F floor opening with white ACT tiles; (3) the 2F stairwell cutout has 0 safety guardrails around its 3 open edges; and (4) ALL {len(f['fire_stair_ceiling_blocks'])}/8 floor transitions in BOTH Central and North Fire Stairwells are similarly sliced shut by uncut CONV_Acoustic_Ceiling slabs at Z=4.10, 8.10, 12.15, and 16.20 m.",
            "required_fix": "Cut clean openings through the ACT drop-ceiling planes at Z=4.10 m (Connector Feature Stair) and Z=4.10/8.10/12.15/16.20 m (both Central and North Fire Stairwells); add grounded twin structural steel stringers/carriage beams anchoring the Feature Stair firmly to the 1F floor slab and 2F landing beam; and add a continuous matte-black steel-and-cable safety guardrail around all 3 open sides of the 2F Feature Stair floor opening."
        },
        {
            "id": "F02",
            "severity": "major",
            "scope": "interior",
            "location": "Floors 2-5 North Breakroom Kitchenettes (X=-13..-6, Y=33..37, Z=4.4..20.2 m; r01_v_int_03_2f_kitchenette_monoliths.png, int_07_2f_carr_offices_kitchen.png)",
            "description": "Every breakroom kitchenette consists of a monolithic blank grey cube pretending to be a stainless refrigerator (zero doors, seam, handles, or ice/water dispenser) beside monolithic doorless walnut blocks for upper and lower cabinets (zero door/drawer panels, pulls, toe-kick, recessed sink/faucet, microwave, or coffee maker).",
            "required_fix": "Replace the cube fridge with a proper double-door/bottom-freezer stainless refrigerator with vertical pulls and recessed dispenser; add individual recessed shaker/flat-panel cabinet doors, drawers, brushed pulls, dark toe-kick, a carved hollow stainless undermount sink with gooseneck faucet, countertop microwave, commercial coffee brewer, and mugs/props on all 4 floors (2F-5F)."
        },
        {
            "id": "F03",
            "severity": "major",
            "scope": "interior",
            "location": "1F NW Foundry Cafe (X=-16..-4, Y=22..40, Z=0.1..4.1 m; r01_v_int_04_foundry_cafe_clip.png, int_04_foundry_cafe_nw.png)",
            "description": "The blank opaque white rectangular pastry-case block sits directly in front of and visually occludes the lower portion of the slatted-wall 'PURDUE FOUNDRY' art panel (whose text also clips near the right border), the espresso machine is a bare grey box, and the entire giant Cafe ACT ceiling has zero visible light fixtures.",
            "required_fix": "Replace the opaque white box with a transparent glass-fronted refrigerated pastry display case with shelves & baked goods positioned clear of the wall sign, detail the commercial 2-group espresso machine (portafilters, steam wands, cup warmer) + POS terminal & menu board, fix the PURDUE FOUNDRY artwork margins, and add visible recessed LED troffers / pendant lights over the espresso bar."
        },
        {
            "id": "F04",
            "severity": "major",
            "scope": "exterior",
            "location": "West & East Central Recessed Connector Notches, L2-L5 (Y=-27.14..-19.91, Z=4.5..21.2 m; r01_v_ext_02_west_connector_veil.png, ext_05/ext_07)",
            "description": "Both the West (Foundry Dr) and East (Parking) 4-story recessed connector notches render as open dark glazing with thin white floor spandrels, missing the signature continuous translucent white-silver perforated metal screen veil grid clearly documented in sv_06_W_south_portal.jpg, sv_07_SW_plaza_corner.jpg, and sv_10_E_facade_from_SE.jpg.",
            "required_fix": "Add the 4-column x 10-row translucent white-silver perforated metal screen panel grid proud of the L2-L5 recessed connector glazing on BOTH West and East facades so it reads unmistakably as a backlit metallic veil matching sv_06 and sv_10."
        },
        {
            "id": "F05",
            "severity": "major",
            "scope": "exterior",
            "location": "South Main Plaza planter beds (X=-16..15, Y=-49..-44, Z=0..4.3 m; r01_v_ext_01_sw_plaza_trees_monument.png, ext_08_south_monument_canopy.png)",
            "description": "All 4 South Plaza trees are built from chunky, flat-shaded low-poly faceted icosphere blobs with awkward downward-pointing cylinder stubs hanging beneath the canopy, and the 4 planter shrubs are angular low-poly polyhedra; the South monument's vertical white 'CONVERGENCE' lettering also has weak contrast against the pale silver face.",
            "required_fix": "Rebuild the South Plaza trees with realistic tapered trunks, upward-forking limbs, and multi-layered leafy foliage clusters (smooth/detailed leaf canopies, zero dangling downward sticks) and organic multi-clump ornamental planter shrubs; increase contrast and match the upward-reading lowercase 'convergence' styling on the South monument sign per official_purdue_2021_exterior.jpg."
        },
        {
            "id": "F06",
            "severity": "moderate",
            "scope": "exterior",
            "location": "East facade backup generator & arborvitae screening (X=19.8..22.8, Y=21.5..28.9, Z=0.1..3.0 m; r01_v_ext_03_east_generator_arborvitae.png, ext_06/ext_07)",
            "description": "The East Kohler backup generator is a bare, featureless blank cream box (zero access doors, intake/exhaust louvers, roof muffler stack, or KOHLER branding), and its 6 faceted arborvitaes sit only along the short North end (Y=27.85..28.87) rather than screening the long East facade as shown in sv_11_E_facade_from_NE.jpg.",
            "required_fix": "Detail the Kohler generator enclosure with recessed access door seams, dark intake louver grilles, top exhaust silencer/stack, and packed-RGBA 'KOHLER' side decals, and extend organic evergreen arborvitae shrubs along the East perimeter facing the lawn/drive per sv_11_E_facade_from_NE.jpg."
        },
        {
            "id": "F07",
            "severity": "moderate",
            "scope": "interior",
            "location": "Central Core Restrooms (Floors 1-5, East core wall at X~6.2, Y=-18..-11; r01_v_int_05_1f_restroom_access_core.png, int_10_restrooms_vanity_stalls.png)",
            "description": "Restroom doorway openings have zero entry doors or privacy baffles (exposing the Men's urinals directly to the main corridor) and zero Men's/Women's ADA wall signage; inside, restrooms lack visible ceiling light fixtures, soap dispensers, paper towel dispensers/hand dryers, and perimeter baseboards.",
            "required_fix": "Add wood/laminate restroom entry doors (or privacy vestibule baffles) with lever handles and packed-RGBA Men's/Women's ADA wall plaques on Floors 1-5; add recessed LED ceiling troffers, wall-mounted soap dispensers, stainless paper towel/waste units, and baseboards inside every restroom."
        },
        {
            "id": "F08",
            "severity": "major",
            "scope": "interior",
            "location": "1F Carr Coworking (int_05), 3F-5F South Executive Boardrooms (int_08), and 2F-5F Open Innovation Suites & Glass-Front Private Offices (int_12, cut_02, cut_03)",
            "description": "Secondary work floors feel overly sparse, repetitive, and under-lit: 1F Carr Coworking and 2F-5F open plates consist of identical lone wooden desks spaced 4 m apart across vast flat grey floors with dim/missing ceiling troffers; 3F-5F South Boardrooms contain only a single bare long plank table with no wall AV display, credenza, ceiling lights, or baseboard; and glass-front perimeter offices are dark/unlit with a single tiny desk and zero storage, guest chairs, wall art, or plants.",
            "required_fix": "Add visible gridded LED ceiling troffers/linear pendants and brighter balanced lighting across 1F Carr Coworking, 3F-5F Boardrooms, and 2F-5F offices/corridors; group workstations into realistic modern coworking bench clusters with low acoustic privacy dividers, rolling task chairs, storage credenzas, whiteboards, potted plants, and area rugs; equip 3F-5F South Boardrooms with 85-inch wall AV displays, credenzas, and linear pendant lighting; and furnish perimeter glass offices with L-desks or guest chairs, bookshelves/credenzas, and framed wall art."
        },
    ]

    gates = {
        "blend_opens_cleanly_blender_5_3": True,
        "sha256_verified": report["sha256_matches_expected"],
        "scene_collection_root_contract": (
            report["contract"]["scene"] == "Scene"
            and report["contract"]["sole_collection"] == "Asset_convergence_center"
            and report["contract"]["root_ok"]
            and len(report["contract"]["unparented"]) == 0
            and report["contract"]["cameras"] == 0
            and report["contract"]["fonts"] == 0
            and report["contract"]["libs"] == 0
            and report["contract"]["massing_datablocks"] == 0
        ),
        "zero_missing_or_unpacked_textures": len(report["contract"]["unpacked_imgs"]) == 0,
        "zero_flat_2node_materials": len(report["flat_2node_materials"]) == 0,
        "zero_visible_area_lights": len(report["contract"]["bad_lights"]) == 0,
        "zero_inverted_closed_shells": report["integrity"]["inverted_total"] == 0,
        "zero_non_manifold_edges": report["integrity"]["non_manifold_edges"] == 0,
        "zero_sat_overlaps_4mm_6mm": (
            report["sat"]["results"]["4mm"]["diff_mat"] == 0
            and report["sat"]["results"]["4mm"]["cross_obj"] == 0
            and report["sat"]["results"]["4mm"]["same_obj"] == 0
            and report["sat"]["results"]["6mm"]["diff_mat"] == 0
            and report["sat"]["results"]["6mm"]["cross_obj"] == 0
            and report["sat"]["results"]["6mm"]["same_obj"] == 0
        ),
        "zero_blocked_stairwells_or_floating_stairs": (
            f["feature_stair_treads_blocked_by_ceiling_count"] == 0
            and len(f["fire_stair_ceiling_blocks"]) == 0
            and f["feature_stair_2f_guardrail_hits"] > 0
            and (f["feature_stair_lowest_tread_gap_above_floor_m"] or 0.0) <= 0.02
        ),
        "exterior_10_of_10": exterior_score == 10.0,
        "interior_10_of_10": interior_score == 10.0,
        "zero_remaining_material_findings": len(findings) == 0,
    }

    accepted = bool(exterior_score == 10.0 and interior_score == 10.0 and overall_score == 10.0 and all(gates.values()))

    result = {
        "building_id": "convergence_center",
        "revision": "revision_r01",
        "asset_path": "modular/buildings/convergence_center.blend",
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
                "audit/convergence_center/second_pass/sources/esri_aerial_footprint_overlay.png",
                "audit/convergence_center/second_pass/sources/official_purdue_2020_photo.jpg",
                "audit/convergence_center/second_pass/sources/official_purdue_2021_exterior.jpg",
                "audit/convergence_center/second_pass/sources/official_cso_convergence_02.jpg",
                "audit/convergence_center/second_pass/sources/official_cso_convergence_03_1.jpg",
                "audit/convergence_center/second_pass/sources/sv_01_NW_state_foundry.jpg",
                "audit/convergence_center/second_pass/sources/sv_02_N_state_center.jpg",
                "audit/convergence_center/second_pass/sources/sv_04_W_north_foundry.jpg",
                "audit/convergence_center/second_pass/sources/sv_05_W_mid_foundry.jpg",
                "audit/convergence_center/second_pass/sources/sv_06_W_south_portal.jpg",
                "audit/convergence_center/second_pass/sources/sv_07_SW_plaza_corner.jpg",
                "audit/convergence_center/second_pass/sources/sv_08_S_plaza_center.jpg",
                "audit/convergence_center/second_pass/sources/sv_09_SE_plaza_east.jpg",
                "audit/convergence_center/second_pass/sources/sv_10_E_facade_from_SE.jpg",
                "audit/convergence_center/second_pass/sources/sv_11_E_facade_from_NE.jpg",
            ],
            "inspection_report": "audit/convergence_center/second_pass/review_r01/inspection_report.json",
            "metrics_summary": {
                "mesh_count": report["contract"]["mesh_count"],
                "total_verts": report["contract"]["total_verts"],
                "materials_total": report["materials_total"],
                "packed_imgs": report["contract"]["packed_imgs"],
                "sat_4mm_6mm": "0/0/0 & 0/0/0",
                "inverted_closed_shells": report["integrity"]["inverted_total"],
                "closed_shells_total": report["integrity"]["closed_total"],
                "non_manifold_edges": report["integrity"]["non_manifold_edges"],
                "feature_stair_treads_blocked_by_ceiling": f["feature_stair_treads_blocked_by_ceiling_count"],
                "feature_stair_lowest_tread_gap_m": f["feature_stair_lowest_tread_gap_above_floor_m"],
                "feature_stair_2f_guardrail_hits": f["feature_stair_2f_guardrail_hits"],
                "fire_stair_ceiling_blocks": len(f["fire_stair_ceiling_blocks"]),
            },
        },
        "reviewed_views": [
            "audit/convergence_center/second_pass/revision_r01/renders_exterior/ext_01_sw_plaza_hero.png",
            "audit/convergence_center/second_pass/revision_r01/renders_exterior/ext_02_nw_corner_hero.png",
            "audit/convergence_center/second_pass/revision_r01/renders_exterior/ext_03_south_frontal_plaza.png",
            "audit/convergence_center/second_pass/revision_r01/renders_exterior/ext_04_north_state_st.png",
            "audit/convergence_center/second_pass/revision_r01/renders_exterior/ext_05_west_foundry_dr.png",
            "audit/convergence_center/second_pass/revision_r01/renders_exterior/ext_06_east_ne_oblique.png",
            "audit/convergence_center/second_pass/revision_r01/renders_exterior/ext_07_east_se_oblique.png",
            "audit/convergence_center/second_pass/revision_r01/renders_exterior/ext_08_south_monument_canopy.png",
            "audit/convergence_center/second_pass/revision_r01/renders_exterior/ext_09_nw_tower_closeup.png",
            "audit/convergence_center/second_pass/revision_r01/renders_exterior/ext_10_aerial_top_down.png",
            "audit/convergence_center/second_pass/revision_r01/renders_exterior/ext_11_high_sw_aerial_iso.png",
            "audit/convergence_center/second_pass/revision_r01/renders_interior/cut_01_floor1_atrium_commons.png",
            "audit/convergence_center/second_pass/revision_r01/renders_interior/cut_02_floor2_mezzanine_carr.png",
            "audit/convergence_center/second_pass/revision_r01/renders_interior/cut_03_floor4_innovation_suites.png",
            "audit/convergence_center/second_pass/revision_r01/renders_interior/int_01_atrium_lobby_cso.png",
            "audit/convergence_center/second_pass/revision_r01/renders_interior/int_02_sw_conference_cso.png",
            "audit/convergence_center/second_pass/revision_r01/renders_interior/int_03_connector_feature_stair.png",
            "audit/convergence_center/second_pass/revision_r01/renders_interior/int_04_foundry_cafe_nw.png",
            "audit/convergence_center/second_pass/revision_r01/renders_interior/int_05_carr_1f_coworking.png",
            "audit/convergence_center/second_pass/revision_r01/renders_interior/int_06_2f_mezzanine_overlook.png",
            "audit/convergence_center/second_pass/revision_r01/renders_interior/int_07_2f_carr_offices_kitchen.png",
            "audit/convergence_center/second_pass/revision_r01/renders_interior/int_08_3f_panoramic_boardroom.png",
            "audit/convergence_center/second_pass/revision_r01/renders_interior/int_09_elevator_lobby.png",
            "audit/convergence_center/second_pass/revision_r01/renders_interior/int_10_restrooms_vanity_stalls.png",
            "audit/convergence_center/second_pass/revision_r01/renders_interior/int_11_fire_stairwell.png",
            "audit/convergence_center/second_pass/revision_r01/renders_interior/int_12_4f_innovation_suites.png",
            "audit/convergence_center/second_pass/review_r01/renders/r01_v_ext_01_sw_plaza_trees_monument.png",
            "audit/convergence_center/second_pass/review_r01/renders/r01_v_ext_02_west_connector_veil.png",
            "audit/convergence_center/second_pass/review_r01/renders/r01_v_ext_03_east_generator_arborvitae.png",
            "audit/convergence_center/second_pass/review_r01/renders/r01_v_int_01_connector_stair_blocked.png",
            "audit/convergence_center/second_pass/review_r01/renders/r01_v_int_02_2f_stair_opening_unguarded.png",
            "audit/convergence_center/second_pass/review_r01/renders/r01_v_int_03_2f_kitchenette_monoliths.png",
            "audit/convergence_center/second_pass/review_r01/renders/r01_v_int_04_foundry_cafe_clip.png",
            "audit/convergence_center/second_pass/review_r01/renders/r01_v_int_05_1f_restroom_access_core.png",
        ],
        "findings": findings,
        "uncertainties": [
            "Primary official interior photographs (CSO Architects) document the 1F Innovation Atrium, 2F Mezzanine Overlook, and 1F SW Conference Room; Floors 2-5 tenant suites, breakrooms, restrooms, and fire stairwells are graded against Class-A commercial office architectural, circulation, and furnishing realism standards."
        ],
        "gates": gates,
        "acceptance_threshold": 10.0,
        "accepted": accepted,
    }

    RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {RESULT_PATH} | ext={exterior_score} int={interior_score} overall={overall_score} accepted={accepted}")


if __name__ == "__main__":
    main()
