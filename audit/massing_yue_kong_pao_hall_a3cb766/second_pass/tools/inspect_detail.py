"""Detailed inspection of the Yue-Kong Pao Hall asset (read-only; never saves).

run_blender.py --building massing_yue_kong_pao_hall_a3cb766 -- <asset.blend> --python <this> -- <out.json>
Writes per-object records (name, type, parent, world bbox, materials, vertex count) plus
collections, scenes, materials, libraries and images.
"""
import bpy, json, sys, hashlib
from collections import Counter
from mathutils import Vector

out = sys.argv[sys.argv.index('--') + 1:][0]
path = bpy.data.filepath
info = {
    'asset': path,
    'sha256': hashlib.sha256(open(path, 'rb').read()).hexdigest(),
    'blender': bpy.app.version_string,
    'scenes': [(s.name, s.collection.name, [c.name for c in s.collection.children]) for s in bpy.data.scenes],
    'collections': {c.name: {'objects': len(c.objects), 'all_objects': len(c.all_objects),
                             'children': [x.name for x in c.children]} for c in bpy.data.collections},
    'libraries': [l.filepath for l in bpy.data.libraries],
    'images': [(i.name, i.filepath, i.source, i.packed_file is not None) for i in bpy.data.images],
    'materials': {},
    'objects': [],
}
for m in bpy.data.materials:
    nodes = [n.bl_idname for n in m.node_tree.nodes] if m.use_nodes and m.node_tree else []
    col = None
    if m.use_nodes and m.node_tree:
        for n in m.node_tree.nodes:
            if n.bl_idname == 'ShaderNodeBsdfPrincipled':
                col = [round(v, 3) for v in n.inputs['Base Color'].default_value]
    info['materials'][m.name] = {'users': m.users, 'nodes': sorted(set(nodes)), 'base_color': col}
dg = bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    rec = {'name': o.name, 'type': o.type, 'parent': o.parent.name if o.parent else None,
           'collections': [c.name for c in o.users_collection],
           'loc': [round(v, 3) for v in o.matrix_world.translation],
           'hide_render': o.hide_render, 'hide_viewport': o.hide_viewport}
    if o.type in {'MESH', 'CURVE', 'FONT'}:
        oe = o.evaluated_get(dg)
        pts = [oe.matrix_world @ Vector(c) for c in oe.bound_box]
        rec['bb_min'] = [round(min(p[i] for p in pts), 3) for i in range(3)]
        rec['bb_max'] = [round(max(p[i] for p in pts), 3) for i in range(3)]
    if o.type == 'MESH':
        rec['verts'] = len(o.data.vertices)
        rec['faces'] = len(o.data.polygons)
        rec['mesh'] = o.data.name
        rec['mats'] = [m.name if m else None for m in o.data.materials]
        rec['mods'] = [md.type for md in o.modifiers]
    info['objects'].append(rec)
info['object_count'] = len(bpy.data.objects)
info['type_counts'] = dict(Counter(o.type for o in bpy.data.objects))
info['total_verts'] = sum(len(o.data.vertices) for o in bpy.data.objects if o.type == 'MESH')
json.dump(info, open(out, 'w', encoding='utf-8'), indent=1)
print('INSPECT_DONE', info['object_count'], info['type_counts'], info['total_verts'])
print('SCENES', info['scenes'])
print('COLLECTIONS', {k: v['all_objects'] for k, v in info['collections'].items()})
print('LIBS', info['libraries'], 'IMAGES', info['images'])
