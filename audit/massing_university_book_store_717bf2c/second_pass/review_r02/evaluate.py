# Reproduce: blender.exe --background --factory-startup <asset.blend> --python <this script>
# The asset is opened read-only; camera, lighting and cutaway changes live only in memory.
import bpy, os, json, hashlib
from mathutils import Vector
id='massing_university_book_store_717bf2c'
out=os.path.dirname(os.path.abspath(__file__))
asset=bpy.data.filepath
with open(asset,'rb') as f: digest=hashlib.file_digest(f,'sha256').hexdigest()
assert digest=='0c45ab23f27e142424911e23620b95470d040283984e88d598658c5592c5ad75',digest
c=bpy.data.collections['Asset_'+id]; meshes=[o for o in c.all_objects if o.type=='MESH']
zs=[(o.matrix_world @ Vector(v)).z for o in meshes for v in o.bound_box]
info={'asset_sha256':digest,'objects':len(c.all_objects),'meshes':len(meshes),'min_z':min(zs),'max_z':max(zs),'unpacked_images':[i.filepath for i in bpy.data.images if i.source=='FILE' and not i.packed_file], 'blender':bpy.app.version_string}
with open(os.path.join(out,'geometry.json'),'w') as f: json.dump(info,f,indent=2)
s=bpy.context.scene
s.render.engine='CYCLES'; s.cycles.samples=8
s.cycles.use_denoising=True
s.render.resolution_x=1000; s.render.resolution_y=700; s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.world.color=(0.25,0.25,0.25)
# Replace review-only lighting with predictable daylight and local interior fill.
for o in list(s.objects):
 if o.type in {'CAMERA','LIGHT'}: o.hide_render=True
camdata=bpy.data.cameras.new('Review camera'); cam=bpy.data.objects.new('Review camera',camdata); s.collection.objects.link(cam); s.camera=cam
sun=bpy.data.lights.new('Review daylight','SUN'); sun.energy=2; so=bpy.data.objects.new('Review daylight',sun); s.collection.objects.link(so); so.rotation_euler=(0.45,-0.55,-0.45)
lights=[]
for x in (-10,-4,2,9,15):
 for y in (-12,-5,3,11):
  d=bpy.data.lights.new('Review fill','AREA'); d.energy=180; d.shape='DISK'; d.size=3
  o=bpy.data.objects.new('Review fill',d); s.collection.objects.link(o); o.location=(x,y,3.15); lights.append(o)
def shot(name,pos,target,lens,interior=False):
 cam.location=pos; cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler(); camdata.type='PERSP'; camdata.lens=lens
 for o in lights: o.hide_render=not interior
 s.render.filepath=os.path.join(out,name+'.png'); bpy.ops.render.render(write_still=True)
shot('exterior_southwest',(-51,-61,29),(0,0,3),38)
shot('exterior_northwest',(-53,52,24),(0,1,3),40)
shot('exterior_southeast',(56,-47,21),(1,-1,3),40)
shot('entrance',(-13,-33,5),(-2,-16,3),45)
shot('roof',(-40,-42,65),(0,0,0),40)
shot('interior_main',(-10,-12,1.75),(-3,7,1.8),19,True)
shot('interior_textbooks',(0,10,1.75),(-4,-5,1.8),19,True)
shot('interior_annex',(17,-14,1.75),(7,-12,1.8),18,True)
shot('interior_stair',(9,-8,1.75),(12,-3,2.2),18,True)
shot('interior_checkout',(-9,3,1.75),(-2,-9,1.8),19,True)
for o in bpy.data.objects:
 if o and any(t in o.name.lower() for t in ('roof','ceiling','troffer')): o.hide_render=True
shot('cutaway',(-38,-46,49),(0,0,0),42,True)
