import bpy,json,math
from mathutils import Vector
p='/tmp/zta-independent-review-r01'; shell=bpy.data.objects['ZTA_Continuous_Red_Brick_Exterior_Shell']; ev=shell.evaluated_get(bpy.context.evaluated_depsgraph_get()); inv=ev.matrix_world.inverted(); hits=[]
for x in [-3.7040954,-.7390954,2.2259046]:
 origin=Vector((x,18,5.28)); direction=Vector((0,-1,0)); hit,loc,norm,face=ev.ray_cast(inv@origin,(inv.to_3x3()@direction).normalized(),distance=5); hits.append({'x':x,'hit':hit,'world_hit':list(ev.matrix_world@loc) if hit else None,'face':face})
with open(p+'/raycast.json','w') as f:json.dump({'object':shell.name,'modifiers':[m.name for m in shell.modifiers],'rays':hits},f,indent=2)
s=bpy.context.scene
for o in bpy.data.objects:
 if 'ZTA_Schematic_Interior' not in [c.name for c in o.users_collection]: o.hide_render=True
s.render.engine='CYCLES';s.cycles.samples=8;s.render.resolution_x=800;s.render.resolution_y=650;s.render.resolution_percentage=100;s.world.color=(.4,.4,.4)
ld=bpy.data.lights.new('temp','SUN');ld.energy=3;l=bpy.data.objects.new('temp',ld);s.collection.objects.link(l);l.rotation_euler=(.4,-.3,-.4)
cd=bpy.data.cameras.new('temp');cam=bpy.data.objects.new('temp',cd);s.collection.objects.link(cam);s.camera=cam;cam.location=(35,42,55);cam.rotation_euler=(Vector((0,0,3))-cam.location).to_track_quat('-Z','Y').to_euler();cd.type='ORTHO';cd.ortho_scale=55;s.render.filepath=p+'/interior_cutaway.png';bpy.ops.render.render(write_still=True)
