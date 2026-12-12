"""Find a viewpoint inside the actual saved room 346 model, away from any wall."""
import hashlib
import json
from pathlib import Path

import bpy
from mathutils import Vector

scene = bpy.context.scene
graph = bpy.context.evaluated_depsgraph_get()
room = bpy.data.objects["KNOY3_346_Cyclorama"]
bounds = [[min((room.matrix_world @ v.co)[i] for v in room.data.vertices),
           max((room.matrix_world @ v.co)[i] for v in room.data.vertices)] for i in range(3)]
def trace(origin, target):
    hit, point, normal, index, obj, _ = scene.ray_cast(graph, origin, (target-origin).normalized())
    return (obj.name, round((point-origin).length, 3)) if hit else (None, None)
target = Vector((-0.6,-19.87,10.65))
samples = []
for x in (-2.2,-1.75,-1.4,-1,-0.5,0,0.6,1.1,1.5,2,2.5,2.85):
    for y in (-18.5,-18.0,-17.5,-17,-16.4,-16,-15.7,-15.2):
        p = Vector((x,y,11.05))
        tests=[trace(p,target+Vector((a,0,0))) for a in (-0.85,0,0.85)]
        samples.append({"position":list(p),"target":list(target),"hits":tests})
data={"asset_sha256":hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
      "studio_object_bounds_m":bounds,"sampled":samples,
      "original_camera":trace(Vector((0.6,-16.4,11.05)),Vector((.2,-19.5,10.8)))}
(Path(__file__).parent/"studio_camera_probe.json").write_text(json.dumps(data,indent=2)+"\n")
for row in samples:
    if all(n == room.name and d>1.8 for n,d in row["hits"]):
        print(row)
print("Old image center ray:", data["original_camera"], bounds)
