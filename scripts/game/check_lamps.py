"""Check Union Club Hotel bedside targets on the reopened library."""
from math import cos, sin, tau

import bpy
from mathutils import Vector

scene = bpy.context.scene
graph = bpy.context.evaluated_depsgraph_get()
lamps = [o for o in scene.objects if o.get("campus_role") == "bedside_lamp"]
assert len(lamps) == len({o["campus_id"] for o in lamps}) == 185
for lamp in lamps:
    assert lamp["campus_action"] == "toggle_light"
    c = lamp.matrix_world.translation
    for j in range(8):
        delta = Vector((cos(j*tau/8), sin(j*tau/8), .35)).normalized()
        hit = scene.ray_cast(graph, c + .55*delta, -delta, distance=.56)
        if hit[4] == lamp:
            break
    else:
        raise AssertionError(lamp.name)
print("185 unique shades with clear picking rays")
