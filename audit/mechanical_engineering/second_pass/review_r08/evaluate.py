import json, hashlib, sys
from decimal import Decimal as D
from pathlib import Path

p = Path(__file__).resolve().parent
asset, base = map(Path, sys.argv[1:])
hashfile = lambda q: hashlib.sha256(q.read_bytes()).hexdigest()
a = json.loads((p / "candidate.json").read_text())
b = json.loads((p / "baseline.json").read_text())
assert (
    hashfile(asset)
    == "6373312ecb0852bad399a8e8e3dd73fd26928e238e5ca7ffc297a62463972070"
)
assert (
    hashfile(base) == "8199925d3460870e50ce2b1517477050aebc071cb3d72d5159797ff98e62681a"
)
assert set(a["objects"]) == set(b["objects"])
assert all(
    a["objects"][k]["matrix"] == b["objects"][k]["matrix"]
    and a["objects"][k]["mesh_hash"] == b["objects"][k]["mesh_hash"]
    for k in a["objects"]
)


def item(maximum, deductions, citations):
    m = D(maximum)
    ds = [{"points": x, "reason": y} for x, y in deductions]
    return {
        "max": str(m),
        "awarded": str(m - sum((D(x) for x, _ in deductions), D(0))),
        "citations": citations,
        "deductions": ds,
    }


ext = {
    "windows_openings": item(
        "3.00",
        [
            ("0.14", "Unseen rear, court and return openings remain unverified."),
            (
                "0.11",
                "Gatewood frames and mullions appear heavy against M24; camera and reflections limit comparison.",
            ),
        ],
        ["source_M24.jpg", "comparison_M24.jpg", "coverage_matrix.md"],
    ),
    "signature_architecture": item(
        "2.50",
        [
            ("0.09", "1932 relief and incised carving are simplified."),
            ("0.06", "Doorhead and Gatewood capital details remain approximate."),
        ],
        ["M20", "source_M24.jpg", "r07_rv_m21_portal_frontal.png"],
    ),
    "proportions_roof": item(
        "2.00",
        [
            ("0.06", "Roof plant and edges simplified in earlier roof views."),
            ("0.04", "Rear roof and bridge junctions remain estimated."),
        ],
        ["M16", "M17", "r07 review and baseline mesh comparison"],
    ),
    "materials_depth": item(
        "1.50",
        [
            (
                "0.13",
                "Gatewood masonry remains smoother and more uniform than M24; exposure and angle differ.",
            ),
            (
                "0.12",
                "Roof texture and glazing reflection/visible fixtures remain uncertain.",
            ),
        ],
        ["comparison_M24.jpg", "r07_rv_m24_return_matched.png", "M16", "M17"],
    ),
    "whole_building": item(
        "1.00",
        [
            (
                "0.13",
                "No current detailed ground photography for several rear/court faces and junctions.",
            )
        ],
        ["coverage_matrix.md", "r07 review"],
    ),
}
inter = {
    "floor_levels_slabs": item(
        "3.00",
        [
            (
                "0.10",
                "Historic stair geometry and daylight are not established by a matched view/section.",
            ),
            ("0.10", "Gatewood connector ramp and landing remain unresolved."),
        ],
        [
            "source_I27.jpg",
            "source_I39.jpg",
            "r07_rv_stair_landing_matched.png",
            "r07_rv_1023_up_steps.png",
        ],
    ),
    "layout_evidence": item(
        "3.00",
        [
            ("0.09", "Exact partitions and fit-out remain estimated."),
            (
                "0.13",
                "I28 1932-vs-1929 location conflict prevents using prior pairing to certify layout.",
            ),
        ],
        ["source_I28.jpg", "r07_rv_i28_1929_corridor.png", "I10-I13"],
    ),
    "signature_spaces": item(
        "2.00",
        [
            ("0.10", "Atrium occupied storefront edge and displays are simplified."),
            (
                "0.08",
                "Portal stair appears less open but camera mismatch limits geometric inference.",
            ),
            ("0.04", "Classroom and unphotographed details remain simplified."),
        ],
        [
            "comparison_I14.jpg",
            "source_I27.jpg",
            "r07_rv_stair_landing_matched.png",
            "I15",
            "I18",
        ],
    ),
    "materials_ceilings_lighting": item(
        "2.00",
        [
            (
                "0.17",
                "I14 atrium is brighter and more naturally daylit than the fresh render; different exposure and reviewer lighting limit interpretation.",
            ),
            ("0.13", "Shop, display and furniture detailing remains indicative."),
        ],
        ["comparison_I14.jpg", "I18", "I31", "I34"],
    ),
}


