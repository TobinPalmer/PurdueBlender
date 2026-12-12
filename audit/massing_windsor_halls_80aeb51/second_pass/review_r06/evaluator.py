"""Independent visual judgments, summed without rounding to the threshold."""

import json, hashlib, sys
from decimal import Decimal
from pathlib import Path

D = Path(__file__).resolve().parent
ASSET = Path(sys.argv[1])
ROOT = ".."


def criterion(maximum, award, evidence, deduction):
    return {
        "max": maximum,
        "awarded": award,
        "evidence": evidence,
        "deductions": deduction,
    }


def evaluate():
    h = hashlib.sha256(ASSET.read_bytes()).hexdigest()
    assert h == "19916292c2d07189e650b8d2d730f376dad66b07ba075849db773ca13915c67b"
    ext = {
        "windows_and_openings": criterion(
            3,
            2.62,
            [
                "review_r04/source_comparisons.jpg",
                "r04/ext_11_hero_photomatch_wood_plaza_sculpture.png",
                "sources/purdue_housing_windsor_hero.jpg",
            ],
            "Repeated similar casements and bright raised surrounds do not match variation; garden-level and courtyard windows unresolved.",
        ),
        "signature_architecture": criterion(
            2.5,
            2.10,
            [
                "review_r04/source_comparisons.jpg",
                "r04/ext_11_hero_photomatch_wood_plaza_sculpture.png",
                "sources/purdue_housing_windsor_hero.jpg",
            ],
            "Oriel relief, entrances, terrace and sculpture remain simplified.",
        ),
        "proportions_and_roof": criterion(
            2,
            1.80,
            [
                "r04/ext_07_nw_complex_aerial.png",
                "sources/indiana_2023_6in_windsor_overlay.jpg",
                "sources/ndhm_heights_windsor_2018.json",
            ],
            "Dining north lobe and roof transitions incomplete; high narrow trim lacks measurement.",
        ),
        "materials_colour_and_depth": criterion(
            1.5,
            1.28,
            [
                "review_r04/source_comparisons.jpg",
                "sources/purdue_housing_windsor_hero.jpg",
            ],
            "Model brick and limestone are more uniform and flatter than photographed.",
        ),
        "whole_building_consistency": criterion(
            1,
            0.87,
            [
                "r04/ext_14_sv05_photomatch_vawter_nw.png",
                "sources/sv_05_vawter_nw_zoom.jpg",
            ],
            "Obstructed source and missing close courtyard and dining facades prevent full verification.",
        ),
    }
    interior = {
        "floor_levels_and_slabs": criterion(
            3,
            2.35,
            [
                "contact.jpg: r04/r05/r06 upper_lobby and upper_close",
                "inspection.json",
                "https://schooldesigns.com/Projects/purdue-university-windsor-dining-court-2/",
            ],
            "Restored upper enclosure reverses r05 deletion; the lower dining datum, connections and residential level plans remain unverified.",
        ),
        "layout_follows_evidence": criterion(
            3,
            1.86,
            [
                "contact.jpg: photo_b, photo_c, photo_e and candidate daylight",
                "inspection.json",
                "review_r04/result.json",
            ],
            "The Scholer program and photographed rooms do not establish the modeled zoning, circulation or capacity; residence sequence is inferred.",
        ),
        "signature_spaces": criterion(
            2,
            1.60,
            [
                "contact.jpg: photo_d and daylight",
                "review_r04/source_comparisons.jpg",
                "review_r04/result.json",
            ],
            "Fireplace placement and dining room mapping are unknown; Wood parlor remains simplified compared with photograph.",
        ),
        "materials_ceilings_and_lighting": criterion(
            2,
            1.73,
            [
                "contact.jpg: photo_b, photo_e, daylight",
                "review_r04/source_comparisons.jpg",
            ],
            "Broad coffer/tile/oak vocabulary is present, but photographed dining service, window row, furnishings and parlor detailing are not matched; present-day appearance unknown.",
        ),
    }

    def total(c):
        return float(sum(Decimal(str(x["awarded"])) for x in c.values()))

    gates = {
        "identity": "pass, based on inherited sources",
        "exterior_reference_coverage": "fail: obscured courtyard and dining facades",
        "exterior_discrepancies": "fail: façade, north lobe and trim differences",
        "interior_reference_coverage": "fail: dated photographs without mapped plans/current views",
        "interior_discrepancies": "fail: layout, datum, room mapping and details",
        "fresh_reopen": "pass: Blender 5.3.0, all three exact files; inspection.json",
        "expected_collection": "pass: Asset_massing_windsor_halls_80aeb51 present",
        "portable_dependencies": "pass: no linked libraries or unpacked file images",
        "material_slots": "pass: no polygon references empty or out-of-range slots in saved meshes",
        "r04_wall_floor_recovery": "pass: face-coordinate multiset identical at 0.0001 m; same-camera visuals restore roof liner and truss",
        "component_subtraction": "pass limited to generated B/C furniture face multiset; mapping to actual historic demolition is unproven",
        "obstruction_and_furniture": "unverified globally: limited views show old fragments removed, no room-matched camera or comprehensive collision analysis",
        "no_structural_footprint_regression": "pass limited to identical shell/roof local face coordinates; placement and alignment not checked",
        "builder_reproducibility": "fail for integrated dedicated builder: r06 uses separate scratch snapshots",
        "master_integration": "not assessed; Tobin/coordinator only",
    }
    result = {
        "building_id": "massing_windsor_halls_80aeb51",
        "revision": "r06",
        "asset_path": "modular/buildings/massing_windsor_halls_80aeb51.blend",
        "asset_sha256": h,
        "reviewer": "independent reviewer (did not build candidate)",
        "reviewed_at": "2026-12-12 UTC",
        "max_score": 10,
        "score": total(ext),
        "exterior_score": total(ext),
        "interior_score": total(interior),
        "criteria": ext,
        "interior": {"score": total(interior), "criteria": interior, "accepted": False},
        "evidence": {
            "source_root": ROOT,
            "direct_photos": "../../../../research/second_pass/buildings/massing_windsor_halls_80aeb51/r05_research/README.md",
            "same_camera_contact": "contact.jpg",
            "inspection": "inspection.json",
            "r05_recovered_evaluator_result": "../review_r05/result.json",
        },
        "reviewed_views": [
            "contact.jpg",
            "review_r04/source_comparisons.jpg",
            "r04/ext_07_nw_complex_aerial.png",
            "r04/ext_11_hero_photomatch_wood_plaza_sculpture.png",
            "r04/ext_14_sv05_photomatch_vawter_nw.png",
        ],
        "findings": [
            "Acquire dated mapped plans/sections and identified present-day photographs, then establish level, window and room mapping.",
            "Match the documented dining zones, service, windows, furniture and circulation once mapped; verify collisions and lobby/upper rooms.",
            "Correct inherited exterior window, portal, terrace, material, and north lobe discrepancies with better references.",
            "Reconcile r06 changes with the dedicated builder and re-open the saved result.",
        ],
        "uncertainties": [
            "Scholer photographs document a 2005 design, not proven current conditions.",
            "Daylight is a temporary sky test, not measured illumination, a verified real sightline, or room match.",
            "Furniture removal equals builder sections B/C, but their present-day obsolescence and spatial correspondence are not established.",
            "Exterior evaluation carries forward some r04 views; geometry-coordinate comparison does not establish unchanged materials, transforms or every evaluated appearance.",
        ],
        "gates": gates,
        "acceptance_threshold": 10.0,
        "threshold_approval": None,
        "accepted": False,
        "overall_accepted": False,
    }
    return result


if __name__ == "__main__":
    r = evaluate()
    (D / "result.json").write_text(json.dumps(r, indent=2) + "\n")
    print(
        "Exterior",
        r["exterior_score"],
        "Interior",
        r["interior_score"],
        "Accepted",
        r["accepted"],
    )
