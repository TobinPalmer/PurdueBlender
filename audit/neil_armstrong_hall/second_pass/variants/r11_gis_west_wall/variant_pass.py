"""Blender driver for the GIS west-wall variant comparison (never saves the asset).

blender -b <asset.blend> --python variant_pass.py -- <asset.blend> <render_out_dir> [--fresh <json>] [--fp <pgm>]
        [--res 1000] [--samples 16]

Order: optional fresh-open check (shared tools/fresh_open_check.py), optional footprint ray cast
(footprint_raycast.py), then cams_variant.json through interior_render.py into <render_out_dir>.
The asset is re-opened from disk before each step.
"""
import os, sys, runpy
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", ".."))
FRESH = os.path.join(REPO, "audit", "second_pass_rossen_next30", "tools", "fresh_open_check.py")
IR = os.path.join(REPO, "audit", "neil_armstrong_hall", "second_pass", "tools", "interior_render.py")
FP = os.path.join(HERE, "footprint_raycast.py")
CAMS = os.path.join(HERE, "cams_variant.json")
COLL, SCENE, ROOT = "Asset_neil_armstrong_hall", "Building_neil_armstrong_hall", "AssetRoot_neil_armstrong_hall"

a = sys.argv[sys.argv.index("--") + 1:]
asset, out = a[0], a[1]
opt = {"--fresh": "", "--fp": "", "--res": "1000", "--samples": "16"}
for i, s in enumerate(a):
    if s in opt and i + 1 < len(a):
        opt[s] = a[i + 1]


def call(script, args):
    sys.argv = [sys.argv[0], "--"] + [str(x) for x in args]
    print("VARIANT_PASS start", os.path.basename(script), args, flush=True)
    runpy.run_path(script, run_name="__main__")


if opt["--fresh"]:
    bpy.ops.wm.open_mainfile(filepath=asset)
    call(FRESH, [COLL, SCENE, ROOT, opt["--fresh"]])
if opt["--fp"]:
    bpy.ops.wm.open_mainfile(filepath=asset)
    call(FP, [opt["--fp"]])
bpy.ops.wm.open_mainfile(filepath=asset)
call(IR, [out, CAMS, "--res", opt["--res"], "--samples", opt["--samples"]])
print("VARIANT_PASS_DONE", out, flush=True)
