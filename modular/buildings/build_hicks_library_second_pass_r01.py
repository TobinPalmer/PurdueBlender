# Hicks Library (hicks_library) second-pass builder, exterior-only mode.
# Usage: blender -b <base .blend sha 3fc4a157...> --python build_hicks_library_second_pass.py -- OUT.blend LOG.json [overrides.json]
# Geometry is authored in the lidar "box" frame (faces axis-aligned) and mapped to asset-local by rot3 (+0.38 deg).
import bpy, sys, os, json, math, hashlib, traceback
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_hicks_library_sp_geo_r01 as G
import build_hicks_library_sp_mats_r01 as MT

ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT, LOGP = ARGV[0], ARGV[1]
OVR = json.load(open(ARGV[2])) if len(ARGV) > 2 else {}
BASE_SHA = '3fc4a157b3ee6ce863edcb74155c1463706f75e7b7fb9170e2849b25cde48cf0'
LOG = {'builder': 'build_hicks_library_second_pass.py', 'revision': OVR.get('revision', 'r01'), 'overrides': OVR,
       'deleted': [], 'missing': [], 'collections_removed': [], 'collections_kept': [], 'created': [],
       'cameras': [], 'clamps': {}, 'notes': []}

P = dict(brick_c1=(0.20, 0.076, 0.054), brick_c2=(0.165, 0.061, 0.045), brick_mortar=(0.20, 0.16, 0.13),
         paver_c0=(0.58, 0.29, 0.18), paver_c1=(0.72, 0.39, 0.25), paver_mortar=(0.66, 0.60, 0.50),
         conc_c1=(0.43, 0.40, 0.35), conc_c2=(0.40, 0.37, 0.33), conc_joint=(0.22, 0.21, 0.19),
         lawn_c0=(0.047, 0.060, 0.0025), lawn_c1=(0.10, 0.12, 0.004), soil=(0.12, 0.08, 0.05),
         membrane=(0.61, 0.61, 0.58), bronze=(0.03, 0.021, 0.015), fascia=(0.06, 0.05, 0.04),
         soffit=(0.52, 0.44, 0.31), limestone=(0.58, 0.51, 0.40), plaster=(0.55, 0.53, 0.50),
         floor=(0.25, 0.25, 0.25), core=(0.45, 0.43, 0.40), panel_strength=1.5)
for k, v in OVR.get('P', {}).items():
    P[k] = tuple(v) if isinstance(v, list) else v

D = dict(E=13.13, W=-13.08, S=-7.55, N=6.35, T=0.35, ZW=4.75, ZB=1.75, ZC=0.08, ZS=2.40, DR=1.60,
         NX=(-8.567, 8.503), SX=(-3.72, 3.376), EY=(-2.42, 4.755), WY=(-2.405, 4.675),
         DOOR=dict(N=-0.035, S=-0.05, E=1.95, W=-1.2), PIERS=(3.37, -3.44), PIER=0.55,
         EOPEN=(-5.95, -3.60, 1.88, 2.64), CW=0.36, CEIL=3.0, FASCIA=0.10)
for k, v in OVR.get('D', {}).items():
    D[k] = tuple(v) if isinstance(v, list) else v
E, W, S, N, T, ZW, ZB, ZC, ZS, DR = (D[k] for k in ('E', 'W', 'S', 'N', 'T', 'ZW', 'ZB', 'ZC', 'ZS', 'DR'))
GN, GS, GE, GW = N - DR, S + DR, E - DR, W + DR
HEAD = ZS - 0.06
FZ = ZS + D['FASCIA']   # top of the dark fascia band = underside of the brick lintel

RING = [(-8.681, 8.820), (-8.557, 6.145), (8.493, 6.146), (8.613, 8.702), (15.744, 8.669), (15.726, 4.749),
        (12.871, 4.761), (12.877, -2.420), (15.612, -2.422), (15.607, -9.854), (3.537, -9.842), (3.352, -7.213),
        (-3.743, -7.213), (-3.553, -9.995), (-15.291, -9.986), (-15.286, -2.405), (-12.676, -2.406),
        (-12.670, 4.675), (-15.476, 4.666), (-15.489, 8.796)]
