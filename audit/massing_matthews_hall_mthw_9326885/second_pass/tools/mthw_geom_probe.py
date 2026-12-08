"""Read-only geometry probe of the MTHW second-pass builder (express lane).

Builds the asset in memory exactly like mthw_build_diag.py (Asset.save is patched out, so the .blend is NEVER
written), then exports world-space triangles, a material index per triangle, material names and viewport colours
(linear diffuse_color) to an .npz. Nothing is rendered in Blender; tools/geom_preview.py draws a flat-shaded
painter's-algorithm preview from the .npz with numpy + PIL, outside Blender.

Usage: run_blender.py --building massing_matthews_hall_mthw_9326885 -- --python <abs>/mthw_geom_probe.py -- <abs out.npz>
"""
import importlib.util
import os
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
SRC = os.path.join(REPO, 'modular', 'buildings', 'second_pass', 'build_massing_matthews_hall_mthw_9326885_second_pass.py')
out = sys.argv[sys.argv.index('--') + 1]

spec = importlib.util.spec_from_file_location('mthw_builder_probe', SRC)
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)
B.K.Asset.save = lambda self: print('PROBE save skipped (read-only dry run)', flush=True)
sys.argv = ['blender', '--']
B.main()

col = bpy.data.collections['Asset_' + B.BID]
dg = bpy.context.evaluated_depsgraph_get()
names, cols, index = [], [], {}


def mat_id(m):
    key = m.name if m else '<none>'
    if key not in index:
        index[key] = len(names)
        names.append(key)
        cols.append(tuple(m.diffuse_color[:3]) if m else (0.8, 0.0, 0.8))
    return index[key]


Vs, Ts, Ms, Os, onames = [], [], [], [], []
off = 0
for o in sorted(col.all_objects, key=lambda o: o.name):
    if o.type != 'MESH':
        continue
    oe = o.evaluated_get(dg)
    me = oe.to_mesh()
    me.calc_loop_triangles()
    n, nt = len(me.vertices), len(me.loop_triangles)
    if n == 0 or nt == 0:
        oe.to_mesh_clear()
        continue
    co = np.empty(n * 3, dtype=np.float64)
    me.vertices.foreach_get('co', co)
    mw = np.array(o.matrix_world)
    co = co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
    tv = np.empty(nt * 3, dtype=np.int32)
    me.loop_triangles.foreach_get('vertices', tv)
    tm = np.empty(nt, dtype=np.int32)
    me.loop_triangles.foreach_get('material_index', tm)
    slots = [mat_id(s.material) for s in o.material_slots] or [mat_id(None)]
    Vs.append(co.astype(np.float32))
    Ts.append(tv.reshape(-1, 3) + off)
    Ms.append(np.array(slots, dtype=np.int32)[np.clip(tm, 0, len(slots) - 1)])
    Os.append(np.full(nt, len(onames), dtype=np.int32))
    onames.append(o.name)
    off += n
    oe.to_mesh_clear()

np.savez_compressed(out, V=np.concatenate(Vs), T=np.concatenate(Ts), M=np.concatenate(Ms), O=np.concatenate(Os),
                    names=np.array(names), cols=np.array(cols, dtype=np.float32), onames=np.array(onames))
print('PROBE wrote %s: %d verts, %d tris, %d materials, %d objects'
      % (out, off, sum(len(t) for t in Ts), len(names), len(onames)), flush=True)
