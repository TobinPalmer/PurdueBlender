#!/usr/bin/env python3
"""Refresh hash-bound photographic grades and the separate alignment summary."""
from __future__ import annotations

import argparse
import glob
from functools import lru_cache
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
    """Use the current saved-file assessment."""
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


PHOTO_DIR = ROOT / "audit" / "campus_photo_review"


def asset_hash(path: Path) -> str:
    """Read either the checkout's Git LFS pointer or the actual Blender file."""
    with path.open("rb") as stream:
        head = stream.read(1024)
        if head.startswith(b"version https://git-lfs.github.com/spec/v1"):
            match = re.search(rb"^oid sha256:([a-f0-9]{64})\r?$", head, re.M)
            return match[1].decode() if match else ""
        digest = hashlib.sha256(head)
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
        return digest.hexdigest()


def review_state(record: dict, digest: str) -> tuple[str, bool]:
    if not digest or digest != record.get("asset_sha256"):
        return "stale", False
    scores = [record.get(key) for key in ("exterior", "interior")]
    if not all(type(n) in (float, int) and 0 <= n <= 10 for n in scores):
        return "incomplete", False
    above = min(scores) >= 9
    if record.get("status") == "independent" and record.get("review"):
        path = ROOT / record["review"]
        if path.is_file():
            review = json.loads(path.read_text(encoding="utf-8"))
            gates = review.get("gates", {})
            if (review.get("asset_sha256") == digest and review.get("reviewer")
                    and review.get("method") == "photo-v1"
                    and [review.get("exterior_score"), review.get("interior_score")] == scores
                    and all(gates.get(k) is True for k in
                            ("identity", "coverage", "reopen", "portability", "discrepancies"))
                    and review.get("accepted") is True and above):
                return "verified", True
    return "official", above


def game_status(asset, digest, results):
    record = results.get(asset)
    if not record:
        return "Untested"
    if not digest or record["sha256"] != digest:
        return "Retest required"
    tested = record["authored"] + record["surfaces"]
    if record["stale"]:
        return f"Partial · {tested} tested · stale surfaces" if tested else "Stale surfaces"
    return f"Partial · {tested} tested" if tested else "No targets"


def game_header(start, rows):
    title, separator = rows[:2]
    # Keep the strict public-evidence column in the main ranked table when
    # this generator refreshes photographic and gameplay cells.
    if "Exterior and interior scores" in title and "Strict public grade" not in title:
        title = title.replace(" | [Full game readiness]", " | Strict public grade | [Full game readiness]")
        separator = separator.replace(" | --- |", " | --- | --- |", 1)
    if "Full game readiness" not in title:
        title += " [Full game readiness](game/README.md#full-game-readiness) |"
        separator += " --- |"
    return [start, title, separator]


@lru_cache(maxsize=1)
def strict_records(manifest: Path):
    return json.loads(manifest.read_text())["records"]


def strict_public_grade(asset: str, digest: str = "") -> str:
    manifest = ROOT / "audit/strict_top50/manifest.json"
    if manifest.is_file():
        for row in strict_records(manifest):
            if row["asset"] == asset and row.get("grader"):
                if row["status"] == "completed" and digest and row["asset_sha256"] == digest:
                    return f"[{row['strict_combined']:.1f}/10]({row['review_packet']})"
                return "—"
    grades = {
        "modular/buildings/lambertus_hall.blend": "[7.9/10](audit/strict_grade_20261217.md#lambertus-hall)",
        "modular/buildings/wiley_hall.blend": "[8.0/10](audit/strict_grade_20261217.md#wiley-hall)",
        "modular/buildings/walc.blend": "[8.7/10](audit/strict_grade_20261217.md#walc)",
    }
    return grades.get(asset, "—")


def update_standalone_reviews(text: str, seen: set[str], counts: dict) -> str:
    """Count GIS-indexed libraries once, regardless of master linkage."""
    marker = "standalone-reviews"
    start, end = f"<!-- {marker}:start -->", f"<!-- {marker}:end -->"
    if start not in text:
        return text
    rows = text.split(start, 1)[1].split(end, 1)[0].strip().splitlines()
    output = game_header(start, rows)
    results_path = ROOT / "game/readiness.json"
    readiness = json.loads(results_path.read_bytes()) if results_path.exists() else {}
    for row in rows[2:]:
        gis, cell, owner, overlap, _, *extra = (s.strip() for s in row.strip("|").split("|"))
        asset = re.search(r"\]\((modular/buildings/[^)]+\.blend)\)", cell)[1]
        if asset in seen:
            raise ValueError(f"Duplicate building {asset}")
        seen.add(asset)
        path = ROOT / asset
        folder = Path("audit") / path.stem
        report = ROOT / folder / "review.json"
        record = json.loads(report.read_text(encoding="utf-8")) if report.is_file() else {}
        digest = asset_hash(path) if path.is_file() else ""
        status, above = review_state(record, digest) if record else ("incomplete", False)
        graded = status in ("official", "verified")
        if graded:
            label = f"{record['exterior']} ext · {record['interior']} int · {status}"
        else:
            label = "Stale · review required" if status == "stale" else "Incomplete · views and gaps"
        output.append(f"| {gis} | {cell} | {owner} | {overlap} | [{label}]({folder.as_posix()}/README.md) | {game_status(asset, digest, readiness)} |")
        for group in (owner, "All buildings"):
            totals = counts.setdefault(group, [0, 0, 0])
            totals[0] += 1
            totals[1] += above
            totals[2] += graded
    return replace_marker_block(text, marker, "\n".join([*output, end]))


