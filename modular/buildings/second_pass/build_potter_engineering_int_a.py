"""Potter Engineering second pass: interior structure (slabs, ceilings, mezzanine, stairs, elevators)."""
import math

from build_potter_engineering_lib import (Frame, box, bucket, fbox, prism, quad_down, rects_minus, stair_flight)
from build_potter_engineering_ext_a import (WALL, ZB, ZM, Z1, Z2, Z3, ZR, holes_wall)
from build_potter_engineering_ext_b import (CONC, plate_rects, rail_run)

VCT, TERR, CARPET = "POTR_SP_Interior_VCT", "POTR_SP_Interior_Terrazzo", "POTR_SP_Interior_Carpet"
CEIL, STAIR, DECK = "POTR_SP_Interior_AcousticCeiling", "POTR_SP_Interior_StairConcrete", "POTR_SP_Interior_SteelDeck"
ELEV, SHELF, BOOKS = "POTR_SP_Interior_ElevatorSteel", "POTR_SP_Interior_Shelving", "POTR_SP_Interior_Books"
LIGHT, MGREY = "POTR_SP_Interior_LightPanel", "POTR_SP_Interior_Metal_Grey"

LEVELS = {"B": ZB, "F1": Z1, "F2": Z2, "F3": Z3}
# r02: brief 1.5 below-grade ruling (2026-12-07). The basement (ZB) and mezzanine M060 (ZM) are fully below grade and are
# documented in interior_layout.md ("Below grade (not modelled: sp_render ground constraint)"), not modelled.
BELOW_GRADE = False
if not BELOW_GRADE:
    LEVELS = {"F1": Z1, "F2": Z2, "F3": Z3}
CEIL_H = 2.75
# r03: NW core re-traced on the registered 2016 plans (potter_study.pdf 0-based pp. 53-56, sheets
# plan2016_{first,second,third,penthouse}_registered_local.jpg): stair enclosure 1S03/2S03/3S03/4S04 at y ~32.0-38.5
# and elevator 1E01-3E01 at y ~35.3-38.5 on every level [M]; both were ~1.65 m too far north before (y 33.6/36.5 to
# 40.1). x kept (stair 15.5-18.3; the plans give 15.5-18.9).
S1S03 = (15.5, 31.95, 18.3, 38.45)
S1S04 = (20.0, 16.0, 23.5, 21.0)
E1E01 = (13.4, 35.3, 15.5, 38.45)
E1E02 = (18.3, 20.5, 20.0, 22.5)
B060A = (8.7, -7.5, 18.4, 22.5)
MS04 = (16.4, 16.5, 17.4, 19.9)
HOLES = {"B": [], "F1": ([S1S04] if BELOW_GRADE else []) + [E1E02, E1E01], "F2": [S1S03, E1E01], "F3": [S1S03, E1E01]}
CEIL_HOLES = {"B": [S1S04, E1E01, E1E02, B060A], "F1": [S1S03, E1E01], "F2": [S1S03, E1E01], "F3": [S1S03, E1E01]}
# basement-only plates: rooms B047-B049 under the plaza deck, B044 under the dock, areaway B038A
EXTRA_PLATES_B = [(0.82, 19.7, 8.7, 45.0), (13.9, 42.0, 18.3, 46.1), (18.6, 51.75, 21.2, 55.2)]


def plates(lv, inset):
    return plate_rects(inset) + (EXTRA_PLATES_B if lv == "B" else [])


def top_vct(nn):
    return VCT if nn.z > 0.9 else None


def set_back_precast_slab(rect, delta=0.12):
    """Keep exposed slab edges behind the deeper north/east/south cladding."""
    x0, y0, x1, y1 = rect
    if abs(x1 - 57.82) < 0.025:
        x1 -= delta
    if abs(y1 - 51.27) < 0.025:
        y1 -= delta
    if abs(y0 - 2.63) < 0.025 and x0 >= 25.35:
        y0 += delta
    return x0, y0, x1, y1


