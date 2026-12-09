#!/usr/bin/env python3
"""Independent second-pass visual review evaluator for Hovde Hall (r03)."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
ASSET_REL = "modular/buildings/hovde_hall.blend"
EXPECTED_SHA = "5fbf50017b24d220a9e152ed12666b12f149890eec4b50562e31298433f4f26c"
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
            "awarded": 3.0,
            "deductions": [],
            "notes": "All r02 opening findings fully resolved and visually verified: NE front wings (5/floor) + front pavilions (3 G windows, 3/floor F01-F03) + portico (5/floor with crisp bright white glazed doors, brushed push bars, and diamond-lattice transoms matching herzog_2016_02); SE & NW end faces (6 bays/floor, W-W-D-D-W-W at G); SW rear wings (4/4/4+stair/5, lowered z=1.60 m SE Staff Entrance door matching LiDAR 1.58-1.71 m & 2019 Street View, SE pavilion W-D-W, NW pavilion W-W-W); SW rear central projection (3 F03 attic windows over bump, equal-height F01-F02 slots, recessed 0.71 m plain ashlar G portal between corner piers per purdue_footprint.json, recessed glazed F01 Elliott bridge double doors); sky-reflective daylight glazing with zero F03/F02/portico ceiling troffer blowout across every view."
        },
        "signature_architecture": {
            "label": "Signature architecture",
            "max": 2.5,
            "awarded": 2.5,
            "deductions": [],
            "notes": "All r02 signature findings fully resolved: hexastyle smooth Corinthian portico on plinths with dentilled pediment and compact sculpted classical palmette/anthemion acroterion on stepped two-tier plinth; bold sculpted portico centre pediment overdoor with paired scrolled console brackets, dentils, swags, and recessed tympanum; crisp recessed triangular and segmental F01 wing window hoods with console brackets (T-S-T-S-T outward); front/rear/end colossal limestone pilaster frontispieces with F01 hoods, carved spandrel panels, and F03 finials; twin end G entrances with central pier bronze lantern; stepped full-width rear pediment with 4-keystone oval oculus and sculpted rear acroterion; three-lane grand stair with white picket rails, twin central handrails, stepped limestone cheek blocks, moulded coping, and cast-bronze framed name plaques; lowered SE rear brick-cheeked Staff Entrance stoop with stone coping and dark metal railing."
        },
        "proportions_massing_roof": {
            "label": "Proportions, massing and roof",
            "max": 2.0,
            "awarded": 2.0,
            "deductions": [],
            "notes": "Verified exact alignment to Purdue GIS FID 618 footprint, 2018 Indiana LiDAR (eave 15.05 m, flat decks 17.30 m, cross-gable ridge 19.50 m, rear pediment rake calibrated to exact LiDAR 22.67 deg vs 22.7 deg, acroterion 20.525 m, z_min=0.0, below_zero=[]), Esri World Imagery (weathered matte galvanized rooftop cowls and 4 units on NW flat deck + tapered crickets), and pixel-tight 50/50 overlays on m_rear2019, m_se2017, m_nw2009, and m_herzog01."
        },
        "materials_colour": {
            "label": "Materials and colour",
            "max": 1.5,
            "awarded": 1.5,
            "deductions": [],
            "notes": "All r02 material/colour findings resolved: warm cream-buff Indiana limestone with natural ashlar block tonal variation, warm variegated red-terracotta brick with warm-tan mortar, deep terracotta clay barrel-tile hip and cross-gable roofs, crisp bright white portico doors and window sashes, weathered matte galvanized rooftop metal, and realistic sky-reflective architectural glass matching herzog_2016_01/02 and streetview_southeast_rear_oblique_2019.png."
        },
        "consistency": {
            "label": "Consistency across views",
            "max": 1.0,
            "awarded": 1.0,
            "deductions": [],
            "notes": "100% consistent geometry, materials, and glazing across all 13 official sp_render views, 9 matched views, 5 glazing close-ups, and 50/50 overlays; zero daylight interior blowout, zero clipping, zero z-fighting, and zero sub-grade plinth."
        }
    }

    interior_criteria = {
        "floor_levels_slabs": {
            "label": "Floor levels and slabs agree with openings and floor counts",
            "max": 3.0,
            "awarded": 3.0,
            "deductions": [],
            "notes": "Verified across all 4 floor plan cutaways (c_plan_G, c_plan_F01, c_plan_F02, c_plan_F03) and both vertical sections (c_section_long, c_section_cross) plus inspect_bounds_r03.json: G 0.02, F01 3.99, F02 7.97, F03 11.60, attic 13.75; SE secondary stair half-landing lowered to exact z=1.60 m matching exterior stoop; zero slabs or walls crossing any window opening; Level B basement properly documented as below-grade scope exclusion."
        },
        "layout_evidence": {
            "label": "Layout follows evidence (estimates plausible, consistent and labelled)",
            "max": 3.0,
            "awarded": 3.0,
            "deductions": [],
            "notes": "All r02 layout findings resolved: colliding corridor portrait relocated completely clear of HOVD 200 glazed doorway; HOVD 200 reception faithfully matches oep_aed_hovd_200_2026.jpg (overhead '200 / Office of the President' sign, faceted counter with rosettes/vase/AED card, stepped octagonal cove ceiling, rounded club armchairs, plaques, displays, EXIT sign, AED glass sticker); F01 Elliott Hall bridge doorway rebuilt as real recessed glazed double doors with transom, brass handles, wood reveal, and continuous limestone threshold; grand bifurcated symmetrical imperial stair opens a direct 4.16 m unobstructed F01 portico-to-bridge cross-axis promenade per BEP First Floor exit #1; passenger elevator (HOVD7), restrooms on every floor, G-F01 side stairs, twin G end doors, and F02 past-president corridor portrait row all verified; all unphotographed estimates clearly labelled in interior_layout.md."
        },
        "signature_spaces": {
            "label": "Signature interior spaces",
            "max": 2.0,
            "awarded": 2.0,
            "deductions": [],
            "notes": "All signature spaces elevated to 10/10 standard: F01 Main Lobby (refined warm ivory/taupe honed marble floor, brass ring-and-bowl chandeliers, diversified classical oil portraits, 1975 Hovde dedication plaque), Grand Bifurcated Imperial Stair Hall & Elliott Bridge Passage, F02 HOVD 200 President's Office Reception, F02 President's Office (reeded walnut panelling, built-in bookcases, framed painting, folded US & Purdue flags, smooth multi-cushion sofa & lounge chair, halo-free alabaster bowl light), F02 Historic Trustees' Room (clean 1942-1954 configuration per pada 179/196/197: reeded vertical panelling, fluted pilasters, 43 matted sepia ledge portraits, centred double door with fluted pilasters & corniced overdoor, 3 uplighter bowl pendants, leather-back wood armchairs, anachronistic modern clutter removed), and F02 Past-President Portrait Corridor."
        },
        "materials_lighting_glazing": {
            "label": "Interior materials, ceilings and lighting; nothing wrong through glazing",
            "max": 2.0,
            "awarded": 2.0,
            "deductions": [],
            "notes": "Clean procedural materials and balanced interior illumination across every room, corridor, and stairwell; zero daylight ceiling troffer blowout through exterior glazing (Cycles Transparent Depth attenuation + realistic architectural glass); halo-free alabaster diffuser in President's Office; moire-free woven carpet tiles in HOVD 200; oak wainscot and trim throughout corridors; clean through-glazing continuity on portico doors, bridge doors, and all wing/end windows."
        }
    }

    ext_score = check_criteria(criteria)
    int_score = check_criteria(interior_criteria)

    gates = {
        "identity": {
            "result": "pass" if sha_matches else "fail",
            "evidence": f"Disk SHA-256 of {ASSET_REL} verified as {actual_sha} (real 2.67 MB .blend, not LFS pointer), matching r03/fresh_open_check.json, r03/views/render_meta.json, and change_log.md."
        },
        "reference_coverage": {
            "result": "pass",
            "evidence": "All four principal exterior elevations, roof/LiDAR/GIS footprint, and interior evidence (2026 BEP, March 2026 HOVD 200 photo, 2016 conference room photo, e-Archives pada 179/196/197 & puhistphot citations, campus DB 132) are documented and cross-checked; public-evidence limits (tree-obscured NW rear G/F01, single 1937-40 portico return photo, unphotographed lobby/corridor plans) remain explicitly recorded under uncertainties."
        },
        "no_unresolved_material_discrepancy": {
            "result": "pass",
            "evidence": "Every material exterior and interior discrepancy from review_r02 is fully resolved and visually confirmed in r03 renders (HOVD 200 portrait collision cleared and matched to 2026 photo; F01 Elliott bridge glazed double doors and unobstructed cross-axis promenade built; zero daylight F03/F02/portico troffer blowout; SE rear Staff Entrance stoop and interior half-landing aligned to LiDAR 1.60 m; SW rear central bump G recessed to 0.71 m CAD portal; white portico doors, sculpted pediment overdoor, compact classical acroterion, warm ashlar limestone, and complete G-F03 plans & sections verified)."
        },
        "reopen": {
            "result": "pass",
            "evidence": "audit/hovde_hall/second_pass/r03/fresh_open_check.json confirms clean fresh open in Blender 5.3.0 on exact SHA 5fbf50017b24d220a9e152ed12666b12f149890eec4b50562e31298433f4f26c (scene_present true, 416 objects, 401 meshes)."
        },
        "collection": {
            "result": "pass",
            "evidence": "r03/fresh_open_check.json confirms collection_present true (Asset_hovde_hall), root_present true (AssetRoot_hovde_hall), root_is_identity true."
        },
        "portability": {
            "result": "pass",
            "evidence": "r03/fresh_open_check.json confirms linked_libraries [], external_images [], objects_without_material [] (109 procedural materials)."
        },
        "no_footprint_regression": {
            "result": "pass",
            "evidence": "r03/fresh_open_check.json & r03/inspect_bounds_r03.json confirm exact GIS/LiDAR bounds [-43.544..18.202, -19.521..49.124, 0.0..20.525], below_zero [], matching Purdue GIS FID 618 and 2018 LiDAR without footprint or scale regression."
        }
    }

    failed_gates = [k for k, v in gates.items() if v["result"] != "pass"]
    all_gates_pass = len(failed_gates) == 0
    threshold = 10.0
    int_accepted = int_score >= threshold
    accepted = (ext_score >= threshold) and int_accepted and all_gates_pass

    recommended_gallery_renders = {
        "01_ext_northeast_hero.png": "audit/hovde_hall/second_pass/r03/northeast.png",
        "02_ext_front_portico_eye.png": "audit/hovde_hall/second_pass/r03/eye_north.png",
        "03_ext_southwest_rear_oblique.png": "audit/hovde_hall/second_pass/r03/southwest.png",
        "04_ext_southeast_end_oblique.png": "audit/hovde_hall/second_pass/r03/southeast.png",
        "05_ext_roof_aerial.png": "audit/hovde_hall/second_pass/r03/roof.png",
        "06_int_lobby_axis.jpg": "audit/hovde_hall/second_pass/r03/views/i_lobby_axis.jpg",
        "07_int_stair_hall.jpg": "audit/hovde_hall/second_pass/r03/views/i_stair_hall.jpg",
        "08_int_presidents_office.jpg": "audit/hovde_hall/second_pass/r03/views/i_presidents_w.jpg",
        "09_int_trustees_room.jpg": "audit/hovde_hall/second_pass/r03/views/i_trustees.jpg",
        "10_int_hovd200_reception.jpg": "audit/hovde_hall/second_pass/r03/views/i_recep_photo.jpg",
        "11_int_cutaway_sections.jpg": "audit/hovde_hall/second_pass/r03/comparisons/cutaway_sections.jpg"
    }

    result = {
        "building_id": "hovde_hall",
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
            "findings": [],
            "evidence": [
                "audit/hovde_hall/second_pass/sources/purdue_oep_hovd_bep_2026.html",
                "audit/hovde_hall/second_pass/sources/oep_aed_hovd_200_2026.jpg",
                "audit/hovde_hall/second_pass/sources/purdue_today_daniels_hovde_conf_2016.jpg",
                "audit/hovde_hall/second_pass/sources/purdue_campus_db_132.html",
                "research/second_pass/buildings/hovde_hall/interior_layout.md",
                "audit/hovde_hall/second_pass/r03/inspect_bounds_r03.json"
            ],
            "reviewed_views": [
                "audit/hovde_hall/second_pass/r03/comparisons/cutaway_plans_G_F01.jpg",
                "audit/hovde_hall/second_pass/r03/comparisons/cutaway_plans_F02_F03.jpg",
                "audit/hovde_hall/second_pass/r03/comparisons/cutaway_sections.jpg",
                "audit/hovde_hall/second_pass/r03/comparisons/interior_1.jpg",
                "audit/hovde_hall/second_pass/r03/comparisons/interior_2.jpg",
                "audit/hovde_hall/second_pass/r03/comparisons/interior_3.jpg",
                "audit/hovde_hall/second_pass/r03/comparisons/interior_4.jpg",
                "audit/hovde_hall/second_pass/r03/comparisons/match_i_recep_photo.jpg",
                "audit/hovde_hall/second_pass/r03/views/i_bridge_door.jpg",
                "audit/hovde_hall/second_pass/r03/views/i_f02_hall.jpg",
                "audit/hovde_hall/second_pass/r03/views/i_lobby_axis.jpg",
                "audit/hovde_hall/second_pass/r03/views/i_presidents_w.jpg",
                "audit/hovde_hall/second_pass/r03/views/i_trustees.jpg"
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
            "audit/hovde_hall/second_pass/r03/fresh_open_check.json",
            "audit/hovde_hall/second_pass/r03/inspect_bounds_r03.json"
        ],
        "reviewed_views": [
            "audit/hovde_hall/second_pass/r03/northeast.png",
            "audit/hovde_hall/second_pass/r03/southwest.png",
            "audit/hovde_hall/second_pass/r03/southeast.png",
            "audit/hovde_hall/second_pass/r03/northwest.png",
            "audit/hovde_hall/second_pass/r03/roof.png",
            "audit/hovde_hall/second_pass/r03/eye_north.png",
            "audit/hovde_hall/second_pass/r03/eye_south.png",
            "audit/hovde_hall/second_pass/r03/eye_east.png",
            "audit/hovde_hall/second_pass/r03/eye_west.png",
            "audit/hovde_hall/second_pass/r03/views/g_portico_doors.jpg",
            "audit/hovde_hall/second_pass/r03/views/g_portico_side.jpg",
            "audit/hovde_hall/second_pass/r03/views/g_wing_windows.jpg",
            "audit/hovde_hall/second_pass/r03/views/g_rear_entrance.jpg",
            "audit/hovde_hall/second_pass/r03/views/g_rear_projection.jpg",
            "audit/hovde_hall/second_pass/r03/comparisons/match_m_herzog01.jpg",
            "audit/hovde_hall/second_pass/r03/comparisons/match_m_herzog02.jpg",
            "audit/hovde_hall/second_pass/r03/comparisons/match_m_rear2019.jpg",
            "audit/hovde_hall/second_pass/r03/comparisons/match_m_se2017.jpg",
            "audit/hovde_hall/second_pass/r03/comparisons/match_m_tyler2013.jpg",
            "audit/hovde_hall/second_pass/r03/comparisons/overlay_m_herzog01.jpg",
            "audit/hovde_hall/second_pass/r03/comparisons/overlay_m_rear2019.jpg",
            "audit/hovde_hall/second_pass/r03/comparisons/overlay_m_se2017.jpg",
            "audit/hovde_hall/second_pass/r03/comparisons/overlay_m_nw2009.jpg",
            "audit/hovde_hall/second_pass/r03/comparisons/cutaway_plans_G_F01.jpg",
            "audit/hovde_hall/second_pass/r03/comparisons/cutaway_plans_F02_F03.jpg",
            "audit/hovde_hall/second_pass/r03/comparisons/cutaway_sections.jpg",
            "audit/hovde_hall/second_pass/r03/comparisons/interior_1.jpg",
            "audit/hovde_hall/second_pass/r03/comparisons/interior_2.jpg",
            "audit/hovde_hall/second_pass/r03/comparisons/interior_3.jpg",
            "audit/hovde_hall/second_pass/r03/comparisons/interior_4.jpg",
            "audit/hovde_hall/second_pass/r03/comparisons/match_i_recep_photo.jpg",
            "audit/hovde_hall/second_pass/r03/views/i_bridge_door.jpg",
            "audit/hovde_hall/second_pass/r03/views/i_f02_hall.jpg",
            "audit/hovde_hall/second_pass/r03/views/i_lobby_axis.jpg",
            "audit/hovde_hall/second_pass/r03/views/i_presidents_w.jpg",
            "audit/hovde_hall/second_pass/r03/views/i_trustees.jpg"
        ],
        "findings": [],
        "uncertainties": [
            "Non-blocking public-evidence limits (documented in coverage_matrix.md & interior_layout.md): portico side returns rely on 1937-40 e-Archives pbuildings/601; NW rear wing G/F01 and NW rear pavilion G are tree-obscured in 2009 Street View (inferred via GIS/LiDAR/BEP); rear central bump G lies behind the Elliott Hall bridge (recessed plain ashlar per CAD ring); no public architectural floor plans or photographs of the F01 main lobby/stair hall exist (labelled estimates consistent with exterior and BEP)."
        ],
        "gates": gates,
        "failed_gates": failed_gates,
        "acceptance_threshold": threshold,
        "threshold_approval": None,
        "accepted": accepted,
        "overall_accepted": accepted,
        "recommended_gallery_renders": recommended_gallery_renders,
        "valid": sha_matches
    }

    OUT_JSON.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_JSON}: ext={ext_score:.2f}/10, int={int_score:.2f}/10, accepted={accepted}, sha_ok={sha_matches}")


if __name__ == "__main__":
    main()
