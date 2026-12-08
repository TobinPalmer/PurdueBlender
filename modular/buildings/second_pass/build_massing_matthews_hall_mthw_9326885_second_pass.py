"""Matthews Hall (MTHW) second-pass exterior builder (massing_matthews_hall_mthw_9326885), r01.

Run through the batch wrapper (main queue; builds never go in the express lane):
  python audit/second_pass_rossen_next30/tools/run_blender.py --building massing_matthews_hall_mthw_9326885 \
      -- --python <abs path of this file> [-- <abs path of another .blend to build instead>]

Opens modular/buildings/massing_matthews_hall_mthw_9326885.blend (or the .blend given after --), removes the
first-pass exterior (one mesh, no interior objects) from Asset_massing_matthews_hall_mthw_9326885, creates
AssetRoot at identity, rebuilds the exterior with scripts/second_pass/sp_kit.py and saves the same file
(packed, compressed). Frame: campus metres (X east, Y north, Z up; Z 0 = perimeter grade 190.25 m NAVD88).

Value labels:
  MEASURED(D<x>)   research dossier research/second_pass/buildings/<id>/README.md section x (commits 9d2d0c79,
                   ad81906c = research answer 1: east/west 15-bay schedule, downspouts, N7 door, tablets)
  MEASURED(FIT)    modeler 1-D projective fit of 17 east-facade bay-centre / corner points on s04 (rms 0.60 px),
                   cross-checked on s07 and s10 (see audit/<id>/second_pass/r01/change_log.md)
  MEASURED(S11)    modeler pixel ratios on the s11 arch zoom (F3 head line and 3F band as the scale)
  MEASURED(A2)     research answer 2 (commit 2213a136): east portal 7.12 piers / 7.50 cap, piers 0.57, columns 0.45
                   at +-1.10, projection 1.05-1.15, doors 1.56, transom bar 2.85, arch spring 10.68 / crown 12.13 /
                   keystone 12.22-12.72, sill 6.65, N7 one-line lettering with a gold P
  MEASURED(S01/S06) modeler: south face bay grid (s01 1-D projective fit of the F3 row; s06 frontal ratios,
                   corners and window centres), south portico width / doors / columns (s06 frontal, s01)
  MEASURED(STACK)  modeler vertical stacks on s01, s02, s06, s07, s10, s12: the F2 windows sit directly on the
                   belt course (all six photos) and the water table / F1 sill is ~1.40 above grade (s01 1.40-1.46,
                   s10 1.34-1.43 with the dossier belt/3F-band levels as the scale); details in r01/change_log.md
  MEASURED(A3)     research answer 3 (commit 72377119): S louvers, S portico depth 1.95 / cap drip 2.22, order to
                   the cornice top 5.38, S doors (bar 2.58-2.68, transom top 3.46, scroll header 3.46-3.68),
                   tablets 4.65-4.91 (1.38 S, 1.20 E/W), north wing water table / blinds / penthouse, eave reach
  MEASURED(GIS)    Purdue GIS footprint FID 235
  EST              estimate (no direct measurement)
"""
import importlib.util
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
BID = 'massing_matthews_hall_mthw_9326885'
ASSET = os.path.join(REPO, 'modular', 'buildings', BID + '.blend')
GIS = os.path.join(REPO, 'audit', 'matthews_hall_mthw_9326885', 'sources', 'feature_235_wgs84.json')
MAIN_NAME = 'Matthews Hall (MTHW)'          # main wall object keeps the first-pass object name


def load_kit():
    p = os.path.join(REPO, 'scripts', 'second_pass', 'sp_kit.py')
    spec = importlib.util.spec_from_file_location('sp_kit', p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


K = load_kit()

# ----------------------------------------------------------------------------------------------------
# Footprint. MEASURED(GIS): FID 235 (EPSG:4326) with the project's campus transform (first-pass builder).
# MEASURED(D1.2): the main-block quad v13-v12-v11-v2 is the roof DRIP LINE; brick walls sit 1.05 m inside it.
# ----------------------------------------------------------------------------------------------------


def campus_xy(lon, lat):
    return ((lon + 86.9137) * 111412.84 * math.cos(math.radians(40.4274)), (lat - 40.4274) * 111040.0)


def gis_ring():
    with open(GIS, encoding='utf-8') as f:
        src = json.load(f)
    feat = next(f for f in src['features'] if int(f['id']) == 235)
    if feat['properties'].get('BLDG_ABBR') != 'MTHW':
        raise RuntimeError('GIS feature 235 is not MTHW')
    ring = feat['geometry']['coordinates'][0]
    if ring[0] == ring[-1]:
        ring = ring[:-1]
    if len(ring) != 14:
        raise RuntimeError('expected 14 footprint vertices, got %d' % len(ring))
    return [campus_xy(float(lo), float(la)) for lo, la in ring]


V = gis_ring()                       # v1..v14, GIS order (clockwise); V[0] = v1


def vt(k):
    return tuple(V[k - 1])


DRIP = K.ccw([vt(13), vt(12), vt(11), vt(2)])      # edges: 0 S (SW->SE), 1 E (SE->NE), 2 N (NE->NW), 3 W (NW->SW)
INSET = 1.05                                        # MEASURED(D1.2) drip line to brick face
MAINW = K.offset_poly(DRIP, -INSET)                 # brick wall plan, same edge order
# North wing (2 storeys) on the GIS vertices, run 0.31 m south into the main block for a closed join.
# MEASURED(GIS) v9, v6, v5, v4; south ends EST (hidden inside the main block).
WING = K.ccw([(-219.077, -275.40), vt(9), vt(6), vt(5), vt(4), (-235.556, -275.40)])
# NE one-storey projection v9-v8-v7-v6, extended 0.3 m west into the wing (overlap, hidden).
PROJ = K.ccw([(-219.40, -263.446), vt(8), vt(7), (-219.40, -257.218)])

# ----------------------------------------------------------------------------------------------------
# Levels, m above grade. MEASURED(D2.2) unless marked.
# ----------------------------------------------------------------------------------------------------
Z = dict(
    wt=1.40,                    # MEASURED(STACK) water table top = F1 sill (dossier 0.95); bevel 1.22-1.40
    f1=(1.40, 3.79),            # floor-1 windows, 2 x 2 lights (s02, s10); head MEASURED(D2.2, A2)
    tablet=(4.65, 4.91),        # soldier-brick tablets above F1 windows (MEASURED A3; D3.1 4.72-4.96)
    belt=(5.13, 5.73),          # belt course; top D2.2, thickness MEASURED(STACK) 0.59-0.63 (s01, s10)
    f2=(5.73, 8.40),            # MEASURED(STACK): sill ON the belt; head 8.05-8.66 on 5 photos (dossier 6.65-9.24)
    arch_sill=6.60,             # MEASURED(A3) stair-hall arch glazing bottom on a 6.48-6.60 slip sill (A2 6.65)
    band3=(10.08, 10.31),       # 3F continuous sill band, projection 0.08
    f3=(10.31, 12.81),
    bed=(13.42, 13.66),         # bed mould, projection 0.10; brick frieze 13.66-14.17
    soffit=14.17,               # coffered soffit underside
    wall_top=14.25,             # wall prism top (inside the soffit slab)
    fascia=(13.90, 14.30),      # fascia board at the drip line (top tucked 0.01 into the A3 starter-tile flare)
    eave=14.31,                 # roof eave plane at the drip line
)
ROOF_PITCH = 28.8               # MEASURED(D2.2, LiDAR S18)
ROOF_RUN = 6.55                 # MEASURED(D2.2) horizontal run of the slopes to the flat deck -> deck 17.91

# ----------------------------------------------------------------------------------------------------
# Facade schedules (u = metres along the brick face from the face's start corner).
# ----------------------------------------------------------------------------------------------------
# South, u from the SW brick corner. MEASURED(S01/S06): module ~3.99, bay 1 at 3.87 (s01 fit 3.81/7.91/11.85/
# 15.86/19.85; s06 3.99-4.08 / module 3.89-3.93); dossier D3.1 2.90 + 4.475 k is not supported by either photo.
S_C = 11.854                                    # face centre (W 23.708)
S_BAYS = [S_C - 7.98, S_C - 3.99, S_C, S_C + 3.99, S_C + 7.98]
S_WIN_W = 1.89                                  # MEASURED(D3.1); s01 1.93-1.96, s06 1.80-1.82
S_DOORS = [S_C - 2.15, S_C, S_C + 2.15]         # MEASURED(S01/S06) spacing 2.11 / 2.18 (dossier 2.60)
S_DOOR_W = 1.62                                 # MEASURED(S01/S06) 1.58 / 1.73 incl. frame (dossier 1.82)
S_DOOR_Z = (2.58, 2.68, 3.46)                   # MEASURED(A3) leaf top, transom bar top, transom top (r01 2.65/2.78/3.54)
S_HEADER = (3.46, 3.68)                         # MEASURED(A3) continuous pierced scroll header over the doors
POR_D = 1.95                                    # MEASURED(A3) portico front face from the brick (r01 2.15); cap drip 2.22
S_POR = (S_C - 4.24, S_C + 4.24)                # MEASURED(A3 dossier 8.48 +-0.12) frieze / outer pier faces (s06 8.47-8.61,
                                                # s15 cap 9.00, s01 perspective 8.15-8.36; r01 8.61; D3.1 10.66)
S_COL_U = 1.075                                 # columns midway between the doors (s06 +-1.0 at the column plane)
S_DSP = [S_C - 5.985, S_C + 5.985]              # MEASURED(S02/S06) leaders midway between bays 1-2 and 4-5
# East face, u from the SE brick corner northward. MEASURED(D3.2, answer 1; agrees with FIT to 0.03 m):
# corner cs 3.32, module s 3.35, portal offset d 5.09, 6 bays south of the portal P and 8 north (N7 = door).
E_S = [3.32 + 3.35 * k for k in range(6)]
E_P = 25.16                                     # campus Y -306.21
E_N = [30.25 + 3.35 * k for k in range(8)]
E_DOOR = 6                                      # index into E_N: door bay, 2nd from the NE corner (D3.2, s10/s12)
E_WIN_W = 1.68                                  # MEASURED(D3.2); FIT back-projection 1.60-1.78
E_DSP = [5.00, 18.40, 31.92, 45.32]             # MEASURED(D3.2 answer 1; FIT back-projection 4.92 / 31.93)
PORTAL_W = 7.12                                 # MEASURED(A2) outer pier faces (s07 10.46 px/m; s04 FIT 7.21)
PORTAL_CAP = 0.19                               # MEASURED(A2) cornice cap 7.50 wide -> 0.19 overhang each side
PORTAL_D = 1.10                                 # MEASURED(A2) 1.05-1.15 wall -> outer pier face
PORTAL_PIER = 0.57                              # MEASURED(A2) square outer piers
PORTAL_COL = (1.10, 0.45, 0.85)                 # MEASURED(A2) column centres E_P +-1.10, dia 0.45; depth 0.85 (A2 s11 shift)
PORTAL_DOOR_W = 1.56                            # MEASURED(A2) three recessed double doors
ARCH_W = 2.90                                   # MEASURED(D3.2) 2.90 (s07 29.0 px vs 33.3 px bay)
ARCH_SPRING = 10.68                             # MEASURED(A2) spring / transom bar; glazed crown 12.13
# West face: EST mirror of the east schedule (D3.5; s21 shows only the SW bays); centre door at E_P.
N_RET_E = 3.66                                  # MEASURED(D3.3) NE return width
N_RET_W = 3.79                                  # EST(D3.3) NW return width
N_RET_WIN = 1.68                                # MEASURED(A3, S10) NE return windows 1.68 + 0.99 piers; NW EST

# ----------------------------------------------------------------------------------------------------
# Colours: sRGB 0-255 photo estimates, MEASURED(D5) unless EST; converted to linear for Blender.
# ----------------------------------------------------------------------------------------------------
COL = dict(
    brick=(122, 58, 46), mortar=(152, 144, 132),            # mortar EST
    stone=(208, 200, 184), frame=(138, 136, 120), glass=(18, 22, 27),
    door=(36, 36, 38), tile=(146, 78, 62), ridge=(124, 64, 50), membrane=(188, 190, 192),
    epdm=(55, 58, 60), seam=(48, 50, 52), metal=(40, 40, 42), coffer=(168, 138, 82),
    trim=(52, 36, 30), green=(50, 72, 56), white=(232, 232, 226), lamp=(236, 222, 180),
    infill=(150, 122, 92), concrete=(176, 172, 164), hood=(44, 44, 46), dark=(12, 12, 12),
    gold=(196, 160, 80),                                     # EST N7 sign 'P' (A2: gold tilted P)
    relief=(78, 92, 110),                                    # EST(S01) blue-grey carved panels of the S portico
    bronze=(100, 86, 70),                                    # EST(S01 crop: header scrolls light-15% (96,83,71))
    shade=(128, 146, 146),     # MEASURED: mean of the pane medians S01 (137,164,172) / S10 (119,126,128) / S12 (127,149,138)
)


def lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def LC(key):
    return tuple(lin(x) for x in COL[key])


def _nodes(name, rough):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes.get('Principled BSDF')
    p.inputs['Roughness'].default_value = rough
    return m, nt, p


def _math(nt, op, a=None, b=None):
    n = nt.nodes.new('ShaderNodeMath')
    n.operation = op
    for k, v in ((0, a), (1, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[k].default_value = v
        else:
            nt.links.new(v, n.inputs[k])
    return n.outputs[0]


def mat_brick_american(name, rgb, mortar, course=0.068, brick_w=0.203):
    """UV brick (u along wall, v = z): 5 stretcher courses + 1 header course (MEASURED D5 American bond)."""
    m, nt, p = _nodes(name, 0.88)
    tc = nt.nodes.new('ShaderNodeTexCoord')

    def brick(width):
        b = nt.nodes.new('ShaderNodeTexBrick')
        b.offset = 0.5
        b.offset_frequency = 2
        b.squash = 1.0
        b.squash_frequency = 2
        b.inputs['Scale'].default_value = 1.0
        b.inputs['Brick Width'].default_value = width
        b.inputs['Row Height'].default_value = course
        b.inputs['Mortar Size'].default_value = 0.0095
        b.inputs['Mortar Smooth'].default_value = 0.15
        b.inputs['Bias'].default_value = 0.0
        b.inputs['Color1'].default_value = (*[min(1.0, x * 1.20) for x in rgb], 1)
        b.inputs['Color2'].default_value = (*[x * 0.78 for x in rgb], 1)
        b.inputs['Mortar'].default_value = (*mortar, 1)
        nt.links.new(tc.outputs['UV'], b.inputs['Vector'])
        return b
    st = brick(brick_w)
    hd = brick(brick_w * 0.5)
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['UV'], sep.inputs[0])
    mask = _math(nt, 'LESS_THAN', _math(nt, 'FRACT', _math(nt, 'DIVIDE', sep.outputs[1], 6 * course)), 1.0 / 6.0)
    mix = nt.nodes.new('ShaderNodeMixRGB')
    nt.links.new(mask, mix.inputs[0])
    nt.links.new(st.outputs[0], mix.inputs[1])
    nt.links.new(hd.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], p.inputs['Base Color'])
    h = _math(nt, 'ADD', st.outputs[1], _math(nt, 'MULTIPLY', mask, _math(nt, 'SUBTRACT', hd.outputs[1], st.outputs[1])))
    bump = nt.nodes.new('ShaderNodeBump')
    bump.invert = True
    bump.inputs['Strength'].default_value = 0.45
    bump.inputs['Distance'].default_value = 0.004
    nt.links.new(h, bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], p.inputs['Normal'])
    m.diffuse_color = (*rgb, 1)
    return m


