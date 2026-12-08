#!/usr/bin/env python3
"""Update the 10/10 progress summary table and per-building status column in README.md.

Scans `finished_buildings/<building_id>/` and `audit/<building_id>/second_pass/review_r*/result.json`
to compute exact verified 10/10 counts and remaining counts for Tobin (116), Rossen (116),
and Total (232), and updates `README.md` in place.
"""
from __future__ import annotations

import glob
import json
import os
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README_PATH = ROOT / "README.md"
FINISHED_DIR = ROOT / "finished_buildings"

# Map manifest/README filename stems that differ from their canonical building_id folder
FILE_STEM_TO_ID = {
    "physics_building_phys_3bf42f3": "physics_building",
}


def find_verified_10_of_10() -> dict[str, dict]:
    """Return mapping of canonical building_id -> {review_path, revision, score, gallery_dir}."""
    verified: dict[str, dict] = {}
    if FINISHED_DIR.is_dir():
        for entry in sorted(FINISHED_DIR.iterdir()):
            if not entry.is_dir():
                continue
            bid = entry.name
            revs = sorted(glob.glob(str(ROOT / "audit" / bid / "second_pass" / "review_r*")))
            chosen = None
            for rev in reversed(revs):
                res = Path(rev) / "result.json"
                if res.is_file():
                    try:
                        data = json.loads(res.read_text(encoding="utf-8"))
                        score = float(data.get("score", 0.0))
                        if data.get("accepted") or score >= 9.99:
                            chosen = {
                                "review_path": res.relative_to(ROOT).as_posix(),
                                "revision": str(data.get("revision") or Path(rev).name.replace("review_", "")),
                                "score": score,
                                "gallery_dir": f"finished_buildings/{bid}/",
                            }
                            break
                    except Exception:
                        pass
            if chosen:
                verified[bid] = chosen

    # Also detect any building (Tobin or Rossen) with an accepted 10.0/10 result.json even if not in finished_buildings
    for res_str in sorted(glob.glob(str(ROOT / "audit" / "*" / "second_pass" / "review_r*" / "result.json"))):
        res = Path(res_str)
        bid = res.parents[2].name
        if bid in verified:
            continue
        try:
            data = json.loads(res.read_text(encoding="utf-8"))
            score = float(data.get("score", 0.0))
            ext = float(data.get("exterior_score", score))
            inte = float(data.get("interior_score", score))
            if data.get("accepted") and score >= 9.99 and ext >= 9.99 and inte >= 9.99:
                verified[bid] = {
                    "review_path": res.relative_to(ROOT).as_posix(),
                    "revision": str(data.get("revision") or res.parent.name.replace("review_", "")),
                    "score": score,
                    "gallery_dir": f"finished_buildings/{bid}/" if (FINISHED_DIR / bid).is_dir() else None,
                }
        except Exception:
            pass

    return verified


def detect_in_progress(bid: str) -> bool:
    sp = ROOT / "audit" / bid / "second_pass"
    if (ROOT / "modular" / "buildings" / f"build_{bid}_second_pass.py").is_file():
        return True
    if sp.is_dir():
        for sub in sp.iterdir():
            if sub.is_dir() and (sub.name.startswith("revision_r") or sub.name.startswith("review_r") or sub.name == "sources"):
                if any(sub.iterdir()):
                    return True
    return False


