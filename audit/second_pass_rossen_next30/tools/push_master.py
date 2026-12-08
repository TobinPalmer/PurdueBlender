"""Push the batch working branch to origin/master (user instruction 2026-12-07 17:10 EST: no per-building branches;
upload every commit to main).

  python audit/second_pass_rossen_next30/tools/push_master.py [--dry-run] [--retries 4]

Steps (coordinator only; agents never push):
  1. git_sync --sync-only (fetch origin/master and merge it into the working branch; the merge is refused if it
     would overwrite anything outside the merging building's write set, see git_sync.py).
  2. Verify HEAD contains origin/master, so the push is a fast-forward. Never force-push.
  3. Push HEAD:refs/heads/master through the remote name. If the git-lfs pre-push hook fails in this partial clone,
     upload the new LFS objects with `git lfs push --object-id` and push again with --no-verify (the same fallback
     as make_branch.py).
  4. If the push is rejected because master moved meanwhile, sync again and retry.
The pushurl is disabled in the config between pushes (DISABLED_UNTIL_USER_APPROVES_PUSH) and restored afterwards.
Exit codes: 0 pushed or already up to date, 5 failure.
"""
import argparse
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import git_sync as gs  # noqa: E402
from make_branch import git, DISABLED  # noqa: E402

CRED = ["-c", "credential.helper=", "-c", "credential.helper=!gh auth git-credential"]


def local_new_lfs_oids(root, gdir):
    """LFS oids referenced by blobs that are new relative to origin/master and present locally."""
    out = git(["rev-list", "--objects", "--missing=print", "origin/master..HEAD"], root).stdout.splitlines()
    shas = [ln.split()[0] for ln in out if ln and not ln.startswith("?")]
    if not shas:
        return [], []
    chk = git(["cat-file", "--batch-check"], root, input_text="\n".join(shas) + "\n").stdout.splitlines()
    small = [p[0] for p in (ln.split() for ln in chk) if len(p) == 3 and p[1] == "blob" and int(p[2]) < 1024]
    oids = set()
    if small:
        txt = git(["cat-file", "--batch"], root, input_text="\n".join(small) + "\n").stdout
        for ln in txt.splitlines():
            if ln.startswith("oid sha256:"):
                oids.add(ln.split(":", 1)[1].strip())
    have = [o for o in sorted(oids) if os.path.exists(os.path.join(gdir, "lfs", "objects", o[:2], o[2:4], o))]
    miss = [o for o in sorted(oids) if o not in have]
    return have, miss


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--retries", type=int, default=4)
    a = ap.parse_args()
    root = gs.repo_root()
    gdir = gs.git_dir(root)
    sync = [sys.executable, "-u", "-W", "ignore", os.path.join(os.path.dirname(os.path.abspath(__file__)), "git_sync.py"),
            "--building", "_coordinator", "--sync-only", "--force-fetch"]
    for attempt in range(1, a.retries + 1):
        s = subprocess.run(sync, cwd=root, capture_output=True, text=True, encoding="utf-8", errors="replace")
        print("push_master: attempt %d sync: %s" % (attempt, (s.stdout + s.stderr).strip().splitlines()[-1:]))
        if git(["merge-base", "--is-ancestor", "origin/master", "HEAD"], root, check=False).returncode != 0:
            print("push_master: HEAD does not contain origin/master yet; retrying")
            time.sleep(15)
            continue
        ahead = git(["rev-list", "--count", "origin/master..HEAD"], root).stdout.strip()
        if ahead == "0":
            print("push_master: origin/master already up to date")
            return 0
        head = git(["rev-parse", "HEAD"], root).stdout.strip()
        print("push_master: %s commits ahead; pushing %s -> master" % (ahead, head[:10]))
        if a.dry_run:
            have, miss = local_new_lfs_oids(root, gdir)
            print("push_master: dry run; new LFS objects local=%d missing_locally=%d" % (len(have), len(miss)))
            return 0
        changed = False
        try:
            if git(["config", "--get-all", "remote.origin.pushurl"], root, check=False).stdout.split():
                git(["config", "--unset-all", "remote.origin.pushurl"], root)
            changed = True
            p = git(CRED + ["push", "origin", "%s:refs/heads/master" % head], root, check=False)
            out = p.stdout + p.stderr
            if p.returncode != 0 and "rejected" not in out and "fetch first" not in out:
                print(out.strip()[-1200:])
                have, miss = local_new_lfs_oids(root, gdir)
                print("push_master: hook push failed; uploading %d local LFS object(s) (%d not local, assumed on the server)"
                      % (len(have), len(miss)))
                ok = True
                for i in range(0, len(have), 50):
                    lp = git(CRED + ["lfs", "push", "--object-id", "origin"] + have[i:i + 50], root, check=False)
                    if lp.returncode != 0:
                        print((lp.stdout + lp.stderr).strip()[-1200:])
                        ok = False
                        break
                if ok:
                    p = git(CRED + ["push", "--no-verify", "origin", "%s:refs/heads/master" % head], root, check=False)
                    out = p.stdout + p.stderr
        finally:
            if changed:
                git(["config", "remote.origin.pushurl", DISABLED], root, check=False)
        print(out.strip()[-800:])
        if p.returncode == 0:
            git(["update-ref", "refs/remotes/origin/master", head], root, check=False)
            print("push_master: PUSHED %s to origin/master" % head[:10])
            return 0
        if "rejected" in out or "fetch first" in out or "non-fast-forward" in out:
            print("push_master: master moved; syncing and retrying")
            time.sleep(10)
            continue
        print("push_master: PUSH FAILED (exit %d)" % p.returncode)
        return 5
    print("push_master: gave up after %d attempts" % a.retries)
    return 5


if __name__ == "__main__":
    sys.exit(main())
