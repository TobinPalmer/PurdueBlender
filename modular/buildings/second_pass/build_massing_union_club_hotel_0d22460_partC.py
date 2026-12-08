"""Union Club Hotel second pass, builder part C (research-local metres, z = 0 at grade).

North end: the three-storey connector, the stair penthouse (deck 20.44, parapet 21.25, east peak
21.55), the five-storey 1955 north block with its mansard (eave 16.3 / top 18.6), the N_cross
front-gable bay and N_proj on the east under the north mansard with a coped brick end wall.
Window positions on the west and courtyard faces follow the BOT 2019 plan reading shifted -1 m
to the LiDAR frame (est.; those faces are unphotographed in public sources).

r02 (research commit 9d4b8125, research-local metres +-0.22): 1955 walls in running bond
('brick55'); measured window axes on the west, courtyard and north faces; a dark roof plant box on
the north block. Research commit 9e109186 (A9(3), A9(4), A9(6), A10): 1955 windows are 1.05 m
singles and 0.76 + 0.22 + 0.76 shared pairs in flush quoined limestone surrounds, sills 1.25 /
4.45 / 7.53 / 10.61 / 13.68; plinth, 3.85 string, F5 sill course and a dentilled eave frieze; all
five step-outs (W-S, W-N, N-NW, N-NE, NCrossBay) carry stone-coped cross gables with framed attic
louvres whose ridges die into the mansard; N_proj has one window stack (south return) and blank
east and north walls; the stair tower has a 19.45 string course and a 21.25 coped parapet on all
faces and, on the east face only, a central peak, four stone strips and a framed louvred vent.
Research commit a2b4574c (REQUEST 11): north-face axes in three grouped pairs from x 13.02; no
machine room on the stair-tower deck (an open membrane deck with a small roof-hatch curb).
"""
import math
import bmesh

F1, F2, F3 = (1.0, 1.9), (4.2, 1.8), (7.3, 1.65)
# 1955 north block, five storeys (research 9e109186 A9(4)): (sill z, light height)
NB_FLOORS = ((1.25, 1.80), (4.45, 1.62), (7.53, 1.62), (10.61, 1.62), (13.68, 1.62))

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


def nb_surround(L, W, i, u0, u1, zb, h, mullions=(), depth=0.22, proj=0.025):
    """Flush 1955 limestone surround (research 9e109186 A9(4)): head 0.24, sill 0.18, jambs of five
    quoin tabs alternating 0.24 / 0.15 m wide (3 long, 2 short), 0.025 m proud; reveals lined."""
    a, t, n, ln = W.edge(i)
    st = W.part('stone')
    dback = -depth + 0.035
    zt = zb + h
    L.surround(W, i, u0, u1, zb, zt, sw=0.15, depth=depth, proj=proj, mullions=mullions, sill=False,
               head=False)
    L._box(st, a, t, n, u0 - 0.24, u1 + 0.24, zt - 0.005, zt + 0.24, dback, proj)
    L._box(st, a, t, n, u0 - 0.24, u1 + 0.24, zb - 0.18, zb + 0.005, dback, proj + 0.01)
    bh = h / 5
    for k in (0, 2, 4):
        z0 = zb + k * bh
        L._box(st, a, t, n, u0 - 0.24, u0 - 0.14, z0 + 0.01, z0 + bh - 0.01, -0.02, proj)
        L._box(st, a, t, n, u1 + 0.14, u1 + 0.24, z0 + 0.01, z0 + bh - 0.01, -0.02, proj)


def nb_win(L, W, x, y, floors=NB_FLOORS, w=1.05):
    """1955 single window (research 9e109186 A9(4)): 1-over-1 dark-bronze sash in the flush
    limestone surround."""
    i, u = L.edge_for(W, x, y)
    for zb, h in floors:
        W.opening(i, u, zb, w, h, mull=(1, 2), frame_w=0.05, sill=False, frame_mat='bronze')
        nb_surround(L, W, i, u - w / 2, u + w / 2, zb, h)


