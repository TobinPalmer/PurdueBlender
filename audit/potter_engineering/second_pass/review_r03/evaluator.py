#!/usr/bin/env python3
"""Independent second-pass visual review evaluator for Potter Engineering (r03)."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
ASSET_REL = "modular/buildings/potter_engineering.blend"
EXPECTED_SHA = "0d24efae659cf49a2068bbe862b475338b885b87de06126b770ed5cc8268558a"
OUT_JSON = Path(__file__).resolve().parent / "result.json"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_criteria(criteria: dict) -> float:
    total = 0.0
    for key, c in criteria.items():
        ded = round(sum(d["points"] for d in c["deductions"]), 4)
        expected_awarded = round(c["max"] - ded, 4)
        assert abs(c["awarded"] - expected_awarded) < 1e-6, (
            f"{key}: awarded {c['awarded']} != max {c['max']} - ded {ded}"
        )
        total += c["awarded"]
    return round(total, 4)


def main() -> None:
    asset_path = REPO_ROOT / ASSET_REL
    actual_sha = sha256_file(asset_path)
    sha_matches = actual_sha == EXPECTED_SHA

    criteria = {
        "windows_openings": {
            "label": "Windows and openings",
            "max": 3.0,
            "awarded": 2.15,
            "deductions": [
                {
                    "points": 0.25,
                    "reason": "Precast F2/F3 horizontal windows (0.85 m wide) are noticeably narrower than in the reference photographs, where each window spans nearly the full clear width between vertical precast fins (~1.2-1.3 m) under a deeper projecting brow/hood.",
                    "evidence": "research/second_pass/buildings/potter_engineering/sources/streetview_northwest_loading_2017.png, study_2016_terrace_panels.jpeg",
                    "view": "audit/potter_engineering/second_pass/r03/comparisons/cmp_sv_northwest_loading_2017.jpg, cmp_study_terrace_panels.jpg, details/glz_east_upper_rows.jpg"
                },
                {
                    "points": 0.20,
                    "reason": "NW brick wall above the loading dock (y=42) models three tiny horizontal square slits per floor (F2, F3), whereas the 2017 Street View photo clearly shows two vertical rectangular windows per floor.",
                    "evidence": "research/second_pass/buildings/potter_engineering/sources/streetview_northwest_loading_2017.png",
                    "view": "audit/potter_engineering/second_pass/r03/comparisons/cmp_sv_northwest_loading_2017.jpg, northwest.jpg"
                },
                {
                    "points": 0.15,
                    "reason": "NW loading dock wall omits the large overhead roll-up loading/garage door clearly visible beside the pedestrian doorway in the 2016 loading-dock reference photo, showing solid blank brick instead.",
                    "evidence": "research/second_pass/buildings/potter_engineering/sources/study_2016_loading_dock.jpeg",
                    "view": "audit/potter_engineering/second_pass/r03/comparisons/cmp_study_loading_dock.jpg"
                },
                {
                    "points": 0.15,
                    "reason": "NE and SE D-tower east-wall window slots render as overly tall, razor-thin vertical slits (~2 m x 0.12 m) instead of the shorter rectangular slots (~0.8-1.0 m x 0.35 m) shown in reference photos; spurious small F1 square windows appear on the north/south corner returns beneath the precast corner wrap.",
                    "evidence": "audit/potter_engineering/second_pass/sources/purdue_exterior_full_potr_dscf1157.jpg, ecn_cam68_2020_potter_ne_tower_4kcrop.jpg; research/second_pass/buildings/potter_engineering/sources/streetview_southeast_entry_2017.png",
                    "view": "audit/potter_engineering/second_pass/r03/comparisons/cmp_purdue_exterior.jpg, cmp_sv_southeast_entry_2017.jpg, details/ent_NE_entrance.jpg, details/ent_SE_entrance.jpg"
                },
                {
                    "points": 0.10,
                    "reason": "Residual exterior reference coverage gaps: no ground-level west elevation photo (relying on distant ~240 m cam18), no east or north penthouse photographs, and weak coverage of the SW rounded stair enclosure 1S05.",
                    "evidence": "audit/potter_engineering/second_pass/coverage_matrix.md",
                    "view": "audit/potter_engineering/second_pass/r03/west.jpg, southwest.jpg, northeast.jpg"
                }
            ],
            "notes": "Correct: precast module counts (N 18, E 30, S 14, W 14, S-projection 2), two upper window rows (F2, F3), east F1 3 full-bay Malott Commons storefronts + 8 small windows + blank bays matching DSCF1157, south F1 7 storefront bays, west brick wall window triplets (F1-F3), north F3 window AC units, and removal of erroneous curve slots on both D-towers."
        },
        "signature_architecture": {
            "label": "Signature architecture",
            "max": 2.5,
            "awarded": 1.60,
            "deductions": [
                {
                    "points": 0.35,
                    "reason": "Spurious ~1.5 m wide recessed cream precast corner wraps appear on BOTH the north face (NE corner) and south face (SE corner) beside the brick entrance bays; every real photograph shows solid red brick extending all the way to the NE and SE corners.",
                    "evidence": "audit/potter_engineering/second_pass/sources/archives_166_potter_ne_entrance.jpg, ecn_cam68_2020_potter_ne_tower_4kcrop.jpg, purdue_exterior_full_potr_dscf1157.jpg; research/second_pass/buildings/potter_engineering/sources/streetview_southeast_entry_2017.png",
                    "view": "audit/potter_engineering/second_pass/r03/comparisons/cmp_archives_166.jpg, cmp_ecn_cam68_ne_2020.jpg, cmp_purdue_exterior.jpg, details/ent_NE_entrance.jpg, details/ent_SE_entrance.jpg"
                },
                {
                    "points": 0.25,
                    "reason": "NW loading dock canopy places heavy square concrete columns directly across the open loading dock front, whereas the 2016 study photo shows a clear-span/cantilevered dock canopy with deeply coffered precast fascia panels and a sloped ramp with bollards; NE and SE canopy fascias also flatten recessed precast coffers to thin score lines.",
                    "evidence": "research/second_pass/buildings/potter_engineering/sources/study_2016_loading_dock.jpeg, study_2016_ramp.jpeg; audit/potter_engineering/second_pass/sources/ecn_cam68_2020_potter_ne_tower_4kcrop.jpg",
                    "view": "audit/potter_engineering/second_pass/r03/comparisons/cmp_study_loading_dock.jpg, cmp_ecn_cam68_ne_2020.jpg, details/ent_NE_entrance.jpg, details/ent_SE_entrance.jpg"
                },
                {
                    "points": 0.20,
                    "reason": "N-S penthouse strip models a tall red-brick base skirt occupying roughly the lower third of the penthouse height, making the cream ribbed precast band too squat compared to ecn_cam18_2015_potter_west_full.jpg where the deeply fluted cream precast fins descend nearly to the main roof.",
                    "evidence": "audit/potter_engineering/second_pass/sources/ecn_cam18_2015_potter_west_full.jpg",
                    "view": "audit/potter_engineering/second_pass/r03/comparisons/cmp_ecn_cam18_west_2015.jpg, northeast.jpg, southeast.jpg"
                },
                {
                    "points": 0.10,
                    "reason": "North red sloped metal enclosure reads as a tall vertical red box with a short sloped cap rather than the bright red standing-seam sloped enclosure descending nearly to grade; SE entrance steps sit awkwardly against a flat ground plane without the raised terrace transition seen in reference photos.",
                    "evidence": "research/second_pass/buildings/potter_engineering/sources/streetview_northwest_loading_2017.png, study_2016_ramp.jpeg; audit/potter_engineering/second_pass/sources/purdue_exterior_full_potr_dscf1157.jpg",
                    "view": "audit/potter_engineering/second_pass/r03/comparisons/cmp_sv_northwest_loading_2017.jpg, cmp_purdue_exterior.jpg, details/ent_SE_entrance.jpg"
                }
            ],
            "notes": "Correct: D-shaped brick stair towers (NE 1S02, SE 1S01), vertical-fin precast facade system, south-projection precast insert strip, T-shaped penthouse with brick west arm, NE/SE canopies supported on tower wall + brick corner pier, west plaza deck, and SW rounded stair 1S05."
        },
        "proportions_massing_roof": {
            "label": "Proportions, massing and roof",
            "max": 2.0,
            "awarded": 1.85,
            "deductions": [
                {
                    "points": 0.10,
                    "reason": "Oversized low-poly green lollipop trees (west plaza) and sphere bushes (west planter and NE entrance) are embedded inside the building asset, obscuring the west F1 triplet windows in oblique views and violating the no-site-landscaping rule.",
                    "evidence": "audit/second_pass_rossen_next30/AGENT_BRIEF.md (section 5); modular/AGENTS.md",
                    "view": "audit/potter_engineering/second_pass/r03/southwest.jpg, northwest.jpg, eye_west.jpg, details/glz_west_room141.jpg, details/ent_NE_entrance.jpg"
                },
                {
                    "points": 0.05,
                    "reason": "Rooftop exhaust fan stacks read slightly heavier/thicker than the slender galvanized exhaust fans and duct manifolds visible in ecn_cam68_2020.",
                    "evidence": "audit/potter_engineering/second_pass/sources/ecn_cam68_2020_potter_ne_tower_4kcrop.jpg, indianamap_ortho_potter_2023.jpg",
                    "view": "audit/potter_engineering/second_pass/r03/comparisons/cmp_ecn_cam68_ne_2020.jpg, roof.jpg, northeast.jpg"
                }
            ],
            "notes": "Verified strong overall massing, GIS FID 864 footprint agreement, LiDAR roof/parapet/tower/penthouse heights (13.41/14.3/17.2/18.3 m), west precast fin offset (x=8.294), 26 ortho-matched roof units + 3 hatches, and z_min=0.0."
        },
        "materials_colour": {
            "label": "Materials and colour",
            "max": 1.5,
            "awarded": 1.35,
            "deductions": [
                {
                    "points": 0.10,
                    "reason": "Precast concrete reads overly smooth and uniform with a slight cool shadow cast lacking weathered precast panel-joint and aggregate texture; north red metal enclosure is overly dark maroon compared to the bright crimson red in 2017 Street View.",
                    "evidence": "research/second_pass/buildings/potter_engineering/sources/study_2016_terrace_panels.jpeg, streetview_northwest_loading_2017.png",
                    "view": "audit/potter_engineering/second_pass/r03/comparisons/cmp_study_terrace_panels.jpg, cmp_sv_northwest_loading_2017.jpg, details/glz_east_upper_rows.jpg"
                },
                {
                    "points": 0.05,
                    "reason": "Rooftop exhaust units and canopy fascias share flat uniform matte grey shading without metallic or concrete surface differentiation.",
                    "evidence": "audit/potter_engineering/second_pass/sources/ecn_cam68_2020_potter_ne_tower_4kcrop.jpg",
                    "view": "audit/potter_engineering/second_pass/r03/northeast.jpg, details/ent_SE_entrance.jpg"
                }
            ],
            "notes": "Warm red-brown brick tone, cream precast base hue, dark bronze mullions, and grey roof membrane align well with Purdue references."
        },
        "consistency": {
            "label": "Consistency across views",
            "max": 1.0,
            "awarded": 0.85,
            "deductions": [
                {
                    "points": 0.15,
                    "reason": "SE entrance closeup (ent_SE_entrance) reveals a visible daylight sky gap between the canopy roof and precast corner overhang; match_study_ramp is mis-aimed at the south storefront instead of the SE ramp/canopy; low-poly green trees/bushes clash visually across multiple views.",
                    "evidence": "research/second_pass/buildings/potter_engineering/sources/study_2016_ramp.jpeg",
                    "view": "audit/potter_engineering/second_pass/r03/details/ent_SE_entrance.jpg, comparisons/cmp_study_ramp.jpg, southwest.jpg, details/glz_west_room141.jpg"
                }
            ],
            "notes": "Clean coplanar resolution and well-balanced through-glazing appearance (glz_south_storefront, glz_east_upper_rows, glz_north_upper_rows) with zero interior blowout or slabs crossing windows."
        }
    }

    interior_criteria = {
        "floor_levels_slabs": {
            "label": "Floor levels and slabs agree with openings and floor counts",
            "max": 3.0,
            "awarded": 2.95,
            "deductions": [
                {
                    "points": 0.05,
                    "reason": "SE tower stair view (int_tower_SE_stair) shows a dark gap strip along the top landing edge, and penthouse stair 4S04 lacks a dedicated interior verification view.",
                    "evidence": "Visual inspection of r03 interior renders and sections",
                    "view": "audit/potter_engineering/second_pass/r03/details/int_tower_SE_stair.jpg, details/section_x13_look_east.jpg"
                }
            ],
            "notes": "Verified across 4 vertical sections and 3 floor plan cuts: F1 +0.61, F2 +4.88, F3 +9.14, roof +13.41, penthouse 17.2/18.3, 2.75 m ceiling height cleanly clear of all window openings with 1.52 m structural/plenum zone behind solid precast spandrels; Basement (-4.06) and Mezzanine M060 (-1.72) properly documented as below-grade scope exclusions."
        },
        "layout_evidence": {
            "label": "Layout follows evidence (estimates plausible, consistent and labelled)",
            "max": 3.0,
            "awarded": 2.40,
            "deductions": [
                {
                    "points": 0.25,
                    "reason": "Geometry collision in Room 205 (int_room205_vignette_F2): an interior partition wall slices directly through the preserved first-pass Room 205 red-orange lab cabinetry, countertop, and upper cabinet.",
                    "evidence": "audit/potter_engineering/second_pass/sources/study2016_potr_labs_interior_sheet.jpg (p.221 POTR 205)",
                    "view": "audit/potter_engineering/second_pass/r03/details/int_room205_vignette_F2.jpg"
                },
                {
                    "points": 0.20,
                    "reason": "Room 141 SMART Lab drone arena placement contradicts the reference photo (dronearena.png), which encloses the northern west-wall window triplet (y=28.6-30.4) and brick pilaster; r03 shifts the arena north of those windows (y=30.9-35.15) and places desks under them instead.",
                    "evidence": "audit/potter_engineering/second_pass/sources/smartlab_potr141_interior_sheet.jpg (dronearena.png); research/second_pass/buildings/potter_engineering/interior_layout.md (line 70)",
                    "view": "audit/potter_engineering/second_pass/r03/details/int_room141_pool_arena_F1.jpg, comparisons/cmp_plan_first.jpg"
                },
                {
                    "points": 0.15,
                    "reason": "Roughly 25 central laboratory and office rooms across F2 and F3 remain completely unfurnished empty shells (only perimeter offices, K.S. Fu 234, and Room 205 have furnishings), alongside minor hand-trace partition residuals (e.g., F1 Room 158 west wall ~2 m off, simplified 171-173 restrooms).",
                    "evidence": "audit/potter_engineering/second_pass/sources/plan2016_second_registered_local.jpg, plan2016_third_registered_local.jpg; audit/potter_engineering/second_pass/discrepancy_checklist.md (item 28)",
                    "view": "audit/potter_engineering/second_pass/r03/comparisons/cmp_plan_first.jpg, cmp_plan_second.jpg, cmp_plan_third.jpg"
                }
            ],
            "notes": "Very strong overall adherence to the registered 2016 existing-condition plans across F1, F2, and F3 (corridors, Malott Commons 102+1H01 open alcove, Room 141, Area 160, K.S. Fu 234, NW stair/elevator core, and D-towers), with clear [E]/[M]/[Est] tagging."
        },
        "signature_spaces": {
            "label": "Signature interior spaces",
            "max": 2.0,
            "awarded": 1.65,
            "deductions": [
                {
                    "points": 0.20,
                    "reason": "Placeholder-grade blocky furniture in signature spaces: Malott Commons lobby sofas are plain solid L-extruded boxes and the coffee table is a plain brown cube; K.S. Fu Room 234 chairs are flat L-slabs; Room 141's netted drone arena reads as a rigid thick steel cage and the Intex pool as a stiff white rectangular box instead of soft netting and a rounded-corner frame pool.",
                    "evidence": "audit/potter_engineering/second_pass/sources/smartlab_potr141_interior_sheet.jpg",
                    "view": "audit/potter_engineering/second_pass/r03/details/int_malott_commons_F1.jpg, details/int_ksfu_room234_F2.jpg, details/int_room141_pool_arena_F1.jpg"
                },
                {
                    "points": 0.10,
                    "reason": "D-tower stairwell (int_tower_SE_stair) renders smooth plain painted walls rather than the documented exposed-aggregate concrete/masonry wall finish (2016 study pp. 159, 188).",
                    "evidence": "research/second_pass/buildings/potter_engineering/interior_layout.md (lines 18, 121, 130)",
                    "view": "audit/potter_engineering/second_pass/r03/details/int_tower_SE_stair.jpg"
                },
                {
                    "points": 0.05,
                    "reason": "Documented exposed raw concrete two-way waffle-slab ceilings with suspended strip fluorescents in labs 254, 256, and 337 (study pp. 232-242) are not modelled; uniform dropped acoustic tiles are used everywhere.",
                    "evidence": "audit/potter_engineering/second_pass/sources/study2016_potr_labs_interior_sheet.jpg (pp. 232, 233, 242)",
                    "view": "audit/potter_engineering/second_pass/r03/details/section_y27_look_north.jpg, details/section_x13_look_east.jpg"
                }
            ],
            "notes": "All five documented signature spaces are built and rendered: Room 141 SMART Lab, Malott Commons (102+1H01), K.S. Fu Room 234, terrazzo F1 corridors, and D-shaped stair towers."
        },
        "materials_lighting_glazing": {
            "label": "Interior materials, ceilings and lighting; nothing wrong through glazing",
            "max": 2.0,
            "awarded": 1.85,
            "deductions": [
                {
                    "points": 0.10,
                    "reason": "SE tower stairwell (int_tower_SE_stair) is underlit on the lower flight with a dark black edge at the top landing; corridors (int_corridor_F1_east, int_corridor_F1_north) have bare uniform walls lacking door hardware and the documented gold-on-black room plaques.",
                    "evidence": "audit/potter_engineering/second_pass/sources/study2016_potr_labs_interior_sheet.jpg (p.243)",
                    "view": "audit/potter_engineering/second_pass/r03/details/int_tower_SE_stair.jpg, details/int_corridor_F1_east.jpg"
                },
                {
                    "points": 0.05,
                    "reason": "West Room 141 exterior glazing close-up (glz_west_room141) is partially obstructed by low-poly green bush blobs in the exterior planter.",
                    "evidence": "audit/second_pass_rossen_next30/AGENT_BRIEF.md (section 5)",
                    "view": "audit/potter_engineering/second_pass/r03/details/glz_west_room141.jpg"
                }
            ],
            "notes": "Balanced interior lighting with zero exterior blowout through glazing (glz_south_storefront, glz_east_upper_rows, glz_north_upper_rows); accurate F1 terrazzo, Room 141 tan parquet carpet, 2x4 ceiling grids, oak corridor doors in dark frames, and red-orange lab casework in Room 205."
        }
    }

    ext_score = check_criteria(criteria)
    int_score = check_criteria(interior_criteria)

    gates = {
        "identity": {
            "result": "pass" if sha_matches else "fail",
            "evidence": f"Disk SHA-256 of {ASSET_REL} verified as {actual_sha} (real 1.48 MB .blend, not LFS pointer), matching status.json, r03/fresh_open.json, r03/render_meta.json, and r03/build_report.json."
        },
        "reference_coverage": {
            "result": "pass",
            "evidence": "All four exterior elevations, 2023 IndianaMap ortho, 2018 LiDAR, GIS FID 864 footprint, registered 2016 existing-condition CAD floor plans (all levels), SMART Lab Room 141 photos, and 2016 study lab interior photos are documented; residual gaps (ground-level west view, east/north penthouse, Malott/Fu interior photos) are logged and penalized."
        },
        "no_unresolved_material_discrepancy": {
            "result": "fail",
            "evidence": "Material discrepancies remain unresolved in r03: (1) spurious ~1.5 m wide cream precast corner wraps on both NE and SE faces where photos show solid brick to the corners; (2) obstructive concrete columns blocking the clear-span NW loading dock plus missing overhead roll-up door; (3) NW brick wall y=42 shows 3 tiny slits instead of 2 rectangular windows per floor; (4) precast F2/F3 windows are noticeably narrower than reference bays; (5) N-S penthouse strip has an overly tall red-brick base skirt; (6) embedded site lollipop trees/bushes obscure west F1 windows; (7) interior partition wall slices through Room 205 lab cabinetry."
        },
        "reopen": {
            "result": "pass",
            "evidence": "audit/potter_engineering/second_pass/r03/fresh_open.json confirms fresh open in Blender 5.2.3 LTS on exact SHA 0d24efae659cf49a2068bbe862b475338b885b87de06126b770ed5cc8268558a (scene_present true, 167 objects, 165 meshes)."
        },
        "collection": {
            "result": "pass",
            "evidence": "r03/fresh_open.json confirms collection_present true (Asset_potter_engineering), root_present true, root_is_identity true."
        },
        "portability": {
            "result": "pass",
            "evidence": "r03/fresh_open.json confirms linked_libraries [], external_images [], objects_without_material []."
        },
        "no_footprint_regression": {
            "result": "pass",
            "evidence": "r03/fresh_open.json world_bounds x [0.36, 58.804], y [-8.065, 59.37], z [0.0, 18.98] match Purdue GIS FID 864 and 2018 LiDAR with zero below-grade geometry."
        }
    }

    failed_gates = [k for k, v in gates.items() if v["result"] != "pass"]
    all_gates_pass = len(failed_gates) == 0
    threshold = 10.0
    int_accepted = int_score >= threshold
    accepted = (ext_score >= threshold) and int_accepted and all_gates_pass

    findings = [
        {
            "facade_or_feature": "NE and SE building corners (north and south faces east of D-towers)",
            "problem": "A spurious ~1.5 m wide recessed cream precast bay wraps around onto both the north face (NE corner) and south face (SE corner), with small spurious F1 corner windows below and a daylight gap above the SE canopy (cmp_archives_166, cmp_ecn_cam68_ne_2020, cmp_purdue_exterior, ent_NE_entrance, ent_SE_entrance).",
            "required_correction": "Extend solid red-brick cladding all the way to the NE and SE corners on the north and south faces (showing only the thin precast edge return), remove the spurious F1 return windows, and seal the canopy-to-overhang junction.",
            "priority": "high"
        },
        {
            "facade_or_feature": "NW loading dock canopy and wall (x 6-18.3, y 42-46.5)",
            "problem": "Heavy square concrete columns block the front of the open loading dock, the large overhead roll-up garage door is missing (solid blank brick), and fascia coffers are flattened to thin score lines (cmp_study_loading_dock).",
            "required_correction": "Remove the intermediate dock-front columns so the canopy is clear-span/cantilevered, add the overhead roll-up loading door next to the pedestrian entry, add the sloped dock walkway/rail, and recess the precast fascia panels.",
            "priority": "high"
        },
        {
            "facade_or_feature": "F2 Room 205 lab vignette (interior)",
            "problem": "A partition wall slices directly through the preserved first-pass red-orange lab base/upper cabinetry and countertop (int_room205_vignette_F2).",
            "required_correction": "Realign the Room 205 partition or reposition the lab vignette cabinetry cleanly against the room wall with zero intersection.",
            "priority": "high"
        },
        {
            "facade_or_feature": "Precast F2/F3 upper window widths & brow hoods (all precast faces)",
            "problem": "Modeled windows (0.85 m wide) leave wide blank margins between precast fins, whereas reference photos (cmp_sv_northwest_loading_2017, cmp_study_terrace_panels) show windows spanning nearly the full bay width (~1.2-1.3 m) beneath a deeper projecting brow.",
            "required_correction": "Widen the F2/F3 precast window openings and deepen the overhead precast brow/hood to match the reference bay proportions.",
            "priority": "high"
        },
        {
            "facade_or_feature": "NW brick wall above loading dock (y=42) & D-tower east-wall slots",
            "problem": "Brick wall above the dock models 3 tiny horizontal slits per floor instead of 2 vertical rectangular windows (cmp_sv_northwest_loading_2017); NE/SE D-tower east-wall slots are overly tall razor-thin slits instead of shorter rectangular openings (cmp_purdue_exterior).",
            "required_correction": "Replace the 3 slits on y=42 with 2 vertical rectangular windows at F2 and F3; shorten and slightly widen the D-tower east-wall F2/F3 slots.",
            "priority": "medium"
        },
        {
            "facade_or_feature": "Rooftop N-S penthouse cladding & north red metal enclosure",
            "problem": "N-S penthouse strip has a tall red-brick base skirt making the cream ribbed precast band too squat (cmp_ecn_cam18_west_2015); north red metal lean-to is a tall vertical box with a short top slope rather than a bright red sloped standing-seam enclosure descending nearly to grade.",
            "required_correction": "Extend the ribbed cream precast fins and deeper flutes closer to the main roof slab (minimizing the brick skirt) and re-profile the north red metal enclosure with a longer bright-red standing-seam slope.",
            "priority": "medium"
        },
        {
            "facade_or_feature": "Embedded site foliage (west plaza trees & bushes, NE entrance bushes)",
            "problem": "Low-poly green lollipop trees and sphere bushes inside the building asset obscure the west F1 triplet windows in oblique views and violate the no-site-landscaping rule.",
            "required_correction": "Remove all trees and shrubbery meshes from the building asset (keep only architectural planters/curbs).",
            "priority": "medium"
        },
        {
            "facade_or_feature": "Room 141 arena placement, F2/F3 central rooms, and interior finishes",
            "problem": "Room 141 drone arena is shifted north of the northern west-wall window triplet (contradicting dronearena.png) and reads as a rigid steel cage; ~25 central F2/F3 rooms are empty; D-tower stairwells lack exposed-aggregate walls; labs 254/256/337 lack exposed waffle-slab ceilings; Malott/Fu seating is blocky.",
            "required_correction": "Shift Room 141 arena south to enclose the northern window triplet with finer dark netting, add basic lab/office furniture to central F2/F3 rooms, apply exposed-aggregate shading in D-towers and waffle-slab ceilings in 254/256/337, and refine lounge/seminar seating.",
            "priority": "medium"
        }
    ]

    interior_findings = [
        f for f in findings
        if any(k in f["facade_or_feature"].lower() for k in ("interior", "room 205", "room 141"))
    ]

    result = {
        "building_id": "potter_engineering",
        "revision": "r03",
        "asset_path": ASSET_REL,
        "asset_sha256": actual_sha,
        "reviewer": "rev-w1-b (independent visual reviewer)",
        "reviewed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "review_type": "primary",
        "review_mode": "exterior_and_interior",
        "score": ext_score,
        "exterior_score": ext_score,
        "interior_score": int_score,
        "max_score": 10,
        "criteria": criteria,
        "interior": {
            "score": int_score,
            "max_score": 10,
            "criteria": interior_criteria,
            "findings": interior_findings,
            "evidence": [
                "audit/potter_engineering/second_pass/sources/plan2016_first_registered_local.jpg",
                "audit/potter_engineering/second_pass/sources/plan2016_second_registered_local.jpg",
                "audit/potter_engineering/second_pass/sources/plan2016_third_registered_local.jpg",
                "audit/potter_engineering/second_pass/sources/smartlab_potr141_interior_sheet.jpg",
                "audit/potter_engineering/second_pass/sources/study2016_potr_labs_interior_sheet.jpg",
                "research/second_pass/buildings/potter_engineering/interior_layout.md"
            ],
            "reviewed_views": [
                "audit/potter_engineering/second_pass/r03/comparisons/cmp_plan_first.jpg",
                "audit/potter_engineering/second_pass/r03/comparisons/cmp_plan_second.jpg",
                "audit/potter_engineering/second_pass/r03/comparisons/cmp_plan_third.jpg",
                "audit/potter_engineering/second_pass/r03/details/int_room141_pool_arena_F1.jpg",
                "audit/potter_engineering/second_pass/r03/details/int_room141_potr_lab_F1.jpg",
                "audit/potter_engineering/second_pass/r03/details/int_malott_commons_F1.jpg",
                "audit/potter_engineering/second_pass/r03/details/int_ksfu_room234_F2.jpg",
                "audit/potter_engineering/second_pass/r03/details/int_room205_vignette_F2.jpg",
                "audit/potter_engineering/second_pass/r03/details/int_area160_workshop_F1.jpg",
                "audit/potter_engineering/second_pass/r03/details/int_corridor_F1_east.jpg",
                "audit/potter_engineering/second_pass/r03/details/int_tower_SE_stair.jpg",
                "audit/potter_engineering/second_pass/r03/details/section_x13_look_east.jpg",
                "audit/potter_engineering/second_pass/r03/details/section_y27_look_north.jpg"
            ],
            "scope_exclusions": [
                "Basement (-4.06 m) and Mezzanine M060 (-1.72 m inside B060A): fully below grade, documented in research/second_pass/buildings/potter_engineering/interior_layout.md under 'Below grade (not modelled: sp_render ground constraint)'."
            ],
            "accepted": int_accepted
        },
        "evidence": [
            "audit/potter_engineering/second_pass/sources/archives_166_potter_ne_entrance.jpg",
            "audit/potter_engineering/second_pass/sources/ecn_cam18_2015_potter_west_full.jpg",
            "audit/potter_engineering/second_pass/sources/ecn_cam68_2020_potter_ne_tower_4kcrop.jpg",
            "audit/potter_engineering/second_pass/sources/purdue_exterior_full_potr_dscf1157.jpg",
            "audit/potter_engineering/second_pass/sources/indianamap_ortho_potter_2023.jpg",
            "audit/potter_engineering/second_pass/sources/smartlab_potr141_interior_sheet.jpg",
            "audit/potter_engineering/second_pass/sources/study2016_potr_labs_interior_sheet.jpg",
            "audit/potter_engineering/second_pass/sources/plan2016_first_registered_local.jpg",
            "audit/potter_engineering/second_pass/sources/plan2016_second_registered_local.jpg",
            "audit/potter_engineering/second_pass/sources/plan2016_third_registered_local.jpg",
            "research/second_pass/buildings/potter_engineering/sources/streetview_north_panels_2017.png",
            "research/second_pass/buildings/potter_engineering/sources/streetview_northwest_loading_2017.png",
            "research/second_pass/buildings/potter_engineering/sources/streetview_southeast_entry_2017.png",
            "research/second_pass/buildings/potter_engineering/sources/streetview_south_distant_2017.png",
            "research/second_pass/buildings/potter_engineering/sources/study_2016_loading_dock.jpeg",
            "research/second_pass/buildings/potter_engineering/sources/study_2016_terrace_panels.jpeg",
            "research/second_pass/buildings/potter_engineering/sources/study_2016_ramp.jpeg",
            "research/second_pass/buildings/potter_engineering/interior_layout.md",
            "audit/potter_engineering/second_pass/r03/fresh_open.json",
            "audit/potter_engineering/second_pass/r03/build_report.json"
        ],
        "reviewed_views": [
            "audit/potter_engineering/second_pass/r03/contact_official.jpg",
            "audit/potter_engineering/second_pass/r03/northeast.jpg",
            "audit/potter_engineering/second_pass/r03/southeast.jpg",
            "audit/potter_engineering/second_pass/r03/southwest.jpg",
            "audit/potter_engineering/second_pass/r03/northwest.jpg",
            "audit/potter_engineering/second_pass/r03/roof.jpg",
            "audit/potter_engineering/second_pass/r03/contact_details.jpg",
            "audit/potter_engineering/second_pass/r03/comparisons/cmp_archives_166.jpg",
            "audit/potter_engineering/second_pass/r03/comparisons/cmp_ecn_cam68_ne_2020.jpg",
            "audit/potter_engineering/second_pass/r03/comparisons/cmp_purdue_exterior.jpg",
            "audit/potter_engineering/second_pass/r03/comparisons/cmp_ecn_cam18_west_2015.jpg",
            "audit/potter_engineering/second_pass/r03/comparisons/cmp_sv_north_entry_2017.jpg",
            "audit/potter_engineering/second_pass/r03/comparisons/cmp_sv_north_panels_2017.jpg",
            "audit/potter_engineering/second_pass/r03/comparisons/cmp_sv_northwest_loading_2017.jpg",
            "audit/potter_engineering/second_pass/r03/comparisons/cmp_sv_southeast_entry_2017.jpg",
            "audit/potter_engineering/second_pass/r03/comparisons/cmp_sv_south_distant_2017.jpg",
            "audit/potter_engineering/second_pass/r03/comparisons/cmp_study_terrace_panels.jpg",
            "audit/potter_engineering/second_pass/r03/comparisons/cmp_study_ramp.jpg",
            "audit/potter_engineering/second_pass/r03/comparisons/cmp_study_loading_dock.jpg",
            "audit/potter_engineering/second_pass/r03/comparisons/cmp_plan_first.jpg",
            "audit/potter_engineering/second_pass/r03/comparisons/cmp_plan_second.jpg",
            "audit/potter_engineering/second_pass/r03/comparisons/cmp_plan_third.jpg",
            "audit/potter_engineering/second_pass/r03/details/ent_NE_entrance.jpg",
            "audit/potter_engineering/second_pass/r03/details/ent_SE_entrance.jpg",
            "audit/potter_engineering/second_pass/r03/details/glz_south_storefront.jpg",
            "audit/potter_engineering/second_pass/r03/details/glz_west_room141.jpg",
            "audit/potter_engineering/second_pass/r03/details/glz_east_upper_rows.jpg",
            "audit/potter_engineering/second_pass/r03/details/int_room141_pool_arena_F1.jpg",
            "audit/potter_engineering/second_pass/r03/details/int_room141_potr_lab_F1.jpg",
            "audit/potter_engineering/second_pass/r03/details/int_malott_commons_F1.jpg",
            "audit/potter_engineering/second_pass/r03/details/int_ksfu_room234_F2.jpg",
            "audit/potter_engineering/second_pass/r03/details/int_room205_vignette_F2.jpg",
            "audit/potter_engineering/second_pass/r03/details/int_area160_workshop_F1.jpg",
            "audit/potter_engineering/second_pass/r03/details/int_corridor_F1_east.jpg",
            "audit/potter_engineering/second_pass/r03/details/int_tower_SE_stair.jpg",
            "audit/potter_engineering/second_pass/r03/details/section_x13_look_east.jpg",
            "audit/potter_engineering/second_pass/r03/details/section_y27_look_north.jpg"
        ],
        "findings": findings,
        "uncertainties": [
            "No ground-level west face photo exists; west openings rely on the 2016 plans and elevated ~240 m 2015 cam18 view.",
            "Penthouse east and north faces have no photographs and are assumed to mirror the west precast fin cladding.",
            "SW rounded stair enclosure 1S05 height is estimated due to tree cover in LiDAR and Street View.",
            "No standalone public interior photos were found for Malott Commons (102/1H01) or K.S. Fu Room 234; furniture layouts remain labelled estimates.",
            "Basement (-4.06 m) and Mezzanine M060 (-1.72 m) are fully below grade and excluded per the sp_render ground constraint."
        ],
        "gates": gates,
        "failed_gates": failed_gates,
        "acceptance_threshold": threshold,
        "threshold_approval": None,
        "accepted": accepted,
        "overall_accepted": accepted,
        "valid": sha_matches
    }

    OUT_JSON.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_JSON}: ext={ext_score:.2f}/10, int={int_score:.2f}/10, accepted={accepted}, sha_ok={sha_matches}")


if __name__ == "__main__":
    main()
