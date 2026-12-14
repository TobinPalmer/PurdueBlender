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

import argparse
import glob
import hashlib
import json
import re
import subprocess
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README_PATH = ROOT / "README.md"
FINISHED_DIR = ROOT / "finished_buildings"

# Map manifest/README filename stems that differ from their canonical building_id folder
FILE_STEM_TO_ID = {
    "physics_building_phys_3bf42f3": "physics_building",
}


def _repo_index() -> tuple[set[str], set[str]]:
    """Return (files, dirs) tracked in git HEAD, gracefully empty if unavailable."""
    try:
        out = subprocess.check_output(
            ["git", "ls-tree", "-r", "--name-only", "HEAD"],
            cwd=str(ROOT),
            text=True,
            stderr=subprocess.DEVNULL,
        )
    except Exception:
        return set(), set()
    files = set(out.splitlines())
    dirs: set[str] = set()
    for p in files:
        parts = p.split("/")
        for i in range(1, len(parts)):
            dirs.add("/".join(parts[:i]))
    return files, dirs


def _resolve_renamed_massing_links(cell: str, git_files: set[str], git_dirs: set[str]) -> str:
    """Rewrite stale massing_<id> relative markdown links when the renamed <id> target exists."""
    def _repl(match: re.Match) -> str:
        target = match.group(1)
        if target.startswith(("http://", "https://", "mailto:")) or "massing_" not in target:
            return match.group(0)
        fixed = re.sub(r"(^|/)massing_", r"\1", target)
        if fixed == target:
            return match.group(0)
        t_clean = target.rstrip("/")
        f_clean = fixed.rstrip("/")
        # 1. If the original massing_ target exists locally on disk, keep it.
        if (ROOT / t_clean).exists():
            return match.group(0)
        # 2. If the renamed non-massing target exists locally on disk (e.g. staged git mv), use it.
        if (ROOT / f_clean).exists():
            return f"]({fixed})"
        # 3. For sparse-checkout paths not on disk, check git HEAD tree.
        t_in_git = t_clean in git_files or t_clean in git_dirs
        f_in_git = f_clean in git_files or f_clean in git_dirs
        if not t_in_git and f_in_git:
            return f"]({fixed})"
        return match.group(0)

    return re.sub(r"\]\(([^)#]+)\)", _repl, cell)


def _to_float(val) -> float | None:
    if val is None or isinstance(val, bool):
        return None
    try:
        return float(val)
    except (TypeError, ValueError):
        return None


def _fmt_score(val: float) -> str:
    if abs(val - round(val, 1)) < 1e-6:
        return f"{val:.1f}"
    return f"{val:.2f}".rstrip("0")


def _review_dir_sort_key(rev_dir: Path) -> tuple[int, int, str]:
    """Sort review_r* directories numerically by revision, preferring plain review_rNN over dated ones."""
    name = rev_dir.name
    m = re.match(r"^review_r(\d+)(?:_(.*))?$", name)
    if m:
        rev_num = int(m.group(1))
        suffix = m.group(2) or ""
        is_plain = 1 if not suffix else 0
        return (rev_num, is_plain, name)
    return (-1, 0, name)


def _extract_scores(data: dict) -> tuple[float | None, float | None, float | None, str | None]:
    score = _to_float(data.get("score"))
    ext = _to_float(data.get("exterior_score"))
    inte = _to_float(data.get("interior_score"))
    if inte is None and isinstance(data.get("interior"), dict):
        inte = _to_float(data["interior"].get("score"))
    mode = data.get("mode") or data.get("review_mode")
    mode_str = mode.strip().lower() if isinstance(mode, str) and mode.strip() else None
    return score, ext, inte, mode_str


def _is_exterior_only_mode(mode: str | None) -> bool:
    return bool(mode and re.search(r"exterior[-_ ]only", mode, re.I))


def _normalize_rev_label(data: dict, rev_dir_name: str) -> str:
    raw = str(data.get("revision") or rev_dir_name.replace("review_", ""))
    return re.sub(r"^(?:revision_|review_)", "", raw)


