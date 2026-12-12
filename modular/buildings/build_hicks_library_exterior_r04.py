# Hicks Library r04 exterior, adapted from the reviewed r03 exterior builder.
# Geometry is authored in the lidar "box" frame (faces axis-aligned) and mapped to asset-local by rot3 (+0.38 deg).
from mathutils import Vector
import build_hicks_library_sp_geo_r03 as G

# r02 (review F8/F9/F11 + hi-res PHYS23 colour stats): darker, more variegated purple-brown wall brick; buff to
# orange-brown variegated berm pavers with dark joints; light grey sheet-metal coping (research A5: WILCOX15_NE sunlit
# edge RGB 231,235,245; research commit 8d242eb1)
P = dict(brick_c1=(0.170, 0.074, 0.059), brick_c2=(0.087, 0.033, 0.027), brick_mortar=(0.16, 0.135, 0.115),
         brick_vary=(0.74, 1.2), coping=(0.60, 0.61, 0.64),
         paver_c0=(0.77, 0.50, 0.33), paver_c1=(0.65, 0.36, 0.21), paver_mortar=(0.18, 0.115, 0.075),
         conc_c1=(0.43, 0.40, 0.35), conc_c2=(0.40, 0.37, 0.33), conc_joint=(0.22, 0.21, 0.19),
         lawn_c0=(0.047, 0.060, 0.0025), lawn_c1=(0.10, 0.12, 0.004), soil=(0.12, 0.08, 0.05),
         membrane=(0.61, 0.61, 0.58), bronze=(0.03, 0.021, 0.015), fascia=(0.06, 0.05, 0.04),
         soffit=(0.52, 0.44, 0.31), limestone=(0.58, 0.51, 0.40), plaster=(0.55, 0.53, 0.50),
         floor=(0.25, 0.25, 0.25), core=(0.45, 0.43, 0.40), panel_strength=1.5)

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
         FZ=2.50,  # Soldier-course soffit meets the brick face directly.
         # r02: slot windows. Opening from the berm crest (ZB) to SLOT_HEAD; the berm slope continues into the opening
         # as a sloped paver sill (rise/run SILL_SLOPE) up to the deep-set glass at depth SLOT_NG. W y -5.81..-3.03,
         # S x -11.19..-5.84 and +5.56..+11.11 from research A2/A3 (homography on EA150_S_AERIAL, EA151_W, LIB17_WEST);
         # E from the hi-res PHYS23 (estimate +-0.1). No slots on the N face or over the NW berm (research A3/A4).
         SLOTS=dict(E=[(-6.02, -3.56)], W=[(-5.81, -3.03)], S=[(-11.19, -5.84), (5.56, 11.11)]),
         # r02: slot head 2.48 under a 0.20 soldier course (hi-res PHYS23 E: brick starts at z 2.475; research A2). The
         # pavers run inside a ~0.42 m embrasure to the glass at z ~2.10 (research A2; the hi-res PHYS23 E lit-sill edge
         # fits glass at depth 0.42 / z 2.13; review F5: sill 2.05-2.10). Glass sill z = ZB + 0.42 * 0.86 = 2.11
         SLOT_HEAD=2.48, SLOT_NG=0.42, SILL_SLOPE=0.86,
         ZT=0.085, CW=0.36, CEIL=3.0)
E, W, S, N, T, ZW, ZB, ZS = (D[k] for k in ('E', 'W', 'S', 'N', 'T', 'ZW', 'ZB', 'ZS'))
DRF, FZ = D['DRF'], D['FZ']
GN, GS, GE, GW = N - DRF['N'], S + DRF['S'], E - DRF['E'], W + DRF['W']
HEAD = ZS - 0.06
# East uses four equal bays beside the south door, per the r03 review.
# The reviewed West, North, and South schedules retain their brick sills and piers.
SF = dict(
    E=[('door', -2.42, 0.0), ('bays', 0.0, 4.755, 4, 0.10)],
    W=[('door', -2.405, -0.185), ('bays', -0.185, 4.675, 4, 0.66)],
    N=[('bays', -8.567, -4.48, 3, 0.66), ('pier', -4.48, -3.06), ('bays', -3.06, 2.99, 4, 0.66),
       ('pier', 2.99, 4.41), ('bays', 4.41, 8.503, 3, 0.66)],
    S=[('bays', -3.72, -0.96, 2, 0.10), ('door', -0.96, 0.96), ('bays', 0.96, 3.376, 2, 0.10)])

