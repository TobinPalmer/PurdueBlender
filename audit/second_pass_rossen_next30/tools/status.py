"""Read-only progress table for the next-30 batch.

python audit/second_pass_rossen_next30/tools/status.py [--json]

Reads audit/<id>/second_pass/status.json for every building in buildings.json and
prints rank, mode (EI = exterior + interior, E = exterior only), phase, current revision,
latest/best independent scores, confirmation, interior (recorded level or best interior
score) and last update. Never writes anything.
"""
import json
import os
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
BATCH = os.path.dirname(TOOLS)
ROOT = os.path.dirname(os.path.dirname(BATCH))


def main():
    reg = json.load(open(os.path.join(BATCH, "buildings.json"), encoding="utf-8"))
    rows = []
    for b in reg["buildings"]:
        p = os.path.join(ROOT, "audit", b["building_id"], "second_pass", "status.json")
        s = {}
        if os.path.exists(p):
            try:
                s = json.load(open(p, encoding="utf-8-sig"))
            except Exception as e:
                s = {"phase": "status.json unreadable: %s" % e}
        revs = s.get("reviews") or []
        scores = [r.get("score") for r in revs if isinstance(r.get("score"), (int, float))]
        iscores = [r.get("interior_score") for r in revs if isinstance(r.get("interior_score"), (int, float))]
        ins = s.get("interior_status") if isinstance(s.get("interior_status"), dict) else {}
        mode = b.get("mode") or reg.get("mode_default", "exterior_only")
        rows.append({
            "rank": b["rank"], "id": b["building_id"], "phase": s.get("phase", "not started"),
            "mode": mode,
            "rev": s.get("current_revision", ""), "last": scores[-1] if scores else None,
            "best": max(scores) if scores else None, "reviews": len(revs),
            "accepted": bool(s.get("accepted")), "confirmed": bool(s.get("confirmed")),
            "interior": ins.get("level") or ("%.2f" % max(iscores) if iscores else ""),
            "updated": s.get("updated_at", ""), "blockers": s.get("blockers") or [],
        })
    if "--json" in sys.argv:
        print(json.dumps(rows, indent=1))
        return
    print("%-4s %-52s %-2s %-12s %-5s %-5s %-5s %-3s %-4s %-11s %s" % (
        "rank", "building", "md", "phase", "rev", "last", "best", "rv", "acc", "interior", "updated"))
    for r in rows:
        print("%-4s %-52s %-2s %-12s %-5s %-5s %-5s %-3s %-4s %-11s %s%s" % (
            r["rank"], r["id"][:52], "EI" if r["mode"] == "exterior_and_interior" else "E",
            str(r["phase"])[:12], r["rev"],
            "" if r["last"] is None else "%.2f" % r["last"], "" if r["best"] is None else "%.2f" % r["best"],
            r["reviews"], ("YES" if r["accepted"] and r["confirmed"] else ("acc" if r["accepted"] else "")),
            str(r["interior"])[:11], str(r["updated"])[:16],
            ("  BLOCKED: " + "; ".join(map(str, r["blockers"]))[:80]) if r["blockers"] else ""))
    done = sum(1 for r in rows if r["accepted"] and r["confirmed"])
    print("\n%d / %d buildings accepted and confirmed at >= %s" % (done, len(rows), reg.get("acceptance_threshold")))


if __name__ == "__main__":
    main()
