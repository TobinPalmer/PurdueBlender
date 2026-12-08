# Hicks Library (hicks_library) second-pass builder, exterior-only mode.
# Usage: blender -b <base .blend sha 3fc4a157...> --python build_hicks_library_second_pass.py -- OUT.blend LOG.json [overrides.json]
# Geometry is authored in the lidar "box" frame (faces axis-aligned) and mapped to asset-local by rot3 (+0.38 deg).
import bpy, sys, os, json, math, hashlib, traceback
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_hicks_library_sp_geo_r03 as G
import build_hicks_library_sp_mats_r03 as MT

ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT, LOGP = ARGV[0], ARGV[1]
OVR = json.load(open(ARGV[2])) if len(ARGV) > 2 else {}
BASE_SHA = '3fc4a157b3ee6ce863edcb74155c1463706f75e7b7fb9170e2849b25cde48cf0'
LOG = {'builder': 'build_hicks_library_second_pass.py', 'revision': OVR.get('revision', 'r03'), 'overrides': OVR,
       'deleted': [], 'missing': [], 'collections_removed': [], 'collections_kept': [], 'created': [],
       'cameras': [], 'clamps': {}, 'notes': []}

# r02 (review F8/F9/F11 + hi-res PHYS23 colour stats): darker, more variegated purple-brown wall brick; buff to
# orange-brown variegated berm pavers with dark joints; light grey sheet-metal coping (research A5: WILCOX15_NE sunlit
# edge RGB 231,235,245; research commit 8d242eb1)
P = dict(brick_c1=(0.156, 0.065, 0.051), brick_c2=(0.102, 0.043, 0.037), brick_mortar=(0.16, 0.135, 0.115),
         brick_vary=(0.74, 1.2), coping=(0.60, 0.61, 0.64),
         paver_c0=(0.66, 0.42, 0.28), paver_c1=(0.60, 0.30, 0.17), paver_mortar=(0.11, 0.09, 0.07),
         conc_c1=(0.43, 0.40, 0.35), conc_c2=(0.40, 0.37, 0.33), conc_joint=(0.22, 0.21, 0.19),
         lawn_c0=(0.047, 0.060, 0.0025), lawn_c1=(0.10, 0.12, 0.004), soil=(0.12, 0.08, 0.05),
         membrane=(0.61, 0.61, 0.58), bronze=(0.03, 0.021, 0.015), fascia=(0.06, 0.05, 0.04),
         soffit=(0.52, 0.44, 0.31), limestone=(0.58, 0.51, 0.40), plaster=(0.55, 0.53, 0.50),
         floor=(0.25, 0.25, 0.25), core=(0.45, 0.43, 0.40), panel_strength=1.5)
for k, v in OVR.get('P', {}).items():
    P[k] = tuple(v) if isinstance(v, list) else v

D = dict(E=13.13, W=-13.08, S=-7.55, N=6.35, T=0.35, ZW=4.75, ZB=1.75, ZS=2.50,
         NX=(-8.567, 8.503), SX=(-3.72, 3.376), EY=(-2.42, 4.755), WY=(-2.405, 4.675),
         # r02 (review F7): N-face full-depth brick piers, 7 bricks (1.42 m) wide at x -4.48..-3.06 and +2.99..+4.41
         # (research A4: WILCOX15_NE, EA205_N): centres, width
         PIERS=(3.70, -3.77), PIER=1.42,
         # r02 (review F4): glazing set-back per face. E from the hi-res PHYS23 jamb and storefront-plane profiles
         # (0.65-0.69 to the frame face + 0.075 half frame). W, S, N from research A2-A4 (EA151_W, LIB17_WEST,
         # EA150_S_AERIAL, EA198_SE, EA205_N): W ~0.75, S 0.75-0.85, N 0.73-0.80. r01 used 1.15 on N from LiDAR
         # returns >= 1.12; these are taken to be returns from behind the glass line.
         DRF=dict(E=0.75, W=0.75, N=0.77, S=0.80),
         # r02: hi-res PHYS23 E recess head: dark fascia band 2.40-2.62 at the face, light soffit ~2.50 at the storefront
         FB=2.40, FZ=2.62,
         # r02: slot windows. Opening from the berm crest (ZB) to SLOT_HEAD; the berm slope continues into the opening
         # as a sloped paver sill (rise/run SILL_SLOPE) up to the deep-set glass at depth SLOT_NG. W y -5.81..-3.03,
         # S x -11.19..-5.84 and +5.56..+11.11 from research A2/A3 (homography on EA150_S_AERIAL, EA151_W, LIB17_WEST);
         # E from the hi-res PHYS23 (estimate +-0.1). No slots on the N face or over the NW berm (research A3/A4).
         SLOTS=dict(E=[(-6.02, -3.56)], W=[(-5.81, -3.03)], S=[(-11.19, -5.84), (5.56, 11.11)]),
         # r02: slot head 2.48 under a 0.20 soldier course (hi-res PHYS23 E: brick starts at z 2.475; research A2). The
         # pavers run inside a ~0.42 m embrasure to the glass at z ~2.10 (research A2; the hi-res PHYS23 E lit-sill edge
         # fits glass at depth 0.42 / z 2.13; review F5: sill 2.05-2.10). Glass sill z = ZB + 0.42 * 0.86 = 2.11
         SLOT_HEAD=2.48, SLOT_NG=0.42, SILL_SLOPE=0.86,
         ZT=0.12, CW=0.36, CEIL=3.0)
for k, v in OVR.get('D', {}).items():
    D[k] = tuple(v) if isinstance(v, list) else v
E, W, S, N, T, ZW, ZB, ZS = (D[k] for k in ('E', 'W', 'S', 'N', 'T', 'ZW', 'ZB', 'ZS'))
DRF = D['DRF']; FB, FZ = D['FB'], D['FZ']   # fascia bottom / top (= underside of the brick lintel)
GN, GS, GE, GW = N - DRF['N'], S + DRF['S'], E - DRF['E'], W + DRF['W']
HEAD = ZS - 0.06
# r02: storefront layouts (u along the face; segment ends are frame extents). E: hi-res PHYS23 (door pair at the S end,
# centre stile y -1.21; mullions at 0.45, 1.25, 2.50 measured, 3.75 extrapolated). W: 1982 e-Archives 151 and the 2017
# W photo LIB17_WEST (research A3 and answer 9e: wide-leaf door pair y -2.405..-0.185 at the S end, sign on the S
# leaf, then 4 x 1.215 m bays on a 0.66 m brick knee wall with a soldier top). N (review F7; research A4, WILCOX15_NE + EA205_N): no door; bays
# 3 | pier | 4 | pier | 3 (3 x 1.36, 4 x 1.51, 3 x 1.36) on a ~0.66 m brick knee wall. S (research A2): 2 bays | door
# x -0.96..+0.96 | 2 bays.
SF = dict(
    E=[('door', -2.42, 0.0), ('bays', 0.0, 4.755, [0.45, 1.25, 2.50, 3.75], 0.10)],
    W=[('door', -2.405, -0.185), ('bays', -0.185, 4.675, 4, 0.66)],
    N=[('bays', -8.567, -4.48, 3, 0.66), ('pier', -4.48, -3.06), ('bays', -3.06, 2.99, 4, 0.66),
       ('pier', 2.99, 4.41), ('bays', 4.41, 8.503, 3, 0.66)],
    S=[('bays', -3.72, -0.96, 2, 0.10), ('door', -0.96, 0.96), ('bays', 0.96, 3.376, 2, 0.10)])
