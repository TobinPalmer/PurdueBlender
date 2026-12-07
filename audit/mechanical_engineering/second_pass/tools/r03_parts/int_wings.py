# ======================================================================== r03 interior: 1929 and 1942/1948 wings (BAR frame)
# 1929: raised ground floor 1.2 over a crawl space (dark basement glass), floors 5.0 and 8.5, ceiling 11.35 under the
# 11.7 roof; central corridor u 36.2-38.6; G machine shop at the SE end with the loading dock (evidence: ME shop
# G039, labs 1030A-F, floor-2 computer labs / electronics shop / lab 2046). 1942/1948: floors 1.3 and 4.5, ceiling
# 7.25; double-loaded office corridor u 60.8-62.8, research lab across the SE end, NE entrance hall with the
# glass-block stair light. Room sizes are estimates on the window piers (interior_layout.md).


def VK(k):
    return 20.95 + 4.503 * k


def WK(k):
    return 20.85 + 3.4754 * k


ST29 = (27.3, 21.1, 30.5, 29.9)
E29 = [VK(k) for k in range(1, 10)]
E42 = [WK(k) for k in range(1, 13)]


def vsplit(v0, v1, edges, kind):
    e = [v0] + [x for x in edges if v0 + 1.0 < x < v1 - 1.0] + [v1]
    return [(x, y, kind) for x, y in zip(e, e[1:])]


W29_ROOMS = [
    ([(19.55, VK(2), "stair"), (VK(2), VK(4), "lab"), (VK(4), VK(6), "lab")],
     [(19.55, VK(3), "lab"), (VK(3), VK(6), "lab")], VK(6), "shop"),
    ([(19.55, VK(2), "stair"), (VK(2), VK(4), "lab"), (VK(4), VK(6), "lab"), (VK(6), VK(8), "lab"),
      (VK(8), VK(9), "lab")],
     [(19.55, VK(2), "lab"), (VK(2), VK(4), "lab"), (VK(4), VK(6), "lab"), (VK(6), VK(8), "lab"),
      (VK(8), VK(9), "office")], VK(9), "lab"),
    ([(19.55, VK(2), "stair"), (VK(2), VK(4), "complab"), (VK(4), VK(6), "complab"), (VK(6), VK(9), "lab")],
     [(19.55, VK(2), "complab"), (VK(2), VK(3), "office"), (VK(3), VK(4), "office"), (VK(4), VK(6), "lab"),
      (VK(6), VK(9), "lab")], VK(9), "lab"),
]


def wing_side(mb, z0, z1, rooms, ua, ub, cwu, win, holes=(), doors=()):
    """One side of a wing corridor (rooms along v): furniture, lights, corridor wall with doors, cross walls."""
    F = BAR
    dd = list(doors)
    for (v0, v1, kind) in rooms:
        if kind in ("stair", "hall", "balcony"):
            continue
        dd.append(v0 + 1.0 if v1 - v0 > 2.6 else (v0 + v1) / 2)
        room_fill(mb, F, kind, ua, v0 + 0.075, ub, v1 - 0.075, z0, win, front="-b")
        lights(mb, F, ua + 0.4, v0 + 0.4, ub - 0.4, v1 - 0.4, z1)
    pwall(mb, F, cwu, rooms[0][0], cwu, rooms[-1][1], z0, z1, holes=holes, doors=dd)
    for (v0, v1, kind) in rooms[1:]:
        wall(mb, F, ua, v0, ub, v0, z0, z1)


def machine_shop(mb, F, a0, b0, a1, b1, z):
    ni, nj = int((a1 - a0 - 2.0) / 3.4), int((b1 - b0 - 2.0) / 3.2)
    for i in range(ni):
        for j in range(nj):
            ca = a0 + 1.0 + (a1 - a0 - 2.0) * (i + 0.5) / ni
            cb = b0 + 1.0 + (b1 - b0 - 2.0) * (j + 0.5) / nj
            if ca < a0 + 4.5 and 54.0 < cb < 64.0:
                continue   # clear aisle inside the loading-dock door
            if (i + j) % 3 == 2:
                bench(mb, F, ca - 1.2, cb - 0.45, 2.4, 0.9, z)
            else:
                machine(mb, F, ca - 0.9, cb - 0.6, 1.8, 1.2, z, h=1.7)


