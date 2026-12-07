"""Read-only dry run of the MTHW second-pass builder: builds in memory, NEVER saves the asset.

Purpose: catch builder errors in the express lane before the queued main-queue build step runs.
Usage: run_blender.py --building massing_matthews_hall_mthw_9326885 -- --python <abs>/mthw_build_diag.py -- <abs out.json>
"""
import importlib.util
import json
import os
import sys
import time

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
SRC = os.path.join(REPO, 'modular', 'buildings', 'second_pass', 'build_massing_matthews_hall_mthw_9326885_second_pass.py')
out = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else None

spec = importlib.util.spec_from_file_location('mthw_builder_diag', SRC)
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)
B.K.Asset.save = lambda self: print('DIAG save skipped (read-only dry run)', flush=True)

t0 = time.time()
sys.argv = ['blender', '--']
B.main()
el = time.time() - t0
col = bpy.data.collections['Asset_' + B.BID]
rows = []
for o in sorted(col.all_objects, key=lambda o: o.name):
    r = dict(name=o.name, type=o.type, parent=o.parent.name if o.parent else None)
    if o.type == 'MESH':
        r.update(verts=len(o.data.vertices), faces=len(o.data.polygons),
                 mats=[m.name for m in o.data.materials if m])
    rows.append(r)
res = dict(elapsed_s=round(el, 1), objects=rows, saved=False)
print('DIAG elapsed %.1f s, %d objects' % (el, len(rows)), flush=True)
for r in rows:
    print('DIAG', r['name'], r.get('faces'), r.get('mats'), flush=True)
if out:
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(res, f, indent=1)
