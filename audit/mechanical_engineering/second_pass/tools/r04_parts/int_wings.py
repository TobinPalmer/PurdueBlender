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


# r04 (I35): oak-framed observation windows in the G corridor walls (sill 0.9, head 2.2 above the floor; spans fitted
# between the model's doors and partitions, estimates)
G_OBS_SW = [(31.7, 34.2, 0.9, 2.2), (36.3, 38.7, 0.9, 2.2), (40.8, 43.2, 0.9, 2.2), (45.4, 48.4, 0.9, 2.2),
            (48.8, 51.8, 0.9, 2.2)]
G_OBS_NE = [(32.6, 35.6, 0.9, 2.2), (37.6, 40.6, 0.9, 2.2), (42.2, 45.2, 0.9, 2.2)]
# walls: (u0, v0, u1, v1, doors, holes (s0, s1, height), [door width, [pwall keyword dict]]);
# rooms: (u0, v0, u1, v1, kind, window side)
G29_WALLS = [(36.2, 19.55, 36.2, 67.03, (21.0, 31.0, 35.5, 40.0, 44.5, 62.5), ((53.2, 56.0, 2.8), (57.6, 60.4, 3.0)),
              1.0, dict(wins=G_OBS_SW, dmat="oak_door", fmat="oak", lite=(0.3, 0.55, 1.95)))] + \
    [(27.15, VK(k), 36.2, VK(k), (), ()) for k in (2, 3, 4, 5, 7, 9)] + [
    (38.6, 21.75, 38.6, 25.45, (23.6,), ()),
    (38.6, 25.45, 38.6, VK(8), (30.0, 50.0), (), 1.8, dict(wins=G_OBS_NE, fmat="frame_grey")),
    (38.6, 21.75, 47.75, 21.75, (43.15,), ()), (44.6, 19.55, 44.6, 21.75, (), ((20.1, 21.2, 2.15),)),
    (41.7, 21.75, 41.7, 25.45, (), ()), (44.6, 21.75, 44.6, 25.45, (23.6,), ()), (38.6, 25.45, 47.75, 25.45, (), ()),
    # r04: the shop divider and the VK(8) wall cut the r04 NE windows (43.28-44.83, 56.88-58.43): the divider moves
    # to the 45.7 pier, the VK(8) wall jogs to the 56.05 pier at the corridor
    (38.6, 45.7, 47.75, 45.7, (), ((39.4, 42.4, 3.2), (43.4, 46.9, 3.2))),
    (38.6, VK(8), 45.6, VK(8), (), ((41.8, 44.8, 3.0),)), (45.6, 56.05, 47.75, 56.05, (), ()),
    # r04: the SE stair wall moves from u 41.375 to 41.425 (flush with the stair side) to clear the edge of the SE-end
    # window at u 38.8-41.4
    (41.425, 60.355, 41.425, 67.03, (), ((65.8, 66.95, 2.3),)),
    (41.425, 60.355, 45.6, 60.355, (), ()), (45.6, 56.05, 45.6, 67.03, (58.5,), ())]
G29_ROOMS = [
    (27.15, 19.55, 36.125, VK(2) - 0.075, "lab", "-a"), (27.15, VK(2) + 0.075, 36.125, VK(3) - 0.075, "lab", "-a"),
    (27.15, VK(3) + 0.075, 36.125, VK(4) - 0.075, "office", "-a"),
    (27.15, VK(4) + 0.075, 36.125, VK(5) - 0.075, "office", "-a"),
    (27.15, VK(5) + 0.075, 36.125, VK(7) - 0.075, "lab", "-a"), (27.15, VK(7) + 0.075, 36.125, VK(9) - 0.075, "dock", "-a"),
    (27.15, VK(9) + 0.075, 36.125, 67.03, "office", "-a"), (38.675, 19.55, 44.525, 21.675, None, ""),
    (38.675, 21.825, 41.625, 25.375, "office", "+b"), (41.775, 21.825, 44.525, 25.375, "office", "+b"),
    (44.675, 21.825, 47.75, 25.375, "office", "+a"), (38.675, 25.525, 47.75, VK(8) - 0.075, "shop", "+a"),
    (36.275, VK(8), 41.3, 67.03, None, ""), (41.45, VK(8) + 0.075, 45.525, 60.28, None, ""),
    (45.675, 56.125, 47.75, 67.03, None, "")]