def mat_soldier(name, rgb, mortar, w=0.068):
    """Soldier course (flat arches, tablets): vertical bricks w wide along the wall, no bed joints inside."""
    m, nt, p = _nodes(name, 0.88)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    b = nt.nodes.new('ShaderNodeTexBrick')
    b.offset = 0.0
    b.offset_frequency = 1
    b.squash = 1.0
    b.squash_frequency = 1
    b.inputs['Scale'].default_value = 1.0
    b.inputs['Brick Width'].default_value = w
    b.inputs['Row Height'].default_value = 25.0
    b.inputs['Mortar Size'].default_value = 0.0095
    b.inputs['Mortar Smooth'].default_value = 0.15
    b.inputs['Color1'].default_value = (*[min(1.0, x * 1.10) for x in rgb], 1)
    b.inputs['Color2'].default_value = (*[x * 0.72 for x in rgb], 1)
    b.inputs['Mortar'].default_value = (*mortar, 1)
    nt.links.new(tc.outputs['UV'], b.inputs['Vector'])
    nt.links.new(b.outputs[0], p.inputs['Base Color'])
    bump = nt.nodes.new('ShaderNodeBump')
    bump.invert = True
    bump.inputs['Strength'].default_value = 0.45
    bump.inputs['Distance'].default_value = 0.004
    nt.links.new(b.outputs[1], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], p.inputs['Normal'])
    m.diffuse_color = (*rgb, 1)
    return m


def mat_barrel_tile(name, rgb, period=0.22, course=0.62):
    """Clay barrel tile on roof UVs (u along the eave, v up-slope): |sin| barrels + course steps (MEASURED D4 rib ~0.22).
    sp_kit.uv_roof scales v by 1/sin(pitch) per horizontal metre = 1.82 v-units per slope metre at 28.8 deg,
    so course 0.62 v-units = 0.34 m exposure on the slope (EST)."""
    m, nt, p = _nodes(name, 0.62)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['UV'], sep.inputs[0])
    barrel = _math(nt, 'ABSOLUTE', _math(nt, 'SINE', _math(nt, 'MULTIPLY', sep.outputs[0], math.pi / period)))
    steps = _math(nt, 'FRACT', _math(nt, 'DIVIDE', sep.outputs[1], course))
    h = _math(nt, 'ADD', barrel, _math(nt, 'MULTIPLY', steps, 0.35))
    noise = nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 1.6
    nt.links.new(tc.outputs['UV'], noise.inputs['Vector'])
    mix = nt.nodes.new('ShaderNodeMixRGB')
    nt.links.new(noise.outputs[0], mix.inputs[0])
    mix.inputs[1].default_value = (*[x * 0.80 for x in rgb], 1)
    mix.inputs[2].default_value = (*[min(1.0, x * 1.18) for x in rgb], 1)
    shade = nt.nodes.new('ShaderNodeMixRGB')
    shade.blend_type = 'MULTIPLY'
    shade.inputs[0].default_value = 1.0
    nt.links.new(mix.outputs[0], shade.inputs[1])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (0.55, 0.55, 0.55, 1)
    ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(barrel, ramp.inputs[0])
    nt.links.new(ramp.outputs[0], shade.inputs[2])
    nt.links.new(shade.outputs[0], p.inputs['Base Color'])
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.85
    bump.inputs['Distance'].default_value = 0.05
    nt.links.new(h, bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], p.inputs['Normal'])
    m.diffuse_color = (*rgb, 1)
    return m


def mat_seam(name, rgb, pitch=0.45):
    """Standing-seam metal on wall UVs (u along the face): raised seam every `pitch` m (EST D3.3 'vertical seam')."""
    m, nt, p = _nodes(name, 0.45)
    p.inputs['Metallic'].default_value = 0.55
    p.inputs['Base Color'].default_value = (*rgb, 1)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['UV'], sep.inputs[0])
    seam = _math(nt, 'LESS_THAN', _math(nt, 'FRACT', _math(nt, 'DIVIDE', sep.outputs[0], pitch)), 0.07)
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.7
    bump.inputs['Distance'].default_value = 0.015
    nt.links.new(seam, bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], p.inputs['Normal'])
    m.diffuse_color = (*rgb, 1)
    return m


def mat_orn(name, rgb, zones, joint):
    """Carved limestone on wall UVs (u along the face, v = z): inside each (z0, z1, kind, a, b) zone an incised
    pattern drawn as darkened grooves (x0.55) plus bump, zero extra faces. Kinds: 'lattice' diamond diaper of
    cells a x b with block joints every `joint`; 'dentil' blocks of pitch a, duty b; 'egg' egg-and-dart of pitch a.
    Horizontal faces get world-xy UVs (sp_kit.uv_walls) and fall outside every zone, so they stay plain."""
    m, nt, p = _nodes(name, 0.78)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['UV'], sep.inputs[0])
    u, z = sep.outputs[0], sep.outputs[1]
    low = None
    for z0, z1, kind, ca, cb in zones:
        zm = _math(nt, 'MULTIPLY', _math(nt, 'GREATER_THAN', z, z0), _math(nt, 'LESS_THAN', z, z1))
        if kind == 'lattice':
            uu = _math(nt, 'DIVIDE', u, ca)
            zz = _math(nt, 'DIVIDE', _math(nt, 'SUBTRACT', z, z0), cb)
            ln = [_math(nt, 'GREATER_THAN', _math(nt, 'ABSOLUTE', _math(nt, 'SUBTRACT', _math(nt, 'FRACT',
                  _math(nt, op, uu, zz)), 0.5)), 0.40) for op in ('ADD', 'SUBTRACT')]
            jt = _math(nt, 'LESS_THAN', _math(nt, 'FRACT', _math(nt, 'DIVIDE', u, joint)), 0.022)
            h = _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', 1.0, _math(nt, 'MAXIMUM', ln[0], ln[1])),
                      _math(nt, 'SUBTRACT', 1.0, jt))
        elif kind == 'dentil':
            h = _math(nt, 'LESS_THAN', _math(nt, 'FRACT', _math(nt, 'DIVIDE', u, ca)), cb)
        else:                                      # egg: soft ellipse per pitch, dark darts / ground between
            ex = _math(nt, 'DIVIDE', _math(nt, 'SUBTRACT', _math(nt, 'FRACT', _math(nt, 'DIVIDE', u, ca)), 0.5), 0.36)
            ez = _math(nt, 'DIVIDE', _math(nt, 'SUBTRACT', _math(nt, 'DIVIDE', _math(nt, 'SUBTRACT', z, z0), z1 - z0),
                                           0.5), 0.46)
            e = _math(nt, 'SUBTRACT', _math(nt, 'SUBTRACT', 1.0, _math(nt, 'MULTIPLY', ex, ex)),
                      _math(nt, 'MULTIPLY', ez, ez))
            h = _math(nt, 'MINIMUM', _math(nt, 'MAXIMUM', _math(nt, 'MULTIPLY', e, 3.0), 0.0), 1.0)
        g = _math(nt, 'MULTIPLY', zm, _math(nt, 'SUBTRACT', 1.0, h))
        low = g if low is None else _math(nt, 'ADD', low, g)
    mix = nt.nodes.new('ShaderNodeMixRGB')
    nt.links.new(low, mix.inputs[0])
    mix.inputs[1].default_value = (*rgb, 1)
    mix.inputs[2].default_value = (*[x * 0.55 for x in rgb], 1)
    nt.links.new(mix.outputs[0], p.inputs['Base Color'])
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.6
    bump.inputs['Distance'].default_value = 0.006
    nt.links.new(_math(nt, 'SUBTRACT', 1.0, low), bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], p.inputs['Normal'])
    m.diffuse_color = (*rgb, 1)
    return m


def materials(A):
    P = 'MTHW_SP_'
    plain = dict(stone=0.78, frame=0.5, door=0.45, membrane=0.9, epdm=0.85, metal=0.5, coffer=0.8, trim=0.55,
                 green=0.5, white=0.4, lamp=0.25, infill=0.8, concrete=0.9, hood=0.6, dark=0.9, gold=0.35,
                 relief=0.55, bronze=0.45)
    metal = dict(frame=0.15, door=0.25, metal=0.6, trim=0.1, green=0.3, hood=0.5, gold=0.8, bronze=0.2)
    A.mats.clear()
    A.mats['brick'] = mat_brick_american(P + 'Brick', LC('brick'), LC('mortar'))
    A.mats['glass'] = K.mat_glass(P + 'Glass', LC('glass'), 0.04)
    A.mats['shade'] = K.mat_glass(P + 'GlassShade', LC('shade'), 0.04)     # glass over drawn pale blinds
    A.mats['tile'] = mat_barrel_tile(P + 'RoofTile', LC('tile'))
    A.mats['ridge'] = K.mat_plain(P + 'HipRoll', LC('ridge'), 0.6)
    A.mats['seam'] = mat_seam(P + 'PenthouseMetal', LC('seam'))
    A.mats['soldier'] = mat_soldier(P + 'SoldierBrick', LC('brick'), LC('mortar'))
    A.mats['orn'] = mat_orn(P + 'StoneCarved', LC('stone'), ORN_ZONES, ORN_JOINT)
    for k, r in plain.items():
        A.mats[k] = K.mat_plain(P + k.capitalize(), LC(k), r, metal.get(k, 0.0))
    return A.mats


def ensure_root(A):
    """The first-pass file has no AssetRoot: create one at identity so every new object is parented to it."""
    if A.root is None:
        root = bpy.data.objects.new('AssetRoot', None)
        root.empty_display_type = 'PLAIN_AXES'
        A.col.objects.link(root)
        root.matrix_world = Matrix.Identity(4)
        A.root = root
    return A.root


# ----------------------------------------------------------------------------------------------------
# Geometry helpers (facade frame: a = edge start, t = tangent, n = outward normal; u along t, d along n)
# ----------------------------------------------------------------------------------------------------
PARTS = {}          # (group, material key) -> bmesh, for pieces not owned by a Wing


def part(group, key):
    if (group, key) not in PARTS:
        PARTS[(group, key)] = bmesh.new()
    return PARTS[(group, key)]


def P3(a, t, n, u, d, z):
    q = Vector(a) + Vector(t) * u + Vector(n) * d
    return (q.x, q.y, z)


def bm_side(bm, a, t, n, prof_dz, u0, u1):
    """Extrude a (d, z) section along the facade tangent from u0 to u1 (bands, brackets, cornices)."""
    v0 = [bm.verts.new(P3(a, t, n, u0, d, z)) for d, z in prof_dz]
    v1 = [bm.verts.new(P3(a, t, n, u1, d, z)) for d, z in prof_dz]
    k = len(prof_dz)
    for i in range(k):
        j = (i + 1) % k
        bm.faces.new((v0[i], v0[j], v1[j], v1[i]))
    bm.faces.new(v0)
    bm.faces.new(list(reversed(v1)))


