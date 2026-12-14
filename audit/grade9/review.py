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
assert not bad and not check['libraries'] and not check['unpacked']
def obj(data):
 o=bpy.data.objects.new(data.name,data);s.collection.objects.link(o);return o
for o in s.objects:
 if o.type=="LIGHT" and path.stem not in ("v46","v106","v16") and not o.name.startswith("Pendant diffuser"):o.hide_render=True
cam=obj(bpy.data.cameras.new('Grade'));s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=10;s.render.use_persistent_data=True;s.cycles.max_bounces=5;s.cycles.use_denoising=True;s.cycles.device='CPU'
if '--optix' in sys.argv:
 prefs=bpy.context.preferences.addons['cycles'].preferences
 prefs.compute_device_type='OPTIX';prefs.refresh_devices()
 for dev in prefs.devices:dev.use=dev.type=='OPTIX'
 assert any(dev.use for dev in prefs.devices)
 s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
# The Graduate Student Center origin is street level, with the study hall below grade.
street=0 if any(name in asset.name.lower() for name in ("life_science_plant_and_soils_laboratory","cary_quadrangle_west","hicks_library","purdue_graduate_student_center","native_american_educational_and_cultural_center_nacc")) else lo.z
check["review_ground_z"]=street-.025
bpy.ops.mesh.primitive_plane_add(size=1200,location=(center.x,center.y,street-.025))
ground=bpy.data.materials.new('Temporary lawn');ground.use_nodes=True;ground.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.176,.209,.123,1)
bpy.context.object.data.materials.append(ground)
lawn=bpy.context.object
s.render.resolution_x=840;s.render.resolution_y=560;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.use_border=False;s.render.use_compositing=False;s.render.film_transparent=False
s.world=bpy.data.worlds.new('Sky');s.world.use_nodes=True;bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.78,.87,1,1);bg.inputs[1].default_value=.85
sun=obj(bpy.data.lights.new('Sun','SUN'));sun.data.energy=2.2;sun.data.angle=.14;sun.rotation_euler=Vector((.6,.4,-1)).to_track_quat('-Z','Y').to_euler()
fill=obj(bpy.data.lights.new('Fill','POINT'));fill.data.shadow_soft_size=1.1;fill.data.color=(1,.87,.72)
fill.visible_glossy=False
views=json.loads(path.with_suffix('.views.json').read_text())
views=[(center+Vector(p)*155,center,0)for p in [(1,-1.5,.76),(-1,1.3,.57)]]+views
for j,(p,t,lens) in enumerate(views):
 p,t=Vector(p),Vector(t)
 if "cary_quadrangle_west" in asset.name:lawn.hide_render=bool(lens and min(p.z,t.z)<1.26)
 cam.location=p;cam.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler();cam.data.type='PERSP' if lens else 'ORTHO';cam.data.lens=lens or 35;cam.data.clip_end=1500;cam.data.clip_start=.035
 cam.data.ortho_scale=max(math.hypot(span.x,span.y)*1.08,span.z*2.2)
 fill.location=p.lerp(t,.26)+Vector((0,0,.48));fill.data.energy=125 if lens and (t-p).length<11 else 0
 s.view_settings.exposure=.16
 s.render.filepath=str(D/f'{j}.png');bpy.ops.render.render(write_still=True)
assert h==sha()
check['views']=[[list(p),list(t),l]for p,t,l in views]
(D/'probe.json').write_text(json.dumps(check,indent=2))
