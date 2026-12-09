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


def mat_brick(key, rgb, mortar, bw=0.205, rh=0.0675, ms=0.0095, var=0.13, rough=0.88, along='xy', bump=True,
              dark=None):
    """dark (r04): explicit Color2 so the per-brick tint runs from a light stretcher to a dark clinker/header."""
    m, nt, p = _nt('Stewart2_' + key)
    comb, tc = _uvz(nt, along)
    bt = nt.nodes.new('ShaderNodeTexBrick')
    bt.offset = 0.5; bt.squash = 1.0
    _set(bt, 'Scale', 1.0); _set(bt, 'Brick Width', bw); _set(bt, 'Row Height', rh)
    _set(bt, 'Mortar Size', ms); _set(bt, 'Bias', 0.0)
    _set(bt, 'Color1', (*[min(1, c * (1 + var)) for c in rgb], 1))
    _set(bt, 'Color2', (*(dark if dark else [c * (1 - var) for c in rgb]), 1))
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


def _ramp(nt, stops):
    r = nt.nodes.new('ShaderNodeValToRGB')
    els = r.color_ramp.elements
    els[0].position = stops[0][0]; els[0].color = (*stops[0][1], 1)
    els[1].position = stops[-1][0]; els[1].color = (*stops[-1][1], 1)
    for pos, col in stops[1:-1]:
        e = els.new(pos); e.color = (*col, 1)
    return r


def _mixrgb(nt, blend, fac, a_out, b_out, dst):
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = blend
    fs = next(s for s in mx.inputs if s.type == 'VALUE' and s.name == 'Factor')
    if isinstance(fac, float):
        fs.default_value = fac
    else:
        nt.links.new(fac, fs)
    cols = [s for s in mx.inputs if s.type == 'RGBA']
    for sock, src in ((cols[0], a_out), (cols[1], b_out)):
        if isinstance(src, tuple):
            sock.default_value = (*src, 1)
        else:
            nt.links.new(src, sock)
    out = next(s for s in mx.outputs if s.type == 'RGBA')
    if dst is not None:
        nt.links.new(out, dst)
    return out


def mat_tile(key, rgb=(0.46, 0.085, 0.040), rgb2=(0.30, 0.055, 0.028)):
    """r03: darker red-brown barrel tile with relief (review_r01 roof item; indiana_ortho_2023_leafoff,
    wm_hawkins_se_oblique): sine ribs at a 0.25 m pitch along X and Y (down-slope ribs on every hip face,
    course lines across), noise colour variation, ribs darken the grooves."""
    m, nt, p = _nt('Stewart2_' + key)
    try:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        add = nt.nodes.new('ShaderNodeMath'); add.operation = 'ADD'
        for i, ax in enumerate(('X', 'Y')):
            w = nt.nodes.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = ax
            _set(w, 'Scale', 1.26); _set(w, 'Distortion', 0.0)
            nt.links.new(tc.outputs['Object'], w.inputs['Vector'])
            nt.links.new(w.outputs['Fac'], add.inputs[i])
        n = nt.nodes.new('ShaderNodeTexNoise'); _set(n, 'Scale', 4.0); _set(n, 'Detail', 2.0)   # r04 per-tile
        nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
        r = _ramp(nt, ((0.0, rgb2), (1.0, rgb)))
        nt.links.new(n.outputs['Fac'], r.inputs['Fac'])
        g = _ramp(nt, ((0.0, (0.55, 0.55, 0.55)), (2.0 / 2.0, (1.0, 1.0, 1.0))))
        hm = nt.nodes.new('ShaderNodeMath'); hm.operation = 'MULTIPLY'; hm.inputs[1].default_value = 0.5
        nt.links.new(add.outputs[0], hm.inputs[0]); nt.links.new(hm.outputs[0], g.inputs['Fac'])
        _mixrgb(nt, 'MULTIPLY', 1.0, r.outputs['Color'], g.outputs['Color'], p.inputs['Base Color'])
        b = nt.nodes.new('ShaderNodeBump'); _set(b, 'Strength', 0.7); _set(b, 'Distance', 0.03)
        nt.links.new(hm.outputs[0], b.inputs['Height']); nt.links.new(b.outputs['Normal'], p.inputs['Normal'])
    except Exception as exc:
        REP['notes'].append('mat_tile fallback: %s' % exc)
        _set(p, 'Base Color', (*rgb, 1))
    _set(p, 'Roughness', 0.62)
    m.diffuse_color = (*rgb, 1)
    MATS[key] = m
    return m


def mat_mural(key):
    """r03: E. Savage 'The Spirit of the Land Grant College' (1961, ea_1350): a dense figure field in muted earth
    tones, cream, slate blue and olive - large noise bands (figure groups) broken into flat cells of different
    value (figures, drapery), fine noise as brushwork relief. A procedural stand-in, not a copy of the painting."""
    m, nt, p = _nt('Stewart2_' + key)
    try:
        # r04 (review_r03 'pale abstract texture'): dark, dense figure field - tall Voronoi cells (standing figures,
        # drapery) in dark umber / oxblood / ochre / slate / olive with a few light flesh and cream highlights,
        # dark outlines along the cell edges, large noise groups darken whole passages (ea_1350).
        tc = nt.nodes.new('ShaderNodeTexCoord')
        mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (1.0, 1.7, 0.75)
        nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
        vo = nt.nodes.new('ShaderNodeTexVoronoi'); _set(vo, 'Scale', 2.1)
        nt.links.new(mp.outputs['Vector'], vo.inputs['Vector'])
        bw = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(vo.outputs['Color'], bw.inputs[0])
        r1 = _ramp(nt, ((0.0, (0.035, 0.028, 0.024)), (0.18, (0.16, 0.055, 0.035)), (0.32, (0.30, 0.17, 0.07)),
                        (0.46, (0.07, 0.09, 0.12)), (0.58, (0.55, 0.38, 0.24)), (0.68, (0.12, 0.13, 0.07)),
                        (0.80, (0.70, 0.62, 0.46)), (0.90, (0.20, 0.12, 0.08)), (1.0, (0.05, 0.045, 0.04))))
        r1.color_ramp.interpolation = 'CONSTANT'
        nt.links.new(bw.outputs[0], r1.inputs['Fac'])
        ve = nt.nodes.new('ShaderNodeTexVoronoi'); ve.feature = 'DISTANCE_TO_EDGE'; _set(ve, 'Scale', 2.1)
        nt.links.new(mp.outputs['Vector'], ve.inputs['Vector'])
        eg = _ramp(nt, ((0.0, (0.15, 0.15, 0.15)), (0.05, (1.0, 1.0, 1.0))))
        nt.links.new(ve.outputs['Distance'], eg.inputs['Fac'])
        n1 = nt.nodes.new('ShaderNodeTexNoise'); _set(n1, 'Scale', 0.6); _set(n1, 'Detail', 3.0)
        nt.links.new(tc.outputs['Object'], n1.inputs['Vector'])
        g = _ramp(nt, ((0.3, (0.45, 0.45, 0.45)), (0.7, (1.0, 1.0, 1.0))))
        nt.links.new(n1.outputs['Fac'], g.inputs['Fac'])
        c1 = _mixrgb(nt, 'MULTIPLY', 1.0, r1.outputs['Color'], eg.outputs['Color'], None)
        _mixrgb(nt, 'MULTIPLY', 1.0, c1, g.outputs['Color'], p.inputs['Base Color'])
        n2 = nt.nodes.new('ShaderNodeTexNoise'); _set(n2, 'Scale', 18.0); _set(n2, 'Detail', 4.0)
        nt.links.new(tc.outputs['Object'], n2.inputs['Vector'])
        b = nt.nodes.new('ShaderNodeBump'); _set(b, 'Strength', 0.08)
        nt.links.new(n2.outputs['Fac'], b.inputs['Height']); nt.links.new(b.outputs['Normal'], p.inputs['Normal'])
    except Exception as exc:
        REP['notes'].append('mat_mural fallback: %s' % exc)
        _set(p, 'Base Color', (0.45, 0.36, 0.26, 1))
    _set(p, 'Roughness', 0.8)
    m.diffuse_color = (0.45, 0.36, 0.26, 1)
    MATS[key] = m
    return m


def mat_diamond(key, rgb, dark, tile=0.9, k=0.82):
    """r03: light terrazzo / marble tiles with small dark diamonds at the tile corners (West Foyer, ea_1350):
    the L1 distance from the tile centre, |fx - 0.5| + |fy - 0.5| > k, marks a diamond round every corner."""
    m, nt, p = _nt('Stewart2_' + key)
    try:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
        acc = nt.nodes.new('ShaderNodeMath'); acc.operation = 'ADD'
        for i in (0, 1):
            prev = sep.outputs[i]
            for op, val in (('DIVIDE', tile), ('FRACT', None), ('SUBTRACT', 0.5), ('ABSOLUTE', None)):
                mn = nt.nodes.new('ShaderNodeMath'); mn.operation = op
                if val is not None:
                    mn.inputs[1].default_value = val
                nt.links.new(prev, mn.inputs[0]); prev = mn.outputs[0]
            nt.links.new(prev, acc.inputs[i])
        gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = k
        nt.links.new(acc.outputs[0], gt.inputs[0])
        n = nt.nodes.new('ShaderNodeTexNoise'); _set(n, 'Scale', 5.0); _set(n, 'Detail', 6.0)
        nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
        r = _ramp(nt, ((0.0, rgb), (1.0, tuple(c * 0.88 for c in rgb))))
        nt.links.new(n.outputs['Fac'], r.inputs['Fac'])
        _mixrgb(nt, 'MIX', gt.outputs[0], r.outputs['Color'], dark, p.inputs['Base Color'])
    except Exception as exc:
        REP['notes'].append('mat_diamond fallback: %s' % exc)
        _set(p, 'Base Color', (*rgb, 1))
    _set(p, 'Roughness', 0.22)
    m.diffuse_color = (*rgb, 1)
    MATS[key] = m
    return m


def mat_speckle(key, base, dark, light, scale=55.0, lo=0.40, hi=0.60, rough=0.22):
    """Terrazzo: base colour with small dark and light chips (constant colour ramp on fine noise; r04)."""
    m, nt, p = _nt('Stewart2_' + key)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    n = nt.nodes.new('ShaderNodeTexNoise'); _set(n, 'Scale', scale); _set(n, 'Detail', 1.0)
    nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    cr = ramp.color_ramp
    cr.interpolation = 'CONSTANT'
    cr.elements[0].position = 0.0; cr.elements[0].color = (*light, 1)
    cr.elements[1].position = lo; cr.elements[1].color = (*base, 1)
    cr.elements.new(hi).color = (*dark, 1)
    nt.links.new(n.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], p.inputs['Base Color'])
    _set(p, 'Roughness', rough)
    m.diffuse_color = (*base, 1)
    MATS[key] = m
    return m


def mat_chevron_carpet(key, grey, dark, gold, period=2.4, plank=(0.60, 0.30), rough=0.95):
    """r04 Welcome Center carpet (pt_welcome_5114): planks in a chevron - the X coordinate is folded every period
    (m = |fract(x / P) - 0.5| * P) and added to Y, so brick-texture courses run as zig-zag stripes; the per-plank
    random tint picks grey (most), charcoal or gold planks through a constant ramp."""
    m, nt, p = _nt('Stewart2_' + key)
    try:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
        prev = sep.outputs[0]
        for op, val in (('DIVIDE', period), ('FRACT', None), ('SUBTRACT', 0.5), ('ABSOLUTE', None),
                        ('MULTIPLY', period)):
            mn = nt.nodes.new('ShaderNodeMath'); mn.operation = op
            if val is not None:
                mn.inputs[1].default_value = val
            nt.links.new(prev, mn.inputs[0]); prev = mn.outputs[0]
        ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'
        nt.links.new(prev, ad.inputs[0]); nt.links.new(sep.outputs[1], ad.inputs[1])
        cb = nt.nodes.new('ShaderNodeCombineXYZ')
        nt.links.new(sep.outputs[0], cb.inputs[0]); nt.links.new(ad.outputs[0], cb.inputs[1])
        bt = nt.nodes.new('ShaderNodeTexBrick'); bt.offset = 0.5; bt.squash = 1.0
        _set(bt, 'Scale', 1.0); _set(bt, 'Brick Width', plank[0]); _set(bt, 'Row Height', plank[1])
        _set(bt, 'Mortar Size', 0.006); _set(bt, 'Color1', (0, 0, 0, 1)); _set(bt, 'Color2', (1, 1, 1, 1))
        _set(bt, 'Mortar', (0.5, 0.5, 0.5, 1))
        nt.links.new(cb.outputs[0], bt.inputs['Vector'])
        bw = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(bt.outputs['Color'], bw.inputs[0])
        ramp = nt.nodes.new('ShaderNodeValToRGB'); cr = ramp.color_ramp; cr.interpolation = 'CONSTANT'
        cr.elements[0].position = 0.0; cr.elements[0].color = (*gold, 1)
        cr.elements[1].position = 0.20; cr.elements[1].color = (*dark, 1)
        cr.elements.new(0.42).color = (*grey, 1)
        nt.links.new(bw.outputs[0], ramp.inputs['Fac'])
        nt.links.new(ramp.outputs['Color'], p.inputs['Base Color'])
    except Exception as exc:
        REP['notes'].append('mat_chevron_carpet fallback: %s' % exc)
        _set(p, 'Base Color', (*grey, 1))
    _set(p, 'Roughness', rough)
    m.diffuse_color = (*grey, 1)
    MATS[key] = m
    return m


# exterior
# r04 (review_r03: salmon brick): deep red-brown stretchers with dark clinker / header bricks and a darker mortar
# (pmu_stewart_1_se_drone, pced_stew_clean)
mat_brick('Brick', (0.235, 0.080, 0.050), (0.30, 0.29, 0.27), var=0.15, dark=(0.085, 0.034, 0.026))
mat_noise('Limestone', (0.74, 0.70, 0.62), (0.66, 0.62, 0.54), scale=1.6, rough=0.78, bump=0.05)
mat_tile('Tile')                                                      # r03: darker barrel tile with relief
mat_noise('Membrane', (0.74, 0.74, 0.72), (0.66, 0.66, 0.64), scale=0.6, rough=0.85)
mat_noise('Ballast', (0.36, 0.36, 0.35), (0.28, 0.28, 0.28), scale=9.0, rough=0.95, bump=0.15)
mat_plain('Bronze', (0.075, 0.062, 0.050), rough=0.38, metal=0.6)
mat_glass('Glass')
# r02: tall-bay spandrels are red-brown vertically ribbed panels (pmu_stewart_1_se_drone crops, pixel ~144,102,77)
mat_wave('Spandrel', (0.30, 0.15, 0.095), (0.42, 0.25, 0.17), scale=1.3, axis='x', rough=0.55, metal=0.2, bump=0.25)
mat_wave('SpandrelLight', (0.60, 0.60, 0.58), (0.76, 0.76, 0.74), scale=2.0, axis='x', rough=0.5, metal=0.2, bump=0.25)
mat_plain('FrameSilver', (0.78, 0.78, 0.75), rough=0.4, metal=0.2)     # off-white / light grey 1958 frames
mat_wave('Blind', (0.86, 0.85, 0.81), (0.74, 0.73, 0.70), scale=6.0, axis='z', rough=0.7, bump=0.0)
mat_plain('Sash', (0.87, 0.87, 0.84), rough=0.5)                      # white multi-pane sashes, 1913 NE block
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
mat_plain('SeatBurgundy', (0.15, 0.022, 0.032), rough=0.85)           # r04 maroon (conv_loeb_house)
mat_plain('StageWood', (0.30, 0.18, 0.09), rough=0.5)
mat_plain('BlackMatte', (0.025, 0.025, 0.025), rough=0.9)
mat_plain('CurtainRed', (0.45, 0.04, 0.05), rough=0.9)
mat_mural('Mural')
mat_plain('LightPanel', (0.95, 0.95, 0.92), rough=0.5, emit=(1.0, 0.96, 0.88), emit_str=1.2)
mat_plain('CoveGlow', (0.95, 0.85, 0.65), rough=0.5, emit=(1.0, 0.80, 0.55), emit_str=1.0)
mat_plain('GoldWall', (0.62, 0.48, 0.20), rough=0.45, metal=0.4)
mat_plain('Partition', (0.78, 0.76, 0.72), rough=0.8)
mat_plain('Vinyl', (0.55, 0.53, 0.50), rough=0.5)
mat_plain('SteelBlack', (0.05, 0.05, 0.05), rough=0.4, metal=0.8)
mat_plain('Upholstery', (0.55, 0.30, 0.10), rough=0.9)
mat_plain('Shelf', (0.45, 0.42, 0.38), rough=0.6, metal=0.2)
mat_plain('Screen', (0.05, 0.08, 0.12), rough=0.3, emit=(0.30, 0.45, 0.70), emit_str=0.8)
mat_plain('Downlight', (0.95, 0.95, 0.92), rough=0.5, emit=(1.0, 0.93, 0.80), emit_str=15.0)   # recessed cans
mat_diamond('TerrazzoDiamond', (0.86, 0.84, 0.79), (0.13, 0.13, 0.13))   # r03 West Foyer floor (ea_1350)
mat_plain('PosterLit', (0.86, 0.80, 0.68), rough=0.5, emit=(1.0, 0.92, 0.80), emit_str=0.35)  # r03 poster case
# r04: Admissions (PHOTO wa_admissions_desk, wa_admissions_lounge, pmu_admissions_01) and shared stone / desk finishes
mat_speckle('TerrazzoSpeckle', (0.80, 0.76, 0.68), (0.34, 0.31, 0.27), (0.94, 0.93, 0.90))  # speckled cream terrazzo
mat_noise('PhotoMuralBW', (0.86, 0.86, 0.85), (0.10, 0.10, 0.10), scale=4.0, rough=0.55)    # b/w campus photo panels
mat_noise('MarbleBeige', (0.72, 0.62, 0.48), (0.56, 0.45, 0.33), scale=3.0, rough=0.25)
mat_noise('MarbleRed', (0.24, 0.10, 0.07), (0.14, 0.06, 0.04), scale=4.0, rough=0.25)
mat_noise('TerrazzoCream', (0.80, 0.76, 0.66), (0.70, 0.66, 0.57), scale=40.0, rough=0.3)
mat_plain('InlayGrid', (0.20, 0.24, 0.22), rough=0.35)
mat_plain('InlayTerra', (0.52, 0.20, 0.11), rough=0.35)
mat_plain('Maple', (0.62, 0.45, 0.27), rough=0.45)
mat_plain('DeskWhite', (0.86, 0.86, 0.84), rough=0.35)
mat_plain('FrostFilm', (0.88, 0.89, 0.90), rough=0.35)                 # frosted band on glazed room fronts
mat_plain('ChairOrange', (0.62, 0.20, 0.06), rough=0.8)                # swivel lounge chairs
mat_plain('CushionTerra', (0.50, 0.23, 0.15), rough=0.85)              # wood-framed armchair cushions
mat_noise('RugGrey', (0.17, 0.17, 0.18), (0.33, 0.33, 0.34), scale=3.0, rough=0.95)  # patterned carpet rugs
mat_plain('NavyAccent', (0.07, 0.09, 0.14), rough=0.8)
mat_chevron_carpet('CarpetWelcome', (0.20, 0.19, 0.17), (0.035, 0.035, 0.035), (0.62, 0.52, 0.08))  # r04 (5114)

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


def frustum(group, mat, x0, x1, y0, y1, z0, z1, iw=0.0, ie=0.0, is_=0.0, in_=0.0, top_mat=None, vert_mat='Brick',
            bottom=True):
    """Hip frustum: rectangle at z0 rising to a rectangle inset by (W, E, S, N) at z1.
    Sloped faces get `mat`, vertical sides (inset 0, always against a wall) `vert_mat`,
    the top face `top_mat` (separate object so decks can differ)."""
    bot = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]
    top = [(x0 + iw, y0 + is_, z1), (x1 - ie, y0 + is_, z1), (x1 - ie, y1 - in_, z1), (x0 + iw, y1 - in_, z1)]
    V, F = _acc(group, mat)
    b = len(V)
    V.extend(bot); V.extend(top)
    if bottom:                      # bottom=False leaves the roof space open to the attic below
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
    # r04 (review_r03: 'outer walls show the exterior brick as their inside finish'): every brick outer wall up to
    # the 13.0 eave gets a 12 mm painted-plaster lining on its inner face, with the same openings (the reveals stay
    # brick / stone). Kept 4 mm off the brick so it never forms coplanar twins; parapet walls (top 9.5) stop at the
    # 9.05 roof deck. Fly-tower and 16 m walls (top > 13.01) are left as exposed brick (ea_1356).
    if group == 'Walls' and mat == 'Brick' and t >= 0.3 and z1 <= 13.01:
        zt = 9.05 if abs(z1 - 9.5) < 0.01 else z1
        if zt > z0 + 0.05:
            lops = [op for op in ops if op[1] > u0 and op[0] < u1 and op[3] > z0 and op[2] < zt]
            lc = sorted(set([u0, u1] + [min(max(v, u0), u1) for op in lops for v in op[:2]]))
            for ua, ub in zip(lc[:-1], lc[1:]):
                if ub - ua < 1e-4:
                    continue
                mid = 0.5 * (ua + ub)
                holes = sorted((max(op[2], z0), min(op[3], zt)) for op in lops if op[0] < mid < op[1])
                z = z0
                for h0, h1 in holes:
                    if h0 > z:
                        wbox(o, f, ua, ub, z, h0, t + 0.004, t + 0.016, 'Linings', 'PlasterWhite')
                    z = max(z, h1)
                if z < zt:
                    wbox(o, f, ua, ub, z, zt, t + 0.004, t + 0.016, 'Linings', 'PlasterWhite')


def glazing(o, f, u0, u1, z0, z1, ncol=1, zs=(), inset=0.20, group='Glazing', fr=0.07, mu=0.05, door_below=None,
            fmat='Bronze'):
    """Glass pane + perimeter frame (fmat), ncol-1 mullions and transoms at zs inside the opening."""
    wbox(o, f, u0, u1, z0, z1, inset + 0.02, inset + 0.04, group, 'Glass')
    d0, d1 = inset - 0.03, inset + 0.06
    wbox(o, f, u0, u0 + fr, z0, z1, d0, d1, group, fmat)
    wbox(o, f, u1 - fr, u1, z0, z1, d0, d1, group, fmat)
    wbox(o, f, u0, u1, z0, z0 + fr, d0, d1, group, fmat)
    wbox(o, f, u0, u1, z1 - fr, z1, d0, d1, group, fmat)
    w = (u1 - u0) / ncol
    for i in range(1, ncol):
        c = u0 + i * w
        wbox(o, f, c - mu / 2, c + mu / 2, z0, z1, d0, d1, group, fmat)
    for zz in zs:
        wbox(o, f, u0, u1, zz - mu / 2, zz + mu / 2, d0, d1, group, fmat)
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
def _blinds(o, f, u0, u1, ncol, top, drops, group='Glazing'):
    """White blinds just behind the glass, lowered `drops` m from the head (one value, or one per light)."""
    if not drops:
        return
    if isinstance(drops, (int, float)):
        drops = [drops] * ncol
    w = (u1 - u0) / ncol
    for i, bl in enumerate(drops[:ncol]):
        if bl > 0:
            wbox(o, f, u0 + i * w + 0.05, u0 + (i + 1) * w - 0.05, top - 0.08 - bl, top - 0.08, 0.30, 0.32,
                 group, 'Blind')


def door_leaves(o, f, u0, u1, z0, z1, n=2, inset=0.20, group='Glazing', fmat='Door', st=0.11):
    """n glazed door leaves (dark stiles and rails st wide, kick plate, push bar) filling u0..u1 x z0..z1."""
    wbox(o, f, u0, u1, z0, z1, inset + 0.02, inset + 0.04, group, 'Glass')
    lw = (u1 - u0) / n
    for i in range(n):
        a, b = u0 + i * lw, u0 + (i + 1) * lw
        for s0, s1 in ((a, a + st), (b - st, b)):
            wbox(o, f, s0, s1, z0, z1, inset - 0.02, inset + 0.07, group, fmat)
        wbox(o, f, a, b, z0, z0 + 0.28, inset - 0.02, inset + 0.07, group, fmat)
        wbox(o, f, a, b, z1 - st, z1, inset - 0.02, inset + 0.07, group, fmat)
        wbox(o, f, a + st, b - st, z0 + 0.98, z0 + 1.04, inset - 0.06, inset - 0.02, group, 'Rail')


def tall_bay(o, f, uc, w=4.4, ncol=4, z0=1.7, z1=8.1, sp0=4.1, sp1=6.0, sur=0.35, group='Glazing',
             fmat='FrameSilver', blind=0.0, blind1=0.0):
    """South-face tall bay (dossier 4.1, pmu_stewart_1_se_drone, pulibraries_150_pavilions_crop): continuous
    off-white mullions z0-z1; undivided first-floor lights z0-sp0 and second-floor lights sp1-z1 (no transom bars,
    research answer 11); red-brown ribbed spandrel sp0-sp1 crossed by the mullions; white blinds (2F `blind`,
    1F `blind1`)."""
    u0, u1 = uc - w / 2, uc + w / 2
    glazing(o, f, u0, u1, z0, sp0, ncol, group=group, fr=0.10, mu=0.09, fmat=fmat)
    wbox(o, f, u0, u1, sp0, sp1, 0.16, 0.26, group, 'Spandrel')
    wbox(o, f, u0, u1, sp0 - 0.05, sp0 + 0.05, 0.12, 0.26, group, fmat)
    wbox(o, f, u0, u1, sp1 - 0.05, sp1 + 0.05, 0.12, 0.26, group, fmat)
    glazing(o, f, u0, u1, sp1, z1, ncol, group=group, fr=0.10, mu=0.09, fmat=fmat)
    for i in range(1, ncol):  # continuous mullions read across the spandrel
        c = u0 + i * w / ncol
        wbox(o, f, c - 0.045, c + 0.045, sp0, sp1, 0.12, 0.17, group, fmat)
    _blinds(o, f, u0, u1, ncol, z1, blind, group)
    _blinds(o, f, u0, u1, ncol, sp0, blind1, group)
    surround(o, f, u0, u1, z0, z1, w=sur)
    return (u0, u1, z0, z1)


def upper_win(o, f, uc, w=3.2, ncol=3, z0=9.8, z1=11.6, group='Glazing', fmat='FrameSilver', blind=0.0):
    u0, u1 = uc - w / 2, uc + w / 2
    glazing(o, f, u0, u1, z0, z1, ncol, group=group, fr=0.09, mu=0.08, fmat=fmat)
    _blinds(o, f, u0, u1, ncol, z1, blind, group)
    surround(o, f, u0, u1, z0, z1, w=0.25, proud=0.06, sill=0.10)
    return (u0, u1, z0, z1)


def entrance_trio(o, f, centres, w=2.5, z0=1.1, z1=8.1, door_top=3.1, tr_top=4.4, sp1=6.0, frame=0.45,
                  group='Glazing', blinds=((0.9, 0.6), (1.2, 1.2), (0.5, 0.9))):
    """Pavilion entrance bays (1H16/1H17 are twins; dossier 4.1, pulibraries_150_pavilions_crop, threshold +1.1,
    head 8.1): one off-white framed glazed double door per bay (z0-door_top), 2-light transom (door_top-tr_top),
    light-grey ribbed
    panel (tr_top-sp1, hides the +5.2 slab), 2-light upper glazing with white blinds (sp1-z1); off-white
    frames; limestone frames between and around the bays."""
    ops = []
    for k, c in enumerate(centres):
        u0, u1 = c - w / 2, c + w / 2
        door_leaves(o, f, u0, u1, z0, door_top, n=2, group=group, fmat='FrameSilver')
        glazing(o, f, u0, u1, door_top, tr_top, 2, group=group, fr=0.09, mu=0.08, fmat='FrameSilver')
        wbox(o, f, u0, u1, tr_top, sp1, 0.16, 0.26, group, 'SpandrelLight')
        wbox(o, f, c - 0.04, c + 0.04, tr_top, sp1, 0.12, 0.16, group, 'FrameSilver')
        glazing(o, f, u0, u1, sp1, z1, 2, group=group, fr=0.09, mu=0.08, fmat='FrameSilver')
        _blinds(o, f, u0, u1, 2, z1, blinds[k % len(blinds)], group)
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


def ramp(x0, x1, y0, y1, za, zb, along='x', rails=(True, True), group='Steps', mat='Concrete'):
    """Solid ADA ramp from z = 0 to a sloped top (za at the x0 / y0 end, zb at the x1 / y1 end) with dark pipe
    handrails 0.9 m above the surface along the long sides (rails: which of the two sides get one)."""
    zz = (za, zb, zb, za) if along == 'x' else (za, za, zb, zb)
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    poly_solid(group, mat, [(x, y, 0.0) for x, y in pts], [(x, y, z) for (x, y), z in zip(pts, zz)])
    a0, a1 = (x0, x1) if along == 'x' else (y0, y1)
    sides = (y0 + 0.08, y1 - 0.08) if along == 'x' else (x0 + 0.08, x1 - 0.08)
    r = 0.025

    def zof(a):
        return za + (zb - za) * (a - a0) / (a1 - a0)
    for s, on in zip(sides, rails):
        if not on:
            continue

        def P(a, ds, z):
            return (a, s + ds, z) if along == 'x' else (s + ds, a, z)
        loop = [(a0, -r), (a1, -r), (a1, r), (a0, r)]
        if along != 'x':
            loop.reverse()
        poly_solid('Rails', 'Rail', [P(a, ds, zof(a) + 0.9 - r) for a, ds in loop],
                   [P(a, ds, zof(a) + 0.9 + r) for a, ds in loop])
        n = max(2, int(abs(a1 - a0) / 1.8) + 1)
        for i in range(n):
            a = a0 + (a1 - a0) * i / (n - 1)
            c = P(a, 0.0, 0.0)
            box('Rails', 'Rail', c[0] - r, c[0] + r, c[1] - r, c[1] + r, zof(a), zof(a) + 0.9)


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


# Fowler block south wall (blank, 4 pilasters): double service door 130C, ~1.8 x 2.4 at X ~ -67.5 (dossier 4.1)
f = -48.36
door = (-68.4, -66.6, 0.0, 2.4)
wall('S', f, -70.54, -43.4, 0.0, 9.5, [door])
wbox('S', f, door[0], door[1], 0.0, 2.4, 0.19, 0.25, 'Glazing', 'ServiceDoor')
for a, b in ((door[0], door[0] + 0.07), (door[1] - 0.07, door[1]), (-67.52, -67.48)):
    wbox('S', f, a, b, 0.0, 2.4, 0.15, 0.25, 'Glazing', 'Bronze')
wbox('S', f, door[0], door[1], 2.33, 2.4, 0.15, 0.25, 'Glazing', 'Bronze')
wbox('S', f, door[0] - 0.5, door[1] + 0.5, 0.0, 0.06, -1.5, 0.0, 'Steps', 'Concrete')
for pc in (-70.1, -63.4, -49.7, -43.9):
    band('S', f, max(pc - 0.45, -70.54), min(pc + 0.45, -43.4), 0.6, 8.9, proud=0.12)
band('S', f, -70.54, -43.4, 0.0, 0.6, proud=0.08)
coping('S', f, -70.54, -43.4, 9.5)

# SW pavilion (projects to Y -49.96)
f = -49.96
sw_centres = [-38.95, -35.95, -32.95]
ops = entrance_trio('S', f, sw_centres)
ups = [upper_win('S', f, c, w=2.2, ncol=2, z0=9.8, z1=11.6, blind=b)  # 3F 2-2-2 (pulibraries_150_pavilions_crop)
       for c, b in zip((-39.0, -36.0, -33.0), ((0.6, 0.0), 0.0, (0.9, 0.3)))]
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
# white blinds lowered to varying depths (pmu_stewart_1_se_drone; per-light drops are illustrative estimates)
MAIN_BL2 = [(0.9, 0.9, 1.2, 0.5), (0.6, 1.4, 1.4, 0.8), (1.0, 0.4, 0.9, 1.3), (0.5, 0.5, 1.1, 1.1),
            (1.3, 0.8, 0.6, 0.9), (0.7, 1.2, 0.4, 1.0), (1.1, 1.1, 0.8, 0.6), (0.4, 0.9, 1.3, 0.7)]