# r04 (I28 / I31): floor 1 labs 1026-1048 run from the SW wall to the u 42.5 line; pods 1034 / 1044 and open alcoves
# lie between that line and the NE corridor (lab doors, storefronts and pods: wing_f1)
F1_ROOMS = [
    (27.15, 19.55, 36.125, VK(2) - 0.075, "lab", "-a"), (36.275, 23.975, 41.3, VK(2) - 0.075, "lab", "-a"),
    (41.45, 23.975, 45.525, VK(2) - 0.075, "office", "+a"), (27.15, VK(2) + 0.075, 42.425, VK(4) - 0.075, "lab", "-a"),
    (27.15, VK(4) + 0.075, 42.425, VK(6) - 0.075, "lab", "-a"), (27.15, VK(6) + 0.075, 42.425, VK(8) - 0.075, "lab", "-a"),
    (27.15, VK(8) + 0.075, 41.3, 67.03, "lab", "-a"), (41.45, VK(8) + 0.075, 42.425, 60.28, None, "")]
F2_ROOMS = [
    (27.15, 19.55, 36.125, 23.825, "office", "-a"), (27.15, 23.975, 36.125, VK(2) - 0.075, "class", "-a"),
    (36.275, 23.975, 41.3, VK(2) - 0.075, "class", "-a"), (41.45, 23.975, 45.525, VK(2) - 0.075, "office", "+a"),
    (27.15, VK(2) + 0.075, 45.525, 41.65, "complab", "-a"), (27.15, 43.75, 45.525, VK(8) - 0.075, "lab", "-a"),
    (27.15, VK(8) + 0.075, 41.3, 67.03, "lab", "-a"), (41.45, VK(8) + 0.075, 45.525, 60.28, "office", "+a")]
UP_COMMON = [(36.275, 19.55, 44.525, 21.675, None, ""), (36.275, 21.825, 45.525, 23.825, None, "")]
# r04 (research REQ 12h; I28, I31, I37): pods 1034 / 1044 - white drywall outside, royal blue inside, a single oak
# door with a lite in the NW end, solid SE end with the TV, two 2-panel storefronts (frosted band) in BOTH long walls
# (spans are photo estimates kept clear of the lab partitions VK(4) / VK(8) behind the SW walls)
PF34 = [(36.45, 38.75), (39.35, 41.7)]
PF44S, PF44N = [(52.0, 54.3), (54.75, 56.8)], [(52.0, 54.3), (54.75, 57.05)]
PODS = [(34.6, 43.3, PF34, PF34, 44.05), (51.0, 59.0, PF44S, PF44N, 44.55)]


