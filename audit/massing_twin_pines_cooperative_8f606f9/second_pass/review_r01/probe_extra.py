import bpy,json
from mathutils import Vector
col=bpy.data.collections['Asset_massing_twin_pines_cooperative_8f606f9']; out=[]
for o in col.all_objects:
 if o.type=='MESH':
  v=min((o.matrix_world @ p.co).z for p in o.data.vertices) if o.data.vertices else 999
  if v<0: out.append([o.name,v])
print('BELOW_GRADE',json.dumps(out))
print('LIBRARIES',[(l.name,l.filepath) for l in bpy.data.libraries]);print('IMAGES',[(i.name,i.filepath,bool(i.packed_file)) for i in bpy.data.images if i.source=='FILE']);print('FONT_FILES',[(f.name,f.filepath) for f in bpy.data.fonts if f.filepath and f.filepath!='<builtin>'])
