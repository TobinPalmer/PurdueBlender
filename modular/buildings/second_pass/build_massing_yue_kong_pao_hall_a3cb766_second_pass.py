"""Yue-Kong Pao Hall (massing_yue_kong_pao_hall_a3cb766) - second-pass exterior builder (Rossen next30).

Run through the throttled wrapper (Cycles project):
  python audit/second_pass_rossen_next30/tools/run_blender.py --building massing_yue_kong_pao_hall_a3cb766 -- \
      --python modular/buildings/second_pass/build_massing_yue_kong_pao_hall_a3cb766_second_pass.py -- <ABS base.blend> [<ABS out.blend>]
Without <out.blend> it is a dry run (builds, reports, saves nothing).

Base: first-pass asset sha256 b7b9c7be7aba... (cache copy assets/baseline_b7b9c7be7aba.blend). All 275 first-pass
exterior objects are deleted; the 88 interior objects (KEEP regex) are kept, a few moved/re-meshed where they broke
through the new envelope (logged in change_log.md). Geometry is generated in the building grid frame (u, v) and baked
into campus-local XY: local = (14, -570) + u*(cos t, sin t) + v*(-sin t, cos t), t = -1.968 deg (GIS edge fit).
Evidence: research/second_pass/buildings/<id>/ (lead) and audit/<id>/second_pass/modeler_measurements.md.
Parts: _part2.py (south wing facades), _part3.py (towers, upper volumes, north side, roofs).
"""
import importlib.util
import math
import os
import re
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
BID = 'massing_yue_kong_pao_hall_a3cb766'
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if not argv:
    raise SystemExit('usage: ... -- <ABS base.blend> [<ABS out.blend>]')
BASE = os.path.abspath(argv[0])
OUT = os.path.abspath(argv[1]) if len(argv) > 1 else None


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


K = load('sp_kit', os.path.join(REPO, 'scripts', 'second_pass', 'sp_kit.py'))
# revision copies (..._second_pass_rNN.py) load the matching ..._partN_rNN.py files, so each rNN set is frozen
_m = re.search(r'(_r\d\d)\.py$', os.path.basename(__file__))
SUF = _m.group(1) if _m else ''
P2 = load('ykp_part2', os.path.join(HERE, 'build_' + BID + '_second_pass_part2' + SUF + '.py'))
P3 = load('ykp_part3', os.path.join(HERE, 'build_' + BID + '_second_pass_part3' + SUF + '.py'))
print('YKP_BUILDER', os.path.basename(__file__), 'parts suffix', repr(SUF))

# ---------------------------------------------------------------- frame (measured, modeler_measurements.md 1)
T = math.radians(-1.968)
M_UV = Matrix.Translation((14.0, -570.0, 0.0)) @ Matrix.Rotation(T, 4, 'Z')
CT, ST = math.cos(T), math.sin(T)


def to_uv(x, y):
    dx, dy = x - 14.0, y + 570.0
    return (CT * dx + ST * dy, -ST * dx + CT * dy)


# ---------------------------------------------------------------- south arc (LS fit of GIS south edge, rms 1.7 mm)
CEN = (45.675, -267.390)
RAD = 273.434


def v_arc(u):
    return CEN[1] + math.sqrt(RAD * RAD - (u - CEN[0]) ** 2)


# chord break points (grid u): every opening sits on one straight chord (chords <= 4.4 m, sagitta <= 9 mm).
# r01: side bays moved onto the 4.256 m bay module (modeler_measurements.md 8), breaks re-placed around them
BREAKS = [7.062, 10.8, 14.3, 18.078, 22.334, 26.59, 28.9, 31.2, 35.102, 39.358, 43.614, 47.87, 52.126, 56.382,
          60.3, 62.584, 64.894, 69.15, 73.406, 77.184, 80.684, 84.849]
ARC = [(u, v_arc(u)) for u in BREAKS]
SOUTH = ARC + [(88.588, 24.4), (3.350, 24.4)]          # arc edges 0..20, SE wall 21, north 22, SW wall 23
MAIN = [(3.350, 24.4), (88.588, 24.4), (89.141, 27.534), (87.55, 27.534), (87.55, 39.0), (92.71, 39.0),
        (92.70, 50.95), (-0.932, 50.95), (-0.935, 39.25), (4.166, 39.25), (4.166, 27.5), (2.784, 27.618)]
