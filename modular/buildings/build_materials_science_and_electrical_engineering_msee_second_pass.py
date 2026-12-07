"""MSEE second-pass builder (Rossen next30 batch).

Run headless through the throttled wrapper, on the exact r00 baseline copy:
  python audit/second_pass_rossen_next30/tools/run_blender.py --building materials_science_and_electrical_engineering_msee -- \
      <cache>/assets/r00_baseline_c43c7459528f.blend --python modular/buildings/build_materials_science_and_electrical_engineering_msee_second_pass.py -- \
      --out <abs asset path> --log <abs builder_log.json> --rev r01

What it does (deterministic):
  * verifies the opened base file SHA-256 (r00 = c43c7459...8701),
  * keeps the Asset_ collection, the scene and the official GIS shell (wire, not rendered),
  * removes every first-pass object (logged by prefix, with the old->new interior mapping),
  * rebuilds the exterior from the measured SW schedule (dossier, second-pass section) and the
    LiDAR roof spec, and a full estimated interior (research/.../interior_layout.md),
  * saves compressed to --out and writes a JSON log.
Frame F'': X'' along the long axis (+ = SE, bay 1 at the NW end), Y' across (+ = NE). The affine map
local = O + X''*a + Y'*b is fitted to the GIS shell corners, so walls sit exactly on the GIS ring.
"""
import bpy, bmesh, sys, os, json, math, hashlib, argparse, time
from mathutils import Vector, Matrix

BASE_SHA = 'c43c7459528fc5858842823ca3d45ecc518413f1bf4acff0b197bb48586e8701'
BID = 'materials_science_and_electrical_engineering_msee'
COL = 'Asset_' + BID
SHELL = BID + '_official_GIS_shell'
PFX = 'MSEE2_'

# ---------------------------------------------------------------- dimensions (metres)
L, D = 37.5, 17.335          # half length (X'') and half depth (Y') of the wall line
T = 0.45                     # exterior wall thickness
BAY = 3.71                   # bay pitch; bay k (1..18) centre = (k-9.5)*BAY
SET = 0.14                   # window glass/frame setback from the outer face
EAVE_P = 0.70                # eave overhang (LiDAR 0.43-0.9, mean used)
Z_EAVE, Z_RIDGE, Z_DECK = 15.45, 18.69, 15.42
RIDGE_X, RIDGE_Y = 31.0, 10.75
LV = {'SB': -11.70, 'B': -4.85, '1F': 0.0, '2F': 6.31, '3F': 10.79, 'R': 15.27}
SLAB = 0.30
CEIL = {'B': -1.55, '1F': 3.60, '2F': 9.31, '3F': 13.64}   # suspended ceiling heights (estimates)
IN_Y = D - T                 # inner face |Y'| = 16.885
IN_X = L - T                 # inner face |X''| = 37.05
CY = 1.25                    # corridor half width


def bayc(k):
    return (k - 9.5) * BAY


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for blk in iter(lambda: f.read(1 << 20), b''):
            h.update(blk)
    return h.hexdigest()


def parse():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--log', required=True)
    ap.add_argument('--rev', default='r01')
    ap.add_argument('--skip-sha', action='store_true')
    return ap.parse_args(argv)


LOG = {'building_id': BID, 'started': time.strftime('%Y-%m-%dT%H:%M:%S'), 'warnings': []}

# ---------------------------------------------------------------- frame from the GIS shell
FR = {}


def fit_frame(shell):
    mw = shell.matrix_world
    pts = [mw @ v.co for v in shell.data.vertices]
    zmin = min(p.z for p in pts)
    ring = [p for p in pts if p.z < zmin + 0.05]
    ah = Vector((0.632, -0.775)); bh = Vector((0.775, 0.632))

    def corner(sp, sq):
        return max(ring, key=lambda p: sp * (p.x * ah.x + p.y * ah.y) + sq * (p.x * bh.x + p.y * bh.y))
    W, S, E, N = corner(-1, -1), corner(1, -1), corner(1, 1), corner(-1, 1)
    a = ((S - W) + (E - N)) / (4 * L)
    b = ((N - W) + (E - S)) / (4 * D)
    O = (W + N + E + S) / 4
    FR['a'] = (a.x, a.y); FR['b'] = (b.x, b.y); FR['O'] = (O.x, O.y)
    FR['ang'] = math.atan2(a.y, a.x)
    FR['corners'] = {k: [round(v.x, 4), round(v.y, 4)] for k, v in zip('WSEN', (W, S, E, N))}
    FR['zmin_shell'] = zmin
    # residual of the parallelogram fit
    res = 0.0
    for c, (sx, sy) in zip((W, S, E, N), ((-1, -1), (1, -1), (1, 1), (-1, 1))):
        q = loc(sx * L, sy * D)
        res = max(res, math.hypot(q[0] - c.x, q[1] - c.y))
    FR['corner_fit_residual_m'] = res
    return FR


