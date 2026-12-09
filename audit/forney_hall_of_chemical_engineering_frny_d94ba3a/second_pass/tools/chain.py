"""Forney Hall (FRNY): run several Blender Python scripts in ONE Blender session (one run_blender slot).

Same pattern as the batch's other chain.py tools (e.g. audit/hovde_hall/second_pass/tools/chain.py):

  python audit/second_pass_rossen_next30/tools/run_blender.py --building <id> --timeout 18000 -- \
      <input.blend> --python <wc>/audit/<id>/second_pass/tools/chain.py -- <spec.json>

spec.json: {"continue_on_error": false,
            "steps": [{"name": "...", "script": "<abs .py>", "args": ["..."], "reopen": "<abs .blend, optional>"}]}
For each step: optionally open `reopen` from disk (wm.open_mainfile, load_ui=False), set
sys.argv = [blender, "--"] + args and run the script with runpy as __main__ (each script parses the
arguments after "--" exactly as with `blender -b <file> --python <script> -- <args>`).
A step that raises or exits non-zero stops the chain unless continue_on_error is true.
Writes <spec.json>.log.json after every step (status, seconds, open file) and exits 1 if any step failed.
Pipeline use: pipeline.py chain --rev rNN (build -> reopen + fresh_open_check -> sp_render -> render_extra).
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
    print("[chain] step %d %s: start %s" % (i, name, time.strftime("%Y-%m-%dT%H:%M:%S")), flush=True)
    try:
        if st.get("reopen"):
            bpy.ops.wm.open_mainfile(filepath=st["reopen"], load_ui=False)
        sys.argv = [bpy.app.binary_path, "--"] + rec["args"]
        runpy.run_path(st["script"], run_name="__main__")
        rec["status"] = "ok"
    except SystemExit as e:
        code = 0 if e.code is None else (e.code if isinstance(e.code, int) else 1)
        rec["status"] = "ok" if code == 0 else "exit %s" % code
    except Exception:
        rec["status"] = "error"
        rec["traceback"] = traceback.format_exc()
        print(rec["traceback"], flush=True)
    rec["seconds"] = round(time.time() - t0, 1)
    rec["open_file_after"] = bpy.data.filepath
    print("[chain] step %d %s: %s in %.1f s" % (i, name, rec["status"], rec["seconds"]), flush=True)
    return rec


def write_log(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1)
    os.replace(tmp, path)


def main():
    argv0 = list(sys.argv)
    spec_path = argv0[argv0.index("--") + 1]
    with open(spec_path, encoding="utf-8") as f:
        spec = json.load(f)
    log, ok_all, t0 = [], True, time.time()
    for i, st in enumerate(spec["steps"]):
        rec = run_step(i, st)
        log.append(rec)
        if rec["status"] != "ok":
            ok_all = False
        write_log(spec_path + ".log.json", {"ok": ok_all, "running": True, "steps": log})
        if rec["status"] != "ok" and not spec.get("continue_on_error"):
            break
    sys.argv = argv0
    write_log(spec_path + ".log.json", {"ok": ok_all, "running": False, "total_seconds": round(time.time() - t0, 1),
                                        "steps": log})
    print("[chain] done ok=%s total %.1f s" % (ok_all, time.time() - t0), flush=True)
    if not ok_all:
        sys.exit(1)


main()
