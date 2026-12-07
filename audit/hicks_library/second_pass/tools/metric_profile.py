# Hicks Library second pass - photo luminance profiles along metric lines (box frame) in the hi-res PHYS23 photo,
# projected through the CAM08 radial_zb fit. Prints values + strongest edges so positions can be read in metres.
# python metric_profile.py PHOTO [dE dN]
import sys, math
import numpy as np
from PIL import Image
PH = sys.argv[1]
dE = float(sys.argv[2]) if len(sys.argv) > 2 else 0.72
dN = float(sys.argv[3]) if len(sys.argv) > 3 else 1.15
im = np.asarray(Image.open(PH).convert('RGB')).astype(np.float32); H0, W0 = im.shape[:2]
LUM = im @ np.array((0.299, 0.587, 0.114), np.float32)
f = 253.47 * W0 / 616.0; K1 = 0.21917233392660534; cx, cy = W0 / 2.0, H0 / 2.0
C = np.array((16.7506, 9.797, 0.7765)); ea, eb, eg = 1.6928096676614828, -0.0012843262622767686, 2.3479911006190566
def rot(ax, t):
    c, s = math.cos(t), math.sin(t)
    return {'x': np.array(((1, 0, 0), (0, c, -s), (0, s, c))), 'y': np.array(((c, 0, s), (0, 1, 0), (-s, 0, c))),
            'z': np.array(((c, -s, 0), (s, c, 0), (0, 0, 1)))}[ax]
R = rot('z', eg) @ rot('y', eb) @ rot('x', ea)
def pj(P):
    q = R.T @ (np.array(P, float) - C); xu, yu = q[0] / -q[2], q[1] / -q[2]; k = 1 + K1 * (xu * xu + yu * yu)
    return cx + f * xu * k - 0.5, cy - f * yu * k - 0.5
def samp(u, v):
    x0, y0 = int(math.floor(u)), int(math.floor(v)); fx, fy = u - x0, v - y0
    if not (0 <= x0 < W0 - 1 and 0 <= y0 < H0 - 1):
        return float('nan')
    a = LUM[y0, x0] * (1 - fx) + LUM[y0, x0 + 1] * fx; b = LUM[y0 + 1, x0] * (1 - fx) + LUM[y0 + 1, x0 + 1] * fx
    return a * (1 - fy) + b * fy
E, N = 13.13, 6.35
PROF = [  # name, point(s), s0, s1, step
    ('eslot_face_z2.25', lambda s: (E, s, 2.25), -7.0, -3.0, 0.02),
    ('eslot_face_z2.05', lambda s: (E, s, 2.05), -7.0, -3.0, 0.02),
    ('eslot_face_y-5.0_z', lambda s: (E, -5.0, s), 1.5, 3.0, 0.01),
    ('eslot_face_y-4.3_z', lambda s: (E, -4.3, s), 1.5, 3.0, 0.01),
    ('erec_sf_z1.6', lambda s: (E - dE, s, 1.6), -2.6, 4.0, 0.02),
    ('erec_sf_z2.2', lambda s: (E - dE, s, 2.2), -2.6, 4.0, 0.02),
    ('erec_sf_y0.5_z', lambda s: (E - dE, 0.5, s), 1.6, 2.6, 0.01),
    ('erec_face_y1.0_z', lambda s: (E, 1.0, s), 2.2, 3.0, 0.01),
    ('erec_jamb_z1.6_x', lambda s: (s, -2.42, 1.6), E - 1.2, E, 0.01),
    ('nface_z2.0', lambda s: (s, N, 2.0), -9.0, 8.8, 0.04),
    ('nsf_z1.8', lambda s: (s, N - dN, 1.8), -9.0, 8.8, 0.04),
    ('nface_x2.0_z', lambda s: (2.0, N, s), 1.8, 3.0, 0.01),
    ('nface_x-4.0_z', lambda s: (-4.0, N, s), 1.8, 3.0, 0.01),
]
for name, fn, s0, s1, st in PROF:
    ss = np.arange(s0, s1 + 1e-9, st); vals = np.array([samp(*pj(fn(s))) for s in ss])
    uv0, uv1 = pj(fn(s0)), pj(fn(s1))
    k = max(1, int(round(0.05 / st))) if st < 0.05 else 1
    sm = np.convolve(np.nan_to_num(vals), np.ones(3) / 3, mode='same'); g = np.abs(np.gradient(sm))
    idx = [i for i in range(2, len(g) - 2) if g[i] == max(g[i - 2:i + 3]) and g[i] > 2.5]
    idx = sorted(idx, key=lambda i: -g[i])[:10]
    print('== %s  px %s -> %s' % (name, tuple(round(c) for c in uv0), tuple(round(c) for c in uv1)))
    print('  vals@%.2f: ' % (st * k) + ' '.join('%d' % v if v == v else '-' for v in vals[::k]))
    print('  edges: ' + ', '.join('%.2f(%s%d)' % (ss[i], '+' if sm[min(i + 1, len(sm) - 1)] > sm[i - 1] else '-', g[i])
                                  for i in sorted(idx)))