def loc(x, y):
    a, b, O = FR['a'], FR['b'], FR['O']
    return (O[0] + x * a[0] + y * b[0], O[1] + x * a[1] + y * b[1])


def P(x, y, z):
    u = loc(x, y)
    return (u[0], u[1], z)


# ---------------------------------------------------------------- materials (procedural only)
MATS = {}


def srgb(c):
    def f(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), 1.0)


def new_mat(name):
    m = bpy.data.materials.new(PFX + name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); out.location = (600, 0)
    MATS[name] = m
    return m, nt, out


def principled(nt, color, rough=0.6, metal=0.0, spec=0.5):
    p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    p.inputs['Base Color'].default_value = color
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    for nm in ('Specular IOR Level', 'Specular'):
        if nm in p.inputs:
            p.inputs[nm].default_value = spec
            break
    return p


def uvnode(nt):
    t = nt.nodes.new('ShaderNodeTexCoord')
    return t.outputs['UV']


def ramp(nt, fac_socket, c0, c1, p0=0.0, p1=1.0):
    r = nt.nodes.new('ShaderNodeValToRGB')
    e = r.color_ramp.elements
    e[0].position = p0; e[0].color = c0
    e[1].position = p1; e[1].color = c1
    nt.links.new(fac_socket, r.inputs['Fac'])
    return r.outputs['Color']


def noise(nt, vec, scale, detail=3.0):
    n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = scale
    n.inputs['Detail'].default_value = detail
    if vec is not None:
        nt.links.new(vec, n.inputs['Vector'])
    return n


def bump(nt, height_socket, strength=0.3, dist=0.01):
    b = nt.nodes.new('ShaderNodeBump')
    b.inputs['Strength'].default_value = strength
    if 'Distance' in b.inputs:
        b.inputs['Distance'].default_value = dist
    nt.links.new(height_socket, b.inputs['Height'])
    return b.outputs['Normal']


def mat_simple(name, rgb, rough=0.6, metal=0.0, nscale=0.0, nvar=0.0, spec=0.5):
    m, nt, out = new_mat(name)
    col = srgb(rgb)
    p = principled(nt, col, rough, metal, spec)
    if nscale > 0:
        n = noise(nt, uvnode(nt), nscale)
        c0 = tuple(max(0.0, c * (1 - nvar)) for c in col[:3]) + (1,)
        c1 = tuple(min(1.0, c * (1 + nvar)) for c in col[:3]) + (1,)
        nt.links.new(ramp(nt, n.outputs['Fac'], c0, c1, 0.3, 0.7), p.inputs['Base Color'])
    nt.links.new(p.outputs['BSDF'], out.inputs['Surface'])
    return m


def mat_brick(name, c_a, c_b, mortar, width=0.2032, height=0.0677, msize=0.0095, soldier=False):
    m, nt, out = new_mat(name)
    uv = uvnode(nt)
    if soldier:   # soldier course: bricks stand on end -> swap axes
        sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(uv, sep.inputs[0])
        com = nt.nodes.new('ShaderNodeCombineXYZ')
        nt.links.new(sep.outputs['Y'], com.inputs['X']); nt.links.new(sep.outputs['X'], com.inputs['Y'])
        uv = com.outputs[0]
    br = nt.nodes.new('ShaderNodeTexBrick')
    br.offset = 0.5; br.offset_frequency = 2
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Mortar Size'].default_value = msize
    br.inputs['Mortar Smooth'].default_value = 0.1
    br.inputs['Bias'].default_value = 0.0
    br.inputs['Brick Width'].default_value = width
    br.inputs['Row Height'].default_value = height
    nt.links.new(uv, br.inputs['Vector'])
    n = noise(nt, uv, 2.0, 2.0)
    nt.links.new(ramp(nt, n.outputs['Fac'], srgb(c_a), srgb(c_b), 0.35, 0.65), br.inputs['Color1'])
    n2 = noise(nt, uv, 7.0, 2.0)
    nt.links.new(ramp(nt, n2.outputs['Fac'], srgb(c_b), srgb(c_a), 0.3, 0.7), br.inputs['Color2'])
    br.inputs['Mortar'].default_value = srgb(mortar)
    p = principled(nt, srgb(c_a), 0.85, 0.0, 0.3)
    nt.links.new(br.outputs['Color'], p.inputs['Base Color'])
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'
    inv.inputs[0].default_value = 1.0; nt.links.new(br.outputs['Fac'], inv.inputs[1])
    nt.links.new(bump(nt, inv.outputs[0], 0.25, 0.005), p.inputs['Normal'])
    nt.links.new(p.outputs['BSDF'], out.inputs['Surface'])
    return m


