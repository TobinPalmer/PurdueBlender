"""Hovde Hall second pass: interior (Rossen batch, 2026-12-07).

Layout is an ESTIMATE labelled in research/second_pass/buildings/hovde_hall/interior_layout.md: double-loaded
corridors in the wings, F01 lobby and imperial stair hall in the central block, President's office (F02 centre),
Trustees' Room (F02 NW front), dog-leg secondary stairs at the rear bay-5 stair windows. Slabs sit between the
measured window bands (G 0.02, F01 3.99, F02 7.97, F03 11.60, F03 ceiling 13.75).
"""
import math
import bpy
from build_hovde_hall_sp_lib import MB, box, Plane, lbox, wall, lathe, W, new_mat
from build_hovde_hall_sp_ext_a import Mirror, MC, BW, beam
from build_hovde_hall_sp_place import ext as fp_ext

LV = [(0.02, 0.02, 3.69), (3.99, 0.30, 7.67), (7.97, 0.30, 11.30), (11.60, 0.30, 13.75)]  # (top, th, ceiling)
FRONT = [(-14.96, -3.68, 9.44), (-3.48, -0.16, 8.58), (0.04, 6.0, 8.58), (6.2, 13.08, 8.58)]
REAR = [(-14.96, -3.68, -10.30), (0.44, 6.0, -9.43), (6.2, 13.08, -9.43)]
PART_F = [(-3.58, 9.44), (-0.06, 8.58), (6.10, 8.58)]
PART_R = [(-3.58, -10.30), (0.34, -9.43), (6.10, -9.43)]
SA, SB = (-3.48, -1.72), (-1.52, 0.24)  # secondary stair: flight lanes
TR_DOOR = (4.89, 0.90, 2.75)  # Trustees' Room double door in the SE-equivalent end wall u 13.08: v centre, half width, h


def slab(s, u0, u1, v0, v1, top, th, fmat, cmat):
    box(s, u0, u1, v0, v1, top - th, top, {"Z": fmat, "z": cmat, "*": "plaster"})


def pwall(w, d, axis, c, a0, a1, z0, z1, doors=(), opens=(), leaf=True):
    """0.2 m plastered partition centred on c, with door holes (centre, width) and plain openings (a0, a1, h)."""
    pl = Plane(axis, c + 0.1, 1)
    holes = [(x - wd / 2, x + wd / 2, z0, z0 + 2.2) for (x, wd) in doors]
    holes += [(o[0], o[1], z0, z0 + o[2]) for o in opens]
    wall(w, pl, a0, a1, z0, z1, 0.2, holes, (), "plaster", "plaster", rmat="plaster")
    for (x, wd) in doors:
        h0, h1 = x - wd / 2, x + wd / 2
        for dd in (0.0, -0.2):
            sg = 1 if dd == 0.0 else -1
            for (b0, b1) in ((h0 - 0.08, h0), (h1, h1 + 0.08)):
                lbox(d, pl, b0, b1, min(dd, dd + 0.02 * sg), max(dd, dd + 0.02 * sg), z0, z0 + 2.28, "wood_dark", "")
            lbox(d, pl, h0, h1, min(dd, dd + 0.02 * sg), max(dd, dd + 0.02 * sg), z0 + 2.2, z0 + 2.28, "wood_dark", "")
        if leaf:
            lbox(d, pl, h0, h1, -0.12, -0.08, z0, z0 + 2.19, "wood_mid", "")
            lbox(d, pl, h1 - 0.12, h1 - 0.08, -0.07, -0.04, z0 + 0.95, z0 + 1.05, "brass", "")


def flight(st, b, lane, v0, dirn, z0, n, rise, tread, rail_side=None):
    u0, u1 = lane
    for k in range(n - 1):
        va, vb = sorted((v0 + dirn * k * tread, v0 + dirn * (k + 1) * tread))
        zt = z0 + (k + 1) * rise
        box(st, u0, u1, va, vb, z0 if k == 0 else zt - rise - 0.06, zt, {"Z": "terrazzo", "*": "step"}, "z")
    v1 = v0 + dirn * (n - 1) * tread
    um = (u0 + u1) / 2
    slope = rise / tread
    t = max(0.0, (0.29 - z0) / slope)  # start the soffit where it clears grade (G flight)
    beam(st, (um, v0 + dirn * t, z0 + t * slope), (um, v1, z0 + (n - 1) * rise), u1 - u0, 0.22, "plaster", lift=-0.28)
    if rail_side is not None:
        ur = u1 - 0.05 if rail_side > 0 else u0 + 0.05
        beam(b, (ur, v0, z0 + rise), (ur, v1, z0 + n * rise), 0.06, 0.05, "wood_dark", lift=0.9)
        for k in range(0, n, 2):
            vk = v0 + dirn * (k + 0.5) * tread
            zk = z0 + (k + 1) * rise
            box(b, ur - 0.012, ur + 0.012, vk - 0.012, vk + 0.012, zk, zk + 0.9, "metal", "z")


def sec_stair(s, st, b, lt=None):
    """Dog-leg secondary stair in the rear bay-5 bay (u -3.48..0.24). Half landings 1.64 / 5.98 / 9.79 lie against
    the rear wall: the 1.64 landing serves the SE Staff Entrance (door sill z 1.64, CAD/LiDAR, research answer 8;
    the NW mirror has no door there), the 5.98 and 9.79 landings sit below and above the rear stair window."""
    slab(s, -3.48, 0.24, -9.43, -2.0, 0.02, 0.02, "terrazzo", "plaster")
    for (top, v0) in ((1.64, -6.81), (5.98, -7.93), (9.79, -7.93)):
        slab(s, -3.48, 0.24, -9.43, v0, top, 0.30, "terrazzo", "ceil_plaster")
    for top in (3.99, 7.97):
        slab(s, -3.48, 0.24, -4.57, -2.0, top, 0.30, "terrazzo", "ceil_plaster")
    slab(s, -3.48, 0.24, -4.85, -2.0, 11.60, 0.30, "terrazzo", "ceil_plaster")
    flight(st, b, SA, -4.57, -1, 0.02, 9, 1.62 / 9, 0.28, 1)  # 9 risers of 0.18, 8 treads end at v -6.81
    flight(st, b, SB, -7.93, 1, 1.64, 13, 2.35 / 13, 0.28, -1)
    flight(st, b, SA, -4.57, -1, 3.99, 13, 1.99 / 13, 0.28, 1)
    flight(st, b, SB, -7.93, 1, 5.98, 13, 1.99 / 13, 0.28, -1)
    flight(st, b, SA, -4.57, -1, 7.97, 12, 1.82 / 12, 0.305, 1)
    flight(st, b, SB, -7.93, 1, 9.79, 12, 1.81 / 12, 0.28, -1)
    if lt is not None:  # r02: ceiling panels over each flight start and under the 5.98 / 9.79 landings
        for (v, z, hv) in ((-3.3, 3.69, 0.6), (-8.7, 5.68, 0.3), (-3.3, 7.67, 0.6), (-8.7, 9.49, 0.3),
                           (-3.4, 11.30, 0.6), (-6.0, 13.75, 0.6)):
            light(lt, -1.62, v, z, 0.3, hv)
    # guard along the open well edge at F03
    for (u0, u1, v0, v1, zt) in ((-3.48, -1.52, -4.85, -4.69, 11.60),):
        box(b, u0, u1, v0, v1, zt, zt + 0.95, "plaster", "z")
        box(b, u0 - 0.03, u1 + 0.03, v0 - 0.03, v1 + 0.03, zt + 0.95, zt + 1.01, "wood_dark", "")


