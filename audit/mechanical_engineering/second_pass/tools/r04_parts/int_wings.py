# ======================================================================== r03 interior: 1929 and 1942/1948 wings (BAR frame)
# 1929 (u 27.15-47.75, v 19.55-67.03): raised ground floor 1.2 over a crawl space, floors 5.0 and 8.5, ceiling 11.35
# under the 11.7 roof. Layout from the 2025 Purdue evacuation plans p12-p14 (crops pc_1929 / pc_1929s), fitted to the
# window piers VK(k): G - corridor under the ridge, rooms G026-G044B on the SW side, receiving room behind the SW
# overhead door (plan 'Ramp up' / G044), Project Machine Shop G029/G039 on the NE side, elevator lobby with
# G025A/G025/G027, loading hall, SE stair and G047; F1/F2 - corridor along the NE wall, cross corridor at the elevator,
# small-room band (1028-1044 / 2034-2048) and big labs (1026-1048 / 2024-2046), F2 cross corridor toward Gatewood
# east (v 41.8-43.6, closed doors: level change not modelled). The elevator shaft is shortened to v 19.55-21.75 so it
# clears the first NE window; the plans show it on floor 3 too (penthouse above the 1929 roof not modelled).
# 1942/1948: floors 1.3 and 4.5, ceiling 7.25; double-loaded office corridor u 60.8-62.8, research lab across the
# SE end, NE entrance hall with the glass-block stair light (estimate). Details: interior_layout.md.


def VK(k):
    return 20.95 + 4.503 * k


def WK(k):
    return 20.85 + 3.4754 * k


E42 = [WK(k) for k in range(1, 13)]


def vsplit(v0, v1, edges, kind):
    e = [v0] + [x for x in edges if v0 + 1.0 < x < v1 - 1.0] + [v1]
    return [(x, y, kind) for x, y in zip(e, e[1:])]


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
    """Project Machine Shop (G029/G039): lathes and mills on a grid, a work bench every third place."""
    ni, nj = max(1, int((a1 - a0 - 2.0) / 3.4)), max(1, int((b1 - b0 - 2.0) / 3.2))
    for i in range(ni):
        for j in range(nj):
            ca = a0 + 1.0 + (a1 - a0 - 2.0) * (i + 0.5) / ni
            cb = b0 + 1.0 + (b1 - b0 - 2.0) * (j + 0.5) / nj
            if (i + j) % 3 == 2:
                bench(mb, F, ca - 1.2, cb - 0.45, 2.4, 0.9, z)
            else:
                machine(mb, F, ca - 0.9, cb - 0.6, 1.8, 1.2, z, h=1.7)


def dock_fill(mb, F, a0, b0, a1, b1, z):
    """Receiving room behind the SW overhead door (v 57.4-60.6): dock plate, pallets with crates north of the aisle."""
    F.box(mb, "metal_dark", a0, 57.5, a0 + 1.8, 60.5, z, z + 0.02)
    for cb in (b0 + 0.8, b0 + 2.6):
        for k in range(3):
            ca = a0 + 3.0 + 1.6 * k
            F.box(mb, "wood", ca, cb, ca + 1.2, cb + 1.0, z, z + 0.15)
            F.box(mb, "lab_base", ca + 0.1, cb + 0.1, ca + 1.1, cb + 0.9, z + 0.15, z + 0.65 + 0.3 * (k % 2))


# walls: (u0, v0, u1, v1, doors, holes (s0, s1, height), [door width]); rooms: (u0, v0, u1, v1, kind, window side)
G29_WALLS = [(36.2, 19.55, 36.2, 67.03, (21.0, 31.0, 35.5, 40.0, 44.5, 62.5), ((53.2, 56.0, 2.8), (57.6, 60.4, 3.0)))] + \
    [(27.15, VK(k), 36.2, VK(k), (), ()) for k in (2, 3, 4, 5, 7, 9)] + [
    (38.6, 21.75, 38.6, 25.45, (23.6,), ()), (38.6, 25.45, 38.6, VK(8), (30.0, 50.0), (), 1.8),
    (38.6, 21.75, 47.75, 21.75, (43.15,), ()), (44.6, 19.55, 44.6, 21.75, (), ((20.1, 21.2, 2.15),)),
    (41.7, 21.75, 41.7, 25.45, (), ()), (44.6, 21.75, 44.6, 25.45, (23.6,), ()), (38.6, 25.45, 47.75, 25.45, (), ()),
    (38.6, VK(5), 47.75, VK(5), (), ((39.4, 42.4, 3.2), (43.4, 46.9, 3.2))),
    (38.6, VK(8), 47.75, VK(8), (), ((41.8, 44.8, 3.0),)), (41.375, 60.355, 41.375, 67.03, (), ((65.8, 66.95, 2.3),)),
    (41.375, 60.355, 45.6, 60.355, (), ()), (45.6, VK(8), 45.6, 67.03, (58.5,), ())]