def bm_tube(bm, p0, p1, r0, r1=None, segs=12, cap=True):
    """Cylinder / cone frustum between 3-D points p0 and p1."""
    r1 = r0 if r1 is None else r1
    p0 = Vector(p0); p1 = Vector(p1)
    ax = (p1 - p0).normalized()
    ref = Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))
    e1 = ax.cross(ref).normalized(); e2 = ax.cross(e1)
    ring0, ring1 = [], []
    for k in range(segs):
        ang = 2 * math.pi * k / segs
        off = e1 * math.cos(ang) + e2 * math.sin(ang)
        ring0.append(bm.verts.new(p0 + off * r0))
        ring1.append(bm.verts.new(p1 + off * r1))
    for k in range(segs):
        j = (k + 1) % segs
        bm.faces.new((ring0[k], ring0[j], ring1[j], ring1[k]))
    if cap:
        bm.faces.new(list(reversed(ring0)))
        bm.faces.new(ring1)


def bm_strip(bm, pa, pb, w, z0, z1):
    """Thin horizontal-plan box from 2-D point pa to pb, width w, z0..z1 (soffit mouldings)."""
    pa = Vector(pa); pb = Vector(pb)
    t = pb - pa
    L = t.length
    if L < 1e-4:
        return
    t = t / L
    n = Vector((t.y, -t.x))
    K.bm_box_oriented(bm, pa, t, n, 0.0, L, z0, z1, -w / 2, w / 2)


def bm_segment_uz(bm, a, t, n, p, q, w, d0, d1):
    """Thin bar in the facade plane from (u,z) p to q (lattice, radial muntins)."""
    p = Vector(p); q = Vector(q)
    s = q - p
    if s.length < 1e-4:
        return
    s.normalize()
    o = Vector((-s.y, s.x)) * (w / 2)
    prof = [tuple(p - o), tuple(q - o), tuple(q + o), tuple(p + o)]
    K.bm_profile_extrude(bm, a, t, n, prof, d0, d1, 0)


def cut_gaps(lo, hi, gaps):
    segs = [(lo, hi)]
    for g0, g1 in sorted(gaps):
        new = []
        for s0, s1 in segs:
            if g1 <= s0 or g0 >= s1:
                new.append((s0, s1))
                continue
            if g0 > s0:
                new.append((s0, g0))
            if g1 < s1:
                new.append((g1, s1))
        segs = new
    return [s for s in segs if s[1] - s[0] > 0.01]


def band(W, i, prof, lo=None, hi=None, gaps=(), mat='stone'):
    """Band course on Wing edge i from u=lo to hi (default: whole edge + projection) with door gaps."""
    a, t, n, L = W.edge(i)
    ext = max(d for d, z in prof) + 0.02
    lo = -ext if lo is None else lo
    hi = L + ext if hi is None else hi
    for s0, s1 in cut_gaps(lo, hi, gaps):
        bm_side(W.part(mat), a, t, n, prof, s0, s1)


# Band sections (d, z). MEASURED(D2.2) heights / projections. Sub-divisions MEASURED(S01 6x crops r_s01_belt6x,
# r_s01_band3_6x, r_s01_bed6x; S12 E face) as order and proportions; projections EST.
# Belt, top down: projecting sill (shadow line under it), bead row, recessed carved frieze, fillet, bottom band.
# 3F band: projecting top fascia over a recessed dentil course and a fillet. Bed mould: egg-and-dart on top,
# a bead row, plain fascia below.
WT_PROF = [(-0.02, 0.0), (0.08, 0.0), (0.08, 1.22), (0.0, 1.40), (-0.02, 1.40)]
BELT_PROF = [(-0.02, 5.13), (0.10, 5.13), (0.10, 5.235), (0.135, 5.245), (0.135, 5.26), (0.12, 5.265),
             (0.12, 5.455), (0.135, 5.465), (0.135, 5.545), (0.205, 5.575), (0.205, 5.70), (0.17, 5.73),
             (-0.02, 5.73)]
BAND3_PROF = [(-0.02, 10.08), (0.07, 10.08), (0.07, 10.115), (0.055, 10.12), (0.055, 10.225), (0.10, 10.235),
              (0.10, 10.31), (-0.02, 10.31)]
BED_PROF = [(-0.02, 13.42), (0.06, 13.42), (0.06, 13.515), (0.08, 13.52), (0.08, 13.555), (0.10, 13.565),
            (0.12, 13.575), (0.12, 13.66), (-0.02, 13.66)]
# Carved zones of the 'orn' stone (wall UV v = z): (z0, z1, kind, a, b) on the vertical faces above.
# lattice: incised diamond diaper, cell a wide x b tall, block joints every ORN_JOINT; dentil: blocks of pitch a,
# duty b; egg: egg-and-dart of pitch a. Pattern pitches EST from the same crops (S01 ~60 px/m).
ORN_JOINT = 0.46
ORN_ZONES = [
    (5.268, 5.452, 'lattice', 0.10, 0.095),    # belt frieze (S01: 2-3 rows of small lozenges, blocks ~0.46)
    (5.468, 5.542, 'dentil', 0.045, 0.55),     # belt bead row under the sill
    (10.125, 10.220, 'dentil', 0.07, 0.62),    # 3F band dentil course (S01 ~4.2 px pitch)
    (13.522, 13.553, 'dentil', 0.05, 0.55),    # bed-mould bead row
    (13.578, 13.657, 'egg', 0.15, 0.0),        # bed-mould egg-and-dart (S01 ~9 px pitch)
]
BRACKET_PROF = [(-0.02, 13.66), (0.20, 13.66), (0.20, 13.80), (0.45, 13.80), (0.45, 13.96), (0.85, 13.96),
                (0.85, 14.17), (-0.02, 14.17)]       # EST stepped console, MEASURED(D4) projection ~0.85


# ----------------------------------------------------------------------------------------------------
# Openings (cutters go into Wing.cutters; one EXACT boolean per wing in Wing.build)
# ----------------------------------------------------------------------------------------------------

TIERS = {2: (0.0, 0.50, 1.0), 3: (0.0, 0.37, 0.72, 1.0)}    # MEASURED(S01 bay 1 crops, S12 E face) rail fractions


# Blinds (A3: 'pale horizontal venetian blinds ... partial venetian-blind planes behind glass'). South face MEASURED(S01
# crop s01_winrows, photo date): F2 bay 1 clear and dark; F3 bays 1 / 5 pale over the upper two tiers only; F2 bays 4-5
# are clear panes that read pale (sky reflection + lit ceilings, median (154,162,158)) and are drawn pale for tone; the
# rest pale. Other faces EST: S10 / S12 E panes read mostly pale, so a fixed FNV-1a hash of (face, bay, floor) draws ~70%
# fully, ~15% part-way (0.35-0.65 of the glass height from the head) and leaves ~15% clear (dark glass).
S_SHADE = {'f1': (1.0, 0.0, 0.0, 0.0, 1.0), 'f2': (0.0, 1.0, 1.0, 1.0, 1.0), 'f3': (0.63, 1.0, 1.0, 1.0, 0.63)}


def fnv1a(s):
    h = 0x811C9DC5
    for c in s.encode('ascii'):
        h = ((h ^ c) * 0x01000193) & 0xFFFFFFFF
    return h


def shade_of(face, bay, floor):
    if face == 'S':
        return S_SHADE[floor][bay]
    h = fnv1a('MTHW|%s|%s|%s' % (face, bay, floor))
    r = h % 100
    if r < 70:
        return 1.0
    if r < 85:
        return 0.35 + 0.30 * ((h >> 8) % 101) / 100.0
    return 0.0


def window(W, i, u, zb, zt, w, sill=None, depth=0.14, cols=2, rows=3, muntins=True, shade=0.0):
    """Recessed window, `cols` lights x `rows` tiers. MEASURED(D3.1) perimeter 0.06, centre mullion 0.095, rails
    0.065, brick reveal 0.14. MEASURED(S01 bay 1 F1/F2/F3 crops r_s01_f2win / r_s01_f3win, S12 E F2): rail centres at
    0.37 / 0.72 of the height from the sill (re-read 19:35: F2 0.371 / 0.717, F3 0.361 / 0.707; A3's equal thirds
    6.61 / 7.50 not adopted: the bottom tier is visibly the tallest in both crops), F1 0.50 (A3 2.61 agrees); a cross
    muntin in every light x tier = 4 panes across, 2 pane rows per tier; muntin width 0.032 and depth EST.
    `shade` = fraction of the glass height, from the head down, behind drawn pale blinds: that part of the same glass
    plane takes the pale 'shade' colour (still specular), the rest stays dark glass."""
    a, t, n, L = W.edge(i)
    hw = w / 2
    W.cutters.append((a, t, n, [(u - hw, zb), (u + hw, zb), (u + hw, zt), (u - hw, zt)], depth))
    gd = -depth + 0.05
    g0, g1 = zb + 0.004, zt - 0.004
    zc = g1 - (g1 - g0) * min(max(shade, 0.0), 1.0)
    for z0, z1, key in ((g0, zc, 'glass'), (zc, g1, 'shade')):
        if z1 - z0 > 0.002:
            K.bm_box_oriented(W.part(key), a, t, n, u - hw + 0.004, u + hw - 0.004, z0, z1, gd - 0.012, gd - 0.002)
    fr = W.part('frame')
    f0, f1 = gd - 0.03, gd + 0.035

    def bx(u0, u1, z0, z1, d0=f0, d1=f1):
        K.bm_box_oriented(fr, a, t, n, u0, u1, z0, z1, d0, d1)
    bx(u - hw, u - hw + 0.06, zb, zt)
    bx(u + hw - 0.06, u + hw, zb, zt)
    bx(u - hw, u + hw, zb, zb + 0.06)
    bx(u - hw, u + hw, zt - 0.06, zt)
    xs = [u - hw + w * c / cols for c in range(1, cols)]
    for x in xs:
        bx(x - 0.0475, x + 0.0475, zb, zt)
    fz = TIERS.get(rows, tuple(r / rows for r in range(rows + 1)))
    zs = [zb + (zt - zb) * f for f in fz]
    for z in zs[1:-1]:
        bx(u - hw, u + hw, z - 0.0325, z + 0.0325)
    if muntins:                                    # one vertical bar per light, one horizontal bar per tier
        m0, m1 = f0 + 0.008, f1 - 0.012
        ed = [u - hw + 0.06] + [e for x in xs for e in (x - 0.0475, x + 0.0475)] + [u + hw - 0.06]
        for k in range(cols):
            lc = (ed[2 * k] + ed[2 * k + 1]) / 2
            bx(lc - 0.016, lc + 0.016, zb + 0.06, zt - 0.06, m0, m1)
        for k in range(len(zs) - 1):
            z0 = zs[k] + (0.06 if k == 0 else 0.0325)
            z1 = zs[k + 1] - (0.06 if k == len(zs) - 2 else 0.0325)
            zc = (z0 + z1) / 2
            bx(u - hw + 0.06, u + hw - 0.06, zc - 0.016, zc + 0.016, m0, m1)
    if sill:                                       # optional slip sill under the opening (not used on F2 any more)
        K.bm_box_oriented(W.part('stone'), a, t, n, u - sill / 2, u + sill / 2, zb - 0.16, zb, -0.02, 0.05)


def door(W, i, u, w, z_leaf, z_top, depth=0.30, lattice=None, grille=None, surround=False, rail=0.08,
         leaf_glass=(1.0, None), leaf_lattice=False):
    """Recessed double door with glazed transom. Leaves dark (D5); leaf glazing z range `leaf_glass` (default
    1.0 .. z_leaf-0.18 EST); `leaf_lattice` = diamond lattice over the leaf glass (MEASURED S01 S doors)."""
    a, t, n, L = W.edge(i)
    hw = w / 2
    W.cutters.append((a, t, n, [(u - hw, -0.10), (u + hw, -0.10), (u + hw, z_top), (u - hw, z_top)], depth))
    back = -depth + 0.06
    dm = W.part('door'); gl = W.part('glass')
    K.bm_box_oriented(dm, a, t, n, u - hw + 0.004, u + hw - 0.004, 0.0, z_leaf, back - 0.05, back)
    lw = w / 2 - 0.26
    g0 = leaf_glass[0]
    g1 = z_leaf - 0.18 if leaf_glass[1] is None else leaf_glass[1]
    for s in (-1, 1):
        c = u + s * w / 4
        K.bm_box_oriented(gl, a, t, n, c - lw / 2, c + lw / 2, g0, g1, back, back + 0.006)
        if leaf_lattice:                           # MEASURED(S01) cells ~0.14 x 0.21; bar 0.016 EST
            diamond(dm, a, t, n, c - lw / 2, c + lw / 2, g0, g1, 0.14, 0.21, 0.016, back + 0.006, back + 0.016)
    K.bm_box_oriented(dm, a, t, n, u - 0.025, u + 0.025, 0.0, z_leaf, back, back + 0.02)
    K.bm_box_oriented(dm, a, t, n, u - hw + 0.004, u + hw - 0.004, z_leaf, z_leaf + rail, back - 0.05, back + 0.01)
    zt0 = z_leaf + rail
    K.bm_box_oriented(gl, a, t, n, u - hw + 0.004, u + hw - 0.004, zt0, z_top - 0.004, back - 0.035, back - 0.025)
    fd0, fd1 = back - 0.04, back + 0.01
    fbars = [(u - hw, u - hw + 0.06, zt0, z_top), (u + hw - 0.06, u + hw, zt0, z_top),
             (u - hw, u + hw, z_top - 0.06, z_top)]
    if not lattice:                                # S01: the lattice transoms have no centre bar
        fbars.append((u - 0.03, u + 0.03, zt0, z_top))
    for (u0, u1, z0, z1) in fbars:
        K.bm_box_oriented(dm, a, t, n, u0, u1, z0, z1, fd0, fd1)
    if lattice:                                    # MEASURED(D3.1, S01) diamond-lattice transom, cells ~0.18 x 0.25
        z0, z1 = lattice
        K.bm_box_oriented(dm, a, t, n, u - hw, u + hw, z1 - 0.03, z1 + 0.03, fd0, fd1)
        diamond(dm, a, t, n, u - hw + 0.06, u + hw - 0.06, z0, z1 - 0.03, 0.18, 0.25, 0.022, fd0 + 0.01, fd1 - 0.01)
    if grille:                                     # MEASURED(D3.1) grille band above the transom
        z0, z1 = grille
        for k in range(1, 12):
            x = u - hw + w * k / 12
            K.bm_box_oriented(dm, a, t, n, x - 0.012, x + 0.012, z0, z1, fd0, fd1)
    if surround:                                   # EST flush limestone surround (D3.5 'no portico')
        st = W.part('stone')
        K.bm_box_oriented(st, a, t, n, u - hw - 0.25, u - hw, 0.0, z_top, -0.02, 0.06)
        K.bm_box_oriented(st, a, t, n, u + hw, u + hw + 0.25, 0.0, z_top, -0.02, 0.06)
        K.bm_box_oriented(st, a, t, n, u - hw - 0.33, u + hw + 0.33, z_top, z_top + 0.42, -0.02, 0.10)