def mat_tile(name):
    """Terracotta barrel tile: colour variation + course shadow lines along the slope (UV v)."""
    m, nt, out = new_mat(name)
    uv = uvnode(nt)
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(uv, sep.inputs[0])
    w = nt.nodes.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'
    try:
        w.bands_direction = 'Y'
    except Exception:
        pass
    w.inputs['Scale'].default_value = 1.0 / 0.36
    w.inputs['Distortion'].default_value = 0.0
    nt.links.new(uv, w.inputs['Vector'])
    n = noise(nt, uv, 0.9, 3.0)
    base = ramp(nt, n.outputs['Fac'], srgb((172, 62, 40)), srgb((205, 84, 52)), 0.3, 0.7)
    p = principled(nt, srgb((190, 70, 45)), 0.62, 0.0, 0.45)
    # darken the lower lip of each course
    cr = nt.nodes.new('ShaderNodeValToRGB')
    e = cr.color_ramp.elements
    e[0].position = 0.0; e[0].color = (0.55, 0.55, 0.55, 1)
    e[1].position = 0.18; e[1].color = (1, 1, 1, 1)
    nt.links.new(w.outputs['Fac'], cr.inputs['Fac'])
    mul = nt.nodes.new('ShaderNodeVectorMath'); mul.operation = 'MULTIPLY'
    nt.links.new(base, mul.inputs[0]); nt.links.new(cr.outputs['Color'], mul.inputs[1])
    nt.links.new(mul.outputs[0], p.inputs['Base Color'])
    nt.links.new(p.outputs['BSDF'], out.inputs['Surface'])
    return m


