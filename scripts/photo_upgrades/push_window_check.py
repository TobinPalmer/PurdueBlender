"""Run on either PUSH library in Blender. Scan all six northwest openings."""

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

s = bpy.context.scene
deps = bpy.context.evaluated_depsgraph_get()
shell = s.objects["PUSH_Exterior_Shell"]
trim = s.objects.get("PUSH_Northwest_Reveals")
trees = [BVHTree.FromObject(o, deps) for o in (shell, trim) if o]
up = Vector((0, 0, 1))
for first in (17669, 17759, 17849, 17999, 18089, 18179):
    low, high = shell.data.polygons[first], shell.data.polygons[first + 6]
    n = low.normal.copy()
    axis = up.cross(n)
    center = (low.center + high.center) / 2
    for pane in (low, high):
        assert trees[0].ray_cast(pane.center + n, -n)[2] == pane.index
        if trim:
            assert trees[1].ray_cast(pane.center + n, -n)[0] is None
    misses = total = 0
    for i in range(-72, 73):
        for j in range(-87, 88):
            for dx, dz in ((0.0015, 0.0035), (0.0065, 0.0085)):
                pt = center + axis * (i * 0.01 + dx) + up * (j * 0.01 + dz) + n * 0.6
                total += 1
                if not any(
                    tree.ray_cast(pt, -n, 0.81)[0] is not None for tree in trees
                ):
                    misses += 1
    print(first, total, misses)
    if trim:
        assert not misses
