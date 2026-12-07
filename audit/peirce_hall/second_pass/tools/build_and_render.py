"""Peirce Hall: one main-lane Blender job = build -> cache copy -> render_peirce views -> sp_render set.

Saves only through the builder (once); the renders run on the cache copy and never save.
usage (through the wrapper, ABSOLUTE paths):
  python audit/second_pass_rossen_next30/tools/run_blender.py --building peirce_hall --timeout 10800 -- \
     --python <ABS>/audit/peirce_hall/second_pass/tools/build_and_render.py -- \
     <revision> <base_blend> <base_sha256> <out_blend> <report_json> <cache_assets_dir> <pr_outdir> <views> <sp_outdir> \
     [--samples 32] [--scale 0.75]
"""
import hashlib
import os
import runpy
import shutil
import sys

import bpy

argv = sys.argv[sys.argv.index("--") + 1:]
REV, BASE, BASE_SHA, OUT, REPORT, CACHE_DIR, PR_OUT, VIEWS, SP_OUT = argv[:9]
REST = argv[9:]
HERE = os.path.dirname(os.path.abspath(__file__))
WC = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
BUILDER = os.path.join(WC, "modular", "buildings", "build_peirce_hall_second_pass.py")
RENDER = os.path.join(HERE, "render_peirce.py")
SP = os.path.join(WC, "scripts", "second_pass", "sp_render.py")
EXE = sys.argv[0]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


os.environ["PEIRCE_REVISION"] = REV
sys.argv = [EXE, "--", BASE, BASE_SHA, OUT, REPORT]
runpy.run_path(BUILDER, run_name="__main__")
sha = sha256(OUT)
cb = os.path.join(CACHE_DIR, "%s_%s.blend" % (REV, sha[:12]))
if not os.path.exists(cb):
    shutil.copy2(OUT, cb)
if sha256(cb) != sha:
    raise SystemExit("cache copy sha mismatch: %s" % cb)
print("BR_BUILT", OUT, sha, cb)

bpy.ops.wm.open_mainfile(filepath=cb)
sys.argv = [EXE, "--", PR_OUT, VIEWS] + REST
runpy.run_path(RENDER, run_name="__main__")
print("BR_PR_DONE", PR_OUT)

sys.argv = [EXE, "--", cb, SP_OUT, "--collection", "Asset_peirce_hall"]
runpy.run_path(SP, run_name="__main__")
print("BR_SP_DONE", SP_OUT)

for p in (OUT, cb):
    if sha256(p) != sha:
        raise SystemExit("asset changed during the renders: %s" % p)
print("PEIRCE_BUILD_RENDER_OK", sha)
