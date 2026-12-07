"""Stewart Center (stewart_center) second-pass builder, Rossen next30 batch.

Run (headless, through the throttled wrapper):
  python audit/second_pass_rossen_next30/tools/run_blender.py --building stewart_center -- \
      <cache>/assets/base_firstpass_a10c5e28e0e9.blend --python modular/buildings/build_stewart_center_second_pass.py -- \
      --out <ABS path>/modular/buildings/stewart_center.blend --report <ABS path>/build_report.json

Starts from the first-pass r4 asset (SHA-256 a10c5e28...a72b9a), which is kept for its interior objects:
  * deletes the first-pass exterior families (wrong plan: Loeb at the NE, invented portico, flat roof),
  * rebuilds the exterior from research/second_pass/buildings/stewart_center/README.md (sections 1-6),
  * moves and refits the first-pass interior (Loeb, HSSE, Ringel, Welcome, concourse) into the rooms of
    interior_layout.md and adds Fowler Hall, the West Foyer, the corridor, slabs and rooms.
Deterministic: no randomness, fixed ordering. Saves packed and compressed to --out (absolute path).
Local frame: metres, +X east, +Y north, z = 0 at grade. Nothing is built below z = 0.
"""
import bpy
import hashlib
import json
import math
import os
import sys
from mathutils import Matrix, Vector

BASE_SHA = 'a10c5e28e0e90f83352e871c3deda5a747198d2398969f4491c756cf95a72b9a'
BID = 'stewart_center'
ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def arg(name, default=None):
    return ARGV[ARGV.index(name) + 1] if name in ARGV else default


OUT = arg('--out')
REPORT = arg('--report')
assert OUT and os.path.isabs(OUT), 'pass an absolute --out path'
REP = {'base_sha256': None, 'deleted': {}, 'moved': {}, 'created_objects': 0, 'notes': []}

with open(bpy.data.filepath, 'rb') as fh:
    REP['base_sha256'] = hashlib.sha256(fh.read()).hexdigest()
assert REP['base_sha256'] == BASE_SHA, 'unexpected base asset ' + REP['base_sha256']

COL = bpy.data.collections['Asset_' + BID]
ROOT = bpy.data.objects['AssetRoot_' + BID]

# ----------------------------------------------------------------------------
# 1. Delete first-pass exterior families (names: STEW_<Family>_...)
# ----------------------------------------------------------------------------
EXT_FAMILIES = {'GIS', 'South', 'Ext', 'North', 'Bike', 'FlyLoft', 'East', 'Penthouse', 'Portico', 'Roof', 'PMU'}
for ob in sorted(COL.all_objects, key=lambda o: o.name):
    tok = ob.name.split('_')
    if len(tok) >= 2 and tok[0] == 'STEW' and tok[1] in EXT_FAMILIES:
        REP['deleted'][tok[1]] = REP['deleted'].get(tok[1], 0) + 1
        bpy.data.objects.remove(ob, do_unlink=True)
for blk in (bpy.data.meshes, bpy.data.materials, bpy.data.curves, bpy.data.images, bpy.data.lights):
    for d in list(blk):
        if d.users == 0:
            blk.remove(d)

# ----------------------------------------------------------------------------
# 2. Materials (procedural; Object coordinates; no images)
# ----------------------------------------------------------------------------
MATS = {}


def _nt(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    return m, nt, nt.nodes.get('Principled BSDF')


def _set(p, key, val):
    try:
        p.inputs[key].default_value = val
    except (KeyError, TypeError):
        pass


def mat_plain(key, rgb, rough=0.6, metal=0.0, emit=None, emit_str=0.0):
    m, nt, p = _nt('Stewart2_' + key)
    _set(p, 'Base Color', (*rgb, 1)); _set(p, 'Roughness', rough); _set(p, 'Metallic', metal)
    if emit:
        _set(p, 'Emission Color', (*emit, 1)); _set(p, 'Emission Strength', emit_str)
    m.diffuse_color = (*rgb, 1)
    MATS[key] = m
    return m


def _uvz(nt, along='xy'):
    """Vector (u, v, 0): u = metres along the wall (x + y), v = z, from Object coordinates."""
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sep.inputs[0])
    add = nt.nodes.new('ShaderNodeMath'); add.operation = 'ADD'
    nt.links.new(sep.outputs[0], add.inputs[0]); nt.links.new(sep.outputs[1], add.inputs[1])
    comb = nt.nodes.new('ShaderNodeCombineXYZ')
    if along == 'xy':
        nt.links.new(add.outputs[0], comb.inputs[0]); nt.links.new(sep.outputs[2], comb.inputs[1])
    else:  # floor pattern: (x, y)
        nt.links.new(sep.outputs[0], comb.inputs[0]); nt.links.new(sep.outputs[1], comb.inputs[1])
    return comb, tc


def mat_brick(key, rgb, mortar, bw=0.205, rh=0.0675, ms=0.0095, var=0.13, rough=0.88, along='xy', bump=True):
    m, nt, p = _nt('Stewart2_' + key)
    comb, tc = _uvz(nt, along)
    bt = nt.nodes.new('ShaderNodeTexBrick')
    bt.offset = 0.5; bt.squash = 1.0
    _set(bt, 'Scale', 1.0); _set(bt, 'Brick Width', bw); _set(bt, 'Row Height', rh)
    _set(bt, 'Mortar Size', ms); _set(bt, 'Bias', 0.0)
    _set(bt, 'Color1', (*[min(1, c * (1 + var)) for c in rgb], 1))
    _set(bt, 'Color2', (*[c * (1 - var) for c in rgb], 1))
    _set(bt, 'Mortar', (*mortar, 1))
    nt.links.new(comb.outputs[0], bt.inputs['Vector'])
    noise = nt.nodes.new('ShaderNodeTexNoise'); _set(noise, 'Scale', 3.0)
    nt.links.new(tc.outputs['Object'], noise.inputs['Vector'])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
    # sockets found by type, not index (the index layout differs between Blender versions)
    next(s for s in mix.inputs if s.type == 'VALUE' and s.name == 'Factor').default_value = 0.18
    cols = [s for s in mix.inputs if s.type == 'RGBA']
    nt.links.new(bt.outputs['Color'], cols[0]); nt.links.new(noise.outputs['Color'], cols[1])
    nt.links.new(next(s for s in mix.outputs if s.type == 'RGBA'), p.inputs['Base Color'])
    _set(p, 'Roughness', rough)
    if bump:
        b = nt.nodes.new('ShaderNodeBump'); _set(b, 'Strength', 0.25); _set(b, 'Distance', 0.01)
        nt.links.new(bt.outputs['Fac'], b.inputs['Height']); nt.links.new(b.outputs['Normal'], p.inputs['Normal'])
    m.diffuse_color = (*rgb, 1)
    MATS[key] = m
    return m


def mat_noise(key, rgb, rgb2, scale=2.5, rough=0.7, bump=0.0):
    m, nt, p = _nt('Stewart2_' + key)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    n = nt.nodes.new('ShaderNodeTexNoise'); _set(n, 'Scale', scale); _set(n, 'Detail', 6.0)
    nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (*rgb, 1); ramp.color_ramp.elements[1].color = (*rgb2, 1)
    nt.links.new(n.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], p.inputs['Base Color'])
    _set(p, 'Roughness', rough)
    if bump:
        b = nt.nodes.new('ShaderNodeBump'); _set(b, 'Strength', bump)
        nt.links.new(n.outputs['Fac'], b.inputs['Height']); nt.links.new(b.outputs['Normal'], p.inputs['Normal'])
    m.diffuse_color = (*[(a + b2) / 2 for a, b2 in zip(rgb, rgb2)], 1)
    MATS[key] = m
    return m


