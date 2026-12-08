"""Peirce Hall: one main-lane render job on an existing blend (normally the cache copy): render_peirce views, then
the sp_render set. Never saves; checks the blend SHA-256 before and after.
usage (through the wrapper, ABSOLUTE paths):
  python audit/second_pass_rossen_next30/tools/run_blender.py --building peirce_hall --timeout 10800 -- <ABS blend> \
     --python <ABS>/audit/peirce_hall/second_pass/tools/render_set.py -- \
     <expected_sha256> <pr_outdir> <views> <sp_outdir> [--samples 16] [--scale 0.75]
"""
import hashlib
import os
import runpy
import sys

import bpy

argv = sys.argv[sys.argv.index("--") + 1:]
SHA, PR_OUT, VIEWS, SP_OUT = argv[:4]
REST = argv[4:]
HERE = os.path.dirname(os.path.abspath(__file__))
WC = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
RENDER = os.path.join(HERE, "render_peirce.py")
SP = os.path.join(WC, "scripts", "second_pass", "sp_render.py")
EXE = sys.argv[0]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


BLEND = bpy.data.filepath
if sha256(BLEND) != SHA:
    raise SystemExit("blend sha mismatch: %s" % BLEND)
print("RS_SHA_OK", BLEND, SHA)
sys.argv = [EXE, "--", PR_OUT, VIEWS] + REST
runpy.run_path(RENDER, run_name="__main__")
print("RS_PR_DONE", PR_OUT)
sys.argv = [EXE, "--", BLEND, SP_OUT, "--collection", "Asset_peirce_hall"]
runpy.run_path(SP, run_name="__main__")
print("RS_SP_DONE", SP_OUT)
if sha256(BLEND) != SHA:
    raise SystemExit("blend changed during the renders: %s" % BLEND)
print("PEIRCE_RENDER_SET_OK", SHA)
