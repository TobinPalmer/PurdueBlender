"""flat_view.py <mesh.npz> <points.json> <camera_fit.json> <out_dir> <view> [<view> ...] [--all] [--scale s]
Quick flat-shaded z-buffer view of a mesh dump (diag_mesh_dump.py) through a fitted camera (cam_fit.py conventions:
camera_fit.json params, else the view's `init` in points.json), drawn at the photo size, with object/material edge
lines, and written as <view>_flat.png, <view>_flat_pair.jpg (photo | flat) and <view>_flat_blend.jpg (50 % blend).
Not a render: no textures or lighting model beyond Lambert, glass drawn opaque. For the modeler's geometry checks
between Blender renders only; never used as review evidence. Interior (kept first-pass) objects are skipped unless
--all is given (glass is opaque here, so they cannot be seen anyway).
"""
import json
import math
import os
import re
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cam_fit import NAMES, rot  # noqa: E402

KEEP = re.compile(r'^(Black-box |Classroom worktable|Dance |Entry lobby ceiling soffit|Flexible studio floor|'
                  r'Gallery display wall|Interior floor plate|Lobby pendant|Lobby welcome desk|Music classroom floor|'
                  r'Studio mirror wall|Studio theatre seat)')
OVERRIDE = {'BrickRusset': (0.34, 0.185, 0.10), 'BrickBuff': (0.565, 0.445, 0.296), 'BlueGlass': (0.05, 0.09, 0.12),
            'ClearGlass': (0.08, 0.13, 0.16)}
SUN = np.array([-0.45, -0.75, 0.65])
SUN /= np.linalg.norm(SUN)