def mat_wave(key, rgb, rgb2, scale=8.0, axis='z', rough=0.5, metal=0.0, bump=0.3):
    """Ribs / slats: bands across Object coordinates (axis = direction the bands vary along)."""
    m, nt, p = _nt('Stewart2_' + key)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    w = nt.nodes.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'
    w.bands_direction = {'x': 'X', 'y': 'Y', 'z': 'Z'}[axis] if axis in 'xyz' else 'DIAGONAL'
    _set(w, 'Scale', scale); _set(w, 'Distortion', 0.0)
    nt.links.new(tc.outputs['Object'], w.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (*rgb, 1); ramp.color_ramp.elements[1].color = (*rgb2, 1)
    nt.links.new(w.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], p.inputs['Base Color'])
    _set(p, 'Roughness', rough); _set(p, 'Metallic', metal)
    if bump:
        b = nt.nodes.new('ShaderNodeBump'); _set(b, 'Strength', bump)
        nt.links.new(w.outputs['Fac'], b.inputs['Height']); nt.links.new(b.outputs['Normal'], p.inputs['Normal'])
    m.diffuse_color = (*rgb, 1)
    MATS[key] = m
    return m


def mat_glass(key, tint=(0.80, 0.86, 0.90), refl=0.10):
    """Thin architectural glass: transparent (lets daylight and shadow rays through) + Fresnel glossy."""
    m = bpy.data.materials.new('Stewart2_' + key)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (*tint, 1)
    gl = nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.03
    gl.inputs['Color'].default_value = (0.9, 0.92, 0.95, 1)
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.25
    mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MULTIPLY_ADD'
    mx.inputs[1].default_value = 0.75; mx.inputs[2].default_value = refl
    nt.links.new(lw.outputs['Fresnel'], mx.inputs[0])
    ms = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(mx.outputs[0], ms.inputs['Fac']); nt.links.new(tr.outputs[0], ms.inputs[1]); nt.links.new(gl.outputs[0], ms.inputs[2])
    nt.links.new(ms.outputs[0], out.inputs['Surface'])
    m.diffuse_color = (0.35, 0.42, 0.48, 1)
    try:
        m.blend_method = 'BLEND'
    except Exception:
        pass
    MATS[key] = m
    return m


# exterior
mat_brick('Brick', (0.40, 0.17, 0.11), (0.50, 0.47, 0.42))
mat_noise('Limestone', (0.74, 0.70, 0.62), (0.66, 0.62, 0.54), scale=1.6, rough=0.78, bump=0.05)
mat_brick('Tile', (0.56, 0.22, 0.11), (0.30, 0.12, 0.07), bw=0.36, rh=0.20, ms=0.014, var=0.16, rough=0.65)
mat_noise('Membrane', (0.74, 0.74, 0.72), (0.66, 0.66, 0.64), scale=0.6, rough=0.85)
mat_noise('Ballast', (0.36, 0.36, 0.35), (0.28, 0.28, 0.28), scale=9.0, rough=0.95, bump=0.15)
mat_plain('Bronze', (0.075, 0.062, 0.050), rough=0.38, metal=0.6)
mat_glass('Glass')
mat_wave('Spandrel', (0.06, 0.06, 0.065), (0.13, 0.13, 0.14), scale=9.0, axis='x', rough=0.45, metal=0.5)
mat_wave('Grille', (0.62, 0.62, 0.60), (0.25, 0.25, 0.25), scale=7.0, axis='x', rough=0.4, metal=0.8, bump=0.4)
mat_plain('Concrete', (0.58, 0.57, 0.54), rough=0.9)
mat_plain('Rail', (0.20, 0.20, 0.21), rough=0.35, metal=0.9)
mat_plain('Door', (0.09, 0.075, 0.06), rough=0.4, metal=0.5)
mat_plain('ServiceDoor', (0.30, 0.29, 0.27), rough=0.6, metal=0.3)
mat_plain('Louvre', (0.36, 0.36, 0.35), rough=0.6, metal=0.4)
mat_plain('Lamp', (0.95, 0.92, 0.82), rough=0.3, emit=(1.0, 0.88, 0.65), emit_str=0.6)
# interior
mat_brick('Terrazzo', (0.74, 0.71, 0.64), (0.20, 0.19, 0.18), bw=1.20, rh=1.20, ms=0.012, var=0.03, rough=0.25,
          along='floor', bump=False)
mat_noise('Marble', (0.86, 0.84, 0.79), (0.74, 0.72, 0.68), scale=4.0, rough=0.2)
mat_brick('Acoustic', (0.84, 0.83, 0.80), (0.70, 0.70, 0.68), bw=0.61, rh=0.61, ms=0.01, var=0.02, rough=0.95,
          along='floor', bump=False)
mat_plain('PlasterCream', (0.80, 0.75, 0.64), rough=0.85)
mat_plain('PlasterWhite', (0.84, 0.83, 0.80), rough=0.85)
mat_plain('PlasterPink', (0.78, 0.55, 0.52), rough=0.8)
mat_plain('CeilingMaroon', (0.32, 0.08, 0.08), rough=0.8)
mat_wave('WoodSlat', (0.42, 0.25, 0.12), (0.18, 0.10, 0.05), scale=14.0, axis='diag', rough=0.5, bump=0.2)
mat_noise('WoodPanel', (0.40, 0.24, 0.12), (0.30, 0.17, 0.08), scale=6.0, rough=0.45)
mat_plain('CarpetRed', (0.38, 0.06, 0.06), rough=0.95)
mat_wave('CarpetChevron', (0.10, 0.10, 0.10), (0.55, 0.47, 0.25), scale=3.0, axis='diag', rough=0.95, bump=0.0)
mat_plain('SeatBurgundy', (0.33, 0.05, 0.07), rough=0.85)
mat_plain('StageWood', (0.30, 0.18, 0.09), rough=0.5)
mat_plain('BlackMatte', (0.025, 0.025, 0.025), rough=0.9)
mat_plain('CurtainRed', (0.45, 0.04, 0.05), rough=0.9)
mat_noise('Mural', (0.55, 0.38, 0.22), (0.20, 0.30, 0.38), scale=0.9, rough=0.8)
mat_plain('LightPanel', (0.95, 0.95, 0.92), rough=0.5, emit=(1.0, 0.96, 0.88), emit_str=1.2)
mat_plain('CoveGlow', (0.95, 0.85, 0.65), rough=0.5, emit=(1.0, 0.80, 0.55), emit_str=1.0)
mat_plain('GoldWall', (0.62, 0.48, 0.20), rough=0.45, metal=0.4)
mat_plain('Partition', (0.78, 0.76, 0.72), rough=0.8)
mat_plain('Vinyl', (0.55, 0.53, 0.50), rough=0.5)
mat_plain('SteelBlack', (0.05, 0.05, 0.05), rough=0.4, metal=0.8)
mat_plain('Upholstery', (0.55, 0.30, 0.10), rough=0.9)
mat_plain('Shelf', (0.45, 0.42, 0.38), rough=0.6, metal=0.2)
mat_plain('Screen', (0.05, 0.08, 0.12), rough=0.3, emit=(0.30, 0.45, 0.70), emit_str=0.8)

# ----------------------------------------------------------------------------
# 3. Geometry accumulator: one mesh object per (group, material)
# ----------------------------------------------------------------------------
ACC = {}


def _acc(group, mat):
    k = (group, mat)
    if k not in ACC:
        ACC[k] = ([], [])
    return ACC[k]


def poly_solid(group, mat, pts_bot, pts_top):
    """Closed solid between two loops of equal length (bottom, top), loops CCW seen from above."""
    V, F = _acc(group, mat)
    n = len(pts_bot); b = len(V)
    V.extend(pts_bot); V.extend(pts_top)
    F.append(tuple(b + i for i in reversed(range(n))))
    F.append(tuple(b + n + i for i in range(n)))
    for i in range(n):
        j = (i + 1) % n
        F.append((b + i, b + j, b + n + j, b + n + i))


