"""Lambertus Hall second pass: run several scripts in ONE Blender process (one run_blender slot).

Every separate Blender call waits in the machine-wide slot queue, so the review pipeline runs the fresh-open
check, the official renders and the extra renders as one job:

  python audit/second_pass_rossen_next30/tools/run_blender.py --building lambertus_hall [--timeout N] -- \
      <ABS asset.blend> --python audit/lambertus_hall/second_pass/tools/chain.py -- <ABS steps.json>

steps.json: [{"name": "fresh_open", "script": "<path>", "argv": ["..."], "stop_on_error": false}, ...]

- Blender opens the asset at startup (factory startup, as run_blender always adds), so the first step sees
  exactly what a fresh open sees. Put the fresh-open check first and keep it read-only.
- sp_render.py reopens the asset itself (bpy.ops.wm.open_mainfile at the start of its main()).
- render_extra.py --clean removes sp_render's SP_* objects before it adds its own world, sun and ground.
- Each step runs with its own sys.argv (blender args + "--" + argv) via runpy, as __main__.
- No step saves the asset. The process exits non-zero if any step failed.
"""
import json
import runpy
import sys
import time
import traceback

i = sys.argv.index("--")
BASE = sys.argv[:i]
STEPS = json.load(open(sys.argv[i + 1], encoding="utf-8-sig"))
failed = []
for st in STEPS:
    t0 = time.time()
    print("CHAIN start %s %s" % (st["name"], time.strftime("%H:%M:%SZ", time.gmtime())), flush=True)
    rc = 0
    sys.argv = BASE + ["--"] + [str(a) for a in st.get("argv", [])]
    try:
        runpy.run_path(st["script"], run_name="__main__")
    except SystemExit as e:
        rc = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
    except Exception:
        traceback.print_exc()
        rc = 1
    print("CHAIN end %s exit %s after %.0fs" % (st["name"], rc, time.time() - t0), flush=True)
    if rc:
        failed.append(st["name"])
        if st.get("stop_on_error", False):
            break
sys.argv = BASE
print("CHAIN done failed=%s" % (",".join(failed) or "none"), flush=True)
if failed:
    raise SystemExit(1)
