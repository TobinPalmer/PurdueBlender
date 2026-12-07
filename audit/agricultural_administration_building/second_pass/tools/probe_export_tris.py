"""Express probe (read-only): world-space triangles of the AGAD asset collection -> .npz for numpy/PIL checks.

    run_blender.py --building agricultural_administration_building -- --python <abs this> -- <abs out.npz>
        [--builder <abs builder.py>]   build in memory with main(save=False) (default: the main builder)
        [--blend <abs file.blend>]     or export an existing file (baseline / cached revision)
Never saves anything.  Arrays: v_<object> (float32 Nx3 world), t_<object> (int32 Mx3), plus meta_json.
"""
import importlib.util
import json
import os
import sys
import time

import bpy
import numpy as np

BID = 'agricultural_administration_building'
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0]
t0 = time.time()
meta = {'out': OUT}
if '--blend' in argv:
    src = argv[argv.index('--blend') + 1]
    bpy.ops.wm.open_mainfile(filepath=src)
    meta['blend'] = src
else:
    src = argv[argv.index('--builder') + 1] if '--builder' in argv else os.path.join(
        REPO, 'modular', 'buildings', 'build_%s_second_pass.py' % BID)
    spec = importlib.util.spec_from_file_location('agad_builder_export', src)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.main(save=False)
    meta['builder'] = src
bpy.context.view_layer.update()
arrays = {}
objs = {}
for o in sorted(bpy.data.collections['Asset_' + BID].all_objects, key=lambda ob: ob.name):
    if o.type != 'MESH':
        continue
    me = o.data
    me.calc_loop_triangles()
    n = len(me.vertices)
    co = np.empty(n * 3)
    me.vertices.foreach_get('co', co)
    M = np.array(o.matrix_world)
    cw = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    nt = len(me.loop_triangles)
    tri = np.empty(nt * 3, dtype=np.int32)
    me.loop_triangles.foreach_get('vertices', tri)
    arrays['v_' + o.name] = cw.astype(np.float32)
    arrays['t_' + o.name] = tri.reshape(-1, 3)
    objs[o.name] = {'verts': n, 'tris': nt, 'materials': [m.name for m in me.materials if m]}
meta['objects'] = objs
meta['seconds'] = round(time.time() - t0, 1)
arrays['meta_json'] = np.array(json.dumps(meta))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
np.savez_compressed(OUT, **arrays)
print('PROBE_EXPORT objects=%d tris=%d -> %s' % (len(objs), sum(v['tris'] for v in objs.values()), OUT))
