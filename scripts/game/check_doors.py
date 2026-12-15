"""Blender 5.3 background test. Open the standalone PMU, WALC or Krannert file before running."""
import bpy
import math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

scene = bpy.context.scene
doors = sorted((o for o in scene.objects if o.get("campus_role") == "door"),
               key=lambda o: o["campus_id"])
assert doors
kran = doors[0]["campus_id"].startswith("krannert/")
assert len(doors) == len({o['campus_id'] for o in doors}) == (2 if kran else 4)
assert all(o["campus_action"] == "swing" and o["campus_axis"] == "Z"
           and abs(o["campus_open_deg"]) == 80 for o in doors)
assert all(max(map(abs, o.rotation_euler)) < .00001 for o in doors)


def surface(obj):
    world = obj.matrix_world
    vertices = [world @ v.co for v in obj.data.vertices]
    return BVHTree.FromPolygons(vertices, [p.vertices[:] for p in obj.data.polygons])


static = []
bounds = [(10.9, 17.4), (-44.26, -42.45), (2.85, 5.13)]
walc = doors[0]["campus_id"].startswith("walc/")
if kran:
    bounds = [(1.3,4.5), (16.9,18.7), (.04,2.19)]
if walc:
    bounds = [(41.76, 43.01), (-12.3, -8.2), (.01, 2.45)]
for obj in scene.objects:
    if obj.type != 'MESH' or obj in doors:
        continue
    points = [obj.matrix_world @ Vector(p) for p in obj.bound_box]
    if all(max(p[i] for p in points) >= low and min(p[i] for p in points) <= high
           for i, (low, high) in enumerate(bounds)):
        static.append((obj.name, surface(obj)))

try:
    for degrees in range(0, 81, 2):
        for door in doors:
            door.rotation_euler.z = math.radians(degrees * door["campus_open_deg"] / 80)
        bpy.context.view_layer.update()
        moving = [(door.name, surface(door)) for door in doors]
        for i, (name, mesh) in enumerate(moving):
            for other, fixed in static + moving[:i]:
                assert not mesh.overlap(fixed), (degrees, name, other)
        if degrees in (0, 80):
            graph = bpy.context.evaluated_depsgraph_get()
            for door in doors:
                center = door.location + sum((Vector(b) for b in door.bound_box), Vector()) / 8
                direction = (-1, 0, 0) if walc else (0, -1 if kran else 1, 0)
                for z in ((.35, 1.035, 1.85) if walc or kran else (3.1, 3.8, 4.62)):
                    origin = (43.4, center.y, z) if walc else (center.x, 19.1 if kran else -44.29, z)
                    ray = scene.ray_cast(graph, origin, direction, distance=4.5)
                    if degrees == 0:
                        assert ray[4] == door, (origin, ray[4])
                    else:
                        assert not ray[0], (origin, ray[4])
finally:
    for door in doors:
        door.rotation_euler.z = 0
    bpy.context.view_layer.update()

print(f"PASS: 41 sampled angles, {len(doors)} leaves, {3*len(doors)} rays per endpoint")
