"""Serialized commit + pull (fetch/merge origin/master) for the next-30 second-pass batch.

Every building agent shares ONE git working copy, so all git writes must go through
this helper. It takes a repository-wide lock, commits ONLY the calling building's
files, then fetches origin (rate limited) and merges origin/master (and the remote copy
of this branch, if one exists) so newer upstream work is pulled in and never
overwritten. It never rebases, stashes, resets the working tree, checks out, cleans or
pushes.

Usage (run from anywhere inside the working copy):
  python audit/second_pass_rossen_next30/tools/git_sync.py --building <id> -m "message"
  python audit/second_pass_rossen_next30/tools/git_sync.py --building <id> -m "msg" --paths audit/<id>/second_pass/review_r03
  python audit/second_pass_rossen_next30/tools/git_sync.py --building <id> --sync-only      # pull only
  python audit/second_pass_rossen_next30/tools/git_sync.py --building <id> --status         # read-only status of your paths
  python audit/second_pass_rossen_next30/tools/git_sync.py --building <id> --show-paths     # your allowed write set

Exit codes:
  0  ok (committed and/or synced; read the printed notes)
  2  merge with upstream CONFLICTED or was refused, and was aborted (your commit, if any, is safe)
  3  ok, but upstream changed files that belong to YOUR building since your last sync -
     inspect them (log printed) and build on them; never discard or overwrite them
  4  refused: bad arguments or a path outside your building's write set
  5  lock timeout / git failure (nothing half-done is left behind; retry later)
"""
import argparse
import ctypes
import datetime as _dt
import json
import os
import random
import subprocess
import sys
import time

TOOLS = os.path.dirname(os.path.abspath(__file__))
BATCH = os.path.dirname(TOOLS)
REG = os.path.join(BATCH, "buildings.json")

FETCH_MIN_INTERVAL = 120          # seconds between real fetches
LOCK_WAIT = 900                   # seconds to wait for the repo lock
LOCK_STALE = 1200                 # a lock older than this whose owner is dead is broken
LOCK_HARD_STALE = 7200            # any lock older than this is broken (PID reuse guard)


def now_iso():
    return _dt.datetime.now().astimezone().isoformat(timespec="seconds")


def run(args, cwd, env=None, check=False, retries=6):
    """Run git with retries on transient index.lock / ref lock contention."""
    e = dict(os.environ)
    e["GIT_TERMINAL_PROMPT"] = "0"
    e["GIT_LFS_SKIP_SMUDGE"] = "1"
    if env:
        e.update(env)
    last = None
    for i in range(retries):
        p = subprocess.run(["git"] + args, cwd=cwd, env=e, capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        last = p
        err = (p.stderr or "")
        if p.returncode != 0 and ".lock" in err and ("File exists" in err or "Unable to create" in err
                                                    or "cannot lock" in err.lower()):
            time.sleep(1.5 + random.random() * 2 * (i + 1))
            continue
        break
    if check and last.returncode != 0:
        raise RuntimeError("git %s failed (%d):\n%s\n%s" % (" ".join(args), last.returncode, last.stdout, last.stderr))
    return last


def repo_root():
    p = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=TOOLS, capture_output=True, text=True)
    if p.returncode != 0:
        sys.exit("git_sync: not inside a git working copy")
    return p.stdout.strip()


def git_dir(root):
    return run(["rev-parse", "--absolute-git-dir"], root, check=True).stdout.strip()


# ---------------------------------------------------------------------------
# Windows-safe PID liveness (never os.kill(pid, 0): on Windows that terminates)
# ---------------------------------------------------------------------------
def pid_alive(pid):
    try:
        pid = int(pid)
    except Exception:
        return False
    if pid <= 0:
        return False
    if os.name != "nt":
        try:
            os.kill(pid, 0)
            return True
        except OSError:
            return False
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.OpenProcess.restype = ctypes.c_void_p
    h = k.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return ctypes.get_last_error() == 5  # access denied => exists
    code = ctypes.c_ulong()
    ok = k.GetExitCodeProcess(ctypes.c_void_p(h), ctypes.byref(code))
    k.CloseHandle(ctypes.c_void_p(h))
    return bool(ok) and code.value == 259  # STILL_ACTIVE