def build_1929_interior(mb):
    F = BAR
    ua, ub = 27.15, 47.75
    cw = (36.2, 38.6)
    outer = rect(ua, 19.55, ub, 67.03)
    hole = rect(ST29[0], ST29[1] + 1.3, ST29[2], ST29[3])
    plate(mb, F, outer, [], 1.2, 1.2, "concrete", None, "int_white")
    plate(mb, F, outer, [hole], 5.0, 0.35, "vinyl", "ceil_bar")
    plate(mb, F, outer, [hole], 8.5, 0.35, "vinyl", "ceil_bar")
    slab(mb, F.pts(outer), [], 11.35, 0.0, None, "ceil_bar")
    for i, (z0, z1) in enumerate(((1.2, 4.65), (5.0, 8.15), (8.5, 11.35))):
        sw, ne, vend, endk = W29_ROOMS[i]
        F.box(mb, "terrazzo", cw[0] + 0.075, 19.55, cw[1] - 0.075, vend - 0.075, z0, z0 + 0.008, skip=("bottom",))
        lights(mb, F, cw[0] + 0.3, 19.9, cw[1] - 0.3, vend - 0.3, z1, sa=2.0, sb=3.4)
        wing_side(mb, z0, z1, sw, ua, cw[0] - 0.075, cw[0], "-a", doors=[25.45])
        wing_side(mb, z0, z1, ne, cw[1] + 0.075, ub, cw[1], "+a")
        wall(mb, F, ua, vend, ub, vend, z0, z1, doors=(37.4,), dw=1.8 if i == 0 else 1.0)
        wall(mb, F, 30.575, ST29[1] + 1.3, 30.575, VK(2) - 0.075, z0, z1)   # stair enclosure
        lights(mb, F, 30.9, 19.9, 35.9, 29.6, z1)                           # stair lobby
        if endk == "shop":
            machine_shop(mb, F, ua, vend + 0.075, ub, 67.03, z0)
        else:
            room_fill(mb, F, endk, ua, vend + 0.075, ub, 67.03, z0, "+b", front="-b")
        lights(mb, F, ua + 0.5, vend + 0.5, ub - 0.5, 66.6, z1)
    ustair(mb, F, *ST29, [1.2, 5.0, 8.5])
    seg_rail(mb, F.p(ST29[0], ST29[1] + 1.3), F.p((ST29[0] + ST29[2]) / 2, ST29[1] + 1.3), 8.5)
    # SW face behind Gatewood (gw_low / gw_east): party wall in the hidden runs of the exterior wall
    poly = ccw([tuple(p) for p in VOL["w1929"]])
    for i in range(4):
        A, t, out, L = _edge(poly[i], poly[(i + 1) % 4])
        if out.dot(Vector(U2)) < -0.9:
            for (s0, s1, cov) in runs(A, t, out, L):
                if cov > 0.0:
                    party(mb, A, t, out, s0, s1, 0.0, min(cov, 13.0), "int_wall_gw", "int_wall")


def build_1942_interior(mb):
    F = BAR
    ua, ub = 54.55, 69.07
    cw = (60.8, 62.8)
    v9 = WK(9)
    g_out = [(ua, 19.55), (ub, 19.55), (ub, 41.85), (66.2, 41.85), (66.2, 45.03), (ub, 45.03), (ub, 66.98), (ua, 66.98)]
    f1_out = [(ua, 19.55), (ub, 19.55), (ub, 41.85), (65.0, 41.85), (65.0, 45.03), (ub, 45.03), (ub, 66.98),
              (ua, 66.98)]
    plate(mb, F, g_out, [], 1.3, 1.3, "vinyl", None, "int_white")
    plate(mb, F, f1_out, [rect(57.6, 36.2, 60.5, 41.45)], 4.5, 0.25, "vinyl", "ceil_bar")
    slab(mb, F.pts(rect(ua, 19.55, ub, 66.98)), [], 7.25, 0.0, None, "ceil_bar")
    for i, (z0, z1) in enumerate(((1.3, 4.25), (4.5, 7.25))):
        sw = vsplit(19.55, WK(4), E42, "office") + [(WK(4), WK(6), "stair")] + vsplit(WK(6), v9, E42, "office")
        ne = vsplit(19.55, WK(6), E42, "office") + [(WK(6), WK(7), "hall" if i == 0 else "balcony")] + \
            vsplit(WK(7), v9, E42, "office")
        F.box(mb, "terrazzo", cw[0] + 0.075, 19.55, cw[1] - 0.075, v9 - 0.075, z0, z0 + 0.008, skip=("bottom",))
        lights(mb, F, cw[0] + 0.3, 19.9, cw[1] - 0.3, v9 - 0.3, z1, sa=1.6, sb=3.4)
        wing_side(mb, z0, z1, sw, ua, cw[0] - 0.075, cw[0], "-a", doors=[35.4])
        if i == 0:
            wing_side(mb, z0, z1, ne, cw[1] + 0.075, ub, cw[1], "+a", holes=[(42.4, 44.5, z0, z0 + 2.4)])
        else:
            wing_side(mb, z0, z1, ne, cw[1] + 0.075, ub, cw[1], "+a", doors=[42.4])
        wall(mb, F, ua, v9, ub, v9, z0, z1, doors=(61.8,))
        labroom(mb, F, ua, v9 + 0.075, ub, 66.98, z0)   # SE research lab across the end
        lights(mb, F, ua + 0.5, v9 + 0.5, ub - 0.5, 66.6, z1)
        lights(mb, F, 54.9, WK(4) + 0.4, 60.4, WK(6) - 0.4, z1, sa=2.7)   # stair hall
    # straight stair G -> F1 inside the stair hall (rises toward -v), rails round the F1 opening
    flight(mb, F, 57.6, 36.2, 60.5, 41.45, 1.3, 4.5, axis="b", rev=True)
    seg_rail(mb, F.p(57.6, 36.2), F.p(57.6, 41.45), 4.5)
    seg_rail(mb, F.p(57.6, 41.45), F.p(60.5, 41.45), 4.5)
    # NE entrance: vestibule at the door sill (0.35), short flight up to the raised ground floor, double-height hall
    F.box(mb, "int_white", 67.9, 41.85, ub, 45.03, 0.0, 0.35, fm={"top": "terrazzo"})
    F.box(mb, "int_white", 66.2, 41.85, 67.9, 45.03, 0.0, 0.35)
    flight(mb, F, 66.2, 41.85, 67.9, 45.03, 0.35, 1.3, axis="a", rev=True)
    seg_rail(mb, F.p(65.0, 41.85), F.p(65.0, 45.03), 4.5)
    lights(mb, F, 65.3, 42.2, 68.8, 44.7, 7.25, sa=1.7, sb=1.6)