SITE = (-20.2, 20.2, -14.7, 14.85)
PAVE = [(-8.80, 8.73, GN, 10.0), (-20.2, 20.2, 10.0, 14.85), (GE, 15.7, -2.52, 4.855), (15.7, 20.2, -2.4, 4.9),
        (-15.3, GW, -2.505, 4.775), (-20.2, -15.3, -2.35, -0.6), (-3.82, 3.60, -10.05, GS), (-5.7, 5.6, -14.7, -10.05)]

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
    wb(W, nx0, N - T, N, 0, ZW, '+y', '-y', full); wb(nx1, E, N - T, N, 0, ZW, '+y', '-y', full)
    wb(nx0, nx1, N - T, N, FZ, ZW, '+y', '-y', lint)
    wb(W, sx0, S, S + T, 0, ZW, '-y', '+y', full); wb(sx1, E, S, S + T, 0, ZW, '-y', '+y', full)
    wb(sx0, sx1, S, S + T, FZ, ZW, '-y', '+y', lint)
    o0, o1, oz0, oz1 = D['EOPEN']
    wb(E - T, E, S + T, o0, 0, ZW, '+x', '-x', full)
    wb(E - T, E, o0, o1, 0, oz0, '+x', '-x', ('-z', '-y', '+y'))
    wb(E - T, E, o0, o1, oz1, ZW, '+x', '-x', ('+z', '-y', '+y'))
    wb(E - T, E, o1, ey0, 0, ZW, '+x', '-x', full)
    wb(E - T, E, ey0, ey1, FZ, ZW, '+x', '-x', lintY)
    wb(E - T, E, ey1, N - T, 0, ZW, '+x', '-x', full)
    wb(W, W + T, S + T, wy0, 0, ZW, '-x', '+x', full)
    wb(W, W + T, wy0, wy1, FZ, ZW, '-x', '+x', lintY)
    wb(W, W + T, wy1, N - T, 0, ZW, '-x', '+x', full)
    h = D['PIER'] / 2
    for pc in D['PIERS']:
        G.box(mbW, pc - h, pc + h, N - D['PIER'], N, 0, ZS, B, skip=('+z', '-z'))

def build_recess(M, mbW, mbF, mbG, mbR, mbS):
    B, PL, BR, GL = M['brick'], M['plaster'], M['bronze'], M['glass']
    for key in ('N', 'S', 'E', 'W'):
        fr = FR[key]; u0, u1 = SPAN[key]; c = D['DOOR'][key]; dn = dn_of(fr)
        # return walls (brick toward recess, plaster inside)
        G.obox(mbW, fr, u0 - T, u0, 0, DR - T, 0, D['CEIL'], PL, skip=('+n', '-z'), fm={'+u': B})
        G.obox(mbW, fr, u1, u1 + T, 0, DR - T, 0, D['CEIL'], PL, skip=('+n', '-z'), fm={'-u': B})
        # fascia + soffit
        G.obox(mbR, fr, u0, u1, DR - 0.15, DR + 0.01, ZS, FZ, M['fascia'], skip=('-n', '-u', '+u'))
        mbR.face([fr(u0, -0.075, ZS), fr(u1, -0.075, ZS), fr(u1, DR - 0.15, ZS), fr(u0, DR - 0.15, ZS)],
                 M['soffit'], (0, 0, -1))
        # interior bulkhead above head
        mbS.face([fr(u0, -0.075, ZS), fr(u1, -0.075, ZS), fr(u1, -0.075, D['CEIL']), fr(u0, -0.075, D['CEIL'])],
                 PL, tuple(-x for x in dn))
        storefront(mbF, mbG, fr, u0, u1, c, BR, GL, dn)

def gquad(mbG, fr, ua, ub, za, zb, GL, dn, n=0.0):
    mbG.face([fr(ua, n, za), fr(ub, n, za), fr(ub, n, zb), fr(ua, n, zb)], GL, dn)

