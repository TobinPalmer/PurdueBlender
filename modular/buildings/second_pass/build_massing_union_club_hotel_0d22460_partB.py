"""Union Club Hotel second pass, builder part B (research-local metres, z = 0 at grade).

Middle block (+ NE front-gable bay, west step-out), the tower with its flat coped parapet and
carved panels, limestone oriel, the two mansards
(south range eave 10.2 / top 12.4, middle block eave 10.4 / top 12.8, per LiDAR) and the
louvred gablet dormers seen in MARR-EXT-02 (positions lean-corrected from the Esri aerial).
"""
import math
import bmesh

F1, F2, F3 = (1.0, 1.9), (4.2, 1.8), (7.3, 1.65)
FLOORS = (F1, F2, F3)
XE = 30.62                                   # middle block east wall line

MID = [(14.2, 40.85), (24.5, 40.85), (24.5, 47.3), (XE, 47.3), (XE, 76.95), (14.13, 76.95)]
TOWER = [(24.5, 40.85), (30.67, 40.85), (30.67, 47.3), (24.5, 47.3)]
ORIEL = [(30.6, 42.47), (32.17, 43.51), (32.17, 45.11), (30.6, 46.15)]
M_SOUTH = [(4.71, 0.41), (14.5, 0.43), (14.5, 8.76), (21.35, 8.76), (21.35, 40.85), (14.2, 40.85),
           (14.2, 44.16), (8.83, 44.16), (8.85, 41.52), (5.24, 41.57), (5.22, 8.76), (4.71, 8.76)]
M_MID = [(14.2, 40.85), (21.35, 40.85), (24.5, 40.85), (24.5, 47.3), (XE, 47.3), (XE, 76.95),
         (14.13, 76.95)]
# tower parapet carved panels / strips: (edge of CCW TOWER, u centre, width, z0, z1).
# S (edge 0) and E (edge 1) measured on the MARR-EXT-01 crop; N/W mirrored by symmetry (est.)
TOWER_PANELS = [(0, 3.1, 1.2, 13.37, 14.88), (1, 3.46, 1.1, 13.37, 14.88),
                (2, 3.085, 1.2, 13.37, 14.88), (3, 3.225, 1.1, 13.37, 14.88)]
TOWER_STRIPS = [(i, u, 0.3, za, zb) for i, ln in ((0, 6.17), (1, 6.45), (2, 6.17), (3, 6.45))
                for u in (1.0, ln - 1.0) for za, zb in ((14.16, 14.88), (12.0, 13.12))]


def arched_framed(L, W, x, y, zb=10.45, w=0.76, h=2.2, ring=0.1, gap=0.3, sw=0.18, n=2, segs=10):
    """Tower belfry-stage arched pair in a flat limestone frame (MARR-EXT-01 crop): stone
    spandrels between the voussoir rings, a rectangular jamb/head surround and a stone mullion."""
    K = L.K
    L.arched(W, x, y, zb, w, h, ring=ring, n=n, gap=gap, sill=False)
    i, u = L.edge_for(W, x, y)
    a, t, nn, ln = W.edge(i)
    st = W.part('stone')
    tot = n * w + (n - 1) * gap
    r = w / 2
    R = r + ring
    zs = zb + h - r
    zt = zs + R
    ri = r + 0.005
    ucs = [u - tot / 2 + r + k * (w + gap) for k in range(n)]
    for uc in ucs:
        for s in (-1, 1):
            arc = [(uc + s * ri * math.cos(0.5 * math.pi * j / segs), zs + ri * math.sin(0.5 * math.pi * j / segs))
                   for j in range(segs + 1)]
            prof = [(uc + s * (R + 0.02), zb), (uc + s * ri, zb)] + arc + [(uc, zt), (uc + s * (R + 0.02), zt)]
            K.bm_profile_extrude(st, a, t, nn, prof, -0.05, 0.045, 0)
    ul = ucs[0] - R - 0.02
    ur = ucs[-1] + R + 0.02
    L._box(st, a, t, nn, ul - sw, ul + 0.01, zb, zt + sw, -0.05, 0.06)
    L._box(st, a, t, nn, ur - 0.01, ur + sw, zb, zt + sw, -0.05, 0.06)
    L._box(st, a, t, nn, ul - sw, ur + sw, zt - 0.01, zt + sw, -0.05, 0.06)
    for k in range(n - 1):
        L._box(st, a, t, nn, ucs[k] + ri, ucs[k + 1] - ri, zb, zt, -0.05, 0.04)


def tr(h):
    return round(0.6 * h, 3)


