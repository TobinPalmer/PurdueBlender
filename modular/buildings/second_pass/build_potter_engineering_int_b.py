"""Potter Engineering second pass: partitions with doors, floor finishes and ceiling light panels.

Wall lines are hand-traced from the registered 2016 plans (research/second_pass/buildings/potter_engineering/interior_layout.md),
accurate to about +/-0.5 m. Door positions are estimates (one per room on its corridor wall).
r03: the NW core (stair 1S03, elevator 1E01, rooms 146/245-248/346-360, vestibule 1H04) was re-traced on the registered
sheets with a 1 m grid overlay (see int_a S1S03); the F1/F2 corridor walls (y 40.1/42.6) still sit ~1 m north of the
plans (y ~39.0/41.9) [known residual, not re-traced in r03].
"""
import math

from build_potter_engineering_lib import (Frame, add_poly, box, bucket, fbox, quad_up)
from build_potter_engineering_ext_a import (WALL, ZB, Z1, Z2, Z3, holes_wall)
from build_potter_engineering_int_a import (B060A, CARPET, CEIL_H, CEIL_HOLES, LEVELS, LIGHT, MGREY, TERR, plates)

DOOR = "POTR_SP_Interior_DoorWood"
DFRAME = "POTR_SP_Interior_Metal_DarkFrame"  # r03: dark hollow-metal door frames (interior_layout.md)
COVE = "POTR_SP_Interior_CoveBase_Dark"  # r03: ~4 in dark vinyl cove base (smartlab_potr141 sheet, study2016 lab photos)
FULL_B = Z1 - 0.4 - ZB  # B060A walls run to the underside of the first-floor slab


def X(c, a, b, d=(), s=1, h=None):
    return ("x", c, a, b, list(d), s, h)


def Y(c, a, b, d=(), s=1, h=None):
    return ("y", c, a, b, list(d), s, h)


def mids(*cuts, minw=1.3):
    return [(a + b) / 2 for a, b in zip(cuts, cuts[1:]) if b - a >= minw]


EAST2 = [9.0, 13.5, 18.5, 22.8, 28.6, 32.6, 36.0, 39.8, 43.2, 46.3, 49.5]
STAIR_1S03 = [X(15.5, 31.95, 38.45), Y(31.95, 15.5, 18.3), Y(38.45, 15.5, 18.3, [16.9], -1)]
# r03: F2/F3 NW rooms west of the elevator after the plans: toilet 247/347A (y 31.95-35.3, door at the corridor's
# south end), toilets and 246/245 (346/346A) along a 1.9 m corridor at x 11.5-13.4 that opens to the elevator lobby
NW_UPPER = [Y(35.3, 8.7, 13.4, [12.45], -1), X(11.5, 35.3, 42.0, [37.0, 39.2, 40.8], -1), Y(38.4, 8.7, 11.5),
            Y(40.0, 8.7, 11.5)]

