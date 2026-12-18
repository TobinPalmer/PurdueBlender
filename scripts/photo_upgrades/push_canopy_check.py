"""Run in Blender with the revised PUSH file open and -- OUTPUT.json."""
import hashlib
import json
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

scene = bpy.context.scene
deps = bpy.context.evaluated_depsgraph_get()
canopy = scene.objects['PUSH_Loading_Canopy']
wall = BVHTree.FromObject(scene.objects['PUSH_Exterior_Shell'], deps)
surface = BVHTree.FromObject(canopy, deps)
bm = bmesh.new()
bm.from_mesh(canopy.evaluated_get(deps).data)
assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
assert min(f.calc_area() for f in bm.faces) > 1e-8 and bm.calc_volume(signed=True) > 0
bm.free()
a, b, c, d = [v.co.copy() for v in canopy.data.vertices[-4:]]
x, y = (b-a).normalized(), (d-a).normalized()
report = dict(sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
              method='Nine stations per edge. Positive embed means the canopy enters the wall.',
              exposed_inset_mm=[], wall_embed_mm=[])
for start, end, normal in [(a, d, x), (a, b, y)]:
    for i in range(1, 10):
        p = start.lerp(end, i/10)
        for z, inset in [(4.25, 12), (4.37, 38), (4.46, -23)]:
            p.z = z
            distance = surface.ray_cast(p-normal, normal)[3]
            measured = (distance-1)*1000
            assert abs(measured-inset) < .2
            report['exposed_inset_mm'].append(round(measured, 3))
for start, end, normal in [(b, c, x), (d, c, y)]:
    for i in range(1, 10):
        p = start.lerp(end, i/10)
        p.z = 4.39
        distance = wall.ray_cast(p-.05*normal, normal)[3]
        embed = (.05-distance)*1000
        assert abs(embed-2) < .2
        report['wall_embed_mm'].append(round(embed, 3))
Path(sys.argv[-1]).write_text(json.dumps(report, indent=2)+'\n')
