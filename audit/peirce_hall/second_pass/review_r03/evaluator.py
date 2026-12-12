"""Compute independent visual grades and verify the reviewed Peirce Hall asset."""

import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def grade(criteria):
    results = {}
    total_max = Fraction(0)
    total_awarded = Fraction(0)
    for name, criterion in criteria.items():
        maximum = Fraction(criterion["max"])
        deductions = sum((Fraction(d["points"]) for d in criterion["deductions"]), Fraction(0))
        awarded = maximum - deductions
        if not 0 <= awarded <= maximum:
            raise ValueError(f"Invalid award for {name}: {awarded}")
        total_awarded += awarded
        total_max += maximum
        results[name] = {
            **criterion,
            "max": float(maximum),
            "awarded": float(awarded),
        }
    if total_max != 10:
        raise ValueError(f"Rubric maximum must equal 10, got {total_max}.")
    return total_awarded, results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("asset", type=Path, help="Exact saved .blend file to verify")
    args = parser.parse_args()
    record = json.loads((HERE / "review_data.json").read_text(encoding="utf-8"))
    exterior_score, exterior_criteria = grade(record.pop("exterior_criteria"))
    interior_score, interior_criteria = grade(record.pop("interior_criteria"))

    with args.asset.open("rb") as blend:
        current_hash = hashlib.file_digest(blend, "sha256").hexdigest()
    valid = current_hash == record["asset_sha256"]
    gates = record["gates"]
    exterior_gates = all(gate["result"] == "pass" for gate in gates.values())
    interior = record["interior"]
    interior_gates = all(gate["result"] == "pass" for gate in interior["gates"].values())
    threshold = Fraction(str(record["acceptance_threshold"]))
    exterior_accepted = valid and exterior_gates and exterior_score >= threshold
    interior_accepted = valid and interior_gates and interior_score >= threshold
    accepted = exterior_accepted and interior_accepted

    result = {
        **record,
        "asset_sha256_at_evaluation": current_hash,
        "valid": valid,
        "criteria": exterior_criteria,
        "exterior_criteria": exterior_criteria,
        "interior_criteria": interior_criteria,
        "score": float(exterior_score),
        "score_exact_fraction": str(exterior_score),
        "exterior_score": float(exterior_score),
        "exterior_accepted_10": exterior_accepted,
        "interior_score": float(interior_score),
        "interior_score_exact_fraction": str(interior_score),
        "interior": {
            **interior,
            "score": float(interior_score),
            "max_score": 10,
            "criteria": interior_criteria,
            "accepted": interior_accepted,
        },
        "interior_accepted_10": interior_accepted,
        "all_gates_pass": exterior_gates and interior_gates,
        "accepted": accepted,
        "overall_accepted": accepted,
    }
    (HERE / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Exterior {float(exterior_score):.2f} / 10, interior {float(interior_score):.2f} / 10")
    print(f"SHA-256 match: {valid}; accepted: {accepted}")
    if not valid:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