# r01: box A north face 37.45, fly tower east 85.65 / north 37.6, box C south 6.65 (0.5 m LiDAR edge grids,
# modeler_measurements.md section 7; builder 4c6d5fc6 had 37.9 / 86.1 / 37.9 / 7.0)
BOXA = [(16.25, 24.38), (59.7, 24.38), (59.7, 37.45), (32.0, 37.45), (32.0, 41.0), (16.25, 41.0)]
FLY = [(59.5, 24.38), (85.65, 24.38), (85.65, 37.6), (59.5, 37.6)]
BOXC = [(62.0, 6.65), (85.0, 6.65), (85.0, 24.6), (62.0, 24.6)]
TOWER_W = [(-0.936, 28.8), (4.166, 28.8), (4.166, 39.25), (-0.936, 39.25)]
TOWER_E = [(87.55, 28.7), (92.73, 28.7), (92.73, 39.0), (87.55, 39.0)]
NW = [(-0.93, 50.75), (8.69, 50.75), (8.69, 61.37), (-0.93, 61.37)]
NE = [(50.93, 50.75), (92.69, 50.75), (92.69, 63.98), (75.30, 63.98), (75.2, 59.52), (50.93, 59.52)]
DOCK = [(67.5, 59.3), (75.25, 59.3), (75.25, 66.0), (67.5, 66.0)]
CANOPY = [(8.69, 50.95), (50.93, 50.95), (50.93, 59.6), (8.69, 59.6)]
H = dict(south=(10.71, 12.55), main=(15.59, 16.30), boxa=(21.0, 21.4), fly=(23.5, 24.5), boxc=(13.48, 13.92),
         tower=(14.72, 15.0), nw=(10.7, 12.45), ne=(10.75, 11.5), dock=(4.75, 5.0))   # deck / parapet top (LiDAR)

KEEP = (r'^(Black-box |Classroom worktable|Dance |Entry lobby ceiling soffit|Flexible studio floor|Gallery display wall|'
        r'Interior floor plate|Lobby pendant|Lobby welcome desk|Music classroom floor|Studio mirror wall|Studio theatre seat)')


def materials(A):
    mp, mb = K.mat_plain, K.mat_brick
    d = {
        'brick': mb('YKPAO_SP_BrickRusset', (0.34, 0.185, 0.10), mortar=(0.40, 0.38, 0.35), var=0.12),
        'buff': mb('YKPAO_SP_BrickBuff', (0.565, 0.445, 0.296), mortar=(0.52, 0.50, 0.46), var=0.08),
        'stone': mp('YKPAO_SP_LightCoping', (0.72, 0.72, 0.70), 0.5, 0.2),
        'frame': mp('YKPAO_SP_SilverMullion', (0.578, 0.610, 0.644), 0.28, 0.75),
        'glass': K.mat_glass('YKPAO_SP_BlueGlass', (0.035, 0.07, 0.10), 0.05),
        'glass_t': mp('YKPAO_SP_ClearGlass', (0.08, 0.13, 0.16), 0.04),
        'roof_white': mp('YKPAO_SP_WhiteTPO', (0.70, 0.71, 0.70), 0.6),
        'roof_grey': mp('YKPAO_SP_GreyMembrane', (0.102, 0.105, 0.098), 0.9),
        'metal': mp('YKPAO_SP_RibbedMetal', (0.62, 0.65, 0.67), 0.4, 0.3),
        'collar': mp('YKPAO_SP_TanPanel', (0.578, 0.462, 0.296), 0.6),
        'boxc': mp('YKPAO_SP_PaleGreyPanel', (0.55, 0.52, 0.46), 0.6),
        'dark': mp('YKPAO_SP_DarkLouver', (0.03, 0.032, 0.035), 0.7),
        'spandrel': mp('YKPAO_SP_Spandrel', (0.017, 0.023, 0.030), 0.5, 0.2),
        'red': mp('YKPAO_SP_TerracottaWall', (0.479, 0.056, 0.023), 0.8),
        'steel': mp('YKPAO_SP_DarkSteel', (0.05, 0.05, 0.05), 0.5, 0.5),
        'precast': mp('YKPAO_SP_CreamPrecast', (0.70, 0.66, 0.56), 0.7),
        'letters': mp('YKPAO_SP_BrushedLetters', (0.70, 0.71, 0.72), 0.35, 0.8),
        'joint': mp('YKPAO_SP_ControlJoint', (0.10, 0.085, 0.075), 0.9),
        'bronze': mp('YKPAO_SP_BronzeCoping', (0.08, 0.06, 0.045), 0.45, 0.5),
        'membrane': mp('YKPAO_SP_CanopyMembrane', (0.06, 0.06, 0.06), 0.85),
    }
    p = d['glass_t'].node_tree.nodes.get('Principled BSDF')
    p.inputs['Alpha'].default_value = 0.42
    if hasattr(d['glass_t'], 'surface_render_method'):
        d['glass_t'].surface_render_method = 'BLENDED'
    A.mats.update(d)


# ---------------------------------------------------------------- helpers shared with the parts
ACC = {}            # object name -> (bmesh, material key)
OPEN = {}           # (wing name, edge) -> [(s0, s1, z0, z1)]