for k, v in OVR.get('SF', {}).items():
    SF[k] = [tuple(s) for s in v]

RING = [(-8.681, 8.820), (-8.557, 6.145), (8.493, 6.146), (8.613, 8.702), (15.744, 8.669), (15.726, 4.749),
        (12.871, 4.761), (12.877, -2.420), (15.612, -2.422), (15.607, -9.854), (3.537, -9.842), (3.352, -7.213),
        (-3.743, -7.213), (-3.553, -9.995), (-15.291, -9.986), (-15.286, -2.405), (-12.676, -2.406),
        (-12.670, 4.675), (-15.476, 4.666), (-15.489, 8.796)]
SITE = (-20.2, 20.2, -14.7, 14.85)
# r02 (research A4, answer 9d): no N door and no N walk; turf runs between the berm cheek walls up to a dark
# mulch/gravel drip strip along the N knee wall (build_site)
PAVE = [(-20.2, 20.2, 10.0, 14.85), (GE, 15.7, -2.52, 4.855), (15.7, 20.2, -2.4, 4.9),
        (-15.3, GW, -2.505, 4.775), (-20.2, -15.3, -2.35, -0.6), (-3.82, 3.60, -10.05, GS), (-5.7, 5.6, -14.7, -10.05)]
# r02 (review F10): vertical control joints, full height, 0.00-0.30 m outside the opening jambs (research A7:
# WILCOX15_NE, LIB17_WEST, EA150_S_AERIAL, EA151_W, EA205_N). E per research answer 9c: prominent joint at -2.72, any
# joint at the S slot jamb is flush (-6.02), toothed running bond (no joint) above the N slot jamb
JOINTS = dict(E=[-6.02, -2.72, 4.75], W=[-5.81, -2.70, 4.68], S=[-11.40, -5.55, -3.95, 3.60, 5.25, 11.35],
              N=[-8.57, 8.50])

DELETE = ['HIKS_Exterior_Masonry_Walls', 'HIKS_Limestone_Parapet_Coping_and_Base', 'HIKS_Entrance_Bronze_Framing',
          'HIKS_Entrance_Canopy_and_Piers', 'HIKS_Entrance_Illuminated_Signage', 'HIKS_Entrance_Solar_Glazing',
          'HIKS_Pyramidal_Skylights_Bronze_Framing', 'HIKS_Pyramidal_Skylights_Solar_Glazing',
          'HIKS_Roof_Gravel_Ballast_Deck', 'HIKS_Skylight_Limestone_Curbs', 'HIKS_Campus_Lawn_Beds',
          'HIKS_Campus_Pedestrian_Plaza_Paving', 'HIKS_Plaza_Brick_Seatwalls_Limestone_Cap',
          'HIKS_Sunken_Lightwells_Curtain_Glazing', 'HIKS_Sunken_Lightwells_Retaining',
          'HIKS_R2_Four_Sloped_GIS_Masonry_Walls', 'HIKS_R2_Area', 'HIKS_R2_Area.001', 'HIKS_R2_Interior_Area',
          'HIKS_R2_Interior_Area.001', 'HIKS_R2_Interior_Area.002', 'HIKS_R2_Sun', 'HIKS_R2_Exterior_Review',
          'Review_Hicks_Interior', 'ReviewArea', 'ReviewArea.001', 'ReviewArea.002', 'ReviewArea.003']
DEL_COLLS = ['01_AboveGround_Masonry_Shell', '02_Entrance_Pavilion_Vestibule', '03_Roof_Deck_and_Pyramids',
             '06_Plaza_Lightwells_Site', 'HIKS_R2_Sloped_Masonry_Envelope', 'HIKS_R2_Review']
CAM_OFFSET = Vector((88.32, -317.9, 0.0))
CAM08 = dict(loc=(16.7506, 9.797, 0.7765), rot=(1.6928096676614828, -0.0012843262622767686, 2.3479911006190566),
             lens=14.813436925708888)

def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for ch in iter(lambda: f.read(1 << 20), b''):
            h.update(ch)
    return h.hexdigest()

# ------------------------------------------------------------------ geometry
FR = {'N': lambda u, n, z: (u, GN + n, z), 'S': lambda u, n, z: (u, GS - n, z),
      'E': lambda u, n, z: (GE + n, u, z), 'W': lambda u, n, z: (GW - n, u, z)}
SPAN = {'N': D['NX'], 'S': D['SX'], 'E': D['EY'], 'W': D['WY']}

def dn_of(fr):
    return tuple(Vector(fr(0, 1, 0)) - Vector(fr(0, 0, 0)))

def build_walls(M, mbW):
    B, PL = M['brick'], M['plaster']
    def wb(x0, x1, y0, y1, z0, z1, outer, inner, skip):
        G.box(mbW, x0, x1, y0, y1, z0, z1, B, skip=skip, fm={outer: B, inner: PL})
    full = ('+z', '-z'); lint = ('+z', '-z', '-x', '+x'); lintY = ('+z', '-z', '-y', '+y')
    nx0, nx1 = D['NX']; sx0, sx1 = D['SX']; ey0, ey1 = D['EY']; wy0, wy1 = D['WY']
    z0s, z1s = ZB, D['SLOT_HEAD']   # r02: slot openings start at the berm crest (sloped sill in build_slots)
    def run(key, a0, a1, c0, c1, outer, inner):
        # wall run along the face with its slot openings: sill piece keeps +z, head piece keeps -z
        ax = key in ('N', 'S'); ends = ('-x', '+x') if ax else ('-y', '+y')
        def put(s0, s1, za, zb, sk):
            if ax:
                wb(s0, s1, c0, c1, za, zb, outer, inner, sk)
            else:
                wb(c0, c1, s0, s1, za, zb, outer, inner, sk)
        cur = a0
        for o0, o1 in sorted(o for o in D['SLOTS'].get(key, []) if a0 < o[0] and o[1] < a1):
            put(cur, o0, 0, ZW, full); put(o0, o1, 0, z0s, ('-z',) + ends); put(o0, o1, z1s, ZW, ('+z',) + ends)
            cur = o1
        put(cur, a1, 0, ZW, full)
    run('N', W, nx0, N - T, N, '+y', '-y'); run('N', nx1, E, N - T, N, '+y', '-y')
    wb(nx0, nx1, N - T, N, FZ, ZW, '+y', '-y', lint)
    run('S', W, sx0, S, S + T, '-y', '+y'); run('S', sx1, E, S, S + T, '-y', '+y')
    wb(sx0, sx1, S, S + T, FZ, ZW, '-y', '+y', lint)
    run('E', S + T, ey0, E - T, E, '+x', '-x'); run('E', ey1, N - T, E - T, E, '+x', '-x')
    wb(E - T, E, ey0, ey1, FZ, ZW, '+x', '-x', lintY)
    run('W', S + T, wy0, W, W + T, '-x', '+x'); run('W', wy1, N - T, W, W + T, '-x', '+x')
    wb(W, W + T, wy0, wy1, FZ, ZW, '-x', '+x', lintY)
    h = D['PIER'] / 2
    for pc in D['PIERS']:   # r02 (review F7): piers run the full recess depth, from the storefront frame to the face
        G.box(mbW, pc - h, pc + h, GN + 0.075, N, 0, ZS, B, skip=('+z', '-z'))