# Manifest local_bounds X[-74.335, 74.65], Y[-60.375, 60.375]: nothing may leave them; nothing below z = 0.
XMIN, XMAX, YMIN, YMAX = -74.30, 74.60, -60.30, 60.30


def box(group, mat, x0, x1, y0, y1, z0, z1):
    x0, x1, y0, y1, z0 = max(x0, XMIN), min(x1, XMAX), max(y0, YMIN), min(y1, YMAX), max(z0, 0.0)
    if x1 - x0 < 1e-4 or y1 - y0 < 1e-4 or z1 - z0 < 1e-4:
        return
    bot = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]
    top = [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    poly_solid(group, mat, bot, top)


def prism(group, mat, pts2d, z0, z1):
    pts = list(pts2d)
    area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    if area < 0:
        pts.reverse()
    poly_solid(group, mat, [(x, y, z0) for x, y in pts], [(x, y, z1) for x, y in pts])


def frustum(group, mat, x0, x1, y0, y1, z0, z1, iw=0.0, ie=0.0, is_=0.0, in_=0.0, top_mat=None, vert_mat='Brick'):
    """Hip frustum: rectangle at z0 rising to a rectangle inset by (W, E, S, N) at z1.
    Sloped faces get `mat`, vertical sides (inset 0, always against a wall) `vert_mat`,
    the top face `top_mat` (separate object so decks can differ)."""
    bot = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]
    top = [(x0 + iw, y0 + is_, z1), (x1 - ie, y0 + is_, z1), (x1 - ie, y1 - in_, z1), (x0 + iw, y1 - in_, z1)]
    V, F = _acc(group, mat)
    b = len(V)
    V.extend(bot); V.extend(top)
    F.append((b + 3, b + 2, b + 1, b + 0))
    insets = (is_, ie, in_, iw)
    for i in range(4):
        j = (i + 1) % 4
        if insets[i] < 1e-6 and vert_mat:
            Vv, Fv = _acc(group + 'Gable', vert_mat)
            bv = len(Vv)
            Vv.extend([bot[i], bot[j], top[j], top[i]])
            Fv.append((bv, bv + 1, bv + 2, bv + 3))
        else:
            F.append((b + i, b + j, b + 4 + j, b + 4 + i))
    Vt, Ft = _acc(group + 'Deck', top_mat or mat)
    bt = len(Vt)
    Vt.extend(top)
    Ft.append((bt, bt + 1, bt + 2, bt + 3))


def cyl(group, mat, cx, cy, rx, ry, z0, z1, seg=24):
    pts = [(cx + rx * math.cos(2 * math.pi * i / seg), cy + ry * math.sin(2 * math.pi * i / seg)) for i in range(seg)]
    prism(group, mat, pts, z0, z1)


def ring(group, mat, cx, cy, rx, ry, t, z0, z1, seg=32, gaps=()):
    """Elliptic ring wall of thickness t; gaps = list of (a0, a1) angle ranges in degrees left open."""
    for i in range(seg):
        a0 = 360.0 * i / seg; a1 = 360.0 * (i + 1) / seg
        am = (a0 + a1) / 2
        if any(g0 <= am <= g1 for g0, g1 in gaps):
            continue
        p = []
        for a, r in ((a0, 0), (a1, 0), (a1, t), (a0, t)):
            ar = math.radians(a)
            p.append((cx + (rx - r) * math.cos(ar), cy + (ry - r) * math.sin(ar)))
        prism(group, mat, p, z0, z1)


# ----------------------------------------------------------------------------
# 4. Wall machinery (axis-aligned walls; u = along the wall in +X or +Y, d = depth inward from the outer face)
# ----------------------------------------------------------------------------
T_WALL = 0.45


def wbox(o, f, u0, u1, z0, z1, d0, d1, group, mat):
    if u1 < u0:
        u0, u1 = u1, u0
    if o == 'S':
        box(group, mat, u0, u1, f + d0, f + d1, z0, z1)
    elif o == 'N':
        box(group, mat, u0, u1, f - d1, f - d0, z0, z1)
    elif o == 'W':
        box(group, mat, f + d0, f + d1, u0, u1, z0, z1)
    elif o == 'E':
        box(group, mat, f - d1, f - d0, u0, u1, z0, z1)


def wall(o, f, u0, u1, z0, z1, ops=(), t=T_WALL, group='Walls', mat='Brick'):
    """Solid wall with rectangular holes ops=[(a0, a1, b0, b1)] (u range, z range)."""
    ops = [op for op in ops if op[1] > u0 and op[0] < u1 and op[3] > z0 and op[2] < z1]
    cuts = sorted(set([u0, u1] + [min(max(v, u0), u1) for op in ops for v in op[:2]]))
    for ua, ub in zip(cuts[:-1], cuts[1:]):
        if ub - ua < 1e-4:
            continue
        mid = 0.5 * (ua + ub)
        holes = sorted((max(op[2], z0), min(op[3], z1)) for op in ops if op[0] < mid < op[1])
        z = z0
        for h0, h1 in holes:
            if h0 > z:
                wbox(o, f, ua, ub, z, h0, 0, t, group, mat)
            z = max(z, h1)
        if z < z1:
            wbox(o, f, ua, ub, z, z1, 0, t, group, mat)


def glazing(o, f, u0, u1, z0, z1, ncol=1, zs=(), inset=0.20, group='Glazing', fr=0.07, mu=0.05, door_below=None):
    """Glass pane + bronze perimeter frame, ncol-1 mullions and transoms at zs inside the opening."""
    wbox(o, f, u0, u1, z0, z1, inset + 0.02, inset + 0.04, group, 'Glass')
    d0, d1 = inset - 0.03, inset + 0.06
    wbox(o, f, u0, u0 + fr, z0, z1, d0, d1, group, 'Bronze')
    wbox(o, f, u1 - fr, u1, z0, z1, d0, d1, group, 'Bronze')
    wbox(o, f, u0, u1, z0, z0 + fr, d0, d1, group, 'Bronze')
    wbox(o, f, u0, u1, z1 - fr, z1, d0, d1, group, 'Bronze')
    w = (u1 - u0) / ncol
    for i in range(1, ncol):
        c = u0 + i * w
        wbox(o, f, c - mu / 2, c + mu / 2, z0, z1, d0, d1, group, 'Bronze')
    for zz in zs:
        wbox(o, f, u0, u1, zz - mu / 2, zz + mu / 2, d0, d1, group, 'Bronze')
    if door_below is not None:  # dark door leaves (with kick plates) below the given z
        wbox(o, f, u0 + fr, u1 - fr, z0 + fr, door_below, inset + 0.04, inset + 0.07, group, 'Door')


def surround(o, f, u0, u1, z0, z1, w=0.35, proud=0.08, sill=0.10, group='Stone', mat='Limestone', top=True):
    wbox(o, f, u0 - w, u0, z0 - (sill if sill else 0), z1 + (w if top else 0), -proud, 0.05, group, mat)
    wbox(o, f, u1, u1 + w, z0 - (sill if sill else 0), z1 + (w if top else 0), -proud, 0.05, group, mat)
    if top:
        wbox(o, f, u0, u1, z1, z1 + w, -proud, 0.05, group, mat)
    if sill:
        wbox(o, f, u0 - w - 0.05, u1 + w + 0.05, z0 - sill, z0, -proud - 0.05, 0.05, group, mat)


def band(o, f, u0, u1, z0, z1, proud=0.10, group='Stone', mat='Limestone'):
    wbox(o, f, u0, u1, z0, z1, -proud, 0.05, group, mat)


def cornice(o, f, u0, u1, z_top=13.0, group='Stone', proj=0.5):
    """Limestone cornice band 12.6-13.0 with a projecting drip course (eave line)."""
    wbox(o, f, u0, u1, z_top - 0.40, z_top - 0.12, -min(0.12, proj), 0.05, group, 'Limestone')
    wbox(o, f, u0 - proj, u1 + proj, z_top - 0.12, z_top, -proj, 0.05, group, 'Limestone')