def mat_glass(name, tint=0.42, refl_lo=0.10, refl_hi=0.75, col=(0.36, 0.41, 0.47)):
    """Thin architectural glass: Transparent (tinted) mixed with a dark glossy Principled by facing angle."""
    m, nt, out = new_mat(name)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    tr.inputs['Color'].default_value = (col[0] * tint / 0.4, col[1] * tint / 0.4, col[2] * tint / 0.4, 1)
    p = principled(nt, (0.010, 0.012, 0.016, 1), 0.04, 0.0, 0.9)
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    f = ramp(nt, lw.outputs['Facing'], (refl_lo, refl_lo, refl_lo, 1), (refl_hi, refl_hi, refl_hi, 1))
    mx = nt.nodes.new('ShaderNodeMixShader')
    bw = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(f, bw.inputs[0])
    nt.links.new(bw.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(p.outputs['BSDF'], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    try:
        m.blend_method = 'BLEND'
    except Exception:
        pass
    return m


def mat_emit(name, rgb, strength):
    m, nt, out = new_mat(name)
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = srgb(rgb); e.inputs['Strength'].default_value = strength
    nt.links.new(e.outputs[0], out.inputs['Surface'])
    return m


def mat_grid(name, tile_rgb, grid_rgb, w, h, gsize=0.022, rough=0.8):
    """Square lay-in ceiling / tile floor grid via an unstaggered Brick texture."""
    m, nt, out = new_mat(name)
    uv = uvnode(nt)
    br = nt.nodes.new('ShaderNodeTexBrick')
    br.offset = 0.0; br.offset_frequency = 1
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Mortar Size'].default_value = gsize
    br.inputs['Mortar Smooth'].default_value = 0.0
    br.inputs['Brick Width'].default_value = w
    br.inputs['Row Height'].default_value = h
    br.inputs['Color1'].default_value = srgb(tile_rgb)
    br.inputs['Color2'].default_value = srgb(tuple(c * 0.97 for c in tile_rgb))
    br.inputs['Mortar'].default_value = srgb(grid_rgb)
    nt.links.new(uv, br.inputs['Vector'])
    p = principled(nt, srgb(tile_rgb), rough, 0.0, 0.4)
    nt.links.new(br.outputs['Color'], p.inputs['Base Color'])
    nt.links.new(p.outputs['BSDF'], out.inputs['Surface'])
    return m


def build_materials():
    mat_brick('brick', (138, 72, 56), (112, 60, 48), (150, 138, 124))
    mat_brick('brick_soldier', (132, 68, 52), (108, 57, 46), (150, 138, 124), soldier=True)
    mat_simple('stone', (214, 204, 184), 0.7, nscale=3.0, nvar=0.06)
    mat_simple('stone_int', (222, 212, 192), 0.45, nscale=2.0, nvar=0.05)      # interior limestone cladding
    mat_tile('tile')
    mat_simple('tile_cap', (180, 66, 44), 0.6, nscale=1.5, nvar=0.12)
    mat_glass('glass')
    mat_glass('glass_door', tint=0.5, refl_lo=0.08, refl_hi=0.6)
    mat_simple('spandrel', (28, 30, 34), 0.15, spec=0.8)
    mat_simple('bronze', (52, 43, 34), 0.38, 0.6)
    mat_simple('fascia', (46, 40, 34), 0.45, 0.4)
    mat_simple('soffit', (70, 62, 52), 0.8)
    mat_simple('modillion', (226, 216, 192), 0.6)
    mat_simple('gutter', (120, 128, 118), 0.4, 0.5)
    mat_simple('membrane', (176, 178, 176), 0.85, nscale=4.0, nvar=0.05)
    mat_simple('panel_metal', (168, 172, 172), 0.45, 0.5)
    mat_simple('roof_white', (214, 216, 214), 0.7)
    mat_simple('mech_grey', (150, 154, 156), 0.5, 0.4)
    mat_simple('concrete', (150, 148, 142), 0.9, nscale=6.0, nvar=0.08)
    mat_simple('paint_cream', (226, 218, 198), 0.75)
    mat_simple('paint_bluegrey', (98, 112, 126), 0.7)
    mat_simple('paint_charcoal', (58, 58, 60), 0.75)
    mat_simple('paint_maroon', (110, 30, 38), 0.7)
    mat_simple('paint_white', (236, 236, 232), 0.6)
    mat_simple('ceiling_dark', (40, 40, 44), 0.8)
    mat_grid('ceiling_tile', (232, 230, 222), (190, 190, 186), 1.2192, 0.6096)
    mat_grid('vct', (206, 200, 186), (176, 170, 158), 0.3048, 0.3048, 0.004, 0.35)
    mat_grid('terrazzo', (196, 190, 178), (150, 146, 138), 1.2, 1.2, 0.006, 0.25)
    mat_simple('carpet_grey', (92, 94, 98), 0.95, nscale=40.0, nvar=0.12)
    mat_simple('carpet_blue', (52, 62, 86), 0.95, nscale=40.0, nvar=0.12)
    mat_simple('wood', (150, 98, 58), 0.45, nscale=8.0, nvar=0.15)
    mat_simple('wood_warm', (168, 112, 66), 0.4, nscale=6.0, nvar=0.12)
    mat_simple('steel', (180, 182, 184), 0.25, 1.0)
    mat_simple('brushed_metal', (200, 202, 204), 0.3, 1.0)
    mat_simple('white_table', (240, 240, 236), 0.35)
    mat_simple('chair_grey', (88, 90, 94), 0.6)
    mat_simple('seat_blue', (40, 82, 150), 0.7)
    mat_simple('lounge_red', (176, 36, 36), 0.75)
    mat_simple('black_plastic', (22, 22, 24), 0.5)
    mat_simple('whiteboard', (244, 244, 244), 0.15)
    mat_simple('screen', (230, 232, 236), 0.9)
    mat_simple('lab_top', (24, 26, 28), 0.3)
    mat_simple('pipe_insul', (210, 210, 204), 0.7)
    mat_simple('equip_green', (78, 112, 92), 0.45, 0.3)
    mat_simple('elevator', (170, 172, 172), 0.3, 0.9)
    mat_emit('troffer', (255, 250, 238), 1.2)
    mat_emit('led_strip', (255, 248, 236), 3.0)
    mat_emit('screen_lit', (205, 220, 255), 0.6)