def build_recess(M, mbW, mbF, mbG, mbR, mbS):
    B, PL, BR, GL = M['brick'], M['plaster'], M['bronze'], M['glass']
    for key in ('N', 'S', 'E', 'W'):
        fr = FR[key]; u0, u1 = SPAN[key]; dn = dn_of(fr); DR = DRF[key]
        # return walls (brick toward recess, plaster inside)
        G.obox(mbW, fr, u0 - T, u0, 0, DR - T, 0, D['CEIL'], PL, skip=('+n', '-z'), fm={'+u': B})
        G.obox(mbW, fr, u1, u1 + T, 0, DR - T, 0, D['CEIL'], PL, skip=('+n', '-z'), fm={'-u': B})
        # r02: the dark fascia band FB..FZ at the face hangs ~0.1 below the light soffit (hi-res PHYS23 E recess)
        G.obox(mbR, fr, u0, u1, DR - 0.15, DR + 0.01, FB, FZ, M['fascia'], skip=('-u', '+u', '+z'))
        mbR.face([fr(u0, -0.075, ZS), fr(u1, -0.075, ZS), fr(u1, DR - 0.15, ZS), fr(u0, DR - 0.15, ZS)],
                 M['soffit'], (0, 0, -1))
        # interior bulkhead above head
        mbS.face([fr(u0, -0.075, ZS), fr(u1, -0.075, ZS), fr(u1, -0.075, D['CEIL']), fr(u0, -0.075, D['CEIL'])],
                 PL, tuple(-x for x in dn))
        storefront2(mbF, mbG, fr, SF[key], BR, GL, dn, M)
        if key == 'E':
            # r02: brick vestibule side wall behind the S door leaf and the door decals (hi-res PHYS23 door crop)
            G.obox(mbW, fr, u0 - T, u0, -1.6, 0, 0, D['CEIL'], PL, skip=('-z', '+n'), fm={'+u': B})
            door_sign(mbF, fr, M)
        elif key == 'W':
            door_sign(mbF, fr, M, -1.295, -1.0)   # r02: W door sign on the S leaf (research A3, LIB17_WEST)

def gquad(mbG, fr, ua, ub, za, zb, GL, dn, n=0.0):
    mbG.face([fr(ua, n, za), fr(ub, n, za), fr(ub, n, zb), fr(ua, n, zb)], GL, dn)

def storefront2(mbF, mbG, fr, segs, BR, GL, dn, M):
    # r02: storefront from a segment list: 'door' (pair), 'stile' (solid bronze), 'bays' (mullion list or equal count;
    # sill <= 0.2: bronze sill frame, else a brick sill wall with a soldier top), 'pier' (brick, build_walls)
    for sg in segs:
        kind, a, b = sg[0], sg[1], sg[2]
        if kind == 'pier':
            continue
        G.obox(mbF, fr, a, b, -0.075, 0.075, HEAD, ZS, BR, skip=('+z',))
        if kind == 'stile':
            G.obox(mbF, fr, a, b, -0.075, 0.075, 0.0, HEAD, BR, skip=('-z', '+z'))
        elif kind == 'door':
            door(mbF, mbG, fr, a, b, BR, GL, dn)
        else:
            ms, sh = sg[3], sg[4]
            if isinstance(ms, int):
                ms = [a + (b - a) * k / ms for k in range(1, ms)]
            if sh > 0.2:
                # r02: brick sill wall with a projecting soldier-course top (2017 W photo lib17_west: brick sill, soldier
                # top, ~0.65-0.7 m; the 1982 e-Archives 151 print shows it light) and a thin bronze sill frame
                G.obox(mbF, fr, a, b, -0.10, 0.10, 0.0, sh, M['brick'], skip=('-z',))
                soldier(mbF, lambda u, n, z: fr(u, 0.10 - n, z), a, b, sh - 0.2032, M['wsoldier'])
                G.obox(mbF, fr, a, b, -0.075, 0.075, sh, sh + 0.03, BR)
            else:
                G.obox(mbF, fr, a, b, -0.075, 0.075, 0.0, sh, BR, skip=('-z',))
            for e in list(ms) + [a + 0.025, b - 0.025]:
                G.obox(mbF, fr, e - 0.025, e + 0.025, -0.075, 0.075, sh, HEAD, BR, skip=('-z', '+z'))
            gquad(mbG, fr, a, b, sh, HEAD, GL, dn)

def door_sign(mbF, fr, M, c=-1.21, s=1.0):
    # r02: door decals on the right-hand leaf seen from outside, measured from the centre stile c (E: N leaf, hi-res
    # PHYS23 door crop; W: S leaf, research A3 / LIB17_WEST, size and height assumed equal to E): yellow sign plate,
    # three lines of white lettering
    n0, n1 = 0.026, 0.031
    def sp(a, b):
        return min(c + s * a, c + s * b), max(c + s * a, c + s * b)
    u0, u1 = sp(0.37, 0.59)
    G.obox(mbF, fr, u0, u1, n0, n1, 1.28, 1.56, M['signyellow'], skip=('-n',))
    for w, z in ((0.25, 1.88), (0.55, 1.80), (0.35, 1.72)):
        u0, u1 = sp(0.22, 0.22 + w)
        G.obox(mbF, fr, u0, u1, n0, n1, z, z + 0.05, M['signwhite'], skip=('-n',))