SPECS = {
    "B": [
        Y(40.1, 15.5, 49.5, [17.0, 24.0, 32.0, 39.5, 46.0], -1), Y(42.6, 18.3, 49.5, mids(18.3, 28.0, 38.0, 47.5), 1),
        X(28.0, 42.6, 51.75), X(38.0, 42.6, 51.75), X(47.5, 42.6, 51.75, [45.0], -1),
        X(49.5, 6.0, 40.1, [14.0, 26.0, 37.0], -1),
        X(52.3, 2.67, 51.19, mids(2.67, 12.5, 15.0, 20.0, 25.0, 34.0, 44.5, 51.19), 1),
        *[Y(c, 52.3, 58.3) for c in (44.5, 34.0, 25.0, 20.0, 15.0, 12.5)],
        X(28.0, 22.5, 40.1), X(36.0, 22.5, 40.1), Y(34.3, 28.0, 36.0, [32.0], 1), X(43.0, 22.5, 40.1),
        Y(36.0, 8.7, 28.0, [11.0, 22.0], -1),
        Y(22.5, 8.7, 18.4, [13.0], 1, FULL_B), X(18.4, -7.5, 20.5, [0.0, 12.0], 1, FULL_B),
        Y(22.5, 18.4, 49.5, [26.0, 40.5, 46.0], -1),
        Y(37.5, 0.82, 8.7), Y(30.5, 0.82, 8.7),
        Y(5.5, 18.4, 25.4, [22.0], -1), X(25.4, 2.15, 6.0),
        Y(6.0, 25.4, 49.5, mids(25.4, 27.8, 30.2, 32.6, 35.0, 37.4, 39.8, 42.2, 44.6, 47.0, 49.5), -1),
        *[X(c, 2.67, 6.0) for c in (27.8, 30.2, 32.6, 35.0, 37.4, 39.8, 42.2, 44.6, 47.0)],
        Y(15.0, 18.4, 31.0, [26.0], -1), X(31.0, 15.0, 22.5), X(20.0, 16.0, 21.0), X(23.5, 15.0, 22.5), Y(16.0, 20.0, 23.5),
        Y(17.0, 31.0, 38.0, [34.5], -1), X(38.0, 17.0, 22.5),
    ],
    "F1": [
        Y(40.1, 18.3, 47.8, [20.5, 29.5, 37.25, 45.65], -1), Y(42.6, 18.3, 47.8, mids(18.3, 22.4, 29.0, 43.9, 47.8), 1),
        X(22.4, 42.6, 51.75), X(29.0, 42.6, 51.75), X(43.9, 42.6, 51.75),
        Y(46.5, 18.3, 22.4, [20.3], 1), Y(48.5, 22.4, 29.0, [25.7], 1), Y(47.2, 43.9, 47.8, [45.85], 1),
        # r03: 146 (door into vestibule 1H04 at y 40.75), chase y 35.3-36.4, room 141 NW part to y 35.3 / 34.2
        X(13.4, 38.45, 42.0, [40.75], -1), Y(36.4, 8.7, 13.4), Y(35.3, 8.7, 13.4), X(13.4, 34.2, 35.3), Y(34.2, 13.4, 15.5),
        X(15.5, 31.95, 38.45), X(18.3, 31.95, 40.1), Y(31.95, 15.5, 18.3), Y(38.45, 15.5, 18.3, [16.9], -1),
        Y(22.5, 8.7, 31.0, [12.0, 16.5], 1), X(31.0, 22.5, 40.1), Y(22.5, 31.0, 40.5, [31.75], 1),
        X(40.5, 15.8, 33.0), Y(33.0, 40.5, 47.8), X(43.5, 33.0, 40.1), Y(30.4, 40.5, 47.8), Y(15.8, 40.5, 47.8, [44.0], 1),
        Y(36.5, 43.5, 47.8),
        X(47.8, 12.4, 40.1, [23.0, 31.7, 34.75], -1), X(47.8, 42.6, 51.75, [44.9, 49.5], -1),
        X(50.3, 17.0, 48.3, mids(17.0, 19.0, 22.5, 26.5, 33.8, 41.0, 48.3), 1),
        *[Y(c, 50.3, 58.3) for c in (48.3, 41.0, 33.8, 26.5, 22.5, 19.0, 17.0)], X(54.8, 19.0, 26.5, [22.75], 1),
        Y(6.0, 53.5, 58.3),
        X(46.4, 2.15, 12.4, [7.0], -1), Y(12.4, 46.4, 47.8),
        Y(15.0, 18.3, 31.0, [25.4, 29.0], 1), X(18.3, 15.0, 20.5, [17.5], 1), X(20.0, 16.0, 20.0), X(23.5, 15.0, 22.5), Y(16.0, 20.0, 23.5),
        X(27.25, 15.0, 22.5),
        X(32.5, 15.5, 22.5), X(38.5, 15.5, 22.5), Y(15.5, 32.5, 38.5, [33.5, 35.5, 37.5], 1), X(34.5, 15.5, 22.5), X(36.5, 15.5, 22.5),
        Y(-4.3, 8.7, 20.0, mids(8.7, 11.3, 13.5, 16.0, 20.0), -1), X(11.3, -7.5, -4.3), X(13.5, -7.5, -4.3), X(16.0, -7.5, -4.3),
        X(20.0, -7.5, 5.0, [-1.5, 3.0], 1), Y(-4.0, 20.0, 25.4, [22.7], -1), Y(1.0, 20.0, 25.4), Y(5.0, 20.0, 25.4), X(25.4, 2.15, 5.0),
    ],
    "F2": [
        Y(40.1, 20.8, 49.5, mids(20.8, 26.6, 31.0, 34.5, 37.9, 41.3, 49.5), -1), Y(42.6, 18.3, 48.0, [20.75, 27.35, 33.0, 41.5], 1),
        Y(45.5, 18.3, 23.2, [19.9, 22.35], 1), X(21.5, 45.5, 51.75), X(23.2, 42.6, 51.75), X(31.5, 42.6, 51.75),
        X(48.0, 42.6, 51.75, [49.6], -1), X(43.0, 47.3, 51.75), Y(47.3, 43.0, 48.0),
        X(49.5, 5.1, 24.8, mids(5.1, 12.8, 17.8, 24.8), -1), X(49.5, 27.5, 40.1, mids(27.5, 33.6, 40.1), -1),
        X(52.3, 2.67, 51.19, mids(2.67, *EAST2, 51.19), 1),
        *[Y(c, 52.3, 58.3) for c in EAST2], X(55.2, 9.0, 32.6, mids(9.0, 13.5, 18.5, 22.8, 28.6, 32.6), 1),
        Y(5.1, 20.8, 49.5, [24.0, 29.35, 34.5, 39.7, 45.5], 1),
        X(18.3, -4.5, 38.45, [0.5, 9.15, 20.15, 30.85], -1),
        X(20.8, 5.1, 24.8, mids(5.1, 12.5, 17.2, 24.8), 1), X(20.8, 27.5, 40.1, mids(27.5, 33.6, 40.1), 1),
        X(21.5, -4.5, 2.15, [-2.9, 0.4], 1), Y(-4.5, 18.3, 25.4, [20.0, 23.5], -1), Y(-1.3, 21.5, 25.4), X(21.5, -7.5, -4.5),
        Y(24.8, 20.8, 49.5, mids(20.8, 28.6, 31.5, 37.9, 49.5), -1), Y(27.5, 20.8, 49.5, mids(20.8, 31.5, 37.9, 42.6, 49.5), 1),
        Y(33.6, 20.8, 49.5), X(26.6, 33.6, 40.1), X(31.0, 33.6, 40.1), Y(37.0, 26.6, 31.0, [28.8], -1),
        X(34.5, 33.6, 40.1), X(37.9, 33.6, 40.1), X(41.3, 33.6, 40.1), X(31.5, 27.5, 33.6), X(37.9, 27.5, 33.6), X(42.6, 27.5, 33.6),
        Y(17.2, 20.8, 31.5), X(28.6, 17.2, 24.8), X(31.5, 12.5, 24.8), Y(19.5, 31.5, 37.9, [34.7], -1), X(37.9, 5.1, 24.8),
        Y(17.8, 37.9, 49.5), Y(12.8, 37.9, 49.5), Y(12.5, 20.8, 37.9), Y(15.5, 23.0, 31.5), X(41.5, 5.1, 8.0), Y(8.0, 37.9, 41.5),
        Y(31.95, 8.7, 15.5), Y(27.5, 8.7, 18.3), Y(12.8, 8.7, 18.3), Y(5.5, 8.7, 18.3), X(15.5, 5.5, 12.8, [10.0], -1),
        Y(7.5, 15.5, 18.3, [16.9], -1),
        *NW_UPPER,
        *STAIR_1S03,
    ],
    "F3": [
        Y(40.1, 20.8, 49.5, [23.5, 28.5, 33.0, 38.0, 44.0], -1), Y(42.6, 18.3, 48.0, [21.0, 25.5, 29.75, 35.0, 43.25], 1),
        X(28.0, 42.6, 51.75), X(31.5, 42.6, 51.75), X(38.5, 42.6, 51.75), X(48.0, 42.6, 51.75),
        X(49.5, 12.8, 24.8, mids(12.8, 18.5, 24.8), -1), X(49.5, 27.5, 40.1, [30.5, 37.0], -1), X(49.5, 2.67, 10.3, [5.0], -1),
        X(52.3, 2.67, 51.19, mids(2.67, 8.0, 12.8, 21.5, 33.5, 37.0, 42.6, 47.0, 51.19), 1),
        X(55.5, 2.67, 21.5, mids(2.67, 8.0, 12.8, 16.5, 19.5, 21.5), 1), X(55.5, 33.5, 51.19, mids(33.5, 37.0, 40.0, 42.6, 46.5, 49.0, 51.19), 1),
        Y(49.0, 55.5, 58.3), Y(46.5, 55.5, 58.3), Y(47.0, 52.3, 55.5), Y(42.6, 52.3, 58.3), Y(40.0, 55.5, 58.3), Y(37.0, 52.3, 58.3),
        Y(33.5, 52.3, 58.3), Y(21.5, 52.3, 58.3), Y(19.5, 55.5, 58.3), Y(16.5, 55.5, 58.3), Y(12.8, 52.3, 58.3), Y(8.0, 52.3, 58.3),
        Y(10.3, 18.3, 49.5, [21.8, 31.5, 43.5], -1), Y(12.8, 18.3, 49.5, mids(20.8, 28.6, 34.5, 42.0, 49.5), 1),
        Y(7.0, 25.4, 46.2, mids(25.4, 27.75, 31.05, 34.45, 37.7, 40.9, 44.3, 46.2), -1),
        *[X(c, 2.67, 7.0) for c in (27.75, 31.05, 34.45, 37.7, 40.9, 44.3)], X(46.2, 2.67, 10.3), X(37.5, 7.0, 10.3),
        Y(6.0, 18.3, 25.4, [22.0], -1), X(25.4, 2.15, 10.3), X(18.3, -7.5, 6.0),
        X(28.6, 12.8, 24.8), Y(18.5, 28.6, 49.5), X(34.5, 12.8, 24.8), X(42.0, 12.8, 18.5), X(39.25, 18.5, 24.8),
        Y(24.8, 20.8, 49.5, mids(20.8, 28.6, 34.5, 39.25, 49.5), -1), Y(27.5, 20.8, 49.5, mids(20.8, 31.5, 34.5, 47.5), 1),
        X(31.5, 27.5, 40.1), X(34.5, 27.5, 40.1), Y(36.5, 31.5, 34.5, [33.0], -1), Y(33.0, 31.5, 34.5, [33.0], 1), X(47.5, 27.5, 40.1, [33.8], 1),
        X(20.8, 12.8, 24.8, [18.8], 1), X(20.8, 27.5, 40.1, [33.8], 1), X(18.3, 6.0, 38.45, [11.5, 15.25, 19.25, 27.0], -1),
        Y(21.0, 8.7, 18.3), Y(31.95, 8.7, 15.5), X(12.0, -7.5, 21.0, mids(-7.5, -3.4, -0.2, 3.2, 6.5, 10.0, 13.7, 17.0, 21.0), -1),
        *[Y(c, 8.7, 12.0) for c in (17.0, 13.7, 10.0, 6.5, 3.2, -0.2, -3.4)], Y(17.5, 12.0, 18.3), Y(13.0, 12.0, 18.3),
        *NW_UPPER,
        *STAIR_1S03,
    ],
}

