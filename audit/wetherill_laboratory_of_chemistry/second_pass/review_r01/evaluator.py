"""Second-pass review evaluator: Wetherill Laboratory of Chemistry, r01 (primary review).

Reads the reviewer's data files in this folder:
  review_data_exterior.json  - exterior criteria, gates, findings, evidence, views
  review_data_interior.json  - interior criteria, findings, evidence, views, scope exclusions
  review_data_exterior_extra.json / review_data_interior_extra.json (optional) - further top-level
  keys (e.g. window_counts, findings) merged into the corresponding file
Each criterion has "max" and a list of deductions {points, reason, evidence, view}; "awarded" is
max minus the deductions (floored at 0) and is summed UNROUNDED. Re-hashes the asset and writes
result.json ("valid" is true only if the asset SHA-256 still equals the reviewed SHA).
Run: python evaluator.py  (from any directory)
"""
import datetime
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
ASSET_REL = "modular/buildings/wetherill_laboratory_of_chemistry.blend"
EXPECTED_SHA = "7d83dc5062c5cd30b79796c8d9baa678b3f5645e355c4043f69357941185e1fd"
ACCEPTANCE_THRESHOLD = 9.5
THRESHOLD_APPROVAL = (
    "User (Rossen) /goal instruction, 2026-12-07: 'Follow the guidance of the agent.md file to figure out how to "
    "grade models ... Don't stop until every Rossen assigned building gets a 10 out of 10, or the highest you can "
    "make, including the interior.' Target 10/10; the AGENT.md user direction of 2026-11-03 sets 9.5/10 as the "
    "acceptance bar for this upgrade run; a building that plateaus below 9.5 is finished as 'best achievable' "
    "(not accepted) per the same instruction."
)
EXT_MAX = {
    "windows_and_openings": 3.0,
    "signature_architecture": 2.5,
    "proportions_massing_roof": 2.0,
    "materials_and_colour": 1.5,
    "consistency_across_views": 1.0,
}
INT_MAX = {
    "floor_levels_and_slabs": 3.0,
    "layout_follows_evidence": 3.0,
    "signature_interior_spaces": 2.0,
    "interior_materials_ceilings_lighting_glazing": 2.0,
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def score_criteria(raw, maxima):
    out, total = {}, 0.0
    for key, mx in maxima.items():
        c = raw[key]
        assert abs(float(c["max"]) - mx) < 1e-9, (key, c["max"], mx)
        ded = sum(float(d["points"]) for d in c["deductions"])
        awarded = max(0.0, mx - ded)
        for d in c["deductions"]:
            for f in ("points", "reason", "evidence", "view"):
                assert f in d and d[f] not in (None, ""), (key, f, d)
        out[key] = {"max": mx, "awarded": awarded, "deductions": c["deductions"]}
        if c.get("note"):
            out[key]["note"] = c["note"]
        total += awarded
    return out, total


def main():
    ext = json.load(open(os.path.join(HERE, "review_data_exterior.json"), encoding="utf-8"))
    inn = json.load(open(os.path.join(HERE, "review_data_interior.json"), encoding="utf-8"))
    # optional split-out parts (kept separate only to keep each data file small)
    for name, target in (("review_data_exterior_extra.json", ext), ("review_data_interior_extra.json", inn)):
        p = os.path.join(HERE, name)
        if os.path.exists(p):
            target.update(json.load(open(p, encoding="utf-8")))
    asset = os.path.join(REPO, ASSET_REL)
    sha_now = sha256(asset)
    valid = sha_now == EXPECTED_SHA

    ext_criteria, ext_score = score_criteria(ext["criteria"], EXT_MAX)
    int_criteria, int_score = score_criteria(inn["criteria"], INT_MAX)
    gates = ext["gates"]
    for g in ("identity", "reference_coverage", "no_unresolved_material_discrepancy", "reopen", "collection",
              "portability", "no_footprint_regression"):
        assert gates[g]["status"] in ("pass", "fail"), g
        assert gates[g].get("evidence"), g
    failed = [g for g, v in gates.items() if v["status"] != "pass"]
    accepted = bool(ext_score >= ACCEPTANCE_THRESHOLD and not failed)
    int_accepted = bool(int_score >= ACCEPTANCE_THRESHOLD)

    result = {
        "building_id": "wetherill_laboratory_of_chemistry",
        "revision": "r01",
        "asset_path": ASSET_REL,
        "asset_sha256": EXPECTED_SHA,
        "asset_sha256_recheck": sha_now,
        "valid": valid,
        "reviewer": "Independent second-pass visual review agent (primary review, conversation "
                    "e5663b36-7288-4c4d-9931-c93399e5cb48)",
        "reviewed_at": ext.get("reviewed_at") or datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "review_type": "primary",
        "review_mode": "exterior_and_interior",
        "score": ext_score,
        "max_score": 10.0,
        "criteria": ext_criteria,
        "evidence": ext["evidence"],
        "reviewed_views": ext["reviewed_views"],
        "window_counts": ext.get("window_counts"),
        "findings": ext["findings"],
        "uncertainties": ext["uncertainties"],
        "gates": gates,
        "failed_gates": failed,
        "acceptance_threshold": ACCEPTANCE_THRESHOLD,
        "threshold_approval": THRESHOLD_APPROVAL,
        "accepted": accepted,
        "interior": {
            "scored": True,
            "score": int_score,
            "max_score": 10.0,
            "criteria": int_criteria,
            "findings": inn["findings"],
            "evidence": inn["evidence"],
            "reviewed_views": inn["reviewed_views"],
            "scope_exclusions": inn["scope_exclusions"],
            "accepted": int_accepted,
        },
        "overall_accepted": bool(accepted and int_accepted),
    }
    with open(os.path.join(HERE, "result.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print("exterior %.4f  interior %.4f  accepted %s  interior_accepted %s  failed_gates %s  valid %s"
          % (ext_score, int_score, accepted, int_accepted, failed, valid))


if __name__ == "__main__":
    main()
