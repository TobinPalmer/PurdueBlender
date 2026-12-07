"""Detailed inspection of the BALY asset (read-only; never saves).

run_blender.py --building massing_ralph_bettye_bailey_hall_406c4db -- <asset.blend> --python <this> -- <out.json>
"""
import bpy, json, sys, hashlib, os
from collections import Counter, defaultdict
from mathutils import Vector

out = sys.argv[sys.argv.index('--') + 1:][0]
CID = 'Asset_massing_ralph_bettye_bailey_hall_406c4db'
p = bpy.data.filepath
res = {'asset': p, 'sha256': hashlib.sha256(open(p, 'rb').read()).hexdigest(), 'size': os.path.getsize(p),
       'blender': bpy.app.version_string,
       'scenes': [s.name for s in bpy.data.scenes],
       'collections': [(c.name, len(c.all_objects), [ch.name for ch in c.children]) for c in bpy.data.collections],
       'libraries': [l.filepath for l in bpy.data.libraries],
       'images': [{'name': i.name, 'filepath': i.filepath, 'source': i.source, 'packed': i.packed_file is not None,
                   'users': i.users, 'size': list(i.size)} for i in bpy.data.images],
       'render_filepath': {s.name: s.render.filepath for s in bpy.data.scenes},
       'worlds': [w.name for w in bpy.data.worlds],
       'materials': [], 'objects': []}
for m in bpy.data.materials:
    imgs = []
    if m.node_tree:
        for n in m.node_tree.nodes:
            if n.type == 'TEX_IMAGE':
                imgs.append(n.image.name if n.image else None)
    res['materials'].append({'name': m.name, 'users': m.users, 'image_nodes': imgs})
col = bpy.data.collections.get(CID)
objs = list(col.all_objects) if col else list(bpy.data.objects)
dg = bpy.context.evaluated_depsgraph_get()
for o in objs:
    d = {'name': o.name, 'type': o.type, 'parent': o.parent.name if o.parent else None,
         'matrix_identity': o.matrix_world == o.matrix_world.Identity(4),
         'location': list(o.location), 'props': {k: str(o[k])[:200] for k in o.keys()}}
    if o.type == 'MESH':
        me = o.data
        d['mesh'] = me.name
        d['verts'] = len(me.vertices); d['faces'] = len(me.polygons)
        d['materials'] = [m.name if m else None for m in me.materials]
        cnt = Counter(pl.material_index for pl in me.polygons)
        zr = defaultdict(lambda: [1e9, -1e9])
        xr = defaultdict(lambda: [1e9, -1e9]); yr = defaultdict(lambda: [1e9, -1e9])
        for pl in me.polygons:
            for vi in pl.vertices:
                c = o.matrix_world @ me.vertices[vi].co
                r = zr[pl.material_index]; r[0] = min(r[0], c.z); r[1] = max(r[1], c.z)
                r = xr[pl.material_index]; r[0] = min(r[0], c.x); r[1] = max(r[1], c.x)
                r = yr[pl.material_index]; r[0] = min(r[0], c.y); r[1] = max(r[1], c.y)
        d['faces_per_material'] = {(me.materials[k].name if k < len(me.materials) and me.materials[k] else str(k)): v for k, v in cnt.items()}
        d['z_range_per_material'] = {(me.materials[k].name if k < len(me.materials) and me.materials[k] else str(k)): [round(v[0], 3), round(v[1], 3)] for k, v in zr.items()}
        d['x_range_per_material'] = {(me.materials[k].name if k < len(me.materials) and me.materials[k] else str(k)): [round(v[0], 3), round(v[1], 3)] for k, v in xr.items()}
        d['y_range_per_material'] = {(me.materials[k].name if k < len(me.materials) and me.materials[k] else str(k)): [round(v[0], 3), round(v[1], 3)] for k, v in yr.items()}
        d['uv_layers'] = [u.name for u in me.uv_layers]
    oe = o.evaluated_get(dg)
    pts = [oe.matrix_world @ Vector(c) for c in oe.bound_box]
    d['bounds'] = [[round(min(q[i] for q in pts), 3), round(max(q[i] for q in pts), 3)] for i in range(3)]
    res['objects'].append(d)
json.dump(res, open(out, 'w'), indent=1)
print(json.dumps({k: res[k] for k in ('sha256', 'size', 'scenes', 'libraries', 'images', 'render_filepath')}, indent=1))
print('objects', len(res['objects']))