def coping(o, f, u0, u1, z_top, depth=0.6, proud=0.10, group='Stone'):
    wbox(o, f, u0, u1, z_top - depth, z_top, -proud, T_WALL + 0.05, group, 'Limestone')


def steps(o, f, u0, u1, z_top, n, tread=0.30, start_d=0.0, group='Steps', mat='Limestone'):
    """n risers rising toward the wall: outermost step lowest. d is negative outward of the face."""
    rise = z_top / n
    for i in range(n):
        dd = start_d - (n - i) * tread
        wbox(o, f, u0, u1, 0.0, rise * (i + 1), dd, start_d, group, mat)


def rail(o, f, u, d0, d1, z_low, z_high, h=0.95, group='Rails'):
    """Sloped handrail running outward (d1 < d0) from the landing; posts at the ends."""
    n = 6
    for i in range(n):
        da = d0 + (d1 - d0) * i / n; db = d0 + (d1 - d0) * (i + 1) / n
        za = z_high + (z_low - z_high) * i / n; zb = z_high + (z_low - z_high) * (i + 1) / n
        zz = 0.5 * (za + zb) + h
        wbox(o, f, u - 0.03, u + 0.03, zz - 0.03, zz + 0.03, min(da, db), max(da, db), group, 'Rail')
    for dd, zz in ((d0, z_high), (d1, z_low)):
        wbox(o, f, u - 0.03, u + 0.03, zz, zz + h, dd - 0.03, dd + 0.03, group, 'Rail')


# standard window assemblies ---------------------------------------------------
def tall_bay(o, f, uc, w=4.4, ncol=4, z0=1.7, z1=8.1, sp0=4.1, sp1=6.0, sur=0.35, group='Glazing'):
    """South-face tall bay: glazing z0-sp0, dark ribbed spandrel sp0-sp1, glazing sp1-z1, stone surround."""
    u0, u1 = uc - w / 2, uc + w / 2
    glazing(o, f, u0, u1, z0, sp0, ncol, zs=(0.5 * (z0 + sp0),), group=group)
    wbox(o, f, u0, u1, sp0, sp1, 0.16, 0.26, group, 'Spandrel')
    wbox(o, f, u0, u1, sp0 - 0.04, sp0 + 0.04, 0.12, 0.26, group, 'Bronze')
    wbox(o, f, u0, u1, sp1 - 0.04, sp1 + 0.04, 0.12, 0.26, group, 'Bronze')
    glazing(o, f, u0, u1, sp1, z1, ncol, group=group)
    for i in range(1, ncol):  # continuous mullions read across the spandrel
        c = u0 + i * w / ncol
        wbox(o, f, c - 0.03, c + 0.03, sp0, sp1, 0.12, 0.17, group, 'Bronze')
    surround(o, f, u0, u1, z0, z1, w=sur)
    return (u0, u1, z0, z1)


def upper_win(o, f, uc, w=3.2, ncol=3, z0=9.8, z1=11.6, group='Glazing'):
    u0, u1 = uc - w / 2, uc + w / 2
    glazing(o, f, u0, u1, z0, z1, ncol, group=group)
    surround(o, f, u0, u1, z0, z1, w=0.25, proud=0.06, sill=0.10)
    return (u0, u1, z0, z1)


def entrance_trio(o, f, centres, w=2.5, z0=1.1, z1=8.1, door_top=4.0, sp1=4.6, frame=0.45, group='Glazing'):
    """Pavilion entrance bays: doors + transom (z0-door_top), light stone spandrel (door_top-sp1),
    upper glazing (sp1-z1), each in a limestone frame; shared outer surround."""
    ops = []
    for c in centres:
        u0, u1 = c - w / 2, c + w / 2
        glazing(o, f, u0, u1, z0, door_top, 3, zs=(z0 + 2.4,), group=group, door_below=z0 + 2.4)
        wbox(o, f, u0, u1, door_top, sp1, 0.10, 0.30, 'Stone', 'Limestone')
        glazing(o, f, u0, u1, sp1, z1, 3, zs=(0.5 * (sp1 + z1),), group=group)
        ops.append((u0, u1, z0, z1))
    # stone frames between and around the bays (proud), plus the shared head
    lo, hi = min(centres) - w / 2, max(centres) + w / 2
    for i in range(len(centres) + 1):
        if i == 0:
            a = lo - frame
        elif i == len(centres):
            a = hi
        else:
            a = 0.5 * (centres[i - 1] + centres[i]) - (centres[i] - centres[i - 1] - w) / 2
        b = a + (frame if i in (0, len(centres)) else (centres[1] - centres[0] - w))
        wbox(o, f, a, b, z0, z1 + frame, -0.14, 0.10, 'Stone', 'Limestone')
    wbox(o, f, lo - frame, hi + frame, z1, z1 + frame, -0.14, 0.10, 'Stone', 'Limestone')
    return ops


# ----------------------------------------------------------------------------
# 5. South face (dossier 4.1; ea_1332 near-orthographic, ea_1348)
# ----------------------------------------------------------------------------
Z_EAVE, Z_DECK = 13.0, 16.0
MAIN_BAYS = [-24.8, -18.15, -11.5, -4.85, 1.8, 8.45, 15.1, 21.75]
EAST_BAYS = [43.4, 50.0, 56.6]


def std_bands(o, f, u0, u1, base_top=0.7, belt=(9.3, 9.8), corn=True):
    band(o, f, u0, u1, 0.0, base_top, proud=0.08)
    if belt:
        band(o, f, u0, u1, belt[0], belt[1], proud=0.10)
    if corn:
        cornice(o, f, u0, u1)


# Fowler block south wall (blank, 4 pilasters, service door)
f = -48.36
door = (-67.6, -66.4, 0.0, 2.4)
wall('S', f, -70.54, -43.4, 0.0, 9.5, [door])
glazing('S', f, door[0], door[1], 0.0, 2.4, 1, inset=0.15, door_below=2.4)
for pc in (-70.1, -63.4, -49.7, -43.9):
    band('S', f, max(pc - 0.45, -70.54), min(pc + 0.45, -43.4), 0.6, 8.9, proud=0.12)
band('S', f, -70.54, -43.4, 0.0, 0.6, proud=0.08)
coping('S', f, -70.54, -43.4, 9.5)

# SW pavilion (projects to Y -49.96)
f = -49.96
sw_centres = [-38.95, -35.95, -32.95]
ops = entrance_trio('S', f, sw_centres)
ups = [upper_win('S', f, c, w=2.2, ncol=3, z0=9.8, z1=11.6) for c in (-39.0, -36.0, -33.0)]
wall('S', f, -43.4, -28.5, 0.0, Z_EAVE, ops + ups)
std_bands('S', f, -43.4, -28.5)
steps('S', f, min(sw_centres) - 1.8, max(sw_centres) + 1.8, 1.1, 6)
wbox('S', f, min(sw_centres) - 1.8, max(sw_centres) + 1.8, 0.0, 1.1, -0.05, 0.0, 'Steps', 'Limestone')
for uu in (min(sw_centres) - 1.6, max(sw_centres) + 1.6):
    rail('S', f, uu, 0.0, -1.8, 0.0, 1.1)
wall('W', -43.4, -49.96, -48.36, 0.0, Z_EAVE)            # west return (Fowler side)
std_bands('W', -43.4, -49.96, -48.36, belt=None, corn=False)
wall('E', -28.5, -49.96, -46.6, 0.0, Z_EAVE)             # east return
std_bands('E', -28.5, -49.96, -46.6)

# main section: 8 bays
f = -46.6
ops = []
for c in MAIN_BAYS:
    ops.append(tall_bay('S', f, c))
    ops.append(upper_win('S', f, c))
wall('S', f, -28.5, 25.1, 0.0, Z_EAVE, ops)
std_bands('S', f, -28.5, 25.1)