class RepoLock:
    def __init__(self, gdir, who):
        self.dir = os.path.join(gdir, "next30", "sync.lock")
        self.who = who
        os.makedirs(os.path.dirname(self.dir), exist_ok=True)

    def acquire(self, wait=LOCK_WAIT):
        t0 = time.time()
        announced = False
        while True:
            try:
                os.mkdir(self.dir)
                with open(os.path.join(self.dir, "owner.json"), "w", encoding="utf-8") as f:
                    json.dump({"pid": os.getpid(), "who": self.who, "since": now_iso(), "t": time.time()}, f)
                return True
            except FileExistsError:
                pass
            except PermissionError:
                pass
            self._break_if_stale()
            if time.time() - t0 > wait:
                return False
            if not announced and time.time() - t0 > 20:
                print("git_sync: waiting for repo lock held by %s" % self._owner_desc(), flush=True)
                announced = True
            time.sleep(1 + random.random() * 2)

    def _owner(self):
        try:
            with open(os.path.join(self.dir, "owner.json"), encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return None

    def _owner_desc(self):
        o = self._owner()
        return "%s (pid %s since %s)" % (o.get("who"), o.get("pid"), o.get("since")) if o else "unknown"

    def _break_if_stale(self):
        o = self._owner()
        try:
            age = time.time() - os.path.getmtime(self.dir)
        except OSError:
            return
        alive = o is not None and pid_alive(o.get("pid"))
        stale = (o is not None and not alive) or (o is None and age > 60) or age > LOCK_HARD_STALE \
            or (age > LOCK_STALE and not alive)
        if stale:
            try:
                for n in os.listdir(self.dir):
                    os.remove(os.path.join(self.dir, n))
                os.rmdir(self.dir)
                print("git_sync: removed stale repo lock (%s)" % (o,), flush=True)
            except OSError:
                pass

    def release(self):
        try:
            for n in os.listdir(self.dir):
                os.remove(os.path.join(self.dir, n))
            os.rmdir(self.dir)
        except OSError:
            pass


# ---------------------------------------------------------------------------
# Write sets
# ---------------------------------------------------------------------------
def load_registry():
    with open(REG, encoding="utf-8") as f:
        return json.load(f)


def write_set(b):
    """Allowed path prefixes for one building (repo-relative, forward slashes)."""
    bid = b["building_id"]
    s = [
        b["asset"],
        "modular/buildings/second_pass/build_%s" % bid,
        "modular/buildings/build_%s" % bid,
        "audit/%s/" % bid,
        "research/second_pass/buildings/%s/" % bid,
        "renders/%s/" % bid,
        "finished_buildings/%s/" % bid,  # AGENT.md gallery for accepted buildings (brief section 11)
    ]
    s += b.get("extra_paths", [])
    return s


def to_pathspecs(prefixes):
    out = []
    for p in prefixes:
        if p.endswith("/"):
            out.append(":(glob)" + p + "**")
        elif os.path.splitext(p)[1]:
            out.append(":(literal)" + p)
        else:
            out.append(":(glob)" + p + "*")
    return out


def in_set(path, prefixes):
    for pre in prefixes:
        if pre.endswith("/"):
            if path.startswith(pre) or path == pre.rstrip("/"):
                return True
        elif os.path.splitext(pre)[1]:
            if path == pre:
                return True
        elif path.startswith(pre):
            return True
    return False


def norm(p, root):
    p = p.replace("\\", "/")
    if os.path.isabs(p):
        p = os.path.relpath(p, root).replace("\\", "/")
    while p.startswith("./"):
        p = p[2:]
    return p.rstrip("/") if not p.endswith("/") else p


def owners_of(path, reg):
    o = [b["building_id"] for b in reg["buildings"] if in_set(path, write_set(b))]
    if path.startswith("audit/second_pass_rossen_next30/"):
        o.append("_coordinator")
    return o


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--building", required=True)
    ap.add_argument("-m", "--message", default="")
    ap.add_argument("--paths", nargs="*", default=None)
    ap.add_argument("--sync-only", action="store_true")
    ap.add_argument("--no-fetch", action="store_true")
    ap.add_argument("--force-fetch", action="store_true")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--show-paths", action="store_true")
    a = ap.parse_args()

    root = repo_root()
    gdir = git_dir(root)
    reg = load_registry()
    blds = {b["building_id"]: b for b in reg["buildings"]}
    coord = a.building == "_coordinator"
    if not coord and a.building not in blds:
        print("git_sync: unknown building id %r. Known: %s" % (a.building, ", ".join(sorted(blds))))
        return 4
    allowed = None if coord else write_set(blds[a.building])

    if a.show_paths:
        print("\n".join(allowed or ["(coordinator: explicit --paths required)"]))
        return 0

    if a.status:
        specs = to_pathspecs(allowed) if allowed else []
        p = run(["--no-optional-locks", "status", "--short", "--"] + specs, root)
        print(p.stdout or "(clean)")
        h = run(["--no-optional-locks", "log", "-1", "--format=%h %ad %s", "--date=iso"], root)
        print("HEAD:", h.stdout.strip())
        return 0

    # ---- resolve paths to commit
    if a.paths:
        paths = [norm(p, root) for p in a.paths]
        if not coord:
            bad = [p for p in paths if not in_set(p if not p.endswith("/") else p, allowed)
                   and not in_set(p + "/", allowed)]
            if bad:
                print("git_sync: REFUSED - outside the write set of %s: %s" % (a.building, bad))
                print("allowed prefixes:\n  " + "\n  ".join(allowed))
                return 4
        specs = [":(literal)" + p.rstrip("/") for p in paths]
    else:
        if coord and not a.sync_only:
            print("git_sync: coordinator commits need explicit --paths")
            return 4
        specs = to_pathspecs(allowed) if allowed else []

    if not a.sync_only and not a.message.strip():
        print("git_sync: -m message required (or use --sync-only)")
        return 4

    lock = RepoLock(gdir, a.building)
    if not lock.acquire():
        print("git_sync: could not get the repo lock within %ds (held by %s). Retry later." % (LOCK_WAIT, lock._owner_desc()))
        return 5
    rc = 0
    notes = []
    try:
        # leftover merge state should never exist (we always abort); clear it defensively
        if os.path.exists(os.path.join(gdir, "MERGE_HEAD")):
            run(["merge", "--abort"], root)
            notes.append("cleared a leftover merge state")

        # ---- commit
        if not a.sync_only:
            live = []
            for sp in specs:
                q = run(["ls-files", "--cached", "--others", "--exclude-standard", "--", sp], root)
                d = run(["ls-files", "--deleted", "--", sp], root)
                if q.stdout.strip() or d.stdout.strip():
                    live.append(sp)
            if live:
                p = run(["add", "-A", "--"] + live, root)
                if p.returncode != 0:
                    print("git_sync: git add failed:\n" + p.stdout + p.stderr)
                    return 5
                staged = [x for x in run(["diff", "--cached", "--name-only", "--"] + live, root).stdout.splitlines() if x.strip()]
                if staged:
                    p = run(["commit", "-q", "-m", a.message.strip(), "--"] + live, root)
                    if p.returncode != 0:
                        print("git_sync: commit failed:\n" + p.stdout + p.stderr)
                        return 5
                    h = run(["log", "-1", "--format=%h"], root).stdout.strip()
                    notes.append("committed %s (%d files): %s" % (h, len(staged), a.message.strip()))
                else:
                    notes.append("nothing new to commit for %s" % a.building)
            else:
                notes.append("nothing to commit for %s (no matching files)" % a.building)

        # ---- fetch (rate limited)
        stamp = os.path.join(gdir, "next30", "last_fetch")
        due = a.force_fetch or not os.path.exists(stamp) or time.time() - os.path.getmtime(stamp) > FETCH_MIN_INTERVAL
        if not a.no_fetch and due:
            f = run(["fetch", "--prune", "origin"], root, retries=2)
            if f.returncode == 0:
                with open(stamp, "w") as fh:
                    fh.write(now_iso())
                notes.append("fetched origin")
            else:
                notes.append("fetch failed (continuing with last known origin/master): %s" % (f.stderr.strip()[-300:]))

        # ---- merge upstream refs (origin/master, then the remote copy of this branch if any)
        branch = run(["rev-parse", "--abbrev-ref", "HEAD"], root).stdout.strip()
        upstreams = ["origin/master"]
        if branch and branch != "HEAD" and run(["rev-parse", "--verify", "-q", "origin/" + branch], root).returncode == 0:
            upstreams.append("origin/" + branch)
        for ref in upstreams:
            up = run(["rev-parse", "--verify", "-q", ref], root).stdout.strip()
            if not up:
                continue
            if run(["merge-base", "--is-ancestor", ref, "HEAD"], root).returncode == 0:
                notes.append("already contains %s %s" % (ref, up[:8]))
                continue
            if run(["diff", "--cached", "--quiet"], root).returncode != 0:
                notes.append("SKIPPED merging %s: something is staged in the index outside git_sync "
                             "(agents must not run git add); coordinator will clean it up" % ref)
                rc = rc or 2
                continue
            base = run(["merge-base", "HEAD", ref], root).stdout.strip()
            changed = [x for x in run(["diff", "--name-only", base, ref], root).stdout.splitlines() if x]
            # --no-stat: in this partial clone the post-merge diffstat lazily downloads every changed blob
            m = run(["merge", "--no-edit", "--no-stat", ref], root)
            if m.returncode != 0:
                st = run(["diff", "--name-only", "--diff-filter=U"], root).stdout.split()
                out = (m.stdout + m.stderr)
                if os.path.exists(os.path.join(gdir, "MERGE_HEAD")):
                    run(["merge", "--abort"], root)
                owners = sorted({o for x in st for o in (owners_of(x, reg) or ["shared/other"])})
                info = {"at": now_iso(), "by": a.building, "ref": ref, "conflicts": st, "owners": owners,
                        "output": out[-2000:]}
                with open(os.path.join(gdir, "next30", "merge_blocked.json"), "w", encoding="utf-8") as fh:
                    json.dump(info, fh, indent=1)
                if st:
                    print("git_sync: MERGE CONFLICT with %s (aborted; nothing lost). Conflicting files: %s" % (ref, st))
                    print("git_sync: owners of conflicting files: %s" % owners)
                    if a.building in owners:
                        print("git_sync: >>> files of YOUR building conflict with newer upstream work. Do NOT overwrite "
                              "upstream. Inspect: git log -p HEAD..%s -- <file>; then message the coordinator." % ref)
                    else:
                        print("git_sync: the conflict is not in your files - keep working; the owner/coordinator resolves it.")
                else:
                    print("git_sync: merge of %s refused (usually uncommitted local edits to files upstream also changed):\n%s"
                          % (ref, out[-1500:]))
                    print("git_sync: if the files listed are yours, commit them first with git_sync, then sync again; "
                          "otherwise keep working.")
                rc = 2
            else:
                notes.append("merged %s (%s); upstream changed %d files" % (ref, up[:8], len(changed)))
                ours = [b["asset"] for b in reg["buildings"] if b["asset"] in changed]
                if ours:
                    run(["lfs", "pull", "--include=" + ",".join(ours), "--exclude="], root, env={"GIT_LFS_SKIP_SMUDGE": "0"}, retries=2)
                    notes.append("pulled LFS content for upstream-changed batch assets: %s" % ours)

        # ---- per-building upstream-change notice
        up = run(["rev-parse", "--verify", "-q", "origin/master"], root).stdout.strip()
        if not coord and up:
            seen_dir = os.path.join(gdir, "next30", "seen")
            os.makedirs(seen_dir, exist_ok=True)
            sf = os.path.join(seen_dir, a.building + ".txt")
            prev = open(sf).read().strip() if os.path.exists(sf) else reg.get("base_commit", "")
            if prev and prev != up:
                mine = [x for x in run(["diff", "--name-only", prev, up, "--"] + to_pathspecs(allowed), root).stdout.splitlines() if x]
                if mine:
                    print("git_sync: >>> UPSTREAM (origin/master) CHANGED FILES OF YOUR BUILDING since your last sync:")
                    for x in mine:
                        print("    " + x)
                    print(run(["log", "--format=    %h %ad %an %s", "--date=short", prev + ".." + up, "--"]
                              + to_pathspecs(allowed), root).stdout)
                    print("git_sync: read these changes (git show/diff) and build on them - never revert or overwrite them. "
                          "Verify your own latest commit did not undo them: git diff origin/master HEAD -- <file>")
                    if rc == 0:
                        rc = 3
            if rc != 2:
                with open(sf, "w") as fh:
                    fh.write(up)
    finally:
        lock.release()
    for n in notes:
        print("git_sync: " + n)
    return rc


if __name__ == "__main__":
    sys.exit(main())