def rectp(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def trim(L, W, eave, string=6.95):
    L.string_course(W, 0.0, 0.45, proj=0.05)
    L.string_course(W, string, 0.15, proj=0.05)
    L.dentils(W, eave - 0.75, eave - 0.55)
    L.string_course(W, eave - 0.35, 0.35, proj=0.10)


def pairs(L, W, pts, floors=FLOORS, lw=0.72, gap=0.2, mull=(1, 1)):
    for x, y in pts:
        for zb, h in floors:
            L.pair(W, x, y, zb, h, lw=lw, gap=gap, mull=mull, transom=tr(h))


def build(A, L):
    K = L.K
    # ---- Middle block: three storeys, eave 10.4 ------------------------------------------------
    W = K.Wing(A, 'MidBlock', MID, 0, 10.4)
    trim(L, W, 10.4)
    # r02: 4 pairs (MARR-EXT-01/02 through the fitted reviewer cameras + LiDAR window-head ticks)
    pairs(L, W, [(XE, y) for y in (50.0, 56.1, 62.4, 68.3)])
    # west (BOT 2019 L02 plan reading, shifted -1 m to the photo/LiDAR frame; est.)
    for zb, h in FLOORS:
        L.win(W, 14.16, 45.4, zb, 0.75, h, mull=(1, 1), transom=tr(h))
    pairs(L, W, [(14.16, y) for y in (50.0, 56.1, 62.4, 68.3)])
    pairs(L, W, [(23.0, 40.85)])
    W.build()
    # NE front-gable bay
    W = K.Wing(A, 'MidGableBay', rectp(XE - 0.05, 71.7, 31.0, 75.7), 0, 10.4)
    trim(L, W, 10.4)
    pairs(L, W, [(31.0, 73.7)], lw=0.7)
    W.build()
    L.gable_roof(A, 'MidGableBay', (30.85, 73.7), (27.6, 73.7), 2.0, 10.4, 12.65, ov_side=0.1)
    L.gable_wall(A, 'MidGableBayE', (31.0, 71.7), (31.0, 75.7), 10.1, 10.4, 12.9, thick=0.45)
    # west gabled step-out (plan step-out ~74.5 less 1 m; LiDAR west-slope ridge bump ~73.5; est.)
    W = K.Wing(A, 'MidWestBay', rectp(13.78, 71.5, 14.16, 75.5), 0, 10.4)
    trim(L, W, 10.4)
    pairs(L, W, [(13.78, 73.5)], lw=0.7)
    W.build()
    L.gable_roof(A, 'MidWestBay', (13.95, 73.5), (17.2, 73.5), 2.0, 10.4, 12.65, ov_side=0.1)
    L.gable_wall(A, 'MidWestBayW', (13.78, 75.5), (13.78, 71.5), 10.1, 10.4, 12.9, thick=0.45)

    # ---- Tower: walls to the 14.0 deck, flat stone-coped parapet with carved panels -----------
    # MARR-EXT-01 crop (~69 px/m): sill band 10.25-10.45, arched pairs 0.76 m wide to ~12.65 in a
    # stone frame topped ~12.93, string course 13.15, panels 13.37-14.88, coping 14.9-15.1
    W = K.Wing(A, 'Tower', TOWER, 0, 14.0)
    L.string_course(W, 0.0, 0.45, proj=0.05)
    L.string_course(W, 6.95, 0.15, proj=0.05)
    L.string_course(W, 10.25, 0.2, proj=0.07)
    L.string_course(W, 13.15, 0.2, proj=0.08)
    pairs(L, W, [(27.6, 40.85)], lw=0.7)
    arched_framed(L, W, 27.6, 40.85)
    arched_framed(L, W, 30.67, 44.31)
    W.build()
    L.tower_top(A, 'Tower', TOWER, 14.0, 14.9, cop_ov=0.1, panels=TOWER_PANELS, strips=TOWER_STRIPS)
    K.box(A, 'TowerDeck', rectp(24.9, 41.25, 30.27, 46.9), 13.95, 14.05, 'membrane')

    # ---- Oriel: limestone canted bay on the tower's east face ---------------------------------
    # top lowered to ~10.3 (r01 parapet reached 11.3): dentilled cornice just under the tower
    # sill band, as in the MARR-EXT-01 crop, leaving the tower's east arched pair clear
    W = K.Wing(A, 'Oriel', ORIEL, 0, 9.85, wall_mat='stone')
    L.string_course(W, 0.0, 0.6, proj=0.06)
    L.string_course(W, 3.55, 0.15, proj=0.05)
    L.string_course(W, 6.75, 0.15, proj=0.05)
    for (x, y), w in (((31.385, 42.99), 0.7), ((32.17, 44.31), 0.8), ((31.385, 45.63), 0.7)):
        for zb, h in ((1.0, 1.9), (4.2, 1.8)):
            L.win(W, x, y, zb, w, h, sw=0, mull=(1, 1), transom=tr(h))
        L.arched(W, x, y, 7.3, w, 1.9, ring=0.1)
    L.dentils(W, 9.45, 9.65, step=0.4, bw=0.16, proj=0.1, margin=0.15)
    W.build()
    st = bmesh.new()
    K.bm_prism(st, K.offset_poly(K.ccw(ORIEL), 0.12), 9.85, 10.2)
    K.bm_prism(st, K.offset_poly(K.ccw(ORIEL), 0.06), 10.2, 10.32)
    L.add(A, 'OrielCornice', st, 'stone')

    # ---- Mansards -----------------------------------------------------------------------------
    # vertical edges: south party wall with the Memorial Union (0) and the edges abutting the
    # taller middle block (4, 5) / tower (2, 3) / south range (0) respectively
    L.mansard(A, 'South', M_SOUTH, 10.2, 12.4, run=2.15, ov=0.15, vertical=(0, 4, 5))
    L.mansard(A, 'Middle', M_MID, 10.4, 12.8, run=2.15, ov=0.15, vertical=(0, 2, 3), vmat='slate')

    # ---- Louvred gablet dormers ---------------------------------------------------------------
    # r02 positions: between the window pairs, MARR-EXT-02 through the fitted reviewer camera
    for k, y in enumerate((18.4, 30.6)):
        L.gablet(A, f'DormerSE{k}', 21.03, y, (1, 0), z0=10.52)
    for k, y in enumerate((18.4, 30.6)):
        L.gablet(A, f'DormerSW{k}', 5.54, y, (-1, 0), z0=10.52)
    for k, y in enumerate((53.0, 65.1)):
        L.gablet(A, f'DormerME{k}', XE - 0.32, y, (1, 0), z0=10.75)
    for k, y in enumerate((48.0, 58.5, 69.0)):
        L.gablet(A, f'DormerMW{k}', 14.47, y, (-1, 0), z0=10.75)