def build_slabs():
    for lv, z in LEVELS.items():
        acc = bucket(f"POTR_SP_Interior_{lv}_Floor_Slab", "M")
        th = 0.3 if lv == "B" else 0.4
        for r in plates(lv, 0.48):
            if lv in ("F2", "F3"):
                r = set_back_precast_slab(r)
            for (x0, y0, x1, y1) in rects_minus(r, HOLES[lv]):
                box(acc, x0, y0, z - th, x1, y1, z, CONC, top_vct)
    if not BELOW_GRADE:
        return
    # mezzanine M060: steel stack deck inside B060A, with the MS04 opening and guard rails
    acc = bucket("POTR_SP_Interior_Mezzanine_M060_Deck", "E")
    for (x0, y0, x1, y1) in rects_minus((9.2, -7.0, 18.2, 22.3), [MS04]):
        box(acc, x0, y0, ZM - 0.1, x1, y1, ZM, DECK)
    rails = bucket("POTR_SP_Interior_Mezzanine_M060_Rails", "Est")
    x0, y0, x1, y1 = MS04
    rail_run(rails, (x0 - 0.05, y0, ZM), (x0 - 0.05, y1, ZM), posts=3)
    rail_run(rails, (x1 + 0.05, y0, ZM), (x1 + 0.05, y1, ZM), posts=3)
    rail_run(rails, (x0, y0 - 0.05, ZM), (x1, y0 - 0.05, ZM), posts=2)


def build_ceilings():
    for lv, z in LEVELS.items():
        acc = bucket(f"POTR_SP_Interior_{lv}_Ceiling", "Est")
        for r in plates(lv, 0.49):
            if lv in ("F2", "F3"):
                r = set_back_precast_slab(r)
            for (x0, y0, x1, y1) in rects_minus(r, CEIL_HOLES[lv]):
                quad_down(acc, x0, y0, x1, y1, z + CEIL_H, CEIL)


def build_mezzanine_shelving():
    """Steel stack shelving ranges on both tiers of B060A (count and spacing estimated)."""
    acc = bucket("POTR_SP_Interior_Mezzanine_Stack_Shelving", "Est")
    accb = bucket("POTR_SP_Interior_Mezzanine_Stack_Books", "Est")
    for (zf, h) in ((ZB, 2.0), (ZM, 1.75)):
        x = 10.2
        while x < 17.6:
            y = -6.2
            while y < 21.2:
                y1 = min(y + 4.6, 21.4)
                if not (x > 15.6 and y1 > 15.8 and y < 20.6):
                    box(acc, x - 0.23, y, zf, x + 0.23, y1, zf + 0.06, SHELF)
                    box(acc, x - 0.02, y, zf, x + 0.02, y1, zf + h, SHELF)
                    for k in range(5):
                        zs = zf + 0.12 + k * (h - 0.2) / 5
                        box(acc, x - 0.23, y, zs, x + 0.23, y1, zs + 0.025, SHELF)
                        for sx in (-1, 1):
                            box(accb, x + sx * 0.03, y + 0.03, zs + 0.025, x + sx * 0.2, y1 - 0.03, zs + 0.025 + 0.24, BOOKS)
                    box(acc, x - 0.23, y, zf + h - 0.03, x + 0.23, y1, zf + h, SHELF)
                    for ye in (y, y1 - 0.04):
                        box(acc, x - 0.23, ye, zf, x + 0.23, ye + 0.04, zf + h, SHELF)
                y += 5.6
            x += 1.35
    lt = bucket("POTR_SP_Interior_Mezzanine_Lights", "Est")
    for zc in (ZM - 0.14, Z1 - 0.42):
        for x in (9.55, 10.9, 12.25, 13.6, 14.95, 16.3, 17.65):
            for y in range(-6, 21, 3):  # 0.3 x 2.4 m aisle strips (stack lighting)
                box(lt, x - 0.15, y, zc - 0.03, x + 0.15, y + 2.4, zc, LIGHT)