def storefront(mbF, mbG, fr, u0, u1, c, BR, GL, dn):
    d0, d1 = c - 0.96, c + 0.96
    G.obox(mbF, fr, u0, u1, -0.075, 0.075, HEAD, ZS, BR, skip=('+z',))
    for s0, s1 in ((u0, d0), (d1, u1)):
        L = s1 - s0
        if L < 0.02:
            continue
        G.obox(mbF, fr, s0, s1, -0.075, 0.075, 0.0, 0.10, BR, skip=('-z',))
        nb = max(1, int(round(L / 1.5)))
        for k in range(1, nb):
            e = s0 + L * k / nb
            G.obox(mbF, fr, e - 0.025, e + 0.025, -0.075, 0.075, 0.10, HEAD, BR, skip=('-z', '+z'))
        if abs(s0 - u0) < 1e-6:
            G.obox(mbF, fr, u0, u0 + 0.05, -0.075, 0.075, 0.10, HEAD, BR, skip=('-z', '+z', '-u'))
        if abs(s1 - u1) < 1e-6:
            G.obox(mbF, fr, u1 - 0.05, u1, -0.075, 0.075, 0.10, HEAD, BR, skip=('-z', '+z', '+u'))
        gquad(mbG, fr, s0, s1, 0.10, HEAD, GL, dn)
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

def build_east_opening(M, mbF, mbG, mbS):
    o0, o1, z0, z1 = D['EOPEN']; BR = M['bronze']; xg = E - 0.22   # deep-set, reads as a dark recess (PHYS23)
    mbG.face([(xg, o0, z0), (xg, o1, z0), (xg, o1, z1), (xg, o0, z1)], M['glass'], (1, 0, 0))
    xa, xb = xg - 0.02, xg + 0.02
    G.box(mbF, xa, xb, o0, o1, z0, z0 + 0.05, BR, skip=('-z',))
    G.box(mbF, xa, xb, o0, o1, z1 - 0.05, z1, BR, skip=('+z',))
    G.box(mbF, xa, xb, o0, o0 + 0.05, z0 + 0.05, z1 - 0.05, BR, skip=('-y', '-z', '+z'))
    G.box(mbF, xa, xb, o1 - 0.05, o1, z0 + 0.05, z1 - 0.05, BR, skip=('+y', '-z', '+z'))
    xb2 = E - T - 0.03
    mbS.face([(xb2, o0, z0), (xb2, o1, z0), (xb2, o1, z1), (xb2, o0, z1)], M['dark'], (1, 0, 0))

