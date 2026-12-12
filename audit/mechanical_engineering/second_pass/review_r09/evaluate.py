from decimal import Decimal
import hashlib, json, sys
from pathlib import Path

p = Path(__file__).resolve().parent
candidate, baseline = map(Path, sys.argv[1:])


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


assert (
    sha(candidate) == "650ff16f338098ab9a29984e77e8e859e85c0b08a813932068d3657580f26f7a"
)
assert (
    sha(baseline) == "6373312ecb0852bad399a8e8e3dd73fd26928e238e5ca7ffc297a62463972070"
)


def criterion(maximum, awarded, citations, deduction):
    return {
        "max": maximum,
        "awarded": awarded,
        "citations": citations,
        "deductions": deduction,
    }


ext = {
    "windows_openings": criterion(
        "3.0",
        "2.4",
        [
            "candidate_probe_nw.png",
            "../review_r08/comparison_M24.jpg",
            "exterior_context.jpg",
        ],
        "Return bay count and glazing divisions not reliably matched; rear/court openings lack comparable close views; visible Gatewood frames read heavy in rough comparison.",
    ),
    "signature_architecture": criterion(
        "2.5",
        "2.1",
        [
            "candidate_probe_nw.png",
            "../review_r08/comparison_M24.jpg",
            "exterior_context.jpg",
        ],
        "Entrance form recognizable but ornamental profiles and stone depth simplified; multiple entrances lack matched close views.",
    ),
    "proportions_roof": criterion(
        "2.0",
        "1.8",
        ["exterior_context.jpg", "candidate_probe_nw.png"],
        "Wing arrangement broadly consistent with aerial and historical view; plant, roof junctions and occluded surfaces remain approximate; model roof view is r06.",
    ),
    "materials_depth": criterion(
        "1.5",
        "1.3",
        ["candidate_probe_nw.png", "../review_r08/comparison_M24.jpg"],
        "Masonry appears more uniform and details less articulated than source; camera, light, source age restrict precise color inference.",
    ),
    "whole_building": criterion(
        "1.0",
        "0.8",
        ["exterior_context.jpg", "candidate_probe_nw.png"],
        "New candidate coverage is incomplete for all elevations/roof, especially rear and courtyards; r06 overview is historical context only.",
    ),
}
inter = {
    "floor_levels_slabs": criterion(
        "3.0",
        "2.4",
        ["independent_I14_comparison.jpg", "interior_unlocated_evidence.jpg"],
        "Atrium floor/void identifiable but landing and level transitions not established by calibrated sections; not all floors checked.",
    ),
    "layout_evidence": criterion(
        "3.0",
        "2.1",
        [
            "interior_unlocated_evidence.jpg",
            "../r09_research/reference_discrepancies.md",
        ],
        "Whole-building room and corridor layouts lack current location-confirmed views; I28 likely 1929 but unconfirmed; I39 unlocated.",
    ),
    "signature_spaces": criterion(
        "2.0",
        "1.5",
        ["independent_I14_comparison.jpg", "interior_unlocated_evidence.jpg"],
        "Atrium clock, skylight and rail recognizable; I27 stair cannot be reliably located and matched to rendered stair; other spaces not independently covered.",
    ),
    "materials_ceilings_lighting": criterion(
        "2.0",
        "1.6",
        ["independent_I14_comparison.jpg"],
        "Upper carpet now mottled, whereas source has directional tiled weave; lighting/camera differ, glass and ceiling comparisons provisional; other room finishes incomplete.",
    ),
}


def total(c):
    return str(sum((Decimal(v["awarded"]) for v in c.values()), Decimal(0)))


r = {
    "building_id": "mechanical_engineering",
    "revision": "r09",
    "asset_path": "modular/buildings/mechanical_engineering.blend",
    "published_asset_path": "modular/buildings/mechanical_engineering.blend",
    "asset_sha256": sha(candidate),
    "baseline_path": "frozen r08 library",
    "baseline_sha256": sha(baseline),
    "reviewer": "independent reviewer, not builder",
    "reviewed_at": "2026-12-12T05:34:47.121005+00:00",
    "score": total(ext),
    "exterior_score": total(ext),
    "interior_score": total(inter),
    "max_score": "10.0",
    "criteria": ext,
    "interior_criteria": inter,
    "evidence": [
        "independent_I14_comparison.jpg",
        "candidate_probe_nw.png",
        "../review_r08/comparison_M24.jpg",
        "exterior_context.jpg",
        "interior_unlocated_evidence.jpg",
        "r08_inspection.json.gz",
        "r09_inspection.json.gz",
        "review.md",
    ],
    "reviewed_views": [
        "fresh exact r08 and r09 atrium identical camera",
        "fresh r09 northwest exterior; additional probes if present",
        "real I14",
        "real M24",
        "real exterior photographs and aerial",
        "historical r06 exterior/roof and r07 interior; not fresh candidate views",
    ],
    "findings": [
        "I14 carpet lacks source directional tile pattern; lighting and camera differ",
        "M24 return cannot be reliably counted with available camera",
        "interior connections and multiple rooms remain unverified",
    ],
    "uncertainties": [
        "I27 location provisional",
        "I28 probable 1929 but unconfirmed",
        "I39 unlocated; not proof of a ramp",
        "rear/court elevations, roof plant and comprehensive interior coverage remain incomplete",
        "data diff does not cover all Blender properties or evaluated geometry",
    ],
    "gates": {
        "identity": "pass: recognizable building and asset collection",
        "exterior_reference_coverage": "fail: rear/court and matched views incomplete",
        "no_material_exterior_discrepancies": "fail: material detail and openings remain unresolved",
        "interior_coverage_and_discrepancies": "fail: rooms and connections unresolved",
        "saved_file_reopen": "pass: both opened in Blender 5.3",
        "expected_collection_export": "pass: Asset_mechanical_engineering exists; integration not tested",
        "portable_dependencies": "pass: no linked libraries or unpacked FILE images in inspected data; no full dependency audit",
        "no_regression_verified_footprint_orientation_scale": "partial: sampled base mesh/topology and world matrices unchanged; modifiers and evaluated geometry not exhaustively compared; no placement verification",
        "master_integration": "not checked: Tobin-only separate gate",
    },
    "acceptance_threshold": "10.0 each",
    "threshold_approval": None,
    "accepted": False,
    "provisional": True,
}
(p / "result.json").write_text(json.dumps(r, indent=2) + "\n")
print(
    "exterior",
    r["exterior_score"],
    "interior",
    r["interior_score"],
    "accepted",
    r["accepted"],
)