def wing(s, w, d, st, b, lt, nw, f=None):
    """SE wing interior (the NW wing is the same code through Mirror; nw=True adds the Trustees' Room).
    r02 (r01 review L3, L4, L5, IM3): corridor end bays, HOVD7 foyer and elevator (SE) and restrooms (int2); the
    HOVD 200 reception (SE F02) and the corridor wainscot (int3). All of these are estimates (see those modules)."""
    from build_hovde_hall_sp_int2 import EB_U, rear_doors, rear_slab, service_walls, service_fittings
    from build_hovde_hall_sp_int3 import RECEP_OPEN, RECEP_LINK, reception, wainscot
    for li, (top, th, ceil) in enumerate(LV):
        trustees = nw and li == 2
        recep = (not nw) and li == 2
        fl = "floor_office"
        cm = "ceiling" if li < 3 else "ceil_plaster"
        cm_below = "plaster" if li == 0 else "ceiling"
        slab(s, -15.26, 13.08, -2.0, 1.2, top, th, "terrazzo", cm_below)
        slab(s, -15.26, -3.38, 1.2, 9.74, top, th, fl, cm_below)
        slab(s, -3.38, 13.08, 1.2, 8.88, top, th, "carpet_red" if trustees else fl, cm_below)
        rear_slab(s, li, nw, top, th, fl, cm_below)
        slab(s, 0.24, 13.08, -9.73, -2.0, top, th, fl, cm_below)
        z0, z1 = top, ceil
        fdoors, fopens = [(-12.2, 1.0), (-2.4, 1.0), (1.1, 1.0), (7.3, 1.0)], []
        if trustees:  # pada 196 (1942): the room is entered by one double door in its end wall, not from the corridor
            fdoors = fdoors[:2]
        if recep:  # HOVD 200: the glazed entry replaces the office door
            fdoors, fopens = fdoors[:3], [RECEP_OPEN]
        rdoors, ropens = rear_doors(li, nw)
        pwall(w, d, "v", 1.1, EB_U, 13.08, z0, z1, fdoors, opens=fopens)
        pwall(w, d, "v", -2.0, EB_U, 13.08, z0, z1, rdoors, opens=ropens)
        service_walls(w, d, li, nw, z0, z1)
        for (c, vin) in PART_F:
            if trustees and c > 5:
                continue
            pwall(w, d, "u", c, 1.2, vin, z0, z1)
        for (c, vin) in PART_R:
            pwall(w, d, "u", c, vin, -2.0, z0, z1)
        eo = [(-1.9, 1.0, 2.6)]
        if trustees:
            eo.append((TR_DOOR[0] - TR_DOOR[1], TR_DOOR[0] + TR_DOOR[1], TR_DOOR[2]))
        if recep:
            eo.append(RECEP_LINK)
        pwall(w, d, "u", 13.18, -9.87, 9.18, z0, z1, opens=eo)
        if f is not None:
            service_fittings(f, s, li, nw, z0)
            wainscot(f, z0, fdoors, fopens, rdoors, ropens)
            if recep:
                reception(f, lt, z0, z1)
        for (a0, a1, vin) in FRONT + REAR:
            if vin > 0 and ((trustees and a0 > -0.1) or (recep and a0 > 6.0)):
                continue
            vlo, vhi = (1.2, vin) if vin > 0 else (vin, -2.0)
            nu = max(1, int(round((a1 - a0) / 3.4)))
            for fr in (0.28, 0.72):  # two rows of recessed panels per office (fr, not f: f is the fittings mesh)
                for k in range(nu):
                    light(lt, a0 + (k + 0.5) * (a1 - a0) / nu, vlo + fr * (vhi - vlo), z1)
        for k in range(9):
            light(lt, -13.5 + k * 3.2, -0.4, z1, 0.3, 1.2)
    sec_stair(s, st, b, lt)


def light(lt, u, v, z, hu=0.6, hv=0.6):
    lt.face([(u - hu, v - hv, z - 0.01), (u + hu, v - hv, z - 0.01), (u + hu, v + hv, z - 0.01),
             (u - hu, v + hv, z - 0.01)], "light", (0, 0, -1))


# ---------------------------------------------------------------- central block

def central(s, w, d, st, b, lt, cof, pan):
    for li, (top, th, ceil) in enumerate(LV):
        below = "plaster" if li == 0 else ("ceil_plaster" if li in (2, 3) else "ceiling")
        if li == 2:
            slab(s, 13.08, 25.88, -2.0, 11.0, top, th, "terrazzo", below)
            slab(s, 15.6, 23.4, 1.2, 10.7, top + 0.005, 0.005, "carpet_blue", below)
            slab(s, 16.9, 22.06, -2.6, -2.0, top, th, "terrazzo", "ceil_plaster")
            for (u0, u1) in ((13.08, 16.9), (22.06, 25.88)):
                slab(s, u0, u1, -5.5, -2.0, top, th, "terrazzo", "ceil_plaster")
        elif li == 1:  # r02: wells of the G-F01 side stairs (u 13.28-15.08 and 23.88-25.68, v -8.81..-2.1)
            for (u0, u1, v0, v1) in ((13.08, 25.88, -2.1, 11.0), (13.08, 25.88, -10.17, -8.81),
                                     (15.08, 23.88, -8.81, -2.1), (13.08, 13.28, -8.81, -2.1),
                                     (25.68, 25.88, -8.81, -2.1)):
                slab(s, u0, u1, v0, v1, top, th, "marble", below)
        else:
            slab(s, 13.08, 25.88, -10.17, 11.0, top, th, "terrazzo", below)
    z = [lv[0] for lv in LV]
    c = [lv[2] for lv in LV]
    # G: rear entrance hall and offices
    pwall(w, d, "v", 1.1, 13.28, 25.68, z[0], c[0], [(16.4, 1.0), (22.56, 1.0)], opens=[(18.48, 20.48, 2.6)])
    # r02 (r01 review L1): the G side rooms become the wells of the two G-F01 stairs, open to the G corridor
    pwall(w, d, "v", -2.0, 13.28, 25.68, z[0], c[0],
          opens=[(13.38, 14.98, 2.6), (18.28, 20.68, 2.6), (23.98, 25.58, 2.6)])
    pwall(w, d, "u", 19.38, 1.2, 10.7, z[0], c[0])
    for x in (15.18, 23.78):
        pwall(w, d, "u", x, -9.87, -2.0, z[0], c[0])
    # F01: lobby and stair hall open to the cross corridor
    pwall(w, d, "v", 1.1, 13.28, 25.68, z[1], c[1], opens=[(15.0, 23.96, 3.2)])
    pwall(w, d, "v", -2.0, 13.28, 25.68, z[1], c[1], opens=[(16.0, 22.96, 3.2)])
    # F02: President's office suite; galleries open onto the stair hall
    pwall(w, d, "v", 1.1, 13.28, 25.68, z[2], c[2], [(14.4, 1.0), (24.56, 1.0)])
    pwall(w, d, "v", -2.0, 13.28, 25.68, z[2], c[2], opens=[(13.4, 25.56, 2.9)])
    for x in (15.5, 23.5):
        pwall(w, d, "u", x, 1.2, 10.7, z[2], c[2], [(2.2, 0.9)])
    # F03 offices
    pwall(w, d, "v", 1.1, 13.28, 25.68, z[3], c[3], [(15.2, 1.0), (19.48, 1.0), (23.76, 1.0)])
    pwall(w, d, "v", -2.0, 13.28, 25.68, z[3], c[3], [(15.2, 1.0), (19.48, 1.0), (23.76, 1.0)])
    for x in (18.08, 20.78):
        pwall(w, d, "u", x, 1.2, 10.7, z[3], c[3])
    # r02: light panels under the imperial landing (bridge doorway, tops of the side stairs) and over the G-F01
    # side-stair wells (soffits of the F02 galleries)
    for (u, v, zl, hu, hv) in ((19.48, -8.6, 6.60, 0.3, 0.3), (14.18, -8.3, 6.60, 0.3, 0.3),
                               (24.78, -8.3, 6.60, 0.3, 0.3), (14.18, -3.8, 7.67, 0.3, 0.6),
                               (24.78, -3.8, 7.67, 0.3, 0.6)):
        light(lt, u, v, zl, hu, hv)
    pwall(w, d, "u", 19.38, -9.87, -2.0, z[3], c[3])
    imperial_stair(st, b)
    # r02 (r01 review L1): G-F01 stairs under the stair hall, one along each side wall (the BEP basement main stair
    # leads to G; position, width and run are estimates): 24 risers of 0.165 m rising toward the rear, arriving on F01
    # under the imperial landing (headroom 2.61 m); plaster guards with a walnut cap round the F01 wells
    for (lane, rs) in (((13.38, 14.98), 1), ((23.98, 25.58), -1)):
        flight(st, b, lane, -2.6, -1, 0.02, 24, 3.97 / 24, 0.27, rs)
    for (u0, u1) in ((15.08, 15.24), (23.72, 23.88)):
        box(b, u0, u1, -8.81, -2.1, 3.99, 4.94, "plaster", "z")
        box(b, u0 - 0.03, u1 + 0.03, -8.81, -2.1, 4.94, 5.00, "wood_dark", "")
    # r02 (r01 review L2): Elliott Hall bridge doorway in the F01 rear wall under the landing (ext_a ZBD: 1.39 x
    # 2.48 m, an estimate); limestone architrave on the hall side. The way to the cross-axis runs under the landing
    # and along both sides of the central flight.
    pb = Plane("v", -9.87, 1)
    for (a0, a1) in ((18.625, 18.785), (20.175, 20.335)):
        lbox(pan, pb, a0, a1, 0.0, 0.04, 3.99, 6.59, "lime_s", "b")
    lbox(pan, pb, 18.785, 20.175, 0.0, 0.04, 6.47, 6.59, "lime_s", "b")
    lobby(cof, pan, lt)
    # stair hall: limestone dado on the F01 side walls and a plaster cornice under the 11.30 ceiling (estimate)
    for x, sg in ((13.28, 1), (25.68, -1)):  # r02: the dado stops at the G-stair wells (v -8.81)
        box(pan, min(x, x + 0.03 * sg), max(x, x + 0.03 * sg), -9.87, -8.81, 3.99, 5.10, "lime_s", "")
        box(pan, min(x, x + 0.05 * sg), max(x, x + 0.05 * sg), -9.87, -8.81, 5.10, 5.16, "lime_s", "")
        box(pan, min(x, x + 0.14 * sg), max(x, x + 0.14 * sg), -9.87, -2.1, 11.10, 11.30, "ceil_plaster", "Z")
    for (v0, v1) in ((-9.87, -9.73), (-2.24, -2.1)):
        box(pan, 13.42, 25.54, v0, v1, 11.10, 11.30, "ceil_plaster", "Z")
    for (u, v, zc) in ((15.0, 5.95, c[0]), (24.0, 5.95, c[0]), (16.6, -6.0, c[0]), (22.4, -6.0, c[0]),
                       (14.34, 5.95, c[2]), (24.62, 5.95, c[2]),
                       (15.7, 5.95, c[3]), (19.4, 5.95, c[3]), (23.2, 5.95, c[3]), (16.4, -6.0, c[3]),
                       (22.6, -6.0, c[3]), (19.48, -0.4, c[2])):
        for dv in ((-2.4, 2.4) if v > 0 else (-1.9, 1.9) if v < -1 else (0.0,)):
            light(lt, u, v + dv, zc)
    for (u, v) in ((16.2, -6.0), (22.8, -6.0)):
        light(lt, u, v, 11.30, 1.0, 1.0)
    # stair-hall pendant lantern on the hall axis (estimate; HOVD2_Lamp_StairHall hangs below it)
    box(b, 19.47, 19.49, -5.96, -5.94, 10.65, 11.30, "brass", "zZ")
    lathe(lt, 19.48, -5.95, [(0.03, 10.10), (0.24, 10.20), (0.28, 10.38), (0.24, 10.56), (0.05, 10.65)], 16, "light",
          True, True, True)