G29_ROOMS = [
    (27.15, 19.55, 36.125, VK(2) - 0.075, "lab", "-a"), (27.15, VK(2) + 0.075, 36.125, VK(3) - 0.075, "lab", "-a"),
    (27.15, VK(3) + 0.075, 36.125, VK(4) - 0.075, "office", "-a"),
    (27.15, VK(4) + 0.075, 36.125, VK(5) - 0.075, "office", "-a"),
    (27.15, VK(5) + 0.075, 36.125, VK(7) - 0.075, "lab", "-a"), (27.15, VK(7) + 0.075, 36.125, VK(9) - 0.075, "dock", "-a"),
    (27.15, VK(9) + 0.075, 36.125, 67.03, "office", "-a"), (38.675, 19.55, 44.525, 21.675, None, ""),
    (38.675, 21.825, 41.625, 25.375, "office", "+b"), (41.775, 21.825, 44.525, 25.375, "office", "+b"),
    (44.675, 21.825, 47.75, 25.375, "office", "+a"), (38.675, 25.525, 47.75, VK(8) - 0.075, "shop", "+a"),
    (36.275, VK(8), 41.3, 67.03, None, ""), (41.45, VK(8) + 0.075, 45.525, 60.28, None, ""),
    (45.675, VK(8) + 0.075, 47.75, 67.03, None, "")]
F1_ROOMS = [
    (27.15, 19.55, 36.125, VK(2) - 0.075, "lab", "-a"), (36.275, 23.975, 41.3, VK(2) - 0.075, "lab", "-a"),
    (41.45, 23.975, 45.525, VK(2) - 0.075, "office", "+a"), (27.15, VK(2) + 0.075, 41.3, VK(4) - 0.075, "lab", "-a"),
    (41.45, VK(2) + 0.075, 45.525, VK(3) - 0.075, None, ""), (41.45, VK(3) + 0.075, 45.525, VK(5) - 0.075, "office", "+a"),
    (27.15, VK(4) + 0.075, 41.3, VK(6) - 0.075, "lab", "-a"), (41.45, VK(5) + 0.075, 45.525, VK(6) - 0.075, None, ""),
    (27.15, VK(6) + 0.075, 41.3, VK(8) - 0.075, "lab", "-a"), (41.45, VK(6) + 0.075, 45.525, VK(7) - 0.075, None, ""),
    (41.45, VK(7) + 0.075, 45.525, 60.28, "office", "+a"), (27.15, VK(8) + 0.075, 41.3, 67.03, "lab", "-a")]
F2_ROOMS = [
    (27.15, 19.55, 36.125, 23.825, "office", "-a"), (27.15, 23.975, 36.125, VK(2) - 0.075, "class", "-a"),
    (36.275, 23.975, 41.3, VK(2) - 0.075, "class", "-a"), (41.45, 23.975, 45.525, VK(2) - 0.075, "office", "+a"),
    (27.15, VK(2) + 0.075, 45.525, 41.65, "complab", "-a"), (27.15, 43.75, 45.525, VK(8) - 0.075, "lab", "-a"),
    (27.15, VK(8) + 0.075, 41.3, 67.03, "lab", "-a"), (41.45, VK(8) + 0.075, 45.525, 60.28, "office", "+a")]
UP_COMMON = [(36.275, 19.55, 44.525, 21.675, None, ""), (36.275, 21.825, 45.525, 23.825, None, "")]


