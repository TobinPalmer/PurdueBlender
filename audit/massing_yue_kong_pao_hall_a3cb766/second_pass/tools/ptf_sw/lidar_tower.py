import math
import numpy as np
d = np.load(r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_yue_kong_pao_hall_a3cb766\refs\helper_geo\pao_lidar_cropped.npz')
T = math.radians(-1.968); CT, ST = math.cos(T), math.sin(T)
x, y, z, c = d['x'], d['y'], d['z_m'], d['cls']
u = CT * (x - 14) + ST * (y + 570); v = -ST * (x - 14) + CT * (y + 570)
g = np.median(z[(c == 2) & (u > -15) & (u < 0) & (v > 0) & (v < 20)])
h = z - g
print('ground', round(g, 2), 'n', int(((c == 2) & (u > -15) & (u < 0) & (v > 0) & (v < 20)).sum()))
U0, U1, V0, V1, S = -4.0, 8.0, 22.0, 42.0, 0.5
nu, nv = int((U1 - U0) / S), int((V1 - V0) / S)
G = np.full((nv, nu), np.nan)
m = (u >= U0) & (u < U1) & (v >= V0) & (v < V1)
for uu, vv, hh in zip(u[m], v[m], h[m]):
    i, j = int((vv - V0) / S), int((uu - U0) / S)
    if np.isnan(G[i, j]) or hh > G[i, j]:
        G[i, j] = hh
def ch(a):
    if np.isnan(a): return ' '
    if a < 1: return '.'
    if 11.5 <= a < 13.2: return 'b'
    if 13.2 <= a < 14.3: return 'c'
    if 14.3 <= a < 15.4: return 't'
    if 15.4 <= a < 16.8: return 'm'
    if a >= 20: return 'A'
    return str(min(9, int(a // 2)))
print('     u: ' + ''.join('%-2s' % ('|' if abs((U0 + j * S) % 2) < 1e-6 else '') for j in range(nu))[:nu] )
for i in range(nv - 1, -1, -1):
    print('v %5.1f ' % (V0 + i * S) + ''.join(ch(a) for a in G[i]))
print('cols u from', U0, 'step', S)
for vv in (30.0, 33.0, 36.0):
    i = int((vv - V0) / S)
    print('v', vv, ' '.join('%.1f' % a if not np.isnan(a) else 'nan' for a in G[i]))
for uu in (0.0, 1.5, 3.0):
    j = int((uu - U0) / S)
    print('u', uu, ' '.join('%.1f' % a if not np.isnan(a) else 'nan' for a in G[:, j]))