def imperial_stair(st, b):
    """F01 3.99 -> centre flight (18 x 0.162) -> landing 6.90 at the rear wall -> twin return flights -> F02 galleries."""
    flight(st, b, (17.98, 20.98), -2.2, -1, 3.99, 18, 0.162, 0.30)
    box(st, 13.28, 25.68, -9.87, -7.3, 6.60, 6.906, {"Z": "marble", "z": "ceil_plaster", "*": "step"})
    for lane in ((14.5, 16.9), (22.06, 24.46)):
        flight(st, b, lane, -7.3, 1, 6.906, 7, (7.97 - 6.906) / 7, 0.30)
    for (p0, p1) in (((17.98, -2.2, 3.99), (17.98, -7.3, 6.906)), ((20.98, -2.2, 3.99), (20.98, -7.3, 6.906))):
        beam(b, p0, p1, 0.16, 0.95, "plaster", lift=0.10)
        beam(b, p0, p1, 0.22, 0.06, "wood_dark", lift=1.05)
    for lane in ((14.5, 16.9), (22.06, 24.46)):
        for u in lane:
            beam(b, (u, -7.3, 6.906), (u, -5.5, 7.97), 0.16, 0.95, "plaster", lift=0.05)
            beam(b, (u, -7.3, 6.906), (u, -5.5, 7.97), 0.22, 0.06, "wood_dark", lift=1.0)
    for (u0, u1, v0, v1, zt) in ((13.28, 14.5, -7.3, -7.14, 6.906), (16.9, 17.98, -7.3, -7.14, 6.906),
                                 (20.98, 22.06, -7.3, -7.14, 6.906), (24.46, 25.68, -7.3, -7.14, 6.906),
                                 (16.82, 16.98, -5.5, -2.6, 7.97), (21.98, 22.14, -5.5, -2.6, 7.97),
                                 (16.9, 22.06, -2.76, -2.6, 7.97), (13.28, 14.5, -5.66, -5.5, 7.97),
                                 (24.46, 25.68, -5.66, -5.5, 7.97)):
        box(b, u0, u1, v0, v1, zt, zt + 0.95, "plaster", "z")
        box(b, u0 - 0.03, u1 + 0.03, v0 - 0.03, v1 + 0.03, zt + 0.95, zt + 1.01, "wood_dark", "")


def lobby(cof, pan, lt):
    """F01 lobby (r02): a flat plastered ceiling with a two-step plaster cornice round the walls (bot/27769, 1936
    specification: "acoustical ceilings"; cornice profile estimated). The r01 coffers had no source and are removed."""
    for (d, zb) in ((0.10, 7.43), (0.20, 7.55)):
        for (u0, u1, v0, v1) in ((13.28, 25.68, 1.2, 1.2 + d), (13.28, 25.68, 10.7 - d, 10.7),
                                 (13.28, 13.28 + d, 1.2 + d, 10.7 - d), (25.68 - d, 25.68, 1.2 + d, 10.7 - d)):
            box(cof, u0, u1, v0, v1, zb, 7.67, "ceil_plaster", "Z")
    for x, sg in ((13.28, 1), (25.68, -1)):
        box(pan, min(x, x + 0.03 * sg), max(x, x + 0.03 * sg), 1.2, 9.5, 3.99, 5.10, "lime_s", "")
        box(pan, min(x, x + 0.05 * sg), max(x, x + 0.05 * sg), 1.2, 9.5, 5.10, 5.16, "lime_s", "")
    for (u0, u1) in ((13.28, 15.0), (23.96, 25.68)):
        box(pan, u0, u1, 1.20, 1.23, 3.99, 5.10, "lime_s", "")
        box(pan, u0, u1, 1.20, 1.25, 5.10, 5.16, "lime_s", "")
    # recessed ceiling panels clear of the chandeliers
    for (u, v) in ((17.20, 3.30), (21.76, 3.30), (17.20, 8.58), (21.76, 8.58)):
        light(lt, u, v, 7.67, 0.4, 0.4)


