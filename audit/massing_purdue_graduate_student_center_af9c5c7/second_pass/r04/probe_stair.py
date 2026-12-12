"""Check the basement stair treads and landing in a fresh Blender process."""
import hashlib
import json
from pathlib import Path

import bpy
from mathutils import Vector

scene=bpy.context.scene
graph=bpy.context.evaluated_depsgraph_get()
rise=3.43/20
def down(x,y,z,distance):
    ok,hit,normal,face,obj,_=scene.ray_cast(graph,Vector((x,y,z)),Vector((0,0,-1)),distance=distance)
    return [round(hit.z,4),obj.name] if ok else None
runs=[]
for i in range(20):
    expected=.03-(i+1)*rise
    z=expected+.115
    result=[down(x,2.32+(i+.5)*.257,z,.23) for x in (-1.39,-.95,-.46)]
    assert all(row and abs(row[0]-expected)<.002 for row in result),(i,expected,result)
    runs.append(result)
start=down(-.95,2.26,.16,.21)
end=down(-.94,7.61,-3.25,.25)
assert start and abs(start[0]-.03)<.002,start
assert end and abs(end[0]+3.40)<.002,end
p=Path(__file__).resolve().with_name("stair_probes.json")
p.write_text(json.dumps({"asset_sha256":hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
    "tread_samples":runs,"upper_approach":start,"basement_landing":end},indent=2)+"\n")