def upper_walls(f2):
    w = [(44.6, 19.55, 44.6, 21.75, (), ()), (44.6, 21.75, 47.75, 21.75, (), ((45.65, 46.75, 2.15),)),
         (36.2, 23.9, 45.6, 23.9, (39.0, 43.5), ()), (41.375, 23.9, 41.375, VK(2), (), ()),
         (27.15, VK(2), 45.6, VK(2), (), ()), (41.375, 60.355, 45.6, 60.355, (), ()),
         (41.375, 60.355, 41.375, 67.03, (66.4,), ())]
    if not f2:   # floor 1: rooms 1026-1048
        return w + [
            (36.2, 19.55, 36.2, VK(2), (20.7,), ()), (41.375, VK(3), 41.375, VK(5), (), ()),
            (41.375, VK(3), 45.6, VK(3), (), ()), (27.15, VK(4), 41.375, VK(4), (), ()),
            (41.375, VK(5), 45.6, VK(5), (), ()), (27.15, VK(6), 45.6, VK(6), (), ()),
            (41.375, VK(7), 45.6, VK(7), (), ()), (41.375, VK(7), 41.375, 60.355, (), ()),
            (27.15, VK(8), 41.375, VK(8), (), ()), (45.6, 23.9, 45.6, 65.73, (31.5, 36.0, 45.0, 50.0, 54.5), ())]
    return w + [   # floor 2: rooms 2024-2048 and the cross corridor toward Gatewood east
        (36.2, 19.55, 36.2, VK(2), (21.0, 26.0), ()), (27.15, 23.9, 36.2, 23.9, (), ()),
        (27.15, 41.725, 45.6, 41.725, (), ()), (27.15, 43.675, 45.6, 43.675, (), ()),
        (27.15, VK(8), 45.6, VK(8), (), ()), (41.375, VK(8), 41.375, 60.355, (), ()),
        (45.6, 23.9, 45.6, 65.73, (31.5, 40.0, 45.0, 55.0, 58.6), ((41.8, 43.6, 2.6),))]


