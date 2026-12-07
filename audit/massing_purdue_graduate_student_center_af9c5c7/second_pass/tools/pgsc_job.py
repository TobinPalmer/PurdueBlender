"""PGSC job driver: chain dependent Blender steps in ONE run_blender job (AGENT_BRIEF section 4,
current load), e.g. build -> official sp_render set -> matched views.  Each stage runs one script
with its own argv (after "--") through runpy, so scripts with different argument styles can share
one Blender process.  Render stages reopen the saved blend themselves; nothing here saves.

  python audit/second_pass_rossen_next30/tools/run_blender.py --building <id> --
         --python <ABS>/pgsc_job.py -- --spec <ABS spec.json>

spec.json: {"stages": [{"name": "build", "script": "<ABS path>", "argv": [...], "fatal": true}, ...]}
A failing fatal stage stops the job; a failing non-fatal stage is logged and the job continues.
The job raises at the end if any stage failed (run_blender adds --python-exit-code 1).
"""
import json
import runpy
import sys
import time
import traceback


def main():
    i = sys.argv.index("--")
    base, mine = sys.argv[:i], sys.argv[i + 1:]
    with open(mine[mine.index("--spec") + 1], encoding="utf-8") as f:
        spec = json.load(f)
    failed = []
    for st in spec["stages"]:
        t0 = time.time()
        sys.argv = base + ["--"] + [str(x) for x in st.get("argv", [])]
        print("PGSC_STAGE_START", st["name"], json.dumps(sys.argv[len(base):]), flush=True)
        ok = True
        try:
            runpy.run_path(st["script"], run_name="__main__")
        except SystemExit as e:
            ok = e.code in (None, 0)
            if not ok:
                traceback.print_exc()
        except Exception:
            ok = False
            traceback.print_exc()
        print("PGSC_STAGE_%s %s %.1fs" % ("OK" if ok else "FAIL", st["name"], time.time() - t0), flush=True)
        if not ok:
            failed.append(st["name"])
            if st.get("fatal", True):
                break
    sys.argv = base + ["--"] + mine
    if failed:
        raise RuntimeError("PGSC_JOB_FAILED stages: %s" % failed)
    print("PGSC_JOB_OK", flush=True)


main()
