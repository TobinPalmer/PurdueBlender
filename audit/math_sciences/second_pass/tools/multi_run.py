# Multi-step runner for math_sciences: ONE Blender process (one run_blender.py slot) runs several read-only scripts
# in sequence, to cut slot waits on the shared machine. Never saves the asset.
# Usage (via run_blender.py): -- <asset.blend> --python multi_run.py -- <ABS spec.json>
# spec.json: {"asset": "<abs .blend>", "steps": [{"name": str, "script": "<abs .py>", "argv": [..], "reopen": bool,
#             "required": bool}]}   (a failed required step, e.g. the builder, prints MULTI_ABORT and stops the run)
# The first step should be the fresh-open check (reopen false): it sees the file exactly as Blender opened it.
# Later steps set reopen true so each starts from a clean load of the saved asset.
# Each step runs with sys.argv = <blender argv up to "--"> + ["--"] + argv, via runpy (run_name "__main__").
import sys, json, runpy, traceback, time
import bpy

i = sys.argv.index("--")
spec = json.load(open(sys.argv[i + 1], encoding="utf-8"))
base = sys.argv[:i]
ok_all = True
for st in spec["steps"]:
    t0 = time.time()
    status = "OK"
    try:
        if st.get("reopen"):
            bpy.ops.wm.open_mainfile(filepath=spec["asset"])
        sys.argv = base + ["--"] + [str(x) for x in st.get("argv", [])]
        runpy.run_path(st["script"], run_name="__main__")
    except SystemExit as e:
        if e.code not in (None, 0):
            status = "EXIT_%s" % e.code
    except Exception:
        traceback.print_exc()
        status = "FAIL"
    if status != "OK":
        ok_all = False
    print("MULTI_STEP %s %s %.0fs" % (st["name"], status, time.time() - t0), flush=True)
    if status != "OK" and st.get("required"):
        print("MULTI_ABORT %s" % st["name"], flush=True)
        break
sys.argv = base + ["--", sys.argv[-1]]
print("MULTI_DONE %s" % ("ALL_OK" if ok_all else "SOME_FAILED"), flush=True)
