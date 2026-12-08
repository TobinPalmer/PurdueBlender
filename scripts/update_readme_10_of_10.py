#!/usr/bin/env python3
"""Update the 10/10 building upgrade and master position-verification tables in README.md.

Scans `finished_buildings/<building_id>/` and `audit/<building_id>/second_pass/review_r*/result.json`
to update:
  1. `<!-- 10-of-10-progress:start -->` summary table (Tobin / Tobin Mac / Rossen / Total)
     and the 232-row Building Upgrades table (`<!-- building-upgrades-table:start -->`).
  2. `<!-- alignment-progress:start -->` summary table (Tobin-only across all 232 buildings)
     computed live from the `Position status` column of `<!-- alignment-table:start -->`.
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

    # Also detect any building with an accepted 10.0/10 result.json even if not in finished_buildings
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


def normalize_owner(owner: str) -> str:
    o = owner.strip()
    if o == "Tobin Mac":
        return "Tobin Mac"
    if o == "Tobin":
        return "Tobin"
    return "Rossen"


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

    totals = {"Tobin": 0, "Tobin Mac": 0, "Rossen": 0}
    dones = {"Tobin": 0, "Tobin Mac": 0, "Rossen": 0}
    updated_rows = []

    for line in data_lines:
        if not line.startswith("|"):
            updated_rows.append(line)
            continue
        parts = [p.strip() for p in line.strip("|").split("|")]
        if len(parts) < 4 or not parts[0].isdigit():
            updated_rows.append(line)
            continue

        rank_str, asset_cell, owner_raw = parts[0], parts[1], parts[2]
        owner = normalize_owner(owner_raw)
        bm = re.search(r"modular/buildings/([^)`]+)\.blend", asset_cell)
        stem = bm.group(1) if bm else None
        bid = FILE_STEM_TO_ID.get(stem, stem) if stem else None

        totals[owner] += 1

        if bid and bid in verified:
            info = verified[bid]
            dones[owner] += 1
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

    total_buildings = sum(totals.values())
    total_done = sum(dones.values())
    total_rem = total_buildings - total_done

    def pct(d: int, t: int) -> str:
        return f"{(100.0 * d / t):.1f}%" if t else "0.0%"

    summary_block = "\n".join([
        "<!-- 10-of-10-progress:start -->",
        f"**Last updated:** {date.today().isoformat()} — **{total_done} / {total_buildings} buildings verified 10/10 ({total_rem} remaining).** "
        f"Tobin: **{dones['Tobin']} / {totals['Tobin']}** ({totals['Tobin'] - dones['Tobin']} remaining, incl. user-handled R1 WALC). "
        f"Tobin Mac: **{dones['Tobin Mac']} / {totals['Tobin Mac']}** ({totals['Tobin Mac'] - dones['Tobin Mac']} remaining). "
        f"Rossen: **{dones['Rossen']} / {totals['Rossen']}** ({totals['Rossen'] - dones['Rossen']} remaining). "
        f"Curated galleries: [`finished_buildings/`](finished_buildings/README.md).",
        "",
        "| Scope | Total buildings | Verified 10/10 | Remaining to 10/10 | Complete |",
        "| --- | ---: | ---: | ---: | ---: |",
        f"| **Tobin** (odd ranks 1–231; master blend owner) | {totals['Tobin']} | **{dones['Tobin']}** | **{totals['Tobin'] - dones['Tobin']}** | {pct(dones['Tobin'], totals['Tobin'])} |",
        f"| **Tobin Mac** (30% of Rossen's original share; non-Tobin rules — no master edits) | {totals['Tobin Mac']} | **{dones['Tobin Mac']}** | **{totals['Tobin Mac'] - dones['Tobin Mac']}** | {pct(dones['Tobin Mac'], totals['Tobin Mac'])} |",
        f"| **Rossen** (remaining even ranks + Rank 232 Felix Haas; no master edits) | {totals['Rossen']} | **{dones['Rossen']}** | **{totals['Rossen'] - dones['Rossen']}** | {pct(dones['Rossen'], totals['Rossen'])} |",
        f"| **All campus buildings** | **{total_buildings}** | **{total_done}** | **{total_rem}** | **{pct(total_done, total_buildings)}** |",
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
        "tobin_total": totals["Tobin"],
        "tobin_verified_10_of_10": dones["Tobin"],
        "tobin_mac_total": totals["Tobin Mac"],
        "tobin_mac_verified_10_of_10": dones["Tobin Mac"],
        "rossen_total": totals["Rossen"],
        "rossen_verified_10_of_10": dones["Rossen"],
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

    total = verified_total = 0
    for line in m.group(1).splitlines()[2:]:
        if not line.startswith("|"):
            continue
        parts = [p.strip() for p in line.strip("|").split("|")]
        if len(parts) < 5 or not parts[0].isdigit():
            continue
        pos_status = parts[4].lower()
        is_verified = pos_status.startswith("verified") or "**verified" in pos_status
        total += 1
        if is_verified:
            verified_total += 1

    rem = total - verified_total
    pct_str = f"{(100.0 * verified_total / total):.1f}%" if total else "0.0%"

    align_block = "\n".join([
        "<!-- alignment-progress:start -->",
        f"**Last updated:** {date.today().isoformat()} — **{verified_total} / {total} building positions verified in `purdue_campus_master.blend` ({rem} remaining; Tobin-only).**",
        "",
        "| Scope | Total buildings | Position verified | Remaining to verify | Complete |",
        "| --- | ---: | ---: | ---: | ---: |",
        f"| **Tobin only** (all campus buildings — no other user may edit master or alignment) | **{total}** | **{verified_total}** | **{rem}** | **{pct_str}** |",
        "<!-- alignment-progress:end -->",
    ])
    text = replace_marker_block(text, "alignment-progress", align_block)
    return text, {
        "alignment_total": total,
        "alignment_verified": verified_total,
        "alignment_remaining": rem,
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
