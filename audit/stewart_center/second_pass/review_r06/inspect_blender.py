import bpy, hashlib, json, math
from pathlib import Path
from mathutils import Vector
out=Path('/tmp/stewart_r06/audit/stewart_center/second_pass/review_r06')
p=Path(bpy.data.filepath); sha=hashlib.sha256(p.read_bytes()).hexdigest()
assert sha=='0cf83733d9967f7b9e1a31aa07c1c46c62153898bb365fd29784026485b7594d'
c=bpy.data.collections['Asset_stewart_center']; root=c.objects['AssetRoot_stewart_center']; ob=c.objects['STW6_Fowler_ceiling_diffusers']; mesh=ob.data
s=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get(); pts=[]
for o in c.all_objects:
 if o.type=='MESH':
  e=o.evaluated_get(dg); pts.extend(e.matrix_world @ Vector(v) for v in e.bound_box)
centers=[(-47.6,-43.8),(-47.6,-37.2),(-54.9,-43.8),(-54.9,-37.2),(-61,-43.8),(-61,-37.2)]
rays=[]
for x,y in centers:
 for dx in (0,.2,.4,.52):
  ok,loc,n,idx,obj,m=s.ray_cast(dg,Vector((x+dx,y,7.8)),Vector((0,0,1)),distance=2)
  rays.append({'center':[x,y],'offset_x':dx,'hit':obj.name if ok else None,'z':round(loc.z,5) if ok else None})
info={'sha256':sha,'version':bpy.app.version_string,'scene':s.name,'collection_objects':len(c.all_objects),'root_matrix':[list(row) for row in root.matrix_world], 'bounds':[[min(v[i] for v in pts) for i in range(3)],[max(v[i] for v in pts) for i in range(3)]], 'libraries':[x.filepath for x in bpy.data.libraries], 'external_images':[x.filepath for x in bpy.data.images if x.filepath and not x.packed_file and x.source in {'FILE','MOVIE','SEQUENCE','TILED'}], 'materialless_meshes':[o.name for o in c.all_objects if o.type=='MESH' and len(o.data.materials)==0], 'diffuser':{'vertices':len(mesh.vertices),'faces':len(mesh.polygons),'zero_area_faces':sum(f.area<1e-9 for f in mesh.polygons),'min_face_area':min(f.area for f in mesh.polygons),'hide_render':ob.hide_render,'parent':ob.parent.name if ob.parent else None,'bounds':[[min((ob.matrix_world @ v.co)[i] for v in mesh.vertices) for i in range(3)],[max((ob.matrix_world @ v.co)[i] for v in mesh.vertices) for i in range(3)]], 'rays':rays}}
(out/'reopen.json').write_text(json.dumps(info,indent=2))
s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=True;s.render.resolution_x=1100;s.render.resolution_y=700;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX';s.view_settings.exposure=1.2
for x in (-48,-55,-61):
 d=bpy.data.lights.new('review','AREA');d.energy=350;d.shape='DISK';d.size=4;o=bpy.data.objects.new('review',d);s.collection.objects.link(o);o.location=(x,-40.5,8.1)
d=bpy.data.cameras.new('review');cam=bpy.data.objects.new('review',d);s.collection.objects.link(cam);cam.location=(-50,-40.5,5.2);cam.rotation_euler=(Vector((-56,-40.5,8.55))-cam.location).to_track_quat('-Z','Y').to_euler();d.lens=14;s.camera=cam;s.render.filepath=str(out/'fowler_up.png');bpy.ops.render.render(write_still=True)
