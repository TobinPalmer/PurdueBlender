# Ralph & Bettye Bailey Hall (BALY), massing_ralph_bettye_bailey_hall_406c4db: second-pass plan data.
# Pure Python (no bpy): exec'd by modular/buildings/build_massing_ralph_bettye_bailey_hall_406c4db_second_pass*.py,
# and `python <this file>` runs check_plan() as a plain-Python plan check.
# Frame: asset-local metres, +X east, +Y north; z=0 = west sidewalk (187.20 m NAVD88).
# Evidence: research/second_pass/buildings/massing_ralph_bettye_bailey_hall_406c4db/README.md (dossier) and
# RESEARCH ANSWER 2 (commit 8b55b8d0, homography-rectified schedules). Footprint = GIS FID 411 ring.
import math

# GIS FID 411 ring, clockwise, v0..v21.
V = [(1.9173, 18.3013), (1.9156, 18.9237), (7.8302, 18.9402), (7.8665, 5.9354), (13.9591, 5.9524),
     (14.0221, -16.6282), (3.855, -16.6566), (3.8539, -16.2628), (1.4168, -16.2666), (1.4179, -16.6634),
     (0.4025, -16.6663), (0.4002, -15.8408), (-2.0369, -15.8476), (-2.0346, -16.6731), (-12.2017, -16.7015),
     (-12.2647, 5.8664), (-11.1604, 5.8695), (-11.1723, 10.1367), (-12.2765, 10.121), (-12.301, 18.884),
     (-4.7609, 18.905), (-4.7592, 18.2827)]


def _y_at(a, b, x):
    return a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])


def _x_at(a, b, y):
    return a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])


# Roof-zone split points (dossier 2.3: LiDAR 1 m grid steps at x=+1.50 and y=-5.30; well edge x=+7.85).
N1 = (1.50, _y_at(V[3], V[4], 1.50))
SW1 = (1.50, -5.30)
M1 = (7.85, -5.30)
S1 = (7.85, _y_at(V[5], V[6], 7.85))
E1 = (_x_at(V[4], V[5], -5.30), -5.30)


def R(*ix):
    return [V[i] for i in ix]


# Counter-clockwise prisms. MAIN = 2-storey C-shape; LR1 = 1-storey high bay; WELL = sunken SE mechanical
# well (deck 5.45) behind a screen wall. r02: the MAIN / LR1 prism tops are the structural roof decks (10.00 /
# 7.38) under the tapered membranes of RESEARCH ANSWER 3 (ROOF_MAIN / ROOF_LR1 below; r01 used flat 10.17 / 7.53).
MAIN = R(21, 20, 19, 18, 17, 16, 15, 14, 13, 12, 11, 10, 9, 8, 7, 6) + [S1, M1, SW1, N1] + R(3, 2, 1, 0)
LR1 = [SW1, M1, E1, V[4], V[3], N1]
WELL = [S1, V[5], E1, M1]
PL = {'MAIN': MAIN, 'LR1': LR1, 'WELL': WELL}
Z_ROOF = {'MAIN': 10.00, 'LR1': 7.38, 'WELL': 5.45}
# The two south door recesses (GIS notches v10-v13, v6-v9, traced from the floor plan P3) are modelled as
# ground-storey recesses under the south canopy only: above the canopy soffit the wall runs flush.
# r03: the flush F2 wall above the canopy is seen in the lossless 2023 IGIO PNG (RESEARCH ANSWER 5, source D4,
# dossier 4.3); it carries three single F2 windows (S2_W5..S2_W7 below). The GIS south line v14-v13-v10-v9-v6-v5
# is one straight line (slope 0.0028), so the flush wall face is continuous over the notches.
MAIN_HI = R(21, 20, 19, 18, 17, 16, 15, 14, 13, 10, 9, 6) + [S1, M1, SW1, N1] + R(3, 2, 1, 0)
NOTCHES = [R(13, 10, 11, 12), R(9, 6, 7, 8)]
Z_NOTCH = 4.74
# MAIN edge ids (CCW): 0 cheek E-facing, 1 lounge N (e19), 2 lounge W (e18), 3 cheek, 4 W entrance buff (e16),
# 5 cheek, 6 long wing W (e14), 7 SW wing S (e13), 9 S vestibule (e11), 13 overhead door (e7), 15 S face (e5 west),
# 16-19 walls round LR1/well, 20 NE block E (e2), 21 logo block N (e1), 22 cheek, 23 N curtain wall buff (e21).
E_LN, E_LW, E_WE, E_LONG, E_SWS, E_VEST, E_OVH, E_NEE, E_LOGO, E_CW = 1, 2, 4, 6, 7, 9, 13, 20, 21, 23


