"""Run several Blender scripts in ONE Blender session (one run_blender slot instead of many).

blender -b --python pipeline.py -- JOB.json
JOB.json: {"steps": [{"name": "build", "open": "<abs .blend or null>", "script": "<abs .py>",
                      "argv": ["..."], "stop_on_fail": true}, ...]}
For each step: optionally open the .blend fresh (never saved by this wrapper), set sys.argv to
[blender, '--', *argv] and run the script as __main__. Prints PIPE_STEP lines and PIPE_DONE.
"""
import bpy, sys, json, runpy, time, traceback

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
job = json.load(open(argv[0]))
orig = list(sys.argv)
ok_all = True
for st in job['steps']:
    t0 = time.time()
    try:
        if st.get('open'):
            bpy.ops.wm.open_mainfile(filepath=st['open'])
        sys.argv = [orig[0], '--'] + [str(x) for x in st.get('argv', [])]
        runpy.run_path(st['script'], run_name='__main__')
        print('PIPE_STEP %s OK %.0fs' % (st['name'], time.time() - t0), flush=True)
    except SystemExit as e:
        code = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
        tag = 'OK' if code == 0 else 'FAIL exit %s' % code
        print('PIPE_STEP %s %s %.0fs' % (st['name'], tag, time.time() - t0), flush=True)
        if code != 0:
            ok_all = False
            if st.get('stop_on_fail'):
                break
    except BaseException:
        traceback.print_exc()
        print('PIPE_STEP %s FAIL %.0fs' % (st['name'], time.time() - t0), flush=True)
        ok_all = False
        if st.get('stop_on_fail'):
            break
sys.argv = orig
print('PIPE_DONE', 'ALL_OK' if ok_all else 'SOME_FAILED', flush=True)
