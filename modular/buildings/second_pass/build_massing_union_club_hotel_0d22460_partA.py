"""Union Club Hotel second pass, builder part A (research-local metres, z = 0 at grade).

South half of the hotel: S_body, south end + canted bay, block A (PMU junction), C link,
D and F bays, E_part (one-storey east wing) and the entrance vestibule. The porte-cochere moved
to part D in r02.
Spec and evidence: audit/massing_union_club_hotel_0d22460/second_pass/build_plan.md,
reference_index.json, research/second_pass/buildings/<id>/lidar_roof_heights.json.
Positions marked (est.) in build_plan.md are estimated from photos, not measured.
"""
import bmesh

F1, F2, F3 = (1.0, 1.9), (4.2, 1.8), (7.3, 1.65)   # (sill z, light height) per floor
FLOORS = (F1, F2, F3)
EAVE = 10.2

S_BODY = [(5.22, 8.76), (21.35, 8.76), (21.35, 40.85), (14.2, 40.85), (14.2, 44.16), (8.83, 44.16),
          (8.85, 41.55), (5.24, 41.57)]
CANTED = [(4.71, 0.41), (4.71, 4.29), (4.50, 4.29), (3.53, 3.31), (3.54, 0.98), (4.10, 0.41)]
BLOCK_A = [(14.5, 0.43), (25.11, 0.61), (25.10, 2.75), (25.24, 2.75), (25.24, 4.81), (22.98, 4.81),
           (22.98, 4.67), (14.5, 4.67)]


def tr(h):
    return round(0.6 * h, 3)