def update_photo_progress(text: str, git_files: set[str], git_dirs: set[str]) -> tuple[str, dict]:
    records = json.loads((PHOTO_DIR / "results.json").read_text(encoding="utf-8"))
    name = "building-upgrades-table"
    start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
    rows = text.split(start, 1)[1].split(end, 1)[0].strip().splitlines()
    output = game_header(start, rows)
    results_path = ROOT / "game/readiness.json"
    readiness = json.loads(results_path.read_bytes()) if results_path.exists() else {}
    counts = {}
    seen = set()
    for row in rows[2:]:
        rank, cell, owner, _, *extra = (s.strip() for s in row.strip("|").split("|"))
        cell = _resolve_renamed_massing_links(cell, git_files, git_dirs)
        asset = re.search(r"\]\((modular/buildings/[^)]+\.blend)\)", cell)[1]
        if asset in seen:
            raise ValueError(f"Duplicate building {asset}")
        seen.add(asset)
        record = records.get(asset)
        label = "Pending photographic review"
        above = graded = False
        path = ROOT / asset
        digest = asset_hash(path) if path.is_file() else ""
        if record:
            status, above = review_state(record, digest)
            graded = status in ("official", "verified")
            link = record.get("report", f"audit/campus_photo_review/README.md#rank-{record['rank']}")
            if status in ("stale", "incomplete"):
                label = f"Pending ({status}) · [Earlier scores]({link})"
            else:
                ext, interior = record["exterior"], record["interior"]
                label = f"[{ext}/10 ext · {interior}/10 int]({link}) · {status}"
                if status == "verified":
                    label += f" · [Review]({record['review']})"
        output.append(f"| {rank} | {cell} | {owner} | {label} | {strict_public_grade(asset, digest)} | {game_status(asset, digest, readiness)} |")
        for group in (owner, "All buildings"):
            totals = counts.setdefault(group, [0, 0, 0])
            totals[0] += 1
            totals[1] += above
            totals[2] += graded
    text = replace_marker_block(text, name, "\n".join([*output, end]))
    text = update_standalone_reviews(text, seen, counts)
    total, above, graded = counts["All buildings"]
    block = [
        "<!-- 10-of-10-progress:start -->",
        f"**{above} of {total}** currently score at least 9 on both sides. "
        f"**{graded} of {total}** have current official grades.",
        "",
        "| Owner | Buildings | Graded | Both ≥ 9 | Remaining |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for owner, (n, passed, signed) in sorted(counts.items(), key=lambda x: x[0] == "All buildings"):
        block.append(f"| {owner} | {n} | {signed} | {passed} | {n - passed} |")
    block.append("<!-- 10-of-10-progress:end -->")
    return replace_marker_block(text, "10-of-10-progress", "\n".join(block)), {
        "buildings": total, "both_at_least_9": above, "graded": graded,
    }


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
    parser = argparse.ArgumentParser(description="Refresh photographic review progress and alignment tables.")
    parser.add_argument("--dry-run", action="store_true", help="Compute stats and preview changed rows without writing README.md.")
    args = parser.parse_args()

    orig_text = README_PATH.read_text(encoding="utf-8")
    git_files, git_dirs = _repo_index()
    text, upgrade_stats = update_photo_progress(orig_text, git_files, git_dirs)
    text, align_stats = update_alignment_summary(text, git_files, git_dirs)
    if args.dry_run:
        orig_lines = orig_text.splitlines()
        new_lines = text.splitlines()
        for a, b in zip(orig_lines, new_lines):
            if a != b:
                print(f"- {a}\n+ {b}")
    else:
        README_PATH.write_bytes(text.encode("utf-8"))
    print(json.dumps({**upgrade_stats, **align_stats}, indent=2))


if __name__ == "__main__":
    main()