def door(mbF, mbG, fr, d0, d1, BR, GL, dn):
    c = 0.5 * (d0 + d1)
    # door frame, transom
    G.obox(mbF, fr, d0, d0 + 0.06, -0.075, 0.075, 0.0, HEAD, BR, skip=('-z', '+z'))
    G.obox(mbF, fr, d1 - 0.06, d1, -0.075, 0.075, 0.0, HEAD, BR, skip=('-z', '+z'))
    G.obox(mbF, fr, d0 + 0.06, d1 - 0.06, -0.075, 0.075, 2.13, 2.18, BR, skip=('-u', '+u'))
    gquad(mbG, fr, d0 + 0.06, d1 - 0.06, 2.18, HEAD, GL, dn)
    for a, b in ((d0 + 0.06, c), (c, d1 - 0.06)):
        G.obox(mbF, fr, a, a + 0.1, -0.025, 0.025, 0.0, 2.13, BR, skip=('-z', '+z'))
        G.obox(mbF, fr, b - 0.1, b, -0.025, 0.025, 0.0, 2.13, BR, skip=('-z', '+z'))
        G.obox(mbF, fr, a + 0.1, b - 0.1, -0.025, 0.025, 2.03, 2.13, BR, skip=('-u', '+u', '+z'))
        G.obox(mbF, fr, a + 0.1, b - 0.1, -0.025, 0.025, 0.0, 0.25, BR, skip=('-u', '+u', '-z'))
        gquad(mbG, fr, a + 0.1, b - 0.1, 0.25, 2.03, GL, dn)
    for pu in (c - 0.15, c + 0.15):
        G.obox(mbF, fr, pu - 0.015, pu + 0.015, 0.06, 0.09, 0.9, 1.6, BR)
        for z0 in (0.95, 1.5):
            G.obox(mbF, fr, pu - 0.012, pu + 0.012, 0.025, 0.06, z0, z0 + 0.05, BR, skip=('-n', '+n'))

WF = {'N': lambda u, n, z: (u, N - n, z), 'S': lambda u, n, z: (u, S + n, z),
      'E': lambda u, n, z: (E - n, u, z), 'W': lambda u, n, z: (W + n, u, z)}   # wall frames, n = depth from the outer face

def build_slots(M, mbW, mbF, mbG, mbS):
    # deep-set dark glass (PHYS23 E slot; 1982 S/W photos) above a sloped paver sill that continues the berm slope
    # into the opening (hi-res PHYS23 E slot: lit sill inside the opening; 1982 photo 150: dark band ~0.6 m)
    BR = M['bronze']; ng = D['SLOT_NG']; z1 = D['SLOT_HEAD']; z0 = ZB + ng * D['SILL_SLOPE']
    LOG['slot_glass_sill_z'] = round(z0, 3)
    for key, ops in D['SLOTS'].items():
        fr = WF[key]; dn = tuple(Vector(fr(0, 0, 0)) - Vector(fr(0, 1, 0)))
        sn = tuple(Vector(dn) * D['SILL_SLOPE'] + Vector((0.0, 0.0, 1.0)))
        for o0, o1 in ops:
            mbW.face([fr(o0, 0, ZB), fr(o1, 0, ZB), fr(o1, ng, z0), fr(o0, ng, z0)], M['berm'], sn)
            gquad(mbG, fr, o0, o1, z0, z1, M['slotglass'], dn, ng)
            for a, b, c, d, sk in ((o0, o1, z0, z0 + 0.05, ('-z',)), (o0, o1, z1 - 0.05, z1, ('+z',)),
                                   (o0, o0 + 0.05, z0 + 0.05, z1 - 0.05, ('-u', '-z', '+z')),
                                   (o1 - 0.05, o1, z0 + 0.05, z1 - 0.05, ('+u', '-z', '+z'))):
                G.obox(mbF, fr, a, b, ng - 0.02, ng + 0.02, c, d, BR, skip=sk)
            if ng > T - 0.01:
                # r02: embrasure deeper than the modelled wall (research A2 ~0.42): brick liner jambs and head
                for a, b, c, d, sk in ((o0 - 0.1, o0, ZB, z1 + 0.1, ('-u', '-n', '+n', '-z', '+z')),
                                       (o1, o1 + 0.1, ZB, z1 + 0.1, ('+u', '-n', '+n', '-z', '+z')),
                                       (o0, o1, z1, z1 + 0.1, ('-u', '+u', '-n', '+n', '+z'))):
                    G.obox(mbW, fr, a, b, T - 0.01, ng + 0.03, c, d, M['brick'], skip=sk)
            gquad(mbS, fr, o0, o1, ZB, z1, M['dark'], dn, max(T, ng) + 0.03)

def soldier(mb, fr, a, b, z0, mat):
    # projecting soldier course: one brick on end (0.2032 incl. joint), 12 mm proud of the wall face; the UVs start at
    # the course so the texture shows exactly one row of upright bricks
    z1, p, L = z0 + 0.2032, -0.012, b - a
    o = Vector(fr(0, 0, 0)); dn = tuple(o - Vector(fr(0, 1, 0))); du = Vector(fr(1, 0, 0)) - o
    mb.face([fr(a, p, z0), fr(b, p, z0), fr(b, p, z1), fr(a, p, z1)], mat, dn, [(0, 0), (L, 0), (L, 0.2032), (0, 0.2032)])
    sq = [(0, 0), (L, 0), (L, 0.012), (0, 0.012)]
    mb.face([fr(a, 0, z0), fr(b, 0, z0), fr(b, p, z0), fr(a, p, z0)], mat, (0, 0, -1), sq)
    mb.face([fr(a, p, z1), fr(b, p, z1), fr(b, 0, z1), fr(a, 0, z1)], mat, (0, 0, 1), sq)
    for u, s in ((a, -1.0), (b, 1.0)):
        mb.face([fr(u, 0, z0), fr(u, p, z0), fr(u, p, z1), fr(u, 0, z1)], mat, tuple(du * s),
                [(0, 0), (0.012, 0), (0.012, 0.2032), (0, 0.2032)])

