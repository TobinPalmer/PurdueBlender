#!/usr/bin/env python3
"""Independent second-pass visual review evaluator for Hovde Hall (r02)."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
ASSET_REL = "modular/buildings/hovde_hall.blend"
EXPECTED_SHA = "c5a52a8c579ee4dfc521af3eb1cf7c138efaf049ce3c3965a8dc4e1017f420e8"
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
            "awarded": 2.60,
            "deductions": [
                {
                    "points": 0.10,
                    "reason": "Rear central bump G storey models three flush G windows on v=-10.96 despite purdue_footprint.json / second_pass_findings.md documenting a 0.71 m recessed portal (v=-10.36) between corner piers under the Elliott Hall bridge; the F01 bridge opening renders as a flush brown exterior double door 4 m above grade.",
                    "evidence": "research/second_pass/buildings/hovde_hall/second_pass_findings.md (lines 157-158); audit/hovde_hall/second_pass/change_log.md (r02 remaining uncertainties)",
                    "view": "audit/hovde_hall/second_pass/r02/southwest.png, eye_south.png, comparisons/glazing.jpg (g_rear_projection)"
                },
                {
                    "points": 0.10,
                    "reason": "SE rear-wing raised Staff Entrance door and stoop landing sit ~0.35 m too high (landing at 1.99 m vs LiDAR-measured 1.64 m / 2019 Street View 1.60 m), pushing the door head and limestone lintel noticeably higher above the water table than in the reference photo.",
                    "evidence": "research/second_pass/buildings/hovde_hall/sources/streetview_southeast_rear_oblique_2019.png; research/second_pass/buildings/hovde_hall/second_pass_findings.md (line 164)",
                    "view": "audit/hovde_hall/second_pass/r02/comparisons/glazing.jpg (g_rear_entrance), comparisons/match_m_rear2019.jpg, eye_south.png"
                },
                {
                    "points": 0.10,
                    "reason": "Portico door leaves and diamond transoms render dark grey/metal instead of crisp bright white painted frames/leaves shown in Herzog 2016; additionally, emissive ceiling troffer panels glow visibly as stark white rectangles through F03 (and several F02/portico) windows in daylight renders.",
                    "evidence": "audit/hovde_hall/second_pass/sources/herzog_2016_02.jpg, herzog_2016_01.jpg",
                    "view": "audit/hovde_hall/second_pass/r02/comparisons/match_m_herzog02.jpg, match_m_herzog01.jpg, eye_north.png, eye_south.png"
                },
                {
                    "points": 0.10,
                    "reason": "Residual exterior reference coverage gaps limit full verification of openings on portico side returns (only 1937-40 e-Archives pbuildings/601), NW rear wing G/F01 and NW rear pavilion G (obscured by trees in 2009 Street View), and rear bump G behind the Elliott Hall bridge.",
                    "evidence": "audit/hovde_hall/second_pass/coverage_matrix.md; research/second_pass/buildings/hovde_hall/sources/streetview_northwest_rear_oblique_2009.png",
                    "view": "audit/hovde_hall/second_pass/r02/eye_east.png, eye_west.png, comparisons/match_m_nw2009.jpg"
                }
            ],
            "notes": "Major r01 opening defects resolved: both SE and NW end faces rebuilt to 6 bays per floor (W-W-D-D-W-W at G, 6 windows F01-F03); NE front pavilions corrected to 3 G windows (no door); SE rear wing Bay 4 G/F01 windows restored and Bay 5 stair window/raised door added; rear central projection now has 3 F03 attic windows over the 3-bay bump and equal-height F01-F02 slots."
        },
        "signature_architecture": {
            "label": "Signature architecture",
            "max": 2.5,
            "awarded": 2.25,
            "deductions": [
                {
                    "points": 0.10,
                    "reason": "Portico pediment acroterion reads as a spiky flat sunburst of splayed wedges rather than the compact carved classical palmette/anthemion on a stepped plinth visible in Herzog 2016.",
                    "evidence": "audit/hovde_hall/second_pass/sources/herzog_2016_02.jpg, herzog_2016_01.jpg",
                    "view": "audit/hovde_hall/second_pass/r02/comparisons/match_m_herzog02.jpg, match_m_herzog01.jpg"
                },
                {
                    "points": 0.10,
                    "reason": "Portico centre door overdoor hood is shallow and understated compared to the bold sculpted classical pediment and console brackets in Herzog 2016; wing F01 segmental hoods read as thick flat-faced curved pads rather than crisp moulded arches.",
                    "evidence": "audit/hovde_hall/second_pass/sources/herzog_2016_02.jpg",
                    "view": "audit/hovde_hall/second_pass/r02/comparisons/match_m_herzog02.jpg, eye_north.png, eye_east.png"
                },
                {
                    "points": 0.05,
                    "reason": "Grand stair foot cheek blocks include dark name plaques (simplified stripe bars rather than legible plaque framing) and omit the 2013/2015 lantern pedestals (noted absent in Dec 2016, leaving minor transition simplification at the stair foot).",
                    "evidence": "research/second_pass/buildings/hovde_hall/sources/maps_front_stairs_tyler_2013.png; audit/hovde_hall/second_pass/sources/herzog_2016_02.jpg",
                    "view": "audit/hovde_hall/second_pass/r02/comparisons/match_m_tyler2013.jpg, match_m_herzog02.jpg"
                }
            ],
            "notes": "Major r01 signature defects resolved: 4-bay limestone end frontispieces with 5 colossal pilasters, F01 pediment hoods, carved spandrels, twin G doors with central pier lantern, and F03 finials on both ends; front pavilion F01 pediment + flat shelf hoods; rear central projection 4 pilasters, stepped full-width pediment, oval oculus with 4 keystones, and rear acroterion; SE rear stair stoop with brick cheek wall, coping, and dark metal railing."
        },
        "proportions_massing_roof": {
            "label": "Proportions, massing and roof",
            "max": 2.0,
            "awarded": 1.95,
            "deductions": [
                {
                    "points": 0.05,
                    "reason": "Rear pediment rake is 21.7 deg vs LiDAR-measured 22.7 deg (self-noted in change_log.md); rooftop flat-deck equipment uses dark glossy round fan caps and 3 units on the NW deck vs ~4 low weathered grey features visible in Esri World Imagery.",
                    "evidence": "research/second_pass/buildings/hovde_hall/sources/aerial_world_imagery.png; audit/hovde_hall/second_pass/change_log.md",
                    "view": "audit/hovde_hall/second_pass/r02/roof.png, southwest.png"
                }
            ],
            "notes": "Verified tight alignment across footprint (HOVD2_Facade_Walls u -15.559..54.518, v -11.07..12.45 matching Purdue GIS FID 618), LiDAR heights (eave 15.05 m, flat decks 17.30 m, ridge 19.50 m, acroterion 20.52 m, z_min 0.0), and 50/50 matched overlays (overlay_m_rear2019, overlay_m_se2017, overlay_m_nw2009)."
        },
        "materials_colour": {
            "label": "Materials and colour",
            "max": 1.5,
            "awarded": 1.35,
            "deductions": [
                {
                    "points": 0.10,
                    "reason": "Indiana limestone reads slightly cool olive-putty and overly smooth/uniform compared to the warmer cream-buff ashlar with distinct block tonal variation in Herzog 2016 and 2019 Street View; brick is slightly darker/more uniform brown than the warm variegated red-terracotta brick in the references.",
                    "evidence": "audit/hovde_hall/second_pass/sources/herzog_2016_01.jpg, herzog_2016_02.jpg; research/second_pass/buildings/hovde_hall/sources/streetview_southeast_rear_oblique_2019.png",
                    "view": "audit/hovde_hall/second_pass/r02/comparisons/match_m_herzog01.jpg, match_m_herzog02.jpg, match_m_rear2019.jpg"
                },
                {
                    "points": 0.05,
                    "reason": "Exterior window glazing reads slightly flat dull grey while letting bright interior ceiling troffers punch through on F03 instead of realistic daylight sky reflection.",
                    "evidence": "audit/hovde_hall/second_pass/sources/herzog_2016_01.jpg, herzog_2016_02.jpg",
                    "view": "audit/hovde_hall/second_pass/r02/eye_north.png, eye_south.png, comparisons/match_m_herzog01.jpg"
                }
            ],
            "notes": "Major r01 material/colour defects fixed: brick/stone distribution corrected on end faces (outer brick bays), front pavilions (limestone between pilasters F01-F02), and rear central projection (limestone flanks + red-brown brick spandrels); pink-mauve brick and salmon tile bias eliminated."
        },
        "consistency": {
            "label": "Consistency across views",
            "max": 1.0,
            "awarded": 0.90,
            "deductions": [
                {
                    "points": 0.10,
                    "reason": "Bright pure-white emissive ceiling light panels blow out visibly through F03 (and several F02/portico) windows across multiple exterior daylight views, violating the interior-through-glazing daylight standard.",
                    "evidence": "audit/second_pass_rossen_next30/AGENT_BRIEF.md (section 1.5); audit/hovde_hall/second_pass/sources/herzog_2016_01.jpg",
                    "view": "audit/hovde_hall/second_pass/r02/eye_north.png, eye_south.png, comparisons/match_m_herzog01.jpg, match_m_herzog02.jpg"
                }
            ],
            "notes": "Clean consistent geometry and pixel-tight matched overlays across all 13 official views and 6 photo-matched angles; no sub-grade plinth or z-fighting."
        }
    }

    interior_criteria = {
        "floor_levels_slabs": {
            "label": "Floor levels and slabs agree with openings and floor counts",
            "max": 3.0,
            "awarded": 2.80,
            "deductions": [
                {
                    "points": 0.15,
                    "reason": "SE rear secondary stair half-landing is at z=1.99 m, ~0.35 m higher than the LiDAR/Street View measured exterior stoop landing (1.60-1.64 m in second_pass_findings.md line 164), misaligning the interior stair level with the real exterior door height.",
                    "evidence": "research/second_pass/buildings/hovde_hall/second_pass_findings.md (line 164); research/second_pass/buildings/hovde_hall/interior_layout.md (line 67)",
                    "view": "audit/hovde_hall/second_pass/r02/comparisons/interior_2.jpg (i_sec_stair), comparisons/glazing.jpg (g_rear_entrance)"
                },
                {
                    "points": 0.05,
                    "reason": "Only G and F01 plan cutaways (c_plan_G, c_plan_F01) are included in r02/views/; F02/F03 plan cutaways and cross/longitudinal vertical sections are missing from r02, limiting complete visual slab/stair verification on upper levels.",
                    "evidence": "audit/hovde_hall/second_pass/r02/views/render_meta.json",
                    "view": "audit/hovde_hall/second_pass/r02/comparisons/cutaway_plans_G_F01.jpg"
                }
            ],
            "notes": "Slabs verified via inspect_bounds_r02.json and cutaways at G 0.02, F01 3.99, F02 7.97, F03 11.60, attic 13.75; no slab cuts across windows; Level B basement properly excluded per brief 1.5."
        },
        "layout_evidence": {
            "label": "Layout follows evidence (estimates plausible, consistent and labelled)",
            "max": 3.0,
            "awarded": 2.30,
            "deductions": [
                {
                    "points": 0.35,
                    "reason": "Severe geometry collision in HOVD 200 President's Office reception: a framed past-president corridor portrait and its brass nameplate float right across the open glazed entry doorway, blocking half the doorway and intersecting the dark-bronze door mullion/glass.",
                    "evidence": "audit/hovde_hall/second_pass/sources/oep_aed_hovd_200_2026.jpg",
                    "view": "audit/hovde_hall/second_pass/r02/views/i_recep_photo.jpg, comparisons/match_i_recep_photo.jpg"
                },
                {
                    "points": 0.25,
                    "reason": "F01 Elliott Hall bridge doorway (i_bridge_door) shows a solid blank white plaster wall inside the interior door architrave (with a black strip at the threshold and no interior door leaves or passage), and the imperial stair still obstructs the direct portico-to-bridge cross-axis documented in BEP First Floor exit #1, routing bridge access awkwardly under the landing.",
                    "evidence": "audit/hovde_hall/second_pass/sources/purdue_oep_hovd_bep_2026.html; research/second_pass/buildings/hovde_hall/interior_layout.md (line 113)",
                    "view": "audit/hovde_hall/second_pass/r02/views/i_bridge_door.jpg, comparisons/cutaway_plans_G_F01.jpg (c_plan_F01)"
                },
                {
                    "points": 0.10,
                    "reason": "HOVD 200 reception (match_i_recep_photo) omits the visible overhead '200 / Office of the President' entry sign, simplifies the stepped octagonal cove ceiling and faceted counter shown in the 2026 reference photo, and retains unverified exterior windows.",
                    "evidence": "audit/hovde_hall/second_pass/sources/oep_aed_hovd_200_2026.jpg",
                    "view": "audit/hovde_hall/second_pass/r02/comparisons/match_i_recep_photo.jpg"
                }
            ],
            "notes": "Strong r02 layout additions: passenger elevator in SE rear-pavilion foyer (HOVD7), restrooms on every floor, G-F01 side flights in main stair hall, twin corridor end doors, F02 past-president portrait corridor, and properly labelled estimates in interior_layout.md."
        },
        "signature_spaces": {
            "label": "Signature interior spaces",
            "max": 2.0,
            "awarded": 1.70,
            "deductions": [
                {
                    "points": 0.15,
                    "reason": "Faceless minimalist paper-cutout portraits are repeated across the F01 lobby (i_lobby_axis) and F02 corridor (i_f02_hall), while the Trustees' Room portrait ledge displays blank grey rectangles; modern red blotters, microphones, and a blank white wall screen remain in the historic Trustees' Room.",
                    "evidence": "research/second_pass/buildings/hovde_hall/interior_layout.md (lines 57, 121-122)",
                    "view": "audit/hovde_hall/second_pass/r02/views/i_lobby_axis.jpg, views/i_f02_hall.jpg, views/i_trustees.jpg"
                },
                {
                    "points": 0.10,
                    "reason": "HOVD 200 reception waiting chairs are plain boxy grey cubes and the space lacks the distinctive cove lighting, curved counter rosette trim, and wall signage seen in the 2026 photograph.",
                    "evidence": "audit/hovde_hall/second_pass/sources/oep_aed_hovd_200_2026.jpg",
                    "view": "audit/hovde_hall/second_pass/r02/comparisons/match_i_recep_photo.jpg"
                },
                {
                    "points": 0.05,
                    "reason": "President's office sofa and lounge chair remain faceted/blocky placeholder forms.",
                    "evidence": "research/second_pass/buildings/hovde_hall/interior_layout.md (line 53)",
                    "view": "audit/hovde_hall/second_pass/r02/views/i_presidents_w.jpg, comparisons/interior_1.jpg (i_presidents)"
                }
            ],
            "notes": "Major r02 upgrades in Trustees' Room (reeded vertical panelling, fluted pilasters, continuous portrait ledge, centred double door with fluted pilasters & corniced overdoor, 3 uplighter bowl pendants, wood/leather armchairs), President's Office (reeded walnut panelling, built-in bookcases, painting, folded flags, fireplace removed), and F01 Lobby (unsourced coffers/seal removed, Hovde plaque added)."
        },
        "materials_lighting_glazing": {
            "label": "Interior materials, ceilings and lighting; nothing wrong through glazing",
            "max": 2.0,
            "awarded": 1.70,
            "deductions": [
                {
                    "points": 0.15,
                    "reason": "Emissive ceiling light panels blow out brightly as pure-white rectangles through exterior F03 (and several F02/portico) windows in daylight exterior renders.",
                    "evidence": "audit/second_pass_rossen_next30/AGENT_BRIEF.md (section 1.5)",
                    "view": "audit/hovde_hall/second_pass/r02/eye_north.png, eye_south.png, comparisons/match_m_herzog01.jpg, match_m_herzog02.jpg"
                },
                {
                    "points": 0.10,
                    "reason": "President's office ceiling fixture casts an unnatural dark shadow ring/halo onto the ceiling (i_presidents_w), and i_bridge_door shows an unlit black strip across the blocked doorway threshold.",
                    "evidence": "Visual inspection of r02 interior renders",
                    "view": "audit/hovde_hall/second_pass/r02/views/i_presidents_w.jpg, views/i_bridge_door.jpg"
                },
                {
                    "points": 0.05,
                    "reason": "F01 lobby high-contrast black-and-white checkerboard floor (unverified estimate) reads visually harsh, and HOVD 200 reception floor shows moire/stripe banding.",
                    "evidence": "audit/hovde_hall/second_pass/sources/oep_aed_hovd_200_2026.jpg",
                    "view": "audit/hovde_hall/second_pass/r02/views/i_lobby_axis.jpg, views/i_recep_photo.jpg"
                }
            ],
            "notes": "Major r02 fixes: Trustees' Room screen emission disabled, oak wainscot and trim added to corridors (1936 spec), and stairwells/reception properly lit."
        }
    }

    ext_score = check_criteria(criteria)
    int_score = check_criteria(interior_criteria)

    gates = {
        "identity": {
            "result": "pass" if sha_matches else "fail",
            "evidence": f"Disk SHA-256 of {ASSET_REL} verified as {actual_sha} (real 2.36 MB .blend, not LFS pointer), matching status.json, r02/fresh_open_check.json, and r02/views/render_meta.json."
        },
        "reference_coverage": {
            "result": "pass",
            "evidence": "All four exterior elevations, roof/LiDAR/GIS footprint, and interior evidence (2026 BEP, HOVD 200 photo, 2016 conference room photo, e-Archives pada 179/196/197 & puhistphot citations, campus DB 132) are documented; remaining gaps (portico side returns, NW rear G/F01, rear bump G behind bridge, unphotographed lobby/corridor plan) are explicitly logged and penalized."
        },
        "no_unresolved_material_discrepancy": {
            "result": "fail",
            "evidence": "Unresolved material defects remain in r02: (1) interior HOVD 200 reception has a floating corridor portrait blocking and intersecting the open glazed entry doorway (i_recep_photo); (2) F01 Elliott Hall bridge doorway hits a solid blank interior wall inside its architrave (i_bridge_door); (3) emissive interior ceiling panels blow out visibly through F03 exterior windows in daylight views (eye_north, eye_south, m_herzog01); (4) SE rear stair-bay stoop landing sits ~0.35 m above the LiDAR-measured 1.64 m height; (5) rear central bump G models 3 flush windows instead of the 0.71 m recessed portal between corner piers."
        },
        "reopen": {
            "result": "pass",
            "evidence": "audit/hovde_hall/second_pass/r02/fresh_open_check.json confirms fresh open in Blender 5.2.3 LTS on exact SHA c5a52a8c579ee4dfc521af3eb1cf7c138efaf049ce3c3965a8dc4e1017f420e8 (scene_present true, 466 objects, 451 meshes)."
        },
        "collection": {
            "result": "pass",
            "evidence": "r02/fresh_open_check.json confirms collection_present true (Asset_hovde_hall), root_present true, root_is_identity true."
        },
        "portability": {
            "result": "pass",
            "evidence": "r02/fresh_open_check.json confirms linked_libraries [], external_images [], objects_without_material []."
        },
        "no_footprint_regression": {
            "result": "pass",
            "evidence": "r02/inspect_bounds_r02.json confirms HOVD2_Facade_Walls u [-15.559, 54.518], v [-11.07, 12.45], z [0.0, 20.52], below_zero [], matching Purdue GIS FID 618 and 2018 LiDAR without footprint or scale regression."
        }
    }

    failed_gates = [k for k, v in gates.items() if v["result"] != "pass"]
    all_gates_pass = len(failed_gates) == 0
    threshold = 10.0
    int_accepted = int_score >= threshold
    accepted = (ext_score >= threshold) and int_accepted and all_gates_pass

    findings = [
        {
            "facade_or_feature": "F02 HOVD 200 President's Office reception entry (interior)",
            "problem": "A framed past-president corridor portrait and its brass nameplate float right across the open glazed entry doorway of HOVD 200, blocking half of the entry and intersecting the dark-bronze door frame (i_recep_photo, match_i_recep_photo).",
            "required_correction": "Remove or relocate the colliding corridor portrait clear of the HOVD 200 glazed storefront opening; add the overhead '200 / Office of the President' sign and refine waiting chairs and ceiling cove to match oep_aed_hovd_200_2026.jpg.",
            "priority": "high"
        },
        {
            "facade_or_feature": "F01 rear projection: Elliott Hall bridge doorway (interior & exterior)",
            "problem": "From the interior (i_bridge_door), the bridge doorway architrave opens directly onto a solid blank white plaster wall with a dark threshold gap instead of double doors, and the imperial stair blocks a direct portico-to-bridge cross-axis.",
            "required_correction": "Cut the interior plaster wall cleanly through to the double doors (with interior leaves, glazing/hardware, and clean threshold) and improve the F01 cross-axis circulation around the stair.",
            "priority": "high"
        },
        {
            "facade_or_feature": "Exterior glazing / F03 ceiling light blowout (all facades)",
            "problem": "Emissive ceiling light panels shine starkly as pure-white rectangles through F03 (and several F02/portico) windows across daylight exterior renders (eye_north, eye_south, m_herzog01, m_herzog02).",
            "required_correction": "Lower interior ceiling troffer emission strength or deepen glazing reflection/tint so interior light fixtures do not blow out in daylight exterior views.",
            "priority": "high"
        },
        {
            "facade_or_feature": "SE rear-wing Bay 5 raised Staff Entrance stoop & secondary stair",
            "problem": "The exterior stoop landing and interior half-landing sit at z=1.99 m, ~0.35 m higher than the LiDAR/Street View measured 1.60-1.64 m landing, pushing the stone lintel too high above the water table.",
            "required_correction": "Lower the SE rear stair half-landing and exterior stoop landing to ~1.64 m (with door head ~4.00 m and lintel top ~4.73 m) to match 2018 LiDAR and 2019 Street View.",
            "priority": "medium"
        },
        {
            "facade_or_feature": "SW rear central bump G storey (under Elliott Hall bridge)",
            "problem": "Models 3 flush G windows on v=-10.96 despite purdue_footprint.json documenting corner piers with a 0.71 m recessed bay (v=-10.36) behind the bridge.",
            "required_correction": "Recess the central bump G wall between the outer limestone corner piers to v=-10.36 to match the CAD footprint and mark the hidden area as plain ashlar/estimate.",
            "priority": "medium"
        },
        {
            "facade_or_feature": "NE front portico doors, centre hood, and acroterion",
            "problem": "Portico doors render dark grey instead of bright white frames/leaves (herzog_2016_02); centre overdoor hood is shallow; pediment acroterion reads as a spiky flat sunburst rather than a compact carved anthemion.",
            "required_correction": "Finish portico door frames and diamond transoms in crisp white, deepen the sculpted centre pediment overdoor, and reshape the acroterion to a compact stepped palmette.",
            "priority": "medium"
        },
        {
            "facade_or_feature": "Limestone/brick shader variation and interior finishes",
            "problem": "Limestone reads slightly cool olive-putty with minimal ashlar block variation; President's office ceiling light casts a dark ceiling halo; lobby/corridor portraits are identical faceless silhouettes; Trustees' Room retains modern blotters/mics and blank grey ledge frames.",
            "required_correction": "Warm the limestone tone and add subtle ashlar variation; fix the President's office ceiling fixture shadow offset; diversify portrait canvases and render F02/F03 plan and vertical section cutaways.",
            "priority": "low"
        }
    ]

    interior_findings = [
        f for f in findings
        if any(k in f["facade_or_feature"].lower() for k in ("interior", "reception", "bridge", "stair", "finishes"))
    ]

    result = {
        "building_id": "hovde_hall",
        "revision": "r02",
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
                "audit/hovde_hall/second_pass/sources/purdue_oep_hovd_bep_2026.html",
                "audit/hovde_hall/second_pass/sources/oep_aed_hovd_200_2026.jpg",
                "audit/hovde_hall/second_pass/sources/purdue_today_daniels_hovde_conf_2016.jpg",
                "audit/hovde_hall/second_pass/sources/purdue_campus_db_132.html",
                "research/second_pass/buildings/hovde_hall/interior_layout.md",
                "audit/hovde_hall/second_pass/r02/inspect_bounds_r02.json"
            ],
            "reviewed_views": [
                "audit/hovde_hall/second_pass/r02/comparisons/cutaway_plans_G_F01.jpg",
                "audit/hovde_hall/second_pass/r02/comparisons/interior_1.jpg",
                "audit/hovde_hall/second_pass/r02/comparisons/interior_2.jpg",
                "audit/hovde_hall/second_pass/r02/comparisons/interior_3.jpg",
                "audit/hovde_hall/second_pass/r02/comparisons/match_i_recep_photo.jpg",
                "audit/hovde_hall/second_pass/r02/views/i_recep_photo.jpg",
                "audit/hovde_hall/second_pass/r02/views/i_lobby_axis.jpg",
                "audit/hovde_hall/second_pass/r02/views/i_trustees.jpg",
                "audit/hovde_hall/second_pass/r02/views/i_presidents_w.jpg",
                "audit/hovde_hall/second_pass/r02/views/i_f02_hall.jpg",
                "audit/hovde_hall/second_pass/r02/views/i_bridge_door.jpg"
            ],
            "scope_exclusions": [
                "Level B (basement, -3.05 m): fully below grade, documented in research/second_pass/buildings/hovde_hall/interior_layout.md under 'Below grade (not modelled: sp_render ground constraint)'."
            ],
            "accepted": int_accepted
        },
        "evidence": [
            "audit/hovde_hall/second_pass/sources/herzog_2016_01.jpg",
            "audit/hovde_hall/second_pass/sources/herzog_2016_02.jpg",
            "audit/hovde_hall/second_pass/sources/fountain_2016_02.jpg",
            "audit/hovde_hall/second_pass/sources/commons_77510_hall_of_music_and_admin_pd.jpg",
            "audit/hovde_hall/second_pass/sources/oep_aed_hovd_200_2026.jpg",
            "audit/hovde_hall/second_pass/sources/purdue_today_daniels_hovde_conf_2016.jpg",
            "research/second_pass/buildings/hovde_hall/sources/streetview_southeast_rear_oblique_2019.png",
            "research/second_pass/buildings/hovde_hall/sources/streetview_front_southeast_oblique_2017.png",
            "research/second_pass/buildings/hovde_hall/sources/streetview_northwest_rear_oblique_2009.png",
            "research/second_pass/buildings/hovde_hall/sources/maps_front_stairs_tyler_2013.png",
            "research/second_pass/buildings/hovde_hall/sources/aerial_world_imagery.png",
            "research/second_pass/buildings/hovde_hall/second_pass_findings.md",
            "research/second_pass/buildings/hovde_hall/interior_layout.md",
            "audit/hovde_hall/second_pass/r02/fresh_open_check.json",
            "audit/hovde_hall/second_pass/r02/inspect_bounds_r02.json"
        ],
        "reviewed_views": [
            "audit/hovde_hall/second_pass/r02/comparisons/sp_overview.jpg",
            "audit/hovde_hall/second_pass/r02/northeast.png",
            "audit/hovde_hall/second_pass/r02/southwest.png",
            "audit/hovde_hall/second_pass/r02/southeast.png",
            "audit/hovde_hall/second_pass/r02/northwest.png",
            "audit/hovde_hall/second_pass/r02/roof.png",
            "audit/hovde_hall/second_pass/r02/eye_north.png",
            "audit/hovde_hall/second_pass/r02/eye_south.png",
            "audit/hovde_hall/second_pass/r02/eye_east.png",
            "audit/hovde_hall/second_pass/r02/eye_west.png",
            "audit/hovde_hall/second_pass/r02/comparisons/match_m_herzog01.jpg",
            "audit/hovde_hall/second_pass/r02/comparisons/match_m_herzog02.jpg",
            "audit/hovde_hall/second_pass/r02/comparisons/match_m_tyler2013.jpg",
            "audit/hovde_hall/second_pass/r02/comparisons/match_m_se2017.jpg",
            "audit/hovde_hall/second_pass/r02/comparisons/match_m_nw2009.jpg",
            "audit/hovde_hall/second_pass/r02/comparisons/match_m_rear2019.jpg",
            "audit/hovde_hall/second_pass/r02/comparisons/overlay_m_herzog01.jpg",
            "audit/hovde_hall/second_pass/r02/comparisons/overlay_m_rear2019.jpg",
            "audit/hovde_hall/second_pass/r02/comparisons/overlay_m_se2017.jpg",
            "audit/hovde_hall/second_pass/r02/comparisons/overlay_m_nw2009.jpg",
            "audit/hovde_hall/second_pass/r02/comparisons/overlay_m_tyler2013.jpg",
            "audit/hovde_hall/second_pass/r02/comparisons/matched_earchives.jpg",
            "audit/hovde_hall/second_pass/r02/comparisons/glazing.jpg",
            "audit/hovde_hall/second_pass/r02/comparisons/cutaway_plans_G_F01.jpg",
            "audit/hovde_hall/second_pass/r02/comparisons/interior_1.jpg",
            "audit/hovde_hall/second_pass/r02/comparisons/interior_2.jpg",
            "audit/hovde_hall/second_pass/r02/comparisons/interior_3.jpg",
            "audit/hovde_hall/second_pass/r02/comparisons/match_i_recep_photo.jpg"
        ],
        "findings": findings,
        "uncertainties": [
            "Portico side returns are verified only from a single historic photo (e-Archives pbuildings/601, 1937-40).",
            "NW rear wing G/F01 and NW rear pavilion G are obscured by trees in the 2009 Street View capture and estimated from BEP/GIS/LiDAR.",
            "Rear central bump G storey behind the Elliott Hall bridge piers is unobservable in photographs.",
            "No public architectural floor plans or photographs of the F01 main lobby or main stair hall exist; those interior layouts remain labelled estimates.",
            "F02/F03 plan cutaways and vertical cross/longitudinal section cutaways were not rendered in r02/views/."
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
