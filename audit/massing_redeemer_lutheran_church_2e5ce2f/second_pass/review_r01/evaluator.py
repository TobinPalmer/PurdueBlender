#!/usr/bin/env python3
"""
Independent Visual Reviewer #1 (verifier-1) evaluator for R198 Redeemer Lutheran Church
(massing_redeemer_lutheran_church_2e5ce2f) review_r01.
Generates audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/review_r01/result.json.
"""

import json
import os
from datetime import datetime, timezone

REVIEW_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/review_r01"
INSPECTION_PATH = os.path.join(REVIEW_DIR, "inspection_report.json")
RESULT_PATH = os.path.join(REVIEW_DIR, "result.json")


def main():
    with open(INSPECTION_PATH, "r") as f:
        insp = json.load(f)

    criteria = {
        "windows_and_openings": {
            "score": 2.9,
            "max": 3.0,
            "notes": (
                "Dramatic sloped-top stained-glass cathedral gables, paired vertical side stained-glass bays, "
                "dark-bronze double entry doors with crystal-clear sidelights, and horizontal 4-bay North Wing ribbon "
                "classroom windows match real photography closely (0 blocked window faces). Minor -0.1 for raw brick "
                "interior window reveals visible around North Wing ribbon glass."
            ),
        },
        "signature_architecture": {
            "score": 2.2,
            "max": 2.5,
            "notes": (
                "Museum-grade kite-plan sloping-ridge sanctuary (V15->V9), sawtooth-quoined terracotta brick prow, "
                "tapered satin-aluminum cross, standoff 3D 'Redeemer / Lutheran / Church' letters, protruding white "
                "ridge nose, and exact 3-bay sawtooth North Wing + SE Annex. Deducted -0.3 for missing concrete entry "
                "stoops/plazas and corner boxwood hedges at the SW Entry Prow (redeemer_blog_DSC00622.jpg, "
                "google_z19_aerial.png), tiny black cap protruding above the SW apex ridge, unframed 4-bar attic vents, "
                "and featureless smooth white cube condensers (probe_01, probe_02)."
            ),
        },
        "proportions_roof_silhouette": {
            "score": 2.0,
            "max": 2.0,
            "notes": (
                "Exact 24-vertex OSM Way 473799725 campus-world footprint (X=[-25.97, 7.29], Y=[2067.34, 2112.91], "
                "Z=[0.0, 8.22]); nadir aerial r01_ext_06 matches esri_z20_building_zoom.png closely across the kite "
                "sanctuary roof, stepped 3-bay North Wing EPDM roof, and SE Annex with dual RTUs."
            ),
        },
        "materials_color_depth": {
            "score": 1.4,
            "max": 1.5,
            "notes": (
                "Crisp horizontal running-bond terracotta brick, dark architectural shingles, white coping, bronze "
                "frames, 0/57 flat 2-node shaders, and 5/5 packed RGBA textures. Deducted -0.1 for smooth plain white "
                "cube ground HVAC condensers lacking louvers/fan grilles."
            ),
        },
        "whole_building_consistency": {
            "score": 0.8,
            "max": 1.0,
            "notes": (
                "0/0/0 strict BVH SAT at 4mm & 6mm, 0/1,788 inverted closed shells, exact scene/collection/root "
                "contract. Deducted -0.2 for two exterior-to-interior daylight sky leaks caught in probe_04 (Sanctuary "
                "right eave) and probe_08 (Pastor's Study back-left sawtooth corner)."
            ),
        },
    }

    interior_criteria = {
        "architectural_layout_circulation_fidelity": {
            "score": 1.1,
            "max": 2.0,
            "notes": (
                "Sanctuary chancel, 5-faceted stacked-bond brick reredos with pale vertical mortar ribs, exposed "
                "glulam ridge & rafters, T&G cedar ceiling, and 16 fan-angled pews closely match redeemer_home_02_2018.jpg. "
                "Major -0.9 deduction for: (1) SW Choir/AV Balcony staircase crashing straight through the back two rows "
                "of Sanctuary pews with floating top treads and a solid closed parapet wall blocking balcony access "
                "(probe_03); (2) two daylight sky leaks (probe_04, probe_08); (3) elevated ~15cm floating SE Sacristy "
                "doorway & floor corner gap (probe_07); (4) unlit/unrendered North Wing ADA restrooms."
            ),
        },
        "furnishings_fixtures_equipment_realism": {
            "score": 1.0,
            "max": 2.0,
            "notes": (
                "Strong Sanctuary altar/antependium/cross/lectern/pews/instruments/banners, offset -1.0 by: Commercial "
                "Kitchen monolith fridge/range/cabinet/hood with zero burners/knobs/oven door/cabinet doors/visible "
                "recessed sink or faucet (r01_int_06, probe_05); Pastor's Study toy-block shelves & plain grey cube "
                "file cabinets (probe_08); flat white brick pulpit Bible & paper-cone altar peace lilies (r01_int_02, "
                "r01_int_03); bare Preschool/Fellowship/Sacristy furnishings."
            ),
        },
        "materials_lighting_trim_signage": {
            "score": 1.2,
            "max": 2.0,
            "notes": (
                "Custom 5/5 packed RGBA textures (Luther Rose, purple antependium, stained glass, liturgical banners) "
                "and warm Sanctuary wood tones are strong, offset -0.8 by: raw exterior brick exposed around interior "
                "window jambs in North Wing (r01_int_07, probe_05); missing baseboards throughout North Wing, SE Annex, "
                "and rear Sanctuary walls; blinding flat white Kitchen & Sacristy floors; 0 ceiling lights in the two "
                "ADA restrooms; dark horizontal wall seam across left Sanctuary wall (r01_int_01)."
            ),
        },
        "zero_clipping_floating_errors": {
            "score": 0.9,
            "max": 2.0,
            "notes": (
                "0/0/0 BVH SAT (4mm & 6mm) and 0/1,788 inverted closed shells pass cleanly, but deducted -1.1 for: "
                "balcony staircase stringer & treads crashing straight through back 2 rows of Sanctuary pews + 3 top "
                "treads hanging detached past the stringer (probe_03); 2 daylight sky leaks (probe_04, probe_08); "
                "elevated SE Sacristy door & floor corner gap (probe_07); and 4 Sanctuary items floating 18.0-23.6 mm "
                "(ceiling fan downrod 23.6 mm & 3 banner rods 18.0 mm)."
            ),
        },
        "cutaway_and_room_by_room_polish": {
            "score": 1.1,
            "max": 2.0,
            "notes": (
                "Sanctuary hero shots r01_int_01/02 are genuinely memorable, while Kitchen, Pastor's Study, SE Sacristy, "
                "ADA Restrooms, Preschool, Fellowship Hall, and the Balcony Staircase require targeted fixes to match "
                "the Sanctuary's quality and meet the 10.0/10.0 bar."
            ),
        },
    }

    exterior_score = round(sum(c["score"] for c in criteria.values()), 2)
    interior_score = round(sum(c["score"] for c in interior_criteria.values()), 2)
    overall_score = round((exterior_score + interior_score) / 2.0, 2)

    findings = [
        {
            "id": "R01-F01",
            "severity": "critical",
            "scope": "interior",
            "location": "Sanctuary SW Choir/AV Balcony Staircase & Back Pews (~(-15..-11, 2075..2080, 0.2..3.5); probe_03, r01_int_03)",
            "summary": "Balcony staircase crashes directly through the back two rows of Sanctuary pews, has floating top treads, zero balusters, and dead-ends into a closed parapet.",
            "details": (
                "In probe_03_int_balcony_stair_and_rafters.png, the diagonal oak stair stringer and bottom steps pass "
                "straight through the back two rows of burgundy Sanctuary pews while the handrail post drops through the "
                "pew aisle; the top 3 stair treads hang detached in mid-air past the upper end of the stringer; there are "
                "zero balusters/spindles beneath the sloped handrail; and the solid wood balcony parapet has no opening "
                "at the top of the stairs to walk onto the balcony."
            ),
            "required_fix": (
                "Relocate/rebuild the balcony staircase cleanly behind the last pew row (or inside a dedicated framed "
                "stair nook clear of all pews) with full-length stringers supporting every tread, vertical balusters "
                "along the handrail, and a real framed landing opening through the balcony parapet onto the Choir/AV loft."
            ),
        },
        {
            "id": "R01-F02",
            "severity": "critical",
            "scope": "exterior+interior",
            "location": "Sanctuary Right Eave Corner (probe_04); Pastor's Study Back-Left Sawtooth Corner (probe_08); SE Sacristy Door & Corner (probe_07); Sanctuary Left Wall Seam (r01_int_01)",
            "summary": "Two direct daylight sky leaks (Sanctuary right eave & Pastor's Study corner), elevated floating SE Sacristy door, and Sanctuary wall seam.",
            "details": (
                "Independent probes caught: (1) bright daylight sky leaking through an open eave gap above the right "
                "Sanctuary doorway beneath the last glulam rafter (probe_04, top right); (2) a vertical daylight sky "
                "sliver shining through an unsealed wall corner behind the Pastor's Study file cabinets (probe_08, top "
                "left); (3) the SE Sacristy door into the Sanctuary sitting ~15 cm elevated off the floor slab with a "
                "dark floor corner gap under the left partition (probe_07); and (4) a dark horizontal seam running across "
                "the left Sanctuary drywall wall (r01_int_01)."
            ),
            "required_fix": (
                "Seal the Sanctuary roof-to-wall eave joints and the Pastor's Study sawtooth exterior wall corner "
                "watertight (0 sky leaks); seat the SE Sacristy door frame flush to the floor slab and seal the corner "
                "partition gap; close/smooth the horizontal wall seam on the left Sanctuary drywall wall."
            ),
        },
        {
            "id": "R01-F03",
            "severity": "major",
            "scope": "exterior",
            "location": "SW Entry Prow (V15, ~(-15..-10, 2068..2073); probe_01, r01_ext_01); West Ground Condensers (probe_02)",
            "summary": "Missing SW concrete entry stoops/plazas & corner boxwood hedges; apex cap protrusion & unframed attic vents; plain cube condensers.",
            "details": (
                "Real references (redeemer_blog_DSC00622.jpg, google_z19_aerial.png) show concrete entry plazas/stoops "
                "outside both SW/South main double doors and clipped green boxwood hedges framing the brick prow, "
                "whereas r01_ext_01/probe_01 show bare green grass up to the door thresholds. At the SW apex (probe_01), "
                "a tiny dark square cap sticks above the shingle ridge, and the twin attic vents are 4 bare horizontal "
                "white bars without triangular frames tucked under the soffit. Along the West North Wing wall (probe_02), "
                "the 3 ground HVAC condensers are plain featureless white cubes."
            ),
            "required_fix": (
                "Add grounded concrete entry stoops/plazas outside both SW/South double entry doors plus natural layered "
                "boxwood foundation hedges around the SW prow; clean up the SW ridge apex flashing and enclose the twin "
                "triangular louvered attic vents in crisp white gable frames; detail the 3 West ground HVAC condensers "
                "with louvered side grilles and circular top fan grilles."
            ),
        },
        {
            "id": "R01-F04",
            "severity": "major",
            "scope": "interior",
            "location": "North Wing Commercial Kitchen (RLC_Light_Kitchen_10 (-12.48, 2099.49); r01_int_06, probe_05)",
            "summary": "Placeholder monolith fridge/range/cabinet/hood with no visible sink/faucet, exposed brick window jambs, flat white floor, and no backsplash/baseboards.",
            "details": (
                "The stainless double fridge is a seamless mottled grey box with zero door seam or top grille; the "
                "6-burner range is a plain grey block with a flat black top plate (zero burners, grates, knobs, oven "
                "door, or handle); the oak base cabinet has zero doors/drawers/pulls and no visible recessed sink basin "
                "or faucet; the range hood is a solid box without baffle filters; raw exterior brick is exposed around "
                "all 4 sides of the interior window opening (probe_05); floor is blinding flat white with no tile grid "
                "and walls lack tile backsplash and baseboards."
            ),
            "required_fix": (
                "Detail the commercial fridge (split double doors, gaskets, handles, top louvered grille), 6-burner "
                "range (cast-iron grates, knobs, stainless oven door & handle), baffle-filtered hood, recessed double-"
                "bowl stainless sink with gooseneck faucet, paneled cabinet doors/drawers, subway-tile backsplash, "
                "quarry-tile floor grid, cased interior window trim, and continuous baseboards."
            ),
        },
        {
            "id": "R01-F05",
            "severity": "major",
            "scope": "interior",
            "location": "North Wing Rooms (Fellowship, Preschool, Pastor's Study, Conference, ADA Restrooms) & SE Sacristy (r01_int_05, r01_int_07, probe_07, probe_08)",
            "summary": "Exposed interior brick window jambs, missing baseboards everywhere in North/SE wings, unlit/unrendered ADA restrooms, and placeholder study/preschool props.",
            "details": (
                "Interior window jambs in Preschool and Kitchen expose raw exterior red-brown brick with zero interior "
                "casings/sills (r01_int_07, probe_05); baseboards are absent across Fellowship Hall, Kitchen, Preschool, "
                "Pastor's Study, Conference Room, Restrooms, SE Sacristy, and rear Sanctuary walls; Pastor's Study "
                "(probe_08) stocks bookshelves with giant preschool toy cubes and uses blank grey monolith boxes for file "
                "cabinets; Preschool has a flat white sheet 'rug' and bare walls; Fellowship Hall has an unframed white "
                "rectangle 'whiteboard' and blank buffet box; and the two ADA restrooms have 0 ceiling lights and 0 "
                "rendered verification views."
            ),
            "required_fix": (
                "Add interior wood/drywall window casings & sills around all North Wing & SE Annex windows, continuous "
                "baseboards across every room, books & multi-drawer file cabinets with pulls + framed wall art in "
                "Pastor's Study, framed whiteboard/decor/cabinet doors in Fellowship Hall, colorful rug & wall charts in "
                "Preschool, ceiling lights + detailed recessed sinks/mirrors/stalls/grab bars/tile floors in both ADA "
                "restrooms, and include ADA restroom & Pastor's Study renders in revision_r02."
            ),
        },
        {
            "id": "R01-F06",
            "severity": "minor",
            "scope": "interior",
            "location": "Sanctuary Ceiling Fan (-3.66, 2084.4, 4.97), Banner Rods (z=3.33), Pulpit Bible (r01_int_03), Peace Lilies (r01_int_02), Narthex Columns (probe_03)",
            "summary": "4 Sanctuary items float 18.0-23.6 mm; flat-block pulpit Bible & crude paper-cone peace lilies; Narthex columns encroach on entry door edges.",
            "details": (
                "Independent 18 mm floating audit flagged 4 Sanctuary assemblies (ceiling fan downrod 23.6 mm below the "
                "glulam ridge beam, and 3 oak banner rods 18.0 mm off the walls); the pulpit Bible is a plain white "
                "rectangular brick block (r01_int_03) instead of an open Bible with crimson/gold ribbons; altar peace "
                "lilies read as flat mint rectangles with pointy white cones (r01_int_02); and the two Narthex balcony "
                "columns sit right against the entry door sidelight edges (probe_03)."
            ),
            "required_fix": (
                "Extend the ceiling fan downrod canopy flush into the glulam ridge beam and add wall brackets to all "
                "banner rods so floating_gt_18mm == 0; model an open angled-page pulpit Bible with gold/crimson ribbons "
                "and fuller dark-green peace lilies; shift Narthex balcony columns slightly clear of the entry door "
                "glazing."
            ),
        },
    ]

    sat4 = insp["sat"]["results"]["4mm"]
    sat6 = insp["sat"]["results"]["6mm"]
    sat_zero = (
        sat4["diff_mat"]["sameN"] == 0
        and sat4["cross_obj_same_mat"]["sameN"] == 0
        and sat4["same_obj_same_mat"]["sameN"] == 0
        and sat6["diff_mat"]["sameN"] == 0
        and sat6["cross_obj_same_mat"]["sameN"] == 0
        and sat6["same_obj_same_mat"]["sameN"] == 0
    )

    gates = {
        "fresh_open_blender_5_3": True,
        "sha256_verified": insp["sha256_matches_expected"],
        "scene_collection_root_contract": (
            insp["contract"]["root_ok"]
            and insp["contract"]["scenes"] == ["Building_massing_redeemer_lutheran_church_2e5ce2f"]
            and insp["contract"]["collections"] == ["Asset_massing_redeemer_lutheran_church_2e5ce2f"]
            and len(insp["contract"]["unparented"]) == 0
            and len(insp["contract"]["stray"]) == 0
        ),
        "zero_missing_or_unpacked_images": len(insp["contract"]["unpacked_imgs"]) == 0 and len(insp["contract"]["packed_imgs"]) == 5,
        "zero_stray_cameras_fonts_libraries": (
            insp["contract"]["cameras"] == 0 and insp["contract"]["fonts"] == 0 and insp["contract"]["libs"] == 0
        ),
        "all_lights_invisible_to_camera": len(insp["contract"]["bad_lights"]) == 0,
        "zero_flat_2node_materials": len(insp["flat_2node_materials"]) == 0,
        "zero_sat_coplanar_4mm_6mm": sat_zero,
        "zero_inverted_closed_shells": insp["normals"]["inverted_total"] == 0,
        "zero_floating_groups_gt18mm": insp["floating"]["floating_gt_18mm"] == 0,
        "zero_sky_leaks_and_stair_collisions": False,
        "all_gates_pass": False,
    }

    result = {
        "building_id": "massing_redeemer_lutheran_church_2e5ce2f",
        "revision": "revision_r01",
        "review_revision": "review_r01",
        "asset_path": "modular/buildings/massing_redeemer_lutheran_church_2e5ce2f.blend",
        "asset_sha256": insp["asset_sha256"],
        "reviewer": "verifier-1 (Independent Visual Reviewer #1, Gemini)",
        "reviewed_at": datetime.now(timezone.utc).isoformat(),
        "score": overall_score,
        "exterior_score": exterior_score,
        "interior_score": interior_score,
        "max_score": 10.0,
        "criteria": criteria,
        "interior_criteria": interior_criteria,
        "evidence": {
            "reference_sources": [
                "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/sources/README.md",
                "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/sources/esri_z20_building_zoom.png",
                "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/sources/esri_osm_overlay.png",
                "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/sources/redeemer_blog_DSC00622.jpg",
                "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/sources/redeemer_home_02_2018.jpg",
                "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/sources/redeemer_services_banner.jpg",
                "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/sources/redeemer_sermons_Pulpit1.jpg",
                "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/sources/redeemer_services_DSC03193.jpg",
                "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/sources/redeemer_home_01_DSC03217.jpg",
                "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/sources/redeemer_home_03_DSC03321.jpg",
            ],
            "independent_audit_report": "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/review_r01/inspection_report.json",
            "independent_audit_script": "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/review_r01/inspect_and_render.py",
        },
        "reviewed_views": {
            "builder_exterior_renders": [
                "revision_r01/renders/r01_ext_01_sw_prow_hero.png",
                "revision_r01/renders/r01_ext_02_west_salisbury.png",
                "revision_r01/renders/r01_ext_03_south_lindberg.png",
                "revision_r01/renders/r01_ext_04_ne_chancel.png",
                "revision_r01/renders/r01_ext_05_north_parking.png",
                "revision_r01/renders/r01_ext_06_aerial_top.png",
            ],
            "builder_interior_renders": [
                "revision_r01/renders/r01_int_01_sanctuary_hero.png",
                "revision_r01/renders/r01_int_02_altar_closeup.png",
                "revision_r01/renders/r01_int_03_pulpit_reverse.png",
                "revision_r01/renders/r01_int_04_narthex_balcony.png",
                "revision_r01/renders/r01_int_05_fellowship_hall.png",
                "revision_r01/renders/r01_int_06_kitchen.png",
                "revision_r01/renders/r01_int_07_preschool.png",
                "revision_r01/renders/r01_cut_01_plan_cutaway.png",
            ],
            "independent_verification_probes": [
                "review_r01/renders/probe_01_ext_sw_prow_hero.png",
                "review_r01/renders/probe_02_ext_west_north_wing.png",
                "review_r01/renders/probe_03_int_balcony_stair_and_rafters.png",
                "review_r01/renders/probe_04_int_choir_balcony_top.png",
                "review_r01/renders/probe_05_int_kitchen_monoliths.png",
                "review_r01/renders/probe_06_int_ada_restroom.png",
                "review_r01/renders/probe_07_int_se_sacristy.png",
                "review_r01/renders/probe_08_int_pastor_study.png",
            ],
        },
        "findings": findings,
        "uncertainties": [
            "North Wing and SE Annex interior room partitions are informed by exterior window rhythms and church program descriptions because no published floorplan exists; the Main Sanctuary, Chancel, and SW Prow match official redeemerwlin.org photography directly."
        ],
        "gates": gates,
        "acceptance_threshold": 10.0,
        "threshold_approval": False,
        "accepted": False,
    }

    with open(RESULT_PATH, "w") as f:
        json.dump(result, f, indent=2)
    print(f"Wrote {RESULT_PATH}: ext={exterior_score}/10, int={interior_score}/10, overall={overall_score}/10, accepted={result['accepted']}")


if __name__ == "__main__":
    main()