RING = [(-8.681, 8.820), (-8.557, 6.145), (8.493, 6.146), (8.613, 8.702), (15.744, 8.669), (15.726, 4.749),
        (12.871, 4.761), (12.877, -2.420), (15.612, -2.422), (15.607, -9.854), (3.537, -9.842), (3.352, -7.213),
        (-3.743, -7.213), (-3.553, -9.995), (-15.291, -9.986), (-15.286, -2.405), (-12.676, -2.406),
        (-12.670, 4.675), (-15.476, 4.666), (-15.489, 8.796)]
# r02 (review F10): vertical control joints, full height, 0.00-0.30 m outside the opening jambs (research A7:
# WILCOX15_NE, LIB17_WEST, EA150_S_AERIAL, EA151_W, EA205_N). E per research answer 9c: prominent joint at -2.72, any
# joint at the S slot jamb is flush (-6.02), toothed running bond (no joint) above the N slot jamb
JOINTS = dict(E=[-6.02, -2.72, 4.75], W=[-5.81, -2.70, 4.68], S=[-11.40, -5.55, -3.95, 3.60, 5.25, 11.35],
              N=[-8.57, 8.50])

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
        mbR.face([fr(u0, -0.075, ZS), fr(u1, -0.075, ZS), fr(u1, DR, ZS), fr(u0, DR, ZS)],
                 M['soffit'], (0, 0, -1))
        # interior bulkhead above head
        mbS.face([fr(u0, -0.075, ZS), fr(u1, -0.075, ZS), fr(u1, -0.075, D['CEIL']), fr(u0, -0.075, D['CEIL'])],
                 PL, tuple(-x for x in dn))
        storefront2(mbF, mbG, fr, SF[key], BR, GL, dn, M)
        if key == 'E':
            # r02: brick vestibule side wall behind the S door leaf and the door decals (hi-res PHYS23 door crop)
            G.obox(mbW, fr, u0 - T, u0, -1.6, 0, 0, D['CEIL'], PL, skip=('-z', '+n'), fm={'+u': B})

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
    # Sill height follows the documented berm slope.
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
    # A 0.4 mm surface offset keeps the flush glazed-recess headers free from z-fighting.
    z1, p, length = z0 + 0.2032, -0.0004, b - a
    origin = Vector(fr(0, 0, 0))
    normal = tuple(origin - Vector(fr(0, 1, 0)))
    mb.face([fr(a, p, z0), fr(b, p, z0), fr(b, p, z1), fr(a, p, z1)],
            mat, normal, [(0, 0), (length, 0), (length, 0.2032), (0, 0.2032)])

def build_details(M, mbD):
    # Flush soldier-course heads and photographed vertical control joints.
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
        zr, zi, zf = ZT, ZCi, ZB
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
        bot = [P3(p, max(0.0, z - 0.025)) for p, z in zip(cs, zc)]
        top = [P3(p, z) for p, z in zip(cs, zc)]
        for pa, pb in ((cs[0], cs[1]), (cs[3], cs[0])):
            edge = (pb - pa).normalized()
            outward = Vector((-edge.y, edge.x))
            if outward.dot(K - RC) > 0:
                outward = -outward
            mbC.face([P3(pa, 0), P3(pb, 0), P3(pb, ZT - 0.020), P3(pa, ZT - 0.020)],
                     M['curbface'], (outward.x, outward.y, 0))
        mbL.face([top[0], top[1], top[2]], M['limestone'], (0, 0, 1))
        mbL.face([top[0], top[2], top[3]], M['limestone'], (0, 0, 1))
        ctr = RC + (d1 + d2) * (a_ / 2)
        for i in range(4):
            j = (i + 1) % 4; wv = (cs[i] + cs[j]) / 2 - ctr
            mbL.face([bot[i], bot[j], top[j], top[i]], M['limestone'], (wv.x, wv.y, 0))

