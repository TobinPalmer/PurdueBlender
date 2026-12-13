import bpy,json,hashlib,math
from pathlib import Path
from mathutils import Vector
D=Path(__file__).parent
s=bpy.context.scene
asset=Path(bpy.data.filepath)
def sha():return hashlib.sha256(asset.read_bytes()).hexdigest()
a=next(c for c in bpy.data.collections if c.name.startswith('Asset_'));i=a
obs=list(a.all_objects)
check=dict(sha256=sha(),version=bpy.app.version_string,objects=len(obs),libraries=list(bpy.data.libraries.keys()),external=[im.name for im in bpy.data.images if im.source=='FILE' and not im.packed_file],invalid=[o.name for o in obs if o.type=='MESH' and o.data.validate(verbose=False)],min_z=min((o.matrix_world@Vector(p)).z for o in obs for p in o.bound_box))
assert not check['invalid'] and not check['external'] and not check['libraries'] and check['min_z']>=-.001,check
(D/'probe.json').write_text(json.dumps(check,indent=2))
def v(x,y,z):return Vector((x,y,z))
def obj(data,pt):
 o=bpy.data.objects.new(data.name,data);s.collection.objects.link(o);o.location=v(*pt);return o
cam=obj(bpy.data.cameras.new('Study'),(0,0,0));s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=3;s.cycles.max_bounces=5;s.cycles.use_denoising=True
s.render.resolution_x=600;s.render.resolution_y=400;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
s.world=bpy.data.worlds.new('Sky');s.world.use_nodes=True;bg=s.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.69,.81,1,1);bg.inputs[1].default_value=.85
sun=obj(bpy.data.lights.new('Winter sun','SUN'),(-22,34,32));sun.data.energy=2.35;sun.data.angle=.13
sun.rotation_euler=(-sun.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.mesh.primitive_plane_add(size=450,location=(0,0,-.025))
plane=bpy.context.object;ground=bpy.data.materials.new('Review ground');ground.diffuse_color=(.31,.34,.28,1);plane.data.materials.append(ground)
for o in list(bpy.data.objects):
 if o.type=='LIGHT' and o!=sun:o.hide_render=True
fill=obj(bpy.data.lights.new('Review fill','POINT'),(0,0,0));fill.data.shadow_soft_size=1.2;fill.data.color=(1,.88,.74)
s.render.use_compositing=False;s.render.use_border=False
for name,p,q,lens in views:
 inside=not name.startswith('ext')
 fill.location=v(*p).lerp(v(*q),.36)+Vector((0,0,.48));fill.data.energy=650 if inside else 0
 s.view_settings.exposure=.65 if inside else .08
 cam.location=v(*p);cam.rotation_euler=(v(*q)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;cam.data.clip_start=.035
 s.render.filepath=str(D/(name+'.png'));bpy.ops.render.render(write_still=True)
assert sha()==check['sha256']