def rectp(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def live_edges(W, party_y=1.0):
    """All edges except the south party wall shared with the Memorial Union (y ~0.4)."""
    out = []
    for i in range(len(W.P)):
        a, t, n, Ln = W.edge(i)
        if n.y < -0.9 and (a.y + t.y * Ln / 2) < party_y:
            continue
        out.append(i)
    return out


def trim3(L, W, eave=EAVE, edges=None, string=6.95, dent=True):
    """Three-storey trim: limestone plinth, second-floor string, dentil course, eave band."""
    L.string_course(W, 0.0, 0.45, proj=0.05, edges=edges)
    if string:
        L.string_course(W, string, 0.15, proj=0.05, edges=edges)
    if dent:
        L.dentils(W, eave - 0.75, eave - 0.55, edges=edges)
    L.string_course(W, eave - 0.35, 0.35, proj=0.10, edges=edges)


def pairs(L, W, pts, floors=FLOORS, lw=0.72, gap=0.2, mull=(1, 1), n=2):
    for x, y in pts:
        for zb, h in floors:
            L.pair(W, x, y, zb, h, lw=lw, gap=gap, mull=mull, transom=tr(h), n=n)


def singles(L, W, pts, floors=FLOORS, w=0.75, mull=(1, 1)):
    for x, y in pts:
        for zb, h in floors:
            L.win(W, x, y, zb, w, h, mull=mull, transom=tr(h))


def quoins(W, x, y, z0, z1, step=0.3, long=0.45, short=0.28):
    """Alternating long/short limestone quoins at both ends of the edge nearest (x, y)."""
    i = None
    best = 1e9
    for k in range(len(W.P)):
        a, t, n, Ln = W.edge(k)
        mx, my = a.x + t.x * Ln / 2, a.y + t.y * Ln / 2
        d = (mx - x) ** 2 + (my - y) ** 2
        if d < best:
            best, i = d, k
    a, t, n, Ln = W.edge(i)
    st = W.part('stone')
    z = z0
    k = 0
    while z + step <= z1 + 1e-6:
        w = long if k % 2 == 0 else short
        _BOX(st, a, t, n, -0.02, w, z, z + step - 0.02, -0.02, 0.03)
        _BOX(st, a, t, n, Ln - w, Ln + 0.02, z, z + step - 0.02, -0.02, 0.03)
        z += step
        k += 1


_BOX = None   # set to sp_kit.bm_box_oriented in build()


def build(A, L):
    global _BOX
    K = L.K
    _BOX = K.bm_box_oriented
    build_south(A, L, K)
    build_east(A, L, K)
    # the porte-cochere moved to part D in r02 (refit to the GIS ring and photo heights)


def build_south(A, L, K):
    # ---- S_body: three-storey brick range, east (courtyard) and west faces -------------------
    W = K.Wing(A, 'SBody', S_BODY, 0, EAVE)
    trim3(L, W, edges=live_edges(W))
    # r02 rhythm (MARR-EXT-02 / SHIEL through the fitted reviewer cameras, LiDAR window-head ticks):
    # pairs at 15.6 / 21.6 (above E_part, upper floors only), 27.6 and 33.7 on all floors
    pairs(L, W, [(21.35, y) for y in (15.6, 21.6)], floors=(F2, F3))   # above E_part
    pairs(L, W, [(21.35, 27.6), (21.35, 33.7)])
    # west (unphotographed; BOT 2019 plan reading shifted -1 m to the LiDAR frame, est.)
    singles(L, W, [(5.23, 10.0)])
    pairs(L, W, [(5.23, y) for y in (15.6, 21.6, 27.6, 33.7)])
    pairs(L, W, [(7.05, 41.56), (11.5, 44.16)])
    W.build()

    # ---- South end (under the combined mansard) and the canted bay ----------------------------
    W = K.Wing(A, 'SouthEnd', rectp(4.71, 0.41, 14.5, 8.76), 0, EAVE)
    trim3(L, W, edges=live_edges(W))
    pairs(L, W, [(4.71, 6.5)])
    W.build()
    W = K.Wing(A, 'CantedBay', CANTED, 0, EAVE)
    trim3(L, W, edges=live_edges(W))
    pairs(L, W, [(3.535, 2.145)], lw=0.62, gap=0.18)
    singles(L, W, [(4.015, 3.80)], w=0.55)
    W.build()
    K.flat_roof(A, 'CantedBay', CANTED, EAVE, parapet=0.55, coping=0.08, thick=0.3)

    # ---- Block A (junction with the Memorial Union; Tudor window + left pair are PMU) --------
    W = K.Wing(A, 'BlockA', BLOCK_A, 0, EAVE)
    ed = live_edges(W)
    L.string_course(W, 0.0, 0.45, proj=0.05, edges=ed)
    L.string_course(W, 2.9, 0.2, proj=0.06, edges=ed)
    L.string_course(W, 6.9, 0.2, proj=0.06, edges=ed)
    L.string_course(W, EAVE - 0.35, 0.35, proj=0.10, edges=ed)
    for zb, h, trn in ((0.5, 1.8, None), (3.4, 2.5, 1.7), (7.4, 2.2, None)):
        L.pair(W, 25.105, 1.68, zb, h, lw=0.62, gap=0.18, sw=0.12, mull=(2, 3), transom=trn)
    # (r01 quoins removed: MARR-EXT-01/02 show plain brick corners on block A)
    W.build()
    L.gable_roof(A, 'BlockA', (19.85, 0.43), (19.85, 4.70), 5.6, EAVE, 14.0, ov_side=0.12)
    L.gable_wall(A, 'BlockAN', (25.24, 4.70), (14.5, 4.70), 9.9, EAVE, 14.35, thick=0.45)

    # ---- C link: brick ground storey, limestone upper storey, flat roof ------------------------
    cl = rectp(14.5, 4.67, 20.24, 8.76)
    W = K.Wing(A, 'CLink', cl, 0, 5.0)
    e = L.edges_facing(W, 1, 0)
    L.string_course(W, 0.0, 0.45, proj=0.05, edges=e)
    L.string_course(W, 4.3, 0.12, proj=0.05, edges=e)
    L.string_course(W, 4.85, 0.15, proj=0.06, edges=e)
    L.win(W, 20.24, 6.7, 0.0, 1.0, 2.2, mull=(1, 1), transom=1.75, door=True)
    W.build()
    W = K.Wing(A, 'CLinkUpper', cl, 5.0, 9.1, wall_mat='stone')
    L.arched(W, 20.24, 6.7, 6.0, 1.0, 2.4, ring=0.14, keystone=True)
    W.build()
    K.flat_roof(A, 'CLink', cl, 9.1, parapet=0.6, coping=0.08, wall_mat='stone', thick=0.3)

    # ---- D bay (cross gable at the south end of the courtyard face) ---------------------------
    # LiDAR (0.25 m grid, ring-corrected): the bay's coping reaches x ~21.75 over y ~8.75-12.4, so
    # it projects only ~0.35 m from the courtyard face (r01: 1.35 m); width 3.82 m is kept.
    W = K.Wing(A, 'DBay', rectp(21.35, 8.68, 21.70, 12.5), 0, 10.0)
    trim3(L, W, eave=10.0, edges=live_edges(W), dent=False)    # MARR-EXT-02: no dentils on the bay
    pairs(L, W, [(21.70, 10.59)], floors=(F2, F3), lw=0.62, gap=0.18)
    # (r01's south-face window removed: the measured 0.35 m return has no room for one)
    W.build()
    L.gable_roof(A, 'DBay', (21.55, 10.59), (17.0, 10.59), 1.91, 10.0, 12.55, ov_side=0.12)
    # MARR-EXT-02 (fitted camera): no kneelers; the coping lands on a full-width springing band
    # (~10.68-10.92) that runs past both walls, inner band at ~11.6, coping top ~12.8 (LiDAR 12.8).
    L.gable_wall(A, 'DBayE', (21.70, 8.68), (21.70, 12.5), 9.7, 10.9, 12.62, thick=0.4,
                 bands=((11.6, 0.12),), kneeler=False)
    K.box(A, 'DBaySpringBand', rectp(21.70 - 0.42, 8.56, 21.70 + 0.07, 12.62), 10.68, 10.92, 'stone')

    # ---- F bay (shallow gabled projection at the north end of the courtyard face) -------------
    # r02: centred at y 38.0 (MARR-EXT-02 fitted camera less the ~1 m plan-frame bias; r01 36.0)
    W = K.Wing(A, 'FBay', rectp(21.33, 35.9, 21.65, 40.1), 0, EAVE)
    trim3(L, W, edges=live_edges(W))
    pairs(L, W, [(21.65, 38.0)], lw=0.66, gap=0.18)
    W.build()
    L.gable_roof(A, 'FBay', (21.5, 38.0), (18.6, 38.0), 2.1, EAVE, 12.35, ov_side=0.1)
    L.gable_wall(A, 'FBayE', (21.65, 35.9), (21.65, 40.1), 9.9, EAVE, 12.65, thick=0.35)
    # ---- W bay: matching gabled step-out on the west face (BOT 2019 plan step + LiDAR west-slope
    # ridge bump at y ~38; the west face is unphotographed, so its detail mirrors the F bay - est.)
    W = K.Wing(A, 'WBay', rectp(4.89, 35.9, 5.26, 40.1), 0, EAVE)
    trim3(L, W, edges=live_edges(W))
    pairs(L, W, [(4.89, 38.0)], lw=0.66, gap=0.18)
    W.build()
    L.gable_roof(A, 'WBay', (5.06, 38.0), (7.95, 38.0), 2.1, EAVE, 12.35, ov_side=0.1)
    L.gable_wall(A, 'WBayW', (4.89, 40.1), (4.89, 35.9), 9.9, EAVE, 12.65, thick=0.35)


def build_east(A, L, K):
    # ---- E_part: one-storey east wing, N-S gable roof with membrane strip on the west -------
    ep = rectp(21.35, 8.85, 30.0, 26.2)
    W = K.Wing(A, 'EPart', ep, 0, 3.7)
    L.string_course(W, 0.0, 0.45, proj=0.05)
    L.string_course(W, 3.15, 0.10, proj=0.05)
    L.dentils(W, 3.25, 3.47, step=0.5, bw=0.18, proj=0.10)
    L.string_course(W, 3.55, 0.25, proj=0.14)
    L.string_course(W, 1.0, 0.12, proj=0.05, edges=L.edges_facing(W, 1, 0))   # east sill band (2020)
    for y in (20.45, 22.1, 23.75):                    # east face, MARR-EXT-02 2020 (fitted camera)
        L.win(W, 30.0, y, 1.1, 1.05, 1.45, mull=(1, 1), transom=tr(1.45))
    for x in (25.0, 28.0):                                       # north face (est.)
        L.win(W, x, 26.2, 0.7, 1.1, 2.2, mull=(1, 1), transom=tr(2.2))
    W.build()
    L.gable_roof(A, 'EPart', (26.85, 8.85), (26.85, 26.2), 3.45, 3.8, 7.2, ov_side=0.0)
    K.box(A, 'EPartFlat', rectp(21.35, 8.85, 23.5, 26.2), 3.70, 3.86, 'membrane')
    L.gable_wall(A, 'EPartS', (23.45, 8.85), (30.25, 8.85), 3.6, 3.8, 7.45, thick=0.4,
                 bands=((4.4, 0.15), (5.3, 0.15)))
    L.gable_wall(A, 'EPartN', (30.25, 26.2), (23.45, 26.2), 3.6, 3.8, 7.45, thick=0.4)
    # skylight on the east slope near the ridge (r02: r01's 1.8 x 5.5 m slab was oversized and
    # flat; MARR-EXT-02 reads a ~2 m (on slope) x 4 m panel with five glazing bars - est.)
    k = (7.2 - 3.8) / 3.45

    def zr(x):
        return 7.2 - k * (x - 26.85)

    def slab(bm, xa, xb, za, zb, ya, yb):
        K.bm_profile_extrude(bm, (0, 0), (1, 0), (0, 1), [(xa, zr(xa) + za), (xb, zr(xb) + za),
                                                          (xb, zr(xb) + zb), (xa, zr(xa) + zb)], ya, yb, 0)
    cb = bmesh.new()
    gl = bmesh.new()
    x0, x1, y0, y1 = 26.98, 28.4, 19.0, 23.0
    slab(cb, x0, x0 + 0.07, -0.03, 0.16, y0, y1)
    slab(cb, x1 - 0.07, x1, -0.03, 0.16, y0, y1)
    slab(cb, x0, x1, -0.03, 0.165, y0, y0 + 0.07)
    slab(cb, x0, x1, -0.03, 0.165, y1 - 0.07, y1)
    for j in range(1, 6):
        yc = y0 + j * (y1 - y0) / 6
        slab(cb, x0 + 0.05, x1 - 0.05, -0.03, 0.155, yc - 0.03, yc + 0.03)
    slab(gl, x0 + 0.05, x1 - 0.05, 0.10, 0.12, y0 + 0.05, y1 - 0.05)
    L.add(A, 'EPartSkylightCurb', cb, 'metal')
    L.add(A, 'EPartSkylightGlass', gl, 'skyglass')

    # ---- Entrance vestibule under the porte-cochere ------------------------------------------
    vp = rectp(30.0, 11.05, 33.0, 17.71)
    W = K.Wing(A, 'Vestibule', vp, 0, 3.3)
    L.string_course(W, 0.0, 0.45, proj=0.05)
    L.string_course(W, 3.05, 0.25, proj=0.10)
    L.win(W, 31.6, 11.05, 0.0, 2.0, 2.7, mull=(2, 1), transom=2.2, door=True)
    # east face (under the porte): a wide glazed entrance from the SW pier to a stone jamb at y ~14.8,
    # plain brick to the north (MARR-EXT-02 2020, fitted camera; r01's north window removed)
    L.win(W, 33.0, 13.3, 0.0, 3.0, 2.95, mull=(3, 1), transom=2.4, door=True)

    W.build()
    L.gable_roof(A, 'Vestibule', (33.0, 14.38), (27.5, 14.38), 3.33, 3.4, 6.5, ov_side=0.25)
    L.gable_wall(A, 'VestE', (33.0, 11.05), (33.0, 17.71), 3.3, 3.4, 6.5, thick=0.3, coping=False,
                 kneeler=False)
    K.box(A, 'VestCanopy', rectp(30.3, 9.85, 32.9, 11.1), 3.0, 3.35, 'stone')