def frame(P, i):
    a = P[i]; b = P[(i + 1) % len(P)]
    dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy)
    t = (dx / L, dy / L)
    return a, t, (t[1], -t[0]), L


def elen(w, i):
    return frame(PL[w], i)[3]


def ux(w, i, x):
    a, t, n, L = frame(PL[w], i); return (x - a[0]) / t[0]


def uy(w, i, y):
    a, t, n, L = frame(PL[w], i); return (y - a[1]) / t[1]


def pt(w, i, u, d=0.0):
    a, t, n, L = frame(PL[w], i); return (a[0] + t[0] * u + n[0] * d, a[1] + t[1] * u + n[1] * d)


def _seg(p, q):
    dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy); t = (dx / L, dy / L)
    return t, (t[1], -t[0])


def strip(pts, d0, d1):
    """Plan polygon of an open polyline band between offsets d0<d1 along the outward (right-hand) normal;
    mitred joints, square ends. pts follow the CCW building outline."""
    k = len(pts)

    def off(d):
        out = []
        for j in range(k):
            if j == 0 or j == k - 1:
                t, n = _seg(pts[0], pts[1]) if j == 0 else _seg(pts[k - 2], pts[k - 1])
                out.append((pts[j][0] + n[0] * d, pts[j][1] + n[1] * d))
            else:
                _, n0 = _seg(pts[j - 1], pts[j]); _, n1 = _seg(pts[j], pts[j + 1])
                c = 1.0 + n0[0] * n1[0] + n0[1] * n1[1]
                out.append((pts[j][0] + d * (n0[0] + n1[0]) / c, pts[j][1] + d * (n0[1] + n1[1]) / c))
        return out
    return off(d1) + off(d0)[::-1]


def inset_poly(P, ins):
    """Per-edge inward offsets (ins[i] for edge i, negative = outward). Collinear edges with different
    insets produce a perpendicular step."""
    n = len(P); out = []
    for i in range(n):
        j = (i - 1) % n
        a0, t0, n0, _ = frame(P, j); a1, t1, n1, _ = frame(P, i)
        p = P[i]
        cr = t0[0] * t1[1] - t0[1] * t1[0]
        if abs(cr) < 1e-4:
            out.append((p[0] - n0[0] * ins[j], p[1] - n0[1] * ins[j]))
            if abs(ins[j] - ins[i]) > 1e-9:
                out.append((p[0] - n1[0] * ins[i], p[1] - n1[1] * ins[i]))
            continue
        q0 = (a0[0] - n0[0] * ins[j], a0[1] - n0[1] * ins[j])
        q1 = (a1[0] - n1[0] * ins[i], a1[1] - n1[1] * ins[i])
        dx, dy = q1[0] - q0[0], q1[1] - q0[1]
        s = (dx * t1[1] - dy * t1[0]) / cr
        out.append((q0[0] + s * t0[0], q0[1] + s * t0[1]))
    return out


# ---------------------------------------------------------------- opening schedules
OPENINGS = []


def _add(w, i, kind, ua, ub, zb, zt, cols=(), rows=(), **kw):
    OPENINGS.append(dict(wing=w, edge=i, kind=kind, u0=min(ua, ub), u1=max(ua, ub), zb=zb, zt=zt,
                         cols=tuple(cols), rows=tuple(rows), **kw))


F1L = (1.28, 3.90, (1.68, 3.45))     # lounge F1 (on watertable cap; no separate sill)
F2L = (5.90, 7.96, (6.38, 7.50))     # lounge F2 (stone sill 5.81-5.90)
F1P = (2.31, 3.75, (3.37,))          # punched F1, transom 0.38 below head
F2P = (6.36, 7.80, (7.42,))
for x0, x1 in ((-11.31, -9.35), (-7.52, -5.56)):            # N lounge e19 (P4 homography)
    for zb, zt, rows in (F1L, F2L):
        _add('MAIN', E_LN, 'win', ux('MAIN', E_LN, x0), ux('MAIN', E_LN, x1), zb, zt, (0.39, 1.57), rows, sill=zb > 2)
for y0, y1, cols in ((16.25, 18.23, (0.40, 1.58)), (14.08, 15.14, ()), (10.97, 12.95, (0.40, 1.58))):  # W lounge e18
    for zb, zt, rows in (F1L, F2L):
        _add('MAIN', E_LW, 'win', uy('MAIN', E_LW, y0), uy('MAIN', E_LW, y1), zb, zt, cols, rows, sill=zb > 2)