def total(c):
    return str(sum((D(i["awarded"]) for i in c.values()), D(0)))


gates = {
    "identity": "pass: Gatewood entrance and atrium agree with M24 and I14",
    "reference_coverage": "fail: rear and court photographs insufficient",
    "no_unresolved_exterior_discrepancies": "fail: masonry and mullion fidelity remain uncertain or visibly simplified",
    "interior_discrepancies": "fail: stair, connector, corridor provenance and atrium lighting remain open",
    "fresh_open": "pass: Blender 5.3 independently reopened both files",
    "collection_export": "pass: expected collection contains 312 objects",
    "portability": "pass: no libraries or unpacked FILE images in direct check; procedural dependencies not exhaustively audited",
    "footprint_orientation_scale_regression": "partial: mesh-coordinate and world-matrix comparisons pass; modifiers and evaluated footprint were not independently compared",
    "master_integration": "not checked; Tobin only",
}
r = {
    "building_id": "mechanical_engineering",
    "revision": "r08",
    "asset_path": "modular/buildings/mechanical_engineering.blend",
    "asset_sha256": hashfile(asset),
    "baseline_path": "frozen r07 library",
    "baseline_sha256": hashfile(base),
    "reviewer": "independent reviewer (did not build r08)",
    "reviewed_at": "2026-12-12T05:09:21.759467+00:00",
    "score": total(ext),
    "exterior_score": total(ext),
    "interior_score": total(inter),
    "max_score": "10.00",
    "criteria": ext,
    "interior": {"score": total(inter), "max_score": "10.00", "criteria": inter},
    "evidence": [
        "comparison_M24.jpg",
        "comparison_I14.jpg",
        "candidate.json",
        "baseline.json",
        "artifact_sha256.json",
        "r07 targeted review and source index",
    ],
    "reviewed_views": [
        "candidate_probe_nw.png",
        "candidate_i14.png",
        "baseline_probe_nw.png",
        "baseline_i14.png",
        "r07_rv_m21_portal_frontal.png",
        "r07_rv_stair_landing_matched.png",
        "r07_rv_i28_1929_corridor.png",
        "r07_rv_1023_up_steps.png",
    ],
    "findings": [
        "Acquire rear and court elevations and verify masonry, glazing and roof details.",
        "Obtain plan or corroborating image to locate I28; do not infer a 1929 corridor error from this pair.",
        "Obtain matched stair photographs and section; resolve Gatewood ramp/landing independently.",
        "Compare atrium under documented exposure/daylighting before calibrating materials.",
    ],
    "uncertainties": [
        "Source-to-camera comparisons are approximate, not calibrated; source exposure and lighting unknown.",
        "Prior r07 views are historical, not fresh r08 renders; baseline comparison covers mesh coordinates, topology and transforms only, not all modifiers or shader nodes.",
        "Principal elevation and roof views were not independently re-rendered in this review.",
    ],
    "gates": gates,
    "acceptance_threshold": "10.00",
    "threshold_approval": None,
    "accepted": False,
    "overall_accepted": False,
    "valid": True,
    "grade_scope": "Provisional independent scores: constrained source and render coverage; no 10/10 acceptance.",
}
(p / "result.json").write_text(json.dumps(r, indent=2) + "\n")
print("exterior", r["exterior_score"], "interior", r["interior_score"])