MAIN_BL3 = [(0.5, 0.0, 0.7), 0.0, (0.0, 0.9, 0.9), (0.4, 0.4, 0.0), 0.0, (0.8, 0.0, 0.3), (0.0, 0.6, 0.6), 0.0]
for c, b2, b3 in zip(MAIN_BAYS, MAIN_BL2, MAIN_BL3):
    ops.append(tall_bay('S', f, c, blind=b2))
    ops.append(upper_win('S', f, c, blind=b3))
wall('S', f, -28.5, 25.1, 0.0, Z_EAVE, ops)
std_bands('S', f, -28.5, 25.1)

# SE pavilion (projects to Y -49.6): central door is the south entrance
f = -49.6
se_centres = [29.8, 32.8, 35.8]
ops = entrance_trio('S', f, se_centres)
ups = [upper_win('S', f, c, w=2.3, ncol=2, blind=b)  # 3F: three equal 2-light units (2-2-2; se_drone)
       for c, b in zip(se_centres, ((0.5, 0.9), (0.0, 0.4), (1.0, 1.0)))]
wall('S', f, 25.1, 40.15, 0.0, Z_EAVE, ops + ups)
std_bands('S', f, 25.1, 40.15)
steps('S', f, min(se_centres) - 1.8, max(se_centres) + 1.8, 1.1, 6)
for uu in (min(se_centres) - 1.6, max(se_centres) + 1.6):
    rail('S', f, uu, 0.0, -1.8, 0.0, 1.1)
wall('W', 25.1, -49.6, -46.6, 0.0, Z_EAVE)
std_bands('W', 25.1, -49.6, -46.6)
wall('E', 40.15, -49.6, -46.3, 0.0, Z_EAVE)
std_bands('E', 40.15, -49.6, -46.3)
# east-side L-shaped ADA ramp with handrails (dossier 4.1: present; layout unknown -> ESTIMATE): +1.1 landing
# east of the steps, run east along the pavilion line, turning landing, run south to grade (about 1:12)
box('Steps', 'Concrete', 37.6, 40.15, -51.4, -49.6, 0.0, 1.1)
ramp(40.15, 47.0, -51.4, -49.9, 1.1, 0.55, 'x')
box('Steps', 'Concrete', 47.0, 48.6, -51.4, -49.9, 0.0, 0.55)
ramp(47.0, 48.6, -58.0, -51.4, 0.0, 0.55, 'y')

# east section
f = -46.3
ops = []
for c, b2, b3 in zip(EAST_BAYS, [(0.8, 0.3, 0.3, 1.0), (0.0, 0.6, 1.2, 0.6), (1.1, 0.7, 0.0, 0.9)],
                     [(0.0, 0.5, 0.5), (0.7, 0.7, 0.0), 0.0]):
    ops.append(tall_bay('S', f, c, blind=b2))
    ops.append(upper_win('S', f, c, blind=b3))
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
# east entrance 1H15 (dossier 4.2): two pairs of out-swinging glazed doors (4 leaves) centred Y -29.2 under
# 2-light transoms, a limestone pier between the pairs, one limestone frame round the opening; solid brick
# Y -27.0..-24.3 (beyond the frame)
eo = (-31.0, -27.4, 1.1, 4.6)
for a, b in ((-31.0, -29.3), (-29.1, -27.4)):
    door_leaves('E', f, a, b, 1.1, 3.5, n=2, inset=0.25)
    glazing('E', f, a, b, 3.5, 4.6, 2, inset=0.25, fr=0.09, mu=0.08, fmat='FrameSilver')
wbox('E', f, -29.3, -29.1, 1.1, 4.6, -0.04, 0.45, 'Stone', 'Limestone')
surround('E', f, eo[0], eo[1], eo[2], eo[3], w=0.40, proud=0.12, sill=0)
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


def win(o, f, uc, w, z0, z1, ncol=1, zs=(), sur=0.22, proud=0.06, sill=0.10, inset=0.18, fmat='Bronze', mu=0.05):
    """Punched window with an optional limestone surround; returns the hole."""
    u0, u1 = uc - w / 2, uc + w / 2
    glazing(o, f, u0, u1, z0, z1, ncol, zs=zs, inset=inset, fmat=fmat, mu=mu)
    if sur:
        surround(o, f, u0, u1, z0, z1, w=sur, proud=proud, sill=sill)
    return (u0, u1, z0, z1)


# ----------------------------------------------------------------------------
# 8. West face (dossier 4.3): Loeb lobby wall, West Foyer projection, west wing
# ----------------------------------------------------------------------------
Z_LOW = 9.5  # parapet top of the flat 9.1 m roofs (west wing, foyer, Fowler, scene shop)

# Loeb west wall (dossier 4.3, research answer 14e): ~15 m limestone entrance frame (Y 14.8..29.8, z 0..4.35) in
# five bays - glazed double doors with transoms in the outer bays (Y 15.0..17.0, 27.6..29.6), three 2-light windows
# over opaque sill panels between them; string course ~8.0, six square windows 10.6-11.5, cornice 12.6-13.0.
# r04 (review_r03, ea_1336): the five-bay screen is one plane of seven white-framed lights - two pairs of clear
# glazed doors and three single window lights - flush in the limestone frame (inset 0.12), no opaque sill panels.
# DEVIATION (bounds): the real six-riser flights project ~1.8 m west of X -74.15, past the manifest X min
# (-74.335); the doors are now flush at grade and the 1.1 m rise is taken by six risers INSIDE a limestone-lined
# vestibule behind them (X -73.7..-71.85), so the facade plane reads as photographed.
f = -74.15
LW_DOORS = ((15.0, 17.0), (27.6, 29.6))
LW_BAYS = ((17.2, 20.47), (20.67, 23.93), (24.13, 27.4))
LW_DX = -71.85                                   # inner end of the door vestibules
ops = [(u0, u1, 0.0, 4.0) for u0, u1 in LW_DOORS] + [(u0, u1, 1.1, 4.0) for u0, u1 in LW_BAYS]
for yc in (14.5, 17.5, 20.5, 23.5, 26.5, 29.5):
    ops.append(win('W', f, yc, 0.9, 10.6, 11.5, sur=0.18, proud=0.05, sill=0.08, inset=0.15))
wall('W', f, 6.79, 37.24, 0.0, Z_EAVE, ops)
for u0, u1 in ((6.79, 14.8), (29.8, 37.24)):
    band('W', f, u0, u1, 0.0, 0.7, proud=0.08)
band('W', f, 6.79, 37.24, 7.8, 8.2, proud=0.08)
cornice('W', f, 6.79, 37.24, proj=0.14)
for u0, u1 in ((14.8, 15.0), (17.0, 17.2), (20.47, 20.67), (23.93, 24.13), (27.4, 27.6), (29.6, 29.8)):
    wbox('W', f, u0, u1, 0.0, 4.0, -0.08, 0.05, 'Stone', 'Limestone')           # frame piers
wbox('W', f, 14.8, 29.8, 4.0, 4.35, -0.10, 0.05, 'Stone', 'Limestone')          # frame head
for u0, u1 in LW_BAYS:
    wbox('W', f, u0, u1, 0.0, 1.1, -0.04, 0.05, 'Stone', 'Limestone')           # base under the windows
    glazing('W', f, u0, u1, 1.1, 4.0, 1, zs=(3.1,), inset=0.12, fmat='FrameSilver')   # one white-framed light
for u0, u1 in LW_DOORS:
    glazing('W', f, u0, u1, 0.0, 4.0, 2, zs=(3.1,), inset=0.12, fmat='FrameSilver')   # clear glazed door pair
    for a, b in ((u0 + 0.25, u0 + 0.85), (u1 - 0.85, u1 - 0.25)):
        wbox('W', f, a, b, 1.05, 1.09, 0.06, 0.10, 'Glazing', 'Rail')             # push bars
    for i in range(6):                                                            # six risers inside
        box('Steps', 'Limestone', -73.7 + (LW_DX + 73.7) * i / 6, -73.7 + (LW_DX + 73.7) * (i + 1) / 6, u0, u1,
            0.0, 1.1 * (i + 1) / 6)
    for ya, yb in ((u0 - 0.2, u0), (u1, u1 + 0.2)):
        box('Stone', 'Limestone', -73.7, LW_DX, ya, yb, 0.0, 4.9)                 # vestibule side walls
        box('Rails', 'Rail', -73.6, LW_DX, (ya + yb) / 2 - 0.03 + (0.2 if ya < u0 else -0.2),
            (ya + yb) / 2 + 0.03 + (0.2 if ya < u0 else -0.2), 1.95, 2.0)          # handrails
    box('Stone', 'Limestone', -73.7, LW_DX, u0, u1, 4.0, 4.9)                     # vestibule soffit

# West Foyer projection (r03; review_r01 finding 5; ea_1324, ea_1331, pced_stew_clean; dossier 4.3 item 2):
# brick end piers (f -73.1) flank a recessed BRICK front (f -72.1) that carries three separate deep limestone
# frames on centres -6.1 / -2.5 / 1.1 (0.40 m wide, 0.30 m proud, 0.80 m deep reveals; outer 2.9 m, so 0.7 m of
# brick between frames). Each frame (r04, review_r03 / ea_1324): four clear glazed leaves in light frames - two
# doors between two sidelights - (1.1-3.3), a light ornamental grille band (3.3-4.0) and a 4 x 3 upper grid
# (4.0-7.3, two light transoms); each frame has its own six-riser flight, with
# limestone cheek blocks between the flights. Heights follow dossier 4.3 (frames to 7.7, threshold 1.1).
FY = (-6.1, -2.5, 1.1)
FY_HO, FY_HI = 1.45, 1.05                       # outer / inner half-widths of a frame
f = -72.1
ops = []
for yc in FY:
    u0, u1 = yc - FY_HI, yc + FY_HI
    o0, o1 = yc - FY_HO, yc + FY_HO
    ops.append((o0, o1, 0.0, 7.7))
    glazing('W', f, u0, u1, 1.1, 3.3, 4, inset=0.5, fmat='FrameSilver')                # clear leaves, light frames
    for a, b in ((yc - 0.95, yc - 0.15), (yc + 0.15, yc + 0.95)):
        wbox('W', f, a, b, 1.1, 1.35, 0.53, 0.57, 'Glazing', 'FrameSilver')            # door bottom rails
    for a, b in ((yc - 0.45, yc - 0.12), (yc + 0.12, yc + 0.45)):
        wbox('W', f, a, b, 2.12, 2.16, 0.44, 0.47, 'Glazing', 'Rail')                  # push bars
    glazing('W', f, u0, u1, 4.0, 7.3, 4, zs=(5.1, 6.2), inset=0.5, fmat='FrameSilver')  # 4 x 3 upper grid
    wbox('W', f, u0, u1, 3.3, 4.0, 0.50, 0.56, 'Glazing', 'Door')                      # grille backing
    for zz in (3.3, 3.63, 3.97):
        wbox('W', f, u0, u1, zz - 0.03, zz + 0.03, 0.385, 0.445, 'Glazing', 'FrameSilver')   # grille rails
    nb = int((u1 - u0) / 0.11)
    for i in range(1, nb):
        uu = u0 + i * (u1 - u0) / nb
        wbox('W', f, uu - 0.028, uu + 0.028, 3.33, 3.94, 0.40, 0.46, 'Glazing', 'FrameSilver')  # grille bars (light)
    for a, b in ((o0, u0), (u1, o1)):
        wbox('W', f, a, b, 1.1, 7.7, -0.30, 0.50, 'Stone', 'Limestone')               # deep jambs
    wbox('W', f, u0, u1, 7.3, 7.7, -0.30, 0.50, 'Stone', 'Limestone')                 # head
    steps('W', -72.5, o0, o1, 1.1, 6)                                                 # own flight per frame
    box('Steps', 'Limestone', -72.5, -71.6, o0, o1, 0.0, 1.1)                          # landing through the frame
    for uu in (o0 + 0.15, o1 - 0.15):
        rail('W', -72.5, uu, 0.0, -1.8, 0.0, 1.1)
wall('W', f, -7.74, 2.7, 0.0, Z_LOW, ops)                                             # brick between the frames
coping('W', f, -7.74, 2.7, Z_LOW)
for a, b in ((-7.74, -7.55), (-4.65, -3.95), (-1.05, -0.35), (2.55, 2.7)):
    box('Stone', 'Limestone', -74.3, f, a, b, 0.0, 1.25)                               # cheek blocks between flights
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
# r04 (review_r03, ea_1327): the relief is a tall portrait panel set high on the blank wall (2.6 x 4.2 m,
# z 4.0-8.2) with a framed figurative group carved in depth (estimate of the subject; stand-in, not a copy)
RY, RZ0, RZ1 = -37.5, 4.0, 8.2
band('W', f, RY - 1.3, RY + 1.3, RZ0, RZ1, proud=0.08)                              # sunk field
for a, b, z0, z1 in ((RY - 1.42, RY - 1.22, RZ0 - 0.12, RZ1 + 0.12), (RY + 1.22, RY + 1.42, RZ0 - 0.12, RZ1 + 0.12),
                     (RY - 1.42, RY + 1.42, RZ0 - 0.12, RZ0 + 0.08), (RY - 1.42, RY + 1.42, RZ1 - 0.08, RZ1 + 0.12)):
    wbox('W', f, a, b, z0, z1, -0.20, 0.0, 'Stone', 'Limestone')                      # raised frame
for dy, zc, w, h, d in ((0.15, 7.45, 0.42, 0.50, 0.30), (0.10, 6.45, 0.80, 1.45, 0.34),   # head, torso
                        (-0.12, 4.95, 0.30, 1.55, 0.30), (0.34, 4.95, 0.30, 1.55, 0.30),  # legs
                        (-0.45, 6.95, 0.24, 1.10, 0.28), (0.62, 7.25, 0.22, 1.30, 0.28),  # arms (one raised)
                        (0.62, 7.98, 0.30, 0.16, 0.26),                                    # raised hand / torch
                        (-0.75, 5.55, 0.50, 0.95, 0.24), (-0.80, 6.30, 0.30, 0.34, 0.24),  # small seated figure
                        (-0.70, 4.45, 0.75, 0.30, 0.22), (0.0, 4.25, 1.9, 0.18, 0.20)):    # sheaf / ground line
    wbox('W', f, RY + dy - w / 2, RY + dy + w / 2, zc - h / 2, zc + h / 2, -d, -0.07, 'Stone', 'Limestone')

# walls of the 13 m blocks above the 9.5 m roofs
wall('S', 6.79, -74.15, -57.5, Z_LOW, Z_EAVE)
band('S', 6.79, -74.15, -57.5, 9.5, 9.8)
cornice('S', 6.79, -74.15, -57.5)
# main block above the West Foyer: exactly three 3-light 3F windows (~3.2 m wide) lighting the HSSE 3F reading
# room at Y -2.6, -9.8, -17.2; blank brick over the north and SW stair/restroom cores (dossier 4.3.4, answer 12)
f = -57.5
ops = [upper_win('W', f, yc, w=3.2, ncol=3, z0=9.8, z1=11.4) for yc in (-2.6, -9.8, -17.2)]
wall('W', f, -28.0, 6.79, Z_LOW, Z_EAVE, ops)
band('W', f, -28.0, 6.79, 9.5, 9.8)
cornice('W', f, -28.0, 6.79)
wall('S', -28.0, -57.5, -43.4, Z_LOW, Z_EAVE)
band('S', -28.0, -57.5, -43.4, 9.5, 9.8)
cornice('S', -28.0, -57.5, -43.4)
# south-wing west wall above the Fowler roof: one 3-light 3F window at the west end of corridor 3H01 (Y -29.8;
# width ESTIMATE), blank brick south of it (stair 3S04, STEW 326)
ops = [upper_win('W', -43.4, -29.8, w=2.2, ncol=3, z0=9.8, z1=11.4)]
wall('W', -43.4, -48.36, -28.0, Z_LOW, Z_EAVE, ops)
band('W', -43.4, -48.36, -28.0, 9.5, 9.8)
cornice('W', -43.4, -48.36, -28.0)

# ----------------------------------------------------------------------------
# 9. North side (dossier 4.4; estimate except heights: no frontal photograph)
# ----------------------------------------------------------------------------
def overhead(o, f, u0, u1, z0, z1, inset=0.15):
    """Sectional overhead door (panel joints, dark steel jambs); returns the hole."""
    wbox(o, f, u0, u1, z0, z1, inset + 0.04, inset + 0.10, 'Glazing', 'ServiceDoor')
    n = max(3, int((z1 - z0) / 0.55))
    for i in range(1, n):
        zz = z0 + (z1 - z0) * i / n
        wbox(o, f, u0, u1, zz - 0.015, zz + 0.015, inset + 0.02, inset + 0.04, 'Glazing', 'SteelBlack')
    for a, b in ((u0, u0 + 0.10), (u1 - 0.10, u1)):
        wbox(o, f, a, b, z0, z1, inset - 0.05, inset + 0.10, 'Glazing', 'SteelBlack')
    return (u0, u1, z0, z1)


# Loeb north wall (dossier 4.4.1, PLAN): no windows; three out-swinging double egress doors (~1.8 x 2.3) with
# concrete pads/steps (2023 leaf-off orthophoto); +1.1 thresholds and stoops are estimates
f = 37.24
LOEB_N_DOORS = (-63.2, -59.5, -41.5)
ops = [door('N', f, xc - 0.9, xc + 0.9, 3.4, z0=1.1) for xc in LOEB_N_DOORS]
wall('N', f, -74.15, -38.82, 0.0, Z_EAVE, ops)
band('N', f, -74.15, -38.82, 0.0, 0.7, proud=0.08)
band('N', f, -74.15, -38.82, 7.8, 8.2, proud=0.08)
cornice('N', f, -74.15, -38.82)
for xc in LOEB_N_DOORS:
    box('Steps', 'Concrete', xc - 1.3, xc + 1.3, 37.24, 38.5, 0.0, 1.1)
    steps('N', 38.5, xc - 1.3, xc + 1.3, 1.1, 6, group='Steps', mat='Concrete')
    for uu in (xc - 1.2, xc + 1.2):
        rail('N', 38.5, uu, 0.0, -1.8, 0.0, 1.1)

FT = 23.5  # stage house (fly tower), LiDAR membrane 23.3-23.6
wall('N', 42.06, -38.83, -24.46, 0.0, FT)  # completely blank, lawn to the wall (dossier 4.4.2)
wall('E', -24.46, 7.5, 42.06, 0.0, FT)
cyl('Roof', 'SteelBlack', -39.06, 34.0, 0.17, 0.17, 15.9, FT + 0.5)  # west vent pipe (pced_stew_clean; Y estimate; top kept at 24.0)
wall('W', -38.82, 7.5, 42.06, 0.0, FT, [(15.1, 30.1, 1.1, 8.6)])  # proscenium opening (inside the Loeb)
wall('S', 7.5, -38.82, -24.46, 0.0, FT)
for o, f2, a, b in (('N', 42.06, -38.83, -24.46), ('E', -24.46, 7.5, 42.06), ('W', -38.82, 7.5, 42.06),
                    ('S', 7.5, -38.82, -24.46)):
    coping(o, f2, a, b, FT + 0.3, depth=0.5)
band('N', 42.06, -38.83, -24.46, 0.0, 0.7, proud=0.08)
band('W', -38.82, 37.33, 42.06, 0.0, 0.7, proud=0.08)
band('E', -24.46, 37.2, 42.06, 0.0, 0.7, proud=0.08)

f = 37.2  # scene shop north wall: one out-swinging double egress door (stair 1S08) onto a concrete walk
ops = [door('N', f, -18.7, -16.9, 2.3)]
wall('N', f, -24.46, -14.1, 0.0, Z_LOW, ops)
band('N', f, -24.46, -14.1, 0.0, 0.6, proud=0.08)
coping('N', f, -24.46, -14.1, Z_LOW)
box('Steps', 'Concrete', -19.8, -15.8, 37.2, 39.2, 0.0, 0.06)
f = -14.1  # scene shop east wall: blank except the wide loading bay Y 21.0..24.5 (dossier 4.4.3; dock estimate)
ops = [overhead('E', f, 21.0, 24.5, 1.1, 5.3)]
wall('E', f, 14.2, 37.2, 0.0, Z_LOW, ops)
band('E', f, 20.6, 37.2, 0.0, 0.6, proud=0.08)
coping('E', f, 14.2, 37.2, Z_LOW)
box('Steps', 'Concrete', -14.1, -12.4, 20.6, 24.9, 0.0, 1.1)
for yy in (21.3, 24.2):
    box('Steps', 'BlackMatte', -12.4, -12.26, yy - 0.15, yy + 0.15, 0.55, 1.0)  # dock bumpers

# main-block north wall at Y 14.2 (dossier 4.4.4, PLAN): 1F receiving door, freight/dock door, exit door from the
# east-link ramp; 2F and 3F six windows each (2 west + 4 east of the elevator core) above the 5.1 m dock roof
# (dossier 4.4.4, research answer 9; sizes/heads estimated)
f = 14.2
ops = [door('N', f, -12.4, -10.6, 3.4, z0=1.1), overhead('N', f, -5.5, -3.0, 1.1, 4.3), door('N', f, 7.0, 8.0, 2.3)]
ops += [upper_win('N', f, xc, w=1.6, ncol=2, z0=6.0, z1=8.0) for xc in (-12.5, -8.5, -0.5, 2.8, 6.2, 9.5)]
ops += [upper_win('N', f, xc, w=1.6, ncol=2, z0=9.8, z1=11.4) for xc in (-12.5, -8.5, -0.5, 2.8, 6.2, 9.5)]
wall('N', f, -14.1, 12.3, 0.0, Z_EAVE, ops)
band('N', f, -14.1, 12.3, 0.0, 0.6, proud=0.08)
band('N', f, -14.1, 12.3, 9.3, 9.8)
cornice('N', f, -14.1, 12.3)
# covered loading dock Y 14.2..20.5, X -14.1..8.5 (LiDAR roof 5.1): raised platform (+1.1) with bumpers where the
# trucks back in (orthophoto 2018), grade walk east of X 4.5 to the exit door, flat roof on steel columns
box('Steps', 'Concrete', -14.1, 4.5, 14.2, 20.5, 0.0, 1.1)
for xx in (-12.0, -8.0, -4.2, -1.0, 2.5):
    box('Steps', 'BlackMatte', xx - 0.15, xx + 0.15, 20.5, 20.64, 0.55, 1.0)
steps('E', 4.5, 15.0, 17.0, 1.1, 5, group='Steps', mat='Concrete')
box('Canopy', 'Membrane', -14.1, 8.5, 14.2, 20.5, 4.75, 5.1)
wbox('N', 20.5, -14.1, 8.5, 4.45, 5.1, -0.05, 0.30, 'Canopy', 'Concrete')
wbox('E', 8.5, 14.2, 20.5, 4.45, 5.1, -0.05, 0.30, 'Canopy', 'Concrete')
for xx in (-13.8, -6.6, 0.6, 8.2):
    box('Canopy', 'SteelBlack', xx - 0.13, xx + 0.13, 20.0, 20.26, 1.1 if xx < 4.5 else 0.0, 4.45)

wall('W', -14.1, 7.5, 14.2, Z_LOW, Z_EAVE)
cornice('W', -14.1, 7.5, 14.2)
# main block north wall above the scene-shop roof: solid blank brick (dossier 4.4.3, research answer 9: the marks
# along Y 7.5 on pmu_plan_third are 5.6 m grid column squares, not windows)
wall('N', 7.5, -24.46, -14.1, Z_LOW, Z_EAVE)
cornice('N', 7.5, -24.46, -14.1)


# ----------------------------------------------------------------------------
# 10. NE block (1913 library; dossier 4.2/4.4): limestone base and belt, paired windows, cornice
# ----------------------------------------------------------------------------
def ne_bay(o, f, uc, w=1.7, storeys=((1.6, 4.4), (5.6, 9.2)), make=True):
    ops = []
    for z0, z1 in storeys:
        if make:
            # white-painted multi-pane sashes (academy_park_north_2017): 4 panes across, meeting rail, transom
            win(o, f, uc, w, z0, z1, ncol=4, zs=(z0 + 0.36 * (z1 - z0), z0 + 0.72 * (z1 - z0)), sur=0.24,
                fmat='Sash', mu=0.04)
        ops.append((uc - w / 2, uc + w / 2, z0, z1))
    return ops


def ne_bands(o, f, u0, u1, eave):
    band(o, f, u0, u1, 0.0, 1.2, proud=0.10)
    band(o, f, u0, u1, 4.8, 5.2, proud=0.08)
    cornice(o, f, u0, u1, z_top=eave, proj=0.45)


def xsolid(group, mat, x0, x1, loop):
    """Solid extruded along X from x0 to x1 (x0 < x1) over a (y, z) loop of either winding."""
    n = len(loop)
    a = sum(loop[i][0] * loop[(i + 1) % n][1] - loop[(i + 1) % n][0] * loop[i][1] for i in range(n))
    pts = list(loop) if a > 0 else list(reversed(loop))
    poly_solid(group, mat, [(x0, y, z) for y, z in pts], [(x1, y, z) for y, z in pts])


def arch_head(f, u0, u1, zs, back, inset=0.18, seg=12, ring=0.32):
    """Semicircular head over an east-face window (span u0..u1, springing zs): glass fan, white sash rim with a
    centre bar and two radial bars, brick spandrel fills back to x = back, limestone voussoirs and keystone."""
    r = 0.5 * (u1 - u0); uc = 0.5 * (u0 + u1)

    def P(rr, q):
        return (uc + rr * math.cos(q), zs + rr * math.sin(q))
    th = [math.pi * i / seg for i in range(seg + 1)]
    arc = [P(r, q) for q in th]
    h = seg // 2
    xsolid('Glazing', 'Glass', f - inset - 0.04, f - inset - 0.02, arc)
    xsolid('Walls', 'Brick', back, f, [(u1, zs + r)] + arc[h::-1])
    xsolid('Walls', 'Brick', back, f, [(u0, zs + r)] + arc[h:])
    d0, d1 = f - inset - 0.06, f - inset + 0.03
    for a, b in zip(th[:-1], th[1:]):
        xsolid('Glazing', 'Sash', d0, d1, [P(r, a), P(r, b), P(r - 0.07, b), P(r - 0.07, a)])
    wbox('E', f, uc - 0.025, uc + 0.025, zs, zs + r - 0.05, inset - 0.03, inset + 0.06, 'Glazing', 'Sash')
    for q in (math.pi / 3, 2 * math.pi / 3):
        ny, nz = -math.sin(q) * 0.02, math.cos(q) * 0.02
        (ya, za), (yb, zb) = P(0.0, q), P(r - 0.07, q)
        xsolid('Glazing', 'Sash', d0, d1, [(ya + ny, za + nz), (yb + ny, zb + nz), (yb - ny, zb - nz), (ya - ny, za - nz)])
    tv = [math.pi * i / 9 for i in range(10)]
    for i, (a, b) in enumerate(zip(tv[:-1], tv[1:])):
        if i != 4:  # the crown voussoir is the keystone
            xsolid('Stone', 'Limestone', f - 0.05, f + 0.08, [P(r, a), P(r, b), P(r + ring, b), P(r + ring, a)])
    zk = zs + r
    xsolid('Stone', 'Limestone', f - 0.05, f + 0.12, [(uc - 0.26, zk - 0.06), (uc + 0.26, zk - 0.06),
                                                     (uc + 0.36, zk + 0.45), (uc - 0.36, zk + 0.45)])


def pediment(f, u0, u1, z0, rise, back, k=0.32, ext=0.35):
    """Classical gable on an east face: limestone bed course, brick tympanum, limestone raking cornices and a
    red-tile gable roof running west to x = back, where it dies into the hip slope."""
    uc = 0.5 * (u0 + u1); s = rise / (uc - u0); zt = z0 + rise; zl = z0 - ext * s
    wbox('E', f, u0, u1, z0, z0 + 0.14, -0.30, 0.45, 'Stone', 'Limestone')
    xsolid('Walls', 'Brick', f - 0.45, f, [(u0, z0), (u1, z0), (uc, zt)])
    xsolid('Stone', 'Limestone', f - 0.15, f + 0.25, [(u0 - ext, zl), (uc, zt), (uc, zt + k), (u0 - ext, zl + k)])
    xsolid('Stone', 'Limestone', f - 0.15, f + 0.25, [(uc, zt), (u1 + ext, zl), (u1 + ext, zl + k), (uc, zt + k)])
    t = k - 0.04
    xsolid('Roof', 'Tile', back, f - 0.15, [(u0 - ext, zl + t), (u1 + ext, zl + t), (uc, zt + t)])


# south range east end: the 1913 east gable pavilion (dossier 4.2, research answer 12: mirror twin of the west
# pavilion in ea_lib_1904; gable facet in indiana_ortho_2023_leafoff): shallow central projection (f 51.65,
# Y -14.6..-5.8) with a wide three-light 1F group, a tall round-arched 2F/3F window lighting double-height
# room 279 and a limestone-trimmed pediment (pitch ~25 deg, ESTIMATE); side bays at Y -16.2 / -4.2 on f 51.3
F_P = 51.65
proj_ops = [win('E', F_P, yc, 1.15, 1.6, 4.4, ncol=3, zs=(2.6, 3.6), sur=0, fmat='Sash', mu=0.04)
            for yc in (-11.6, -10.2, -8.8)]
for a, b in ((-11.025, -10.775), (-9.625, -9.375)):  # limestone piers between the three lights
    wbox('E', F_P, a, b, 1.6, 4.4, -0.06, 0.05, 'Stone', 'Limestone')
surround('E', F_P, -12.175, -8.225, 1.6, 4.4, w=0.3, proud=0.08, sill=0.12)
glazing('E', F_P, -11.8, -8.6, 5.6, 9.5, 4, zs=(6.9, 8.2), inset=0.18, fmat='Sash', mu=0.05)
surround('E', F_P, -11.8, -8.6, 5.6, 9.5, w=0.32, proud=0.08, sill=0.12, top=False)
proj_ops.append((-11.8, -8.6, 5.6, 11.1))
arch_head(F_P, -11.8, -8.6, 9.5, back=50.85)
wall('E', F_P, -14.6, -5.8, 0.0, 12.0, proj_ops)
ne_bands('E', F_P, -14.6, -5.8, 12.0)
pediment(F_P, -14.6, -5.8, 12.0, 2.05, back=48.0)
ops = ne_bay('E', 51.3, -16.2) + ne_bay('E', 51.3, -4.2)
wall('E', 51.3, -19.06, -2.64, 0.0, 12.0, ops + proj_ops)
ne_bands('E', 51.3, -19.06, -2.64, 12.0)
# the twin 1913 west gable now abuts the 1958 block (X 12.35 wall to 16.0); its tile roof still reads in the
# orthophoto as a triangular facet on the south range's west hip
xsolid('Roof', 'Tile', 12.3, 15.5, [(-14.95, 12.13), (-5.45, 12.13), (-10.2, 14.33)])
ops = []
for yc in (0.8, 5.8):  # recessed neck: 2 bays, no door (PLAN; eave 11.2)
    ops += ne_bay('E', 49.6, yc, w=1.5)
wall('E', 49.6, -2.64, 9.44, 0.0, 11.2, ops)
ne_bands('E', 49.6, -2.64, 9.44, 11.2)
wall('N', -2.64, 49.6, 51.3, 0.0, 12.0)
wall('S', 9.44, 49.6, 51.0, 0.0, Z_EAVE)
ops = []
for yc in (12.0, 16.2, 20.5, 24.8, 29.0):  # east wing, 5 bays (PLAN; eave 13.0)
    ops += ne_bay('E', 51.0, yc)
wall('E', 51.0, 9.44, 31.76, 0.0, Z_EAVE, ops)
ne_bands('E', 51.0, 9.44, 31.76, Z_EAVE)
ops = []
for xc in (39.2, 44.0, 48.5):
    ops += ne_bay('N', 31.76, xc)
wall('N', 31.76, 36.8, 51.0, 0.0, Z_EAVE, ops)
ne_bands('N', 31.76, 36.8, 51.0, Z_EAVE)
ops = []
for xc in (15.5, 20.0, 24.5):
    ops += ne_bay('N', 31.66, xc)
wall('N', 31.66, 12.5, 26.9, 0.0, Z_EAVE, ops)
ne_bands('N', 31.66, 12.5, 26.9, Z_EAVE)
ops = []
for yc in (23.0, 28.0):
    ops += ne_bay('W', 12.5, yc)
