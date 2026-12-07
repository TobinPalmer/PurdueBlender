"""Union Club Hotel second pass, builder part C (research-local metres, z = 0 at grade).

North end: the three-storey connector, the stair penthouse (roof 20.4-21.6 per LiDAR), the
five-storey 1955 north block with its mansard (eave 16.3 / top 18.6), the N_cross front gable
bay and N_proj on the east, now under the north mansard with a coped brick end wall (r02).
Window positions on the west and courtyard faces follow the BOT 2019 plan reading shifted -1 m
to the LiDAR frame (est.; those faces are unphotographed in public sources).

r02 (research commit 9d4b8125, research-local metres +-0.22): 1955 walls in running bond
('brick55'); measured window axes on the west, courtyard and north faces; west step-outs
(S cross-gable pavilion y 78.61-83.56, N y 110.3-115.22) and north step-outs (NW x 6.59-10.5,
NE x 27.94-32.19 with a coped gable, LiDAR 19.1); the N_cross gable bay moved to x 27.94-32.25;
N_proj is a fire stair (landing stack on the east face, return on the south face); a dark roof
plant box on the north block; the stair tower gets its 19.2 string course, stone strips, a
stone-framed louvred vent and a peaked coped east parapet.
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


def nb_pair(L, W, x, y, sills=NB_SILLS, w=1.75, h=1.6):
    """1955 shared-mullion window pair (research 9d4b8125): one recessed opening, 2 x 2 lights,
    a 0.1 m mullion, limestone sill and lintel."""
    i, u = L.edge_for(W, x, y)
    a, t, n, ln = W.edge(i)
    fr = W.part('frame')
    for zb in sills:
        W.opening(i, u, zb, w, h, mull=(2, 2), frame_w=0.05, sill=True, head=0.2)
        L._box(fr, a, t, n, u - 0.05, u + 0.05, zb, zb + h, -0.195, -0.13)


def step_out(K, L, A, name, poly, pts):
    """Shallow 1955 step-out (0.3-0.4 m) with the block's base course and eave band."""
    W = K.Wing(A, name, poly, 0, 16.3, wall_mat='brick55')
    L.string_course(W, 0.0, 0.6, proj=0.05)
    L.string_course(W, 15.95, 0.35, proj=0.10)
    for x, y in pts:
        nb_pair(L, W, x, y)
    W.build()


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
    L.string_course(W, 19.2, 0.18, proj=0.06)        # r02 (research 9d4b8125)
    L.string_course(W, 20.05, 0.35, proj=0.10)
    for x in (6.5, 12.0):
        for zb in (1.1, 4.2, 7.3, 10.4, 13.5, 16.6):
            W.opening(*L.edge_for(W, x, 76.7), zb, 1.0, 1.6, mull=(1, 2), frame_w=0.05, sill=True, head=0.2)
    # r02 east face above the connector: vertical stone strips, stone-framed louvred vent 17.0-18.8
    i, u = L.edge_for(W, 17.5, 79.65)
    a, t, n, ln = W.edge(i)
    for uc in (0.45, ln - 0.45):
        W.panel(i, uc - 0.2, uc + 0.2, 12.0, 20.05, proj=0.04)
    W.opening(i, u, 17.0, 1.0, 1.8, depth=0.15, mull=(1, 1), sill=False, glass_mat='dark', frame_mat='stone')
    lv = W.part('louvre')
    for k in range(14):
        zz = 17.08 + k * 0.12
        L._box(lv, a, t, n, u - 0.47, u + 0.47, zz, zz + 0.04, -0.115, -0.05)
    L.surround(W, i, u - 0.5, u + 0.5, 17.0, 18.8, sw=0.15, depth=0.15)
    W.build()
    K.flat_roof(A, 'StairTower', sp, 20.4, parapet=0.45, coping=0.08, thick=0.3)
    # peaked stone-coped east parapet (~21.5 with the coping)
    L.gable_wall(A, 'StairTowerE', (17.5, 76.7), (17.5, 82.6), 20.4, 20.85, 21.32, thick=0.3, kneeler=False,
                 out=0.012)
    mb = rectp(9.0, 78.2, 14.0, 81.5)
    K.box(A, 'StairMachineRoom', mb, 20.4, 21.5, 'brick')
    st = bmesh.new()
    K.bm_prism(st, K.offset_poly(K.ccw(mb), 0.06), 21.5, 21.6)
    L.add(A, 'StairMachineCoping', st, 'stone')

    # ---- North block (1955), five storeys, running bond ----------------------------------------
    # r02 window axes: research 9d4b8125 (west x 0.02, courtyard x 15.33 / y 103.93, north y 119.38)
    W = K.Wing(A, 'NorthBlock', NORTH, 0, 16.3, wall_mat='brick55')
    L.string_course(W, 0.0, 0.6, proj=0.05)
    L.string_course(W, 15.95, 0.35, proj=0.10)
    for y in (85.21, 86.92, 92.42, 94.15, 99.62, 101.36, 106.88, 108.58):
        nb_win(L, W, 0.02, y)
    for y in (85.22, 86.92, 92.48, 94.13, 99.72, 101.36):
        nb_win(L, W, 15.33, y)
    for x in (11.33, 13.78, 17.41, 19.75, 22.30, 24.81):
        nb_win(L, W, x, 119.38)
    for x in (16.68, 18.41, 23.88, 25.70):                    # white-surrounded courtyard windows
        for zb in NB_SILLS:
            L.win(W, x, 103.93, zb, 1.15, 1.6, sw=0.12, mull=(1, 2))
    nb_win(L, W, 2.3, 78.59)                                  # kept from r01 (est.)
    for x in (1.6, 4.9):
        nb_win(L, W, x, 115.25)
    nb_win(L, W, 6.57, 117.3)
    nb_win(L, W, 32.2, 118.0)
    nb_win(L, W, 32.46, 105.2)
    W.build()
    # step-outs: outer faces measured; inner edges sunk into the block (no slits, no coplanar faces)
    step_out(K, L, A, 'NBStepSW', rectp(-0.31, 78.61, 0.08, 83.56), [(-0.31, 81.09)])
    step_out(K, L, A, 'NBStepNW', rectp(-0.31, 110.3, 0.08, 115.24), [(-0.31, 112.67)])
    step_out(K, L, A, 'NBStepN', rectp(6.57, 119.0, 10.5, 119.7), [(8.38, 119.7)])
    # NE step-out: pair and gable centred on the measured extent (pair/apex measured 29.59: REQUEST 10)
    step_out(K, L, A, 'NBStepNE', rectp(27.94, 119.0, 32.21, 119.7), [(30.075, 119.7)])
    L.mansard(A, 'North', N_M, 16.3, 18.6, run=2.0, ov=0.15, vertical=(5,), vmat='brick55')
    # cross gables: ridge 18.55 dies under the 18.6 mansard top; coping apex ~19.1 (LiDAR, NE)
    L.gable_roof(A, 'NBStepSW', (-0.15, 81.085), (2.8, 81.085), 2.475, 16.3, 18.55, ov_side=0.08)
    L.gable_wall(A, 'NBStepSW', (-0.31, 83.56), (-0.31, 78.61), 16.0, 16.3, 18.85, thick=0.4, mat='brick55')
    L.gable_roof(A, 'NBStepNE', (30.075, 119.55), (30.075, 116.7), 2.135, 16.3, 18.55, ov_side=0.08)
    L.gable_wall(A, 'NBStepNE', (32.21, 119.7), (27.94, 119.7), 16.0, 16.3, 18.85, thick=0.4, mat='brick55')
    # dark roof plant box (research 9d4b8125: x 9-11, y 108-111, LiDAR 19.0-19.7)
    K.box(A, 'NorthRoofPlant', rectp(9.0, 108.0, 11.0, 111.0), 18.55, 19.55, 'louvre')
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

    # N_cross front-gable bay on the courtyard (south) face, louvre in the gable. r02: x 27.94-32.25
    # (research 9d4b8125); pair and gable centred on the extent (measured pair/apex 29.72: REQUEST 10)
    gb = rectp(27.94, 103.54, 32.25, 104.0)
    W = K.Wing(A, 'NCrossBay', gb, 0, 16.3, wall_mat='brick55')
    L.string_course(W, 0.0, 0.6, proj=0.05)
    L.string_course(W, 15.95, 0.35, proj=0.10)
    for zb in NB_SILLS:
        L.pair(W, 30.095, 103.54, zb, 1.6, lw=0.62, gap=0.2, sw=0.12, mull=(1, 2))
    W.build()
    L.gable_roof(A, 'NCrossBay', (30.095, 103.7), (30.095, 106.6), 2.155, 16.3, 18.55, ov_side=0.08)
    L.gable_wall(A, 'NCrossBayS', (27.94, 103.54), (32.25, 103.54), 16.0, 16.3, 18.85, thick=0.4,
                 mat='brick55')
    a, t, n, Ln = L.frame_of((27.94, 103.54), (32.25, 103.54))
    lv = bmesh.new()
    L._box(lv, a, t, n, 1.755, 2.555, 16.95, 18.0, -0.06, 0.01)
    for k in range(9):
        zz = 17.03 + k * 0.11
        L._box(lv, a, t, n, 1.755, 2.555, zz, zz + 0.035, -0.05, 0.035)
    L.add(A, 'NCrossLouvre', lv, 'louvre')
    st = bmesh.new()
    L._box(st, a, t, n, 1.655, 2.655, 16.83, 16.95, -0.05, 0.06)
    L._box(st, a, t, n, 1.655, 2.655, 18.0, 18.12, -0.05, 0.06)
    L.add(A, 'NCrossLouvreTrim', st, 'stone')

    # ---- N_proj: fire stair (research 9d4b8125), walls to the 16.3 eave under the north mansard --
    npj = rectp(32.4, 106.5, 34.94, 116.6)
    W = K.Wing(A, 'NProj', npj, 0, 16.3, wall_mat='brick55')
    L.string_course(W, 0.0, 0.6, proj=0.05)
    L.string_course(W, 15.95, 0.35, proj=0.10)
    for x, y in ((34.94, 112.5), (33.7, 106.5)):           # east landing stack, south return (levels est.)
        nb_win(L, W, x, y)
    W.build()

