"""Coordinator tool: make queued buildings ready for their agents.

For each building: add its folders to the sparse checkout (without downloading LFS content), fetch its
real .blend from LFS, verify it, and scan it for linked libraries and external image paths.
Works one building at a time under the git_sync repo lock, so agents are never blocked for long.

Usage:
  python audit/second_pass_rossen_next30/tools/prep_wave.py --ids <id> [<id> ...]
  python audit/second_pass_rossen_next30/tools/prep_wave.py --next 10        # next 10 not-yet-ready buildings
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import git_sync as gs  # noqa: E402

GENERIC = {"massing", "hall", "house", "building", "center", "centre", "the", "of", "and", "purdue", "university",
           "fraternity", "sorority", "cooperative", "church", "independent", "grade", "refine", "complete", "batch",
           "next", "fid", "lab", "laboratory", "engineering", "for", "at", "a", "s", "r2", "r3", "revision"}


def git(args, root, env=None, check=True):
    e = dict(os.environ)
    e.update({"GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never", "GIT_LFS_SKIP_SMUDGE": "1"})
    if env:
        e.update(env)
    p = subprocess.run(["git"] + args, cwd=root, env=e, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and p.returncode != 0:
        raise RuntimeError("git %s failed (%d): %s %s" % (" ".join(args[:4]), p.returncode, p.stdout[-800:], p.stderr[-800:]))
    return p


def tokens(s):
    out = set()
    for t in re.split(r"[^a-z0-9]+", s.lower()):
        if len(t) < 3 or t in GENERIC or re.fullmatch(r"[0-9a-f]{7}", t) or re.fullmatch(r"fid\d+", t):
            continue
        out.add(t)
    return out


def related_ok(b, d):
    base = d.split("/")[-1].lower()
    nt, it = tokens(b.get("name", "")), tokens(b["building_id"])
    return bool((nt and all(t in base for t in nt)) or (it and all(t in base for t in it)))


def is_real(path):
    if not os.path.exists(path) or os.path.getsize(path) < 1000:
        return False
    with open(path, "rb") as f:
        return not f.read(8).startswith(b"version ")


def scan_blend(path):
    data = open(path, "rb").read()
    if data[:4] == b"\x28\xb5\x2f\xfd":
        try:
            from compression import zstd  # Python 3.14
            data = zstd.decompress(data)
        except Exception as ex:  # noqa: BLE001
            return {"error": "zstd: %s" % ex}
    libs = sorted({m.decode("utf-8", "replace") for m in re.findall(rb"(?:/|\\|//)[^\x00]{0,240}?\.blend(?=\x00)", data)
                   if not m.endswith(b"/")})
    imgs = sorted({m.decode("utf-8", "replace") for m in re.findall(rb"(?://|[A-Za-z]:[\\/]|https?://)[^\x00]{1,240}?\.(?:png|jpe?g|tif{1,2}|exr|hdr|webp)(?=\x00)", data, re.I)})
    return {"blend_paths": libs[:12], "image_paths": imgs[:12]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", nargs="*", default=[])
    ap.add_argument("--next", type=int, default=0)
    a = ap.parse_args()
    root = gs.repo_root()
    gdir = gs.git_dir(root)
    reg = gs.load_registry()
    blds = {b["building_id"]: b for b in reg["buildings"]}
    todo = list(a.ids)
    if a.next:
        for b in reg["buildings"]:
            if len(todo) >= len(a.ids) + a.next:
                break
            if b["building_id"] not in todo and not (is_real(os.path.join(root, b["asset"])) and b.get("prepared")):
                todo.append(b["building_id"])
    report = {}
    for bid in todo:
        b = blds.get(bid)
        if not b:
            print("prep: unknown id", bid)
            continue
        sparse = set(git(["sparse-checkout", "list"], root).stdout.split())
        dirs = ["audit/" + bid, "renders/" + bid, "research/second_pass/buildings/" + bid]
        dirs += [p.rstrip("/") for p in b.get("extra_paths", []) if p.endswith("/")]
        rel = [d for d in b.get("related_dirs", []) if related_ok(b, d)]
        new = [d for d in dirs + rel if d not in sparse]
        lock = gs.RepoLock(gdir, "_prep:" + bid)
        if not lock.acquire():
            print("prep: lock timeout for", bid)
            continue
        try:
            if new:
                git(["sparse-checkout", "add"] + new, root)
            inc = [x for x in git(["config", "--get", "lfs.fetchinclude"], root, check=False).stdout.strip().split(",") if x]
            if b["asset"] not in inc:
                git(["config", "lfs.fetchinclude", ",".join(inc + [b["asset"]])], root)
            git(["lfs", "pull", "--include=" + b["asset"], "--exclude="], root, env={"GIT_LFS_SKIP_SMUDGE": "0"})
        finally:
            lock.release()
        ap_ = os.path.join(root, b["asset"])
        ok = is_real(ap_)
        sha = hashlib.sha256(open(ap_, "rb").read()).hexdigest() if ok else None
        sc = scan_blend(ap_) if ok else {}
        report[bid] = {"real": ok, "sha256": sha, "size": os.path.getsize(ap_) if os.path.exists(ap_) else None,
                       "sparse_added": new, "related_kept": rel, "scan": sc}
        print("prep: %s real=%s sha=%s size=%s added=%d related=%s scan=%s"
              % (bid, ok, (sha or "")[:12], report[bid]["size"], len(new), rel, json.dumps(sc)[:400]), flush=True)
    # record into the registry (atomic replace)
    if report:
        reg = gs.load_registry()
        for b in reg["buildings"]:
            r = report.get(b["building_id"])
            if r and r["real"]:
                b["prepared"] = True
                b["prepared_asset_sha256"] = r["sha256"]
                b["prepared_asset_size"] = r["size"]
                b["prepared_scan"] = r["scan"]
                b["related_dirs_checked_out"] = r["related_kept"]
        tmp = gs.REG + ".tmp"
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            json.dump(reg, f, indent=2, ensure_ascii=False)
            f.write("\n")
        os.replace(tmp, gs.REG)
    return 0


if __name__ == "__main__":
    sys.exit(main())
