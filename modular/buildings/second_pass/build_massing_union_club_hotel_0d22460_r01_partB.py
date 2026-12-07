# Frozen copy of build_massing_union_club_hotel_0d22460_partB.py used for revision r01.
"""Union Club Hotel second pass, builder part B (research-local metres, z = 0 at grade).

Middle block (+ NE front-gable bay), crenellated tower, limestone oriel, the two mansards
(south range eave 10.2 / top 12.4, middle block eave 10.4 / top 12.8, per LiDAR) and the
louvred gablet dormers seen in MARR-EXT-02 (positions lean-corrected from the Esri aerial).
"""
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
    pairs(L, W, [(XE, y) for y in (50.0, 55.2, 60.4, 65.6, 70.8)])
    pairs(L, W, [(14.16, y) for y in (47.0, 52.2, 57.4, 62.6, 67.8, 73.0)])       # west (est.)
    pairs(L, W, [(23.0, 40.85)])
    W.build()
    # NE front-gable bay
    W = K.Wing(A, 'MidGableBay', rectp(XE - 0.05, 73.0, 31.0, 76.95), 0, 10.4)
    trim(L, W, 10.4)
    pairs(L, W, [(31.0, 74.975)], lw=0.7)
    W.build()
    L.gable_roof(A, 'MidGableBay', (30.85, 74.975), (27.6, 74.975), 1.975, 10.4, 12.65, ov_side=0.1)
    L.gable_wall(A, 'MidGableBayE', (31.0, 73.0), (31.0, 76.95), 9.8, 10.4, 12.9, thick=0.45)

    # ---- Tower: walls to the 14.0 deck, crenellated parapet -----------------------------------
    W = K.Wing(A, 'Tower', TOWER, 0, 14.0)
    L.string_course(W, 0.0, 0.45, proj=0.05)
    L.string_course(W, 6.95, 0.15, proj=0.05)
    L.string_course(W, 10.3, 0.2, proj=0.07)
    L.string_course(W, 13.6, 0.25, proj=0.09)
    pairs(L, W, [(27.6, 40.85)], lw=0.7)
    L.arched(W, 27.6, 40.85, 11.6, 0.65, 1.7, ring=0.12, n=2, gap=0.3)
    L.arched(W, 30.67, 44.31, 11.6, 0.65, 1.7, ring=0.12, n=2, gap=0.3)
    W.build()
    L.crenellate(A, 'Tower', TOWER, 14.0, 15.1, thick=0.4, merlon=0.9, crenel=0.6, cz=14.5)
    K.box(A, 'TowerDeck', rectp(24.9, 41.25, 30.27, 46.9), 13.95, 14.05, 'membrane')

    # ---- Oriel: limestone canted bay on the tower's east face ---------------------------------
    W = K.Wing(A, 'Oriel', ORIEL, 0, 10.4, wall_mat='stone')
    L.string_course(W, 0.0, 0.6, proj=0.06)
    L.string_course(W, 3.55, 0.15, proj=0.05)
    L.string_course(W, 6.75, 0.15, proj=0.05)
    for (x, y), w in (((31.385, 42.99), 0.7), ((32.17, 44.31), 0.8), ((31.385, 45.63), 0.7)):
        for zb, h in ((1.0, 1.9), (4.2, 1.8)):
            L.win(W, x, y, zb, w, h, sw=0, mull=(1, 1), transom=tr(h))
        L.arched(W, x, y, 7.3, w, 1.9, ring=0.1)
    W.build()
    st = bmesh.new()
    K.bm_prism(st, K.offset_poly(K.ccw(ORIEL), 0.12), 10.4, 10.7)
    L.add(A, 'OrielCornice', st, 'stone')
    K.flat_roof(A, 'Oriel', ORIEL, 10.7, parapet=0.5, coping=0.1, wall_mat='stone', thick=0.25)

    # ---- Mansards -----------------------------------------------------------------------------
    # vertical edges: south party wall with the Memorial Union (0) and the edges abutting the
    # taller middle block (4, 5) / tower (2, 3) / south range (0) respectively
    L.mansard(A, 'South', M_SOUTH, 10.2, 12.4, run=2.15, ov=0.15, vertical=(0, 4, 5))
    L.mansard(A, 'Middle', M_MID, 10.4, 12.8, run=2.15, ov=0.15, vertical=(0, 2, 3), vmat='slate')

    # ---- Louvred gablet dormers ---------------------------------------------------------------
    for k, y in enumerate((17.3, 26.3)):
        L.dormer(A, f'DormerSE{k}', 21.28, y, (1, 0), w=1.3, h=1.1, z0=10.45, depth=1.9)
    for k, y in enumerate((14.0, 26.0)):
        L.dormer(A, f'DormerSW{k}', 5.30, y, (-1, 0), w=1.3, h=1.1, z0=10.45, depth=1.9)
    for k, y in enumerate((51.0, 61.5)):
        L.dormer(A, f'DormerME{k}', XE - 0.07, y, (1, 0), w=1.3, h=1.15, z0=10.65, depth=1.9)
    for k, y in enumerate((48.0, 58.5, 69.0)):
        L.dormer(A, f'DormerMW{k}', 14.22, y, (-1, 0), w=1.3, h=1.15, z0=10.65, depth=1.9)
