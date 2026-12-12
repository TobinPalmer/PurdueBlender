"""Verify the review evidence matches the frozen library and sum both rubrics."""

import argparse
import hashlib
import json
from decimal import Decimal
from pathlib import Path


HERE = Path(__file__).parent


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def score(criteria):
    if sum(Decimal(str(row["max"])) for row in criteria.values()) != Decimal(10):
        raise ValueError("The rubric must total 10 points")
    total = Decimal(0)
    for row in criteria.values():
        maximum = Decimal(str(row["max"]))
        deductions = sum(Decimal(str(item["points"])) for item in row["deductions"])
        awarded = maximum - deductions
        if not 0 <= awarded <= maximum or not row["evidence"] or not row["views"]:
            raise ValueError("Every criterion needs a valid deduction and cited evidence")
        row["awarded"] = float(awarded)
        total += awarded
    return total


def evaluate(asset, audit_path, previous_reopen):
    result = read_json(HERE / "review_data.json")
    reopened = read_json(HERE / "fresh_open.json")
    views = read_json(HERE / "independent_renders" / "metadata.json")
    exterior_before = read_json(HERE / "exterior_r04.json")
    exterior_now = read_json(HERE / "exterior_r05.json")
    supplement = [read_json(audit_path.parent / "renders" / name) for name in
                  ("metadata_exterior.json", "metadata_interior.json")]
    author = read_json(audit_path)
    digest = hashlib.sha256(asset.read_bytes()).hexdigest()
    if not all(item == digest for item in (result["asset_sha256"], reopened["asset_sha256"],
                                            views["sha256"], exterior_now["asset_sha256"],
                                            *(item["asset_sha256"] for item in supplement))):
        raise ValueError("The frozen asset, reopen, views and probe must share a digest")
    if author["asset_sha256"] != digest or not author["root_is_identity"]:
        raise ValueError("The exact asset must pass the saved geometry audit")
    if not all((HERE / name).is_file() for name in result["reviewed_views"]["independent"]):
        raise ValueError("Missing independent view")
    if not all((audit_path.parent / "renders" / Path(name).name).is_file()
               for name in result["reviewed_views"]["saved_revision"]):
        raise ValueError("Missing saved supplementary revision view")
    if reopened["bounds"] != read_json(previous_reopen)["bounds"]:
        raise ValueError("The saved asset extent changed from the earlier library")
    if len(reopened["commons_stair_route"]["treads"]) != 24:
        raise ValueError("The independent exact geometry record needs all 24 tread probes")
    if not reopened["root_identity"] or not reopened["collection_linked"]:
        raise ValueError("The saved collection and identity root are required")
    if exterior_before["exterior_meshes"] != exterior_now["exterior_meshes"]:
        raise ValueError("The exterior mesh fingerprint changed from r04")
    if sum(len(route["treads"]) for route in reopened["enclosed_stair_routes"].values()) != 288:
        raise ValueError("Missing enclosed tread evidence")
    exterior = score(result["criteria"])
    interior = score(result["interior_criteria"])
    result["max_score"] = 10
    result["score"] = result["exterior_score"] = result["score_unrounded"] = float(exterior)
    result["interior_score"] = result["interior_score_unrounded"] = float(interior)
    threshold = Decimal(str(result["acceptance_threshold"]))
    result["accepted"] = result["overall_accepted"] = (
        exterior >= threshold and interior >= threshold
        and all(gate["passed"] for gate in result["gates"].values())
    )
    result["valid"] = True
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("asset", type=Path)
    parser.add_argument("audit", type=Path)
    parser.add_argument("previous_reopen", type=Path)
    args = parser.parse_args()
    result = evaluate(args.asset, args.audit, args.previous_reopen)
    (HERE / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Exterior {result['score']:.2f}/10, interior {result['interior_score']:.2f}/10. "
          f"Accepted: {result['accepted']}.")
