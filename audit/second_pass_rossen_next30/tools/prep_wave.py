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

GREEK = {"alpha", "beta", "gamma", "delta", "epsilon", "zeta", "eta", "theta", "iota", "kappa", "lambda", "mu", "nu",
         "xi", "omicron", "pi", "rho", "sigma", "tau", "upsilon", "phi", "chi", "psi", "omega"}
GEN_TRAIL = {"building", "hall", "halls", "fraternity", "sorority", "house", "center", "centre", "cooperative",
             "laboratory", "laboratories", "lab", "evidence", "facility"}
RELATED_ROOTS = ["audit", "renders", "research/second_pass/buildings", "modular/buildings"]


def git(args, root, env=None, check=True):
    e = dict(os.environ)
    e.update({"GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never", "GIT_LFS_SKIP_SMUDGE": "1"})
    if env:
        e.update(env)
    p = subprocess.run(["git"] + args, cwd=root, env=e, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and p.returncode != 0:
        raise RuntimeError("git %s failed (%d): %s %s" % (" ".join(args[:4]), p.returncode, p.stdout[-800:], p.stderr[-800:]))
    return p


def canon(s):
    w = [x for x in re.split(r"[^a-z0-9]+", s.lower()) if x and x not in ("and", "of", "the")]
    if w and w[0] == "purdue":
        w = w[1:]
    while len(w) > 1 and w[-1] in GEN_TRAIL:
        w = w[:-1]
    return "_".join(w)


def norm_dir(d):
    s = d.rstrip("/").split("/")[-1].lower()
    s = re.sub(r"^massing_", "", s)
    s = re.sub(r"^batch[a-z0-9]*_", "", s)
    s = re.sub(r"_independent_grade(_r\d+)?$", "", s)
    s = re.sub(r"_(fid\d+|[0-9a-f]{7})$", "", s)
    return canon(s)


def norm_id(bid):
    s = re.sub(r"^massing_", "", bid.lower())
    s = re.sub(r"_(fid\d+|[0-9a-f]{7})$", "", s)
    return canon(s)


def norm_name(n):
    return canon(re.sub(r"\([^)]*\)", " ", n.lower()).replace("'", ""))


def all_greek(s):
    return bool(s) and all(t in GREEK for t in s.split("_"))


def related_ok(b, d):
    """Strict match of a prior-work folder to this building (Greek-letter names need an exact match)."""
    nd = norm_dir(d)
    if not nd:
        return False
    targets = [t for t in (norm_id(b["building_id"]), norm_name(b.get("name", ""))) if t]
    if nd in targets:
        return True
    if all_greek(nd) or len(nd) < 4:
        return False
    for t in targets:
        if all_greek(t) or len(t) < 4:
            continue
        if nd.endswith("_" + t):
            return True
    return False


def candidate_dirs(root):
    out = []
    for r in RELATED_ROOTS:
        p = git(["ls-tree", "-d", "--name-only", "origin/master", r + "/"], root, check=False)
        out += [x.strip() for x in p.stdout.splitlines() if x.strip()]
    return out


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
    ap.add_argument("--dry-run", action="store_true", help="only print the folders that would be added")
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
    cands = candidate_dirs(root)
    for bid in todo:
        b = blds.get(bid)
        if not b:
            print("prep: unknown id", bid)
            continue
        sparse = set(git(["sparse-checkout", "list"], root).stdout.split())
        dirs = ["audit/" + bid, "renders/" + bid, "research/second_pass/buildings/" + bid, "finished_buildings/" + bid]
        dirs += [p.rstrip("/") for p in b.get("extra_paths", []) if p.endswith("/")]
        rel = sorted(({d for d in cands + list(b.get("related_dirs", [])) if related_ok(b, d)}
                      | {d.rstrip("/") for d in b.get("reference_dirs", [])}) - set(dirs))
        new = [d for d in dirs + rel if not any(d == s or d.startswith(s + "/") for s in sparse)]
        if a.dry_run:
            print("dry-run: %s add=%s related=%s" % (bid, new, rel), flush=True)
            continue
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
                if not b.get("base_asset_sha256"):
                    b["base_asset_sha256"] = r["sha256"]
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