def acc(name, key):
    if name not in ACC:
        ACC[name] = (bmesh.new(), key)
    return ACC[name][0]


def op(W, i, s, zb, w, h, **kw):
    OPEN.setdefault((W.name, i), []).append((s - w / 2, s + w / 2, zb, zb + h))
    W.opening(i, s, zb, w, h, **kw)


def chord_s(W, i, u):
    """Distance along edge i of wing W of the point on that chord at grid u."""
    a, t, n, L = W.edge(i)
    return (u - a.x) / t.x


def strips(W, i, zs, h=0.012, key='joint', s0=0.0, s1=None, extra=()):
    """Thin dark control-joint strips on edge i at heights zs, interrupted by recorded openings."""
    a, t, n, L = W.edge(i)
    s1 = L if s1 is None else s1
    for z in zs:
        cuts = sorted([(o0 - 0.05, o1 + 0.05) for o0, o1, z0, z1 in OPEN.get((W.name, i), []) + list(extra)
                       if z0 - 0.05 <= z <= z1 + 0.05])
        cur = s0
        for c0, c1 in cuts + [(s1, s1)]:
            if c0 > cur + 0.05:
                K.bm_box_oriented(W.part(key), a, t, n, cur, min(c0, s1), z, z + h, -0.01, 0.002)
            cur = max(cur, c1)


def vstrips(W, i, ss, z0, z1, w=0.012, key='joint'):
    """Thin dark vertical control-joint strips on edge i at distances ss, interrupted by recorded openings."""
    a, t, n, L = W.edge(i)
    for s in ss:
        cuts = sorted([(zb - 0.05, zt + 0.05) for o0, o1, zb, zt in OPEN.get((W.name, i), [])
                       if o0 - 0.05 <= s <= o1 + 0.05])
        cur = z0
        for c0, c1 in cuts + [(z1, z1)]:
            if c0 > cur + 0.05:
                K.bm_box_oriented(W.part(key), a, t, n, s - w / 2, s + w / 2, cur, min(c0, z1), -0.01, 0.002)
            cur = max(cur, c1)


def flush(A):
    for name, (bm, key) in ACC.items():
        if len(bm.verts):
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            ob = A.add_mesh('YKPAO_' + name, bm, [A.mat(key)])
            K.uv_walls(ob)
        else:
            bm.free()
    ACC.clear()


def pip(P, u, v):
    inside = False
    for k in range(len(P)):
        (x0, y0), (x1, y1) = P[k], P[(k + 1) % len(P)]
        if (y0 > v) != (y1 > v) and u < x0 + (v - y0) * (x1 - x0) / (y1 - y0):
            inside = not inside
    return inside


# ---------------------------------------------------------------- build
A = K.Asset(BASE, BID, keep_regex=KEEP, prefix='YKPAO')
kept = [o for o in A.col.all_objects if not o.name.startswith('AssetRoot')]
if A.root is None:
    root = bpy.data.objects.new('AssetRoot', None)
    root.empty_display_type = 'PLAIN_AXES'
    A.col.objects.link(root)
    root.matrix_world = Matrix.Identity(4)
    A.root = root
materials(A)
WG = {
    'south': K.Wing(A, 'SouthWing', SOUTH, 0.0, H['south'][0], 'brick'),
    'main': K.Wing(A, 'MainBand', MAIN, 0.0, H['main'][0], 'buff'),
    'nw': K.Wing(A, 'NWBlock', NW, 0.0, H['nw'][0], 'buff'),
    'ne': K.Wing(A, 'NEBlock', NE, 0.0, H['ne'][0], 'buff'),
    'dock': K.Wing(A, 'Dock', DOCK, 0.0, H['dock'][0], 'buff'),
}
C = dict(K=K, A=A, WG=WG, acc=acc, op=op, strips=strips, vstrips=vstrips, chord_s=chord_s, v_arc=v_arc,
         BREAKS=BREAKS, H=H, SOUTH=SOUTH, MAIN=MAIN, BOXA=BOXA, FLY=FLY, BOXC=BOXC, TOWER_W=TOWER_W,
         TOWER_E=TOWER_E, NW=NW, NE=NE, DOCK=DOCK, CANOPY=CANOPY, CEN=CEN, RAD=RAD)
P2.run(C)
P3.run(C)
WG['south'].build()
P2.south_roof(C)                     # open parapet ring: no parapet against the L3 step wall (v 24.4)
ROOFS = [('main', MAIN, 'buff', 'bronze', 'roof_grey'),
         ('nw', NW, 'buff', 'bronze', 'roof_grey'), ('ne', NE, 'buff', 'bronze', 'roof_grey'),
         ('dock', DOCK, 'buff', 'bronze', 'roof_grey')]