EDGES_H = [(2.15, 25.4, 48.3, 1, "P"), (-7.5, 8.7, 25.4, 1, "B"), (2.67, 52.7, 58.3, 1, "B"),
           (51.75, 18.3, 48.2, -1, "P"), (51.19, 52.7, 58.3, -1, "B"), (42.0, 8.7, 18.3, -1, "B")]
EDGES_V = [(58.3, 2.67, 51.19, -1, "P"), (8.7, -4.62, 19.15, 1, "P"), (8.7, 19.15, 42.0, 1, "B"),
           (8.7, -7.5, -4.62, 1, "B"), (18.3, 42.0, 51.75, 1, "B"), (25.4, -7.5, 2.15, -1, "B")]
WALLS = {}


def clip(ax, c, a, b, lv):
    mid = (a + b) / 2
    for (e, lo, hi, inw, kind) in (EDGES_H if ax == "x" else EDGES_V):
        if not (lo - 0.01 <= c <= hi + 0.01):
            continue
        o = 0.49 if kind == "B" else (0.70 if lv in ("F2", "F3") else 0.59)
        if inw > 0 and mid > e:
            a = max(a, e + o)
        elif inw < 0 and mid < e:
            b = min(b, e - o)
    return a, b


def partition(acc, dacc, spec, z, lv):
    ax, c, a, b, doors, side, h = spec
    if b < a:
        a, b = b, a
    a, b = clip(ax, c, a, b, lv)
    if b - a < 0.2:
        return
    h, t = h or CEIL_H, 0.15
    F, sg = (Frame(c, a, 0, 1), side) if ax == "x" else (Frame(a, c, 1, 0), -side)
    L = b - a
    holes = [(p - a - 0.475, p - a + 0.475, z, z + 2.1) for p in doors if 0.6 < p - a < L - 0.6]
    holes_wall(acc, F, 0.0, L, -t / 2, t / 2, z, z + h, holes, WALL)
    WALLS.setdefault(lv, []).append((ax, c, a, b))
    for (sa, sb, za, zb) in holes:
        e = t / 2 + 0.012
        fbox(dacc, F, sa - 0.05, sa, -e, e, za, zb + 0.05, DFRAME)
        fbox(dacc, F, sb, sb + 0.05, -e, e, za, zb + 0.05, DFRAME)
        fbox(dacc, F, sa, sb, -e, e, zb, zb + 0.05, DFRAME)
        d0 = t / 2 if sg > 0 else -t / 2 - 0.88
        fbox(dacc, F, sb - 0.045, sb, d0, d0 + 0.88, za + 0.01, zb - 0.01, DOOR)
        fbox(dacc, F, sb - 0.11, sb - 0.045, d0 + 0.74 if sg > 0 else d0 + 0.06, d0 + 0.82 if sg > 0 else d0 + 0.14, za + 1.0, za + 1.03, MGREY)


