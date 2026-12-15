"""Blender 5.3 background test. Open the standalone PMU file before running."""
import bpy
import math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

scene = bpy.context.scene
doors = sorted((o for o in scene.objects if o.get("campus_role") == "door"),
               key=lambda o: o["campus_id"])
assert len(doors) == len({o['campus_id'] for o in doors}) == 4
assert all(o["campus_action"] == "swing" and o["campus_axis"] == "Z"
           and abs(o["campus_open_deg"]) == 80 for o in doors)
assert all(max(map(abs, o.rotation_euler)) < .00001 for o in doors)


def surface(obj):
    world = obj.matrix_world
    vertices = [world @ v.co for v in obj.data.vertices]
    return BVHTree.FromPolygons(vertices, [p.vertices[:] for p in obj.data.polygons])


static = []
bounds = [(10.9, 17.4), (-44.26, -42.45), (2.85, 5.13)]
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
                x = door.location.x - math.copysign(door.dimensions.x / 2, door['campus_open_deg'])
                for z in (3.1, 3.8, 4.62):
                    ray = scene.ray_cast(graph, (x, -44.29, z), (0, 1, 0), distance=4.5)
                    if degrees == 0:
                        assert ray[4] == door, (x, z, ray[4])
                    else:
                        assert not ray[0], (x, z, ray[4])
finally:
    for door in doors:
        door.rotation_euler.z = 0
    bpy.context.view_layer.update()

print("PASS: 41 sampled angles, four leaves, 12 closed and 12 open rays")
