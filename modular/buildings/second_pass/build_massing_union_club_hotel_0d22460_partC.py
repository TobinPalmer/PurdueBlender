"""Union Club Hotel second pass, builder part C (research-local metres, z = 0 at grade).

North end: the three-storey connector, the stair penthouse (roof 20.4-21.6 per LiDAR), the
five-storey 1955 north block with its mansard (eave 16.3 / top 18.6), the N_cross front gable
bay and N_proj on the east, now under the north mansard with a coped brick end wall (r02).
Window positions on the west and courtyard faces follow the BOT 2019 plan reading shifted -1 m
to the LiDAR frame (est.; those faces are unphotographed in public sources).
"""
import math
import bmesh

F1, F2, F3 = (1.0, 1.9), (4.2, 1.8), (7.3, 1.65)
NB_SILLS = (1.0, 4.1, 7.2, 10.3, 13.4)       # 1955 north block, five storeys

CONN = [(15.33, 76.95), (27.34, 76.95), (27.27, 79.55), (23.98, 79.51), (24.03, 82.48), (15.38, 82.88)]
NORTH = [(0.04, 78.59), (15.33, 78.59), (15.33, 103.91), (32.46, 103.94), (32.46, 116.54), (32.20, 116.54),
         (32.19, 119.42), (6.59, 119.33), (6.55, 115.28), (0.0, 115.22)]
# mansard outline: the north block plus N_proj (LiDAR 2018: the 18.6 flat top runs on over N_proj,
# slopes on its south and north edges, a vertical drop on the east edge = index 5)
N_M = [(0.04, 78.59), (15.33, 78.59), (15.33, 103.91), (32.46, 103.94), (32.46, 106.5), (34.94, 106.5),
       (34.94, 116.6), (32.20, 116.6), (32.19, 119.42), (6.59, 119.33), (6.55, 115.28), (0.0, 115.22)]


def tr(h):
    return round(0.6 * h, 3)