def tower_stairs(tag, tw, y_mouth):
    cx, rin, sgn, cy, inner = tw["cx"], tw["rin"], tw["sgn"], tw["cy"], tw["inner"]
    acc = bucket(f"POTR_SP_Interior_Tower_{tag}_Stairs", "Est")
    rails = bucket(f"POTR_SP_Interior_Tower_{tag}_Rails", "Est")
    walls = bucket(f"POTR_SP_Interior_Tower_{tag}_Walls", "Est")
    lights = bucket(f"POTR_SP_Interior_Tower_{tag}_Lights", "Est")
    F = Frame(cx, y_mouth, 0, sgn)
    hw = rin
    dpoly = [(cx - rin, y_mouth)] + inner[1:-1] + [(cx + rin, y_mouth)]
    if BELOW_GRADE:
        prism(acc, [(x, y, ZB - 0.3) for x, y in dpoly], (0, 0, 0.3), STAIR)
    else:  # tower floor at the first-floor landing; the flight down to the basement is not modelled (below grade)
        prism(acc, [(x, y, Z1 - 0.25) for x, y in dpoly], (0, 0, 0.25), STAIR)
    g = 0.28
    pairs = ((ZB, Z1, 13), (Z1, Z2, 12), (Z2, Z3, 12)) if BELOW_GRADE else ((Z1, Z2, 12), (Z2, Z3, 12))
    for (za, zb, n) in pairs:
        half = (zb - za) / 2
        run = (n - 1) * g
        s_end = 1.4 + run
        zl = za + half
        stair_flight(acc, F, 1.4, -hw, -0.1, za, half, n, g, STAIR)
        Y = y_mouth + sgn * s_end
        land = [(cx - rin, Y)] + inner[1:-1] + [(cx + rin, Y)]
        prism(acc, [(x, y, zl - 0.25) for x, y in land], (0, 0, 0.25), STAIR)
        FB = Frame(cx, Y, 0, -sgn)
        stair_flight(acc, FB, 0.0, -hw, -0.1, zl, half, n, g, STAIR)
        fbox(acc, F, 0.0, 1.4, -hw, hw, zb - 0.25, zb, STAIR)
        rail_run(rails, F.P(1.4, -hw + 0.06, za), F.P(s_end, -hw + 0.06, zl), h=0.9)
        rail_run(rails, FB.P(0.0, -hw + 0.06, zl), FB.P(run, -hw + 0.06, zb), h=0.9)
        rail_run(rails, F.P(1.4, -0.16, za), F.P(s_end, -0.16, zl), h=0.9)
        rail_run(rails, FB.P(0.0, -0.16, zl), FB.P(run, -0.16, zb), h=0.9)
        ya, yb = cy + sgn * 1.32, cy + sgn * 1.58  # landing light (1.2 x 0.26 m) under the next landing
        box(lights, cx - 0.6, min(ya, yb), zl + 2.0, cx + 0.6, max(ya, yb), zl + 2.06, LIGHT)
    if BELOW_GRADE:
        fbox(walls, F, 1.4, 4.76, -0.1, 0.1, ZB, Z1, WALL)
    fbox(walls, F, 1.4, 4.48, -0.1, 0.1, Z1, Z3 + 2.9, "POTR_SP_Interior_ExposedAggregate")  # r03: exposed-aggregate stairwell walls (study2016 pp. 159, 188)
    rail_run(rails, F.P(1.4, -hw + 0.05, Z3), F.P(1.4, -0.1, Z3), posts=2)
    # partition with a door across the tower mouth on every floor
    M = Frame(cx - rin - 0.05, y_mouth, 1, 0)
    d0, d1 = (0.0, 0.15) if sgn > 0 else (-0.15, 0.0)
    L = 2 * rin + 0.1
    for z in ((ZB,) if BELOW_GRADE else ()) + (Z1, Z2, Z3):
        # Wall-mounted linear fixture at each main landing, on the flight side.
        fbox(lights, F, 2.15, 3.25, hw - 0.15, hw - 0.025, z + 2.27, z + 2.36,
             "POTR_SP_Interior_StripLight")
        top = (Z1 - 0.4) if z == ZB else z + 3.87
        holes_wall(walls, M, 0.0, L, d0, d1, z, top, [(L / 2 - 0.5, L / 2 + 0.5, z, z + 2.1)], WALL)
        fbox(rails, M, L / 2 - 0.55, L / 2 - 0.5, d0 - 0.01, d1 + 0.01, z, z + 2.15, "POTR_SP_Interior_Metal_DarkFrame")
        fbox(rails, M, L / 2 + 0.5, L / 2 + 0.55, d0 - 0.01, d1 + 0.01, z, z + 2.15, "POTR_SP_Interior_Metal_DarkFrame")
        fbox(rails, M, L / 2 - 0.55, L / 2 + 0.55, d0 - 0.01, d1 + 0.01, z + 2.1, z + 2.15, "POTR_SP_Interior_Metal_DarkFrame")
        dl0, dl1 = (-0.07, 0.0) if sgn > 0 else (0.0, 0.07)  # wall light above the door, tower side
        fbox(lights, M, L / 2 - 0.3, L / 2 + 0.3, dl0, dl1, z + 2.3, z + 2.4, LIGHT)