def nb_pair(L, W, x, y, floors=NB_FLOORS, lw=0.76, gap=0.22):
    """1955 shared-mullion pair (research 9e109186 A9(4)): two 0.76 m lights either side of a
    0.22 m limestone mullion in one flush surround."""
    i, u = L.edge_for(W, x, y)
    tot = 2 * lw + gap
    u0 = u - tot / 2
    for zb, h in floors:
        for k in range(2):
            W.opening(i, u0 + lw / 2 + k * (lw + gap), zb, lw, h, mull=(1, 2), frame_w=0.05, sill=False,
                      frame_mat='bronze')
        nb_surround(L, W, i, u0, u0 + tot, zb, h, mullions=[(u, gap)])


def nb_trim(L, W, edges=None):
    """1955 courses (research 9e109186 A9(4)): plinth 0-0.55, string 3.85-4.02, continuous F5 sill
    course 13.48-13.68, dentils 15.75-15.95 under the 15.95-16.30 cornice."""
    L.string_course(W, 0.0, 0.55, proj=0.05, edges=edges)
    L.string_course(W, 3.85, 0.17, proj=0.05, edges=edges)
    L.string_course(W, 13.48, 0.20, proj=0.05, edges=edges)
    L.dentils(W, 15.75, 15.95, step=0.5, bw=0.2, proj=0.08, edges=edges)
    L.string_course(W, 15.95, 0.35, proj=0.10, edges=edges)


def apex_for(top, z_eave, half, ch=0.16):
    """Masonry apex z for L.gable_wall whose coping (vertical depth ch * sqrt(1 + k^2)) tops out at
    `top` (the measured peak)."""
    z = top - ch
    for _ in range(30):
        k = (z - z_eave) / half
        z = top - ch * math.sqrt(1 + k * k)
    return z


def cross_gable(L, A, name, g0, g1, top, z_eave=16.3, depth_in=3.0, lv_z=16.75, lv_w=0.85, lv_h=0.80,
                fw=0.16):
    """Stone-coped cross gable on a 1955 step-out (research 9e109186 A10): a closed pediment on the
    eave band with its coping top at `top`; a slate roof whose ridge (0.12 below the masonry apex)
    dies into the mansard behind; a centred louvre (clear lv_w x lv_h from lv_z, horizontal slats)
    in a flush fw limestone frame; a cap block on the peak. g0 -> g1: wall line, outward normal on
    the right."""
    a, t, n, ln = L.frame_of(g0, g1)
    # r03: research README (marr01_nblock_e.jpg, NCrossBay) gives 0.24 m sloped limestone copings
    apex = apex_for(top, z_eave, ln / 2, ch=0.24)
    mid = a + t * (ln / 2)
    L.gable_roof(A, name, (mid.x - n.x * 0.15, mid.y - n.y * 0.15),
                 (mid.x - n.x * depth_in, mid.y - n.y * depth_in), ln / 2, z_eave, apex - 0.12, ov_side=0.08)
    L.gable_wall(A, name, g0, g1, z_eave - 0.3, z_eave, apex, thick=0.4, mat='brick55', kneeler=False,
                 ch=0.24)
    uc = ln / 2
    lv = bmesh.new()
    L._box(lv, a, t, n, uc - lv_w / 2, uc + lv_w / 2, lv_z, lv_z + lv_h, -0.06, 0.01)
    for k in range(7):
        zz = lv_z + 0.04 + k * 0.11
        L._box(lv, a, t, n, uc - lv_w / 2, uc + lv_w / 2, zz, zz + 0.035, -0.05, 0.02)
    L.add(A, name + 'Louvre', lv, 'louvre')
    st = bmesh.new()
    z0, z1 = lv_z - fw, lv_z + lv_h + fw
    L._box(st, a, t, n, uc - lv_w / 2 - fw, uc - lv_w / 2, z0, z1, -0.05, 0.03)
    L._box(st, a, t, n, uc + lv_w / 2, uc + lv_w / 2 + fw, z0, z1, -0.05, 0.03)
    L._box(st, a, t, n, uc - lv_w / 2, uc + lv_w / 2, z0, lv_z, -0.05, 0.03)
    L._box(st, a, t, n, uc - lv_w / 2, uc + lv_w / 2, lv_z + lv_h, z1, -0.05, 0.03)
    L._box(st, a, t, n, uc - 0.16, uc + 0.16, top - 0.10, top + 0.06, -0.47, 0.08)      # peak cap block
    L.add(A, name + 'LouvreTrim', st, 'stone')


