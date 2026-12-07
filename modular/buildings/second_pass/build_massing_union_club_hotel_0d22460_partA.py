"""Union Club Hotel second pass, builder part A (research-local metres, z = 0 at grade).

South half of the hotel: S_body, south end + canted bay, block A (PMU junction), C link,
D and F bays, E_part (one-storey east wing) and the entrance vestibule. The porte-cochere moved
to part D in r02.
Spec and evidence: audit/massing_union_club_hotel_0d22460/second_pass/build_plan.md,
reference_index.json, research/second_pass/buildings/<id>/lidar_roof_heights.json.
Positions marked (est.) in build_plan.md are estimated from photos, not measured.
r02: bay and window positions follow the research lead's answers (commit 9d4b8125, ANSWER 2/11/12:
L02 plan fit S = 18.186 px/m, RMS 0.216 m, registered photos and the 2020 west-patio 360 crops).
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


def curtain_wall(L, W, x, y0, y1, top, piers=(), pier_w=0.5, frame=0.30, zb=0.45, spandrel=(3.45, 4.05)):
    """2020 8Eleven glazed front (ANSWER 12): a flush limestone frame `frame` wide round a
    two-storey dark-bronze curtain wall from the plinth to `top`, split into bays by brick piers
    (uncut wall); each bay has vertical mullions ~0.75 m apart, a door-head transom and an opaque
    bronze spandrel at the second-floor line."""
    i, u0 = L.edge_for(W, x, y0)
    i1, u1 = L.edge_for(W, x, y1)
    if i1 != i:
        raise ValueError(f'curtain wall spans two edges ({i}, {i1})')
    a, t, n, ln = W.edge(i)
    ua, ub = min(u0, u1), max(u0, u1)
    cuts = sorted(L.edge_for(W, x, yp)[1] for yp in piers)
    edges = [ua + frame] + [c for p in cuts for c in (p - pier_w / 2, p + pier_w / 2)] + [ub - frame]
    zt = top - frame
    for k in range(0, len(edges), 2):
        b0, b1 = edges[k], edges[k + 1]
        bw = b1 - b0
        cols = max(2, int(round(bw / 0.75)))
        W.opening(i, (b0 + b1) / 2, zb, bw, zt - zb, depth=0.15, mull=(cols, 1), frame_w=0.07, sill=False,
                  transom=2.1, frame_mat='bronze')
        L.surround(W, i, b0, b1, zb, zt, sw=0.03, depth=0.15, proj=0.0, sill=False, mat='bronze')
        L._box(W.part('bronze'), a, t, n, b0, b1, spandrel[0], spandrel[1], -0.13, -0.06)
    st = 0.02
    W.panel(i, ua, ua + frame, 0.0, top, proj=st, mat='stone')
    W.panel(i, ub - frame, ub, 0.0, top, proj=st, mat='stone')
    W.panel(i, ua, ub, zt, top, proj=st, mat='stone')


def blind_pair(L, W, x, y, fl, lw=0.72, gap=0.2, sw=0.13, recess=0.05):
    """Pair of brick-infilled blind lights (recessed 50 mm, no glass) in one limestone surround with a
    stone mullion (ANSWER 12: ground floor of the west pair at y 21.88)."""
    i, u = L.edge_for(W, x, y)
    a, t, n, ln = W.edge(i)
    zb, h = fl
    tot = 2 * lw + gap
    u0 = u - tot / 2
    for k in range(2):
        ul = u0 + k * (lw + gap)
        W.cutters.append((a, t, n, [(ul, zb), (ul + lw, zb), (ul + lw, zb + h), (ul, zb + h)], recess))
    L.surround(W, i, u0, u0 + tot, zb, zb + h, sw=sw, depth=recess, mullions=[(u, gap)])


def split_string(L, W, x, y, z, skip, h=0.15, proj=0.05):
    """Limestone string course on the edge nearest (x, y), interrupted over skip=(y0, y1)."""
    i, _ = L.edge_for(W, x, y)
    a, t, n, ln = W.edge(i)
    s0, s1 = sorted(L.edge_for(W, x, yy)[1] for yy in skip)
    for u0, u1 in ((-proj, s0), (s1, ln + proj)):
        W.panel(i, u0, u1, z, z + h, proj=proj, mat='stone')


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
    # east rhythm (ANSWER 2, +-0.22 m): pairs at 15.72 / 22.19 (above E_part, upper floors only),
    # 28.26 and 34.34 on all floors
    pairs(L, W, [(21.35, y) for y in (15.72, 22.19)], floors=(F2, F3))   # above E_part
    pairs(L, W, [(21.35, 28.26), (21.35, 34.34)])
    # west face (ANSWER 12, 2020 west-patio 360 crops + L02 plan): F1 door / F2-F3 singles at 10.35,
    # the 8Eleven curtain wall y 12.51-19.00 (brick piers 14.50 / 16.92) with a cream pair above at
    # 15.8, a pair at 21.88 whose ground-floor lights are blind brick panels, pairs at 28.02 / 34.13
    # and a second limestone string course at ~3.55 (stopped at the curtain-wall frame)
    L.win(W, 5.23, 10.35, 0.0, 1.05, 2.45, mull=(1, 1), transom=1.95, door=True)
    singles(L, W, [(5.23, 10.35)], floors=(F2, F3))
    curtain_wall(L, W, 5.23, 12.51, 19.00, 6.8, piers=(14.50, 16.92))
    pairs(L, W, [(5.23, 15.8)], floors=(F3,))
    pairs(L, W, [(5.23, 21.88)], floors=(F2, F3))
    blind_pair(L, W, 5.23, 21.88, F1)
    pairs(L, W, [(5.23, 28.02), (5.23, 34.13)])
    split_string(L, W, 5.23, 25.0, 3.55, (12.51, 19.00))
    pairs(L, W, [(7.05, 41.56), (11.5, 44.16)])
    W.build()

    # ---- South end (under the combined mansard) and the canted bay ----------------------------
    W = K.Wing(A, 'SouthEnd', rectp(4.71, 0.41, 14.5, 8.76), 0, EAVE)
    trim3(L, W, edges=live_edges(W))
    pairs(L, W, [(4.71, 6.5)])
    W.build()
    # r02 (ANSWER 11, west-patio 360 south_cantedbay crop): smooth limestone for all three storeys,
    # multi-light sash, carved spandrel panels between the floors, flat stone parapet to ~10.75
    W = K.Wing(A, 'CantedBay', CANTED, 0, EAVE, wall_mat='stone')
    trim3(L, W, edges=live_edges(W), dent=False)
    for (x, y), lw, n in (((3.535, 2.145), 0.62, 2), ((4.015, 3.80), 0.55, 1)):
        i, u = L.edge_for(W, x, y)
        tot = n * lw + (n - 1) * 0.18
        for zb, h in FLOORS:
            L.pair(W, x, y, zb, h, lw=lw, gap=0.18, mull=(2, 4), n=n)
        for z0, z1 in ((3.12, 4.0), (6.22, 6.82)):
            W.panel(i, u - tot / 2, u + tot / 2, z0, z1, proj=0.035, mat='carved')
    W.build()
    K.flat_roof(A, 'CantedBay', CANTED, EAVE, parapet=0.47, coping=0.08, thick=0.3, wall_mat='stone')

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
    # r02 (ANSWER 2): bay y 8.78-12.60, upper-floor pair at 11.31 (off the bay centre 10.69, as measured)
    W = K.Wing(A, 'DBay', rectp(21.35, 8.78, 21.70, 12.60), 0, 10.0)
    trim3(L, W, eave=10.0, edges=live_edges(W), dent=False)    # MARR-EXT-02: no dentils on the bay
    pairs(L, W, [(21.70, 11.31)], floors=(F2, F3), lw=0.62, gap=0.18)
    # (r01's south-face window removed: the measured 0.35 m return has no room for one)
    W.build()
    L.gable_roof(A, 'DBay', (21.55, 10.69), (17.0, 10.69), 1.91, 10.0, 12.55, ov_side=0.12)
    # MARR-EXT-02 (fitted camera): no kneelers; the coping lands on a full-width springing band
    # (~10.68-10.92) that runs past both walls, inner band at ~11.6, coping top ~12.8 (LiDAR 12.8).
    L.gable_wall(A, 'DBayE', (21.70, 8.78), (21.70, 12.60), 9.7, 10.9, 12.62, thick=0.4,
                 bands=((11.6, 0.12),), kneeler=False)
    K.box(A, 'DBaySpringBand', rectp(21.70 - 0.42, 8.66, 21.70 + 0.07, 12.72), 10.68, 10.92, 'stone')

    # ---- F bay (shallow gabled projection at the north end of the courtyard face) -------------
    # r02 (ANSWER 2): bay y 36.29-40.02 at x 21.65; the main face (x 21.35) runs on for 0.83 m to the
    # NE corner. Pair and apex are centred on the measured extent (38.155): the answer's 38.99 for
    # both disagrees with that extent by exactly the 0.83 m strip (RESEARCH REQUEST 8 open).
    W = K.Wing(A, 'FBay', rectp(21.33, 36.29, 21.65, 40.02), 0, EAVE)
    trim3(L, W, edges=live_edges(W))
    pairs(L, W, [(21.65, 38.155)], lw=0.66, gap=0.18)
    W.build()
    L.gable_roof(A, 'FBay', (21.5, 38.155), (18.6, 38.155), 1.865, EAVE, 12.35, ov_side=0.1)
    L.gable_wall(A, 'FBayE', (21.65, 36.29), (21.65, 40.02), 9.9, EAVE, 12.65, thick=0.35)
    # ---- W bay (ANSWER 12): x 4.83-5.22, y 36.09-41.55 (to the NW corner), pair 38.73, coped gable
    # ~12.65; the 3.55 string course of the west face runs across it
    W = K.Wing(A, 'WBay', rectp(4.83, 36.09, 5.22, 41.55), 0, EAVE)
    trim3(L, W, edges=live_edges(W))
    L.string_course(W, 3.55, 0.15, proj=0.05, edges=L.edges_facing(W, -1, 0))
    pairs(L, W, [(4.83, 38.73)], lw=0.66, gap=0.18)
    W.build()
    L.gable_roof(A, 'WBay', (5.0, 38.82), (7.6, 38.82), 2.73, EAVE, 12.3, ov_side=0.1)
    L.gable_wall(A, 'WBayW', (4.83, 41.55), (4.83, 36.09), 9.9, EAVE, 12.65, thick=0.35)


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
    L.win(W, 31.6, 11.05, 0.0, 2.0, 2.7, mull=(2, 1), transom=2.2, door=True, frame_mat='bronze')
    # east face (under the porte): a wide glazed entrance from the SW pier to a stone jamb at y ~14.8,
    # plain brick to the north (MARR-EXT-02 2020, fitted camera; r01's north window removed)
    L.win(W, 33.0, 13.3, 0.0, 3.0, 2.95, mull=(3, 1), transom=2.4, door=True, frame_mat='bronze')

    W.build()
    L.gable_roof(A, 'Vestibule', (33.0, 14.38), (27.5, 14.38), 3.33, 3.4, 6.5, ov_side=0.25)
    L.gable_wall(A, 'VestE', (33.0, 11.05), (33.0, 17.71), 3.3, 3.4, 6.5, thick=0.3, coping=False,
                 kneeler=False)
    K.box(A, 'VestCanopy', rectp(30.3, 9.85, 32.9, 11.1), 3.0, 3.35, 'stone')