wall('W', 12.5, 9.5, 31.66, 0.0, Z_EAVE, ops)
ne_bands('W', 12.5, 14.2, 31.66, Z_EAVE)
# wing faces toward the stacks (full height at the short steps, above the stacks roof elsewhere)
wall('E', 26.9, 30.25, 31.66, 0.0, Z_EAVE)
wall('E', 26.9, 9.5, 30.25, 11.0, Z_EAVE)
cornice('E', 26.9, 9.5, 31.66, proj=0.45)
wall('W', 36.8, 30.34, 31.76, 0.0, Z_EAVE)
wall('W', 36.8, 9.5, 30.34, 11.0, Z_EAVE)
cornice('W', 36.8, 9.5, 31.76, proj=0.45)
# wing south faces above the central part's north hip
wall('S', 9.5, 12.5, 26.9, 0.0, Z_EAVE, [(19.0, 20.6, 1.1, 3.4), (19.0, 20.6, 5.2, 7.5)])  # interior doors
wall('S', 9.5, 36.8, 51.0, 0.0, Z_EAVE, [(42.0, 43.6, 1.1, 3.4), (42.0, 43.6, 5.2, 7.5)])
cornice('S', 9.5, 12.5, 26.9, proj=0.3)
cornice('S', 9.5, 36.8, 51.0, proj=0.3)
wall('N', -19.1, 12.3, 41.5, 11.0, Z_EAVE)  # strip between the south-range eave and the S1a eave

# stacks (flat roof 11.3; narrow stack windows)
f = 30.25
ops = []
for xc in (28.4, 30.9, 33.4, 35.9):
    for z0, z1 in ((7.0, 8.6), (9.3, 10.7)):
        ops.append(win('N', f, xc, 0.9, z0, z1, sur=0.15, proud=0.04, sill=0.06))
# 1H08 north entrance in the stacks' recessed north wall (dossier 4.4.5, research answer 13, pced_academy_park_stew_ne):
# pale limestone ground storey (0-4.0) under the red-brick stack wall; two pairs of white glazed double doors
# (X 30.5..34.2, 1.1-3.1) under a white multi-light transom (3.1-3.8); narrow 1F windows at X 28.5 / 35.5
lo = [win('N', f, xc, 0.9, 1.6, 3.4, sur=0, fmat='Sash', inset=0.15) for xc in (28.5, 35.5)]
for a, b in ((30.5, 32.35), (32.35, 34.2)):
    door_leaves('N', f, a, b, 1.1, 3.1, n=2, fmat='Sash')
wbox('N', f, 32.27, 32.43, 1.1, 3.1, 0.17, 0.27, 'Glazing', 'Sash')       # post between the two pairs
glazing('N', f, 30.5, 34.2, 3.1, 3.8, 6, fmat='Sash', fr=0.07, mu=0.05)
lo.append((30.5, 34.2, 1.1, 3.8))
wall('N', f, 26.9, 36.8, 0.0, 4.0, lo, group='Stone', mat='Limestone')
band('N', f, 26.9, 36.8, 3.9, 4.2, proud=0.10)
wall('N', f, 26.9, 36.8, 4.0, 11.6, ops)
coping('N', f, 26.9, 36.8, 11.6, depth=0.4)

# open entrance landing (+1.1), steps down to the north, and the E-W ADA ramp climbing west from grade at X 41.83
# to a turning platform (X 34.27..35.01) beside the landing, dark pipe rails (dossier 4.4.5: the GIS L-bump
# X 30.14..41.83, Y 30.23..36.35 is <= 1.2 m in LiDAR -> no porch block, no awning; step count, rails ESTIMATE)
box('Steps', 'Concrete', 30.14, 34.95, 30.25, 33.0, 0.0, 1.1)
steps('N', 33.0, 30.14, 34.27, 1.1, 6, tread=0.228, mat='Concrete')
box('Steps', 'Concrete', 34.27, 35.01, 33.0, 36.35, 0.0, 1.1)
ramp(35.01, 41.83, 33.86, 36.35, 1.1, 0.1, 'x')
for uu in (30.3, 34.1):
    rail('N', 33.0, uu, 0.0, -1.37, 0.0, 1.1)


def guard(x0, x1, y0, y1, z, h=0.95, step=1.4):
    """Dark pipe guard rail (top rail + posts) along a landing edge."""
    box('Rails', 'Rail', x0, x1, y0, y1, z + h - 0.05, z + h)
    along_y = (y1 - y0) > (x1 - x0)
    a0, a1 = (y0, y1) if along_y else (x0, x1)
    n = max(2, int((a1 - a0) / step) + 1)
    for i in range(n):
        a = a0 + (a1 - a0) * i / (n - 1)
        if along_y:
            box('Rails', 'Rail', x0, x1, a - 0.03, a + 0.03, z, z + h)
        else:
            box('Rails', 'Rail', a - 0.03, a + 0.03, y0, y1, z, z + h)


for g in ((30.14, 30.2, 30.4, 33.0), (34.95, 35.01, 30.4, 33.86), (34.27, 34.33, 34.37, 36.35),
          (34.27, 35.01, 36.29, 36.35)):
    guard(*g, z=1.1)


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
# r03: the 9.1 m decks are dark (review_r01 roof item; indiana_ortho_2023_leafoff): ballast, not light membrane
box('Roof', 'Ballast', -70.15, -57.5, -47.91, 6.79, 8.8, 9.1)    # west wing
box('Roof', 'Ballast', -71.65, -70.15, -11.97, 6.79, 8.8, 9.1)   # foyer projection (to the Loeb wall W1)
box('Roof', 'Ballast', -72.65, -71.65, -11.97, -7.74, 8.8, 9.1)
box('Roof', 'Ballast', -72.65, -71.65, 2.7, 6.79, 8.8, 9.1)
box('Roof', 'Ballast', -57.5, -43.4, -47.91, -28.0, 8.8, 9.1)    # Fowler
box('Roof', 'Ballast', -24.46, -14.1, 7.5, 36.75, 8.8, 9.1)      # scene shop (from the fly-tower wall)
box('Roof', 'Membrane', 26.9, 36.8, 9.5, 29.8, 11.1, 11.3)        # stacks
for rx, ry in ((28.6, 12.5), (35.0, 12.5), (28.6, 26.5), (35.0, 26.5)):  # 4 small RTUs (dossier 5; positions ESTIMATE)
    box('Roof', 'Louvre', rx - 0.7, rx + 0.7, ry - 0.5, ry + 0.5, 11.3, 12.0)
    box('Roof', 'ServiceDoor', rx - 0.75, rx + 0.75, ry - 0.55, ry + 0.55, 12.0, 12.06)
box('Roof', 'Membrane', -38.37, -24.91, 7.95, 41.61, 23.05, 23.35)  # stage house (LiDAR membrane 23.3-23.6)
# 4.0 x 12.5 m six-panel smoke-vent skylight (2023 leaf-off orthophoto) and circular vent near X -26, Y 40.5
box('Roof', 'SteelBlack', -33.5, -29.5, 21.0, 33.5, 23.35, 23.65)
for i in range(6):
    y0 = 21.0 + i * 12.5 / 6
    box('Roof', 'Glass', -33.42, -29.58, y0 + 0.06, y0 + 12.5 / 6 - 0.06, 23.65, 23.73)
    box('Roof', 'FrameSilver', -33.5, -29.5, y0, y0 + 0.08, 23.65, 23.77)
box('Roof', 'FrameSilver', -33.5, -29.5, 33.42, 33.5, 23.65, 23.77)
for x0, x1 in ((-33.5, -33.42), (-29.58, -29.5)):
    box('Roof', 'FrameSilver', x0, x1, 21.0, 33.5, 23.65, 23.77)
cyl('Roof', 'Louvre', -26.0, 40.5, 0.6, 0.6, 23.35, 23.92)
cyl('Roof', 'SteelBlack', -26.0, 40.5, 0.72, 0.72, 23.92, 24.0)

# ----------------------------------------------------------------------------
# 12. Hipped roofs (LiDAR 2017 DSM, dossier 5): red tile hips around membrane decks; ballast on the Loeb
# ----------------------------------------------------------------------------
H = 4.5
Z_DK2 = Z_DECK - 0.03  # decks that overlap the south-range deck sit 3 cm lower (r01 coplanar black patches)
frustum('Roof', 'Tile', -58.0, 12.3, -28.5, 7.5, Z_EAVE, Z_DK2, iw=H, ie=0, is_=H, in_=H, top_mat='Membrane',
        bottom=False)                                   # open underneath: 4F room 462 sits in this roof space
frustum('Roof', 'Tile', -14.6, 12.8, 2.0, 14.7, Z_EAVE, 15.8, iw=H, ie=H, is_=0, in_=H, top_mat='Membrane')
frustum('Roof', 'Tile', -43.9, 41.5, -47.1, -19.1, Z_EAVE, Z_DECK, iw=H, ie=0, is_=H, in_=0, top_mat='Membrane')
frustum('Roof', 'Tile', 41.5, 60.9, -46.8, -18.6, Z_EAVE, Z_DECK, iw=0, ie=H, is_=H, in_=H, top_mat='Membrane')
frustum('Roof', 'Tile', -43.9, -28.0, -50.46, -40.0, Z_EAVE, Z_DK2, iw=H, ie=H, is_=H, in_=0, top_mat='Membrane')
frustum('Roof', 'Tile', 24.6, 40.65, -50.1, -40.0, Z_EAVE, Z_DK2, iw=H, ie=H, is_=H, in_=0, top_mat='Membrane')
frustum('Roof', 'Tile', -74.3, -53.0, 6.29, 37.74, Z_EAVE, 16.02, iw=H, ie=0, is_=H, in_=H, top_mat='Ballast')
frustum('Roof', 'Tile', -53.0, -38.8, 1.0, 37.74, Z_EAVE, 16.02, iw=0, ie=0, is_=0, in_=H, top_mat='Ballast')
frustum('Roof', 'Tile', 12.3, 51.8, -19.1, -3.5, 12.0, 16.0, iw=5.0, ie=6.0, is_=7.55, in_=7.55, top_mat='Tile')
frustum('Roof', 'Tile', 14.2, 49.9, -5.0, 9.8, 11.2, 14.4, iw=6.0, ie=6.0, is_=0, in_=3.5, top_mat='Membrane')
frustum('Roof', 'Tile', 12.0, 27.4, 9.5, 32.16, Z_EAVE, 16.8, iw=7.65, ie=7.65, is_=7.4, in_=7.86, top_mat='Tile')
frustum('Roof', 'Tile', 36.3, 51.5, 9.5, 32.26, Z_EAVE, 16.8, iw=7.55, ie=7.55, is_=7.4, in_=7.96, top_mat='Tile')

# mechanical penthouse (dossier 5: brick box X -24..8, Y -29..-19, top 20.0-20.8 M, limestone coping, louvres near
# the west and east ends of the south wall, tall exhaust stack behind the east-central roof; louvre sizes and the
# stack position/height are ESTIMATES)
box('Penthouse', 'Brick', -24.0, 8.0, -29.0, -19.0, 15.9, 20.4)
box('Penthouse', 'Membrane', -23.7, 7.7, -28.7, -19.3, 20.4, 20.5)
for x0, x1, y0, y1 in ((-24.1, 8.1, -29.1, -28.7), (-24.1, 8.1, -19.3, -18.9), (-24.1, -23.7, -29.1, -18.9),
                       (7.7, 8.1, -29.1, -18.9)):
    box('Penthouse', 'Limestone', x0, x1, y0, y1, 20.4, 20.8)
for xc in (-21.0, 5.0):
    wbox('S', -29.0, xc - 1.6, xc + 1.6, 16.9, 19.5, -0.05, 0.02, 'Penthouse', 'Louvre')
    wbox('S', -29.0, xc - 1.75, xc + 1.75, 16.75, 19.65, -0.03, 0.01, 'Penthouse', 'Limestone')
cyl('Penthouse', 'SteelBlack', 4.0, -21.6, 0.42, 0.42, 20.5, 23.75)
cyl('Penthouse', 'SteelBlack', 4.0, -21.6, 0.52, 0.52, 23.6, 23.8)


def dormer(o, xe, uc, ze, slope, w=1.5, df=1.3, h=1.2, group='Dormers'):
    """Small hipped dormer on a hip face whose eave edge is at face coordinate xe (wbox convention, d inward):
    tile-clad body, white sash window, tile hip cap (dossier 5: count and faces only; positions ESTIMATE)."""
    z0 = ze + df * slope
    zt = z0 + h
    db = (zt + 0.1 - ze) / slope
    u0, u1 = uc - w / 2, uc + w / 2
    wbox(o, xe, u0, u1, z0 - 0.3, zt, df, db, group, 'Tile')
    wbox(o, xe, u0 + 0.12, u1 - 0.12, z0 + 0.12, zt - 0.12, df - 0.02, df + 0.05, group, 'Glass')
    for a, b in ((u0 + 0.06, u0 + 0.16), (u1 - 0.16, u1 - 0.06), (uc - 0.03, uc + 0.03)):
        wbox(o, xe, a, b, z0 + 0.06, zt - 0.06, df - 0.05, df + 0.02, group, 'Sash')
    for za, zb in ((z0 + 0.06, z0 + 0.16), (zt - 0.16, zt - 0.06), (0.5 * (z0 + zt) - 0.03, 0.5 * (z0 + zt) + 0.03)):
        wbox(o, xe, u0 + 0.06, u1 - 0.06, za, zb, df - 0.05, df + 0.02, group, 'Sash')
    ov, ch, cf = 0.15, 0.6, 0.6
    lat = w / 2 + ov - 0.02
    if o == 'E':
        frustum('Roof', 'Tile', xe - db, xe - df + ov, u0 - ov, u1 + ov, zt, zt + ch, iw=0, ie=cf, is_=lat, in_=lat,
                vert_mat=None)
    elif o == 'W':
        frustum('Roof', 'Tile', xe + df - ov, xe + db, u0 - ov, u1 + ov, zt, zt + ch, iw=cf, ie=0, is_=lat, in_=lat,
                vert_mat=None)
    elif o == 'N':
        frustum('Roof', 'Tile', u0 - ov, u1 + ov, xe - db, xe - df + ov, zt, zt + ch, iw=lat, ie=lat, is_=0, in_=cf,
                vert_mat=None)
    else:
        frustum('Roof', 'Tile', u0 - ov, u1 + ov, xe + df - ov, xe + db, zt, zt + ch, iw=lat, ie=lat, is_=cf, in_=0,
                vert_mat=None)


# 11 hipped dormers on the NE block (2023 leaf-off orthophoto, wm_hawkins_se_oblique): east wing 1 N + 2 E + 2 W
# (court), west wing 1 N + 2 E (court), south range 3 S (the facet on the south range's east hip, read in r01 as
# 2 E dormers, is the 1913 east pediment's gable roof: see section 10)
SE_, SN_ = 3.8 / 7.55, 3.8 / 7.96
for args in (('E', 51.5, 16.2, 13.0, SE_), ('E', 51.5, 24.8, 13.0, SE_), ('W', 36.3, 16.2, 13.0, SE_),
             ('W', 36.3, 24.8, 13.0, SE_), ('N', 32.26, 43.9, 13.0, SN_), ('N', 32.16, 19.7, 13.0, 3.8 / 7.86),
             ('E', 27.4, 16.2, 13.0, 3.8 / 7.65), ('E', 27.4, 24.8, 13.0, 3.8 / 7.65),
             ('S', -19.1, 24.0, 12.0, 4.0 / 7.55), ('S', -19.1, 32.0, 12.0, 4.0 / 7.55),
             ('S', -19.1, 40.0, 12.0, 4.0 / 7.55)):
    dormer(*args)

# domed roof ventilators and two rooftop units on the decks
for vx, vy in ((-30.0, -36.0), (-15.0, -36.0), (0.0, -36.0), (15.0, -36.0), (30.0, -36.0),
               (-45.0, -10.0), (-35.0, -2.0), (-5.0, -8.0)):
    cyl('Roof', 'Louvre', vx, vy, 0.6, 0.6, Z_DECK, 16.9, seg=16)
    for r, z0, z1 in ((0.78, 16.9, 17.0), (0.6, 17.0, 17.14), (0.36, 17.14, 17.24)):
        cyl('Roof', 'Rail', vx, vy, r, r, z0, z1, seg=16)
box('Roof', 'ServiceDoor', -48.0, -44.0, -15.0, -12.0, Z_DECK, 17.6)
box('Roof', 'ServiceDoor', 20.0, 24.0, -33.0, -30.5, Z_DECK, 17.4)



# ============================================================================
# PART 3. Interior (research/second_pass/buildings/stewart_center/interior_layout.md; estimates labelled there)
# Levels: first +1.1, second +5.2, third +9.0, attic +12.6 (main block and south wing); NE block +1.1 and +5.2.
# Every slab edge sits behind an opaque band of the facade (spandrel 4.1-6.0, brick 8.45-9.3, brick 11.85-12.6).
# ============================================================================
Z1, Z2, Z3, ZA = 1.1, 5.2, 9.0, 12.6
mat_plain('InlayRed', (0.42, 0.07, 0.06), rough=0.3)
mat_plain('InlayGreen', (0.08, 0.26, 0.17), rough=0.3)
mat_brick('StoneHerring', (0.60, 0.56, 0.50), (0.34, 0.32, 0.29), bw=0.60, rh=0.30, ms=0.006, var=0.10, rough=0.35,
          along='floor', bump=False)
mat_noise('CarpetGrey', (0.30, 0.30, 0.32), (0.22, 0.22, 0.25), scale=40.0, rough=0.95)
mat_plain('Whiteboard', (0.90, 0.90, 0.88), rough=0.25)
mat_plain('TableTop', (0.50, 0.36, 0.22), rough=0.45)
mat_plain('Sofa', (0.18, 0.22, 0.30), rough=0.9)


def floor1(rects, fmat, top=Z1, group='Floor1'):
    """First floor on fill (solid in section) with a finish layer; fmat None leaves 3 cm for a kept old floor."""
    for x0, x1, y0, y1 in rects:
        box(group, 'Concrete', x0, x1, y0, y1, 0.0, top - 0.03)
        if fmat:
            box(group, fmat, x0, x1, y0, y1, top - 0.03, top)


def slab(rects, ztop, fmat='CarpetGrey', cmat='Acoustic', group='Slabs', drop=0.0):
    """Concrete slab (ztop-0.30..ztop-0.03), floor finish on top, ceiling layer under it (lowered by drop)."""
    for x0, x1, y0, y1 in rects:
        box(group, 'Concrete', x0, x1, y0, y1, ztop - 0.30, ztop - 0.03)
        if fmat:
            box(group, fmat, x0, x1, y0, y1, ztop - 0.03, ztop)
        if cmat:
            box(group, cmat, x0, x1, y0, y1, ztop - 0.33 - drop, ztop - 0.30 - drop)


def ptn(ax, f, u0, u1, z0, z1, ops=(), t=0.15, mat='Partition', group='Partitions'):
    """Interior partition centred on y = f (ax 'X': runs along X) or x = f (ax 'Y': runs along Y), with holes."""
    wall('S' if ax == 'X' else 'W', f - t / 2, u0, u1, z0, z1, ops, t=t, group=group, mat=mat)


def iwall(x0, x1, y0, y1, z0, z1, mat='PlasterWhite', slot=False, group='IntWalls'):
    """Interior wall box; slot=True puts a brick course at 9.1-9.5 where the wall shows above a 9.1 m flat roof
    under a 9.5 m upper wall (closes the slot between roof deck and upper wall)."""
    if slot:
        box(group, mat, x0, x1, y0, y1, z0, 9.1)
        box(group, 'Brick', x0, x1, y0, y1, 9.1, min(z1, 9.5))
        if z1 > 9.5:
            box(group, mat, x0, x1, y0, y1, 9.5, z1)
    else:
        box(group, mat, x0, x1, y0, y1, z0, z1)


def lining(ax, f, side, u0, u1, z0, z1, mat, t=0.02, group='Linings'):
    """Finish panel on a wall face at y = f (ax 'X') or x = f (ax 'Y'), on its + side (side 1) or - side (-1)."""
    a, b = (f, f + t) if side > 0 else (f - t, f)
    if ax == 'X':
        box(group, mat, u0, u1, a, b, z0, z1)
    else:
        box(group, mat, a, b, u0, u1, z0, z1)


def obox(group, mat, cx, cy, z0, z1, hd, hw, ang):
    """Box rotated about Z: half-depth hd along direction ang (radians), half-width hw across it."""
    c, s = math.cos(ang), math.sin(ang)
    prism(group, mat, [(cx + du * c - dv * s, cy + du * s + dv * c)
                       for du, dv in ((-hd, -hw), (hd, -hw), (hd, hw), (-hd, hw))], z0, z1)


def _area(p):
    return 0.5 * abs(sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))))


def clip_rect(poly, rect):
    """Sutherland-Hodgman clip of a convex polygon to the rectangle (x0, x1, y0, y1)."""
    x0, x1, y0, y1 = rect

    def cut(pts, inside, inter):
        out = []
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            if inside(a):
                out.append(a)
                if not inside(b):
                    out.append(inter(a, b))
            elif inside(b):
                out.append(inter(a, b))
        return out

    def ix(xv):
        return lambda a, b: (xv, a[1] + (b[1] - a[1]) * (xv - a[0]) / (b[0] - a[0]))

    def iy(yv):
        return lambda a, b: (a[0] + (b[0] - a[0]) * (yv - a[1]) / (b[1] - a[1]), yv)

    pts = list(poly)
    for inside, inter in ((lambda p: p[0] >= x0, ix(x0)), (lambda p: p[0] <= x1, ix(x1)),
                          (lambda p: p[1] >= y0, iy(y0)), (lambda p: p[1] <= y1, iy(y1))):
        if len(pts) < 3:
            return []
        pts = cut(pts, inside, inter)
    return pts if len(pts) >= 3 else []


def band_slices(group, mat, cx, cy, r0, r1, a_c, a_half, z0, z1, rects, nseg=48):
    """Annular sector (radii r0..r1, angles a_c +- a_half in radians) as convex slices clipped to each rect."""
    for i in range(nseg):
        a0 = a_c - a_half + 2 * a_half * i / nseg
        a1 = a_c - a_half + 2 * a_half * (i + 1) / nseg
        quad = [(cx + r0 * math.cos(a0), cy + r0 * math.sin(a0)), (cx + r1 * math.cos(a0), cy + r1 * math.sin(a0)),
                (cx + r1 * math.cos(a1), cy + r1 * math.sin(a1)), (cx + r0 * math.cos(a1), cy + r0 * math.sin(a1))]
        for rect in rects:
            poly = clip_rect(quad, rect)
            if poly and _area(poly) > 1e-4:
                prism(group, mat, poly, z0, z1)


def stair(group, mat, x0, x1, y0, y1, z0, z1, axis, n, solid=True):
    """Stair rising along axis '+x', '-x', '+y' or '-y' from z0 to z1 in n risers; solid=False: 0.25 m treads."""
    for i in range(n):
        a, b = i / n, (i + 1) / n
        zt = z0 + (z1 - z0) * (i + 1) / n
        zb = z0 if solid else max(z0, zt - 0.25)
        if axis == '+x':
            box(group, mat, x0 + (x1 - x0) * a, x0 + (x1 - x0) * b, y0, y1, zb, zt)
        elif axis == '-x':
            box(group, mat, x1 - (x1 - x0) * b, x1 - (x1 - x0) * a, y0, y1, zb, zt)
        elif axis == '+y':
            box(group, mat, x0, x1, y0 + (y1 - y0) * a, y0 + (y1 - y0) * b, zb, zt)
        else:
            box(group, mat, x0, x1, y1 - (y1 - y0) * b, y1 - (y1 - y0) * a, zb, zt)


def troffers(x0, x1, y0, y1, z, sx=3.2, sy=2.4, w=0.6, l=1.2, group='Lights', mat='LightPanel'):
    """Light panels 2 cm proud of a ceiling underside at z, on a regular grid inside the rectangle."""
    nx = max(1, int((x1 - x0) / sx)); ny = max(1, int((y1 - y0) / sy))
    for i in range(nx):
        cx = x0 + (x1 - x0) * (i + 0.5) / nx
        for j in range(ny):
            cy = y0 + (y1 - y0) * (j + 0.5) / ny
            box(group, mat, cx - l / 2, cx + l / 2, cy - w / 2, cy + w / 2, z - 0.02, z)


def table_set(cx, cy, z, along='x', n=2, l=1.8, w=0.9, group='Furniture'):
    """Table (top + legs block) with n chairs on each long side; along = direction of the long side."""
    hx, hy = (l / 2, w / 2) if along == 'x' else (w / 2, l / 2)
    box(group, 'TableTop', cx - hx, cx + hx, cy - hy, cy + hy, z + 0.70, z + 0.74)
    box(group, 'SteelBlack', cx - hx + 0.1, cx + hx - 0.1, cy - hy + 0.1, cy + hy - 0.1, z, z + 0.70)
    for k in range(n):
        t = (k + 0.5) / n
        for sgn in (-1, 1):
            if along == 'x':
                px, py = cx - hx + 2 * hx * t, cy + sgn * (hy + 0.35)
            else:
                px, py = cx + sgn * (hx + 0.35), cy - hy + 2 * hy * t
            box(group, 'Upholstery', px - 0.22, px + 0.22, py - 0.22, py + 0.22, z, z + 0.46)


# ----------------------------------------------------------------------------
# 13. Interior structural walls, slot fillers and first-floor partitions
# ----------------------------------------------------------------------------
# W1 Loeb south wall (Loeb lobby/house | West Foyer/HSSE); brick course 9.1-9.5 above the foyer roof
# two pairs of glazed double doors from the foyer into the Loeb sound-lock vestibule (PHOTO ea_1355, answer 14c)
wall('S', 6.79, -73.1, -57.5, 0.0, 9.1, [(-65.2, -63.2, 1.1, 3.25), (-61.8, -59.8, 1.1, 3.25)], group='IntWalls',
     mat='PlasterWhite')
for u0, u1 in ((-65.2, -63.2), (-61.8, -59.8)):
    glazing('S', 6.79, u0, u1, 1.1, 3.25, 2, inset=0.2, fmat='FrameSilver')
    um = 0.5 * (u0 + u1)
    for a, b in ((u0 + 0.07, um - 0.025), (um + 0.025, u1 - 0.07)):
        box('Glazing', 'FrameSilver', a, b, 6.93, 6.97, 2.0, 2.05)                          # push bars
box('IntWalls', 'Brick', -73.1, -57.5, 6.79, 7.24, 9.1, 9.5)
box('IntWalls', 'PlasterWhite', -57.5, -38.82, 6.79, 7.24, 0.0, 12.6)
# W2 / W3: main block | stage house and scene shop
box('IntWalls', 'PlasterWhite', -38.82, -24.46, 6.79, 7.5, 0.0, 12.6)
iwall(-24.46, -14.1, 6.79, 7.5, 0.0, 9.5, slot=True)
# W4: main-block north part | scene shop (under the upper wall at x -14.1)
iwall(-14.1, -13.65, 7.5, 13.75, 0.0, 9.5, slot=True)
# W5: West Foyer | HSSE (mural wall), plus the projection-booth wall above the corridor mouth
wall('W', -57.5, -28.0, 6.79, 0.0, 9.1, [(2.0, 4.0, 1.1, 3.4)], group='IntWalls', mat='PlasterWhite')
box('IntWalls', 'Brick', -57.5, -57.05, -28.0, 6.79, 9.1, 9.5)
iwall(-57.5, -57.05, -32.7, -28.0, 4.3, 8.8)
# W6: corridor north wall; W6a under the upper wall at y -28.0 (slot), W6b first floor only
wall('S', -28.0, -57.05, -42.95, 0.0, 9.1, [(-52.0, -50.4, 1.1, 3.4)], group='IntWalls', mat='PlasterWhite')
box('IntWalls', 'Brick', -57.05, -42.95, -28.0, -27.55, 9.1, 9.5)
OPS_W6 = [(-38.4, -34.8, 1.1, 3.6), (-24.0, -22.0, 1.1, 3.4), (-6.0, -4.0, 1.1, 3.4), (7.0, 8.6, 1.1, 3.4),
          (16.0, 20.0, 1.1, 3.6), (34.0, 38.0, 1.1, 3.6), (50.0, 54.0, 1.1, 3.6)]
wall('S', -28.0, -42.95, 59.95, 1.1, 4.9, OPS_W6, group='IntWalls', mat='PlasterWhite')
# W7: Fowler | SW lobby (open below 4.9 where the corridor passes)
iwall(-43.4, -42.95, -48.36, -32.7, 0.0, 9.5, slot=True)
iwall(-43.4, -42.95, -32.7, -28.0, 4.9, 9.5, slot=True)
# W8: Fowler Hall north wall (stage door, rear house doors, projection ports), under the 9.1 roofs
wall('S', -33.15, -70.15, -43.4, 0.0, 8.8, [(-68.5, -67.0, 1.1, 3.4), (-47.4, -44.4, 1.1, 3.4),
                                             (-53.0, -51.8, 6.2, 7.0), (-49.6, -48.4, 6.2, 7.0)],
     group='IntWalls', mat='PlasterWhite')
# corridor south wall (south rooms side), first floor only
# r04: Admissions opening centred between the engaged columns at X -15.2 / -8.55 (PHOTO wa_admissions_desk is taken
# from the corridor through it); the old (0.0, 4.0) opening is closed (east office suite on that wall, PLAN)
OPS_S = [(-37.5, -33.5, 1.1, 3.6), (-14.83, -8.92, 1.1, 3.8), (14.8, 24.8, 1.1, 4.0),
         (30.0, 35.6, 1.1, 3.6), (41.0, 45.0, 1.1, 3.6)]                      # (14.8..24.8: Team Store front)
wall('S', -33.15, -42.95, 59.95, 1.1, 4.9, OPS_S, group='IntWalls', mat='PlasterWhite')
# south range | NE block (under the strip wall at y -19.1): theatre rear doors, office doors
wall('S', -19.55, 11.9, 51.3, 0.0, 11.0, [(27.0, 28.6, 1.1, 3.4), (40.0, 41.6, 1.1, 3.4), (40.0, 41.6, 5.2, 7.4),
                                          (16.0, 17.6, 5.2, 7.4), (26.0, 27.6, 5.2, 7.4)],
     group='IntWalls', mat='PlasterWhite')
# slot fillers between blocks (exterior brick)
box('Walls', 'Brick', 12.3, 12.5, 9.5, 14.2, 0.0, Z_EAVE)  # main block north part | NE block (north wall at Y 14.2)
box('Walls', 'Brick', -70.6, -70.15, -12.42, -11.97, 0.0, Z_LOW)
# first-floor partitions
ptn('Y', -28.725, -46.6, -33.15, 1.1, 4.9, [(-44.6, -40.4, 1.1, 4.2)], t=0.45, mat='PlasterWhite')  # SW lobby | Admissions
# (r04: opening kept south of huddle room 120E, PLAN; width E)
ptn('Y', 11.1, -46.15, -33.15, 1.1, 4.9)                     # Admissions | Team Store (r04: no door, kitchenette 119.1)
ptn('Y', 25.325, -46.6, -33.15, 1.1, 4.9, [(-38.0, -36.0, 1.1, 3.4)], t=0.45, mat='PlasterWhite')    # Team Store | S lobby
ptn('Y', 40.225, -46.3, -33.15, 1.1, 4.9)                                                            # S lobby | Welcome
ptn('Y', 4.0, -27.55, 6.79, 1.1, 4.9, [(-12.0, -10.4, 1.1, 3.4)])                                    # HSSE | offices
ptn('Y', 11.825, -27.55, -19.55, 1.1, 4.9, [(-25.0, -23.4, 1.1, 3.4)])                               # offices | pre-event
ptn('Y', 30.0, -27.55, -19.55, 1.1, 4.9, [(-26.5, -22.5, 1.1, 3.6)])                                 # pre-event | lounge
ptn('X', 6.865, -13.65, 11.9, 1.1, 4.9, [(-2.0, 0.0, 1.1, 3.4), (8.0, 9.6, 1.1, 3.4)])               # HSSE | north part

# ----------------------------------------------------------------------------
# 14. First floor (+1.1) on fill; second (+5.2), third (+9.0) and attic (+12.6) slabs
# ----------------------------------------------------------------------------
# Loeb lobby 1H05 (answer 14a): corridors 1H06 / 1H07 from the west doors around the central well (open to the
# ground-floor lounge at -3.0, below grade: the model stops the well at 0.0); stair rooms 1S06 / 1S07
floor1([(-69.0, -66.45, 7.24, 14.2), (-73.7, -66.45, 14.2, 14.8), (LW_DX, -66.45, 14.8, 17.2),
        (-73.7, -66.45, 17.2, 17.6), (-68.0, -66.45, 17.6, 27.4), (LW_DX, -66.45, 27.4, 29.8),
        (-73.7, -66.45, 29.8, 30.8), (-69.0, -66.45, 30.8, 36.79)], 'Terrazzo', group='LoebLobby')
