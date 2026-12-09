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
# r02: SB and B are fully below grade -> documented in interior_layout.md, NOT modelled (brief 1.5 below-grade rule:
# sp_render.add_ground puts SP_Ground at the asset's lowest z).  Their values are kept only for that record.
GRADE = 0.0                  # nothing in the asset may go below GRADE - 0.02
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


def mat_stone(name, rgb, rough=0.68, macro_scale=0.45, fine_scale=4.2, var=0.10):
    """r05: variegated warm Indiana limestone ashlar with subtle block-to-block variation,
    macro/fine noise, and micro-bump so stringcourses and lintels read like cut stone at all distances."""
    m, nt, out = new_mat(name)
    uv = uvnode(nt)
    col = srgb(rgb)
    n1 = noise(nt, uv, macro_scale, 3.0)
    n2 = noise(nt, uv, fine_scale, 4.0)
    br = nt.nodes.new('ShaderNodeTexBrick')
    br.offset = 0.5; br.offset_frequency = 2
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Brick Width'].default_value = 1.25
    br.inputs['Row Height'].default_value = 0.45
    br.inputs['Mortar Size'].default_value = 0.004
    br.inputs['Mortar Smooth'].default_value = 0.5
    c_lo = tuple(max(0.0, c * (1.0 - var)) for c in col[:3]) + (1.0,)
    c_hi = tuple(min(1.0, c * (1.0 + var)) for c in col[:3]) + (1.0,)
    c_mt = tuple(max(0.0, c * 0.86) for c in col[:3]) + (1.0,)
    nt.links.new(uv, br.inputs['Vector'])
    nt.links.new(ramp(nt, n1.outputs['Fac'], c_lo, c_hi, 0.22, 0.78), br.inputs['Color1'])
    nt.links.new(ramp(nt, n2.outputs['Fac'], c_hi, c_lo, 0.25, 0.75), br.inputs['Color2'])
    br.inputs['Mortar'].default_value = c_mt
    p = principled(nt, col, rough, 0.0, 0.42)
    nt.links.new(br.outputs['Color'], p.inputs['Base Color'])
    nt.links.new(bump(nt, n2.outputs['Fac'], 0.07, 0.004), p.inputs['Normal'])
    nt.links.new(p.outputs['BSDF'], out.inputs['Surface'])
    return m


def mat_brick(name, c_a, c_b, mortar, width=0.2032, height=0.0677, msize=0.0085, soldier=False, c_c=None):
    """r05: rich multi-tone variegated Purdue russet-red brick with medium + macro patch weathering
    so both close-ups and full-elevation renders (M01, DD19) display authentic masonry warmth."""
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
    br.inputs['Mortar Smooth'].default_value = 0.28
    br.inputs['Bias'].default_value = 0.0
    br.inputs['Brick Width'].default_value = width
    br.inputs['Row Height'].default_value = height
    nt.links.new(uv, br.inputs['Vector'])
    c_mid = c_c or tuple(int((a + b) * 0.44) for a, b in zip(c_a, c_b))
    n1 = noise(nt, uv, 1.35, 3.0)
    r1 = nt.nodes.new('ShaderNodeValToRGB')
    e1 = r1.color_ramp.elements
    e1[0].position = 0.22; e1[0].color = srgb(c_mid)
    e1[1].position = 0.76; e1[1].color = srgb(c_a)
    e1m = e1.new(0.48); e1m.color = srgb(c_b)
    nt.links.new(n1.outputs['Fac'], r1.inputs['Fac'])
    nt.links.new(r1.outputs['Color'], br.inputs['Color1'])
    n2 = noise(nt, uv, 6.5, 3.0)
    r2 = nt.nodes.new('ShaderNodeValToRGB')
    e2 = r2.color_ramp.elements
    e2[0].position = 0.24; e2[0].color = srgb(c_b)
    e2[1].position = 0.78; e2[1].color = srgb(c_a)
    e2m = e2.new(0.50); e2m.color = srgb(c_mid)
    nt.links.new(n2.outputs['Fac'], r2.inputs['Fac'])
    nt.links.new(r2.outputs['Color'], br.inputs['Color2'])
    br.inputs['Mortar'].default_value = srgb(mortar)
    # multi-scale macro weathering across large wall expanses so elevation views show warm russet depth
    nm = noise(nt, uv, 0.22, 3.0)
    wfac = ramp(nt, nm.outputs['Fac'], (0.84, 0.82, 0.81, 1.0), (1.16, 1.11, 1.07, 1.0), 0.22, 0.78)
    mul = nt.nodes.new('ShaderNodeVectorMath'); mul.operation = 'MULTIPLY'
    nt.links.new(br.outputs['Color'], mul.inputs[0]); nt.links.new(wfac, mul.inputs[1])
    p = principled(nt, srgb(c_a), 0.84, 0.0, 0.28)
    nt.links.new(mul.outputs[0], p.inputs['Base Color'])
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'
    inv.inputs[0].default_value = 1.0; nt.links.new(br.outputs['Fac'], inv.inputs[1])
    nt.links.new(bump(nt, inv.outputs[0], 0.18, 0.004), p.inputs['Normal'])
    nt.links.new(p.outputs['BSDF'], out.inputs['Surface'])
    return m


def mat_tile(name):
    """r04: weathered muted brown-terracotta barrel tile (DD19 / Esri z20 calibrated) with multi-scale
    tile-to-tile tonal variation and course shadow lines along the slope (UV v)."""
    m, nt, out = new_mat(name)
    uv = uvnode(nt)
    w = nt.nodes.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'
    try:
        w.bands_direction = 'Y'
    except Exception:
        pass
    w.inputs['Scale'].default_value = 1.0 / 0.36
    w.inputs['Distortion'].default_value = 0.0
    nt.links.new(uv, w.inputs['Vector'])
    n_fine = noise(nt, uv, 2.2, 3.5)
    n_mac = noise(nt, uv, 0.38, 2.5)
    mix = nt.nodes.new('ShaderNodeMix')
    mix.data_type = 'FLOAT'
    mix.inputs['Factor'].default_value = 0.42
    nt.links.new(n_fine.outputs['Fac'], mix.inputs['A'])
    nt.links.new(n_mac.outputs['Fac'], mix.inputs['B'])
    base = ramp(nt, mix.outputs['Result'], srgb((128, 60, 44)), srgb((156, 76, 54)), 0.25, 0.75)
    p = principled(nt, srgb((142, 68, 49)), 0.70, 0.0, 0.38)
    # darken the lower lip of each course subtly
    cr = nt.nodes.new('ShaderNodeValToRGB')
    e = cr.color_ramp.elements
    e[0].position = 0.0; e[0].color = (0.68, 0.68, 0.68, 1)
    e[1].position = 0.18; e[1].color = (1, 1, 1, 1)
    nt.links.new(w.outputs['Fac'], cr.inputs['Fac'])
    mul = nt.nodes.new('ShaderNodeVectorMath'); mul.operation = 'MULTIPLY'
    nt.links.new(base, mul.inputs[0]); nt.links.new(cr.outputs['Color'], mul.inputs[1])
    nt.links.new(mul.outputs[0], p.inputs['Base Color'])
    nt.links.new(p.outputs['BSDF'], out.inputs['Surface'])
    return m


def mat_glass(name, tint=0.42, refl_lo=0.16, refl_hi=0.85, col=(0.36, 0.41, 0.47)):
    """Thin architectural glass (r02): Transparent (tinted) mixed with a near-mirror (metallic Principled,
    reflectance ~0.9) by facing angle, so the pane reflects ~14% of the sky head-on and ~75% at grazing
    (M04 / M01 show sky-reflective glazing; r01 used a black glossy layer that read as dark holes)."""
    m, nt, out = new_mat(name)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    tr.inputs['Color'].default_value = (col[0] * tint / 0.4, col[1] * tint / 0.4, col[2] * tint / 0.4, 1)
    p = principled(nt, (0.90, 0.91, 0.92, 1), 0.04, 1.0, 0.5)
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


def emit_strength(nt, strength, through_glass=0.2):
    """r02: emission strength socket.  Rays that already crossed a glazing pane (Light Path 'Transparent Depth'
    >= 1; the glass is a Transparent/mirror mix) get `through_glass` x the strength.  This approximates the
    exposure gap between daylight exterior photos (lit fixtures read only faintly through the windows) and
    interior photos, so fixtures neither glare through the facade nor leave interior views dark."""
    lp = nt.nodes.new('ShaderNodeLightPath')
    mn = nt.nodes.new('ShaderNodeMath'); mn.operation = 'MINIMUM'; mn.inputs[1].default_value = 1.0
    nt.links.new(lp.outputs['Transparent Depth'], mn.inputs[0])
    ma = nt.nodes.new('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'
    nt.links.new(mn.outputs[0], ma.inputs[0])
    ma.inputs[1].default_value = strength * (through_glass - 1.0)
    ma.inputs[2].default_value = strength
    return ma.outputs[0]


def mat_emit(name, rgb, strength):
    m, nt, out = new_mat(name)
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = srgb(rgb)
    nt.links.new(emit_strength(nt, strength), e.inputs['Strength'])
    nt.links.new(e.outputs[0], out.inputs['Surface'])
    return m


def mat_screen(name, bg, fg, strength, row=0.065, word=0.30, gap=0.026):
    """r02: lit display with procedural text rows (Brick texture: rows = lines, bricks = words of varying
    emphasis, mortar = background); used for the lobby directory and the Rice studio display."""
    m, nt, out = new_mat(name)
    br = nt.nodes.new('ShaderNodeTexBrick')
    br.offset = 0.37; br.offset_frequency = 1
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Mortar Size'].default_value = gap
    br.inputs['Mortar Smooth'].default_value = 0.0
    br.inputs['Bias'].default_value = -0.2
    br.inputs['Brick Width'].default_value = word
    br.inputs['Row Height'].default_value = row
    br.inputs['Color1'].default_value = srgb(fg)
    br.inputs['Color2'].default_value = srgb(bg)
    br.inputs['Mortar'].default_value = srgb(bg)
    nt.links.new(uvnode(nt), br.inputs['Vector'])
    e = nt.nodes.new('ShaderNodeEmission')
    nt.links.new(br.outputs['Color'], e.inputs['Color'])
    nt.links.new(emit_strength(nt, strength), e.inputs['Strength'])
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


def mat_lantern(name):
    """r04: frosted daylight sconce diffuser (warm cream glass with subtle 0.15 emission so lanterns
    read naturally in neutral daylight instead of glowing like bright yellow cubes)."""
    m, nt, out = new_mat(name)
    p = principled(nt, srgb((236, 228, 208)), 0.24, 0.0, 0.5)
    if 'Emission Color' in p.inputs:
        p.inputs['Emission Color'].default_value = srgb((255, 232, 192))
        p.inputs['Emission Strength'].default_value = 0.15
    nt.links.new(p.outputs['BSDF'], out.inputs['Surface'])
    return m


def mat_ring_opal(name):
    """r05: soft opal-acrylic chandelier diffuser — shows subtle 3D curvature & shading instead of flat clipped white."""
    m, nt, out = new_mat(name)
    p = principled(nt, srgb((248, 244, 236)), 0.32, 0.0, 0.45)
    if 'Emission Color' in p.inputs:
        p.inputs['Emission Color'].default_value = srgb((255, 244, 224))
        nt.links.new(emit_strength(nt, 1.15, through_glass=0.25), p.inputs['Emission Strength'])
    nt.links.new(p.outputs['BSDF'], out.inputs['Surface'])
    return m


def build_materials():
    mat_brick('brick', (168, 84, 54), (130, 63, 42), (164, 154, 140), c_c=(96, 48, 35))  # r05: warmer variegated Purdue russet-red brick
    mat_brick('brick_soldier', (158, 78, 50), (122, 59, 40), (164, 154, 140), soldier=True, c_c=(92, 46, 34))
    mat_stone('stone', (210, 198, 174), 0.70, var=0.10)
    mat_stone('stone_int', (220, 209, 188), 0.48, var=0.06)                     # interior limestone cladding
    mat_tile('tile')
    mat_simple('tile_cap', (138, 64, 46), 0.68, nscale=1.5, nvar=0.14)
    mat_glass('glass')
    mat_glass('glass_door', tint=0.35, refl_lo=0.18, refl_hi=0.82, col=(0.28, 0.33, 0.39))      # r05: realistic bronze-tinted ext door glass
    mat_glass('glass_vestibule', tint=0.58, refl_lo=0.10, refl_hi=0.38, col=(0.56, 0.62, 0.68)) # r05: interior vestibule glass (no sky blowout)
    mat_glass('glass_interior', tint=0.86, refl_lo=0.04, refl_hi=0.22, col=(0.88, 0.92, 0.94))  # r04: clear Starbucks/balustrade glass
    mat_lantern('lantern_glass')                                                # r04: natural daylight sconce diffuser
    mat_simple('fan_white', (226, 227, 222), 0.4)                              # r02: painted fanlight bars (M01/M04)
    mat_simple('spandrel', (28, 30, 34), 0.15, spec=0.8)
    mat_simple('bronze', (52, 43, 34), 0.38, 0.6)
    mat_simple('fascia', (46, 40, 34), 0.45, 0.4)
    mat_simple('soffit', (70, 62, 52), 0.8)
    mat_simple('modillion', (224, 214, 190), 0.6)
    mat_simple('gutter', (120, 128, 118), 0.4, 0.5)
    mat_simple('membrane', (176, 178, 176), 0.85, nscale=4.0, nvar=0.05)
    mat_simple('panel_metal', (178, 182, 182), 0.45, 0.5)
    mat_simple('roof_white', (214, 216, 214), 0.7)
    mat_simple('mech_grey', (154, 158, 160), 0.5, 0.4)
    mat_simple('concrete', (150, 148, 142), 0.9, nscale=6.0, nvar=0.08)
    mat_simple('paint_cream', (226, 218, 198), 0.75)
    mat_simple('paint_bluegrey', (182, 195, 206), 0.68)                        # r05: lighter cool blue-grey (ECE2019_BROWN)
    mat_simple('paint_plum', (148, 48, 102), 0.68)                             # r05: brighter raspberry-plum band (ECE2019_RICE)
    mat_stone('stone_beige', (208, 194, 168), 0.58, var=0.06)                  # r04: warm ashlar Brown atrium band (ECE2019_BROWN)
    mat_simple('paint_charcoal', (56, 56, 60), 0.70)
    mat_simple('paint_maroon', (132, 36, 64), 0.7)                             # r02: raspberry band (ECE2019_RICE)
    mat_simple('ph_crimson', (118, 30, 36), 0.5, 0.15)                         # r02b: penthouse ribbed siding (RA1)
    mat_simple('ph_coping', (150, 34, 34), 0.45, 0.2)                          # r02b: red penthouse coping caps (RA1)
    mat_simple('stack_white', (226, 228, 228), 0.35, 0.3)                      # r02b: white / silver exhaust stacks (RA1)
    mat_ring_opal('ring_light')                                                # r05: soft sculpted opal-acrylic chandelier diffuser
    mat_simple('poster_a', (196, 168, 120), 0.5, nscale=6.0, nvar=0.35)
    mat_simple('poster_b', (92, 128, 168), 0.5, nscale=6.0, nvar=0.35)
    mat_simple('poster_c', (212, 188, 138), 0.5, nscale=5.0, nvar=0.28)        # r05: warm Purdue gold-cream poster (replaces muddy grey)
    mat_simple('paint_white', (236, 236, 232), 0.6)
    mat_simple('ceiling_dark', (40, 40, 44), 0.8)
    mat_grid('ceiling_tile', (232, 230, 222), (190, 190, 186), 1.2192, 0.6096)
    mat_grid('ceiling_2x2', (234, 232, 225), (194, 194, 190), 0.6096, 0.6096, 0.016, 0.8)   # r04: 2x2 ft acoustic lay-in (RA9 NE passage)
    mat_grid('vct', (206, 200, 186), (176, 170, 158), 0.3048, 0.3048, 0.004, 0.15)   # r02: waxed, glossy (ECN_HALL)
    mat_grid('terrazzo', (196, 190, 178), (150, 146, 138), 1.2, 1.2, 0.006, 0.25)
    mat_simple('carpet_grey', (92, 94, 98), 0.95, nscale=40.0, nvar=0.12)
    mat_simple('carpet_blue', (52, 62, 86), 0.95, nscale=40.0, nvar=0.12)
    mat_simple('wood', (150, 98, 58), 0.45, nscale=8.0, nvar=0.15)
    mat_simple('wood_warm', (168, 112, 66), 0.4, nscale=6.0, nvar=0.12)
    mat_simple('steel', (180, 182, 184), 0.25, 1.0)
    mat_simple('brushed_metal', (200, 202, 204), 0.3, 1.0)
    mat_simple('letter_metal', (242, 244, 248), 0.24, 0.65, spec=0.7)          # r05: bright high-contrast brushed-aluminum wall lettering
    mat_simple('white_table', (240, 240, 236), 0.35)
    mat_simple('chair_grey', (196, 198, 200), 0.6)                             # r02: light-grey shells (ECE2019_RICE)
    mat_simple('maroon_chair', (128, 28, 40), 0.6)                             # r02: tablet chairs (ECE2019_RICE)
    mat_simple('seat_blue', (40, 82, 150), 0.7)
    mat_simple('lounge_red', (176, 36, 36), 0.75)
    mat_simple('black_plastic', (22, 22, 24), 0.5)
    mat_simple('whiteboard', (244, 244, 244), 0.15)
    mat_simple('screen', (230, 232, 236), 0.9)
    mat_simple('lab_top', (24, 26, 28), 0.3)
    mat_simple('pipe_insul', (210, 210, 204), 0.7)
    mat_simple('equip_green', (78, 112, 92), 0.45, 0.3)
    mat_simple('sbux_green', (18, 92, 60), 0.45)                               # r05: Starbucks signature accent trim
    mat_simple('elevator', (170, 172, 172), 0.3, 0.9)
    mat_emit('troffer', (255, 250, 238), 2.0)                                  # r02: 1.2 -> 2.0 (interiors read too dark)
    mat_emit('led_strip', (255, 248, 236), 3.0)
    mat_emit('led_rice', (255, 248, 236), 6.0)                                 # r05: brighter Rice Studio radial beam LEDs
    mat_emit('pendant', (255, 236, 200), 3.0)
    mat_emit('pendant_bright', (255, 242, 216), 4.5)                           # r04: brighter warm interior downlights/Starbucks pendants
    mat_emit('pendant_rice', (255, 246, 226), 7.5)                             # r05: bright Rice Studio pendants & downlights
    mat_emit('screen_lit', (205, 220, 255), 0.6)
    mat_screen('screen_dir', (14, 28, 60), (222, 228, 238), 0.7)                 # r02: lobby directory (dark board)
    mat_screen('screen_slide', (226, 232, 244), (46, 66, 112), 0.6, row=0.09, word=0.45, gap=0.04)
    mat_screen('screen_rice', (204, 212, 224), (48, 68, 110), 0.16, row=0.09, word=0.45, gap=0.04)  # r05: non-clipping Rice slide screen
    mat_screen('sbux_menu', (30, 34, 30), (232, 224, 198), 0.45, row=0.07, word=0.28, gap=0.025)    # r05: Starbucks chalkboard menus
    # r03/r05 (Starbucks fit-out, core, detailed 2F ventilated server racks)
    mat_grid('tile_beige', (214, 204, 186), (180, 170, 152), 0.6, 0.6, 0.004, 0.3)
    mat_grid('wood_honey', (188, 136, 80), (120, 82, 46), 2.4, 0.15, 0.006, 0.45)
    mat_simple('wood_espresso', (52, 34, 24), 0.4, nscale=8.0, nvar=0.1)
    mat_emit('led_warm', (255, 220, 170), 4.0)                                 # r04: warmer/brighter Starbucks cove & indicators
    mat_emit('led_green', (80, 230, 120), 2.5)                                 # r05: server rack status LEDs
    mat_emit('led_blue', (90, 175, 255), 2.5)
    mat_simple('rack_body', (54, 58, 64), 0.45, 0.4)                           # r05: dark slate steel 42U server cabinets
    mat_grid('rack_mesh', (38, 42, 48), (22, 24, 28), 0.045, 0.045, 0.012, 0.55)  # r05: perforated ventilated rack door mesh
    mat_simple('glass_frost', (206, 214, 216), 0.2)
    mat_grid('raised_floor', (186, 188, 190), (120, 122, 124), 0.6096, 0.6096, 0.006, 0.4)


# ---------------------------------------------------------------- mesh builder (F'' coordinates in, local out)
ROOT = None
COLS = {}


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def newell(pts):
    nx = ny = nz = 0.0
    for i in range(len(pts)):
        p, q = pts[i], pts[(i + 1) % len(pts)]
        nx += (p[1] - q[1]) * (p[2] + q[2]); ny += (p[2] - q[2]) * (p[0] + q[0]); nz += (p[0] - q[0]) * (p[1] + q[1])
    return (nx, ny, nz)


class MB:
    raw = False          # True: vertices are object-local (furniture library meshes), no F''->local map

    def __init__(self, name, col='exterior', smooth=False):
        self.name, self.col, self.smooth = name, col, smooth
        self.v, self.f, self.uv, self.mi, self.mats = [], [], [], [], []

    def midx(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def face(self, pts, mat, nrm=None, uvs=None):
        if len(pts) < 3:
            return
        n = newell(pts)
        if abs(n[0]) + abs(n[1]) + abs(n[2]) < 1e-12:
            return
        if nrm is not None and _dot(n, nrm) < 0:
            pts = list(reversed(pts))
            if uvs is not None:
                uvs = list(reversed(uvs))
            n = (-n[0], -n[1], -n[2])
        ax, ay, az = abs(n[0]), abs(n[1]), abs(n[2])
        base = len(self.v)
        for i, p in enumerate(pts):
            self.v.append(tuple(p) if self.raw else P(*p))
            if uvs is not None:
                self.uv.append(uvs[i])
            elif az >= ax and az >= ay:
                self.uv.append((p[0], p[1]))
            elif ax >= ay:
                self.uv.append((p[1], p[2]))
            else:
                self.uv.append((p[0], p[2]))
        self.f.append(tuple(range(base, base + len(pts))))
        self.mi.append(self.midx(mat))

    def box(self, x0, x1, y0, y1, z0, z1, mat, skip=(), mats=None):
        if x1 < x0: x0, x1 = x1, x0
        if y1 < y0: y0, y1 = y1, y0
        if z1 < z0: z0, z1 = z1, z0
        if x1 - x0 < 1e-6 or y1 - y0 < 1e-6 or z1 - z0 < 1e-6:
            return
        mm = mats or {}
        F = {
            '-z': [(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)],
            '+z': [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)],
            '-y': [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],
            '+y': [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)],
            '-x': [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)],
            '+x': [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)],
        }
        for k, pts in F.items():
            if k in skip:
                continue
            self.face(pts, mm.get(k, mat))

    def cyl(self, cx, cy, r, z0, z1, mat, seg=12, caps=True):
        ring = [(cx + r * math.cos(2 * math.pi * i / seg), cy + r * math.sin(2 * math.pi * i / seg)) for i in range(seg)]
        for i in range(seg):
            a, b = ring[i], ring[(i + 1) % seg]
            u0, u1 = r * 2 * math.pi * i / seg, r * 2 * math.pi * (i + 1) / seg
            self.face([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], mat,
                      uvs=[(u0, z0), (u1, z0), (u1, z1), (u0, z1)])
        if caps:
            self.face([(p[0], p[1], z1) for p in ring], mat)
            self.face([(p[0], p[1], z0) for p in reversed(ring)], mat)

    def tube(self, pts, r, mat, seg=12):
        """r04: horizontal smooth round tube along a polyline of (x, y, z) points (for stair 1S04 rail)."""
        rings = []
        n = len(pts)
        for i, p in enumerate(pts):
            if i == 0:
                tx, ty = pts[1][0] - p[0], pts[1][1] - p[1]
            elif i == n - 1:
                tx, ty = p[0] - pts[-2][0], p[1] - pts[-2][1]
            else:
                tx, ty = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
            ln = math.hypot(tx, ty) or 1.0
            nx, ny = -ty / ln, tx / ln
            ring = []
            for j in range(seg):
                th = 2.0 * math.pi * j / seg
                ca, sa = math.cos(th), math.sin(th)
                ring.append((p[0] + r * ca * nx, p[1] + r * ca * ny, p[2] + r * sa))
            rings.append(ring)
        for i in range(n - 1):
            r0, r1 = rings[i], rings[i + 1]
            for j in range(seg):
                jn = (j + 1) % seg
                self.face([r0[j], r1[j], r1[jn], r0[jn]], mat)
        self.face(list(reversed(rings[0])), mat)
        self.face(rings[-1], mat)

    def build(self, parent=None):
        if not self.f:
            return None
        me = bpy.data.meshes.new(PFX + self.name)
        me.from_pydata(self.v, [], self.f)
        uvl = me.uv_layers.new(name='UVMap')
        flat = []
        for poly in me.polygons:
            for li in poly.loop_indices:
                vi = me.loops[li].vertex_index
                flat.extend(self.uv[vi])
        uvl.data.foreach_set('uv', flat)
        for m in self.mats:
            me.materials.append(MATS[m])
        me.polygons.foreach_set('material_index', self.mi)
        if self.smooth:
            # merge shared vertices along cylindrical seams so smooth shading interpolates cleanly
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
            bm.to_mesh(me)
            bm.free()
            try:
                me.shade_smooth()
            except Exception:
                me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        else:
            try:
                me.shade_flat()
            except Exception:
                me.polygons.foreach_set('use_smooth', [False] * len(me.polygons))
        me.validate(clean_customdata=False)
        me.update()
        ob = bpy.data.objects.new(PFX + self.name, me)
        COLS[self.col].objects.link(ob)
        ob.parent = parent or ROOT
        STATS['faces'] += len(self.f)
        return ob


STATS = {'faces': 0, 'objects': 0}

# ---------------------------------------------------------------- facade frames
# s runs left->right seen from outside; d = 0 at the outer wall plane, positive outward.
FACES = {
    'SW': ((0.0, -D), (1.0, 0.0), (0.0, -1.0), L),
    'NE': ((0.0, D), (-1.0, 0.0), (0.0, 1.0), L),
    'SE': ((L, 0.0), (0.0, 1.0), (1.0, 0.0), D),
    'NW': ((-L, 0.0), (0.0, -1.0), (-1.0, 0.0), D),
}


def FP(f, s, d, z):
    o, t, n, _ = FACES[f]
    return (o[0] + s * t[0] + d * n[0], o[1] + s * t[1] + d * n[1], z)


def FN(f):
    n = FACES[f][2]
    return (n[0], n[1], 0.0)


def fbox(mb, f, s0, s1, d0, d1, z0, z1, mat, **kw):
    p0, p1 = FP(f, s0, d0, z0), FP(f, s1, d1, z1)
    mb.box(p0[0], p1[0], p0[1], p1[1], z0, z1, mat, **kw)


def fquad(mb, f, sd_z, mat, nrm=None):
    mb.face([FP(f, s, d, z) for (s, d, z) in sd_z], mat, nrm=nrm)


def fbar(mb, f, a, b, w, d0, d1, mat):
    """Rectangular bar in the facade plane from (s,z)=a to b, width w, depth d0..d1."""
    ds, dz = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(ds, dz)
    if ln < 1e-6:
        return
    ns, nz = -dz / ln * w / 2, ds / ln * w / 2
    c = [(a[0] + ns, a[1] + nz), (b[0] + ns, b[1] + nz), (b[0] - ns, b[1] - nz), (a[0] - ns, a[1] - nz)]
    nf = FN(f)
    front = [FP(f, s, d1, z) for s, z in c]
    back = [FP(f, s, d0, z) for s, z in c]
    mb.face(front, mat, nrm=nf)
    mb.face(back, mat, nrm=(-nf[0], -nf[1], 0))
    for i in range(4):
        j = (i + 1) % 4
        mid = ((c[i][0] + c[j][0]) / 2 - (a[0] + b[0]) / 2, (c[i][1] + c[j][1]) / 2 - (a[1] + b[1]) / 2)
        out = FP(f, mid[0], 0, mid[1]); o0 = FP(f, 0, 0, 0)
        mb.face([front[i], front[j], back[j], back[i]], mat, nrm=(out[0] - o0[0], out[1] - o0[1], out[2] - o0[2]))


