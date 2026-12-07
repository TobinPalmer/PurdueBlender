"""List objects in Asset_peirce_hall whose evaluated world bbox dips below grade (z < -0.01).

Usage (via run_blender.py):  <asset.blend> --python below_grade_query.py -- <out.json>
Read-only: never saves the asset.
"""
import sys, json
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
out = argv[0]
col = bpy.data.collections.get('Asset_peirce_hall')
dg = bpy.context.evaluated_depsgraph_get()
rows = []
for o in col.all_objects:
    if o.type not in {'MESH', 'CURVE', 'FONT'}:
        continue
    oe = o.evaluated_get(dg)
    ws = [oe.matrix_world @ Vector(c) for c in oe.bound_box]
    mnz = min(w.z for w in ws)
    if mnz < -0.01:
        rows.append({
            'name': o.name, 'type': o.type,
            'collections': [c.name for c in o.users_collection],
            'parent': o.parent.name if o.parent else None,
            'hide_render': o.hide_render, 'hide_viewport': o.hide_viewport,
            'min': [min(w.x for w in ws), min(w.y for w in ws), mnz],
            'max': [max(w.x for w in ws), max(w.y for w in ws), max(w.z for w in ws)],
            'materials': [s.material.name if s.material else None for s in o.material_slots],
        })
rows.sort(key=lambda r: r['min'][2])
json.dump({'asset': bpy.data.filepath, 'count': len(rows), 'objects': rows}, open(out, 'w'), indent=1)
print('BELOW_GRADE', len(rows))
for r in rows[:40]:
    print(r['name'], r['collections'], r['hide_render'], [round(v, 3) for v in r['min']], [round(v, 3) for v in r['max']])
