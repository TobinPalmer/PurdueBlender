"""Periodic WIP snapshots: push each active building's committed state to its own branch.

Coordinator-only. The user asked (2026-12-07 14:46Z) that each building be committed to its own branch
periodically while it is being worked on, not only when it is finished.

For every selected building (default: agents.json entries that are not done/blocked):
  tree   = origin/master's tree with the building's whole write set replaced by HEAD's version
           (exactly like make_branch.py, so the branch never touches another building or a shared file);
  parent = the existing remote branch tip (+ origin/master as a second parent when master has moved),
           or origin/master for a new branch, so every push is a fast-forward. Never a force push.
  Skipped when nothing differs from origin/master, when the remote branch already has exactly this tree,
  or when an LFS object the snapshot needs is missing locally.
Only committed work (HEAD of second-pass-rossen-next30) is captured; uncommitted WIP is not.
The final accepted state is pushed later by make_branch.py as the last commit on the same branch.

Usage:
  python audit/second_pass_rossen_next30/tools/snapshot_branches.py [--buildings id,id,...] [--dry-run]

Exit codes: 0 ok (some buildings may be skipped), 4 bad arguments, 5 lock/git failure, 6 some push failed.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import git_sync as gs  # noqa: E402
from make_branch import git, ls_tree, DISABLED, REAL_URL  # noqa: E402

AGENTS = os.path.join(gs.BATCH, "agents.json")
SNAP_LOG = os.path.join(gs.BATCH, "branch_snapshots.json")
PREFIX = "rossen/second-pass-"


def lfs_pointers(root, shas):
    """{oid: size} for the LFS pointers among the given blob shas (blobs must be local)."""
    shas = sorted(set(shas))
    if not shas:
        return {}
    chk = git(["cat-file", "--batch-check"], root, input_text="\n".join(shas) + "\n").stdout.splitlines()
    res = {}
    for line in chk:
        parts = line.split()
        if len(parts) == 3 and parts[1] == "blob" and int(parts[2]) < 1024:
            txt = git(["cat-file", "-p", parts[0]], root).stdout
            if txt.startswith("version https://git-lfs.github.com/spec/v1"):
                oid, size = None, 0
                for ln in txt.splitlines():
                    if ln.startswith("oid sha256:"):
                        oid = ln.split(":", 1)[1].strip()
                    elif ln.startswith("size "):
                        size = int(ln.split()[1])
                if oid:
                    res[oid] = size
    return res


def committed_status(root, head, bid):
    p = git(["show", "%s:audit/%s/second_pass/status.json" % (head, bid)], root, check=False)
    if p.returncode != 0:
        return {}
    try:
        return json.loads(p.stdout.lstrip("\ufeff"))
    except ValueError:
        return {}


def status_line(st):
    rev = st.get("current_revision") or "r00"
    phase = st.get("phase") or "working"
    bits = ["%s, %s" % (rev, phase)]
    if st.get("best_score") is not None:
        bits.append("best exterior %.2f" % float(st["best_score"]))
    if st.get("best_interior_score") is not None:
        bits.append("best interior %.2f" % float(st["best_interior_score"]))
    return "; ".join(bits)


def active_ids():
    with open(AGENTS, encoding="utf-8-sig") as fh:
        d = json.load(fh)
    return [a["building_id"] for a in d["agents"] if a.get("state") not in ("done", "blocked", "finished")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--buildings", default="", help="comma-separated ids (default: active agents)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    root = gs.repo_root()
    gdir = gs.git_dir(root)
    reg = gs.load_registry()
    blds = {b["building_id"]: b for b in reg["buildings"]}
    ids = [x.strip() for x in a.buildings.split(",") if x.strip()] or active_ids()
    bad = [x for x in ids if x not in blds]
    if bad:
        print("snapshot: unknown building(s) %s" % bad)
        return 4

    lock = gs.RepoLock(gdir, "_snapshot_branches")
    if not lock.acquire():
        print("snapshot: could not get the repo lock (held by %s)" % lock._owner_desc())
        return 5
    planned = []  # (bid, branch, commit, parents, stats, lfs, st)
    skipped = []
    try:
        git(["fetch", "--prune", "origin"], root)
        with open(os.path.join(gdir, "next30", "last_fetch"), "w") as fh:
            fh.write(gs.now_iso())
        master = git(["rev-parse", "origin/master"], root).stdout.strip()
        head = git(["rev-parse", "HEAD"], root).stdout.strip()
        if git(["merge-base", "--is-ancestor", master, head], root, check=False).returncode != 0:
            print("snapshot: HEAD does not contain origin/master %s yet; run git_sync --building _coordinator "
                  "--sync-only first, then retry." % master[:10])
            return 5
        m_tree = ls_tree(root, master)
        h_tree = ls_tree(root, head)
        for bid in ids:
            b = blds[bid]
            branch = PREFIX + bid
            prefixes = gs.write_set(b)
            mine_m = {p for p in m_tree if gs.in_set(p, prefixes)}
            mine_h = {p: v for p, v in h_tree.items() if gs.in_set(p, prefixes)}
            added = sorted(set(mine_h) - mine_m)
            removed = sorted(mine_m - set(mine_h))
            modified = sorted(p for p in set(mine_h) & mine_m if mine_h[p] != m_tree[p])
            if not (added or removed or modified):
                skipped.append((bid, "nothing committed yet that differs from origin/master"))
                continue
            new_blobs = [mine_h[p][2] for p in added + modified if mine_h[p][1] == "blob"]
            sizes = {}
            if new_blobs:
                for ln in git(["cat-file", "--batch-check"], root,
                              input_text="\n".join(sorted(set(new_blobs))) + "\n").stdout.splitlines():
                    parts = ln.split()
                    if len(parts) == 3 and parts[1] == "blob":
                        sizes[parts[0]] = int(parts[2])
            big = [p for p in added + modified if sizes.get(mine_h[p][2], 0) > 95 * 1000 * 1000]
            if big:
                skipped.append((bid, "file(s) over GitHub's 100 MB limit (not LFS): %s" % big[:5]))
                continue
            lfs = lfs_pointers(root, new_blobs)
            missing = [o for o in lfs if not os.path.exists(os.path.join(gdir, "lfs", "objects", o[:2], o[2:4], o))]
            if missing:
                skipped.append((bid, "LFS object(s) missing locally: %s" % [m[:12] for m in missing]))
                continue
            remote_tip = git(["rev-parse", "--verify", "-q", "refs/remotes/origin/" + branch], root,
                             check=False).stdout.strip()
            tmp_index = os.path.join(tempfile.gettempdir(), "snap_%s_%d.idx" % (bid, os.getpid()))
            if os.path.exists(tmp_index):
                os.remove(tmp_index)
            env = {"GIT_INDEX_FILE": tmp_index}
            try:
                git(["read-tree", master], root, env=env)
                lines = ["0 %s\t%s" % ("0" * 40, p) for p in removed]
                lines += ["%s %s %s\t%s" % (mine_h[p][0], mine_h[p][1], mine_h[p][2], p) for p in added + modified]
                git(["update-index", "-z", "--index-info"], root, env=env, input_text="\0".join(lines) + "\0")
                tree = git(["write-tree", "--missing-ok"], root, env=env).stdout.strip()
            finally:
                if os.path.exists(tmp_index):
                    os.remove(tmp_index)
            if remote_tip:
                if git(["rev-parse", remote_tip + "^{tree}"], root).stdout.strip() == tree:
                    skipped.append((bid, "unchanged since the last snapshot (%s)" % remote_tip[:10]))
                    continue
                parents = [remote_tip]
                if git(["merge-base", "--is-ancestor", master, remote_tip], root, check=False).returncode != 0:
                    parents.append(master)
            else:
                parents = [master]
            st = committed_status(root, head, bid)
            name = b.get("name", bid)
            asset_oid = None
            p = git(["show", "%s:%s" % (head, b["asset"])], root, check=False)
            for ln in (p.stdout.splitlines() if p.returncode == 0 else []):
                if ln.startswith("oid sha256:"):
                    asset_oid = ln.split(":", 1)[1].strip()
            subject = "%s second pass: WIP snapshot (%s)" % (name, status_line(st))
            body = ("WORK IN PROGRESS - not accepted yet. Periodic snapshot of the building's committed state, pushed by "
                    "the coordinator of Rossen's second-pass batch (audit/second_pass_rossen_next30). The accepted final "
                    "state will be a later commit on this same branch.\n"
                    "Building id: %s (README second-pass rank %s). Asset %s, SHA-256 %s.\n"
                    "Only this building's files change: asset, builders, audit/%s/, research/second_pass/buildings/%s/, "
                    "renders/%s/. Shared files are untouched.\nSource: %s on second-pass-rossen-next30."
                    % (bid, b.get("rank"), b["asset"], asset_oid or "unchanged from master", bid, bid, bid, head[:10]))
            args = ["commit-tree", tree]
            for par in parents:
                args += ["-p", par]
            commit = git(args + ["-m", subject, "-m", body], root).stdout.strip()
            outside = [x for x in git(["diff", "--name-only", "-z", master, commit], root).stdout.split("\0")
                       if x and not gs.in_set(x, prefixes)]
            if outside:
                skipped.append((bid, "VERIFY FAILED: would change files outside the write set: %s" % outside[:5]))
                continue
            if not a.dry_run:
                git(["update-ref", "refs/heads/" + branch, commit], root)
            planned.append((bid, branch, commit, parents, (len(added), len(modified), len(removed)), lfs, st,
                            asset_oid, master))
    finally:
        lock.release()

    for bid, why in skipped:
        print("snapshot: skip %-50s %s" % (bid, why))
    for bid, branch, commit, parents, stats, lfs, st, asset_oid, master in planned:
        print("snapshot: plan %-50s %s parents=%s +%d ~%d -%d lfs=%s" % (
            bid, commit[:10], ",".join(x[:10] for x in parents), stats[0], stats[1], stats[2],
            ["%s(%.1f MB)" % (o[:12], s / 1e6) for o, s in lfs.items()]))
    if a.dry_run or not planned:
        print("snapshot: %s; %d planned, %d skipped" % ("dry run, nothing pushed" if a.dry_run else "nothing to push",
                                                      len(planned), len(skipped)))
        return 0

    cred = ["-c", "credential.helper=", "-c", "credential.helper=!gh auth git-credential"]
    results = []
    pushurl_changed = False
    try:
        if git(["config", "--get-all", "remote.origin.pushurl"], root, check=False).stdout.split():
            git(["config", "--unset-all", "remote.origin.pushurl"], root)
            pushurl_changed = True
        for bid, branch, commit, parents, stats, lfs, st, asset_oid, master in planned:
            assert branch.startswith(PREFIX) and ":" not in branch
            refspec = "%s:refs/heads/%s" % (commit, branch)
            push = git(cred + ["push", "origin", refspec], root, check=False)
            out = push.stdout + push.stderr
            if push.returncode != 0 and "rejected" not in out:
                # Same documented fallback as make_branch.py: upload LFS objects explicitly, then push without the hook.
                if lfs:
                    lp = git(cred + ["lfs", "push", "--object-id", "origin"] + sorted(lfs), root, check=False)
                    out += lp.stdout + lp.stderr
                    ok = lp.returncode == 0
                else:
                    ok = True
                if ok:
                    push = git(cred + ["push", "--no-verify", "origin", refspec], root, check=False)
                    out += push.stdout + push.stderr
            results.append((bid, branch, commit, parents, stats, lfs, st, asset_oid, master, push.returncode == 0,
                            out.strip()[-600:]))
    finally:
        if pushurl_changed:
            git(["config", "remote.origin.pushurl", DISABLED], root, check=False)

    remote = {}
    for ln in git(["ls-remote", REAL_URL, "refs/heads/" + PREFIX + "*"], root, check=False).stdout.splitlines():
        sha, ref = ln.split("\t", 1)
        remote[ref.replace("refs/heads/", "", 1)] = sha
    log = []
    if os.path.exists(SNAP_LOG):
        with open(SNAP_LOG, encoding="utf-8-sig") as fh:
            log = json.load(fh)
    failed = 0
    for bid, branch, commit, parents, stats, lfs, st, asset_oid, master, ok, out in results:
        verified = ok and remote.get(branch) == commit
        if not verified:
            failed += 1
            print("snapshot: PUSH FAILED %s -> %s\n%s" % (bid, branch, out))
            continue
        print("snapshot: pushed %-50s %s -> %s" % (bid, commit[:10], branch))
        log.append({"building_id": bid, "branch": branch, "commit": commit, "parents": parents, "base_master": master,
                    "revision": st.get("current_revision"), "phase": st.get("phase"),
                    "best_score": st.get("best_score"), "asset_sha256": asset_oid,
                    "files": {"added": stats[0], "modified": stats[1], "removed": stats[2]},
                    "lfs_uploaded_mb": round(sum(lfs.values()) / 1e6, 1), "pushed_at": gs.now_iso()})
    with open(SNAP_LOG, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(log, fh, indent=1)
        fh.write("\n")
    print("snapshot: %d pushed, %d failed, %d skipped (log: %s)" % (len(results) - failed, failed, len(skipped),
                                                                   os.path.relpath(SNAP_LOG, root)))
    return 6 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