# ---------------------------------------------------------------- walls with openings (grid method)
def wall(mb, f, s0, s1, z0, z1, openings, m_out='brick', m_in='paint_cream', m_rev='brick', m_rin='paint_cream',
         thick=T, setback=SET, caps=('top', 'bottom', 'left', 'right'), d_out=0.0):
    """openings: list of dicts {s0,s1,z0,z1, kind:'rect'|'arch', zc, r, rev:<material>} in facade coords."""
    nf = FN(f); ni = (-nf[0], -nf[1], 0.0)
    dO, dI = d_out, d_out - thick
    xs, zs = {s0, s1}, {z0, z1}
    rects = []
    for o in openings:
        a0, a1, b0, b1 = max(o['s0'], s0), min(o['s1'], s1), max(o['z0'], z0), min(o['z1'], z1)
        if a1 <= a0 or b1 <= b0:
            continue
        rects.append((a0, a1, b0, b1, o))
        xs |= {a0, a1}; zs |= {b0, b1}
    xs, zs = sorted(xs), sorted(zs)
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            sc, zc = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
            if any(r[0] < sc < r[1] and r[2] < zc < r[3] for r in rects):
                continue
            q = [(xs[i], zs[j]), (xs[i + 1], zs[j]), (xs[i + 1], zs[j + 1]), (xs[i], zs[j + 1])]
            mb.face([FP(f, s, dO, z) for s, z in q], m_out, nrm=nf)
            mb.face([FP(f, s, dI, z) for s, z in q], m_in, nrm=ni)
    for a0, a1, b0, b1, o in rects:
        mr = o.get('rev', m_rev)
        sb = o.get('setback', setback)
        if o.get('kind') == 'arch':
            arch_fill(mb, f, a0, a1, b0, b1, o, dO, dI, m_out, m_in, mr, m_rin, sb)
            continue
        for (dd0, dd1, mm) in ((dO, dO - sb, mr), (dO - sb, dI, m_rin)):
            if dd0 - dd1 < 1e-6:
                continue
            # head (faces down), sill (faces up), jambs (face into the opening)
            mb.face([FP(f, a0, dd0, b1), FP(f, a1, dd0, b1), FP(f, a1, dd1, b1), FP(f, a0, dd1, b1)], mm, nrm=(0, 0, -1))
            mb.face([FP(f, a0, dd0, b0), FP(f, a1, dd0, b0), FP(f, a1, dd1, b0), FP(f, a0, dd1, b0)],
                    o.get('sill_mat', mm), nrm=(0, 0, 1))
            tj = FACES[f][1]
            mb.face([FP(f, a0, dd0, b0), FP(f, a0, dd1, b0), FP(f, a0, dd1, b1), FP(f, a0, dd0, b1)], mm, nrm=(tj[0], tj[1], 0))
            mb.face([FP(f, a1, dd0, b0), FP(f, a1, dd1, b0), FP(f, a1, dd1, b1), FP(f, a1, dd0, b1)], mm, nrm=(-tj[0], -tj[1], 0))
    tj = FACES[f][1]
    if 'top' in caps:
        mb.face([FP(f, s0, dO, z1), FP(f, s1, dO, z1), FP(f, s1, dI, z1), FP(f, s0, dI, z1)], m_out, nrm=(0, 0, 1))
    if 'bottom' in caps:
        mb.face([FP(f, s0, dO, z0), FP(f, s1, dO, z0), FP(f, s1, dI, z0), FP(f, s0, dI, z0)], m_out, nrm=(0, 0, -1))
    if 'left' in caps:
        mb.face([FP(f, s0, dO, z0), FP(f, s0, dI, z0), FP(f, s0, dI, z1), FP(f, s0, dO, z1)], m_out, nrm=(-tj[0], -tj[1], 0))
    if 'right' in caps:
        mb.face([FP(f, s1, dO, z0), FP(f, s1, dI, z0), FP(f, s1, dI, z1), FP(f, s1, dO, z1)], m_out, nrm=(tj[0], tj[1], 0))