def build_1929_interior(mb):
    F = BAR
    ua, ub = 27.15, 47.75
    outer = rect(ua, 19.55, ub, 67.03)
    holes = [rect(44.675, 19.6, 47.7, 21.675), rect(41.5, 60.43, 45.475, 65.73)]   # elevator shaft, SE stair
    plate(mb, F, outer, [], 1.2, 1.2, "concrete", None, "int_white")
    plate(mb, F, outer, holes, 5.0, 0.35, "vinyl", "ceil_bar")
    plate(mb, F, outer, holes, 8.5, 0.35, "vinyl", "ceil_bar")
    slab(mb, F.pts(outer), [], 11.35, 0.0, None, "ceil_bar")
    for i, (z0, z1) in enumerate(((1.2, 4.65), (5.0, 8.15), (8.5, 11.35))):
        if i == 0:
            spec, rooms = G29_WALLS, G29_ROOMS
            F.box(mb, "terrazzo", 36.275, 19.55, 38.525, VK(8), z0, z0 + 0.008, skip=("bottom",))
            lights(mb, F, 36.5, 19.9, 38.3, VK(8) - 0.3, z1, sa=2.0, sb=3.4)
            F.box(mb, "lab_base", 44.58, 20.1, 44.62, 21.2, z0, z0 + 2.15)   # elevator doors (G: lobby side)
            F.box(mb, "metal_dark", 44.565, 20.64, 44.635, 20.66, z0, z0 + 2.15)
        else:
            spec, rooms = upper_walls(i == 2), (F1_ROOMS if i == 1 else F2_ROOMS) + UP_COMMON
            fl = [(36.275, 19.55, 44.525, 21.825), (36.275, 21.825, 45.6, 23.825), (45.675, 21.825, ub, 67.03)]
            for (a0, b0, a1, b1) in fl + ([(ua, 41.8, 45.6, 43.6)] if i == 2 else []):
                F.box(mb, "terrazzo", a0, b0, a1, b1, z0, z0 + 0.008, skip=("bottom",))
            lights(mb, F, 45.9, 22.0, 47.5, 66.8, z1, sa=2.0, sb=3.4)
            F.box(mb, "lab_base", 45.65, 21.73, 46.75, 21.77, z0, z0 + 2.15)   # elevator doors on the cross corridor
            F.box(mb, "metal_dark", 46.19, 21.715, 46.21, 21.785, z0, z0 + 2.15)
            if i == 2:   # closed doors to the Gatewood east wing at the SW end of the cross corridor
                F.box(mb, "door", ua, 41.95, ua + 0.05, 43.45, z0, z0 + 2.2)
                F.box(mb, "frame", ua, 41.9, ua + 0.07, 43.5, z0 + 2.2, z0 + 2.26)
                lights(mb, F, 27.5, 41.8, 45.3, 43.6, z1, sa=2.4, sb=1.8)
        for (u0, v0, u1, v1, dd, hh, *dw) in spec:
            pwall(mb, F, u0, v0, u1, v1, z0, z1, holes=[(s0, s1, z0, z0 + h) for s0, s1, h in hh], doors=dd,
                  dw=dw[0] if dw else 1.0)
        for (u0, v0, u1, v1, kind, win) in rooms:
            if kind == "shop":
                machine_shop(mb, F, u0, v0, u1, v1, z0)
            elif kind == "dock":
                dock_fill(mb, F, u0, v0, u1, v1, z0)
            elif kind:
                room_fill(mb, F, kind, u0, v0, u1, v1, z0, win, front="-b")
            lights(mb, F, u0 + 0.4, v0 + 0.4, u1 - 0.4, v1 - 0.4, z1)
        lights(mb, F, 41.7, 60.6, 45.3, 66.8, z1, sa=1.9, sb=2.1)   # SE stair
    Fm = Fr(F.p(0.0, 67.03), U2, -V2)   # SE stair frame: b measured from the SE wall inward
    ustair(mb, Fm, 41.5, 0.0, 45.475, 6.6, [1.2, 5.0, 8.5])
    seg_rail(mb, Fm.p(41.5, 1.3), Fm.p(43.43, 1.3), 8.5)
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
    g_out = [(ua, 19.55), (ub, 19.55), (ub, 39.71), (66.2, 39.71), (66.2, 42.89), (ub, 42.89), (ub, 66.98), (ua, 66.98)]
    f1_out = [(ua, 19.55), (ub, 19.55), (ub, 39.71), (65.0, 39.71), (65.0, 42.89), (ub, 42.89), (ub, 66.98),
              (ua, 66.98)]
    plate(mb, F, g_out, [], 1.3, 1.3, "vinyl", None, "int_white")
    plate(mb, F, f1_out, [rect(57.6, 36.2, 60.5, 41.45)], 4.5, 0.25, "vinyl", "ceil_bar")
    slab(mb, F.pts(rect(ua, 19.55, ub, 66.98)), [], 7.25, 0.0, None, "ceil_bar")
    for i, (z0, z1) in enumerate(((1.3, 4.25), (4.5, 7.25))):
        sw = vsplit(19.55, WK(4), E42, "office") + [(WK(4), WK(6), "stair")] + vsplit(WK(6), v9, E42, "office")
        # r04: NE entrance hall re-centred on the glass-block entrance at v 41.3 (ext_r04, M16 / M17 estimate)
        ne = vsplit(19.55, 39.71, [e for e in E42 if e < 37.0], "office") + \
            [(39.71, 42.89, "hall" if i == 0 else "balcony")] + vsplit(42.89, v9, E42, "office")
        F.box(mb, "terrazzo", cw[0] + 0.075, 19.55, cw[1] - 0.075, v9 - 0.075, z0, z0 + 0.008, skip=("bottom",))
        lights(mb, F, cw[0] + 0.3, 19.9, cw[1] - 0.3, v9 - 0.3, z1, sa=1.6, sb=3.4)
        wing_side(mb, z0, z1, sw, ua, cw[0] - 0.075, cw[0], "-a", doors=[35.4])
        if i == 0:
            wing_side(mb, z0, z1, ne, cw[1] + 0.075, ub, cw[1], "+a", holes=[(40.25, 42.35, z0, z0 + 2.4)])
        else:
            wing_side(mb, z0, z1, ne, cw[1] + 0.075, ub, cw[1], "+a", doors=[41.3])
        wall(mb, F, ua, v9, ub, v9, z0, z1, doors=(61.8,))
        labroom(mb, F, ua, v9 + 0.075, ub, 66.98, z0)   # SE research lab across the end
        lights(mb, F, ua + 0.5, v9 + 0.5, ub - 0.5, 66.6, z1)
        lights(mb, F, 54.9, WK(4) + 0.4, 60.4, WK(6) - 0.4, z1, sa=2.7)   # stair hall
    # straight stair G -> F1 inside the stair hall (rises toward -v), rails round the F1 opening
    flight(mb, F, 57.6, 36.2, 60.5, 41.45, 1.3, 4.5, axis="b", rev=True)
    seg_rail(mb, F.p(57.6, 36.2), F.p(57.6, 41.45), 4.5)
    seg_rail(mb, F.p(57.6, 41.45), F.p(60.5, 41.45), 4.5)
    # NE entrance: vestibule at the door sill (r04: 0.6, four outside steps), short flight up to the raised ground
    # floor, double-height hall
    F.box(mb, "int_white", 67.9, 39.71, ub, 42.89, 0.0, 0.6, fm={"top": "terrazzo"})
    F.box(mb, "int_white", 66.2, 39.71, 67.9, 42.89, 0.0, 0.6)
    flight(mb, F, 66.2, 39.71, 67.9, 42.89, 0.6, 1.3, axis="a", rev=True)
    seg_rail(mb, F.p(65.0, 39.71), F.p(65.0, 42.89), 4.5)
    lights(mb, F, 65.3, 40.06, 68.8, 42.54, 7.25, sa=1.7, sb=1.6)
