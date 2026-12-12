import bpy,json
from mathutils import Vector
from pathlib import Path
D=Path('/tmp/purdue-five/62/review_r01');s=bpy.context.scene;a=bpy.data.collections['Asset_kappa_delta'];i=bpy.data.collections['Schematic_Interior_kappa_delta']
s.render.engine='BLENDER_WORKBENCH';s.display.shading.light='STUDIO';s.display.shading.color_type='MATERIAL';s.display.shading.show_cavity=True;s.display.shading.background_type='WORLD';s.world.color=(.8,.8,.8);s.render.resolution_x=1200;s.render.resolution_y=900;s.render.resolution_percentage=100
camd=bpy.data.cameras.new('review');cam=bpy.data.objects.new('review',camd);s.collection.objects.link(cam);s.camera=cam;camd.type='ORTHO';camd.ortho_scale=46;cam.location=(0,0,75);cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler()
for o in a.objects:o.hide_render=True
obs=list(i.all_objects);data=[]
for o in obs:
 if o.type!='MESH':continue
 pts=[o.matrix_world@Vector(c) for c in o.bound_box];z0=min(p.z for p in pts);z1=max(p.z for p in pts)
 data.append({'name':o.name,'min_z':round(z0,3),'max_z':round(z1,3),'vertices':len(o.data.vertices)})
for label,low,high in [('f1',.8,5.45),('f2',5.45,8.95),('f3',8.95,13)]:
 for o in obs:
  if o.type=='MESH':
   pts=[o.matrix_world@Vector(c) for c in o.bound_box];z0=min(p.z for p in pts);z1=max(p.z for p in pts);o.hide_render=not (low <= (z0+z1)/2 < high)
 s.render.filepath=str(D/('floor_'+label+'.png'));bpy.ops.render.render(write_still=True)
(D/'interior_geometry.json').write_text(json.dumps(data,indent=2))