def upper_walls(f2):
    w = [(44.6, 19.55, 44.6, 21.75, (), ()), (44.6, 21.75, 47.75, 21.75, (), ((45.65, 46.75, 2.15),)),
         (36.2, 23.9, 45.6, 23.9, (39.0, 43.5), ()), (41.375, 23.9, 41.375, VK(2), (), ()),
         (27.15, VK(2), 45.6, VK(2), (), ()), (41.425, 60.355, 45.6, 60.355, (), ()),
         (41.425, 60.355, 41.425, 67.03, (66.4,), ())]
    if not f2:   # floor 1 (r04, I28 / I31): labs on the u 42.5 line, pods 1034 / 1044 (REQ 12h), open alcoves
        S = dict(dmat="oak_door", fmat="frame_grey", lite=(0.3, 0.55, 1.95))
        return w + [
            (36.2, 19.55, 36.2, VK(2), (20.7,), ()), (45.6, 23.9, 45.6, VK(2), (), ()),
            (45.6, 60.355, 45.6, 65.73, (), ()), (27.15, VK(4), 42.5, VK(4), (), ()),
            (27.15, VK(6), 42.5, VK(6), (), ()), (27.15, VK(8), 42.5, VK(8), (), ()),
            (42.5, VK(2), 42.5, 34.6, (31.0,), (), 1.8, dict(S, fronts=[(32.05, 34.45)], pair=True)),
            (42.5, 34.6, 42.5, 43.3, (), (), 1.0, dict(S, fronts=PF34)),
            (42.5, 43.3, 42.5, VK(6), (44.3,), (), 1.8, dict(S, fronts=[(45.35, 47.85)], pair=True)),
            (42.5, VK(6), 42.5, 51.0, (50.0,), (), 1.8, dict(S, fronts=[(48.1, 48.95)], pair=True)),
            (42.5, 51.0, 42.5, 59.0, (), (), 1.0, dict(S, fronts=PF44S)), (42.5, 59.0, 42.5, 60.355, (59.7,), (), 1.0, S),
            (42.5, 34.6, 45.6, 34.6, (44.05,), (), 1.0, S), (42.5, 43.3, 45.6, 43.3, (), ()),
            (45.6, 34.6, 45.6, 43.3, (), (), 1.0, dict(S, fronts=PF34)),
            (42.5, 51.0, 45.6, 51.0, (44.55,), (), 1.0, S),
            (45.6, 51.0, 45.6, 59.0, (), (), 1.0, dict(S, fronts=PF44N)), (42.5, 59.0, 45.6, 59.0, (), ())]
    return w + [   # floor 2: rooms 2024-2048 and the cross corridor toward Gatewood east
        (36.2, 19.55, 36.2, VK(2), (21.0, 26.0), ()), (27.15, 23.9, 36.2, 23.9, (), ()),
        (27.15, 41.725, 45.6, 41.725, (), ()), (27.15, 43.675, 45.6, 43.675, (), ()),
        (27.15, VK(8), 45.6, VK(8), (), ()), (41.425, VK(8), 41.425, 60.355, (), ()),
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
            F.box(mb, "concrete", 36.275, 19.55, 38.525, VK(8), z0, z0 + 0.008, skip=("bottom",))   # r04: I35
            wing_g(mb, z0, z1)
            F.box(mb, "lab_base", 44.58, 20.1, 44.62, 21.2, z0, z0 + 2.15)   # elevator doors (G: lobby side)
            F.box(mb, "metal_dark", 44.565, 20.64, 44.635, 20.66, z0, z0 + 2.15)
        else:
            spec, rooms = upper_walls(i == 2), (F1_ROOMS if i == 1 else F2_ROOMS) + UP_COMMON
            fl = [(36.275, 19.55, 44.525, 21.825), (36.275, 21.825, 45.6, 23.825)] + \
                ([(45.675, 21.825, ub, 67.03), (ua, 41.8, 45.6, 43.6)] if i == 2 else [])
            for (a0, b0, a1, b1) in fl:
                F.box(mb, "terrazzo", a0, b0, a1, b1, z0, z0 + 0.008, skip=("bottom",))
            if i == 1:
                wing_f1(mb, z0, z1)   # r04: I28 corridor finishes, pods, slate brick window wall
            else:
                lights(mb, F, 45.9, 22.0, 47.5, 66.8, z1, sa=2.0, sb=3.4)
            F.box(mb, "lab_base", 45.65, 21.73, 46.75, 21.77, z0, z0 + 2.15)   # elevator doors on the cross corridor
            F.box(mb, "metal_dark", 46.19, 21.715, 46.21, 21.785, z0, z0 + 2.15)
            if i == 2:   # closed doors to the Gatewood east wing at the SW end of the cross corridor
                F.box(mb, "door", ua, 41.95, ua + 0.05, 43.45, z0, z0 + 2.2)
                F.box(mb, "frame", ua, 41.9, ua + 0.07, 43.5, z0 + 2.2, z0 + 2.26)
                lights(mb, F, 27.5, 41.8, 45.3, 43.6, z1, sa=2.4, sb=1.8)
        for (u0, v0, u1, v1, dd, hh, *ex) in spec:
            pwall(mb, F, u0, v0, u1, v1, z0, z1, holes=[(s0, s1, z0, z0 + h) for s0, s1, h in hh], doors=dd,
                  dw=ex[0] if ex else 1.0, **(ex[1] if len(ex) > 1 else {}))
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


# r04: 1942/1948 cross walls stand on the brick piers of the r04 facades (ext_r04 build_1942; its window centres are
# photo estimates): NE piers between the 2.0 m bays (v 21.8-32.3, 45.3-64.9), the steel door / floor-2 window at 34.8
# and the narrow stair window at 37.5; SW light-court piers on the 3.77 m rhythm (bays from v 19.55 + 1.27).
NE42 = [23.55, 27.05, 30.55, 33.55, 36.475, 47.15]
SW42 = [24.59, 28.36, 32.13, 47.21]
ST42 = (35.9, 43.44)   # SW stair hall between two SW piers (r03: WK(4)-WK(6), which cut r04 windows)


def build_1942_interior(mb):
    F = BAR
    ua, ub = 54.55, 69.07
    cw = (60.8, 62.8)
    v9 = 50.9   # SE research-lab wall on a pier of both faces (NE 50.0-51.6, SW 50.1-51.87); r03: WK(9) = 52.13
    g_out = [(ua, 19.55), (ub, 19.55), (ub, 39.71), (66.2, 39.71), (66.2, 42.89), (ub, 42.89), (ub, 66.98),
             (62.95, 66.98), (62.95, 64.5), (60.45, 64.5), (60.45, 66.98), (ua, 66.98)]   # r04: SE vestibule notch
    f1_out = [(ua, 19.55), (ub, 19.55), (ub, 39.71), (65.0, 39.71), (65.0, 42.89), (ub, 42.89), (ub, 66.98),
              (ua, 66.98)]
    plate(mb, F, g_out, [], 1.3, 1.3, "vinyl", None, "int_white")
    plate(mb, F, f1_out, [rect(57.6, 37.1, 60.5, 42.35)], 4.5, 0.25, "vinyl", "ceil_bar")
    slab(mb, F.pts(rect(ua, 19.55, ub, 66.98)), [], 7.25, 0.0, None, "ceil_bar")
    for i, (z0, z1) in enumerate(((1.3, 4.25), (4.5, 7.25))):
        sw = vsplit(19.55, ST42[0], SW42, "office") + [(ST42[0], ST42[1], "stair")] + \
            vsplit(ST42[1], v9, SW42, "office")
        # r04: NE entrance hall re-centred on the glass-block entrance at v 41.3 (ext_r04, M16 / M17 estimate)
        ne = vsplit(19.55, 39.71, NE42, "office") + [(39.71, 42.89, "hall" if i == 0 else "balcony")] + \
            vsplit(42.89, v9, NE42, "office")
        F.box(mb, "terrazzo", cw[0] + 0.075, 19.55, cw[1] - 0.075, v9 - 0.075, z0, z0 + 0.008, skip=("bottom",))
        lights(mb, F, cw[0] + 0.3, 19.9, cw[1] - 0.3, v9 - 0.3, z1, sa=1.6, sb=3.4)
        wing_side(mb, z0, z1, sw, ua, cw[0] - 0.075, cw[0], "-a", doors=[36.5])
        if i == 0:
            wing_side(mb, z0, z1, ne, cw[1] + 0.075, ub, cw[1], "+a", holes=[(40.25, 42.35, z0, z0 + 2.4)])
        else:
            wing_side(mb, z0, z1, ne, cw[1] + 0.075, ub, cw[1], "+a", doors=[41.3])
        wall(mb, F, ua, v9, ub, v9, z0, z1, doors=(61.8,))
        labroom(mb, F, ua, v9 + 0.075, ub, 66.98, z0)   # SE research lab across the end
        lights(mb, F, ua + 0.5, v9 + 0.5, ub - 0.5, 66.6, z1)
        lights(mb, F, 54.9, ST42[0] + 0.4, 60.4, ST42[1] - 0.4, z1, sa=2.7)   # stair hall
    # straight stair G -> F1 inside the stair hall (rises toward -v), rails round the F1 opening
    flight(mb, F, 57.6, 37.1, 60.5, 42.35, 1.3, 4.5, axis="b", rev=True)
    seg_rail(mb, F.p(57.6, 37.1), F.p(57.6, 42.35), 4.5)
    seg_rail(mb, F.p(57.6, 42.35), F.p(60.5, 42.35), 4.5)
    # NE entrance: vestibule at the door sill (r04: 0.6, four outside steps), short flight up to the raised ground
    # floor, double-height hall
    F.box(mb, "int_white", 67.9, 39.71, ub, 42.89, 0.0, 0.6, fm={"top": "terrazzo"})
    F.box(mb, "int_white", 66.2, 39.71, 67.9, 42.89, 0.0, 0.6)
    flight(mb, F, 66.2, 39.71, 67.9, 42.89, 0.6, 1.3, axis="a", rev=True)
    seg_rail(mb, F.p(65.0, 39.71), F.p(65.0, 42.89), 4.5)
    lights(mb, F, 65.3, 40.06, 68.8, 42.54, 7.25, sa=1.7, sb=1.6)
    # r04: SE vestibule behind the paired glazed doors (sill 0.3, ext_r04): landing and a short flight up to the
    # raised ground floor in the aisle between the lab benches, guard rails along it (estimate, like the NE entrance;
    # replaces the plinth face that showed through the door glass)
    F.box(mb, "int_white", 60.45, 66.3, 62.95, 66.98, 0.0, 0.3, fm={"top": "terrazzo"})
    F.box(mb, "int_white", 60.45, 64.5, 62.95, 66.3, 0.0, 0.3)
    flight(mb, F, 60.45, 64.5, 62.95, 66.3, 0.3, 1.3, axis="b", rev=True)
    seg_rail(mb, F.p(60.45, 64.5), F.p(60.45, 66.98), 1.3)
    seg_rail(mb, F.p(62.95, 64.5), F.p(62.95, 66.98), 1.3)


# ---------------------------------------------------------------- r04 1929 corridor features (I35 G, I28 / I31 F1)
def uph_bench(mb, F, a0, b0, a1, b1, z, mat="bench_blue"):
    """Upholstered bench: dark plinth, cushion 0.30-0.46 m."""
    F.box(mb, "furn_dark", a0 + 0.04, b0 + 0.04, a1 - 0.04, b1 - 0.04, z, z + 0.3)
    F.box(mb, mat, a0, b0, a1, b1, z + 0.3, z + 0.46)


def wall_tv(mb, F, a0, b0, a1, b1, z0, z1, face):
    """Wall TV: black bezel box with an emissive screen on the 'face' side (+a / -a / +b / -b)."""
    F.box(mb, "tv_black", a0, b0, a1, b1, z0, z1)
    d, k = 0.004, 0.04
    if face == "+a":
        F.box(mb, "tv_screen", a1, b0 + k, a1 + d, b1 - k, z0 + k, z1 - k)
    elif face == "-a":
        F.box(mb, "tv_screen", a0 - d, b0 + k, a0, b1 - k, z0 + k, z1 - k)
    elif face == "+b":
        F.box(mb, "tv_screen", a0 + k, b1, a1 - k, b1 + d, z0 + k, z1 - k)
    else:
        F.box(mb, "tv_screen", a0 + k, b0 - d, a1 - k, b0, z0 + k, z1 - k)


def wing_g(mb, z0, z1):
    """r04 1929 ground-floor corridor (I35, looking NW; sizes and positions are photo estimates): sealed concrete
    floor (build_1929_interior), a white rectangular duct and a red sprinkler main exposed under the ceiling, linear
    pendant lights, a yellow safety cabinet, and a TV with a blue bench outside the shop."""
    F = BAR
    b0, b1 = 19.9, VK(8) - 0.3
    F.box(mb, "duct_white", 37.3, b0, 38.2, b1, z1 - 0.55, z1 - 0.15)
    for k in range(int((b1 - b0) / 4.0) + 1):   # duct hangers
        cb = b0 + 0.3 + 4.0 * k
        F.box(mb, "metal_dark", 37.25, cb - 0.02, 38.25, cb + 0.02, z1 - 0.58, z1 - 0.55)
        F.box(mb, "metal_dark", 37.25, cb - 0.01, 37.27, cb + 0.01, z1 - 0.55, z1)
    F.box(mb, "pipe_red", 36.55, b0, 36.67, b1, z1 - 0.32, z1 - 0.2)
    n = int((b1 - b0) / 3.2)
    for k in range(n):
        cb = b0 + (b1 - b0) * (k + 0.5) / n
        F.box(mb, "frame_grey", 36.86, cb - 0.62, 36.98, cb + 0.62, z1 - 0.95, z1 - 0.89)
        F.box(mb, "led_slot", 36.88, cb - 0.6, 36.96, cb + 0.6, z1 - 0.96, z1 - 0.95, skip=("top",))
        for s in (-0.5, 0.5):
            F.box(mb, "metal_dark", 36.915, cb + s - 0.004, 36.925, cb + s + 0.004, z1 - 0.89, z1)
    F.box(mb, "cabinet_yellow", 38.075, 46.55, 38.525, 47.65, z0, z0 + 1.65)
    F.box(mb, "metal_dark", 38.068, 47.09, 38.075, 47.11, z0 + 0.1, z0 + 1.55)   # door seam
    wall_tv(mb, F, 38.47, 47.85, 38.525, 48.95, z0 + 1.5, z0 + 2.15, "-a")
    TEXTS.append(("Int_1929_G_TV_Text", "MANUFACTURING STUDIO", 0.07, (*F.p(38.46, 48.4), z0 + 1.86),
                  math.atan2(-U2.x, U2.y), "letter_white"))
    uph_bench(mb, F, 36.275, 45.6, 36.725, 47.6, z0)


def wing_f1(mb, z0, z1):
    """r04 1929 floor 1 (I28 NE corridor looking SE, I31 pod 1034; sizes and positions are photo estimates fitted to
    the model's grid): light grey resilient floor with two dark inlay bands, white lay-in ceiling with transverse
    LED slots, slate-painted brick on the window wall with ~0.16 m grey riser pipes ~0.25 m inside it on the pilaster
    lines (REQ 12i: no freestanding corridor columns), royal-blue pod 1034
    with a 12-seat table and TV, pod 1044 conference room, a blue bench and TV by the SE stair, a flag sign."""
    F = BAR
    ub = 47.75
    cor = [(45.675, 21.825, ub, 67.03), (42.575, VK(2) + 0.075, 45.675, 34.525), (42.575, 43.375, 45.675, 50.925),
           (42.575, 59.075, 45.675, 60.28)]
    for (a0, b0, a1, b1) in cor:
        F.box(mb, "vinyl_corr", a0, b0, a1, b1, z0, z0 + 0.008, skip=("bottom",))
        F.box(mb, "ceil_corr", a0, b0, a1, b1, z1 - 0.012, z1 - 0.004, skip=("top", "f0", "f1", "f2", "f3"))
    for vb in (45.5, 49.5):
        F.box(mb, "inlay_dark", 42.575, vb - 0.15, ub, vb + 0.15, z0 + 0.008, z0 + 0.011, skip=("bottom",))
    n = int((67.03 - 21.825) / 2.44)
    for k in range(n):
        cb = 21.825 + (67.03 - 21.825) * (k + 0.5) / n
        a_lo = 42.8 if any(b0 + 0.3 < cb < b1 - 0.3 for (_, b0, _, b1) in cor[1:]) else 45.9
        F.box(mb, "led_slot", a_lo, cb - 0.05, ub - 0.2, cb + 0.05, z1 - 0.017, z1 - 0.012, skip=("top",))
    # window wall: painted slate-blue brick between the floor-1 openings (ext_r04 REQ 12c pairs: 1.775 m sashes at
    # vc -/+ 1.0375 about a 0.30 m mullion, and the narrow window)
    wins = [(23.45, 24.15)] + [w for vc in (27.6, 32.8, 38.0, 43.1, 48.3, 53.5, 58.6, 63.8)
                               for w in ((vc - 1.925, vc - 0.15), (vc + 0.15, vc + 1.925))]
    r2 = FAM["1929"]["rows"][2]
    for (sa, sb, za, zb) in rect_fill(21.825, 67.03, z0, z1, [(w0, w1, r2[1], r2[2]) for w0, w1 in wins]):
        F.box(mb, "brick_slate", ub - 0.012, sa, ub, sb, za, zb)
    for vc in (25.0, 30.2, 35.4, 40.55, 45.7, 50.9, 56.05, 61.2):
        cyl(mb, "col_grey", F.p(47.5, vc), 0.08, z0, z1)   # riser pipe (I28, REQ 12i)
    # pod 1034 (I31): blue carpet, white 4.5 x 1.2 m table, 12 yellow chairs, TV on the SE end wall
    F.box(mb, "carpet_blue", 42.575, 34.675, 45.525, 43.225, z0, z0 + 0.01, skip=("bottom",))
    table(mb, F, 43.45, 36.7, 1.2, 4.5, z0, top="int_white")
    for k in range(5):
        cb = 37.15 + 0.9 * k
        chair(mb, F, 43.0, cb, z0, face="+a", mat="chair_yellow")
        chair(mb, F, 45.1, cb, z0, face="-a", mat="chair_yellow")
    chair(mb, F, 44.05, 36.15, z0, face="+b", mat="chair_yellow")
    chair(mb, F, 44.05, 41.75, z0, face="-b", mat="chair_yellow")
    wall_tv(mb, F, 43.35, 43.17, 44.75, 43.225, z0 + 1.1, z0 + 1.9, "-b")
    lights(mb, F, 42.975, 35.075, 45.125, 42.825, z1)
    # pod 1044: conference room (same construction as 1034, REQ 12h): grey chairs, TV on the SE end wall
    F.box(mb, "carpet_blue", 42.575, 51.075, 45.525, 58.925, z0, z0 + 0.01, skip=("bottom",))
    table(mb, F, 43.4, 53.1, 1.2, 3.8, z0, top="desk")
    for k in range(4):
        cb = 53.55 + 0.95 * k
        chair(mb, F, 42.95, cb, z0, face="+a", mat="chair_grey")
        chair(mb, F, 45.05, cb, z0, face="-a", mat="chair_grey")
    wall_tv(mb, F, 43.35, 58.87, 44.75, 58.925, z0 + 1.1, z0 + 1.9, "-b")
    lights(mb, F, 42.975, 51.475, 45.125, 58.525, z1)
    # pods: royal-blue 6 mm facing on the inner faces, cut around the storefronts and the NW door (outside: white)
    for (v0, v1, sw, ne, dn) in PODS:
        for ua, fr in ((42.575, sw), (45.519, ne)):
            for (sa, sb, za, zb) in rect_fill(v0 + 0.075, v1 - 0.075, z0, z1, [(f0, f1, z0, z0 + 2.75) for f0, f1 in fr]):
                F.box(mb, "royal_blue", ua, sa, ua + 0.006, sb, za, zb)
        for (sa, sb, za, zb) in rect_fill(42.581, 45.519, z0, z1, [(dn - 0.5, dn + 0.5, z0, z0 + 2.2)]):
            F.box(mb, "royal_blue", sa, v0 + 0.075, sb, v0 + 0.081, za, zb)
        F.box(mb, "royal_blue", 42.581, v1 - 0.081, 45.519, v1 - 0.075, z0, z1)
    # corridor: bench and TV on the SE stair wall, flag sign at pod 1044
    uph_bench(mb, F, 45.675, 61.6, 46.125, 63.6, z0)
    wall_tv(mb, F, 45.675, 62.0, 45.73, 63.2, z0 + 1.45, z0 + 2.15, "+a")
    F.box(mb, "panel_black", 45.675, 51.18, 45.975, 51.22, z0 + 2.3, z0 + 2.55)
