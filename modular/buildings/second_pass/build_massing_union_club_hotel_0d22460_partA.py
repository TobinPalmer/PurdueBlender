"""Union Club Hotel second pass, builder part A (research-local metres, z = 0 at grade).

South half of the hotel: S_body, south end + canted bay, block A (PMU junction), C link,
D and F bays, E_part (one-storey east wing) and the entrance vestibule. The porte-cochere moved
to part D in r02.
Spec and evidence: audit/massing_union_club_hotel_0d22460/second_pass/build_plan.md,
reference_index.json, research/second_pass/buildings/<id>/lidar_roof_heights.json.
Positions marked (est.) in build_plan.md are estimated from photos, not measured.
r02: bay and window positions follow the research lead's answers (commit 9d4b8125, ANSWER 2/11/12:
L02 plan fit S = 18.186 px/m, RMS 0.216 m, registered photos and the 2020 west-patio 360 crops).
r02 also folds in the research answers of commit 9e109186 (A8 F bay, A9(1) canted bay, A9(2) 8Eleven
curtain wall, A10(c) D bay); the schedules are in research/second_pass/buildings/<id>/README.md.
Research commit a2b4574c (REQUEST 11(a)/(b)): the canted bay on the full GIS ring with measured
openings.
"""
import bmesh

F1, F2, F3 = (1.0, 1.9), (4.2, 1.8), (7.3, 1.65)   # (sill z, light height) per floor
FLOORS = (F1, F2, F3)
EAVE = 10.2

S_BODY = [(5.22, 8.76), (21.35, 8.76), (21.35, 40.85), (14.2, 40.85), (14.2, 44.16), (8.83, 44.16),
          (8.85, 41.55), (5.24, 41.57)]
# canted bay: full GIS ring (research a2b4574c, REQUEST 11(a)/(b), +-0.05 m): front x 3.53, y 0.97-3.31;
# both splays 1.37 m; the SW splay reaches y 0.00 (r02 clipped it at y 0.41)
CANTED = [(4.71, 0.00), (4.71, 4.29), (4.50, 4.29), (3.53, 3.31), (3.53, 0.97), (4.50, 0.00)]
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


def trim3(L, W, eave=EAVE, edges=None, string=6.95, dent=True, plinth=True):
    """Three-storey trim: limestone plinth, second-floor string, dentil course, eave band."""
    if plinth:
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


# 8Eleven curtain-wall bays on the west face (research 9e109186, A9(2)), world y:
# (y0, y1, upper transom z, y of the vertical bar under the 3.12 door-head transom). Bay 2 has one
# mullion at 15.69 over its full height; bays 1 and 3 are 2 x 2 above the transom with a 0.95 m door
# and a sidelight below it (the door side is not recorded: est.). Between the bays: 0.54 m piers.
CW_BAYS = ((12.74, 14.21, 4.66, 13.69), (14.75, 16.63, 4.72, 15.69), (17.17, 18.71, 4.66, 17.76))


def curtain_wall(L, W, x, y0, y1, top, bays=CW_BAYS, frame=0.34, transom=3.12, bar=0.07, depth=0.15):
    """2020 8Eleven glazed front (research 9e109186, A9(2)): a flush (+0.02) limestone frame `frame`
    wide round y0..y1 from grade to `top`, holding a dark-bronze grid (0.07 m bars, ~0.1 m behind
    the frame) in the listed bays; the piers between the bays are uncut brick wall. Each bay has a
    door-head transom at `transom`, one upper transom, a vertical bar above the door-head transom at
    the bay centre and one below it at the door/sidelight split. No spandrel panel (none recorded)."""
    i, u0 = L.edge_for(W, x, y0)
    i1, u1 = L.edge_for(W, x, y1)
    if i1 != i:
        raise ValueError(f'curtain wall spans two edges ({i}, {i1})')
    a, t, n, ln = W.edge(i)
    ua, ub = min(u0, u1), max(u0, u1)
    zt = top - frame
    fr = W.part('bronze')
    fd0, fd1 = -depth + 0.025, -depth + 0.08        # the frame depth Wing.opening uses
    hb = bar / 2
    for by0, by1, z_up, y_split in bays:
        ib0, b0 = L.edge_for(W, x, by0)
        ib1, b1 = L.edge_for(W, x, by1)
        if ib0 != i or ib1 != i:
            raise ValueError(f'curtain-wall bay {by0}-{by1} is not on edge {i}')
        b0, b1 = min(b0, b1), max(b0, b1)
        uc = (b0 + b1) / 2
        W.opening(i, uc, 0.0, b1 - b0, zt, depth=depth, mull=(1, 1), frame_w=bar, sill=False,
                  transom=transom, frame_mat='bronze')
        us = L.edge_for(W, x, y_split)[1]
        L._box(fr, a, t, n, uc - hb, uc + hb, transom, zt, fd0, fd1)       # bar above the transom
        L._box(fr, a, t, n, us - hb, us + hb, 0.0, transom, fd0, fd1)      # door / sidelight bar
        L._box(fr, a, t, n, b0, b1, z_up - hb, z_up + hb, fd0, fd1)        # upper transom
        L.surround(W, i, b0, b1, 0.0, zt, sw=0.03, depth=depth, proj=0.0, sill=False, mat='bronze')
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