def _ell(cv, cz, rv, rz, n=20):
    return [(cv + rv * math.cos(2 * math.pi * i / n), cz + rz * math.sin(2 * math.pi * i / n)) for i in range(n)]


# painted half-length sitter, (offset from the canvas m, material, [(dv, dz) from the canvas bottom centre]),
# painted back to front; about 1.15x life size on the 1.32 x 1.72 m canvases
BUST = (
    (0.003, "suit", [(-0.40, 0.0), (0.40, 0.0), (0.38, 0.55), (0.33, 0.85), (0.22, 0.95), (0.08, 0.99),
                     (-0.08, 0.99), (-0.22, 0.95), (-0.33, 0.85), (-0.38, 0.55)]),
    (0.0045, "hair", _ell(0.0, 1.235, 0.10, 0.13)),
    (0.005, "skin", [(-0.055, 0.95), (0.055, 0.95), (0.055, 1.10), (-0.055, 1.10)]),
    (0.006, "shirt", [(-0.085, 0.995), (0.0, 0.70), (0.085, 0.995)]),
    (0.007, "tie", [(-0.022, 0.975), (0.0, 0.76), (0.022, 0.975)]),
    (0.007, "skin", _ell(0.0, 1.20, 0.09, 0.125)),
)
# John Purdue (bot/18840, 1942: his portrait hung in the main lobby; that portrait was not found, so this is a generic
# likeness): grey hair, clean-shaven, white high collar points standing above a black stock
PURDUE = (
    BUST[0],
    (0.0045, "hair", _ell(0.0, 1.215, 0.112, 0.15)),
    (0.005, "skin", [(-0.055, 0.95), (0.055, 0.95), (0.055, 1.10), (-0.055, 1.10)]),
    (0.006, "shirt", [(-0.08, 0.99), (0.0, 0.83), (0.08, 0.99)]),
    (0.0065, "shirt", [(-0.075, 1.0), (-0.03, 1.0), (-0.035, 1.075), (-0.065, 1.10)]),
    (0.0065, "shirt", [(0.03, 1.0), (0.075, 1.0), (0.065, 1.10), (0.035, 1.075)]),
    (0.007, "suit", [(-0.06, 0.95), (0.06, 0.95), (0.055, 1.03), (-0.055, 1.03)]),
    (0.0075, "skin", _ell(0.0, 1.20, 0.09, 0.125)),
)


def portrait_canvases(art):
    """The first-pass lobby portraits are plain gilt slabs: add a dark oil canvas inside a 0.14 m frame on the side
    facing the room (the portraits hang on the lobby side walls, so the room side is toward the axis u 19.48), with
    a generic painted half-length sitter (dark suit, white shirt, tie; subjects not identified)."""
    for k in (1, 2, 3, 4):
        o = bpy.data.objects.get("HOVD_Portrait_%d" % k)
        if o is None or o.type != "MESH":
            continue
        u0, u1, v0, v1, z0, z1 = fp_ext([o])[:6]
        se = (u0 + u1) / 2 < 19.48
        a, b = (u1, u1 + 0.008) if se else (u0 - 0.008, u0)
        box(art, a, b, v0 + 0.14, v1 - 0.14, z0 + 0.14, z1 - 0.14, "canvas", "")
        fu, sg = (b, 1.0) if se else (a, -1.0)
        vc, zb = (v0 + v1) / 2, z0 + 0.14
        swap = {"hair": "hair" if k in (1, 3) else "hair2", "suit": "suit2" if k == 3 else "suit"}
        if k == 1:  # John Purdue: a small dark title plate on the bottom rail of the frame
            box(art, u1, u1 + 0.005, vc - 0.15, vc + 0.15, z0 + 0.035, z0 + 0.105, "bronze", "")
        for off, mat, pts in (PURDUE if k == 1 else BUST):
            uu = fu + sg * off
            art.face([(uu, vc + dv, zb + dz) for (dv, dz) in pts], swap.get(mat, mat), (sg, 0.0, 0.0))


# ---------------------------------------------------------------- signature rooms

def spans(a0, a1, gaps):
    """[a0, a1] minus the (g0, g1, ...) gap intervals."""
    out, cur = [], a0
    for g in sorted(gaps):
        if g[1] <= cur or g[0] >= a1:
            continue
        if g[0] > cur:
            out.append((cur, g[0]))
        cur = max(cur, g[1])
    if cur < a1:
        out.append((cur, a1))
    return out


def panelling(pan, wallsegs, z0, z1, ledge=True, gaps=(), mat="panel"):
    """wallsegs: (axis, face, sign, a0, a1) with sign = direction into the room; gaps: (a0, a1, ztop) door
    openings kept clear below ztop (a panel strip continues above them)."""
    for (axis, f, sg, a0, a1) in wallsegs:
        pl = Plane(axis, f, sg)
        mine = [g for g in gaps if g[1] > a0 and g[0] < a1]
        for (b0, b1) in spans(a0, a1, mine):
            lbox(pan, pl, b0, b1, 0.0, 0.03, z0, z1, mat, "b")
            lbox(pan, pl, b0, b1, 0.0, 0.05, z0, z0 + 0.18, "wood_dark", "b")
        for (g0, g1, zt) in mine:
            if zt < z1:
                lbox(pan, pl, max(g0, a0), min(g1, a1), 0.0, 0.03, zt, z1, mat, "b")
        if ledge:
            lbox(pan, pl, a0, a1, 0.0, 0.09, z1, z1 + 0.06, "wood_dark", "b")


def sitter(art, pl, ac, zb, s, d, variant):
    """Generic painted half-length sitter (BUST scaled by s; subject not identified) on a canvas face at depth d of
    wall frame pl. variant = (hair material, suit material, beard, long hair and no tie)."""
    hair, suit, beard, longhair = variant
    swap = {"hair": hair, "suit": suit}
    for off, mat, pts in BUST:
        if longhair and mat == "tie":
            continue
        if longhair and mat == "hair":
            pts = _ell(0.0, 1.17, 0.15, 0.20)
        art.face([pl.P(ac + dv * s, d + off, zb + dz * s) for (dv, dz) in pts], swap.get(mat, mat), pl.nd(1))
    if beard:
        art.face([pl.P(ac + dv * s, d + 0.0075, zb + dz * s) for (dv, dz) in _ell(0.0, 1.08, 0.095, 0.10)], hair,
                 pl.nd(1))


def framed_portrait(art, pl, ac, zb, cw, ch, fw, variant, d0=0.0, s=None):
    """Gilt frame fw wide round a cw x ch oil canvas (canvas bottom at zb) on wall frame pl, standing off at d0."""
    a0, a1 = ac - cw / 2, ac + cw / 2
    for (b0, b1, z0, z1) in ((a0 - fw, a1 + fw, zb - fw, zb), (a0 - fw, a1 + fw, zb + ch, zb + ch + fw),
                             (a0 - fw, a0, zb, zb + ch), (a1, a1 + fw, zb, zb + ch)):
        lbox(art, pl, b0, b1, d0, d0 + 0.06, z0, z1, "brass", "b")
    lbox(art, pl, a0, a1, d0 + 0.015, d0 + 0.02, zb, zb + ch, "canvas", "blrzZ")
    sitter(art, pl, ac, zb, s or 0.74 * cw, d0 + 0.02, variant)