def build_partitions():
    for lv, z in LEVELS.items():
        acc = bucket(f"POTR_SP_Interior_{lv}_Partitions", "M")
        dacc = bucket(f"POTR_SP_Interior_{lv}_Doors", "Est")
        for spec in SPECS[lv]:
            partition(acc, dacc, spec, z, lv)
    # r03: no slanted lobby wall. Room 102 (COE Flex Space / Malott Commons) is open to lobby 1H01; only the floor
    # finish changes along the diagonal (51.5, 17.2)-(53.5, 6.0) [M: 2016 plans pp. 128, 143; interior_layout.md].


def xd(y):
    """x of the 1H01 terrazzo / room 102 carpet boundary at y."""
    return 53.5 - 2.0 * (y - 6.0) / 11.2


BASE_RUNS = [("y", 40.1, 1, TERR), ("y", 42.6, -1, TERR), ("x", 47.8, 1, TERR), ("x", 50.3, -1, TERR), ("y", 22.5, 1, COVE),
             ("y", 38.45, 1, TERR), ("x", 13.4, 1, TERR)]  # r03: + vestibule 1H04 faces (stair north wall, 146 east wall)


def build_wall_base():
    """r03: terrazzo base on the F1 corridor faces, dark cove base in room 141; strips stop at door frames."""
    acc = bucket("POTR_SP_Interior_F1_Wall_Base", "E")
    z0, z1 = Z1 - 0.02, Z1 + 0.1
    for (ax, c, face, mat) in BASE_RUNS:
        for spec in SPECS["F1"]:
            if spec[0] != ax or abs(spec[1] - c) > 1e-6:
                continue
            a, b = clip(ax, c, min(spec[2], spec[3]), max(spec[2], spec[3]), "F1")
            cuts = sorted((p - 0.525, p + 0.525) for p in spec[4] if 0.6 < p - a < b - a - 0.6)
            segs, lo = [], a
            for (u, v) in cuts:
                if u > lo:
                    segs.append((lo, u))
                lo = max(lo, v)
            if b > lo:
                segs.append((lo, b))
            dn, dx = (c + 0.06, c + 0.087) if face > 0 else (c - 0.087, c - 0.06)
            for (u, v) in segs:
                if v - u < 0.05:
                    continue
                if ax == "y":
                    box(acc, u, dn, z0, v, dx, z1, mat)
                else:
                    box(acc, dn, u, z0, dx, v, z1, mat)
    box(acc, 9.185, 22.575, z0, 9.212, 35.225, z1, COVE)  # west brick wall, inner face x 9.2 (room 141, r03: to y 35.3)


