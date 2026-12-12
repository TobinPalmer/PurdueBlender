import hashlib, json, sys
from pathlib import Path

P = Path(__file__).parent
asset = Path(sys.argv[1])
sha = hashlib.sha256(asset.read_bytes()).hexdigest()
assert sha == "b7421164bd8cb62b0309ddc696d52ac24796260f6c980b534cabcc2466583cea"


def criterion(maximum, award, evidence, deduction):
    return dict(maximum=maximum, awarded=award, evidence=evidence, deduction=deduction)


ext = {
    "openings": criterion(
        3,
        2.60,
        [
            "ecn68_1340.jpg",
            "render_r08/north_webcam_pose.jpg",
            "r07 review north/west/east views",
        ],
        "North arrangement broadly corresponds; east, south and per-floor counts not adequately verified.",
    ),
    "signature": criterion(
        2.5,
        2.15,
        ["ecn68_1340.jpg", "render_r08/north_webcam_pose.jpg"],
        "Pale entrance surround present; remaining broad dark roof and heavy returns differ in appearance from source, exact thickness uncertain.",
    ),
    "proportions_roof": criterion(
        2,
        1.80,
        ["ecn68_1340.jpg", "render_r08/north_webcam_pose.jpg"],
        "North massing broadly corresponds; whole roof and other facades not independently covered.",
    ),
    "materials_depth": criterion(
        1.5,
        1.20,
        [
            "ecn68_1340.jpg",
            "render_r08/north_webcam_pose.jpg",
            "r07 review west and east",
        ],
        "North top still predominantly dark versus photo; glazing appearance varies and lighting does not match.",
    ),
    "whole_building": criterion(
        1,
        0.85,
        ["r07 review", "comparison.json", "data_comparison.json"],
        "Geometry continuity supports limited carry-forward; lacking full independent multi-view coverage.",
    ),
}
inter = {
    "layout": criterion(
        2,
        1.60,
        [
            "../sources/purdue_dedication_highbay_0067.jpg",
            "render_r08/high_bay_cross.jpg",
            "r07 review",
        ],
        "High bay identifiable; remaining rooms and layout not comprehensively inspected.",
    ),
    "structure_ceiling": criterion(
        2.5,
        2.00,
        [
            "../sources/purdue_dedication_highbay_0067.jpg",
            "render_r08/high_bay_cross.jpg",
            "r08_inspect.json",
        ],
        "Exposed deck and crane read plausibly; exact deck density and beam joins not established.",
    ),
    "fixtures_equipment": criterion(
        2,
        1.55,
        [
            "../sources/purdue_dedication_highbay_0067.jpg",
            "render_r08/high_bay_cross.jpg",
            "r08_inspect.json",
        ],
        "Pendant surface contacts resolved against ribs; physical drop, support and other services remain unverified.",
    ),
    "materials_lighting": criterion(
        1.5,
        1.20,
        [
            "../sources/purdue_dedication_highbay_0067.jpg",
            "render_r08/high_bay_cross.jpg",
        ],
        "Viewpoint and illumination differ, limiting comparison; room material fidelity uncertain.",
    ),
    "coverage_consistency": criterion(
        2,
        1.50,
        ["r07 review", "comparison.json"],
        "Alcove, teaching lab and other rooms remain approximate or unseen.",
    ),
}


def grade(criteria):
    return round(sum(c["awarded"] for c in criteria.values()), 10)


gates = {
    "identity": "pass, bounded by photographed north facade and signage",
    "exterior_reference_coverage": "fail: east and other views incomplete",
    "material_exterior_discrepancies": "fail: north entrance roof appearance unresolved",
    "interior_reference_coverage": "fail: several rooms not adequately photographed or independently inspected",
    "interior_discrepancies": "fail: physical fixture and ceiling intent and room fidelity unresolved",
    "saved_file_reopen": "pass: both exact assets in Blender 5.3.0",
    "expected_collection": "pass: Asset_lambertus_hall",
    "portable_dependencies": "partial: no linked libraries or unpacked FILE images; all other dependency types not audited",
    "footprint_orientation_scale_regression": "partial: raw/evaluated geometry comparison supports unchanged meshes other than pendants; no master alignment verification",
    "master_integration": "not assessed: coordinator/Tobin",
}
r = {
    "building_id": "lambertus_hall",
    "revision": "r08",
    "asset_path": "modular/buildings/lambertus_hall.blend",
    "asset_sha256": sha,
    "baseline_sha256": "8ca98ad1bf8d2ee2c8aa38497a43d2869b921c6b20f61d00485a099fbe47e1c6",
    "reviewer": "independent reviewer",
    "reviewed_at": "2026-12-12T05:42:13.286731+00:00",
    "scores_provisional": True,
    "exterior": {"score": grade(ext), "max_score": 10, "criteria": ext},
    "interior": {"score": grade(inter), "max_score": 10, "criteria": inter},
    "evidence": [
        "ecn68_1340.jpg",
        "../sources/purdue_dedication_highbay_0067.jpg",
        "render_r08/north_webcam_pose.jpg",
        "render_r08/high_bay_cross.jpg",
        "../r08/r07/north_webcam_pose.jpg",
        "../r08/r07/high_bay_cross.jpg",
        "r07_inspect.json",
        "r08_inspect.json",
        "comparison.json",
        "data_comparison.json",
    ],
    "reviewed_views": [
        "north elevated camera approximate pose",
        "high bay cross approximate pose",
        "r07 independent review findings (limited carry-forward)",
    ],
    "findings": [
        "North portal front coping lightened but broad dark surface remains; investigate source geometry and material using matched close views.",
        "Deck/pendant surface intersections present in r07 and absent in r08 for tested meshes; containment candidate check also found none.",
        "Deck/beam intersections persist; possible structural joins, intent unverified.",
        "Purdue photo shows suspended lights but cannot establish exact fixture drop or revised offsets.",
        "East facade and other rooms require additional references and views.",
    ],
    "uncertainties": [
        "Camera, light and reflections differ between source and render.",
        "Component collision and containment checks cover only named deck, pendant and beam mesh objects; they do not test all services or establish measured clearances and intent.",
        "Geometry comparison rounds coordinates to 1e-6 and does not fully cover settings, dependencies or appearance.",
        "No master alignment or integration assessed.",
    ],
    "gates": gates,
    "acceptance_threshold": 10.0,
    "threshold_approval": None,
    "accepted": False,
}
r["score"] = r["exterior_score"] = r["exterior"]["score"]
r["interior_score"] = r["interior"]["score"]
(P / "result.json").write_text(json.dumps(r, indent=2) + "\n")
print(
    "exterior",
    r["exterior"]["score"],
    "interior",
    r["interior"]["score"],
    "accepted",
    r["accepted"],
)