def find_verified_10_of_10() -> dict[str, dict]:
    """Return mapping of canonical building_id -> {review_path, revision, score, gallery_dir}."""
    verified: dict[str, dict] = {}
    if FINISHED_DIR.is_dir():
        for entry in sorted(FINISHED_DIR.iterdir()):
            if not entry.is_dir():
                continue
            bid = entry.name
            revs = sorted(
                (Path(p) for p in glob.glob(str(ROOT / "audit" / bid / "second_pass" / "review_r*"))),
                key=_review_dir_sort_key,
            )
            chosen = None
            for rev in reversed(revs):
                res = rev / "result.json"
                if res.is_file():
                    try:
                        data = json.loads(res.read_text(encoding="utf-8"))
                        score = _to_float(data.get("score")) or 0.0
                        # A gallery can also mark a lower-target pass. Explicit
                        # exterior and interior grades take precedence over acceptance.
                        _, ext, inte, mode = _extract_scores(data)
                        if _is_exterior_only_mode(mode) or any(
                            grade is not None and grade < 9.99 for grade in (ext, inte)
                        ):
                            continue
                        if data.get("accepted") or score >= 9.99:
                            rev_label = _normalize_rev_label(data, rev.name)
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
    by_bid: dict[str, list[Path]] = {}
    for res_str in glob.glob(str(ROOT / "audit" / "*" / "second_pass" / "review_r*" / "result.json")):
        res = Path(res_str)
        bid = res.parents[2].name
        by_bid.setdefault(bid, []).append(res)

    for bid, res_list in sorted(by_bid.items()):
        if bid in verified:
            continue
        for res in sorted(res_list, key=lambda p: _review_dir_sort_key(p.parent), reverse=True):
            try:
                data = json.loads(res.read_text(encoding="utf-8"))
                score, ext, inte, mode = _extract_scores(data)
                if score is None:
                    continue
                if _is_exterior_only_mode(mode):
                    continue
                if "interior_score" in data and inte is None:
                    continue
                if isinstance(data.get("interior"), dict) and inte is None:
                    continue
                ext_val = ext if ext is not None else score
                inte_val = inte if inte is not None else score
                if data.get("accepted") is True and score >= 9.99 and ext_val >= 9.99 and inte_val >= 9.99:
                    rev_label = _normalize_rev_label(data, res.parent.name)
                    verified[bid] = {
                        "review_path": res.relative_to(ROOT).as_posix(),
                        "revision": rev_label,
                        "score": score,
                        "gallery_dir": f"finished_buildings/{bid}/" if (FINISHED_DIR / bid).is_dir() else None,
                    }
                    break
            except Exception:
                pass

    return verified


def find_latest_reviews() -> dict[str, dict]:
    """Return mapping of canonical building_id -> latest independent review metadata."""
    by_bid: dict[str, list[Path]] = {}
    for res_str in glob.glob(str(ROOT / "audit" / "*" / "second_pass" / "review_r*" / "result.json")):
        res = Path(res_str)
        bid = res.parents[2].name
        by_bid.setdefault(bid, []).append(res)

    latest: dict[str, dict] = {}
    for bid, res_list in sorted(by_bid.items()):
        for res in sorted(res_list, key=lambda p: _review_dir_sort_key(p.parent), reverse=True):
            try:
                data = json.loads(res.read_text(encoding="utf-8"))
                score, ext, inte, mode = _extract_scores(data)
                if score is None and ext is None and inte is None:
                    continue
                rev_label = _normalize_rev_label(data, res.parent.name)
                has_interior_obj = isinstance(data.get("interior"), dict)
                latest[bid] = {
                    "review_path": res.relative_to(ROOT).as_posix(),
                    "revision": rev_label,
                    "score": score,
                    "exterior_score": ext,
                    "interior_score": inte,
                    "mode": mode,
                    "has_interior_obj": has_interior_obj,
                }
                break
            except Exception:
                pass
    return latest


def format_latest_review_cell(info: dict) -> str:
    """Format a non-10/10 building's latest independent grade linked to its result.json."""
    score = info.get("score")
    ext = info.get("exterior_score")
    inte = info.get("interior_score")
    mode = info.get("mode")
    rev = info["revision"]
    path = info["review_path"]

    if inte is not None:
        ext_val = ext if ext is not None else score
        if ext_val is not None:
            return f"[{_fmt_score(ext_val)}/10 ext · {_fmt_score(inte)}/10 int ({rev})]({path})"
        return f"[{_fmt_score(inte)}/10 int ({rev})]({path})"

    ext_val = ext if ext is not None else score
    assert ext_val is not None
    is_ext_only = (
        _is_exterior_only_mode(mode)
        or ext is not None
        or info.get("has_interior_obj")
        or "exterior" in rev.lower()
    )
    if is_ext_only:
        return f"[{_fmt_score(ext_val)}/10 ext ({rev})]({path})"
    return f"[{_fmt_score(ext_val)}/10 ({rev})]({path})"


