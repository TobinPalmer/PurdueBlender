"""Fresh-open check of the saved asset.  blender -b <asset.blend> --python validate_reopen.py -- <out.json>"""
import bpy, sys, json, os
out = sys.argv[sys.argv.index('--') + 1]
coll = bpy.data.collections.get('Asset_mechanical_engineering')
root = bpy.data.objects.get('AssetRoot_mechanical_engineering')
objs = list(coll.all_objects) if coll else []
abs_paths = [i.filepath for i in bpy.data.images if i.filepath and not i.packed_file and os.path.isabs(bpy.path.abspath(i.filepath))]
libs = [l.filepath for l in bpy.data.libraries]
mn = [min(v[k] for o in objs if o.type == 'MESH' for v in [o.matrix_world @ c.co for c in o.data.vertices]) for k in range(3)]
mx = [max(v[k] for o in objs if o.type == 'MESH' for v in [o.matrix_world @ c.co for c in o.data.vertices]) for k in range(3)]
res = dict(file=os.path.basename(bpy.data.filepath), collection_present=coll is not None, root_present=root is not None,
           root_location=list(root.location) if root else None, objects=len(objs),
           objects_unparented=[o.name for o in objs if o is not root and o.parent is not root],
           mesh_faces=sum(len(o.data.polygons) for o in objs if o.type == 'MESH'),
           materials=sorted({s.material.name for o in objs for s in o.material_slots if s.material}),
           absolute_external_paths=abs_paths, linked_libraries=libs, local_bounds_m=[mn, mx],
           other_collections={c.name: len(c.objects) for c in bpy.data.collections if c is not coll})
res['pass'] = bool(res['collection_present'] and res['root_present'] and res['root_location'] == [0.0, 0.0, 0.0]
                   and not res['objects_unparented'] and not abs_paths and not libs)
json.dump(res, open(out, 'w'), indent=1)
print('VALIDATE', res['pass'], res['objects'], res['mesh_faces'])
