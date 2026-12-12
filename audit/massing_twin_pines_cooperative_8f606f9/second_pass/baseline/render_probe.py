from pathlib import Path as _Path
import os as _os
_repo = _Path(__file__).resolve().parents[3]
import bpy, math, json, os
from mathutils import Vector
out=str(_repo / 'audit/massing_twin_pines_cooperative_8f606f9/second_pass/baseline')
s=bpy.context.scene
s.use_nodes=False
s.render.engine='CYCLES';s.cycles.samples=16;s.render.resolution_x=1000;s.render.resolution_y=800;s.render.resolution_percentage=100
s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background'); bg.inputs['Color'].default_value=(.6,.65,.7,1); bg.inputs['Strength'].default_value=.45
for link in list(s.world.node_tree.links):
 if link.to_node==bg and link.to_socket==bg.inputs['Color']: s.world.node_tree.links.remove(link)
bpy.ops.object.light_add(type='SUN',location=(-340,65,20)); sun=bpy.context.object;sun.data.energy=2;sun.rotation_euler=(math.radians(25),math.radians(-25),math.radians(-35))
bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=30
center=Vector((-329,73.3,4.5))
for name,pos in {'west':(-365,73,9),'south':(-329,42,9),'north':(-329,105,9),'east':(-293,73,9),'southwest':(-355,50,16),'northwest':(-355,96,16),'roof':(-329,73,45)}.items():
 cam.location=pos;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=os.path.join(out,name+'.png');bpy.ops.render.render(write_still=True)
objs=list(bpy.data.collections['Asset_massing_twin_pines_cooperative_8f606f9'].all_objects)
data={'collection':'Asset_massing_twin_pines_cooperative_8f606f9','objects':len(objs),'root':bpy.data.objects.get('AssetRoot') is not None,'external_images':[i.filepath for i in bpy.data.images if i.source=='FILE' and not i.packed_file],'asset_path':bpy.data.filepath}
open(os.path.join(out,'reopen_probe.json'),'w').write(json.dumps(data,indent=2))