def arch_window(W, i, u):
    """East stair-hall window: round head, 3 columns x 4 tiers + fanlight (D3.2); levels MEASURED(A2, A3: sill
    6.60 on a limestone slip sill 6.48-6.60, spring 10.68, glazed crown 12.13). A3 puts the keystone base on the brick
    intrados at 12.22; r01 keeps it on the 12.13 crown of the opening (0.09, within A3's +-0.08 plus the frame)."""
    a, t, n, L = W.edge(i)
    R = ARCH_W / 2
    zb, zs = Z['arch_sill'], ARCH_SPRING
    segs = 20
    arc = [(u + R * math.cos(math.pi * k / segs), zs + R * math.sin(math.pi * k / segs)) for k in range(segs + 1)]
    prof = [(u - R, zb), (u + R, zb)] + arc
    W.cutters.append((a, t, n, prof, 0.25))
    gd = -0.25 + 0.05
    K.bm_profile_extrude(W.part('glass'), a, t, n, prof, gd - 0.012, gd - 0.002, 0)
    fr = W.part('frame')
    f0, f1 = gd - 0.03, gd + 0.035
    for (u0, u1, z0, z1) in ((u - R, u - R + 0.07, zb, zs), (u + R - 0.07, u + R, zb, zs), (u - R, u + R, zb, zb + 0.07),
                             (u - R, u + R, zs - 0.035, zs + 0.035)):
        K.bm_box_oriented(fr, a, t, n, u0, u1, z0, z1, f0, f1)
    for k in range(1, 4):
        z = zb + (zs - zb) * k / 4
        K.bm_box_oriented(fr, a, t, n, u - R, u + R, z - 0.033, z + 0.033, f0, f1)
    for s in (-1, 1):
        x = u + s * R / 3
        K.bm_box_oriented(fr, a, t, n, x - 0.0475, x + 0.0475, zb, zs, f0, f1)
    inner = [(u + (R - 0.07) * math.cos(math.pi * k / segs), zs + (R - 0.07) * math.sin(math.pi * k / segs))
             for k in range(segs + 1)]
    K.bm_profile_extrude(fr, a, t, n, arc + list(reversed(inner)), f0, f1, 0)
    for ang in (30, 60, 90, 120, 150):
        c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        bm_segment_uz(fr, a, t, n, (u + 0.12 * c, zs + 0.12 * s_), (u + (R - 0.05) * c, zs + (R - 0.05) * s_), 0.05, f0, f1)
    st = W.part('stone')
    kw = 0.36                                      # MEASURED(S11) keystone 0.36 wide; MEASURED(A2) top 12.72 (EST flare)
    K.bm_profile_extrude(st, a, t, n, [(u - kw / 2, zs + R - 0.02), (u + kw / 2, zs + R - 0.02),
                                       (u + kw * 0.68, 12.72), (u - kw * 0.68, 12.72)], -0.02, 0.10, 0)
    K.bm_box_oriented(st, a, t, n, u - R - 0.12, u + R + 0.12, zb - 0.12, zb, -0.02, 0.07)   # A3 slip sill


def louver(W, i, u):
    """White louver 0.92 x 0.32 in the water table below S F1 windows (MEASURED A3 on S06 / S02: z 0.65-0.97)."""
    a, t, n, L = W.edge(i)
    z0, z1 = 0.65, 0.97
    W.cutters.append((a, t, n, [(u - 0.46, z0), (u + 0.46, z0), (u + 0.46, z1), (u - 0.46, z1)], 0.10))
    wh = W.part('white')
    for k in range(5):
        z = z0 + 0.03 + k * 0.055
        K.bm_box_oriented(wh, a, t, n, u - 0.45, u + 0.45, z, z + 0.03, -0.08, -0.03)
    K.bm_box_oriented(wh, a, t, n, u - 0.012, u + 0.012, z0, z1, -0.085, -0.025)   # centre stile (D: '2-panel')
    # dark back plate so the slat gaps read as a vent, not as the cut brick (edges run 0.01 into the wall solid)
    K.bm_box_oriented(W.part('dark'), a, t, n, u - 0.47, u + 0.47, z0 - 0.01, z1 + 0.01, -0.099, -0.093)
    st = W.part('stone')
    K.bm_box_oriented(st, a, t, n, u - 0.48, u + 0.48, 0.0, z0, -0.02, 0.08)
    K.bm_box_oriented(st, a, t, n, u - 0.48, u + 0.48, z1, 1.22, -0.02, 0.08)
    for s in (-1, 1):                              # stone jambs + reveal linings: no brick shows round the vent
        K.bm_box_oriented(st, a, t, n, min(u + s * 0.46, u + s * 0.48), max(u + s * 0.46, u + s * 0.48),
                          z0, z1, -0.02, 0.08)
        K.bm_box_oriented(st, a, t, n, min(u + s * 0.452, u + s * 0.462), max(u + s * 0.452, u + s * 0.462),
                          z0, z1, -0.10, 0.0)
    K.bm_box_oriented(st, a, t, n, u - 0.46, u + 0.46, z0 - 0.002, z0 + 0.008, -0.10, 0.0)
    K.bm_box_oriented(st, a, t, n, u - 0.46, u + 0.46, z1 - 0.008, z1 + 0.002, -0.10, 0.0)
    bm_side(st, a, t, n, [(-0.02, 1.22), (0.08, 1.22), (0.0, 1.40), (-0.02, 1.40)], u - 0.48, u + 0.48)


def tablet(W, i, u, w=1.38):
    """Recessed soldier-brick tablet w x 0.26, recess 0.03 (MEASURED A3: 1.38 south, 1.20 east / west, z 4.65-4.91;
    D3.1 / D3.2 read 1.15 / 1.05 at 4.72-4.96)."""
    a, t, n, L = W.edge(i)
    h = w / 2
    z0, z1 = Z['tablet']
    W.cutters.append((a, t, n, [(u - h, z0), (u + h, z0), (u + h, z1), (u - h, z1)], 0.03))
    K.bm_box_oriented(W.part('soldier'), a, t, n, u - h + 0.002, u + h - 0.002, z0 + 0.002, z1 - 0.002, -0.03, -0.026)


def jack_arch(W, i, u, zt, w, h=0.34):
    """Soldier-brick flat arch over a window head. MEASURED(S01 bay 1 F1 + F2 crops; S12 E F2; S21 W F1): ~0.36
    tall, 0.10-0.17 wider than the opening each side (skewbacks); none over F3. h 0.34, projection 0.014 EST."""
    a, t, n, L = W.edge(i)
    hw = w / 2
    K.bm_profile_extrude(W.part('soldier'), a, t, n, [(u - hw - 0.10, zt), (u + hw + 0.10, zt),
                                                     (u + hw + 0.17, zt + h), (u - hw - 0.17, zt + h)],
                         0.0, 0.014, 0)


def lettering(W, i, u, z, d, text, size, mat='white', shear=0.0):
    """Flat extruded text centred at (u, z), front face at depth d (Blender FONT curve -> mesh, Bfont)."""
    a, t, n, L = W.edge(i)
    cu = bpy.data.curves.new(name='_mthw_txt', type='FONT')
    cu.body = text
    cu.size = size
    cu.shear = shear
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    cu.extrude = 0.003
    cu.resolution_u = 3
    ob = bpy.data.objects.new('_mthw_txt_ob', cu)
    bpy.context.scene.collection.objects.link(ob)
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.curves.remove(cu)
    src = bmesh.new()
    src.from_mesh(me)
    bpy.data.meshes.remove(me)
    dst = W.part(mat)
    vm = {}
    for v in src.verts:
        vm[v] = dst.verts.new(P3(a, t, n, u + v.co.x, d - 0.003 + v.co.z, z + v.co.y))
    for f in src.faces:
        try:
            dst.faces.new([vm[v] for v in f.verts])
        except ValueError:
            pass
    src.free()


def downspout(W, i, u):
    """0.11 m square leader (MEASURED D3.1 size). It steps out IN FRONT of the belt course (S01 crop r_s01_beltL,
    S12 kink; offsets 0.20 / z 4.90-5.98 EST) and ends in a sloped gooseneck that passes under the fascia into the
    half-round gutter (eave_reach; gooseneck shape EST)."""
    a, t, n, L = W.edge(i)
    tr = W.part('trim')
    u0, u1 = u - 0.055, u + 0.055
    K.bm_box_oriented(tr, a, t, n, u0, u1, 0.0, 4.90, 0.02, 0.13)
    bm_side(tr, a, t, n, [(0.02, 4.90), (0.13, 4.90), (0.33, 5.08), (0.22, 5.08)], u0, u1)
    K.bm_box_oriented(tr, a, t, n, u0, u1, 5.08, 5.80, 0.22, 0.33)
    bm_side(tr, a, t, n, [(0.22, 5.80), (0.33, 5.80), (0.13, 5.98), (0.02, 5.98)], u0, u1)
    K.bm_box_oriented(tr, a, t, n, u0, u1, 5.98, 13.30, 0.02, 0.13)
    bm_side(tr, a, t, n, [(0.02, 13.22), (0.13, 13.22), (INSET + 0.155, 13.80), (INSET + 0.155, 14.08),
                          (INSET + 0.045, 14.08), (INSET + 0.045, 13.87), (0.02, 13.35)], u0, u1)
    K.bm_box_oriented(tr, a, t, n, u - 0.08, u + 0.08, 0.0, 0.25, 0.00, 0.16)


def lantern(W, i, u, d0, z0=1.85, z1=2.50):
    """Pier-mounted lantern (MEASURED D3.1 height 1.85-2.50; shape EST)."""
    a, t, n, L = W.edge(i)
    lp = W.part('lamp'); mt = W.part('metal')
    K.bm_box_oriented(mt, a, t, n, u - 0.04, u + 0.04, z0 + 0.22, z0 + 0.30, d0 - 0.02, d0 + 0.12)
    K.bm_box_oriented(lp, a, t, n, u - 0.13, u + 0.13, z0, z1 - 0.08, d0 + 0.12, d0 + 0.38)
    K.bm_box_oriented(mt, a, t, n, u - 0.16, u + 0.16, z1 - 0.08, z1, d0 + 0.09, d0 + 0.41)
    K.bm_box_oriented(mt, a, t, n, u - 0.15, u + 0.15, z0 - 0.04, z0, d0 + 0.10, d0 + 0.40)


def clip_seg(p, q, u0, u1, z0, z1):
    """Liang-Barsky clip of the (u, z) segment p-q to the rectangle u0..u1 x z0..z1; None if nothing is left."""
    dx, dz = q[0] - p[0], q[1] - p[1]
    t0, t1 = 0.0, 1.0
    for pp, qq in ((-dx, p[0] - u0), (dx, u1 - p[0]), (-dz, p[1] - z0), (dz, z1 - p[1])):
        if abs(pp) < 1e-12:
            if qq < 0:
                return None
            continue
        r = qq / pp
        if pp < 0:
            t0 = max(t0, r)
        else:
            t1 = min(t1, r)
        if t0 >= t1 - 1e-6:
            return None
    return (p[0] + t0 * dx, p[1] + t0 * dz), (p[0] + t1 * dx, p[1] + t1 * dz)


def diamond(bm, a, t, n, u0, u1, z0, z1, cw, ch, bw, d0, d1):
    """Diamond lattice: rhombic cells cw wide x ch tall (diagonals) clipped to u0..u1 x z0..z1, bars bw wide."""
    run = (z1 - z0) * cw / ch                      # u travel of one lattice line from z0 to z1
    uc = (u0 + u1) / 2
    k0 = int(math.floor((u0 - run - uc) / cw)) - 1
    k1 = int(math.ceil((u1 + run - uc) / cw)) + 1
    for k in range(k0, k1 + 1):
        uk = uc + k * cw
        for sg in (1, -1):
            seg = clip_seg((uk, z0), (uk + sg * run, z1), u0, u1, z0, z1)
            if seg and math.hypot(seg[1][0] - seg[0][0], seg[1][1] - seg[0][1]) > 0.02:
                bm_segment_uz(bm, a, t, n, seg[0], seg[1], bw, d0, d1)


