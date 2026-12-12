import json
from decimal import Decimal
from pathlib import Path

P = Path(__file__).parent
asset = "modular/buildings/massing_mann_hall_2b4ebda.blend"


def criterion(maximum, awarded, evidence, deductions):
    return {
        "max": maximum,
        "awarded": awarded,
        "evidence": evidence,
        "deductions": deductions,
    }


def evaluate():
    exterior = {
        "openings": criterion(
            "3.0",
            "2.1",
            ["P01, P02, 2007 frame 155; ext_01, ext_02, ext_09"],
            "Broad ribbon and curtain-wall rhythm exists; exact counts in inner east courts, south, west entry and transoms are not established; video too soft for counts.",
        ),
        "signature": criterion(
            "2.5",
            "1.9",
            ["P01, P02; ext_01, ext_02, ext_09"],
            "Drum and principal glazed facades recognizable; north canopy supports and soffit and west entrance detail remain unverified.",
        ),
        "proportions_roof": criterion(
            "2.0",
            "1.6",
            ["A01 and ext_08; P01 and frame 155 versus ext_01 and ext_09"],
            "Main flat roof, drum and east projections apparent; roof fittings differ or lack proof; views are not geometrically matched.",
        ),
        "materials": criterion(
            "1.5",
            "0.9",
            ["P01 and P02 versus ext_01 and ext_02"],
            "Render is conspicuously pale in brick and glass; illumination and viewpoint confound a material-only diagnosis.",
        ),
        "consistency": criterion(
            "1.0",
            "0.7",
            ["P01, P02, A01 and frame 155; exterior comparison sheets"],
            "Recognizable across observed views, but insufficient eye-level south and inner court coverage.",
        ),
    }
    interior = {
        "spatial_layout_circulation": criterion(
            "3.0",
            "1.9",
            ["P05, P07, frame 145; int_00, int_02, int_03; independent_probe.json"],
            "Rotunda and bridge represented and sampled joint continuous; full as-built route, stairs, rooms and clearance unverified.",
        ),
        "stair_bridge": criterion(
            "2.5",
            "1.8",
            ["P06 and frame 145; int_02 and stair_video_comparison.jpg"],
            "Sloping framed mesh and rail are present; visual match limited by viewing angle, exposure and crowd; stair route, panel dimensions, landing and tread details unverified.",
        ),
        "distinctive_elements": criterion(
            "2.0",
            "1.1",
            ["P05, P08; int_04 and interior_reference_pairs.jpg"],
            "Pod is lighter and flatter with broad gridded strip instead of darker timber and projecting rods; wall-light lengths/reflections differ.",
        ),
        "materials_furnishings": criterion(
            "1.5",
            "0.8",
            ["P07, P08; int_03, int_04"],
            "Carpet scale and motif differ; pod and atrium finishes differ under render lighting; private rooms and furnishings lack evidence.",
        ),
        "coverage_consistency": criterion(
            "1.0",
            "0.4",
            ["P05-P08, video frame 145; interior views"],
            "Evidence covers selected public areas only; private rooms, basement, dock and portions of circulation unverified.",
        ),
    }
    total = lambda cs: str(
        sum((Decimal(v["awarded"]) for v in cs.values()), Decimal("0"))
    )
    probe = json.loads((P / "independent_probe.json").read_text())
    return {
        "building_id": "massing_mann_hall_2b4ebda",
        "rank": 156,
        "revision": "r03",
        "asset_path": asset,
        "asset_sha256": probe["sha256"],
        "reviewer": "independent reviewer, did not build asset",
        "reviewed_at": "2026-12-11",
        "score": total(exterior),
        "exterior_score": total(exterior),
        "interior_score": total(interior),
        "max_score": "10.0",
        "criteria": exterior,
        "interior_criteria": interior,
        "evidence": [
            "Purdue P01 https://www.purdue.edu/uns/images/+2007/mann-hall-ext.jpg",
            "Purdue P05: interior_reference_pairs.jpg and the building source index",
            "Purdue P06 https://www.purdue.edu/uns/images/+2007/manns-centergift.jpg",
            "P07/P08 and A01: cited source snapshots in the accompanying reference comparison sheets and r03 research checkpoint",
            "Purdue dedication video https://www.purdue.edu/uns/mov/2007/07manndedication.mov, frames 145 and 155, 2007",
        ],
        "reviewed_views": [
            "ext_01",
            "ext_02",
            "ext_07",
            "ext_08",
            "ext_09",
            "int_00",
            "int_02",
            "int_03",
            "int_04",
            "r02 before-after sheets",
            "video frames 145,155",
        ],
        "findings": [
            "F2 seam is continuous in tested strip; one horizontal ray at x=-759.9,z=5.0 hits stair/bridge at y=-477.43; determine whether guard bounds usable route before calling all-width clearance passed.",
            "Mesh perimeter frames visible, source supports framed infill; view does not verify full stair configuration.",
            "Pod, carpet, wall light, palette and roof detail differences remain.",
            "Insufficient source coverage for inner east courts, south, canopy, private rooms and full circulation.",
        ],
        "uncertainties": [
            "No verified as-built floor plan or current-condition record; 2007 video low resolution and historical.",
            "Source and render viewpoints/lighting differ; do not interpret every apparent color difference as geometry error.",
            "No master or alignment check performed.",
        ],
        "gates": {
            "identity": "pass: Purdue source imagery and recognizable form",
            "exterior_reference_coverage": "fail: inner east courts, south and canopy",
            "no_material_exterior_discrepancies": "fail: unresolved colors and entry/roof features",
            "interior_reference_coverage": "fail: private rooms, full stairs and connection",
            "no_material_interior_discrepancies": "fail: pod, carpet, wall lights",
            "saved_file_reopen": "pass: Blender 5.3.0",
            "expected_collection_export": "pass: Asset_massing_mann_hall_2b4ebda exists",
            "portable_dependencies": "pass: eight file images packed, no external libraries",
            "no_regression_footprint_orientation_scale": "unverified: no independent dimensional comparison or alignment check; exterior changes not claimed",
            "landing_joint_continuity": "pass within sampled strip only",
            "landing_route_clearance": "unverified: edge ray obstruction; as-built route unknown",
            "master_integration": "not assessed, coordinator/Tobin only",
        },
        "acceptance_threshold": "10.0 exterior and interior and all relevant gates",
        "threshold_approval": None,
        "accepted": False,
    }


if __name__ == "__main__":
    result = evaluate()
    (P / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    print(
        "exterior",
        result["score"],
        "interior",
        result["interior_score"],
        "accepted",
        result["accepted"],
    )