def arc_pts(sc, zc, r, a0, a1, n):
    return [(sc + r * math.cos(a0 + (a1 - a0) * i / n), zc + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def arch_fill(mb, f, a0, a1, b0, b1, o, dO, dI, m_out, m_in, m_rev, m_rin, sb, nseg=24):
    """Rect hole a0..a1 x b0..b1 holding a round-headed opening: springing b0, arc centre (sc, zc), radius r."""
    nf = FN(f); ni = (-nf[0], -nf[1], 0.0)
    sc, zc, r = (a0 + a1) / 2, o['zc'], o['r']
    arc = arc_pts(sc, zc, r, math.pi, 0.0, nseg)       # left -> crown -> right
    half = nseg // 2
    for side, pts, corner in (('L', arc[:half + 1], (a0, b1)), ('R', arc[half:], (a1, b1))):
        for i in range(len(pts) - 1):
            tri = [corner, pts[i], pts[i + 1]]
            mb.face([FP(f, s, dO, z) for s, z in tri], m_out, nrm=nf)
            mb.face([FP(f, s, dI, z) for s, z in tri], m_in, nrm=ni)
    # short straight jambs from springing to the arc centre
    tj = FACES[f][1]
    for (dd0, dd1, mm) in ((dO, dO - sb, m_rev), (dO - sb, dI, m_rin)):
        if zc > b0 + 1e-4:
            mb.face([FP(f, a0, dd0, b0), FP(f, a0, dd1, b0), FP(f, a0, dd1, zc), FP(f, a0, dd0, zc)], mm, nrm=(tj[0], tj[1], 0))
            mb.face([FP(f, a1, dd0, b0), FP(f, a1, dd1, b0), FP(f, a1, dd1, zc), FP(f, a1, dd0, zc)], mm, nrm=(-tj[0], -tj[1], 0))
        mb.face([FP(f, a0, dd0, b0), FP(f, a1, dd0, b0), FP(f, a1, dd1, b0), FP(f, a0, dd1, b0)], mm, nrm=(0, 0, 1))
        for i in range(len(arc) - 1):
            (s_a, z_a), (s_b, z_b) = arc[i], arc[i + 1]
            cen = ((s_a + s_b) / 2 - sc, (z_a + z_b) / 2 - zc)
            inward = FP(f, -cen[0], 0, -cen[1]); o0 = FP(f, 0, 0, 0)
            mb.face([FP(f, s_a, dd0, z_a), FP(f, s_b, dd0, z_b), FP(f, s_b, dd1, z_b), FP(f, s_a, dd1, z_a)], mm,
                    nrm=(inward[0] - o0[0], inward[1] - o0[1], inward[2] - o0[2]))


# ---------------------------------------------------------------- facade schedules
Z3 = (11.39, 12.93); Z2 = (7.02, 8.79); ZG = (0.85, 2.75)
W3, W2 = 1.19, 1.60
BAND2 = (6.58, 7.13); BAND3 = (11.22, 11.61)
EARS2 = (8.75, 9.08); EARS3 = (12.88, 13.16)
LINTEL = (3.08, 3.58)                         # r04: refined 0.50 m tall 1F eared lintel matching M01 proportions
TALL = (4.48, 9.01); DOOR_H = 3.74
ARCH_R, ARCH_ZC, ARCH_SPR = 3.67, 4.55, 4.48
ENT_IN, ENT_OUT = 4.42, 6.74          # door / tall-window jambs |X''|
PORTAL_Z = (6.31, 9.10)
END8 = [(4.5 - j) * BAY for j in range(1, 9)]   # r02b (RA2): end walls carry an 8-bay grid Y'_j = (4.5 - j) * BAY
GF_PAIRS = [11.13, 18.55, 25.97]
# r02b NE entrance portal, RA1 (research lead, commit 0fd6271a: WANG2013_NE_FRONTAL IMG_1762/1763, WANG2014_NE_WINDOW
# IMG_2747, BEP 1F plan E1): brick centre pavilion X'' +-4.50 projecting 1.05-1.10, stone coping z 6.10-6.42; 1.35 m
# brick piers frame a 4-bay fixed, slightly convex dark-bronze glazed wall X'' +-3.15, z 0.20-4.47 (3 mullions,
# transom z 3.24, no doors); brick wings to +-7.60 projecting ~0.60, stone coping z 4.47-4.80 (level with the glass
# head); recessed double doors + transoms at +-4.50..+-6.55 (leaf head ~2.20, transom head ~3.40).
PORT_C, PORT_CH = 3.15, 4.47                   # glazed opening half-width, glass head
PORT_WI, PORT_WO, PORT_WH = 4.50, 6.55, 3.40   # wing door openings |s| and transom head
PORT_HC, PORT_HO = 4.50, 7.60                  # centre pavilion / whole portal half-widths
PORT_TC, PORT_TW = 6.10, 4.47                  # coping bottoms: centre / wings
PORT_KC, PORT_KW = 0.32, 0.33                  # coping thickness: centre / wings
PORT_DC, PORT_DW = 1.10, 0.60                  # projection of centre / wings
PORT_ZG, PORT_TR, PORT_LH = 0.20, 3.24, 2.20   # glass sill, transom centre, door-leaf head (end doors: assumed)
ALC_W, ALC_H, ALC_D = 1.40, 3.05, 1.35         # r03 (RA4-RA7, 513de6a3): alcove 2.80 wide x 1.35 deep x 3.05 head (estimates)
END_DOOR = (1.05, 3.05, 0.70)                  # r04 bridge doors: half-width / head / genuine 0.70 m brick recess (photos: 0.6-0.9 m)


def op(s0, s1, z0, z1, typ, **kw):
    d = {'s0': s0, 's1': s1, 'z0': z0, 'z1': z1, 'type': typ}
    d.update(kw)
    return d


def schedule(f):
    """Returns (openings, groups for GF lintel bands) in facade s coordinates."""
    ops = []
    if f in ('SW', 'NE'):
        sgn = 1.0 if f == 'SW' else -1.0     # NE: s = -X''
        for k in range(1, 19):
            s = sgn * bayc(k)
            ops.append(op(s - W3 / 2, s + W3 / 2, *Z3, 'win3'))
            if k <= 7 or k >= 12:          # r02: NE also lacks 2F windows in bays 8-11 (pb315)
                ops.append(op(s - W2 / 2, s + W2 / 2, *Z2, 'win2'))
        if f == 'NE':
            ops.append(op(-W2 / 2, W2 / 2, *Z2, 'win2'))        # single centred 2F window over the portal (pb315)
        for k in ((1, 18) if f == 'SW' else (1, 6, 13, 18)):
            s = bayc(k)
            ops.append(op(s - 1.1, s + 1.1, *ZG, 'gf1'))
        for c in (GF_PAIRS if f == 'SW' else GF_PAIRS[1:]):
            for s in (c, -c):
                ops.append(op(s - 2.2, s + 2.2, *ZG, 'gf2'))
        if f == 'SW':
            for sg in (-1, 1):
                a, b = sorted((sg * ENT_IN, sg * ENT_OUT))
                ops.append(op(a, b, *TALL, 'tall'))
                ops.append(op(a, b, 0.0, DOOR_H, 'door2'))
            ops.append(op(-3.65, -1.565, 0.0, DOOR_H, 'arch_side'))
            ops.append(op(-1.025, 1.025, 0.0, DOOR_H, 'arch_center'))        # r05 (Rank 7: BEP_MSEE_PLAN_1F & PB2751 prove 3 fixed central bays)
            ops.append(op(1.565, 3.65, 0.0, DOOR_H, 'arch_side'))
            ops.append(op(-ARCH_R, ARCH_R, ARCH_SPR, ARCH_ZC + ARCH_R, 'fan', kind='arch', zc=ARCH_ZC, r=ARCH_R))
        else:
            # r02: projecting entrance portal (pb315 + LiDAR); GIS entrance MSEE2 (X''=-5.565) is a wing door
            ops.append(op(-PORT_C, PORT_C, 0.0, PORT_CH, 'ne_main'))         # r02b: brick reveals (RA1 brick piers)
            for sg in (-1, 1):
                a, b = sorted((sg * PORT_WI, sg * PORT_WO))
                ops.append(op(a, b, 0.0, PORT_WH, 'ne_wing'))
    else:
        sgn = 1.0 if f == 'SE' else -1.0     # SE: s = Y', NW: s = -Y'
        # r02b (RA2: WANG2013 + E1-E6 end-wall photos): 8 bays.  2F skybridge portal SE (EE) Y' 8.4..11.6 over bay 2,
        # NW (Physics) Y' 4.2..7.6 over bay 3, with a recessed door under it (GIS MSEE6 / MSEE5); recessed central
        # entrance alcove over bays 4-5 (GIS MSEE4 / MSEE1); single 1F windows in the other bays.
        portal, pj = ((8.4, 11.6), 2) if f == 'SE' else ((4.2, 7.6), 3)      # in Y'
        ps0, ps1 = sorted((sgn * portal[0], sgn * portal[1]))
        for j, y in enumerate(END8, 1):
            s = sgn * y
            ops.append(op(s - W3 / 2, s + W3 / 2, *Z3, 'win3'))
            if not (y + W2 / 2 + 0.22 > portal[0] - 0.25 and y - W2 / 2 - 0.22 < portal[1] + 0.25):   # ears clear the surround
                ops.append(op(s - W2 / 2, s + W2 / 2, *Z2, 'win2'))
            if j == pj:
                ops.append(op(s - END_DOOR[0], s + END_DOOR[0], 0.0, END_DOOR[1], 'door_end', setback=T))
            elif j not in (4, 5):
                ops.append(op(s - 1.1, s + 1.1, *ZG, 'gf1'))
        ops.append(op(ps0, ps1, PORTAL_Z[0], PORTAL_Z[1], 'portal', setback=0.30, rev='stone'))
        ops.append(op(-ALC_W, ALC_W, 0.0, ALC_H, 'alcove', setback=T))
    return ops


# ---------------------------------------------------------------- window / door units
def unit(mf, mg, f, s0, s1, z0, z1, mull=(), trans=(), spand=(), fw=0.06, sb=SET, gmat='glass', mw=0.05):
    dg = -sb - 0.005
    fquad(mg, f, [(s0, dg, z0), (s1, dg, z0), (s1, dg, z1), (s0, dg, z1)], gmat, nrm=FN(f))
    d0, d1 = -sb - 0.045, -sb + 0.035
    fbox(mf, f, s0, s0 + fw, d0, d1, z0, z1, 'bronze')
    fbox(mf, f, s1 - fw, s1, d0, d1, z0, z1, 'bronze')
    fbox(mf, f, s0 + fw, s1 - fw, d0, d1, z0, z0 + fw, 'bronze')
    fbox(mf, f, s0 + fw, s1 - fw, d0, d1, z1 - fw, z1, 'bronze')
    for s in mull:
        fbox(mf, f, s - mw / 2, s + mw / 2, d0 + 0.01, d1 - 0.005, z0 + fw, z1 - fw, 'bronze')
    for (za, zb) in trans:
        fbox(mf, f, s0 + fw, s1 - fw, d0 + 0.005, d1, za, zb, 'bronze')
    for (za, zb) in spand:
        fquad(mf, f, [(s0 + fw, -sb + 0.0, za), (s1 - fw, -sb, za), (s1 - fw, -sb, zb), (s0 + fw, -sb, zb)], 'spandrel', nrm=FN(f))


def door_pair(mf, mg, f, s0, s1, z0, zt, ztop, sb=SET + 0.06):
    """Double glazed doors z0..zt with bronze stiles, transom bar, glazed transom zt..ztop."""
    unit(mf, mg, f, s0, s1, z0, ztop, mull=((s0 + s1) / 2,), trans=((zt, zt + 0.09),), fw=0.09, sb=sb, gmat='glass_door', mw=0.12)
    door_leaves(mf, f, s0, s1, z0, zt, sb)


def door_leaves(mf, f, s0, s1, z0, zt, sb):
    """Two glazed leaves s0..s1: bronze stiles, kick rails and pull handles (the unit supplies the glass)."""
    w = (s1 - s0) / 2
    for a in (s0, s0 + w):           # door stiles + kick rails + pull handles
        fbox(mf, f, a + 0.09, a + 0.17, -sb - 0.035, -sb + 0.03, z0, zt, 'bronze')
        fbox(mf, f, a + w - 0.17, a + w - 0.09, -sb - 0.035, -sb + 0.03, z0, zt, 'bronze')
        fbox(mf, f, a + 0.09, a + w - 0.09, -sb - 0.035, -sb + 0.03, z0, z0 + 0.25, 'bronze')
    c = (s0 + s1) / 2
    for sg in (-1, 1):
        fbox(mf, f, c + sg * 0.12 - 0.015, c + sg * 0.12 + 0.015, -sb + 0.03, -sb + 0.09, z0 + 0.9, z0 + 1.6, 'steel')


def fanlight(mf, mg, f, sc, zspr, zc, r, sb=SET, n=32):
    dg = -sb - 0.005
    arc = arc_pts(sc, zc, r, 0.0, math.pi, n)
    poly = [(sc + r, zspr)] + arc + [(sc - r, zspr)]
    mg.face([FP(f, s, dg, z) for s, z in poly], 'glass', nrm=FN(f))
    d0, d1 = -sb - 0.045, -sb + 0.035
    w = 0.07
    ri = arc_pts(sc, zc, r - w / 2, 0.0, math.pi, n)
    fm = 'fan_white'                    # r02: fanlight bars are painted white/pale (M01, M04), not bronze
    for i in range(n):
        fbar(mf, f, ri[i], ri[i + 1], w, d0, d1, fm)
    fbox(mf, f, sc - r, sc + r, d0, d1, zspr, zc + 0.05, fm)        # transom at the springing
    fbar(mf, f, (sc, zc), (sc, zc + r - w), 0.06, d0 + 0.01, d1, fm)  # centre bar
    for ang in (math.pi / 4, 3 * math.pi / 4):
        fbar(mf, f, (sc + 0.3 * r * math.cos(ang), zc + 0.3 * r * math.sin(ang)),
             (sc + (r - w) * math.cos(ang), zc + (r - w) * math.sin(ang)), 0.05, d0 + 0.01, d1, fm)
    for rr in (0.43 * r, 0.30 * r):
        pts = arc_pts(sc, zc, rr, 0.0, math.pi, 16)
        for i in range(16):
            fbar(mf, f, pts[i], pts[i + 1], 0.045, d0 + 0.01, d1, fm)
    # hub at the centre
    fbox(mf, f, sc - 0.12, sc + 0.12, d0, d1 + 0.01, zc, zc + 0.16, fm)


def ne_bow(mf, mg, f, s0, s1, z0, z1, n=4, bow=0.25):
    """r02b (RA1: WANG2013_NE_FRONTAL + BEP 1F plan E1): fixed, slightly convex dark-bronze glazed wall across the
    NE portal front - 4 bays (3 mullions), transom at z 3.24, glass z 0.20-4.47 on a stone kerb.  Plan depth scaled
    from E1 (estimate): ends ~0.8 m, centre ~1.05 m beyond the wall face."""
    dc = PORT_DC - 0.30
    c, h = (s0 + s1) / 2, (s1 - s0) / 2
    ss = [s0 + (s1 - s0) * i / n for i in range(n + 1)]
    dd = [dc + bow * (1 - ((s - c) / h) ** 2) for s in ss]
    nf = FN(f)
    ni = (-nf[0], -nf[1], 0.0)
    zg = z0 + PORT_ZG
    rails = ((z0, zg, 0.09, 'stone'), (zg, zg + 0.12, 0.035, 'bronze'), (PORT_TR - 0.05, PORT_TR + 0.05, 0.035, 'bronze'),
             (z1 - 0.10, z1, 0.035, 'bronze'))
    for i in range(n):
        sa, sb, da, db = ss[i], ss[i + 1], dd[i], dd[i + 1]
        mg.face([FP(f, sa, da, zg), FP(f, sb, db, zg), FP(f, sb, db, z1), FP(f, sa, da, z1)], 'glass_door', nrm=nf)
        for za, zb, e0, mm in rails:
            for e, nn in ((e0, nf), (-e0, ni)):
                mf.face([FP(f, sa, da + e, za), FP(f, sb, db + e, za), FP(f, sb, db + e, zb), FP(f, sa, da + e, zb)],
                        mm, nrm=nn)
            for zz, nz in ((za, -1.0), (zb, 1.0)):
                mf.face([FP(f, sa, da - e0, zz), FP(f, sb, db - e0, zz), FP(f, sb, db + e0, zz),
                         FP(f, sa, da + e0, zz)], mm, nrm=(0.0, 0.0, nz))
    for s, d in zip(ss, dd):
        fbox(mf, f, s - 0.05, s + 0.05, d - 0.06, d + 0.06, zg, z1, 'bronze')
    LOG['ne_bow'] = {'facets': n, 'mullions': n - 1, 'd_ends': round(dc, 3), 'd_centre': round(dc + bow, 3),
                     'glass_z': [round(zg, 3), round(z1, 3)], 'transom_z': PORT_TR,
                     'source': 'RA1 WANG2013_NE_FRONTAL (bays, heights) + BEP 1F plan E1 (plan depth scaled, estimate)'}


def lantern(mb, f, s, z0=2.08, z1=2.66):
    """r04 (RA4-RA7: end-wall alcove and bridge-door architectural sconces): sleeker bronze housing with
    stepped hood/base caps, slim corner stiles, mid-bar, and frosted daylight glass (lantern_glass)."""
    fbox(mb, f, s - 0.045, s + 0.045, 0.0, 0.045, z0 + 0.08, z1 - 0.08, 'bronze')
    fbox(mb, f, s - 0.135, s + 0.135, 0.04, 0.285, z1 - 0.055, z1 - 0.015, 'bronze')
    fbox(mb, f, s - 0.11, s + 0.11, 0.06, 0.265, z1 - 0.015, z1 + 0.015, 'bronze')       # stepped top cap
    fbox(mb, f, s - 0.13, s + 0.13, 0.04, 0.28, z0, z0 + 0.055, 'bronze')
    fbox(mb, f, s - 0.105, s + 0.105, 0.065, 0.255, z0 + 0.055, z1 - 0.055, 'lantern_glass')
    zm = (z0 + z1) / 2
    fbox(mb, f, s - 0.115, s + 0.115, 0.055, 0.268, zm - 0.012, zm + 0.012, 'bronze')    # horizontal mid-bar
    for ss in (s - 0.115, s + 0.115):
        for dd in (0.055, 0.265):
            fbox(mb, f, ss - 0.012, ss + 0.012, dd - 0.012, dd + 0.012, z0 + 0.055, z1 - 0.055, 'bronze')
    LOG.setdefault('lanterns', []).append([f, round(s, 3)])


def build_unit(mf, mg, f, o):
    t, s0, s1, z0, z1 = o['type'], o['s0'], o['s1'], o['z0'], o['z1']
    if t == 'win3' or t == 'win2':
        unit(mf, mg, f, s0, s1, z0, z1)
    elif t == 'gf1':
        unit(mf, mg, f, s0, s1, z0, z1, mull=((s0 + s1) / 2,))
    elif t == 'gf2':
        w = (s1 - s0) / 4
        unit(mf, mg, f, s0, s1, z0, z1, mull=(s0 + w, s0 + 2 * w, s0 + 3 * w), mw=0.07)
    elif t == 'tall':
        # deep bronze surround, 1.9 m glass, double transom with dark spandrel between (M01)
        unit(mf, mg, f, s0, s1, z0, z1, trans=((6.55, 6.65), (7.05, 7.15)), spand=((6.65, 7.05),), fw=0.21)
    elif t == 'door2':
        door_pair(mf, mg, f, s0, s1, z0, 2.58, z1)
    elif t == 'arch_center':              # r05 (BEP_MSEE_PLAN_1F & PB2751): fixed 2-pane storefront under SW arch (no center doors)
        unit(mf, mg, f, s0, s1, z0, z1, mull=((s0 + s1) / 2,), trans=((2.58, 2.67),), fw=0.08, gmat='glass_door', mw=0.06)
    elif t == 'arch_side':
        unit(mf, mg, f, s0, s1, z0, z1, trans=((2.58, 2.67),), fw=0.08, gmat='glass_door')
    elif t == 'fan':
        fanlight(mf, mg, f, (s0 + s1) / 2, z0, o['zc'], o['r'])
    elif t == 'door_end':                 # r04 (RA4-RA7 bridge doors): 1.83 m bronze pair recessed 0.70 m inside brick alcove
        sb = END_DOOR[2] + 0.06
        door_pair(mf, mg, f, s0 + 0.135, s1 - 0.135, z0, PORT_LH, z1, sb=sb)
        for a, b in ((s0, s0 + 0.135), (s1 - 0.135, s1)):
            fbox(mf, f, a, b, -sb - 0.045, -sb + 0.035, z0, z1, 'bronze')
        for s in (s0 - 0.28, s1 + 0.28):                                 # lanterns on both jambs (RA4-RA7)
            lantern(mf, f, s)
    elif t == 'ne_wing':                  # r02b: leaf head 2.20 (RA1 NE wings) + transom
        door_pair(mf, mg, f, s0, s1, z0, PORT_LH, z1, sb=o.get('setback', SET) + 0.06)
    elif t == 'alcove':                   # r03 (RA4-RA7): 1.83 m bronze pair + side-lights + transom at the alcove back
        c, sb = (s0 + s1) / 2, ALC_D + 0.095
        door_pair(mf, mg, f, c - 0.915, c + 0.915, z0, PORT_LH, z1, sb=sb)
        for a, b in ((s0, c - 0.915), (c + 0.915, s1)):
            unit(mf, mg, f, a, b, z0, z1, trans=((PORT_LH, PORT_LH + 0.09),), fw=0.09, sb=sb, gmat='glass_door')
        lantern(mf, f, s0 - 0.28 if f == 'SE' else s1 + 0.28)          # on the SW pier (SE face s = Y', NW s = -Y')
    elif t == 'ne_main':
        # r02 (BEP 1F plan E1): fixed, slightly convex glazed wall at the portal front with no doors; the entrances
        # are the corner vestibules behind the wing doors.  Supersedes the r01 pb315 reading of centre doors.
        ne_bow(mf, mg, f, s0, s1, z0, z1)
    elif t == 'portal':
        door_pair(mf, mg, f, s0 + 0.15, s1 - 0.15, z0, z0 + 2.40, z1, sb=0.30)
        fbox(mf, f, s0, s0 + 0.15, -0.36, -0.26, z0, z1, 'bronze')
        fbox(mf, f, s1 - 0.15, s1, -0.36, -0.26, z0, z1, 'bronze')


# ---------------------------------------------------------------- projecting trim
def band_segments(f, sa, sb, z0, z1, ops, notch_type, d1=0.05, gaps=()):
    """Return trim boxes (s0, s1, z0, z1) for a band from sa..sb, notched under windows of notch_type."""
    out = []
    cuts = sorted([(o['s0'], o['s1'], o['z0']) for o in ops if o['type'] in notch_type])
    xs = [sa]
    for a, b, zw in cuts:
        if a > sa and b < sb:
            xs += [a, b]
    xs.append(sb)
    for i in range(len(xs) - 1):
        a, b = xs[i], xs[i + 1]
        if b - a < 1e-4:
            continue
        mid = (a + b) / 2
        if any(g0 < mid < g1 for g0, g1 in gaps):
            continue
        if i % 2 == 1:      # under a window: top drops to the window bottom (sill)
            zw = next(c[2] for c in cuts if abs(c[0] - a) < 1e-6)
            out.append((a, b, z0, min(z1, zw)))
        else:
            out.append((a, b, z0, z1))
    return out


def subtract(seg, gaps):
    pieces = [seg]
    for g0, g1 in gaps:
        nxt = []
        for a, b in pieces:
            if g1 <= a or g0 >= b:
                nxt.append((a, b)); continue
            if g0 > a: nxt.append((a, g0))
            if g1 < b: nxt.append((g1, b))
        pieces = nxt
    return [(a, b) for a, b in pieces if b - a > 1e-4]


def facade_trim(mt, f, ops, half):
    p = 0.05
    ext = half + p if f in ('SW', 'NE') else half
    # 2F band (stops at the SW entrance zone and at the end-wall portals)
    gaps2 = [(-ENT_OUT, ENT_OUT)] if f == 'SW' else []
    for o in ops:
        if o['type'] == 'portal':
            gaps2.append((o['s0'] - 0.25, o['s1'] + 0.25))
    segs = band_segments(f, -ext, ext, *BAND2, ops, ('win2',))
    for a, b, z0, z1 in segs:
        for a2, b2 in subtract((a, b), gaps2):
            fbox(mt, f, a2, b2, -0.02, p, z0, z1, 'stone')
    for a, b, z0, z1 in band_segments(f, -ext, ext, *BAND3, ops, ('win3',)):
        fbox(mt, f, a, b, -0.02, p, z0, z1, 'stone')
    # ears at the head corners of 2F/3F windows
    for o in ops:
        if o['type'] in ('win2', 'win3'):
            ez = EARS2 if o['type'] == 'win2' else EARS3
            fbox(mt, f, o['s0'] - 0.22, o['s0'] + 0.08, -0.02, 0.045, ez[0], ez[1], 'stone')
            fbox(mt, f, o['s1'] - 0.08, o['s1'] + 0.22, -0.02, 0.045, ez[0], ez[1], 'stone')
    # GF sills, lintel bands with dropped ears
    for o in ops:
        if o['type'] in ('gf1', 'gf2'):
            fbox(mt, f, o['s0'] - 0.08, o['s1'] + 0.08, -0.02, 0.06, 0.70, 0.85, 'stone')
        if o['type'] in ('gf1', 'gf2', 'door_end'):
            a, b = o['s0'] - 0.32, o['s1'] + 0.32
            fbox(mt, f, a, b, -0.02, 0.04, LINTEL[0], LINTEL[1], 'stone')
            fbox(mt, f, a, a + 0.28, -0.02, 0.04, 2.82, LINTEL[0], 'stone')
            fbox(mt, f, b - 0.28, b, -0.02, 0.04, 2.82, LINTEL[0], 'stone')
        if o['type'] == 'door_end':        # r04: 0.70 m deep brick recess behind end-wall bridge door (matches 0.6-0.9 m photos)
            a, b, zt = o['s0'], o['s1'], o['z1']
            dB = -END_DOOR[2] - 0.18
            fbox(mt, f, a - 0.18, a, dB, -T, 0.0, zt + 0.20, 'brick')
            fbox(mt, f, b, b + 0.18, dB, -T, 0.0, zt + 0.20, 'brick')
            fbox(mt, f, a, b, dB, -T, zt, zt + 0.20, 'stone')
            fbox(mt, f, a, b, -END_DOOR[2] - 0.10, 0.0, 0.0, 0.006, 'terrazzo')
        if o['type'] == 'alcove':          # r04: wide trapezoidal eared stone lintel (RA2) + 1.35 m recessed entrance alcove
            a, b, zt = o['s0'], o['s1'], o['z1']
            la, lb = a - 0.52, b + 0.52
            ta, tb = a - 0.28, b + 0.28
            zl0, zl1, zl2 = 3.05, 3.24, 3.68
            fbox(mt, f, la, lb, -0.02, 0.055, zl0, zl1, 'stone')                     # lower shoulder course
            fbox(mt, f, la, la + 0.30, -0.02, 0.055, 2.82, zl0, 'stone')             # dropped ears
            fbox(mt, f, lb - 0.30, lb, -0.02, 0.055, 2.82, zl0, 'stone')
            nf = FN(f); ni = (-nf[0], -nf[1], 0.0); tj = FACES[f][1]
            # trapezoidal upper stone jack-arch lintel (d = -0.02 .. 0.055)
            fquad(mt, f, [(la, 0.055, zl1), (lb, 0.055, zl1), (tb, 0.055, zl2), (ta, 0.055, zl2)], 'stone', nrm=nf)
            fquad(mt, f, [(la, -0.02, zl1), (ta, -0.02, zl2), (tb, -0.02, zl2), (lb, -0.02, zl1)], 'stone', nrm=ni)
            fquad(mt, f, [(ta, -0.02, zl2), (ta, 0.055, zl2), (tb, 0.055, zl2), (tb, -0.02, zl2)], 'stone', nrm=(0, 0, 1))
            fquad(mt, f, [(la, -0.02, zl1), (la, 0.055, zl1), (ta, 0.055, zl2), (ta, -0.02, zl2)], 'stone', nrm=(-tj[0], -tj[1], 0.6))
            fquad(mt, f, [(lb, 0.055, zl1), (lb, -0.02, zl1), (tb, -0.02, zl2), (tb, 0.055, zl2)], 'stone', nrm=(tj[0], tj[1], 0.6))
            fbox(mt, f, ta - 0.05, tb + 0.05, -0.02, 0.07, zl2, zl2 + 0.06, 'stone')  # subtle top cornice lip
            dB = -ALC_D - 0.20
            fbox(mt, f, a - 0.20, a, dB, -T, 0.0, zt + 0.20, 'brick')                # side walls
            fbox(mt, f, b, b + 0.20, dB, -T, 0.0, zt + 0.20, 'brick')
            fbox(mt, f, a, b, dB, -T, zt, zt + 0.20, 'stone')                       # soffit
            fbox(mt, f, a, b, -ALC_D - 0.10, 0.0, 0.0, 0.006, 'terrazzo')            # alcove floor (to the glazing)
            LOG['alcove'] = {'half_width': ALC_W, 'head': ALC_H, 'depth': ALC_D, 'door_pair_w': 1.83, 'side_lights': True,
                             'lintel': 'trapezoidal eared stone jack-arch (RA2)',
                             'source': 'RA2 (span + trapezoidal lintel) + RA4-RA7 (513de6a3): 2.80 x 1.35 x 3.05, bronze 1.83 pair with '
                                       'side-lights and transom, lantern on the SW pier; depth / lantern size estimates'}
    # base course (plinth), interrupted at openings that reach the ground
    doors = sorted((o['s0'], o['s1']) for o in ops if o['z0'] <= 0.001)
    if f == 'NE':                       # r02: the projecting portal replaces the plinth across its width
        doors = sorted([d for d in doors if d[1] < -PORT_HO or d[0] > PORT_HO] + [(-PORT_HO, PORT_HO)])
    xs, cur = [], -ext
    for a, b in doors:
        xs.append((cur, a)); cur = b
    xs.append((cur, ext))
    for a, b in xs:
        if b - a > 1e-3:
            fbox(mt, f, a, b, -0.02, 0.06, GRADE - 0.02, 0.70, 'stone')   # r02: stops at the 1F plate underside
    # stepped brick corbel under the frieze
    for i, (z0, z1) in enumerate(((14.00, 14.11), (14.11, 14.22), (14.22, 14.32))):
        pp = 0.03 * (i + 1)
        e2 = half + pp if f in ('SW', 'NE') else half
        fbox(mt, f, -e2, e2, -0.02, pp, z0, z1, 'brick')
    if f == 'SW':
        # entrance zone: soldier band, impost blocks, arch soldier ring
        fbox(mt, f, -ENT_OUT, ENT_OUT, -0.02, 0.012, DOOR_H, ARCH_SPR, 'brick_soldier')
        for sg in (-1, 1):
            a, b = sorted((sg * 3.68, sg * 4.42))
            fbox(mt, f, a, b, -0.02, 0.05, 3.70, 4.31, 'stone')
        ring(mt, f, 0.0, ARCH_ZC, ARCH_R, ARCH_R + 0.19, 0.02)
    for o in ops:
        if o['type'] == 'portal':      # pale stone surround of the bridge portal
            fbox(mt, f, o['s0'] - 0.25, o['s0'], -0.02, 0.05, o['z0'] - 0.25, o['z1'] + 0.25, 'stone')
            fbox(mt, f, o['s1'], o['s1'] + 0.25, -0.02, 0.05, o['z0'] - 0.25, o['z1'] + 0.25, 'stone')
            fbox(mt, f, o['s0'], o['s1'], -0.02, 0.05, o['z1'], o['z1'] + 0.25, 'stone')
            fbox(mt, f, o['s0'], o['s1'], -0.02, 0.05, o['z0'] - 0.25, o['z0'], 'stone')
    if f == 'NE':
        ne_portal(mt)


def ne_portal(mt):
    """r02b (RA1): projecting NE entrance portal - brick centre pavilion (X'' +-4.50, projection 1.10, stone coping
    z 6.10-6.42) whose 1.35 m brick piers frame the glazed bow; brick wings to +-7.60 (projection 0.60, stone coping
    z 4.47-4.80) with recessed double doors.  Projections: RA1 1.05-1.10 / ~0.60."""
    f, d0 = 'NE', -0.02
    for sg in (-1, 1):
        def S(a, b):
            return sorted((sg * a, sg * b))
        fbox(mt, f, *S(PORT_C, PORT_HC), d0, PORT_DC, 0.0, PORT_TC, 'brick')                  # centre piers
        fbox(mt, f, *S(PORT_HC, PORT_WI), d0, PORT_DW, 0.0, PORT_TW, 'brick')                 # wing inner jambs (none: WI = HC)
        fbox(mt, f, *S(PORT_WO, PORT_HO), d0, PORT_DW, 0.0, PORT_TW, 'brick')                 # wing outer piers
        fbox(mt, f, *S(PORT_WI, PORT_WO), d0, PORT_DW, PORT_WH, PORT_TW, 'brick')             # brick over the wing doors
        fbox(mt, f, *S(PORT_HC, PORT_HO + 0.08), d0, PORT_DW + 0.06, PORT_TW, PORT_TW + PORT_KW, 'stone')  # copings
        fbox(mt, f, *S(PORT_WI, PORT_WO), d0, PORT_DW, 0.0, 0.02, 'concrete')                 # wing thresholds
    fbox(mt, f, -PORT_C, PORT_C, d0, PORT_DC, PORT_CH, PORT_TC, 'brick')                      # brick over the glazing
    fbox(mt, f, -PORT_HC - 0.10, PORT_HC + 0.10, d0, PORT_DC + 0.08, PORT_TC, PORT_TC + PORT_KC, 'stone')  # coping
    fbox(mt, f, -PORT_C, PORT_C, -T - 0.02, PORT_DC - 0.30, 0.0, 0.006, 'terrazzo')            # r02: floor inside the bow
    fbox(mt, f, -PORT_C, PORT_C, PORT_DC - 0.30, PORT_DC, 0.0, 0.02, 'concrete')               # threshold


def ring(mb, f, sc, zc, r0, r1, dp, n=36):
    nf = FN(f)
    a0 = arc_pts(sc, zc, r0, 0.0, math.pi, n)
    a1 = arc_pts(sc, zc, r1, 0.0, math.pi, n)
    rm = (r0 + r1) / 2
    for i in range(n):
        u0, u1 = rm * math.pi * i / n, rm * math.pi * (i + 1) / n
        q = [a0[i], a0[i + 1], a1[i + 1], a1[i]]
        mb.face([FP(f, s, dp, z) for s, z in q], 'brick_soldier', nrm=nf,
                uvs=[(u0, 0.0), (u1, 0.0), (u1, r1 - r0), (u0, r1 - r0)])
        (sa, za), (sb2, zb) = a1[i], a1[i + 1]
        o0 = FP(f, 0, 0, 0); out = FP(f, (sa + sb2) / 2 - sc, 0, (za + zb) / 2 - zc)
        mb.face([FP(f, sa, -0.02, za), FP(f, sb2, -0.02, zb), FP(f, sb2, dp, zb), FP(f, sa, dp, za)], 'brick_soldier',
                nrm=(out[0] - o0[0], out[1] - o0[1], out[2] - o0[2]))


def build_exterior():
    mw = MB('exterior_walls'); mf = MB('window_frames'); mg = MB('glazing', 'exterior'); mt = MB('stone_trim')
    for f in ('SW', 'NE', 'SE', 'NW'):
        half = FACES[f][3]
        ops = schedule(f)
        LOG.setdefault('openings', {})[f] = {}
        for o in ops:
            LOG['openings'][f][o['type']] = LOG['openings'][f].get(o['type'], 0) + 1
        if f in ('SW', 'NE'):
            s0, s1, caps = -L, L, ('top', 'bottom', 'left', 'right')
        else:
            s0, s1, caps = -IN_Y, IN_Y, ('top', 'bottom')
        wall(mw, f, s0, s1, 0.0, LV['R'], ops, caps=caps)          # r02: below-grade wall dropped (brief 1.5)
        for o in ops:
            build_unit(mf, mg, f, o)
        facade_trim(mt, f, ops, half)
    for m in (mw, mf, mg, mt):
        m.build()


# ---------------------------------------------------------------- cornice
def build_cornice():
    mc = MB('cornice')
    P_ = EAVE_P
    for f in ('SW', 'NE', 'SE', 'NW'):
        half = FACES[f][3]
        n = int((2 * half - 0.6) / 0.62)
        s = -0.31 * n
        for i in range(n + 1):
            fbox(mc, f, s + i * 0.62 - 0.06, s + i * 0.62 + 0.06, -0.01, 0.45, 14.78, 14.91, 'modillion')
        # dentil-like bed moulding just under the soffit (thin dark board)
        e = half + 0.45 if f in ('SW', 'NE') else half
        fbox(mc, f, -e, e, -0.01, 0.07, 14.84, 14.91, 'soffit')
    z = 14.91
    xo, yo = L + P_, D + P_
    rings = [((-L, -D), (L, -D), (xo, -yo), (-xo, -yo)), ((L, D), (-L, D), (-xo, yo), (xo, yo)),
             ((L, -D), (L, D), (xo, yo), (xo, -yo)), ((-L, D), (-L, -D), (-xo, -yo), (-xo, yo))]
    for q in rings:
        mc.face([(x, y, z) for x, y in q], 'soffit', nrm=(0, 0, -1))
    ft = 0.05
    mc.box(-xo, xo, -yo, -yo + ft, 14.91, 15.26, 'fascia')
    mc.box(-xo, xo, yo - ft, yo, 14.91, 15.26, 'fascia')
    mc.box(xo - ft, xo, -yo + ft, yo - ft, 14.91, 15.26, 'fascia')
    mc.box(-xo, -xo + ft, -yo + ft, yo - ft, 14.91, 15.26, 'fascia')
    g0, g1 = -0.02, 0.14
    mc.box(-xo - g1, xo + g1, -yo - g1, -yo - g0, 15.26, 15.45, 'gutter')
    mc.box(-xo - g1, xo + g1, yo + g0, yo + g1, 15.26, 15.45, 'gutter')
    mc.box(xo + g0, xo + g1, -yo - g0, yo + g0, 15.26, 15.45, 'gutter')
    mc.box(-xo - g1, -xo - g0, -yo - g0, yo + g0, 15.26, 15.45, 'gutter')
    # no downspouts: none is confirmed in the reference photos
    mc.build()


# ---------------------------------------------------------------- roof
def tile_slope(mb, ms, side, A=0.04, pitch=0.30, step=0.05):
    rise = Z_RIDGE - Z_EAVE
    if side in ('SW', 'NE'):
        sg = -1.0 if side == 'SW' else 1.0
        e_out, e_in, w_out, w_in = D + EAVE_P, RIDGE_Y, L + EAVE_P, RIDGE_X
    else:
        sg = 1.0 if side == 'SE' else -1.0
        e_out, e_in, w_out, w_in = L + EAVE_P, RIDGE_X, D + EAVE_P, RIDGE_Y
    run = e_out - e_in
    ls = math.hypot(run, rise)
    nl = (sg * rise / ls, run / ls)          # (outward horizontal, up) components of the normal

    def pt(w, t, off):
        e = sg * (e_out - run * t) + off * nl[0]
        zz = Z_EAVE + rise * t + off * nl[1]
        return (w, e, zz) if side in ('SW', 'NE') else (e, w, zz)

    def tmax(w):
        aw = abs(w)
        return 1.0 if aw <= w_in else max(0.0, (w_out - aw) / (w_out - w_in))

    def prof(w):
        return A * (0.5 - 0.5 * math.cos(2 * math.pi * w / pitch))
    nvec = (0, sg * rise, run) if side in ('SW', 'NE') else (sg * rise, 0, run)
    n = int(round(2 * w_out / step))
    cols = [-w_out + 2 * w_out * i / n for i in range(n + 1)]
    for i in range(n):
        w0, w1 = cols[i], cols[i + 1]
        t0, t1 = tmax(w0), tmax(w1)
        if t0 <= 1e-6 and t1 <= 1e-6:
            continue
        o0, o1 = prof(w0), prof(w1)
        pts = [pt(w0, 0, o0), pt(w1, 0, o1), pt(w1, t1, o1), pt(w0, t0, o0)]
        uvs = [(w0, 0), (w1, 0), (w1, t1 * ls), (w0, t0 * ls)]
        if t0 <= 1e-6:
            pts, uvs = pts[:3], uvs[:3]
        elif t1 <= 1e-6:
            pts, uvs = [pts[0], pts[1], pts[3]], [uvs[0], uvs[1], uvs[3]]
        mb.face(pts, 'tile', nrm=nvec, uvs=uvs)
    # sheathing underside (seen only in cutaways)
    q = [pt(-w_out, 0, -0.03), pt(w_out, 0, -0.03), pt(w_in, 1, -0.03), pt(-w_in, 1, -0.03)]
    ms.face(q, 'wood', nrm=(-nvec[0], -nvec[1], -nvec[2]))


def half_tube(mb, p0, p1, r, mat, seg=8, lift=0.04):
    d = Vector(p1) - Vector(p0)
    ln = d.length
    d.normalize()
    up = Vector((0, 0, 1)) - d * d.z
    up.normalize()
    side = d.cross(up)
    a0 = Vector(p0) + up * lift; a1 = Vector(p1) + up * lift
    prof = [side * (r * math.cos(math.pi * i / seg)) + up * (r * math.sin(math.pi * i / seg)) for i in range(seg + 1)]
    for i in range(seg):
        u0, u1 = r * math.pi * i / seg, r * math.pi * (i + 1) / seg
        pts = [tuple(a0 + prof[i]), tuple(a1 + prof[i]), tuple(a1 + prof[i + 1]), tuple(a0 + prof[i + 1])]
        mid = (prof[i] + prof[i + 1]) / 2
        mb.face(pts, mat, nrm=tuple(mid), uvs=[(0, u0), (ln, u0), (ln, u1), (0, u1)])
    for a, nn in ((a0, -d), (a1, d)):
        mb.face([tuple(a + p) for p in prof], mat, nrm=tuple(nn))


def build_roof():
    mr = MB('roof_tiles', 'roof'); ms = MB('roof_structure', 'roof'); mp = MB('roof_penthouses', 'roof')
    for side in ('SW', 'NE', 'SE', 'NW'):
        tile_slope(mr, ms, side)
    xo, yo = L + EAVE_P, D + EAVE_P
    for sx in (-1, 1):
        for sy in (-1, 1):
            half_tube(mr, (sx * xo, sy * yo, Z_EAVE), (sx * RIDGE_X, sy * RIDGE_Y, Z_RIDGE), 0.12, 'tile_cap')
    rc = [(-RIDGE_X, -RIDGE_Y), (RIDGE_X, -RIDGE_Y), (RIDGE_X, RIDGE_Y), (-RIDGE_X, RIDGE_Y)]
    for i in range(4):
        a, b = rc[i], rc[(i + 1) % 4]
        half_tube(mr, (a[0], a[1], Z_RIDGE), (b[0], b[1], Z_RIDGE), 0.13, 'tile_cap', lift=0.0)
    # ring wall behind the tile screen: metal-panel face toward the deck, framing toward the attic
    tw = 0.15
    ms.box(-RIDGE_X, RIDGE_X, -RIDGE_Y, -RIDGE_Y + tw, LV['R'], Z_RIDGE, 'panel_metal', mats={'-y': 'concrete'})
    ms.box(-RIDGE_X, RIDGE_X, RIDGE_Y - tw, RIDGE_Y, LV['R'], Z_RIDGE, 'panel_metal', mats={'+y': 'concrete'})
    ms.box(RIDGE_X - tw, RIDGE_X, -RIDGE_Y + tw, RIDGE_Y - tw, LV['R'], Z_RIDGE, 'panel_metal', mats={'+x': 'concrete'})
    ms.box(-RIDGE_X, -RIDGE_X + tw, -RIDGE_Y + tw, RIDGE_Y - tw, LV['R'], Z_RIDGE, 'panel_metal', mats={'-x': 'concrete'})
    # membrane deck on insulation over the roof slab
    for c in cells(-RIDGE_X + tw, RIDGE_X - tw, -RIDGE_Y + tw, RIDGE_Y - tw, [stair_hole('SE'), CORE_HOLE]):
        ms.box(c[0], c[1], c[2], c[3], LV['R'], Z_DECK, 'membrane', skip=('-z',))      # openings: SE + r03 core stair heads
    # penthouses (LiDAR roof_spec.json & rooftop_objects.json, tops 19.68).  r04: PH B exact LiDAR (-3.0..6.5),
    # PH A NE trimmed 7.5 -> 7.0 per rooftop_objects.json & Esri z20 walkway clearance.
    for name, (x0, x1, y0, y1) in (('B', (6.0, 15.5, -3.0, 6.5)), ('A', (20.5, 30.5, 0.5, 7.0))):
        ztop = 19.68
        zr = ztop - 0.12
        mp.box(x0, x1, y0, y1, Z_DECK, zr, 'ph_crimson', skip=('-z', '+z'))      # r03: B open below too
        mp.box(x0 - 0.06, x1 + 0.06, y0 - 0.06, y1 + 0.06, zr, ztop, 'ph_coping', mats={'+z': 'roof_white'})
        for yy, sg in ((y0, -1), (y1, 1)):              # ribs at 0.30 m (spacing an estimate)
            for k in range(1, int((x1 - x0) / 0.30)):
                xa = x0 + k * 0.30
                mp.box(xa - 0.025, xa + 0.025, yy, yy + sg * 0.035, Z_DECK, zr, 'ph_crimson', skip=('-z', '+z'))
        for xx, sg in ((x0, -1), (x1, 1)):
            for k in range(1, int((y1 - y0) / 0.30)):
                ya = y0 + k * 0.30
                mp.box(xx, xx + sg * 0.035, ya - 0.025, ya + 0.025, Z_DECK, zr, 'ph_crimson', skip=('-z', '+z'))
        if name == 'A':
            mp.box(29.0, 30.0, y1, y1 + 0.05, Z_DECK, Z_DECK + 2.2, 'fascia')    # roof access door
    # PH B footprint = LiDAR penthouses_gt_18p2[0] (X'' 6.0..15.5, Y' -3.0..6.5); PH A = (20.5..30.5, 0.5..7.0).
    # r02: PH3 (LiDAR u 21.5..23, v 4..6, top 18.6) reads in Esri z20 as a round domed tank on a curb (was a box)
    mp.box(-24.0, -21.2, 3.9, 6.4, Z_DECK, Z_DECK + 0.25, 'mech_grey')
    for r, za, zb in ((0.95, Z_DECK + 0.25, 18.20), (0.80, 18.20, 18.40), (0.56, 18.40, 18.53), (0.30, 18.53, 18.60)):
        mp.cyl(-22.6, 5.15, r, za, zb, 'roof_white', seg=20)
    # r02: LiDAR item u 23..25 (p50 16.64, max 18.13) = fan unit + exhaust stack (was a solid 2.7 m block)
    mp.box(-25.0, -23.2, -1.3, 0.8, Z_DECK, 16.64, 'panel_metal', mats={'+z': 'roof_white'})
    mp.cyl(-23.7, -0.25, 0.2, 16.64, 18.13, 'stack_white', seg=10)
    # r04/r05: NW-deck insulated horizontal duct/pipe runs, gooseneck vents, & service hatch matching Esri z20 aerial
    for x0, x1, y0, y1 in ((-24.8, -19.2, -1.8, -1.35), (-22.9, -22.45, -1.35, 3.9), (-21.8, -16.2, 0.3, 0.75),
                           (-16.5, -11.0, 8.3, 8.65), (-11.0, -5.0, 8.3, 8.65), (-19.2, -16.2, -2.5, -2.15)):
        mp.box(x0, x1, y0, y1, Z_DECK + 0.28, Z_DECK + 0.56, 'pipe_insul')
        mp.box(x0 + 0.3, x0 + 0.5, y0 + 0.05, y1 - 0.05, Z_DECK, Z_DECK + 0.28, 'mech_grey')
        mp.box(x1 - 0.5, x1 - 0.3, y0 + 0.05, y1 - 0.05, Z_DECK, Z_DECK + 0.28, 'mech_grey')
    # r05: minor NW/central rooftop vents & mushroom exhaust cowls from Esri z20
    for vx, vy, vr, vh in ((-14.0, 4.2, 0.24, 0.70), (-12.5, 4.2, 0.24, 0.70), (-14.0, -7.2, 0.28, 0.65),
                           (-5.5, 3.0, 0.22, 0.65), (-18.2, 5.5, 0.26, 0.75), (-25.5, -5.5, 0.24, 0.70),
                           (-4.0, -8.2, 0.26, 0.65), (1.0, 6.2, 0.25, 0.70), (17.5, -6.5, 0.26, 0.70)):
        mp.cyl(vx, vy, vr * 0.65, Z_DECK, Z_DECK + vh - 0.14, 'panel_metal', seg=10)
        mp.cyl(vx, vy, vr, Z_DECK + vh - 0.14, Z_DECK + vh, 'roof_white', seg=12)
    mp.box(25.8, 27.6, -2.6, -1.2, Z_DECK, Z_DECK + 0.45, 'panel_metal', mats={'+z': 'roof_white'})  # SE roof hatch
    units = [(19.5, 23, 8, 10, 16.5), (28.5, 30, -10, -7.5, 16.6), (28.5, 30.5, 8, 10, 16.6), (-16.5, -14.5, 8, 9.5, 16.4),
             (-22.5, -19.5, -10, -8.5, 16.5), (-7.5, -6.5, -1.5, 0, 16.3), (-17.5, -16, 0, 1, 16.3), (-10, -9, 1.5, 2.5, 16.3),
             # r02: smaller units read from the Esri z20 orthophoto (NE-up crop, +-1 m), below the LiDAR 0.7 m / 3-cell
             # detection threshold, so kept low (~0.6 m)
             (-11.0, -9.2, 8.2, 9.0, 16.0), (-6.5, -5.0, 8.2, 9.0, 16.0), (-3.0, -1.2, -1.2, -0.3, 16.0),
             (-11.8, -11.0, -4.6, -3.4, 16.0), (-1.0, -0.3, -4.6, -3.2, 16.0), (-26.0, -25.2, 9.4, 10.3, 15.9),
             (-27.4, -26.6, 1.8, 2.6, 16.0), (-20.0, -19.0, -2.8, -2.0, 16.0), (-21.8, -21.0, -4.8, -4.0, 16.0),
             (-21.8, -21.0, -6.3, -5.5, 16.0), (4.4, 5.2, -4.6, -3.6, 16.0), (9.5, 10.3, -4.6, -3.6, 16.0),
             (2.0, 2.8, -7.8, -6.8, 16.0), (7.2, 8.0, -8.0, -7.0, 16.0), (12.0, 12.8, -7.4, -6.4, 16.0)]
    # r02: exhaust stacks: LiDAR maxima (18.12 / 18.13) and thin cast shadows in Esri z20 (heights estimated)
    for sx, sy, zt in ((21.2, 9.0, 18.12), (-20.4, -1.8, 18.1), (-10.6, 8.6, 17.4), (-6.1, 8.6, 17.4),
                       (-11.4, -3.8, 17.4), (-0.65, -3.6, 17.4), (4.8, -4.1, 17.2), (9.9, -4.1, 17.2)):
        mp.cyl(sx, sy, 0.13, Z_DECK, zt, 'stack_white', seg=10)
    STATS['roof_units'] = len(units)
    for x0, x1, y0, y1, zt in units:
        mp.box(x0, x1, y0, y1, Z_DECK, zt, 'panel_metal', mats={'+z': 'roof_white'})
        # subtle top equipment fan/curb detail (light grey metal matching Esri z20, not black rectangles)
        cx_, cy_ = (x0 + x1) / 2, (y0 + y1) / 2
        rw = min(x1 - x0, y1 - y0) * 0.28
        if rw >= 0.18:
            mp.cyl(cx_, cy_, rw, zt, zt + 0.08, 'mech_grey', seg=12)
        mp.box(x0 + 0.05, x1 - 0.05, y0 + 0.05, y1 - 0.05, Z_DECK - 0.01, Z_DECK + 0.08, 'mech_grey')
    for m in (mr, ms, mp):
        m.build()


# ================================================================ interior (estimates: research/.../interior_layout.md)
TH = 0.15                                   # partition thickness
CW = CY + TH / 2                            # corridor wall centre line |Y'|
EMB = 0.05                                  # slabs / ceilings embedded into the exterior walls
FX, FY = IN_X + EMB, IN_Y + EMB
ATRIUM = [(-4.20, 4.20, -FY, -CY)]          # r03 (RA8 e): 2F galleries |X''| 4.20..7.42 run to the SW wall; well between
STAIRS = {'SE': (22.26, 29.68, 1, CY, 5.0), 'NW': (-22.26, -29.68, -1, CY, 5.0),
          'SB': (14.84, 22.26, 1, 6.0, 10.0),
          'CORE': (7.295, 11.50, 1, -2.705, 1.245)}    # r03 (RA4-RA7): Brown-wall stair, clear Y' -2.63..1.17
ST_Y = (CY + TH, STAIRS['SE'][4] - TH / 2)             # clear Y' inside the end-stair enclosures
LAND = 1.45
ELEV = (7.42, 12.42, CY + TH / 2, 3.85)
SB_BOX = (-14.2, 22.26, -10.0, 10.0)        # r02: west end moved from -22.26 so the sunk lecture-room front clears it
LECT_Y = -11.975                            # r02: partition between the lecture hall (B012) and its support room
LECT_HOLE = (-29.68 + TH / 2, -14.84 - TH / 2, LECT_Y + TH / 2, -CW - TH / 2)   # B slab opening under the tiered hall
SB_STAIR = (8.0, 17.5, 8.35, 9.70)          # straight service stair B -> SB, top at X''=8.0
LOBBY_CEIL = 5.30                           # r02: NE entrance lobby ceiling, above the 4.47 m portal glass head (RA1)
SPINE_CEIL = 5.30                           # r04 (RA9): continuous 5.30 m spine/crossing/under-gallery soffit NE of Y' -10.2
PASS_CEIL = 4.85                            # r04 (RA9): 1F NE passage 2x2 acoustic lay-in ceiling at bottom of Brown stone band
VEST_SOFFIT = 3.79                          # r04/r05 (PB2751): under-gallery soffit directly over SW vestibules 1H05/1H04
SOFFIT_Y = -13.6                            # r05: aligned cleanly to SW vestibule glass line (zero chunky hanging step boxes)
# r03 core block NE of the Brown atrium (RA4-RA7 513de6a3 measurement sheet; RA8 c8130e34).  Estimates unless noted.
BW_X = 7.22                                 # Brown wall NW face (X''), measured on the RQ6/RQ7 sheet
CORE_LAND = 1.0                             # core stair end landings (fits the 4.06 m enclosure)
CORE_HOLE = (8.37, 11.425, -2.63, 1.17)     # slab opening over the core stair (near-end landing kept)
CORE_CEIL_HOLE = (7.37, 11.425, -2.63, 1.17)
CORE_Y = (-6.11, -2.90)                     # elevator / shaft core (Y'), SW wall 0.18, divider 0.27 to the stair
JOG = (5.525, 13.275, 3.935)                # 2F/3F corridor jog round the stair (RA8 a estimate 5.6..12.2 clear, Y'
                                            # 1.36..3.86; SE end moved to 13.2 clear so the return is 1.6 m wide)
GAL_X = 4.20                                # 2F gallery front |X''| (RA8 e)
PASS_Y = (1.36, 8.11)                       # 1F NE passage between the core and the Starbucks (RA6)
UPL_Y = 8.175                               # 2F/3F upper elevator lobby SW wall |Y'| (RA8 b, estimate)
CARS = (10.45, 12.95)                       # elevator car centres X'' (RA8 b: passenger + freight; positions estimate)
SHAFTS = (9.2, 11.7, 14.2)                  # shaft dividers X'' (estimate)
CLOSET = (11.575, 14.765, -2.75, -1.40)     # janitor closet SE of the stair (estimate)
EDGE_MOD = {('1F', 1, 7.42): None,          # lobby | passage + Starbucks: built by the r03 Starbucks front instead
            ('2F', 1, 7.42): (JOG[2], IN_Y), ('3F', 1, 7.42): (JOG[2], IN_Y),     # NE of the jog only
            ('3F', -1, 7.42): (UPL_Y, IN_Y)}                                       # 3F side corridor opens here
EDGE_DOORS = {('1F', 1, -7.42): ((6.95, 1.85),)}                                     # r05: true closed double-door pair (BEP 1F plan E1)
PARTS = []                                  # (level, axis, c, a0, a1, th) for troffer clearance
TROW = [0.0] + [s * v for v in (3.0, 5.4, 7.8, 10.2, 12.6, 15.0) for s in (1, -1)]


def cells(x0, x1, y0, y1, holes):
    xs = sorted({x0, x1} | {v for h in holes for v in (h[0], h[1]) if x0 < v < x1})
    ys = sorted({y0, y1} | {v for h in holes for v in (h[2], h[3]) if y0 < v < y1})
    out = []
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            cx, cy = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            if any(h[0] < cx < h[1] and h[2] < cy < h[3] for h in holes):
                continue
            out.append((xs[i], xs[i + 1], ys[j], ys[j + 1]))
    return out


def stair_rect(k):
    n, f, d, y0, y1 = STAIRS[k]
    return (min(n, f), max(n, f), y0, y1)


def stair_ys(k):
    n, f, d, y0, y1 = STAIRS[k]
    return (y0 + TH, y1 - TH / 2) if y0 == CY else (y0 + TH / 2, y1 - TH / 2)


def stair_hole(k):
    """Slab opening over a switchback: the enclosure minus the floor landing at the near end."""
    n, f, d, y0, y1 = STAIRS[k]
    a = n + d * (TH / 2 + LAND)
    ya, yb = stair_ys(k)
    return (min(a, f), max(a, f), ya, yb)


def slab(mb, z_top, holes, top='vct', bottom='concrete', ext=(-FX, FX, -FY, FY), th=SLAB):
    for c in cells(ext[0], ext[1], ext[2], ext[3], holes):
        mb.box(c[0], c[1], c[2], c[3], z_top - th, z_top, 'paint_white', mats={'+z': top, '-z': bottom})


def floor_fin(mb, x0, x1, y0, y1, z, mat):
    zz = z + 0.004
    mb.face([(x0, y0, zz), (x1, y0, zz), (x1, y1, zz), (x0, y1, zz)], mat, nrm=(0, 0, 1))


def crosses(lv, x0, x1, y0, y1):
    for (l, ax, c, a0, a1, th) in PARTS:
        if l != lv:
            continue
        if ax == 'x' and y0 - th / 2 < c < y1 + th / 2 and a0 < x1 and a1 > x0:
            return True
        if ax == 'y' and x0 - th / 2 < c < x1 + th / 2 and a0 < y1 and a1 > y0:
            return True
    return False


def ceiling(mc, lv, z, holes, ext=(-IN_X - 0.02, IN_X + 0.02, -IN_Y - 0.02, IN_Y + 0.02), mat='ceiling_tile', lights=True):
    n = 0
    for (x0, x1, y0, y1) in cells(ext[0], ext[1], ext[2], ext[3], holes):
        mc.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat, nrm=(0, 0, -1))
        if not lights:
            continue
        xs_all = [bayc(k) for k in range(1, 19)] + [35.2, -35.2]
        xs_cor = xs_all + [j * BAY for j in range(-9, 10)]          # r02: corridor fixtures every ~1.86 m (ECN_HALL)
        for cy in TROW:
            for cx in (xs_cor if cy == 0.0 else xs_all):
                a0, a1, b0, b1 = cx - 0.6, cx + 0.6, cy - 0.3, cy + 0.3
                if a0 < x0 + 0.12 or a1 > x1 - 0.12 or b0 < y0 + 0.12 or b1 > y1 - 0.12:
                    continue
                if crosses(lv, a0, a1, b0, b1):
                    continue
                zt = z - 0.006
                mc.face([(a0, b0, zt), (a1, b0, zt), (a1, b1, zt), (a0, b1, zt)], 'troffer', nrm=(0, 0, -1))
                n += 1
    STATS['troffers'] = STATS.get('troffers', 0) + n


def iwall(mb, lv, axis, c, a0, a1, z0, z1, ops=(), mA='paint_cream', mB=None, th=TH):
    """Partition along X'' (axis 'x', at Y'=c) or along Y' (axis 'y', at X''=c); ops = (s0, s1, z0, z1)."""
    mB = mB or mA
    a0, a1 = min(a0, a1), max(a0, a1)
    PARTS.append((lv, axis, c, a0, a1, th))
    cuts = [(max(o[0], a0), min(o[1], a1), o[2], o[3]) for o in ops if o[1] > a0 and o[0] < a1]
    xs = sorted({a0, a1} | {v for o in cuts for v in o[:2]})
    for i in range(len(xs) - 1):
        s0, s1 = xs[i], xs[i + 1]
        if s1 - s0 < 1e-4:
            continue
        m = (s0 + s1) / 2
        hole = next((o for o in cuts if o[0] < m < o[1]), None)
        spans = [(z0, z1)] if hole is None else [(z0, hole[2]), (hole[3], z1)]
        for za, zb in spans:
            if zb - za < 1e-4:
                continue
            if axis == 'x':
                mb.box(s0, s1, c - th / 2, c + th / 2, za, zb, mA, mats={'+y': mB})
            else:
                mb.box(c - th / 2, c + th / 2, s0, s1, za, zb, mA, mats={'+x': mB})


def dop(s, z, w=1.0, h=2.13):
    return (s - w / 2, s + w / 2, z, z + h)


def door(md, axis, c, s, z, w=1.0, h=2.13, side=1, th=TH, leaf='wood_warm', open_=True):
    """Painted frame in an opening made with dop(); honey-wood leaf opened 90 degrees toward `side`, or closed
    with a narrow vision lite (r02, ECN_HALL photo: white frames, wood doors with vision panels)."""
    a, b = s - w / 2, s + w / 2

    def bx(s0, s1, d0, d1, z0, z1, m):
        if axis == 'x':
            md.box(s0, s1, c + d0, c + d1, z0, z1, m)
        else:
            md.box(c + d0, c + d1, s0, s1, z0, z1, m)
    e = th / 2 + 0.012
    fr = 'paint_white'
    bx(a, a + 0.05, -e, e, z, z + h, fr)
    bx(b - 0.05, b, -e, e, z, z + h, fr)
    bx(a, b, -e, e, z + h - 0.05, z + h, fr)
    lw = w - 0.12
    if open_:
        d0 = side * th / 2
        bx(a + 0.05, a + 0.095, min(d0, d0 + side * lw), max(d0, d0 + side * lw), z + 0.01, z + h - 0.06, leaf)
    else:
        l0, l1, zl0, zl1 = b - 0.38, b - 0.20, z + 1.0, z + 1.85
        bx(a + 0.06, l0, -0.022, 0.022, z + 0.01, z + h - 0.06, leaf)
        bx(l1, b - 0.06, -0.022, 0.022, z + 0.01, z + h - 0.06, leaf)
        bx(l0, l1, -0.022, 0.022, z + 0.01, zl0, leaf)
        bx(l0, l1, -0.022, 0.022, zl1, z + h - 0.06, leaf)
        if axis == 'x':
            md.face([(l0, c, zl0), (l1, c, zl0), (l1, c, zl1), (l0, c, zl1)], 'glass_door', nrm=(0, 1, 0))
        else:
            md.face([(c, l0, zl0), (c, l1, zl0), (c, l1, zl1), (c, l0, zl1)], 'glass_door', nrm=(1, 0, 0))


def rail(mb, p0, p1, w=0.05, h=0.05, mat='steel'):
    (x0, y0, z0), (x1, y1, z1) = p0, p1
    alongx = abs(x1 - x0) >= abs(y1 - y0)
    cs = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]

    def pt(p, a, b):
        return (p[0], p[1] + a, p[2] + b) if alongx else (p[0] + a, p[1], p[2] + b)
    A = [pt(p0, a, b) for a, b in cs]
    B = [pt(p1, a, b) for a, b in cs]
    for i in range(4):
        j = (i + 1) % 4
        mb.face([A[i], A[j], B[j], B[i]], mat)
    mb.face(A, mat); mb.face(B, mat)