def core_switchback(tag, F, hw, n, g, pairs, l_half, floor_land=0.0, ev="Est"):
    acc = bucket(f"POTR_SP_Interior_Stair_{tag}", ev)
    rails = bucket(f"POTR_SP_Interior_Stair_{tag}_Rails", ev)
    run = (n - 1) * g
    for (za, zb) in pairs:
        half = (zb - za) / 2
        zl = za + half
        stair_flight(acc, F, 0.0, -hw, -0.1, za, half, n, g, STAIR)
        fbox(acc, F, run, run + l_half, -hw, hw, zl - 0.25, zl, STAIR)
        p = F.P(run, 0, 0)
        FB = Frame(p.x, p.y, -F.t.x, -F.t.y)
        stair_flight(acc, FB, 0.0, -hw, -0.1, zl, half, n, g, STAIR)
        if floor_land > 0 and zb < ZR - 0.01:
            fbox(acc, F, -floor_land, 0.0, -hw, hw, zb - 0.25, zb, STAIR)
        rail_run(rails, F.P(0.0, -hw + 0.06, za), F.P(run, -hw + 0.06, zl), h=0.9)
        rail_run(rails, FB.P(0.0, -hw + 0.06, zl), FB.P(run, -hw + 0.06, zb), h=0.9)
        rail_run(rails, F.P(0.0, -0.16, za), F.P(run, -0.16, zl), h=0.9)
    fbox(acc, F, 0.0, run, -0.1, 0.1, pairs[0][0], pairs[-1][1] - 0.3, WALL)


def build_stairs(towers):
    ne, se = towers
    tower_stairs("NE", ne, 51.75)
    tower_stairs("SE", se, 2.15)
    # 1S03 / 2S03 (F1-F3) continuing as 4S04 to the penthouse
    # r03: flights start 1.65 m further south (enclosure y 31.95-38.45); the 4S04 top now arrives 2.75 m short of
    # the arm's north wall (was 1.1 m)
    core_switchback("1S03_4S04", Frame(16.9, 36.25, 0, -1), 1.4, 12, 0.28, [(Z1, Z2), (Z2, Z3), (Z3, ZR)], 1.22, floor_land=2.2)
    rails = bucket("POTR_SP_Interior_Stair_1S03_4S04_Rails", "Est")
    rail_run(rails, (15.45, 31.90, ZR), (18.25, 31.90, ZR), posts=3)
    rail_run(rails, (15.45, 31.90, ZR), (15.45, 36.25, ZR), posts=3)
    rail_run(rails, (18.35, 31.90, ZR), (18.35, 36.25, ZR), posts=3)
    rail_run(rails, (16.9, 36.30, ZR), (18.35, 36.30, ZR), posts=2)
    if not BELOW_GRADE:  # 1S04 (B-F1), MS04 (B-M) and the 1S05 flights run below grade: documented, not modelled
        return
    # 1S04 basement - first floor in the core
    core_switchback("1S04", Frame(21.75, 20.0, 0, -1), 1.75, 13, 0.25, [(ZB, Z1)], 1.0, floor_land=1.0)
    # MS04 straight flight basement - mezzanine
    stair_flight(bucket("POTR_SP_Interior_Stair_MS04", "Est"), Frame(16.9, 16.5, 0, 1), 0.0, -0.5, 0.5, ZB, ZM - ZB, 13, 0.28, STAIR)
    # 1S05 rounded south-west stair, basement to grade (door at z 0)
    acc = bucket("POTR_SP_Interior_Stair_1S05", "Est")
    cx, cy, rin = 5.0, 1.0, 1.3
    arc = [(cx + rin * math.cos(-math.pi / 2 - math.pi * k / 24), cy + rin * math.sin(-math.pi / 2 - math.pi * k / 24)) for k in range(25)]
    prism(acc, [(x, y, ZB - 0.3) for x, y in [(8.95, cy - rin)] + arc + [(8.95, cy + rin)]], (0, 0, 0.3), STAIR)
    stair_flight(acc, Frame(8.6, cy, -1, 0), 0.0, -rin, -0.1, ZB, 2.03, 11, 0.28, STAIR)
    prism(acc, [(x, y, ZB + 2.03 - 0.25) for x, y in [(5.8, cy - rin)] + arc + [(5.8, cy + rin)]], (0, 0, 0.25), STAIR)
    stair_flight(acc, Frame(5.8, cy, 1, 0), 0.0, -rin, -0.1, ZB + 2.03, 2.03, 11, 0.28, STAIR)
    box(acc, 8.6, cy - rin, -0.25, 8.95, cy + rin, 0.0, STAIR)
    box(acc, 7.0, cy - rin, -0.25, 8.6, cy - 0.1, 0.0, STAIR)
    fbox(acc, Frame(5.8, cy, 1, 0), 0.0, 2.8, -0.1, 0.1, ZB, 0.0, WALL)


