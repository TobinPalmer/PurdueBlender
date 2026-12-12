"""Mount the coffee and lounge decorations on solid wall beyond the door reveals."""
import hashlib
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

source,output=map(Path,sys.argv[sys.argv.index("--")+1:])
prior="ddfdd16f67453ab9c1dcf98bc69bd7e2b82c3f403441ee6a903a3846400fa923"
assert hashlib.sha256(source.read_bytes()).hexdigest()==prior
bpy.ops.wm.open_mainfile(filepath=str(source))
for name in ("Coffee Station nameplate","Coffee Station lettering"):
    bpy.data.objects[name].location.x+=.81
pennant=bpy.data.objects["Black Purdue lounge pennant"]
for vertex in pennant.data.vertices:
    vertex.co.x=2.50+(vertex.co.x-2.61)*.64
letter=bpy.data.objects["Purdue gold letter"]
letter.location.x=2.50
letter.data.size=.32
bpy.context.view_layer.update()
scene=bpy.context.scene
graph=bpy.context.evaluated_depsgraph_get()
probes=[]
for name,a,b,sy,dy,low in (
    ("pantry",-2.11,-1.17,3.28,1,1.08),
    ("lounge south door",2.78,3.68,-1.49,-1,1.08),
):
    for x in (a+.095,(a+b)/2,b-.095):
        for z in (low+.23,low+1.0,low+1.78):
            hit=scene.ray_cast(graph,Vector((x,sy,z)),Vector((0,dy,0)),distance=.35)
            probes.append({"door":name,"x":x,"z":z,"clear":not hit[0],
                           "object":hit[4].name if hit[0] else None})
assert all(probe["clear"] for probe in probes),probes
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
(output.parent/"door_clearance.json").write_text(json.dumps({
    "source_sha256":prior,"asset_sha256":hashlib.sha256(output.read_bytes()).hexdigest(),
    "finished_floor_z":1.08,"ray_checks":probes,
},indent=2)+"\n")
