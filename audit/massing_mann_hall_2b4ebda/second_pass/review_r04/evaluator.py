from decimal import Decimal
import sys

#!/usr/bin/env python3
"""Independent visual judgment encoded as auditable criterion awards, not image-derived measurement."""
import hashlib, json
from pathlib import Path

D = Path(__file__).resolve().parent
asset = Path(sys.argv[1])
expected = "5696c3e26567eb078957b760936361774cba012107fb8c73edb616df9a45f19d"


def evaluate():
    digest = hashlib.sha256(asset.read_bytes()).hexdigest()
    assert digest == expected
    probe = json.loads((D / "independent_probe.json").read_text())
    assert probe["sha256"] == digest and probe["version"].startswith("5.3")
    ext = {
        "openings": (
            2.1,
            3,
            "P01/P02: main ribbon and curtain-wall rhythm recognizable; court and south schedules unknown.",
        ),
        "signature": (
            1.9,
            2.5,
            "Drum and major facades recognizable; canopy and entry details unverified.",
        ),
        "proportions_roof": (
            1.6,
            2,
            "Roof and wings broadly align visually; fittings and unobserved areas unresolved.",
        ),
        "materials": (
            0.9,
            1.5,
            "P01/P02: r04 brick darker but still pale/pink, glass too light; unequal exposure limits inference.",
        ),
        "consistency": (
            0.7,
            1,
            "Limited views; inner courts and south lack source coverage.",
        ),
    }
    interior = {
        "spatial_layout_circulation": (
            1.9,
            3,
            "Sampled slab continuous; route and actual clearance not established.",
        ),
        "stair_bridge": (
            1.8,
            2.5,
            "Framed infill visible; stairs, full route and exact dimensions unverified.",
        ),
        "distinctive_elements": (
            1.1,
            2,
            "P08 pod and P05 wall lights remain materially different and incompletely covered.",
        ),
        "materials_furnishings": (
            0.9,
            1.5,
            "P07 carpet now has larger filled blocks; rendering still low contrast and layout differs; rooms unknown.",
        ),
        "coverage_consistency": (
            0.4,
            1,
            "Public viewpoints only; private spaces, basement and complete route unverified.",
        ),
    }

    def grade(d):
        return {
            "score": float(sum(Decimal(str(v[0])) for v in d.values())),
            "max_score": 10.0,
            "criteria": {
                k: {"awarded": v[0], "max": v[1], "evidence_and_deduction": v[2]}
                for k, v in d.items()
            },
        }

    return {
        "building_id": "massing_mann_hall_2b4ebda",
        "revision": "r04",
        "rank": 156,
        "asset_path": "modular/buildings/massing_mann_hall_2b4ebda.blend",
        "asset_sha256": digest,
        "reviewer": "independent; did not build asset",
        "blender_version": probe["version"],
        "score": grade(ext)["score"],
        "exterior_score": grade(ext)["score"],
        "interior_score": grade(interior)["score"],
        "exterior": grade(ext),
        "interior": grade(interior),
        "gates": {
            "source_identity": "pass, within photographed areas",
            "exterior_source_coverage": "fail: courts, south, canopy and entry",
            "interior_source_coverage": "fail: private rooms, pods, full wall art and route",
            "no_material_exterior_discrepancies": "fail: materials and features unresolved",
            "no_material_interior_discrepancies": "fail: carpet, pod, wall art",
            "saved_reopen": "pass Blender 5.3",
            "expected_collection": "pass",
            "packed_dependencies": "pass: eight packed file images, no libraries",
            "sampled_seam": "pass only within 1,377 sampled vertical rays",
            "route_clearance": "unverified: edge frame intersects one horizontal ray; usable width and actual route unknown",
            "footprint_orientation_scale_regression": "unverified",
            "master_integration": "not assessed; coordinator/Tobin only",
        },
        "threshold": "10.0 exterior and interior and applicable gates",
        "accepted": False,
        "findings": [
            "Brick change is modest, with lighting and viewpoint confounds.",
            "Carpet block scale improves but contrast still washed out under render lighting.",
            "Edge hit is dark steel face; shadow frame interpretation is consistent with builder source, not proof of clearance.",
            "Seam continuity holds only within sampled area.",
        ],
        "source_images": [
            "P01_purdue_uns_2007_ne_east_north_full.jpg",
            "P02_brenner_nw_west_elevated.jpg",
            "P07_brenner_interior_clerestory_mezzanine.jpg",
        ],
    }


if __name__ == "__main__":
    result = evaluate()
    (D / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
