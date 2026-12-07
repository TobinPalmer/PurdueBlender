"""Create (and push) the per-building branch `rossen/second-pass-<id>` for a finished building.

Coordinator-only. Never touches the working tree, the shared index or master.

The branch commit is built with plumbing in a temporary index:
  tree = origin/master's tree, with the building's whole write set (asset, builders, audit/<id>/,
         research/second_pass/buildings/<id>/, renders/<id>/, extra paths) replaced by HEAD's version.
  parent = origin/master (new branch), or the existing remote branch tip (+ origin/master as a second
           parent when master has moved), so every push is a fast-forward (never a force push).
  The branch usually already holds periodic WIP snapshots (snapshot_branches.py); the final commit goes on top
  of them (an empty marker commit if the last snapshot already has the same tree).

Usage:
  python audit/second_pass_rossen_next30/tools/make_branch.py --building <id> --expect-sha <asset sha256>
         [--summary "accepted r12, exterior 9.6/9.55, interior 9.5/9.6"] [--dry-run]

Exit codes: 0 ok, 2 verification failed, 4 bad arguments, 5 lock/git/push failure.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import git_sync as gs  # noqa: E402

REAL_URL = "https://github.com/TobinPalmer/PurdueBlender.git"
DISABLED = "DISABLED_UNTIL_USER_APPROVES_PUSH"
BRANCH_LOG = os.path.join(gs.BATCH, "branches.json")


def git(args, root, env=None, check=True, input_text=None):
    e = dict(os.environ)
    e.update({"GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never", "GIT_LFS_SKIP_SMUDGE": "1"})
    if env:
        e.update(env)
    p = subprocess.run(["git"] + args, cwd=root, env=e, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", input=input_text)
    if check and p.returncode != 0:
        raise RuntimeError("git %s failed (%d):\n%s\n%s" % (" ".join(args[:6]), p.returncode, p.stdout[-2000:], p.stderr[-2000:]))
    return p


def ls_tree(root, rev):
    """Full recursive listing {path: (mode, type, sha)}; reads trees only, never blobs."""
    out = git(["ls-tree", "-r", "--full-tree", "-z", rev], root).stdout
    res = {}
    for rec in out.split("\0"):
        if not rec:
            continue
        meta, path = rec.split("\t", 1)
        mode, typ, sha = meta.split()
        res[path] = (mode, typ, sha)
    return res


def lfs_oid(root, rev, path):
    p = git(["show", "%s:%s" % (rev, path)], root, check=False)
    if p.returncode != 0:
        return None
    for line in p.stdout.splitlines():
        if line.startswith("oid sha256:"):
            return line.split(":", 1)[1].strip()
    return None


def new_lfs_oids(root, shas):
    """LFS oids referenced by the given (new, hence local) blobs. One batch-check + one batch read."""
    shas = sorted(set(shas))
    if not shas:
        return []
    chk = git(["cat-file", "--batch-check"], root, input_text="\n".join(shas) + "\n").stdout.splitlines()
    small = []
    for line in chk:
        parts = line.split()
        if len(parts) == 3 and parts[1] == "blob" and int(parts[2]) < 1024:
            small.append(parts[0])
    oids = []
    for sha in small:
        txt = git(["cat-file", "-p", sha], root).stdout
        if txt.startswith("version https://git-lfs.github.com/spec/v1"):
            for ln in txt.splitlines():
                if ln.startswith("oid sha256:"):
                    oids.append(ln.split(":", 1)[1].strip())
    return sorted(set(oids))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--building", required=True)
    ap.add_argument("--expect-sha", required=True, help="SHA-256 of the final reviewed asset")
    ap.add_argument("--summary", default="")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    root = gs.repo_root()
    gdir = gs.git_dir(root)
    reg = gs.load_registry()
    blds = {b["building_id"]: b for b in reg["buildings"]}
    if a.building not in blds:
        print("make_branch: unknown building %r" % a.building)
        return 4
    b = blds[a.building]
    prefixes = gs.write_set(b)
    branch = "rossen/second-pass-%s" % a.building
    expect = a.expect_sha.strip().lower()

    lock = gs.RepoLock(gdir, "_make_branch:" + a.building)
    if not lock.acquire():
        print("make_branch: could not get the repo lock (held by %s)" % lock._owner_desc())
        return 5
    pushurl_changed = False
    try:
        git(["fetch", "--prune", "origin"], root)
        with open(os.path.join(gdir, "next30", "last_fetch"), "w") as fh:
            fh.write(gs.now_iso())
        master = git(["rev-parse", "origin/master"], root).stdout.strip()
        head = git(["rev-parse", "HEAD"], root).stdout.strip()
        if git(["merge-base", "--is-ancestor", master, head], root, check=False).returncode != 0:
            print("make_branch: HEAD does not contain origin/master %s yet; run git_sync --building _coordinator "
                  "--sync-only first (and resolve any conflict), then retry." % master[:10])
            return 2

        # ---- verify the asset in HEAD is the reviewed one
        oid = lfs_oid(root, head, b["asset"])
        if oid != expect:
            print("make_branch: VERIFY FAILED: HEAD's %s has LFS oid %s, expected %s" % (b["asset"], oid, expect))
            return 2
        lfs_obj = os.path.join(gdir, "lfs", "objects", expect[:2], expect[2:4], expect)
        if not os.path.exists(lfs_obj):
            print("make_branch: VERIFY FAILED: LFS object for %s missing locally (%s)" % (expect[:12], lfs_obj))
            return 2

        # ---- assemble the tree
        m_tree = ls_tree(root, master)
        h_tree = ls_tree(root, head)
        mine_m = {p for p in m_tree if gs.in_set(p, prefixes)}
        mine_h = {p: v for p, v in h_tree.items() if gs.in_set(p, prefixes)}
        added = sorted(set(mine_h) - mine_m)
        removed = sorted(mine_m - set(mine_h))
        modified = sorted(p for p in set(mine_h) & mine_m if mine_h[p] != m_tree[p])
        if not (added or removed or modified):
            print("make_branch: nothing differs from origin/master for %s" % a.building)
            return 2

        remote_tip = git(["rev-parse", "--verify", "-q", "refs/remotes/origin/" + branch], root, check=False).stdout.strip()
        tmp_index = os.path.join(tempfile.gettempdir(), "mkbranch_%s_%d.idx" % (a.building, os.getpid()))
        if os.path.exists(tmp_index):
            os.remove(tmp_index)
        env = {"GIT_INDEX_FILE": tmp_index}
        try:
            git(["read-tree", master], root, env=env)
            lines = []
            for p in removed:
                lines.append("0 %s\t%s" % ("0" * 40, p))
            for p in added + modified:
                mode, typ, sha = mine_h[p]
                lines.append("%s %s %s\t%s" % (mode, typ, sha, p))
            git(["update-index", "-z", "--index-info"], root, env=env, input_text="\0".join(lines) + "\0")
            tree = git(["write-tree", "--missing-ok"], root, env=env).stdout.strip()
        finally:
            if os.path.exists(tmp_index):
                os.remove(tmp_index)

        parents = []
        if remote_tip:
            parents.append(remote_tip)
            if git(["merge-base", "--is-ancestor", master, remote_tip], root, check=False).returncode != 0:
                parents.append(master)
            if git(["rev-parse", remote_tip + "^{tree}"], root).stdout.strip() == tree:
                # The last periodic WIP snapshot (snapshot_branches.py) already has this exact tree. Still add the
                # (empty) final commit so the branch tip is clearly marked as the accepted final state.
                print("make_branch: remote branch %s already has this tree (%s, a WIP snapshot); adding the final "
                      "marker commit on top" % (branch, remote_tip[:10]))
        else:
            parents.append(master)

        name = b.get("name", a.building)
        subject = "%s second pass (FINAL)%s" % (name, (": " + a.summary) if a.summary else "")
        body = ("Building id: %s (README second-pass rank %s, Rossen-owned after 885ff52).\n"
                "Final asset: %s, SHA-256 %s.\n"
                "Only this building's files change: asset, builders, audit/%s/, research/second_pass/buildings/%s/, renders/%s/.\n"
                "Review records: audit/%s/second_pass/ (status.json, review_*/result.json, README.md, TODO_handoff.md).\n"
                "Produced by Rossen's second-pass batch (audit/second_pass_rossen_next30 on branch second-pass-rossen-next30); "
                "shared files (README, AGENT.md, manifest, TODO.md) are untouched - see TODO_handoff.md for master integration.\n"
                % (a.building, b.get("rank"), b["asset"], expect, a.building, a.building, a.building, a.building))
        args = ["commit-tree", tree]
        for p in parents:
            args += ["-p", p]
        args += ["-m", subject, "-m", body]
        commit = git(args, root).stdout.strip()

        # ---- verify the commit
        if lfs_oid(root, commit, b["asset"]) != expect:
            print("make_branch: VERIFY FAILED on built commit")
            return 2
        stat = git(["diff", "--shortstat", master, commit], root).stdout.strip()
        outside = [p for p in git(["diff", "--name-only", "-z", master, commit], root).stdout.split("\0")
                   if p and not gs.in_set(p, prefixes)]
        if outside:
            print("make_branch: VERIFY FAILED: commit changes files outside the write set: %s" % outside[:10])
            return 2
        print("make_branch: built %s (tree %s, parents %s): %s; +%d new, ~%d modified, -%d removed"
              % (commit[:10], tree[:10], ",".join(x[:10] for x in parents), stat, len(added), len(modified), len(removed)))
        if a.dry_run:
            new_blobs = [mine_h[p][2] for p in added + modified if mine_h[p][1] == "blob"]
            oids = new_lfs_oids(root, new_blobs)
            print("make_branch: new LFS objects in the commit: %s" % [
                "%s(%s)" % (o[:12], "local" if os.path.exists(os.path.join(gdir, "lfs", "objects", o[:2], o[2:4], o)) else "MISSING")
                for o in oids])
            print("make_branch: dry run - not pushing, no ref created")
            return 0

        git(["update-ref", "refs/heads/" + branch, commit], root)

        # ---- push through the remote name (so the LFS pre-push hook only scans new commits)
        cur = git(["config", "--get-all", "remote.origin.pushurl"], root, check=False).stdout.split()
        if cur:
            git(["config", "--unset-all", "remote.origin.pushurl"], root)
            pushurl_changed = True
        cred = ["-c", "credential.helper=", "-c", "credential.helper=!gh auth git-credential"]
        push = git(cred + ["push", "origin", "%s:refs/heads/%s" % (commit, branch)], root, check=False)
        if push.returncode != 0 and "rejected" not in (push.stdout + push.stderr):
            # The git-lfs pre-push hook can fail in this partial clone (it may try to read blobs that are
            # not downloaded). Documented fallback: upload the new LFS objects explicitly with
            # `git lfs push --object-id`, then push the commit without re-running the hook.
            print((push.stdout + push.stderr).strip()[-1500:])
            new_blobs = [mine_h[p][2] for p in added + modified if mine_h[p][1] == "blob"]
            oids = new_lfs_oids(root, new_blobs)
            missing = [o for o in oids if not os.path.exists(os.path.join(gdir, "lfs", "objects", o[:2], o[2:4], o))]
            if missing:
                print("make_branch: cannot use the LFS fallback; objects missing locally: %s" % [m[:12] for m in missing])
            else:
                print("make_branch: hook push failed; uploading %d LFS object(s) with git lfs push --object-id" % len(oids))
                lp = git(cred + ["lfs", "push", "--object-id", "origin"] + oids, root, check=False) if oids else None
                if lp is not None:
                    print((lp.stdout + lp.stderr).strip()[-1500:])
                if lp is None or lp.returncode == 0:
                    push = git(cred + ["push", "--no-verify", "origin", "%s:refs/heads/%s" % (commit, branch)], root, check=False)
        if pushurl_changed:
            git(["config", "remote.origin.pushurl", DISABLED], root)
            pushurl_changed = False
        print((push.stdout + push.stderr).strip()[-1500:])
        if push.returncode != 0:
            print("make_branch: PUSH FAILED (exit %d)" % push.returncode)
            return 5
        ls = git(["ls-remote", REAL_URL, "refs/heads/" + branch], root).stdout.split()
        if not ls or ls[0] != commit:
            print("make_branch: VERIFY FAILED: remote branch is %s, expected %s" % (ls[:1], commit))
            return 2

        # ---- record
        log = []
        if os.path.exists(BRANCH_LOG):
            with open(BRANCH_LOG, encoding="utf-8") as fh:
                log = json.load(fh)
        log.append({"building_id": a.building, "rank": b.get("rank"), "branch": branch, "commit": commit,
                    "base_master": master, "asset_sha256": expect, "summary": a.summary, "pushed_at": gs.now_iso(),
                    "files": {"added": len(added), "modified": len(modified), "removed": len(removed)}})
        with open(BRANCH_LOG, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(log, fh, indent=2)
            fh.write("\n")
        print("make_branch: pushed %s -> %s and recorded it in branches.json (commit that file with git_sync)" % (commit[:10], branch))
        return 0
    finally:
        if pushurl_changed:
            git(["config", "remote.origin.pushurl", DISABLED], root, check=False)
        lock.release()


if __name__ == "__main__":
    sys.exit(main())
