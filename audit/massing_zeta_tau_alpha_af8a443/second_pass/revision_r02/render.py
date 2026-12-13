import bpy,json,hashlib,math
from pathlib import Path
from mathutils import Vector
D=Path(__file__).parent
s=bpy.context.scene
a=bpy.data.collections['Asset_massing_zeta_tau_alpha_af8a443']
i=a.children['ZTA_Schematic_Interior']
asset=Path(bpy.data.filepath)
def sha():return hashlib.sha256(asset.read_bytes()).hexdigest()
obs=list(a.all_objects)
check=dict(sha256=sha(),version=bpy.app.version_string,objects=len(obs),interior_objects=len(i.all_objects),libraries=list(bpy.data.libraries.keys()),external=[im.name for im in bpy.data.images if im.source=='FILE' and not im.packed_file],invalid=[o.name for o in obs if o.type=='MESH' and o.data.validate(verbose=False)],min_z=min((o.matrix_world@Vector(p)).z for o in obs for p in o.bound_box))
assert not check['invalid'] and not check['external'] and not check['libraries'] and check['min_z']>=-.001,check
# Confirm all three upstairs sashes actually pierce masonry and interior lining.
check['sashes']=[]
for x in (-4.63,-.7391,2.2409):
 ray=Vector((x,16,5.21));direction=Vector((0,-1,0))
 for name in ['ZTA Perimeter brick','ZTA Plaster lining','ZTA Window glass']:
  hit,co,_,_=bpy.data.objects[name].ray_cast(ray,direction,distance=1.8)
  assert hit==name.endswith('glass'),(x,name,hit)
 check['sashes'].append(dict(x=x,glass_y=co.y,clear=True))
(D/'probe.json').write_text(json.dumps(check,indent=2))
def v(x,y,z):return Vector((x,y,z))
def obj(data,pt):
 o=bpy.data.objects.new(data.name,data);s.collection.objects.link(o);o.location=v(*pt);return o
cam=obj(bpy.data.cameras.new('Study'),(0,0,0));s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=4;s.cycles.max_bounces=5;s.cycles.use_denoising=True
s.render.resolution_x=840;s.render.resolution_y=560;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
s.world=bpy.data.worlds.new('Sky');s.world.use_nodes=True;bg=s.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.69,.81,1,1);bg.inputs[1].default_value=.85
sun=obj(bpy.data.lights.new('Winter sun','SUN'),(-22,34,32));sun.data.energy=2.35;sun.data.angle=.13
sun.rotation_euler=(-sun.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.mesh.primitive_plane_add(size=450,location=(0,0,-.025))
plane=bpy.context.object;ground=bpy.data.materials.new('Review ground');ground.diffuse_color=(.31,.34,.28,1);plane.data.materials.append(ground)
for x,y,z,power in [(-.7,11.22,3.41,225),(-8,10.45,3.31,365),(7,10.55,3.32,382),(-8,1.87,3.32,386),(-8,-4.15,3.32,481),(6,1,3.44,357),(5.8,-6,3.41,267),(-.6,5.81,3.29,230),(-.68,2.4,6.37,346),(.2,11.48,6.58,286),(-.7,6.09,6.64,277),(6,-12.58,6.63,154),(-1,8,9.36,397),(-5.9,6.8,9.29,296),(4.2,6.8,9.29,253),(6,-18.2,3.38,236)]:
 o=obj(bpy.data.lights.new('Photo fill','AREA'),(x,y,z));o.data.energy=power;o.data.shape='DISK';o.data.size=3;o.data.color=(1,.88,.75)
def shot(name,p,q,lens):
 cam.location=v(*p);cam.rotation_euler=(v(*q)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 s.render.filepath=str(D/(name+'.png'));bpy.ops.render.render(write_still=True)
views=[
 ('front',(6,53,5.1),(-.68,9,5.34),40),
 ('portal',(-.74,34.6,2.45),(-.74,17,5.09),31),
 ('lounge',(-4.11,7.88,1.94),(-8.36,12.57,1.81),19),
 ('gold',(3.01,9.01,2.14),(10.74,12.51,1.96),19),
 ('dining',(-4.11,4.31,2.01),(-8.16,-3.89,1.84),20),
 ('study',(2.79,-2.14,1.89),(6.39,2.51,1.79),18),
 ('stair',(-.71,7.25,1.93),(-.68,1.31,2.89),19),
 ('bedroom',(1.53,7.88,5.36),(.15,12.45,5.03),19),
 ('foyer',(-.62,7.81,1.94),(-.75,15,1.92),21),
 ('roof',(-27,41,38),(-.65,-1,4.87),34),
 ('rear',(29,-47,13),(0,-3,5),33),
 ('west',(-43,-21,10),(-2,-1,5),30),
 ('bath',(2.72,-15.04,5.23),(5.81,-10.77,4.9),20),
 ('loft',(-8.46,5.32,8.43),(.04,9.1,8.41),21),
 ('kitchen',(2.78,-3.08,1.93),(6.52,-6.72,1.78),18)]
for name,p,q,lens in sorted(views,key=lambda v:v[0] not in ('roof','loft','portal','lounge','gold')):
 s.view_settings.exposure=.1 if name in ('front','portal','roof','rear','west') else .74
 shot(name,p,q,lens)
assert sha()==check['sha256']
