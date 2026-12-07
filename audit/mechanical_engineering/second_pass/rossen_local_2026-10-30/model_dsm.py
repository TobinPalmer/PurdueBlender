"""Ray-cast the saved asset from above on the LiDAR comparison grid (local frame, 0.5 m) and save a model DSM.
    blender -b <asset.blend> --python model_dsm.py -- <out.npy>
Grid: x -60..70, y -40..65, cell centres, row 0 = north edge (same as lidar_compare.py)."""
import bpy, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
out = sys.argv[sys.argv.index('--') + 1]
dg = bpy.context.evaluated_depsgraph_get()
trees = []
for o in bpy.data.collections['Asset_mechanical_engineering'].all_objects:
    if o.type in ('MESH', 'FONT'):
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        vs = [o.matrix_world @ v.co for v in me.vertices]
        ps = [tuple(p.vertices) for p in me.polygons]
        if ps:
            trees.append(BVHTree.FromPolygons(vs, ps))
        oe.to_mesh_clear()
res = 0.5
xs = np.arange(-60 + res / 2, 70, res)
ys = np.arange(65 - res / 2, -40, -res)
g = np.full((len(ys), len(xs)), np.nan)
for i, y in enumerate(ys):
    for j, x in enumerate(xs):
        best = None
        for t in trees:
            hit = t.ray_cast(Vector((x, y, 200)), Vector((0, 0, -1)))
            if hit[0] is not None and (best is None or hit[0].z > best):
                best = hit[0].z
        if best is not None:
            g[i, j] = best
np.save(out, g)
print('DSM', np.nanmin(g), np.nanmax(g))