def build_finishes():
    terr = bucket("POTR_SP_Interior_F1_Corridor_Lobby_Terrazzo", "E")
    zt = Z1 + 0.003
    for (x0, y0, x1, y1) in ((13.4, 38.45, 18.3, 41.52), (18.3, 40.18, 47.8, 42.52), (47.88, 12.4, 50.22, 48.3),
                             (47.88, 48.3, 52.7, 51.75), (52.7, 48.38, 57.71, 50.7), (46.48, 2.74, 53.5, 6.0),
                             (53.5, 3.18, 57.71, 5.92)):  # r03: vestibule 1H04 now y 38.45-41.5
        quad_up(terr, x0, y0, x1, y1, zt, TERR)
    # r03: 1H01 terrazzo west of the diagonal, room 102 carpet tile east of it
    add_poly(terr, [(46.48, 6.0, zt), (53.5, 6.0, zt), (xd(12.4), 12.4, zt), (46.48, 12.4, zt)], TERR)
    add_poly(terr, [(50.22, 12.4, zt), (xd(12.4), 12.4, zt), (xd(16.92), 16.92, zt), (50.22, 16.92, zt)], TERR)
    add_poly(bucket("POTR_SP_Interior_F1_Room102_Carpet", "M"),
             [(xd(6.08), 6.08, zt), (57.71, 6.08, zt), (57.71, 16.92, zt), (xd(16.92), 16.92, zt)], CARPET)
    carp = bucket("POTR_SP_Interior_F2_F3_Carpet", "Est")
    for z in (Z2, Z3):
        for (x0, y0, x1, y1) in ((52.38, 3.2, 57.6, 50.65),):
            quad_up(carp, x0, y0, x1, y1, z + 0.003, CARPET)
    for (x0, y0, x1, y1) in ((31.58, 42.68, 47.92, 47.22), (31.58, 47.22, 42.92, 51.05)):
        quad_up(carp, x0, y0, x1, y1, Z2 + 0.003, CARPET)
    for (x0, y0, x1, y1) in ((9.4, -6.8, 11.92, 20.92), (12.08, -6.8, 18.22, 12.92)):
        quad_up(carp, x0, y0, x1, y1, Z3 + 0.003, CARPET)