# SE pavilion (projects to Y -49.6): central door is the south entrance
f = -49.6
se_centres = [29.8, 32.8, 35.8]
ops = entrance_trio('S', f, se_centres)
ups = [upper_win('S', f, c, w=2.2) for c in se_centres]
wall('S', f, 25.1, 40.15, 0.0, Z_EAVE, ops + ups)
std_bands('S', f, 25.1, 40.15)
steps('S', f, min(se_centres) - 1.8, max(se_centres) + 1.8, 1.1, 6)
for uu in (min(se_centres) - 1.6, max(se_centres) + 1.6):
    rail('S', f, uu, 0.0, -1.8, 0.0, 1.1)
wall('W', 25.1, -49.6, -46.6, 0.0, Z_EAVE)
std_bands('W', 25.1, -49.6, -46.6)
wall('E', 40.15, -49.6, -46.3, 0.0, Z_EAVE)
std_bands('E', 40.15, -49.6, -46.3)

# east section
f = -46.3
ops = []
for c in EAST_BAYS:
    ops.append(tall_bay('S', f, c))
    ops.append(upper_win('S', f, c))
wall('S', f, 40.15, 60.4, 0.0, Z_EAVE, ops)
std_bands('S', f, 40.15, 60.4)

# ----------------------------------------------------------------------------
# 6. East face (dossier 4.2)
# ----------------------------------------------------------------------------
f = 60.4
ops = []
for c in (-43.6, -39.9, -36.2, -21.7):
    ops.append(tall_bay('E', f, c, w=2.8, ncol=3))
    ops.append(upper_win('E', f, c, w=2.2))
# east entrance (E): double door with transom in a limestone frame at Y -29.2
eo = (-30.4, -28.0, 1.1, 4.6)
glazing('E', f, eo[0], eo[1], eo[2], eo[3], 2, zs=(3.6,), inset=0.25, door_below=3.6)
surround('E', f, eo[0], eo[1], eo[2], eo[3], w=0.45, proud=0.12, sill=0)
ops.append(eo)
wall('E', f, -46.24, -19.06, 0.0, Z_EAVE, ops)
std_bands('E', f, -46.24, -19.06)
# vestibule landing (ring bump X 60.1-64.3, Y -34.2..-24.3): landing at +1.1, steps east, rails, cheek walls
box('Steps', 'Limestone', 60.4, 62.3, -34.2, -24.3, 0.0, 1.1)
for i in range(5):  # five treads stepping down eastward from the +1.1 landing (six risers)
    box('Steps', 'Limestone', 62.3 + i * 0.39, 62.3 + (i + 1) * 0.39, -32.2, -26.2, 0.0, 1.1 * (5 - i) / 6)
box('Steps', 'Limestone', 62.3, 64.25, -34.2, -32.2, 0.0, 1.5)
box('Steps', 'Limestone', 62.3, 64.25, -26.2, -24.3, 0.0, 1.5)
for yy in (-31.9, -26.5):
    rail('E', 62.3, yy, 0.0, -1.9, 0.0, 1.1)
# south wing north face east of the NE block (X 51.3..60.1 at Y -19.06)
f = -19.06
ops = [tall_bay('N', f, 55.7, w=2.8, ncol=3), upper_win('N', f, 55.7, w=2.2)]
wall('N', f, 51.3, 60.4, 0.0, Z_EAVE, ops)
std_bands('N', f, 51.3, 60.4)

wall('N', -19.06, 41.5, 51.3, 11.0, Z_EAVE)  # strip between the NE south-range eave (12.0) and the S1b eave


# ----------------------------------------------------------------------------
# 7. Small helpers: doors and punched windows
# ----------------------------------------------------------------------------
def door(o, f, u0, u1, z1, z0=0.0, mat='ServiceDoor', inset=0.15):
    """Opaque door leaf set into a hole (u0..u1, z0..z1) with a bronze frame; returns the hole."""
    wbox(o, f, u0, u1, z0, z1, inset + 0.04, inset + 0.10, 'Glazing', mat)
    for a, b in ((u0, u0 + 0.07), (u1 - 0.07, u1)):
        wbox(o, f, a, b, z0, z1, inset, inset + 0.10, 'Glazing', 'Bronze')
    wbox(o, f, u0, u1, z1 - 0.07, z1, inset, inset + 0.10, 'Glazing', 'Bronze')
    if u1 - u0 > 1.4:  # meeting stile of a pair of leaves
        c = 0.5 * (u0 + u1)
        wbox(o, f, c - 0.02, c + 0.02, z0, z1, inset + 0.02, inset + 0.04, 'Glazing', 'Bronze')
    return (u0, u1, z0, z1)


def win(o, f, uc, w, z0, z1, ncol=1, zs=(), sur=0.22, proud=0.06, sill=0.10, inset=0.18):
    """Punched window with an optional limestone surround; returns the hole."""
    u0, u1 = uc - w / 2, uc + w / 2
    glazing(o, f, u0, u1, z0, z1, ncol, zs=zs, inset=inset)
    if sur:
        surround(o, f, u0, u1, z0, z1, w=sur, proud=proud, sill=sill)
    return (u0, u1, z0, z1)


# ----------------------------------------------------------------------------
# 8. West face (dossier 4.3): Loeb lobby wall, West Foyer projection, west wing
# ----------------------------------------------------------------------------
Z_LOW = 9.5  # parapet top of the flat 9.1 m roofs (west wing, foyer, Fowler, scene shop)

# Loeb west wall: six small high windows, string course, recessed glazed lobby entrance (Y 17..27)
f = -74.15
ops = [(17.0, 27.0, 0.0, 4.6)]
for yc in (14.5, 17.5, 20.5, 23.5, 26.5, 29.5):
    ops.append(win('W', f, yc, 0.9, 10.6, 11.5, sur=0.18, proud=0.05, sill=0.08, inset=0.15))
wall('W', f, 6.79, 37.24, 0.0, Z_EAVE, ops)
band('W', f, 6.79, 37.24, 0.0, 0.7, proud=0.08)
band('W', f, 6.79, 37.24, 7.8, 8.2, proud=0.08)
cornice('W', f, 6.79, 37.24, proj=0.14)
# entrance recess: the manifest bound (X >= -74.3) keeps the steps inside the recess (change log)
box('Stone', 'Limestone', -74.15, -71.95, 16.55, 17.0, 0.0, 4.6)
box('Stone', 'Limestone', -74.15, -71.95, 27.0, 27.45, 0.0, 4.6)
box('Stone', 'Limestone', -73.7, -71.95, 17.0, 27.0, 4.6, 4.9)
steps('W', -72.35, 17.0, 27.0, 1.1, 6)
box('Steps', 'Limestone', -72.35, -71.6, 17.0, 27.0, 0.0, 1.1)
glazing('W', -71.95, 17.0, 27.0, 1.1, 4.6, 7, zs=(3.5,), inset=0.0, door_below=3.5)
band('W', f, 16.6, 27.4, 4.6, 5.0, proud=0.12, group='Glazing', mat='Bronze')
for yy in (18.6, 22.0, 25.4):
    rail('W', -72.35, yy, 0.0, -1.8, 0.0, 1.1)

# West Foyer projection: brick piers (f -73.1) flank a recessed limestone front (f -72.1) with three bays
FY = (-6.1, -2.5, 1.1)
f = -72.1
ops = []
for yc in FY:
    u0, u1 = yc - 1.5, yc + 1.5
    ops.append((u0, u1, 1.1, 7.3))
    glazing('W', f, u0, u1, 1.1, 3.7, 3, zs=(3.0,), inset=0.5, door_below=3.0)
    wbox('W', f, u0, u1, 3.7, 4.4, 0.40, 0.56, 'Glazing', 'Grille')
    glazing('W', f, u0, u1, 4.4, 7.3, 4, zs=(5.37, 6.33), inset=0.5)
    surround('W', f, u0, u1, 1.1, 7.3, w=0.4, proud=0.3, sill=0)
