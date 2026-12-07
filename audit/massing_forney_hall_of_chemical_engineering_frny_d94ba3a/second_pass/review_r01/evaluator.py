"""Second-pass review evaluator for Forney Hall r01 (primary review).

Sums the awarded points (unrounded) from data_exterior.json / data_interior.json,
re-hashes the asset, applies the gates and writes result.json next to this file.
Run from anywhere:  python evaluator.py
"""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]  # .../audit/<id>/second_pass/review_r01 -> working copy root


def load(name):
    with open(HERE / name, encoding="utf-8") as f:
        return json.load(f)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def score_block(criteria):
    out, total = {}, 0.0
    for key, c in criteria.items():
        ded = sum(float(d["points"]) for d in c.get("deductions", []))
        awarded = max(0.0, float(c["max"]) - ded)
        out[key] = {"max": c["max"], "awarded": awarded, "deductions": c.get("deductions", [])}
        total += awarded
    return out, total


def main():
    meta = load("data_meta.json")
    ext = load("data_exterior.json")
    inn = load("data_interior.json")

    asset = ROOT / meta["asset_path"]
    current_sha = sha256(asset) if asset.exists() else "missing"
    valid = current_sha == meta["expected_sha256"]

    ext_criteria, ext_score = score_block(ext["criteria"])
    int_criteria, int_score = score_block(inn["criteria"])

    thr = float(meta["acceptance_threshold"])
    gates = meta["gates"]
    gates_pass = all(g["status"] == "pass" for g in gates.values())
    failed_gates = [k for k, g in gates.items() if g["status"] != "pass"]

    accepted = bool(valid and gates_pass and ext_score >= thr)
    int_accepted = bool(valid and int_score >= thr)

    result = {
        "building_id": meta["building_id"],
        "revision": meta["revision"],
        "asset_path": meta["asset_path"],
        "asset_sha256": current_sha,
        "expected_sha256": meta["expected_sha256"],
        "sha_at_review_start": meta["sha_at_review_start"],
        "reviewer": meta["reviewer"],
        "reviewed_at": meta.get("reviewed_at") or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "evaluated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "review_type": meta["review_type"],
        "review_mode": meta["review_mode"],
        "score": ext_score,
        "max_score": 10,
        "criteria": ext_criteria,
        "evidence": meta["evidence"],
        "reviewed_views": meta["reviewed_views"],
        "window_counts": meta.get("window_counts"),
        "findings": meta["findings"],
        "uncertainties": meta["uncertainties"],
        "gates": gates,
        "failed_gates": failed_gates,
        "acceptance_threshold": thr,
        "threshold_approval": meta["threshold_approval"],
        "accepted": accepted,
        "interior": {
            "scored": True,
            "score": int_score,
            "max_score": 10,
            "criteria": int_criteria,
            "findings": inn["findings"],
            "evidence": inn["evidence"],
            "reviewed_views": inn["reviewed_views"],
            "accepted": int_accepted,
        },
        "overall_accepted": bool(accepted and int_accepted),
        "valid": valid,
    }
    if not valid:
        result["invalid_reason"] = "Asset SHA-256 differs from the expected/reviewed SHA; this review does not apply."

    with open(HERE / "result.json", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print("exterior score %.4f  interior score %.4f  accepted=%s  interior_accepted=%s  failed_gates=%s  valid=%s"
          % (ext_score, int_score, accepted, int_accepted, failed_gates, valid))


if __name__ == "__main__":
    main()