LEAF = ((0.0, 1.0, 0.0), (0.35, 0.92, 0.10), (0.68, 0.62, 0.40), (0.88, 0.32, 0.78), (0.95, 0.10, 1.12))


def leaf(bm, base, rh, eh, z0, h, wid, lean, thick=0.022):
    """Acanthus leaf as a lofted, out-curling strip (EST shape): root centre `base` (plan x, y) on the bell or pier
    face, `rh` outward / `eh` sideways plan unit vectors; LEAF sections = (height, width, lean) fractions."""
    r3 = Vector((rh[0], rh[1], 0.0)); e3 = Vector((eh[0], eh[1], 0.0)); b = Vector((base[0], base[1], 0.0))
    rows = []
    for zf, wf, of in LEAF:
        c = b + r3 * (lean * of) + Vector((0.0, 0.0, z0 + zf * h))
        e = e3 * (wid / 2 * wf)
        rows.append([bm.verts.new(c - e), bm.verts.new(c + e), bm.verts.new(c + e + r3 * thick),
                     bm.verts.new(c - e + r3 * thick)])
    for j in range(len(rows) - 1):
        for k in range(4):
            m = (k + 1) % 4
            bm.faces.new((rows[j][k], rows[j][m], rows[j + 1][m], rows[j + 1][k]))
    bm.faces.new(list(reversed(rows[0])))
    bm.faces.new(rows[-1])


def volute(bm, c, rh, z, r_in, r_out, r=0.045):
    """Corner volute (EST): stalk from r_in to a scroll disc (radius r, 0.04 thick) ending at r_out along the plan
    direction rh from the plan point c, plus a projecting eye of radius 0.35 r."""
    r3 = Vector((rh[0], rh[1], 0.0)).normalized()
    c3 = Vector((c[0], c[1], z))
    bm_tube(bm, c3 + r3 * r_in, c3 + r3 * (r_out - 0.04), 0.02, 0.025, 8)
    bm_tube(bm, c3 + r3 * (r_out - 0.04), c3 + r3 * r_out, r, r, 14)
    bm_tube(bm, c3 + r3 * r_out, c3 + r3 * (r_out + 0.012), r * 0.35, r * 0.35, 8)


CAP_Z = (3.54, 3.98)        # MEASURED(A3) S portico capitals; abacus top = architrave soffit (r01 3.62-4.08)


def cap_column(bm, c, t, n, dia, r, z0=CAP_Z[0], z1=CAP_Z[1]):
    """Corinthian column capital (S01 shows acanthus capitals on both S columns; proportions EST): astragal, bell
    r -> 1.18 r, two rows of 8 leaves, 4 diagonal volutes, chamfered square abacus (half-width 0.64 dia)."""
    cx, cy = c
    zb0, zb1 = z0 + 0.04, z1 - 0.10
    bm_tube(bm, (cx, cy, z0 - 0.02), (cx, cy, zb0), r + 0.018, r + 0.018, 24)
    bm_tube(bm, (cx, cy, zb0), (cx, cy, zb1), r, r * 1.18, 24)

    def rad(z):
        return r + 0.18 * r * (z - zb0) / (zb1 - zb0)
    for zl, hl, off, lean in ((zb0, 0.15, 0.0, 0.07), (z0 + 0.11, 0.16, 22.5, 0.08)):
        for k in range(8):
            ang = math.radians(45.0 * k + off)
            rh = (math.cos(ang), math.sin(ang))
            rb = rad(zl) - 0.004
            leaf(bm, (cx + rh[0] * rb, cy + rh[1] * rb), rh, (-rh[1], rh[0]), zl, hl, 0.13, lean)
    am, ch = dia * 0.64, 0.07
    tv, nv = Vector((t[0], t[1])), Vector((n[0], n[1]))
    r_out = (2 * am - ch) / math.sqrt(2) - 0.01
    for su, sd in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        volute(bm, c, (tv * su + nv * sd).normalized(), z1 - 0.15, rad(z1 - 0.15) - 0.01, r_out)
    sq = [(am, -(am - ch)), (am, am - ch), (am - ch, am), (-(am - ch), am), (-am, am - ch), (-am, -(am - ch)),
          (-(am - ch), -am), (am - ch, -am)]
    c2 = Vector((cx, cy))
    K.bm_prism(bm, K.ccw([tuple(c2 + tv * x + nv * y) for x, y in sq]), zb1, z1)


def cap_pier(bm, a, t, n, pa, pb, da, db, z0=CAP_Z[0], z1=CAP_Z[1], sides=(True, True)):
    """Corinthian pilaster capital on the rectangular pier pa..pb x da..db (S01; proportions EST): necking, bell
    block, 3 + 2 leaves on the front face and on each exposed side face (sides = (pa side, pb side)), two front
    corner volutes, abacus overhanging 0.06."""
    dlo = max(-0.02, da - 0.02)
    K.bm_box_oriented(bm, a, t, n, pa - 0.02, pb + 0.02, z0 - 0.02, z0 + 0.04, dlo, db + 0.02)
    K.bm_box_oriented(bm, a, t, n, pa, pb, z0 + 0.04, z1 - 0.10, da, db)
    a2, t2, n2 = Vector((a[0], a[1])), Vector((t[0], t[1])), Vector((n[0], n[1]))

    def pt(u, d):
        return a2 + t2 * u + n2 * d
    faces = [(lambda f: pt(pa + f * (pb - pa), db + 0.002), n2, t2)]
    if sides[0]:
        faces.append((lambda f: pt(pa - 0.002, da + f * (db - da)), -t2, n2))
    if sides[1]:
        faces.append((lambda f: pt(pb + 0.002, da + f * (db - da)), t2, n2))
    rows = (((0.18, 0.50, 0.82), z0 + 0.04, 0.15, 0.07), ((0.34, 0.66), z0 + 0.11, 0.16, 0.08))
    for fn, out, side in faces:
        for fs, zl, hl, lean in rows:
            for f in fs:
                leaf(bm, fn(f), out, side, zl, hl, 0.13, lean)
    for uc, su in ((pa, -1), (pb, 1)):
        volute(bm, pt(uc, db), t2 * su + n2, z1 - 0.15, -0.03, 0.05)
    K.bm_box_oriented(bm, a, t, n, pa - 0.06, pb + 0.06, z1 - 0.10, z1, max(-0.02, da - 0.06), db + 0.06)


# S portico entablature (z0, z1, overhang beyond the frieze plane). MEASURED(A3): architrave 3.98-4.32 (2 fasciae),
# frieze 4.32-4.91, dentil cornice 4.91-5.38 (dentils 4.91-5.09, no modillions), cap drip 0.27 beyond the frieze
# (2.22 from the brick). Fascia split, ovolo / corona / cyma heights and the intermediate overhangs EST.
ENT_S = ((3.98, 4.12, 0.0), (4.12, 4.27, 0.015), (4.27, 4.32, 0.04),      # architrave: 2 fasciae + crown
         (4.32, 4.91, 0.0),                                               # frieze
         (4.91, 5.09, 0.03),                                              # dentil band backing
         (5.09, 5.14, 0.12), (5.14, 5.27, 0.22), (5.27, 5.33, 0.25), (5.33, 5.38, 0.27))  # ovolo, corona, cyma, cap
# Dentils MEASURED(S01, 2048 px copy, rows 894-900: FFT period 4.89-5.0 px over x 720-1280; the dentil row spans
# x ~700-1290 = ~8.6 m -> ~68.6 px/m): pitch 0.072, tooth ~0.6 of the pitch (crop r_s01_cornice5x). A3 gives
# 0.041 / 0.024 and r01 had 0.13 / 0.07; both disagree with the row FFT (discrepancy logged in change_log).
DENT = (0.072, 0.043)
DENT_H = 0.134                                  # MEASURED(A4(a)) tooth height under the ovolo / bead cymatium
# Frieze relief panels MEASURED(S01 5x crop r_s01_cornice5x, 2048 px copy: 72 x 22 px at ~66-69 px/m): 1.04 x 0.34,
# centre 0.68 m in from each frieze end, centred on the A3 panel mid-height 4.61. A3 reads 0.82 x 0.40 at 0.62.
FRIEZE_RELIEF = (0.68, 1.04, 4.44, 4.77)        # A4(b): 1.04-1.05 x 0.33 at z 4.44-4.77, centre 0.67-0.68