for y0, y1 in ((3.85, 5.02), (1.45, 2.62), (-2.30, -1.12), (-4.73, -3.55), (-8.43, -7.25), (-10.85, -9.65)):
    for zb, zt, rows in (F1P, F2P):                          # long wing W e14 (P1 homography)
        _add('MAIN', E_LONG, 'win', uy('MAIN', E_LONG, y0), uy('MAIN', E_LONG, y1), zb, zt, (), rows, sill=True)
# SW wing S e13: r03 positions from the lean-corrected D4 PNG (ANSWER 5; r02 used the P3 ticks -9.87/-8.93,
# -8.65/-7.71, -4.96/-4.02, -3.71/-2.77). Pair 2 moved ~0.67 m west, so F1 S_W4 clears the canopy edge x = -3.45.
for x0, x1 in ((-9.68, -8.74), (-8.46, -7.52), (-5.63, -4.69), (-4.38, -3.44)):
    for zb, zt, rows in (F1P, F2P):
        _add('MAIN', E_SWS, 'win', ux('MAIN', E_SWS, x0), ux('MAIN', E_SWS, x1), zb, zt, (), rows, sill=True)
# r03: S2_W5..S2_W7, single F2 office windows above the S canopy (ANSWER 5 / D4, +-0.15 m; 1.18 x 1.44, 1 column x
# 2 rows, cast-stone sill, soldier lintel, like the other punched windows). Each sits on the MAIN edge where it
# starts (e13 = edge 7, pier v10-v9 = edge 11, e5 west = edge 15) and may run past that edge's notch corner along
# the straight south line ('flush'); part 2 cuts the same pockets into the notch infill above Z_NOTCH.
# The stair end x 5.16..7.85 has no window (D4).
S2_WINDOWS = ((-2.72, -1.54, E_SWS), (1.34, 2.52, 11), (3.98, 5.16, 15))
for x0, x1, _e in S2_WINDOWS:
    _add('MAIN', _e, 'win', ux('MAIN', _e, x0), ux('MAIN', _e, x1), F2P[0], F2P[1], (), F2P[2], sill=True,
         flush=True)
for y0, y1 in ((3.26, 4.56), (1.52, 2.81), (-0.23, 1.07), (-1.97, -0.68)):         # E e4 LR1 (P3 plan; heights est.)
    _add('LR1', 2, 'win', uy('LR1', 2, y0), uy('LR1', 2, y1), F1P[0], F1P[1], (), F1P[2], sill=True)
_add('LR1', 2, 'door', uy('LR1', 2, -4.69), uy('LR1', 2, -3.72), 0.18, 2.33)        # E_D1 (P3)
_add('WELL', 1, 'door', uy('WELL', 1, -11.15), uy('WELL', 1, -10.17), 0.18, 2.33)   # E_D2 (P3)
_add('MAIN', E_WE, 'storefront', uy('MAIN', E_WE, 9.58), uy('MAIN', E_WE, 6.43), 0.62, 3.90,
     (0.665, 1.575, 2.485), (2.82, 3.36), leaves=((0.665, 1.575), (1.575, 2.485)), leaf_top=2.82)
_L = elen('MAIN', E_CW); _seq = [0.50, 1.05] * 4 + [0.50]; _s = (_L - 0.02) / sum(_seq)
_cw_cols = []
for _k in range(len(_seq) - 1):
    _cw_cols.append(sum(_seq[:_k + 1]) * _s)
# N curtain wall transoms: RESEARCH ANSWER 2 rows plus the low transom level with the watertable cap (1.25),
# seen in the native-resolution P4 crop (r01 matched-view check; RESEARCH REQUEST 4).
CW_ROWS = (1.25, 1.68, 3.47, 3.92, 6.03, 6.45, 7.56)
_add('MAIN', E_CW, 'cw', 0.01, _L - 0.01, 0.62, 8.01, _cw_cols, CW_ROWS)
_L = elen('MAIN', E_VEST)
_add('MAIN', E_VEST, 'glassdoor', _L / 2 - 0.925, _L / 2 + 0.925, 0.18, 3.03, (0.925,), (2.38,),
     leaves=((0.0, 0.925), (0.925, 1.85)), leaf_top=2.38)
