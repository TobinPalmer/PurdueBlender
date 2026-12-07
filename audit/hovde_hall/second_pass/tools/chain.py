"""Run several Blender Python scripts in ONE Blender session (one run_blender slot instead of several).

python audit/second_pass_rossen_next30/tools/run_blender.py --building hovde_hall --timeout 9000 -- \
    <input.blend> --python <wc>/audit/hovde_hall/second_pass/tools/chain.py -- <spec.json>

spec.json: {"continue_on_error": false,
            "steps": [{"name": "...", "script": "<abs .py>", "args": ["..."], "reopen": "<abs .blend, optional>"}]}
For each step: optionally open `reopen` (wm.open_mainfile, load_ui=False), set
sys.argv = [blender, "--"] + args, and run the script with runpy as __main__ (each script parses the
arguments after "--", exactly as with `blender -b <file> --python <script> -- <args>`).
A step that raises or exits non-zero stops the chain unless continue_on_error is true.
Writes <spec.json>.log.json (status and seconds per step) and exits 1 if any step failed.
"""
import json
import os
import runpy
import sys
import time
import traceback

import bpy


def run_step(i, st):
    name = st.get("name") or os.path.basename(st["script"])
    rec = {"i": i, "name": name, "script": st["script"], "args": [str(a) for a in st.get("args", [])],
           "reopen": st.get("reopen", "")}
    t0 = time.time()
    print(f"[chain] step {i} {name}: start", flush=True)
    try:
        if st.get("reopen"):
            bpy.ops.wm.open_mainfile(filepath=st["reopen"], load_ui=False)
        sys.argv = [bpy.app.binary_path, "--"] + rec["args"]
        runpy.run_path(st["script"], run_name="__main__")
        rec["status"] = "ok"
    except SystemExit as e:
        code = 0 if e.code is None else (e.code if isinstance(e.code, int) else 1)
        rec["status"] = "ok" if code == 0 else f"exit {code}"
    except Exception:
        rec["status"] = "error"
        rec["traceback"] = traceback.format_exc()
        print(rec["traceback"], flush=True)
    rec["seconds"] = round(time.time() - t0, 1)
    rec["open_file_after"] = bpy.data.filepath
    print(f"[chain] step {i} {name}: {rec['status']} in {rec['seconds']} s", flush=True)
    return rec


def main():
    argv0 = list(sys.argv)
    spec_path = argv0[argv0.index("--") + 1]
    with open(spec_path, encoding="utf-8") as f:
        spec = json.load(f)
    log, ok_all = [], True
    t0 = time.time()
    for i, st in enumerate(spec["steps"]):
        rec = run_step(i, st)
        log.append(rec)
        with open(spec_path + ".log.json", "w", encoding="utf-8") as f:
            json.dump({"ok": ok_all and rec["status"] == "ok", "running": True, "steps": log}, f, indent=1)
        if rec["status"] != "ok":
            ok_all = False
            if not spec.get("continue_on_error"):
                break
    sys.argv = argv0
    with open(spec_path + ".log.json", "w", encoding="utf-8") as f:
        json.dump({"ok": ok_all, "running": False, "total_seconds": round(time.time() - t0, 1), "steps": log},
                  f, indent=1)
    print(f"[chain] done ok={ok_all} total {round(time.time() - t0, 1)} s", flush=True)
    if not ok_all:
        sys.exit(1)


main()
