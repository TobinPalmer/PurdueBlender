#!/usr/bin/env python3
"""Update the 10/10 building upgrade and master position-verification tables in README.md.

Scans `finished_buildings/<building_id>/` and `audit/<building_id>/second_pass/review_r*/result.json`
to update:
  1. `<!-- 10-of-10-progress:start -->` summary table and the 232-row Building Upgrades table
     (`<!-- building-upgrades-table:start -->`).
  2. `<!-- alignment-progress:start -->` summary table computed live from the `Position status`
     column of the 232-row Master Blend Position & Alignment Verification table
     (`<!-- alignment-table:start -->`).
"""
from __future__ import annotations

import glob
import json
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
                            rev_label = str(data.get("revision") or Path(rev).name.replace("review_", ""))
                            rev_label = rev_label.replace("revision_", "")
                            chosen = {
                                "review_path": res.relative_to(ROOT).as_posix(),
                                "revision": rev_label,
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
                rev_label = str(data.get("revision") or res.parent.name.replace("review_", ""))
                rev_label = rev_label.replace("revision_", "")
                verified[bid] = {
                    "review_path": res.relative_to(ROOT).as_posix(),
                    "revision": rev_label,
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
            if sub.is_dir() and (
                sub.name.startswith("revision_r")
                or sub.name.startswith("review_r")
                or sub.name == "sources"
            ):
                if any(sub.iterdir()):
                    return True
    return False


def replace_marker_block(text: str, marker_name: str, new_block: str) -> str:
    pattern = re.compile(
        rf"<!-- {re.escape(marker_name)}:start -->.*?<!-- {re.escape(marker_name)}:end -->",
        re.S,
    )
    if not pattern.search(text):
        raise RuntimeError(f"Could not find marker block <!-- {marker_name}:start/end --> in README.md")
    return pattern.sub(new_block, text, count=1)


def update_upgrades_section(text: str, verified: dict[str, dict]) -> tuple[str, dict]:
    m = re.search(
        r"<!-- building-upgrades-table:start -->\s*(.*?)\s*<!-- building-upgrades-table:end -->",
        text,
        re.S,
    )
    if not m:
        raise RuntimeError("Could not find <!-- building-upgrades-table:start/end --> in README.md")

    table_lines = m.group(1).splitlines()
    header = table_lines[0]
    sep = table_lines[1]
    data_lines = table_lines[2:]

    tobin_total = tobin_done = 0
    rossen_total = rossen_done = 0
    updated_rows = []

    for line in data_lines:
        if not line.startswith("|"):
            updated_rows.append(line)
            continue
        parts = [p.strip() for p in line.strip("|").split("|")]
        if len(parts) < 4 or not parts[0].isdigit():
            updated_rows.append(line)
            continue

        rank_str, asset_cell, owner = parts[0], parts[1], parts[2]
        bm = re.search(r"modular/buildings/([^)`]+)\.blend", asset_cell)
        stem = bm.group(1) if bm else None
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

        updated_rows.append(f"| {rank_str} | {asset_cell} | {owner} | {status_cell} |")

    total_buildings = tobin_total + rossen_total
    total_done = tobin_done + rossen_done
    tobin_rem = tobin_total - tobin_done
    rossen_rem = rossen_total - rossen_done
    total_rem = total_buildings - total_done

    summary_block = "\n".join([
        "<!-- 10-of-10-progress:start -->",
        f"**Last updated:** {date.today().isoformat()} — **{total_done} / {total_buildings} buildings verified 10/10 ({total_rem} remaining).** "
        f"Tobin: **{tobin_done} / {tobin_total}** ({tobin_rem} remaining, including user-handled Rank 1 WALC). "
        f"Rossen: **{rossen_done} / {rossen_total}** ({rossen_rem} remaining). "
        f"Curated galleries: [`finished_buildings/`](finished_buildings/README.md).",
        "",
        "| Scope | Total buildings | Verified 10/10 | Remaining to 10/10 | Complete |",
        "| --- | ---: | ---: | ---: | ---: |",
        f"| **Tobin** (odd ranks 1–231) | {tobin_total} | **{tobin_done}** | **{tobin_rem}** | {100.0 * tobin_done / tobin_total:.1f}% |",
        f"| **Rossen** (even ranks 2–230 + Rank 232 Felix Haas) | {rossen_total} | **{rossen_done}** | **{rossen_rem}** | {100.0 * rossen_done / rossen_total:.1f}% |",
        f"| **All campus buildings** | **{total_buildings}** | **{total_done}** | **{total_rem}** | **{100.0 * total_done / total_buildings:.1f}%** |",
        "<!-- 10-of-10-progress:end -->",
    ])

    new_table_block = "\n".join([
        "<!-- building-upgrades-table:start -->",
        header,
        sep,
        *updated_rows,
        "<!-- building-upgrades-table:end -->",
    ])

    text = replace_marker_block(text, "10-of-10-progress", summary_block)
    text = replace_marker_block(text, "building-upgrades-table", new_table_block)
    stats = {
        "total_buildings": total_buildings,
        "total_verified_10_of_10": total_done,
        "total_remaining": total_rem,
        "tobin_total": tobin_total,
        "tobin_verified_10_of_10": tobin_done,
        "tobin_remaining": tobin_rem,
        "rossen_total": rossen_total,
        "rossen_verified_10_of_10": rossen_done,
        "rossen_remaining": rossen_rem,
    }
    return text, stats


def update_alignment_summary(text: str) -> tuple[str, dict]:
    m = re.search(
        r"<!-- alignment-table:start -->\s*(.*?)\s*<!-- alignment-table:end -->",
        text,
        re.S,
    )
    if not m:
        return text, {}

    tobin_total = tobin_verified = 0
    rossen_total = rossen_verified = 0
    for line in m.group(1).splitlines()[2:]:
        if not line.startswith("|"):
            continue
        parts = [p.strip() for p in line.strip("|").split("|")]
        if len(parts) < 5 or not parts[0].isdigit():
            continue
        owner = parts[2]
        pos_status = parts[4].lower()
        is_verified = pos_status.startswith("verified") or "**verified" in pos_status
        if "Tobin" in owner:
            tobin_total += 1
            if is_verified:
                tobin_verified += 1
        else:
            rossen_total += 1
            if is_verified:
                rossen_verified += 1

    total = tobin_total + rossen_total
    verified_total = tobin_verified + rossen_verified
    tobin_rem = tobin_total - tobin_verified
    rossen_rem = rossen_total - rossen_verified
    total_rem = total - verified_total

    align_block = "\n".join([
        "<!-- alignment-progress:start -->",
        f"**Last updated:** {date.today().isoformat()} — **{verified_total} / {total} building positions verified in `purdue_campus_master.blend` ({total_rem} remaining).**",
        "",
        "| Scope | Total buildings | Position verified | Remaining to verify | Complete |",
        "| --- | ---: | ---: | ---: | ---: |",
        f"| **Tobin** (odd ranks 1–231) | {tobin_total} | **{tobin_verified}** | **{tobin_rem}** | {100.0 * tobin_verified / tobin_total:.1f}% |",
        f"| **Rossen** (even ranks 2–230 + Rank 232 Felix Haas) | {rossen_total} | **{rossen_verified}** | **{rossen_rem}** | {100.0 * rossen_verified / rossen_total:.1f}% |",
        f"| **All campus buildings** | **{total}** | **{verified_total}** | **{total_rem}** | **{100.0 * verified_total / total:.1f}%** |",
        "<!-- alignment-progress:end -->",
    ])
    text = replace_marker_block(text, "alignment-progress", align_block)
    return text, {
        "alignment_total": total,
        "alignment_verified": verified_total,
        "alignment_remaining": total_rem,
        "tobin_alignment_verified": tobin_verified,
        "rossen_alignment_verified": rossen_verified,
    }


def main() -> None:
    text = README_PATH.read_text(encoding="utf-8")
    verified = find_verified_10_of_10()
    text, upgrade_stats = update_upgrades_section(text, verified)
    text, align_stats = update_alignment_summary(text)
    README_PATH.write_text(text, encoding="utf-8")
    print(json.dumps({**upgrade_stats, **align_stats}, indent=2))


if __name__ == "__main__":
    main()