floor1([(-73.7, -69.0, 7.24, 14.2), (-73.7, -69.0, 30.8, 36.79)], 'Concrete', group='Towers')
box('LoebLobby', 'Terrazzo', -73.7, -68.0, 17.6, 27.4, 0.0, 0.05)              # well floor (estimate)
floor1([(-24.46, -14.55, 7.5, 36.75), (-14.55, -14.1, 7.5, 14.2)], 'Concrete', group='Shop')
floor1([(-72.65, -57.5, -11.97, -7.74), (-71.6, -57.5, -7.74, 2.7), (-72.65, -57.5, 2.7, 6.79),
        (-70.15, -57.5, -32.7, -11.97)], 'TerrazzoDiamond', group='Foyer')
floor1([(-57.5, 59.95, -32.7, -28.0)], None, group='Corridor')           # old concourse floor goes on top
floor1([(-57.05, 4.0, -27.55, 6.79)], None, group='HSSE')                # old HSSE parquet goes on top
floor1([(4.0, 11.9, -27.55, 6.79)], 'Vinyl', group='Offices')
floor1([(-13.65, 11.9, 6.79, 9.5), (-13.65, 12.3, 9.5, 13.75)], 'Vinyl',
       group='NorthPart')
floor1([(-42.95, -28.95, -49.51, -33.15)], 'Terrazzo', group='SouthRooms')                       # SW lobby
floor1([(-28.95, 11.1, -46.15, -33.15), (-28.95, -28.5, -46.6, -46.15)], 'TerrazzoSpeckle', group='Admissions')
floor1([(11.1, 25.1, -46.15, -33.15)], 'Vinyl', group='SouthRooms')                              # Team Store
floor1([(25.55, 39.7, -49.15, -46.6), (25.1, 39.7, -46.6, -46.3), (25.1, 40.15, -46.3, -33.15)], 'Terrazzo',
       group='SouthRooms')                                                                       # south lobby
floor1([(40.15, 59.95, -45.85, -33.15)], 'CarpetChevron', group='Welcome')
floor1([(11.9, 30.0, -27.55, -19.55)], 'StoneHerring', group='PreEvent')
floor1([(30.0, 59.95, -27.55, -19.55)], 'Terrazzo', group='Lounge')
NE_RECTS = [(29.9, 50.85, -19.1, -4.0), (49.15, 50.85, -4.0, -3.09), (14.95, 49.15, -4.0, 9.5),
            (12.95, 26.9, 9.95, 30.25), (12.95, 26.45, 30.25, 31.21), (36.8, 50.55, 9.95, 30.34),
            (37.25, 50.55, 30.34, 31.31)]
THEATRE = [(12.35, 14.5, -19.1, -4.45), (14.5, 29.9, -19.1, -4.0)]
floor1(NE_RECTS, 'Vinyl', group='NE')
floor1([(26.9, 36.8, 9.5, 29.8)], 'Vinyl', group='Stacks')

MAIN = [(-57.05, 11.9, -27.55, 6.79)]
NPART = [(-13.65, 11.9, 6.79, 9.5), (-13.65, 12.3, 9.5, 13.75)]  # north wall at Y 14.2 (dossier 4.4.4)
SOUTH3 = [(-42.95, -28.95, -49.51, -27.55), (-28.95, 25.1, -46.15, -27.55), (-28.95, -28.5, -46.6, -46.15),
          (25.55, 39.7, -49.15, -46.6), (25.1, 39.7, -46.6, -46.3), (25.1, 40.15, -46.3, -27.55),
          (40.15, 59.95, -45.85, -27.55)]
# both pavilions carry full-depth +5.2 slabs behind the light ribbed panel (4.45-6.0) of the entrance bays:
# 226 Work Room (SW) and 206 Meeting Room (SE) (interior_layout.md section 1, PLAN pmu_plan_second)
SOUTH2 = list(SOUTH3)
EASTR = [(11.9, 59.95, -27.55, -19.55)]
slab(MAIN, Z2, cmat=None)                       # HSSE keeps its first-pass ceiling (refitted at 4.5-4.6)
slab(NPART + SOUTH2 + EASTR, Z2, drop=0.38)     # first-floor ceilings at 4.5, behind the spandrel band
slab(MAIN + NPART + SOUTH3 + EASTR, Z3)
slab(MAIN + NPART + SOUTH3 + EASTR, ZA, fmat=None)
slab([(-57.05, -43.4, -32.7, -28.0)], Z2, fmat='Vinyl', cmat=None)          # Fowler projection booth floor
box('Slabs', 'Acoustic', -57.05, -43.4, -32.7, -28.0, 8.77, 8.8)            # booth ceiling under the 9.1 roof
slab(NE_RECTS, Z2, fmat='Vinyl')
slab(NE_RECTS + THEATRE, 10.5, fmat=None, cmat='PlasterWhite')               # NE ceiling 10.2-10.5
for zt in (3.6, 6.4, 9.0):                                                    # stack levels (windows between)
    box('Stacks', 'Concrete', 26.9, 36.8, 9.65, 29.8, zt - 0.2, zt - 0.02)
    box('Stacks', 'Vinyl', 26.9, 36.8, 9.65, 29.8, zt - 0.02, zt)
box('Stacks', 'PlasterWhite', 26.9, 36.8, 9.5, 29.8, 10.95, 11.1)
ptn('Y', 26.825, 9.95, 30.25, 1.1, 10.2, [(18.0, 19.6, 1.1, 3.4), (18.0, 19.6, 5.2, 7.4)])   # W wing | stacks
ptn('Y', 36.875, 9.95, 30.34, 1.1, 10.2, [(18.0, 19.6, 1.1, 3.4), (18.0, 19.6, 5.2, 7.4)])   # E wing | stacks
ptn('X', 9.575, 26.9, 36.8, 1.1, 10.2, [(30.9, 32.8, 1.1, 3.4)])                             # central | stacks
for xc in (29.65, 32.15, 34.65):                                              # stack shelving on every level
    for zl in (1.1, 3.6, 6.4, 9.0):
        for y0, y1 in ((10.6, 19.0), (20.4, 29.2)):
            box('Stacks', 'Shelf', xc - 0.3, xc + 0.3, y0, y1, zl, zl + (1.7 if zl == 9.0 else 2.3))


# ----------------------------------------------------------------------------
# 15. First-pass interior objects: move / refit helpers (objects are kept, never deleted)
# ----------------------------------------------------------------------------
def fam(prefix):
    return sorted((o for o in COL.all_objects if o.name.startswith(prefix)), key=lambda o: o.name)


def wbb(ob):
    vs = [ob.matrix_world @ v.co for v in ob.data.vertices]
    return [min(v[i] for v in vs) for i in range(3)], [max(v[i] for v in vs) for i in range(3)]


def note_move(ob):
    k = '_'.join(ob.name.split('_')[:2])
    REP['moved'][k] = REP['moved'].get(k, 0) + 1


def fit(name_or_ob, x0, x1, y0, y1, z0, z1):
    """Scale + translate an axis-aligned first-pass box so that its world bounds become the target box."""
    ob = bpy.data.objects.get(name_or_ob) if isinstance(name_or_ob, str) else name_or_ob
    if ob is None:
        REP['notes'].append('fit: missing ' + str(name_or_ob))
        return
    lo, hi = wbb(ob)
    s = [(b - a) / max(h - l, 1e-6) for a, b, l, h in ((x0, x1, lo[0], hi[0]), (y0, y1, lo[1], hi[1]),
                                                       (z0, z1, lo[2], hi[2]))]
    t = [a - si * l for a, si, l in zip((x0, y0, z0), s, lo)]
    M = Matrix(((s[0], 0, 0, t[0]), (0, s[1], 0, t[1]), (0, 0, s[2], t[2]), (0, 0, 0, 1)))
    ob.matrix_world = M @ ob.matrix_world
    note_move(ob)


def rigid(ob, M):
    ob.matrix_world = M @ ob.matrix_world
    note_move(ob)


def place_light(name, x, y, z, energy=None):
    ob = bpy.data.objects.get(name)
    if ob is None:
        REP['notes'].append('light missing ' + name)
        return
    ob.matrix_world = Matrix.Translation((x, y, z)) @ ob.matrix_world.to_3x3().to_4x4()
    if energy is not None and ob.type == 'LIGHT':
        ob.data.energy = energy
    note_move(ob)


SEAT_PITCH = 0.58


def seat_row(cx, cy, r, z, ylim, xmax, aisles, aisle_half=0.75):
    """Seat positions on the arc of radius r about (cx, cy) on its west side, facing the centre."""
    out = []
    n = int(math.pi * r / SEAT_PITCH)
    for i in range(-n, n + 1):
        phi = (i + 0.5 * (r % 2 > 1)) * SEAT_PITCH / r       # stagger alternate rows
        if abs(phi) > math.pi / 2:
            continue
        x, y = cx - r * math.cos(phi), cy + r * math.sin(phi)
        if not (ylim[0] <= y <= ylim[1]) or x > xmax or any(abs(y - a) < aisle_half for a in aisles):
            continue
        out.append((x, y, z, math.atan2(cy - y, cx - x)))
    return out


def seat_geo(x, y, z, ang, group, smat='SeatBurgundy'):
    c, s = math.cos(ang), math.sin(ang)
    obox(group, 'SteelBlack', x, y, z, z + 0.40, 0.20, 0.22, ang)
    obox(group, smat, x, y, z + 0.40, z + 0.48, 0.24, 0.25, ang)
    obox(group, smat, x - 0.24 * c, y - 0.24 * s, z + 0.40, z + 0.98, 0.05, 0.25, ang)


# ----------------------------------------------------------------------------
# 16. Loeb Playhouse (house X -66.0..-40.1, Y 7.24..36.79; stage house X -38.37..-24.91)
#     PLAN pmu_plan_first/second, MAP conv_loeb_seating_map, PHOTO ea_1355..ea_1359, pced_loeb_IMG_9719
# ----------------------------------------------------------------------------
LC = (-36.0, 22.0)                       # centre of the row arcs (stage centre line)
HOUSE = (-66.0, -40.1, 7.24, 36.79)
ROWS = [(7.0 + 0.92 * k, 0.15 + 0.95 * k / 24) for k in range(25)]          # 25 rows A-Z (no I)
BAL = [(20.0 + 0.73 * k, 5.8 + 0.30 * k) for k in range(13)]                # 13 rows AA-NN (no II)
PI = math.pi
for r, z in ROWS:                                                           # raked orchestra treads
    band_slices('LoebHouse', 'CarpetRed', LC[0], LC[1], r - 0.46, r + 0.46, PI, PI / 2, 0.0, z, [HOUSE], nseg=40)
band_slices('LoebHouse', 'CarpetRed', LC[0], LC[1], ROWS[-1][0] + 0.46, 40.0, PI, PI / 2, 0.0, Z1, [HOUSE], nseg=40)
fit('Loeb_Interior_Floor_Base', -44.0, -40.1, 7.44, 36.59, 0.0, 0.10)      # front cross-aisle
fit('Loeb_Aisle_Carpet', -66.0, -63.5, 9.0, 35.0, Z1, Z1 + 0.02)            # rear cross-aisle runner
VOMS = [(12.2, 13.8), (17.2, 18.8), (25.2, 26.8), (30.2, 31.8)]   # vomitories from the 2H10 lobby (answer 14d)
HV, _y = [], HOUSE[2]                                             # house rect minus the vomitory slots
for y0, y1 in VOMS:
    HV.append((HOUSE[0], HOUSE[1], _y, y0))
    _y = y1
HV.append((HOUSE[0], HOUSE[1], _y, HOUSE[3]))
R_VOM = BAL[6][0] + 0.365                                         # the vomitories exit onto row 6
for k, (r, z) in enumerate(BAL):                                  # balcony treads (stepped soffit)
    rr = HV if 7 <= k <= 10 else [HOUSE]                          # open vomitory pits through rows 7-10
    band_slices('LoebBalcony', 'PlasterCream', LC[0], LC[1], r - 0.365, r + 0.365, PI, PI / 2, z - 0.45, z - 0.03,
                rr, nseg=40)
    band_slices('LoebBalcony', 'CarpetRed', LC[0], LC[1], r - 0.365, r + 0.365, PI, PI / 2, z - 0.03, z, rr, nseg=40)
    if k >= 7:                                                    # solid under the rear rows, slots left open
        band_slices('LoebBalcony', 'PlasterCream', LC[0], LC[1], r - 0.365, r + 0.365, PI, PI / 2, 5.0, z - 0.45,
                    HV, nseg=40)
RB = BAL[-1][0] + 0.365
band_slices('LoebBalcony', 'PlasterCream', LC[0], LC[1], RB, 40.0, PI, PI / 2, 9.15, 9.57, [HOUSE], nseg=40)
band_slices('LoebBalcony', 'CarpetRed', LC[0], LC[1], RB, 40.0, PI, PI / 2, 9.57, 9.6, [HOUSE], nseg=40)
band_slices('LoebBalcony', 'PlasterCream', LC[0], LC[1], RB, 40.0, PI, PI / 2, 5.0, 9.15, HV, nseg=40)
band_slices('LoebBalcony', 'PlasterCream', LC[0], LC[1], R_VOM, 40.0, PI, PI / 2, 4.85, 5.0, [HOUSE], nseg=40)
for y0, y1 in VOMS:                                               # passage floor, stair up to row 6, pit rails
    xe = LC[0] - math.sqrt(R_VOM ** 2 - max(abs(y0 - LC[1]), abs(y1 - LC[1])) ** 2)
    box('LoebBalcony', 'PlasterCream', -66.0, xe, y0, y1, 5.0, Z2 - 0.03)
    box('LoebBalcony', 'CarpetRed', -66.0, xe, y0, y1, Z2 - 0.03, Z2)
    stair('LoebBalcony', 'CarpetRed', -65.2, xe, y0, y1, Z2, BAL[6][1], '+x', 13)
    for k in range(7, 11):
        r, z = BAL[k]
        for yy, ys in ((y0, y0 - 0.05), (y1, y1)):
            dy = abs(yy - LC[1])
            xa = LC[0] - math.sqrt((r + 0.365) ** 2 - dy ** 2)
            xb = LC[0] - math.sqrt((r - 0.365) ** 2 - dy ** 2)
            box('Rails', 'Rail', xa, xb, ys, ys + 0.05, z + 0.85, z + 0.9)
            box('Rails', 'Rail', xb - 0.05, xb, ys, ys + 0.05, z, z + 0.85)
band_slices('LoebBalcony', 'WoodPanel', LC[0], LC[1], 19.45, 19.635, PI, PI / 2, 5.0, 6.75, [HOUSE], nseg=64)
band_slices('LoebBalcony', 'CoveGlow', LC[0], LC[1], 19.40, 19.45, PI, PI / 2, 5.05, 5.12, [HOUSE], nseg=64)
fit('Loeb_Balcony_Floor', -66.0, -65.3, 9.0, 35.0, 9.2, 9.62)
fit('Loeb_Balcony_Rail', -65.35, -65.3, 9.0, 35.0, 9.62, 10.45)

# seats: the 168 first-pass seats (Base/Cushion/Back objects) take the first positions, the rest are generated
ORCH = []
for k, (r, z) in enumerate(ROWS):                  # fan: rows widen from 11.6 m (A) to 25.8 m (Z), side aisles
    h = min(12.9, 5.8 + 0.32 * k)
    ORCH += seat_row(LC[0], LC[1], r, z, (LC[1] - h, LC[1] + h), -42.3, (15.5, 28.5))
BROWS = [seat_row(LC[0], LC[1], r, z, (12.4, 31.6), -40.0, (18.0, 26.0)) for r, z in BAL]
for k in range(6, 11):                             # vomitory pits (rows 7-10) and their exit row 6 stay clear
    BROWS[k] = [s for s in BROWS[k] if not any(y0 - 0.35 <= s[1] <= y1 + 0.35 for y0, y1 in VOMS)]
LOEB_CAPACITY = 1011                               # published capacity (interior_layout.md section 2)
_excess = len(ORCH) + sum(len(row) for row in BROWS) - LOEB_CAPACITY
while _excess > 0 and any(BROWS):
    for row in reversed(BROWS):                    # trim balcony row ends (outermost seat), rear rows first
        if _excess > 0 and row:
            row.remove(max(row, key=lambda s: abs(s[1] - LC[1])))
            _excess -= 1
BALS = [s for row in BROWS for s in row]
old = {}
for ob in fam('Loeb_Seat_'):
    tok = ob.name.split('_')
    old.setdefault('_'.join(tok[3:]), {})[tok[2]] = ob
for (x, y, z, ang), key in zip(ORCH, sorted(old)):
    parts = old[key]
    lo, hi = wbb(parts['Base'])
    M = (Matrix.Translation((x, y, z)) @ Matrix.Rotation(ang - PI / 2, 4, 'Z') @
         Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])))
    for ob in parts.values():
        rigid(ob, M)
# r04 (review_r03 'seats are bright red'): the reused first-pass cushions / backs take the maroon seat fabric too
for key in old:
    for part, ob in old[key].items():
        if part != 'Base' and ob.type == 'MESH':
            for i in range(len(ob.data.materials)):
                ob.data.materials[i] = MATS['SeatBurgundy']
for x, y, z, ang in ORCH[len(old):]:
    seat_geo(x, y, z, ang, 'LoebSeats')
for x, y, z, ang in BALS:
    seat_geo(x, y, z, ang, 'LoebSeats')
REP['loeb_seats'] = {'orchestra': len(ORCH), 'balcony': len(BALS), 'total': len(ORCH) + len(BALS),
                     'first_pass_seats_reused': min(len(old), len(ORCH)), 'capacity_target': LOEB_CAPACITY}
for k in range(1, 13):                                                      # balcony aisle runners (terraces)
    r, z = BAL[k]
    for side, ya in (('L', 18.0), ('R', 26.0)):
        dy = abs(ya - LC[1])
        xa = LC[0] - math.sqrt((r + 0.365) ** 2 - dy ** 2)
        xb = LC[0] - math.sqrt((r - 0.365) ** 2 - dy ** 2)
        zt = z
        if 7 <= k <= 10:                                                    # rows 7-10: on the vomitory stair
            xe = LC[0] - math.sqrt(R_VOM ** 2 - (dy + 0.8) ** 2)
            i = (k - 7) * 3 + 2
            xa, xb = -65.2 + (xe + 65.2) * i / 13, -65.2 + (xe + 65.2) * (i + 1) / 13
            zt = Z2 + (BAL[6][1] - Z2) * (i + 1) / 13
        fit('Loeb_Terrace_%s_%d' % (side, k), xa, xb, ya - 0.55, ya + 0.55, zt - 0.01, zt + 0.02)

# rear wall (house | lobby): straight at X -66.45 (the real wall curves from X -68.0 on the centre line to about
# -64.4 at the ends, answer 14b: documented deviation); 1F house doors, opening to the sound-lock vestibule behind
# the West Foyer doors (estimate), booth 181/182 window, vomitory doors from 2H10 (+5.2), booth 330 ports (+9.0)
VOM_OPS = [(y0, y1, Z2, 7.4) for y0, y1 in VOMS]
PORT_OPS = [(yc - 0.25, yc + 0.25, 10.5, 11.0) for yc in (21.0, 22.0, 23.0)]
LH_DOORS = [(10.6, 12.2), (15.0, 16.6), (28.0, 29.6), (32.4, 34.0)]
wall('W', -66.45, 7.24, 36.79, 0.0, 12.4, [(y0, y1, Z1, 3.4) for y0, y1 in LH_DOORS] +
     [(7.44, 8.85, Z1, 3.4), (19.6, 25.4, 2.0, 3.0)] + VOM_OPS + PORT_OPS, group='IntWalls', mat='PlasterCream')
fit('Loeb_Interior_Wall_North', -66.0, -40.1, 36.59, 36.79, 0.1, 12.3)
fit('Loeb_Interior_Wall_South', -59.5, -40.1, 7.24, 7.44, 0.1, 12.3)
box('LoebHouse', 'PlasterCream', -66.0, -59.5, 7.24, 7.44, 3.7, 12.3)
fit('Loeb_Interior_Wall_West', -66.0, -65.8, 7.44, 36.59, 3.6, Z2)
wall('W', -66.0, 7.44, 36.59, Z2, 12.3, VOM_OPS + PORT_OPS, t=0.2, group='LoebHouse', mat='PlasterCream')
box('LoebHouse', 'Glass', -66.25, -66.2, 19.6, 25.4, 2.0, 3.0)                   # booth window
for y0, y1 in LH_DOORS:                                                           # house door leaves
    for a, b in ((y0 + 0.04, 0.5 * (y0 + y1) - 0.01), (0.5 * (y0 + y1) + 0.01, y1 - 0.04)):
        box('LoebHouse', 'Door', -66.27, -66.21, a, b, Z1, 3.36)
fit('Loeb_Interior_Wall_East', -40.3, -40.1, 7.44, 36.59, 11.4, 12.3)
fit('Loeb_Interior_Ceiling', -66.0, -40.1, 7.24, 36.79, 12.3, 12.4)
for i, xc in enumerate((-47.5, -55.0, -62.5)):
    box('LoebHouse', 'PlasterCream', xc - 0.12, xc + 0.12, 7.44, 36.59, 11.55, 12.3)
    box('LoebHouse', 'CoveGlow', xc + 0.12, xc + 0.20, 7.44, 36.59, 12.2, 12.28)
    fit('Loeb_Ceiling_Cloud_%d' % (i + 1), xc + 0.6, xc + 6.9, 9.0, 35.0, 11.2, 11.42)
    for j, yc in enumerate((12.0, 17.0, 22.0, 27.0, 32.0)):
        fit('Loeb_Spot_%d_%s' % (i + 1, ('42.0', '48.0', '52.0', '56.0', '62.0')[j]),
            xc + 0.12, xc + 0.42, yc - 0.25, yc + 0.25, 11.5, 11.6)
box('LoebHouse', 'SteelBlack', -64.2, -62.7, 9.0, 35.0, 11.85, 12.0)          # cove / lighting bridge
box('LoebHouse', 'Rail', -62.75, -62.7, 9.0, 35.0, 12.0, 12.25)
# r04 (review_r03, conv_loeb_house): framed wood panels with vertical acoustic battens on both side walls (four
# tall panels between the balcony front and the stage grilles, four low panels under the balcony), a continuous
# cove light line above them, lit lines under every ceiling step and a lit, gold-ribbed balcony fascia.
def batten_panel(y_wall, s, x0, x1, z0, z1, fr=0.12, pitch=0.16):
    """Wood panel on a side wall (inner face y_wall, s = +1 into the house for the south wall, -1 north)."""
    def yb(d0, d1):
        a, b = y_wall + s * d0, y_wall + s * d1
        return min(a, b), max(a, b)
    box('LoebHouse', 'WoodPanel', x0, x1, *yb(0.0, 0.03), z0, z1)                     # back board
    for a, b, c, d in ((x0, x0 + fr, z0, z1), (x1 - fr, x1, z0, z1), (x0, x1, z0, z0 + fr), (x0, x1, z1 - fr, z1)):
        box('LoebHouse', 'WoodPanel', a, b, *yb(0.03, 0.10), c, d)                     # frame
    n = int((x1 - x0 - 2 * fr) / pitch)
    for i in range(n):
        xc = x0 + fr + (i + 0.5) * (x1 - x0 - 2 * fr) / n
        box('LoebHouse', 'WoodSlat', xc - 0.022, xc + 0.022, *yb(0.03, 0.08), z0 + fr, z1 - fr)   # battens


mat_plain('CoveLine', (0.98, 0.90, 0.75), rough=0.5, emit=(1.0, 0.82, 0.58), emit_str=6.0)
def bal_z_at_wall(x):
    """Balcony tread level where the row arcs meet a side wall (|y - 22| = 14.56) at house X x."""
    r = math.hypot(x - LC[0], 14.56)
    return 5.8 + 0.30 * max(0.0, (r - 20.0) / 0.73)


for y_wall, s in ((7.44, 1), (36.59, -1)):
    batten_panel(y_wall, s, -48.7, -45.4, 1.6, 10.6)                                   # full-height stage end
    xs = -65.6 if s < 0 else -59.5                         # south wall: house doors at X -65.2..-59.8 below 3.25
    n = max(1, int(round((-49.0 - xs) / 2.5)))
    for k in range(n):                                                               # under the balcony
        xa = xs + k * (-49.0 - xs) / n
        batten_panel(y_wall, s, xa + 0.1, xa + (-49.0 - xs) / n - 0.1, 1.7, 4.6)
    for k in range(3):                                                               # above the balcony slips
        xa = -56.0 + k * 2.4
        zb = bal_z_at_wall(xa) + 1.1
        if 10.6 - zb > 1.2:
            batten_panel(y_wall, s, xa + 0.1, xa + 2.3, zb, 10.6)
    ya, yb_ = (y_wall, y_wall + 0.07) if s > 0 else (y_wall - 0.07, y_wall)
    box('LoebHouse', 'WoodPanel', -65.8, -45.2, ya, yb_, 10.95, 11.05)                 # cove shelf
    box('LoebHouse', 'CoveLine', -65.8, -45.2, ya, yb_, 11.05, 11.09)                  # cove light line
for xc in (-47.5, -55.0, -62.5):
    box('LoebHouse', 'CoveLine', xc + 0.12, xc + 0.16, 7.44, 36.59, 11.55, 11.61)     # lit edge of each step
band_slices('LoebBalcony', 'CoveLine', LC[0], LC[1], 19.40, 19.45, PI, PI / 2, 6.60, 6.66, [HOUSE], nseg=64)
for k in range(-18, 19):                                                            # gold ribs on the fascia
    band_slices('LoebBalcony', 'GoldWall', LC[0], LC[1], 19.41, 19.45, PI + k * 0.085, 0.0035, 5.2, 6.55,
                [HOUSE], nseg=1)
for y0, y1 in ((7.44, 7.58), (36.45, 36.59)):                                  # side grilles at the stage end
    box('LoebHouse', 'Grille', -45.0, -40.6, y0, y1, 2.4, 9.2)
box('LoebHouse', 'Grille', -40.3, -40.1, 15.1, 30.1, 9.7, 11.35)               # grille over the proscenium
for y0, y1 in ((7.24, 13.6), (31.6, 36.79)):                                   # house face of the proscenium wall
    box('LoebHouse', 'PlasterCream', -39.02, -38.82, y0, y1, 0.1, 12.3)
box('LoebHouse', 'PlasterCream', -39.02, -38.82, 13.6, 31.6, 9.7, 12.3)
# proscenium, curtain, footlights, stage and apron (first-pass objects refitted)
fit('Loeb_Proscenium_Jamb_L', -40.1, -38.82, 13.6, 15.1, 1.1, 8.6)
fit('Loeb_Proscenium_Jamb_R', -40.1, -38.82, 30.1, 31.6, 1.1, 8.6)
fit('Loeb_Proscenium_Header', -40.1, -38.82, 13.6, 31.6, 8.6, 9.7)
fit('Loeb_Proscenium_Gold_Trim', -40.16, -40.1, 13.5, 31.7, 9.52, 9.7)
fit('Loeb_Proscenium_Seal', -40.19, -40.16, 21.4, 22.6, 8.7, 9.48)
fit('Loeb_Curtain_Main', -38.30, -38.18, 16.9, 28.3, 9.9, 17.3)                # house curtain flown out
fit('Loeb_Curtain_Valance', -38.76, -38.62, 15.1, 30.1, 7.7, 8.6)
fit('Loeb_Curtain_Swag_L', -38.8, -38.62, 15.1, 16.9, 1.1, 8.5)
fit('Loeb_Curtain_Swag_R', -38.8, -38.62, 28.3, 30.1, 1.1, 8.5)
fit('Loeb_Curtain_Tassel_L', -38.86, -38.8, 16.8, 17.0, 3.6, 4.4)
fit('Loeb_Curtain_Tassel_R', -38.86, -38.8, 28.2, 28.4, 3.6, 4.4)
fit('Loeb_Stage_Deck', -38.37, -24.91, 7.95, 41.61, 0.0, Z1)
fit('Loeb_Stage_Apron_Edge', -41.6, -38.82, 14.6, 30.6, 0.0, Z1)
for i, ob in enumerate(fam('Loeb_Footlight_')):
    yc = 16.0 + i * 1.3
    fit(ob, -41.58, -41.5, yc - 0.2, yc + 0.2, Z1, Z1 + 0.05)
place_light('Loeb_House_Wash', -53.0, 22.0, 11.0)
place_light('Loeb_Stage_Key', -32.0, 22.0, 12.0)
# stage house: fly galleries, grid, borders, legs, cyclorama (E; PHOTO ea_1356 shows brick walls and a gallery)
for y0, y1 in ((7.95, 9.3), (40.26, 41.61)):
    box('StageHouse', 'SteelBlack', -38.37, -24.91, y0, y1, 9.5, 9.7)
    yr = y1 if y0 < 10 else y0
    box('StageHouse', 'Rail', -38.37, -24.91, yr - 0.03, yr + 0.03, 9.7, 10.75)
for i in range(22):
    xg = -38.0 + i * 0.6
    box('StageHouse', 'SteelBlack', xg, xg + 0.12, 7.95, 41.61, 20.8, 21.1)
for xb in (-36.8, -34.0, -31.2, -28.4):
    box('StageHouse', 'BlackMatte', xb, xb + 0.06, 12.0, 32.0, 8.0, 10.2)       # borders
    for y0, y1 in ((12.0, 14.6), (29.4, 32.0)):
        box('StageHouse', 'BlackMatte', xb + 0.2, xb + 0.26, y0, y1, Z1, 8.2)  # legs
box('StageHouse', 'PlasterWhite', -26.2, -26.1, 11.0, 33.0, 1.6, 13.0)          # cyclorama
box('StageHouse', 'SteelBlack', -26.3, -26.0, 11.0, 33.0, 13.0, 13.2)
box('StageHouse', 'Lamp', -37.6, -37.4, 15.5, 28.5, 8.3, 8.45)                  # first electric
# lobby 1H05 (answer 14a; PLAN pmu_plan_first / pmu_plan_second, interior_layout 1H05 / 2H10): terrazzo corridors
# 1H06 / 1H07 from the recessed west doors around the open well (stopped at 0.0), booths 181 / 182 on the rear wall,
# enclosed dog-leg stairs 1S06 (SW) / 1S07 (NW) from +1.1 to +5.2 (21 risers), the 2H10 upper lobby at +5.2 with
# its scalloped balcony edge over the corridors, the +9.0 floor (booth 330, mech rooms 328 / 331).  The ea_1355
# panelled wall, canopy and clock are the West Foyer NORTH wall (section 18).  Finishes beyond the plan: estimates.
def strip(group, mat, pts, z0, z1, t=0.08):
    """Thin upstand of thickness t centred on an open polyline (one prism per segment)."""
    for (xa, ya), (xb, yb) in zip(pts[:-1], pts[1:]):
        L = math.hypot(xb - xa, yb - ya)
        if L < 1e-4:
            continue
        nx, ny = -(yb - ya) / L * t / 2, (xb - xa) / L * t / 2
        prism(group, mat, [(xa + nx, ya + ny), (xb + nx, yb + ny), (xb - nx, yb - ny), (xa - nx, ya - ny)], z0, z1)


def landing(group, x0, x1, y0, y1, z, fmat='Terrazzo'):
    box(group, 'Concrete', x0, x1, y0, y1, z - 0.30, z - 0.03)
    box(group, fmat, x0, x1, y0, y1, z - 0.03, z)


