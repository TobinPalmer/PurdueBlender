"""Run several Blender scripts one after another in one Blender session (brief section 4:
chain dependent steps in one main-lane job).  Each script gets its own argument list.
Usage (through run_blender):
    --python iter_driver.py -- <script1> <args1...> :: <script2> <args2...> [:: ...]
Every script runs as __main__ with sys.argv = ['blender', '--', <its args>].  A script that
raises (or exits non-zero) stops the chain with that error.
"""
import runpy
import sys

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
steps = [[]]
for a in argv:
    if a == "::":
        steps.append([])
    else:
        steps[-1].append(a)
steps = [s for s in steps if s]
if not steps:
    raise SystemExit("iter_driver: no scripts given")
for i, s in enumerate(steps):
    script, rest = s[0], s[1:]
    print("ITER_DRIVER step %d/%d: %s %s" % (i + 1, len(steps), script, " ".join(rest)), flush=True)
    sys.argv = ["blender", "--"] + rest
    try:
        runpy.run_path(script, run_name="__main__")
    except SystemExit as ex:
        if ex.code not in (None, 0):
            raise
    print("ITER_DRIVER step %d done" % (i + 1), flush=True)
print("ITER_DRIVER ALL DONE", flush=True)
