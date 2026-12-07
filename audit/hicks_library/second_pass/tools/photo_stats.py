# Hicks Library second pass - colour statistics (photo vs warped render, same pixels) and a vertical control-joint
# search on the E face, both through the CAM08 radial_zb fit.  python photo_stats.py PHOTO WARPED_RENDER
import sys, math
import numpy as np
from PIL import Image
ph = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32)
rd = np.asarray(Image.open(sys.argv[2]).convert('RGB').resize((ph.shape[1], ph.shape[0]))).astype(np.float32)
H0, W0 = ph.shape[:2]
f = 253.47 * W0 / 616.0; K1 = 0.21917233392660534; cx, cy = W0 / 2.0, H0 / 2.0
C = np.array((16.7506, 9.797, 0.7765)); ea, eb, eg = 1.6928096676614828, -0.0012843262622767686, 2.3479911006190566
def rot(ax, t):
    c, s = math.cos(t), math.sin(t)
    return {'x': np.array(((1, 0, 0), (0, c, -s), (0, s, c))), 'y': np.array(((c, 0, s), (0, 1, 0), (-s, 0, c))),
            'z': np.array(((c, -s, 0), (s, c, 0), (0, 0, 1)))}[ax]
R = rot('z', eg) @ rot('y', eb) @ rot('x', ea)
def pj(P):
    q = R.T @ (np.asarray(P, float) - C); xu, yu = q[0] / -q[2], q[1] / -q[2]; k = 1 + K1 * (xu * xu + yu * yu)
    return int(cx + f * xu * k), int(cy - f * yu * k)
lin = lambda c: np.where(c / 255.0 <= 0.04045, c / 255.0 / 12.92, ((c / 255.0 + 0.055) / 1.055) ** 2.4)
def stats(name, pix):
    pix = [(u, v) for u, v in pix if 0 <= u < W0 and 0 <= v < H0]
    a = np.array([ph[v, u] for u, v in pix]); b = np.array([rd[v, u] for u, v in pix])
    out = []
    for lab, x in (('photo', a), ('render', b)):
        L = x @ np.array((0.299, 0.587, 0.114)); med = np.median(x, axis=0)
        out.append((lab, med, L.std() / max(L.mean(), 1e-6)))
    rat = lin(out[0][1]) / np.maximum(lin(out[1][1]), 1e-6)
    print('%-14s n=%5d  photo med %s cv %.2f | render med %s cv %.2f | lin ratio p/r %s' % (
        name, len(pix), tuple(int(c) for c in out[0][1]), out[0][2], tuple(int(c) for c in out[1][1]), out[1][2],
        tuple(round(float(r), 3) for r in rat)))
E, N = 13.13, 6.35
grid = lambda a0, a1, b0, b1, st: [(a, b) for a in np.arange(a0, a1, st) for b in np.arange(b0, b1, st)]
stats('Ewall_upper', [pj((E, y, z)) for y, z in grid(-7.3, 4.6, 2.9, 4.55, 0.03)])
stats('Ewall_slotband', [pj((E, y, z)) for y, z in grid(-7.3, -6.2, 1.8, 2.8, 0.02)])
stats('Nwall_upper', [pj((x, N, z)) for x, z in grid(4.0, 12.9, 2.9, 4.55, 0.03)])
for nm, (l, t, r, b) in (('berm_E_sunlit', (720, 690, 880, 760)), ('berm_SE_toe', (360, 900, 680, 1040)),
                         ('berm_hipmid', (820, 780, 1120, 990)), ('roof_coping', (380, 400, 600, 430))):
    stats(nm, [(u, v) for u in range(l, r, 2) for v in range(t, b, 2)])
# vertical control-joint search on the E face: column means over z 2.9..4.5, high-passed, strongest dark dips
ys = np.arange(-7.5, 4.75, 0.01); prof = []
for y in ys:
    vals = []
    for z in np.arange(2.9, 4.5, 0.02):
        u, v = pj((E, y, z))
        if 0 <= u < W0 and 0 <= v < H0:
            vals.append(ph[v, u] @ np.array((0.299, 0.587, 0.114)))
    prof.append(np.mean(vals) if vals else np.nan)
prof = np.array(prof); k = 31
bg = np.convolve(np.nan_to_num(prof), np.ones(k) / k, mode='same'); hp = prof - bg
idx = [i for i in range(k, len(hp) - k) if hp[i] == min(hp[i - 4:i + 5])]
idx = sorted(idx, key=lambda i: hp[i])[:12]
print('E-face dark vertical dips (y, depth):', ', '.join('%.2f(%.1f)' % (ys[i], hp[i]) for i in sorted(idx)))
print('px of y=-7.5/0/4.7 at z=3.7:', pj((E, -7.5, 3.7)), pj((E, 0, 3.7)), pj((E, 4.7, 3.7)))