def flight(mb, x0, d, y0, y1, z0, n, rh, tr, mat='stone_int', mat_nose='steel'):
    """n risers from z0, treads run in X'' direction d from x0. Returns the X'' of the top riser."""
    for i in range(n - 1):
        xa = x0 + d * i * tr
        xb = xa + d * tr
        zt = z0 + (i + 1) * rh
        mb.box(xa, xb, y0, y1, max(zt - rh - 0.26, GRADE), zt, mat)
        mb.box(xa, xa + d * 0.04, y0 + 0.05, y1 - 0.05, zt, zt + 0.004, mat_nose)
    return x0 + d * (n - 1) * tr


def switchback(mb, k, za, zb, mat='stone_int', land=None):
    n_, f_, d, _y0, _y1 = STAIRS[k]
    land = land or LAND
    xa = n_ + d * TH / 2
    xf = f_ - d * TH / 2
    ya, yb = stair_ys(k)
    ym = (ya + yb) / 2
    nr = max(4, int(round((zb - za) / 0.175)))
    n1 = nr // 2
    n2 = nr - n1
    rh = (zb - za) / nr
    run = abs(xf - xa) - 2 * land
    tr = min(0.30, run / max(n1 - 1, n2 - 1))
    x1s = xa + d * land
    zmid = za + n1 * rh
    xe1 = flight(mb, x1s, d, ya, ym - 0.1, za, n1, rh, tr, mat)
    x2s = x1s + d * (n2 - 1) * tr
    xl = xe1 if d * xe1 < d * x2s else x2s
    mb.box(min(xl, xf), max(xl, xf), ya, yb, zmid - 0.26, zmid, mat)
    flight(mb, x2s, -d, ym + 0.1, yb, zmid, n2, rh, tr, mat)
    for yy, (p, q) in ((ym - 0.13, ((x1s, za), (xe1, zmid))), (ym + 0.13, ((x2s, zmid), (x1s, zb)))):
        rail(mb, (p[0], yy, p[1] + 0.92), (q[0], yy, q[1] + 0.92))
    mb.box(min(x1s, xe1), max(x1s, xe1), ym - 0.1, ym + 0.1, max(za - 0.2, GRADE), za + 0.02, mat)
    STATS['stair_risers'] = STATS.get('stair_risers', 0) + nr


# ---------------------------------------------------------------- furniture library (linked duplicates)
LIB = {}
INST = {'n': 0}


def mb_mesh(mb):
    me = bpy.data.meshes.new(PFX + mb.name)
    me.from_pydata(mb.v, [], mb.f)
    uvl = me.uv_layers.new(name='UVMap')
    flat = []
    for poly in me.polygons:
        for li in poly.loop_indices:
            flat.extend(mb.uv[me.loops[li].vertex_index])
    uvl.data.foreach_set('uv', flat)
    for m in mb.mats:
        me.materials.append(MATS[m])
    me.polygons.foreach_set('material_index', mb.mi)
    me.validate(clean_customdata=False)
    me.update()
    return me


def libdef(name, fn):
    mb = MB('lib_' + name, 'furniture')
    mb.raw = True
    fn(mb)
    LIB[name] = mb_mesh(mb)


def inst(name, x, y, z=0.0, yaw=0.0, col='furniture'):
    ob = bpy.data.objects.new(PFX + name, LIB[name])
    lx, ly = loc(x, y)
    ob.matrix_world = Matrix.Translation((lx, ly, z)) @ Matrix.Rotation(FR['ang'] + yaw, 4, 'Z')
    COLS[col].objects.link(ob)
    ob.parent = ROOT
    INST['n'] += 1
    return ob


def _desk(m):
    m.box(-0.75, 0.75, -0.375, 0.375, 0.72, 0.75, 'wood')
    m.box(-0.75, -0.72, -0.375, 0.375, 0.0, 0.72, 'wood')
    m.box(0.72, 0.75, -0.375, 0.375, 0.0, 0.72, 'wood')
    m.box(-0.72, 0.72, 0.30, 0.33, 0.25, 0.72, 'wood')
    m.box(-0.30, 0.25, 0.12, 0.17, 0.75, 1.10, 'black_plastic')            # monitor
    m.box(-0.28, 0.23, 0.115, 0.12, 0.77, 1.08, 'screen_lit')
    m.box(-0.06, 0.01, 0.15, 0.25, 0.75, 0.80, 'black_plastic')


def _chair(m):
    m.box(-0.23, 0.23, -0.23, 0.23, 0.42, 0.48, 'seat_blue')
    m.box(-0.23, 0.23, 0.20, 0.25, 0.48, 0.92, 'chair_grey')
    m.box(-0.025, 0.025, -0.025, 0.025, 0.06, 0.42, 'steel')
    m.box(-0.28, 0.28, -0.025, 0.025, 0.0, 0.06, 'chair_grey')
    m.box(-0.025, 0.025, -0.28, 0.28, 0.0, 0.06, 'chair_grey')


def _tchair(m):
    """r02: maroon tablet-arm chair (ECE2019_RICE, SE end of the studio); front = local -Y, tablet at the right."""
    m.box(-0.24, 0.24, -0.24, 0.22, 0.42, 0.49, 'maroon_chair')
    m.box(-0.23, 0.23, 0.20, 0.26, 0.49, 0.90, 'maroon_chair')
    m.box(-0.025, 0.025, -0.025, 0.025, 0.06, 0.42, 'steel')
    m.box(-0.28, 0.28, -0.025, 0.025, 0.0, 0.06, 'black_plastic')
    m.box(-0.025, 0.025, -0.28, 0.28, 0.0, 0.06, 'black_plastic')
    m.box(-0.45, -0.05, -0.40, -0.05, 0.70, 0.73, 'white_table')
    m.box(-0.27, -0.24, -0.10, 0.05, 0.49, 0.70, 'steel')


def _table(m):
    m.box(-0.9, 0.9, -0.45, 0.45, 0.71, 0.74, 'white_table')
    for sx in (-0.85, 0.82):
        for sy in (-0.40, 0.37):
            m.box(sx, sx + 0.03, sy, sy + 0.03, 0.0, 0.71, 'steel')


def _bench(m):
    m.box(-1.8, 1.8, -0.75, 0.75, 0.0, 0.88, 'paint_white')
    m.box(-1.82, 1.82, -0.77, 0.77, 0.88, 0.92, 'lab_top')
    for sx in (-1.75, -0.02, 1.71):
        m.box(sx, sx + 0.04, -0.02, 0.02, 0.92, 1.75, 'steel')
    m.box(-1.8, 1.8, -0.18, 0.18, 1.45, 1.48, 'steel')
    m.box(-1.2, -0.6, -0.65, -0.25, 0.92, 1.25, 'equip_green')
    m.box(0.4, 1.0, 0.25, 0.62, 0.92, 1.10, 'black_plastic')
    m.box(0.45, 0.95, 0.24, 0.25, 0.96, 1.07, 'screen_lit')


def _hood(m):
    m.box(-0.9, 0.9, -0.42, 0.42, 0.0, 0.9, 'paint_white')
    m.box(-0.9, 0.9, -0.42, 0.42, 0.9, 0.94, 'lab_top')
    m.box(-0.9, -0.8, -0.42, 0.42, 0.94, 2.30, 'paint_white')
    m.box(0.8, 0.9, -0.42, 0.42, 0.94, 2.30, 'paint_white')
    m.box(-0.9, 0.9, -0.42, 0.42, 1.95, 2.40, 'paint_white')
    m.box(-0.8, 0.8, 0.30, 0.42, 0.94, 1.95, 'black_plastic')
    m.face([(-0.8, -0.40, 1.00), (0.8, -0.40, 1.00), (0.8, -0.40, 1.90), (-0.8, -0.40, 1.90)], 'glass', nrm=(0, -1, 0))


def _shelf(m):
    m.box(-0.45, 0.45, -0.2, 0.2, 0.0, 0.03, 'wood')
    m.box(-0.45, -0.42, -0.2, 0.2, 0.0, 2.0, 'wood')
    m.box(0.42, 0.45, -0.2, 0.2, 0.0, 2.0, 'wood')
    m.box(-0.45, 0.45, 0.17, 0.2, 0.0, 2.0, 'wood')
    for z in (0.4, 0.8, 1.2, 1.6, 1.97):
        m.box(-0.42, 0.42, -0.2, 0.17, z, z + 0.03, 'wood')
    for z, c in ((0.43, 'paint_maroon'), (0.83, 'paint_bluegrey'), (1.23, 'paint_cream'), (1.63, 'paint_maroon')):
        m.box(-0.40, 0.25, -0.12, 0.15, z, z + 0.27, c)


def _cafe_table(m):
    m.cyl(0, 0, 0.38, 0.72, 0.75, 'wood_warm', seg=16)
    m.cyl(0, 0, 0.03, 0.02, 0.72, 'steel', seg=8)
    m.cyl(0, 0, 0.22, 0.0, 0.02, 'steel', seg=12)


def _stool(m):
    m.cyl(0, 0, 0.20, 0.44, 0.48, 'chair_grey', seg=12)
    m.cyl(0, 0, 0.025, 0.02, 0.44, 'steel', seg=6)
    m.cyl(0, 0, 0.18, 0.0, 0.02, 'steel', seg=10)


def _lounge(m):
    m.box(-0.42, 0.42, -0.40, 0.40, 0.10, 0.42, 'lounge_red')
    m.box(-0.42, 0.42, 0.25, 0.40, 0.42, 0.85, 'lounge_red')
    m.box(-0.42, -0.30, -0.40, 0.40, 0.42, 0.62, 'lounge_red')
    m.box(0.30, 0.42, -0.40, 0.40, 0.42, 0.62, 'lounge_red')
    m.box(-0.38, 0.38, -0.36, 0.36, 0.0, 0.10, 'black_plastic')


def _lseat(m, left=False):
    """r02: fixed tiered-hall seat with a tablet arm (registrar: 'fixed seating', 9 left-handed); front = local -Y."""
    for sx in (-0.295, 0.26):
        m.box(sx, sx + 0.035, -0.22, 0.26, 0.0, 0.64, 'chair_grey')        # end standards / arm rests
    m.box(-0.25, 0.25, -0.22, 0.20, 0.42, 0.48, 'seat_blue')                # seat pan
    m.box(-0.25, 0.25, 0.20, 0.27, 0.46, 0.94, 'seat_blue')                 # back cushion
    m.box(-0.255, 0.255, 0.27, 0.30, 0.44, 0.96, 'chair_grey')              # back shell
    t0, t1 = (0.0, 0.30) if left else (-0.30, 0.0)
    m.box(t0, t1, -0.40, -0.08, 0.70, 0.72, 'white_table')                  # tablet arm (deployed)


def _lseat_l(m):
    _lseat(m, True)


def _ahu(m):
    m.box(-2.0, 2.0, -0.9, 0.9, 0.0, 2.2, 'equip_green')
    m.box(-2.05, 2.05, -0.95, 0.95, 0.0, 0.12, 'mech_grey')
    for x in (-1.0, 0.0, 1.0):
        m.box(x - 0.02, x + 0.02, -0.92, -0.9, 0.12, 2.2, 'mech_grey')
    m.cyl(1.4, 0.0, 0.32, 2.2, 3.4, 'steel', seg=12)


def _pump(m):
    m.box(-0.6, 0.6, -0.4, 0.4, 0.0, 0.15, 'concrete')
    m.cyl(0.0, 0.0, 0.28, 0.15, 0.95, 'equip_green', seg=12)
    m.box(-0.5, -0.2, -0.15, 0.15, 0.15, 0.55, 'mech_grey')


def build_library():
    for nm, fn in (('desk', _desk), ('chair', _chair), ('table', _table), ('bench', _bench), ('hood', _hood),
                   ('shelf', _shelf), ('cafe_table', _cafe_table), ('stool', _stool), ('lounge', _lounge),
                   ('lseat', _lseat), ('lseat_l', _lseat_l), ('ahu', _ahu), ('pump', _pump),
                   ('tchair', _tchair)):
        libdef(nm, fn)


# ---------------------------------------------------------------- level layouts (estimates, interior_layout.md)
def yaw_face(ox, oy):
    """Yaw for a library item whose front (local -Y) should face F'' direction (ox, oy)."""
    return math.atan2(ox, -oy)


def zones(lv):
    """(side, x0, x1, kind) per level; side -1 = SW half (Y' < 0), +1 = NE half."""
    E = IN_X
    if lv == 'B':
        return [(-1, -E, -29.68, 'storage'), (-1, -29.68, -14.84, 'lecture'), (-1, -14.84, -7.42, 'class'),
                (-1, -7.42, 0.0, 'lab'), (-1, 0.0, 7.42, 'lab'), (-1, 7.42, 14.84, 'lab'), (-1, 14.84, 22.26, 'lab'),
                (-1, 22.26, 29.68, 'storage'), (-1, 29.68, E, 'mech'),
                (1, -E, -29.68, 'tunnel'), (1, -29.68, -22.26, 'stair'), (1, -22.26, -14.84, 'lab'), (1, -14.84, -7.42, 'lab'),
                (1, -7.42, 0.0, 'lab'), (1, 0.0, 7.42, 'lab'), (1, 7.42, 14.84, 'elev'), (1, 14.84, 22.26, 'sbstair'),
                (1, 22.26, 29.68, 'stair'), (1, 29.68, E, 'storage')]
    if lv == '1F':
        return [(-1, -E, -29.68, 'suite'), (-1, -29.68, -22.26, 'openoffice'), (-1, -22.26, -14.84, 'openoffice'),
                (-1, -14.84, -7.42, 'reception'), (-1, -7.42, 7.42, 'atrium'), (-1, 7.42, 14.84, 'secore'),
                (-1, 14.84, 29.68, 'rice'), (-1, 29.68, E, 'suite'),
                (1, -E, -29.68, 'suite'), (1, -29.68, -22.26, 'stair'), (1, -22.26, -14.84, 'suite'), (1, -14.84, -7.42, 'suite'),
                (1, -7.42, 7.42, 'lobby'), (1, 7.42, 14.84, 'sbux'),
                (1, 14.84, 22.26, 'suite'), (1, 22.26, 29.68, 'stair'), (1, 29.68, E, 'suite')]
    if lv == '2F':
        return [(-1, -E, -29.68, 'suite'), (-1, -29.68, -22.26, 'lab'), (-1, -22.26, -14.84, 'lab'), (-1, -14.84, -7.42, 'lab'),
                (-1, -7.42, 7.42, 'void'), (-1, 7.42, 14.84, 'coreup'), (-1, 14.84, 22.26, 'lab'), (-1, 22.26, 29.68, 'lab'),
                (-1, 29.68, E, 'suite'),
                (1, -E, -29.68, 'bridge'), (1, -29.68, -22.26, 'stair'), (1, -22.26, -14.84, 'lab'), (1, -14.84, -7.42, 'lab'),
                (1, -7.42, -3.71, 'svc'), (1, -3.71, 3.71, 'office1'), (1, 3.71, 7.42, 'svc'), (1, 7.42, 14.84, 'nejog'),
                (1, 14.84, 22.26, 'lab'),
                (1, 22.26, 29.68, 'stair'), (1, 29.68, E, 'bridge')]
    z = [(-1, -E, -29.68, 'suite')] + [(-1, x, x + 7.42, 'suite3') for x in (-29.68, -22.26, -14.84, -7.42)]
    z += [(-1, 0.0, 5.525, 'suite'), (-1, 5.525, 7.42, 'sidecorr'), (-1, 7.42, 14.84, 'coreup')]     # r03 (RA8 c)
    z += [(-1, x, x + 7.42, 'suite3') for x in (14.84, 22.26)]
    z += [(-1, 29.68, E, 'suite'), (1, -E, -29.68, 'suite'), (1, -29.68, -22.26, 'stair'), (1, -22.26, -14.84, 'suite3'),
          (1, -14.84, -7.42, 'suite3'), (1, -7.42, 0.0, 'suite3'), (1, 0.0, 7.42, 'suite3'), (1, 7.42, 14.84, 'nejog'),
          (1, 14.84, 22.26, 'suite3'), (1, 22.26, 29.68, 'stair'), (1, 29.68, E, 'suite')]
    return z


def office_set(z, cx, sd, yout, yin, n=1, shelf_dx=None):
    """Desk + chair facing the window wall (Y'=sd*yout side), shelf on the inner wall."""
    offs = [0.0] if n == 1 else [-1.6, 1.6]
    for dx in offs:
        inst('desk', cx + dx, sd * (yout - 1.1), z, yaw_face(0, -sd))
        inst('chair', cx + dx, sd * (yout - 1.8), z, yaw_face(0, sd))
    sdx = shelf_dx if shelf_dx is not None else (1.1 if n == 1 else 0.0)
    inst('shelf', cx + sdx, sd * (yin + TH / 2 + 0.22), z, yaw_face(0, sd))


