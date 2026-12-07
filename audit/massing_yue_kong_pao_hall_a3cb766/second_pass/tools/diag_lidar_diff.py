"""diag_lidar_diff.py - compare the model's top surface with the 2018 3DEP LiDAR, cell by cell (read-only diag).

Run in the same Blender process after the builder's dry run (nothing is saved), or after opening a saved asset:
  $env:YKP_NPZ = '<ABS pao_lidar_cropped.npz>'; $env:YKP_DIAG_OUT = '<ABS out.txt>'
  python audit/second_pass_rossen_next30/tools/run_blender.py --building <id> --quick -- \
      --python <ABS builder.py> --python <ABS this file> -- <ABS base.blend>
  (or: ... -- <ABS asset.blend> --python <ABS this file>)
Method: LiDAR first returns -> height above grade (187.334 m) -> per step-m cell max and median, in the builder
grid frame (u, v): local = (14, -570) + u (cos t, sin t) + v (-sin t, cos t), t = -1.968 deg. Model top = first hit of
a ray cast straight down at the cell centre against every mesh of the asset collection (miss = 0, grade).
Flags (conservative, robust to edge smear and +-0.3 m registration):
  OVER  model top > max(LiDAR max over the 3x3 neighbourhood) + 0.4   (model has mass the LiDAR does not see)
  UNDER model top < min(LiDAR median over the 3x3 neighbourhood) - 0.5 (LiDAR sees mass the model lacks)
Flagged cells are grouped (4-connected); clusters of >= 2 cells are listed with u/v ranges and mean values.
"""
import math
import os

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

COL = 'Asset_massing_yue_kong_pao_hall_a3cb766'
npz = os.environ['YKP_NPZ']
out = os.environ['YKP_DIAG_OUT']
step = float(os.environ.get('YKP_DIAG_STEP', '1.0'))
U0, U1, V0, V1 = -4.0, 96.0, -2.0, 70.0
t = math.radians(-1.968)
ct, st = math.cos(t), math.sin(t)

d = np.load(npz)
dx, dy = d['x'] - 14.0, d['y'] + 570.0
U = dx * ct + dy * st
V = -dx * st + dy * ct
Hh = d['z_m'] - 187.334
nu, nv = int(round((U1 - U0) / step)), int(round((V1 - V0) / step))
iu = np.floor((U - U0) / step).astype(int)
iv = np.floor((V - V0) / step).astype(int)
m = (iu >= 0) & (iu < nu) & (iv >= 0) & (iv < nv)
cell = iv[m] * nu + iu[m]
hm = Hh[m]
gmax = np.full(nu * nv, np.nan)
gmed = np.full(nu * nv, np.nan)
order = np.lexsort((hm, cell))
cs, hs = cell[order], hm[order]
b = np.flatnonzero(np.diff(cs)) + 1
s0 = np.r_[0, b]
s1 = np.r_[b, len(cs)]
gmax[cs[s0]] = hs[s1 - 1]
gmed[cs[s0]] = hs[(s0 + s1 - 1) // 2]
gmax = gmax.reshape(nv, nu)
gmed = gmed.reshape(nv, nu)

# one BVH of the whole asset in world space
col = bpy.data.collections[COL]
dg = bpy.context.evaluated_depsgraph_get()
verts, polys = [], []
nobj = 0
for ob in col.all_objects:
    if ob.type != 'MESH':
        continue
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    mw = ob.matrix_world
    base = len(verts)
    verts.extend(mw @ v.co for v in me.vertices)
    polys.extend([base + k for k in p.vertices] for p in me.polygons)
    ev.to_mesh_clear()
    nobj += 1
bvh = BVHTree.FromPolygons(verts, polys)

model = np.zeros((nv, nu))
down = Vector((0.0, 0.0, -1.0))
for a in range(nv):
    vc = V0 + (a + 0.5) * step
    for k in range(nu):
        uc = U0 + (k + 0.5) * step
        x = 14.0 + uc * ct - vc * st
        y = -570.0 + uc * st + vc * ct
        hit = bvh.ray_cast(Vector((x, y, 80.0)), down, 200.0)
        if hit[0] is not None:
            model[a, k] = hit[0].z


def neigh(g, fn):
    pad = np.pad(g, 1, constant_values=np.nan)
    stack = np.stack([pad[1 + i:1 + i + nv, 1 + j:1 + j + nu] for i in (-1, 0, 1) for j in (-1, 0, 1)])
    return fn(stack, axis=0)


import warnings
with warnings.catch_warnings():
    warnings.simplefilter('ignore', RuntimeWarning)
    nmax = neigh(gmax, np.nanmax)
    nmin_med = neigh(gmed, np.nanmin)
over = (model > nmax + 0.4) & ~np.isnan(nmax)
under = (model < nmin_med - 0.5) & ~np.isnan(nmin_med)


def clusters(mask):
    seen = np.zeros_like(mask, dtype=bool)
    res = []
    for a in range(nv):
        for k in range(nu):
            if mask[a, k] and not seen[a, k]:
                q, cells = [(a, k)], []
                seen[a, k] = True
                while q:
                    i, j = q.pop()
                    cells.append((i, j))
                    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        p, r = i + di, j + dj
                        if 0 <= p < nv and 0 <= r < nu and mask[p, r] and not seen[p, r]:
                            seen[p, r] = True
                            q.append((p, r))
                if len(cells) >= 2:
                    res.append(cells)
    return sorted(res, key=len, reverse=True)


lines = ['diag_lidar_diff  objects %d  verts %d  polys %d  step %.2f m' % (nobj, len(verts), len(polys), step)]
both = ~np.isnan(gmed) & ((gmed > 2.0) | (model > 2.0))
dd = (model - gmed)[both]
lines.append('cells with LiDAR or model > 2 m: %d; |model - LiDAR median| < 0.3: %.1f%%, < 0.5: %.1f%%, < 1.0: %.1f%%'
             % (dd.size, 100 * np.mean(np.abs(dd) < 0.3), 100 * np.mean(np.abs(dd) < 0.5),
                100 * np.mean(np.abs(dd) < 1.0)))
for name, mask in (('OVER', over), ('UNDER', under)):
    cl = clusters(mask)
    lines.append('%s clusters (>= 2 cells): %d   flagged cells %d' % (name, len(cl), int(mask.sum())))
    for cells in cl[:40]:
        ii = np.array([c[0] for c in cells])
        jj = np.array([c[1] for c in cells])
        lines.append('  %s u %6.1f-%6.1f  v %6.1f-%6.1f  n %3d  model %5.2f  lidar max %5.2f  med %5.2f'
                     % (name, U0 + jj.min() * step, U0 + (jj.max() + 1) * step, V0 + ii.min() * step,
                        V0 + (ii.max() + 1) * step, len(cells), model[ii, jj].mean(), np.nanmean(gmax[ii, jj]),
                        np.nanmean(gmed[ii, jj])))
with open(out, 'w') as f:
    f.write('\n'.join(lines) + '\n')
print('\n'.join('YKP_DIAG ' + s for s in lines))
