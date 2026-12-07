"""psychological_sciences (PSYC, Psychological Sciences Building, 703 Third Street): second-pass builder.

Exterior-only mode (AGENT_BRIEF 1.6). Starts from the first-pass asset (base SHA checked below), keeps
the 71 first-pass interior objects (floors, corridor walls, furniture, room labels), rebuilds the exterior,
and fixes interior objects only where they would show outside the new massing (logged in the report).

Evidence (see audit/psychological_sciences/second_pass/reference_index.json and coverage_matrix.md):
  * Footprint: Purdue GIS building ring (FID 239), local metres, used unchanged.
  * Heights: Indiana 3DEP LiDAR 2018 (tile in2018_29951885_12), z0 = 189.80 m:
      west wing deck 4.4 / parapet ~4.95; SW bump parapet ~5.35; main block + stem deck 12.6 /
      coping ~13.0-13.3; 4th floor (animal facility) deck 17.0 / parapet 17.4-17.9, set back;
      NE strip deck ~16.0 / parapet ~16.4; penthouse ~20.0-20.3; vestibules ~3.3-3.5.
  * OEP floor-plan notes: 4 storeys + basement; F1 two wings, F2-F3 one wing, F4 animal facility.
  * Facade vocabulary (department web photos via the Wayback Machine, SLA 1995 page, Clinical 2003 page):
      w004 (2001 'Building2.jpg', north face from the NE at eye level): F1 red-brown brick with tall narrow
        slot windows (~13 even spacings along the face); buff precast upper wall, solid below the lower
        window row; bronze wall lanterns on the precast just above the brick (two, ten slot spacings
        apart); full-height brick NE corner with recessed horizontal bands (its east face seen frontally).
      w001/w022 (1999/2000 psychmap, north face west part from the north): two continuous window rows of
        alternating wide and narrow panes with white mullions; plain brick 4th floor set back above.
      k7_006 (2003 'buildfr.jpg'): the same two-row precast type.  k7_005 (1997 cartoon, from the north):
        brick NE mass with two small windows, two window rows, lanterns on the lower precast.
      s7_001 (1995 QuickTake, from the WSW): main block + stem west elevation brick and essentially
        windowless above the 1-storey west wing.
    Commons 2014 (Mickrine) door photo: dark bronze storefront entrance in red-brown brick (east vestibule).
  * Entrances: OSM entrance nodes (west vestibule W face, east vestibule E face, north main, NE).
Counts, spacings, sill/head heights and rooftop equipment are ESTIMATES scaled from the photos
(see change_log.md and the opening schedule in research/second_pass/buildings/psychological_sciences/).

r02 (review_r01 findings): base + stem roofs merged into one parapet ring (no double parapet at y=-3.25);
stem east wall moved to x=-3.06 over its full length and the east vestibule 0.9 m east with it (LiDAR deck
edge -3.0..-2.75 vs ring -3.8..-3.94; kept inside the 1 m DSM ring tolerance); 4th floor enlarged to the
LiDAR extents (E 28.6, S -7.6 over the stem, W flush with the west brick at -13.02 as in w001/k7_006);
penthouse re-fitted (x -7.75..-2.94, y -1.0..7.6); stem roof shaft + small F4 roof unit (LiDAR stacks);
NW returns precast above F2 (w001); window rows 0.45 m deep with light fins (w004 deep recesses);
projecting lower precast spandrel with a dark shadow joint over the brick (w004); lanterns raised;
reflective glass with slight tint/roughness variation; brick less pink; V1 door lettering on the east
vestibule (estimate); main north door 3 leaves (estimate).

Usage (absolute paths):
  run_blender.py --building psychological_sciences -- --python <this> -- <base.blend> <out.blend> [report.json]
"""
import hashlib
import json
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'scripts' / 'second_pass'))
import sp_kit as K  # noqa: E402

REV = 'r02'
BASE_SHA = 'd7ea1a71cb285196c42962bea253f90332fd42746cf13ab22402852267030909'
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
BASE, OUT = argv[0], argv[1]
REPORT = argv[2] if len(argv) > 2 else None


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for blk in iter(lambda: f.read(1 << 20), b''):
            h.update(blk)
    return h.hexdigest()


base_sha = sha256(BASE)
if base_sha != BASE_SHA:
    raise SystemExit(f'base asset SHA mismatch: {base_sha}')