def camera(view, pts, fit):
    if view in fit and 'blender_unsqueezed' in fit[view]:   # aspect-fitted record (m_ptf01_aspect): draw un-squeezed
        b = fit[view]['blender_unsqueezed']
        p = [fit[view]['params'].get(n, 0.0) for n in NAMES]
        p[NAMES.index('lens')], p[NAMES.index('sx')], p[NAMES.index('sy')] = b['lens'], b['shift_x'], b['shift_y']
        img = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), b['image'])
        return np.array(p, float), b['size'][0], b['size'][1], img
    V = pts['views'][view]
    W, H = V['size']
    if view in fit:
        p = [fit[view]['params'].get(n, 0.0) for n in NAMES]
    else:
        p = list(V['init']) + [0.0] * (len(NAMES) - len(V['init']))
    return np.array(p, float), W, H, V['image']


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    use_all = '--all' in sys.argv
    scale = float(sys.argv[sys.argv.index('--scale') + 1]) if '--scale' in sys.argv else 1.0
    if '--scale' in sys.argv:
        args.remove(sys.argv[sys.argv.index('--scale') + 1])
    npz, pts_path, fit_path, out = args[:4]
    views = args[4:]
    os.makedirs(out, exist_ok=True)
    D = np.load(npz)
    tri, mat, obj = D['tri'].astype(np.float64), D['mat'], D['obj']
    names = [str(s) for s in D['obj_names']]
    mnames = [str(s) for s in D['mat_names']]
    mcols = D['mat_cols'].astype(np.float64)
    for k, nm in enumerate(mnames):
        for key, c in OVERRIDE.items():
            if key in nm:
                mcols[k] = c
    if not use_all:
        keep = np.array([not KEEP.match(n) for n in names])[obj]
        tri, mat, obj = tri[keep], mat[keep], obj[keep]
    pts = json.load(open(pts_path))
    fit = json.load(open(fit_path)) if os.path.exists(fit_path) else {}
    nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    nl = np.linalg.norm(nrm, axis=1)
    ok = nl > 1e-12
    nrm[ok] /= nl[ok, None]
    for view in views:
        p, W, H, img = camera(view, pts, fit)
        W, H = int(W * scale), int(H * scale)
        R = rot(p[3], p[4], p[5])
        f = p[6] / 36.0 * W
        sx, sy = p[7], p[8]
        C = p[:3]
        pc = (tri.reshape(-1, 3) - C) @ R                       # camera coords (x right, y up, -z forward)
        d = -pc[:, 2]
        px = W / 2 + f * pc[:, 0] / np.maximum(d, 1e-6) - sx * W
        py = H / 2 - f * pc[:, 1] / np.maximum(d, 1e-6) + sy * W
        px, py, d = px.reshape(-1, 3), py.reshape(-1, 3), d.reshape(-1, 3)
        # two-sided Lambert, normal turned toward the camera
        cen = tri.mean(axis=1)
        nn = nrm.copy()
        flip = np.einsum('ij,ij->i', nn, C - cen) < 0
        nn[flip] *= -1
        shade = 0.45 + 0.55 * np.clip(nn @ SUN, 0, 1)
        rgb = np.clip(mcols[mat], 0, 1) ** (1 / 2.2) * shade[:, None]
        rgb = (np.clip(rgb, 0, 1) * 255).astype(np.uint8)
        # background: sky / ground from the per-pixel ray direction
        yy, xx = np.mgrid[0:H, 0:W] + 0.5
        dirc = np.stack([(xx - W / 2 + sx * W) / f, -(yy - H / 2 - sy * W) / f, -np.ones_like(xx)], axis=-1)
        dz = (dirc @ R.T)[..., 2]
        image = np.where((dz < 0)[..., None], np.array([118, 122, 112], np.uint8), np.array([186, 206, 228], np.uint8))
        image = image.astype(np.uint8)
        zbuf = np.zeros((H, W))
        ibuf = np.full((H, W), -1, np.int64)
        good = (d.min(axis=1) > 0.3)
        x0 = np.floor(px.min(axis=1)).clip(0, W - 1)
        x1 = np.ceil(px.max(axis=1)).clip(0, W - 1)
        y0 = np.floor(py.min(axis=1)).clip(0, H - 1)
        y1 = np.ceil(py.max(axis=1)).clip(0, H - 1)
        good &= (px.max(axis=1) >= 0) & (px.min(axis=1) < W) & (py.max(axis=1) >= 0) & (py.min(axis=1) < H)
        skipped = int((d.min(axis=1) <= 0.3).sum())
        iz = 1.0 / np.maximum(d, 1e-6)
        key = obj * 1000 + mat
        for i in np.flatnonzero(good):
            a0, a1, b0, b1 = int(x0[i]), int(x1[i]), int(y0[i]), int(y1[i])
            X, Y = np.meshgrid(np.arange(a0, a1 + 1) + 0.5, np.arange(b0, b1 + 1) + 0.5)
            (u0, u1, u2), (v0, v1, v2) = px[i], py[i]
            den = (v1 - v2) * (u0 - u2) + (u2 - u1) * (v0 - v2)
            if abs(den) < 1e-9:
                continue
            l0 = ((v1 - v2) * (X - u2) + (u2 - u1) * (Y - v2)) / den
            l1 = ((v2 - v0) * (X - u2) + (u0 - u2) * (Y - v2)) / den
            l2 = 1.0 - l0 - l1
            m = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
            if not m.any():
                continue
            z = l0 * iz[i, 0] + l1 * iz[i, 1] + l2 * iz[i, 2]
            sub = zbuf[b0:b1 + 1, a0:a1 + 1]
            upd = m & (z > sub)
            sub[upd] = z[upd]
            image[b0:b1 + 1, a0:a1 + 1][upd] = rgb[i]
            ibuf[b0:b1 + 1, a0:a1 + 1][upd] = key[i]
        edge = np.zeros((H, W), bool)
        edge[:, :-1] |= ibuf[:, :-1] != ibuf[:, 1:]
        edge[:-1, :] |= ibuf[:-1, :] != ibuf[1:, :]
        image[edge] = (image[edge] * 0.35).astype(np.uint8)
        flat = Image.fromarray(image)
        flat.save(os.path.join(out, view + '_flat.png'))
        photo = Image.open(img).convert('RGB').resize((W, H))
        Image.blend(photo, flat, 0.5).save(os.path.join(out, view + '_flat_blend.jpg'), quality=88)
        pair = Image.new('RGB', (2 * W + 10, H), (255, 255, 255))
        pair.paste(photo, (0, 0))
        pair.paste(flat, (W + 10, 0))
        if pair.width > 1600:
            pair = pair.resize((1600, int(pair.height * 1600 / pair.width)), Image.LANCZOS)
        pair.save(os.path.join(out, view + '_flat_pair.jpg'), quality=88)
        print(view, 'size', (W, H), 'triangles', int(good.sum()), 'skipped_near', skipped,
              'cam', ' '.join('%s=%.3f' % kv for kv in zip(NAMES, p)))


if __name__ == '__main__':
    main()