def build_details(M, mbD):
    # r02 (review F10): soldier-course heads over every recess and slot (1982 e-Archives 198: projecting soldier heads
    # over the W recess and slot; hi-res PHYS23: ~0.2 m band above the E fascia; research A2: slot soldier 2.48-2.68)
    # and vertical control joints (dark sealant lines) at the research A7 positions (JOINTS)
    sol, cj = M['wsoldier'], M['cjoint']; zs = D['SLOT_HEAD'] + 0.2032; out = {'soldiers': [], 'joints': []}
    for key in ('N', 'S', 'E', 'W'):
        u0, u1 = SPAN[key]; soldier(mbD, WF[key], u0 - 0.1, u1 + 0.1, FZ, sol)
        out['soldiers'].append((key, round(u0 - 0.1, 3), round(u1 + 0.1, 3), FZ))
    for key, ops in D['SLOTS'].items():
        for o0, o1 in ops:
            soldier(mbD, WF[key], o0 - 0.1, o1 + 0.1, D['SLOT_HEAD'], sol)
            out['soldiers'].append((key, round(o0 - 0.1, 3), round(o1 + 0.1, 3), D['SLOT_HEAD']))
    for key, us in JOINTS.items():
        r0, r1 = SPAN[key]
        for u in us:
            z0 = ZB
            if r0 - 0.008 < u < r1 + 0.008:   # on a recess jamb line: keep the 12 mm line on the brick, just outside
                u = r0 - 0.008 if u - r0 < r1 - u else r1 + 0.008
            if any(o0 - 0.008 < u < o1 + 0.008 for o0, o1 in D['SLOTS'].get(key, [])):
                z0 = zs   # over a slot opening: from the soldier head up
            G.obox(mbD, WF[key], u - 0.006, u + 0.006, -0.002, 0.0, z0, ZW - 0.01, cj, skip=('+n',))
            out['joints'].append((key, round(u, 3), round(z0, 3)))
    return out

def build_roof(M, mbC, mbM):
    # r02 (review F11; research A5): thin light grey sheet-metal gravel stop, visible face z 4.74-4.80 (top kept at 4.80)
    BR = M['coping']; cw = D['CW']; z1 = ZW + 0.05; zl = ZW - 0.01
    G.box(mbC, W - 0.02, E + 0.02, N - cw, N + 0.02, ZW, z1, BR, skip=('-z',))
    G.box(mbC, W - 0.02, E + 0.02, S - 0.02, S + cw, ZW, z1, BR, skip=('-z',))
    G.box(mbC, E - cw, E + 0.02, S + cw, N - cw, ZW, z1, BR, skip=('-z', '-y', '+y'))
    G.box(mbC, W - 0.02, W + cw, S + cw, N - cw, ZW, z1, BR, skip=('-z', '-y', '+y'))
    G.box(mbC, W - 0.02, E + 0.02, N, N + 0.02, zl, ZW, BR, skip=('-y', '+z'))
    G.box(mbC, W - 0.02, E + 0.02, S - 0.02, S, zl, ZW, BR, skip=('+y', '+z'))
    G.box(mbC, E, E + 0.02, S, N, zl, ZW, BR, skip=('-x', '+z', '-y', '+y'))
    G.box(mbC, W - 0.02, W, S, N, zl, ZW, BR, skip=('+x', '+z', '-y', '+y'))
    zo, zi, di = ZW + 0.01, 4.25, 0.95
    o = (W + cw, E - cw, S + cw, N - cw); i = (W + di, E - di, S + di, N - di)
    Mm = M['membrane']
    co = [(o[0], o[2]), (o[1], o[2]), (o[1], o[3]), (o[0], o[3])]
    ci = [(i[0], i[2]), (i[1], i[2]), (i[1], i[3]), (i[0], i[3])]
    for k in range(4):
        j = (k + 1) % 4
        mbM.face([(co[k][0], co[k][1], zo), (co[j][0], co[j][1], zo), (ci[j][0], ci[j][1], zi), (ci[k][0], ci[k][1], zi)],
                 Mm, (0, 0, 1))
    G.hquad(mbM, (i[0], i[1], i[2], i[3]), zi, Mm)

BERMS = [  # K, face1 (axis, value), L1 (a,b), face2, L2, R1, RC, R2
    (('E', 'N'), ('y', 'N'), (2, 3), ('x', 'E'), (6, 5), 3, 4, 5),
    (('E', 'S'), ('x', 'E'), (7, 8), ('y', 'S'), (11, 10), 8, 9, 10),
    (('W', 'S'), ('y', 'S'), (12, 13), ('x', 'W'), (16, 15), 13, 14, 15),
    (('W', 'N'), ('x', 'W'), (17, 18), ('y', 'N'), (1, 0), 18, 19, 0)]

def face_line(f):
    ax, nm = f; v = D[nm]
    return (Vector((0.0, v)), Vector((1.0, v))) if ax == 'y' else (Vector((v, 0.0)), Vector((v, 1.0)))

