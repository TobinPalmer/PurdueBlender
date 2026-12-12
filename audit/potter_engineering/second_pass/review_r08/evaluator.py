import json
from decimal import Decimal
from pathlib import Path

p = Path(__file__).resolve().parent
# Scores are criterion-level judgments, including uncertainty; do not round.
ext = {
    "windows_and_openings": (
        "3.00",
        ["0.08"],
        [
            "North archival photo vs ../review_r06/north_precise.jpg; west.png and cam18; SW 1S05 opening lacks direct confirmation."
        ],
    ),
    "signature_architecture": (
        "2.50",
        ["0.06", "0.03", "0.05"],
        [
            "source.jpg vs candidate_se.png: SE flight/forecourt shallow; archive vs north detail fin feet simplified; south terrace and retaining offsets incomplete. Grade at stair is not measured."
        ],
    ),
    "proportions_roof": (
        "2.00",
        ["0.05", "0.04"],
        [
            "Roof r07/exterior/roof.png vs IndianaMap ortho; west.png vs cam18: roof vent details simplified, penthouse north/east finishes unseen."
        ],
    ),
    "materials_and_depth": (
        "1.50",
        ["0.07", "0.05"],
        [
            "source.jpg and archive photo vs candidate_se.png and north detail: brick and precast surface/weather variation simplified; lighting differs."
        ],
    ),
    "consistency": (
        "1.00",
        ["0.06"],
        [
            "Multiple principal and oblique r07 views, matched only approximately; ground west view remains occluded."
        ],
    ),
}
inter = {
    "floor_levels_and_slabs": (
        "3.00",
        ["0.03"],
        [
            "2016 plans, r07 4S04 arrival: whole penthouse circulation path not established."
        ],
    ),
    "layout_follows_evidence": (
        "3.00",
        ["0.08", "0.05"],
        [
            "2016 registered plans and labs photos: equipment placement uncertain; 2016, later SMART and 2023 fit-outs mixed."
        ],
    ),
    "signature_spaces": (
        "2.00",
        ["0.05", "0.10", "0.03"],
        [
            "pool.jpg vs ../r06/details/int_room141_pool_arena_F1.png: arena rigid; labs.jpg vs candidate_254.png and ../review_r06/lab_256.jpg: services and equipment simplified, added 254 crossing intersects mains; Malott and Fu furnishings undocumented."
        ],
    ),
    "materials_ceilings_lighting_glazing": (
        "2.00",
        ["0.06", "0.06", "0.04"],
        [
            "labs.jpg vs candidate_254.png and ../review_r06/lab_256.jpg: fixtures and concrete lack photo complexity; stairs aggregate and lighting, markers and hardware simplified. New service colors are approximate, not sampled materials."
        ],
    ),
}


def grade(criteria):
    result = {}
    total = Decimal("0")
    for name, (maximum, deductions, evidence) in criteria.items():
        award = Decimal(maximum) - sum(map(Decimal, deductions))
        total += award
        result[name] = {
            "max": float(maximum),
            "awarded": float(award),
            "deductions": [float(x) for x in deductions],
            "evidence": evidence,
        }
    return result, float(total)


e, es = grade(ext)
i, iscore = grade(inter)
a = json.loads((p / "candidate.json").read_text())
b = json.loads((p / "baseline.json").read_text())
assert a["sha256"] == "2f19190a875c66f17428fd86e51e61000cb45ace7d2c7a637852e0e54aa2b70a"
assert len(set(a["signatures"]) - set(b["signatures"])) == 10
assert all(a["signatures"].get(k) == v for k, v in b["signatures"].items())
result = {
    "building_id": "potter_engineering",
    "revision": "r08",
    "asset_path": "modular/buildings/potter_engineering.blend",
    "asset_sha256": a["sha256"],
    "baseline_sha256": b["sha256"],
    "reviewer": "Independent reviewer (did not model r08)",
    "reviewed_at": "2026-12-12T05:06:44.547980+00:00",
    "score": es,
    "exterior_score": es,
    "interior_score": iscore,
    "max_score": 10,
    "criteria": e,
    "interior_criteria": i,
    "evidence": [
        "candidate_254.png",
        "candidate_se.png",
        "labs.jpg",
        "source.jpg",
        "pool.jpg",
        "../review_r06/lab_256.jpg",
        "../r06/details/int_room141_pool_arena_F1.png",
        "../review_r06/north_precise.jpg",
        "candidate.json",
        "baseline.json",
        "../review_r07/review.md",
        "../review_r07/result.json",
    ],
    "reviewed_views": [
        "SE entrance and 254 newly rendered from exact r08; 256, pool and north r06; r07 roof and west; actual reference images. Prior images reused only for unchanged geometry; full material/node and lighting equivalence not established."
    ],
    "findings": [
        "SE stair shallower than photo; grade and historic tread elevations not established.",
        "Room 254 cross pipe intersects dark and pale mains in world-space surface test; add evidence-backed routing and clear junctions.",
        "Room 256 services and equipment under-modeled; 141 arena rigid; obtain evidence for Malott, Fu, penthouse route and west/penthouse.",
    ],
    "uncertainties": [
        "Reference coverage incomplete; exact pipe routing and light/dark pipe material composition not identified by photograph.",
        "No whole-scene material-node or evaluated-modifier equivalence proven; object signature checks raw geometry, object transforms and material slot names only.",
        "No site grade at the SE stair; render ground plane is a visualization assumption.",
        "Basement and mezzanine excluded per prior scope; no campus master or placement examined.",
    ],
    "gates": {
        "identity": True,
        "reopen_blender_5_3": True,
        "collection": True,
        "portable_external_files": True,
        "geometry_no_existing_object_regression": True,
        "adequate_reference_coverage": False,
        "no_unresolved_exterior_material_discrepancy": False,
        "interior_service_clearance": False,
        "master_integration": "not assessed",
    },
    "acceptance_threshold": 10.0,
    "threshold_approval": None,
    "accepted": False,
}
(p / "result.json").write_text(json.dumps(result, indent=2) + "\n")
print(es, iscore)
