import bpy, json, os, hashlib
p=bpy.data.filepath
id='massing_the_moosehead_lounge_f81529e'
c=bpy.data.collections.get('Asset_'+id)
assert c is not None
bounds=[(o.matrix_world @ v.co).z for o in c.all_objects if o.type=='MESH' for v in o.data.vertices]
assert bounds and min(bounds)>=-0.001
assert not bpy.data.images or all(not i.filepath or i.packed_file or i.filepath.startswith('//') for i in bpy.data.images)
print('VERIFY',json.dumps({'file':p,'sha256':hashlib.sha256(open(p,'rb').read()).hexdigest(),'collection':c.name,'objects':len(c.all_objects),'min_z':min(bounds),'max_z':max(bounds)}))