def matching_assessment(stem: str, record: dict, review: dict | None) -> str | None:
    """Use the saved-file assessment until a new independent review supersedes it."""
    previous = record.get("previous_review")
    if review and review["review_path"] != previous:
        return None
    asset = ROOT / "modular" / "buildings" / f"{stem}.blend"
    if asset.is_file():
        raw = asset.read_bytes()
        pointer = re.search(rb"^oid sha256:([0-9a-f]{64})$", raw[:200], re.M)
        digest = pointer[1].decode() if pointer else hashlib.sha256(raw).hexdigest()
        if digest != record["sha256"]:
            return None
    ext = _fmt_score(record["exterior_score"])
    interior = _fmt_score(record["interior_score"])
    label = "solo interior" if record.get("exterior_from_previous_review") else "solo"
    cell = f"[{ext}/10 ext · {interior}/10 int ({label})]({record['evidence']})"
    if previous:
        link = "Exterior review" if label == "solo interior" else "Earlier review"
        cell += f" · [{link}]({previous})"
    return cell


def detect_in_progress(bid: str) -> bool:
    sp = ROOT / "audit" / bid / "second_pass"
    if (ROOT / "modular" / "buildings" / f"build_{bid}_second_pass.py").is_file():
        return True
    if sp.is_dir():
        for sub in sp.iterdir():
            if sub.is_dir() and (
                sub.name.startswith("revision_r")
                or sub.name.startswith("review_r")
                or re.match(r"^r\d+", sub.name)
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


def update_upgrades_section(
    text: str,
    verified: dict[str, dict],
    latest_reviews: dict[str, dict] | None = None,
    git_files: set[str] | None = None,
    git_dirs: set[str] | None = None,
) -> tuple[str, dict]:
    if latest_reviews is None:
        latest_reviews = find_latest_reviews()
    if git_files is None or git_dirs is None:
        git_files, git_dirs = _repo_index()

    m = re.search(
        r"<!-- building-upgrades-table:start -->\s*(.*?)\s*<!-- building-upgrades-table:end -->",
        text,
        re.S,
    )
    if not m:
        raise RuntimeError("Could not find <!-- building-upgrades-table:start/end --> in README.md")

    table_lines = m.group(1).splitlines()
    header = "| Rank | Building / asset | Owner | Exterior and interior scores |"
    index = ROOT / "audit" / "visual_scores" / "assessments.json"
    assessments = json.loads(index.read_text(encoding="utf-8")) if index.exists() else {}
    sep = table_lines[1]
    data_lines = table_lines[2:]

    totals = {"Tobin": 0, "Tobin Mac": 0, "Rossen": 0}
    dones = {"Tobin": 0, "Tobin Mac": 0, "Rossen": 0}
    graded_in_progress = {"Tobin": 0, "Tobin Mac": 0, "Rossen": 0}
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
        prev_status = parts[3] if len(parts) > 3 else ""
        asset_cell = _resolve_renamed_massing_links(asset_cell, git_files, git_dirs)
        prev_status = _resolve_renamed_massing_links(prev_status, git_files, git_dirs)
        owner = normalize_owner(owner_raw)
        bm = re.search(r"modular/buildings/([^)`]+)\.blend", asset_cell)
        stem = bm.group(1) if bm else None
        bid = FILE_STEM_TO_ID.get(stem, stem) if stem else None

        totals[owner] += 1

        assessment = None
        if stem in assessments:
            assessment = matching_assessment(stem, assessments[stem], latest_reviews.get(bid))
        # A verified score belongs to the reviewed file. A documented rebuild
        # can supersede that file while retaining the old review as evidence.
        record = assessments.get(stem, {})
        previous_hash = record.get("previous_sha256")
        if (
            assessment
            and previous_hash
            and previous_hash != record["sha256"]
            and (bid not in verified or verified[bid]["review_path"] == record.get("previous_review"))
        ):
            graded_in_progress[owner] += 1
            status_cell = assessment
        elif bid and bid in verified:
            info = verified[bid]
            dones[owner] += 1
            status_cell = f"**[10.0/10 ext · 10.0/10 int ({info['revision']})]({info['review_path']})**"
            if info.get("gallery_dir"):
                status_cell += f" · [Gallery]({info['gallery_dir']})"
        elif prev_status.startswith("**[10.0/10"):
            # Preserve an already-verified 10/10 row from origin/master if not materialized locally
            dones[owner] += 1
            status_cell = prev_status.split(" · Photo regrade ", 1)[0].replace(
                "**[10.0/10 (", "**[10.0/10 ext · 10.0/10 int ("
            )
        elif assessment:
            graded_in_progress[owner] += 1
            status_cell = assessment
        elif bid == "walc":
            status_cell = "User-handled (remaining)"
        elif bid and bid in latest_reviews:
            graded_in_progress[owner] += 1
            review = latest_reviews[bid]
            status_cell = format_latest_review_cell(review)
            gallery = f"finished_buildings/{bid}"
            if (gallery in git_dirs or (ROOT / gallery).is_dir()) and all(
                (review.get(key) or 0) >= 7.0 for key in ("exterior_score", "interior_score")
            ):
                status_cell += f" · [Gallery]({gallery}/)"
        elif stem in assessments and "(solo" in prev_status:
            status_cell = "Updated asset awaiting review"
        elif "/10 ext" in prev_status and "/10 int" in prev_status:
            graded_in_progress[owner] += 1
            status_cell = prev_status
        elif bid and detect_in_progress(bid):
            status_cell = "In progress"
        elif prev_status == "In progress" or (prev_status.startswith("[") and "](" in prev_status):
            # Preserve existing graded or in-progress status from partial-clone rows not checked out locally
            status_cell = prev_status
        else:
            status_cell = "Remaining"

        # Keep independent acceptance visible on an unchanged file. Retire
        # the companion grade when a new independent review replaces it.
        if (
            assessment and record.get("photo_regrade")
            and previous_hash == record["sha256"]
            and status_cell.startswith("**[10.0/10")
            and f"]({record['previous_review']})" in status_cell
        ):
            status_cell += " · Photo regrade " + assessment.split(" · [Earlier review]", 1)[0]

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
        f"| **Tobin** (odd ranks 1–231 + even ranks 78–130; master blend owner) | {totals['Tobin']} | **{dones['Tobin']}** | **{totals['Tobin'] - dones['Tobin']}** | {pct(dones['Tobin'], totals['Tobin'])} |",
        f"| **Tobin Mac** (even ranks 132–230 excl. unavailable; non-Tobin rules — no master edits) | {totals['Tobin Mac']} | **{dones['Tobin Mac']}** | **{totals['Tobin Mac'] - dones['Tobin Mac']}** | {pct(dones['Tobin Mac'], totals['Tobin Mac'])} |",
        f"| **Rossen** (even ranks 2–76 + unavailable 180/210 + Rank 232 Felix Haas; no master edits) | {totals['Rossen']} | **{dones['Rossen']}** | **{totals['Rossen'] - dones['Rossen']}** | {pct(dones['Rossen'], totals['Rossen'])} |",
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
        "graded_in_progress": graded_in_progress,
    }
    return text, stats