# ----------------------------------------------------------------------------- levels (m)
F2 = 4.06            # top of the F1 brick / F2 floor line (estimate from w004 + LiDAR deck)
F3 = 8.13
DECK = 12.6          # main block + stem roof deck (LiDAR)
PAR = 0.6            # parapet height above the deck (LiDAR coping 13.0-13.3)
F4_TOP = 17.0        # 4th floor deck (LiDAR)
NE_TOP = 16.0        # NE strip deck (LiDAR)
PH_TOP = 20.0        # penthouse (LiDAR)
WW_TOP = 4.4         # west wing deck (LiDAR)
SW_TOP = 4.8         # SW bump (LiDAR parapet 5.3-5.4)
VEST_TOP = 3.3       # vestibules (LiDAR)
SLOT = dict(zb=1.25, w=0.6, h=2.3, spacing=3.15)   # F1 slot windows (w004 perspective scaling; estimate)
RIB_Z = (6.1, 9.6)                                  # window-row sills (w001 scaled to the LiDAR coping)
RIB_H = 1.55
RIB = dict(wide=1.80, narrow=0.56, mull=0.22)        # pane rhythm (w001: 60 / 18 / 6 px of an 84 px module = 2.8 m)
RIB_DEPTH = 0.45     # r02: deep window recesses with fins (w004); estimate
LAMP_Z = F2 + 0.80   # r02: lantern base height (review_r01: lanterns too low); estimate
X_STEM_E = -3.06     # r02: stem east wall (LiDAR deck edge; ring is -3.80..-3.94)

# ----------------------------------------------------------------------------- footprint (GIS ring)
BASE_POLY = [(-12.958, -3.25), (X_STEM_E, -3.2506), (35.357, -3.324), (35.395, 16.537), (28.1, 16.53),
             (28.1, 19.6), (32.384, 19.6), (32.384, 20.761), (32.391, 24.342), (31.629, 24.344),
             (31.629, 24.039), (-11.376, 24.121), (-11.382, 21.402), (-12.219, 21.404), (-12.22, 20.883),
             (-12.96, 20.885)]
BASE_ROOF = [(-12.958, -3.25), (35.357, -3.324), (35.395, 16.537), (28.1, 16.53), (28.1, 19.6),
             (32.384, 19.6), (32.39, 24.04), (-11.376, 24.121), (-11.382, 21.402), (-12.219, 21.404),
             (-12.22, 20.883), (-12.96, 20.885)]
STEM_POLY = [(-13.144, -24.327), (X_STEM_E, -24.3465), (X_STEM_E, -21.906), (X_STEM_E, -3.2506),
             (-12.958, -3.25), (-12.958, -6.573), (-12.976, -16.098), (-13.139, -21.889)]
# r02: one parapet ring over the main block and the stem (merged roofs)
MAIN_ROOF = [(-13.144, -24.327), (X_STEM_E, -24.3465), (X_STEM_E, -3.2506), (35.357, -3.324), (35.395, 16.537),
             (28.1, 16.53), (28.1, 19.6), (32.384, 19.6), (32.39, 24.04), (-11.376, 24.121), (-11.382, 21.402),
             (-12.219, 21.404), (-12.22, 20.883), (-12.96, 20.885), (-12.958, -6.573), (-12.976, -16.098),
             (-13.139, -21.889)]
WW_POLY = [(-35.346, -3.203), (-31.802, -3.208), (-31.809, -6.665), (-31.047, -6.666), (-31.047, -6.361),
           (-14.024, -6.394), (-14.024, -6.571), (-12.958, -6.573), (-12.96, 20.885), (-35.309, 20.927),
           (-35.346, 0.962)]
WW_ROOF = [(-35.346, -3.203), (-31.802, -3.208), (-31.8, -6.38), (-12.958, -6.4), (-12.96, 20.885),
           (-35.309, 20.927), (-35.346, 0.962)]
SW_POLY = [(-38.858, -3.195), (-35.346, -3.203), (-35.346, 0.962), (-38.85, 0.969)]
VW_POLY = [(-15.829, -21.883), (-13.139, -21.889), (-12.976, -16.098), (-15.818, -16.092)]
VE_POLY = [(X_STEM_E, -16.115), (-0.2, -16.12), (-0.21, -21.912), (X_STEM_E, -21.906)]   # r02: moved with the stem wall
NE_POLY = [(28.1, 16.53), (35.395, 16.537), (38.85, 16.53), (38.858, 20.749), (32.384, 20.761),
           (32.384, 19.6), (28.1, 19.6)]
# 4th floor (r02: LiDAR extents; west/north-west faces just outside the main coping so it is buried, w001)
F4_POLY = [(-13.02, -7.6), (-3.0, -7.6), (-3.0, 0.4), (28.6, 0.4), (28.6, 19.95), (5.5, 19.95), (5.5, 19.3),
           (-3.0, 19.3), (-3.0, 20.94), (-13.02, 20.94)]
PH_POLY = [(-7.75, -1.0), (-2.94, -1.0), (-2.94, 7.6), (-7.75, 7.6)]   # r02: LiDAR rows -1..7, x -8..-3

