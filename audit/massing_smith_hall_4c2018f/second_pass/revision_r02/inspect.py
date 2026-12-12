import bpy,json,hashlib,os
from mathutils import Vector
c=bpy.data.collections['Asset_massing_smith_hall_4c2018f'];objs=[o for o in c.objects if o.type=='MESH'];bounds=[o.matrix_world @ Vector(v) for o in objs for v in o.bound_box];p=bpy.data.filepath
print('VERIFY_JSON='+json.dumps({'asset':p,'sha256':hashlib.sha256(open(p,'rb').read()).hexdigest(),'collection':c.name,'objects':len(c.objects),'mesh_objects':len(objs),'bounds_min':[min(v[i] for v in bounds) for i in range(3)],'bounds_max':[max(v[i] for v in bounds) for i in range(3)],'root':c.objects.get('AssetRoot') is not None,'external_images':[i.filepath for i in bpy.data.images if i.source=='FILE' and not i.packed_file]},indent=2))
