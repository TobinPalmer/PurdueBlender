"""potter_engineering second pass: run several Blender steps in ONE Blender session (one run_blender slot).

Usage (run_blender):  -- <start.blend> --python pipeline.py -- <plan.json> [key=value ...]

plan.json = {"steps": [{"op": "run", "script": "<.py>", "args": ["..."]},
                       {"op": "open", "path": "<.blend>"}, ...]}

- Placeholders in script/path/args are expanded: {wc} working copy, {cache} cache/potter_engineering,
  {asset} the official asset path, {tools} this folder, plus any key=value given on the command line (e.g. rev=r01).
- "run" executes a script with runpy (run_name "__main__") and sys.argv = [<blender argv before -->, "--", *args],
  so tools behave exactly as when launched with --python ... -- args.
- "open" reloads a .blend from disk (fresh data, like a new session; sp_render.py does the same internally).
- Steps run in order; an exception stops the pipeline (run_blender's --python-exit-code 1 makes Blender exit 1).
- This tool never saves anything itself. Only a builder step saves the asset.
"""
import json
import runpy
import sys
import time
from pathlib import Path

import bpy

TOOLS = Path(__file__).resolve().parent
WC = TOOLS.parents[3]
VARS = {
    "wc": str(WC),
    "cache": str(WC.parent / "cache" / "potter_engineering"),
    "asset": str(WC / "modular" / "buildings" / "potter_engineering.blend"),
    "tools": str(TOOLS),
}


def ex(s):
    return str(s).format(**VARS)


def main():
    i = sys.argv.index("--")
    head, argv = sys.argv[:i], sys.argv[i + 1:]
    for kv in argv[1:]:
        k, v = kv.split("=", 1)
        VARS[k] = v
    with open(argv[0], encoding="utf-8") as fh:
        plan = json.load(fh)
    t_all = time.time()
    for k, st in enumerate(plan["steps"]):
        t0 = time.time()
        op = st["op"]
        tgt = ex(st.get("script", st.get("path", "")))
        print(f"PIPELINE step {k} start {op} {tgt}", flush=True)
        if op == "open":
            bpy.ops.wm.open_mainfile(filepath=tgt)
        elif op == "run":
            sys.argv = head + ["--"] + [ex(a) for a in st.get("args", [])]
            runpy.run_path(tgt, run_name="__main__")
        else:
            raise SystemExit(f"unknown op {op}")
        print(f"PIPELINE step {k} ok {op} {time.time() - t0:.1f}s", flush=True)
    print(f"PIPELINE_DONE {len(plan['steps'])} steps {time.time() - t_all:.1f}s", flush=True)


main()
