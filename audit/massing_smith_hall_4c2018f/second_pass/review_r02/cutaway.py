import bpy, os
from mathutils import Vector
s=bpy.context.scene
print('OBJECT_NAMES',[(o.name, o.type) for o in bpy.data.objects])
s.render.engine='CYCLES';s.cycles.samples=12;s.render.resolution_x=1100;s.render.resolution_y=800;s.render.resolution_percentage=100
for o in bpy.data.objects:
 if o.type=='MESH' and ('roof' in o.name.lower() or 'ceiling' in o.name.lower()):o.hide_render=True
s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.7
sun=bpy.data.lights.new('temporary sun','SUN');sun.energy=2;so=bpy.data.objects.new('temporary sun',sun);s.collection.objects.link(so);so.rotation_euler=(.3,-.4,-.4)
c=bpy.data.cameras.new('temporary camera');co=bpy.data.objects.new('temporary camera',c);s.collection.objects.link(co);s.camera=co;co.location=(-213,-365,95);co.rotation_euler=(Vector((-270,-438,0))-co.location).to_track_quat('-Z','Y').to_euler();c.type='ORTHO';c.ortho_scale=110
s.render.filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)),'cutaway.png');bpy.ops.render.render(write_still=True)
