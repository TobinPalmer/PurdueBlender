import bpy,json,hashlib
from mathutils import Vector
from pathlib import Path
out=Path('/tmp/stewart_r06/audit/stewart_center/second_pass/review_r06')
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='0cf83733d9967f7b9e1a31aa07c1c46c62153898bb365fd29784026485b7594d'
s=bpy.context.scene; c=bpy.data.collections['Asset_stewart_center']; o=c.objects['STW6_Fowler_ceiling_diffusers']; m=o.data
coincident=0
for p in m.polygons:
 v=[m.vertices[i].co for i in p.vertices]
 if any((v[i]-v[(i+1)%len(v)]).length<1e-6 for i in range(len(v))): coincident+=1
o.hide_set(True);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get(); hits=[]
for x,y in [(-47.6,-43.8),(-47.6,-37.2),(-54.9,-43.8),(-54.9,-37.2),(-61,-43.8),(-61,-37.2)]:
 ok,loc,n,idx,obj,matrix=s.ray_cast(dg,Vector((x,y,8.45)),Vector((0,0,1)),distance=2)
 hits.append({'center':[x,y],'hit':obj.name if ok else None,'z':round(loc.z,5) if ok else None})
(out/'geometry.json').write_text(json.dumps({'faces_with_coincident_adjacent_vertices':coincident,'zero_area_faces':sum(p.area<1e-9 for p in o.data.polygons),'rays_without_diffuser':hits},indent=2))