def build_berms(M, mbP, mbH, mbC, mbK, mbL, log):
    for Kn, f1, l1, f2, l2, r1, rc, r2 in BERMS:
        K = Vector((D[Kn[0]], D[Kn[1]]))
        R1, RC, R2 = (G.V2(RING[r1]), G.V2(RING[rc]), G.V2(RING[r2]))
        L1 = (G.V2(RING[l1[0]]), G.V2(RING[l1[1]])); L2 = (G.V2(RING[l2[0]]), G.V2(RING[l2[1]]))
        A = G.offset_line(R1, RC, 0.2, K); B = G.offset_line(RC, R2, 0.2, K)
        CI = G.isect(A, B); I1 = G.isect(A, L1); I2 = G.isect(B, L2)
        F1 = G.isect(L1, face_line(f1)); F2 = G.isect(L2, face_line(f2))
        P3 = G.P3; ZT = D['ZT']
        run1, run2 = (I1 - F1).length, (I2 - F2).length
        # r02: the toe band continues the berm slope (hi-res PHYS23 toe crops): outer edge at ZT over a dark
        # vertical curb face, inner edge ZCi on the berm plane (estimate from this berm's mean run)
        ZCi = ZT + 0.2 * (ZB - ZT) / (0.5 * (run1 + run2) + 0.2)
        s1 = [P3(F1, ZB), P3(K, ZB), P3(CI, ZCi), P3(I1, ZCi)]
        s2 = [P3(K, ZB), P3(F2, ZB), P3(I2, ZCi), P3(CI, ZCi)]
        mbP.face(s1, M['berm'], (0, 0, 1)); mbP.face(s2, M['berm'], (0, 0, 1))
        log.append({'berm': ''.join(Kn), 'F1': tuple(round(c, 3) for c in F1), 'F2': tuple(round(c, 3) for c in F2),
                    'CI': tuple(round(c, 3) for c in CI), 'run1': round(run1, 3), 'run2': round(run2, 3),
                    'ZCi': round(ZCi, 4)})
        d1 = (R1 - RC).normalized(); d2 = (R2 - RC).normalized(); a_ = 0.20
        # sloped soldier toe band (one course across) + dark curb face 0..ZT (stops at the limestone cap)
        for (pa, pb, pc_, pd, ca, cb) in ((R1, RC, CI, I1, R1, RC + d1 * a_), (RC, R2, I2, CI, RC + d2 * a_, R2)):
            dv = (pb - pa).normalized(); pr = Vector((-dv.y, dv.x))
            if (K - pa).dot(pr) < 0:
                pr = -pr
            pts = [pa, pb, pc_, pd]
            uv = [((p - pa).dot(dv), (p - pa).dot(pr) * (0.2032 / 0.2)) for p in pts]
            mbC.face([P3(p, z) for p, z in zip(pts, (ZT, ZT, ZCi, ZCi))], M['soldier'], (0, 0, 1), uv)
            mbC.face([P3(ca, 0.0), P3(cb, 0.0), P3(cb, ZT), P3(ca, ZT)], M['curbface'], (-pr.x, -pr.y, 0))
        # hip bands
        k3 = Vector(P3(K, ZB)); c3 = Vector(P3(CI, ZCi)); hv = c3 - k3; hl = hv.length; hd = hv / hl
        ns = []
        for sl in (s1, s2):
            n = G.newell([Vector(p) for p in sl]).normalized()
            ns.append(n if n.z > 0 else -n)
        off = (ns[0] + ns[1]).normalized() * 0.008   # r02: one common offset, so both bands meet on the hip line
        for (sl, Fp), n in zip(((s1, F1), (s2, F2)), ns):
            a = n.cross(hd).normalized()
            if a.dot(Vector(P3(Fp, ZB)) - k3) < 0:
                a = -a
            hw = 0.21
            q = [k3 + off, c3 + off, c3 + a * hw + off, k3 + a * hw + off]
            mbH.face([tuple(p) for p in q], M['hipband'], tuple(n), [(0, 0), (hl, 0), (hl, hw), (0, hw)])
        # cheek walls on L1 and L2 (0.3 thick toward K), top 0.05 above the berm / toe band
        zr, zi, zf = ZT + 0.05, ZCi + 0.05, ZB + 0.05
        for (Fp, Ip, Rp) in ((F1, I1, R1), (F2, I2, R2)):
            dv = (Rp - Fp).normalized(); pr = Vector((-dv.y, dv.x))
            if (K - Fp).dot(pr) < 0:
                pr = -pr
            for side, off, want in ((0, 0.0, -pr), (1, 0.3, pr)):
                f, i_, r = Fp + pr * off, Ip + pr * off, Rp + pr * off
                w3 = (want.x, want.y, 0)
                mbK.face([P3(f, -0.1), P3(i_, -0.1), P3(i_, zi), P3(f, zf)], M['brick'], w3)
                mbK.face([P3(i_, -0.1), P3(r, -0.1), P3(r, zr), P3(i_, zi)], M['brick'], w3)
            f2_, i2_, r2_ = Fp + pr * 0.3, Ip + pr * 0.3, Rp + pr * 0.3
            mbK.face([P3(Rp, zr), P3(Ip, zi), P3(i2_, zi), P3(r2_, zr)], M['brick'], (0, 0, 1))
            mbK.face([P3(Ip, zi), P3(Fp, zf), P3(f2_, zf), P3(i2_, zi)], M['brick'], (0, 0, 1))
            mbK.face([P3(Rp, -0.1), P3(r2_, -0.1), P3(r2_, zr), P3(Rp, zr)], M['brick'], (dv.x, dv.y, 0))
        # limestone toe cap (hi-res PHYS23 toe crop): square in the band corner, top 5 mm above the sloped bands,
        # i.e. a small hip with its ridge on the diagonal; light top, weathered dark front faces
        cs = [RC, RC + d1 * a_, RC + (d1 + d2) * a_, RC + d2 * a_]
        zc = (ZT + 0.005, ZT + 0.005, ZCi + 0.005, ZT + 0.005)
        bot = [P3(p, -0.02) for p in cs]; top = [P3(p, z) for p, z in zip(cs, zc)]
        mbL.face([top[0], top[1], top[2]], M['limestone'], (0, 0, 1))
        mbL.face([top[0], top[2], top[3]], M['limestone'], (0, 0, 1))
        ctr = RC + (d1 + d2) * (a_ / 2)
        for i in range(4):
            j = (i + 1) % 4; wv = (cs[i] + cs[j]) / 2 - ctr
            mbL.face([bot[i], bot[j], top[j], top[i]], M['capside'] if i in (0, 3) else M['limestone'], (wv.x, wv.y, 0))

def build_site(M, mbPl, mbLa, mbPa):
    x0, x1, y0, y1 = SITE
    G.box(mbPl, x0, x1, y0, y1, -10.05, 0.0, M['soil'], skip=('+z',))
    boxr = (W, E, S, N)
    for r in G.grid_region(SITE, [boxr]):
        G.hquad(mbPl, r, 0.0, M['soil'])
    for r in G.grid_region(SITE, [boxr] + PAVE):
        G.hquad(mbLa, r, 0.01, M['lawn'])
    for r in PAVE:
        a = (max(r[0], x0), min(r[1], x1), max(r[2], y0), min(r[3], y1))
        G.box(mbPa, a[0], a[1], a[2], a[3], 0.0, 0.025, M['concrete'], skip=('-z',))
    # r02 (research answer 9d: EA205_N 1982, WILCOX15_NE 2015, LIB17_WEST): the N recess floor under the overhang is turf
    # with a narrow dark mulch/gravel drip strip along the knee wall (0.35 m wide, estimate from 0.35-0.45)
    nx0, nx1 = D['NX']
    G.hquad(mbPl, (nx0, nx1, GN + 0.10, GN + 0.45), 0.012, M['soil'])
    G.hquad(mbLa, (nx0, nx1, GN + 0.45, N), 0.01, M['lawn'])

# r02: stadium-shaped planting island in the S walk: x -3.50..4.30 (z20 orthophoto zoom; research answer 9b, 70.3 px/m,
# +-0.15 m), N curb y -12.48 (9b), S curb kept just inside the -14.70 site edge (9b: -14.92); EA150_S_AERIAL shows a
# low elongated island on the walk axis. Centre, half-length, end radius
ISLAND = ((0.40, -13.56), 3.9, 1.12)

def stadium(cx, cy, hl, r, n=16):
    pts = []
    for e, t0 in ((1, -0.5 * math.pi), (-1, 0.5 * math.pi)):
        for k in range(n + 1):
            t = t0 + math.pi * k / n
            pts.append((cx + e * (hl - r) + r * math.cos(t), cy + r * math.sin(t)))
    return pts

