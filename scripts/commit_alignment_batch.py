#!/usr/bin/env python3
"""Lock-free, partial-clone-safe commit & push helper for verified 10/10 master alignment batches.

Uses Windows git.exe with a private temporary GIT_INDEX_FILE + `write-tree --missing-ok`
so it never collides with other git processes, never triggers 4000-blob promisor fetches,
never force-pushes, and always bases commits cleanly on the latest `origin/master`.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import tempfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GIT_EXE = "/mnt/c/Program Files/Git/cmd/git.exe"
AUDIT_DIR = ROOT / "audit" / "alignment_10_of_10"
README_PATH = ROOT / "README.md"
MANIFEST_PATH = ROOT / "modular" / "manifest.json"

FILE_STEM_TO_ID = {
    "physics_building_phys_3bf42f3": "physics_building",
}


def wslpath_w(p: str | Path) -> str:
    return subprocess.check_output(["wslpath", "-w", str(p)], text=True).strip()


def run_git(
    args: list[str],
    *,
    index_file: Path | None = None,
    input_bytes: bytes | None = None,
    check: bool = True,
) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    if index_file is not None:
        env["GIT_INDEX_FILE"] = wslpath_w(index_file)
        wslenv = env.get("WSLENV", "")
        parts = [p for p in wslenv.split(":") if p]
        if "GIT_INDEX_FILE" not in parts and "GIT_INDEX_FILE/p" not in parts:
            parts.append("GIT_INDEX_FILE")
        env["WSLENV"] = ":".join(parts)
    cmd = [
        GIT_EXE,
        "--no-pager",
        "-c",
        "core.sshCommand=ssh -o BatchMode=yes",
        *args,
    ]
    res = subprocess.run(
        cmd,
        cwd=str(ROOT),
        env=env,
        input=input_bytes,
        stdin=None if input_bytes is not None else subprocess.DEVNULL,
        capture_output=True,
    )
    if check and res.returncode != 0:
        raise RuntimeError(
            f"git {' '.join(args)} failed (rc={res.returncode}):\n"
            f"STDOUT:\n{res.stdout.decode('utf-8', 'replace')}\n"
            f"STDERR:\n{res.stderr.decode('utf-8', 'replace')}"
        )
    return res


def sanitize_note(note: str) -> str:
    return " ".join(note.replace("|", "/").splitlines()).strip()


def extract_bounds_from_verification(v: dict) -> tuple[list[list[float]] | None, list[list[float]] | None]:
    f = v.get("findings") or {}
    ibc = f.get("independent_blender_check") or {}
    world = None
    local = None

    wx = ibc.get("master_eval_world_bounds_x") or ibc.get("standalone_world_bounds_x")
    wy = ibc.get("master_eval_world_bounds_y") or ibc.get("standalone_world_bounds_y")
    wz = ibc.get("master_eval_world_bounds_z") or ibc.get("standalone_bounds_z")
    if wx and wy and wz:
        world = [
            [round(float(wx[0]), 4), round(float(wx[1]), 4)],
            [round(float(wy[0]), 4), round(float(wy[1]), 4)],
            [round(float(wz[0]), 4), round(float(wz[1]), 4)],
        ]

    lx = ibc.get("standalone_local_bounds_x")
    ly = ibc.get("standalone_local_bounds_y")
    lz = ibc.get("standalone_bounds_z")
    if lx and ly and lz:
        local = [
            [round(float(lx[0]), 4), round(float(lx[1]), 4)],
            [round(float(ly[0]), 4), round(float(ly[1]), 4)],
            [round(float(lz[0]), 4), round(float(lz[1]), 4)],
        ]
    return world, local


def apply_readme_alignment_updates(
    readme_text: str,
    verifications: dict[str, dict],
) -> tuple[str, int, int, list[str]]:
    m = re.search(
        r"(<!-- alignment-table:start -->\s*)(.*?)(\s*<!-- alignment-table:end -->)",
        readme_text,
        re.S,
    )
    if not m:
        raise RuntimeError("Missing alignment-table markers in README.md")

    lines = m.group(2).splitlines()
    new_lines: list[str] = []
    updated_bids: list[str] = []
    total = verified_total = 0

    for line in lines:
        if not line.startswith("|"):
            new_lines.append(line)
            continue
        parts = [p.strip() for p in line.strip("|").split("|")]
        if len(parts) < 6 or not parts[0].isdigit():
            new_lines.append(line)
            continue

        bm = re.search(r"modular/buildings/([^)`]+)\.blend", parts[1])
        stem = bm.group(1) if bm else None
        bid = FILE_STEM_TO_ID.get(stem, stem) if stem else None

        if bid and bid in verifications:
            v = verifications[bid]
            placement_cell = parts[3]
            if v.get("proposed_manifest_xy"):
                px, py = v["proposed_manifest_xy"]
                placement_cell = f"local (`{px:.1f}, {py:.1f}`)"
            notes = sanitize_note(v.get("readme_notes") or "Verified aligned in master.")
            line = f"| {parts[0]} | {parts[1]} | {parts[2]} | {placement_cell} | Verified | {notes} |"
            parts[4] = "Verified"
            updated_bids.append(bid)

        pos_status = parts[4].lower()
        total += 1
        if pos_status.startswith("verified") or "**verified" in pos_status:
            verified_total += 1
        new_lines.append(line)

    missing = sorted(set(verifications.keys()) - set(updated_bids))
    if missing:
        raise RuntimeError(f"Buildings not found in README alignment table: {missing}")

    updated_text = readme_text[: m.start(2)] + "\n".join(new_lines) + readme_text[m.end(2) :]

    # Update alignment-progress summary block identically to scripts/update_readme_10_of_10.py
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
    pat = re.compile(
        r"<!-- alignment-progress:start -->.*?<!-- alignment-progress:end -->",
        re.S,
    )
    if not pat.search(updated_text):
        raise RuntimeError("Missing alignment-progress markers in README.md")
    updated_text = pat.sub(align_block, updated_text, count=1)
    return updated_text, verified_total, total, updated_bids


def apply_manifest_updates(
    manifest: dict,
    verifications: dict[str, dict],
    snapshot_by_id: dict[str, dict],
    supersede_map: dict[str, str] | None = None,
) -> list[str]:
    by_id = {a["id"]: a for a in manifest["assets"]}
    updated: list[str] = []
    for sid, reason in (supersede_map or {}).items():
        rec = by_id.get(sid)
        if rec is not None and rec.get("master_visibility") != reason:
            rec["master_visibility"] = reason
            updated.append(sid)
    for bid, v in verifications.items():
        rec = by_id.get(bid)
        if rec is None:
            continue
        world_b, local_b = extract_bounds_from_verification(v)
        snap_b = snapshot_by_id.get(bid)
        if world_b is None and snap_b and snap_b.get("world_bbox_m"):
            world_b = snap_b["world_bbox_m"]

        changed = False
        if v.get("proposed_manifest_xy") and rec.get("kind") == "detailed":
            px, py = [round(float(x), 6) for x in v["proposed_manifest_xy"]]
            if rec.get("placement_origin_xy_m") != [px, py]:
                rec["placement_origin_xy_m"] = [px, py]
                changed = True
        if world_b is not None and rec.get("bounds_world_m") != world_b:
            rec["bounds_world_m"] = world_b
            changed = True
        if rec.get("kind") == "detailed" and local_b is not None and rec.get("local_bounds_m") != local_b:
            rec["local_bounds_m"] = local_b
            changed = True
        if rec.get("kind") == "detailed" and (rec.get("master_visibility") or "").startswith("superseded"):
            rec.pop("master_visibility", None)
            changed = True
        if changed:
            updated.append(bid)
    return updated


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--message", "-m", required=True, help="Commit message")
    ap.add_argument("--extra", nargs="*", default=[], help="Extra repo-relative paths to stage (e.g. .blend, master, scripts)")
    ap.add_argument("--supersede", nargs="*", default=[], help="Mark manifest assets as superseded: <asset_id>=<reason>")
    ap.add_argument("--note-override", nargs="*", default=[], help="Override README note for a bid: <bid>::<text>")
    ap.add_argument("--no-push", action="store_true", help="Create commit without pushing")
    ap.add_argument("bids", nargs="+", help="Verified building IDs")
    args = ap.parse_args()

    note_overrides: dict[str, str] = {}
    for item in args.note_override:
        k, v = item.split("::", 1)
        note_overrides[k] = v

    supersede_map: dict[str, str] = {}
    for item in args.supersede:
        k, v = item.split("=", 1)
        supersede_map[k] = v

    # 1. Load & validate all verification.json records
    verifications: dict[str, dict] = {}
    for bid in args.bids:
        vp = AUDIT_DIR / bid / "verification.json"
        if not vp.is_file():
            raise RuntimeError(f"Missing {vp}")
        v = json.loads(vp.read_text(encoding="utf-8"))
        if not v.get("passed"):
            raise RuntimeError(f"Building {bid} has passed != true in {vp}")
        if bid in note_overrides:
            v = dict(v)
            v["readme_notes"] = note_overrides[bid]
        verifications[bid] = v

    snapshot_by_id: dict[str, dict] = {}
    snap_path = AUDIT_DIR / "master_snapshot.json"
    if snap_path.is_file():
        snap = json.loads(snap_path.read_text(encoding="utf-8"))
        for b in snap.get("buildings", []):
            snapshot_by_id[b["building_id"]] = b
            if b.get("readme_building_id"):
                snapshot_by_id[b["readme_building_id"]] = b

    # 2. Fetch latest origin/master
    print("Fetching origin master...", flush=True)
    run_git(["fetch", "origin", "master"])
    parent_sha = run_git(["rev-parse", "origin/master"]).stdout.decode().strip()
    print(f"Latest origin/master: {parent_sha}", flush=True)

    # 3. Read origin/master:README.md and origin/master:modular/manifest.json
    remote_readme = run_git(["show", f"{parent_sha}:README.md"]).stdout.decode("utf-8")
    remote_manifest = json.loads(
        run_git(["show", f"{parent_sha}:modular/manifest.json"]).stdout.decode("utf-8")
    )

    new_remote_readme, verified_total, total, updated_bids = apply_readme_alignment_updates(
        remote_readme, verifications
    )
    manifest_updates = apply_manifest_updates(remote_manifest, verifications, snapshot_by_id, supersede_map)
    new_manifest_text = json.dumps(remote_manifest, indent=2)

    # Also update local working-tree README.md (preserving any local Section 1 edits!) and modular/manifest.json
    local_readme = README_PATH.read_text(encoding="utf-8")
    new_local_readme, _, _, _ = apply_readme_alignment_updates(local_readme, verifications)
    README_PATH.write_text(new_local_readme, encoding="utf-8")
    if manifest_updates:
        MANIFEST_PATH.write_text(new_manifest_text, encoding="utf-8")

    # 4. Collect repo-relative paths to stage in private index
    rel_paths: list[str] = []
    for bid in args.bids:
        bdir = AUDIT_DIR / bid
        for f in sorted(bdir.rglob("*")):
            if f.is_file():
                rel_paths.append(f.relative_to(ROOT).as_posix())
    for extra in args.extra:
        ep = ROOT / extra
        if not ep.exists():
            raise RuntimeError(f"Extra path not found: {extra}")
        if ep.is_dir():
            for f in sorted(ep.rglob("*")):
                if f.is_file():
                    rel_paths.append(f.relative_to(ROOT).as_posix())
        else:
            rel_paths.append(ep.relative_to(ROOT).as_posix())
    # Deduplicate preserving order
    seen: set[str] = set()
    rel_paths = [p for p in rel_paths if not (p in seen or seen.add(p))]

    # 5. Build commit cleanly in a private temp index (under workspace/tmp on C: so Windows git.exe sees it fast)
    with tempfile.TemporaryDirectory(prefix="align_idx_", dir="/tmp") as td:
        # Use a temp dir inside .git/ so Windows git.exe accesses native NTFS path cleanly
        pass

    tmp_idx = ROOT / ".git" / f"index.integrator-{os.getpid()}"
    try:
        if tmp_idx.exists():
            tmp_idx.unlink()
        run_git(["read-tree", parent_sha], index_file=tmp_idx)

        # Stage README.md blob directly from new_remote_readme (never leaks unrelated working-tree Section 1 edits!)
        readme_blob = run_git(
            ["hash-object", "-w", "--stdin"],
            input_bytes=new_remote_readme.encode("utf-8"),
        ).stdout.decode().strip()
        run_git(
            ["update-index", "--add", "--cacheinfo", f"100644,{readme_blob},README.md"],
            index_file=tmp_idx,
        )

        # Stage modular/manifest.json if updated
        if manifest_updates:
            manifest_blob = run_git(
                ["hash-object", "-w", "--stdin"],
                input_bytes=new_manifest_text.encode("utf-8"),
            ).stdout.decode().strip()
            run_git(
                ["update-index", "--add", "--cacheinfo", f"100644,{manifest_blob},modular/manifest.json"],
                index_file=tmp_idx,
            )

        # Stage all scoped working-tree files via `git add --` (handles LFS *.blend cleanly!)
        if rel_paths:
            # Batch in chunks of 80 paths to avoid Windows command-line length limits
            for i in range(0, len(rel_paths), 80):
                chunk = rel_paths[i : i + 80]
                run_git(["add", "--", *chunk], index_file=tmp_idx)

        tree_sha = run_git(["write-tree", "--missing-ok"], index_file=tmp_idx).stdout.decode().strip()
        commit_sha = run_git(
            ["commit-tree", tree_sha, "-p", parent_sha, "-m", args.message]
        ).stdout.decode().strip()
        print(f"Created commit {commit_sha} (parent {parent_sha[:9]}), README alignment now {verified_total}/{total}", flush=True)

        if not args.no_push:
            print(f"Pushing {commit_sha[:9]} -> origin master...", flush=True)
            run_git(["push", "origin", f"{commit_sha}:refs/heads/master"])
            # Update local remote-tracking ref origin/master
            run_git(["fetch", "origin", "master"])
            print(f"PUSHED cleanly: {commit_sha}", flush=True)
    finally:
        if tmp_idx.exists():
            tmp_idx.unlink()

    print(
        json.dumps(
            {
                "commit": commit_sha,
                "parent": parent_sha,
                "verified_count": len(updated_bids),
                "readme_verified_total": verified_total,
                "readme_total": total,
                "manifest_updated_ids": manifest_updates,
                "staged_file_count": len(rel_paths) + 1 + (1 if manifest_updates else 0),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