_L = elen('MAIN', E_OVH)
_add('MAIN', E_OVH, 'overhead', _L / 2 - 1.20, _L / 2 + 1.20, 0.18, 3.23)

# ---------------------------------------------------------------- trim runs (CCW polylines)
VEST = [o for o in OPENINGS if o['kind'] == 'glassdoor'][0]
RUN_A = R(21, 20, 19, 18, 17)                                         # red parapet/frieze, NW
RUN_B = R(16, 15, 14, 13, 10, 9, 6) + [S1, M1, SW1, N1] + R(3, 2, 1, 0)       # straight over the notches
RUN_LR1 = [M1, E1, V[4], V[3]]                                         # LR1 parapet incl. well divider
RUN_WELL = [S1, V[5], E1]                                              # well screen wall
RUN_1ST = [S1, V[5], V[4], V[3]]                                       # 1-storey frieze bands
BUFF_RUNS = [R(17, 16), R(0, 21)]                                      # buff copings (e16, e21)


def _e4(y):
    return (_x_at(V[4], V[5], y), y)


WT_RUNS = [R(21, 20, 19, 18, 17),
           R(16, 15, 14, 13, 12) + [pt('MAIN', E_VEST, VEST['u0'])],
           [pt('MAIN', E_VEST, VEST['u1'])] + R(11, 10, 9, 8),
           R(7, 6, 5) + [_e4(-11.15)],
           [_e4(-10.17), _e4(-4.69)],
           [_e4(-3.72)] + R(4, 3, 2, 1, 0)]
Z_WT, Z_WT_CAP = 1.15, 1.25                      # buff watertable body / cast-stone cap top (dossier 3)
Z_PAR, Z_COP = 10.48, 10.64                      # red parapet top / coping top (LiDAR 10.64)
Z_PAR1, Z_COP1 = 7.84, 8.00                      # 1-storey parapet / coping (LiDAR 8.00)
Z_BUFF_COP = (10.03, 10.20)                      # buff coping (measured top 10.19; +1 cm over membrane)
BANDS_MAIN = ((9.15, 9.36), (9.56, 9.77))        # twin cast-stone friezes (3 homographies, +-0.02)
BANDS_1ST = ((6.51, 6.72), (6.92, 7.13))         # same stack below the 8.00 coping (dossier 3)
MEMBRANE_POLY = {'MAIN': MAIN_HI, 'LR1': LR1, 'WELL': WELL}
MEMBRANE = {'MAIN': [0.28] * len(MAIN_HI), 'LR1': [-0.01, 0.28, 0.28, 0.28, -0.01, -0.01],
            'WELL': [0.28, 0.28, -0.01, -0.01]}
BUFF_BOXES = [((-11.40, -10.85), (5.88, 10.12)), ((-4.75, 1.91), (18.0, 18.55))]   # e16, e21 face centres

# ---------------------------------------------------------------- red brick colour (part 2 materials)
# r03: linear albedo, per-brick variation and Principled 'Specular IOR Level' of the red brick and soldier course.
# Estimate from a two-material fit of the r01 matched views (change_log r03): with the default specular 0.5 the
# shaded N / W walls pick up a blue sky sheen (r01 shaded linear b/g 0.95-0.97, photos 0.64-0.88). The r03 job
# renders calibration swatches (tools/render_swatches.py) so r04 can correct these from measurements.
RED_BRICK = (0.384, 0.144, 0.078)
RED_VAR = 0.20
BRICK_SPEC = 0.25

# ---------------------------------------------------------------- tapered roofs (RESEARCH ANSWER 3, D3 LiDAR)
# MAIN membrane: perimeter 10.19 (1 cm under the buff coping top 10.20), drains N / S at 10.03, cricket ridge on
# y = 2.10 from x -6.30 to the east parapet (x 1.22), both ends 10.22. LR1: perimeter 7.58, one drain at 7.40.
ROOF_MAIN = dict(perim=10.19, ridge_y=2.10, ridge_x0=-6.30, ridge_z=10.22,
                 drains=((-2.70, 11.00, 10.03), (-2.40, -6.80, 10.03)))
ROOF_LR1 = dict(perim=7.58, drains=((8.60, 1.50, 7.40),))
DRAIN_R, DRAIN_DOME = 0.20, 0.11            # drain ring radius / dome radius (estimate; not visible in sources)


def _area(P):
    return 0.5 * sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))