wall('W', f, -7.74, 2.7, 0.0, Z_LOW, ops, group='Stone', mat='Limestone')
coping('W', f, -7.74, 2.7, Z_LOW)
steps('W', -72.5, -7.74, 2.7, 1.1, 6)
box('Steps', 'Limestone', -72.5, -71.6, -7.74, 2.7, 0.0, 1.1)
for yy in (-7.45, -4.3, -0.7, 2.4):
    rail('W', -72.5, yy, 0.0, -1.8, 0.0, 1.1)
for y0, y1 in ((-8.04, -7.74), (2.7, 3.0)):  # cheek walls with lamp pylons
    box('Stone', 'Limestone', -74.3, -73.1, y0, y1, 0.0, 1.5)
    box('Stone', 'Limestone', -74.3, -73.95, y0 - 0.05, y1 + 0.05, 0.0, 2.3)
    box('Lamps', 'Lamp', -74.28, -73.97, y0, y1, 2.3, 2.75)
f = -73.1
ops = [win('W', f, yc, 0.8, 2.0, 3.1, sur=0.15, proud=0.04, sill=0.06) for yc in (-11.4, -10.1, -8.8, 4.0, 5.4)]
for a, b in ((-12.42, -7.74), (2.7, 6.79)):
    wall('W', f, a, b, 0.0, Z_LOW, ops)
    band('W', f, a, b, 0.0, 0.7, proud=0.08)
    coping('W', f, a, b, Z_LOW)
wall('N', -7.74, -73.1, -72.1, 0.0, Z_LOW); coping('N', -7.74, -73.1, -72.1, Z_LOW)
wall('S', 2.7, -73.1, -72.1, 0.0, Z_LOW); coping('S', 2.7, -73.1, -72.1, Z_LOW)
wall('S', -12.42, -73.1, -70.6, 0.0, Z_LOW); coping('S', -12.42, -73.1, -70.6, Z_LOW)
band('S', -12.42, -73.1, -70.6, 0.0, 0.7, proud=0.08)
wall('S', 6.79, -74.15, -73.1, 0.0, Z_LOW)  # Loeb corner step north of the foyer

# west wing (blank brick, carved relief panel; dossier 4.3)
f = -70.6
wall('W', f, -48.36, -12.42, 0.0, Z_LOW)
band('W', f, -48.36, -12.42, 0.0, 0.6, proud=0.08)
coping('W', f, -48.36, -12.42, Z_LOW)
band('W', f, -39.5, -36.5, 2.7, 6.9, proud=0.10)
for yy, zz, w, h in ((-38.9, 5.6, 0.9, 0.9), (-37.6, 4.9, 0.7, 1.4), (-38.4, 3.4, 1.3, 0.7), (-37.2, 3.3, 0.5, 0.9),
                     (-38.0, 6.2, 1.6, 0.35), (-38.6, 4.4, 0.4, 0.8)):
    wbox('W', f, yy - w / 2, yy + w / 2, zz - h / 2, zz + h / 2, -0.24, 0.0, 'Stone', 'Limestone')

# walls of the 13 m blocks above the 9.5 m roofs
wall('S', 6.79, -74.15, -57.5, Z_LOW, Z_EAVE)
band('S', 6.79, -74.15, -57.5, 9.5, 9.8)
cornice('S', 6.79, -74.15, -57.5)
f = -57.5  # main block above the West Foyer: five three-light windows (estimate; change log)
ops = [upper_win('W', f, yc, w=2.2, ncol=3, z0=9.9, z1=11.5) for yc in (0.0, -6.0, -12.0, -18.0, -24.0)]
wall('W', f, -28.0, 6.79, Z_LOW, Z_EAVE, ops)
band('W', f, -28.0, 6.79, 9.5, 9.8)
cornice('W', f, -28.0, 6.79)
wall('S', -28.0, -57.5, -43.4, Z_LOW, Z_EAVE)
band('S', -28.0, -57.5, -43.4, 9.5, 9.8)
cornice('S', -28.0, -57.5, -43.4)
wall('W', -43.4, -48.36, -28.0, Z_LOW, Z_EAVE)
band('W', -43.4, -48.36, -28.0, 9.5, 9.8)
cornice('W', -43.4, -48.36, -28.0)

# ----------------------------------------------------------------------------
# 9. North side (dossier 4.4; estimate except heights: no frontal photograph)
# ----------------------------------------------------------------------------
f = 37.24  # Loeb north wall
ops = [door('N', f, xc - 0.9, xc + 0.9, 2.4) for xc in (-70.0, -45.0)]
ops += [win('N', f, xc, 0.9, 10.6, 11.5, sur=0.18, proud=0.05, sill=0.08, inset=0.15) for xc in (-62.0, -56.0, -50.0)]
wall('N', f, -74.15, -38.82, 0.0, Z_EAVE, ops)
band('N', f, -74.15, -38.82, 0.0, 0.7, proud=0.08)
band('N', f, -74.15, -38.82, 7.8, 8.2, proud=0.08)
cornice('N', f, -74.15, -38.82)
for xc in (-70.0, -45.0):
    box('Steps', 'Concrete', xc - 1.4, xc + 1.4, 37.24, 38.6, 0.0, 0.15)

FT = 23.5  # stage house (fly tower), LiDAR 23.1 deck / 23.5-23.8 edges
ops = [door('N', 42.06, -33.6, -29.6, 6.0)]
ops += [win('N', 42.06, xc, 1.0, 1.6, 3.2, sur=0, inset=0.15) for xc in (-36.6, -26.6)]
wall('N', 42.06, -38.83, -24.46, 0.0, FT, ops)
wall('E', -24.46, 7.5, 42.06, 0.0, FT)
wall('W', -38.82, 7.5, 42.06, 0.0, FT, [(15.1, 30.1, 1.1, 8.6)])  # proscenium opening (inside the Loeb)
wall('S', 7.5, -38.82, -24.46, 0.0, FT)
for o, f2, a, b in (('N', 42.06, -38.83, -24.46), ('E', -24.46, 7.5, 42.06), ('W', -38.82, 7.5, 42.06),
                    ('S', 7.5, -38.82, -24.46)):
    coping(o, f2, a, b, FT + 0.3, depth=0.5)
band('N', 42.06, -38.83, -24.46, 0.0, 0.7, proud=0.08)
band('W', -38.82, 37.33, 42.06, 0.0, 0.7, proud=0.08)
band('E', -24.46, 37.2, 42.06, 0.0, 0.7, proud=0.08)

f = 37.2  # scene shop north wall: large scenery door
ops = [door('N', f, -21.3, -17.3, 5.0)]
wall('N', f, -24.46, -14.1, 0.0, Z_LOW, ops)
band('N', f, -24.46, -14.1, 0.0, 0.6, proud=0.08)
coping('N', f, -24.46, -14.1, Z_LOW)
f = -14.1  # scene shop east wall: loading dock (platform, two dock doors, canopy)
ops = [door('E', f, yc - 1.5, yc + 1.5, 4.1, z0=1.1) for yc in (25.0, 30.0)]
wall('E', f, 15.3, 37.2, 0.0, Z_LOW, ops)
band('E', f, 20.59, 37.2, 0.0, 0.6, proud=0.08)
coping('E', f, 15.3, 37.2, Z_LOW)
box('Steps', 'Concrete', -14.1, -11.9, 22.8, 32.2, 0.0, 1.1)
box('Canopy', 'Concrete', -14.1, -11.4, 22.6, 32.4, 4.6, 4.85)
box('Canopy', 'Bronze', -11.45, -11.35, 22.6, 32.4, 4.45, 4.9)

f = 20.5  # north strip (5 m): service yard doors
ops = [door('N', f, xc - 1.5, xc + 1.5, 3.6) for xc in (-6.0, 2.0)] + [door('N', f, 7.5, 8.5, 2.2)]
wall('N', f, -14.1, 12.33, 0.0, 5.0, ops)
band('N', f, -14.1, 12.33, 0.0, 0.6, proud=0.08)
coping('N', f, -14.1, 12.33, 5.0, depth=0.4)

