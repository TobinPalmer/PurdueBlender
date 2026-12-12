"""Potter Engineering second pass: partitions with doors, floor finishes and ceiling light panels.

Wall lines are hand-traced from the registered 2016 plans (research/second_pass/buildings/potter_engineering/interior_layout.md).
Door positions are estimates.
r03: the NW core (stair 1S03, elevator 1E01, rooms 146/245-248/346-360, vestibule 1H04) was re-traced on the registered
sheets with a 1 m grid overlay (see int_a S1S03).
r03c: the main corridors (walls y 39.0 / 41.65, east corridor walls x 48.35 / 50.95) and the F1-F3 partitions east of
x 18.3 were re-traced on the registered first/second/third-floor sheets (dark-run centres of the plan wall lines,
checked with model-over-plan overlays), to about +/-0.15-0.3 m. The basement specs (B) are unchanged and not built.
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


# r03c: corridor wall centre lines re-traced on the registered 2016 plans: main corridor south / north walls, east
# corridor west / east walls
CS, CN, CW, CE = 39.0, 41.65, 48.35, 50.95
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
        # r03c: corridor walls and north rooms re-traced (first-floor sheet)
        Y(CS, 18.3, CW, [20.4, 32.9, 45.65], -1), Y(CN, 18.3, CW, [22.15, 24.35, 36.3], 1),
        X(22.85, CN, 51.75), X(25.75, CN, 48.45, [43.9, 46.8], 1), X(29.35, CN, 51.75),
        X(44.5, CN, 45.3, [43.45], 1), X(44.5, 47.85, 51.75, [49.75], 1), Y(47.85, 44.5, CW), Y(45.3, 44.5, CW),
        Y(48.45, 22.85, 29.35, [24.3], -1), Y(45.4, 25.75, 29.35), Y(44.9, 18.3, 22.85, [20.3], 1),
        X(CW, CN, 51.16, [46.6], -1),
        # r03: 146 (door into vestibule 1H04 at y 40.75), chase y 35.3-36.4, room 141 NW part to y 35.3 / 34.2
        X(13.4, 38.45, 42.0, [40.75], -1), Y(36.4, 8.7, 13.4), Y(35.3, 8.7, 13.4), X(13.4, 34.2, 35.3), Y(34.2, 13.4, 15.5),
        X(15.5, 31.95, 38.45), X(18.3, 31.95, CS), Y(31.95, 15.5, 18.3), Y(38.45, 15.5, 18.3, [16.9], -1),
        # r03c: room 141 east wall x 31.4; band x 40.8-48.35 re-traced (y 32.6 splits the plan's 32.1 / 33.05 lines)
        Y(22.5, 8.7, 31.4, [12.0, 16.5], 1), X(31.4, 22.5, CS), Y(22.5, 33.0, 35.6, [33.75], 1),
        X(40.8, 15.8, 32.6), Y(32.6, 40.8, CW), X(42.95, 32.6, CS), Y(36.6, 42.95, CW), Y(28.4, 40.8, CW),
        Y(15.8, 40.8, CW, [44.0], 1),
        X(CW, 12.4, CS, [23.0, 31.7, 34.75], -1), X(CE, 17.25, 47.67, [18.5, 29.5, 35.6, 42.7], 1),
        *[Y(c, CE, 58.3) for c in (47.67, 40.08, 31.6, 17.25)],
        Y(19.75, CE, 54.85, [53.2], 1), Y(22.4, 54.85, 58.3), Y(26.0, 54.85, 58.3), X(54.85, 17.25, 26.0, [20.4, 24.0], 1),
        Y(6.0, 53.5, 58.3),
        X(46.4, 2.15, 12.4, [7.0], -1), Y(12.4, 46.4, CW),
        Y(15.0, 18.3, 31.0, [25.4, 29.0], 1), X(18.3, 15.0, 20.5, [17.5], 1), X(20.0, 16.0, 20.0), X(23.5, 15.0, 22.5), Y(16.0, 20.0, 23.5),
        X(27.25, 15.0, 22.5),
        X(33.0, 14.6, 22.5), X(35.6, 14.6, 22.5), Y(18.9, 33.0, 35.6), X(38.5, 14.6, 18.06),  # r03c: 135A/169/167 cluster
        Y(18.06, 35.6, 38.5, [37.6], 1), Y(14.6, 33.0, 38.5, [34.3], -1),
        Y(-4.3, 8.7, 20.0, mids(8.7, 11.3, 13.5, 16.0, 20.0), -1), X(11.3, -7.5, -4.3), X(13.5, -7.5, -4.3), X(16.0, -7.5, -4.3),
        X(20.0, -7.5, 5.0, [-1.5, 3.0], 1), Y(-4.0, 20.0, 25.4, [22.7], -1), Y(1.0, 20.0, 25.4), Y(5.0, 20.0, 25.4), X(25.4, 2.15, 5.0),
    ],
    "F2": [
        # r03c: corridor walls, north rooms, core block, south band and east offices re-traced (second-floor sheet)
        Y(CS, 21.4, CW, [27.1, 30.15, 33.75, 36.6, 40.9, 46.3], -1), Y(CN, 18.3, CW, [20.25, 29.3, 34.4], 1),
        Y(45.5, 18.3, 23.2, [19.9, 22.35], 1), X(21.5, 45.5, 51.75), X(23.2, CN, 51.75), X(31.8, CN, 51.75),
        X(CW, CN, 51.05, [43.3, 47.6], -1), X(43.25, 46.9, 51.75), Y(46.9, 43.25, CW),
        X(21.4, 26.8, CS, mids(26.8, 32.95, CS), 1), X(CW, 26.8, CS, mids(26.8, 32.95, CS), -1),
        Y(26.8, 21.4, CW, [22.8, 30.1, 36.55, 43.1, 46.2], 1), Y(32.95, 21.4, CW),
        X(28.45, 32.95, CS), X(31.85, 32.95, CS), X(34.95, 32.95, CS), X(38.3, 32.95, CS), X(41.6, 32.95, CS),
        Y(36.2, 28.45, 31.85, [30.15], -1), X(31.8, 26.8, 32.95), X(38.3, 26.8, 32.95), X(44.9, 26.8, 32.95),
        X(21.4, 5.2, 24.2, [10.9, 13.5, 22.9], 1), Y(24.2, 21.4, CW, [30.1, 39.5], -1),
        X(28.6, 12.1, 24.2), Y(14.95, 21.4, 28.6), Y(12.1, 21.4, 37.95), X(31.15, 16.4, 24.2), Y(16.4, 28.6, 31.15),
        Y(18.4, 31.15, 37.95, [33.5], -1), X(37.95, 5.2, 24.2, [21.5], 1), Y(14.7, 37.95, CW),
        X(41.85, 16.4, 19.6), Y(19.6, 37.95, 41.85, [40.9], 1), Y(16.4, 37.95, 41.85), X(41.7, 5.2, 8.4, [7.0], 1),
        Y(8.4, 37.95, 41.7), Y(5.2, 21.4, CW, [34.5, 45.5], 1), X(CW, 5.2, 24.2, [13.6, 16.4], -1),
        X(CE, 2.67, 51.19, [8.1, 17.8, 22.05, 28.7, 33.65, 36.95, 40.3, 43.6, 46.85, 49.85], 1),
        *[Y(c, CE, 58.3) for c in (12.2, 32.0, 35.3, 38.6, 41.95, 45.2, 48.5)],
        X(54.85, 12.2, 32.0, mids(12.2, 17.2, 22.1, 27.0, 32.0), 1), *[Y(c, 54.85, 58.3) for c in (17.2, 22.1, 27.0)],
        Y(18.6, CE, 54.85), Y(25.4, CE, 54.85),
        Y(9.0, CE, 58.3, [52.2], -1), X(53.2, 9.0, 12.2, [10.6], 1), X(54.33, 2.67, 9.0, [4.3, 7.0], 1), Y(5.55, 54.33, 58.3),
        X(18.3, -4.5, 38.45, [0.5, 9.15, 20.15, 30.85], -1),
        X(21.5, -4.5, 2.15, [-2.9, 0.4], 1), Y(-4.5, 18.3, 25.4, [20.0, 23.5], -1), Y(-1.3, 21.5, 25.4), X(21.5, -7.5, -4.5),
        Y(31.95, 8.7, 15.5), Y(27.5, 8.7, 18.3), Y(12.8, 8.7, 18.3), Y(5.5, 8.7, 18.3), X(15.5, 5.5, 12.8, [10.0], -1),
        Y(7.5, 15.5, 18.3, [16.9], -1),
        *NW_UPPER,
        *STAIR_1S03,
    ],
    "F3": [
        # r03c: corridor walls, north rooms, core block, 3H01 corridor, south and east offices re-traced (third-floor sheet)
        Y(CS, 21.4, CW, [27.0, 33.8, 40.1, 46.2], -1), Y(CN, 18.3, CW, [19.9, 29.75, 39.4], 1),
        X(28.4, CN, 51.75), Y(43.7, 28.4, 32.4, [29.3], -1), X(32.4, 43.7, 51.75), X(38.2, CN, 51.75), X(CW, CN, 51.05),
        X(21.4, 26.8, CS, [33.8], 1), Y(26.8, 21.4, CW, mids(21.4, 31.75, 34.8, CW), 1), X(CW, 26.8, CS, [30.5, 37.0], -1),
        X(31.75, 26.8, CS), X(34.8, 26.8, CS), Y(35.95, 31.75, 34.8, [33.3], -1), Y(33.5, 31.75, 34.8), Y(32.0, 31.75, 34.8),
        X(CE, 2.67, 51.19, [6.8, 18.2, 26.5, 29.25, 36.0, 45.8], 1),
        Y(45.17, CE, 58.3, [52.0], -1), Y(41.95, CE, 58.3), Y(35.33, CE, 58.3, [52.0], -1), Y(31.95, CE, 58.3),
        Y(22.0, CE, 58.3), Y(12.2, CE, 58.3),
        X(54.17, 45.17, 51.19, [47.7, 49.2], 1), Y(48.45, 54.17, 58.3), X(54.17, 35.33, 41.95, [37.6, 39.6], 1),
        Y(38.62, 54.17, 58.3), X(53.17, 41.95, 45.17, [43.55], 1), X(53.17, 31.95, 35.33, [33.6], 1),
        Y(18.85, CE, 58.3, [52.05, 53.7], -1), X(53.08, 18.85, 22.0), X(54.33, 12.2, 18.85, [14.6, 16.9], 1),
        Y(15.55, 54.33, 58.3), X(54.75, 2.67, 12.2, [6.7, 8.6], 1), Y(7.45, 54.75, 58.3), Y(5.9, CE, 54.75, [53.6], 1),
        Y(12.0, 21.4, CW, [22.9, 30.1, 36.4, 43.25], 1), Y(9.4, 18.3, CW, [21.6, 28.0, 44.0], -1),
        X(24.45, 2.15, 9.4, [7.2], -1), Y(6.0, 24.45, 44.78, mids(24.45, 28.25, 31.58, 34.92, 38.17, 41.44, 44.78), -1),
        *[X(c, 2.15, 6.0) for c in (28.25, 31.58, 34.92, 38.17, 41.44)], X(44.78, 2.15, 9.4, [7.8], -1),
        X(CW, 2.85, 9.4, [5.0], -1),
        X(18.3, -7.5, 9.4, [-3.35], 1), X(18.3, 9.4, 38.45, [11.5, 15.25, 19.25, 27.0], -1),  # room 370 x 18.3-24.45
        X(21.4, 12.0, 24.2, [18.8], 1), Y(24.2, 21.4, CW, [23.1, 34.0, 39.85], -1),
        X(28.4, 17.95, 24.2, [21.3], 1), Y(17.95, 28.4, 31.7), X(31.7, 12.0, 17.95), X(34.8, 17.1, 24.2),
        Y(17.1, 31.7, 41.4), Y(18.6, 31.7, 34.8),
        X(41.4, 12.0, 18.1), Y(18.1, 41.4, CW, [45.5], -1), X(42.3, 18.1, 24.2), X(CW, 12.0, 24.2, [14.0, 21.0], -1),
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
# r04: rooms with an exposed two-way concrete waffle-slab soffit and suspended strip lights instead of the tile ceiling
# and recessed troffers [E: interior_layout.md, study2016 p. 242 room 337; M: room 337 = F3 central north x 21.4-31.75,
# y 26.8-39.0 between the traced walls]. Rooms 254/256 (pp. 231-233) are not located on the plans -> not applied.
# F2 256 and 254 are identified on the registered second-floor plan (p. 55).
WAFFLE = {
    "F2": [(21.4, 26.8, 31.8, 32.95), (34.95, 26.8, 38.3, 31.2)],
    "F3": [(21.4, 26.8, 31.75, 39.0)],
}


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
    finish = WALL
    if lv == "F1" and ((ax == "y" and c == 22.5 and a < 31.4)
                       or (ax == "x" and c == 31.4)
                       or (ax == "y" and c in (34.2, 35.3) and a < 15.5)):
        finish = "POTR_SP_Interior_SMART_Wall"
    holes_wall(acc, F, 0.0, L, -t / 2, t / 2, z, z + h, holes, finish)
    WALLS.setdefault(lv, []).append((ax, c, a, b))
    for (sa, sb, za, zb) in holes:
        e = t / 2 + 0.012
        fbox(dacc, F, sa - 0.05, sa, -e, e, za, zb + 0.05, DFRAME)
        fbox(dacc, F, sb, sb + 0.05, -e, e, za, zb + 0.05, DFRAME)
        fbox(dacc, F, sa, sb, -e, e, zb, zb + 0.05, DFRAME)
        d0 = t / 2 if sg > 0 else -t / 2 - 0.88
        if lv in ("F1", "F2", "F3") and (c in (CS, CN, CW, CE)):
            # Inset narrow vision lite within the projecting open leaf.
            d_center = d0 + (0.69 if sg > 0 else 0.19)
            lite_bottom, lite_top = za + 1.15, za + 1.94
            lite_a, lite_b = d_center - 0.06, d_center + 0.06
            for da, db, low, high in (
                (d0, d0 + 0.88, za + 0.01, lite_bottom),
                (d0, d0 + 0.88, lite_top, zb - 0.01),
                (d0, lite_a, lite_bottom, lite_top),
                (lite_b, d0 + 0.88, lite_bottom, lite_top),
            ):
                fbox(dacc, F, sb - 0.045, sb, da, db, low, high, DOOR)
            fbox(dacc, F, sb - 0.029, sb - 0.016, lite_a, lite_b, lite_bottom, lite_top,
                 "POTR_SP_Interior_DoorVision")
        else:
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


BASE_RUNS = [("y", CS, 1, TERR), ("y", CN, -1, TERR), ("x", CW, 1, TERR), ("x", CE, -1, TERR), ("y", 22.5, 1, COVE),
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
    for (x0, y0, x1, y1) in ((13.4, 38.45, 18.3, 41.52), (18.3, 39.08, 48.43, 41.57), (48.43, 12.4, 50.87, 47.67),
                             (48.43, 47.67, 52.7, 51.75), (52.7, 47.75, 57.71, 50.7), (46.48, 2.74, 53.5, 6.0),
                             (53.5, 3.18, 57.71, 5.92)):  # r03: vestibule 1H04 now y 38.45-41.5
        quad_up(terr, x0, y0, x1, y1, zt, TERR)
    # r03: 1H01 terrazzo west of the diagonal, room 102 carpet tile east of it
    add_poly(terr, [(46.48, 6.0, zt), (53.5, 6.0, zt), (xd(12.4), 12.4, zt), (46.48, 12.4, zt)], TERR)
    add_poly(terr, [(50.87, 12.4, zt), (xd(12.4), 12.4, zt), (xd(17.17), 17.17, zt), (50.87, 17.17, zt)], TERR)
    add_poly(bucket("POTR_SP_Interior_F1_Room102_Carpet", "M"),
             [(xd(6.08), 6.08, zt), (57.71, 6.08, zt), (57.71, 17.17, zt), (xd(17.17), 17.17, zt)], CARPET)
    carp = bucket("POTR_SP_Interior_F2_F3_Carpet", "Est")
    for z in (Z2, Z3):
        for (x0, y0, x1, y1) in ((51.03, 3.2, 57.6, 50.65),):
            quad_up(carp, x0, y0, x1, y1, z + 0.003, CARPET)
    for (x0, y0, x1, y1) in ((31.88, 41.73, 48.27, 46.82), (31.88, 46.82, 43.17, 51.05)):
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
            if any(w[0] < r[2] and r[0] < w[2] and w[1] < r[3] and r[1] < w[3] for w in WAFFLE.get(lv, [])):
                return False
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