def _orient(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _inside_pt(p, P):
    c = False
    for i in range(len(P)):
        (x0, y0), (x1, y1) = P[i][:2], P[(i + 1) % len(P)][:2]
        if (y0 > p[1]) != (y1 > p[1]) and p[0] < x0 + (p[1] - y0) * (x1 - x0) / (y1 - y0):
            c = not c
    return c


def _fan(P, d, label):
    """Triangulate the CCW polygon P [(x, y, z)] as a fan from the drain d (x, y, z). A vertex hidden behind a
    nearer neighbour (seen from d) is first clipped as an ear; any other failure raises (fail closed)."""
    P = list(P); tris = []
    for _ in range(len(P)):
        bad = None
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]
            if _orient(d, a, b) <= 1e-6:
                da = math.hypot(a[0] - d[0], a[1] - d[1]); db = math.hypot(b[0] - d[0], b[1] - d[1])
                bad = i if da > db else (i + 1) % len(P)
                break
        if bad is None:
            break
        a, b, c = P[bad - 1], P[bad], P[(bad + 1) % len(P)]
        if _orient(a, b, c) <= 1e-6:
            raise ValueError('%s: hidden vertex %s is not convex' % (label, b[:2]))
        for q in P:
            if q not in (a, b, c) and min(_orient(a, b, q), _orient(b, c, q), _orient(c, a, q)) >= -1e-9:
                raise ValueError('%s: ear at %s contains vertex %s' % (label, b[:2], q[:2]))
        tris.append((a, b, c)); del P[bad]
    else:
        raise ValueError('%s: ear clipping did not converge' % label)
    if not _inside_pt(d, P):
        raise ValueError('%s: drain %s outside its catchment' % (label, d[:2]))
    return tris + [(d, P[i], P[(i + 1) % len(P)]) for i in range(len(P))], len(tris)


def roof_main():
    """MAIN membrane (inset MAIN_HI): boundary ring with the two ridge-line crossings inserted, split into the
    north / south catchments along y = ridge_y (via the interior ridge end W), each fanned from its drain."""
    R = ROOF_MAIN; zp, yr = R['perim'], R['ridge_y']
    P = [(x, y, zp) for x, y in inset_poly(MEMBRANE_POLY['MAIN'], MEMBRANE['MAIN'])]
    if any(abs(p[1] - yr) < 1e-6 for p in P):
        raise ValueError('MAIN membrane vertex on the ridge line')
    cross = [i for i in range(len(P)) if (P[i][1] - yr) * (P[(i + 1) % len(P)][1] - yr) < 0]
    if len(cross) != 2:
        raise ValueError('MAIN membrane crosses the ridge line %d times' % len(cross))
    ring, idx = [], {}
    for i, p in enumerate(P):
        ring.append(p)
        if i in cross:
            q = P[(i + 1) % len(P)]
            x = _x_at(p, q, yr)
            key = 'E' if q[1] > p[1] else 'W'
            if key in idx:
                raise ValueError('MAIN ridge crossings run the same way')
            idx[key] = len(ring)
            ring.append((x, yr, R['ridge_z'] if key == 'E' else zp))
    e, w = idx['E'], idx['W']
    W = (R['ridge_x0'], yr, R['ridge_z'])
    if not ring[w][0] < W[0] < ring[e][0] or not _inside_pt(W, ring):
        raise ValueError('ridge end W not between the crossings')
    north = (ring[e:w + 1] if e < w else ring[e:] + ring[:w + 1]) + [W]
    south = (ring[w:e + 1] if w < e else ring[w:] + ring[:e + 1]) + [W]
    tris, ears = [], 0
    for nm, part in (('MAIN north', north), ('MAIN south', south)):
        if _area(part) <= 0:
            raise ValueError(nm + ' catchment not CCW')
        dr = [d for d in R['drains'] if _inside_pt(d, part)]
        if len(dr) != 1:
            raise ValueError('%s catchment holds %d drains' % (nm, len(dr)))
        t, k = _fan(part, dr[0], nm); tris += t; ears += k
    return dict(ring=ring, tris=tris, ears=ears, area=_area(P), drains=R['drains'])


def roof_lr1():
    R = ROOF_LR1
    P = [(x, y, R['perim']) for x, y in inset_poly(MEMBRANE_POLY['LR1'], MEMBRANE['LR1'])]
    tris, ears = _fan(P, R['drains'][0], 'LR1')
    return dict(ring=P, tris=tris, ears=ears, area=_area(P), drains=R['drains'])


