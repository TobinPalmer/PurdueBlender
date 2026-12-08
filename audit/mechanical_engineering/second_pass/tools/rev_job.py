"""ONE Blender job per Mechanical Engineering revision. The batch Blender queue is first come first served and long
(23 waiters at 17:44Z), so the build, the reopen check and all renders share one run_blender slot instead of
four or five. Run it only through run_blender.py (build_rev.py --job does that):

    blender -b <asset> --python rev_job.py -- --rev rNN [--build] [--sp] [--views <scale> <samples>] [--base-sp]

--build   : exec the assembled builder (it saves the asset, compressed), then reopen the saved file from disk with
            bpy.ops.wm.open_mainfile before the checks. Without --build the checks run on the asset as Blender
            opened it at start-up (a new process).
always    : post_check.py (batch fresh_open_check.py + diag_bounds.py) -> second_pass/<rev>/fresh_open_<rev>.json and
            diag_bounds_<rev>.json
--sp      : scripts/second_pass/sp_render.py, the 13 official views -> second_pass/<rev>/ (it opens the asset itself)
--views   : me_views.py full set at <scale>/<samples> -> second_pass/<rev>/interior/ (the asset is reopened first)
--base-sp : sp_render.py on the base asset (Tobin r02) -> cache/.../baseline_sp/, skipped when already complete
Nothing here saves a .blend except the builder under --build. Errors are not caught: any exception ends the job
with a non-zero exit code (run_blender adds --python-exit-code 1).
"""
import hashlib
import json
import os
import sys
import time

import bpy

ARGV0 = sys.argv[:sys.argv.index("--") + 1]
A = sys.argv[sys.argv.index("--") + 1:]
HERE = os.path.dirname(os.path.abspath(__file__))
WC = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
BID = "mechanical_engineering"
COLL = "Asset_mechanical_engineering"
SP = os.path.join(WC, "audit", BID, "second_pass")
# r04 staging: --asset <file> (the .blend Blender was started with; default the official asset), --out <dir>
# (default second_pass/<rev>) and --builder <file> (default the current assembled builder) let a revision be built
# and rendered on a cache copy while the previous revision's review still holds the official asset
ASSET = A[A.index("--asset") + 1] if "--asset" in A else os.path.join(WC, "modular", "buildings", BID + ".blend")
CACHE = os.path.join(os.path.dirname(WC), "cache", BID)
SPR = os.path.join(WC, "scripts", "second_pass", "sp_render.py")
BASE_SHA = "e8439df6be091ad681ee535df571e692758734c0f6e50d8cfba9bda6ba569bc9"
OFFICIAL = ["north", "south", "east", "west", "northeast", "northwest", "southeast", "southwest", "roof",
            "eye_south", "eye_north", "eye_east", "eye_west"]

T0 = time.time()


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run_script(path, args):
    sys.argv = ARGV0 + [str(x) for x in args]
    t = time.time()
    print("REV_JOB start %s %s" % (os.path.basename(path), args), flush=True)
    exec(compile(open(path, encoding="utf-8").read(), path, "exec"), {"__name__": "__main__", "__file__": path})
    print("REV_JOB done %s in %.0fs (job %.0fs)" % (os.path.basename(path), time.time() - t, time.time() - T0),
          flush=True)


def reopen(p):
    bpy.ops.wm.open_mainfile(filepath=p, load_ui=False)
    print("REV_JOB reopened", p, "sha256", sha256(p), flush=True)


def main():
    rev = A[A.index("--rev") + 1]
    out = A[A.index("--out") + 1] if "--out" in A else os.path.join(SP, rev)
    assert os.path.isabs(out) and os.path.isabs(ASSET), "absolute --out / --asset paths only"
    if os.path.normcase(os.path.abspath(bpy.data.filepath)) != os.path.normcase(os.path.abspath(ASSET)):
        raise RuntimeError("Blender opened %s, but --asset is %s" % (bpy.data.filepath, ASSET))
    os.makedirs(out, exist_ok=True)
    if "--build" in A:
        builder = A[A.index("--builder") + 1] if "--builder" in A else \
            os.path.join(WC, "modular", "buildings", "build_%s_second_pass.py" % BID)
        run_script(builder, [])
        reopen(ASSET)
    run_script(os.path.join(HERE, "post_check.py"),
               [os.path.join(out, "fresh_open_%s.json" % rev), os.path.join(out, "diag_bounds_%s.json" % rev)])
    if "--sp" in A:
        run_script(SPR, [ASSET, out, "--collection", COLL])
    if "--views" in A:
        i = A.index("--views")
        reopen(ASSET)
        run_script(os.path.join(HERE, "me_views.py"),
                   [os.path.join(out, "interior"), "--scale", A[i + 1], "--samples", A[i + 2]])
    if "--base-sp" in A:
        bd = os.path.join(CACHE, "baseline_sp")
        ip = os.path.join(bd, "inspection.json")
        insp = json.load(open(ip, encoding="utf-8")) if os.path.exists(ip) else {}
        if insp.get("asset_sha256") == BASE_SHA and all(os.path.exists(os.path.join(bd, n + ".png")) for n in OFFICIAL):
            print("REV_JOB base renders present, skipped", flush=True)
        else:
            cands = [os.path.join(CACHE, "assets", "base_tobin_r02_%s.blend" % BASE_SHA[:12]),
                     os.path.join(WC, ".git", "lfs", "objects", BASE_SHA[:2], BASE_SHA[2:4], BASE_SHA)]
            src = next((c for c in cands if os.path.exists(c) and sha256(c) == BASE_SHA), None)
            if src is None:
                raise RuntimeError("base asset %s not found in %s" % (BASE_SHA[:12], cands))
            run_script(SPR, [src, bd, "--collection", COLL])
    print("REV_JOB_DONE %s in %.0fs" % (rev, time.time() - T0), flush=True)


main()
