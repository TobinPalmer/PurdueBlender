"""Throttled Blender launcher for the next-30 batch (shared machine, ~30 concurrent agents).

ALL Blender runs (builders, renders, inspections, reviewer renders) must go through this
wrapper. It waits for one of N machine-wide slots (default 4, change at runtime by
writing a number to <git-dir>/next30/blender_max.txt), runs Blender in background mode
with a capped thread count, writes the full log to a file and prints only the tail.
Slots are handed out first come first served (heartbeat tickets in <git-dir>/next30/blender_queue/),
and Blender runs at below-normal CPU priority so the machine stays responsive.

Usage:
  python audit/second_pass_rossen_next30/tools/run_blender.py --building <id> [--timeout 3600]
         [--threads 3] [--log path] [--tail 40] -- <blender args>

Examples:
  ... run_blender.py --building armory -- --python modular/buildings/second_pass/build_armory.py
  ... run_blender.py --building armory -- --python scripts/second_pass/sp_render.py -- modular/buildings/armory.blend audit/armory/second_pass/r01/renders --res 1200
  ... run_blender.py --building armory -- modular/buildings/armory.blend --python-expr "import bpy; print(len(bpy.data.objects))"

The wrapper always adds: -b --factory-startup -noaudio --python-exit-code 1 -t <threads>
(-b etc. are added before your args; do not repeat them). Exit code = Blender's exit code
(124 on timeout). Relative paths are resolved from the repository root (cwd is set there).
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
BLENDER = os.environ.get("NEXT30_BLENDER") or r"C:\Users\gotse\Documents\Codex\2026-10-25\github-plugin-github-openai-curated-remote\outputs\blender\blender-5.2.3-windows-x64\blender.exe"
DEFAULT_SLOTS = 4


def now():
    return _dt.datetime.now().astimezone().isoformat(timespec="seconds")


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
    h = k.OpenProcess(0x1000, False, pid)
    if not h:
        return ctypes.get_last_error() == 5
    code = ctypes.c_ulong()
    ok = k.GetExitCodeProcess(ctypes.c_void_p(h), ctypes.byref(code))
    k.CloseHandle(ctypes.c_void_p(h))
    return bool(ok) and code.value == 259


def repo_paths():
    p = subprocess.run(["git", "rev-parse", "--show-toplevel", "--absolute-git-dir"], cwd=TOOLS,
                       capture_output=True, text=True)
    root, gdir = p.stdout.strip().splitlines()[:2]
    return root, gdir


def max_slots(base):
    try:
        with open(os.path.join(base, "blender_max.txt")) as f:
            return max(1, int(f.read().strip()))
    except Exception:
        return DEFAULT_SLOTS


def rmtree_quiet(d):
    try:
        for n in os.listdir(d):
            os.remove(os.path.join(d, n))
        os.rmdir(d)
    except OSError:
        pass


QUEUE_STALE = 90  # a waiting ticket without a heartbeat for this long is treated as dead


def _ticket_pid(name):
    try:
        return int(name.rsplit("_", 1)[1].split(".")[0])
    except Exception:
        return -1


def _write_ticket(path, who):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"pid": os.getpid(), "who": who, "since": now()}, f)
    except OSError:
        pass


def acquire(base, who, wait):
    """Wait for a machine-wide Blender slot, first come first served.

    Every waiter keeps a heartbeat ticket in <git-dir>/next30/blender_queue/ named
    <epoch>_<pid>.json. A waiter may only take a free slot while its ticket is among the oldest
    live tickets that fit into the free slots, so nobody starves while others keep winning a
    random polling race. Tickets of dead waiters (or without a heartbeat) are reaped.
    """
    sd = os.path.join(base, "blender_slots")
    qd = os.path.join(base, "blender_queue")
    os.makedirs(sd, exist_ok=True)
    os.makedirs(qd, exist_ok=True)
    me = "%.6f_%d.json" % (time.time(), os.getpid())
    ticket = os.path.join(qd, me)
    _write_ticket(ticket, who)
    t0 = time.time()
    last_note = 0
    try:
        while True:
            # heartbeat; recreate under the same name (same place in line) if it was reaped
            try:
                os.utime(ticket, None)
            except OSError:
                _write_ticket(ticket, who)
            n = max_slots(base)
            free = [k for k in range(n) if not os.path.isdir(os.path.join(sd, "slot_%d" % k))]
            live = []
            for name in sorted(os.listdir(qd)):
                if name == me:
                    live.append(name)
                    continue
                fp = os.path.join(qd, name)
                try:
                    stale = (time.time() - os.path.getmtime(fp) > QUEUE_STALE) or not pid_alive(_ticket_pid(name))
                except OSError:
                    continue
                if stale:
                    try:
                        os.remove(fp)
                    except OSError:
                        pass
                    continue
                live.append(name)
            pos = live.index(me) if me in live else len(live)
            if pos < len(free):
                for k in free:
                    d = os.path.join(sd, "slot_%d" % k)
                    try:
                        os.mkdir(d)
                    except (FileExistsError, PermissionError):
                        continue
                    with open(os.path.join(d, "owner.json"), "w", encoding="utf-8") as f:
                        json.dump({"pid": os.getpid(), "who": who, "since": now()}, f)
                    return d
            # reap stale slots (owner wrapper died)
            for name in os.listdir(sd):
                d = os.path.join(sd, name)
                try:
                    with open(os.path.join(d, "owner.json"), encoding="utf-8") as f:
                        o = json.load(f)
                    if not pid_alive(o.get("pid")):
                        rmtree_quiet(d)
                except Exception:
                    try:
                        if time.time() - os.path.getmtime(d) > 60:
                            rmtree_quiet(d)
                    except OSError:
                        pass
            if time.time() - t0 > wait:
                return None
            if time.time() - last_note > 120:
                holders = []
                for name in sorted(os.listdir(sd)):
                    try:
                        with open(os.path.join(sd, name, "owner.json"), encoding="utf-8") as f:
                            o = json.load(f)
                        holders.append("%s(%s)" % (o.get("who"), o.get("since", "")[11:19]))
                    except Exception:
                        pass
                print("run_blender: waiting for a Blender slot (%d max, queue position %d of %d) held by: %s"
                      % (n, pos + 1, len(live), ", ".join(holders)), flush=True)
                last_note = time.time()
            time.sleep(3 + random.random() * 3)
    finally:
        try:
            os.remove(ticket)
        except OSError:
            pass


def kill_tree(pid):
    subprocess.run(["taskkill", "/T", "/F", "/PID", str(pid)], capture_output=True)


def main():
    if "--" not in sys.argv:
        print(__doc__)
        return 2
    i = sys.argv.index("--")
    own, bargs = sys.argv[1:i], sys.argv[i + 1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--building", required=True)
    ap.add_argument("--timeout", type=int, default=3600)
    ap.add_argument("--threads", type=int, default=3)
    ap.add_argument("--log", default="")
    ap.add_argument("--tail", type=int, default=40)
    ap.add_argument("--wait", type=int, default=4 * 3600)
    a = ap.parse_args(own)

    root, gdir = repo_paths()
    base = os.path.join(gdir, "next30")
    logs = os.path.join(base, "logs")
    os.makedirs(logs, exist_ok=True)
    stamp = _dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    log = a.log or os.path.join(logs, "blender_%s_%s_%d.log" % (a.building, stamp, os.getpid()))
    if not os.path.isabs(log):
        log = os.path.join(root, log)
    os.makedirs(os.path.dirname(log), exist_ok=True)

    drop = {"-b", "--background", "--factory-startup", "-noaudio"}
    bargs = [x for x in bargs if x not in drop]
    cmd = [BLENDER, "-b", "--factory-startup", "-noaudio", "-t", str(a.threads), "--python-exit-code", "1"] + bargs

    slot = acquire(base, a.building, a.wait)
    if slot is None:
        print("run_blender: no slot within %ds; try again later" % a.wait)
        return 75
    t0 = time.time()
    rc = None
    try:
        with open(log, "w", encoding="utf-8", errors="replace") as lf:
            lf.write("# %s\n# cmd: %s\n# cwd: %s\n" % (now(), json.dumps(cmd), root))
            lf.flush()
            # below-normal priority: same render throughput, but the laptop, git and the agents'
            # own tool calls stay responsive while 4-6 renders saturate the CPU
            flags = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0) if os.name == "nt" else 0
            p = subprocess.Popen(cmd, cwd=root, stdout=lf, stderr=subprocess.STDOUT, creationflags=flags)
            with open(os.path.join(slot, "owner.json"), "w", encoding="utf-8") as f:
                json.dump({"pid": os.getpid(), "blender_pid": p.pid, "who": a.building, "since": now()}, f)
            try:
                rc = p.wait(timeout=a.timeout)
            except subprocess.TimeoutExpired:
                kill_tree(p.pid)
                rc = 124
            except KeyboardInterrupt:
                kill_tree(p.pid)
                rc = 130
    finally:
        rmtree_quiet(slot)
    dt = time.time() - t0
    try:
        with open(log, encoding="utf-8", errors="replace") as f:
            lines = f.read().splitlines()
    except Exception:
        lines = []
    tail = [l for l in lines if not l.startswith("Fra:")][-a.tail:]
    print("\n".join(tail))
    print("run_blender: exit %s after %.0fs; full log: %s" % (rc, dt, os.path.relpath(log, root) if log.startswith(root) else log))
    if rc == 124:
        print("run_blender: TIMEOUT after %ds (process tree killed)" % a.timeout)
    return rc


if __name__ == "__main__":
    sys.exit(main())
