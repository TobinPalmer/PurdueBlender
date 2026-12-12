import bpy, os
from mathutils import Vector
s=bpy.context.scene
world=bpy.data.worlds.new('Review daylight');s.world=world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.7,.75,.8,1);world.node_tree.nodes['Background'].inputs[1].default_value=.8
light=bpy.data.lights.new('Sun','SUN');o=bpy.data.objects.new('Sun',light);s.collection.objects.link(o);o.rotation_euler=(.45,-.6,-.4);light.energy=2
camd=bpy.data.cameras.new('Review');cam=bpy.data.objects.new('Review',camd);s.collection.objects.link(cam);s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=12;s.render.resolution_x=1000;s.render.resolution_y=700;s.render.resolution_percentage=100
for name,loc in [('west',(265,152,7)),('east',(350,152,7)),('north',(307,190,7)),('south',(307,115,7)),('northeast',(335,175,20)),('roof',(307,151,50))]:
 cam.location=loc;cam.rotation_euler=(Vector((307,151,3))-cam.location).to_track_quat('-Z','Y').to_euler();camd.type='ORTHO';camd.ortho_scale=37;s.render.filepath=os.path.join(os.path.dirname(__file__),name+'.png');bpy.ops.render.render(write_still=True)