def conf_set(z, cx, cy, n_tab=2):
    for i in range(n_tab):
        inst('table', cx + (i - (n_tab - 1) / 2) * 1.8, cy, z, 0.0)
    w = n_tab * 1.8
    for i in range(n_tab * 2):
        x = cx - w / 2 + 0.45 + i * 0.9
        inst('chair', x, cy - 0.85, z, yaw_face(0, 1))
        inst('chair', x, cy + 0.85, z, yaw_face(0, -1))


def lab_set(z, x0, x1, sd, y_in=CW, hood_wall=True):
    w = x1 - x0
    for fx in (1 / 3, 2 / 3):
        for yy in (IN_Y - 2.8, IN_Y - 7.0):
            if yy - 1.8 > abs(y_in) + 0.8:
                inst('bench', x0 + w * fx, sd * yy, z, math.pi / 2)
    if hood_wall:
        for yy in (abs(y_in) + 2.0, abs(y_in) + 3.9):
            inst('hood', x0 + TH / 2 + 0.43, sd * yy, z, yaw_face(1, 0))
    inst('shelf', x1 - TH / 2 - 0.21, sd * (abs(y_in) + 1.4), z, yaw_face(-1, 0))


def zone(lv, sd, x0, x1, kind, mw, md, mx, corr, open_corr):
    z0, z1 = LV[lv], CEIL[lv] + 0.05
    cx = (x0 + x1) / 2
    aY = lambda v: sd * v                                       # Y' on this side

    def cdoor(x, w=1.0, leaf='wood_warm'):
        corr[sd].append(dop(x, z0, w))
        shut = int(math.floor((x + 40.0) / BAY)) % 2 == 1          # r02: about half the corridor doors closed
        door(md, 'x', sd * CW, x, z0, w, side=sd, leaf=leaf, open_=not shut)

    def sub(y, doors_x, x_a=x0, x_b=x1):
        iwall(mw, lv, 'x', aY(y), x_a, x_b, z0, z1, [dop(x, z0) for x in doors_x])
        for x in doors_x:
            door(md, 'x', aY(y), x, z0, side=sd)
    if kind in ('lab', 'storage', 'mech', 'openoffice', 'reception', 'conf', 'class', 'office1'):
        cdoor(x0 + 1.2 if kind != 'office1' else x0 + 0.9)
        if kind == 'lab':
            lab_set(z0, x0, x1, sd)
        elif kind == 'storage':
            for i in range(4):
                for j in range(5):
                    inst('shelf', x0 + 1.3 + i * 1.6, aY(CW + 2.0 + j * 2.6), z0, yaw_face(1, 0))
        elif kind == 'mech':
            inst('ahu', cx, aY(9.0), z0, 0.0)
            inst('pump', cx - 2.0, aY(4.5), z0, 0.0)
            inst('pump', cx + 1.0, aY(4.5), z0, 0.0)
        elif kind == 'openoffice':
            for i, dx in enumerate((-2.0, 2.0)):
                for yy in (IN_Y - 1.4, IN_Y - 4.6, IN_Y - 7.8):
                    inst('desk', cx + dx, aY(yy), z0, yaw_face(0, -sd))
                    inst('chair', cx + dx, aY(yy - 0.75), z0, yaw_face(0, sd))
            for yy in (IN_Y - 10.5, IN_Y - 12.0):
                inst('shelf', x0 + TH / 2 + 0.21, aY(yy), z0, yaw_face(1, 0))
        elif kind == 'reception':
            mx.box(x0 + 1.0, x1 - 1.5, aY(CW + 3.0), aY(CW + 3.6), z0, z0 + 1.05, 'wood')
            mx.box(x0 + 0.95, x1 - 1.45, aY(CW + 2.95), aY(CW + 3.65), z0 + 1.05, z0 + 1.09, 'stone_int')
            office_set(z0, cx, sd, IN_Y, CW, 2)
            for i in range(3):
                inst('lounge', x0 + 1.4 + i * 1.0, aY(CW + 1.0), z0, yaw_face(0, sd))
        elif kind == 'conf':
            conf_set(z0, cx, aY(IN_Y - 5.0), 3)
            wb = x1 - TH / 2 - 0.01
            mx.face([(wb, aY(IN_Y - 7.0), z0 + 0.9), (wb, aY(IN_Y - 3.0), z0 + 0.9), (wb, aY(IN_Y - 3.0), z0 + 2.1),
                     (wb, aY(IN_Y - 7.0), z0 + 2.1)], 'screen_lit', nrm=(-1, 0, 0))
        elif kind == 'class':
            for r in range(3):
                xr = x0 + 2.3 + r * 1.75
                for j in range(6):
                    yy = CW + 1.6 + j * 2.25
                    inst('table', xr, aY(yy), z0, math.pi / 2)
                    for dy in (-0.45, 0.45):
                        inst('chair', xr + 0.75, aY(yy) + dy, z0, yaw_face(-1, 0))
            wb = x0 + TH / 2 + 0.01
            mx.face([(wb, aY(CW + 3.6), z0 + 0.9), (wb, aY(CW + 10.85), z0 + 0.9), (wb, aY(CW + 10.85), z0 + 2.1),
                     (wb, aY(CW + 3.6), z0 + 2.1)], 'whiteboard', nrm=(1, 0, 0))
        elif kind == 'office1':
            office_set(z0, cx, sd, IN_Y, CW, 1)
            conf_set(z0, cx, aY(5.0), 1)
    elif kind == 'svc':                      # r02: windowless 2F NE rooms beside the portal (pb315 elevation: no 2F
        cdoor(x0 + 0.9 if x0 < JOG[0] < x1 else cx, 0.9)       # windows at bays 8 and 11) - IT / service store (estimate)
        sub(8.0, [cx])
        mx.box(x0 + TH / 2, x0 + TH / 2 + 0.6, aY(CW + 1.0), aY(CW + 1.8), z0, z0 + 0.6, 'stone_int')
        mx.box(x1 - TH / 2 - 0.8, x1 - TH / 2 - 0.2, aY(4.4), aY(5.4), z0, z0 + 2.0, 'black_plastic')
        for j in range(3):
            inst('shelf', x0 + TH / 2 + 0.21, aY(9.6 + j * 1.6), z0, yaw_face(1, 0))
            inst('shelf', x1 - TH / 2 - 0.21, aY(9.6 + j * 1.6), z0, yaw_face(-1, 0))
    elif kind in ('suite', 'suite3', 'bridge', 'tunnel'):
        ys = 12.5 if kind == 'bridge' else 9.0
        if kind == 'bridge':
            open_corr[sd].append((x0, x1))
            sub(ys, [cx + 1.6])
            inst('lounge', cx - 1.5, aY(4.5), z0, yaw_face(1 if x0 < 0 else -1, 0))
            inst('lounge', cx - 1.5, aY(3.5), z0, yaw_face(1 if x0 < 0 else -1, 0))
            office_set(z0, cx, sd, IN_Y, ys, 1, shelf_dx=-1.1)
        elif kind == 'suite3':
            sub(ys, [x0 + 2.6, x1 - 2.6])
            iwall(mw, lv, 'y', cx, aY(ys), aY(IN_Y), z0, z1)
            for ox, sdx in ((x0 + 1.855, -1.1), (x1 - 1.855, 1.1)):      # shelves clear of the suite doors
                office_set(z0, ox, sd, IN_Y, ys, 1, shelf_dx=sdx)
            cdoor(x0 + 1.2)
            conf_set(z0, cx, aY((CW + ys) / 2 + 0.3), 2)
        else:
            ys_use = 11.2 if (lv == '1F' and sd == 1 and x1 > 30.0) else ys       # r04: clears SE 1F bridge-door recess (Y' 8.22..10.33)
            sub(ys_use, [cx + 1.6])
            cdoor(cx - 1.6)
            office_set(z0, cx, sd, IN_Y, ys_use, 2)
            if kind == 'tunnel':
                for j in range(3):
                    inst('shelf', cx + 2.5, aY(CW + 1.5 + j * 1.2), z0, yaw_face(-1, 0))
            else:
                conf_set(z0, cx, aY((CW + ys_use) / 2 + 0.2), 2)
    elif kind == 'stair':
        k = 'SE' if x0 > 0 else 'NW'
        n_, f_, d, y0, y1 = STAIRS[k]
        iwall(mw, lv, 'x', aY(y1), x0, x1, z0, ZTOP[lv])            # enclosure back wall, slab to slab
        iwall(mw, lv, 'x', sd * CW, x0, x1, z1, ZTOP[lv])           # corridor wall above the ceiling line
        cdoor(n_ + d * (TH / 2 + 0.75))
        office_set(z0, cx, sd, IN_Y, y1, 2)
    elif kind == 'sbstair':
        n_, f_, d, y0, y1 = STAIRS['SB']
        iwall(mw, lv, 'x', aY(y0), x0, x1, z0, z1, [dop(n_ + 0.85, z0)])
        door(md, 'x', aY(y0), n_ + 0.85, z0, side=sd)
        iwall(mw, lv, 'x', aY(y1), x0, x1, z0, z1)
        cdoor(x0 + 1.2)
        inst('ahu', cx + 0.8, aY(3.4), z0, 0.0)
    elif kind == 'elev':
        e0, e1 = 7.42, 12.42
        if lv == '1F':         # shaft divider, full height 1F -> roof slab (r02: basement not modelled)
            iwall(mw, lv, 'y', e0 + 2.5, aY(CW), aY(3.85), LV['1F'], LV['R'] - SLAB, mA='concrete', mB='concrete')
        iwall(mw, lv, 'x', aY(3.85), e0, e1, z0, z1, mA='concrete', mB='paint_cream')
        iwall(mw, lv, 'y', e1, aY(CW), aY(9.5), z0, z1, [dop(5.2, z0), dop(8.2, z0)] if sd > 0 else [])
        for yy in (5.2, 8.2):
            door(md, 'y', e1, yy, z0, side=-1)
        iwall(mw, lv, 'x', aY(6.675), e0, e1, z0, z1, mA='paint_white')
        iwall(mw, lv, 'x', aY(9.5), e0, x1, z0, z1, [dop(x1 - 1.2, z0)])
        door(md, 'x', aY(9.5), x1 - 1.2, z0, side=sd)
        open_corr[sd].append((e1 + 0.3, x1 - 0.3))
        for xx in (e0 + 1.25, e0 + 3.75):                      # elevator doors on the corridor face
            mx.box(xx - 0.55, xx + 0.55, aY(CY - 0.012), aY(CY), z0, z0 + 2.2, 'elevator')
            mx.box(xx - 0.65, xx + 0.65, aY(CY - 0.02), aY(CY), z0 + 2.2, z0 + 2.4, 'brushed_metal')
        for yy0, yy1 in ((3.85 + TH / 2, 6.6), (6.75, 9.5 - TH / 2)):        # restrooms: counter + stalls
            mx.box(e0 + TH / 2, e0 + 0.65, aY(yy0 + 0.3), aY(yy1 - 0.3), z0, z0 + 0.86, 'stone_int')
            for i in range(3):
                xs = e0 + 1.6 + i * 1.0
                mx.box(xs, xs + 0.03, aY(yy0 + 1.2), aY(yy1), z0 + 0.15, z0 + 1.95, 'paint_bluegrey')
        office_set(z0, (e0 + x1) / 2, sd, IN_Y, 9.5, 2)
    else:                                       # rice, cafe, lobby, lecture (atrium / void: nothing here)
        special_zone(lv, sd, x0, x1, kind, mw, md, mx, corr, open_corr)


def build_level(lv):
    mw = MB('walls_' + lv, 'interior'); md = MB('doors_' + lv, 'interior'); mx = MB('fitout_' + lv, 'interior')
    z0, z1 = LV[lv], CEIL[lv] + 0.05
    zs = zones(lv)
    corr, open_corr = {-1: [], 1: []}, {-1: [], 1: []}
    edges = {}
    for (sd, x0, x1, kind) in zs:
        for x in (x0, x1):
            if abs(abs(x) - IN_X) > 1e-6:
                edges.setdefault((sd, round(x, 3)), []).append(kind)
    for (sd, x), kinds in sorted(edges.items()):
        if any(k in ('atrium', 'void') for k in kinds):
            continue
        rng = EDGE_MOD.get((lv, sd, x), (CW, IN_Y))                # r03: walls shortened / skipped round the core
        if rng is None:
            continue
        ops, dxs = [], []
        for k in ('SE', 'NW'):
            if 'stair' in kinds and abs(STAIRS[k][0] - x) < 1e-3:
                dxs.append(12.0)
        for yy in dxs:
            ops.append(dop(sd * yy, z0))
            door(md, 'y', x, sd * yy, z0, side=1 if x > 0 else -1)
        for yy, w in EDGE_DOORS.get((lv, sd, x), ()):            # r05: true closed double-door pair (BEP 1F plan E1)
            ops.append(dop(sd * yy, z0, w))
            if w >= 1.5:
                # single continuous white frame with twin honey-wood leaves, vision lites & paired steel pulls
                a_, b_, e_ = sd * yy - w / 2, sd * yy + w / 2, TH / 2 + 0.012
                md.box(x - e_, x + e_, a_, a_ + 0.05, z0, z0 + 2.13, 'paint_white')
                md.box(x - e_, x + e_, b_ - 0.05, b_, z0, z0 + 2.13, 'paint_white')
                md.box(x - e_, x + e_, a_, b_, z0 + 2.08, z0 + 2.13, 'paint_white')
                mid_ = sd * yy
                for la, lb in ((a_ + 0.055, mid_ - 0.008), (mid_ + 0.008, b_ - 0.055)):
                    vl0, vl1 = (la + lb) / 2 - 0.08, (la + lb) / 2 + 0.08
                    md.box(x - 0.022, x + 0.022, la, vl0, z0 + 0.01, z0 + 2.07, 'wood_warm')
                    md.box(x - 0.022, x + 0.022, vl1, lb, z0 + 0.01, z0 + 2.07, 'wood_warm')
                    md.box(x - 0.022, x + 0.022, vl0, vl1, z0 + 0.01, z0 + 1.05, 'wood_warm')
                    md.box(x - 0.022, x + 0.022, vl0, vl1, z0 + 1.85, z0 + 2.07, 'wood_warm')
                    md.face([(x + 0.002, vl0, z0 + 1.05), (x + 0.002, vl1, z0 + 1.05),
                             (x + 0.002, vl1, z0 + 1.85), (x + 0.002, vl0, z0 + 1.85)], 'glass_interior', nrm=(1, 0, 0))
                for py_ in (mid_ - 0.09, mid_ + 0.09):
                    md.box(x - 0.06, x + 0.06, py_ - 0.012, py_ + 0.012, z0 + 0.92, z0 + 1.24, 'steel')
            else:
                door(md, 'y', x, sd * yy, z0, w, side=1 if x > 0 else -1, open_=False)
        zt = ZTOP[lv] if 'stair' in kinds else z1                  # stair enclosures run slab to slab
        if lv == '1F' and 'lobby' in kinds:
            zt = max(zt, LOBBY_CEIL + 0.05)                        # r02: lobby side walls reach its higher ceiling
        if lv == '1F' and 'sbux' in kinds:
            zt = max(zt, PASS_CEIL + 0.05)                         # r04: NE passage SE end wall seals cleanly to 4.85 m ceiling
        iwall(mw, lv, 'y', x, sd * rng[0], sd * rng[1], z0, zt, ops)
    for (sd, x0, x1, kind) in zs:
        zone(lv, sd, x0, x1, kind, mw, md, mx, corr, open_corr)
        if kind in ('atrium', 'void', 'lobby'):
            open_corr[sd].append((x0, x1))
    if lv in ('1F', '2F', '3F'):           # r03: corridor walls give way to the core stair, the 1F passage and the jog
        open_corr[-1].append((BW_X, CLOSET[0]))
        open_corr[1].append((BW_X, 14.84) if lv == '1F' else (JOG[0], JOG[1]))
        if lv == '3F':
            open_corr[-1].append((JOG[0] + TH / 2, BW_X))              # 3F side corridor to the upper lobby
    if lv == '1F':                         # r02b: corridor walls stop at the back of the end-wall entrance alcoves
        for sd in (-1, 1):
            for a, b in ((-IN_X, -L + ALC_D + 0.20), (L - ALC_D - 0.20, IN_X)):
                corr[sd].append((a, b, z0 - 1.0, z1 + 1.0))
    for sd in (-1, 1):
        ops = list(corr[sd]) + [(a, b, z0 - 1.0, z1 + 1.0) for a, b in open_corr[sd]]
        iwall(mw, lv, 'x', sd * CW, -IN_X, IN_X, z0, z1, ops)
        posters(mx, lv, sd, z0, corr[sd], open_corr[sd])
    # exterior-wall inner skirting + corridor end treatment
    for m in (mw, md, mx):
        m.build()


def posters(mx, lv, sd, z0, ops, opens):
    """r02: framed posters on the corridor faces between doors (ECN_HALL photo shows regularly spaced framed
    posters); skips door openings, open fronts and the elevator lobby.  Corridor face at |Y'| = CY."""
    blocked = [(o[0] - 0.45, o[1] + 0.45) for o in ops] + [(a - 0.3, b + 0.3) for a, b in opens]
    if sd > 0:
        blocked.append((7.12, 12.72))
    last, n = -1e9, 0
    for j in range(-19, 20):
        xc = j * BAY / 2
        if abs(xc) > IN_X - 1.0 or xc - last < 3.0:
            continue
        if any(a < xc + 0.33 and b > xc - 0.33 for a, b in blocked):
            continue
        last = xc
        yb, yf = sd * CY, sd * (CY - 0.010)                                            # r05: slim 10 mm flush-mounted bronze frames
        mx.box(xc - 0.30, xc + 0.30, min(yb, yf), max(yb, yf), z0 + 1.28, z0 + 2.12, 'bronze',
               skip=('+y',) if sd > 0 else ('-y',))
        yp = sd * (CY - 0.012)
        mat = ('poster_a', 'poster_b', 'poster_c')[(j + (3 if sd > 0 else 0)) % 3]
        mx.face([(xc - 0.27, yp, z0 + 1.31), (xc + 0.27, yp, z0 + 1.31), (xc + 0.27, yp, z0 + 2.09), (xc - 0.27, yp, z0 + 2.09)],
                mat, nrm=(0, -sd, 0))
        n += 1
    STATS['posters'] = STATS.get('posters', 0) + n


def storefront(mx, md, y, a, b, z0, h=3.0):
    """Café glass front in the corridor wall: bronze-free aluminium frame, glass, door at the NW end."""
    g0 = a + 1.8                                                  # open double doorway at the NW end
    mx.face([(g0, y, z0 + 0.05), (b, y, z0 + 0.05), (b, y, z0 + h), (g0, y, z0 + h)], 'glass_door', nrm=(0, -1, 0))
    mx.face([(a, y, z0 + 2.36), (g0, y, z0 + 2.36), (g0, y, z0 + h), (a, y, z0 + h)], 'glass_door', nrm=(0, -1, 0))
    n = 5
    for i in range(n + 1):
        x = g0 + (b - g0) * i / n
        mx.box(x - 0.03, x + 0.03, y - 0.05, y + 0.05, z0 + 0.05, z0 + h, 'brushed_metal')
    mx.box(a, a + 0.06, y - 0.05, y + 0.05, z0, z0 + h, 'brushed_metal')
    mx.box(a, b, y - 0.05, y + 0.05, z0 + 2.3, z0 + 2.36, 'brushed_metal')
    mx.box(g0, b, y - 0.05, y + 0.05, z0 + 0.05, z0 + 0.15, 'brushed_metal')


ZTOP = {'B': LV['1F'] - SLAB, '1F': LV['2F'] - SLAB, '2F': LV['3F'] - SLAB, '3F': LV['R'] - SLAB}


def clad(mx, axis, c, nside, a0, a1, z0, z1, mat, off=0.006):
    """Finish quad on a wall face: wall centre line c, face on the nside (+1/-1) side."""
    w = c + nside * (TH / 2 + off)
    if axis == 'x':
        mx.face([(a0, w, z0), (a1, w, z0), (a1, w, z1), (a0, w, z1)], mat, nrm=(0, nside, 0))
    else:
        mx.face([(w, a0, z0), (w, a1, z0), (w, a1, z1), (w, a0, z1)], mat, nrm=(nside, 0, 0))


def vestibule(mx, sg, xi, xo, yi, ye, xd, z0, zv, ztop=None, dw=1.8):
    """r02 (BEP 1F plan E1): glazed entrance vestibule in a corner of the lobby / atrium.  xi: glazed side line
    (X''), xo: zone wall face, yi: inner door line (Y'), ye: facade inner face, xd: inner door-pair centre, zv:
    glazing head, ztop: closure up to a higher ceiling.  Positions scaled from the plan (estimates)."""
    ns = 1 if ye > yi else -1
    mx.box(xi - 0.3, xi + 0.3, yi + ns * 0.15, yi - ns * 0.75, z0, ztop or zv + 0.08, 'stone_int')   # corner post
    ga, gb = sorted((xi + sg * 0.3, xo))
    ha, hb = sorted((yi + ns * 0.15, ye))
    mx.face([(ga, yi, z0), (gb, yi, z0), (gb, yi, zv), (ga, yi, zv)], 'glass_vestibule', nrm=(0, -ns, 0))
    mx.face([(xi, ha, z0), (xi, hb, z0), (xi, hb, zv), (xi, ha, zv)], 'glass_vestibule', nrm=(-sg, 0, 0))
    for za, zb in ((z0, z0 + 0.10), (zv - 0.08, zv)):                          # sills and heads
        mx.box(ga, gb, yi - 0.04, yi + 0.04, za, zb, 'brushed_metal')
        mx.box(xi - 0.04, xi + 0.04, ha, hb, za, zb, 'brushed_metal')
    for yy in (ha, (ha + hb) / 2, hb):
        mx.box(xi - 0.04, xi + 0.04, yy - 0.04, yy + 0.04, z0, zv, 'brushed_metal')
    d0, d1 = xd - dw / 2, xd + dw / 2
    for xx in (ga, d0, xd, d1, gb):
        mx.box(xx - 0.04, xx + 0.04, yi - 0.04, yi + 0.04, z0, zv, 'brushed_metal')
    mx.box(d0, d1, yi - 0.04, yi + 0.04, z0 + 2.22, z0 + 2.30, 'brushed_metal')     # door head
    for xh in (xd - 0.12, xd + 0.12):                                              # pull handles
        mx.box(xh - 0.015, xh + 0.015, yi - 0.10, yi + 0.10, z0 + 0.85, z0 + 1.35, 'steel')
    mx.box(xi, xo, yi, ye, zv, zv + 0.08, 'paint_white')                            # vestibule ceiling
    if ztop:
        mx.face([(ga, yi, zv + 0.08), (gb, yi, zv + 0.08), (gb, yi, ztop), (ga, yi, ztop)], 'paint_cream', nrm=(0, -ns, 0))
        mx.face([(xi, ha, zv + 0.08), (xi, hb, zv + 0.08), (xi, hb, ztop), (xi, ha, ztop)], 'paint_cream', nrm=(-sg, 0, 0))
    xa, xb = sorted((xi, xo))
    ya, yb = sorted((yi, ye))
    mx.face([(xa + 0.1, ya + 0.1, z0 + 0.008), (xb - 0.1, ya + 0.1, z0 + 0.008), (xb - 0.1, yb - 0.1, z0 + 0.008),
             (xa + 0.1, yb - 0.1, z0 + 0.008)], 'carpet_grey', nrm=(0, 0, 1))       # entrance mat
    STATS['vestibules'] = STATS.get('vestibules', 0) + 1


def r03_zone(lv, sd, x0, x1, kind, mw, md, mx, corr, open_corr):
    """r03 core block between the Brown atrium and the Rice studio (RA4-RA8, research commits 513de6a3 / c8130e34).
    Positions, sizes and finishes are estimates scaled from the BEP plans and the cached photos."""
    z0, zc = LV[lv], CEIL[lv] + 0.05
    if kind == 'secore':
        r03_secore(lv, mw, md, mx, z0)
        build_core(lv, mw, md, mx, corr)
    elif kind == 'sbux':
        r03_sbux(lv, mx, z0)
    elif kind == 'coreup':                   # 2F / 3F upper elevator lobby (RA8 b) + lab behind it
        floor_fin(mx, x0, x1 - TH / 2, -UPL_Y + TH / 2, CORE_Y[0], z0, 'terrazzo')
        iwall(mw, lv, 'x', -UPL_Y, x0, x1, z0, zc, [dop(9.0, z0)])
        door(md, 'x', -UPL_Y, 9.0, z0, side=-1)
        # r05: framed floor directory on SE end wall of upper elevator lobby + ceiling downlights so lobby reads crisp & bright
        xw_l = x1 - TH / 2
        mx.box(xw_l - 0.025, xw_l, -7.65, -6.55, z0 + 1.25, z0 + 2.05, 'bronze', skip=('+x',))
        mx.face([(xw_l - 0.028, -7.60, z0 + 1.30), (xw_l - 0.028, -6.60, z0 + 1.30),
                 (xw_l - 0.028, -6.60, z0 + 2.00), (xw_l - 0.028, -7.60, z0 + 2.00)], 'screen_dir', nrm=(-1, 0, 0))
        for lx_ in (9.2, 11.4, 13.6):
            disc(mx, lx_, -7.12, CEIL[lv] - 0.005, 0.12, 'pendant_bright')
        lab_set(z0, x0, x1, sd, y_in=UPL_Y)
        build_core(lv, mw, md, mx, corr)
    elif kind == 'nejog':                    # 2F / 3F corridor jog round the core stair (RA8 a)
        xd = 9.0 if lv == '2F' else 8.6
        iwall(mw, lv, 'x', JOG[2], JOG[0], JOG[1], z0, zc, [dop(xd, z0)])
        door(md, 'x', JOG[2], xd, z0, side=1)
        for xx in (JOG[0], JOG[1]):
            iwall(mw, lv, 'y', xx, CW, JOG[2], z0, zc)
        # r05: wayfinding signage & extra lighting in 2F/3F corridor jog
        mx.box(BW_X - 0.02, BW_X, -0.55, 0.55, z0 + 1.30, z0 + 2.05, 'bronze', skip=('+x',))
        mx.face([(BW_X - 0.022, -0.50, z0 + 1.35), (BW_X - 0.022, 0.50, z0 + 1.35),
                 (BW_X - 0.022, 0.50, z0 + 2.00), (BW_X - 0.022, -0.50, z0 + 2.00)], 'poster_b', nrm=(-1, 0, 0))
        for lx_, ly_ in ((6.4, 2.6), (9.4, 2.6), (12.4, 2.6)):
            disc(mx, lx_, ly_, CEIL[lv] - 0.005, 0.12, 'pendant_bright')
        corr[sd].append(dop(14.1, z0, 0.9))
        door(md, 'x', CW, 14.1, z0, 0.9, side=1, open_=False)
        if lv == '2F':
            r03_racks(mx, z0)
        else:
            lab_set(z0, x0, x1, sd, y_in=JOG[2])
    elif kind == 'sidecorr':                 # 3F side corridor to the upper lobby (RA8 c) + small office
        iwall(mw, lv, 'x', -UPL_Y, x0, x1, z0, zc, [dop(6.85, z0, 0.9)])
        door(md, 'x', -UPL_Y, 6.85, z0, 0.9, side=-1)
        inst('desk', 6.47, -(IN_Y - 1.1), z0, yaw_face(0, 1))
        inst('chair', 6.47, -(IN_Y - 1.8), z0, yaw_face(0, -1))
        inst('shelf', 5.81, -12.0, z0, yaw_face(1, 0))
    STATS.setdefault('r03_zones', []).append(lv + ':' + kind)