def main() -> None:
    text = README_PATH.read_text(encoding="utf-8")
    verified = find_verified_10_of_10()

    lines = text.splitlines()
    # Locate the ranking table header
    hdr_idx = None
    for i, line in enumerate(lines):
        if line.startswith("| Rank | Building / asset | Current first-pass grade |"):
            hdr_idx = i
            break
    if hdr_idx is None:
        raise RuntimeError("Could not find Second-pass exterior ranking table header in README.md")

    # Find end of the 231-row ranking table
    row_start = hdr_idx + 2
    row_end = row_start
    while row_end < len(lines) and lines[row_end].startswith("|"):
        row_end += 1

    tobin_total = 0
    tobin_done = 0
    rossen_total = 1  # +1 for Felix Haas Hall outside the 231-row table
    rossen_done = 1 if "felix_haas_hall" in verified else 0

    new_table_rows = []
    for line in lines[row_start:row_end]:
        parts = [p.strip() for p in line.strip("|").split("|")]
        if len(parts) < 8 or not parts[0].isdigit():
            new_table_rows.append(line)
            continue

        # Normalize to first 8 canonical columns, then append our 9th column (10/10 status)
        cols = parts[:8]
        rank = int(cols[0])
        asset_cell = cols[1]
        owner = cols[6]

        m = re.search(r"modular/buildings/([^)`]+)\.blend", asset_cell)
        stem = m.group(1) if m else None
        bid = FILE_STEM_TO_ID.get(stem, stem) if stem else None

        is_tobin = "Tobin" in owner
        if is_tobin:
            tobin_total += 1
        else:
            rossen_total += 1

        if bid and bid in verified:
            info = verified[bid]
            if is_tobin:
                tobin_done += 1
            else:
                rossen_done += 1
            status_cell = f"**[10.0/10 ({info['revision']})]({info['review_path']})**"
            if info.get("gallery_dir"):
                status_cell += f" · [Gallery]({info['gallery_dir']})"
        elif bid == "walc":
            status_cell = "User-handled (remaining)"
        elif bid and detect_in_progress(bid):
            status_cell = "In progress"
        else:
            status_cell = "Remaining"

        cols.append(status_cell)
        new_table_rows.append("| " + " | ".join(cols) + " |")

    total_buildings = tobin_total + rossen_total
    total_done = tobin_done + rossen_done
    tobin_rem = tobin_total - tobin_done
    rossen_rem = rossen_total - rossen_done
    total_rem = total_buildings - total_done

    summary_block = "\n".join([
        "<!-- 10-of-10-progress:start -->",
        "### 10/10 Second-Pass Progress (Exterior + Interior)",
        "",
        f"**Last updated:** {date.today().isoformat()} — **{total_done} / {total_buildings} buildings are verified 10/10 ({total_rem} remaining).** "
        f"Tobin-assigned: **{tobin_done} / {tobin_total} verified 10/10 ({tobin_rem} remaining**, including user-handled Rank 1 WALC; {max(0, tobin_rem - 1)} agent-assigned remaining). "
        f"See curated exterior + interior renders in [`finished_buildings/`](finished_buildings/README.md).",
        "",
        "| Scope | Total buildings | Verified 10/10 | Remaining to 10/10 | Complete |",
        "| --- | ---: | ---: | ---: | ---: |",
        f"| **Tobin** (odd ranks 1–231) | {tobin_total} | **{tobin_done}** | **{tobin_rem}** | {100.0 * tobin_done / tobin_total:.1f}% |",
        f"| **Rossen** (even ranks 2–230 + Felix Haas) | {rossen_total} | **{rossen_done}** | **{rossen_rem}** | {100.0 * rossen_done / rossen_total:.1f}% |",
        f"| **All campus buildings** | **{total_buildings}** | **{total_done}** | **{total_rem}** | **{100.0 * total_done / total_buildings:.1f}%** |",
        "<!-- 10-of-10-progress:end -->",
    ])

    new_header = "| Rank | Building / asset | Current first-pass grade | Centrality /100 | Importance /5 | Priority /100 | Second-pass owner | Research | 10/10 status |"
    new_sep = "| ---: | --- | ---: | ---: | ---: | ---: | --- | --- | --- |"

    updated_lines = lines[:hdr_idx] + [new_header, new_sep] + new_table_rows + lines[row_end:]
    updated_text = "\n".join(updated_lines) + ("\n" if text.endswith("\n") else "")

    # Insert or replace the 10-of-10 summary block right above `### Research progress`
    marker_re = re.compile(r"<!-- 10-of-10-progress:start -->.*?<!-- 10-of-10-progress:end -->", re.S)
    if marker_re.search(updated_text):
        updated_text = marker_re.sub(summary_block, updated_text, count=1)
    else:
        target = "### Research progress"
        if target not in updated_text:
            raise RuntimeError("Could not find '### Research progress' anchor in README.md")
        updated_text = updated_text.replace(target, summary_block + "\n\n" + target, 1)

    README_PATH.write_text(updated_text, encoding="utf-8")
    print(json.dumps({
        "total_buildings": total_buildings,
        "total_verified_10_of_10": total_done,
        "total_remaining": total_rem,
        "tobin_total": tobin_total,
        "tobin_verified_10_of_10": tobin_done,
        "tobin_remaining": tobin_rem,
        "rossen_total": rossen_total,
        "rossen_verified_10_of_10": rossen_done,
        "rossen_remaining": rossen_rem,
    }, indent=2))


if __name__ == "__main__":
    main()
