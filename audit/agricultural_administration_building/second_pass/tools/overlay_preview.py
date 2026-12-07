"""DIAGNOSTIC ONLY (not a Blender render): flat-shaded painter's projection of exported triangles
(probe_export_tris.py .npz) through the fitted reference cameras of research viewpoint_log.json,
compared with the reference photo.  Used for fast layout checks while main-lane Cycles jobs wait.

  python overlay_preview.py <tris.npz> <out_dir> [--views S03,S07,S08,S09] [--tag r01]
Writes <out_dir>/<tag>_<SID>_model.png, _blend.png (50/50 over the photo), _edges.png (model object
boundaries drawn on the photo) and _side.png (photo | model).
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
BID = 'agricultural_administration_building'
CACHE = os.path.join(os.path.dirname(REPO), 'cache', BID)
VIEWLOG = os.path.join(REPO, 'research', 'second_pass', 'buildings', BID, 'viewpoint_log.json')
SRC = os.path.join(REPO, 'audit', BID, 'second_pass', 'sources')
PHOTOS = {
    'S03': os.path.join(SRC, 'photo_purdue_ag_north_elevation.jpg'),
    'S07': os.path.join(SRC, 'photo_purdue_stories_2023_east_entry.jpg'),
    'S08': os.path.join(CACHE, 'refs', 'helper2_external', 'agad_flickr_courthouselover_53919953823.jpg'),
    'S09': os.path.join(CACHE, 'refs', 'helper2_external', 'agad_flickr_jacistarkey_9403214551.jpg'),
}
COLORS = [('Base_Panels', (95, 48, 38)), ('Brick', (150, 72, 52)), ('Cornice', (222, 212, 192)),
          ('Limestone', (210, 200, 180)), ('GIS_outline', (200, 192, 172)), ('Ashlar', (200, 192, 172)),
          ('Window_Frames', (55, 45, 38)), ('Glass', (45, 62, 80)), ('Interior', (18, 18, 20)),
          ('Blinds', (232, 222, 196)), ('Doors', (70, 56, 42)), ('Vents_Dark', (40, 40, 42)),
          ('Vents_White', (240, 240, 240)), ('Roof', (112, 118, 124)), ('Deck', (40, 40, 46)),
          ('Rails', (185, 185, 190))]
LIGHT = np.array([0.45, -0.55, 0.70])
LIGHT = LIGHT / np.linalg.norm(LIGHT)


def color_of(name):
    for key, c in COLORS:
        if key in name:
            return c
    return (255, 0, 255)


def subdivide(V, T, max_edge=0.9):
    """Split triangles with an edge longer than max_edge (painter's sort needs small primitives)."""
    tris = V[T]                                   # M x 3 x 3
    out = []
    for _ in range(12):
        e = np.stack([np.linalg.norm(tris[:, 1] - tris[:, 0], axis=1),
                      np.linalg.norm(tris[:, 2] - tris[:, 1], axis=1),
                      np.linalg.norm(tris[:, 0] - tris[:, 2], axis=1)], 1)
        big = e.max(1) > max_edge
        out.append(tris[~big])
        tris = tris[big]
        if len(tris) == 0:
            break
        k = e[big].argmax(1)                      # longest edge index: (0-1), (1-2), (2-0)
        a = tris[np.arange(len(tris)), k]
        b = tris[np.arange(len(tris)), (k + 1) % 3]
        c = tris[np.arange(len(tris)), (k + 2) % 3]
        m = (a + b) / 2
        tris = np.concatenate([np.stack([a, m, c], 1), np.stack([m, b, c], 1)])
    out.append(tris)
    return np.concatenate(out)


def rot(deg):
    rx, ry, rz = np.radians(deg)
    X = np.array([[1, 0, 0], [0, math.cos(rx), -math.sin(rx)], [0, math.sin(rx), math.cos(rx)]])
    Y = np.array([[math.cos(ry), 0, math.sin(ry)], [0, 1, 0], [-math.sin(ry), 0, math.cos(ry)]])
    Z = np.array([[math.cos(rz), -math.sin(rz), 0], [math.sin(rz), math.cos(rz), 0], [0, 0, 1]])
    return Z @ Y @ X


def project(P, fit):
    W, H = fit['image_size']
    S = max(W, H)
    R = rot(fit['rotation_euler_xyz_deg'])
    pc = (P - np.array(fit['location_xyz_m'])) @ R
    depth = -pc[..., 2]
    k = fit['focal_length_mm'] / fit.get('sensor_width_mm', 36.0)
    with np.errstate(divide='ignore', invalid='ignore'):
        u = k * pc[..., 0] / depth + fit['shift_x']
        v = k * pc[..., 1] / depth + fit['shift_y']
    return np.stack([W / 2 + u * S, H / 2 - v * S], -1), depth


def draw(npz_path, sid, fit):
    D = np.load(npz_path)
    W, H = fit['image_size']
    prims, cols, ids = [], [], []
    names = sorted(k[2:] for k in D.files if k.startswith('v_'))
    for i, nm in enumerate(names):
        tris = subdivide(D['v_' + nm].astype(np.float64), D['t_' + nm])
        n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        shade = 0.55 + 0.45 * np.abs(n @ LIGHT)
        prims.append(tris)
        cols.append(np.clip(np.array(color_of(nm))[None, :] * shade[:, None], 0, 255))
        ids.append(np.full(len(tris), i + 1))
    tris, cols, ids = np.concatenate(prims), np.concatenate(cols), np.concatenate(ids)
    xy, depth = project(tris, fit)
    ok = (depth > 0.3).all(1) & np.isfinite(xy).all((1, 2))
    ok &= (xy[..., 0].max(1) > -50) & (xy[..., 0].min(1) < W + 50) & (xy[..., 1].max(1) > -50) & (xy[..., 1].min(1) < H + 50)
    order = np.argsort(-depth[ok].mean(1))
    xy, cols, ids = xy[ok][order], cols[ok][order], ids[ok][order]
    model = Image.new('RGB', (W, H), (0, 0, 0))
    idimg = Image.new('I', (W, H), 0)
    dm, di = ImageDraw.Draw(model), ImageDraw.Draw(idimg)
    for p, c, j in zip(xy, cols.astype(int), ids):
        pts = [tuple(q) for q in p]
        dm.polygon(pts, fill=tuple(c))
        di.polygon(pts, fill=int(j))
    return model, np.array(idimg), names


def main():
    npz, out = sys.argv[1], sys.argv[2]
    views = sys.argv[sys.argv.index('--views') + 1].split(',') if '--views' in sys.argv else list(PHOTOS)
    tag = sys.argv[sys.argv.index('--tag') + 1] if '--tag' in sys.argv else 'model'
    with open(VIEWLOG, encoding='utf-8') as fh:
        fits = {v['source_id']: v['blender_camera_fit'] for v in json.load(fh)['viewpoints']
                if v.get('blender_camera_fit')}
    os.makedirs(out, exist_ok=True)
    for sid in views:
        fit = fits[sid]
        W, H = fit['image_size']
        photo = Image.open(PHOTOS[sid]).convert('RGB')
        if abs(photo.size[0] / photo.size[1] - W / H) > 0.01:
            print('WARNING %s photo aspect %s vs fit %s' % (sid, photo.size, (W, H)))
        photo = photo.resize((W, H), Image.LANCZOS)
        model, idb, names = draw(npz, sid, fit)
        mask = idb > 0
        pa, ma = np.asarray(photo).astype(float), np.asarray(model).astype(float)
        blend = pa.copy()
        blend[mask] = 0.5 * pa[mask] + 0.5 * ma[mask]
        edge = np.zeros_like(mask)
        edge[:, 1:] |= idb[:, 1:] != idb[:, :-1]
        edge[1:, :] |= idb[1:, :] != idb[:-1, :]
        ed = pa.copy()
        ed[edge] = (255, 255, 0)
        sky = ~mask
        mo = ma.copy()
        mo[sky] = (190, 205, 220)
        base = os.path.join(out, '%s_%s' % (tag, sid))
        Image.fromarray(mo.astype(np.uint8)).save(base + '_model.png')
        Image.fromarray(blend.astype(np.uint8)).save(base + '_blend.png')
        Image.fromarray(ed.astype(np.uint8)).save(base + '_edges.png')
        side = Image.new('RGB', (2 * W, H))
        side.paste(photo, (0, 0))
        side.paste(Image.fromarray(mo.astype(np.uint8)), (W, 0))
        side.save(base + '_side.png')
        print(sid, 'done', base)


if __name__ == '__main__':
    main()