for key, P, wall, cop, deck in ROOFS:
    WG[key].build()
    z, top = H[key]
    K.flat_roof(A, WG[key].name, P, z, parapet=top - 0.08 - z, coping=0.08, wall_mat=wall, coping_mat=cop,
                deck_mat=deck, thick=0.35)
flush(A)
new_objs = [o for o in A.col.all_objects if o.name.startswith('YKPAO_')]

# ---------------------------------------------------------------- interior objects (kept; fixes logged)
PLATE_G = [ARC[0]] + ARC[1:] + [(89.141, 27.534), (87.55, 27.534), (87.55, 28.75), (92.72, 28.75), (92.70, 63.98),
                                (75.30, 63.98), (75.2, 59.52), (50.93, 59.52), (50.93, 50.95), (8.69, 50.95),
                                (8.69, 61.37), (-0.93, 61.37), (-0.935, 28.8), (4.166, 28.8), (4.166, 27.5),
                                (2.784, 27.618)]
PLATE_L = [p for p in PLATE_G if p not in [(87.55, 28.75), (92.72, 28.75), (-0.935, 28.8), (4.166, 28.8)]]
PLATE_L[PLATE_L.index((92.70, 63.98)):PLATE_L.index((92.70, 63.98))] = [(87.55, 39.0), (92.71, 39.0)]
PLATE_L[PLATE_L.index((-0.93, 61.37)) + 1:PLATE_L.index((-0.93, 61.37)) + 1] = [(-0.935, 39.25), (4.166, 39.25)]
fixed = []
for o in kept:
    zs = [(o.matrix_world @ v.co).z for v in o.data.vertices]
    if o.name.startswith('Interior floor plate'):
        z0, z1 = min(zs), max(zs)
        P = K.offset_poly(K.ccw(MAIN if z0 > 11 else (PLATE_G if z0 < 1 else PLATE_L)), -0.4)
        bm = bmesh.new()
        if z1 - z0 < 0.01:
            bm.faces.new([bm.verts.new((x, y, z0)) for x, y in P])
        else:
            K.bm_prism(bm, P, z0, z1)
        me = bpy.data.meshes.new(o.data.name + '_sp')
        bm.to_mesh(me); bm.free()
        for m in o.data.materials:
            me.materials.append(m)
        o.data = me
        me.transform(o.matrix_world.inverted() @ M_UV)
        fixed.append((o.name, 're-meshed to new volumes inset 0.4 m'))
    elif re.match(r'^(Black-box |Studio theatre seat)', o.name):
        o.location += Vector((5.0, -3.6, 0.0)); fixed.append((o.name, 'moved +5.0 x, -3.6 y'))
    elif o.name.startswith('Entry lobby ceiling soffit'):
        o.location += Vector((2.2, 0.0, 0.0)); fixed.append((o.name, 'moved +2.2 x'))
    elif re.match(r'^(Dance studio mirror|Dance barre)', o.name) and max(zs) > 10.6:
        o.location += Vector((0.0, 10.7, 0.0)); fixed.append((o.name, 'moved +10.7 y'))
for o in new_objs:
    o.data.transform(M_UV)
for o in A.col.all_objects:
    if o is not A.root:
        o.parent = A.root
        o.matrix_parent_inverse = Matrix.Identity(4)
        o['ykp_sp_evidence'] = P3.evidence(o.name) if o.name.startswith('YKPAO_') else 'kept first-pass interior'

# ---------------------------------------------------------------- report
VOLS = [(SOUTH, H['south'][0]), (MAIN, H['main'][0]), (BOXA, 21.0), (FLY, 23.5), (BOXC, 13.48), (NW, 10.7),
        (NE, 10.75), (TOWER_W, 14.72), (TOWER_E, 14.72)]
bpy.context.view_layer.update()
for name, what in fixed:
    print('INTERIOR_FIX', name, '|', what)
for o in kept:
    bad = 0
    for v in o.data.vertices:
        w = o.matrix_world @ v.co
        u, vv = to_uv(w.x, w.y)
        if not any(pip(P, u, vv) and w.z < zt - 0.03 for P, zt in VOLS):
            bad += 1
    if bad:
        print('INTERIOR_OUTSIDE', o.name, bad, 'of', len(o.data.vertices))
lo = Vector((1e9, 1e9, 1e9)); hi = -lo
for o in A.col.all_objects:
    if o.type == 'MESH':
        zmin = 1e9
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
            zmin = min(zmin, w.z)
        if zmin < -0.001:
            print('YKP_BELOW_GRADE', o.name, round(zmin, 4))
print('YKP_OBJECTS', len(A.col.all_objects), 'new', len(new_objs), 'kept', len(kept))
print('YKP_BOUNDS', [round(c, 3) for c in lo], [round(c, 3) for c in hi])
if OUT:
    A.path = OUT
    A.save()
    print('YKP_SAVED', OUT)
else:
    print('YKP_DRY_RUN (not saved)')
