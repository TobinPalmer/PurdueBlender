import bpy, math, os
from mathutils import Vector
s=bpy.context.scene;s.use_nodes=False;s.render.engine='CYCLES';s.cycles.samples=4;s.render.resolution_x=1000;s.render.resolution_y=700;s.render.resolution_percentage=100
world=s.world;world.use_nodes=True;bg=world.node_tree.nodes.get('Background');bg.inputs['Strength'].default_value=.45
for l in list(world.node_tree.links):
 if l.to_node==bg and l.to_socket==bg.inputs['Color']:world.node_tree.links.remove(l)
bg.inputs['Color'].default_value=(.65,.68,.7,1)
for x,y,z in [(-335,70,3),(-326,70,3),(-333,75,5),(-320,77,3)]:
 bpy.ops.object.light_add(type='POINT',location=(x,y,z));bpy.context.object.data.energy=150
bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam;cam.data.lens=18
for name,pos,target in [('kitchen_retry',(-329.9,71.7,2.4),(-327.5,68.7,1.6)),('upper',(-335,71.7,5.4),(-330,69.7,4.5))]:
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath='/tmp/purdue-five/60/review_r01/interior_'+name+'.png';bpy.ops.render.render(write_still=True)