def cb_louvre(K, W, i, uc, z0, z1, lw, fw=0.05):
    """r03, README:168 (pano_b 2x, measured): the upper half of the NW splay's F1 light (z 1.08-1.82)
    is a dark horizontal intake louvre, not glass. Dark panel just in front of the glass (opening
    depth 0.22 -> glass at -0.19) and five blades recessed inside the 0.05 frame (frame face -0.14)."""
    a, t, n, ln = W.edge(i)
    lv = W.part('louvre')
    u0, u1 = uc - lw / 2 + fw, uc + lw / 2 - fw
    za, zb = z0 + fw / 2, z1 - fw
    K.bm_box_oriented(lv, a, t, n, u0, u1, za, zb, -0.185, -0.175)
    for k in range(1, 6):
        zc = za + (zb - za) * k / 6
        K.bm_box_oriented(lv, a, t, n, u0, u1, zc - 0.012, zc + 0.012, -0.175, -0.15)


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
    ed = live_edges(W)
    iw = L.edge_for(W, 5.23, 25.0)[0]
    trim3(L, W, edges=ed, plinth=False)
    L.string_course(W, 0.0, 0.45, proj=0.05, edges=[e for e in ed if e != iw])
    split_string(L, W, 5.23, 25.0, 0.0, (12.40, 19.05), h=0.45)   # the glazing starts at grade
    # east rhythm (ANSWER 2, +-0.22 m): pairs at 15.72 / 22.19 (above E_part, upper floors only),
    # 28.26 and 34.34 on all floors
    pairs(L, W, [(21.35, y) for y in (15.72, 22.19)], floors=(F2, F3))   # above E_part
    pairs(L, W, [(21.35, 28.26), (21.35, 34.34)])
    # west face (ANSWER 12, 2020 west-patio 360 crops + L02 plan): F1 door / F2-F3 singles at 10.35,
    # the 8Eleven curtain wall (research 9e109186 A9(2): frame y 12.40-19.05, z 0-6.54, piers
    # 14.48 / 16.90) with a cream pair above at 15.50, a pair at 21.88 whose ground-floor lights are
    # blind brick panels, pairs at 28.02 / 34.13 and a second limestone string course at ~3.55
    # (stopped at the curtain-wall frame)
    L.win(W, 5.23, 10.35, 0.0, 1.05, 2.45, mull=(1, 1), transom=1.95, door=True)
    singles(L, W, [(5.23, 10.35)], floors=(F2, F3))
    curtain_wall(L, W, 5.23, 12.40, 19.05, 6.54)
    pairs(L, W, [(5.23, 15.50)], floors=(F3,))
    pairs(L, W, [(5.23, 21.88)], floors=(F2, F3))
    blind_pair(L, W, 5.23, 21.88, F1)
    pairs(L, W, [(5.23, 28.02), (5.23, 34.13)])
    split_string(L, W, 5.23, 25.0, 3.55, (12.40, 19.05))
    pairs(L, W, [(7.05, 41.56), (11.5, 44.16)])
    W.build()

    # ---- South end (under the combined mansard) and the canted bay ----------------------------
    W = K.Wing(A, 'SouthEnd', rectp(4.71, 0.41, 14.5, 8.76), 0, EAVE)
    trim3(L, W, edges=live_edges(W))
    pairs(L, W, [(4.71, 6.5)])
    W.build()
    # research 9e109186 A9(1) + ANSWER 11 crop: smooth limestone on all three faces. Per floor a
    # single on each splay and a stone-mullioned pair on the west front; recessed spandrel panels
    # (carved relief kept from ANSWER 11, est.), a dentil course and an F2 sill band; a recessed
    # frieze, a cornice necking and a flat coping to 10.75. Openings (research a2b4574c, REQUEST
    # 11(a)/(b), measured +-0.04 m): front pair 0.65 + 0.22 + 0.65 centred on the front (y 2.14),
    # splay singles 0.58 m at the splay centres; plain 0.05 m ashlar reveals, no projecting surround.
    cb_floors = ((0.35, 1.47, (2, 2), 0.73), (3.08, 2.30, (3, 5), None), (7.78, 1.62, (3, 4), None))
    W = K.Wing(A, 'CantedBay', CANTED, 0, 10.30, wall_mat='stone')
    ed = [e for e in live_edges(W) if W.edge(e)[2].x < 0.5]       # not the face hidden in SouthEnd
    L.string_course(W, 0.0, 0.30, proj=0.05, edges=ed)            # plinth below the 0.35 F1 sill (est.)
    L.dentils(W, 2.68, 2.82, step=0.40, bw=0.16, proj=0.06, edges=ed)
    L.string_course(W, 2.82, 0.26, proj=0.05, edges=ed)           # F2 sill band
    L.string_course(W, 10.30, 0.18, proj=0.08, edges=ed)          # cornice necking
    for (x, y), lw, gap, n in (((3.53, 2.14), 0.65, 0.22, 2), ((4.015, 3.80), 0.58, 0.0, 1),
                               ((4.015, 0.485), 0.58, 0.0, 1)):
        i, u = L.edge_for(W, x, y)
        a, t, nn, ln = W.edge(i)
        tot = n * lw + (n - 1) * gap
        u0 = u - tot / 2
        for zb, h, mull, trn in cb_floors:
            mulls = []
            for k in range(n):
                uc = u0 + lw / 2 + k * (lw + gap)
                W.opening(i, uc, zb, lw, h, mull=mull, frame_w=0.05, sill=False, transom=trn)
                if trn is not None and y > 3.5:                 # NW splay F1 only (README:168)
                    cb_louvre(K, W, i, uc, zb + trn, zb + h, lw)
                if k < n - 1:
                    mulls.append((uc + lw / 2 + gap / 2, gap))
            L.surround(W, i, u0, u0 + tot, zb, zb + h, sw=0.05, proj=0.0, mullions=mulls, sill=False,
                       head=False)
        for z0, z1 in ((1.98, 2.68), (5.75, 7.35)):                 # recessed spandrel panels
            W.cutters.append((a, t, nn, [(u - tot / 2, z0), (u + tot / 2, z0), (u + tot / 2, z1),
                                         (u - tot / 2, z1)], 0.04))
            L._box(W.part('carved'), a, t, nn, u - tot / 2, u + tot / 2, z0, z1, -0.07, -0.035)
    # r03: the r02 frieze cutters spanned u 0..ln and overlapped at the canted corners, and the
    # EXACT boolean then returned an EMPTY UCH_CantedBay_Walls (0 verts, r02/inspect_copy.json).
    # tools/canted_probe.py (r02/canted_probe.txt): stopping each cutter 0.03 m short of the
    # corners gives 193 verts / 0 non-manifold edges, so the profile now runs 0.03..ln-0.03.
    for i in ed:                                                     # recessed frieze 9.65-10.25
        a, t, nn, ln = W.edge(i)
        W.cutters.append((a, t, nn, [(0.03, 9.65), (ln - 0.03, 9.65), (ln - 0.03, 10.25),
                                     (0.03, 10.25)], 0.04))
    W.build()
    K.flat_roof(A, 'CantedBay', CANTED, 10.30, parapet=0.18, coping=0.27, thick=0.3, wall_mat='stone')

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
    # LiDAR (0.25 m grid, ring-corrected): the bay projects only ~0.35 m from the courtyard face.
    # Research 9e109186 (A10(c)): above the E_part roof the bay runs y 8.78-13.97 (12.60 is only
    # where E_part meets S_body); upper-floor pair at 11.31; the coped front gable spans y 9.45-13.25
    # (apex y 11.35, coping top 12.75) with ~0.68 m flat shoulders on the bay cornice.
    W = K.Wing(A, 'DBay', rectp(21.35, 8.78, 21.70, 13.97), 0, 10.0)
    trim3(L, W, eave=10.0, edges=live_edges(W), dent=False)    # MARR-EXT-02: no dentils on the bay
    pairs(L, W, [(21.70, 11.31)], floors=(F2, F3), lw=0.62, gap=0.18)
    # (r01's south-face window removed: the measured 0.35 m return has no room for one)
    W.build()
    L.gable_roof(A, 'DBay', (21.55, 11.35), (17.0, 11.35), 1.90, 10.0, 12.42, ov_side=0.12)
    # MARR-EXT-02 (fitted camera): no kneelers; the coping lands on a springing band (~10.68-10.92)
    # that runs past both gable walls, inner band at ~11.6; coping top 12.75 (research 9e109186).
    L.gable_wall(A, 'DBayE', (21.70, 9.45), (21.70, 13.25), 9.7, 10.9, 12.54, thick=0.4,
                 bands=((11.6, 0.12),), kneeler=False)
    K.box(A, 'DBaySpringBand', rectp(21.70 - 0.42, 9.33, 21.70 + 0.07, 13.37), 10.68, 10.92, 'stone')
    # r03: rainwater leader just north of the bay (README:153; MARR-EXT-02 u ~795: dark bronze pipe
    # from the main cornice down to the E_part roof strip; 0.10 m section est.)
    K.box(A, 'RWL_DBayN', rectp(21.40, 14.05, 21.50, 14.15), 3.86, 10.05, 'bronze')

    # ---- F bay (shallow gabled projection at the north end of the courtyard face) -------------
    # Research 9e109186 (A8, REQUEST 8 resolved): the masonry bay runs y 36.29-40.85 into the
    # MidBlock south wall (no return at 40.02), pair at 38.95 (piers 1.76 S / 1.00 N); the coped
    # front gable above the 10.20 cornice spans y 37.30-40.60 (apex y 38.95, coping top ~12.68;
    # LiDAR p90 12.66, max 12.78), leaving a 1.01 m flat shoulder on the south and 0.25 m on the
    # north. The wing runs on 0.15 m into the MidBlock (no coplanar face at 40.85).
    W = K.Wing(A, 'FBay', rectp(21.33, 36.29, 21.65, 41.0), 0, EAVE)
    trim3(L, W, edges=live_edges(W))
    pairs(L, W, [(21.65, 38.95)], lw=0.72, gap=0.20)
    W.build()
    L.gable_roof(A, 'FBay', (21.5, 38.95), (18.6, 38.95), 1.65, EAVE, 12.28, ov_side=0.1)
    L.gable_wall(A, 'FBayE', (21.65, 37.30), (21.65, 40.60), 9.9, EAVE, 12.42, thick=0.35)
    # r03: rainwater leader in the recessed corner south of the bay (README:147; CDG u ~763-780:
    # dark pipe from the cornice to the ground; 0.10 m section est.)
    K.box(A, 'RWL_FBayS', rectp(21.40, 36.14, 21.50, 36.24), 0.0, 10.05, 'bronze')
    # ---- W bay (ANSWER 12): x 4.83-5.22, y 36.09-41.55 (to the NW corner), pair 38.73, coped gable
    # ~12.65; the 3.55 string course of the west face runs across it
    W = K.Wing(A, 'WBay', rectp(4.83, 36.09, 5.22, 41.55), 0, EAVE)
    trim3(L, W, edges=live_edges(W))
    L.string_course(W, 3.55, 0.15, proj=0.05, edges=L.edges_facing(W, -1, 0))
    pairs(L, W, [(4.83, 38.73)], lw=0.66, gap=0.18)
    W.build()
    L.gable_roof(A, 'WBay', (5.0, 38.82), (7.6, 38.82), 2.73, EAVE, 12.3, ov_side=0.1)
    # r03: README 12.65 is the coping top (as for D/F bays): masonry apex = partC.apex_for(12.65,
    # EAVE, 2.73) = 12.443 (r02 passed 12.65 as the apex, putting the coping top at 12.865)
    L.gable_wall(A, 'WBayW', (4.83, 41.55), (4.83, 36.09), 9.9, EAVE, 12.443, thick=0.35)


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