def step_out(K, L, A, name, poly, pair, g0, g1, top):
    """1955 step-out (research 9e109186 A9(4)/A10): brick55 wing to the 16.3 eave with the block's
    courses, one shared-mullion pair at `pair` and a coped cross gable on g0 -> g1 (coping top)."""
    W = K.Wing(A, name, poly, 0, 16.3, wall_mat='brick55')
    nb_trim(L, W)
    nb_pair(L, W, *pair)
    W.build()
    cross_gable(L, A, name, g0, g1, top)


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

    # ---- Stair tower: grade to the 20.44 deck, coped parapet, machine room on top -------------
    # research 9e109186 A9(3): deck p50 20.44, side parapet p90 21.30 (coping top 21.25 here), east
    # peak max 21.52-21.55; string course 19.45-19.70; east face only: four stone strips 19.70-21.05
    # and a stone-framed louvred vent 17.50-18.85 (est. clear 0.95 x 1.35) on a stone foot block
    sp = rectp(4.55, 76.7, 17.5, 82.6)
    W = K.Wing(A, 'StairTower', sp, 0, 20.44)
    L.string_course(W, 0.0, 0.6, proj=0.05)
    L.string_course(W, 15.95, 0.35, proj=0.08)
    L.string_course(W, 19.45, 0.25, proj=0.06)
    for x in (6.5, 12.0):
        for zb in (1.1, 4.2, 7.3, 10.4, 13.5, 16.6):
            W.opening(*L.edge_for(W, x, 76.7), zb, 1.0, 1.6, mull=(1, 2), frame_w=0.05, sill=True, head=0.2)
    i, u = L.edge_for(W, 17.5, 79.67)
    a, t, n, ln = W.edge(i)
    for yc in (77.05, 78.85, 80.50, 82.30):
        ie, us = L.edge_for(W, 17.5, yc)
        assert ie == i, ('stair strip off the east face', yc, ie, i)
        W.panel(i, us - 0.125, us + 0.125, 19.70, 21.05, proj=0.04)
    W.opening(i, u, 17.50, 0.95, 1.35, depth=0.15, mull=(1, 1), sill=False, glass_mat='dark', frame_mat='stone')
    lv = W.part('louvre')
    for k in range(11):
        zz = 17.56 + k * 0.12
        L._box(lv, a, t, n, u - 0.45, u + 0.45, zz, zz + 0.04, -0.115, -0.05)
    L.surround(W, i, u - 0.475, u + 0.475, 17.50, 18.85, sw=0.18, depth=0.15, proj=0.02, sill=False)
    L._box(W.part('stone'), a, t, n, u - 0.655, u + 0.655, 17.32, 17.505, -0.115, 0.02)
    W.build()
    K.flat_roof(A, 'StairTower', sp, 20.44, parapet=0.56, coping=0.25, thick=0.3)
    # central stone-coped east peak (1.90 wide, springing at the 21.0 parapet line, coping top 21.55)
    # r03: 0.22 m sloped stone coping (research README, stair tower east face)
    L.gable_wall(A, 'StairTowerE', (17.5, 78.72), (17.5, 80.62), 20.44, 21.0,
                 apex_for(21.55, 21.0, 0.95, ch=0.22), thick=0.3, kneeler=False, out=0.012, ch=0.22)
    # open membrane deck inside the parapet (research a2b4574c, REQUEST 11(e): LiDAR flat at
    # 20.29-20.49 across x 6.5-15.5, y 78.0-81.2; no machine room); a ~1 x 1 m roof-hatch curb only
    K.box(A, 'StairRoofHatch', rectp(6.0, 79.0, 7.0, 80.0), 20.44, 20.86, 'stone')

    # ---- North block (1955), five storeys, running bond ----------------------------------------
    # r02 window axes: research 9d4b8125 (west x 0.02, courtyard x 15.33 / y 103.93, north y 119.38);
    # windows, surrounds and courses: research 9e109186 A9(4)
    W = K.Wing(A, 'NorthBlock', NORTH, 0, 16.3, wall_mat='brick55')
    nb_trim(L, W)
    for y in (85.21, 86.92, 92.42, 94.15, 99.62, 101.36, 106.88, 108.58):
        nb_win(L, W, 0.02, y)
    for y in (85.22, 86.92, 92.48, 94.13, 99.72, 101.36):
        nb_win(L, W, 15.33, y)
    # north face (research a2b4574c, REQUEST 11(c), L01 img_9, +-0.10 m): three grouped pairs of 1.05 m
    # singles, pitch 5.44, 1.71 c-to-c, the first axis 1.29 m clear of the N-NW step-out (9d4b8125's
    # 11.33 / 13.78 had picked up the step-back and an interior partition)
    for x in (13.02, 14.73, 18.48, 20.19, 23.89, 25.60):
        nb_win(L, W, x, 119.38)
    for x in (16.68, 18.41, 23.88, 25.70):                    # courtyard windows, same 1955 pattern
        nb_win(L, W, x, 103.93)
    nb_win(L, W, 2.3, 78.59)                                  # kept from r01 (est.)
    for x in (1.6, 4.9):
        nb_win(L, W, x, 115.25)
    nb_win(L, W, 6.57, 117.3)
    nb_win(L, W, 32.2, 118.0)
    nb_win(L, W, 32.46, 105.2)
    W.build()
    # step-outs (research 9e109186 A10): outer faces, pair axes and coping tops measured; gables
    # centred on the measured extents; inner edges sunk into the block (no slits, no coplanar
    # faces); N-NW x0 6.60 rather than 6.59 so its west face is not coplanar with the block's return
    step_out(K, L, A, 'NBStepSW', rectp(-0.23, 78.58, 0.08, 83.20), (-0.23, 81.00), (-0.23, 83.20),
             (-0.23, 78.58), 18.66)
    step_out(K, L, A, 'NBStepNW', rectp(-0.25, 110.31, 0.08, 114.93), (-0.25, 112.62), (-0.25, 114.93),
             (-0.25, 110.31), 18.55)
    step_out(K, L, A, 'NBStepN', rectp(6.60, 119.29, 11.21, 119.57), (8.38, 119.57), (11.21, 119.57),
             (6.60, 119.57), 18.88)
    step_out(K, L, A, 'NBStepNE', rectp(27.86, 119.38, 32.21, 119.67), (29.66, 119.67), (32.21, 119.67),
             (27.86, 119.67), 19.00)
    L.mansard(A, 'North', N_M, 16.3, 18.6, run=2.0, ov=0.15, vertical=(5,), vmat='brick55')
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

    # N_cross front-gable step-out on the courtyard (south) face (research 9e109186 A10: x 27.88-32.22,
    # face y 103.92 -> 103.60, pair 29.70, coping top 18.75, gable and louvre centred on 30.05)
    step_out(K, L, A, 'NCrossBay', rectp(27.88, 103.60, 32.22, 104.0), (29.70, 103.60), (27.88, 103.60),
             (32.22, 103.60), 18.75)

    # ---- N_proj: fire stair (research 9d4b8125), walls to the 16.3 eave under the north mansard --
    # research 9e109186 A9(6)/A10(e): x 32.47-34.95, y 106.51-116.57; one window stack on the south
    # return at x 33.68 (levels est.); east and north walls blank
    npj = rectp(32.4, 106.5, 34.94, 116.6)
    W = K.Wing(A, 'NProj', npj, 0, 16.3, wall_mat='brick55')
    nb_trim(L, W)
    nb_win(L, W, 33.68, 106.5)
    W.build()