def update_alignment_summary(
    text: str,
    git_files: set[str] | None = None,
    git_dirs: set[str] | None = None,
) -> tuple[str, dict]:
    m = re.search(
        r"<!-- alignment-table:start -->\s*(.*?)\s*<!-- alignment-table:end -->",
        text,
        re.S,
    )
    if not m:
        return text, {}
    if git_files is None or git_dirs is None:
        git_files, git_dirs = _repo_index()

    table_lines = m.group(1).splitlines()
    header = table_lines[0]
    sep = table_lines[1]
    updated_align_rows = []
    total = verified_total = 0
    for line in table_lines[2:]:
        if not line.startswith("|"):
            updated_align_rows.append(line)
            continue
        parts = [p.strip() for p in line.strip("|").split("|")]
        if len(parts) < 5 or not parts[0].isdigit():
            updated_align_rows.append(line)
            continue
        new_asset_cell = _resolve_renamed_massing_links(parts[1], git_files, git_dirs)
        if new_asset_cell != parts[1]:
            parts[1] = new_asset_cell
            line = "| " + " | ".join(parts) + " |"
        updated_align_rows.append(line)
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
    new_align_table_block = "\n".join([
        "<!-- alignment-table:start -->",
        header,
        sep,
        *updated_align_rows,
        "<!-- alignment-table:end -->",
    ])
    text = replace_marker_block(text, "alignment-progress", align_block)
    text = replace_marker_block(text, "alignment-table", new_align_table_block)
    return text, {
        "alignment_total": total,
        "alignment_verified": verified_total,
        "alignment_remaining": rem,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Update README.md 10/10 and latest-grade building tables.")
    parser.add_argument("--dry-run", action="store_true", help="Compute stats and preview changed rows without writing README.md.")
    args = parser.parse_args()

    orig_text = README_PATH.read_text(encoding="utf-8")
    git_files, git_dirs = _repo_index()
    verified = find_verified_10_of_10()
    latest_reviews = find_latest_reviews()
    text, upgrade_stats = update_upgrades_section(orig_text, verified, latest_reviews, git_files, git_dirs)
    text, align_stats = update_alignment_summary(text, git_files, git_dirs)
    if args.dry_run:
        orig_lines = orig_text.splitlines()
        new_lines = text.splitlines()
        for a, b in zip(orig_lines, new_lines):
            if a != b:
                print(f"- {a}\n+ {b}")
    else:
        README_PATH.write_text(text, encoding="utf-8")
    print(json.dumps({**upgrade_stats, **align_stats}, indent=2))


if __name__ == "__main__":
    main()