def build_island(M, mbLa, mbPa):
    (cx, cy), hl, r = ISLAND; w = 0.15; zc, zl = 0.12, 0.08
    po, pi = stadium(cx, cy, hl, r), stadium(cx, cy, hl - w, r - w); C = M['concrete']; n = len(po)
    for k in range(n):
        j = (k + 1) % n; mo = ((po[k][0] + po[j][0]) / 2 - cx, (po[k][1] + po[j][1]) / 2 - cy, 0)
        mbPa.face([po[k] + (zc,), po[j] + (zc,), pi[j] + (zc,), pi[k] + (zc,)], C, (0, 0, 1))
        mbPa.face([po[k] + (0.0,), po[j] + (0.0,), po[j] + (zc,), po[k] + (zc,)], C, mo)
        mbPa.face([pi[k] + (zl,), pi[j] + (zl,), pi[j] + (zc,), pi[k] + (zc,)], C, (-mo[0], -mo[1], 0))
    mbLa.face([p + (zl,) for p in pi], M['lawn'], (0, 0, 1))
    return {'shape': 'stadium', 'centre': (cx, cy), 'half_length': hl, 'end_radius': r, 'curb_w': w, 'z_curb': zc,
            'z_lawn': zl}

def build_support(M, mbFl, mbCe, mbCo):
    INT = (W + T, E - T, S + T, N - T)
    nx0, nx1 = D['NX']; sx0, sx1 = D['SX']; ey0, ey1 = D['EY']; wy0, wy1 = D['WY']
    NR = [(nx0, nx1, GN, N - T), (sx0, sx1, S + T, GS), (GE, E - T, ey0, ey1), (W + T, GW, wy0, wy1)]
    rects = G.grid_region(INT, NR)
    for r in rects:
        G.hquad(mbFl, r, 0.03, M['floor']); G.hquad(mbFl, r, -0.25, M['floor'], up=False)
        G.hquad(mbCe, r, D['CEIL'], M['plaster'], up=False)
    core = (-7.98, 8.03, -2.45, 1.25)
    G.box(mbCo, core[0], core[1], core[2], core[3], 0.03, D['CEIL'], M['core'], skip=('+z', '-z'))
    n = 0; x = INT[0] + 1.2
    while x < INT[1] - 0.8:
        y = INT[2] + 1.3
        while y < INT[3] - 0.9:
            pr = (x - 0.3, x + 0.3, y - 0.6, y + 0.6)
            bad = any(pr[0] < e[1] + 0.3 and pr[1] > e[0] - 0.3 and pr[2] < e[3] + 0.3 and pr[3] > e[2] - 0.3
                      for e in NR + [core])
            if not bad:
                G.hquad(mbCe, pr, D['CEIL'] - 0.005, M['panel'], up=False); n += 1
            y += 3.0
        x += 2.4
    return n

# r02 (review F13): aim the first-pass inspection cameras at the rebuilt exterior (positions kept; 06 is interior)
AIM = {'Cam_HIKS_02_North_Plaza_Hero': (0.0, 0.0, 1.6), 'Cam_HIKS_03_South_MitchDaniels_Hero': (0.0, 0.0, 1.6),
       'Cam_HIKS_04_Northwest_Perspective': (0.0, 0.0, 0.5), 'Cam_HIKS_05_Subterranean_Axonometric': (0.0, 0.0, -1.0),
       'Cam_HIKS_07_North_Entrance_Close': (0.0, 'GN', 1.4)}

def reaim_cameras():
    out = []
    for nm, tg in AIM.items():
        ob = bpy.data.objects.get(nm)
        if ob is None:
            out.append({'name': nm, 'missing': True}); continue
        t = Vector(G.rot3((tg[0], GN if tg[1] == 'GN' else tg[1], tg[2])))
        loc = ob.matrix_world.translation.copy(); before = tuple(round(a, 4) for a in ob.matrix_world.to_euler())
        q = (t - loc).to_track_quat('-Z', 'Y')
        ob.matrix_world = Matrix.Translation(loc) @ q.to_matrix().to_4x4()
        out.append({'name': nm, 'location': tuple(round(a, 3) for a in loc), 'target': tuple(round(a, 3) for a in t),
                    'euler_before': before, 'euler_after': tuple(round(a, 4) for a in ob.matrix_world.to_euler())})
    ob = bpy.data.objects.get('Cam_HIKS_01_Footprint_TopDown')
    if ob is not None:
        loc = ob.matrix_world.translation.copy()
        ob.matrix_world = Matrix.Translation(loc) @ Matrix.Rotation(G.TH, 4, 'Z')
        out.append({'name': ob.name, 'location': tuple(round(a, 3) for a in loc), 'note': 'straight down, box-aligned'})
    return out

