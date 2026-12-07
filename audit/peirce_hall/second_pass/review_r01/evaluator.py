"""Evaluator for the independent second-pass review of peirce_hall r01 (primary, exterior-only).

Reads review_data*.json (merged in name order) from this folder, sums the awarded
points per criterion WITHOUT rounding, re-hashes the asset, copies the threshold fields
verbatim from audit/second_pass_rossen_next30/buildings.json and writes result.json.

Usage (from the working copy root):  python audit/peirce_hall/second_pass/review_r01/evaluator.py
"""
import datetime
import glob
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
WC = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
BUILDING_ID = "peirce_hall"
REVISION = "r01"
ASSET_REL = "modular/buildings/peirce_hall.blend"
EXPECTED_SHA = "d629e82487eec929199e1f2e163357e7b7ba798dc31f47d08541ee2d5bd50b7e"
RUBRIC = [("windows_and_openings", 3.0), ("signature_architecture", 2.5),
          ("proportions_massing_roof", 2.0), ("materials_and_colour", 1.5),
          ("consistency_across_views", 1.0)]
GATE_NAMES = ["identity", "reference_coverage", "no_unresolved_material_discrepancy", "reopen",
              "collection", "portability", "no_footprint_regression"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def deep_merge(a, b):
    for k, v in b.items():
        if k in a and isinstance(a[k], dict) and isinstance(v, dict):
            deep_merge(a[k], v)
        elif k in a and isinstance(a[k], list) and isinstance(v, list):
            a[k].extend(v)
        else:
            a[k] = v
    return a


def find_entry(obj):
    if isinstance(obj, dict):
        if obj.get("id") == BUILDING_ID or obj.get("building_id") == BUILDING_ID:
            return obj
        for v in obj.values():
            r = find_entry(v)
            if r is not None:
                return r
    elif isinstance(obj, list):
        for v in obj:
            r = find_entry(v)
            if r is not None:
                return r
    return None


def main():
    data = {}
    parts = sorted(glob.glob(os.path.join(HERE, "review_data*.json")))
    if not parts:
        raise SystemExit("no review_data*.json found")
    for p in parts:
        with open(p, encoding="utf-8") as f:
            deep_merge(data, json.load(f))

    with open(os.path.join(WC, "audit", "second_pass_rossen_next30", "buildings.json"), encoding="utf-8") as f:
        bj = json.load(f)
    entry = find_entry(bj) or {}
    thr = entry.get("acceptance_threshold", bj.get("acceptance_threshold"))
    thr_appr = entry.get("threshold_approval", bj.get("threshold_approval"))
    target = entry.get("target_score", bj.get("target_score"))

    criteria = {}
    score = 0.0
    for name, mx in RUBRIC:
        c = data["criteria"][name]
        if abs(float(c.get("max", mx)) - mx) > 1e-9:
            raise SystemExit("max mismatch for " + name)
        ded = c.get("deductions", [])
        for d in ded:
            for key in ("points", "reason", "evidence", "view"):
                if key not in d:
                    raise SystemExit("deduction in %s lacks %s" % (name, key))
        total = sum(float(d["points"]) for d in ded)
        awarded = mx - total
        criteria[name] = {"max": mx, "awarded": awarded, "deductions": ded}
        if c.get("notes"):
            criteria[name]["notes"] = c["notes"]
        score += awarded

    gates = data["gates"]
    missing = [g for g in GATE_NAMES if g not in gates]
    if missing:
        raise SystemExit("missing gates: %s" % missing)
    all_pass = all(gates[g]["result"] == "pass" for g in GATE_NAMES)

    asset = os.path.join(WC, ASSET_REL.replace("/", os.sep))
    start_sha = data.get("asset_sha256_start", EXPECTED_SHA)
    end_sha = sha256(asset)
    valid = (start_sha == EXPECTED_SHA) and (end_sha == EXPECTED_SHA)

    accepted = bool(score >= float(thr) and all_pass)
    interior = data["interior"]
    interior["scored"] = False
    result = {
        "building_id": BUILDING_ID,
        "revision": REVISION,
        "asset_path": ASSET_REL,
        "asset_sha256": start_sha,
        "asset_sha256_end_of_review": end_sha,
        "valid": valid,
        "reviewer": data.get("reviewer", "Independent second-pass visual review agent"),
        "reviewed_at": data.get("reviewed_at") or datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "review_type": data.get("review_type", "primary"),
        "review_mode": data.get("review_mode", "exterior-only (brief 1.6)"),
        "score": score,
        "score_display": round(score, 2),
        "max_score": 10,
        "criteria": criteria,
        "evidence": data.get("evidence", {}),
        "reviewed_views": data.get("reviewed_views", []),
        "findings": data.get("findings", []),
        "uncertainties": data.get("uncertainties", []),
        "gates": gates,
        "all_gates_pass": all_pass,
        "acceptance_threshold": thr,
        "target_score": target,
        "threshold_approval": thr_appr,
        "accepted": accepted,
        "interior": interior,
        "overall_accepted": accepted,
        "evaluator": "audit/peirce_hall/second_pass/review_r01/evaluator.py",
        "review_data_files": [os.path.basename(p) for p in parts],
    }
    if not valid:
        result["validity_note"] = "asset SHA changed during the review (start %s, end %s)" % (start_sha, end_sha)
    with open(os.path.join(HERE, "result.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print("score %.4f accepted %s gates_pass %s valid %s end_sha %s" % (score, accepted, all_pass, valid, end_sha))
    for name, _ in RUBRIC:
        print("  %-28s %.3f / %.1f" % (name, criteria[name]["awarded"], criteria[name]["max"]))


if __name__ == "__main__":
    main()
