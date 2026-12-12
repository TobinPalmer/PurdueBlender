import json
from decimal import Decimal
from datetime import datetime, timezone
from pathlib import Path


def evaluate():
    exterior = {
        "windows_and_openings": (
            "3.00",
            "2.62",
            "Prior r04 sources and model views; retained façade glazing, 10 removed interior-positioned guard-like panes. Repeated casements, lower-level relationships remain approximate.",
        ),
        "signature_architecture": (
            "2.50",
            "2.10",
            "Prior Vawter source and r04 facade; terrace and portal details remain simplified.",
        ),
        "proportions_and_roof": (
            "2.00",
            "1.80",
            "r04 aerial and LiDAR; unchanged shell/roof geometry; dining north lobe and trim peaks remain uncertain.",
        ),
        "materials_colour_and_depth": (
            "1.50",
            "1.28",
            "Reference exterior contact versus r04/r05 facade; brick and limestone vary less than source.",
        ),
        "whole_building_consistency": (
            "1.00",
            "0.87",
            "r04 matched views, unchanged geometry; courtyard and dining facade remain insufficiently documented.",
        ),
    }
    interior = {
        "floor_levels_and_slabs": (
            "3.00",
            "2.25",
            "r04 2.35 less 0.10 for unbounded filter deleting upper wall/ceiling faces, requiring cutaway audit. Below-grade datum and links remain unverified.",
        ),
        "layout_follows_evidence": (
            "3.00",
            "1.86",
            "Prior residence uncertainty and dining program remain; new zones do not verify room boundaries, eight stations, 500 seats, circulation or position.",
        ),
        "signature_spaces": (
            "2.00",
            "1.60",
            "r04 1.53 plus 0.07 for photo-informed dining zones/fireplace. Fireplace room and layout remain schematic; Wood parlor details unresolved.",
        ),
        "materials_ceilings_and_lighting": (
            "2.00",
            "1.73",
            "r04 1.60 plus 0.13 for grid ceilings, tile, oak and counter guards matching 2005 photos in broad character; furniture, glazing and lights still simplified.",
        ),
    }

    def pack(d):
        return {
            k: {
                "max": float(Decimal(v[0])),
                "awarded": float(Decimal(v[1])),
                "evidence_and_deductions": v[2],
            }
            for k, v in d.items()
        }

    def total(d):
        return float(sum((Decimal(v[1]) for v in d.values()), Decimal("0")))

    return {
        "building_id": "massing_windsor_halls_80aeb51",
        "revision": "r05",
        "asset_path": "modular/buildings/massing_windsor_halls_80aeb51.blend",
        "asset_sha256": "f563066547134fbcb063ea8e47458c84499e14c2d784b0a13acd34acfc418176",
        "baseline_sha256": "d62f137c5170d21b3edeb5441a416f079180104f54052661e5e2f8b5e00e4187",
        "reviewer": "independent review agent",
        "reviewed_at": "2026-12-12T05:09:13.304359+00:00",
        "score": total(exterior),
        "exterior_score": total(exterior),
        "interior_score": total(interior),
        "max_score": 10,
        "criteria": pack(exterior),
        "interior": {
            "score": total(interior),
            "criteria": pack(interior),
            "accepted": False,
        },
        "evidence": [
            "review.md",
            "geometry_probe.py",
            "geometry_compare.py",
            "dining_reference_contact.jpg",
            "exterior_reference_contact.jpg",
            "../review_r03/sources/wood_living_room.jpg",
            "../r04/int_01_dining_grand_marketplace.png",
            "../r05/int_service.png",
            "../r05/int_seating.png",
            "../r05/int_fireplace.png",
            "../review_r04/result.json",
        ],
        "reviewed_views": [
            "r05 service, seating, fireplace and Vawter indicative renders",
            "r04 dining and Wood parlor",
            "exterior and interior source contacts",
        ],
        "findings": [
            "Audit and repair unintended upper wall and ceiling removals using cutaways and verified function.",
            "Verify dining level, actual layout and station program from dated plans; do not assert unknown relationships.",
            "Match window-side daylight, transparent sightlines, fireplace room and service details to identified reference while respecting dated evidence.",
            "Correct inherited exterior portal, terrace, windows and north lobe discrepancies; refine Wood parlor.",
            "Update dedicated builder so future rebuilds retain reviewed work.",
        ],
        "uncertainties": [
            "Scholer photos depict 2005 design, not established current condition.",
            "Interior positions, layout, floor datum and exact exterior window mapping remain unverified.",
            "Glazing removed at internal counter positions is consistent with counter guards; full exterior glazing equivalence is supported by polygon comparison but appearance and visibility are limited by render.",
            "Filter impacts outside intended zone remain unverified.",
        ],
        "gates": {
            "identity": "pass based on previous source review and retained shell",
            "reference_coverage": "fail; exterior courtyard and most interiors insufficiently documented",
            "no_unresolved_material_discrepancy": "fail",
            "saved_file_reopen": "pass Blender 5.3.0 exact hash",
            "expected_collection_export": "pass expected collection present; 63 objects, root retained",
            "portable_dependencies": "pass 20 packed images; no linked libraries",
            "no_structural_footprint_regression": "pass for retained shell geometry and transform; no master alignment checked",
            "interior_geometry_integrity": "fail pending spatial deletion audit",
            "master_integration": "not assessed; coordinator/Tobin only",
        },
        "acceptance_threshold": 10.0,
        "threshold_approval": None,
        "accepted": False,
        "overall_accepted": False,
        "valid": True,
    }


if __name__ == "__main__":
    result = evaluate()
    Path(__file__).with_name("result.json").write_text(
        json.dumps(result, indent=2) + "\n"
    )
    print("exterior", result["score"], "interior", result["interior_score"])