def build_core(lv, mw, md, mx, corr):
    """Brown-wall stair in the corridor line (enclosure Y' -2.63..1.17), elevator / shaft core SW of it (two cars facing
    SW), janitor closet SE of it.  RA4-RA7 sheet + RA8; r04 patch C starts all cross-walls at BW_X + TH (7.37) so
    no end face is coplanar with the blue-grey Brown wall at X'' = 7.22."""
    z0, zt = LV[lv], ZTOP[lv]
    iwall(mw, lv, 'y', BW_X + TH / 2, CORE_Y[0], PASS_Y[0], z0, zt,
          mA='paint_bluegrey' if lv == '1F' else 'paint_cream', mB='paint_white')          # Brown wall
    dx, dw = (8.255, 0.95) if lv == '1F' else (7.90, 0.90)
    x_st = BW_X + TH                                                                       # r04 patch C: recessed behind Brown face
    iwall(mw, lv, 'x', 1.265, x_st, CLOSET[0], z0, zt, [dop(dx, z0, dw)], mA='paint_white', mB='paint_cream', th=0.19)
    door(md, 'x', 1.265, dx, z0, dw, side=1, th=0.19, open_=False)
    iwall(mw, lv, 'y', 11.5, -2.63, 1.17, z0, zt, mA='paint_white', mB='paint_cream')
    iwall(mw, lv, 'x', -2.765, x_st, CLOSET[0], z0, zt, mA='concrete', mB='paint_white', th=0.27)
    iwall(mw, lv, 'x', -2.825, CLOSET[0], 14.765, z0, zt, mA='concrete', mB='paint_white')
    if lv == '1F':
        # seamless blue-grey return inside elevator recess (7.37..8.115), cream inside elevator lobby (8.115..14.765)
        iwall(mw, lv, 'x', -6.02, x_st, 8.115, z0, zt, mA='paint_bluegrey', mB='concrete', th=0.18)
        iwall(mw, lv, 'x', -6.02, 8.115, 14.765, z0, zt, mA='paint_cream', mB='concrete', th=0.18)
    else:
        iwall(mw, lv, 'x', -6.02, x_st, 14.765, z0, zt, mA='paint_cream', mB='concrete', th=0.18)
    for xx in SHAFTS:
        iwall(mw, lv, 'y', xx, -5.93, -2.90, z0, zt, mA='concrete')
    for c in CARS:                           # r05: stainless elevator doors w/ center seam, jambs, illuminated floor indicators & call panels
        mx.box(c - 0.55, c + 0.55, -6.122, -6.11, z0, z0 + 2.2, 'elevator')
        mx.box(c - 0.008, c + 0.008, -6.128, -6.11, z0, z0 + 2.2, 'black_plastic')          # center door seam
        for sx_ in (-0.61, 0.61):
            mx.box(c + sx_ - 0.06, c + sx_ + 0.06, -6.132, -6.11, z0, z0 + 2.2, 'brushed_metal')
        mx.box(c - 0.67, c + 0.67, -6.135, -6.11, z0 + 2.2, z0 + 2.38, 'brushed_metal')
        mx.box(c - 0.24, c + 0.24, -6.142, -6.11, z0 + 2.40, z0 + 2.58, 'black_plastic')    # floor indicator housing
        mx.face([(c - 0.18, -6.145, z0 + 2.44), (c + 0.18, -6.145, z0 + 2.44),
                 (c + 0.18, -6.145, z0 + 2.54), (c - 0.18, -6.145, z0 + 2.54)], 'led_warm', nrm=(0, -1, 0))
        mx.box(c + 0.78, c + 0.92, -6.128, -6.11, z0 + 0.98, z0 + 1.28, 'brushed_metal')    # call button plate
        mx.face([(c + 0.82, -6.132, z0 + 1.08), (c + 0.88, -6.132, z0 + 1.08),
                 (c + 0.88, -6.132, z0 + 1.14), (c + 0.82, -6.132, z0 + 1.14)], 'led_warm', nrm=(0, -1, 0))
    corr[-1].append(dop(13.2, z0, 0.9))      # janitor closet door
    door(md, 'x', -CW, 13.2, z0, 0.9, side=-1, open_=False)
    STATS['brown_wall'] = STATS.get('brown_wall', 0) + 1


def r03_secore(lv, mw, md, mx, z0):
    """1F SW: recess off the atrium with a double door to the elevator lobby, the lobby, restrooms (RA4 / RA5).
    r04 (RA9): raised to SPINE_CEIL 5.30 m with 1.00 m wainscot, 4.85-5.295 m stone band, and bright lobby downlights."""
    zc = CEIL[lv] + 0.05
    iwall(mw, lv, 'y', 8.115, -8.24, CORE_Y[0], z0, z0 + SPINE_CEIL + 0.05, [dop(-7.53, z0, 1.4)], mA='paint_bluegrey', mB='paint_cream')
    for yy in (-7.88, -7.18):
        door(md, 'y', 8.115, yy, z0, 0.7, side=1)
    # recessed-door pier between elevator recess (-8.24) and frosted window (-9.90), full height to 5.30 m
    mx.box(7.21, 8.19, -9.90, -8.24, z0, z0 + SPINE_CEIL, 'paint_bluegrey', skip=('-z', '+z'))
    mx.box(7.19, 7.21, -9.90, -8.24, z0, z0 + 0.89, 'stone_int')
    mx.box(7.178, 7.21, -9.90, -8.24, z0 + 0.89, z0 + 1.00, 'stone_int')             # 1.00 m wainscot cap (RA9)
    mx.box(7.175, 7.21, -9.90, -8.24, z0 + 4.85, z0 + 4.96, 'stone_beige')           # 4.85-5.295 m stone frieze (RA9)
    mx.box(7.188, 7.21, -9.90, -8.24, z0 + 4.96, z0 + 5.295, 'stone_beige')
    # matching 1.00 m limestone wainscot on recess back wall beside double door
    for ya_, yb_ in ((-8.24, -8.23), (-6.83, CORE_Y[0])):
        if yb_ - ya_ > 0.05:
            mx.box(8.02, 8.04, ya_, yb_, z0, z0 + 1.00, 'stone_int')
    floor_fin(mx, 8.19, 14.765, -9.90, -8.24, z0, 'terrazzo')
    floor_fin(mx, 7.345, 14.765, -8.24, CORE_Y[0], z0, 'terrazzo')             # r05: cleanly butt-jointed at X'' 7.345 (zero coplanar hairline!)
    # r04: warm recessed downlights in 1F elevator lobby so recess view reads crisp and well-lit
    for lx in (9.4, 11.4, 13.4):
        for ly in (-7.2, -8.8):
            disc(mx, lx, ly, z0 + CEIL[lv] - 0.005, 0.11, 'pendant_bright')
    iwall(mw, lv, 'x', -9.975, 7.42, 13.2, z0, zc, [dop(9.5, z0, 0.9)], mA='paint_white', mB='paint_cream')
    door(md, 'x', -9.975, 9.5, z0, 0.9, side=-1, open_=False)
    iwall(mw, lv, 'y', 13.2, -13.42, -9.975, z0, zc, mA='paint_white')
    iwall(mw, lv, 'x', -13.42, 7.42, 14.84, z0, zc, [dop(14.0, z0, 0.9)], mA='paint_white')
    door(md, 'x', -13.42, 14.0, z0, 0.9, side=-1, open_=False)
    mx.box(7.6, 10.2, -13.345, -12.745, z0, z0 + 0.86, 'stone_int')            # women's vanity
    for xs in (10.6, 11.45, 12.3):
        mx.box(xs, xs + 0.03, -11.55, -10.05, z0 + 0.15, z0 + 1.95, 'paint_bluegrey')
    mx.box(7.6, 9.8, -14.1, -13.495, z0, z0 + 0.86, 'stone_int')              # men's vanity
    for xs in (11.0, 11.9, 12.8):
        mx.box(xs, xs + 0.03, -15.0, -13.495, z0 + 0.15, z0 + 1.95, 'paint_bluegrey')


def glazing(mx, axis, c, a, b, z0, zh, step=0.56):
    """r04: clear interior storefront run (glass_interior, slim black mullions, sill) along `axis` at c from a to b."""
    n = max(1, int(round((b - a) / step)))
    if axis == 'y':
        mx.face([(c, a, z0), (c, b, z0), (c, b, zh), (c, a, zh)], 'glass_interior', nrm=(-1, 0, 0))
        mx.box(c - 0.035, c + 0.035, a, b, z0, z0 + 0.07, 'black_plastic')
    else:
        mx.face([(a, c, z0), (b, c, z0), (b, c, zh), (a, c, zh)], 'glass_interior', nrm=(0, -1, 0))
        mx.box(a, b, c - 0.035, c + 0.035, z0, z0 + 0.07, 'black_plastic')
    for i in range(n + 1):
        s = a + (b - a) * i / n
        if axis == 'y':
            mx.box(c - 0.025, c + 0.025, s - 0.016, s + 0.016, z0, zh, 'black_plastic')
        else:
            mx.box(s - 0.016, s + 0.016, c - 0.025, c + 0.025, z0, zh, 'black_plastic')


def r03_sbux(lv, mx, z0):
    """1F NE: passage lobby -> SE corridor (smooth round column built in MSEE2_columns) and Starbucks behind clear
    interior glass (RA6/RA7/RA9).  r04: 4.85 m passage ceiling bulkheads, SE passage limestone wainscot + framed ECE
    displays, and brighter warm Starbucks interior lighting."""
    zc, zp, ya = z0 + CEIL[lv], z0 + PASS_CEIL, PASS_Y[1]
    floor_fin(mx, 7.345, 14.765, PASS_Y[0], ya, z0, 'terrazzo')
    # bulkhead lobby (5.30) | passage (4.85) — skip -z/+z to avoid coplanar ceiling Z-fighting
    mx.box(7.345, 7.495, PASS_Y[0], ya, zp, z0 + SPINE_CEIL + 0.05, 'paint_cream', skip=('-z', '+z'))
    # bulkhead passage (4.85) | SE corridor (3.60) along Y' = 1.36 from stair end X'' 11.50 to 14.84
    mx.face([(11.50, PASS_Y[0], zc), (14.84, PASS_Y[0], zc), (14.84, PASS_Y[0], zp), (11.50, PASS_Y[0], zp)],
            'paint_cream', nrm=(0, 1, 0))
    # r04: 1.00 m limestone wainscot + framed ECE display wall at SE end of NE passage (X'' = 14.765, Y' = 1.36..8.11)
    xw_p = 14.765
    mx.box(xw_p - 0.022, xw_p, PASS_Y[0] + 0.02, ya - 0.02, z0, z0 + 0.89, 'stone_int')
    mx.box(xw_p - 0.032, xw_p, PASS_Y[0] + 0.02, ya - 0.02, z0 + 0.89, z0 + 1.00, 'stone_int')
    mx.box(xw_p - 0.025, xw_p, PASS_Y[0] + 0.02, ya - 0.02, z0 + 3.55, z0 + 3.63, 'stone_beige')  # architectural belt align w/ corridor head
    # three framed Purdue ECE architectural / directory display panels on SE passage wall
    for yc_, hw_, mat_ in ((2.65, 0.72, 'poster_b'), (4.70, 0.95, 'screen_dir'), (6.75, 0.72, 'poster_a')):
        mx.box(xw_p - 0.045, xw_p, yc_ - hw_, yc_ + hw_, z0 + 1.30, z0 + 2.55, 'bronze', skip=('+x',))
        mx.face([(xw_p - 0.048, yc_ - hw_ + 0.06, z0 + 1.36), (xw_p - 0.048, yc_ + hw_ - 0.06, z0 + 1.36),
                 (xw_p - 0.048, yc_ + hw_ - 0.06, z0 + 2.49), (xw_p - 0.048, yc_ - hw_ + 0.06, z0 + 2.49)],
                mat_, nrm=(-1, 0, 0))
    # matching 1.00 m limestone wainscot on core stair NE wall (Y' = 1.36) split cleanly around stair door 7.78..8.73
    for xa_, xb_ in ((7.37, 7.74), (8.77, 11.50)):
        mx.box(xa_, xb_, PASS_Y[0], PASS_Y[0] + 0.022, z0, z0 + 0.89, 'stone_int')
        mx.box(xa_, xb_, PASS_Y[0], PASS_Y[0] + 0.032, z0 + 0.89, z0 + 1.00, 'stone_int')
    # NW front to the lobby: two glazed runs, a charcoal pier, solid wall behind the lobby vestibule
    glazing(mx, 'y', 7.42, ya, 9.51, z0, z0 + 2.55)
    glazing(mx, 'y', 7.42, 10.26, 12.51, z0, z0 + 2.55)
    mx.box(7.345, 7.495, 9.51, 10.26, z0, z0 + 2.55, 'paint_charcoal')
    mx.box(7.345, 7.495, 12.51, IN_Y, z0, z0 + 2.55, 'paint_cream')
    mx.box(7.345, 7.495, ya, IN_Y, z0 + 2.55, zc, 'paint_charcoal')
    mx.box(7.345, 7.495, ya, IN_Y, zc, z0 + SPINE_CEIL + 0.05, 'paint_cream')
    # SW front to the passage, door pair near its SE end (charcoal bulkhead 2.55..3.60, cream closure 3.60..4.85)
    glazing(mx, 'x', ya, 7.495, 9.40, z0, z0 + 2.55)
    glazing(mx, 'x', ya, 9.50, 13.80, z0, z0 + 2.55)
    mx.box(9.40, 9.50, ya - 0.05, ya + 0.05, z0, z0 + 2.55, 'paint_charcoal')
    mx.box(13.80, 14.765, ya - 0.075, ya + 0.075, z0, zp, 'paint_cream')
    mx.box(7.495, 13.80, ya - 0.05, ya + 0.05, z0 + 2.55, zc, 'paint_charcoal')
    mx.box(7.495, 13.80, ya - 0.05, ya + 0.05, zc, zp, 'paint_cream', skip=('-z', '+z'))
    for xx in (12.2, 12.9, 13.6):
        mx.box(xx - 0.025, xx + 0.025, ya - 0.04, ya + 0.04, z0, z0 + 2.25, 'black_plastic')
    mx.box(12.2, 13.6, ya - 0.04, ya + 0.04, z0 + 2.22, z0 + 2.30, 'black_plastic')
    for xh in (12.82, 12.98):
        mx.box(xh - 0.015, xh + 0.015, ya - 0.12, ya + 0.12, z0 + 0.9, z0 + 1.5, 'steel')
    # interior: tile floor, slatted honey-wood feature wall w/ lit espresso cove, back bar, espresso machine, L counter, menus
    floor_fin(mx, 7.495, 14.765, ya + 0.075, IN_Y, z0, 'tile_beige')
    xw = 14.765 - 0.006
    mx.face([(xw, 13.5, z0), (xw, 16.5, z0), (xw, 16.5, z0 + 2.70), (xw, 13.5, z0 + 2.70)], 'wood_honey', nrm=(-1, 0, 0))
    for sy_ in (13.65, 14.25, 14.85, 15.45, 16.05):
        mx.box(xw - 0.025, xw, sy_ - 0.02, sy_ + 0.02, z0 + 0.96, z0 + 2.70, 'wood_espresso')
    mx.box(14.45, 14.765, 13.5, 16.5, z0 + 2.70, z0 + 2.80, 'wood_espresso', mats={'-z': 'led_warm'})
    mx.box(14.15, 14.75, 13.6, 16.4, z0, z0 + 0.92, 'wood_espresso')
    mx.box(14.13, 14.75, 13.58, 16.42, z0 + 0.92, z0 + 0.96, 'lab_top')
    # espresso machine & grinders on back bar
    mx.box(14.25, 14.65, 14.55, 15.35, z0 + 0.96, z0 + 1.38, 'steel')
    mx.box(14.22, 14.62, 14.55, 15.35, z0 + 1.38, z0 + 1.44, 'black_plastic')
    mx.cyl(14.42, 15.55, 0.09, z0 + 0.96, z0 + 1.34, 'black_plastic', seg=12)
    mx.box(14.40, 14.75, 13.7, 16.3, z0 + 1.50, z0 + 2.08, 'wood_espresso', mats={'-x': 'glass_interior'})
    mx.box(12.6, 13.2, 13.6, 15.8, z0, z0 + 1.05, 'wood_honey')
    mx.box(12.56, 12.62, 13.6, 15.8, z0 + 0.88, z0 + 0.96, 'sbux_green')              # signature Starbucks green accent stripe
    mx.box(12.55, 13.25, 13.55, 15.85, z0 + 1.05, z0 + 1.09, 'lab_top')
    mx.box(12.68, 13.12, 13.80, 14.35, z0 + 1.09, z0 + 1.42, 'glass_interior', skip=('-z',))  # pastry display dome on counter
    mx.box(13.2, 13.55, 13.6, 14.2, z0, z0 + 1.05, 'wood_honey')
    mx.box(13.2, 13.6, 13.55, 14.25, z0 + 1.05, z0 + 1.09, 'lab_top')
    mx.box(7.8, 9.4, 8.4, 9.1, z0, z0 + 0.95, 'wood_espresso')                        # grab-and-go case
    mx.box(7.8, 9.4, 8.4, 9.1, z0 + 0.95, z0 + 1.35, 'glass_interior', skip=('-z',))
    for zz_s in (1.06, 1.20):
        mx.box(7.85, 9.35, 8.46, 9.04, z0 + zz_s, z0 + zz_s + 0.02, 'steel')
    for (y0, y1) in ((13.8, 14.55), (14.6, 15.4), (15.45, 16.2)):
        mx.box(14.72, 14.755, y0 - 0.02, y1 + 0.02, z0 + 2.13, z0 + 2.67, 'wood_espresso', skip=('+x',))
        mx.face([(14.715, y0, z0 + 2.15), (14.715, y1, z0 + 2.15), (14.715, y1, z0 + 2.65), (14.715, y0, z0 + 2.65)],
                'sbux_menu', nrm=(-1, 0, 0))
    tabs = ((8.9, 14.2), (8.9, 15.9), (10.7, 14.2), (10.7, 15.9), (10.3, 9.4), (11.9, 9.4))
    for (tx, ty) in tabs:
        inst('cafe_table', tx, ty, z0, 0.0)
        inst('stool', tx - 0.55, ty, z0, 0.0)
        inst('stool', tx + 0.55, ty, z0, 0.0)
    pend = tabs + ((12.9, 14.0), (12.9, 14.7), (12.9, 15.4))
    for (px, py) in pend:
        mx.cyl(px, py, 0.17, z0 + 2.45, z0 + 2.65, 'black_plastic', seg=12)
        mx.cyl(px, py, 0.15, z0 + 2.43, z0 + 2.45, 'pendant_bright', seg=12)
        mx.box(px - 0.006, px + 0.006, py - 0.006, py + 0.006, z0 + 2.65, zc, 'black_plastic')
    # r04: warm ceiling downlights inside Starbucks so the café reads bright and inviting through the storefront
    for lx in (8.6, 10.6, 12.8):
        for ly in (10.4, 12.6, 14.8):
            disc(mx, lx, ly, zc - 0.006, 0.11, 'pendant_bright')
    STATS['starbucks'] = {'tables': len(tabs), 'pendants': len(pend), 'menus': 3, 'downlights': 9}


def r03_racks(mx, z0):
    """r05 (2F NE ECN server room MSEE 214, BEP 2F raised-floor note): 4 rows of 6 individual 42U ventilated
    server cabinets with perforated mesh doors, brushed steel rack posts, recessed server chassis faceplates,
    green/blue status LEDs, overhead cable trays, detailed Liebert CRAC unit, and bright cold-aisle lighting."""
    floor_fin(mx, 7.495, 14.765, JOG[2] + TH / 2, IN_Y, z0, 'raised_floor')
    floor_fin(mx, JOG[1] + TH / 2, 14.765, CW + TH / 2, JOG[2] + TH / 2, z0, 'raised_floor')
    zc_ = CEIL['2F']
    for row_i, c in enumerate((6.5, 9.0, 11.5, 14.0)):
        # 6 individual 42U cabinets per row (each 0.86 m wide, 0.96 m deep, 2.08 m tall, 0.04 m bay seam)
        for k in range(6):
            xa = 8.40 + k * 0.90
            xb = xa + 0.86
            mx.box(xa, xb, c - 0.48, c + 0.48, z0, z0 + 2.08, 'rack_body',
                   mats={'-y': 'rack_mesh', '+y': 'rack_mesh'})
            # brushed steel outer cabinet frame stiles & top bezel on both aisle faces
            for s in (-1, 1):
                yf = c + s * 0.486
                mx.box(xa, xa + 0.045, c + s * 0.47, yf, z0, z0 + 2.08, 'steel')
                mx.box(xb - 0.045, xb, c + s * 0.47, yf, z0, z0 + 2.08, 'steel')
                mx.box(xa, xb, c + s * 0.47, yf, z0 + 2.01, z0 + 2.08, 'steel')
                mx.box(xa, xb, c + s * 0.47, yf, z0, z0 + 0.07, 'black_plastic')
                # horizontal U-bay server faceplates + subtle green/blue status LEDs
                for u_i, zz in enumerate((0.28, 0.56, 0.84, 1.12, 1.40, 1.68)):
                    mx.box(xa + 0.06, xb - 0.06, c + s * 0.475, c + s * 0.485, z0 + zz, z0 + zz + 0.03, 'panel_metal')
                    lmat = 'led_green' if (k + u_i + row_i) % 3 != 0 else 'led_blue'
                    lx0 = xa + 0.12 + ((k + u_i) % 3) * 0.04
                    mx.face([(lx0, yf + s * 0.002, z0 + zz + 0.07), (lx0 + 0.035, yf + s * 0.002, z0 + zz + 0.07),
                             (lx0 + 0.035, yf + s * 0.002, z0 + zz + 0.10), (lx0, yf + s * 0.002, z0 + zz + 0.10)],
                            lmat, nrm=(0, s, 0))
        # overhead galvanized steel cable ladder tray above each row
        mx.box(8.35, 13.85, c - 0.20, c + 0.20, z0 + 2.30, z0 + 2.36, 'steel')
        for sx_ in (8.6, 11.1, 13.6):
            mx.box(sx_ - 0.02, sx_ + 0.02, c - 0.18, c - 0.14, z0 + 2.08, zc_, 'steel')
            mx.box(sx_ - 0.02, sx_ + 0.02, c + 0.14, c + 0.18, z0 + 2.08, zc_, 'steel')
    # detailed Liebert CRAC cooling unit at NE corner (X'' 13.4..14.6, Y' 15.3..16.7)
    mx.box(13.45, 14.65, 15.35, 16.70, z0, z0 + 2.05, 'panel_metal', mats={'+z': 'mech_grey'})
    mx.box(13.43, 13.46, 15.50, 16.55, z0 + 0.25, z0 + 1.15, 'rack_mesh')                 # intake louver
    mx.face([(13.43, 15.85, z0 + 1.45), (13.43, 16.25, z0 + 1.45),
             (13.43, 16.25, z0 + 1.72), (13.43, 15.85, z0 + 1.72)], 'screen_dir', nrm=(-1, 0, 0))
    # bright cold-aisle linear LED ceiling lights over every aisle so server racks read crisply lit
    for ay_ in (5.25, 7.75, 10.25, 12.75, 15.25):
        mx.face([(8.2, ay_ - 0.08, zc_ - 0.005), (14.2, ay_ - 0.08, zc_ - 0.005),
                 (14.2, ay_ + 0.08, zc_ - 0.005), (8.2, ay_ + 0.08, zc_ - 0.005)], 'pendant_bright', nrm=(0, 0, -1))


