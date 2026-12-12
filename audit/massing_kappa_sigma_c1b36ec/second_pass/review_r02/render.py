import bpy, math, json, os
from mathutils import Vector
s=bpy.context.scene
c=bpy.data.collections.get('Asset_massing_kappa_sigma_c1b36ec')
out=os.path.dirname(os.path.abspath(__file__))
assert c
info={'blender_version': bpy.app.version_string, 'objects':len(c.objects),'libraries':[x.filepath for x in bpy.data.libraries], 'unpacked_images':[x.filepath for x in bpy.data.images if x.filepath and not x.packed_file]}
with open(os.path.join(out,'reopen.json'),'w') as f: json.dump(info,f,indent=2)
def P(u,v,z): return Vector((353.5739+.999566*u+.029457*v,-150.7012-.029457*u+.999566*v,z))
cam=s.camera
s.render.engine='CYCLES'; s.cycles.samples=8; s.render.resolution_x=1000; s.render.resolution_y=667; s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
def render(name,loc,target,typ='ORTHO',scale=50,lens=25):
 cam.location=P(*loc); cam.rotation_euler=(P(*target)-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.type=typ
 if typ=='ORTHO': cam.data.ortho_scale=scale
 else: cam.data.lens=lens
 s.render.filepath=os.path.join(out,name+'.png'); bpy.ops.render.render(write_still=True)
render('hero_southwest',(-28,-43,22),(20,7,6),scale=56)
render('hero_southeast',(68,-40,21),(21,7,6),scale=56)
render('rear',(56,48,25),(21,8,6),scale=53)
render('entrance',(29,-22,5.0),(29,0,3.4),scale=17)
render('roof',(20,7,62),(20,7,0),scale=48)
# add temporary broad lamps to reveal unlit interiors; no save
for u,v in [(18,5),(25,12),(37,4)]:
 bpy.ops.object.light_add(type='AREA', location=P(u,v,3.35)); l=bpy.context.object; l.data.energy=400; l.data.size=4
render('interior_billiards',(16.3,2,2.4),(19,6,2.1),'PERSP',lens=20)
render('interior_dining',(24,11,2.4),(38,13,2),'PERSP',lens=20)
render('interior_library',(39,3,2.4),(36,8,2),'PERSP',lens=20)
bpy.ops.object.light_add(type='AREA', location=P(12.5,5.2,9.5)); bpy.context.object.data.energy=700; bpy.context.object.data.size=4
render('interior_theatre',(12.5,9.3,8.6),(12.5,2.2,9.5),'PERSP',lens=16)
bpy.ops.object.light_add(type='AREA', location=P(9.2,12,5.5)); bpy.context.object.data.energy=500; bpy.context.object.data.size=3
render('interior_stairs',(8.9,10.5,2.5),(9.2,13,4),'PERSP',lens=18)
# inspection-only cutaway; remove geometry wholly above first floor
for o in c.objects:
 if o.type=='MESH' and min((o.matrix_world @ Vector(v)).z for v in o.bound_box)>3.25: o.hide_render=True
bpy.ops.object.light_add(type='AREA',location=P(21,8,25)); bpy.context.object.data.energy=4000; bpy.context.object.data.size=30
render('cutaway',(21,7,47),(21,7,0),scale=48)
