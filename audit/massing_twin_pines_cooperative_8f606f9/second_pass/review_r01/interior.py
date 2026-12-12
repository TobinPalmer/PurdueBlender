import bpy, math, os
from mathutils import Vector
s=bpy.context.scene;s.use_nodes=False;s.render.engine='CYCLES';s.cycles.samples=8;s.render.resolution_x=1000;s.render.resolution_y=700;s.render.resolution_percentage=100
world=s.world;world.use_nodes=True;bg=world.node_tree.nodes.get('Background');bg.inputs['Strength'].default_value=.45
for l in list(world.node_tree.links):
 if l.to_node==bg and l.to_socket==bg.inputs['Color']:world.node_tree.links.remove(l)
bg.inputs['Color'].default_value=(.65,.68,.7,1)
for x,y,z in [(-335,70,3),(-326,70,3),(-333,75,5),(-320,77,3)]:
 bpy.ops.object.light_add(type='POINT',location=(x,y,z));bpy.context.object.data.energy=150
bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam;cam.data.lens=18
for name,pos,target in [('dining',(-339,71.8,2.35),(-333,69.8,1.5)),('kitchen',(-331,71.7,2.35),(-325,68.6,1.6)),('stair',(-338,74,2.25),(-333,75.8,2.1)),('lounge',(-324,75,2.3),(-319,77.5,1.4))]:
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath='/tmp/purdue-five/60/review_r01/interior_'+name+'.png';bpy.ops.render.render(write_still=True)