def hits_wall(x0, y0, x1, y1, walls, m=0.12):
    for (ax, c, a, b) in walls:
        if ax == "x":
            if x0 - m < c + 0.075 and x1 + m > c - 0.075 and y0 - m < b and y1 + m > a:
                return True
        else:
            if y0 - m < c + 0.075 and y1 + m > c - 0.075 and x0 - m < b and x1 + m > a:
                return True
    return False


def inside(rects, x0, y0, x1, y1):
    return any(r[0] <= x0 and r[1] <= y0 and x1 <= r[2] and y1 <= r[3] for r in rects)


def build_lights():
    for lv, z in LEVELS.items():
        acc = bucket(f"POTR_SP_Interior_{lv}_LightPanels", "Est")
        zc = z + CEIL_H
        pl = plates(lv, 0.75)
        holes = CEIL_HOLES[lv]
        walls = WALLS.get(lv, [])
        cents = []

        def free(r):
            return inside(pl, *r) and not any(h[0] - 0.3 < r[2] and r[0] < h[2] + 0.3 and h[1] - 0.3 < r[3] and r[1] < h[3] + 0.3
                                              for h in holes)

        def put(r):
            box(acc, r[0], r[1], zc - 0.016, r[2], r[3], zc - 0.004, LIGHT)
            cents.append(((r[0] + r[2]) / 2, (r[1] + r[3]) / 2))

        x = 9.9
        while x < 58.0:
            y = -6.6
            while y < 51.5:
                r = (x - 0.3, y - 0.6, x + 0.3, y + 0.6)
                if free(r) and not hits_wall(*r, walls):
                    put(r)
                y += 2.44
            x += 2.44
        # fill pass on the 0.61 m ceiling module: corridors and narrow rooms the 2.44 m grid misses
        # (either orientation, 0.08 m wall clearance, no other panel centre within 1.9 m)
        x = 9.9
        while x < 58.0:
            y = -6.6
            while y < 51.5:
                if all((x - cx) ** 2 + (y - cy) ** 2 >= 3.61 for cx, cy in cents):
                    for (hx, hy) in ((0.3, 0.6), (0.6, 0.3)):
                        r = (x - hx, y - hy, x + hx, y + hy)
                        if free(r) and not hits_wall(*r, walls, m=0.08):
                            put(r)
                            break
                y += 0.61
            x += 0.61
        if lv == "B":
            for (x0, y0, x1, y1) in ((2.0, 21.0, 7.5, 29.5), (2.0, 31.5, 7.5, 36.5), (2.0, 38.5, 7.5, 44.0)):
                for cx in (x0 + (x1 - x0) * 0.3, x0 + (x1 - x0) * 0.7):
                    for cy in (y0 + (y1 - y0) * 0.3, y0 + (y1 - y0) * 0.7):
                        box(acc, cx - 0.3, cy - 0.6, zc - 0.016, cx + 0.3, cy + 0.6, zc - 0.004, LIGHT)


def build_int_b():
    build_partitions()
    build_finishes()
    build_wall_base()
    build_lights()
