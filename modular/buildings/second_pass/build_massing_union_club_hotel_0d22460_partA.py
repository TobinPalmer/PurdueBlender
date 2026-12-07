"""Union Club Hotel second pass, builder part A (research-local metres, z = 0 at grade).

South half of the hotel: S_body, south end + canted bay, block A (PMU junction), C link,
D and F bays, E_part (one-storey east wing), entrance vestibule and the porte-cochere.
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
    build_porte(A, L, K)


def build_south(A, L, K):
    # ---- S_body: three-storey brick range, east (courtyard) and west faces -------------------
    W = K.Wing(A, 'SBody', S_BODY, 0, EAVE)
    trim3(L, W, edges=live_edges(W))
    pairs(L, W, [(21.35, y) for y in (14.0, 17.2, 20.4, 23.6)], floors=(F2, F3))   # above E_part
    pairs(L, W, [(21.35, 28.8), (21.35, 32.4)])
    pairs(L, W, [(5.23, y) for y in (11.5, 16.7, 21.9, 27.1, 32.3, 37.5)])        # west (est.)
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
    quoins(W, 25.24, 3.78, 0.45, 9.75)
    W.build()
    L.gable_roof(A, 'BlockA', (19.85, 0.43), (19.85, 4.70), 5.6, EAVE, 14.0, ov_side=0.12)
    L.gable_wall(A, 'BlockAN', (25.24, 4.70), (14.5, 4.70), 9.6, EAVE, 14.35, thick=0.45)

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
    W = K.Wing(A, 'DBay', rectp(21.35, 8.68, 22.7, 12.5), 0, 10.0)
    trim3(L, W, eave=10.0, edges=live_edges(W))
    pairs(L, W, [(22.7, 10.59)], floors=(F2, F3), lw=0.62, gap=0.18)
    singles(L, W, [(22.0, 8.68)], w=0.7)
    W.build()
    L.gable_roof(A, 'DBay', (22.55, 10.59), (17.0, 10.59), 1.91, 10.0, 12.8, ov_side=0.12)
    L.gable_wall(A, 'DBayE', (22.7, 8.68), (22.7, 12.5), 9.4, 10.0, 13.05, thick=0.4,
                 bands=((10.85, 0.15),))

    # ---- F bay (shallow gabled projection at the north end of the courtyard face) -------------
    W = K.Wing(A, 'FBay', rectp(21.33, 34.1, 21.65, 37.9), 0, EAVE)
    trim3(L, W, edges=live_edges(W))
    pairs(L, W, [(21.65, 36.0)], lw=0.66, gap=0.18)
    W.build()
    L.gable_roof(A, 'FBay', (21.5, 36.0), (18.6, 36.0), 1.9, EAVE, 12.35, ov_side=0.1)
    L.gable_wall(A, 'FBayE', (21.65, 34.1), (21.65, 37.9), 9.6, EAVE, 12.65, thick=0.35)


def build_east(A, L, K):
    # ---- E_part: one-storey east wing, N-S gable roof with membrane strip on the west -------
    ep = rectp(21.35, 8.85, 30.0, 26.2)
    W = K.Wing(A, 'EPart', ep, 0, 3.7)
    L.string_course(W, 0.0, 0.45, proj=0.05)
    L.string_course(W, 3.15, 0.10, proj=0.05)
    L.dentils(W, 3.25, 3.47, step=0.5, bw=0.18, proj=0.10)
    L.string_course(W, 3.55, 0.25, proj=0.14)
    for y in (19.5, 22.0, 24.5):
        L.win(W, 30.0, y, 0.7, 1.1, 2.2, mull=(1, 1), transom=tr(2.2))
    for x in (25.0, 28.0):                                       # north face (est.)
        L.win(W, x, 26.2, 0.7, 1.1, 2.2, mull=(1, 1), transom=tr(2.2))
    W.build()
    L.gable_roof(A, 'EPart', (26.85, 8.85), (26.85, 26.2), 3.45, 3.8, 7.2, ov_side=0.0)
    K.box(A, 'EPartFlat', rectp(21.35, 8.85, 23.5, 26.2), 3.70, 3.86, 'membrane')
    L.gable_wall(A, 'EPartS', (23.45, 8.85), (30.25, 8.85), 3.0, 3.8, 7.45, thick=0.4,
                 bands=((4.4, 0.15), (5.3, 0.15)))
    L.gable_wall(A, 'EPartN', (30.25, 26.2), (23.45, 26.2), 3.0, 3.8, 7.45, thick=0.4)
    # skylight on the east slope
    k = (7.2 - 3.8) / 3.45

    def zr(x):
        return 7.2 - k * (x - 26.85)
    cb = bmesh.new()
    gl = bmesh.new()
    x0, x1 = 27.5, 29.3
    K.bm_profile_extrude(cb, (0, 0), (1, 0), (0, 1), [(x0, zr(x0)), (x1, zr(x1)), (x1, zr(x1) + 0.14),
                                                      (x0, zr(x0) + 0.14)], 18.5, 24.0, 0)
    K.bm_profile_extrude(gl, (0, 0), (1, 0), (0, 1), [(x0 + 0.06, zr(x0 + 0.06) + 0.14),
                                                      (x1 - 0.06, zr(x1 - 0.06) + 0.14),
                                                      (x1 - 0.06, zr(x1 - 0.06) + 0.16),
                                                      (x0 + 0.06, zr(x0 + 0.06) + 0.16)], 18.56, 23.94, 0)
    L.add(A, 'EPartSkylightCurb', cb, 'metal')
    L.add(A, 'EPartSkylightGlass', gl, 'glass')

    # ---- Entrance vestibule under the porte-cochere ------------------------------------------
    vp = rectp(30.0, 11.05, 33.0, 17.71)
    W = K.Wing(A, 'Vestibule', vp, 0, 3.3)
    L.string_course(W, 0.0, 0.45, proj=0.05)
    L.string_course(W, 3.05, 0.25, proj=0.10)
    L.win(W, 31.6, 11.05, 0.0, 2.0, 2.7, mull=(2, 1), transom=2.2, door=True)
    L.win(W, 33.0, 14.38, 0.0, 2.0, 2.6, mull=(2, 1), transom=2.15, door=True)
    for y in (12.4, 16.35):
        L.win(W, 33.0, y, 0.6, 0.9, 2.0, mull=(1, 2))
    W.build()
    L.gable_roof(A, 'Vestibule', (33.0, 14.38), (27.5, 14.38), 3.33, 3.4, 6.5, ov_side=0.25)
    K.box(A, 'VestCanopy', rectp(30.3, 9.85, 32.9, 11.1), 3.0, 3.35, 'stone')


def build_porte(A, L, K):
    """Brick-and-limestone porte-cochere: four piers, lettered limestone beam, gabled roof."""
    st = bmesh.new()
    br = bmesh.new()
    piers = [(39.85, 10.6, 3.0), (39.85, 17.15, 3.0), (33.0, 10.6, 5.35), (33.0, 17.15, 5.35)]
    for x0, y0, ztop in piers:
        K.bm_prism(br, rectp(x0, y0, x0 + 0.85, y0 + 0.85), 0.3, ztop)
        pp = rectp(x0 - 0.05, y0 - 0.05, x0 + 0.9, y0 + 0.9)
        K.bm_prism(st, pp, 0.0, 0.3)
        K.bm_prism(st, pp, 1.05, 1.25)
    for x0, y0, ztop in piers[2:]:
        K.bm_prism(st, rectp(x0 - 0.06, y0 - 0.06, x0 + 0.91, y0 + 0.91), 5.35, 5.5)
    K.bm_prism(st, rectp(39.85, 10.6, 40.8, 18.0), 3.0, 3.25)          # east lintel
    K.bm_prism(st, rectp(33.85, 10.6, 40.2, 11.1), 4.05, 5.35)         # south (lettered) beam
    K.bm_prism(st, rectp(33.85, 17.5, 40.2, 18.0), 4.05, 5.35)         # north beam
    K.bm_prism(st, rectp(33.0, 11.45, 33.5, 17.15), 4.05, 5.35)        # west beam
    K.bm_prism(st, rectp(33.8, 10.5, 40.2, 11.18), 5.2, 5.36)          # eave caps
    K.bm_prism(st, rectp(33.8, 17.42, 40.2, 18.1), 5.2, 5.36)
    L.add(A, 'PortePiers', br, 'brick')
    L.add(A, 'PorteStone', st, 'stone')
    K.box(A, 'PorteSoffit', rectp(33.5, 11.1, 40.2, 17.5), 4.0, 4.06, 'soffit')
    L.gable_roof(A, 'Porte', (40.4, 14.3), (33.1, 14.3), 3.7, 5.35, 8.0, ov_side=0.25)
    L.gable_wall(A, 'PorteE', (40.75, 10.6), (40.75, 18.0), 3.25, 5.35, 8.35, thick=0.55,
                 bands=((4.55, 0.2), (6.6, 0.15)))
    L.gable_wall(A, 'PorteW', (33.0, 18.0), (33.0, 10.6), 5.0, 5.35, 8.35, thick=0.45)
    L.text_mesh(A, 'PorteE_Letters', 'UNION CLUB HOTEL', (40.765, 14.3, 3.65), (90, 0, 90), size=0.34,
                extrude=0.012, mat='metal')
    L.text_mesh(A, 'PorteS_Letters', 'UNION CLUB HOTEL', (37.0, 10.588, 4.70), (90, 0, 0), size=0.40,
                extrude=0.012, mat='metal')
    # box lanterns bracketed to the south face of the lettered beam, one at each end, centred
    # on the lettering line (MARR-EXT-01, MARR-EXT-02, SHIEL-EXT)
    rod = bmesh.new()
    s = 0.36
    for x in (34.3, 39.45):
        yc = 10.6 - 0.08 - s / 2
        L.lantern(A, f'PorteLantern{int(x)}', x, yc, 4.30, s)
        K.bm_prism(rod, rectp(x - 0.03, yc + s / 2 - 0.01, x + 0.03, 10.6), 4.58, 4.64)   # bracket arm
        K.bm_prism(rod, rectp(x - 0.07, 10.575, x + 0.07, 10.6), 4.45, 4.78)              # back plate
    K.bm_prism(rod, rectp(40.75, 14.28, 40.95, 14.32), 4.62, 4.66)     # wall-lamp bracket
    L.add(A, 'PorteLampRods', rod, 'metal')
    L.lantern(A, 'PorteE_Lamp', 40.97, 14.3, 4.15, 0.26)
