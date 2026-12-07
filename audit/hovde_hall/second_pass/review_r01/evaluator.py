#!/usr/bin/env python3
"""Hovde Hall r01 independent primary review: evaluator.

Reads review_data.json (criteria, deductions, gates, findings, evidence, views; all written by the reviewer),
sums the awarded points unrounded and writes result.json next to this file.

    python evaluator.py

On every run it re-hashes the asset. If the SHA differs from the reviewed SHA, the identity gate fails and
result.json gets "valid": false (reviewer rule 11).
"""
import datetime
import hashlib
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WC = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
DATA_PATH = os.path.join(HERE, "review_data.json")
OUT_PATH = os.path.join(HERE, "result.json")
EPS = 1e-9


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def score_rubric(rubric, label):
    """Return (criteria dict with awarded points, unrounded total). Rejects malformed deductions."""
    criteria = {}
    total_max = 0.0
    for key, c in rubric.items():
        mx = float(c["max"])
        deds = c.get("deductions", [])
        for d in deds:
            for field in ("points", "reason", "evidence", "view"):
                if field not in d:
                    sys.exit("%s/%s: deduction without '%s': %r" % (label, key, field, d))
            if float(d["points"]) < 0:
                sys.exit("%s/%s: negative deduction %r" % (label, key, d))
        lost = math.fsum(float(d["points"]) for d in deds)
        awarded = max(0.0, mx - lost)
        criteria[key] = {"label": c.get("label", key), "max": mx, "awarded": round(awarded, 6),
                         "deductions": deds}
        if c.get("notes"):
            criteria[key]["notes"] = c["notes"]
        total_max += mx
    if abs(total_max - 10.0) > EPS:
        sys.exit("%s rubric maxima sum to %.3f, not 10" % (label, total_max))
    total = round(math.fsum(c["awarded"] for c in criteria.values()), 6)
    return criteria, total


def main():
    with open(DATA_PATH, encoding="utf-8") as f:
        data = json.load(f)
    asset_rel = data["asset_path"]
    asset_abs = os.path.join(WC, *asset_rel.split("/"))
    reviewed_sha = data["asset_sha256"]
    current_sha = sha256(asset_abs) if os.path.isfile(asset_abs) else None
    sha_ok = current_sha == reviewed_sha

    ext_criteria, ext_score = score_rubric(data["exterior_criteria"], "exterior")
    int_criteria, int_score = score_rubric(data["interior"]["criteria"], "interior")

    gates = json.loads(json.dumps(data["gates"]))
    ident = gates.setdefault("identity", {"result": "pass", "evidence": ""})
    ident["evidence"] = ("%s Re-hash by evaluator.py at %s: %s (%s the reviewed SHA)." % (
        ident.get("evidence", ""), datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        current_sha, "equals" if sha_ok else "DIFFERS FROM")).strip()
    if not sha_ok:
        ident["result"] = "fail"
    for name, g in gates.items():
        if g.get("result") not in ("pass", "fail"):
            sys.exit("gate %s has result %r (must be pass or fail)" % (name, g.get("result")))
    gates_pass = all(g["result"] == "pass" for g in gates.values())
    failed = [n for n, g in gates.items() if g["result"] != "pass"]

    thr = float(data["acceptance_threshold"])
    accepted = bool(ext_score >= thr - EPS and gates_pass)
    int_accepted = bool(int_score >= thr - EPS)

    result = {
        "building_id": data["building_id"],
        "revision": data["revision"],
        "asset_path": asset_rel,
        "asset_sha256": reviewed_sha,
        "reviewer": data["reviewer"],
        "reviewed_at": data.get("reviewed_at") or datetime.datetime.now().astimezone().isoformat(
            timespec="seconds"),
        "review_type": data["review_type"],
        "review_mode": data.get("review_mode", "exterior and interior"),
        "score": ext_score,
        "max_score": 10,
        "criteria": ext_criteria,
        "evidence": data["evidence"],
        "reviewed_views": data["reviewed_views"],
        "findings": data["findings"],
        "uncertainties": data["uncertainties"],
        "gates": gates,
        "failed_gates": failed,
        "acceptance_threshold": thr,
        "target_score": float(data["target_score"]),
        "threshold_approval": data["threshold_approval"],
        "accepted": accepted,
        "interior": {
            "score": int_score,
            "max_score": 10,
            "criteria": int_criteria,
            "findings": data["interior"]["findings"],
            "evidence": data["interior"]["evidence"],
            "reviewed_views": data["interior"]["reviewed_views"],
            "accepted": int_accepted,
            "scope_exclusions": data["interior"]["scope_exclusions"],
        },
        "overall_accepted": bool(accepted and int_accepted),
        "files": data.get("files", {}),
    }
    if not sha_ok:
        result["valid"] = False
        result["validity_note"] = "The asset SHA changed during the review (now %s); this review is void." % (
            current_sha,)
    with open(OUT_PATH + ".tmp", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1, ensure_ascii=False)
        f.write("\n")
    os.replace(OUT_PATH + ".tmp", OUT_PATH)
    print("exterior %.4f / 10 | interior %.4f / 10 | accepted %s | interior accepted %s | failed gates %s | "
          "sha %s" % (ext_score, int_score, accepted, int_accepted, failed or "none",
                      "ok" if sha_ok else "CHANGED"))
    for k, c in ext_criteria.items():
        print("  ext %-34s %.3f / %.1f" % (k, c["awarded"], c["max"]))
    for k, c in int_criteria.items():
        print("  int %-34s %.3f / %.1f" % (k, c["awarded"], c["max"]))


if __name__ == "__main__":
    main()