def tr_door(t, c, h, z0, dh):
    """Trustees' Room double door (pada 196, 1942): two panelled leaves in a wood-lined opening of the end wall
    (13.08-13.28), fluted pilasters, frieze and cornice on the room side, a plain architrave on the anteroom side."""
    pl = Plane("u", 13.08, -1)  # d > 0 into the room
    for (a0, a1) in ((c - h + 0.002, c - h + 0.032), (c + h - 0.032, c + h - 0.002)):
        lbox(t, pl, a0, a1, -0.20, 0.0, z0, z0 + dh, "wood_dark")
    lbox(t, pl, c - h, c + h, -0.20, 0.0, z0 + dh - 0.032, z0 + dh - 0.002, "wood_dark")
    for (a0, a1) in ((c - h + 0.032, c - 0.003), (c + 0.003, c + h - 0.032)):
        lbox(t, pl, a0, a1, -0.13, -0.08, z0 + 0.005, z0 + dh - 0.032, "wood_dark")
        for (p0, p1) in ((0.25, 1.30), (1.50, dh - 0.25)):
            lbox(t, pl, a0 + 0.12, a1 - 0.12, -0.08, -0.065, z0 + p0, z0 + p1, "panel", "b")
        hx = a1 - 0.10 if a1 < c else a0 + 0.04
        lbox(t, pl, hx, hx + 0.06, -0.065, -0.035, z0 + 1.00, z0 + 1.14, "brass", "b")
    for sg in (-1, 1):
        e = c + sg * h
        p0, p1 = sorted((e + sg * 0.04, e + sg * 0.32))
        lbox(t, pl, p0, p1, 0.0, 0.07, z0 + 0.22, z0 + dh - 0.13, "wood_dark", "b")
        lbox(t, pl, p0 - 0.02, p1 + 0.02, 0.0, 0.09, z0, z0 + 0.22, "wood_dark", "b")
        lbox(t, pl, p0 - 0.02, p1 + 0.02, 0.0, 0.10, z0 + dh - 0.13, z0 + dh, "wood_dark", "b")
        for k in range(5):  # flutes read as fillets between grooves
            f0 = p0 + 0.04 + k * 0.045
            lbox(t, pl, f0, f0 + 0.02, 0.07, 0.082, z0 + 0.34, z0 + dh - 0.25, "panel", "b")
        q0, q1 = sorted((e - sg * 0.032, e + sg * 0.04))
        lbox(t, pl, q0, q1, 0.0, 0.03, z0, z0 + dh, "wood_dark", "b")
    f0, f1 = c - h - 0.34, c + h + 0.34
    lbox(t, pl, f0, f1, 0.0, 0.08, z0 + dh, z0 + dh + 0.26, "wood_dark", "b")
    lbox(t, pl, f0 + 0.10, f1 - 0.10, 0.08, 0.095, z0 + dh + 0.06, z0 + dh + 0.20, "panel", "b")
    lbox(t, pl, f0 - 0.06, f1 + 0.06, 0.0, 0.16, z0 + dh + 0.26, z0 + dh + 0.34, "wood_dark", "b")
    lbox(t, pl, f0 - 0.03, f1 + 0.03, 0.0, 0.12, z0 + dh + 0.34, z0 + dh + 0.37, "wood_dark", "b")
    pa = Plane("u", 13.28, 1)
    for sg in (-1, 1):
        q0, q1 = sorted((c + sg * (h - 0.032), c + sg * (h + 0.12)))
        lbox(t, pa, q0, q1, 0.0, 0.025, z0, z0 + dh - 0.032, "wood_dark", "b")
    lbox(t, pa, c - h - 0.12, c + h + 0.12, 0.0, 0.025, z0 + dh - 0.032, z0 + dh + 0.12, "wood_dark", "b")


def trustees(t, pan, rad, art):
    """Trustees' Room, F02 NW front, authored in SE-equivalent coordinates (u' = 38.96 - u) and mirrored. pada 196
    (1942, looking SE from the NW end): one double door centred in the SE end wall between fluted pilasters under a
    corniced overdoor, a small portrait on the panelling beside it, three bowl pendants on the long axis and small
    framed photographs above the panelling ledge (also pada 179, 192)."""
    z0, zp, zc = 7.97, 10.57, 11.30
    c, h, dh = TR_DOOR
    wins = [1.48, 4.56, 7.64, 10.72]
    rd = "panel_reed"  # r02 (r01 review T): reeded walnut panelling; reed pitch estimated
    panelling(pan, [("v", 1.2, 1, 0.04, 13.08)], z0, zp, mat=rd)
    panelling(pan, [("u", 0.04, 1, 1.2, 8.58), ("u", 13.08, -1, 1.2, c - h - 0.34),
                    ("u", 13.08, -1, c + h + 0.34, 8.58)], z0, zp, mat=rd)
    tr_door(t, c, h, z0, dh)
    edges = [0.04] + [x for b in wins for x in (b - 0.71, b + 0.71)] + [13.08]
    for i in range(0, len(edges), 2):
        panelling(pan, [("v", 8.58, -1, edges[i], edges[i + 1])], z0, zp, mat=rd)
    for b in wins:
        panelling(pan, [("v", 8.58, -1, b - 0.71, b + 0.71)], z0, 8.40, ledge=False, mat=rd)
        box(rad, b - 0.6, b + 0.6, 8.30, 8.42, 8.05, 8.40, "radiator", "")
    pw = Plane("v", 8.58, -1)
    for a in (3.02, 6.10, 9.18):  # fluted pilasters between the windows (r01 review T); width and capital estimated
        fluted_strip(t, pw, a, z0, zp - 0.22, w=0.44, n=8)
        lbox(t, pw, a - 0.26, a + 0.26, 0.0, 0.075, zp - 0.22, zp - 0.04, "wood_dark", "b")
        lbox(t, pw, a - 0.29, a + 0.29, 0.0, 0.10, zp - 0.04, zp, "wood_dark", "b")
    for a in [0.55 + 0.40 * k for k in range(31)]:  # one continuous dense row along the corridor wall (pada 179)
        box(t, a - 0.16, a + 0.16, 1.20, 1.225, 10.70, 11.10, "brass", "v")
        box(t, a - 0.12, a + 0.12, 1.225, 1.23, 10.74, 11.06, "photo", "v")
    framed_portrait(art, Plane("u", 0.04, 1), 4.89, 8.84, 1.32, 1.37, 0.14, ("hair", "suit", False, False), 0.03,
                    0.85)  # NW end wall (pada 197)
    framed_portrait(art, Plane("u", 13.08, -1), c + 2.49, 9.48, 0.50, 0.64, 0.07, ("hair2", "suit", False, False),
                    0.03)  # beside the door (pada 196)
    pe = Plane("u", 13.08, -1)
    for a in (1.75, 2.40, 3.05, 6.75, 7.40, 8.05):
        lbox(t, pe, a - 0.15, a + 0.15, 0.0, 0.025, 10.70, 11.06, "brass", "b")
        lbox(t, pe, a - 0.11, a + 0.11, 0.025, 0.03, 10.74, 11.02, "photo", "blrzZ")
    pw = Plane("v", 8.58, -1)
    for a in (3.02, 6.10, 9.18):
        for b in (a - 0.17, a + 0.17):
            lbox(t, pw, b - 0.13, b + 0.13, 0.0, 0.025, 10.70, 11.04, "brass", "b")
            lbox(t, pw, b - 0.10, b + 0.10, 0.025, 0.03, 10.73, 11.01, "photo", "blrzZ")
    for a in (2.24, 6.56, 10.88):  # pendants on the long axis (pada 196 shows three): on a stem, a light bowl open
        # at the top (wide rim, cone narrowing to a small bottom lens) lighting the ceiling; sizes estimated
        lathe(t, a, 4.89, [(0.09, zc - 0.035), (0.09, zc)], 16, "brass", True, False, True)
        box(t, a - 0.01, a + 0.01, 4.88, 4.90, 10.30, zc - 0.035, "brass", "zZ")
        lathe(t, a, 4.89, [(0.06, 10.27), (0.10, 10.31), (0.20, 10.39), (0.32, 10.48), (0.40, 10.55),
                           (0.42, 10.58), (0.42, 10.60)], 32, "rail_white", True)
        lathe(t, a, 4.89, [(0.03, 10.53), (0.38, 10.53)], 24, "lamp", False)
        lathe(t, a, 4.89, [(0.055, 10.245), (0.065, 10.27)], 16, "lamp", True, False, True)


