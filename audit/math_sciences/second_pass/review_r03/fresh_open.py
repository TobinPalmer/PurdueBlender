"""Reopen PSYC r02 and record the geometry relevant to the independent review."""
import hashlib
import json
import math
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree
from collections import Counter
import bmesh
from mathutils import Vector

asset = Path(bpy.data.filepath)
out = asset.parents[2] / "review_r03" / "fresh_open.json"
scene = bpy.data.scenes["Building_math_sciences"]
collection = bpy.data.collections["Asset_math_sciences"]
root = next(o for o in collection.all_objects if o.type == "EMPTY" and o.parent is None)
meshes = [o for o in collection.all_objects if o.type == "MESH" and not o.hide_render]
def bounds(obj):
    points = [obj.matrix_world @ Vector(v) for v in obj.bound_box]
    return [[round(m(v[axis] for v in points), 3) for axis in range(3)] for m in (min, max)]

target = {}
for obj in collection.all_objects:
    if any(s in obj.name.lower() for s in ("typical_floor", "stair", "elevator", "core", "breezeway", "roof", "crown", "lecture", "175_", "lecture175", "verticalcirculation", "graduateoffices", "lib_wall", "lib_stack", "lib_floor", "lib_ceiling", "carrel", "library_group", "window_carrel", "ground")):
        target[obj.name] = {"bounds": bounds(obj), "render_hidden": obj.hide_render}
floors = sorted((o for o in meshes if "Typical_Floor_" in o.name), key=lambda o:o.name)
probes = {}
for obj in floors:
    bvh = BVHTree.FromObject(obj, bpy.context.evaluated_depsgraph_get())
    inv = obj.matrix_world.inverted()
    z = bounds(obj)[1][2]
    probes[obj.name] = {}
    for label, (x,y) in {"mid_plate":(6,0), "south_stair":(10,-26), "north_stair_west":(2,13),
                          "north_stair_east":(10,13), "passenger_lift":(1,-26), "west_strip":(-8,0)}.items():
        hit = bvh.ray_cast(inv @ Vector((x,y,z+.1)), inv.to_3x3() @ Vector((0,0,-1)), .2)[0]
        probes[obj.name][label] = round((obj.matrix_world @ hit).z,3) if hit is not None else None
rooted = set(root.children_recursive)
view_rays = {}
for y in (-8, -6, -4, -2):
    for x in (-4.6,-3.9,-2.45,-1.8,-.4,1.4,4.8,6.1):
        eye = Vector((x,y,9.65))
        hit, loc, _, _, obj, _ = scene.ray_cast(bpy.context.evaluated_depsgraph_get(), eye, Vector((0,1,0)), distance=30)
        view_rays[f"{x},{y}"] = [obj.name,round((loc-eye).length,2)] if hit else None
route = [o for o in meshes if "VerticalCirculation" in o.name]
stairs = {}
seat_banks = {}
for ob in meshes:
    if "Lecture175" not in ob.name or not any(m and m.name=="Math175_Seat" for m in ob.data.materials):
        continue
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    visited = set()
    rows = {}
    for v in bm.verts:
        if v in visited:
            continue
        stack, component = [v], []
        visited.add(v)
        while stack:
            w = stack.pop()
            component.append(ob.matrix_world @ w.co)
            for edge in w.link_edges:
                n = edge.other_vert(w)
                if n not in visited:
                    visited.add(n)
                    stack.append(n)
        z_min = min(v.z for v in component)
        z_max = max(v.z for v in component)
        if math.isclose(z_max-z_min,.07,abs_tol=.005):
            row_y = round((min(v.y for v in component)+max(v.y for v in component))/2+.01,2)
            rows.setdefault(row_y,[]).append(round(sum(v.x for v in component)/len(component),3))
    bm.free()
    for y, xs in sorted(rows.items(),reverse=True):
        seat_banks[str(y)] = sorted(xs)
for key, (x0,x1,y0,y1,direction) in {
    "south":(6.35,13.55,-28.1,-25.15,1),
    "north_west":(-1.4,5.65,11.65,14.45,-1),
    "north_east":(6.1,13.25,11.65,14.45,1),
}.items():
    entry_x = x0 if direction==1 else x1
    start, stop = entry_x+1.55*direction, entry_x+5.56*direction
    mid=(y0+y1)*.5
    dg=bpy.context.evaluated_depsgraph_get()
    sources=[(obj,BVHTree.FromObject(obj,dg)) for obj in route]
    levels = [.10]+[d["mid_plate"] for d in probes.values()]
    flights = []
    for level1,level2 in zip(levels,levels[1:]):
        landing=(level1+level2)/2
        hits=[]
        for a,b,y,z0,z1 in [(start,stop,(y0+mid)*.5,level1,landing),(stop,start,(mid+y1)*.5,landing,level2)]:
            count=round((z1-z0)/.18)
            for step in range(count):
                x=a+(b-a)*(step+.5)/count
                head=z0+(z1-z0)*(step+1)/count+.09
                values=[]
                for obj,bvh in sources:
                    inv=obj.matrix_world.inverted()
                    pos=bvh.ray_cast(inv@Vector((x,y,head)),inv.to_3x3()@Vector((0,0,-1)),.24)[0]
                    if pos is not None: values.append(round((obj.matrix_world@pos).z,3))
                hits.append(max(values) if values else None)
        flights.append(hits)
    stairs[key]=flights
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
    "unrooted_meshes": [o.name for o in meshes if o not in rooted],
    "linked_libraries": [l.filepath for l in bpy.data.libraries],
    "unpacked_images": [i.filepath for i in bpy.data.images if i.source == "FILE" and not i.packed_file],
    "floor_probe_world_z_m": probes,
    "library_camera_sightline_probes": view_rays,
    "active_shell_stairs_or_lifts": [o.name for o in meshes if any(word in o.name.lower() for word in ("stair", "tread", "elevator", "lift"))],
    "active_175_objects": [o.name for o in collection.all_objects if o.name.startswith("MATH_175_") and not o.hide_render],
    "active_175_seat_related": [o.name for o in meshes if ("175_" in o.name and any(w in o.name.lower() for w in ("seat", "chair", "desk")))],
    "f10_objects": [o.name for o in collection.all_objects if o.name.startswith("MATH_10th_") and not o.hide_render],
    "stair_tread_probe_runs": stairs,
    "lecture_175_seat_centres_by_row": seat_banks,
    "geometry": target,
}
out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(out)