def s_portico(W, i):
    """South portico. Order MEASURED(A3): front face POR_D = 1.95 from the brick, pier plinths 0-0.24, attic bases
    0.24-0.52, shafts 0.52-3.54, Corinthian capitals 3.54-3.98, entablature ENT_S to 5.38 (the belt course runs on
    above and behind the deck, S02), loggia doors with a continuous pierced scroll header 3.46-3.68, doors from
    0.18 (loggia floor), lanterns 2.04-2.81. MEASURED(S01 2x crops): paired Corinthian piers (outer 0.53, recessed
    panel 0.31, inner 0.51; A3 reads 0.57 + 0.11 joint + 0.57, kept because the S01 crops show a blue-grey panel in
    the recess) with wall pilasters behind, two Corinthian columns (dia 0.46, S06), limestone back wall, blue-grey
    frieze reliefs (FRIEZE_RELIEF), soffit lights over the doors. Pier depth, base split, moulding overhangs,
    loggia floor height (from the A3 door foot) and ornament shapes EST."""
    a, t, n, L = W.edge(i)
    st, rl, wh, dm, bz = (W.part(k) for k in ('stone', 'relief', 'white', 'door', 'bronze'))
    u0, u1 = S_POR
    D = POR_D
    zs = CAP_Z[0] - 0.02                           # shaft top = capital necking bottom
    zf = 0.52                                      # MEASURED(A3) attic base top = shaft foot

    def box(bm, ua, ub, za, zb, da, db):
        K.bm_box_oriented(bm, a, t, n, min(ua, ub), max(ua, ub), za, zb, da, db)

    def disc(bm, uc, zc, rad, da, db, k=10):
        ring = [(uc + rad * math.cos(2 * math.pi * j / k), zc + rad * math.sin(2 * math.pi * j / k)) for j in range(k)]
        K.bm_profile_extrude(bm, a, t, n, ring, da, db, 0)

    box(st, u0 + 0.02, u1 - 0.02, 0.0, 0.18, -0.30, D + 0.06)              # loggia floor + front step (EST)
    for s in (1, -1):                              # west pier group from u0 (s = 1), east group from u1 (s = -1)
        e = u0 if s == 1 else u1

        def U(x):
            return e + s * x
        box(st, U(-0.04), U(1.39), 0.0, 0.24, D - 0.66, D + 0.04)            # plinth
        box(st, U(-0.025), U(1.375), 0.24, 0.34, D - 0.645, D + 0.025)       # attic base: lower torus
        box(st, U(-0.005), U(1.355), 0.34, 0.40, D - 0.625, D + 0.005)       # scotia
        box(st, U(-0.018), U(1.368), 0.40, 0.48, D - 0.638, D + 0.018)       # upper torus
        box(st, U(-0.008), U(1.358), 0.48, zf, D - 0.628, D + 0.008)         # fillet
        box(st, U(0.0), U(0.53), zf, zs, D - 0.62, D)                        # outer pier shaft
        box(st, U(0.52), U(0.85), zf, CAP_Z[1], D - 0.62, D - 0.12)          # recessed panel between the piers
        box(st, U(0.84), U(1.35), zf, zs, D - 0.51, D)                       # inner pier shaft
        pa, pb = sorted((U(0.0), U(0.53)))
        cap_pier(st, a, t, n, pa, pb, D - 0.62, D, sides=(s == 1, s == -1))
        pa, pb = sorted((U(0.84), U(1.35)))
        cap_pier(st, a, t, n, pa, pb, D - 0.51, D, sides=(s == -1, s == 1))
        zp0, zp1 = CAP_Z[0] + 0.04, CAP_Z[1] - 0.05
        box(rl, U(0.56), U(0.81), zp0, zp1, D - 0.13, D - 0.105)             # blue-grey carved panel (S01)
        disc(wh, U(0.685), (zp0 + zp1) / 2, 0.07, D - 0.105, D - 0.09)       # rosette
        box(st, U(-0.04), U(0.57), 0.0, 0.24, -0.02, 0.14)                   # wall pilaster
        box(st, U(-0.02), U(0.55), 0.24, zf, -0.02, 0.12)
        box(st, U(0.0), U(0.53), zf, zs, -0.02, 0.10)
        pa, pb = sorted((U(0.0), U(0.53)))
        cap_pier(st, a, t, n, pa, pb, -0.02, 0.10, sides=(False, False))
        lantern(W, i, U(0.60), D - 0.12, 2.04, 2.81)
        pc, pw, fz0, fz1 = FRIEZE_RELIEF           # frieze relief: blue-grey ground, stone border, medallion, scrolls
        pa, pb = sorted((U(pc - pw / 2), U(pc + pw / 2)))
        uc, zc = (pa + pb) / 2, (fz0 + fz1) / 2
        box(rl, pa, pb, fz0, fz1, D - 0.01, D + 0.012)
        for (qa, qb, za, zb) in ((pa - 0.03, pa, fz0 - 0.03, fz1 + 0.03), (pb, pb + 0.03, fz0 - 0.03, fz1 + 0.03),
                                 (pa, pb, fz0 - 0.03, fz0), (pa, pb, fz1, fz1 + 0.03)):
            box(st, qa, qb, za, zb, D - 0.01, D + 0.022)
        K.bm_profile_extrude(wh, a, t, n, [(uc + 0.145 * math.cos(2 * math.pi * j / 20),
                                            zc + 0.145 * math.sin(2 * math.pi * j / 20)) for j in range(20)],
                             D + 0.012, D + 0.03, 0)
        for sg in (-1, 1):                         # horn scrolls either side of the medallion (S01 5x; shape EST)
            cs = uc + sg * 0.33
            pts = [(cs + sg * (0.10 - 0.084 * j / 16) * math.cos(3.2 * math.pi * j / 16),
                    zc + (0.10 - 0.084 * j / 16) * math.sin(3.2 * math.pi * j / 16)) for j in range(17)]
            for j in range(16):
                bm_segment_uz(st, a, t, n, pts[j], pts[j + 1], 0.018, D + 0.012, D + 0.024)
    cd = D - 0.30                                  # column centres 0.30 behind the front face (EST)
    for c_u in (S_C - S_COL_U, S_C + S_COL_U):    # columns: square plinth, attic base, tapered shaft, capital
        c = Vector(a) + Vector(t) * c_u + Vector(n) * cd
        cx, cy = c.x, c.y
        box(st, c_u - 0.31, c_u + 0.31, 0.0, 0.24, cd - 0.31, cd + 0.31)
        bm_tube(st, (cx, cy, 0.24), (cx, cy, 0.34), 0.29, 0.275, 24)          # lower torus
        bm_tube(st, (cx, cy, 0.34), (cx, cy, 0.40), 0.235, 0.235, 24)         # scotia
        bm_tube(st, (cx, cy, 0.40), (cx, cy, 0.48), 0.26, 0.25, 24)           # upper torus
        bm_tube(st, (cx, cy, 0.48), (cx, cy, zf), 0.24, 0.235, 24)            # fillet
        bm_tube(st, (cx, cy, zf), (cx, cy, zs), 0.23, 0.20, 24)
        cap_column(st, (cx, cy), t, n, 0.46, 0.20)
    xa, xb = u0 + 0.53, u1 - 0.53                 # limestone back wall between the wall pilasters (S01)
    hw = S_DOOR_W / 2
    zd = S_DOOR_Z[2]
    for s0, s1 in cut_gaps(xa, xb, [(u - hw, u + hw) for u in S_DOORS]):
        box(st, s0, s1, 0.0, zd, -0.02, 0.02)
    box(st, xa, xb, zd, CAP_Z[1], -0.02, 0.02)
    for u in S_DOORS:
        box(st, u - hw, u - hw + 0.008, 0.0, zd, -0.24, 0.02)              # limestone reveal linings
        box(st, u + hw - 0.008, u + hw, 0.0, zd, -0.24, 0.02)
        box(st, u - hw, u + hw, zd - 0.008, zd, -0.24, 0.02)
        box(W.part('lamp'), u - 0.11, u + 0.11, CAP_Z[1] - 0.03, CAP_Z[1], 0.88, 1.02)   # soffit downlight (S01)
    # Continuous pierced scroll header MEASURED(A3) 3.46-3.68; S01 shows a dark ground with light bronze-toned scrolls
    # running behind both columns from pilaster to pilaster. Vine + rosette pattern, relief depth and edge fillets EST;
    # scroll colour EST from the S01 portico crop (COL['bronze']).
    zh0, zh1 = S_HEADER
    box(dm, xa, xb, zh0, zh1, 0.02, 0.04)
    for (za, zb) in ((zh0 - 0.015, zh0), (zh1, zh1 + 0.02)):
        box(st, xa, xb, za, zb, 0.02, 0.045)
    ua, ub, zc, amp, per = xa + 0.03, xb - 0.03, (zh0 + zh1) / 2, 0.055, 0.30
    nseg = int((ub - ua) / 0.03)
    pts = [(ua + (ub - ua) * j / nseg, zc + amp * math.sin(2 * math.pi * (ub - ua) * j / nseg / per))
           for j in range(nseg + 1)]
    for j in range(nseg):
        bm_segment_uz(bz, a, t, n, pts[j], pts[j + 1], 0.024, 0.04, 0.055)
    m = 0
    while ua + per * (0.25 + 0.5 * m) < ub - 0.04:
        disc(bz, ua + per * (0.25 + 0.5 * m), zc - 0.045 if m % 2 == 0 else zc + 0.045, 0.034, 0.04, 0.06)
        m += 1
    for (za, zb, o) in ENT_S:
        box(st, u0 - o, u1 + o, za, zb, -0.02, D + o)
    pitch, tw = DENT
    zd0, zd1 = ENT_S[4][1] - 0.005 - DENT_H, ENT_S[4][1] - 0.005    # teeth hang from the ovolo, fillet below
    nd = int(round((u1 - u0) / pitch))
    pitch = (u1 - u0) / nd
    for k in range(nd):
        uc = u0 + pitch * (k + 0.5)
        box(st, uc - tw / 2, uc + tw / 2, zd0, zd1, D + 0.03, D + 0.10)
    for ue, sg in ((u0, -1), (u1, 1)):
        box(st, ue + sg * 0.03, ue + sg * 0.10, zd0, zd1, D + 0.03, D + 0.10)   # corner dentil
        dc = D - pitch / 2
        while dc > 0.10:                           # return dentils along both side faces
            box(st, ue + sg * 0.03, ue + sg * 0.10, zd0, zd1, dc - tw / 2, dc + tw / 2)
            dc -= pitch


def porch(W, i, u0, u1, D, piers, cols, panels=(), cap=0.28):
    """Limestone east portal: piers (u_a,u_b,d_a,d_b), round columns (u,d,dia), entablature. A3: cornice top
    5.38-5.50, abutting the 5.13-5.73 belt (A2 had 5.73); r01 uses the A3 S portico order heights (capitals
    3.54-3.98, architrave 3.98-4.32, frieze 4.32-4.91, cornice 4.91-5.38; same order on both porticos EST).
    S07 1923 crop (own, 10.46 px/m, base hidden by shrubs, EST): soffit ~3.98-4.07, entablature ~1.2-1.4 m.
    `cap` = cornice-cap overhang beyond the frieze (E 0.19 A2)."""
    a, t, n, L = W.edge(i)
    st = W.part('stone')
    for (pa, pb, da, db) in piers:
        K.bm_box_oriented(st, a, t, n, pa, pb, 0.0, 3.54, da, db)
        K.bm_box_oriented(st, a, t, n, pa - 0.04, pb + 0.04, 0.0, 0.32, max(-0.02, da - 0.04), db + 0.04)
        K.bm_box_oriented(st, a, t, n, pa - 0.05, pb + 0.05, 3.54, 3.98, max(-0.02, da - 0.05), db + 0.05)
    for (cu, cd, dia) in cols:
        c = Vector(a) + Vector(t) * cu + Vector(n) * cd
        bm_tube(st, (c.x, c.y, 0.32), (c.x, c.y, 3.50), dia / 2, dia * 0.87 / 2, 24)
        K.bm_box_oriented(st, a, t, n, cu - dia * 0.66, cu + dia * 0.66, 0.0, 0.32, cd - dia * 0.66, cd + dia * 0.66)
        bm_tube(st, (c.x, c.y, 3.50), (c.x, c.y, 3.84), dia * 0.45, dia * 0.62, 24)
        K.bm_box_oriented(st, a, t, n, cu - dia * 0.68, cu + dia * 0.68, 3.84, 3.98, cd - dia * 0.68, cd + dia * 0.68)
    K.bm_box_oriented(st, a, t, n, u0, u1, 3.98, 4.32, -0.02, D)
    K.bm_box_oriented(st, a, t, n, u0 + 0.03, u1 - 0.03, 4.32, 4.91, -0.02, D - 0.03)
    K.bm_box_oriented(st, a, t, n, u0 - 0.10, u1 + 0.10, 4.91, 5.09, -0.02, D + 0.10)
    K.bm_box_oriented(st, a, t, n, u0 - cap, u1 + cap, 5.09, 5.38, -0.02, D + cap)
    for (p0, p1) in panels:                        # 0.34 tall, centred in the frieze (size EST)
        K.bm_box_oriented(st, a, t, n, p0, p1, 4.445, 4.785, D - 0.05, D + 0.01)


def portal_door_centres():
    """Door centres midway in each intercolumniation (MEASURED A2: 1.56 doors in 1.66-1.75 m openings)."""
    cu, dia, _ = PORTAL_COL
    inner = PORTAL_W / 2 - PORTAL_PIER                # pier inner face from E_P
    side = (cu + dia / 2 + inner) / 2
    return [E_P - side, E_P, E_P + side], side


# ----------------------------------------------------------------------------------------------------
# Main block
# ----------------------------------------------------------------------------------------------------