def dogleg(xw, xe, yo, yh, n1=10, n2=11, tr=0.27, hl=1.3, group='Towers', za=None, zb=None):
    """Enclosed dog-leg za -> zb (default Z1 -> Z2): flight 1 (east half) rises from the entry end toward the half
    landing at the yh end, flight 2 (west half) returns to the upper landing at the yo end; a centre wall separates
    the flights."""
    za = Z1 if za is None else za
    zb = Z2 if zb is None else zb
    s = 1 if yh > yo else -1
    zm = za + (zb - za) * n1 / (n1 + n2)
    xm = 0.5 * (xw + xe)
    yl = yh - s * hl
    y1 = yl - s * n1 * tr
    y2 = yl - s * n2 * tr
    landing(group, xw, xe, min(yl, yh), max(yl, yh), zm)
    stair(group, 'Terrazzo', xm + 0.05, xe, min(y1, yl), max(y1, yl), za, zm, '+y' if s > 0 else '-y', n1)
    stair(group, 'Terrazzo', xw, xm - 0.05, min(y2, yl), max(y2, yl), zm, zb, '-y' if s > 0 else '+y', n2,
          solid=False)
    landing(group, xw, xe, min(y2, yo), max(y2, yo), zb)
    if za > Z1 + 0.1:                                                  # floor strip in front of flight 1
        landing(group, xm + 0.05, xe, min(y1, y2), max(y1, y2), za)
    box(group, 'PlasterWhite', xm - 0.05, xm + 0.05, min(y2, yl), max(y2, yl), za, zb + 1.0)
    guard(xm + 0.05, xe, min(y2, y2 - s * 0.05), max(y2, y2 - s * 0.05), zb)


# stair rooms: (outer end, half-landing end, end wall Y, 1F door Y, 2F door Y, room Y range)
for yo, yh, (wa, wb), d1, d2, (ya, yb) in ((7.24, 14.05, (14.05, 14.2), (7.6, 9.2), (7.6, 9.2), (7.24, 14.2)),
                                          (36.79, 30.95, (30.8, 30.95), (35.1, 36.6), (35.4, 36.6), (30.8, 36.79))):
    dogleg(-73.7, -69.15, yo, yh)
    # r04 (review_r03 'stair rooms stop at +5.2'): the enclosed stairs continue to the +9.0 floor (booth 330, mech
    # rooms 328 / 331; PLAN pmu_plan_third) - a second dog-leg over the first, the Z3 slab is cut over the flights
    dogleg(-73.7, -69.15, yo, yh, za=Z2, zb=Z3)
    box('Towers', 'PlasterWhite', -73.7, -69.15, wa, wb, Z1, 12.3)
    wall('W', -69.15, ya, yb, Z1, 12.3, [(d1[0], d1[1], Z1, 3.4), (d2[0], d2[1], Z2, 7.4), (d2[0], d2[1], Z3, 11.2)],
         t=0.15, group='Towers', mat='PlasterWhite')
# booths 181 / 182 on the rear wall (the real wall bulges west to X -68.0 here; window into the house)
box('LoebLobby', 'WoodPanel', -68.0, -67.9, 19.0, 26.0, Z1, Z2 - 0.33)
for y0, y1 in ((19.0, 19.1), (25.9, 26.0)):
    box('LoebLobby', 'WoodPanel', -67.9, -66.45, y0, y1, Z1, Z2 - 0.33)
box('LoebLobby', 'Door', -67.5, -66.7, 26.0, 26.03, Z1, Z1 + 2.1)
# sound-lock vestibule behind the two West Foyer door pairs (estimate): opens west to the lobby, east to the house
box('LoebLobby', 'Terrazzo', -66.0, -59.5, 7.24, 8.85, 0.0, Z1 + 0.01)
box('LoebLobby', 'WoodPanel', -66.0, -59.5, 8.85, 8.95, Z1, 3.6)
box('LoebLobby', 'PlasterWhite', -66.0, -59.5, 7.24, 8.95, 3.6, 3.7)
box('LoebLobby', 'WoodPanel', -59.6, -59.5, 7.44, 8.85, 3.0, 3.6)
# 2H10 (+5.2): strip along the stair rooms plus the scalloped slab between them; west edge per pmu_plan_second:
# semicircular edges r 1.2 round the two shafts (centres Y 16.3 / 28.3) linked by a shallow arc to 0.2 m off the wall
slab([(-69.0, -66.45, 7.24, 36.79)], Z2, fmat='CarpetRed', cmat='PlasterWhite', group='LoebLobby')
P2H = [(-69.0, 14.2), (-69.0, 30.8), (-73.7, 30.8), (-73.7, 29.5)]
P2H += [(-73.7 + 1.2 * math.cos(math.pi / 12 * (6 - i)), 28.3 + 1.2 * math.sin(math.pi / 12 * (6 - i)))
        for i in range(1, 7)]
P2H += [(-61.48 - math.sqrt(12.02 ** 2 - (5.0 - i) ** 2), 27.3 - i) for i in range(11)]
P2H += [(-73.7 + 1.2 * math.cos(-math.pi / 12 * i), 16.3 + 1.2 * math.sin(-math.pi / 12 * i)) for i in range(7)]
P2H.append((-73.7, 14.2))
for m, z0, z1 in (('Concrete', Z2 - 0.30, Z2 - 0.03), ('CarpetRed', Z2 - 0.03, Z2),
                  ('PlasterWhite', Z2 - 0.33, Z2 - 0.30)):
    prism('LoebLobby', m, P2H, z0, z1)
strip('LoebLobby', 'WoodPanel', P2H[3:-1], Z2 - 0.35, Z2 + 0.9)                  # balcony edge upstand
strip('LoebLobby', 'Bronze', P2H[3:-1], Z2 + 0.9, Z2 + 0.95, t=0.12)
for yc in (14.3, 30.1):                                                          # columns (PLAN)
    cyl('LoebLobby', 'PlasterWhite', -72.5, yc, 0.25, 0.25, Z1, Z2 - 0.33, seg=20)
# +9.0 floor: booth 330 between mech rooms 328 / 331 (lit by the six square west windows)
slab([(-69.15, -66.45, 7.24, 36.79), (-73.7, -69.15, 7.24, 9.78), (-73.7, -69.15, 14.05, 30.95),
      (-73.7, -69.15, 35.22, 36.79)], Z3, fmat='Vinyl', cmat='PlasterWhite', group='LoebLobby')
for yc in (17.0, 28.0):
    ptn('X', yc, -73.7, -66.45, Z3, 12.3, [(-68.6, -67.6, Z3, Z3 + 2.2)], mat='PlasterWhite', group='LoebLobby')
box('LoebLobby', 'PlasterWhite', -73.7, -66.45, 7.24, 36.79, 12.3, 12.4)
troffers(-73.2, -67.0, 8.0, 36.0, 12.3, sx=2.4, sy=3.4)
for a in ((-72.6, -66.9, 14.6, 30.4, 2.6, 3.2), (-68.7, -66.8, 7.6, 14.0, 1.9, 3.2),
          (-68.7, -66.8, 31.0, 36.4, 1.9, 2.7)):                                 # 2H10 ceiling
    troffers(*a[:4], Z3 - 0.33, sx=a[4], sy=a[5])
for a in ((-71.6, -68.3, 14.4, 17.4, 1.65, 3.0), (-71.6, -68.3, 27.8, 30.6, 1.65, 2.8),
          (-68.7, -66.8, 7.6, 14.0, 1.9, 2.2), (-68.7, -66.8, 30.95, 36.4, 1.9, 2.2),
          (-71.8, -68.4, 18.2, 26.8, 1.7, 2.9)):                                 # 1H05 ceiling under 2H10
    troffers(*a[:4], Z2 - 0.33, sx=a[4], sy=a[5])
# plaster on the inner face of the west wall and on the faces of the door-bay reveals seen from inside
for y0, y1, z0, z1 in ((7.24, 14.05, Z1, 12.3), (30.95, 36.79, Z1, 12.3), (14.2, 14.8, Z1, Z3 - 0.33),
                       (29.8, 30.8, Z1, Z3 - 0.33), (14.8, 29.8, 4.9, Z3 - 0.33), (17.2, 27.4, 0.05, Z1),
                       (17.2, 27.4, 4.0, 4.9), (20.47, 20.67, Z1, 4.0), (23.93, 24.13, Z1, 4.0)):
    lining('Y', -73.7, 1, y0, y1, z0, z1, 'PlasterWhite', group='LoebLobby')
for yf, sd in ((14.8, -1), (17.2, 1), (27.4, -1), (29.8, 1)):
    lining('X', yf, sd, -73.7, LW_DX, Z1, 4.9, 'PlasterWhite', group='LoebLobby')
for u0, u1 in LW_DOORS:
    lining('Y', LW_DX, 1, u0, u1, 4.0, Z2 - 0.33, 'PlasterWhite', group='LoebLobby')
# well: guards on the rims, plaster sides
for g in ((-73.7, -68.0, 17.54, 17.6), (-71.85, -68.0, 27.4, 27.46), (-68.0, -67.94, 17.6, 19.0),
          (-68.0, -67.94, 26.0, 27.4)):
    guard(*g, z=Z1)
for x0, x1, y0, y1 in ((-73.7, -68.0, 17.6, 17.62), (-73.7, -68.0, 27.38, 27.4), (-68.02, -68.0, 17.6, 27.4)):
    box('LoebLobby', 'PlasterWhite', x0, x1, y0, y1, 0.05, Z1)
# benches (first-pass objects kept and refit)
# r03 (review_r01: 'three crimson-velvet boxes left on the Loeb lobby floor'): the lobby has no benches in the
# evidence, and first-pass objects may not be deleted, so the three are parked inside the solid Fowler stage
# platform (X -70.15..-64.5, z 0..1.1), where they are fully enclosed and never visible.
fit('Loeb_Balcony_Seats_1', -69.6, -69.0, -46.5, -43.0, 0.3, 0.75)
fit('Loeb_Balcony_Seats_2', -69.6, -69.0, -42.0, -38.5, 0.3, 0.75)
fit('Loeb_Balcony_Seats_3', -69.6, -69.0, -37.5, -34.0, 0.3, 0.75)


# ----------------------------------------------------------------------------
# 17. Fowler Hall (stage X -70.15..-64.5, house X -64.2..-43.4, Y -47.91..-33.15; 388 seats, 20 rows, centre aisle)
#     MAP conv_fowler_seating_map; PHOTO pced_fowler_IMG_0953 (black proscenium, pink walls, maroon ceiling)
# ----------------------------------------------------------------------------
FY0, FY1 = -47.91, -33.15
box('Fowler', 'StageWood', -70.15, -64.5, FY0, FY1, 0.0, Z1)
box('Fowler', 'BlackMatte', -69.95, -69.85, -46.0, -35.1, Z1, 7.2)                 # rear stage drape
for y0, y1, z0, z1 in ((FY0, -45.5, 0.0, 8.77), (-35.5, FY1, 0.0, 8.77), (-45.5, -35.5, 6.5, 8.77)):
    box('Fowler', 'BlackMatte', -64.5, -64.2, y0, y1, z0, z1)                     # black proscenium wall
box('Fowler', 'BlackMatte', -70.15, -64.5, FY0, FY1, 8.6, 8.77)
box('Fowler', 'Concrete', -64.2, -63.06, FY0, FY1, 0.0, 0.07)
box('Fowler', 'CarpetRed', -64.2, -63.06, FY0, FY1, 0.07, 0.10)
FROWS = [(-62.6 + 0.92 * k, 0.15 + 0.95 * k / 19) for k in range(20)]              # 20 rows A-U (no I)
for xr, z in FROWS:
    box('Fowler', 'CarpetRed', xr - 0.46, xr + 0.46, FY0, FY1, 0.0, z)
box('Fowler', 'CarpetRed', FROWS[-1][0] + 0.46, -43.4, FY0, FY1, 0.0, Z1)
nf = 0
for k, (xr, z) in enumerate(FROWS):
    per = 9 if k < 6 else 10
    for j in range(per):
        for yy in (-41.41 - j * 0.56, -39.65 + j * 0.56):
            seat_geo(xr + 0.1, yy, z, PI, 'FowlerSeats')
            nf += 1
REP['fowler_seats'] = nf
HOLES_W8 = [(-68.5, -67.0, 1.1, 3.4), (-47.4, -44.4, 1.1, 3.4), (-53.0, -51.8, 6.2, 7.0), (-49.6, -48.4, 6.2, 7.0)]
wall('S', -33.17, -64.2, -43.4, 0.1, 8.6, HOLES_W8, t=0.02, group='Linings', mat='PlasterPink')
wall('S', -33.20, -64.2, -43.4, 0.1, 2.3, HOLES_W8, t=0.03, group='Linings', mat='WoodSlat')
wall('S', FY0, -64.2, -43.4, 0.1, 8.6, t=0.02, group='Linings', mat='PlasterPink')
wall('S', FY0 + 0.02, -64.2, -43.4, 0.1, 2.3, t=0.03, group='Linings', mat='WoodSlat')
wall('W', -43.42, FY0, FY1, 0.1, 8.6, t=0.02, group='Linings', mat='PlasterPink')
box('Fowler', 'CeilingMaroon', -64.2, -43.42, FY0, FY1, 8.6, 8.77)
# large round opal ceiling diffusers (PHOTO pced_fowler_IMG_0953, interior_layout 'maroon ceiling with round
# diffusers'; review_r01 finding: small cans read wrong); 5 x 3 layout and 1.1 m size are estimates
mat_plain('Diffuser', (0.95, 0.95, 0.92), rough=0.5, emit=(1.0, 0.94, 0.84), emit_str=2.5)
for i in range(5):
    for j in range(3):
        cx, cy = -61.0 + i * 4.1, -45.1 + j * 4.6
        cyl('Fowler', 'PlasterWhite', cx, cy, 0.62, 0.62, 8.59, 8.6, seg=32)             # white trim ring
        cyl('Fowler', 'Diffuser', cx, cy, 0.55, 0.55, 8.572, 8.59, seg=32)              # opal diffuser
for yc in (FY0 + 0.6, FY1 - 0.6):                                                   # wall-wash slots
    box('Fowler', 'CoveGlow', -63.6, -44.0, yc - 0.1, yc + 0.1, 8.585, 8.6)
box('Fowler', 'Lamp', -64.15, -64.05, -45.3, -35.7, 6.2, 6.35)                    # proscenium light bar
box('Fowler', 'SteelBlack', -68.2, -67.9, -46.0, -35.1, 8.25, 8.4)                  # stage electric
for k in range(8):
    cyl('Fowler', 'Downlight', -68.05, -45.3 + k * 1.4, 0.1, 0.1, 8.2, 8.25, seg=12)
box('Fowler', 'WoodPanel', -65.9, -65.3, -37.9, -37.3, Z1, Z1 + 1.15)               # lectern
box('Fowler', 'WoodPanel', -66.0, -65.2, -38.0, -37.2, Z1 + 1.15, Z1 + 1.2)
box('Fowler', 'Screen', -69.82, -69.78, -44.0, -37.0, 3.0, 6.9)                     # projection screen

# ----------------------------------------------------------------------------
# 18. West Foyer (X -72.65..-57.5, Y -32.7..6.79): ticket booths, Savage mural over a marble lower wall,
#     stepped ceiling with square downlights (PLAN; PHOTO ea_1350, ea_1352)
# ----------------------------------------------------------------------------
for ya, yb, yh in ((-11.97, -8.3, -8.3), (3.0, 6.79, 3.0)):                         # booths behind the pier windows
    ptn('X', yh, -72.65, -70.2, Z1, 3.6, mat='WoodPanel', group='Foyer')
    ptn('Y', -70.2, ya, yb, Z1, 3.6, [(ya + 0.4, yb - 0.4, 2.1, 3.0)], mat='WoodPanel', group='Foyer')
    box('Foyer', 'Glass', -70.24, -70.16, ya + 0.4, yb - 0.4, 2.1, 3.0)
    box('Foyer', 'Marble', -70.6, -70.1, ya + 0.3, yb - 0.3, 2.05, 2.1)
    box('Foyer', 'PlasterWhite', -72.65, -70.13, ya, yb, 3.6, 3.7)
    box('Foyer', 'LightPanel', -71.8, -71.0, ya + 1.0, yb - 1.0, 3.58, 3.6)
wall('W', -57.53, -27.55, 6.79, Z1, 4.1, [(2.0, 4.0, 1.1, 3.4)], t=0.03, group='Linings', mat='Marble')
box('Foyer', 'Mural', -57.54, -57.5, -26.0, -8.3, 4.2, 8.0)                         # Land Grant mural (17.7 m)
box('Foyer', 'Bronze', -57.56, -57.5, -26.1, -8.2, 4.1, 4.2)
box('Foyer', 'Bronze', -57.56, -57.5, -26.1, -8.2, 8.0, 8.1)
# r03 stepped coffered ceiling (review_r01 interior finding 3; ea_1350, ea_1352): a 1.2 m perimeter soffit and two
# 1.2 m cross beams (underside 8.1) frame three deep coffers, each with a 0.5 m inner step (underside 8.4) below the
# coffer field (8.7, under the 8.8 roof slab); rows of square downlights on the soffits; one hidden area light per
# coffer (estimate: the photographs show a brightly lit hall but not the fittings inside the coffers).
CF_X0, CF_X1, CF_Y0, CF_Y1 = -68.95, -58.7, -31.5, 5.6
CF_C = (CF_Y1 - CF_Y0 - 2.4) / 3.0
CF_YS = [(CF_Y0 + k * (CF_C + 1.2), CF_Y0 + k * (CF_C + 1.2) + CF_C) for k in range(3)]


def add_area_light(name, x, y, z, size, energy):
    """New downward area light parented to the root (hidden from camera rays where the API allows)."""
    ld = bpy.data.lights.new(name, 'AREA')
    try:
        ld.shape = 'RECTANGLE'; ld.size = size[0]; ld.size_y = size[1]
    except Exception as exc:
        REP['notes'].append('area light shape: %s' % exc)
    ld.energy = energy
    ob = bpy.data.objects.new(name, ld)
    COL.objects.link(ob)
    ob.parent = ROOT
    ob.matrix_parent_inverse = Matrix.Identity(4)
    ob.location = (x, y, z)
    try:
        ob.visible_camera = False
    except Exception:
        pass
    REP['created_objects'] += 1


box('Foyer', 'PlasterWhite', -70.15, -57.5, -32.7, 6.79, 8.7, 8.78)                # coffer field
for x0, x1, y0, y1 in ((-70.15, -57.5, -32.7, CF_Y0), (-70.15, -57.5, CF_Y1, 6.79), (-70.15, CF_X0, CF_Y0, CF_Y1),
                       (CF_X1, -57.5, CF_Y0, CF_Y1), (-72.65, -70.15, -11.97, 6.79)):
    box('Foyer', 'PlasterWhite', x0, x1, y0, y1, 8.1, 8.7)                         # perimeter soffit
for k in range(3):
    ya, yb = CF_YS[k]
    if k < 2:
        box('Foyer', 'PlasterWhite', CF_X0, CF_X1, yb, yb + 1.2, 8.1, 8.7)             # cross beam
        for i in range(5):
            xc = CF_X0 + 1.025 + i * 2.05
            box('Foyer', 'Downlight', xc - 0.25, xc + 0.25, yb + 0.35, yb + 0.85, 8.08, 8.1)
    for x0, x1, y0, y1 in ((CF_X0, CF_X1, ya, ya + 0.5), (CF_X0, CF_X1, yb - 0.5, yb),
                           (CF_X0, CF_X0 + 0.5, ya + 0.5, yb - 0.5), (CF_X1 - 0.5, CF_X1, ya + 0.5, yb - 0.5)):
        box('Foyer', 'PlasterWhite', x0, x1, y0, y1, 8.4, 8.7)                      # inner step
    add_area_light('STW2_Foyer_Coffer_Light_%d' % (k + 1), 0.5 * (CF_X0 + CF_X1), 0.5 * (ya + yb), 8.62,
                   (8.0, 9.5), 360.0)   # r04: 650 -> 360 W (review_r03 'blown out')
for i in range(5):                                                                   # soffit downlight rows
    xc = CF_X0 + 1.025 + i * 2.05
    for yc in (-32.1, 6.2):
        box('Foyer', 'Downlight', xc - 0.25, xc + 0.25, yc - 0.25, yc + 0.25, 8.08, 8.1)
for j in range(16):
    yc = CF_Y0 + 0.9 + j * (CF_Y1 - CF_Y0 - 1.8) / 15
    for xc in (-69.55, -58.1) + ((-71.4,) if -11.2 < yc < 6.0 else ()):
        box('Foyer', 'Downlight', xc - 0.25, xc + 0.25, yc - 0.25, yc + 0.25, 8.08, 8.1)
box('Foyer', 'Partition', -71.65, -71.6, -7.74, 2.7, 7.7, 8.1)                     # head above the west bays
box('Foyer', 'Partition', -72.65, -72.6, -11.97, -7.74, 3.1, 8.1)
box('Foyer', 'Partition', -72.65, -72.6, 2.7, 6.79, 3.1, 8.1)
lining('Y', -70.15, 1, -32.7, -11.97, Z1, 8.1, 'PlasterWhite', group='Foyer')        # west wall: plaster, not brick
# West Foyer NORTH wall (W1, Y 6.79; PHOTO ea_1355, conv_loeb_front_seats_2015; answer 14c): full-height vertical
# wood panelling with dark joints, a fluted stainless portal canopy (top ~3.75) round the two glazed door pairs and
# the lit poster pier, dark "LOEB PLAYHOUSE" letters above it, stick-marker wall clock centred at z 5.7 (~2:10)
def ysolid(group, mat, y0, y1, loop):
    """Solid extruded along Y from y0 to y1 (y0 < y1) over an (x, z) loop of either winding."""
    n = len(loop)
    a = sum(loop[i][0] * loop[(i + 1) % n][1] - loop[(i + 1) % n][0] * loop[i][1] for i in range(n))
    pts = list(loop) if a < 0 else list(reversed(loop))
    poly_solid(group, mat, [(x, y0, z) for x, z in pts], [(x, y1, z) for x, z in pts])


for x0, x1, z0 in ((-67.5, -65.45, Z1), (-59.55, -57.53, Z1), (-65.45, -59.55, 3.75)):
    lining('X', 6.79, -1, x0, x1, z0, 7.9, 'WoodPanel', group='Foyer')
for z in (4.7, 5.9, 7.1):                                                        # panel joints
    box('Foyer', 'WoodDark', -67.5, -57.53, 6.765, 6.77, z - 0.01, z + 0.01)
for z in (2.3, 3.5):
    for x0, x1 in ((-67.5, -65.45), (-59.55, -57.53)):
        box('Foyer', 'WoodDark', x0, x1, 6.765, 6.77, z - 0.01, z + 0.01)
for x in (-66.1, -58.9):
    box('Foyer', 'WoodDark', x - 0.01, x + 0.01, 6.765, 6.77, Z1, 7.9)
for x in (-64.9, -63.7, -62.5, -61.3, -60.1):
    box('Foyer', 'WoodDark', x - 0.01, x + 0.01, 6.765, 6.77, 3.75, 7.9)
for x0, x1 in ((-65.45, -65.2), (-59.8, -59.55)):                                # canopy posts
    box('Foyer', 'FrameSilver', x0, x1, 6.29, 6.79, Z1, 3.25)
box('Foyer', 'FrameSilver', -65.45, -59.55, 6.29, 6.79, 3.25, 3.75)              # canopy fascia
for i in range(39):                                                              # flutes
    x = -65.39 + i * 0.15
    box('Foyer', 'SteelBlack', x, x + 0.03, 6.28, 6.29, 3.27, 3.73)
box('Foyer', 'FrameSilver', -63.2, -61.8, 6.69, 6.79, Z1, 3.25)                  # poster pier
box('Foyer', 'PosterLit', -62.95, -62.05, 6.68, 6.69, 1.4, 3.0)                    # r03: dimmer lit poster
FONT = {'L': ((0, 0, 0, 4), (0, 0, 2, 0)),
        'O': ((0, 0, 0, 4), (2, 0, 2, 4), (0, 0, 2, 0), (0, 4, 2, 4)),
        'E': ((0, 0, 0, 4), (0, 0, 2, 0), (0, 2, 1.5, 2), (0, 4, 2, 4)),
        'B': ((0, 0, 0, 4), (0, 0, 1.6, 0), (0, 2, 1.6, 2), (0, 4, 1.6, 4), (2, 0.3, 2, 1.7), (2, 2.3, 2, 3.7)),
        'P': ((0, 0, 0, 4), (0, 4, 2, 4), (0, 2, 2, 2), (2, 2, 2, 4)),
        'A': ((0, 0, 0, 4), (2, 0, 2, 4), (0, 4, 2, 4), (0, 2, 2, 2)),
        'Y': ((1, 0, 1, 2), (0, 2, 2, 2), (0, 2, 0, 4), (2, 2, 2, 4)),
        'H': ((0, 0, 0, 4), (2, 0, 2, 4), (0, 2, 2, 2)),
        'U': ((0, 0, 0, 4), (2, 0, 2, 4), (0, 0, 2, 0)),
        'S': ((0, 4, 2, 4), (0, 2, 0, 4), (0, 2, 2, 2), (2, 0, 2, 2), (0, 0, 2, 0))}


def sign_text(txt, xc, zb, y0, y1, g=0.06, s=0.04, p=0.24, mat='BlackMatte', group='Foyer'):
    """Block letters on a south-facing wall, read from the south (left to right = +X)."""
    xs = xc - ((len(txt) - 1) * p + 2 * g + s) / 2
    for i, ch in enumerate(txt):
        for a, b, c, d in FONT.get(ch, ()):
            box(group, mat, xs + i * p + a * g, xs + i * p + c * g + s, y0, y1, zb + b * g, zb + d * g + s)


sign_text('LOEB PLAYHOUSE', -62.5, 3.85, 6.75, 6.77)
CLK = (-62.5, 5.7)


def clk_stick(a_deg, r0, r1, w):
    a = math.radians(a_deg)
    dx, dz = math.sin(a), math.cos(a)
    px, pz = dz * w / 2, -dx * w / 2
    cx, cz = CLK
    return [(cx + dx * r0 + px, cz + dz * r0 + pz), (cx + dx * r1 + px, cz + dz * r1 + pz),
            (cx + dx * r1 - px, cz + dz * r1 - pz), (cx + dx * r0 - px, cz + dz * r0 - pz)]


ysolid('Foyer', 'PlasterWhite', 6.74, 6.77, [(CLK[0] + 0.15 * math.cos(math.pi * i / 12),
                                              CLK[1] + 0.15 * math.sin(math.pi * i / 12)) for i in range(24)])
for k in range(12):
    ysolid('Foyer', 'FrameSilver', 6.745, 6.77, clk_stick(30 * k, 0.42, 0.6, 0.08 if k % 3 == 0 else 0.05))
ysolid('Foyer', 'SteelBlack', 6.725, 6.74, clk_stick(65, -0.06, 0.3, 0.04))      # hour hand
ysolid('Foyer', 'BlackMatte', 6.715, 6.725, clk_stick(60, -0.08, 0.5, 0.025))    # minute hand

# ----------------------------------------------------------------------------
# 19. Main E-W corridor (X -57.05..59.95, Y -32.7..-28.0): terrazzo, marble wainscot, acoustic ceiling, troffers
# ----------------------------------------------------------------------------
fit('STEW_Concourse_Floor', -57.05, 59.95, -32.7, -28.0, Z1 - 0.03, Z1)
fit('STEW_Concourse_Ceiling', -57.05, 59.95, -32.7, -28.0, 3.80, 3.85)
wall('S', -28.03, -57.05, -42.95, Z1, 2.3, [(-52.0, -50.4, 1.1, 3.4)], t=0.03, group='Linings', mat='Marble')
wall('S', -28.03, -42.95, 59.95, Z1, 2.3, OPS_W6, t=0.03, group='Linings', mat='Marble')
wall('S', -32.70, -57.05, -43.4, Z1, 2.3, [(-47.4, -44.4, 1.1, 3.4)], t=0.03, group='Linings', mat='Marble')
wall('S', -32.70, -42.95, 59.95, Z1, 2.3, OPS_S, t=0.03, group='Linings', mat='Marble')
troffers(-57.0, 59.9, -31.6, -29.1, 3.80, sx=3.0, sy=2.5)
for i, ob in enumerate(fam('STEW_Lantern_')):
    place_light(ob.name, (-20.0, 10.0, 45.0)[i % 3], -30.35, 3.6, energy=80.0)   # first pass 1600 W: far too hot
fit('STEW_Directional_Sign_Bar', -50.0, -44.0, -28.21, -28.03, 2.85, 3.45)
fit('STEW_Directional_Sign_Face', -49.9, -44.1, -28.24, -28.21, 2.9, 3.4)
fit('Ringel_Title_Board', -42.6, -39.0, -28.10, -28.03, 2.5, 3.4)
fit('Ringel_Title_Gold', -42.4, -39.2, -28.13, -28.10, 2.6, 3.3)

# ----------------------------------------------------------------------------
# 20. HSSE Library (X -57.05..4.0, Y -27.55..6.79): rotunda, reading room west, stacks east (PLAN; PHOTO ea_1340)
# ----------------------------------------------------------------------------
fit('HSSE_Floor_Parquet', -57.05, 4.0, -27.55, 6.79, Z1 - 0.03, Z1)
fit('HSSE_Ceiling', -57.05, 4.0, -27.55, 6.79, 4.5, 4.6)
box('Slabs', 'Acoustic', 4.0, 11.9, -27.55, 6.79, 4.5, 4.53)                       # offices ceiling
fit('HSSE_Interior_Wall_West', -57.05, -56.87, -27.55, 1.8, Z1, 4.5)               # wood panelling
fit('HSSE_Interior_Wall_South', -57.05, -2.2, 6.59, 6.79, Z1, 4.5)
fit('HSSE_Rug_West', -56.6, -55.0, 1.9, 4.1, Z1, Z1 + 0.012)                       # entrance mat at the foyer door
T_FURN = Matrix.Translation((-10.0, 0.0, 0.65))
for pre in ('HSSE_Table_', 'HSSE_Chair_', 'HSSE_Lamp_', 'HSSE_Laptop_', 'HSSE_Leg_', 'HSSE_OpenBook_'):
    for ob in fam(pre):
        rigid(ob, T_FURN)
T_STACK = Matrix.Translation((-9.13, 0.0, 0.6))
for pre in ('HSSE_BookStack_', 'HSSE_Books_', 'HSSE_Stack_'):
    for ob in fam(pre):
        rigid(ob, T_STACK)
for ob in fam('HSSE_Wall_Sconce_'):
    rigid(ob, Matrix.Translation((-10.0, -4.32, 0.4)))
place_light('HSSE_Main_Light', -27.4, -10.5, 4.2, energy=300.0)                    # first pass 4000 W
RCX, RCY = -27.4, -10.5                                                             # rotunda
for i in range(4):                                                                  # 4 radial piers (PLAN)
    a = PI / 4 + PI / 2 * i
    obox('HSSE', 'PlasterCream', RCX + 5.0 * math.cos(a), RCY + 5.0 * math.sin(a), Z1, 4.5, 0.6, 0.25, a)
ring('HSSE', 'PlasterCream', RCX, RCY, 5.5, 5.5, 0.8, 4.2, 4.5, seg=40)
cyl('HSSE', 'LightPanel', RCX, RCY, 4.2, 4.2, 4.48, 4.5, seg=40)
ring('HSSE', 'WoodPanel', RCX, RCY, 2.0, 2.0, 0.6, Z1, 2.15, seg=32, gaps=((250, 290),))
ring('HSSE', 'TableTop', RCX, RCY, 2.05, 2.05, 0.7, 2.15, 2.2, seg=32, gaps=((250, 290),))
cyl('HSSE', 'StoneHerring', RCX, RCY, 5.1, 5.1, Z1 + 0.003, Z1 + 0.013, seg=40)
# modern finishes (PHOTO libblog_hsse_asc_sheet): grey / taupe carpet tile over the old parquet, 2x4 troffers in
# the acoustic ceiling, cream walls with teal and wood accents; canted iDesk inside the west (foyer) door (PLAN)
mat_noise('CarpetTaupe', (0.36, 0.33, 0.30), (0.27, 0.25, 0.23), scale=35.0, rough=0.95)
mat_plain('Teal', (0.04, 0.27, 0.28), rough=0.6)
box('HSSE', 'CarpetTaupe', -57.05, 4.0, -27.55, 6.79, Z1 - 0.004, Z1 + 0.003)
for i in range(17):
    for j in range(11):
        cx, cy = -55.3 + 3.55 * i, -25.9 + 3.05 * j
        if math.hypot(cx - RCX, cy - RCY) > 6.2 and not (-44.2 < cx < -29.0 and cy < -17.9):
            box('Lights', 'LightPanel', cx - 0.6, cx + 0.6, cy - 0.3, cy + 0.3, 4.48, 4.5)
