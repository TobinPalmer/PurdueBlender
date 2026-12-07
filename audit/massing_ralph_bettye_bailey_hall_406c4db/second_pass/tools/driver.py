# Run several Blender python steps in ONE Blender session (saves Blender-slot queue waits).
# Usage (via run_blender): -- <first.blend> --python driver.py -- <spec.json>
# spec = {"steps": [{"script": "<abs path>", "argv": [...], "open": "<abs .blend to open first, optional>"}]}
# Each step runs with sys.argv = [argv0, '--', *argv] via runpy (run_name='__main__').
# A step with "open" reloads that file from disk first, so steps never see each other's unsaved changes.
# Any exception propagates (run_blender adds --python-exit-code 1): fail closed.
import bpy, sys, json, runpy, time

spec = json.load(open(sys.argv[sys.argv.index('--') + 1], encoding='utf-8'))
argv0 = sys.argv[0]
for i, st in enumerate(spec['steps']):
    t0 = time.time()
    if st.get('open'):
        bpy.ops.wm.open_mainfile(filepath=st['open'])
    sys.argv = [argv0, '--'] + [str(a) for a in st.get('argv', [])]
    print('DRIVER_STEP %d START %s' % (i, st['script']), flush=True)
    runpy.run_path(st['script'], run_name='__main__')
    print('DRIVER_STEP %d DONE %.1fs' % (i, time.time() - t0), flush=True)
print('DRIVER_ALL_DONE', flush=True)