def main_block(A):
    W = K.Wing(A, 'Main', MAINW, 0.0, Z['wall_top'])
    eS, eE, eN, eW = 0, 1, 2, 3
    LN, LW = W.edge_len(eN), W.edge_len(eW)

    def wu(u):                                     # west schedule is given from the SW corner northward
        return LW - u

    # --- South: 5 bays on the 3.99 module (MEASURED S01/S06). F1 only at bays 1 and 5 (2 x 2 lights, s02/s06);
    # F2 sits on the belt with no slip sill (MEASURED STACK); portico, doors, columns MEASURED(S01/S06).
    for k, u in enumerate(S_BAYS):
        if k in (0, 4):
            window(W, eS, u, *Z['f1'], S_WIN_W, rows=2, shade=shade_of('S', k, 'f1'))
            jack_arch(W, eS, u, Z['f1'][1], S_WIN_W)
            louver(W, eS, u)
            tablet(W, eS, u, 1.38)
        window(W, eS, u, *Z['f2'], S_WIN_W, shade=shade_of('S', k, 'f2'))
        jack_arch(W, eS, u, Z['f2'][1], S_WIN_W)
        window(W, eS, u, *Z['f3'], S_WIN_W, shade=shade_of('S', k, 'f3'))
    # S doors MEASURED(A3): leaves from the loggia floor (0.18) to 2.58 with diamond-lattice glazing (S01), sign bar
    # 2.58-2.68, diamond-lattice transom to 3.46 without a centre bar (S01); '[gold tilted P] Matthews Hall' in
    # ~0.09 white letters on the centre-door bar (A3 / S01; letter face / font EST). Leaf glass 0.36-2.40 EST.
    zl, zr, zt = S_DOOR_Z
    for u in S_DOORS:
        door(W, eS, u, S_DOOR_W, zl, zt, rail=zr - zl, lattice=(zr, zt - 0.04), leaf_glass=(0.36, 2.40),
             leaf_lattice=True)
    dS = -0.30 + 0.06 + 0.014                      # 0.004 proud of the rail face (door back + 0.01)
    lettering(W, eS, S_C + 0.06, (zl + zr) / 2, dS, 'Matthews Hall', 0.09)
    lettering(W, eS, S_C - 0.37, (zl + zr) / 2, dS, 'P', 0.11, mat='gold', shear=0.35)
    s_portico(W, eS)
    # --- East: 6 + portal + 8 (MEASURED D3.2). N7 = accessible door; one-line sign '[gold tilted P] Matthews
    # Hall' just above the transom bar (MEASURED A2 layout; bar 2.36-2.48 from s10). Sign size MEASURED(S10 crop
    # v_s10_n7, 40.5 px/m from the 1.68 m door): ~0.57 m wide, z ~2.57-2.70, centred on the door and unbroken across
    # the transom centre bar, so the letters stand 0.002 in front of that bar (front face -0.222); font EST.
    dsign = -0.30 + 0.06 + 0.018
    for k, u in enumerate(E_S + E_N):
        if u == E_N[E_DOOR]:
            door(W, eE, u, E_WIN_W, 2.36, 3.79, rail=0.12)
            lettering(W, eE, u + 0.04, 2.63, dsign, 'Matthews Hall', 0.085)
            lettering(W, eE, u - 0.27, 2.63, dsign, 'P', 0.11, mat='gold', shear=0.35)
        else:
            window(W, eE, u, *Z['f1'], E_WIN_W, rows=2, shade=shade_of('E', k, 'f1'))
            jack_arch(W, eE, u, Z['f1'][1], E_WIN_W)
            tablet(W, eE, u, 1.20)
        window(W, eE, u, *Z['f2'], E_WIN_W, shade=shade_of('E', k, 'f2'))
        jack_arch(W, eE, u, Z['f2'][1], E_WIN_W)
        window(W, eE, u, *Z['f3'], E_WIN_W, shade=shade_of('E', k, 'f3'))
    arch_window(W, eE, E_P)
    pdoors, side = portal_door_centres()
    for u in pdoors:                               # MEASURED(A2) 1.56 doors, transom bar 2.85, transom top 3.79
        door(W, eE, u, PORTAL_DOOR_W, 2.81, 3.79)
    hw = PORTAL_W / 2
    cu, dia, cd = PORTAL_COL
    porch(W, eE, E_P - hw, E_P + hw, PORTAL_D,
          piers=[(E_P - hw, E_P - hw + PORTAL_PIER, -0.02, PORTAL_D), (E_P + hw - PORTAL_PIER, E_P + hw, -0.02, PORTAL_D),
                 (E_P - cu - 0.24, E_P - cu + 0.24, -0.02, 0.08), (E_P + cu - 0.24, E_P + cu + 0.24, -0.02, 0.08)],
          cols=[(E_P - cu, cd, dia), (E_P + cu, cd, dia)],
          panels=[(u - 0.30, u + 0.30) for u in pdoors],   # D3.2: 3 small frieze reliefs (size EST)
          cap=PORTAL_CAP)
    # Limestone back wall inside the portal up to the architrave soffit, door gaps cut out, stone reveal linings
    # (EST, as the A3 S portico 'limestone back wall with stone door reveals'; S07 cannot resolve it).
    a, t, n, _ = W.edge(eE)
    st = W.part('stone')
    xa, xb = E_P - hw + PORTAL_PIER, E_P + hw - PORTAL_PIER
    phw = PORTAL_DOOR_W / 2
    for s0, s1 in cut_gaps(xa, xb, [(u - phw, u + phw) for u in pdoors]):
        K.bm_box_oriented(st, a, t, n, s0, s1, 0.0, 3.79, -0.02, 0.02)
    K.bm_box_oriented(st, a, t, n, xa, xb, 3.79, 3.98, -0.02, 0.02)
    for u in pdoors:
        K.bm_box_oriented(st, a, t, n, u - phw, u - phw + 0.008, 0.0, 3.79, -0.24, 0.02)
        K.bm_box_oriented(st, a, t, n, u + phw - 0.008, u + phw, 0.0, 3.79, -0.24, 0.02)
        K.bm_box_oriented(st, a, t, n, u - phw, u + phw, 3.79 - 0.008, 3.79, -0.24, 0.02)
    # --- West: EST mirror of the east bay grid (D3.5); centre door with flush limestone surround (D3.5)
    for k, u in enumerate(E_S + E_N):
        window(W, eW, wu(u), *Z['f1'], E_WIN_W, rows=2, shade=shade_of('W', k, 'f1'))
        jack_arch(W, eW, wu(u), Z['f1'][1], E_WIN_W)
        tablet(W, eW, wu(u), 1.20)                 # s21 shows the W F1 tablets (D3.5); width A3
        window(W, eW, wu(u), *Z['f2'], E_WIN_W, shade=shade_of('W', k, 'f2'))
        jack_arch(W, eW, wu(u), Z['f2'][1], E_WIN_W)
        window(W, eW, wu(u), *Z['f3'], E_WIN_W, shade=shade_of('W', k, 'f3'))
    door(W, eW, wu(E_P), 1.80, 2.81, 3.79, surround=True)
    window(W, eW, wu(E_P), *Z['f2'], E_WIN_W, shade=shade_of('W', 'c', 'f2'))
    jack_arch(W, eW, wu(E_P), Z['f2'][1], E_WIN_W)
    window(W, eW, wu(E_P), *Z['f3'], E_WIN_W, shade=shade_of('W', 'c', 'f3'))
    # --- North returns: one 1.68 window column per floor + F1 tablet (MEASURED A3 / S10 NE; NW EST mirror)
    for k, u in enumerate((N_RET_E / 2, LN - N_RET_W / 2)):
        window(W, eN, u, *Z['f1'], N_RET_WIN, rows=2, shade=shade_of('N', k, 'f1'))
        jack_arch(W, eN, u, Z['f1'][1], N_RET_WIN)
        tablet(W, eN, u, 1.20)                     # A3 '+ soldier tablet'; width EST = E / W
        window(W, eN, u, *Z['f2'], N_RET_WIN, shade=shade_of('N', k, 'f2'))
        jack_arch(W, eN, u, Z['f2'][1], N_RET_WIN)
        window(W, eN, u, *Z['f3'], N_RET_WIN, shade=shade_of('N', k, 'f3'))
    # --- Bands (water table cut at doors, S louvers and inside the S portico; 3F band cut by the arch window)
    gS = ([(u - S_DOOR_W / 2 - 0.02, u + S_DOOR_W / 2 + 0.02) for u in S_DOORS]
          + [(u - 0.48, u + 0.48) for u in (S_BAYS[0], S_BAYS[4])] + [(S_POR[0] + 0.02, S_POR[1] - 0.02)])
    gE = ([(E_N[E_DOOR] - E_WIN_W / 2 - 0.02, E_N[E_DOOR] + E_WIN_W / 2 + 0.02)]     # E portal: cut between the
          + [(E_P - hw + PORTAL_PIER - 0.02, E_P + hw - PORTAL_PIER + 0.02)])      # piers, as the S portico (EST)
    band(W, eS, WT_PROF, gaps=gS)
    band(W, eE, WT_PROF, gaps=gE)
    band(W, eW, WT_PROF, gaps=[(wu(E_P) - 1.16, wu(E_P) + 1.16)])
    ret = [(-0.22, N_RET_E + 0.05), (LN - N_RET_W - 0.05, LN + 0.22)]
    for lo, hi in ret:                             # belt / 3F band / bed mould in the carved 'orn' stone (S01 crops)
        band(W, eN, WT_PROF, lo, hi)
        band(W, eN, BELT_PROF, lo, hi, mat='orn')
    for i in (eS, eE, eW):
        band(W, i, BELT_PROF, mat='orn')
    for i in (eS, eN, eW):
        band(W, i, BAND3_PROF, mat='orn')
    band(W, eE, BAND3_PROF, gaps=[(E_P - ARCH_W / 2 - 0.05, E_P + ARCH_W / 2 + 0.05)], mat='orn')
    for i in range(4):
        band(W, i, BED_PROF, mat='orn')
    # --- Downspouts (centres nudged <= ~0.12 m where a gooseneck would hit an eave console; see eave)
    LS, LE = W.edge_len(eS), W.edge_len(eE)
    for u in S_DSP:
        downspout(W, eS, clear_of_brackets(u, LS))
    for u in E_DSP:
        downspout(W, eE, clear_of_brackets(u, LE))
        downspout(W, eW, clear_of_brackets(wu(u), LW))     # EST mirror (D3.5; the s21 leader claim was retracted)
    n_cut = len(W.cutters)
    wall = W.build('EXACT')
    nf = len(wall.data.polygons)
    if nf < 5 * n_cut:                             # fail loudly if the boolean silently did nothing (>=5 faces/recess)
        raise RuntimeError('main wall boolean failed: %d faces for %d cutters' % (nf, n_cut))
    wall.name = MAIN_NAME
    wall.data.name = MAIN_NAME
    return wall, n_cut


# ----------------------------------------------------------------------------------------------------
# Eave: fascia/gutter, coffered soffit, single console brackets, ochre frieze panels (MEASURED D2.2 / S01)
# ----------------------------------------------------------------------------------------------------
# MEASURED(answer 4(e), research commit 4097d78e; own S01 run count): 26 SINGLE dark consoles on the S face at
# 0.93-0.96 pitch, the first ~0.24 m from each brick corner (S01 2048 copy, rows 377-382: 25 ochre frieze panels
# between console feet, 326-356 ... 1664-1691 px, pitch 55.6-55.8 px = ~0.94 m), ONE large diagonal console per
# hip corner, a near-square coffer (dark square frame + inscribed diamond on ochre) between consoles and an ochre
# frieze panel (~0.57 wide, z ~13.73-13.95, thin dark border) between the console feet. Replaces the D4 reading
# '16 pairs at 1.72' (change_log deviation 8) and the r01 pitch 0.96 / C0 0.25 (25 consoles). Console width 0.22
# (12-14 px on the 3x crop), bar widths, panel relief and the E / W / N layout (same corner offset, even pitch) EST.
BRACKET_W = 0.22
BRACKET_PITCH = 0.93
BRACKET_C0 = 0.24
FRIEZE_PANEL = (13.73, 13.95)
DSP_SHIFTS = []


def bracket_us(L):
    """Console centres on a brick face of length L: first and last BRACKET_C0 from the corners, even pitch."""
    k = max(1, round((L - 2 * BRACKET_C0) / BRACKET_PITCH))
    p = (L - 2 * BRACKET_C0) / k
    return [BRACKET_C0 + j * p for j in range(k + 1)]


def clear_of_brackets(u, L, half=0.175):
    """Leader centre u, nudged (EST) so that its 0.11 m gooseneck misses every console by >= 0.01 m."""
    for c in bracket_us(L):
        if abs(u - c) < half:
            v = c - half if u < c else c + half
            DSP_SHIFTS.append(round(v - u, 3))
            return v
    DSP_SHIFTS.append(0.0)
    return u


def ring_prism(bm, outer, inner, z0, z1):
    k = len(outer)
    ob = [bm.verts.new((x, y, z0)) for x, y in outer]; ot = [bm.verts.new((x, y, z1)) for x, y in outer]
    ib = [bm.verts.new((x, y, z0)) for x, y in inner]; it = [bm.verts.new((x, y, z1)) for x, y in inner]
    for i in range(k):
        j = (i + 1) % k
        bm.faces.new((ob[i], ob[j], ot[j], ot[i]))
        bm.faces.new((ib[j], ib[i], it[i], it[j]))
        bm.faces.new((ot[i], ot[j], it[j], it[i]))
        bm.faces.new((ob[j], ob[i], ib[i], ib[j]))


def eave(A):
    ring_prism(part('Eave', 'coffer'), K.offset_poly(DRIP, -0.12), K.offset_poly(MAINW, -0.05), Z['soffit'], 14.30)
    ring_prism(part('Eave', 'trim'), DRIP, K.offset_poly(DRIP, -0.14), Z['fascia'][0], Z['fascia'][1])
    tr, oc = part('Eave', 'trim'), part('Eave', 'coffer')
    zm0, zm1 = Z['soffit'] - 0.035, Z['soffit']
    dw = INSET - 0.14                              # soffit depth wall face -> fascia
    hb = BRACKET_W / 2
    pz0, pz1 = FRIEZE_PANEL
    n_br = 0
    for i in range(4):
        a, t, n, L = K.edge_frame(MAINW, i)
        K.bm_box_oriented(tr, a, t, n, -INSET, L + INSET, zm0, zm1, 0.0, 0.08)
        K.bm_box_oriented(tr, a, t, n, -INSET + 0.1, L + INSET - 0.1, zm0, zm1, dw - 0.08, dw)
        us = bracket_us(L)
        for u in us:
            bm_side(tr, a, t, n, BRACKET_PROF, u - hb, u + hb)
            K.bm_box_oriented(tr, a, t, n, u - hb + 0.01, u + hb - 0.01, zm0, zm1, 0.0, dw)      # soffit rib
            n_br += 1
        for u0, u1 in zip(us[:-1], us[1:]):
            pa, pb = u0 + hb + 0.085, u1 - hb - 0.085                                          # frieze panel
            K.bm_box_oriented(oc, a, t, n, pa, pb, pz0, pz1, -0.01, 0.014)
            K.bm_box_oriented(tr, a, t, n, pa - 0.025, pb + 0.025, pz0 - 0.025, pz1 + 0.025, -0.01, 0.008)
            c0, c1, d0, d1 = u0 + hb + 0.04, u1 - hb - 0.04, 0.14, dw - 0.12                   # coffer frame
            uc, dc = (c0 + c1) / 2, (d0 + d1) / 2
            for pts in ([(c0, d0), (c1, d0), (c1, d1), (c0, d1)], [(uc, d0), (c1, dc), (uc, d1), (c0, dc)]):
                q = [Vector(a) + Vector(t) * pu + Vector(n) * pd for pu, pd in pts]
                for k in range(4):
                    bm_strip(tr, q[k], q[(k + 1) % 4], 0.035, zm0 - 0.005, zm1)
    for i in range(4):                             # one large diagonal console at each hip corner (S01)
        a0, t0, n0, L0 = K.edge_frame(MAINW, (i - 1) % 4)
        a1, t1, n1, L1 = K.edge_frame(MAINW, i)
        bis = (n0 + n1).normalized()
        tg = Vector((-bis.y, bis.x))
        prof = [(d * 1.38 if d > 0 else d, z) for d, z in BRACKET_PROF]
        bm_side(tr, a1, tg, bis, prof, -0.13, 0.13)
        n_br += 1
    return n_br


# ----------------------------------------------------------------------------------------------------
# Roof: truncated hip, clay barrel tile, hip rolls, membrane deck and equipment (MEASURED D2.2 / D4)
# ----------------------------------------------------------------------------------------------------