def special_zone(lv, sd, x0, x1, kind, mw, md, mx, corr, open_corr):
    z0 = LV[lv]
    aY = lambda v: sd * v

    def cdoor(x, w=1.0, leaf='wood_warm'):
        corr[sd].append(dop(x, z0, w))
        door(md, 'x', sd * CW, x, z0, w, side=sd, leaf=leaf)
    if kind == 'rice':                       # Rice Design Studio (MSEE 190) - ECE 2019 photos (cache only)
        cdoor(16.7, 1.8, 'wood_warm')        # r02: wood double door to the left of the lettering (ECE2019_RICE)
        for (ax, c, ns, a0, a1) in (('y', x0, 1, -IN_Y, -CW - TH / 2), ('y', x1, -1, -IN_Y, -CW - TH / 2),
                                    ('x', -CW, -1, x0 + TH / 2, x1 - TH / 2)):
            clad(mx, ax, c, ns, a0, a1, z0, z0 + 2.65, 'paint_charcoal')
            clad(mx, ax, c, ns, a0, a1, z0 + 2.65, CEIL[lv], 'paint_plum')
        # r05: larger, brighter brushed-aluminum title-case lettering on brighter plum band (ECE2019_RICE)
        lettering('Bill and Shirley Rice Design Studio', 0.54, 22.26, -CW - TH / 2 - 0.025, z0 + 2.94,
                  (0.0, -1.0), 'letter_metal', depth=0.026, oname='rice_lettering')
        floor_fin(mx, x0 + TH / 2, x1 - TH / 2, -IN_Y, -CW - TH / 2, z0, 'carpet_grey')
        for xx in (16.6, 18.45, 20.3, 24.2, 26.05, 27.9):             # rows of 2-seat tables facing the lettering wall
            for yy in (-4.4, -6.8, -9.2, -11.6):
                if (xx, yy) == (18.45, -9.2):                         # r02c: the square column stands here
                    continue
                inst('table', xx, yy, z0, 0.0)
                for dx in (-0.45, 0.45):
                    inst('chair', xx + dx, yy - 0.8, z0, yaw_face(0, 1))
        for i in range(6):                                            # maroon tablet-arm chairs along the wall
            inst('tchair', 26.5 + i * 0.5, -2.6 - (i % 2) * 0.8, z0, yaw_face(0, 1))
        for xx in (16.6, 17.6, 25.6, 26.6):
            inst('lounge', xx, -14.6, z0, yaw_face(0, 1))
        wb = x1 - TH / 2 - 0.012
        mx.box(wb - 0.01, wb + 0.01, -11.65, -6.35, z0 + 0.86, z0 + 2.49, 'black_plastic', skip=('+x',))
        mx.face([(wb - 0.014, -11.6, z0 + 0.9), (wb - 0.014, -6.4, z0 + 0.9), (wb - 0.014, -6.4, z0 + 2.45), (wb - 0.014, -11.6, z0 + 2.45)],
                'screen_rice', nrm=(-1, 0, 0))                                       # r05: non-clipping slide screen
        cx, cy = RICE_COL                    # r02c: square white column (ECE_HISTORY_309); position ESTIMATE
        mx.box(cx - 0.38, cx + 0.38, cy - 0.38, cy + 0.38, z0, CEIL[lv], 'paint_white', skip=('+z', '-z'))
        for xx in (16.6, 19.6, 24.9):        # r02c: rolling whiteboards (ECE_HISTORY_309), clear of the i_rice_band frame
            rolling_board(mx, xx, -13.4, z0, 'x')
        xt = x0 + TH / 2 + 0.008             # r02c: two wall displays on the charcoal NW wall (ECE_HISTORY_309)
        for yc in (-5.6, -11.6):
            mx.box(xt, xt + 0.06, yc - 0.72, yc + 0.72, z0 + 1.30, z0 + 2.12, 'black_plastic', skip=('-x',))
    elif kind in ('secore', 'sbux', 'coreup', 'nejog', 'sidecorr'):
        r03_zone(lv, sd, x0, x1, kind, mw, md, mx, corr, open_corr)
    elif kind == 'lobby':                    # NE entrance lobby behind the portal (pb315 + LiDAR; layout estimate)
        floor_fin(mx, x0 + TH / 2, x1 - TH / 2, CY, IN_Y, z0, 'terrazzo')
        for sg in (-1, 1):       # r02 (BEP 1F plan E1): vestibules 1H07 / 1H06 behind the wing doors (scaled estimate)
            vestibule(mx, sg, sg * 4.2, sg * (7.42 - TH / 2), 14.1, IN_Y, sg * (PORT_WI + PORT_WO) / 2, z0,
                      PORT_WH + 0.05, LOBBY_CEIL)
        # r02: building directory screen on the NW wall, clear of the plan's NW door pair at Y' 5.9-8.0, + seating
        # along both side walls, clear of the entry axis (estimate)
        xd = x0 + TH / 2
        mx.box(xd, xd + 0.04, 8.15, 9.85, z0 + 0.8, z0 + 2.4, 'brushed_metal', skip=('-x',))
        mx.face([(xd + 0.045, 8.25, z0 + 0.9), (xd + 0.045, 9.75, z0 + 0.9), (xd + 0.045, 9.75, z0 + 2.3), (xd + 0.045, 8.25, z0 + 2.3)],
                'screen_dir', nrm=(1, 0, 0))
        for (c, ns) in ((x0, 1),):                                    # r05: 1.0 m limestone wainscot split cleanly around E1 NW double door (Y' 6.02..7.88)
            for ya_, yb_ in ((CW + TH / 2, 6.00), (7.90, IN_Y)):
                clad(mx, 'y', c, ns, ya_, yb_, z0, z0 + 1.0, 'stone_int')
        for yy in (10.8, 12.0):
            inst('lounge', x0 + TH / 2 + 0.55, yy, z0, yaw_face(1, 0))
    elif kind == 'lecture':
        # r02: MSEE B012 after the public Purdue Registrar seating chart (seating-charts/msee-b012): 96 stations
        # (9 left-handed), rows A-J, middle aisle, a 6-seat block and an up-to-5-seat block; fixed seating, tiered
        # floor, 22' AV screen, 24' whiteboard.  Position, orientation and dimensions are ESTIMATES: row A at the SE
        # end (X''=x1), rows rising to the NW; entries on the corridor side where the chart leaves seats out.
        xb, xf, yh, yb = x0 + TH / 2, x1 - TH / 2, LECT_Y + TH / 2, -CW - TH / 2
        rh, q, p = 0.15, 0.95, 0.60
        zp = z0 - 9 * rh                                         # row A floor; row J + rear aisle at corridor level
        xA = xf - 3.3                                            # row A seat line
        xd = x0 + 1.28                                           # rear door (row J right block empty on the chart)
        iwall(mw, lv, 'x', LECT_Y, x0, x1, zp, CEIL[lv] + 0.05, [dop(xd, z0, 0.9)], mA='paint_cream', mB='paint_white')
        door(md, 'x', LECT_Y, xd, z0, 0.9, side=-1, open_=False)  # support / AV store off the rear aisle (estimate)
        for i in range(6):
            inst('shelf', x0 + 3.0 + i * 2.0, -IN_Y + 0.22, z0, yaw_face(0, 1))
        cdoor(xd)
        xs0, xs1 = xA - q / 2 + 0.10, xA - q / 2 + 1.40          # front entry stair in the row A/B right-block gap
        cdoor((xs0 + xs1) / 2, 0.9)
        mx.box(xb, xf, yh, yb, zp - SLAB, zp, 'concrete', mats={'+z': 'carpet_blue'}, skip=('-x', '+x', '-y', '+y'))
        mx.face([(xb, yb - 0.006, zp), (xf, yb - 0.006, zp), (xf, yb - 0.006, z0), (xb, yb - 0.006, z0)], 'paint_white', nrm=(0, -1, 0))
        mx.face([(xf - 0.006, yh, zp), (xf - 0.006, yb, zp), (xf - 0.006, yb, z0), (xf - 0.006, yh, z0)], 'paint_white', nrm=(-1, 0, 0))
        y11, n = yb - 2.0, 0
        for r in range(10):                                      # rows A..J, risers 0.15, row pitch 0.95
            xr, zr = xA - r * q, zp + r * rh
            if r > 0:
                mx.box(xb, xr + q / 2, yh, yb, zp, zr, 'paint_white', mats={'+z': 'carpet_grey'}, skip=('-x', '-y', '+y', '-z'))
            cols = list(range(2 if r in (7, 8) else 1, 7))
            cols += [] if r in (0, 9) else list(range(7, 10 if r == 1 else 12))
            for c in cols:
                yc = y11 - (11 - c) * p if c >= 7 else y11 - 4 * p - 1.2 - (7 - c) * p
                inst('lseat_l' if (c == 6 and r < 9) else 'lseat', xr - 0.10, yc, zr, yaw_face(1, 0))
                n += 1
        STATS['lecture_seats'] = n
        # front entry: corridor-level landing, 8 risers down to the row A floor, stepped cheek walls with steel caps
        yl, rs = yb - 1.1, (z0 - zp) / 8
        mx.box(xs0, xs1, yl, yb, zp, z0, 'paint_white', mats={'+z': 'carpet_grey'}, skip=('-x', '+x', '+y', '-z'))
        for xc0, xc1 in ((xs0 - 0.10, xs0), (xs1, xs1 + 0.10)):
            mx.box(xc0, xc1, yl, yb, zp, z0 + 1.0, 'paint_white', mats={'+z': 'steel'}, skip=('+y', '-z'))
        for k in range(1, 8):
            ya_, yb_, zt_ = yl - k * 0.27, yl - (k - 1) * 0.27, z0 - k * rs
            mx.box(xs0, xs1, ya_, yb_, zp, zt_, 'paint_white', mats={'+z': 'carpet_grey'}, skip=('-x', '+x', '+y', '-z'))
            for xc0, xc1 in ((xs0 - 0.10, xs0), (xs1, xs1 + 0.10)):
                mx.box(xc0, xc1, ya_, yb_, zp, zt_ + 1.0, 'paint_white', mats={'+z': 'steel'}, skip=('+y', '-z'))
        # teaching wall: 24' whiteboard, 22' AV screen above it, lectern and instructor tables (registrar list)
        yc_, wb = y11 - 3.6, xf - 0.012
        mx.face([(wb, yc_ - 3.66, zp + 0.85), (wb, yc_ + 3.66, zp + 0.85), (wb, yc_ + 3.66, zp + 2.05), (wb, yc_ - 3.66, zp + 2.05)],
                'whiteboard', nrm=(-1, 0, 0))
        mx.face([(wb, yc_ - 3.35, zp + 2.2), (wb, yc_ + 3.35, zp + 2.2), (wb, yc_ + 3.35, zp + 4.3), (wb, yc_ - 3.35, zp + 4.3)],
                'screen', nrm=(-1, 0, 0))
        mx.box(xf - 0.2, xf, yc_ - 3.45, yc_ + 3.45, zp + 4.3, zp + 4.42, 'black_plastic', skip=('+x',))
        mx.box(x1 - 1.55, x1 - 0.95, y11 - 0.9, y11 - 0.2, zp, zp + 1.05, 'wood')
        mx.box(x1 - 1.6, x1 - 0.9, y11 - 0.95, y11 - 0.15, zp + 1.05, zp + 1.08, 'black_plastic')
        for yy in (yc_ - 0.95, yc_ + 0.95):
            inst('table', x1 - 1.5, yy, zp, math.pi / 2)


def build_slabs():
    ms = MB('slabs', 'interior')
    se, nw = stair_hole('SE'), stair_hole('NW')
    # r02: SB / B slabs dropped (below grade, documented only).  The 1F floor is a 20 mm plate on grade that runs out
    # to the wall faces, so the asset's lowest point is GRADE - 0.02 and the facade base stays closed.
    slab(ms, LV['1F'], [], ext=(-L, L, -D, D), th=0.02)
    slab(ms, LV['2F'], ATRIUM + [se, nw, CORE_HOLE])        # r03: + core stair
    slab(ms, LV['3F'], [se, nw, CORE_HOLE], bottom='ceiling_dark')
    slab(ms, LV['R'], [se, CORE_HOLE], top='concrete')
    ms.build()


RICE_COL = (18.55, -9.6)      # r02c: square studio column (ECE_HISTORY_309); position ESTIMATE: bay line X'' 18.55,
                              # mid-depth of the SW rooms, outside the ECE2019_RICE / i_rice_band frame


def obeam(mb, p, q, z, w, h, mat, strip=None, sw=0.05, ins=(0.0, 0.0)):
    """r02c: ceiling baffle beam between plan points p and q, from z - h up to the ceiling z, with an optional emissive
    strip along its underside (Rice studio radial beams with linear LEDs, ECE_HISTORY_309).  r03: ins = setbacks of
    the two ends from p and q along the beam."""
    ux, uy = q[0] - p[0], q[1] - p[1]
    ln = math.hypot(ux, uy)
    ux, uy = ux / ln, uy / ln
    p = (p[0] + ux * ins[0], p[1] + uy * ins[0])
    q = (q[0] - ux * ins[1], q[1] - uy * ins[1])
    nx, ny = -uy, ux
    zb, zt = z - h, z - 0.003

    def o(pt, s, zz):
        return (pt[0] + nx * s, pt[1] + ny * s, zz)
    mb.face([o(p, -w / 2, zb), o(q, -w / 2, zb), o(q, w / 2, zb), o(p, w / 2, zb)], mat, nrm=(0, 0, -1))
    for s in (-1, 1):
        mb.face([o(p, s * w / 2, zb), o(q, s * w / 2, zb), o(q, s * w / 2, zt), o(p, s * w / 2, zt)], mat,
                nrm=(nx * s, ny * s, 0))
    for (pt, s) in ((p, -1), (q, 1)):
        mb.face([o(pt, -w / 2, zb), o(pt, w / 2, zb), o(pt, w / 2, zt), o(pt, -w / 2, zt)], mat, nrm=(ux * s, uy * s, 0))
    if strip:
        zs = zb - 0.003
        mb.face([o(p, -sw / 2, zs), o(q, -sw / 2, zs), o(q, sw / 2, zs), o(p, sw / 2, zs)], strip, nrm=(0, 0, -1))


def disc(mb, x, y, z, r, mat, seg=12, nz=-1):
    mb.face([(x + r * math.cos(2 * math.pi * i / seg), y + r * math.sin(2 * math.pi * i / seg), z) for i in range(seg)],
            mat, nrm=(0, 0, nz))


def cone_pendant(mb, x, y, zb, zc, h=0.27, rb=0.12, rt=0.075, seg=16):
    """r02c: white conical pendant (ECE_HISTORY_309): open shade zb..zb+h, lit disc inside its mouth, cord to zc."""
    zt, sl = zb + h, (rb - rt) / h
    for i in range(seg):
        a0, a1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
        am = (a0 + a1) / 2
        mb.face([(x + rb * math.cos(a0), y + rb * math.sin(a0), zb), (x + rb * math.cos(a1), y + rb * math.sin(a1), zb),
                 (x + rt * math.cos(a1), y + rt * math.sin(a1), zt), (x + rt * math.cos(a0), y + rt * math.sin(a0), zt)],
                'paint_white', nrm=(math.cos(am), math.sin(am), sl))
    disc(mb, x, y, zt, rt, 'paint_white', seg, 1)
    disc(mb, x, y, zb + 0.03, rb - 0.012, 'pendant_rice', seg, -1)             # r05: brighter Rice cone pendants
    mb.box(x - 0.004, x + 0.004, y - 0.004, y + 0.004, zt, zc - 0.003, 'black_plastic')


def rolling_board(mb, x, y, z0, ax='x', w=1.2):
    """r02c: rolling whiteboard (ECE_HISTORY_309): board in a grey frame on two T-feet with casters; ax = board axis."""
    def B(u0, u1, v0, v1, za, zb, m):
        if ax == 'x':
            mb.box(x + u0, x + u1, y + v0, y + v1, z0 + za, z0 + zb, m)
        else:
            mb.box(x + v0, x + v1, y + u0, y + u1, z0 + za, z0 + zb, m)
    hw = w / 2
    B(-hw, hw, -0.018, 0.018, 0.62, 1.92, 'whiteboard')
    B(-hw, hw, -0.025, 0.025, 1.92, 1.95, 'steel')
    B(-hw, hw, -0.025, 0.025, 0.59, 0.62, 'steel')
    for s in (-1, 1):
        u = s * (hw + 0.018)
        B(u - 0.018, u + 0.018, -0.025, 0.025, 0.10, 1.95, 'steel')
        B(u - 0.02, u + 0.02, -0.30, 0.30, 0.06, 0.10, 'steel')
        for t in (-1, 1):
            cx, cy = (x + u, y + t * 0.27) if ax == 'x' else (x + t * 0.27, y + u)
            mb.cyl(cx, cy, 0.03, z0, z0 + 0.06, 'black_plastic', seg=8)


def rice_ceiling(mc, z):
    """r02c: Rice studio ceiling after ECE_HISTORY_309 (cache only): lay-in tiles crossed by black baffle beams with
    linear LEDs that radiate from three hubs (one on the square column), white conical pendants on cords and small
    round downlights near the walls (ECE2019_RICE shows downlights just above the plum band).  r03: the downlights sit
    in a dropped plum soffit band (0.9 m wide, 0.20 m drop) round the walls; slimmer, deeper beams stop at the soffit
    edge and 0.5 m short of the hubs; larger pendants.  The beam pattern, hub, pendant, soffit and downlight positions
    are ESTIMATES; pendants stay out of the zone in front of the lettering."""
    xa, xb = 14.84 + TH / 2 + 0.01, 29.68 - TH / 2 - 0.01
    ya, yb = -IN_Y + 0.01, -CW - TH / 2 - 0.01
    sb, zs = 0.9, z - 0.20
    ia, ib, ja, jb = xa + sb, xb - sb, ya + sb, yb - sb

    def clip(pt):
        return (min(max(pt[0], ia), ib), min(max(pt[1], ja), jb))
    H1, H2, H3 = RICE_COL, (23.4, -5.2), (25.8, -12.8)
    links = [(H1, H2), (H1, H3), (H2, H3)]
    spokes = [(H1, (xa, -6.0)), (H1, (xa, -13.4)), (H1, (16.4, yb)), (H1, (17.0, ya)),
              (H2, (21.0, yb)), (H2, (27.0, yb)), (H2, (xb, -4.4)),
              (H3, (xb, -9.6)), (H3, (xb, -16.2)), (H3, (22.4, ya)), (H3, (28.2, ya))]
    for (p, q) in links:
        obeam(mc, p, q, z, 0.18, 0.22, 'black_plastic', strip='led_rice', sw=0.08, ins=(0.5, 0.5))
    for (p, q) in spokes:
        obeam(mc, p, clip(q), z, 0.18, 0.22, 'black_plastic', strip='led_rice', sw=0.08, ins=(0.5, 0.0))
    beams = links + spokes
    for (x0, x1, y0, y1) in ((xa, xb, ya, ja), (xa, xb, jb, yb), (xa, ia, ja, jb), (ib, xb, ja, jb)):
        mc.face([(x0, y0, zs), (x1, y0, zs), (x1, y1, zs), (x0, y1, zs)], 'paint_plum', nrm=(0, 0, -1))
    for (p0, p1, nn) in (((ia, ja), (ib, ja), (0, 1, 0)), ((ia, jb), (ib, jb), (0, -1, 0)),
                         ((ia, ja), (ia, jb), (1, 0, 0)), ((ib, ja), (ib, jb), (-1, 0, 0))):
        mc.face([(p0[0], p0[1], zs), (p1[0], p1[1], zs), (p1[0], p1[1], z), (p0[0], p0[1], z)], 'paint_plum', nrm=nn)
    pend = [(16.2, -3.6), (16.6, -12.4), (20.8, -8.0), (20.4, -12.0), (23.6, -9.4), (24.0, -14.6), (27.4, -8.4),
            (28.6, -4.2), (28.0, -14.8), (16.4, -15.6)]
    for (x, y) in pend:
        cone_pendant(mc, x, y, z - 0.80, z, h=0.35, rb=0.14, rt=0.08)
    dl = [(x, y) for x in (16.0, 18.3, 20.6, 22.9, 25.2, 27.5) for y in (-2.05, -16.15)]
    dl += [(x, y) for x in (15.65, 28.95) for y in (-5.4, -8.9, -12.4)]
    for (x, y) in dl:
        disc(mc, x, y, zs - 0.004, 0.11, 'pendant_rice')                               # r05: brighter perimeter downlights
    # r05: acoustic-tile field fill downlights + lettering wall-wash cans so Rice Studio lower half & lettering read bright
    field_dl = [(17.5, -5.8), (21.5, -5.8), (25.8, -5.8), (17.5, -10.8), (21.5, -10.8), (25.8, -10.8),
                (19.5, -13.8), (24.5, -13.8)]
    for (x, y) in field_dl:
        disc(mc, x, y, z - 0.005, 0.14, 'pendant_rice')
    for xw_ in (19.2, 21.2, 23.2, 25.2):                                               # wall-wash cans illuminating Rice lettering
        disc(mc, xw_, -2.15, zs - 0.004, 0.11, 'pendant_rice')
    STATS['rice_downlights'] = len(dl)
    STATS['rice_beams'] = len(beams)
    STATS['rice_pendants'] = len(pend)
    LOG['rice_ceiling'] = {'source': 'ECE_HISTORY_309 (ECE309_TL wide view, cache only); ECE2019_RICE',
                           'column': list(RICE_COL), 'hubs': [list(H1), list(H2), list(H3)], 'beams': len(beams),
                           'beam_w_h': [0.18, 0.22], 'pendants': len(pend), 'downlights': len(dl),
                           'soffit': {'width': sb, 'drop': 0.20, 'finish': 'paint_plum'},
                           'status': 'feature types from photos; pattern, soffit and positions are estimates'}


def build_ceilings():
    mc = MB('ceilings', 'interior')
    st = [stair_rect('SE'), stair_rect('NW'), CORE_CEIL_HOLE]     # r03: core stair open to the slab above
    atr = [(-7.42, 7.42, -IN_Y - 0.1, -CY)]
    cross = [(-7.42, 7.42, -CY - 0.05, CW + 0.05)]               # r04 (RA9): crossing raised to SPINE_CEIL 5.30 m
    lob = [(-7.42, 7.42, CW, IN_Y + 0.05)]                       # r02: NE lobby ceiling at 5.30 m
    rice = [(14.84, 29.68, -IN_Y - 0.1, -CW)]                    # r02: Rice studio downlights instead of troffers
    sbx = [(7.42, 14.84, PASS_Y[0], IN_Y + 0.05)]                # r03/r04: passage (4.85 m) + Starbucks (3.60 m)
    rec = [(7.42, 8.15, -8.24, CORE_Y[0])]                       # r04: elevator recess ceiled continuously at 5.30 m in build_atrium
    ceiling(mc, '1F', CEIL['1F'], st + atr + cross + lob + rice + sbx + rec)
    # r04 (RA9): continuous 5.30 m spine ceiling — NE lobby (CW+0.01..IN_Y) + smooth crossing (-1.26..CW+0.01)
    ceiling(mc, '1F', SPINE_CEIL, [], ext=(-7.42, 7.42, CW + 0.01, IN_Y + 0.02))
    ceiling(mc, '1F', SPINE_CEIL, [], ext=(-7.42, 7.225, -1.26, CW + 0.01), mat='paint_white', lights=False)
    # recessed round can downlights in the 5.30 m crossing soffit (RA9)
    for cx_ in (-5.6, -2.8, 0.0, 2.8, 5.6):
        disc(mc, cx_, 0.0, SPINE_CEIL - 0.005, 0.09, 'pendant_bright')
    # vertical cream bulkhead closing NW corridor (3.60 m) -> crossing (5.30 m) at X'' = -7.42
    mc.face([(-7.42, -CY, CEIL['1F']), (-7.42, CW + 0.01, CEIL['1F']),
             (-7.42, CW + 0.01, SPINE_CEIL), (-7.42, -CY, SPINE_CEIL)], 'paint_cream', nrm=(1, 0, 0))
    ceiling(mc, '1F', CEIL['1F'], [], ext=(14.84, 29.68, -IN_Y - 0.02, -CW), lights=False)
    rice_ceiling(mc, CEIL['1F'])                                # r02c: radial LED beams + cone pendants (ECE_HISTORY_309)
    # r04 (RA9): 1F NE passage 2x2 ft acoustic lay-in ceiling at PASS_CEIL 4.85 m + parallel linear LEDs
    ceiling(mc, '1F', PASS_CEIL, [], ext=(7.37, 14.84, PASS_Y[0], PASS_Y[1]), mat='ceiling_2x2', lights=False)
    zl = PASS_CEIL - 0.005
    for yy in (2.0, 3.3, 4.6, 5.9, 7.2):
        mc.face([(7.5, yy - 0.04, zl), (14.6, yy - 0.04, zl), (14.6, yy + 0.04, zl), (7.5, yy + 0.04, zl)], 'led_strip',
                nrm=(0, 0, -1))
    ceiling(mc, '1F', CEIL['1F'], [], ext=(7.42, 14.84, PASS_Y[1], IN_Y + 0.02), mat='ceiling_dark', lights=False)
    ceiling(mc, '2F', CEIL['2F'], st + [(-GAL_X, GAL_X, -IN_Y - 0.1, -CY)])     # r03: galleries ceiled, well open
    ceiling(mc, '3F', CEIL['3F'], st)
    mc.build()


def lettering(text, size, x, y, z, n, mat, depth=0.012, oname='atrium_lettering'):
    """Raised letters on a wall facing F'' direction n; FONT converted to a mesh (no curve kept)."""
    cu = bpy.data.curves.new(PFX + 'lettering', 'FONT')
    cu.body = text
    cu.size = size
    cu.extrude = depth
    cu.align_x = 'CENTER'
    ob = bpy.data.objects.new(PFX + 'lettering_tmp', cu)
    bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.curves.remove(cu)
    me.name = PFX + oname
    xs_ = [v.co.x for v in me.vertices]
    LOG.setdefault('lettering_width_m', {})[oname] = round(max(xs_) - min(xs_), 3) if xs_ else 0.0
    me.materials.clear()
    me.materials.append(MATS[mat])
    a = Vector((FR['a'][0], FR['a'][1], 0)).normalized()
    b = Vector((FR['b'][0], FR['b'][1], 0)).normalized()
    rgt = -n[1] * a + n[0] * b
    nz = n[0] * a + n[1] * b
    up = Vector((0, 0, 1))
    t = P(x, y, z)
    m = Matrix(((rgt.x, up.x, nz.x, t[0]), (rgt.y, up.y, nz.y, t[1]), (rgt.z, up.z, nz.z, t[2]), (0, 0, 0, 1)))
    o = bpy.data.objects.new(PFX + oname, me)
    o.matrix_world = m
    COLS['interior'].objects.link(o)
    o.parent = ROOT
    return o


def arc_wall(mb, cx, cy, r0, r1, z0, z1, mat, a0=0.0, a1=math.pi, n=16):
    """Curved wall / guard between radii r0 < r1 about (cx, cy): top face plus inner and outer faces."""
    for i in range(n):
        ta, tb = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        ca, sa, cb, sb = math.cos(ta), math.sin(ta), math.cos(tb), math.sin(tb)
        rn = (math.cos((ta + tb) / 2), math.sin((ta + tb) / 2), 0.0)
        mb.face([(cx + r0 * ca, cy + r0 * sa, z1), (cx + r1 * ca, cy + r1 * sa, z1), (cx + r1 * cb, cy + r1 * sb, z1),
                 (cx + r0 * cb, cy + r0 * sb, z1)], mat, nrm=(0, 0, 1))
        for r, sgn in ((r1, 1.0), (r0, -1.0)):
            mb.face([(cx + r * ca, cy + r * sa, z0), (cx + r * cb, cy + r * sb, z0), (cx + r * cb, cy + r * sb, z1),
                     (cx + r * ca, cy + r * sa, z1)], mat, nrm=(sgn * rn[0], sgn * rn[1], 0.0))


def ring_band(mb, c, R, h, tk, phi, tilt, mi, mo, mr, n=48, mbot=None, ncab=3):
    """r02b: luminous flat ring band (atrium chandelier, RA3 ECE_HISTORY_309).  The band axis is the vertical tilted
    by `tilt` about the horizontal direction at angle `phi`; returns `ncab` cable attachment points on the top rim.
    r03: optional separate bottom-rim material (lit underside)."""
    st, ct, cp, sp = math.sin(tilt), math.cos(tilt), math.cos(phi), math.sin(phi)
    a, u, v = (sp * st, -cp * st, ct), (cp, sp, 0.0), (-ct * sp, ct * cp, st)

    def pt(r, th, s):
        d = [math.cos(th) * u[k] + math.sin(th) * v[k] for k in range(3)]
        return tuple(c[k] + r * d[k] + s * a[k] for k in range(3))
    ro, ri, hh = R + tk / 2, R - tk / 2, h / 2
    for i in range(n):
        t0, t1, tm = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n, 2 * math.pi * (i + 0.5) / n
        dm = tuple(math.cos(tm) * u[k] + math.sin(tm) * v[k] for k in range(3))
        mb.face([pt(ro, t0, -hh), pt(ro, t1, -hh), pt(ro, t1, hh), pt(ro, t0, hh)], mo, nrm=dm)
        mb.face([pt(ri, t0, -hh), pt(ri, t1, -hh), pt(ri, t1, hh), pt(ri, t0, hh)], mi, nrm=tuple(-x for x in dm))
        mb.face([pt(ri, t0, hh), pt(ro, t0, hh), pt(ro, t1, hh), pt(ri, t1, hh)], mr, nrm=a)
        mb.face([pt(ri, t0, -hh), pt(ro, t0, -hh), pt(ro, t1, -hh), pt(ri, t1, -hh)], mbot or mr, nrm=tuple(-x for x in a))
    return [pt(ro, math.pi / 2 + 2 * math.pi * k / ncab, hh) for k in range(ncab)]


