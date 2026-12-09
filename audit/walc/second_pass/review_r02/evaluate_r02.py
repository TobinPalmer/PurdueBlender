#!/usr/bin/env python3
"""Independent visual review evaluator for WALC (review_r02)."""
import datetime
import hashlib
import json
import os

REPO_ROOT = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"
ASSET_REL = "modular/buildings/walc.blend"
ASSET_ABS = os.path.join(REPO_ROOT, ASSET_REL)
OUT_DIR = os.path.join(REPO_ROOT, "audit/walc/second_pass/review_r02")

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def score_criterion(max_pts, deductions):
    ded = round(sum(d["points"] for d in deductions), 4)
    return round(max(0.0, max_pts - ded), 2)

def evaluate():
    asset_sha = sha256_file(ASSET_ABS)
    asset_size = os.path.getsize(ASSET_ABS)
    with open(os.path.join(OUT_DIR, "fresh_open_inspect.json"), "r") as f:
        insp = json.load(f)

    ext_criteria = {
        "windows_openings": {
            "label": "Window/opening placement, counts, rhythm, proportions, frames and glazing divisions on all elevations",
            "max": 3.0,
            "deductions": [
                {
                    "id": "E2-W1",
                    "points": 0.25,
                    "reason": "Continuous ground-floor limestone base plinth (Z=0..1.0 m) crosses directly in front of the SE wing east entrance, central east low-wing limestone entrance, and North center entrance, blocking the bottom ~1.0 m of those double doors behind a solid stone knee-wall.",
                    "evidence": "V09 gallery_southeast_dean_2021.png, V02 purdue_2018_facade.jpg",
                    "view": "audit/walc/second_pass/review_r02/renders/ext_13_det_se_bay_east.png, ext_08_elev_east.png, ext_09_elev_north.png",
                },
                {
                    "id": "E2-W2",
                    "points": 0.10,
                    "reason": "An interior L2 chair and table leg (WALC_SP_Interior_chair at (2.63, -41.75, 5.94) & WALC_SP_Interior_steel) protrude 0.72 m outside the east-canted face of the SW bay right under the L2 window sill.",
                    "evidence": "V09 gallery_southeast_dean_2021.png",
                    "view": "audit/walc/second_pass/review_r02/renders/ext_10_elev_south.png, ext_03_obl_se_hero.png",
                },
            ],
        },
        "signature_architecture": {
            "label": "Signature architecture: arches, entrances, columns, towers, ornament and other defining details",
            "max": 2.5,
            "deductions": [
                {
                    "id": "E2-S1",
                    "points": 0.10,
                    "reason": "East and North entrance portals have solid limestone base walls blocking their thresholds instead of full-height ground-level glazed double doors meeting the entry steps.",
                    "evidence": "V09 gallery_southeast_dean_2021.png",
                    "view": "audit/walc/second_pass/review_r02/renders/ext_13_det_se_bay_east.png, ext_08_elev_east.png",
                },
            ],
        },
        "proportions_wings_roof": {
            "label": "Overall proportions, wings/setbacks, roof form and silhouette",
            "max": 2.0,
            "deductions": [
                {
                    "id": "E2-R1",
                    "points": 0.05,
                    "reason": "Minor residual white diagonal sliver at the SW hip-to-west-gable ridge intersection and tiny dark eave notch at the SW valley corner.",
                    "evidence": "V10 aerial_world_imagery.png, V03 purdue_2017_day.jpg",
                    "view": "audit/walc/second_pass/review_r02/renders/ext_14_det_roof_monitor.png, ext_06_top_ortho_v10.png",
                },
            ],
        },
        "materials_color_depth": {
            "label": "Material/color fidelity, surface scale, trim and facade depth",
            "max": 1.5,
            "deductions": [],
        },
        "whole_building_consistency": {
            "label": "Whole-building visual consistency across all elevations and matched oblique views",
            "max": 1.0,
            "deductions": [
                {
                    "id": "E2-C1",
                    "points": 0.05,
                    "reason": "Protruding L2 chair on SW canted bay and continuous stone base blocking East/North entrance thresholds.",
                    "evidence": "V09 gallery_southeast_dean_2021.png",
                    "view": "audit/walc/second_pass/review_r02/renders/ext_10_elev_south.png, ext_13_det_se_bay_east.png",
                },
            ],
        },
    }

    int_criteria = {
        "floor_levels_slabs": {
            "label": "Floor levels and slabs agree with openings and floor counts",
            "max": 3.0,
            "deductions": [
                {
                    "id": "I2-F1",
                    "points": 0.20,
                    "reason": "L2 SW classroom chair & table leg (WALC_SP_Interior_chair, WALC_SP_Interior_steel at (2.63, -41.75, 5.94)) clip 0.72 m outside the exterior east-canted wall of the SW bay.",
                    "evidence": "V09 gallery_southeast_dean_2021.png",
                    "view": "audit/walc/second_pass/review_r02/renders/ext_10_elev_south.png",
                },
                {
                    "id": "I2-F2",
                    "points": 0.10,
                    "reason": "L3 east classroom solid white partition walls and door frames (X ~ 15.0) collide with / protrude through the L3 east atrium glass curtain wall, creating floating white panels and orphaned door frames in the glass.",
                    "evidence": "Turner turner_002.jpg",
                    "view": "audit/walc/second_pass/review_r02/renders/int_02_atrium_L2_NE.png, int_03_atrium_L2_S_elev.png",
                },
            ],
        },
        "layout_evidence": {
            "label": "Layout follows evidence (estimates plausible, consistent and labelled)",
            "max": 3.0,
            "deductions": [
                {
                    "id": "I2-L1",
                    "points": 0.05,
                    "reason": "Orphaned classroom doorway walls overlap the continuous L3 east atrium curtain wall; L3 east rooms should be entered cleanly from the corridor side leaving pure continuous atrium glazing per turner_002.jpg.",
                    "evidence": "Turner turner_002.jpg",
                    "view": "audit/walc/second_pass/review_r02/renders/int_02_atrium_L2_NE.png, int_03_atrium_L2_S_elev.png",
                },
            ],
        },
        "signature_spaces": {
            "label": "Signature interior spaces",
            "max": 2.0,
            "deductions": [
                {
                    "id": "I2-S1",
                    "points": 0.10,
                    "reason": "Central Atrium L3 east curtain wall has colliding white wall/door panels breaking the clean continuous glass elevation overlooking the atrium.",
                    "evidence": "Turner turner_002.jpg",
                    "view": "audit/walc/second_pass/review_r02/renders/int_02_atrium_L2_NE.png, int_03_atrium_L2_S_elev.png",
                },
                {
                    "id": "I2-S2",
                    "points": 0.05,
                    "reason": "Hiler Theater shows a narrow exposed white vertical strip at the stage-right rear corner seam and exterior daylight leaking onto stage-left through the SW canted bay; add dark blackout backing/shades behind theater walls per turner_005.jpg.",
                    "evidence": "Turner turner_005.jpg",
                    "view": "audit/walc/second_pass/review_r02/renders/int_05_hiler_theater.png",
                },
                {
                    "id": "I2-S3",
                    "points": 0.05,
                    "reason": "L3 glass study pods and walkway are dim inside compared to the brightly lit white acoustic ceiling grid in turner_004.jpg; add crisp linear LED ceiling fixtures inside pods and walkway.",
                    "evidence": "Turner turner_004.jpg",
                    "view": "audit/walc/second_pass/review_r02/renders/int_06_L3_walkway_pods.png",
                },
            ],
        },
        "materials_lighting_glazing": {
            "label": "Interior materials, ceilings and lighting; nothing wrong through glazing",
            "max": 2.0,
            "deductions": [
                {
                    "id": "I2-M1",
                    "points": 0.15,
                    "reason": "L2 library book spines (WALC_SP_Book_Spines) use an oversized chunky vertical TEX_BRICK shader with wide beige grid lines that reads like striped paneling/tiles rather than varied rows of library books.",
                    "evidence": "Turner turner_002.jpg",
                    "view": "audit/walc/second_pass/review_r02/renders/int_07_L2_stacks_east.png",
                },
                {
                    "id": "I2-M2",
                    "points": 0.10,
                    "reason": "Through-glazing and wall-collision artifacts: chair protruding through SW canted bay, white wall/door frames clipping through L3 atrium glass, and dim L3 study pods.",
                    "evidence": "Turner turner_002.jpg, turner_004.jpg",
                    "view": "audit/walc/second_pass/review_r02/renders/ext_10_elev_south.png, int_02_atrium_L2_NE.png, int_06_L3_walkway_pods.png",
                },
            ],
        },
    }

    for c in ext_criteria.values():
        c["awarded"] = score_criterion(c["max"], c["deductions"])
    for c in int_criteria.values():
        c["awarded"] = score_criterion(c["max"], c["deductions"])

    ext_score = round(sum(c["awarded"] for c in ext_criteria.values()), 2)
    int_score = round(sum(c["awarded"] for c in int_criteria.values()), 2)

    all_ext_findings = [{"criterion": k, **d} for k, v in ext_criteria.items() for d in v["deductions"]]
    all_int_findings = [{"criterion": k, **d} for k, v in int_criteria.items() for d in v["deductions"]]

    gates = {
        "correct_identity": {
            "result": "pass",
            "evidence": f"Real {asset_size:,}-byte .blend, SHA-256 {asset_sha}, Building_walc / Asset_walc / AssetRoot_walc identity transform.",
        },
        "adequate_reference_coverage": {
            "result": "pass",
            "evidence": "Full exterior + interior reference dossier in research/second_pass/buildings/walc/ plus audit/walc/second_pass/coverage_matrix.md and interior_layout.md explicitly documenting verified vs estimated zones and basement scope.",
        },
        "no_unresolved_material_discrepancy": {
            "result": "fail",
            "evidence": "6 remaining surgical defects (continuous limestone base blocking East/North entrance doors, L2 chair protruding 0.72 m out SW canted bay, white wall panels colliding with L3 atrium glass, chunky TEX_BRICK book spines, minor SW roof valley sliver, theater corner seam/light leak & dim L3 pods).",
        },
        "saved_file_reopen": {
            "result": "pass",
            "evidence": f"Clean fresh-open in Blender {insp['blender_version']} (68 objects, 66 meshes, 144,783 polys, 46 materials, 0 errors).",
        },
        "expected_collection_export": {
            "result": "pass",
            "evidence": "Asset_walc / Building_walc / AssetRoot_walc identity transform preserved.",
        },
        "portable_dependencies": {
            "result": "pass",
            "evidence": "0 linked libraries, 0 unpacked/missing images, 0 objects without material or UVMap; all 8 packed PNG textures use portable project-relative //..\\..\\audit\\walc\\second_pass\\textures\\... paths.",
        },
        "no_footprint_scale_regression": {
            "result": "pass",
            "evidence": "Local bounds X=[-18.84, 43.72], Y=[-44.44, 45.84], Z=[-5.05, 22.536]; main walls locked to GIS FID 906, east canopy trimmed to 1.50 m preserving Potter Engineering clearance, north canopy inside eave.",
        },
    }

    failed_gates = [k for k, v in gates.items() if v["result"] != "pass"]

    result = {
        "building_id": "walc",
        "building_name": "Thomas S. and Harvey D. Wilmeth Active Learning Center",
        "rank": 1,
        "revision": "r02",
        "review_round": "review_r02",
        "review_mode": "exterior_and_interior",
        "asset_path": ASSET_REL,
        "asset_sha256": asset_sha,
        "asset_size_bytes": asset_size,
        "reviewer": "walc-grader (independent visual reviewer)",
        "reviewed_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "score": ext_score,
        "exterior_score": ext_score,
        "interior_score": int_score,
        "combined_average_score": round((ext_score + int_score) / 2.0, 2),
        "max_score": 10,
        "criteria": ext_criteria,
        "interior": {
            "score": int_score,
            "max_score": 10,
            "criteria": int_criteria,
            "findings": all_int_findings,
            "accepted": int_score >= 10.0 and len(all_int_findings) == 0,
        },
        "evidence": [
            "research/second_pass/buildings/walc/README.md",
            "audit/walc/second_pass/coverage_matrix.md",
            "audit/walc/second_pass/interior_layout.md",
            "audit/walc/second_pass/review_r02/fresh_open_inspect.json",
            "V01-V10 exterior photos + Turner 002-005 interior photos + 2018 IN LiDAR + Purdue GIS FID 906",
        ],
        "reviewed_views": sorted(
            f"audit/walc/second_pass/review_r02/renders/{fn}"
            for fn in os.listdir(os.path.join(OUT_DIR, "renders"))
            if fn.endswith(".png")
        ),
        "findings": all_ext_findings,
        "uncertainties": [
            "Far NE ground-level service zone and basement (LB, Z=-5.0 m) finishes remain documented plan-backed estimates in coverage_matrix.md and interior_layout.md.",
        ],
        "gates": gates,
        "failed_gates": failed_gates,
        "acceptance_threshold": 10.0,
        "threshold_approval": None,
        "accepted": False,
        "overall_accepted": False,
    }

    out_json = os.path.join(OUT_DIR, "result.json")
    with open(out_json, "w") as f:
        json.dump(result, f, indent=2)
    print(f"Saved {out_json}: Exterior={ext_score}/10.0, Interior={int_score}/10.0, Failed gates={failed_gates}")

if __name__ == "__main__":
    evaluate()
