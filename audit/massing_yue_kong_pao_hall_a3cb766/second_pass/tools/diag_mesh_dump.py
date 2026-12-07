"""diag_mesh_dump.py - dump the asset's evaluated triangles (world space) and material colours to an .npz (read-only).

Used by flat_view.py to draw quick flat-shaded matched views without a Blender render (express lane):
  $env:YKP_DUMP_OUT = '<ABS out.npz>'
  python audit/second_pass_rossen_next30/tools/run_blender.py --building <id> --quick -- \
      --python <ABS builder.py> --python <ABS this file> -- <ABS base.blend>      (builder dry run, nothing saved)
  (or: ... -- <ABS asset.blend> --python <ABS this file>)
npz keys: tri (n, 3, 3) float32 campus-local metres; mat (n,) int32; obj (n,) int32; mat_names; mat_cols (k, 3)
linear RGB (Principled Base Color, or the first upstream colour input when it is linked); mat_alpha; obj_names.
"""
import os

import bpy
import numpy as np

COL = 'Asset_massing_yue_kong_pao_hall_a3cb766'
out = os.environ['YKP_DUMP_OUT']


def upstream_colour(sock, depth=0):
    """First colour default found walking upstream from a linked socket (brick Color1, ramp stop, RGB node)."""
    if depth > 6 or not sock.is_linked:
        return None
    node = sock.links[0].from_node
    if node.type == 'RGB':
        return tuple(node.outputs[0].default_value[:3])
    if node.type == 'VALTORGB':
        return tuple(node.color_ramp.elements[-1].color[:3])
    for inp in node.inputs:
        if inp.type == 'RGBA':
            if inp.is_linked:
                c = upstream_colour(inp, depth + 1)
                if c:
                    return c
            else:
                return tuple(inp.default_value[:3])
    return None


def mat_info(m):
    if m is None:
        return (0.6, 0.6, 0.6), 1.0
    nt = getattr(m, 'node_tree', None)
    if nt is not None:
        p = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if p is not None:
            bc = p.inputs['Base Color']
            col = upstream_colour(bc) if bc.is_linked else tuple(bc.default_value[:3])
            alpha = p.inputs['Alpha'].default_value if not p.inputs['Alpha'].is_linked else 1.0
            if col:
                return col, float(alpha)
    return tuple(m.diffuse_color[:3]), float(m.diffuse_color[3])


col = bpy.data.collections[COL]
dg = bpy.context.evaluated_depsgraph_get()
tris, mats, objs = [], [], []
mat_names, mat_cols, mat_alpha, obj_names = [], [], [], []
mat_index = {}
for ob in sorted(col.all_objects, key=lambda o: o.name):
    if ob.type != 'MESH':
        continue
    oe = ob.evaluated_get(dg)
    me = oe.to_mesh()
    me.calc_loop_triangles()
    nv, nt = len(me.vertices), len(me.loop_triangles)
    if nt == 0:
        oe.to_mesh_clear()
        continue
    co = np.empty(nv * 3, np.float64)
    me.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    M = np.array(ob.matrix_world)
    co = co @ M[:3, :3].T + M[:3, 3]
    vi = np.empty(nt * 3, np.int64)
    me.loop_triangles.foreach_get('vertices', vi)
    mi = np.empty(nt, np.int64)
    me.loop_triangles.foreach_get('material_index', mi)
    slots = [s.material for s in ob.material_slots] or [None]
    gidx = []
    for m in slots:
        key = m.name if m else '<none>'
        if key not in mat_index:
            mat_index[key] = len(mat_names)
            c, a = mat_info(m)
            mat_names.append(key)
            mat_cols.append(c)
            mat_alpha.append(a)
        gidx.append(mat_index[key])
    gidx = np.array(gidx)
    tris.append(co[vi.reshape(-1, 3)].astype(np.float32))
    mats.append(gidx[np.clip(mi, 0, len(gidx) - 1)])
    objs.append(np.full(nt, len(obj_names)))
    obj_names.append(ob.name)
    oe.to_mesh_clear()

tri = np.concatenate(tris)
np.savez_compressed(out, tri=tri, mat=np.concatenate(mats).astype(np.int32), obj=np.concatenate(objs).astype(np.int32),
                    mat_names=np.array(mat_names), mat_cols=np.array(mat_cols, np.float32),
                    mat_alpha=np.array(mat_alpha, np.float32), obj_names=np.array(obj_names))
lo, hi = tri.reshape(-1, 3).min(0), tri.reshape(-1, 3).max(0)
print('MESH_DUMP', out, 'objects', len(obj_names), 'triangles', len(tri), 'materials', len(mat_names),
      'bounds', [round(float(a), 3) for a in lo], [round(float(a), 3) for a in hi])