f = 15.3  # main block north part above the strip
ops = []
for xc in (-8.0, 0.0, 8.0):
    ops.append(win('N', f, xc, 2.2, 6.0, 8.0, ncol=3))
    ops.append(upper_win('N', f, xc, w=2.2, z0=9.8, z1=11.4))
wall('N', f, -14.1, 12.3, 5.0, Z_EAVE, ops)
band('N', f, -14.1, 12.3, 9.3, 9.8)
cornice('N', f, -14.1, 12.3)
wall('W', -14.1, 7.5, 15.3, Z_LOW, Z_EAVE)
cornice('W', -14.1, 7.5, 15.3)
wall('N', 7.5, -24.46, -14.1, Z_LOW, Z_EAVE)
cornice('N', 7.5, -24.46, -14.1)


# ----------------------------------------------------------------------------
# 10. NE block (1913 library; dossier 4.2/4.4): limestone base and belt, paired windows, cornice
# ----------------------------------------------------------------------------
def ne_bay(o, f, uc, w=1.7, storeys=((1.6, 4.4), (5.6, 9.2)), make=True):
    ops = []
    for z0, z1 in storeys:
        if make:
            win(o, f, uc, w, z0, z1, ncol=2, zs=(z0 + 0.72 * (z1 - z0),), sur=0.24)
        ops.append((uc - w / 2, uc + w / 2, z0, z1))
    return ops


def ne_bands(o, f, u0, u1, eave):
    band(o, f, u0, u1, 0.0, 1.2, proud=0.10)
    band(o, f, u0, u1, 4.8, 5.2, proud=0.08)
    cornice(o, f, u0, u1, z_top=eave, proj=0.45)


# south range east end (eave 12.0) with a shallow central projection (f 51.65)
proj_ops = ne_bay('E', 51.65, -12.4) + ne_bay('E', 51.65, -8.0)
wall('E', 51.65, -14.6, -5.8, 0.0, 12.0, proj_ops)
ne_bands('E', 51.65, -14.6, -5.8, 12.0)
ops = ne_bay('E', 51.3, -16.8) + ne_bay('E', 51.3, -4.2)
wall('E', 51.3, -19.06, -2.64, 0.0, 12.0, ops + proj_ops)
ne_bands('E', 51.3, -19.06, -2.64, 12.0)
ops = []
for yc in (0.3, 3.4, 6.5):  # central part, recessed (eave 11.2)
    ops += ne_bay('E', 49.6, yc, w=1.5)
wall('E', 49.6, -2.64, 9.44, 0.0, 11.2, ops)
ne_bands('E', 49.6, -2.64, 9.44, 11.2)
wall('N', -2.64, 49.6, 51.3, 0.0, 12.0)
wall('S', 9.44, 49.6, 51.0, 0.0, Z_EAVE)
ops = []
for yc in (12.2, 16.6, 21.0, 25.4, 29.6):  # east wing (eave 13.0)
    ops += ne_bay('E', 51.0, yc)
wall('E', 51.0, 9.44, 31.76, 0.0, Z_EAVE, ops)
ne_bands('E', 51.0, 9.44, 31.76, Z_EAVE)
ops = []
for xc in (40.2, 43.9, 47.6):
    ops += ne_bay('N', 31.76, xc)
wall('N', 31.76, 36.8, 51.0, 0.0, Z_EAVE, ops)
ne_bands('N', 31.76, 36.8, 51.0, Z_EAVE)
ops = []
for xc in (16.0, 19.7, 23.4):
    ops += ne_bay('N', 31.66, xc)
wall('N', 31.66, 12.5, 26.9, 0.0, Z_EAVE, ops)
ne_bands('N', 31.66, 12.5, 26.9, Z_EAVE)
ops = []
for yc in (23.0, 28.0):
    ops += ne_bay('W', 12.5, yc)
wall('W', 12.5, 9.5, 31.66, 0.0, Z_EAVE, ops)
ne_bands('W', 12.5, 15.3, 31.66, Z_EAVE)
# wing faces toward the stacks (full height at the short steps, above the stacks roof elsewhere)
wall('E', 26.9, 30.25, 31.66, 0.0, Z_EAVE)
wall('E', 26.9, 9.5, 30.25, 11.0, Z_EAVE)
cornice('E', 26.9, 9.5, 31.66, proj=0.45)
wall('W', 36.8, 30.34, 31.76, 0.0, Z_EAVE)
wall('W', 36.8, 9.5, 30.34, 11.0, Z_EAVE)
cornice('W', 36.8, 9.5, 31.76, proj=0.45)
# wing south faces above the central part's north hip
wall('S', 9.5, 12.5, 26.9, 0.0, Z_EAVE)
wall('S', 9.5, 36.8, 51.0, 0.0, Z_EAVE)
cornice('S', 9.5, 12.5, 26.9, proj=0.3)
cornice('S', 9.5, 36.8, 51.0, proj=0.3)
wall('N', -19.1, 12.3, 41.5, 11.0, Z_EAVE)  # strip between the south-range eave and the S1a eave

# stacks (flat roof 11.3; narrow stack windows)
f = 30.25
ops = []
for xc in (28.4, 30.9, 33.4, 35.9):
    for z0, z1 in ((7.0, 8.6), (9.3, 10.7)):
        ops.append(win('N', f, xc, 0.9, z0, z1, sur=0.15, proud=0.04, sill=0.06))
for xc in (28.4, 35.9):
    for z0, z1 in ((1.6, 3.2), (4.0, 5.6)):
        ops.append(win('N', f, xc, 0.9, z0, z1, sur=0.15, proud=0.04, sill=0.06))
wall('N', f, 26.9, 36.8, 0.0, 11.6, ops)
band('N', f, 26.9, 36.8, 0.0, 1.2, proud=0.10)
coping('N', f, 26.9, 36.8, 11.6, depth=0.4)

# north porch (LiDAR 6.3-8.6): limestone entrance block, L-shaped
PH = 6.3
L = dict(group='Stone', mat='Limestone')
wall('W', 30.14, 30.25, 34.37, 0.0, PH, [win('W', 30.14, 32.3, 1.2, 1.6, 4.2, sur=0)], **L)
wall('N', 34.37, 30.14, 34.27, 0.0, PH, [win('N', 34.37, 32.2, 1.6, 1.6, 4.2, ncol=2, sur=0)], **L)
wall('W', 34.27, 34.37, 36.35, 0.0, PH, **L)
pd = (37.2, 39.2, 0.6, 3.3)
glazing('N', 36.35, pd[0], pd[1], pd[2], pd[3], 2, zs=(2.9,), inset=0.2, door_below=2.9)
surround('N', 36.35, pd[0], pd[1], pd[2], pd[3], w=0.35, proud=0.10, sill=0)
wall('N', 36.35, 34.27, 41.83, 0.0, PH, [pd, win('N', 36.35, 35.6, 1.2, 1.6, 4.2, sur=0),
                                          win('N', 36.35, 40.7, 1.2, 1.6, 4.2, sur=0)], **L)
steps('N', 36.35, 36.8, 39.6, 0.6, 3)
wall('E', 41.83, 33.86, 36.35, 0.0, PH, **L)
wall('S', 33.86, 35.0, 41.83, 0.0, PH, **L)
wall('E', 35.0, 30.25, 33.86, 0.0, PH, **L)
for o, f2, a, b in (('W', 30.14, 30.25, 34.37), ('N', 34.37, 30.14, 34.27), ('N', 36.35, 34.27, 41.83),
                    ('E', 41.83, 33.86, 36.35), ('S', 33.86, 35.0, 41.83), ('E', 35.0, 30.25, 33.86)):
    cornice(o, f2, a, b, z_top=PH, proj=0.25)

