import bpy, json, os
from mathutils import Vector
id='massing_university_book_store_717bf2c'
c=bpy.data.collections.get('Asset_'+id)
assert c, 'export collection missing'
mesh=[o for o in c.all_objects if o.type=='MESH']
zs=[(o.matrix_world @ Vector(v)).z for o in mesh for v in o.bound_box]
print('VERIFY',json.dumps({'collection':c.name,'objects':len(list(c.all_objects)),'mesh_objects':len(mesh),'min_z':min(zs),'max_z':max(zs),'external_images':[i.filepath for i in bpy.data.images if i.source=='FILE' and not i.packed_file]}))

for o in mesh:
 z=min((o.matrix_world @ Vector(v)).z for v in o.bound_box)
 if z < -0.001: print('BELOW',o.name,z)
