"""Offline flat-shaded preview of a geometry probe (.npz from mthw_geom_probe.py), numpy + PIL only (no Blender).

Per-pixel z-buffer (barycentric rasterisation at 2x supersampling, perspective-correct depth), one flat colour per
triangle = viewport colour (sRGB) x a simple directional shade. NOT an official render and never used as review
evidence: it only lets the modeler catch gross geometry errors while the official build/render job waits in the main
queue. (The first version used a painter's algorithm, which drew slivers of large wall triangles over small details.)

Usage:
  python geom_preview.py <in.npz> <out.png> persp <views_match.json> <view name> [photo to place on the left]
  python geom_preview.py <in.npz> <out.png> ortho <S|E|N|W> <h0> <z0> <h1> <z1> <px per m>
     (h = horizontal image coordinate in metres: S x, N -x, E y, W -y)
"""
import json
import sys

import numpy as np
from PIL import Image, ImageDraw


def srgb(c):
    c = np.clip(c, 0.0, 1.0)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def unit(v):
    return v / np.linalg.norm(v)


def tri_colours(V, T, M, cols, eye_of, light):
    p0, p1, p2 = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    n = np.cross(p1 - p0, p2 - p0)
    ln = np.linalg.norm(n, axis=1)
    ok = ln > 1e-12
    n[ok] /= ln[ok, None]
    e = eye_of((p0 + p1 + p2) / 3.0)
    n[(n * e).sum(1) < 0] *= -1                       # two-sided: shade the side that faces the eye
    s = 0.40 + 0.60 * np.clip((n * light).sum(1), 0.0, 1.0)
    return np.clip(srgb(cols[M]) * s[:, None], 0, 1), ok


def paint(P, depth, rgb, ok, W, H, ss=2, bg=(196, 212, 230), pre=None, persp_z=True):
    """Z-buffer rasteriser. P (n, 3, 2) pixel coordinates, depth (n, 3) per-vertex depth (> 0 for persp)."""
    img = Image.new('RGB', (W * ss, H * ss), bg)
    if pre:
        pre(ImageDraw.Draw(img), ss)
    cbuf = np.array(img)
    zbuf = np.full((H * ss, W * ss), np.inf, np.float64)
    rgb8 = (rgb * 255).astype(np.uint8)
    Q = P * ss
    Hs, Ws = H * ss, W * ss
    for i in np.nonzero(ok)[0]:
        q = Q[i]
        x0, x1 = max(int(np.floor(q[:, 0].min())), 0), min(int(np.ceil(q[:, 0].max())), Ws - 1)
        y0, y1 = max(int(np.floor(q[:, 1].min())), 0), min(int(np.ceil(q[:, 1].max())), Hs - 1)
        if x1 < x0 or y1 < y0:
            continue
        (ax, ay), (bx, by), (cx, cy) = q
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-9:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        l1 = ((by - cy) * (X - cx) + (cx - bx) * (Y - cy)) / den
        l2 = ((cy - ay) * (X - cx) + (ax - cx) * (Y - cy)) / den
        l3 = 1.0 - l1 - l2
        inside = (l1 >= -1e-6) & (l2 >= -1e-6) & (l3 >= -1e-6)
        if not inside.any():
            continue
        za, zb, zc = depth[i]
        z = 1.0 / (l1 / za + l2 / zb + l3 / zc) if persp_z else l1 * za + l2 * zb + l3 * zc
        sub = zbuf[y0:y1 + 1, x0:x1 + 1]
        upd = inside & (z < sub)
        sub[upd] = z[upd]
        cbuf[y0:y1 + 1, x0:x1 + 1][upd] = rgb8[i]
    return Image.fromarray(cbuf).resize((W, H), Image.LANCZOS)


def persp(V, T, M, cols, cam):
    loc, tgt = np.array(cam['loc'], float), np.array(cam['target'], float)
    W, H = cam['res']
    f = unit(tgt - loc)
    r = unit(np.cross(f, [0.0, 0.0, 1.0]))
    u = np.cross(r, f)
    fpx = cam['lens'] / 36.0 * W                     # Blender sensor 36 mm, AUTO fit = width for landscape

    def proj(X):
        d = X - loc
        zc = d @ f
        return np.stack([W / 2 + fpx * (d @ r) / zc, H / 2 - fpx * (d @ u) / zc], -1), zc

    P2, zc = proj(V)
    P, Z = P2[T], zc[T]
    ok_v = (Z > 0.3).all(1)
    inb = ~((P[:, :, 0] < 0).all(1) | (P[:, :, 0] > W).all(1) | (P[:, :, 1] < 0).all(1) | (P[:, :, 1] > H).all(1))
    light = unit(-f + np.array([0, 0, 0.9]) - 0.35 * r)
    rgb, ok = tri_colours(V, T, M, cols, lambda c: (loc - c) / np.linalg.norm(loc - c, axis=1)[:, None], light)
    # ground: far horizon band + a 600 m quad, drawn first
    g = np.array([[loc[0] - 300, loc[1] - 300, 0], [loc[0] + 300, loc[1] - 300, 0],
                  [loc[0] + 300, loc[1] + 300, 0], [loc[0] - 300, loc[1] + 300, 0]], float)
    gp, gz = proj(g)

    def ground(dr, ss):
        if (gz > 0).all():
            dr.polygon([tuple(p * ss) for p in gp], fill=(118, 128, 104))
    return paint(P, Z, rgb, ok & ok_v & inb, W, H, pre=ground)


def ortho(V, T, M, cols, face, h0, z0, h1, z1, ppm):
    ax = {'S': (V[:, 0], V[:, 1], (0, -1, 0)), 'N': (-V[:, 0], -V[:, 1], (0, 1, 0)),
          'E': (V[:, 1], -V[:, 0], (1, 0, 0)), 'W': (-V[:, 1], V[:, 0], (-1, 0, 0))}[face]
    h, dep, eye = ax[0], ax[1], np.array(ax[2], float)
    W, H = int((h1 - h0) * ppm), int((z1 - z0) * ppm)
    P = np.stack([(h - h0) * ppm, (z1 - V[:, 2]) * ppm], -1)[T]
    side = np.cross([0.0, 0.0, 1.0], eye)
    light = unit(eye + np.array([0, 0, 0.9]) + 0.35 * side)
    rgb, ok = tri_colours(V, T, M, cols, lambda c: np.broadcast_to(eye, c.shape), light)
    D = dep[T]
    return paint(P, D - D.min() + 1.0, rgb, ok, W, H, persp_z=False)


def main():
    a = sys.argv[1:]
    d = np.load(a[0])
    V, T, M, cols = d['V'].astype(np.float64), d['T'], d['M'], d['cols']
    if a[2] == 'persp':
        cam = json.load(open(a[3], encoding='utf-8'))['views'][a[4]]
        img = persp(V, T, M, cols, cam)
        if len(a) > 5:
            ph = Image.open(a[5]).convert('RGB').resize(img.size, Image.LANCZOS)
            both = Image.new('RGB', (img.width * 2 + 8, img.height), (255, 255, 255))
            both.paste(ph, (0, 0))
            both.paste(img, (img.width + 8, 0))
            img = both
    else:
        img = ortho(V, T, M, cols, a[3], *[float(x) for x in a[4:9]])
    img.save(a[1])
    print('wrote', a[1], img.size)


if __name__ == '__main__':
    main()
