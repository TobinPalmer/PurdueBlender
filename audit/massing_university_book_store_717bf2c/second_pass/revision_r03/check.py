import bpy, json, os, hashlib
from mathutils import Vector
c=bpy.data.collections['Asset_massing_university_book_store_717bf2c']; dg=bpy.context.evaluated_depsgraph_get(); lo=1e20; offender=''; n=0
for ob in c.all_objects:
 if ob.type!='MESH': continue
 ev=ob.evaluated_get(dg); mesh=ev.to_mesh()
 for v in mesh.vertices:
  z=(ev.matrix_world @ v.co).z
  if z<lo: lo=z; offender=ob.name
  n+=1
 ev.to_mesh_clear()
with open(bpy.data.filepath,'rb') as f: h=hashlib.file_digest(f,'sha256').hexdigest()
r={'sha256':h,'blender':bpy.app.version_string,'collection':c.name,'objects':len(c.all_objects),'evaluated_vertices':n,'evaluated_min_z':lo,'min_z_object':offender,'unpacked_images':[i.filepath for i in bpy.data.images if i.source=='FILE' and not i.packed_file],'unpacked_fonts':[f.filepath for f in bpy.data.fonts if f.filepath and not f.packed_file and f.filepath!='<builtin>']}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'check.json'),'w') as f: json.dump(r,f,indent=2)
print(r)
