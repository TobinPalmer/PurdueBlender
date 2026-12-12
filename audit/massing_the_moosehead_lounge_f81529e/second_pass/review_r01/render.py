import bpy, os, json
from mathutils import Vector
s=bpy.context.scene
c=bpy.data.collections['Asset_massing_the_moosehead_lounge_f81529e']
world=bpy.data.worlds.new('Audit world');s.world=world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.8,.84,.9,1);world.node_tree.nodes['Background'].inputs[1].default_value=.8
ld=bpy.data.lights.new('Audit sun','SUN');lo=bpy.data.objects.new('Audit sun',ld);s.collection.objects.link(lo);lo.rotation_euler=(.45,-.6,-.4);ld.energy=2
for i,(loc,power) in enumerate([((298,154,3.2),350),((306,149,3.2),350),((313,150,2.3),300),((305,154,6),250)]):
 d=bpy.data.lights.new('Audit fill','POINT');d.energy=power;d.shadow_soft_size=1.5;o=bpy.data.objects.new('Audit fill',d);s.collection.objects.link(o);o.location=loc
cd=bpy.data.cameras.new('Audit camera');cam=bpy.data.objects.new('Audit camera',cd);s.collection.objects.link(cam);s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=16;s.render.resolution_x=1100;s.render.resolution_y=750;s.render.resolution_percentage=100
s.view_settings.view_transform='AgX'
out=os.path.dirname(__file__)
def view(name,loc,target,ortho=None,lens=25):
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cd.type='ORTHO' if ortho else 'PERSP';cd.ortho_scale=ortho or 20;cd.lens=lens;s.render.filepath=os.path.join(out,name+'.png');bpy.ops.render.render(write_still=True)
view('hero_sw',(275,125,19),(306,151,3),39)
view('hero_ne',(339,177,19),(307,151,3),39)
view('entrance',(281,149,3),(294,152,2),18)
view('roof',(310,151,48),(307,151,2),48)
view('interior_main',(296,155.8,2.35),(300.5,152.5,1.6),None,20)
view('interior_wing',(320.4,151.8,1.75),(311,148,1.25),None,20)
view('interior_upper',(297,155.6,5.35),(304.5,150,4.8),None,20)
for o in c.objects:
 if 'roof' in o.name.lower() or 'gable' in o.name.lower() or o.name.startswith('upper floor') or 'dormer' in o.name.lower():o.hide_render=True
view('cutaway',(278,126,40),(307,151,0),40)
mesh=[(o.matrix_world@v.co).z for o in c.all_objects if o.type=='MESH' for v in o.data.vertices]
print('AUDIT_GEOMETRY',json.dumps({'objects':len(c.all_objects),'min_z':min(mesh),'max_z':max(mesh),'asset_root':bool(bpy.data.objects.get('AssetRoot')),'images':[(i.name,i.filepath,bool(i.packed_file)) for i in bpy.data.images]}))