def check_roof(r, nm, zr, verbose):
    errs = []
    s = sum(_area(t) for t in r['tris'])
    if abs(s - r['area']) > 1e-6 * r['area']:
        errs.append('%s triangles cover %.4f of %.4f m2' % (nm, s, r['area']))
    if min(_area(t) for t in r['tris']) <= 0:
        errs.append(nm + ' has a non-CCW triangle')
    zs = [p[2] for t in r['tris'] for p in t]
    if min(zs) <= zr + 0.01:
        errs.append('%s membrane %.3f too close to the deck %.2f' % (nm, min(zs), zr))
    if verbose:
        print('%s roof: %d triangles (%d flat ears), area %.2f m2, z %.3f..%.3f, ring %d'
              % (nm, len(r['tris']), r['ears'], s, min(zs), max(zs), len(r['ring'])))
    return errs


def check_plan(verbose=True):
    errs = []
    for k, o in enumerate(OPENINGS):
        L = elen(o['wing'], o['edge']); m = 0.009 if o['kind'] == 'cw' else 0.015
        if o.get('flush'):
            # r03 flush F2 windows: on the straight south line between v14 and S1, above the notch infill base,
            # and no window edge within 0.05 m of a notch corner (no boolean slivers)
            xa, xb = pt(o['wing'], o['edge'], o['u0'])[0], pt(o['wing'], o['edge'], o['u1'])[0]
            corners = [V[i][0] for i in (13, 10, 9, 6)]
            if o['wing'] != 'MAIN' or o['u0'] < m or not V[14][0] + 0.5 < xa < xb < S1[0] - 0.5 \
                    or o['zb'] < Z_NOTCH + 1.0 or any(abs(c - xe) < 0.05 for c in corners for xe in (xa, xb)):
                errs.append('flush opening %d bad: x %.3f-%.3f z %.2f' % (k, xa, xb, o['zb']))
        elif o['u0'] < m or o['u1'] > L - m or o['zt'] <= o['zb']:
            errs.append('opening %d %s off edge: u %.3f-%.3f L %.3f' % (k, o['kind'], o['u0'], o['u1'], L))
        for c in o['cols']:
            if not 0.05 < c < o['u1'] - o['u0'] - 0.05:
                errs.append('opening %d col %.3f outside' % (k, c))
        for r in o['rows']:
            if not o['zb'] + 0.05 < r < o['zt'] - 0.05:
                errs.append('opening %d row %.3f outside' % (k, r))
        for j, q in enumerate(OPENINGS[:k]):
            if (q['wing'], q['edge']) == (o['wing'], o['edge']) and q['zb'] < o['zt'] and o['zb'] < q['zt'] \
                    and q['u0'] < o['u1'] + 0.10 and o['u0'] < q['u1'] + 0.10:
                errs.append('openings %d and %d overlap' % (j, k))
    for nm, P in list(PL.items()) + [('MAIN_HI', MAIN_HI)] + [('NOTCH%d' % k, q) for k, q in enumerate(NOTCHES)]:
        a = 0.5 * sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))
        if a <= 0:
            errs.append(nm + ' not CCW')
        if verbose:
            print('%s area %.2f m2, %d edges' % (nm, a, len(P)))
    errs += check_roof(roof_main(), 'MAIN', Z_ROOF['MAIN'], verbose)
    errs += check_roof(roof_lr1(), 'LR1', Z_ROOF['LR1'], verbose)
    if not Z_ROOF['MAIN'] < Z_BUFF_COP[0] < ROOF_MAIN['perim'] < Z_BUFF_COP[1]:
        errs.append('buff coping does not cover the MAIN membrane edge')
    if verbose:
        for o in OPENINGS:
            print('%-4s e%-2d %-10s u %6.3f-%6.3f  z %.2f-%.2f cols %s rows %s' % (
                o['wing'], o['edge'], o['kind'], o['u0'], o['u1'], o['zb'], o['zt'],
                ','.join('%.3f' % c for c in o['cols']), o['rows']))
        print('openings', len(OPENINGS), 'errors', errs)
    return errs


if __name__ == '__main__' and 'BID' not in globals():      # plain-Python check only, never inside the builder
    e = check_plan()
    print('WELL deck', [(round(x, 3), round(y, 3)) for x, y in inset_poly(MEMBRANE_POLY['WELL'], MEMBRANE['WELL'])])
    for nm, r in (('MAIN', roof_main()), ('LR1', roof_lr1())):
        for t in r['tris']:
            print(nm, 'tri', [(round(p[0], 2), round(p[1], 2), round(p[2], 3)) for p in t], 'area %.3f' % _area(t))
    raise SystemExit(1 if e else 0)
