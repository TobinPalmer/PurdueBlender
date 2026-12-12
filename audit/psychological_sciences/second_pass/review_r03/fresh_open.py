"""Reopen PSYC r02 and record the geometry relevant to the independent review."""
import hashlib
import json
import math
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector

asset = Path(bpy.data.filepath)
out = asset.parents[2] / "review_r03" / "fresh_open.json"
scene = bpy.data.scenes["Building_psychological_sciences"]
collection = bpy.data.collections["Asset_psychological_sciences"]
root = next(o for o in collection.all_objects if o.type == "EMPTY" and o.parent is None)
meshes = [o for o in collection.all_objects if o.type == "MESH" and not o.hide_render]
def bounds(obj):
    points = [obj.matrix_world @ Vector(v) for v in obj.bound_box]
    return [[round(m(v[axis] for v in points), 3) for axis in range(3)] for m in (min, max)]

target = {}
for obj in collection.all_objects:
    if any(s in obj.name.lower() for s in ("floor", "slab", "glass", "stairs", "stair", "footprint", "ceiling", "corridor", "vestibule", "opening", "frame")):
        target[obj.name] = {"bounds": bounds(obj), "render_hidden": obj.hide_render}
floor_meshes = [o for o in meshes if o.name.startswith("PSYC_Interior_Floor_S")]
probes = {}
for obj in floor_meshes:
    dg = bpy.context.evaluated_depsgraph_get()
    bvh = BVHTree.FromObject(obj, dg)
    inv = obj.matrix_world.inverted()
    z = bounds(obj)[1][2]
    probes[obj.name] = {}
    for point_name, (x, y) in {"west_wing":(-26,8), "main":(10,8), "south_stem":(-8,-15), "northeast":(35,19), "west_F4":(-9,6)}.items():
        hit = bvh.ray_cast(inv @ Vector((x,y,z+.1)), inv.to_3x3() @ Vector((0,0,-1)), .2)[0]
        probes[obj.name][point_name] = round((obj.matrix_world @ hit).z, 3) if hit is not None else None
all_bounds = [bounds(o) for o in meshes]
m = root.matrix_world
result = {
    "asset_sha256": hashlib.sha256(asset.read_bytes()).hexdigest(),
    "blender": bpy.app.version_string,
    "scene": scene.name,
    "collection": collection.name,
    "root": root.name,
    "root_identity": all(math.isclose(m[i][j], i == j, abs_tol=1e-8) for i in range(4) for j in range(4)),
    "active_bounds": [[min(b[0][i] for b in all_bounds) for i in range(3)], [max(b[1][i] for b in all_bounds) for i in range(3)]],
    "active_meshes": len(meshes),
    "font_count": len([o for o in collection.all_objects if o.type == "FONT" and not o.hide_render]),
    "active_lights": [o.name for o in collection.all_objects if o.type == "LIGHT" and not o.hide_render],
    "unrooted_meshes": [o.name for o in meshes if o.parent is not root and root not in o.parent_recursive],
    "linked_libraries": [l.filepath for l in bpy.data.libraries],
    "unpacked_images": [i.filepath for i in bpy.data.images if i.source == "FILE" and not i.packed_file],
    "floor_probe_world_z_m": probes,
    "physical_stair_or_elevator_meshes": [o.name for o in meshes if any(word in o.name.lower() for word in ("stairs","stairwell","tread","elevator","lift"))],
    "geometry": target,
}
out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(out)