report = {'revision': REV, 'base_sha256': base_sha, 'builder': 'modular/buildings/build_psychological_sciences_second_pass.py'}

# ----------------------------------------------------------------------------- open + keep interior
KEEP = r'(_S\d$)|(^Schematic_Room_Label_S\d_)'
A = K.Asset(BASE, 'psychological_sciences', keep_regex=KEEP, prefix='PSYC')
kept = [o for o in A.col.all_objects if not o.name.startswith('AssetRoot')]
kc = {}
for o in kept:
    kc[o.type] = kc.get(o.type, 0) + 1
report['kept_interior_objects'] = kc
for sc in bpy.data.scenes:
    sc.render.filepath = '//'
report['render_filepath_reset'] = '//'

root = bpy.data.objects.new('AssetRoot', None)
root.empty_display_type = 'PLAIN_AXES'
A.col.objects.link(root)
A.root = root
for o in kept:
    mw = o.matrix_world.copy()
    o.parent = root
    o.matrix_world = mw

# ----------------------------------------------------------------------------- materials


def mat_panel(name, rgb, pw=3.0, ph=2.03, joint=0.011, var=0.035, rough=0.8):
    """Buff precast panels: stack-bond joints on metric wall UVs."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes.get('Principled BSDF')
    p.inputs['Roughness'].default_value = rough
    tc = nt.nodes.new('ShaderNodeTexCoord')
    bt = nt.nodes.new('ShaderNodeTexBrick')
    bt.offset = 0.0
    bt.squash = 1.0
    bt.inputs['Scale'].default_value = 1.0
    bt.inputs['Brick Width'].default_value = pw
    bt.inputs['Row Height'].default_value = ph
    bt.inputs['Mortar Size'].default_value = joint
    bt.inputs['Color1'].default_value = (*[min(1.0, c * (1 + var)) for c in rgb], 1)
    bt.inputs['Color2'].default_value = (*[c * (1 - var) for c in rgb], 1)
    bt.inputs['Mortar'].default_value = (*[c * 0.62 for c in rgb], 1)
    nt.links.new(tc.outputs['UV'], bt.inputs['Vector'])
    nt.links.new(bt.outputs['Color'], p.inputs['Base Color'])
    m.diffuse_color = (*rgb, 1)
    return m


# colours: medians sampled from w004 / w001 (sRGB -> linear), normalised to plausible albedo
BRICK = (0.20, 0.075, 0.055)       # red-brown (w004 F1 + NE corner, Commons door photos); r02 less pink
MORTAR = (0.40, 0.36, 0.31)        # light mortar
PRECAST = (0.50, 0.37, 0.26)       # warm buff precast (w001 spandrel 1:0.73:0.53, w004 1:0.73:0.48)
MULLION = (0.62, 0.60, 0.55)       # white/light window mullions (w001)
M = K.standard_materials(A, brick=BRICK, stone=PRECAST, frame=(0.04, 0.03, 0.022), glass=(0.03, 0.035, 0.04),
                         membrane=(0.40, 0.40, 0.39))
bt = [n for n in M['brick'].node_tree.nodes if n.bl_idname == 'ShaderNodeTexBrick'][0]
bt.inputs['Brick Width'].default_value = 0.203     # modular brick
bt.inputs['Row Height'].default_value = 0.0677
bt.inputs['Mortar'].default_value = (*MORTAR, 1)
A.mats['stone'] = mat_panel('PSYC_SP_Precast', PRECAST)
A.mats['mullion'] = K.mat_plain('PSYC_SP_Mullion', MULLION, 0.45)
A.mats['reveal'] = K.mat_plain('PSYC_SP_BrickReveal', (0.07, 0.025, 0.018), 0.9)
A.mats['bronze'] = K.mat_plain('PSYC_SP_Bronze', (0.07, 0.05, 0.032), 0.4, 0.6)
A.mats['lamp'] = K.mat_plain('PSYC_SP_LampGlass', (0.78, 0.74, 0.62), 0.35)
A.mats['equip'] = K.mat_plain('PSYC_SP_RoofEquipment', (0.36, 0.37, 0.38), 0.5, 0.3)
A.mats['joint'] = K.mat_plain('PSYC_SP_ShadowJoint', (0.022, 0.018, 0.015), 0.9)
A.mats['vinyl'] = K.mat_plain('PSYC_SP_SignWhite', (0.85, 0.85, 0.83), 0.5)
A.mats['gold'] = K.mat_plain('PSYC_SP_SignGold', (0.62, 0.42, 0.16), 0.45)


def mat_glass_var(name, rgb, rough=(0.03, 0.10)):
    """r02: reflective dark blue-grey glass; tint and roughness vary slowly across a facade (Object noise)."""
    m = K.mat_glass(name, rgb, rough[0])
    nt = m.node_tree
    p = nt.nodes.get('Principled BSDF')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 0.35
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = 0.38
    cr.color_ramp.elements[1].position = 0.62
    cr.color_ramp.elements[0].color = (*rgb, 1)
    cr.color_ramp.elements[1].color = (*[c * 1.7 for c in rgb], 1)
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['To Min'].default_value = rough[0]
    mr.inputs['To Max'].default_value = rough[1]
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    nt.links.new(nz.outputs['Fac'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], p.inputs['Base Color'])
    nt.links.new(nz.outputs['Fac'], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], p.inputs['Roughness'])
    return m


A.mats['glass'] = mat_glass_var('PSYC_SP_Glass', (0.040, 0.050, 0.062))

# ----------------------------------------------------------------------------- helpers


def eidx(W, p, q):
    best, bd = None, 1e9
    n = len(W.P)
    for i in range(n):
        a, b = Vector(W.P[i]), Vector(W.P[(i + 1) % n])
        d = min((a - Vector(p)).length + (b - Vector(q)).length, (a - Vector(q)).length + (b - Vector(p)).length)
        if d < bd:
            bd, best = d, i
    assert bd < 0.05, (W.name, p, q, bd)
    return best


def u_at(W, i, x, y):
    a, t, n, L = W.edge(i)
    return (Vector((x, y)) - a).dot(t)


COUNTS = {}


def note(key, k):
    COUNTS[key] = COUNTS.get(key, 0) + k


def slots(W, p, q, key, spacing=SLOT['spacing'], margin=1.2, skip=()):
    """F1 slot windows evenly spaced on the edge p-q; skip: (x, y, half-width) keep-clear zones."""
    i = eidx(W, p, q)
    a, t, n, L = W.edge(i)
    span = L - 2 * margin
    if span < SLOT['w']:
        return []
    k = max(1, int(round(span / spacing)) + 1)
    pos = [margin + span * j / (k - 1) for j in range(k)] if k > 1 else [L / 2]
    zones = [(u_at(W, i, x, y) - hw, u_at(W, i, x, y) + hw) for x, y, hw in skip]
    pos = [u for u in pos if not any(lo <= u <= hi for lo, hi in zones)]
    for u in pos:
        W.opening(i, u, SLOT['zb'], SLOT['w'], SLOT['h'], depth=0.2, sill=False, frame_w=0.04)
    note(key, len(pos))
    return [(a + t * u) for u in pos]


def ribbon(W, p, q, key, m0=0.35, m1=0.35, floors=RIB_Z):
    """Continuous window rows (w001): wide pane, then (mullion, narrow, mullion, wide) repeated, light frames."""
    i = eidx(W, p, q)
    a, t, n, L = W.edge(i)
    wd, nr, mu = RIB['wide'], RIB['narrow'], RIB['mull']
    mod = wd + nr + 2 * mu
    span = L - m0 - m1
    if span < wd:
        return
    k = int((span - wd) // mod)
    length = wd + k * mod
    u0 = m0 + (span - length) / 2
    fr = W.part('mullion')
    gd = -0.22 + 0.03
    panes = 0
    for zb in floors:
        W.opening(i, u0 + length / 2, zb, length, RIB_H, depth=0.22, sill=False, frame_w=0.08,
                  frame_mat='mullion')
        u = u0 + wd
        for _ in range(k):
            for c in (u + mu / 2, u + mu + nr + mu / 2):
                K.bm_box_oriented(fr, a, t, n, c - mu / 2, c + mu / 2, zb, zb + RIB_H, gd - 0.005, gd + 0.07)
            u += mod
        panes += 2 * k + 1
    note(key, panes)


def brick_face(W, p, q, z0, z1, u0=None, u1=None, bands=True, key='brick_faces'):
    """Brick cladding over a precast-wing face (west elevation, NE corner), optional recessed bands."""
    i = eidx(W, p, q)
    a, t, n, L = W.edge(i)
    lo = 0.0 if u0 is None else u0
    hi = L if u1 is None else u1
    W.panel(i, lo, hi, z0, z1, proj=0.03, mat='brick')
    if bands:
        rv = W.part('reveal')
        z = 1.35
        while z < z1 - 0.2:
            if z > z0:
                K.bm_box_oriented(rv, a, t, n, lo, hi, z, z + 0.05, 0.03, 0.036)
            z += 1.354
    note(key, 1)


LAMP_BRONZE = bmesh.new()
LAMP_GLASS = bmesh.new()


def lantern(W, p, q, x, y, z):
    """Bronze wall lantern (w004): wall plate + bracket at the base, tall pale-glass body, cap; base at z."""
    i = eidx(W, p, q)
    a, t, n, L = W.edge(i)
    u = u_at(W, i, x, y)
    K.bm_box_oriented(LAMP_BRONZE, a, t, n, u - 0.07, u + 0.07, z - 0.12, z + 0.16, -0.02, 0.04)   # wall plate
    K.bm_box_oriented(LAMP_BRONZE, a, t, n, u - 0.03, u + 0.03, z - 0.02, z + 0.04, 0.0, 0.30)    # bracket arm
    K.bm_box_oriented(LAMP_BRONZE, a, t, n, u - 0.10, u + 0.10, z + 0.04, z + 0.10, 0.17, 0.43)   # base
    K.bm_box_oriented(LAMP_GLASS, a, t, n, u - 0.09, u + 0.09, z + 0.10, z + 0.60, 0.19, 0.41)    # glass body
    K.bm_box_oriented(LAMP_BRONZE, a, t, n, u - 0.12, u + 0.12, z + 0.60, z + 0.68, 0.16, 0.44)   # cap
    note('wall_lanterns', 1)


# ----------------------------------------------------------------------------- main block (F1 brick, F2-F3 precast)
N_FACE = ((31.629, 24.039), (-11.376, 24.121))
S_FACE = ((-3.913, -3.249), (35.357, -3.324))
E_FACE = ((35.357, -3.324), (35.395, 16.537))
W_FACE = ((-12.96, 20.885), (-12.958, -3.25))
NW_RETURNS = (((-11.376, 24.121), (-11.382, 21.402)), ((-11.382, 21.402), (-12.219, 21.404)),
              ((-12.219, 21.404), (-12.22, 20.883)), ((-12.22, 20.883), (-12.96, 20.885)))
NE_CORNER_E = ((32.384, 20.761), (32.391, 24.342))
MAIN_DOOR_X = -8.0          # OSM north main entrance
B1 = K.Wing(A, 'Base_F1', BASE_POLY, 0.0, F2, 'brick')
B2 = K.Wing(A, 'Base_Upper', BASE_POLY, F2, DECK, 'stone')
north_slots = slots(B1, *N_FACE, 'slots_north', skip=[(MAIN_DOOR_X, 24.08, 2.7)])
slots(B1, *S_FACE, 'slots_south')
slots(B1, *E_FACE, 'slots_east')
iN = eidx(B1, *N_FACE)
B1.opening(iN, u_at(B1, iN, MAIN_DOOR_X, 24.08), 0.0, 3.6, 3.0, depth=0.5, door=True, mull=(4, 1),
           transom=2.35, frame_w=0.07, surround={'mat': 'stone', 'w': 0.25, 'proj': 0.06})
iE = eidx(B1, *NE_CORNER_E)
B1.opening(iE, 0.9, 0.0, 1.5, 2.55, depth=0.3, door=True, mull=(2, 1), transom=2.1, frame_w=0.06)
note('entrances', 2)
# recessed bands on the brick NE corner, F1 part (w004 left foreground); split around the NE door
rvb = B1.part('reveal')
aE, tE, nE, LE = B1.edge(iE)
for z, spans in ((1.35, ((0.0, 0.08), (1.72, 1.84))), (2.704, ((0.0, 1.84),))):
    for lo, hi in spans:
        K.bm_box_oriented(rvb, aE, tE, nE, lo, hi, z, z + 0.05, 0.0, 0.006)
for f, key in ((N_FACE, 'ribbon_north'), (S_FACE, 'ribbon_south'), (E_FACE, 'ribbon_east')):
    ribbon(B2, *f, key)
B2.band(F2 - 0.06, 0.26, proj=0.12, mat='stone', edges=[eidx(B2, *f) for f in (N_FACE, S_FACE, E_FACE)])
# west elevation and NW returns: brick, windowless above the west wing (s7_001)
brick_face(B2, *W_FACE, WW_TOP, DECK + PAR, bands=False)
for f in NW_RETURNS:
    brick_face(B2, *f, F2 - 0.02, DECK + PAR, bands=False)
# NE corner east face: full-height brick with recessed bands (w004); the pier below covers u > 1.84
brick_face(B2, *NE_CORNER_E, F2 - 0.02, DECK + PAR, u0=0.0, u1=1.84, bands=True)
for j in (1, 11):           # two lanterns, ten slot spacings apart, above slots 1 and 11 (w004)
    if j < len(north_slots):
        lantern(B2, *N_FACE, north_slots[j].x, north_slots[j].y, F2 + 0.42)
B1.build()
B2.build()
K.flat_roof(A, 'Base', BASE_ROOF, DECK, parapet=PAR, coping=0.08, wall_mat='stone', coping_mat='stone', thick=0.3)

# NE brick corner pier with recessed bands (w004), full height to the coping
pier = bmesh.new()
K.bm_prism(pier, [(31.609, 22.6), (32.411, 22.6), (32.411, 24.364), (31.609, 24.364)], 0.0, DECK + PAR + 0.12)
A.add_mesh('PSYC_NE_CornerPier', pier, [A.mat('brick')])
rv = bmesh.new()
z = 1.35
while z < DECK + 0.5:
    K.bm_prism(rv, [(31.603, 22.6), (32.417, 22.6), (32.417, 24.37), (31.603, 24.37)], z, z + 0.05)
    z += 1.354
A.add_mesh('PSYC_NE_CornerPier_Reveals', rv, [A.mat('reveal')])
K.uv_walls(bpy.data.objects['PSYC_NE_CornerPier'])

# ----------------------------------------------------------------------------- stem (3 storeys, link to Peirce)
ST_E1 = ((-3.938, -16.115), (-3.876, -6.319))
ST_E2 = ((-3.876, -6.319), (-3.913, -3.249))
ST_EV = ((-3.796, -21.906), (-3.938, -16.115))
ST_ES = ((-3.801, -24.345), (-3.796, -21.906))
ST_W0 = ((-12.958, -3.25), (-12.958, -6.573))
ST_W1 = ((-12.958, -6.573), (-12.976, -16.098))
ST_WV = ((-12.976, -16.098), (-13.139, -21.889))
ST_WS = ((-13.139, -21.889), (-13.144, -24.327))
S1 = K.Wing(A, 'Stem_F1', STEM_POLY, 0.0, F2, 'brick')
S2 = K.Wing(A, 'Stem_Upper', STEM_POLY, F2, DECK, 'stone')
slots(S1, *ST_E1, 'slots_stem_east')
slots(S1, *ST_E2, 'slots_stem_east', margin=1.0)
slots(S1, *ST_W1, 'slots_stem_west')
ribbon(S2, *ST_E1, 'ribbon_stem_east', m1=0.0)
ribbon(S2, *ST_E2, 'ribbon_stem_east', m0=0.0)
ribbon(S2, *ST_EV, 'ribbon_stem_east')
S2.band(F2 - 0.06, 0.26, proj=0.12, mat='stone', edges=[eidx(S2, *f) for f in (ST_E1, ST_E2, ST_EV, ST_ES)])
brick_face(S2, *ST_W0, WW_TOP, DECK + PAR, bands=False)        # west elevation brick (s7_001; lower confidence)
for f in (ST_W1, ST_WV, ST_WS):
    brick_face(S2, *f, F2 - 0.02, DECK + PAR, bands=False)
S1.build()
S2.build()
K.flat_roof(A, 'Stem', STEM_POLY, DECK, parapet=PAR, coping=0.08, wall_mat='stone', coping_mat='stone', thick=0.3)

# ----------------------------------------------------------------------------- NE strip (brick stair / mechanical mass, 16 m)
NE_N = ((32.384, 20.761), (38.858, 20.749))
NE_E = ((38.858, 20.749), (38.85, 16.53))
NE_S = ((38.85, 16.53), (35.395, 16.537))
N1 = K.Wing(A, 'NE_Strip', NE_POLY, 0.0, NE_TOP, 'brick')
slots(N1, *NE_N, 'slots_ne', margin=1.0)
slots(N1, *NE_E, 'slots_ne', margin=1.0)
slots(N1, *NE_S, 'slots_ne', margin=1.0)
iNN = eidx(N1, *NE_N)
for zb in (F2 + 1.7, F3 + 1.7):          # two small stair windows (k7_005 cartoon; estimate)
    N1.opening(iNN, N1.edge_len(iNN) / 2, zb, 0.9, 1.5, depth=0.2, sill=True, sill_mat='stone', frame_w=0.05)
note('ne_small_windows', 2)
N1.build()
K.flat_roof(A, 'NE', NE_POLY, NE_TOP, parapet=0.35, coping=0.08, wall_mat='brick', coping_mat='stone', thick=0.3)

# ----------------------------------------------------------------------------- 4th floor + penthouse (brick, windowless)
W4 = K.Wing(A, 'F4', F4_POLY, DECK, F4_TOP, 'brick')
W4.build()
K.flat_roof(A, 'F4', F4_POLY, F4_TOP, parapet=0.5, coping=0.08, wall_mat='brick', coping_mat='stone', thick=0.3)
WP = K.Wing(A, 'Penthouse', PH_POLY, F4_TOP, PH_TOP, 'brick')
WP.build()
K.flat_roof(A, 'Penthouse', PH_POLY, PH_TOP, parapet=0.25, coping=0.06, wall_mat='brick', coping_mat='stone', thick=0.25)

# ----------------------------------------------------------------------------- west wing + SW bump (1 storey)
WW_W = ((-35.309, 20.927), (-35.346, 0.962))
WW_N = ((-12.96, 20.885), (-35.309, 20.927))
WW_S = ((-14.024, -6.394), (-31.047, -6.361))
WW_S2 = ((-31.802, -3.208), (-35.346, -3.203))
WW = K.Wing(A, 'WestWing', WW_POLY, 0.0, WW_TOP, 'brick')
slots(WW, *WW_W, 'slots_westwing')
slots(WW, *WW_N, 'slots_westwing')
slots(WW, *WW_S, 'slots_westwing')
slots(WW, *WW_S2, 'slots_westwing', margin=1.0)
ww_edges = [i for i in range(len(WW.P)) if WW.edge_len(i) > 0.1 and
            i != eidx(WW, (-12.958, -6.573), (-12.96, 20.885)) and i != eidx(WW, (-35.346, 0.962), (-35.346, -3.203))]
WW.band(WW_TOP - 0.7, 0.7, proj=0.06, mat='stone', edges=ww_edges)       # light precast fascia (s7_001, w031)
WW.build()
K.flat_roof(A, 'WestWing', WW_ROOF, WW_TOP, parapet=0.47, coping=0.08, wall_mat='stone', coping_mat='stone', thick=0.3)
SB = K.Wing(A, 'SWBump', SW_POLY, 0.0, SW_TOP, 'brick')
SB_EDGES = (((-38.858, -3.195), (-38.85, 0.969)), ((-35.346, -3.203), (-38.858, -3.195)),
            ((-38.85, 0.969), (-35.346, 0.962)))
for f in SB_EDGES:
    slots(SB, *f, 'slots_swbump', margin=1.0)
SB.band(SW_TOP - 0.7, 0.7, proj=0.06, mat='stone', edges=[eidx(SB, *f) for f in SB_EDGES])
SB.build()
K.flat_roof(A, 'SWBump', SW_POLY, SW_TOP, parapet=0.47, coping=0.08, wall_mat='stone', coping_mat='stone', thick=0.3)

# ----------------------------------------------------------------------------- entrance vestibules (OSM entrances)
for nm, poly, face, door_xy, other in (
        ('VestW', VW_POLY, ((-15.818, -16.092), (-15.829, -21.883)), (-15.82, -18.2),
         (((-15.829, -21.883), (-13.139, -21.889)), ((-12.976, -16.098), (-15.818, -16.092)))),
        ('VestE', VE_POLY, ((-1.095, -16.12), (-1.106, -21.912)), (-1.10, -18.0),
         (((-3.938, -16.115), (-1.095, -16.12)), ((-1.106, -21.912), (-3.796, -21.906))))):
    V = K.Wing(A, nm, poly, 0.0, VEST_TOP, 'brick')
    i = eidx(V, *face)
    V.opening(i, u_at(V, i, *door_xy), 0.0, 3.0, 2.75, depth=0.15, door=True, mull=(3, 1), transom=2.2, frame_w=0.06)
    note('entrances', 1)
    V.band(VEST_TOP - 0.35, 0.35, proj=0.05, mat='stone', edges=[i] + [eidx(V, *f) for f in other])
    V.build()
    K.flat_roof(A, nm, poly, VEST_TOP, parapet=0.15, coping=0.05, wall_mat='stone', coping_mat='stone', thick=0.25)

if len(LAMP_BRONZE.verts):
    A.add_mesh('PSYC_WallLanterns_Bronze', LAMP_BRONZE, [A.mat('bronze')])
    A.add_mesh('PSYC_WallLanterns_Glass', LAMP_GLASS, [A.mat('lamp')])

# ----------------------------------------------------------------------------- rooftop equipment (LiDAR, approximate)
K.box(A, 'Roof_StemExhaustUnit', [(-9.6, -9.2), (-7.6, -9.2), (-7.6, -7.2), (-9.6, -7.2)], DECK, 16.2, 'equip')
K.box(A, 'Roof_StemAHU', [(-11.6, -11.6), (-6.2, -11.6), (-6.2, -9.4), (-11.6, -9.4)], DECK, 14.0, 'equip')
K.box(A, 'Roof_F4Unit', [(-7.5, 14.5), (-3.0, 14.5), (-3.0, 17.5), (-7.5, 17.5)], F4_TOP, 18.4, 'equip')
K.box(A, 'Roof_NorthDuct', [(6.0, 21.6), (9.0, 21.6), (9.0, 22.4), (6.0, 22.4)], DECK, 13.3, 'equip')
for k, (x, y) in enumerate(((13.5, 22.4), (15.2, 22.4))):
    K.box(A, f'Roof_ExhaustFan_{k}', [(x - 0.5, y - 0.5), (x + 0.5, y - 0.5), (x + 0.5, y + 0.5), (x - 0.5, y + 0.5)],
          DECK, 13.6, 'equip')

# ----------------------------------------------------------------------------- interior fix (exterior-defect pass)
VOLS = [('Base', BASE_ROOF, 0.0, DECK), ('Stem', STEM_POLY, 0.0, DECK), ('NE', NE_POLY, 0.0, NE_TOP),
        ('WestWing', WW_ROOF, 0.0, WW_TOP), ('SWBump', SW_POLY, 0.0, SW_TOP), ('VestW', VW_POLY, 0.0, VEST_TOP),
        ('VestE', VE_POLY, 0.0, VEST_TOP), ('F4', F4_POLY, DECK, F4_TOP), ('Penthouse', PH_POLY, F4_TOP, PH_TOP)]
VOL_IN = [(nm, K.offset_poly(K.ccw(P), -0.25), z0, z1) for nm, P, z0, z1 in VOLS]
VOL_FLOOR = [(nm, K.offset_poly(K.ccw(P), -0.3), z0, z1) for nm, P, z0, z1 in VOLS]


def pip(x, y, P):
    inside = False
    j = len(P) - 1
    for i in range(len(P)):
        xi, yi = P[i]
        xj, yj = P[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def inside_any(co):
    for nm, P, z0, z1 in VOL_IN:
        if z0 - 0.02 <= co.z <= z1 - 0.1 and pip(co.x, co.y, P):
            return True
    return False


fix = {'floors': {}, 'meshes': {}, 'fonts_hidden': [], 'hidden_objects': []}
for o in kept:
    if o.type == 'MESH' and o.name.startswith('PSYC_Interior_Floor_S') and len(o.data.vertices):
        mw = o.matrix_world
        zf = sum((mw @ v.co).z for v in o.data.vertices) / len(o.data.vertices)
        inv = mw.inverted()
        bm = bmesh.new()
        used = []
        for nm, P, z0, z1 in VOL_FLOOR:
            if z0 - 0.15 <= zf <= z1 - 0.3:
                bm.faces.new([bm.verts.new(inv @ Vector((x, y, zf))) for x, y in P])
                used.append(nm)
        bm.to_mesh(o.data)
        bm.free()
        fix['floors'][o.name] = {'z': round(zf, 3), 'rebuilt_in': used}
for o in kept:
    if o.type != 'MESH' or o.name.startswith('PSYC_Interior_Floor_S'):
        continue
    mw = o.matrix_world
    bm = bmesh.new()
    bm.from_mesh(o.data)
    seen = set()
    comps = []
    for v in bm.verts:
        if v.index in seen:
            continue
        seen.add(v.index)
        stack, comp = [v], []
        while stack:
            x = stack.pop()
            comp.append(x)
            for e in x.link_edges:
                w = e.other_vert(x)
                if w.index not in seen:
                    seen.add(w.index)
                    stack.append(w)
        comps.append(comp)
    bad = [c for c in comps if not all(inside_any(mw @ v.co) for v in c)]
    rec = {'parts': len(comps), 'parts_removed_outside_massing': len(bad)}
    if comps and len(bad) == len(comps):
        o.hide_render = True
        o.hide_viewport = True
        o['psyc_hidden_reason'] = 'r01: every part lies outside the second-pass massing (would show outside)'
        rec['hidden'] = True
        fix['hidden_objects'].append(o.name)
    elif bad:
        bmesh.ops.delete(bm, geom=[v for c in bad for v in c], context='VERTS')
        bm.to_mesh(o.data)
    bm.free()
    fix['meshes'][o.name] = rec
for o in kept:
    if o.type == 'FONT':
        corners = [o.matrix_world @ Vector(c) for c in o.bound_box]
        if not all(inside_any(c) for c in corners):
            o.hide_render = True
            o.hide_viewport = True
            o['psyc_hidden_reason'] = 'r01: label lies outside the second-pass massing'
            fix['fonts_hidden'].append(o.name)
report['interior_fix'] = fix
report['facade_counts'] = COUNTS

# ----------------------------------------------------------------------------- save
A.path = OUT
A.save()
objs = list(A.col.all_objects)
tc = {}
for o in objs:
    tc[o.type] = tc.get(o.type, 0) + 1
report['objects_total'] = len(objs)
report['objects_by_type'] = tc
report['out'] = OUT
if REPORT:
    Path(REPORT).parent.mkdir(parents=True, exist_ok=True)
    Path(REPORT).write_text(json.dumps(report, indent=1), encoding='utf-8')
print('PSYC_BUILD_OK', REV, json.dumps({'objects': len(objs), 'types': tc, 'counts': COUNTS,
                                        'hidden': len(fix['hidden_objects']), 'fonts_hidden': len(fix['fonts_hidden'])}))