for u0, u1 in ((-57.05, -52.0), (-50.4, -43.7), (-29.5, -24.0), (-22.0, -6.0), (-4.0, 3.92)):
    lining('X', -27.55, 1, u0, u1, Z1, 4.48, 'PlasterCream', group='HSSE')         # south wall, cream
for y0, y1 in ((-24.0, -19.0), (-6.0, -1.5)):
    lining('Y', 3.925, -1, y0, y1, Z1 + 0.9, 3.6, 'Teal', t=0.03, group='HSSE')     # teal accent panels
for x0 in (-50.0, -40.0, -30.0):
    lining('X', 6.59, -1, x0, x0 + 4.0, Z1 + 0.9, 3.6, 'Teal', t=0.03, group='HSSE')
obox('HSSE', 'WoodPanel', -53.4, -1.2, Z1, Z1 + 1.05, 0.45, 2.4, PI / 6)            # canted iDesk
obox('HSSE', 'TableTop', -53.4, -1.2, Z1 + 1.05, Z1 + 1.09, 0.5, 2.45, PI / 6)
obox('HSSE', 'Teal', -53.4 - 0.47 * math.cos(PI / 6), -1.2 - 0.47 * math.sin(PI / 6), Z1 + 0.1, Z1 + 0.95,
     0.02, 2.3, PI / 6)
# r04 (review_r03 'HSSE study rooms orthogonal'; PLAN pmu_plan_first rooms 108.19 / 108.20 / 108.22): the study-carrel
# rooms are canted polygons - two sit on the Ringel diamond's upper edges (flat north wall, 45-degree outer cants),
# one five-sided room hangs off the north wall above the rotunda. Glazed partitions (plaster dado, clear band,
# plaster head) with double-sided carrel desks set parallel to the canted walls. Room lines +-0.5 m (E).


def cant_wall(pts, door=None):
    """Glazed study-room partition along an open polyline; door=(segment index, u0, u1) leaves a 0.95 m opening."""
    segs = []
    for k, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        if door is not None and door[0] == k:
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            p = lambda u: (a[0] + (b[0] - a[0]) * u / L, a[1] + (b[1] - a[1]) * u / L)
            segs += [[a, p(door[1])], [p(door[2]), b]]
            strip('HSSE', 'PlasterCream', [p(door[1]), p(door[2])], Z1 + 2.2, 4.47, t=0.12)
            strip('HSSE', 'Door', [p(door[1] - 0.05), p(door[1])], Z1, Z1 + 2.2, t=0.14)
            strip('HSSE', 'Door', [p(door[2]), p(door[2] + 0.05)], Z1, Z1 + 2.2, t=0.14)
        else:
            segs.append([a, b])
    for sg in segs:
        strip('HSSE', 'PlasterCream', sg, Z1, Z1 + 0.95, t=0.12)
        strip('HSSE', 'Glass', sg, Z1 + 0.95, Z1 + 2.45, t=0.03)
        strip('HSSE', 'FrameSilver', sg, Z1 + 0.95, Z1 + 1.0, t=0.13)
        strip('HSSE', 'FrameSilver', sg, Z1 + 2.45, Z1 + 2.52, t=0.13)
        strip('HSSE', 'PlasterCream', sg, Z1 + 2.52, 4.47, t=0.12)


def carrel(cx, cy, ang, hl=1.8):
    """Double-sided study carrel: worktop, centre modesty panel, teal privacy screen with cross dividers."""
    obox('HSSE', 'TableTop', cx, cy, Z1 + 0.72, Z1 + 0.75, hl, 0.38, ang)
    obox('HSSE', 'WoodPanel', cx, cy, Z1, Z1 + 0.72, hl - 0.05, 0.03, ang)
    obox('HSSE', 'Teal', cx, cy, Z1 + 0.75, Z1 + 1.25, hl, 0.02, ang)
    for k in range(-1, 2):
        u = k * hl * 0.66
        obox('HSSE', 'Teal', cx + u * math.cos(ang), cy + u * math.sin(ang), Z1 + 0.75, Z1 + 1.15, 0.015, 0.36, ang)
    for k in (-1, 1):
        u = k * hl * 0.66
        obox('HSSE', 'WoodPanel', cx + u * math.cos(ang), cy + u * math.sin(ang), Z1, Z1 + 0.72, 0.02, 0.36, ang)


RA = math.atan2(4.575, 7.1)                       # Ringel NW edge direction (W vertex -> N vertex)
for sx in (1, -1):                                # 108.20 (west, sx=1) and 108.22 (east, mirrored about X -36.6)
    mx = lambda x: x if sx == 1 else -73.2 - x
    poly = [(mx(-36.6), -18.4), (mx(-36.6), -16.6), (mx(-41.2), -16.6), (mx(-43.7), -19.1), (mx(-43.7), -22.975)]
    if sx == -1:
        poly = poly[1:]                           # the shared X -36.6 wall is built once
    cant_wall(poly, door=(1 if sx == 1 else 0, 2.0, 2.95))
    u0 = (-43.7 + 4.22 * math.cos(RA) - 1.3 * math.sin(RA), -22.975 + 4.22 * math.sin(RA) + 1.3 * math.cos(RA))
    carrel(mx(u0[0]), u0[1], RA if sx == 1 else PI - RA)
# 108.19: five-sided carrel room on the north wall above the rotunda
cant_wall([(-30.15, 6.56), (-32.45, 3.4), (-26.75, 3.4), (-29.05, 6.56)], door=(1, 2.4, 3.35))
for cy in (4.6,):
    carrel(-29.6, cy, 0.0, hl=1.2)

# Ringel Gallery: diamond off the corridor (S vertex at the corridor door X -36.6), first-pass gallery objects
RG = [(-36.6, -27.55), (-29.5, -22.975), (-36.6, -18.4), (-43.7, -22.975)]


def fit_rot(name, cx, cy, z0, z1, L, T, ang):
    """Fit a first-pass box to an L x T footprint centred at the origin, then rotate by ang and move to (cx, cy)."""
    fit(name, -L / 2, L / 2, -T / 2, T / 2, z0, z1)
    ob = bpy.data.objects.get(name)
    if ob is not None:
        ob.matrix_world = Matrix.Translation((cx, cy, 0.0)) @ Matrix.Rotation(ang, 4, 'Z') @ ob.matrix_world


RW = []
for i in range(4):
    (xa, ya), (xb, yb) = RG[i], RG[(i + 1) % 4]
    L = math.hypot(xb - xa, yb - ya)
    ang = math.atan2(yb - ya, xb - xa)
    gap0 = 2.2 if i == 0 else 0.0          # entrance gap at the S vertex
    gap1 = 2.2 if i == 3 else 0.0
    l0, l1 = gap0, L - gap1
    m = 0.5 * (l0 + l1)
    obox('Ringel', 'PlasterWhite', xa + m * math.cos(ang), ya + m * math.sin(ang), Z1, 4.5, 0.5 * (l1 - l0), 0.08, ang)
    RW.append((xa, ya, L, ang))
fit_rot('Ringel_Wall_South', *[(RW[0][0] + 5.0 * math.cos(RW[0][3])), (RW[0][1] + 5.0 * math.sin(RW[0][3]))],
        Z1, 1.25, 2.2, 0.06, RW[0][3])                                               # plinth bench on the SE wall
pts = []
for (xa, ya, L, ang), dl in ((RW[1], 0.35), (RW[2], 0.35), (RW[1], 0.65), (RW[2], 0.65), (RW[0], 0.6), (RW[3], 0.4)):
    nx_, ny_ = -math.sin(ang), math.cos(ang)            # inward normal (walls run CCW)
    pts.append((xa + dl * L * math.cos(ang) + 0.11 * nx_, ya + dl * L * math.sin(ang) + 0.11 * ny_, ang))
for k, (nm, (px, py, ang)) in enumerate(zip(('S1', 'S2', 'S3', 'N1', 'N2', 'N3'), pts)):
    fit_rot('Ringel_Painting_' + nm, px, py, 1.6, 3.2, 2.4, 0.04, ang)
    fit_rot('Ringel_Painting_%s_Light' % nm, px - 0.12 * math.sin(ang), py + 0.12 * math.cos(ang), 3.45, 3.53,
            1.2, 0.18, ang)
# review_r01: the gallery is one open white room (ringel_gallery_pyp6), so the two first-pass stub walls (which
# may not be deleted) become one low white bench in the centre; the second is nested inside the first
fit('Ringel_Wall_North', -38.1, -35.1, -23.2, -22.75, Z1, Z1 + 0.45)
fit('Ringel_Wall_East', -38.0, -35.2, -23.12, -22.83, Z1, Z1 + 0.40)
for _nm in ('Ringel_Wall_North', 'Ringel_Wall_East'):
    _ob = bpy.data.objects.get(_nm)
    if _ob is not None and _ob.type == 'MESH':
        _ob.data = _ob.data.copy()
        _ob.data.materials.clear()
        _ob.data.materials.append(MATS['PlasterWhite'])
fit('Ringel_Floor_Terrazzo', -40.15, -33.05, -25.26, -20.69, Z1, Z1 + 0.01)
fit('Ringel_Ceiling', -40.15, -33.05, -25.26, -20.69, 4.40, 4.45)
mat_brick('OakStrip', (0.66, 0.50, 0.33), (0.47, 0.34, 0.21), bw=1.2, rh=0.075, ms=0.003, var=0.10, rough=0.4,
          along='floor', bump=False)
prism('Ringel', 'OakStrip', RG, Z1 + 0.004, Z1 + 0.016)       # narrow-strip oak floor (PHOTO ringel_gallery_pyp6)
for i, (px, py) in enumerate(((-39.6, -22.9), (-33.6, -22.9), (-36.6, -19.9), (-38.6, -25.3))):
    ped = bpy.data.objects.get('Ringel_Pedestal_%d' % (i + 1))
    if ped is None:
        continue
    lo, hi = wbb(ped)
    M = Matrix.Translation((px - (lo[0] + hi[0]) / 2, py - (lo[1] + hi[1]) / 2, Z1 - lo[2]))
    rigid(ped, M)
    sc = bpy.data.objects.get('Ringel_Sculpture_%d' % (i + 1))
    if sc is not None:
        rigid(sc, M)
for i, (px, py) in enumerate(((-39.0, -22.97), (-34.2, -22.97), (-36.6, -20.5), (-36.6, -25.4))):
    place_light('Ringel_Light_%d' % (i + 1), px, py, 4.2, energy=40.0)


# ----------------------------------------------------------------------------
# 21. South rooms, first floor: Admissions visitor lounge, Team Store, south entrance lobby
#     (PHOTO wa_admissions_desk, wa_admissions_lounge, pmu_admissions_01; store and lobby fit-out estimated)
# ----------------------------------------------------------------------------
mat_noise('Foliage', (0.10, 0.24, 0.07), (0.04, 0.13, 0.03), scale=9.0, rough=0.8)


def sofa(cx, cy, face, l=2.0, d=0.9, z=Z1, group='Furniture', mat='Sofa'):
    """Sofa / armchair facing `face` ('N', 'S', 'E', 'W'): plinth, seat, back on the far side, two arms."""
    hx, hy = (l / 2, d / 2) if face in 'NS' else (d / 2, l / 2)
    x0, x1, y0, y1 = cx - hx, cx + hx, cy - hy, cy + hy
    box(group, 'SteelBlack', x0 + 0.05, x1 - 0.05, y0 + 0.05, y1 - 0.05, z, z + 0.10)
    box(group, mat, x0, x1, y0, y1, z + 0.10, z + 0.45)
    bx = {'N': (x0, x1, y0, y0 + 0.22), 'S': (x0, x1, y1 - 0.22, y1),
          'E': (x0, x0 + 0.22, y0, y1), 'W': (x1 - 0.22, x1, y0, y1)}[face]
    box(group, mat, bx[0], bx[1], bx[2], bx[3], z + 0.45, z + 0.88)
    if face in 'NS':
        box(group, mat, x0, x0 + 0.18, y0, y1, z + 0.45, z + 0.65)
        box(group, mat, x1 - 0.18, x1, y0, y1, z + 0.45, z + 0.65)
    else:
        box(group, mat, x0, x1, y0, y0 + 0.18, z + 0.45, z + 0.65)
        box(group, mat, x0, x1, y1 - 0.18, y1, z + 0.45, z + 0.65)


def column(cx, cy, z0, z1, w=0.62, group='Columns', base='BlackMatte', graphic=False):
    """Square column. Default: stone-clad shaft on a low dark base. graphic=True is the r04 Admissions type
    (PHOTO wa_admissions_desk, wa_admissions_lounge): tall red-brown marble base, white shaft wrapped on all four
    faces in black-and-white campus photo panels, black name band near the top (band height E)."""
    h = w / 2
    if not graphic:
        box(group, base, cx - h - 0.03, cx + h + 0.03, cy - h - 0.03, cy + h + 0.03, z0, z0 + 0.12)
        box(group, 'Marble', cx - h, cx + h, cy - h, cy + h, z0 + 0.12, z1)
        return
    box(group, base, cx - h - 0.02, cx + h + 0.02, cy - h - 0.02, cy + h + 0.02, z0, z0 + 0.30)
    box(group, 'PlasterWhite', cx - h, cx + h, cy - h, cy + h, z0 + 0.30, z1)
    za, zb, i = z0 + 0.40, z1 - 0.12, h - 0.06
    for s in (-1, 1):
        y0, y1 = sorted((cy + s * h, cy + s * (h + 0.012)))
        box(group, 'PhotoMuralBW', cx - i, cx + i, y0, y1, za, zb)
        x0, x1 = sorted((cx + s * h, cx + s * (h + 0.012)))
        box(group, 'PhotoMuralBW', x0, x1, cy - i, cy + i, za, zb)
    box(group, 'BlackMatte', cx - h - 0.025, cx + h + 0.025, cy - h - 0.025, cy + h + 0.025, z0 + 2.55, z0 + 2.75)


def _gaps(a, b, cuts):
    """Pieces of [a, b] left after removing the (c0, c1) intervals in cuts."""
    out, cur = [], a
    for c0, c1 in sorted(cuts):
        if c1 <= cur or c0 >= b:
            continue
        if c0 > cur:
            out.append((cur, c0))
        cur = max(cur, c1)
    if cur < b:
        out.append((cur, b))
    return out


def glass_front(ax, f, u0, u1, doors=(), extra=(), group='Admissions', head=None, band=None):
    """Huddle-room glass front (PHOTO wa_admissions_lounge, wa_admissions_desk): clear glass with a frosted band,
    slim silver posts (<= 1.25 m apart and at the door jambs), sill, head rail and a wood-slat transom up to the
    ceiling; doors are glass leaves with a black pull bar. ax 'X': front along X at y = f; 'Y': along Y at x = f."""
    head = Z1 + 2.75 if head is None else head
    band = (Z1 + 1.05, Z1 + 1.55) if band is None else band

    def bx(mat, a0, a1, d0, d1, z0, z1):
        if ax == 'X':
            box(group, mat, a0, a1, f + d0, f + d1, z0, z1)
        else:
            box(group, mat, f + d0, f + d1, a0, a1, z0, z1)
    bx('Glass', u0, u1, -0.008, 0.008, Z1 + 0.04, head)
    panes = _gaps(u0, u1, doors)
    posts = {round(u0, 3), round(u1, 3)} | {round(v, 3) for d in doors for v in d}
    for a0, a1 in panes:
        bx('FrostFilm', a0, a1, -0.011, 0.011, band[0], band[1])
        bx('FrameSilver', a0, a1, -0.04, 0.04, Z1, Z1 + 0.04)
        n = max(0, math.ceil((a1 - a0) / 1.25 - 1e-6) - 1)
        posts |= {round(a0 + (a1 - a0) * k / (n + 1), 3) for k in range(1, n + 1)}
    for p in sorted(posts):
        bx('FrameSilver', p - 0.025, p + 0.025, -0.04, 0.04, Z1, head)
    for p in extra:
        bx('FrameSilver', p - 0.065, p + 0.065, -0.04, 0.04, Z1, head)
    bx('FrameSilver', u0, u1, -0.045, 0.045, head, head + 0.05)
    bx('WoodSlat', u0, u1, -0.05, 0.05, head + 0.05, Z_C1)
    for d0, d1 in doors:
        bx('SteelBlack', d1 - 0.12, d1 - 0.09, -0.06, 0.06, Z1 + 0.85, Z1 + 1.95)


def office_wall(ax, f, u0, u1, doors=(), t=0.12, group='Admissions'):
    """Office partition, white plaster to the ceiling, with closed maple door leaves and black lever handles."""
    ptn(ax, f, u0, u1, Z1, Z_C1, [(d0, d1, Z1, Z1 + 2.15) for d0, d1 in doors], t=t, mat='PlasterWhite', group=group)
    for d0, d1 in doors:
        if ax == 'X':
            box(group, 'Maple', d0 + 0.02, d1 - 0.02, f - 0.02, f + 0.02, Z1, Z1 + 2.13)
            box(group, 'SteelBlack', d1 - 0.16, d1 - 0.10, f - 0.05, f + 0.05, Z1 + 0.98, Z1 + 1.02)
        else:
            box(group, 'Maple', f - 0.02, f + 0.02, d0 + 0.02, d1 - 0.02, Z1, Z1 + 2.13)
            box(group, 'SteelBlack', f - 0.05, f + 0.05, d1 - 0.16, d1 - 0.10, Z1 + 0.98, Z1 + 1.02)


_LS = {'N': (1, 1), 'S': (-1, -1), 'E': (1, -1), 'W': (-1, 1)}


def _lbox(group, mat, cx, cy, face, u0, u1, v0, v1, z0, z1):
    """Box in furniture-local coordinates: u across, v toward the front (the compass direction `face`)."""
    sx, sy = _LS[face]
    if face in 'NS':
        xa, xb, ya, yb = cx + sx * u0, cx + sx * u1, cy + sy * v0, cy + sy * v1
    else:
        xa, xb, ya, yb = cx + sx * v0, cx + sx * v1, cy + sy * u0, cy + sy * u1
    box(group, mat, min(xa, xb), max(xa, xb), min(ya, yb), max(ya, yb), z0, z1)


def swivel(cx, cy, face, group='Admissions'):
    """Orange swivel tub chair (PHOTO wa_admissions_lounge): disc base, stem, round seat, wrap-around shell back."""
    a = {'E': 0.0, 'N': 90.0, 'W': 180.0, 'S': 270.0}[face]
    g0, g1 = a - 75.0, a + 75.0
    gaps = [(g0 + 360.0, 360.0), (0.0, g1)] if g0 < 0 else [(g0, g1)]
    cyl(group, 'SteelBlack', cx, cy, 0.30, 0.30, Z1, Z1 + 0.03, seg=20)
    cyl(group, 'SteelBlack', cx, cy, 0.035, 0.035, Z1 + 0.03, Z1 + 0.36, seg=8)
    cyl(group, 'ChairOrange', cx, cy, 0.40, 0.40, Z1 + 0.36, Z1 + 0.50, seg=24)
    ring(group, 'ChairOrange', cx, cy, 0.42, 0.42, 0.09, Z1 + 0.50, Z1 + 0.98, seg=24, gaps=gaps)


def armchair(cx, cy, face, w=0.74, d=0.76, group='Admissions'):
    """Wood-framed lounge armchair with terracotta seat and back cushions (PHOTO wa_admissions_lounge)."""
    hw, hd = w / 2, d / 2
    for su in (-1, 1):
        ua, ub = sorted((su * (hw - 0.05), su * hw))
        for v0, v1 in ((-hd, -hd + 0.05), (hd - 0.05, hd)):
            _lbox(group, 'WoodPanel', cx, cy, face, ua, ub, v0, v1, Z1, Z1 + 0.58)
        _lbox(group, 'WoodPanel', cx, cy, face, ua, ub, -hd, hd, Z1 + 0.58, Z1 + 0.62)       # arm rail
        _lbox(group, 'WoodPanel', cx, cy, face, ua, ub, -hd, -hd + 0.05, Z1 + 0.62, Z1 + 0.88)  # back post
    _lbox(group, 'WoodPanel', cx, cy, face, -hw, hw, -hd, hd, Z1 + 0.28, Z1 + 0.34)          # seat frame
    _lbox(group, 'WoodPanel', cx, cy, face, -hw, hw, -hd, -hd + 0.04, Z1 + 0.82, Z1 + 0.88)  # back top rail
    _lbox(group, 'CushionTerra', cx, cy, face, -hw + 0.06, hw - 0.06, -hd + 0.10, hd - 0.02, Z1 + 0.34, Z1 + 0.46)
    _lbox(group, 'CushionTerra', cx, cy, face, -hw + 0.06, hw - 0.06, -hd + 0.03, -hd + 0.16, Z1 + 0.46, Z1 + 0.82)


def round_table(cx, cy, r=0.42, h=0.52, group='Admissions'):
    cyl(group, 'SteelBlack', cx, cy, 0.22, 0.22, Z1, Z1 + 0.02, seg=16)
    cyl(group, 'SteelBlack', cx, cy, 0.04, 0.04, Z1 + 0.02, Z1 + h - 0.03, seg=8)
    cyl(group, 'Maple', cx, cy, r, r, Z1 + h - 0.03, Z1 + h, seg=24)


def task_chair(cx, cy, face, group='Admissions'):
    cyl(group, 'SteelBlack', cx, cy, 0.28, 0.28, Z1 + 0.02, Z1 + 0.05, seg=10)
    cyl(group, 'SteelBlack', cx, cy, 0.03, 0.03, Z1 + 0.05, Z1 + 0.45, seg=8)
    _lbox(group, 'BlackMatte', cx, cy, face, -0.24, 0.24, -0.23, 0.23, Z1 + 0.45, Z1 + 0.52)
    _lbox(group, 'BlackMatte', cx, cy, face, -0.22, 0.22, -0.27, -0.22, Z1 + 0.58, Z1 + 1.00)


def bar_stool(cx, cy, group='Admissions'):
    cyl(group, 'SteelBlack', cx, cy, 0.20, 0.20, Z1, Z1 + 0.02, seg=16)
    cyl(group, 'SteelBlack', cx, cy, 0.025, 0.025, Z1 + 0.02, Z1 + 0.72, seg=8)
    ring(group, 'SteelBlack', cx, cy, 0.17, 0.17, 0.015, Z1 + 0.28, Z1 + 0.30, seg=16)
    cyl(group, 'Maple', cx, cy, 0.19, 0.19, Z1 + 0.72, Z1 + 0.76, seg=16)


Z_C1 = 4.49                                     # first-floor ceiling underside (slab +5.2, drop 0.38)
# r04 Admissions visitor centre / 120 Collaboration Area (PLAN oep Admissions crop calibrated on the column grid:
# X = -28.5 + 0.0289 (px - 15), Y = -33.15 - 0.0289 (py - 45), positions +-0.3 m; PHOTO wa_admissions_desk,
# wa_admissions_lounge, pmu_admissions_01). Furniture counts, heights and the mural position are estimates (E).
# Floor: speckled cream terrazzo (floor1 above) with dark-green and red-brown line inlays (PHOTO; layout E)
for yy, m, xa in ((-34.1, 'InlayRed', -24.45), (-34.4, 'InlayGreen', -24.45), (-41.55, 'InlayGreen', -28.4),
                  (-41.85, 'InlayRed', -28.4)):
    box('Admissions', m, xa, -3.85, yy - 0.04, yy + 0.04, Z1, Z1 + 0.004)
for xx in (-21.85, -15.2, -8.55):
    box('Admissions', 'InlayRed', xx - 0.04, xx + 0.04, -41.51, -34.44, Z1, Z1 + 0.004)
# columns: free row at Y -39.6 and engaged row on the corridor wall (PLAN); photo-wrapped in the open area,
# plain plaster where they stand inside the office suite
for xx in (-21.85, -15.2, -8.55):
    for yy in (-39.6, -33.525):
        column(xx, yy, Z1, Z_C1, w=0.75, group='Admissions', base='MarbleRed', graphic=True)
for xx, yy in ((-1.9, -39.6), (4.75, -39.6), (-1.9, -33.525)):
    box('Admissions', 'PlasterWhite', xx - 0.375, xx + 0.375, yy - 0.375, yy + 0.375, Z1, Z_C1)
# 120C.1 Student Success Welcome Desk (PLAN zone X -14.34..-9.34, Y -39.07..-34.88; PHOTO wa_admissions_desk):
# maple counter with a white top facing the corridor opening, black front panel with gold diagonal stripes,
# P plate, monitors on the staff side, dropped wood-slat canopy with linear lights and pendants (sizes E)
box('Admissions', 'Maple', -13.9, -9.8, -36.9, -36.2, Z1, Z1 + 1.05)
box('Admissions', 'DeskWhite', -14.0, -9.7, -37.0, -36.1, Z1 + 1.05, Z1 + 1.09)
box('Admissions', 'Maple', -13.9, -13.2, -38.4, -36.9, Z1, Z1 + 0.76)                 # west return (staff)
box('Admissions', 'DeskWhite', -14.0, -13.1, -38.5, -36.9, Z1 + 0.76, Z1 + 0.79)
box('Admissions', 'BlackMatte', -11.9, -9.9, -36.2, -36.185, Z1 + 0.10, Z1 + 0.98)    # front panel (north face)
for k in range(4):
    x0 = -11.75 + 0.42 * k
    ysolid('Admissions', 'GoldWall', -36.185, -36.177,
           [(x0, Z1 + 0.15), (x0 + 0.11, Z1 + 0.15), (x0 + 0.41, Z1 + 0.93), (x0 + 0.30, Z1 + 0.93)])
box('Admissions', 'BlackMatte', -13.35, -12.55, -36.2, -36.185, Z1 + 0.30, Z1 + 0.90)  # P plate
for a0, a1, b0, b1 in ((-12.75, -12.65, 0.40, 0.80), (-13.10, -12.65, 0.72, 0.80), (-13.10, -13.02, 0.58, 0.80),
                       (-13.10, -12.65, 0.58, 0.65)):                               # P read from the north (stem east)
    box('Admissions', 'GoldWall', a0, a1, -36.185, -36.177, Z1 + b0, Z1 + b1)
for xx in (-13.2, -11.85, -10.5):
    box('Admissions', 'Screen', xx - 0.28, xx + 0.28, -36.78, -36.75, Z1 + 1.12, Z1 + 1.45)
    box('Admissions', 'SteelBlack', xx - 0.025, xx + 0.025, -36.75, -36.72, Z1 + 1.09, Z1 + 1.20)
    box('Admissions', 'SteelBlack', xx - 0.12, xx + 0.12, -36.80, -36.66, Z1 + 1.09, Z1 + 1.10)
CX0, CX1, CY0, CY1 = -14.34, -9.34, -39.07, -34.88
for a0, a1, b0, b1 in ((CX0, CX1, CY1 - 0.12, CY1), (CX0, CX1, CY0, CY0 + 0.12), (CX0, CX0 + 0.12, CY0, CY1),
                       (CX1 - 0.12, CX1, CY0, CY1)):
    box('Admissions', 'PlasterWhite', a0, a1, b0, b1, Z1 + 2.75, Z_C1)                # canopy fascias
for k in range(26):
    yy = CY1 - 0.20 - 0.15 * k
    box('Admissions', 'WoodSlat', CX0 + 0.12, CX1 - 0.12, yy - 0.025, yy + 0.025, Z1 + 2.80, Z1 + 2.92)
for k in (4, 12, 20):
    yy = CY1 - 0.275 - 0.15 * k
    box('Lights', 'LightPanel', CX0 + 0.30, CX1 - 0.30, yy - 0.02, yy + 0.02, Z1 + 2.90, Z1 + 2.92)
box('Admissions', 'BlackMatte', CX0 + 0.12, CX1 - 0.12, CY0 + 0.12, CY1 - 0.12, Z1 + 3.00, Z1 + 3.02)
for k in range(5):
    xx = -13.5 + 0.85 * k
    cyl('Admissions', 'SteelBlack', xx, -36.55, 0.006, 0.006, Z1 + 2.25, Z1 + 2.80, seg=6)
    cyl('Lights', 'Lamp', xx, -36.55, 0.07, 0.07, Z1 + 2.10, Z1 + 2.25, seg=12)
# black-and-white "PURDUE UNIVERSITY" photo mural with a maple bar ledge and stools on the corridor wall between
# the engaged columns west of the desk opening (PHOTO pmu_admissions_01; position and size E)
box('Admissions', 'PhotoMuralBW', -21.35, -15.7, -33.17, -33.15, Z1 + 1.0, Z1 + 3.25)
box('Admissions', 'BlackMatte', -20.2, -16.85, -33.18, -33.17, Z1 + 2.2, Z1 + 2.75)
box('Admissions', 'Maple', -21.2, -15.85, -33.62, -33.17, Z1 + 0.95, Z1 + 1.05)
for xx in (-20.5, -16.55):
    box('Admissions', 'SteelBlack', xx - 0.03, xx + 0.03, -33.58, -33.52, Z1, Z1 + 0.95)
for k in range(6):
    bar_stool(-20.6 + 0.85 * k, -33.95)
# navy accent wall with a TV on the west face of the office suite (PHOTO wa_admissions_lounge; size E)
box('Admissions', 'NavyAccent', -3.83, -3.81, -36.35, -33.4, Z1, Z_C1)
box('Admissions', 'Screen', -3.86, -3.83, -35.55, -34.2, Z1 + 1.25, Z1 + 2.0)
# huddle rooms (PLAN): 120F / 120E against the west wall, three along the south windows (side walls snapped to
# window mullions or jambs, 5 mm clear of the glass); glass fronts per PHOTO wa_admissions_lounge; fit-out E
for yy in (-36.8, -40.1):
    ptn('X', yy, -28.5, -24.6, Z1, Z_C1, t=0.12, mat='PlasterWhite', group='Admissions')
glass_front('Y', -24.6, -40.16, -33.15, doors=[(-36.2, -35.25), (-39.6, -38.65)], extra=(-36.8,))
ROOMS_ADM = [(-28.5, -24.6, -36.8, -33.15), (-28.5, -24.6, -40.1, -36.8)]
for x0, x1 in ((-23.7, -20.35), (-17.05, -13.7), (-10.4, -7.05)):
    for xx in (x0, x1):
        ptn('Y', xx, -46.355, -42.2, Z1, Z_C1, t=0.12, mat='PlasterWhite', group='Admissions')
    glass_front('X', -42.2, x0 + 0.06, x1 - 0.06, doors=[(x0 + 0.25, x0 + 1.2)])
    ROOMS_ADM.append((x0, x1, -46.15, -42.2))
    table_set((x0 + x1) / 2, -44.4, Z1, along='x', n=2, l=1.6, w=0.9, group='Admissions')
    box('Admissions', 'Screen', x1 - 0.09, x1 - 0.06, -45.0, -43.8, Z1 + 1.0, Z1 + 1.7)
for yy in (-34.97, -38.45):
    table_set(-26.55, yy, Z1, along='x', n=2, l=1.6, w=0.9, group='Admissions')
    box('Admissions', 'Screen', -28.5, -28.47, yy - 0.6, yy + 0.6, Z1 + 1.0, Z1 + 1.7)
# east office suite 119 / 116 (PLAN): conference room, offices, internal corridors, open workstation area
office_wall('Y', -3.75, -46.355, -33.15, doors=[(-41.95, -41.0)])
office_wall('X', -36.6, -3.75, 11.1, doors=[(-0.2, 0.75), (1.5, 2.45), (5.5, 6.45), (8.55, 9.5)])
for xx in (1.12, 5.17, 8.2):
    office_wall('Y', xx, -36.6, -33.15)
office_wall('X', -40.6, -3.75, -0.32)
office_wall('Y', -0.32, -40.6, -36.6, doors=[(-39.9, -38.95)])
office_wall('X', -37.8, 2.71, 11.1, doors=[(3.2, 4.15), (6.6, 7.55), (10.0, 10.85)])
for xx in (2.71, 6.18, 9.79):
    office_wall('Y', xx, -40.6, -37.8)
