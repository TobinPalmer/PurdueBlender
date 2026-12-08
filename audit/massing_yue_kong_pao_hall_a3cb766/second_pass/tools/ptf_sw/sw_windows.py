"""Print SW-wall window corners (u, v, z) from the mesh dump (scratch). usage: sw_windows.py npz"""
import sys
import numpy as np

T = np.radians(-1.968)
CT, ST = np.cos(T), np.sin(T)
D = np.load(sys.argv[1])
tri = D['tri'].astype(np.float64)
names = [str(s) for s in D['obj_names']]
obj = D['obj']
gid = names.index('YKPAO_SouthWing_Glass')
v = tri[obj == gid].reshape(-1, 3)
dx, dy = v[:, 0] - 14.0, v[:, 1] + 570.0
u = CT * dx + ST * dy
w = -ST * dx + CT * dy
m = (u < 7.5) & (v[:, 2] > 1.0)
P = np.unique(np.round(np.stack([u[m], w[m], v[m, 2]], 1), 3), axis=0)
print('glass verts on SW wall', len(P), 'u', P[:, 0].min(), P[:, 0].max(), 'v', P[:, 1].min(), P[:, 1].max(),
      'z', P[:, 2].min(), P[:, 2].max())
# wall direction from a line fit in (u, v)
c = P[:, :2].mean(0)
_, _, vt = np.linalg.svd(P[:, :2] - c)
dirn = vt[0] if vt[0][1] > 0 else -vt[0]          # pointing north
s = (P[:, :2] - c) @ dirn
print('wall dir (u, v)', np.round(dirn, 4), 'centre', np.round(c, 3))
order = np.sort(np.unique(np.round(s, 2)))
groups, cur = [], [order[0]]
for a in order[1:]:
    if a - cur[-1] > 0.6:
        groups.append(cur)
        cur = [a]
    else:
        cur.append(a)
groups.append(cur)
for g in groups:
    s0, s1 = g[0], g[-1]
    for ss in (s0, s1):
        p = c + ss * dirn
        print(f'  s {ss:7.2f}  u {p[0]:8.3f}  v {p[1]:8.3f}')