def elevator(tag, rect, z0, z1, doors):
    x0, y0, x1, y1 = rect
    acc = bucket(f"POTR_SP_Interior_Elevator_{tag}_Shaft", "Est")
    dacc = bucket(f"POTR_SP_Interior_Elevator_{tag}_Doors", "Est")
    sides = {"S": (Frame(x0, y0, 1, 0), x1 - x0), "E": (Frame(x1, y0, 0, 1), y1 - y0),
             "N": (Frame(x1, y1, -1, 0), x1 - x0), "W": (Frame(x0, y1, 0, -1), y1 - y0)}
    for k, (F, L) in sides.items():
        holes = [(L / 2 - 0.55, L / 2 + 0.55, z, z + 2.15) for (sd, z) in doors if sd == k]
        holes_wall(acc, F, 0.0, L, -0.2, 0.0, z0, z1, holes, WALL)
        for (a, b, za, zb) in holes:
            m = (a + b) / 2
            fbox(dacc, F, a, m - 0.005, -0.12, -0.09, za, zb, ELEV)
            fbox(dacc, F, m + 0.005, b, -0.12, -0.09, za, zb, ELEV)
            fbox(dacc, F, a - 0.08, b + 0.08, 0.0, 0.03, zb, zb + 0.1, ELEV)
            fbox(dacc, F, a - 0.08, a, 0.0, 0.03, za, zb, ELEV)
            fbox(dacc, F, b, b + 0.08, 0.0, 0.03, za, zb, ELEV)
            fbox(dacc, F, b + 0.2, b + 0.3, 0.0, 0.02, za + 1.0, za + 1.25, ELEV)
    box(acc, x0, y0, z1, x1, y1, z1 + 0.2, CONC)


def build_elevators():
    z0 = ZB - 0.3 if BELOW_GRADE else 0.0  # shafts start at grade; basement/mezzanine stops are documented only

    def stops(ds):
        return ds if BELOW_GRADE else [d for d in ds if d[1] >= Z1 - 1e-6]
    elevator("1E01", E1E01, z0, 13.06, stops([("N", ZB), ("N", Z1), ("N", Z2), ("N", Z3)]))
    elevator("1E02", E1E02, z0, Z1 + 3.0, stops([("E", ZB), ("W", ZM), ("E", Z1)]))


def build_int_a(towers):
    build_slabs()
    build_ceilings()
    if BELOW_GRADE:
        build_mezzanine_shelving()
    build_stairs(towers)
    build_elevators()