def build_atrium():
    """r04 (RA8 e, RA9/RQ10 EXIF-calibrated): two-storey Brown atrium.  1F floor X'' -7.42..7.42 out to SW wall;
    Brown wall wainscot 0..1.00 m, blue-grey 1.00..4.85 m, stone frieze 4.85..5.295 m, spine ceiling 5.30 m (stepping
    to 3.79 m SW of Y' -10.2), lettering baseline z 3.78 m; smooth-shaded charcoal atrium spine columns; stair 1S04
    guard at |X''| 1.11..1.33 m with smooth round stainless tube rail; 2F side galleries |X''| 4.20..7.42."""
    ma = MB('atrium', 'interior')
    mcol = MB('columns', 'interior', smooth=True)
    z0, z2, zw = LV['1F'], LV['2F'], CEIL['2F']
    zs_hi, zs_lo = SPINE_CEIL, VEST_SOFFIT
    # NW wall (split per storey so each door gets its own opening): 1F reception door, 2F gallery door at Y' -4.6
    iwall(ma, '1F', 'y', -7.42, -IN_Y, -CW + TH / 2, z0, z2, [(-3.6, -2.6, z0, z0 + 2.13)],
          mA='paint_cream', mB='paint_bluegrey')
    door(ma, 'y', -7.42, -3.1, z0, side=-1)
    iwall(ma, '2F', 'y', -7.42, -IN_Y, -CW + TH / 2, z2, ZTOP['2F'], [(-5.1, -4.1, z2, z2 + 2.13)],
          mA='paint_cream', mB='paint_bluegrey')
    door(ma, 'y', -7.42, -4.6, z2, side=-1)
    w = -7.42 + TH / 2
    for (a0, a1) in ((-IN_Y, -3.62), (-2.58, -CW + TH / 2)):
        ma.box(w, w + 0.025, a0, a1, z0, z0 + 1.0, 'stone_int')
    # SE side: W1 with a frosted window SW of the elevator recess (stopped at -9.90 to avoid overlapping pier)
    iwall(ma, '1F', 'y', 7.42, -IN_Y, -9.90, z0, z2 - SLAB, [(-11.65, -9.90, z0 + 0.9, z0 + 2.4)],
          mA='paint_bluegrey', mB='paint_white')
    ma.face([(7.42, -11.65, z0 + 0.9), (7.42, -9.90, z0 + 0.9), (7.42, -9.90, z0 + 2.4), (7.42, -11.65, z0 + 2.4)],
            'glass_frost', nrm=(-1, 0, 0))
    ma.box(7.30, 7.42, -11.65, -9.90, z0 + 0.86, z0 + 0.9, 'stone_int')
    ma.box(7.32, 7.345, -IN_Y, -11.65, z0, z0 + 1.00, 'stone_int')
    ma.box(7.32, 7.345, -11.65, -9.90, z0, z0 + 0.86, 'stone_int')
    ma.box(7.31, 7.345, SOFFIT_Y, -9.90, z0 + 4.85, z0 + 5.295, 'stone_beige')
    iwall(ma, '2F', 'y', 7.42, -IN_Y, -UPL_Y, z2, ZTOP['2F'], mA='paint_cream', mB='paint_white')
    # r04 (RA9): Brown wall limestone wainscot (0..1.00 m w/ cap) + upper stone frieze band (4.85..5.295 m w/ lip)
    ma.box(BW_X - 0.022, BW_X, CORE_Y[0], PASS_Y[0], z0, z0 + 0.89, 'stone_int')
    ma.box(BW_X - 0.034, BW_X, CORE_Y[0], PASS_Y[0], z0 + 0.89, z0 + 1.00, 'stone_int')
    ma.box(BW_X - 0.042, BW_X, CORE_Y[0], PASS_Y[0], z0 + 4.85, z0 + 4.96, 'stone_beige')
    ma.box(BW_X - 0.028, BW_X, CORE_Y[0], PASS_Y[0], z0 + 4.96, z0 + 5.295, 'stone_beige')
    floor_fin(ma, -7.42 + TH / 2, 7.42 - TH / 2, -IN_Y, CY, z0, 'terrazzo')
    # r05: gallery soffits run cleanly at 5.30 m all the way to SW vestibule glass line (SOFFIT_Y = -13.6) —
    # eliminating chunky hanging soffit step boxes flanking the SW vestibules!
    ma.face([(-7.35, SOFFIT_Y, zs_hi), (-4.19, SOFFIT_Y, zs_hi), (-4.19, -1.26, zs_hi), (-7.35, -1.26, zs_hi)],
            'paint_white', nrm=(0, 0, -1))
    ma.face([(-7.35, SOFFIT_Y, zs_lo), (-4.19, SOFFIT_Y, zs_lo), (-4.19, SOFFIT_Y, zs_hi), (-7.35, SOFFIT_Y, zs_hi)],
            'paint_cream', nrm=(0, 1, 0))
    # SE gallery soffit (4.19..7.225 in front of Brown wall / pier, extending seamlessly to 8.12 across elevator recess!)
    ma.face([(4.19, CORE_Y[0], zs_hi), (7.225, CORE_Y[0], zs_hi), (7.225, -1.26, zs_hi), (4.19, -1.26, zs_hi)],
            'paint_white', nrm=(0, 0, -1))
    ma.face([(4.19, -8.24, zs_hi), (8.12, -8.24, zs_hi), (8.12, CORE_Y[0], zs_hi), (4.19, CORE_Y[0], zs_hi)],
            'paint_white', nrm=(0, 0, -1))
    ma.face([(4.19, -9.90, zs_hi), (7.215, -9.90, zs_hi), (7.215, -8.24, zs_hi), (4.19, -8.24, zs_hi)],
            'paint_white', nrm=(0, 0, -1))
    ma.face([(4.19, SOFFIT_Y, zs_hi), (7.35, SOFFIT_Y, zs_hi), (7.35, -9.90, zs_hi), (4.19, -9.90, zs_hi)],
            'paint_white', nrm=(0, 0, -1))
    ma.face([(4.19, SOFFIT_Y, zs_lo), (7.35, SOFFIT_Y, zs_lo), (7.35, SOFFIT_Y, zs_hi), (4.19, SOFFIT_Y, zs_hi)],
            'paint_cream', nrm=(0, 1, 0))
    # recessed round can downlights in gallery soffits + Brown wall-wash cans + elevator recess (RA9: 6-in round cans)
    for sg in (-1, 1):
        for yy in (-2.6, -5.4, -8.2, -11.0, -12.8):
            disc(ma, sg * 5.75, yy, zs_hi - 0.005, 0.09, 'pendant_bright')
    for yy in (-1.2, -3.0, -4.8):                                                         # r05: Brown wall-wash cans for crisp lettering
        disc(ma, 6.45, yy, zs_hi - 0.005, 0.10, 'pendant_bright')
    for yy in (-6.75, -7.65):                                                             # elevator recess downlights
        disc(ma, 7.62, yy, zs_hi - 0.005, 0.09, 'pendant_bright')
    # gallery fascias & stone copings: skip=('-z',) eliminates all coplanar ceiling-edge black seams!
    for sg in (-1, 1):
        fa, fb = sorted((sg * 4.19, sg * 4.35))
        ma.box(fa, fb, SOFFIT_Y, -1.26, zs_hi, z2 - 0.10, 'paint_cream', skip=('-z',))
        ma.box(fa, fb, -IN_Y, SOFFIT_Y, zs_lo, z2 - 0.10, 'paint_cream', skip=('-z',))
        ca, cb = sorted((sg * 4.17, sg * 4.37))
        ma.box(ca, cb, -IN_Y, -1.28, z2 - 0.10, z2 + 0.005, 'stone_int')       # r04: stops cleanly at corridor coping (-1.28)
    ma.box(-4.35, 4.35, -1.26, -1.10, zs_hi, z2 - 0.10, 'paint_cream', skip=('-z',))     # well edge at corridor (5.30..6.21)
    ma.box(-4.37, 4.37, -1.28, -1.08, z2 - 0.10, z2 + 0.005, 'stone_int')
    # glass balustrades with bronze posts and cap rails (RA8 e photos; clear interior glass)
    zb0, zb1 = z2 + 0.005, z2 + 0.99
    for sg in (-1, 1):
        x = sg * 4.27
        ma.face([(x, -IN_Y, zb0), (x, -1.18, zb0), (x, -1.18, zb1), (x, -IN_Y, zb1)], 'glass_interior', nrm=(-sg, 0, 0))
        ma.box(x - 0.03, x + 0.03, -IN_Y, -1.15, zb1, zb1 + 0.06, 'bronze')
        for i in range(11):
            yy = -IN_Y + 0.1 + i * (IN_Y - 1.28) / 10
            ma.box(x - 0.025, x + 0.025, yy - 0.025, yy + 0.025, zb0, zb1, 'bronze')
    ma.face([(-4.27, -1.18, zb0), (4.27, -1.18, zb0), (4.27, -1.18, zb1), (-4.27, -1.18, zb1)], 'glass_interior', nrm=(0, 1, 0))
    ma.box(-4.30, 4.30, -1.21, -1.15, zb1, zb1 + 0.06, 'bronze')
    for i in range(1, 6):
        xx = -4.27 + i * 8.54 / 6
        ma.box(xx - 0.025, xx + 0.025, -1.205, -1.155, zb0, zb1, 'bronze')
    # well ceiling on the 2F ceiling line, linear LEDs
    ma.face([(-GAL_X, -IN_Y, zw), (GAL_X, -IN_Y, zw), (GAL_X, -CY, zw), (-GAL_X, -CY, zw)], 'ceiling_dark', nrm=(0, 0, -1))
    for yy in (-3.6, -6.2, -8.8, -11.4, -14.0, -16.2):
        ma.face([(-4.0, yy - 0.04, zw - 0.004), (4.0, yy - 0.04, zw - 0.004), (4.0, yy + 0.04, zw - 0.004),
                 (-4.0, yy + 0.04, zw - 0.004)], 'led_strip', nrm=(0, 0, -1))
    # tall bays 8 / 11: dark spandrel behind the glass at the gallery floor, kneewall + cap inside (RQ8)
    for sg in (-1, 1):
        xa, xb = sorted((sg * 4.42, sg * 6.74))
        ma.box(xa, xb, -IN_Y, -IN_Y + 0.02, 3.79, 6.60, 'spandrel')
        ma.box(xa, xb, -IN_Y, -16.60, z2, z2 + 0.74, 'paint_cream')
        ma.box(xa - 0.02, xb + 0.02, -IN_Y, -16.58, z2 + 0.74, z2 + 0.78, 'stone_int')
    STATS['galleries'] = {'front_x': GAL_X, 'soffit_z_hi': zs_hi, 'soffit_z_lo': zs_lo, 'well_ceiling_z': zw}
    # r04 (RA9/RQ10): stair 1S04 limestone guard moved inside +-1.33 m outer line -> |X''| 1.11..1.33 m,
    # with smooth round stainless tube handrail on stanchion posts (ECE2019_BROWN photo).
    gx_in, gx_out, gy0, gyc = 1.11, 1.33, -4.11, 3.10
    rm = (gx_in + gx_out) / 2                                                           # 1.22 m rail centreline
    zg, zr = z0 + 1.00, z0 + 1.075
    for sg in (-1, 1):
        ma.box(sg * gx_in, sg * gx_out, gy0, gyc, z0, zg, 'stone_int')
    arc_wall(ma, 0.0, gyc, gx_in, gx_out, z0, zg, 'stone_int', n=24)
    # continuous round stainless tube handrail + round mounting posts in smooth mesh mcol
    rail_pts = [(-rm, gy0, zr)]
    for i in range(25):
        th = math.pi * (1.0 - i / 24.0)                                                 # pi -> 0 along NE semicircle
        rail_pts.append((rm * math.cos(th), gyc + rm * math.sin(th), zr))
    rail_pts.append((rm, gy0, zr))
    mcol.tube(rail_pts, 0.024, 'steel', seg=12)
    for sg in (-1, 1):
        for py in (-3.95, -2.55, -1.15, 0.25, 1.65, 3.10):
            mcol.cyl(sg * rm, py, 0.014, zg, zr, 'steel', seg=10, caps=False)
    for th in (math.pi * 0.75, math.pi * 0.50, math.pi * 0.25):
        mcol.cyl(rm * math.cos(th), gyc + rm * math.sin(th), 0.014, zg, zr, 'steel', seg=10, caps=False)
    well = [(-gx_in, gy0), (gx_in, gy0)] + [(gx_in * math.cos(math.pi * i / 24), gyc + gx_in * math.sin(math.pi * i / 24))
                                            for i in range(25)]
    ma.face([(x, y, z0 + 0.008) for (x, y) in well], 'paint_charcoal', nrm=(0, 0, 1))
    LOG['stair_1s04'] = {'guard_abs_x': [gx_in, gx_out], 'entry_y': gy0, 'arc_centre_y': gyc, 'guard_h': 1.0,
                         'rail': 'round stainless tube r=0.024 m on posts at z=1.075 m (RA9/RQ10)',
                         'below_grade': 'not modelled (brief 1.5); well closed at grade with a dark finish'}
    # r04 (RQ10): all 5 round columns smooth-shaded (seg=48); atrium spine columns painted dark charcoal per RQ10
    for sg in (-1, 1):
        mcol.cyl(sg * BAY, 5.37, 0.45, z0, SPINE_CEIL, 'paint_cream', seg=48, caps=False)
        mcol.cyl(sg * BAY, -5.92, 0.45, z0, zw, 'paint_charcoal', seg=48, caps=False)
        mcol.cyl(sg * BAY, -5.92, 0.462, z0, z0 + 0.08, 'black_plastic', seg=48, caps=True)
    mcol.cyl(7.57, 5.48, 0.45, z0, PASS_CEIL, 'paint_cream', seg=48, caps=False)        # 5th column (NE passage, E1)
    STATS['spine_columns'] = 5
    for sg in (-1, 1):                          # r02: SW corner vestibules (BEP plan E1; scaled estimate)
        xo = sg * (7.42 - TH / 2)               # r03: both sides stop at the atrium wall face (feature wall removed)
        vestibule(ma, sg, sg * 4.2, xo, -13.6, -IN_Y, sg * (ENT_IN + ENT_OUT) / 2, z0, DOOR_H + 0.05)
    # seating groups on the terrazzo, clear of the entrance axis
    for (xx, yy, fx) in ((-4.6, -8.0, 1), (-4.6, -9.2, 1), (-4.6, -10.4, 1), (4.6, -8.0, -1), (4.6, -9.2, -1), (4.6, -10.4, -1)):
        inst('lounge', xx, yy, z0, yaw_face(fx, 0))
    for xx in (-3.4, 3.4):
        inst('cafe_table', xx, -9.2, z0, 0.0)
    # r05: three sculpted opal-acrylic ring chandeliers (slimmer 0.10 m profile, soft opal glow, bronze top rim)
    rings = ((0.6, -9.0, 6.7, 1.45, 0.0, math.radians(14)), (-0.2, -10.0, 6.1, 1.55, math.pi, math.radians(18)),
             (-1.6, -9.5, 5.4, 1.15, math.pi / 2, math.radians(12)))
    for (rx, ry, rz, rr, ph, tl) in rings:
        for (px, py, pz) in ring_band(ma, (rx, ry, rz), rr, 0.22, 0.10, ph, tl, 'ring_light', 'paint_white',
                                      'bronze', mbot='ring_light', ncab=6):
            ma.cyl(px, py, 0.006, pz, zw - 0.005, 'steel', seg=6, caps=False)
    LOG['chandelier'] = {'rings': [{'centre': [rx, ry, rz], 'radius': rr, 'tilt_deg': round(math.degrees(tl), 1)}
                                   for (rx, ry, rz, rr, ph, tl) in rings], 'band_h': 0.22, 'band_tk': 0.10,
                         'cables': 6,
                         'source': 'RA3 ECE_HISTORY_309; r05 sculpted opal-acrylic rings (soft 1.15 emission, slimmer 0.10 m profile)'}
    ma.build()
    mcol.build()
    # r05 (RA9): bright brushed-aluminum raised letters on cool blue-grey Brown wall, baseline z = 3.78 m, 4.29 m width
    lettering('Max W. Brown Atrium', round(0.55 * 4.29 / 5.108, 3), BW_X - 0.032, -2.98, 3.78, (-1.0, 0.0),
              'letter_metal', depth=0.032)
    STATS['atrium_lettering_size'] = round(0.55 * 4.29 / 5.108, 3)


def build_stairs():
    mst = MB('stairs', 'interior')
    for k in ('SE', 'NW'):
        switchback(mst, k, LV['1F'], LV['2F'])
        switchback(mst, k, LV['2F'], LV['3F'])
    switchback(mst, 'SE', LV['3F'], LV['R'])
    # r03 (RA4-RA7): Brown-wall core stair 1F -> roof, two switchbacks per storey with a near-end landing between
    r0 = STATS.get('stair_risers', 0)
    for za, zb in ((LV['1F'], LV['2F']), (LV['2F'], LV['3F']), (LV['3F'], LV['R'])):
        zm = (za + zb) / 2
        switchback(mst, 'CORE', za, zm, land=CORE_LAND)
        switchback(mst, 'CORE', zm, zb, land=CORE_LAND)
        mst.box(7.37, 8.37, -2.63, 1.17, zm - 0.26, zm, 'stone_int')
    STATS['core_stair_risers'] = STATS['stair_risers'] - r0
    # guard at the roof-level landing inside penthouse A
    mst.build()


def build_sb():
    m = MB('subbasement', 'interior')
    x0, x1, y0, y1 = SB_BOX
    zb, zt = LV['SB'] - SLAB, LV['B'] - SLAB
    t = 0.30
    for (a0, a1, b0, b1) in ((x0 - t, x1 + t, y0 - t, y0), (x0 - t, x1 + t, y1, y1 + t), (x0 - t, x0, y0, y1), (x1, x1 + t, y0, y1)):
        m.box(a0, a1, b0, b1, zb, zt, 'concrete')
    z = LV['SB']
    m.box(x0, x0 + 0.03, -0.9, 0.9, z, z + 2.4, 'steel')                     # utility tunnel door (estimate)
    m.box(x0, x0 + 0.04, -1.0, 1.0, z + 2.4, z + 2.55, 'mech_grey')
    for i, xx in enumerate((-10.0, -2.5, 5.0, 12.5)):
        inst('ahu', xx, -6.0, z, 0.0)
    for xx in (-12.0, -8.5, -5.0, -1.5, 2.0, 5.5):
        inst('pump', xx, 3.2, z, 0.0)
    for (yy, zz, w) in ((-2.2, zt - 0.55, 0.32), (-1.5, zt - 0.55, 0.32), (0.4, zt - 0.9, 0.5)):
        m.box(x0 + 0.5, x1 - 0.5, yy - w / 2, yy + w / 2, zz - w / 2, zz + w / 2, 'pipe_insul')
    for xx in range(-12, 21, 4):
        m.box(xx - 0.02, xx + 0.02, -2.5, -1.2, zt - 0.4, zt, 'steel')
        m.face([(xx - 0.6, -5.0, zt - 0.02), (xx + 0.6, -5.0, zt - 0.02), (xx + 0.6, -4.9, zt - 0.02), (xx - 0.6, -4.9, zt - 0.02)],
               'led_strip', nrm=(0, 0, -1))
        m.face([(xx - 0.6, 5.0, zt - 0.02), (xx + 0.6, 5.0, zt - 0.02), (xx + 0.6, 5.1, zt - 0.02), (xx - 0.6, 5.1, zt - 0.02)],
               'led_strip', nrm=(0, 0, -1))
    # B-level utility tunnel door at the NW end of the basement corridor (estimate)
    zB = LV['B']
    m.box(-IN_X, -IN_X + 0.03, -0.9, 0.9, zB, zB + 2.4, 'steel')
    m.build()


R03_LOG = {
    'sources': ['RA4-RA7 (research commit 513de6a3): Brown wall, core stair, elevator recess, Starbucks photos and the '
                'RQ6/RQ7 measurement sheet', "RA8 a-e (research commit c8130e34): 2F/3F corridor jog, upper elevator "
                "lobby, 3F side corridor, 2F side galleries"],
    'changes': ['two-storey Brown atrium: 2F side galleries 4.20-7.42 m off the axis with glass balustrades, well '
                'ceiling on the 2F ceiling line',
                'Brown-wall core stair (two switchbacks per storey) in the corridor line; elevator core SW of it; '
                'recess with a double door to the 1F elevator lobby; restrooms',
                '1F NE passage and Starbucks behind black-framed glass; 2F/3F corridor jog round the stair; 2F rack '
                'room NE of the jog; 3F side corridor to the upper lobby',
                'chandelier rings smaller and hung lower; Brown lettering on the Brown wall scaled to 4.29 m',
                'Rice studio: plum soffit band with the downlights; beams stop at the soffit and short of the hubs',
                'exterior: SE bridge doors set back with lanterns; NE wing and alcove changes (see LOG alcove)'],
    'deviations': {'jog_se_end': "X'' 13.275 vs RA8 a estimate 12.2 (keeps a 1.6 m return)",
                   'end_door_setback': '0.34 m vs 0.6-0.9 m from photos (capped by the wall depth)',
                   'lettering': 'scaled to the 4.29 m run measured on the RQ6/RQ7 sheet',
                   'gallery_door_2F_nw': "Y' -4.6 (a shelf blocks -3.1)",
                   'rack_room_2F': 'BEP 2F note; rows, sizes and the CRAC unit are estimates'},
    'status': 'positions, sizes and finishes of the r03 additions are estimates unless a measurement is cited',
}


R04_LOG = {
    'sources': [
        'RA9 (research commit 4ecddcc9): EXIF-calibrated ECE2019_BROWN vertical heights (1.00 m wainscot, 4.85-5.295 m stone band, 5.30 m spine ceiling, 3.79 m SW soffit, 4.85 m NE passage 2x2 lay-in ceiling, 3.78 m lettering baseline, round tube 1S04 rail)',
        'RQ10 (research_report.md): smooth dark-charcoal atrium spine columns at (+-3.71, -5.92); 1S04 limestone guard inside +-1.33 m at |X\'\'| 1.11..1.33 m',
        'review_r03 findings: coplanar core cross-wall stripes, black ceiling bulkhead seams, PH A/B LiDAR roof extents + NW piping, multi-tone Purdue russet brick + muted terracotta tile + warm buff limestone, sleeker 1F eared lintels + RA2 trapezoidal alcove lintel + 0.70 m bridge-door recess + natural daylight lanterns, clear Starbucks/balustrade interior glass + brighter Starbucks & elevator recess lighting, NE passage SE wall wainscot & displays',
    ],
    'changes': [
        'Interior core patch C: all core cross-walls recessed to X\'\' = 7.37 (eliminating dark vertical stripes on Brown wall)',
        'Brown Atrium wall raised to RA9 calibrated heights: 0..1.00 m limestone wainscot w/ cap, 1.00..4.85 m unbroken blue-grey, 4.85..5.295 m upper stone frieze, lettering baseline z = 3.78 m',
        'Spine / crossing / under-gallery soffit raised to 5.30 m (stepping cleanly to 3.79 m SW of Y\' -10.2), continuous across elevator recess to X\'\' 8.12, skip=("-z",) on all gallery fascias (eliminating all black ceiling seams)',
        'All 5 round spine columns built in smooth-shaded MSEE2_columns (seg=48, welded seams); atrium columns painted dark charcoal per RQ10',
        'Stair 1S04 limestone guard shifted to |X\'\'| 1.11..1.33 m with smooth round stainless tube handrail (r=0.024 m) on stanchion posts',
        '1F NE passage ceiling raised to 4.85 m (2x2 acoustic lay-in + 5 linear LEDs) with 1.00 m limestone wainscot + 3 framed ECE display/directory panels on SE end wall; NW lobby wainscot split cleanly around E1 door pair',
        'Clear interior glass (glass_interior) on Starbucks storefront, vestibules, and 2F glass balustrades; 9 warm ceiling downlights + brighter pendants/cove inside Starbucks; 6 downlights in 1F elevator lobby + 2 in recess',
        'Exterior materials: richer 3-tone variegated Purdue russet-red brick (softer mortar anti-aliasing + macro weathering), deeper weathered muted terracotta roof tile, variegated warm buff Indiana limestone',
        'Exterior details: refined 0.50 m 1F eared lintels, wide trapezoidal eared stone jack-arch lintel on end-wall central alcoves (RA2), genuine 0.70 m brick recess for bridge doors, sleeker bronze sconces with natural frosted daylight glass (lantern_glass)',
        'Roof: PH B (6.0..15.5, -3.0..6.5) and PH A (20.5..30.5, 0.5..7.0) verified against LiDAR roof_spec/rooftop_objects, light-topped mechanical units matching Esri z20, plus NW-deck insulated duct/piping runs and SE roof hatch',
    ],
}


R05_LOG = {
    'sources': ['review_r04 findings (all actionable exterior & interior refinements toward 10.0/10)'],
    'changes': [
        'SW grand arch central bay converted from exterior double door (arch_door) to fixed 2-pane storefront glazing (arch_center) per BEP_MSEE_PLAN_1F & EARCHIVES_PB2751 (Rank 7)',
        'Tuned exterior glass_door tint & added interior glass_vestibule so full-elevation views (e_SW, e_NE) show realistic bronze-tinted glazing with zero bright sky-blue hollows',
        'Boosted warm variegated Purdue russet brick macro contrast & cut Indiana limestone ashlar block variation for full-elevation views (M01, DD19); added fine NW-deck vents/ducts',
        'Rice Design Studio: brightened plum band, larger brighter brushed-aluminum lettering (letter_metal, size 0.54), boosted radial LEDs & cone pendants + 8 ceiling-field downlights + 4 lettering wall-wash cans, tamed side screen (screen_rice)',
        '2F Rack Room (MSEE 214): rebuilt as 24 individual 42U ventilated server cabinets (perforated rack_mesh fronts, brushed steel rails, server faceplates, green/blue status LEDs, overhead cable trays, louvered Liebert CRAC unit, cold-aisle LED lighting)',
        'Max W. Brown Atrium: lighter cool blue-grey wall, bright letter_metal lettering + 3 Brown wall-wash ceiling cans, sculpted opal-acrylic ring chandeliers (0.10 m profile, bronze rim), aligned gallery soffit step cleanly to SW vestibule glass line (SOFFIT_Y=-13.6)',
        'Corridors, NW lobby & elevator lobbies: true 1.85 m closed double-door pair at NW lobby (E1), flush-mounted 10 mm bronze corridor poster frames, illuminated elevator floor indicators & call panels + floor directories in 2F/3F lobbies/jogs, cleanly butt-jointed 1F elevator recess terrazzo (zero dark threshold hairline), enriched Starbucks menus/espresso machine/wood slats/green accent',
    ],
}


def build_interior():
    build_library()
    LOG['r03'] = R03_LOG
    LOG['r04'] = R04_LOG
    LOG['r05'] = R05_LOG
    for lv in ('1F', '2F', '3F'):                 # r02: B / SB documented, not modelled (brief 1.5)
        build_level(lv)
    build_atrium()
    build_slabs()
    build_stairs()
    build_ceilings()
    STATS['furniture_instances'] = INST['n']
    STATS['library_meshes'] = len(LIB)


# ---------------------------------------------------------------- main
MAPPING = {
    'MSEE_window / MSEE_mullion / MSEE_sill / MSEE_atrium_mullion (first pass, per-window objects)':
        'MSEE2_glazing + MSEE2_window_frames + MSEE2_stone_trim (measured SW schedule, estimated other faces)',
    'first-pass walls, brick bands, roof and cornice objects': 'MSEE2_exterior_walls, MSEE2_stone_trim, MSEE2_cornice, MSEE2_roof_*',
    'MSEE_SCHEMATIC_INTERIOR_NOT_AS_BUILT collection (schematic floors, cores, studio partitions, atrium furniture)':
        'MSEE2_slabs, MSEE2_walls_<level>, MSEE2_stairs, MSEE2_atrium, MSEE2_fitout_<level>, MSEE2_ceilings, furniture instances',
    'R4_MSEE_atrium_skyway_deck': 'dropped (no evidence of an atrium skyway deck)',
    'R2_ site items, PreviewCamera, AREA lights, CURVE fanlight / arched head, FONT label': 'removed (strays; rebuilt as meshes)',
}


def main():
    global ROOT
    a = parse()
    src = bpy.data.filepath
    LOG['base_file'] = src
    LOG['revision'] = a.rev
    s = sha256(src)
    LOG['base_sha256'] = s
    if not a.skip_sha and s != BASE_SHA:
        raise SystemExit('base SHA mismatch: ' + s)
    col = bpy.data.collections[COL]
    shell = bpy.data.objects[SHELL]
    fit_frame(shell)
    LOG['frame'] = {k: v for k, v in FR.items()}
    keep = {shell.name, 'AssetRoot'}
    deleted = {}
    for ob in list(bpy.data.objects):
        if ob.name in keep:
            continue
        pre = ob.name.split('_')[0] if '_' in ob.name else ob.name.split('.')[0]
        deleted.setdefault(pre + ' (' + ob.type + ')', []).append(ob.name)
        bpy.data.objects.remove(ob, do_unlink=True)

    def drop_children(c):
        for ch in list(c.children):
            drop_children(ch)
            bpy.data.collections.remove(ch)
    drop_children(col)
    for c in list(bpy.data.collections):
        if c.name != COL and c.users == 0:
            bpy.data.collections.remove(c)
    for lib_ in list(bpy.data.libraries):
        LOG['warnings'].append('removed library ' + lib_.filepath)
        bpy.data.libraries.remove(lib_)
    try:
        bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    except Exception as e:
        LOG['warnings'].append('orphans_purge: %s' % e)
    LOG['deleted'] = {k: {'count': len(v), 'examples': sorted(v)[:6]} for k, v in sorted(deleted.items())}
    LOG['deleted_total'] = sum(len(v) for v in deleted.values())
    LOG['old_to_new'] = MAPPING
    ROOT = bpy.data.objects.get('AssetRoot')
    if ROOT is None:
        ROOT = bpy.data.objects.new('AssetRoot', None)
        col.objects.link(ROOT)
    elif ROOT.name not in col.objects:
        col.objects.link(ROOT)
    ROOT.parent = None
    ROOT.matrix_world = Matrix.Identity(4)
    mw = shell.matrix_world.copy()
    shell.parent = ROOT
    shell.matrix_world = mw
    shell.hide_render = True
    shell.display_type = 'WIRE'
    for key, nm in (('exterior', 'Exterior'), ('roof', 'Roof'), ('interior', 'Interior'), ('furniture', 'Furniture')):
        c = bpy.data.collections.new(PFX + nm)
        col.children.link(c)
        COLS[key] = c
    build_materials()
    build_exterior()
    build_cornice()
    build_roof()
    build_interior()
    bpy.context.view_layer.update()
    low = []
    for o in col.all_objects:
        if o.type == 'MESH':
            low.append((round(min((o.matrix_world @ Vector(c)).z for c in o.bound_box), 4), o.name))
    low.sort()
    STATS['z_min'] = low[0][0] if low else None
    LOG['lowest_objects'] = low[:10]
    if low and low[0][0] < GRADE - 0.021:
        LOG['warnings'].append('geometry below grade: %s' % low[:5])
    STATS['objects'] = len(col.all_objects)
    STATS['mesh_objects'] = sum(1 for o in col.all_objects if o.type == 'MESH')
    STATS['materials'] = len(MATS)
    LOG['stats'] = STATS
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=a.out, compress=True)
    LOG['out'] = a.out
    LOG['out_sha256'] = sha256(a.out)
    LOG['out_bytes'] = os.path.getsize(a.out)
    LOG['finished'] = time.strftime('%Y-%m-%dT%H:%M:%S')
    os.makedirs(os.path.dirname(a.log), exist_ok=True)
    with open(a.log, 'w', encoding='utf-8') as fh:
        json.dump(LOG, fh, indent=1, default=str)
    print('MSEE2 builder done', json.dumps(STATS), LOG['out_sha256'])


if __name__ == '__main__':
    main()
