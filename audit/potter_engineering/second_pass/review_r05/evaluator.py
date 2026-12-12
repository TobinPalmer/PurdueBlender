"""Sum the documented visual deductions and bind the result to the saved library."""

import argparse
import hashlib
import json
from decimal import Decimal
from pathlib import Path


def evaluate(reviewer_data, reopen, asset):
    asset_hash = hashlib.sha256(asset.read_bytes()).hexdigest()
    if asset_hash != reviewer_data["asset_sha256"] or asset_hash != reopen["asset_sha256"]:
        raise ValueError("The review, fresh reopen, and saved asset must have the same SHA-256")

    def score(criteria):
        total = Decimal(0)
        if sum(Decimal(str(row["max"])) for row in criteria.values()) != Decimal(10):
            raise ValueError("Each rubric must total 10 points")
        for row in criteria.values():
            maximum = Decimal(str(row["max"]))
            deducted = sum(Decimal(str(item["points"])) for item in row["deductions"])
            awarded = maximum - deducted
            if not 0 <= awarded <= maximum or not row["evidence"] or not row["views"]:
                raise ValueError("Every criterion requires a valid award and cited evidence")
            row["awarded"] = float(awarded)
            total += awarded
        return total

    result = {**reviewer_data}
    exterior = score(result["criteria"])
    interior = score(result["interior_criteria"])
    result["max_score"] = 10
    result["score"] = result["score_unrounded"] = float(exterior)
    result["interior_score"] = result["interior_score_unrounded"] = float(interior)
    threshold = Decimal(str(result["acceptance_threshold"]))
    result["accepted"] = (
        exterior >= threshold and interior >= threshold
        and all(gate["passed"] for gate in result["gates"].values())
    )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("asset", type=Path)
    args = parser.parse_args()
    here = Path(__file__).parent
    data = json.loads((here / "review_data.json").read_text(encoding="utf-8"))
    reopen = json.loads((here / "reopen.json").read_text(encoding="utf-8"))
    result = evaluate(data, reopen, args.asset)
    (here / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Exterior {result['score']:.2f}/10, interior {result['interior_score']:.2f}/10, "
          f"accepted={result['accepted']}")