# ------------------------------------------------------------------ main
def main():
    src = bpy.data.filepath
    LOG['base_path'] = src; LOG['base_sha256'] = sha256(src)
    if LOG['base_sha256'] != BASE_SHA:
        raise RuntimeError('base sha mismatch: ' + LOG['base_sha256'])
    root = bpy.data.objects.get('AssetRoot_hicks_library')
    asset = bpy.data.collections.get('Asset_hicks_library')
    for nm in DELETE:
        ob = bpy.data.objects.get(nm)
        if ob is None:
            LOG['missing'].append(nm); continue
        bpy.data.objects.remove(ob, do_unlink=True); LOG['deleted'].append(nm)
    for nm in DEL_COLLS:
        c = bpy.data.collections.get(nm)
        if c is None:
            continue
        if len(c.objects) == 0 and len(c.children) == 0:
            bpy.data.collections.remove(c); LOG['collections_removed'].append(nm)
        else:
            LOG['collections_kept'].append({nm: [o.name for o in c.objects]})
    for ob in bpy.data.objects:
        if ob.type == 'CAMERA' and ob.name.startswith('Cam_HIKS_0') and abs(ob.location.y + 317.9) < 120:
            before = tuple(ob.location); ob.location = ob.location - CAM_OFFSET
            LOG['cameras'].append({'name': ob.name, 'before': before, 'after': tuple(ob.location),
                                   'parent': ob.parent.name if ob.parent else None})
    cd = bpy.data.cameras.new('Cam_HIKS_08_PHYS23_NE_Match')
    cd.lens = CAM08['lens']; cd.sensor_width = 36.0; cd.sensor_fit = 'HORIZONTAL'; cd.clip_start = 0.1; cd.clip_end = 600
    co = bpy.data.objects.new('Cam_HIKS_08_PHYS23_NE_Match', cd)
    (bpy.data.collections.get('07_Inspection_Cameras') or asset).objects.link(co)
    co.parent = root; co.matrix_parent_inverse = Matrix.Identity(4)
    co.location = G.rot3(CAM08['loc'])
    r = CAM08['rot']; co.rotation_euler = (r[0], r[1], r[2] + G.TH)
    LOG['cameras'].append({'name': co.name, 'location': tuple(co.location), 'rotation': tuple(co.rotation_euler),
                           'note': 'PHYS23 NE photo match (radial_zb fit, k1 0.2192, render 616x409)'})
    for sc in bpy.data.scenes:
        sc.render.filepath = '//'
    sc = bpy.data.scenes.get('Building_hicks_library') or bpy.context.scene
    sc.camera = bpy.data.objects.get('Cam_HIKS_02_North_Plaza_Hero') or sc.camera
    fs = bpy.data.objects.get('HIKS_FloorSlab_Ground_Subterranean')
    if fs is not None and fs.parent is None:
        mw = fs.matrix_world.copy(); fs.parent = root; fs.matrix_parent_inverse = Matrix.Identity(4); fs.matrix_world = mw
        LOG['notes'].append('parented HIKS_FloorSlab_Ground_Subterranean to AssetRoot (identity inverse)')
    for ob in list(bpy.data.objects):
        if ob.type != 'MESH':
            continue
        if ob.name == 'HIKS_Subterranean_Concrete_Columns' or ob.name.startswith('HIKS_Study_LuminaireSuspension'):
            if ob.data.users > 1:
                ob.data = ob.data.copy()
            mw = ob.matrix_world; inv = mw.inverted(); n = 0
            for v in ob.data.vertices:
                w = mw @ v.co
                if w.z > -0.30:
                    w.z = -0.30; v.co = inv @ w; n += 1
            ob.data.update(); LOG['clamps'][ob.name] = n
    M = MT.build_all(P)
    cols = {}
    for nm in ('HIKS_SP_Exterior', 'HIKS_SP_Site', 'HIKS_SP_GlazingSupport'):
        c = bpy.data.collections.get(nm) or bpy.data.collections.new(nm)
        if c.name not in [ch.name for ch in asset.children]:
            asset.children.link(c)
        cols[nm] = c
    mk = lambda n: G.MB(n)
    mbW, mbF, mbG, mbR = mk('HIKS_SP_Brick_Walls'), mk('HIKS_SP_Storefront_Frames'), mk('HIKS_SP_Storefront_Glass'), mk('HIKS_SP_Recess_Fascia_Soffit')
    mbC, mbM = mk('HIKS_SP_Roof_Coping'), mk('HIKS_SP_Roof_Membrane')
    mbP, mbH, mbCu, mbK, mbL = mk('HIKS_SP_Berm_Pavers'), mk('HIKS_SP_Berm_Hip_Bands'), mk('HIKS_SP_Berm_Toe_Curbs'), mk('HIKS_SP_Berm_Cheek_Walls'), mk('HIKS_SP_Berm_Hip_Stones')
    mbPl, mbLa, mbPa = mk('HIKS_SP_Earth_Plinth'), mk('HIKS_SP_Lawn'), mk('HIKS_SP_Paving')
    mbFl, mbCe, mbCo, mbS = mk('HIKS_SP_Lobby_Floor'), mk('HIKS_SP_Lobby_Ceiling'), mk('HIKS_SP_Lobby_Backing_Core'), mk('HIKS_SP_Lobby_Bulkheads')
    build_walls(M, mbW); build_recess(M, mbW, mbF, mbG, mbR, mbS); build_slots(M, mbW, mbF, mbG, mbS)
    build_roof(M, mbC, mbM); berm_log = []; build_berms(M, mbP, mbH, mbCu, mbK, mbL, berm_log)
    build_site(M, mbPl, mbLa, mbPa); LOG['island'] = build_island(M, mbLa, mbPa)
    LOG['ceiling_panels'] = build_support(M, mbFl, mbCe, mbCo)
    LOG['berms'] = berm_log; LOG['storefront_layouts'] = SF
    mbD = mk('HIKS_SP_Brick_Details'); LOG['details'] = build_details(M, mbD)
    for mb in (mbW, mbF, mbG, mbR, mbC, mbM, mbP, mbH, mbCu, mbK, mbL, mbD):
        mb.build(cols['HIKS_SP_Exterior'], root, LOG['created'])
    for mb in (mbPl, mbLa, mbPa):
        mb.build(cols['HIKS_SP_Site'], root, LOG['created'])
    for mb in (mbFl, mbCe, mbCo, mbS):
        mb.build(cols['HIKS_SP_GlazingSupport'], root, LOG['created'])
    txt = bpy.data.texts.get('EVIDENCE_AND_INTERIOR_NOTES.txt')
    if txt is not None:
        hdr = ('SECOND PASS (Rossen batch, 2026-12-07, exterior-only): the above-ground exterior (walls, recesses, storefronts, '
               'berms, roof, site) was rebuilt by modular/buildings/build_hicks_library_second_pass.py; see '
               'audit/hicks_library/second_pass/change_log.md. First-pass notes below about the removed exterior, '
               'skylights, lightwells and canopy are superseded. Interior objects are unchanged except the clamps listed there.\n\n')
        txt.from_string(hdr + txt.as_string()); LOG['notes'].append('prepended superseded header to EVIDENCE_AND_INTERIOR_NOTES.txt')
    npar = 0
    for ob in asset.all_objects:   # r02 (review F13): parent loose objects (first-pass furnishings) to the root
        if ob is not root and ob.parent is None:
            mw = ob.matrix_world.copy(); ob.parent = root; ob.matrix_parent_inverse = Matrix.Identity(4)
            ob.matrix_world = mw; npar += 1
    LOG['parented_to_root'] = npar
    LOG['camera_reaim'] = reaim_cameras()
    for _ in range(3):
        for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.lights, bpy.data.cameras):
            for idb in list(coll):
                if idb.users == 0:
                    coll.remove(idb)
    try:
        LOG['orphans_purged'] = bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    except Exception as ex:
        LOG['orphans_purged'] = 'err ' + str(ex)
    LOG['libraries'] = [l.filepath for l in bpy.data.libraries]
    LOG['images'] = [(i.name, i.filepath, bool(i.packed_file)) for i in bpy.data.images]
    mn = [1e9] * 3; mx = [-1e9] * 3
    for ob in asset.all_objects:
        if ob.type != 'MESH':
            continue
        for c in ob.bound_box:
            w = ob.matrix_world @ Vector(c)
            for k in range(3):
                mn[k] = min(mn[k], w[k]); mx[k] = max(mx[k], w[k])
    LOG['bounds'] = {'min': mn, 'max': mx}
    LOG['object_count'] = len(asset.all_objects)
    try:
        bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
    except TypeError:
        bpy.ops.wm.save_as_mainfile(filepath=OUT)
    LOG['out'] = OUT; LOG['out_sha256'] = sha256(OUT); LOG['ok'] = True

try:
    main()
except Exception:
    LOG['ok'] = False; LOG['traceback'] = traceback.format_exc()
    print(LOG['traceback'])
finally:
    with open(LOGP, 'w') as f:
        json.dump(LOG, f, indent=1, default=str)
    print('BUILD_OK' if LOG.get('ok') else 'BUILD_FAILED', LOG.get('out_sha256'))