# F02 hall portraits of the past presidents (uns_past_presidents_2007: the official oils hang in the second-floor
# hallway outside the executive offices). Positions and sizes estimated; generic sitters, subjects not identified.
PRES_VARIANTS = [("hair2", "suit", True, False), ("hair", "suit", True, False), ("hair", "suit2", True, False),
                 ("hair2", "suit", False, False), ("hair", "suit", False, False), ("hair2", "suit2", False, False),
                 ("hair", "suit", False, False), ("hair2", "suit", False, False), ("hair", "suit2", False, False),
                 ("hair", "suit", False, False), ("hair2", "suit2", False, True), ("hair", "suit", False, False)]


def corridor_portraits(pf, pf_nw):
    pl = Plane("v", 1.0, -1)  # corridor face of the front corridor wall, d > 0 into the corridor
    spots = [(pf, a) for a in (16.0, 18.1, 20.86, 22.96, 7.7, 9.5)]  # r02: SE pair clear of the HOVD 200 glazed entry
    spots += [(pf_nw, a) for a in (1.6, 3.6, 5.6, 7.6, 9.6, 11.6)]
    for (m, a), var in zip(spots, PRES_VARIANTS):
        framed_portrait(m, pl, a, 9.11, 0.76, 0.96, 0.09, var)
        lbox(m, pl, a - 0.10, a + 0.10, 0.0, 0.012, 8.88, 8.95, "brass", "b")


def hovde_plaque(pf):
    """1975 dedication plaque/portrait of Frederick L. Hovde on F01 (campus_db_132; form and position estimated): a
    bronze tablet with a relief medallion and text lines on the lobby face of the SE corridor pier."""
    pl = Plane("v", 1.2, 1)
    a, z0, z1 = 14.14, 5.42, 6.12
    lbox(pf, pl, a - 0.28, a + 0.28, 0.0, 0.02, z0, z1, "bronze", "b")
    for (b0, b1, c0, c1) in ((a - 0.28, a + 0.28, z0, z0 + 0.03), (a - 0.28, a + 0.28, z1 - 0.03, z1),
                             (a - 0.28, a - 0.25, z0 + 0.03, z1 - 0.03), (a + 0.25, a + 0.28, z0 + 0.03, z1 - 0.03)):
        lbox(pf, pl, b0, b1, 0.02, 0.03, c0, c1, "brass", "b")
    pf.face([pl.P(a + dv, 0.032, z) for (dv, z) in _ell(0.0, 5.86, 0.13, 0.16, 24)], "brass", pl.nd(1))
    pf.face([pl.P(a + dv, 0.034, z) for (dv, z) in _ell(0.0, 5.92, 0.045, 0.06, 16)], "bronze", pl.nd(1))
    pf.face([pl.P(a + dv, 0.034, z) for (dv, z) in ((-0.10, 5.73), (0.10, 5.73), (0.08, 5.81), (0.03, 5.85),
                                                     (-0.03, 5.85), (-0.08, 5.81))], "bronze", pl.nd(1))
    for k in range(5):
        zz = 5.50 + 0.045 * k
        w = 0.12 if k == 4 else 0.18
        lbox(pf, pl, a - w, a + w, 0.02, 0.026, zz, zz + 0.016, "brass", "b")


def bookcase(t, u0, u1, v0, v1, z0, h, inward):
    """Open bookcase against a u-wall (front toward +u if inward > 0): back, sides, shelves and book rows."""
    bu = (u0, u0 + 0.02) if inward > 0 else (u1 - 0.02, u1)
    box(t, bu[0], bu[1], v0, v1, z0, z0 + h, "wood_dark", "")
    for (a, b) in ((v0, v0 + 0.03), (v1 - 0.03, v1)):
        box(t, u0, u1, a, b, z0, z0 + h, "wood_dark", "")
    bk = (u0 + 0.04, u1 - 0.03) if inward > 0 else (u0 + 0.03, u1 - 0.04)
    pitch = (h - 0.13) / 5
    mats = ("leather", "carpet_red", "paper", "fabric", "leather", "carpet_blue")
    for k in range(6):
        zz = z0 + 0.10 + k * pitch
        box(t, u0, u1, v0 + 0.03, v1 - 0.03, zz - 0.03, zz, "wood_dark", "")
        vv, i = v0 + 0.05, 0
        while k < 5 and vv < v1 - 0.10:
            wd = 0.028 + 0.009 * ((i * 7 + k * 3) % 4)
            ht = min(pitch - 0.08, 0.21 + 0.03 * ((i * 5 + k) % 4))
            box(t, bk[0], bk[1], vv, vv + wd, zz, zz + ht, mats[(i * 3 + k) % 6], "z")
            vv += wd + 0.003
            i += 1


def fluted_strip(m, pl, a, z0, z1, w=0.40, n=8):
    """Fluted pilaster strip on the walnut panelling (puhistphot 784, 576, 422: the President's office in the
    1960s): a plinth on the skirting, a dark backing board and n reeds running up to the panelling ledge."""
    lbox(m, pl, a - w / 2 - 0.015, a + w / 2 + 0.015, 0.0, 0.07, z0, z0 + 0.18, "wood_dark", "b")
    lbox(m, pl, a - w / 2, a + w / 2, 0.03, 0.042, z0 + 0.18, z1, "wood_dark", "b")
    p = (w - 0.02) / n
    for k in range(n):
        f0 = a - w / 2 + 0.01 + k * p
        lbox(m, pl, f0 + 0.2 * p, f0 + 0.8 * p, 0.042, 0.06, z0 + 0.18, z1, "panel", "b")


# generic flat paint shapes for the office painting, (material, depth, polygon in canvas fractions)
PAINT = [("paint_umber", 0.051, [(0.0, 0.0), (1.0, 0.0), (1.0, 0.14), (0.0, 0.10)]),
         ("paint_slate", 0.052, [(0.0, 0.10), (1.0, 0.14), (1.0, 0.36), (0.80, 0.52), (0.60, 0.60), (0.42, 0.57),
                                  (0.20, 0.44), (0.0, 0.28)]),
         ("paint_sun", 0.052, [(0.22 + 0.07 * math.cos(2 * math.pi * k / 16), 0.76 + 0.11 * math.sin(2 * math.pi * k / 16))
                                for k in range(16)])]
for (_x0, _x1, _y0, _y1, _pt) in ((0.55, 0.585, 0.48, 0.78, True), (0.595, 0.625, 0.47, 0.88, True),
                                  (0.635, 0.675, 0.46, 0.74, False), (0.685, 0.715, 0.44, 0.83, True),
                                  (0.725, 0.765, 0.42, 0.68, False), (0.775, 0.80, 0.40, 0.62, False)):
    PAINT.append(("paint_cream", 0.053, [(_x0, _y0), (_x1, _y0), (_x1, _y1)] + ([((_x0 + _x1) / 2, _y1 + 0.05)] if _pt else [])
                  + [(_x0, _y1)]))


def painting(t, pl, ac, zb, cw=1.60, ch=1.00, fw=0.09, d0=0.03):
    """Large framed modern painting (puhistphot 576 and 422, the President's office in the 1960s: a landscape with
    a cluster of pale towers on a dark hill against an ochre ground, in a wide light frame). Generic flat paint
    shapes; the painting is not identified; size and position estimated."""
    a0 = ac - cw / 2
    for (b0, b1, z0, z1) in ((a0 - fw, a0 + cw + fw, zb - fw, zb), (a0 - fw, a0 + cw + fw, zb + ch, zb + ch + fw),
                             (a0 - fw, a0, zb, zb + ch), (a0 + cw, a0 + cw + fw, zb, zb + ch)):
        lbox(t, pl, b0, b1, d0, d0 + 0.05, z0, z1, "frame_pale", "b")
    lbox(t, pl, a0, a0 + cw, d0 + 0.01, d0 + 0.02, zb, zb + ch, "paint_ochre", "blrzZ")
    for mat, d, poly in PAINT:
        t.face([pl.P(a0 + x * cw, d, zb + y * ch) for (x, y) in poly], mat, pl.nd(1))