# light slot (X 12.3..14.5, Y -4..9.5, open to grade in the LiDAR): windowed walls on both sides
ops = []
for yc in (-1.5, 2.5, 6.5):
    for z0, z1 in ((1.7, 4.1), (6.0, 8.1), (9.8, 11.6)):
        ops.append(win('E', 12.35, yc, 1.6, z0, z1, ncol=2, sur=0))
wall('E', 12.35, -19.1, 2.0, 0.0, Z_DECK, ops)
wall('E', 12.35, 2.0, 9.5, 0.0, Z_EAVE, ops)
ops = []
for yc in (-1.5, 2.5, 6.5):
    for z0, z1 in ((1.7, 4.4), (5.6, 9.2)):
        ops.append(win('W', 14.5, yc, 1.5, z0, z1, ncol=2, sur=0))
wall('W', 14.5, -4.0, 9.5, 0.0, 11.2, ops)
wall('N', -4.0, 12.35, 14.5, 0.0, 12.0)
wall('S', 9.5, 12.35, 14.5, 0.0, Z_EAVE)

# ----------------------------------------------------------------------------
# 11. Flat roofs (membrane decks inside the parapets)
# ----------------------------------------------------------------------------
box('Roof', 'Membrane', -70.15, -57.5, -47.91, 6.79, 8.8, 9.1)    # west wing
box('Roof', 'Membrane', -71.65, -70.15, -11.97, 6.79, 8.8, 9.1)   # foyer projection (to the Loeb wall W1)
box('Roof', 'Membrane', -72.65, -71.65, -11.97, -7.74, 8.8, 9.1)
box('Roof', 'Membrane', -72.65, -71.65, 2.7, 6.79, 8.8, 9.1)
box('Roof', 'Membrane', -57.5, -43.4, -47.91, -28.0, 8.8, 9.1)    # Fowler
box('Roof', 'Membrane', -24.01, -14.1, 7.5, 36.75, 8.8, 9.1)      # scene shop
box('Roof', 'Membrane', -13.65, 12.3, 15.3, 20.05, 4.4, 4.6)      # north strip
box('Roof', 'Membrane', 26.9, 36.8, 9.5, 29.8, 11.1, 11.3)        # stacks
box('Roof', 'Membrane', -38.37, -24.91, 7.95, 41.61, 22.8, 23.1)  # stage house
box('Roof', 'Louvre', -33.0, -30.0, 19.0, 30.0, 23.1, 23.9)       # smoke-vent housing (LiDAR 24.0)
box('Roof', 'Membrane', -33.1, -29.9, 18.9, 30.1, 23.9, 24.0)

# ----------------------------------------------------------------------------
# 12. Hipped roofs (LiDAR 2017 DSM, dossier 5): red tile hips around membrane decks; ballast on the Loeb
# ----------------------------------------------------------------------------
H = 4.5
frustum('Roof', 'Tile', -58.0, 12.3, -28.5, 7.5, Z_EAVE, Z_DECK, iw=H, ie=0, is_=H, in_=H, top_mat='Membrane')
frustum('Roof', 'Tile', -14.6, 12.8, 2.0, 15.8, Z_EAVE, 15.8, iw=H, ie=H, is_=0, in_=H, top_mat='Membrane')
frustum('Roof', 'Tile', -43.9, 41.5, -47.1, -19.1, Z_EAVE, Z_DECK, iw=H, ie=0, is_=H, in_=0, top_mat='Membrane')
frustum('Roof', 'Tile', 41.5, 60.9, -46.8, -18.6, Z_EAVE, Z_DECK, iw=0, ie=H, is_=H, in_=H, top_mat='Membrane')
frustum('Roof', 'Tile', -43.9, -28.0, -50.46, -40.0, Z_EAVE, Z_DECK, iw=H, ie=H, is_=H, in_=0, top_mat='Membrane')
frustum('Roof', 'Tile', 24.6, 40.65, -50.1, -40.0, Z_EAVE, Z_DECK, iw=H, ie=H, is_=H, in_=0, top_mat='Membrane')
frustum('Roof', 'Tile', -74.3, -53.0, 6.29, 37.74, Z_EAVE, 16.02, iw=H, ie=0, is_=H, in_=H, top_mat='Ballast')
frustum('Roof', 'Tile', -53.0, -38.8, 1.0, 37.74, Z_EAVE, 16.02, iw=0, ie=0, is_=0, in_=H, top_mat='Ballast')
frustum('Roof', 'Tile', 12.3, 51.8, -19.1, -3.5, 12.0, 16.0, iw=5.0, ie=6.0, is_=7.55, in_=7.55, top_mat='Tile')
frustum('Roof', 'Tile', 14.2, 49.9, -5.0, 9.8, 11.2, 14.4, iw=6.0, ie=6.0, is_=0, in_=3.5, top_mat='Membrane')
frustum('Roof', 'Tile', 12.0, 27.4, 9.5, 32.16, Z_EAVE, 16.8, iw=7.65, ie=7.65, is_=7.4, in_=7.86, top_mat='Tile')
frustum('Roof', 'Tile', 36.3, 51.5, 9.5, 32.26, Z_EAVE, 16.8, iw=7.55, ie=7.55, is_=7.4, in_=7.96, top_mat='Tile')
frustum('Roof', 'Tile', 29.9, 35.25, 30.25, 34.62, PH, 8.4, iw=2.0, ie=2.0, is_=0, in_=2.0, top_mat='Membrane')
frustum('Roof', 'Tile', 34.0, 42.08, 33.61, 36.6, PH, 8.4, iw=0, ie=1.4, is_=1.4, in_=1.4, top_mat='Membrane')

# mechanical penthouse on the main deck (LiDAR 20.3-20.4): brick, louvre panels, limestone rim
box('Penthouse', 'Brick', -23.0, 8.0, -29.0, -21.0, 15.9, 20.0)
box('Penthouse', 'Concrete', -22.9, 7.9, -28.9, -21.1, 20.0, 20.25)
for x0, x1, y0, y1 in ((-23.1, 8.1, -29.1, -28.8), (-23.1, 8.1, -21.2, -20.9), (-23.1, -22.8, -29.1, -20.9),
                       (7.8, 8.1, -29.1, -20.9)):
    box('Penthouse', 'Limestone', x0, x1, y0, y1, 20.0, 20.38)
for xc in (-18.0, -10.0, -2.0, 4.5):
    wbox('S', -29.0, xc - 1.5, xc + 1.5, 17.0, 19.2, -0.05, 0.02, 'Penthouse', 'Louvre')
    wbox('N', -21.0, xc - 1.5, xc + 1.5, 17.0, 19.2, -0.05, 0.02, 'Penthouse', 'Louvre')
for yc in (-26.5, -23.5):
    wbox('W', -23.0, yc - 1.0, yc + 1.0, 17.0, 19.2, -0.05, 0.02, 'Penthouse', 'Louvre')
    wbox('E', 8.0, yc - 1.0, yc + 1.0, 17.0, 19.2, -0.05, 0.02, 'Penthouse', 'Louvre')

# domed roof ventilators and two rooftop units on the decks
for vx, vy in ((-30.0, -36.0), (-15.0, -36.0), (0.0, -36.0), (15.0, -36.0), (30.0, -36.0),
               (-45.0, -10.0), (-35.0, -2.0), (-5.0, -8.0)):
    cyl('Roof', 'Louvre', vx, vy, 0.6, 0.6, Z_DECK, 16.9, seg=16)
    for r, z0, z1 in ((0.78, 16.9, 17.0), (0.6, 17.0, 17.14), (0.36, 17.14, 17.24)):
        cyl('Roof', 'Rail', vx, vy, r, r, z0, z1, seg=16)
box('Roof', 'ServiceDoor', -48.0, -44.0, -15.0, -12.0, Z_DECK, 17.6)
box('Roof', 'ServiceDoor', 20.0, 24.0, -33.0, -30.5, Z_DECK, 17.4)