office_wall('X', -40.6, 2.71, 11.1)
office_wall('X', -42.31, -3.75, -0.46, doors=[(-1.6, -0.65)])
office_wall('Y', -0.46, -46.15, -42.31)
table_set(-1.3, -35.2, Z1, along='x', n=3, l=3.0, w=1.2, group='Admissions')         # 119C conference (E)
for x0, x1, y0, y1, cx, cy, face in ((1.12, 5.17, -36.6, -33.15, 3.15, -34.9, 'S'),
                                     (5.17, 8.2, -36.6, -33.15, 6.69, -34.9, 'S'),
                                     (-3.75, -0.32, -40.6, -36.6, -2.03, -37.6, 'N'),
                                     (2.71, 6.18, -40.6, -37.8, 3.6, -38.55, 'N'),
                                     (6.18, 9.79, -40.6, -37.8, 7.99, -39.2, 'N'),
                                     (-3.75, -0.46, -46.15, -42.31, -2.1, -44.2, 'N')):
    m = -1 if face == 'S' else 1                                                      # office desk + chair (E)
    box('Admissions', 'Maple', cx - 0.8, cx + 0.8, cy - 0.4, cy + 0.4, Z1 + 0.72, Z1 + 0.75)
    box('Admissions', 'Maple', cx - 0.8, cx + 0.8, *sorted((cy + m * 0.35, cy + m * 0.38)), Z1, Z1 + 0.72)
    task_chair(cx, cy - m * 0.85, face)
    ROOMS_ADM.append((x0, x1, y0, y1))
ROOMS_ADM += [(8.2, 11.1, -36.6, -33.15), (9.79, 11.1, -40.6, -37.8), (-3.75, -0.32, -42.31, -40.6),
              (-3.75, 1.12, -36.6, -33.15)]
box('Admissions', 'DeskWhite', 9.9, 11.04, -36.5, -35.9, Z1, Z1 + 0.92)              # 119.1 kitchenette (E)
def wkst_pod(cx, cy, group='Admissions'):
    """2x2 workstation pod (PLAN 'WKST'): partition spine and cross screen 1.25 m high, white desks with end
    panels, monitors and task chairs (sizes E)."""
    box(group, 'Partition', cx - 1.75, cx + 1.75, cy - 0.025, cy + 0.025, Z1, Z1 + 1.25)
    box(group, 'Partition', cx - 0.025, cx + 0.025, cy - 1.6, cy + 1.6, Z1, Z1 + 1.25)
    for sx in (-1, 1):
        for sy in (-1, 1):
            xa, xb = sorted((cx + sx * 0.05, cx + sx * 1.7))
            ya, yb = sorted((cy + sy * 0.05, cy + sy * 0.80))
            box(group, 'DeskWhite', xa, xb, ya, yb, Z1 + 0.72, Z1 + 0.75)
            ea, eb = (xb - 0.03, xb) if sx > 0 else (xa, xa + 0.03)
            box(group, 'DeskWhite', ea, eb, ya, yb, Z1, Z1 + 0.72)
            sxc = cx + sx * 0.9
            box(group, 'Screen', sxc - 0.25, sxc + 0.25, cy + sy * 0.12 - 0.015, cy + sy * 0.12 + 0.015,
                Z1 + 0.80, Z1 + 1.12)
            task_chair(sxc, cy + sy * 1.15, 'S' if sy > 0 else 'N', group=group)


for cx in (4.67, 9.2):                                                                # WKST 2x2 pods (PLAN)
    wkst_pod(cx, -43.45)
# lounge groups in the window gaps between the huddle rooms, plus one by the mural (PHOTO; positions E)
LOUNGE_ADM = [(g, -44.3, g - 1.45, g + 1.45, -45.85, -42.75) for g in (-26.05, -18.7, -12.05, -5.4)]
LOUNGE_ADM.append((-18.5, -36.95, -20.6, -16.4, -38.7, -35.2))
for gx, gy, rx0, rx1, ry0, ry1 in LOUNGE_ADM:
    box('Admissions', 'RugGrey', rx0, rx1, ry0, ry1, Z1, Z1 + 0.006)
    round_table(gx, gy)
    swivel(gx - 0.95, gy, 'E')
    swivel(gx + 0.95, gy, 'W')
    armchair(gx, gy - 1.0, 'N')
    armchair(gx, gy + 1.0, 'S')
# lights: long N-S linear LED lines in the 2x2 acoustic ceiling (PHOTO), clipped around rooms, canopy, columns;
# troffers in the rooms and offices; lines over the workstations and along the internal corridors (E)
CLIP_ADM = ROOMS_ADM + [(CX0, CX1, CY0, CY1), (-3.81, 11.1, -46.15, -33.15)]
CLIP_ADM += [(xx - 0.405, xx + 0.405, yy - 0.405, yy + 0.405) for xx in (-21.85, -15.2, -8.55) for yy in (-39.6, -33.525)]
for i in range(10):
    xl = -27.0 + 2.5 * i
    cuts = [(r[2] - 0.15, r[3] + 0.15) for r in CLIP_ADM if r[0] - 0.15 < xl + 0.04 and r[1] + 0.15 > xl - 0.04]
    for a, b in _gaps(-45.85, -33.5, cuts):
        if b - a - 0.5 >= 0.8:
            box('Lights', 'LightPanel', xl - 0.04, xl + 0.04, a + 0.25, b - 0.25, Z_C1 - 0.015, Z_C1)
for x0, x1, y0, y1 in ROOMS_ADM:
    troffers(x0 + 0.2, x1 - 0.2, y0 + 0.2, y1 - 0.2, Z_C1, sx=2.6, sy=2.4)
for xl in (0.9, 3.4, 5.9, 8.4, 10.6):
    box('Lights', 'LightPanel', xl - 0.04, xl + 0.04, -45.85, -40.9, Z_C1 - 0.015, Z_C1)
box('Lights', 'LightPanel', 1.16, 1.24, -42.0, -36.9, Z_C1 - 0.015, Z_C1)            # corridor 119 (N-S)
box('Lights', 'LightPanel', 3.0, 10.8, -37.24, -37.16, Z_C1 - 0.015, Z_C1)           # corridor (E-W)
# Team Store (X 11.1..25.1): gondolas, wall shelving, sales counter by the corridor door (E)
for xx in (14.2, 17.6, 21.0):
    for y0, y1 in ((-44.2, -40.4), (-39.2, -36.2)):
        box('TeamStore', 'Shelf', xx - 0.35, xx + 0.35, y0, y1, Z1, Z1 + 1.5)
        box('TeamStore', 'GoldWall', xx - 0.36, xx + 0.36, y0 - 0.01, y1 + 0.01, Z1 + 1.5, Z1 + 1.56)
box('TeamStore', 'Shelf', 24.5, 25.1, -45.8, -37.0, Z1, Z1 + 2.4)
box('TeamStore', 'Shelf', 11.25, 11.8, -45.8, -37.0, Z1, Z1 + 2.4)
box('TeamStore', 'WoodPanel', 21.0, 24.2, -35.3, -34.6, Z1, Z1 + 1.0)
box('TeamStore', 'TableTop', 20.95, 24.25, -35.35, -34.55, Z1 + 1.0, Z1 + 1.04)
# STEW 110 (interior_layout.md section 2, PLAN oep_stew_1f_se_aed_plan, PHOTO pmu_workshop_20): full-height
# dark-framed clear-glass corridor storefront with a black / gold "OFFICIAL STORE" header and black kick band,
# NW storage room 110A, recessed linear / can lights; rack and mannequin layout estimated
for u0, u1 in ((14.8, 18.8), (20.8, 24.8)):                                        # storefront, centre doorway
    glazing('S', -33.15, u0, u1, Z1, 3.1, ncol=2, fmat='SteelBlack', group='TeamStore')
    box('TeamStore', 'BlackMatte', u0, u1, -33.00, -32.86, Z1, Z1 + 0.30)            # kick band
for u0, u1 in ((14.62, 14.8), (18.8, 18.98), (20.62, 20.8), (24.8, 24.98)):          # black jamb casings
    box('TeamStore', 'SteelBlack', u0, u1, -33.17, -32.64, Z1, 3.1)
box('TeamStore', 'BlackMatte', 14.62, 24.98, -33.17, -32.62, 3.1, 4.0)               # header band
box('TeamStore', 'GoldWall', 15.4, 24.2, -32.62, -32.605, 3.25, 3.6)                # gold lettering band
ptn('X', -36.9, 11.1, 13.6, Z1, Z_C1, [(12.0, 13.0, Z1, Z1 + 2.2)], mat='PlasterWhite', group='TeamStore')
ptn('Y', 13.6, -36.9, -33.15, Z1, Z_C1, mat='PlasterWhite', group='TeamStore')      # 110A storage
mat_plain('ApparelGold', (0.55, 0.42, 0.17), rough=0.9)
mat_plain('ApparelBlack', (0.025, 0.025, 0.028), rough=0.9)
mat_plain('ApparelGrey', (0.32, 0.32, 0.33), rough=0.9)
APPAREL = ('ApparelBlack', 'ApparelGold', 'ApparelGrey')
for k, (cx, cy) in enumerate(((15.9, -42.3), (19.3, -42.3), (22.9, -42.3))):       # round apparel racks
    cyl('TeamStore', 'FrameSilver', cx, cy, 0.30, 0.30, Z1, Z1 + 0.03, seg=16)
    cyl('TeamStore', 'FrameSilver', cx, cy, 0.025, 0.025, Z1 + 0.03, Z1 + 1.28, seg=8)
    ring('TeamStore', 'FrameSilver', cx, cy, 0.56, 0.56, 0.025, Z1 + 1.25, Z1 + 1.28, seg=20)
    for i in range(16):
        a = 2 * PI * i / 16
        obox('TeamStore', APPAREL[(i + k) % 3], cx + 0.50 * math.cos(a), cy + 0.50 * math.sin(a),
             Z1 + 0.50, Z1 + 1.24, 0.22, 0.025, a)
for cx, m in ((15.7, 'ApparelBlack'), (23.9, 'ApparelGold')):                       # window mannequins
    cy = -33.75
    cyl('TeamStore', 'SteelBlack', cx, cy, 0.18, 0.18, Z1, Z1 + 0.03, seg=16)
    cyl('TeamStore', 'FrameSilver', cx, cy, 0.015, 0.015, Z1 + 0.03, Z1 + 0.85, seg=8)
    cyl('TeamStore', 'PlasterWhite', cx, cy, 0.15, 0.10, Z1 + 0.85, Z1 + 1.05, seg=16)
    cyl('TeamStore', m, cx, cy, 0.19, 0.12, Z1 + 1.05, Z1 + 1.55, seg=16)
    cyl('TeamStore', 'PlasterWhite', cx, cy, 0.05, 0.05, Z1 + 1.55, Z1 + 1.63, seg=8)
    cyl('TeamStore', 'PlasterWhite', cx, cy, 0.08, 0.11, Z1 + 1.63, Z1 + 1.85, seg=12)
    for sx in (-1, 1):
        box('TeamStore', m, cx + sx * 0.215 - 0.035, cx + sx * 0.215 + 0.035, cy - 0.04, cy + 0.04,
            Z1 + 1.0, Z1 + 1.52)
for k in range(5):                                                                 # recessed linear lights
    yy = -45.0 + 2.4 * k
    box('Lights', 'LightPanel', 13.9, 24.7, yy - 0.05, yy + 0.05, Z_C1 - 0.015, Z_C1)
for i in range(9):                                                                 # cans along the storefront
    cyl('Lights', 'Downlight', 14.5 + 1.25 * i, -34.2, 0.09, 0.09, Z_C1 - 0.01, Z_C1, seg=12)
box('Lights', 'LightPanel', 12.05, 12.65, -35.6, -34.4, Z_C1 - 0.02, Z_C1)           # 110A
# South entrance lobby 1H21 (X 25.55..40.15; interior_layout.md section 2, PLAN oep_stew_1f_se_aed_plan, PHOTO
# pmu_workshop_20): four free-standing square columns in warm beige veined marble on dark red-brown marble
# bases, cream terrazzo with dark green-grey grid strips and terracotta accent bands, red-brown marble portal at
# the corridor opening, white acoustic ceiling with flush linear LEDs; benches and planters (E)
# (MarbleBeige, MarbleRed, TerrazzoCream, InlayGrid, InlayTerra are defined with the r04 materials in section 3)
for x0, x1, y0, y1 in ((25.55, 39.7, -49.15, -46.3), (25.55, 40.15, -46.3, -33.15)):
    box('SouthLobby', 'TerrazzoCream', x0, x1, y0, y1, Z1, Z1 + 0.003)
for k in range(10):                                                                # grid strips N-S
    xx = 26.3 + 1.5 * k
    box('SouthLobby', 'InlayGrid', xx - 0.03, xx + 0.03, -49.15 if xx < 39.7 else -46.3, -33.15, Z1 + 0.001,
        Z1 + 0.005)
for k in range(11):                                                                # grid strips E-W
    yy = -48.4 + 1.5 * k
    box('SouthLobby', 'InlayGrid', 25.55, 39.7 if yy < -46.3 else 40.15, yy - 0.03, yy + 0.03, Z1 + 0.001,
        Z1 + 0.005)
for yy in (-46.0, -34.2):                                                          # terracotta accent bands
    box('SouthLobby', 'InlayTerra', 25.55, 40.15, yy - 0.15, yy + 0.15, Z1 + 0.002, Z1 + 0.006)
for cx in (30.8, 39.2):                                                            # four marble columns
    for cy in (-44.2, -35.2):
        box('SouthLobby', 'MarbleRed', cx - 0.42, cx + 0.42, cy - 0.42, cy + 0.42, Z1, Z1 + 0.22)
        box('SouthLobby', 'MarbleBeige', cx - 0.36, cx + 0.36, cy - 0.36, cy + 0.36, Z1 + 0.22, Z_C1)
for u0, u1 in ((29.7, 30.0), (35.6, 35.9)):                                        # red-brown marble portal
    box('SouthLobby', 'MarbleRed', u0, u1, -33.23, -33.15, Z1, 3.9)
box('SouthLobby', 'MarbleRed', 30.0, 35.6, -33.23, -33.15, 3.6, 3.9)
for xx in (27.6, 32.6):
    box('SouthLobby', 'WoodPanel', xx, xx + 2.4, -36.9, -36.45, Z1, Z1 + 0.45)
for xx, yy in ((37.4, -39.7), (27.4, -42.6)):
    box('SouthLobby', 'Concrete', xx - 0.8, xx + 0.8, yy - 0.8, yy + 0.8, Z1, Z1 + 0.6)
    box('SouthLobby', 'Foliage', xx - 0.7, xx + 0.7, yy - 0.7, yy + 0.7, Z1 + 0.6, Z1 + 1.4)
for k in range(7):                                                                 # flush linear LEDs
    yy = -48.0 + 2.2 * k
    box('Lights', 'LightPanel', 26.0, 39.3 if yy < -46.3 else 39.8, yy - 0.05, yy + 0.05, Z_C1 - 0.015, Z_C1)
# SW lobby under the 226 Work Room slab (+5.2, PLAN pmu_plan_second): 2x4 troffers in the 4.49 ceiling (E)
troffers(-42.7, -29.2, -49.3, -33.4, Z_C1, sx=3.4, sy=2.8)

# ----------------------------------------------------------------------------
# 22. Boilermaker Station Welcome Center (X 40.15..59.95, Y -45.85..-33.15): first-pass desk, chairs and screen
#     moved here; wood-slat and gold graphic walls, linear LED lines, touchscreen wall, replica Gateway arch
#     (PHOTO pt_welcome_5114, pt_welcome_5070, pt_welcome_5128, pmu_boilermaker_station_21)
# ----------------------------------------------------------------------------
for ob in fam('STEW_Welcome_'):
    if 'Top' in ob.name:
        fit(ob, 47.4, 53.6, -39.1, -37.9, Z1 + 1.05, Z1 + 1.10)
    elif 'Screen' in ob.name:
        fit(ob, 49.0, 55.0, -33.22, -33.18, Z1 + 0.9, Z1 + 2.9)                     # touchscreen wall
    else:
        fit(ob, 47.5, 53.5, -39.0, -38.0, Z1, Z1 + 1.05)                             # Boilermaker Station desk
for i, ob in enumerate(fam('STEW_Desk_')):
    fit(ob, 49.0 + 2.6 * i, 49.6 + 2.6 * i, -37.6, -37.0, Z1, Z1 + 0.95)
# first-pass emitters were far too hot (the touchscreen wall read as a blown-white patch through the r01 south
# windows): bring them to the second-pass screen / lamp levels
for _mn, _s in (('Stewart_Screen_Emissive', 0.8), ('Stewart_Warm_Lamp_Glow', 1.5),
                ('Stewart_Bankers_Green_Glass', 1.2)):
    _m = bpy.data.materials.get(_mn)
    if _m is not None and _m.use_nodes:
        for _n in _m.node_tree.nodes:
            if _n.type == 'EMISSION':
                _n.inputs['Strength'].default_value = min(_n.inputs['Strength'].default_value, _s)
            elif _n.type == 'BSDF_PRINCIPLED' and 'Emission Strength' in _n.inputs:
                _n.inputs['Emission Strength'].default_value = min(_n.inputs['Emission Strength'].default_value, _s)
# Boilermaker Station desk: light maple body with a white top (PHOTO pt_welcome_5114; Maple / DeskWhite in section 3)
for ob in fam('STEW_Welcome_'):
    if ob.type != 'MESH' or 'Screen' in ob.name:
        continue
    ob.data = ob.data.copy()
    ob.data.materials.clear()
    ob.data.materials.append(MATS['DeskWhite' if 'Top' in ob.name else 'Maple'])
box('Welcome', 'WoodSlat', 40.30, 40.33, -45.5, -33.5, Z1, 4.45)
box('Welcome', 'GoldWall', 45.6, 58.6, -33.18, -33.15, Z1, 4.45)
for x0 in (46.0, 55.6):
    box('Welcome', 'BlackMatte', x0, x0 + 2.6, -33.19, -33.18, 1.5, 4.0)
for j in range(8):
    yy = -45.0 + 1.6 * j
    box('Lights', 'LightPanel', 41.0, 59.4, yy - 0.04, yy + 0.04, Z_C1 - 0.02, Z_C1)
for x0 in (41.6, 45.0):                                                            # replica Gateway arch
    box('Welcome', 'Brick', x0, x0 + 0.8, -36.6, -35.8, Z1, Z1 + 2.9)
    box('Welcome', 'Limestone', x0 - 0.05, x0 + 0.85, -36.65, -35.75, Z1 + 2.9, Z1 + 3.05)
box('Welcome', 'Limestone', 41.6, 45.8, -36.55, -35.85, Z1 + 3.05, Z1 + 3.3)
for xx in (42.2, 44.6):
    sofa(xx, -44.9, 'N', l=2.2)
# r04 (review_r03; PLAN pmu_plan_first crop calibrated on the room box: X = 40.15 + 0.050 (px - 25),
# Y = -33.15 - 0.046 (py - 25), +-0.4 m): the office block 102A-E on the south wall (work corridors 102A west and
# east of a 2 x 2 group of offices 102B-E) and the conference room in the SE corner; the block's north face is a
# maple wall with a gold graphic band and a video wall (PHOTO pt_welcome_5114). Fit-out of the rooms: estimate.
DOOR_H = Z1 + 2.2
ptn('X', -41.0, 46.2, 53.9, Z1, Z_C1, [(46.35, 47.25, Z1, DOOR_H), (52.75, 53.65, Z1, DOOR_H)], group='Welcome')
ptn('Y', 46.2, -45.85, -41.0, Z1, Z_C1, group='Welcome')
for xw in (47.4, 52.2):
    ptn('Y', xw, -45.85, -41.9, Z1, Z_C1, [(-45.2, -44.3, Z1, DOOR_H), (-43.3, -42.4, Z1, DOOR_H)], group='Welcome')
ptn('X', -41.9, 47.4, 52.2, Z1, Z_C1, group='Welcome')
ptn('X', -43.85, 47.4, 52.2, Z1, Z_C1, group='Welcome')
ptn('Y', 49.8, -45.85, -41.9, Z1, Z_C1, group='Welcome')
ptn('Y', 53.9, -45.85, -39.6, Z1, Z_C1, group='Welcome')                           # conference room
ptn('X', -39.6, 53.9, 59.95, Z1, Z_C1, [(54.3, 55.3, Z1, DOOR_H)], group='Welcome')
for cx, cy in ((48.6, -44.85), (51.0, -44.85), (48.6, -42.9), (51.0, -42.9)):       # office desks + chairs
    box('Welcome', 'Maple', cx - 0.75, cx + 0.75, cy - 0.35, cy + 0.35, Z1 + 0.72, Z1 + 0.75)
    box('Welcome', 'Maple', cx - 0.75, cx + 0.75, cy - 0.35, cy - 0.32, Z1, Z1 + 0.72)
    box('Welcome', 'SteelBlack', cx - 0.25, cx + 0.25, cy + 0.45, cy + 0.95, Z1 + 0.42, Z1 + 0.50)
box('Welcome', 'Maple', 55.4, 58.8, -43.5, -41.9, Z1 + 0.72, Z1 + 0.76)            # conference table
for xl in (55.6, 58.5):
    box('Welcome', 'SteelBlack', xl - 0.05, xl + 0.05, -42.75, -42.65, Z1, Z1 + 0.72)
for k in range(4):
    for yc in (-44.0, -41.4):
        xc = 55.8 + k * 0.9
        box('Welcome', 'SteelBlack', xc - 0.24, xc + 0.24, yc - 0.24, yc + 0.24,
            Z1 + 0.42, Z1 + 0.50)
box('Welcome', 'Screen', 54.0, 54.05, -43.8, -41.6, Z1 + 1.0, Z1 + 2.3)              # conference screen
wall('S', -40.925, 46.125, 53.975, Z1, Z_C1, [(46.35, 47.25, Z1, DOOR_H), (52.75, 53.65, Z1, DOOR_H)], t=0.02,
     group='Welcome', mat='Maple')                                                 # maple wall face
for a, b in ((46.125, 46.35), (47.25, 52.75), (53.65, 53.975)):
    box('Welcome', 'GoldWall', a, b, -40.905, -40.895, Z1 + 2.45, Z1 + 3.15)       # gold graphic band
box('Welcome', 'BlackMatte', 47.8, 52.2, -40.905, -40.89, Z1 + 0.85, Z1 + 2.35)     # video wall frame
for i in range(4):
    for j in range(2):
        xa = 47.85 + i * 1.085
        za = Z1 + 0.9 + j * 0.72
        box('Welcome', 'Screen', xa, xa + 1.065, -40.89, -40.88, za, za + 0.70)     # 4 x 2 video wall tiles
# chevron carpet: grey with charcoal and gold planks (open area; offices / conference room in plain grey)
for x0, x1, y0, y1 in ((40.33, 59.95, -39.525, -33.18), (40.33, 53.825, -40.925, -39.525),
                       (40.33, 46.125, -45.85, -40.925)):
    if y1 > y0:
        box('Welcome', 'CarpetWelcome', x0, x1, y0, y1, Z1, Z1 + 0.012)
# Boilermaker Station desk: rounded maple ends and a black name plate on the visitor (south) face
for xe in (47.4, 53.6):
    cyl('Welcome', 'Maple', xe, -38.5, 0.6, 0.6, Z1, Z1 + 1.05, seg=24)
    cyl('Welcome', 'DeskWhite', xe, -38.5, 0.62, 0.62, Z1 + 1.05, Z1 + 1.10, seg=24)
box('Welcome', 'BlackMatte', 48.6, 52.4, -39.13, -39.1, Z1 + 0.45, Z1 + 0.95)

# ----------------------------------------------------------------------------
# 23. Theatre (THEATRE rects; interior_layout.md section 2, PLAN pmu_plan_first, PHOTO wa_theater): faces WEST.
#     The audience enters at the rear (east) cross-aisle through the pre-event lobby doors and faces the wide
#     16:9 screen on the west wall; nine tiered rows step down E->W (+1.1 -> ~+0.2), 20 dark taupe seats per
#     row, sloped accessible ramp along the north wall with a black pipe rail (audience's right); matte black
#     screen wall over a ~1.1 m oak wainscot; angled oak side panels with 5 vertical LED coves; matte black open
#     plenum with faceted warm-wood clouds and round downlights. Single storey under Meeting Room 278 (+5.2
#     slab; pmu_plan_third marks 278 OPEN, so it rises to the 10.2 ceiling). Pre-event lobby with herringbone
#     stone floor (PHOTO wa_theater_preevent); lounge. Row depth, step heights and cloud layout are estimates.
# ----------------------------------------------------------------------------
TX0, TX1 = 12.35, 29.9
TY0, TY1 = -19.1, -4.45                                                            # room between S and N walls
mat_plain('TaupeSeat', (0.19, 0.15, 0.12), rough=0.85)
box('Theatre', 'PlasterWhite', 12.20, 12.36, -19.1, -4.0, 0.0, 10.2)               # screen (west) wall
box('Theatre', 'PlasterWhite', 29.75, 30.05, -19.1, -4.0, 0.0, 10.2)               # rear (east) wall
box('Theatre', 'PlasterWhite', TX0, TX1, -4.45, -4.0, 0.0, 10.2)                    # north wall
box('Theatre', 'CarpetGrey', 26.9, 29.75, TY0, TY1, 0.0, Z1)                       # rear cross-aisle at the doors
T_DZ = (Z1 - 0.15) / 10.0
T_ROWS = [(26.9 - 1.0 * (k + 1), Z1 - T_DZ * (k + 1)) for k in range(9)]            # (x0 of the tread, top)
for x0, z in T_ROWS:
    box('Theatre', 'CarpetGrey', x0, x0 + 1.0, TY0, -6.0, 0.0, z)
box('Theatre', 'CarpetGrey', 12.36, T_ROWS[-1][0], TY0, TY1, 0.0, 0.15)              # front floor
ramp(T_ROWS[-1][0], 26.9, -6.0, TY1, 0.15, Z1, 'x', rails=(True, False), group='Theatre', mat='CarpetGrey')
lining('Y', 12.36, 1, TY0, TY1, 0.0, 1.25, 'WoodPanel', t=0.04, group='Theatre')     # oak wainscot
lining('Y', 12.36, 1, TY0, TY1, 1.25, 4.87, 'BlackMatte', t=0.03, group='Theatre')   # black screen wall
box('Theatre', 'Whiteboard', 12.39, 12.42, -14.62, -8.93, 1.4, 4.6)                 # 16:9 projection screen
lining('Y', 29.75, -1, TY0, TY1, 0.0, 4.87, 'BlackMatte', t=0.03, group='Theatre')   # rear wall (projection)
box('Theatre', 'WoodPanel', 13.3, 13.9, -17.6, -16.8, 0.15, 1.25)                   # lectern (E)
box('Theatre', 'TableTop', 13.25, 13.95, -17.65, -16.75, 1.25, 1.29)
for wf, sgn in ((TY0, 1), (TY1, -1)):                                              # side walls (N and S)
    lining('X', wf, sgn, 12.4, 29.75, 0.0, 1.2, 'WoodPanel', t=0.04, group='Theatre')
    lining('X', wf, sgn, 12.4, 29.75, 1.2, 4.87, 'BlackMatte', t=0.02, group='Theatre')
    for i in range(6):                                                             # angled oak panels
        xc = 14.4 + 2.5 * i
        obox('Theatre', 'WoodPanel', xc, wf + sgn * 0.22, 1.3, 4.4, 1.12, 0.03, sgn * 0.12)
        if i < 5:                                                                  # 5 vertical LED coves
            box('Lights', 'CoveGlow', xc + 1.21, xc + 1.29, min(wf, wf + sgn * 0.12),
                max(wf, wf + sgn * 0.12), 1.4, 4.3)
nts = 0
for x0, z in T_ROWS:                                                               # 9 rows x 20 seats, facing west
    for j in range(20):
        seat_geo(x0 + 0.45, -17.57 + 0.56 * j, z, PI, 'TheatreSeats', smat='TaupeSeat')
        nts += 1
REP['theatre_seats'] = nts
slab(THEATRE, Z2, fmat='CarpetGrey', cmat='BlackMatte')                           # 278 floor; black plenum
for i in range(4):                                                                 # faceted wood clouds
    for j in range(3):
        xc, yc = 15.2 + 3.6 * i, -16.6 + 4.6 * j
        za, zb = (4.05, 4.35) if (i + j) % 2 == 0 else (4.35, 4.05)
        pb = [(xc - 1.5, yc, za), (xc, yc - 1.9, 0.5 * (za + zb)), (xc + 1.5, yc, zb),
              (xc, yc + 1.9, 0.5 * (za + zb))]
        poly_solid('Theatre', 'WoodPanel', pb, [(x, y, z + 0.05) for x, y, z in pb])
for i in range(5):                                                                 # round downlight cans
    for j in range(4):
        cyl('Lights', 'Downlight', 13.4 + 3.6 * i, -18.9 + 4.6 * j + 0.15, 0.13, 0.13, 4.72, 4.87, seg=12)
# second-floor meeting room over the theatre (open to the 10.2 ceiling): banquet / conference set-up
for yc in (-16.2, -11.7, -7.2):
    for xc in (16.2, 21.1, 26.0):
        table_set(xc, yc, Z2, 'x', n=3, l=3.0, w=1.2, group='Upper')
troffers(12.6, 29.5, -18.8, -4.7, 10.17, sx=3.6, sy=3.2)
# pre-event lobby: bar counter, high tables, pendants
box('PreEvent', 'WoodPanel', 13.0, 17.5, -26.9, -26.3, Z1, Z1 + 1.05)
box('PreEvent', 'TableTop', 12.95, 17.55, -26.95, -26.25, Z1 + 1.05, Z1 + 1.09)
for xx in (19.5, 22.5, 25.5):
    cyl('PreEvent', 'SteelBlack', xx, -23.5, 0.05, 0.05, Z1, Z1 + 1.05, seg=8)
    cyl('PreEvent', 'TableTop', xx, -23.5, 0.38, 0.38, Z1 + 1.05, Z1 + 1.09, seg=20)
    cyl('Lights', 'Lamp', xx, -23.5, 0.25, 0.25, 3.6, 3.75, seg=16)
    cyl('Lights', 'SteelBlack', xx, -23.5, 0.01, 0.01, 3.75, Z_C1, seg=6)
troffers(12.2, 29.7, -27.3, -19.8, Z_C1, sx=4.0, sy=3.6)
# r04 (review_r03, PHOTO wa_theater_preevent): herringbone / chevron stone floor, wood panelling with vertical
# battens on the theatre wall and the west partition, an upholstered bench on a maple plinth (layout E)
mat_chevron_carpet('StoneChevron', (0.56, 0.53, 0.48), (0.36, 0.34, 0.31), (0.68, 0.64, 0.57), period=1.8,
                   plank=(0.45, 0.15), rough=0.35)
box('PreEvent', 'StoneChevron', 11.9, 29.925, -27.55, -19.55, Z1, Z1 + 0.012)
for a, b in ((12.0, 26.9), (28.7, 29.9)):
    lining('X', -19.55, -1, a, b, Z1 + 0.012, 4.4, 'WoodPanel', t=0.03, group='PreEvent')
    n = int((b - a) / 0.3)
    for i in range(n):
        xc = a + (i + 0.5) * (b - a) / n
        box('PreEvent', 'WoodSlat', xc - 0.03, xc + 0.03, -19.635, -19.585, Z1 + 0.15, 4.3)
for a, b in ((-27.45, -25.1), (-23.3, -19.7)):
    lining('Y', 11.9, 1, a, b, Z1 + 0.012, 4.4, 'WoodPanel', t=0.03, group='PreEvent')
box('PreEvent', 'Maple', 18.6, 25.4, -20.75, -20.15, Z1, Z1 + 0.36)                 # bench plinth
box('PreEvent', 'Upholstery', 18.65, 25.35, -20.72, -20.18, Z1 + 0.36, Z1 + 0.46)
box('PreEvent', 'Upholstery', 18.65, 25.35, -20.18, -19.90, Z1 + 0.46, Z1 + 0.95)  # back cushion
# lounge (X 30..59.95): stone-clad columns, sofa groups, saucer fixtures (PHOTO ea_1346, ea_1347)
for xx in (36.8, 44.4, 52.0):
    column(xx, -23.55, Z1, Z_C1, w=0.7)
for xx in (33.2, 40.6, 48.2, 55.8):
    sofa(xx, -25.5, 'N', l=2.2)
    sofa(xx, -22.9, 'S', l=2.2)
    box('Lounge', 'TableTop', xx - 0.6, xx + 0.6, -24.6, -23.8, Z1, Z1 + 0.42)
    cyl('Lights', 'LightPanel', xx, -24.2, 0.75, 0.75, 4.05, 4.12, seg=24)
    cyl('Lights', 'SteelBlack', xx, -24.2, 0.015, 0.015, 4.12, Z_C1, seg=6)