def presidents(t, pan, rad):
    z0, zp = 7.97, 10.40
    panelling(pan, [("v", 1.2, 1, 15.6, 23.4)], z0, zp)
    panelling(pan, [("u", 15.6, 1, 1.2, 10.7), ("u", 23.4, -1, 1.2, 10.7)], z0, zp,
              gaps=[(2.2 - 0.53, 2.2 + 0.53, z0 + 2.28)])
    wins = [16.88, 19.48, 22.08]
    edges = [15.6] + [x for b in wins for x in (b - 0.71, b + 0.71)] + [23.4]
    for i in range(0, len(edges), 2):
        panelling(pan, [("v", 10.7, -1, edges[i], edges[i + 1])], z0, zp)
    for b in wins:
        box(rad, b - 0.6, b + 0.6, 10.42, 10.54, 8.05, 8.40, "radiator", "")
    bookcase(t, 15.63, 15.98, 3.0, 5.0, z0, 2.3, 1)
    bookcase(t, 23.02, 23.37, 8.3, 10.3, z0, 2.3, -1)
    lathe(t, 19.48, 5.95, [(0.05, 10.95), (0.45, 11.0), (0.52, 11.12), (0.10, 11.20)], 20, "brass", True, False,
          True)
    box(t, 19.47, 19.49, 5.94, 5.96, 11.20, 11.30, "brass", "z")
    # r02: fluted pilaster strips and the large painting (puhistphot 784, 576, 422); positions estimated, kept
    # clear of the first-pass furniture already placed by build_hovde_hall_sp_place

    def fx(name, default):
        o = bpy.data.objects.get(name)
        return fp_ext([o]) if o is not None and o.type == "MESH" else default
    mu0, mu1 = fx("HOVD_Pres_Fireplace_Mantel", (18.5, 20.5))[:2]
    cr = fx("HOVD_Pres_Interpretive_Records_Credenza", (15.6, 16.1, 7.3, 9.7, z0, z0 + 0.9))
    ib = fx("HOVD_Pres_Interpretive_Bookcase_Carcass", (22.9, 23.4, 4.6, 7.3, z0, z0 + 2.1))
    pc, pw, pu15, pu23 = Plane("v", 1.2, 1), Plane("v", 10.7, -1), Plane("u", 15.6, 1), Plane("u", 23.4, -1)
    strips = [(pc, max(15.9, mu0 - 0.45)), (pc, min(23.1, mu1 + 0.45)), (pw, 18.18), (pw, 20.78)]
    if cr[2] - 5.0 > 0.6:
        strips.append((pu15, (5.0 + cr[2]) / 2))
    if cr[3] < 10.1:
        strips.append((pu15, 10.38))
    if ib[2] - 2.73 > 0.6:
        strips.append((pu23, (2.73 + ib[2]) / 2))
    if 8.3 - ib[3] > 0.5:
        strips.append((pu23, (ib[3] + 8.3) / 2))
    for pl, a in strips:
        fluted_strip(pan, pl, a, z0, zp)
    painting(t, pu15, (cr[2] + cr[3]) / 2, min(cr[5] + 0.28, zp - 0.10 - 0.09 - 1.00))
    return {"strips": [round(a, 2) for _, a in strips], "credenza": [round(x, 2) for x in cr],
            "bookcase": [round(x, 2) for x in ib], "mantel_u": [round(mu0, 2), round(mu1, 2)]}


# ---------------------------------------------------------------- furniture (linked duplicates)

def furniture_meshes(M, coll, parent, build):
    ws = MB("HOVD2_Workstation")
    box(ws, -0.8, 0.8, -0.4, 0.4, 0.72, 0.75, "wood_mid")
    box(ws, 0.35, 0.75, -0.38, 0.38, 0.0, 0.72, "wood_mid", "Z")
    box(ws, -0.75, 0.35, 0.35, 0.38, 0.30, 0.72, "wood_mid", "Z")
    box(ws, -0.25, 0.25, 0.18, 0.22, 0.75, 1.08, "steel")
    box(ws, -0.25, 0.25, -0.95, -0.45, 0.42, 0.50, "fabric")
    box(ws, -0.24, 0.24, -1.00, -0.94, 0.50, 0.95, "fabric")
    box(ws, -0.03, 0.03, -0.73, -0.67, 0.08, 0.42, "steel", "zZ")
    box(ws, -0.30, 0.30, -0.73, -0.67, 0.02, 0.08, "steel")
    box(ws, -0.03, 0.03, -1.0, -0.40, 0.02, 0.08, "steel")
    sto = MB("HOVD2_Storage")
    box(sto, -0.45, 0.45, -0.18, 0.18, 0.0, 2.0, "wood_mid", "V")
    for k in range(4):
        zz = 0.08 + k * 0.48
        box(sto, -0.43, 0.43, -0.16, 0.15, zz, zz + 0.02, "wood_mid", "z")
        box(sto, -0.41, 0.41, -0.14, 0.12, zz + 0.02, zz + 0.32, "paper", "z")
    box(sto, 0.55, 1.0, -0.3, 0.3, 0.0, 1.32, "steel")
    for k in range(4):
        zz = 0.12 + k * 0.30
        box(sto, 0.60, 0.95, 0.30, 0.31, zz, zz + 0.24, "steel", "v")
    ms = MB("HOVD2_Meeting_Set")  # round table and four chairs for the office inner zone
    lathe(ms, 0.0, 0.0, [(0.55, 0.73), (0.55, 0.76)], 24, "wood_mid", False, True, True)
    lathe(ms, 0.0, 0.0, [(0.05, 0.03), (0.05, 0.73)], 12, "steel", True, False, False)
    lathe(ms, 0.0, 0.0, [(0.30, 0.0), (0.30, 0.03)], 16, "steel", False, True, False)
    for (cx, cy) in ((0.8, 0.0), (-0.8, 0.0), (0.0, 0.8), (0.0, -0.8)):
        box(ms, cx - 0.22, cx + 0.22, cy - 0.22, cy + 0.22, 0.44, 0.50, "fabric")
        if cx:
            bu = (cx + 0.18, cx + 0.23) if cx > 0 else (cx - 0.23, cx - 0.18)
            box(ms, bu[0], bu[1], cy - 0.22, cy + 0.22, 0.50, 0.92, "fabric")
        else:
            bv = (cy + 0.18, cy + 0.23) if cy > 0 else (cy - 0.23, cy - 0.18)
            box(ms, cx - 0.22, cx + 0.22, bv[0], bv[1], 0.50, 0.92, "fabric")
        for (lx, ly) in ((cx - 0.19, cy - 0.19), (cx + 0.19, cy - 0.19), (cx - 0.19, cy + 0.19), (cx + 0.19, cy + 0.19)):
            box(ms, lx - 0.015, lx + 0.015, ly - 0.015, ly + 0.015, 0.0, 0.44, "steel", "zZ")
    return build(ws, M, coll, parent), build(sto, M, coll, parent), build(ms, M, coll, parent)


