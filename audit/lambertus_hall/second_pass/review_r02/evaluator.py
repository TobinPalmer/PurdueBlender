#!/usr/bin/env python3
"""Lambertus Hall r02 - primary second-pass review - evaluator.

Inputs (all in this folder unless noted):
  review_data.json   reviewer-authored criteria, deductions, findings, gates,
                     evidence, views and uncertainties (exterior + interior)
  ../../../../modular/buildings/lambertus_hall.blend   hashed at run time
  ../../../../audit/second_pass_rossen_next30/buildings.json
                     acceptance_threshold + threshold_approval (copied verbatim)

Output: result.json (this folder).

Scoring: for every criterion, awarded = max - sum(deduction points); the score is
the plain unrounded sum of awarded points.  accepted = exterior score >= threshold
and every gate == "pass"; interior.accepted = interior score >= threshold;
overall_accepted = accepted and interior.accepted; valid = asset SHA-256 equals the
SHA the review was commissioned for.
"""
import datetime
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WC = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
ASSET_REL = "modular/buildings/lambertus_hall.blend"
EXPECTED_SHA = "74f6708a050bfa32a389f833535ff5321ec76b8c1cc8f14addb7423ab1341334"
BUILDINGS_JSON = os.path.join(WC, "audit", "second_pass_rossen_next30", "buildings.json")
DATA_JSON = os.path.join(HERE, "review_data.json")
RESULT_JSON = os.path.join(HERE, "result.json")

EXTERIOR_MAX = {
    "windows_and_openings": 3.0,
    "signature_architecture": 2.5,
    "proportions_massing_roof": 2.0,
    "materials_and_colour": 1.5,
    "consistency_across_views": 1.0,
}
INTERIOR_MAX = {
    "floor_levels_and_slabs": 3.0,
    "layout_follows_evidence": 3.0,
    "signature_interior_spaces": 2.0,
    "interior_materials_ceilings_lighting": 2.0,
}
GATES = ["identity", "reference_coverage", "no_unresolved_material_discrepancy",
         "reopen", "collection", "portability", "no_footprint_regression"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def score_block(criteria, maxima, label):
    if set(criteria) != set(maxima):
        sys.exit("%s criteria keys %s != rubric %s" % (label, sorted(criteria), sorted(maxima)))
    out, total = {}, 0.0
    for key in maxima:
        c = criteria[key]
        deductions = c.get("deductions", [])
        for d in deductions:
            for field in ("points", "reason", "evidence", "view"):
                if field not in d:
                    sys.exit("%s/%s deduction missing '%s': %r" % (label, key, field, d))
        lost = sum(float(d["points"]) for d in deductions)
        awarded = round(maxima[key] - lost, 6)  # strip float noise only (no rounding up)
        if awarded < 0:
            sys.exit("%s/%s deductions exceed max (%.3f > %.3f)" % (label, key, lost, maxima[key]))
        out[key] = {"max": maxima[key], "awarded": awarded, "deductions": deductions}
        if c.get("note"):
            out[key]["note"] = c["note"]
        total += awarded
    return round(total, 6), out


def main():
    with open(DATA_JSON, encoding="utf-8") as f:
        data = json.load(f)
    with open(BUILDINGS_JSON, encoding="utf-8") as f:
        batch = json.load(f)
    threshold = float(batch["acceptance_threshold"])
    threshold_approval = batch["threshold_approval"]  # verbatim, top-level field

    asset_path = os.path.join(WC, ASSET_REL)
    asset_sha = sha256(asset_path)
    valid = asset_sha == EXPECTED_SHA

    ext_score, ext_criteria = score_block(data["exterior"]["criteria"], EXTERIOR_MAX, "exterior")
    int_score, int_criteria = score_block(data["interior"]["criteria"], INTERIOR_MAX, "interior")

    gates = data["gates"]
    missing = [g for g in GATES if g not in gates]
    if missing:
        sys.exit("gates missing: %s" % missing)
    for g in GATES:
        if gates[g].get("status") not in ("pass", "fail"):
            sys.exit("gate %s needs status pass|fail" % g)
    failed_gates = [g for g in GATES if gates[g]["status"] != "pass"]

    accepted = bool(ext_score >= threshold and not failed_gates)
    interior_accepted = bool(int_score >= threshold)

    interior = {
        "scored": True,
        "score": int_score,
        "max_score": 10,
        "criteria": int_criteria,
        "findings": data["interior"]["findings"],
        "evidence": data["interior"]["evidence"],
        "reviewed_views": data["interior"]["reviewed_views"],
        "accepted": interior_accepted,
        "scope_exclusions": data["interior"]["scope_exclusions"],
    }

    result = {
        "building_id": "lambertus_hall",
        "revision": "r02",
        "asset_path": ASSET_REL,
        "asset_sha256": asset_sha,
        "reviewer": data["reviewer"],
        "reviewed_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "review_type": "primary",
        "review_mode": "exterior_and_interior",
        "score": ext_score,
        "max_score": 10,
        "criteria": ext_criteria,
        "evidence": data["exterior"]["evidence"],
        "reviewed_views": data["exterior"]["reviewed_views"],
        "findings": data["findings"],
        "uncertainties": data["uncertainties"],
        "gates": gates,
        "failed_gates": failed_gates,
        "acceptance_threshold": threshold,
        "threshold_approval": threshold_approval,
        "accepted": accepted,
        "interior": interior,
        "overall_accepted": bool(accepted and interior_accepted),
        "valid": valid,
        "expected_asset_sha256": EXPECTED_SHA,
    }
    with open(RESULT_JSON, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("exterior %.4f / 10  interior %.4f / 10  accepted=%s interior_accepted=%s "
          "failed_gates=%s valid=%s" % (ext_score, int_score, accepted, interior_accepted,
                                        failed_gates, valid))
    for k, v in ext_criteria.items():
        print("  ext %-28s %.3f / %.1f" % (k, v["awarded"], v["max"]))
    for k, v in int_criteria.items():
        print("  int %-36s %.3f / %.1f" % (k, v["awarded"], v["max"]))


if __name__ == "__main__":
    main()
