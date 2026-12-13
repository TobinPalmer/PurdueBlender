"""Reopen the saved candidate with its .views.json beside it. Temporary lighting only."""
import bpy,json,sys,hashlib,math
from mathutils import Vector
from pathlib import Path
path=Path(sys.argv[-1]).resolve()
D=path.with_suffix('');D.mkdir(exist_ok=True)
sha=lambda:hashlib.sha256(path.read_bytes()).hexdigest()
h=sha()
bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
s=bpy.context.scene
asset=next(c for c in bpy.data.collections if c.name.startswith('Asset_'))
obs=[o for o in asset.all_objects if o.type=='MESH']
bad=[o.name for o in obs if o.data.validate(verbose=False)]
bounds=[o.matrix_world@Vector(c) for o in obs for c in o.bound_box]
lo,hi=[Vector(func(a) for a in zip(*bounds)) for func in (min,max)]
center=(hi+lo)/2;span=hi-lo
check=dict(sha256=h,version=bpy.app.version_string,collection=asset.name,objects=len(asset.all_objects),meshes=len(obs),invalid=bad,unpacked=[m.name for m in bpy.data.images if m.source=='FILE' and not m.packed_file],libraries=list(bpy.data.libraries.keys()),bounds=[list(lo),list(hi)])
print(check,flush=True)
assert max(map(abs,lo))<60 and max(map(abs,hi))<65 and abs(lo.z)<.001
root=next(o for o in asset.all_objects if o.name.startswith('AssetRoot'))
assert root.matrix_world.is_identity and all(o==root or o.parent==root for o in asset.all_objects)
check['root']=root.name
check['rooms']=sum(o.type=='FONT' and o.data.body.isdecimal() for o in asset.all_objects)
check['beds']=sum(len(o.data.polygons)//6 for o in obs if ' Bed frame ' in o.name)
assert check['rooms']==284 and check['beds']==552,check
assert not bad and not check['libraries'] and not check['unpacked']
def obj(data):
 o=bpy.data.objects.new(data.name,data);s.collection.objects.link(o);return o
for o in s.objects:
 if o.type=='LIGHT':o.hide_render=True
cam=obj(bpy.data.cameras.new('Grade'));s.camera=cam
s.render.engine='CYCLES';s.render.use_persistent_data=True;s.cycles.samples=12;s.cycles.max_bounces=4;s.cycles.use_denoising=True;s.cycles.device='CPU'
if '--optix' in sys.argv:
 prefs=bpy.context.preferences.addons['cycles'].preferences
 prefs.compute_device_type='OPTIX';prefs.refresh_devices()
 for device in prefs.devices:device.use=device.type=='OPTIX'
 assert any(device.use for device in prefs.devices)
 s.cycles.device='GPU'
 s.cycles.denoiser='OPTIX'
s.render.resolution_x=960;s.render.resolution_y=640;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.use_border=False;s.render.use_compositing=False;s.render.film_transparent=False
s.world=bpy.data.worlds.new('Sky');s.world.use_nodes=True;bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.78,.87,1,1);bg.inputs[1].default_value=.59
sun=obj(bpy.data.lights.new('Sun','SUN'));sun.data.energy=3.49;sun.data.angle=.14;sun.rotation_euler=Vector((.84,-.59,-.83)).to_track_quat('-Z','Y').to_euler()
fill=obj(bpy.data.lights.new('Fill','POINT'));fill.data.shadow_soft_size=1.1;fill.data.color=(1,.87,.72)
fill.visible_glossy=False
views=json.loads(path.with_suffix('.views.json').read_text())
views=[(center+Vector(p)*155,center,0)for p in [(1,-1.5,.76),(-1,1.3,.57)]]+views
# Review-only ground plane reveals floating geometry and cast shadows.
bpy.ops.mesh.primitive_plane_add(size=700,location=(0,0,-.012))
ground=bpy.data.materials.new('Review ground');ground.use_nodes=True;ground.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.183,.226,.113,1)
bpy.context.object.data.materials.append(ground)
s.cycles.transparent_max_bounces=16
draft='--draft' in sys.argv
if draft:s.cycles.samples=3;s.render.resolution_percentage=50
for x in range(-18,16,6):
 for y in range(-10,34,6):
  lum=obj(bpy.data.lights.new('Commons lights','AREA'));lum.location=(x,y,4.97);lum.data.energy=99;lum.data.size=3;lum.data.color=(1,.87,.72)
for x in [-39.73,34]:
 for z in [4.08,6.88,9.68]:
  for y in range(-40,64,6):
   lum=obj(bpy.data.lights.new('Corridor','POINT'));lum.location=(x,y,z);lum.data.energy=68;lum.data.shadow_soft_size=.45
subset=range(len(views))
if '--range' in sys.argv:
 start,stop=map(int,sys.argv[sys.argv.index('--range')+1].split('-'))
 subset=range(start,stop)
for j,(p,t,lens) in enumerate(views):
 if j not in subset:continue
 p,t=Vector(p),Vector(t)
 if draft and j not in json.loads(sys.argv[sys.argv.index('--draft')+1]):continue
 cam.location=p;cam.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler();cam.data.type='PERSP' if lens else 'ORTHO';cam.data.lens=lens or 35;cam.data.clip_end=1500;cam.data.clip_start=.035
 cam.data.ortho_scale=max(math.hypot(span.x,span.y)*1.08,span.z*2.2)
 fill.location=p.lerp(t,.32)+Vector((0,0,.55));fill.data.energy=(69 if j<17 else 88) if j>=10 and j not in [25,26,31,33,36,38,39,40,41] else 0
 if j==17:fill.location=(-11.86,1.17,4);fill.data.energy=38
 s.view_settings.exposure= .17 if j>=10 else .25
 s.render.filepath=str(D/f'{j}.png');bpy.ops.render.render(write_still=True)
assert h==sha()
check['views']=[[list(p),list(t),l]for p,t,l in views]
if not draft:
 check['rendered_indices']=list(subset)
 name='probe.json' if '--range' not in sys.argv else f'probe-{start}.json'
 (D/name).write_text(json.dumps(check,indent=2))
