import bpy,json,hashlib,math
from pathlib import Path
from mathutils import Vector
D=Path(__file__).parent
s=bpy.context.scene
a=bpy.data.collections['Asset_kappa_delta']
i=a.children['Schematic_Interior_kappa_delta']
asset=Path(bpy.data.filepath)
def sha():return hashlib.sha256(asset.read_bytes()).hexdigest()
obs=list(a.all_objects)
check=dict(sha256=sha(),version=bpy.app.version_string,objects=len(obs),interior_objects=len(i.all_objects),libraries=list(bpy.data.libraries.keys()),external=[im.name for im in bpy.data.images if im.source=='FILE' and not im.packed_file],invalid=[o.name for o in obs if o.type=='MESH' and o.data.validate(verbose=False)],min_z=min((o.matrix_world@Vector(p)).z for o in obs for p in o.bound_box))
assert not check['invalid'] and not check['external'] and not check['libraries'] and check['min_z']>=-.001,check
(D/'probe.json').write_text(json.dumps(check,indent=2))
def v(x,y,z):return Vector((.63379473*x+.77350129*y,-.77350129*x+.63379473*y,z))
def obj(data,pt):
 o=bpy.data.objects.new(data.name,data);s.collection.objects.link(o);o.location=v(*pt);return o
cam=obj(bpy.data.cameras.new('Study'),(0,0,0));s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=4;s.cycles.max_bounces=5;s.cycles.use_denoising=True
s.render.resolution_x=840;s.render.resolution_y=560;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
s.world=bpy.data.worlds.new('Sky');s.world.use_nodes=True;bg=s.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.69,.81,1,1);bg.inputs[1].default_value=.85
sun=obj(bpy.data.lights.new('Winter sun','SUN'),(-24,-32,33));sun.data.energy=2.35;sun.data.angle=.13
sun.rotation_euler=(-sun.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.mesh.primitive_plane_add(size=450,location=(0,0,-.025))
plane=bpy.context.object;ground=bpy.data.materials.new('Review ground');ground.diffuse_color=(.31,.34,.28,1);plane.data.materials.append(ground)
for x,y,z,power in [(-3.45,-7.4,7.6,880),(-2,-3,4.8,220),(-12.5,-7,5.1,610),(-12.5,-1,5,510),(4.4,-6,5.15,490),(11.6,-7,5,350),(-5.5,6.6,5,660),(-12.6,-7,8.6,370),(-12.6,-7,12,370),(-5,7.5,8.6,260),(2,.5,8.62,350),(-9.9,.5,8.62,230)]:
 o=obj(bpy.data.lights.new('Photo fill','AREA'),(x,y,z));o.data.energy=power;o.data.shape='DISK';o.data.size=3;o.data.color=(1,.88,.75)
def shot(name,p,q,lens):
 cam.location=v(*p);cam.rotation_euler=(v(*q)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 s.render.filepath=str(D/(name+'.png'));bpy.ops.render.render(write_still=True)
views=[
 ('foyer',(-1.02,-9.91,2.49),(-4.38,-5.46,4.43),16),
 ('front',(-26,-43,10),(0,-1,6.68),34),
 ('dining',(-8.23,1.84,2.59),(-12.51,-6,2.88),21),
 ('bedroom',(-3.04,4.99,7.09),(-5.25,8.3,6.93),16),
 ('parlor',(1.03,-10.37,2.52),(4.77,-4.92,2.48),21),
 ('lounge',(-8.09,-3.84,10.6),(-12.85,-7.7,10.39),21),
 ('private',(9.02,-4.89,2.58),(11.97,-7.67,2.61),17),
 ('fowler',(-41,3.1,6.36),(-16,-.5,7.1),30),
 ('portal',(-7.3,-24.8,2.72),(-3.32,-10.35,4.94),28),
 ('aerial',(18,-47,43),(0,0,6.2),41),
 ('service',(30,41,14),(0,1,6),32),
 ('study',(-1.98,-1.03,7.14),(3.7,.83,6.94),17),
 ('bath',(-11.74,-1.04,7.06),(-9.76,1.94,6.81),18),
 ('kitchen',(-9.99,3.13,2.57),(-4.71,7.8,2.44),20),
 ('gallery',(-1.22,-2.21,7.19),(-4.05,-7.75,5.15),19)]
import sys
for name,p,q,lens in views:
 if '--' in sys.argv and name not in sys.argv[sys.argv.index('--')+1:]:continue
 s.view_settings.exposure=.65 if name in ('front','fowler','portal','aerial','service') else .82
 shot(name,p,q,lens)
assert sha()==check['sha256']
