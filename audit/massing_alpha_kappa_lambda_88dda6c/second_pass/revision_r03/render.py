import bpy, os
from mathutils import Vector
s=bpy.context.scene
for o in list(s.objects):
 if o.type in {'CAMERA','LIGHT'}: bpy.data.objects.remove(o,do_unlink=True)
s.render.engine='CYCLES'; s.cycles.samples=8
s.render.resolution_x=800; s.render.resolution_y=600; s.render.resolution_percentage=100
s.world.color=(0.4,0.4,0.4)
def light(loc,energy,size):
 bpy.ops.object.light_add(type='AREA',location=loc); o=bpy.context.object; o.data.energy=energy; o.data.shape='DISK'; o.data.size=size
light((-375,130,40),3000,25); light((-415,160,40),3000,25)
for xy in [(-390,138),(-390,146),(-398,150),(-397,164)]:
 for z in (3.5,6.7,9.6): light((xy[0],xy[1],z),600,3)
light((-389.0,150.6,3.35),500,2); light((-390,146.0,3.3),500,2)
bpy.ops.object.camera_add(); c=bpy.context.object; s.camera=c
out=os.path.dirname(__file__)
def shot(name,loc,target,ortho=None,lens=24):
 c.location=loc; c.rotation_euler=(Vector(target)-c.location).to_track_quat('-Z','Y').to_euler(); c.data.type='ORTHO' if ortho else 'PERSP'; c.data.ortho_scale=ortho or 10; c.data.lens=lens
 s.render.filepath=os.path.join(out,name+'.png'); bpy.ops.render.render(write_still=True)
shot('hero_se',(-351,112,27),(-393,150,5),53)
shot('hero_ne',(-350,187,27),(-393,151,5),53)
shot('west',(-435,150,20),(-395,150,5),48)
shot('entrance',(-370,130,7),(-382,138,4),None,38)
shot('east',(-350,151,12),(-393,151,5),48)
shot('north',(-395,200,15),(-395,151,5),48)
shot('south',(-395,102,15),(-395,151,5),48)
shot('roof',(-365,125,55),(-395,151,5),51)
shot('foyer',(-390,138,3.2),(-383.8,138,3.5),None,18)
shot('reception',(-390.5,151.8,2.7),(-386.0,149.5,2.1),None,18)
shot('living',(-388,150,2.7),(-391.5,144.8,2.4),None,18)
shot('study',(-400,150,5.9),(-402.4,150.2,5.5),None,18)
asset=bpy.data.collections['Asset_massing_alpha_kappa_lambda_88dda6c']
for o in list(asset.all_objects):
 if o and o.type=='MESH':
  zmin=min((o.matrix_world @ Vector(v)).z for v in o.bound_box)
  if zmin>=3.5 or any(x in o.name.lower() for x in ('roof','mansard','pediment')): o.hide_render=True
shot('cutaway',(-365,125,48),(-395,151,1),52)