def build_roof(M, mbC, mbM):
    BR = M['bronze']; cw = D['CW']; z1 = ZW + 0.05
    G.box(mbC, W - 0.02, E + 0.02, N - cw, N + 0.02, ZW, z1, BR, skip=('-z',))
    G.box(mbC, W - 0.02, E + 0.02, S - 0.02, S + cw, ZW, z1, BR, skip=('-z',))
    G.box(mbC, E - cw, E + 0.02, S + cw, N - cw, ZW, z1, BR, skip=('-z', '-y', '+y'))
    G.box(mbC, W - 0.02, W + cw, S + cw, N - cw, ZW, z1, BR, skip=('-z', '-y', '+y'))
    G.box(mbC, W - 0.02, E + 0.02, N, N + 0.02, ZW - 0.07, ZW, BR, skip=('-y', '+z'))
    G.box(mbC, W - 0.02, E + 0.02, S - 0.02, S, ZW - 0.07, ZW, BR, skip=('+y', '+z'))
    G.box(mbC, E, E + 0.02, S, N, ZW - 0.07, ZW, BR, skip=('-x', '+z', '-y', '+y'))
    G.box(mbC, W - 0.02, W, S, N, ZW - 0.07, ZW, BR, skip=('+x', '+z', '-y', '+y'))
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
        P3 = G.P3
        s1 = [P3(F1, ZB), P3(K, ZB), P3(CI, ZC), P3(I1, ZC)]
        s2 = [P3(K, ZB), P3(F2, ZB), P3(I2, ZC), P3(CI, ZC)]
        mbP.face(s1, M['berm'], (0, 0, 1)); mbP.face(s2, M['berm'], (0, 0, 1))
        log.append({'berm': ''.join(Kn), 'F1': tuple(round(c, 3) for c in F1), 'F2': tuple(round(c, 3) for c in F2),
                    'CI': tuple(round(c, 3) for c in CI), 'run1': round((I1 - F1).length, 3),
                    'run2': round((I2 - F2).length, 3)})
        # curb tops with soldier UVs + outer sides
        for (pa, pb, pc_, pd) in ((R1, RC, CI, I1), (RC, R2, I2, CI)):
            dv = (pb - pa).normalized(); pr = Vector((-dv.y, dv.x))
            if (K - pa).dot(pr) < 0:
                pr = -pr
            pts = [pa, pb, pc_, pd]
            uv = [((p - pa).dot(dv), (p - pa).dot(pr)) for p in pts]
            mbC.face([P3(p, ZC) for p in pts], M['soldier'], (0, 0, 1), uv)
            out = tuple(-pr) + (0,)
            mbC.face([P3(pa, 0.0), P3(pb, 0.0), P3(pb, ZC), P3(pa, ZC)], M['soldier'], (out[0], out[1], 0))
        # hip bands
        k3 = Vector(P3(K, ZB)); c3 = Vector(P3(CI, ZC)); hv = c3 - k3; hl = hv.length; hd = hv / hl
        for sl, Fp in ((s1, F1), (s2, F2)):
            n = G.newell([Vector(p) for p in sl]).normalized()
            if n.z < 0:
                n = -n
            a = n.cross(hd).normalized()
            if a.dot(Vector(P3(Fp, ZB)) - k3) < 0:
                a = -a
            off = n * 0.008; hw = 0.21
            q = [k3 + off, c3 + off, c3 + a * hw + off, k3 + a * hw + off]
            mbH.face([tuple(p) for p in q], M['hipband'], tuple(n), [(0, 0), (hl, 0), (hl, hw), (0, hw)])
        # cheek walls on L1 and L2 (0.3 thick toward K)
        for (Fp, Ip, Rp) in ((F1, I1, R1), (F2, I2, R2)):
            dv = (Rp - Fp).normalized(); pr = Vector((-dv.y, dv.x))
            if (K - Fp).dot(pr) < 0:
                pr = -pr
            Ip0 = Ip; zt1, zt2 = ZC + 0.05, ZB + 0.05
            for side, off, want in ((0, 0.0, -pr), (1, 0.3, pr)):
                f, i_, r = Fp + pr * off, Ip0 + pr * off, Rp + pr * off
                w3 = (want.x, want.y, 0)
                mbK.face([P3(f, -0.1), P3(i_, -0.1), P3(i_, zt1), P3(f, zt2)], M['brick'], w3)
                mbK.face([P3(i_, -0.1), P3(r, -0.1), P3(r, zt1), P3(i_, zt1)], M['brick'], w3)
            f2_, i2_, r2_ = Fp + pr * 0.3, Ip0 + pr * 0.3, Rp + pr * 0.3
            mbK.face([P3(Rp, zt1), P3(Ip0, zt1), P3(i2_, zt1), P3(r2_, zt1)], M['brick'], (0, 0, 1))
            mbK.face([P3(Ip0, zt1), P3(Fp, zt2), P3(f2_, zt2), P3(i2_, zt1)], M['brick'], (0, 0, 1))
            mbK.face([P3(Rp, -0.1), P3(r2_, -0.1), P3(r2_, zt1), P3(Rp, zt1)], M['brick'], (dv.x, dv.y, 0))
        # limestone hip-toe cap (PHYS23 toe zoom): kite footprint on the curb corner, ridge continues the hip
        d1 = (R1 - RC).normalized(); d2 = (R2 - RC).normalized(); a_ = 0.20
        cs = [RC, RC + d1 * a_, RC + (d1 + d2) * a_, RC + d2 * a_]
        bot = [P3(p, -0.02) for p in cs]; top = [P3(p, z) for p, z in zip(cs, (0.10, 0.10, 0.13, 0.10))]
        mbL.face([top[0], top[1], top[2]], M['limestone'], (0, 0, 1))
        mbL.face([top[0], top[2], top[3]], M['limestone'], (0, 0, 1))
        ctr = RC + (d1 + d2) * (a_ / 2)
        for i in range(4):
            j = (i + 1) % 4; wv = (cs[i] + cs[j]) / 2 - ctr
            mbL.face([bot[i], bot[j], top[j], top[i]], M['limestone'], (wv.x, wv.y, 0))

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
    build_walls(M, mbW); build_recess(M, mbW, mbF, mbG, mbR, mbS); build_east_opening(M, mbF, mbG, mbS)
    build_roof(M, mbC, mbM); berm_log = []; build_berms(M, mbP, mbH, mbCu, mbK, mbL, berm_log)
    build_site(M, mbPl, mbLa, mbPa); LOG['ceiling_panels'] = build_support(M, mbFl, mbCe, mbCo)
    LOG['berms'] = berm_log
    for mb in (mbW, mbF, mbG, mbR, mbC, mbM, mbP, mbH, mbCu, mbK, mbL):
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