# ----------------------------------------------------------------------------
# 24. First-floor offices (X 4.0..11.9), north part (X -13.65..12.3, Y 6.79..13.75) and scene shop (E fit-out)
# ----------------------------------------------------------------------------
box('Theatre', 'PlasterWhite', 11.9, 12.20, -19.1, -4.0, 0.0, 10.2)               # closes the offices | theatre gap
for yy in (-19.55, -11.5, -3.5):
    ptn('X', yy, 4.075, 11.9, Z1, Z_C1, [(9.6, 10.6, Z1, Z1 + 2.2)], t=0.12)
for yc in (-23.5, -15.5, -7.5, 1.5):
    for xc in (5.6, 8.4):
        box('Furniture', 'TableTop', xc - 0.8, xc + 0.8, yc - 0.4, yc + 0.4, Z1 + 0.72, Z1 + 0.75)
        box('Furniture', 'SteelBlack', xc - 0.7, xc + 0.7, yc - 0.3, yc + 0.3, Z1, Z1 + 0.72)
        box('Furniture', 'Upholstery', xc - 0.25, xc + 0.25, yc + 0.5, yc + 1.0, Z1, Z1 + 0.5)
troffers(4.2, 11.7, -27.3, 6.6, Z_C1, sx=3.6, sy=3.0)
ptn('Y', -0.5, 6.94, 13.75, Z1, Z_C1, [(9.0, 10.6, Z1, Z1 + 2.2)])
table_set(-7.0, 11.6, Z1, 'x', n=4, l=4.0, w=1.3)
table_set(6.0, 11.6, Z1, 'x', n=3, l=3.0, w=1.2)
troffers(-13.4, 12.0, 7.0, 13.5, Z_C1, sx=3.4, sy=2.6)
box('Shop', 'TableTop', -22.5, -19.5, 12.0, 13.4, Z1 + 0.85, Z1 + 0.90)
box('Shop', 'SteelBlack', -22.4, -19.6, 12.1, 13.3, Z1, Z1 + 0.85)
for i in range(6):                                                                 # scenery flats against the wall
    box('Shop', 'PlasterWhite' if i % 2 else 'WoodPanel', -24.40 + 0.12 * i, -24.34 + 0.12 * i, 18.0, 22.0,
        Z1, Z1 + 4.8)
for yy in (12.0, 18.0, 24.0, 30.0):
    box('Lights', 'Lamp', -22.0, -16.5, yy - 0.08, yy + 0.08, 8.40, 8.48)

# ----------------------------------------------------------------------------
# 25. Second (+5.2) and third (+9.0) floors after the PMU event plans (PLAN pmu_plan_second / pmu_plan_third,
#     registered locally on known walls; room lines +-0.5 m; furniture, office / study partitions and the stack
#     layout are estimates): south-face meeting rooms and classrooms, the Trustees Meeting Room in the SW
#     pavilion (third floor), HSSE upper floors (stacks + study on a column grid, offices north, small rooms south)
# ----------------------------------------------------------------------------
BAYX = [-28.95] + [-28.5 + 6.65 * k for k in range(1, 8)] + [25.1]
DH = 2.2
ZC2, ZC3 = 8.67, 12.27
CW2, CW3 = -31.6, -32.2                                                            # corridor south walls


def dr(a, z, w=1.0):
    return (a, a + w, z, z + DH)


def rooms_row(zf, zc, rm, cw, xs, south):
    for x in xs:
        ptn('Y', x, south(x), cw - 0.075, zf, zc, t=0.12, group=rm)


def south2(x):
    return south3(x)


def south3(x):
    return -46.15 if x < 25.0 else (-46.6 if x < 25.5 else (-49.15 if x < 39.7 else -45.85))


# second floor: eight per-bay meeting rooms (X -28.95..25.1) and three larger rooms (X 25.1..59.95)
ptn('X', CW2, -28.95, 59.95, Z2, ZC2, [dr(b - 1.7, Z2) for b in BAYX[1:]] + [dr(38.4, Z2), dr(44.6, Z2),
                                                                           dr(58.2, Z2)], group='Rooms2')
rooms_row(Z2, ZC2, 'Rooms2', CW2, BAYX[1:] + [40.0, 46.8], south2)       # 206 | 204 | 202 (PLAN)
for xa, xb in zip(BAYX[:-1], BAYX[1:]):
    cx = 0.5 * (xa + xb)
    table_set(cx, -39.0, Z2, 'y', n=5, l=6.0, w=1.4, group='Rooms2')
    box('Rooms2', 'Whiteboard', xb - 0.08, xb - 0.06, -37.0, -33.0, Z2 + 0.9, Z2 + 2.1)
    troffers(xa + 0.4, xb - 0.4, -45.8, CW2 - 0.3, ZC2, sx=3.0, sy=3.0)
for xa, xb, ys in ((25.1, 40.0, -49.15), (40.0, 46.8, -45.85), (46.8, 59.95, -45.85)):
    n_t = 1 if xb - xa < 12 else 2
    for k in range(n_t):
        table_set(xa + (xb - xa) * (k + 0.5) / n_t, -39.5, Z2, 'y', n=6, l=7.0, w=1.6, group='Rooms2')
    troffers(xa + 0.4, xb - 0.4, ys + 0.4, CW2 - 0.3, ZC2, sx=3.2, sy=3.0)
# 226 Work Room / Storage in the SW pavilion, south of the stair cores 2S04 / 2S05 (PLAN; fit-out E)
rooms_row(Z2, ZC2, 'Rooms2', CW2, [-37.95, -33.95], lambda x: -38.2)
ptn('X', CW2, -42.95, -28.95, Z2, ZC2, [dr(-41.2, Z2), dr(-36.95, Z2, 2.0), dr(-31.4, Z2)], group='Rooms2')
ptn('X', -38.2, -42.95, -28.95, Z2, ZC2, [dr(-36.7, Z2, 1.5)], group='Rooms2')
ptn('Y', -28.95, -46.15, CW2 - 0.075, Z2, ZC2, group='Rooms2')
for xc in (-39.4, -32.6):
    box('Rooms2', 'TableTop', xc - 1.6, xc + 1.6, -45.6, -44.4, Z2 + 0.88, Z2 + 0.92)   # work tables
    box('Rooms2', 'SteelBlack', xc - 1.5, xc + 1.5, -45.5, -44.5, Z2, Z2 + 0.88)
for y0 in (-48.9, -41.0):
    box('Rooms2', 'Shelf', -42.85, -42.25, y0, y0 + 2.6, Z2, Z2 + 2.2)                  # storage shelving
box('Rooms2', 'Shelf', -42.0, -36.0, -38.75, -38.3, Z2, Z2 + 2.0)
troffers(-42.7, -29.2, -49.2, -38.5, ZC2, sx=3.2, sy=3.0)
troffers(-42.7, 59.8, CW2 + 0.3, -28.0, ZC2, sx=3.4, sy=2.6)                         # corridor
ptn('X', -27.775, -42.95, 11.9, Z2, ZC2, [dr(-37.0, Z2, 2.0), dr(-21.5, Z2), dr(-6.0, Z2, 2.0), dr(8.0, Z2)],
    t=0.45, mat='PlasterWhite', group='Rooms2')                                     # library south wall
ptn('Y', 11.9, -27.55, -19.55, Z2, ZC2, [dr(-23.0, Z2)], group='Rooms2')
for xx in (18.0, 26.0, 34.0, 42.0, 50.0):                                          # east lounge (estimate)
    sofa(xx, -21.0, 'S', z=Z2, l=2.2, group='Rooms2')
troffers(12.1, 59.7, -27.3, -19.8, ZC2, sx=4.0, sy=3.0)
# third floor: Trustees Meeting Room (SW pavilion) behind two stair cores, two classrooms joined by an operable
# partition, three meeting rooms (X 11.1..59.95)
ptn('X', CW3, -42.95, 59.95, Z3, ZC3, [dr(-41.2, Z3), dr(-37.45, Z3, 3.0), dr(-31.4, Z3), dr(-27.8, Z3),
                                      dr(-11.4, Z3), dr(-8.7, Z3), dr(9.7, Z3), dr(23.7, Z3), dr(37.9, Z3),
                                      dr(58.2, Z3)], group='Rooms3')
rooms_row(Z3, ZC3, 'Rooms3', CW3, [-37.95, -33.95], lambda x: -38.2)                # stair cores
ptn('X', -38.2, -42.95, -28.95, Z3, ZC3, [dr(-36.7, Z3, 1.5)], group='Rooms3')       # Trustees room north wall
ptn('Y', -28.95, -46.15, CW3 - 0.075, Z3, ZC3, group='Rooms3')
# STEW 326 (PHOTO bot_stew326_trustees_2024): grey / taupe linear carpet tile, smooth off-white walls (no full
# panelling), medium-brown cherry / walnut podium and cabinetry with the gold Purdue seal
mat_wave('CarpetLinear', (0.36, 0.34, 0.32), (0.27, 0.26, 0.25), scale=4.0, axis='x', rough=0.95, bump=0.1)
mat_plain('Cherry', (0.30, 0.14, 0.07), rough=0.4)
box('Rooms3', 'CarpetLinear', -42.95, -28.95, -49.51, -38.2, Z3, Z3 + 0.006)
lining('X', -38.275, -1, -42.9, -29.03, Z3, ZC3, 'PlasterCream')
lining('Y', -29.025, -1, -46.1, -38.3, Z3, ZC3, 'PlasterCream')
table_set(-35.95, -43.9, Z3, 'x', n=8, l=9.0, w=2.2, group='Rooms3')                 # boardroom table
box('Rooms3', 'Cherry', -40.6, -31.3, -38.75, -38.3, Z3, Z3 + 0.95)                 # cabinetry / credenza
box('Rooms3', 'Cherry', -40.65, -31.25, -38.8, -38.28, Z3 + 0.95, Z3 + 0.99)
box('Rooms3', 'Cherry', -42.3, -41.5, -44.6, -43.2, Z3, Z3 + 1.15)                  # podium
box('Rooms3', 'Screen', -38.0, -34.0, -38.31, -38.295, Z3 + 1.25, Z3 + 2.75)
poly_solid('Rooms3', 'GoldWall', [(-32.2 + 0.45 * math.cos(2 * PI * k / 20), -38.32,
                                   Z3 + 1.95 + 0.45 * math.sin(2 * PI * k / 20)) for k in range(20)],
           [(-32.2 + 0.45 * math.cos(2 * PI * k / 20), -38.34,
             Z3 + 1.95 + 0.45 * math.sin(2 * PI * k / 20)) for k in range(20)])          # Purdue seal (disc)
troffers(-42.6, -29.3, -49.2, -38.5, ZC3, sx=3.4, sy=2.8)
ptn('Y', -9.7, -46.15, CW3 - 0.075, Z3, ZC3, t=0.12, mat='WoodPanel', group='Rooms3')   # operable partition
for xa, xb in ((-28.875, -9.76), (-9.64, 11.1)):                                    # classrooms
    box('Rooms3', 'Whiteboard', xa + 0.02, xa + 0.04, -42.5, -35.5, Z3 + 0.9, Z3 + 2.2)
    for k in range(5):
        xc = xa + 3.4 + 3.1 * k
        for yc in (-43.4, -39.6, -35.8):
            box('Rooms3', 'TableTop', xc - 0.3, xc + 0.3, yc - 1.6, yc + 1.6, Z3 + 0.70, Z3 + 0.74)
            for ly in (yc - 1.5, yc + 1.45):
                box('Rooms3', 'SteelBlack', xc - 0.25, xc + 0.25, ly, ly + 0.05, Z3, Z3 + 0.70)
            for dy in (-1.05, 0.0, 1.05):
                box('Rooms3', 'Upholstery', xc + 0.45, xc + 0.9, yc + dy - 0.22, yc + dy + 0.22, Z3, Z3 + 0.46)
    troffers(xa + 0.4, xb - 0.4, -45.8, CW3 - 0.3, ZC3, sx=3.0, sy=3.0)
rooms_row(Z3, ZC3, 'Rooms3', CW3, [11.1, 25.1, 39.4], south3)
for xa, xb, ys in ((11.1, 25.1, -46.15), (25.1, 39.4, -46.3), (39.4, 59.95, -45.85)):
    n_t = 1 if xb - xa < 15 else 2
    for k in range(n_t):
        table_set(xa + (xb - xa) * (k + 0.5) / n_t, -39.0, Z3, 'y', n=6, l=7.0, w=1.6, group='Rooms3')
    box('Rooms3', 'Whiteboard', xb - 0.1, xb - 0.08, -37.5, -34.0, Z3 + 0.9, Z3 + 2.1)
    troffers(xa + 0.4, xb - 0.4, ys + 0.4, CW3 - 0.3, ZC3, sx=3.2, sy=3.0)
troffers(-42.7, 59.8, CW3 + 0.3, -28.0, ZC3, sx=3.4, sy=2.6)                         # corridor
# third floor north of the corridor: small rooms along the library's south side, east meeting rooms + lounge
ptn('X', -27.775, -42.95, 59.95, Z3, ZC3, [dr(-38.0, Z3, 2.0), dr(-27.0, Z3), dr(-6.5, Z3), dr(18.0, Z3),
                                          dr(30.0, Z3), dr(38.0, Z3, 4.0), dr(52.0, Z3)],
    t=0.45, mat='PlasterWhite', group='Rooms3')
SX3 = [-52.4, -47.8, -43.2, -31.0, -22.0, -16.0, -9.0, -3.0, 4.0]
ptn('X', -20.5, -57.05, 11.9, Z3, ZC3, [dr(x - 1.5, Z3) for x in SX3 + [11.9]], group='Rooms3')
rooms_row(Z3, ZC3, 'Rooms3', -20.5, SX3, lambda x: -27.55)
for x in (11.9, 24.9, 35.0, 47.0):
    ptn('Y', x, -27.55, -19.55, Z3, ZC3, group='Rooms3')
for xa, xb in ((-57.05, -52.4), (-52.4, -47.8), (-47.8, -43.2)):                   # group-study rooms
    table_set(0.5 * (xa + xb), -24.0, Z3, 'x', n=2, l=2.4, w=1.2, group='Rooms3')
for xx in (-41.0, -36.5):                                                          # department commons
    sofa(xx, -26.6, 'N', z=Z3, l=2.2, group='Rooms3')
table_set(-34.0, -23.0, Z3, 'x', n=2, l=2.4, w=1.2, group='Rooms3')
table_set(-26.5, -24.0, Z3, 'x', n=4, l=5.0, w=1.6, group='Rooms3')                 # conference room
for cx, cy, ang in ((-30.5, -27.05, PI / 4), (-22.5, -27.05, 3 * PI / 4), (-30.5, -21.0, 3 * PI / 4),
                    (-22.5, -21.0, PI / 4)):                                       # its canted corners
    obox('Rooms3', 'Partition', cx, cy, Z3, ZC3, 0.06, 0.71, ang)
table_set(18.4, -23.5, Z3, 'x', n=4, l=5.0, w=1.6, group='Rooms3')                  # east meeting rooms
table_set(29.95, -23.5, Z3, 'x', n=3, l=4.0, w=1.4, group='Rooms3')
for xx in (38.5, 43.5):                                                            # lounge
    sofa(xx, -21.0, 'S', z=Z3, l=2.2, group='Rooms3')
troffers(12.1, 59.7, -27.3, -19.8, ZC3, sx=3.6, sy=3.0)
# second floor south strip (group-study rooms) and the HSSE upper floors (stacks + study on a column grid,
# offices / study rooms along the north wall); the same layout on both floors (PLAN, estimates)
SX2 = [-52.4, -47.8, -43.2, -38.6, -34.0, -29.4, -24.8, -20.2, -15.6]
ptn('X', -20.5, -57.05, -15.6, Z2, ZC2, [dr(x - 1.5, Z2) for x in SX2], group='Upper')
rooms_row(Z2, ZC2, 'Upper', -20.5, SX2, lambda x: -27.55)
for xa, xb in zip([-57.05] + SX2[:-1], SX2):
    table_set(0.5 * (xa + xb), -24.2, Z2, 'x', n=2, l=2.4, w=1.2, group='Upper')
COLX = [-48.6, -43.0, -37.4, -31.8, -26.2, -20.6]
COLY = [-1.3, -6.9, -12.5, -18.1]
STX = [-52.3, -50.5] + [c + d for c in COLX[:-1] for d in (1.87, 3.73)] + [-14.0 + 2.0 * i for i in range(12)]
OFX = [-43.0 + 3.62 * k for k in range(16)]
for zf, zc, rm in ((Z2, ZC2, 'Upper'), (Z3, ZC3, 'Rooms3')):
    for cx in COLX:
        for cy in COLY:
            column(cx, cy, zf, zc, w=0.5, group=rm)
    for xs in STX:                                                                 # stack ranges (N-S)
        box(rm, 'Shelf', xs - 0.3, xs + 0.3, -19.4, -8.6, zf, zf + 2.2)
    for xc in (-52.8, -45.8, -34.6, -23.4, -10.0, -2.0, 6.0):                      # study tables
        table_set(xc, -4.1, zf, 'x', n=3, l=3.2, w=1.2, group=rm)
    ptn('X', 1.3, -43.0, 11.3, zf, zc, [dr(x + 1.2, zf) for x in OFX[:-1]], group=rm)
    for x in OFX[1:-1]:
        ptn('Y', x, 1.375, 6.79, zf, zc, t=0.12, group=rm)
    for xa, xb in zip(OFX[:-1], OFX[1:]):
        box(rm, 'TableTop', xa + 0.3, xb - 0.3, 5.6, 6.3, zf + 0.72, zf + 0.75)
        box(rm, 'SteelBlack', xa + 0.4, xb - 0.4, 5.7, 6.2, zf, zf + 0.72)
        box(rm, 'Upholstery', 0.5 * (xa + xb) - 0.25, 0.5 * (xa + xb) + 0.25, 4.7, 5.2, zf, zf + 0.5)
troffers(-56.8, 11.6, -27.3, 6.5, ZC2, sx=4.0, sy=3.4)
troffers(-56.8, 11.6, -27.3, 6.5, ZC3, sx=4.0, sy=3.4)
# NE block (1913 library): Registrar and Bursar counters, offices, upper reading rooms
for x0, x1 in ((14.0, 25.6), (38.0, 49.6)):
    box('NE', 'WoodPanel', x0, x1, 19.6, 20.3, Z1, Z1 + 1.05)
    box('NE', 'TableTop', x0 - 0.05, x1 + 0.05, 19.55, 20.35, Z1 + 1.05, Z1 + 1.09)
    for xc in (x0 + 2.0, x0 + 5.8, x0 + 9.6):
        table_set(xc, 24.5, Z1, 'y', n=1, l=1.6, w=0.8)
    table_set(0.5 * (x0 + x1), 20.0, Z2, 'y', n=5, l=6.0, w=1.6, group='Upper')
NE_ROOMS = [(13.2, 26.6, 10.2, 30.0), (37.0, 50.3, 10.2, 30.0), (15.2, 48.9, -3.8, 9.3), (30.2, 50.6, -18.8, -4.2)]
for x0, x1, y0, y1 in NE_ROOMS:
    troffers(x0, x1, y0, y1, 4.87, sx=3.6, sy=3.2)
    troffers(x0, x1, y0, y1, 10.17, sx=3.6, sy=3.2)
for xc, yc in ((22.0, 2.5), (32.0, 2.5), (42.0, 2.5), (40.0, -12.0)):
    table_set(xc, yc, Z1, 'x', n=3, l=3.0, w=1.2)
    table_set(xc, yc, Z2, 'x', n=3, l=3.0, w=1.2, group='Upper')

# ----------------------------------------------------------------------------
# 26. Attic (+12.6): STEW 462 Virginia Kelly Karnes Archives and Special Collections in the central HSSE zone
#     (interior_layout.md section 3, hsse_3d_map_2021, PHOTO libblog_hsse_asc_sheet): striped olive / grey carpet,
#     dark wood display cases, cream walls, 2x2 acoustic ceiling with recessed troffers; mechanical attic around
#     it under the hip roof (ea_1945). Room extent, case layout and ceiling height are estimates.
# ----------------------------------------------------------------------------
mat_wave('CarpetStripe', (0.33, 0.33, 0.24), (0.23, 0.24, 0.21), scale=1.05, axis='y', rough=0.95, bump=0.1)
mat_plain('WoodDark', (0.12, 0.07, 0.04), rough=0.45)
AX0, AX1, AY0, AY1, AZC = -40.0, -14.0, -18.5, -1.0, 15.3
box('Attic', 'CarpetStripe', AX0, AX1, AY0, AY1, ZA - 0.03, ZA + 0.006)
for o, f, u0, u1, ops in (('S', AY0, AX0, AX1, [(-28.0, -26.0, ZA, ZA + 2.2)]), ('N', AY1, AX0, AX1, []),
                          ('W', AX0, AY0, AY1, []), ('E', AX1, AY0, AY1, [(-10.5, -9.0, ZA, ZA + 2.2)])):
    wall(o, f, u0, u1, ZA - 0.03, AZC + 0.03, ops, t=0.15, group='Attic', mat='PlasterCream')
box('Attic', 'Acoustic', AX0, AX1, AY0, AY1, AZC, AZC + 0.03)
troffers(AX0 + 0.6, AX1 - 0.6, AY0 + 0.6, AY1 - 0.6, AZC, sx=3.2, sy=2.4)
for i in range(4):                                                                 # glass-topped display cases
    for j in range(2):
        cx, cy = -35.5 + 4.6 * i, -13.0 + 6.0 * j
        box('Attic', 'WoodDark', cx - 1.0, cx + 1.0, cy - 0.45, cy + 0.45, ZA, ZA + 0.9)
        box('Attic', 'Glass', cx - 0.97, cx + 0.97, cy - 0.42, cy + 0.42, ZA + 0.9, ZA + 1.18)
for y0 in (-16.0, -11.0, -6.0):                                                    # wall cases (west)
    box('Attic', 'WoodDark', -39.85, -39.25, y0, y0 + 2.4, ZA, ZA + 0.9)
    box('Attic', 'Glass', -39.82, -39.28, y0 + 0.05, y0 + 2.35, ZA + 0.9, ZA + 2.0)
    box('Attic', 'WoodDark', -39.85, -39.25, y0, y0 + 2.4, ZA + 2.0, ZA + 2.12)
box('Attic', 'Shelf', -38.0, -16.0, -1.6, -1.15, ZA, ZA + 2.2)                      # archive shelving (north)
table_set(-17.2, -9.5, ZA, 'y', n=4, l=3.6, w=1.2, group='Attic')                    # reading table


# ----------------------------------------------------------------------------
# 98. Coplanar twin faces (r03; review_r01 'black vertical seams' at pavilion / fly-tower / foyer corners).
#     Every box() keeps its own 8 vertices, so two solids that share a face plane and face the same way
#     (e.g. a pier flush with a wall face) render as a black z-fight stripe in Cycles. Fix: for each such pair,
#     overlapping > 2 mm in both directions, the smaller face moves 6 mm into its own solid (the larger face
#     becomes the only visible surface); a non-brick face against brick moves 6 mm OUT instead, so stone and
#     finish faces stay visible. Ground-contact bottoms are skipped; up to 6 passes. Offline test on the r02
#     dry run: 16,560 pairs -> 54 left, bounds unchanged.
# ----------------------------------------------------------------------------
def _tw_rect_faces(acc):
    recs = []
    for key, (V, F) in acc.items():
        for fi, f in enumerate(F):
            if len(f) != 4:
                continue
            pts = [V[i] for i in f]
            ax = -1
            for a in range(3):
                if max(p[a] for p in pts) - min(p[a] for p in pts) < 1e-5:
                    ax = a
                    break
            if ax < 0:
                continue
            a1, a2 = (ax + 1) % 3, (ax + 2) % 3
            us = sorted(set(round(p[a1], 5) for p in pts)); vs = sorted(set(round(p[a2], 5) for p in pts))
            if len(us) != 2 or len(vs) != 2:
                continue                                  # not an axis-aligned rectangle
            n = 0.0
            for i in range(4):
                p, q = pts[i], pts[(i + 1) % 4]
                n += (p[a1] - q[a1]) * (p[a2] + q[a2])
            if abs(n) < 1e-12:
                continue
            s = 1 if n > 0 else -1
            c = pts[0][ax]
            if ax == 2 and s < 0 and c < 0.01:
                continue                                  # ground-contact bottom
            recs.append((ax, c, s, us[0], us[1], vs[0], vs[1], key, fi))
    return recs


def _tw_find(acc, min_ov=0.002):
    buckets = {}
    for r in _tw_rect_faces(acc):
        buckets.setdefault((r[0], r[2], int(round(r[1] * 1000))), []).append(r)
    pairs = []
    for rs in buckets.values():
        if len(rs) < 2:
            continue
        rs.sort(key=lambda r: r[3])
        for i in range(len(rs)):
            ri = rs[i]
            for j in range(i + 1, len(rs)):
                rj = rs[j]
                if rj[3] >= ri[4] - min_ov:
                    break
                du = min(ri[4], rj[4]) - max(ri[3], rj[3])
                dv = min(ri[6], rj[6]) - max(ri[5], rj[5])
                if du > min_ov and dv > min_ov:
                    pairs.append((ri, rj, du * dv))
    return pairs


def _tw_extents(V, F):
    """Per-vertex solid id (union-find over faces) and per-solid [min xyz, max xyz]."""
    par = list(range(len(V)))

    def fnd(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    for f in F:
        r0 = fnd(f[0])
        for k in f[1:]:
            rk = fnd(k)
            if rk != r0:
                par[rk] = r0
    comp = [fnd(i) for i in range(len(V))]
    ext = {}
    for i, c in enumerate(comp):
        v = V[i]
        e = ext.get(c)
        if e is None:
            ext[c] = [list(v), list(v)]
        else:
            for a in range(3):
                if v[a] < e[0][a]:
                    e[0][a] = v[a]
                if v[a] > e[1][a]:
                    e[1][a] = v[a]
    return comp, ext


def resolve_twins(acc, eps=0.006, passes=6):
    log = []
    for _p in range(passes):
        pairs = _tw_find(acc)
        log.append(len(pairs))
        if not pairs:
            break
        moved = set()
        ext_cache = {}
        for ri, rj, ov in pairs:
            ai = (ri[4] - ri[3]) * (ri[6] - ri[5]); aj = (rj[4] - rj[3]) * (rj[6] - rj[5])
            small, big = (ri, rj) if (ai < aj or (ai == aj and (str(ri[7]), ri[8]) > (str(rj[7]), rj[8]))) else (rj, ri)
            sign = -1.0                                   # into the solid
            if big[7][1] == 'Brick' and small[7][1] != 'Brick':
                sign = 1.0                                # keep the finish / stone face: push it out
            fk = (small[7], small[8])
            if fk in moved or (big[7], big[8]) in moved:
                continue
            moved.add(fk)
            V, F = acc[small[7]]
            if small[7] not in ext_cache:
                ext_cache[small[7]] = _tw_extents(V, F)
            comp, ext = ext_cache[small[7]]
            ax, s = small[0], small[2]
            e = ext[comp[F[small[8]][0]]]
            dep = e[1][ax] - e[0][ax]
            d = eps if (sign > 0 or dep < 1e-6) else min(eps, dep / 3.0)
            for vi in F[small[8]]:
                v = list(V[vi]); v[ax] += sign * s * d; V[vi] = tuple(v)
    return log


REP['twin_passes'] = resolve_twins(ACC)


# ----------------------------------------------------------------------------
# 99. Export: accumulator -> one mesh object per (group, material), parented to the root at identity;
#     purge orphans, pack, save compressed to --out; write the build report (counts, bounds, seats, moves).
# ----------------------------------------------------------------------------
assert ROOT.matrix_world == Matrix.Identity(4), 'asset root must stay at identity'
_missing = sorted({mk for (_g, mk) in ACC if mk not in MATS})
assert not _missing, 'undefined material keys: %s' % _missing
GROUP_FACES = {}
for (_g, _mk) in sorted(ACC):
    _V, _F = ACC[(_g, _mk)]
    if not _F:
        continue
    _name = 'STW2_%s_%s' % (_g, _mk)
    _me = bpy.data.meshes.new(_name)
    _me.from_pydata([tuple(v) for v in _V], [], [tuple(f) for f in _F])
    _me.validate(clean_customdata=False)
    _me.update()
    _me.materials.append(MATS[_mk])
    _ob = bpy.data.objects.new(_name, _me)
    COL.objects.link(_ob)
    _ob.parent = ROOT
    _ob.matrix_parent_inverse = Matrix.Identity(4)
    REP['created_objects'] += 1
    GROUP_FACES[_g] = GROUP_FACES.get(_g, 0) + len(_me.polygons)
REP['group_faces'] = GROUP_FACES

for _lib in list(bpy.data.libraries):
    bpy.data.libraries.remove(_lib)
try:
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
except Exception as exc:  # older API: manual sweep
    REP['notes'].append('orphans_purge fallback: %s' % exc)
    for _blk in (bpy.data.meshes, bpy.data.materials, bpy.data.node_groups, bpy.data.images, bpy.data.lights):
        for _d in list(_blk):
            if _d.users == 0:
                _blk.remove(_d)
try:
    bpy.ops.file.pack_all()
except Exception as exc:
    REP['notes'].append('pack_all: %s' % exc)

# ---- report: counts, world bounds, out-of-bounds / below-grade check ----
bpy.context.view_layer.update()
_lo = [1e9, 1e9, 1e9]; _hi = [-1e9, -1e9, -1e9]
_nv = _nf = _nmesh = _nlight = 0
_oob = []
for _ob in COL.all_objects:
    if _ob.type == 'LIGHT':
        _nlight += 1
    if _ob.type != 'MESH' or _ob.data is None:
        continue
    _nmesh += 1
    _nv += len(_ob.data.vertices); _nf += len(_ob.data.polygons)
    _mw = _ob.matrix_world
    _pts = [_mw @ Vector(c) for c in _ob.bound_box]
    _a = [min(p[i] for p in _pts) for i in range(3)]
    _b = [max(p[i] for p in _pts) for i in range(3)]
    for i in range(3):
        _lo[i] = min(_lo[i], _a[i]); _hi[i] = max(_hi[i], _b[i])
    if _a[0] < -74.335 - 1e-3 or _b[0] > 74.65 + 1e-3 or _a[1] < -60.375 - 1e-3 or _b[1] > 60.375 + 1e-3 \
            or _a[2] < -1e-3:
        _oob.append({'name': _ob.name, 'min': [round(v, 3) for v in _a], 'max': [round(v, 3) for v in _b]})
REP['lights'] = sorted([_ob.name, _ob.data.type, round(_ob.data.energy, 1), [round(v, 2) for v in _ob.matrix_world.translation]]
                       for _ob in COL.all_objects if _ob.type == 'LIGHT')
_em = {}
for _ob in COL.all_objects:
    if _ob.type != 'MESH' or _ob.name.startswith('STW2_'):
        continue
    for _ms in _ob.material_slots:
        _m = _ms.material
        if _m is None or not _m.use_nodes or _m.name in _em:
            continue
        for _n in _m.node_tree.nodes:
            if _n.type == 'EMISSION' or (_n.type == 'BSDF_PRINCIPLED' and 'Emission Strength' in _n.inputs):
                _s = _n.inputs['Strength' if _n.type == 'EMISSION' else 'Emission Strength'].default_value
                if _s > 0:
                    _em[_m.name] = max(_em.get(_m.name, 0.0), round(float(_s), 2))
REP['first_pass_emitters'] = _em
REP.update({
    'collection_objects': len(COL.all_objects), 'mesh_objects': _nmesh, 'light_objects': _nlight,
    'vertices': _nv, 'faces': _nf, 'bbox_min': [round(v, 3) for v in _lo], 'bbox_max': [round(v, 3) for v in _hi],
    'out_of_bounds': _oob[:50], 'out_of_bounds_count': len(_oob),
    'materials_stewart2': sorted(m.name for m in bpy.data.materials if m.name.startswith('Stewart2_')),
    'libraries': len(bpy.data.libraries),
})
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
with open(OUT, 'rb') as fh:
    _data = fh.read()
REP['output'] = OUT
REP['output_sha256'] = hashlib.sha256(_data).hexdigest()
REP['output_bytes'] = len(_data)
if REPORT:
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, 'w', encoding='utf-8') as fh:
        json.dump(REP, fh, indent=1, sort_keys=True)
print('BUILD_OK objects=%d meshes=%d verts=%d faces=%d bytes=%d oob=%d sha=%s' % (
    len(COL.all_objects), _nmesh, _nv, _nf, len(_data), len(_oob), REP['output_sha256']))
