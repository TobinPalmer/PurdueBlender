"""Dump every object of Asset_potter_engineering: world bbox, materials, evidence tag, vert count.
Usage (run_blender): -- <asset.blend> --python dump_objects.py -- <out.json>
Read-only: never saves the .blend."""
import bpy, sys, json
from mathutils import Vector

out = sys.argv[sys.argv.index('--') + 1:][0]
col = bpy.data.collections.get('Asset_potter_engineering')
dg = bpy.context.evaluated_depsgraph_get()


def walk(c):
    for o in c.objects:
        yield o
    for ch in c.children:
        yield from walk(ch)


rows = []
seen = set()
for o in walk(col):
    if o.name in seen:
        continue
    seen.add(o.name)
    r = {'name': o.name, 'type': o.type, 'parent': o.parent.name if o.parent else None,
         'evidence': o.get('rossen_sp_evidence') or o.get('evidence'),
         'collections': [c.name for c in o.users_collection]}
    if o.type == 'MESH':
        oe = o.evaluated_get(dg)
        pts = [oe.matrix_world @ Vector(c) for c in oe.bound_box]
        r['min'] = [round(min(p[i] for p in pts), 3) for i in range(3)]
        r['max'] = [round(max(p[i] for p in pts), 3) for i in range(3)]
        r['verts'] = len(o.data.vertices)
        r['faces'] = len(o.data.polygons)
        r['mesh'] = o.data.name
        r['materials'] = [m.name if m else None for m in o.data.materials]
    rows.append(r)
mats = {}
for m in bpy.data.materials:
    if not m.use_nodes:
        continue
    bsdf = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf:
        mats[m.name] = [round(v, 3) for v in bsdf.inputs['Base Color'].default_value]
json.dump({'objects': rows, 'material_base_colors': mats}, open(out, 'w'), indent=1)
print('dumped', len(rows))
