import bpy, math, os
from mathutils import Vector
ID='massing_alpha_kappa_lambda_88dda6c'
asset=bpy.data.collections['Asset_'+ID]
scene=bpy.context.scene
for obj in list(scene.objects):
 if obj.type in {'LIGHT','CAMERA'}: bpy.data.objects.remove(obj,do_unlink=True)
scene.render.engine='CYCLES'; scene.cycles.samples=24
scene.render.resolution_x=1200; scene.render.resolution_y=900; scene.render.resolution_percentage=100
scene.world.color=(.5,.5,.5)
def camera(loc,target,scale):
 bpy.ops.object.camera_add(location=loc); o=bpy.context.object; o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler(); o.data.type='ORTHO'; o.data.ortho_scale=scale; scene.camera=o
bpy.ops.object.light_add(type='SUN',location=(-350,100,50)); bpy.context.object.rotation_euler=(.5,-.5,-.4); bpy.context.object.data.energy=2.2
out=os.path.dirname(__file__)
camera((-350,112,32),(-393,150,5),54); scene.render.filepath=os.path.join(out,'exterior_se.png'); bpy.ops.render.render(write_still=True)
scene.camera.location=(-351,188,35); scene.camera.rotation_euler=(Vector((-394,151,5))-scene.camera.location).to_track_quat('-Z','Y').to_euler(); scene.render.filepath=os.path.join(out,'exterior_ne.png'); bpy.ops.render.render(write_still=True)
# For an inspectable first-floor cutaway, remove roofs and geometry above the ceiling from this unsaved render state.
for o in asset.objects:
 if o.type=='MESH':
  zmin=min((o.matrix_world @ Vector(v)).z for v in o.bound_box)
  if zmin>=3.5 or 'roof' in o.name.lower() or 'mansard' in o.name.lower() or 'pediment' in o.name.lower(): o.hide_render=True
scene.camera.location=(-365,126,48); scene.camera.rotation_euler=(Vector((-395,151,1))-scene.camera.location).to_track_quat('-Z','Y').to_euler(); scene.camera.data.ortho_scale=52
scene.render.filepath=os.path.join(out,'interior_cutaway.png'); bpy.ops.render.render(write_still=True)
