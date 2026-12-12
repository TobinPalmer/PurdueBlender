#!/usr/bin/env python3
"""Reproduce provisional visual scores from documented reviewer judgments, not geometry metrics."""

from decimal import Decimal
import json, hashlib, sys
from pathlib import Path

here = Path(__file__).resolve().parent
asset = Path(sys.argv[1])
expected = "8ca98ad1bf8d2ee2c8aa38497a43d2869b921c6b20f61d00485a099fbe47e1c6"
hashval = hashlib.sha256(asset.read_bytes()).hexdigest()
assert hashval == expected, "candidate changed or wrong asset"


def criterion(name, maximum, awarded, evidence, deduction):
    return dict(
        name=name,
        maximum=maximum,
        awarded=awarded,
        citations=evidence,
        deductions=deduction,
    )


exterior = [
    criterion(
        "Openings",
        "3.0",
        "2.65",
        ["east.jpg", "north.jpg", "west.jpg"],
        "East current outdoor coverage incomplete; other elevations require complete source-matched recheck.",
    ),
    criterion(
        "Signature architecture",
        "2.5",
        "2.20",
        ["north.jpg"],
        "Portal roof remains dark and return depth/shape differs from webcam.",
    ),
    criterion(
        "Proportions and silhouette",
        "2.0",
        "1.85",
        ["north.jpg", "west.jpg"],
        "Full roof and other elevations not independently verified.",
    ),
    criterion(
        "Materials and depth",
        "1.5",
        "1.25",
        ["north.jpg", "west.jpg", "east.jpg"],
        "Glass is changed globally; roof appears dark; neutral illumination cannot reproduce surrounding reflections.",
    ),
    criterion(
        "Whole-building consistency",
        "1.0",
        "0.80",
        ["north.jpg", "west.jpg", "east.jpg"],
        "South and complete obliques not reviewed from exact revision.",
    ),
]
interior = [
    criterion(
        "Floor levels and slabs",
        "3.0",
        "2.70",
        ["r06_review_reference.md", "interior.jpg"],
        "Prior review identified commons level change; current floor views not independently checked.",
    ),
    criterion(
        "Layout follows evidence",
        "3.0",
        "2.35",
        ["r06_review_reference.md", "interior.jpg"],
        "Unseen rooms, alcove and teaching lab require source-supported matching.",
    ),
    criterion(
        "Signature spaces",
        "2.0",
        "1.55",
        ["interior.jpg", "inspection.json"],
        "Estimated regular deck grid; source does not establish sections, spacing or all intersections.",
    ),
    criterion(
        "Materials, ceilings and lighting",
        "2.0",
        "1.45",
        ["interior.jpg"],
        "Fixtures and equipment simplified; source and render lighting differ; room reference coverage incomplete.",
    ),
]


def total(a):
    return str(sum((Decimal(x["awarded"]) for x in a), Decimal("0")))


result = dict(
    building_id="lambertus_hall",
    revision="r07",
    asset_path="modular/buildings/lambertus_hall.blend",
    asset_sha256=hashval,
    reviewer="independent review sub-agent",
    reviewed_at="2026-12-12T05:22:01.027741+00:00",
    max_score="10.0",
    exterior=dict(score=total(exterior), criteria=exterior),
    interior=dict(score=total(interior), criteria=interior),
    score_status="provisional: incomplete evidence; current room and floor views not comprehensively inspected",
    acceptance_threshold="10.0",
    threshold_approval=None,
    accepted=False,
    reviewed_views=[
        "north webcam pose",
        "west",
        "east",
        "high-bay cross",
        "east alcove supplied render",
    ],
    evidence=[
        "north.jpg",
        "west.jpg",
        "east.jpg",
        "interior.jpg",
        "inspection.json",
        "r06_review_reference.md",
    ],
    findings=[
        "Portal roof appears dark and entrance returns still too broad/deep.",
        "Deck members overlap roof beams and fixture bounding volumes; exact collision and design need checking.",
        "Shared glass change visible east and west; north uses a separate material on part of glazing.",
    ],
    uncertainties=[
        "Frozen r06 asset not obtained; cannot compare actual raw/evaluated geometry across revisions.",
        "High-bay before supplied is r04, not r06.",
        "East outdoor photographs and room coverage incomplete.",
        "Controlled render differs in lighting and reflection environment; before/after not a measurement.",
    ],
    gates={
        "candidate_hash": "pass",
        "saved_file_reopen_blender_5_3": "pass",
        "expected_collection": "pass",
        "portable_dependencies": "pass for libraries and unpacked FILE images",
        "correct_identity": "provisional pass",
        "reference_coverage": "fail",
        "no_material_exterior_discrepancies": "fail",
        "interior_reference_coverage": "fail",
        "no_material_interior_discrepancies": "fail",
        "raw_evaluated_comparison_to_frozen_r06": "not verified",
        "footprint_orientation_scale_regression": "not verified; master and alignment not inspected",
        "master_integration": "not checked",
    },
    review_scope="Partial independent review; visual scores are provisional and are not acceptance.",
)
result["score"] = result["exterior_score"] = result["exterior"]["score"]
result["interior_score"] = result["interior"]["score"]
(here / "result.json").write_text(json.dumps(result, indent=2) + "\n")
print(
    "exterior",
    result["exterior"]["score"],
    "interior",
    result["interior"]["score"],
    "accepted",
    result["accepted"],
)