def place_furniture(ws_ob, sto_ob, ms_ob, coll, parent):
    out = []

    def dup(src, u, v, z, th_uv, name):
        ob = bpy.data.objects.new(name, src.data)
        coll.objects.link(ob)
        ob.parent = parent
        ob.location = W(u, v, z)
        ob.rotation_euler = (0.0, 0.0, -th_uv)
        out.append(ob)

    n = 0
    for nw in (False, True):
        mu = (lambda u: MC - u) if nw else (lambda u: u)
        for li, (top, th, ceil) in enumerate(LV):
            for (a0, a1, vin) in FRONT + REAR:
                if nw and li == 2 and vin > 0 and a0 > -0.1:
                    continue
                if (not nw) and li == 2 and vin > 0 and a0 > 6.0:  # r02: HOVD 200 reception (int3)
                    continue
                if vin < 0 and a0 > 0.0 and a1 < 6.5:  # r02: rear-wing bay 4 holds the restrooms (int2)
                    continue
                front = vin > 0
                core = (not nw) and (not front) and a0 < -14.0  # SE REAR[0]: HOVD7 foyer / elevator lobby (int2)
                k = max(1, int((a1 - a0) / 3.4))
                for i in range(k):
                    u = a0 + (i + 0.5) * (a1 - a0) / k
                    if core and li == 0 and abs(u + 9.32) < 0.5:
                        continue
                    v = vin - 1.7 if front else vin + 1.7
                    dup(ws_ob, mu(u), v, top, 0.0 if front else math.pi, "HOVD2_Workstation_%03d" % n)
                    n += 1
                vs = (1.2 + vin) / 2 if front else (-2.0 + vin) / 2
                ua = a0 + 0.20
                th_uv = -math.pi / 2 if not nw else math.pi / 2
                dup(sto_ob, mu(ua), vs, top, th_uv, "HOVD2_Storage_%03d" % n)
                n += 1
                if a1 - a0 > 3.0 and not (core and li == 0):
                    vt = 1.2 + 2.3 if front else -2.0 - 2.3
                    dup(ms_ob, mu(-12.0 if core else (a0 + a1) / 2), vt, top, 0.0, "HOVD2_Meeting_Set_%03d" % n)
                    n += 1
    for (u, v, z, t) in ((15.2, 6.0, 0.02, 0.0), (23.8, 6.0, 0.02, 0.0), (15.7, 7.0, 11.60, 0.0), (19.4, 7.0, 11.60, 0.0),
                         (23.2, 7.0, 11.60, 0.0), (16.4, -7.5, 11.60, math.pi), (22.6, -7.5, 11.60, math.pi),
                         (14.34, 4.4, 7.97, math.pi / 2), (24.62, 8.3, 7.97, -math.pi / 2)):
        dup(ws_ob, u, v, z, t, "HOVD2_Workstation_%03d" % n)
        n += 1
    return out


def build_interior(M, coll, parent, build):
    names = ("slab", "wall", "door", "stair", "bal", "light", "cof", "pan", "tr", "po", "rad", "art", "pf", "fit")
    mb = {k: MB("HOVD2_Int_" + k.capitalize()) for k in names}
    mb["slab"].name, mb["wall"].name = "HOVD2_Floor_Slabs", "HOVD2_Interior_Walls"
    mb["door"].name, mb["stair"].name = "HOVD2_Interior_Doors", "HOVD2_Interior_Stairs"
    mb["bal"].name, mb["light"].name = "HOVD2_Stair_Balustrades", "HOVD2_Ceiling_Light_Panels"
    mb["cof"].name, mb["pan"].name = "HOVD2_Lobby_Cornice", "HOVD2_Wood_Panelling"
    mb["tr"].name, mb["po"].name = "HOVD2_Trustees_Room_Fittings", "HOVD2_Presidents_Office_Fittings"
    mb["rad"].name, mb["art"].name = "HOVD2_Radiators", "HOVD2_Lobby_Portrait_Canvases"
    mb["pf"].name, mb["fit"].name = "HOVD2_Portraits_And_Plaque", "HOVD2_Service_Fittings"
    for k, c, r, mt in (("frame_pale", (0.60, 0.60, 0.56), 0.35, 0.3), ("paint_ochre", (0.50, 0.33, 0.13), 0.6, 0.0),
                        ("paint_slate", (0.09, 0.11, 0.15), 0.6, 0.0), ("paint_sun", (0.80, 0.66, 0.34), 0.6, 0.0),
                        ("paint_cream", (0.78, 0.74, 0.62), 0.6, 0.0), ("paint_umber", (0.26, 0.17, 0.08), 0.6, 0.0),
                        ("cherry", (0.45, 0.16, 0.06), 0.45, 0.0), ("bronze_dark", (0.05, 0.04, 0.03), 0.35, 0.7),
                        ("carpet_beige", (0.46, 0.41, 0.31), 0.9, 0.0)):
        if k not in M:
            M[k] = new_mat("HOVD2_Office_" + k.title().replace("_", ""), c, r, mt)[0]
    for nw in (False, True):
        g = (lambda k: Mirror(mb[k])) if nw else (lambda k: mb[k])
        wing(g("slab"), g("wall"), g("door"), g("stair"), g("bal"), g("light"), nw, g("fit"))
    trustees(Mirror(mb["tr"]), Mirror(mb["pan"]), Mirror(mb["rad"]), Mirror(mb["pf"]))
    corridor_portraits(mb["pf"], Mirror(mb["pf"]))
    hovde_plaque(mb["pf"])
    central(mb["slab"], mb["wall"], mb["door"], mb["stair"], mb["bal"], mb["light"], mb["cof"], mb["pan"])
    presidents(mb["po"], mb["pan"], mb["rad"])
    portrait_canvases(mb["art"])
    # F03 ceiling slab over the whole plan
    for (u0, u1, v0, v1) in ((-15.26, 13.08, -9.73, 8.88), (-15.26, -3.38, -10.60, -9.73), (-15.26, -3.38, 8.88, 9.74),
                             (13.08, 25.88, -10.17, 11.0)):
        for m in ((mb["slab"], Mirror(mb["slab"])) if u0 < 0 else (mb["slab"],)):
            slab(m, u0, u1, v0, v1, 13.95, 0.20, "plaster", "ceil_plaster")
    objs = [build(mb[k], M, coll, parent, merge=k in ("slab", "wall", "door", "cof", "pan")) for k in names]
    ws, sto, ms = furniture_meshes(M, coll, parent, build)
    objs += place_furniture(ws, sto, ms, coll, parent)
    for ob in (ws, sto, ms):  # the templates sat at the AssetRoot origin; the linked duplicates keep the meshes
        bpy.data.objects.remove(ob, do_unlink=True)
    objs += lamps(coll, parent)
    return [o for o in objs if o]


def lamps(coll, parent):
    """Point lamps: under the stair-hall lantern (the double-height hall is too deep for the ceiling panels alone);
    r02: under the imperial landing, in the G-F01 side-stair wells and the secondary-stair wells, and two warm
    lamps in the HOVD 200 reception (the reception photograph is brightly lit). Hidden from camera rays."""
    out = []
    rows = (("HOVD2_Lamp_StairHall", 19.48, -5.95, 9.95, 100.0, 0.2),
            ("HOVD2_Lamp_Landing", 19.48, -8.55, 6.25, 30.0, 0.15),
            ("HOVD2_Lamp_SideStair_SE", 14.18, -3.6, 3.35, 30.0, 0.15),
            ("HOVD2_Lamp_SideStair_NW", 24.78, -3.6, 3.35, 30.0, 0.15),
            ("HOVD2_Lamp_SecStair_SE", -1.62, -6.2, 3.30, 25.0, 0.15),
            ("HOVD2_Lamp_SecStair_NW", 40.58, -6.2, 3.30, 25.0, 0.15),
            ("HOVD2_Lamp_Reception_1", 8.2, 3.4, 10.82, 45.0, 0.4),
            ("HOVD2_Lamp_Reception_2", 9.6, 6.6, 10.82, 45.0, 0.4))
    for (name, u, v, z, watt, rad) in rows:
        ld = bpy.data.lights.new(name, "POINT")
        ld.energy, ld.shadow_soft_size, ld.color = watt, rad, (1.0, 0.93, 0.84)
        ob = bpy.data.objects.new(name, ld)
        coll.objects.link(ob)
        ob.parent = parent
        ob.location = W(u, v, z)
        try:
            ob.visible_camera = False
        except AttributeError:
            pass
        out.append(ob)
    return out