def roof(A):
    top = K.hip_roof(A, 'Main', DRIP, z_eave=Z['eave'], pitch_deg=ROOF_PITCH, overhang=0.0, flat_top=ROOF_RUN,
                     mat='tile', top_mat='membrane', fascia=0)
    deck = K.offset_poly(DRIP, -ROOF_RUN)
    rb = part('Roof', 'ridge')
    for k in range(4):                             # hip rolls (D4) along the four hips
        p0 = (*DRIP[k], Z['eave'] + 0.05)
        p1 = (*deck[k], top + 0.05)
        bm_tube(rb, p0, p1, 0.11, segs=10)
    mt = part('Roof', 'metal')
    ring_prism(mt, K.offset_poly(deck, 0.12), K.offset_poly(deck, -0.10), top - 0.02, top + 0.10)
    # skylight / small gable penthouse (D4): X -229.0..-225.5, Y -308.0..-302.5
    K.box(A, 'RoofGable_Walls', [(-229.0, -305.25), (-225.5, -305.25), (-225.5, -302.5), (-229.0, -302.5)],
          top - 0.05, 18.60, 'green')
    K.gable_roof(A, 'RoofGable', [(-229.0, -305.25), (-225.5, -305.25), (-225.5, -302.5), (-229.0, -302.5)],
                 18.60, 26.9, overhang=0.10, mat='green', along=0)
    K.box(A, 'Skylight_Curb', [(-228.9, -308.0), (-225.6, -308.0), (-225.6, -305.25), (-228.9, -305.25)],
          top - 0.05, 18.15, 'metal')
    K.hip_roof(A, 'Skylight', [(-228.9, -308.0), (-225.6, -308.0), (-225.6, -305.25), (-228.9, -305.25)],
               18.15, 10.3, overhang=0.0, flat_top=None, mat='white', top_mat='white', fascia=0)
    K.box(A, 'RoofHatch', [(-228.0, -294.0), (-226.0, -294.0), (-226.0, -292.0), (-228.0, -292.0)],
          top - 0.05, 18.40, 'metal')
    # exhaust hoods: EST positions (about ten dark hoods, D4); one on the east hip near Y -286
    hb = part('Roof', 'hood')
    hoods = [(-231.6, -321.0, 0.8, 0.7), (-223.4, -318.5, 0.7, 0.6), (-231.2, -312.0, 0.9, 0.8),
             (-222.9, -298.0, 0.6, 0.5), (-230.8, -288.5, 0.8, 0.6), (-224.6, -284.5, 0.7, 0.7),
             (-232.6, -299.5, 0.6, 0.5), (-222.6, -309.5, 0.8, 0.7), (-227.2, -324.5, 0.9, 0.6)]
    for (x, y, w, h) in hoods:
        K.bm_box_oriented(hb, (x, y), (1, 0), (0, 1), -w / 2, w / 2, top - 0.02, top + h, -w / 2, w / 2)
        K.bm_box_oriented(hb, (x, y), (1, 0), (0, 1), -w / 2 - 0.12, w / 2 + 0.12, top + h, top + h + 0.10,
                          -w / 2 - 0.12, w / 2 + 0.12)
    xh = -218.6                                    # on the east slope: z of the tile plane at xh
    zh = Z['eave'] + (xh - (-214.36)) * -math.tan(math.radians(ROOF_PITCH))
    K.bm_box_oriented(hb, (xh, -286.0), (1, 0), (0, 1), -0.35, 0.35, zh - 0.30, zh + 0.65, -0.35, 0.35)
    K.bm_box_oriented(hb, (xh, -286.0), (1, 0), (0, 1), -0.45, 0.45, zh + 0.65, zh + 0.75, -0.45, 0.45)
    return top


# Eave reach MEASURED(A3 h): the brick is 1.05 inside FID 235, which is the soffit / fascia line; the flared crown,
# the overhanging clay starter tile and the half-round gutter rim reach 0.26-0.30 beyond it. Modelled as a
# starter-tile flare from 0.10 inside to EAVE_REACH beyond the drip line (~20 deg, 0.05 thick) over a half-round
# gutter (r 0.085, axis 0.10 beyond the drip line, z 14.14). Profile, flare pitch and gutter size EST.
EAVE_REACH = 0.28


def eave_reach(A):
    tanp = math.tan(math.radians(ROOF_PITCH))
    inner, outer = K.offset_poly(DRIP, -0.10), K.offset_poly(DRIP, EAVE_REACH)
    zi, zo, th = Z['eave'] + 0.10 * tanp + 0.01, Z['eave'] - 0.07, 0.05
    bm = bmesh.new()
    it = [bm.verts.new((x, y, zi)) for x, y in inner]
    ot = [bm.verts.new((x, y, zo)) for x, y in outer]
    ib = [bm.verts.new((x, y, zi - th)) for x, y in inner]
    ob = [bm.verts.new((x, y, zo - th)) for x, y in outer]
    k = len(DRIP)
    for i in range(k):
        j = (i + 1) % k
        bm.faces.new((it[i], ot[i], ot[j], it[j]))
        bm.faces.new((ib[j], ob[j], ob[i], ib[i]))
        bm.faces.new((ot[i], ob[i], ob[j], ot[j]))
        bm.faces.new((it[j], ib[j], ib[i], it[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    fl = A.add_mesh('%s_Main_RoofFlare' % A.prefix, bm, [A.mat('tile')])
    K.uv_roof(fl)                                  # same along-eave barrel phase as the main roof (world coords)
    gt = part('Eave', 'trim')
    g = K.offset_poly(DRIP, 0.10)
    for i in range(k):
        j = (i + 1) % k
        p, q = Vector(g[i]), Vector(g[j])
        e = (q - p).normalized() * 0.085           # run past each corner so the hip-corner joints close
        bm_tube(gt, (*(p - e), 14.14), (*(q + e), 14.14), 0.085, segs=12)


# ----------------------------------------------------------------------------------------------------
# North wing, NE projection, junction penthouse (MEASURED D3.3 / D3.4 unless EST)
# ----------------------------------------------------------------------------------------------------
HEADER_PROF = [(-0.02, 9.75), (0.03, 9.75), (0.03, 9.95), (-0.02, 9.95)]
# MEASURED(A3 e) north wing water table 0-1.40 with a bevel 1.24-1.40 (replaces the 0.55 plinth); projection 0.08 EST
WING_WT_PROF = [(-0.02, 0.0), (0.08, 0.0), (0.08, 1.24), (0.0, 1.40), (-0.02, 1.40)]


def blind(Wg, i, u, zb, zt, w, infill):
    """Blind opening recessed 0.10: F1 dark frame + tan infill panel; F2 brick back over a stone sill 6.56-6.68
    (MEASURED A3; sill projection 0.03 EST)."""
    a, t, n, L = Wg.edge(i)
    hw = w / 2
    Wg.cutters.append((a, t, n, [(u - hw, zb), (u + hw, zb), (u + hw, zt), (u - hw, zt)], 0.10))
    if infill:
        K.bm_box_oriented(Wg.part('infill'), a, t, n, u - hw + 0.05, u + hw - 0.05, zb + 0.05, zt - 0.05, -0.10, -0.075)
        dm = Wg.part('door')
        for (u0, u1, z0, z1) in ((u - hw, u - hw + 0.05, zb, zt), (u + hw - 0.05, u + hw, zb, zt),
                                 (u - hw, u + hw, zb, zb + 0.05), (u - hw, u + hw, zt - 0.05, zt)):
            K.bm_box_oriented(dm, a, t, n, u0, u1, z0, z1, -0.10, -0.06)
    else:
        K.bm_box_oriented(Wg.part('stone'), a, t, n, u - hw - 0.04, u + hw + 0.04, 6.56, 6.68, -0.02, 0.03)


def north_wing(A):
    Wg = K.Wing(A, 'NorthWing', WING, 0.0, 10.08)
    # WING edges: 0 east wall S of the projection (S->N), 1 east wall behind the projection, 2 east stub N of it,
    # 3 north end wall (E->W), 4 west wall (N->S), 5 inside the main block.
    yE0 = WING[0][1]
    yW0 = WING[4][1]

    def pair(i, uc, f1):
        for s in (-0.715, 0.715):                  # MEASURED(A3): 0.96 openings, 0.47 central brick pier
            if f1:
                blind(Wg, i, uc + s, 1.40, 3.55, 0.96, True)
            else:
                blind(Wg, i, uc + s, 6.68, 9.00, 0.96, False)
    for y in (-272.4, -266.8):                     # MEASURED(A3) pair centres Y -272.4 / -266.8 / -260.4
        pair(0, y - yE0, True)
        pair(0, y - yE0, False)
        pair(4, yW0 - y, True)                     # EST mirror on the west wall
        pair(4, yW0 - y, False)
    pair(1, -260.4 - WING[1][1], False)            # F2 pair 3 above the NE projection
    pair(4, yW0 + 260.4, False)                    # EST mirror: all three pairs on both west floors (A3)
    pair(4, yW0 + 260.4, True)
    L0 = Wg.edge_len(0)
    band(Wg, 0, WING_WT_PROF, 0.25, L0 + 0.05)
    band(Wg, 0, BELT_PROF, 0.25, L0 + 0.05, mat='orn')     # D3.4: the E belt stops at the NE projection (Y -263.44)
    band(Wg, 2, WING_WT_PROF)
    band(Wg, 3, WING_WT_PROF)
    band(Wg, 3, BELT_PROF, 0.0, mat='orn')                 # D3.4: N end wall belt (LiDAR S18), ends at the NE corner
    band(Wg, 4, WING_WT_PROF)
    band(Wg, 4, BELT_PROF, mat='orn')                      # EST mirror of the E wall on the W wall; carving EST
    for i in range(5):
        band(Wg, i, HEADER_PROF, mat='brick')
    ring_prism(Wg.part('stone'), K.offset_poly(WING, 0.04), K.offset_poly(WING, -0.32), 10.08, 10.28)
    K.bm_prism(Wg.part('epdm'), K.offset_poly(WING, -0.32), 10.05, 10.10)
    n_cut = len(Wg.cutters)
    w = Wg.build('EXACT')
    if len(w.data.polygons) < 5 * n_cut:
        raise RuntimeError('north wing boolean failed: %d faces' % len(w.data.polygons))
    return w


def ne_projection(A):
    Wp = K.Wing(A, 'NEProjection', PROJ, 0.0, 6.28)
    for i in (0, 1, 2):
        band(Wp, i, WING_WT_PROF)                  # A3 3.4: 0-1.40 water table (walls screened by shrubs: EST)
    ring_prism(Wp.part('stone'), K.offset_poly(PROJ, 0.04), K.offset_poly(PROJ, -0.30), 6.28, 6.48)
    K.bm_prism(Wp.part('membrane'), K.offset_poly(PROJ, -0.30), 6.24, 6.30)
    return Wp.build('EXACT')


def penthouse(A):
    """Junction penthouse on the wing roof, MEASURED(A3): X -231.85..-224.25, Y -275.18..-270.22, top 13.25. The south
    edge is carried to -275.35 so that it stays buried in the main block's north wall (y ~ -275.19 at x -228)."""
    rect = [(-231.85, -275.35), (-224.25, -275.35), (-224.25, -270.22), (-231.85, -270.22)]
    K.box(A, 'JunctionPenthouse', rect, 10.06, 13.17, 'seam')
    K.box(A, 'JunctionPenthouse_Cap', K.offset_poly(K.ccw(rect), 0.06), 13.15, 13.25, 'metal')


def west_landing(A):
    """West entrance landing + south-running ramp (D3.5: S15 ortho, landing Y -304.5..-308.0, ramp to -312.0,
    ~1.8 m wide), centred on the EST west door; Z >= 0."""
    a, t, n, L = K.edge_frame(MAINW, 3)
    ud = L - E_P
    cb = part('Site', 'concrete')
    K.bm_box_oriented(cb, a, t, n, ud - 1.75, ud + 1.75, 0.0, 0.15, -0.05, 2.15)
    K.bm_profile_extrude(cb, a, t, n, [(ud + 1.75, 0.0), (ud + 5.75, 0.0), (ud + 5.75, 0.02), (ud + 1.75, 0.15)],
                         -0.05, 1.80, 0)
    mt = part('Site', 'metal')
    for k in range(5):
        u = ud + 1.75 + 1.0 * k
        zs = 0.15 - 0.13 * (u - ud - 1.75) / 4.0
        K.bm_box_oriented(mt, a, t, n, u - 0.025, u + 0.025, zs, zs + 0.95, 1.72, 1.77)
    seg = [(ud + 1.75, 0.15 + 0.95), (ud + 5.75, 0.02 + 0.95)]
    bm_segment_uz(mt, a, t, n, seg[0], seg[1], 0.045, 1.72, 1.77)


def finish_parts(A):
    for (group, key), bm in PARTS.items():
        if not len(bm.verts):
            bm.free()
            continue
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        ob = A.add_mesh('%s_%s_%s' % (A.prefix, group, key.capitalize()), bm, [A.mat(key)])
        K.uv_walls(ob)
    PARTS.clear()


def summary(A, extra):
    objs = [o for o in A.col.all_objects if o.type == 'MESH']
    lo = [1e9] * 3; hi = [-1e9] * 3
    nv = nf = 0
    for o in objs:
        nv += len(o.data.vertices); nf += len(o.data.polygons)
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            for k in range(3):
                lo[k] = min(lo[k], w[k]); hi[k] = max(hi[k], w[k])
    if lo[2] < -1e-4:
        raise RuntimeError('geometry below grade: min z %.4f' % lo[2])
    out = dict(objects=len(objs), verts=nv, faces=nf, bounds_min=[round(x, 3) for x in lo],
               bounds_max=[round(x, 3) for x in hi], root=A.root.name if A.root else None)
    out.update(extra)
    return out


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    path = os.path.abspath(argv[0]) if argv else ASSET
    A = K.Asset(path, BID, keep_regex=None, prefix='MTHW')
    ensure_root(A)
    materials(A)
    wall, n_cut = main_block(A)
    n_br = eave(A)
    top = roof(A)
    eave_reach(A)
    north_wing(A)
    ne_projection(A)
    penthouse(A)
    west_landing(A)
    finish_parts(A)
    s = summary(A, dict(path=path, main_wall=wall.name, main_wall_faces=len(wall.data.polygons), cutters=n_cut,
                        brackets=n_br, dsp_shifts=DSP_SHIFTS, roof_top=round(top, 3)))
    A.save()
    print('MTHW_BUILD_SUMMARY ' + json.dumps(s), flush=True)


if __name__ == '__main__':
    main()