def rectp(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def nb_win(L, W, x, y, sills=NB_SILLS, w=1.15, h=1.6):
    """1955 single window: recessed sash, limestone sill and lintel, no surround."""
    i, u = L.edge_for(W, x, y)
    for zb in sills:
        W.opening(i, u, zb, w, h, mull=(1, 2), frame_w=0.05, sill=True, head=0.2)


def build(A, L):
    K = L.K
    # ---- Connector: three storeys between the middle and north blocks ------------------------
    W = K.Wing(A, 'Connector', CONN, 0, 10.3)
    L.string_course(W, 0.0, 0.45, proj=0.05)
    L.string_course(W, 6.95, 0.15, proj=0.05)
    L.string_course(W, 9.95, 0.35, proj=0.10)
    for x, y in ((27.3, 78.25), (24.0, 81.0), (18.0, 82.74), (21.5, 82.58)):
        for zb, h in (F1, F2, F3):
            L.pair(W, x, y, zb, h, lw=0.7, mull=(1, 1), transom=tr(h))
    W.build()
    L.mansard(A, 'Connector', CONN, 10.3, 12.0, run=1.6, ov=0.15, vertical=(0, 5))

    # ---- Stair penthouse: rises from grade to 20.4, parapet and machine room on top ----------
    sp = rectp(4.55, 76.7, 17.5, 82.6)
    W = K.Wing(A, 'StairTower', sp, 0, 20.4)
    L.string_course(W, 0.0, 0.6, proj=0.05)
    L.string_course(W, 15.95, 0.35, proj=0.08)
    L.string_course(W, 20.05, 0.35, proj=0.10)
    for x in (6.5, 12.0):
        for zb in (1.1, 4.2, 7.3, 10.4, 13.5, 16.6):
            W.opening(*L.edge_for(W, x, 76.7), zb, 1.0, 1.6, mull=(1, 2), frame_w=0.05, sill=True, head=0.2)
    W.build()
    K.flat_roof(A, 'StairTower', sp, 20.4, parapet=0.45, coping=0.08, thick=0.3)
    mb = rectp(9.0, 78.2, 14.0, 81.5)
    K.box(A, 'StairMachineRoom', mb, 20.4, 21.5, 'brick')
    st = bmesh.new()
    K.bm_prism(st, K.offset_poly(K.ccw(mb), 0.06), 21.5, 21.6)
    L.add(A, 'StairMachineCoping', st, 'stone')

    # ---- North block (1955), five storeys -----------------------------------------------------
    W = K.Wing(A, 'NorthBlock', NORTH, 0, 16.3)
    L.string_course(W, 0.0, 0.6, proj=0.05)
    L.string_course(W, 15.95, 0.35, proj=0.10)
    for y in (80.6, 84.7, 86.4, 90.2, 92.1, 97.7, 99.6, 105.0, 106.8, 112.9):
        nb_win(L, W, 0.02, y)                                                # west (plan, est.)
    nb_win(L, W, 2.3, 78.59)
    for x in (1.6, 4.9):
        nb_win(L, W, x, 115.25)
    nb_win(L, W, 6.57, 117.3)
    for k in range(7):
        nb_win(L, W, 8.4 + 3.66 * k, 119.38)                                 # north (est. spacing)
    nb_win(L, W, 32.2, 118.0)
    nb_win(L, W, 32.46, 105.2)
    for y in (83.7, 85.6, 90.6, 92.5, 97.7, 99.6):                           # courtyard (plan, est.)
        nb_win(L, W, 15.33, y)
    for x in (17.0, 19.0, 28.8, 30.8):
        nb_win(L, W, x, 103.93)
    W.build()
    L.mansard(A, 'North', N_M, 16.3, 18.6, run=2.0, ov=0.15, vertical=(5,))
    # coped brick end wall over N_proj (MARR-EXT-01 crop: stone-coped end, slate slopes behind)
    a, t, n, Ln = L.frame_of((34.94, 106.5), (34.94, 116.6))
    k = 2.3 / 2.15
    dz = 0.16 * math.sqrt(1 + k * k)
    ov = 0.08
    zl = 16.3 - ov * k
    outer = [(-0.15 - ov, zl + dz), (2.0, 18.6 + dz), (8.1, 18.6 + dz), (10.25 + ov, zl + dz)]
    inner = [(10.25 + ov, zl - 0.02), (8.1, 18.58), (2.0, 18.58), (-0.15 - ov, zl - 0.02)]
    st = bmesh.new()
    K.bm_profile_extrude(st, a, t, n, outer + inner, -0.45, 0.06, 0)
    for u0, u1 in ((-0.23, 0.45), (9.65, 10.33)):
        L._box(st, a, t, n, u0, u1, 16.25, 16.55, -0.45, 0.07)
    L.add(A, 'NorthEndCoping', st, 'stone')

    # N_cross front-gable bay on the courtyard (south) face, louvre in the gable
    gb = rectp(21.6, 103.54, 26.2, 103.94)
    W = K.Wing(A, 'NCrossBay', gb, 0, 16.3)
    L.string_course(W, 0.0, 0.6, proj=0.05)
    L.string_course(W, 15.95, 0.35, proj=0.10)
    for zb in NB_SILLS:
        L.pair(W, 23.9, 103.54, zb, 1.6, lw=0.62, gap=0.2, sw=0.12, mull=(1, 2))
    W.build()
    L.gable_roof(A, 'NCrossBay', (23.9, 103.7), (23.9, 106.6), 2.3, 16.3, 18.95, ov_side=0.12)
    L.gable_wall(A, 'NCrossBayS', (21.6, 103.54), (26.2, 103.54), 16.0, 16.3, 19.4, thick=0.4)
    a, t, n, Ln = L.frame_of((21.6, 103.54), (26.2, 103.54))
    lv = bmesh.new()
    L._box(lv, a, t, n, 1.85, 2.75, 17.0, 18.3, -0.06, 0.01)
    for k in range(11):
        zz = 17.08 + k * 0.11
        L._box(lv, a, t, n, 1.85, 2.75, zz, zz + 0.035, -0.05, 0.035)
    L.add(A, 'NCrossLouvre', lv, 'louvre')
    st = bmesh.new()
    L._box(st, a, t, n, 1.73, 2.87, 16.88, 17.0, -0.05, 0.06)
    L._box(st, a, t, n, 1.73, 2.87, 18.3, 18.42, -0.05, 0.06)
    L.add(A, 'NCrossLouvreTrim', st, 'stone')

    # ---- N_proj: east projection, walls to the 16.3 eave under the north mansard -------------
    npj = rectp(32.4, 106.5, 34.94, 116.6)
    W = K.Wing(A, 'NProj', npj, 0, 16.3)
    L.string_course(W, 0.0, 0.6, proj=0.05)
    L.string_course(W, 15.95, 0.35, proj=0.10)
    for x, y in ((34.94, 109.4), (34.94, 113.7), (33.67, 106.5), (33.67, 116.6)):
        nb_win(L, W, x, y)
    W.build()

