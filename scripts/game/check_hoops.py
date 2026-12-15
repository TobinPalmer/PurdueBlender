"""Run in Blender with the CoRec library open. Check the rim center and net throat."""
from math import cos, sin, tau

import bpy
from mathutils import Vector

scene = bpy.context.scene
depsgraph = bpy.context.evaluated_depsgraph_get()
hoops = [o for o in scene.objects if o.get("campus_role") == "basketball_hoop"]
assert len(hoops) == 16
for obj in hoops:
    center = obj.matrix_world.translation
    assert obj.get("campus_action") == "score"
    for i in range(32):
        direction = Vector((cos(i*tau/32), sin(i*tau/32), 0))
        hit, point, _, _, target, _ = scene.ray_cast(depsgraph, center, direction, distance=.25)
        assert hit and target == obj and .224 < (point-center).length < .232, obj.name
        for radius in (0, .06, .12):
            start = center + radius * direction + Vector((0, 0, .25))
            result = scene.ray_cast(depsgraph, start, (0, 0, -1), distance=.8)
            assert not result[0], (obj.name, result[4].name)
print("16 centered rims and clear vertical paths through all nets")
