"""Potter Engineering second pass: furnishing of the signature spaces and the rooms seen through the windows.

All furnishing is an estimate [Est] except where interior_layout.md names the use (K.S. Fu Room 234 seats 50,
Malott Commons, room 141 POTR lab with 12 workstations and a meeting table). Runs after int_b (uses int_b.WALLS).
"""
from build_potter_engineering_lib import Frame, box, bucket
from build_potter_engineering_ext_a import ZB, Z1, Z2, Z3, WALL
from build_potter_engineering_int_b import WALLS, hits_wall, inside
from build_potter_engineering_int_a import plates

WOOD, DARK, MGREY = "POTR_SP_Interior_Wood", "POTR_SP_Interior_Furniture_Dark", "POTR_SP_Interior_Metal_Grey"
TOP, CAB, MON = "POTR_SP_Interior_LabTop_Black", "POTR_SP_Interior_Cabinet", "POTR_SP_Interior_Monitor"
UB, UR, SCR = "POTR_SP_Interior_Upholstery_Blue", "POTR_SP_Interior_Upholstery_Rust", "POTR_SP_Interior_Screen"
SHELF, BOOKS, DONOR, PLANT = "POTR_SP_Interior_Shelving", "POTR_SP_Interior_Books", "POTR_SP_Interior_DonorWall", "POTR_SP_Interior_Plant"
EQUIP = "POTR_SP_Interior_AHU"


def desk(a, x0, y0, x1, y1, z, top=WOOD, h=0.74):
    box(a, x0, y0, z + h - 0.03, x1, y1, z + h, top)
    if x1 - x0 >= y1 - y0:
        for xa in (x0 + 0.03, x1 - 0.07):
            box(a, xa, y0 + 0.05, z, xa + 0.04, y1 - 0.05, z + h - 0.03, MGREY)
    else:
        for ya in (y0 + 0.03, y1 - 0.07):
            box(a, x0 + 0.05, ya, z, x1 - 0.05, ya + 0.04, z + h - 0.03, MGREY)


def chair(a, x, y, z, face, mat=UB):
    fx, fy = face
    s = 0.23
    box(a, x - s, y - s, z + 0.43, x + s, y + s, z + 0.49, mat)
    box(a, x - 0.03, y - 0.03, z + 0.04, x + 0.03, y + 0.03, z + 0.43, MGREY)
    box(a, x - 0.24, y - 0.03, z, x + 0.24, y + 0.03, z + 0.04, MGREY)
    box(a, x - 0.03, y - 0.24, z, x + 0.03, y + 0.24, z + 0.04, MGREY)
    if fx:
        bx = x - fx * 0.21
        box(a, bx - 0.03, y - s, z + 0.49, bx + 0.03, y + s, z + 0.92, mat)
    else:
        by = y - fy * 0.21
        box(a, x - s, by - 0.03, z + 0.49, x + s, by + 0.03, z + 0.92, mat)


def monitor(a, x, y, z, along_x=True):
    if along_x:
        box(a, x - 0.28, y - 0.02, z + 0.80, x + 0.28, y + 0.02, z + 1.12, MON)
    else:
        box(a, x - 0.02, y - 0.28, z + 0.80, x + 0.02, y + 0.28, z + 1.12, MON)
    box(a, x - 0.03, y - 0.03, z + 0.74, x + 0.03, y + 0.03, z + 0.80, MON)


def bench(a, x0, y0, x1, y1, z, shelf=False):
    box(a, x0 + 0.03, y0 + 0.03, z, x1 - 0.03, y1 - 0.03, z + 0.84, CAB)
    box(a, x0, y0, z + 0.84, x1, y1, z + 0.90, TOP)
    if shelf:
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if x1 - x0 >= y1 - y0:
            for xa in (x0 + 0.05, x1 - 0.09):
                box(a, xa, cy - 0.02, z + 0.9, xa + 0.04, cy + 0.02, z + 1.85, MGREY)
            for zs in (z + 1.35, z + 1.80):
                box(a, x0 + 0.05, cy - 0.15, zs, x1 - 0.05, cy + 0.15, zs + 0.03, SHELF)
        else:
            for ya in (y0 + 0.05, y1 - 0.09):
                box(a, cx - 0.02, ya, z + 0.9, cx + 0.02, ya + 0.04, z + 1.85, MGREY)
            for zs in (z + 1.35, z + 1.80):
                box(a, cx - 0.15, y0 + 0.05, zs, cx + 0.15, y1 - 0.05, zs + 0.03, SHELF)


def stool(a, x, y, z):
    box(a, x - 0.17, y - 0.17, z + 0.62, x + 0.17, y + 0.17, z + 0.66, DARK)
    box(a, x - 0.025, y - 0.025, z, x + 0.025, y + 0.025, z + 0.62, MGREY)
    box(a, x - 0.18, y - 0.18, z, x + 0.18, y + 0.18, z + 0.03, MGREY)


def rect(F, s0, s1, d0, d1):
    p, q = F.P(s0, d0, 0), F.P(s1, d1, 0)
    return min(p.x, q.x), min(p.y, q.y), max(p.x, q.x), max(p.y, q.y)


# precast faces: frame, first/last fin s, modules (as in ext_a.build_facades)
PRECAST = {"S": ((25.4, 2.15, 1, 0), 0.1, 22.8, 14), "E": ((58.3, 2.67, 0, 1), 0.1, 48.42, 30),
           "N": ((48.2, 51.75, -1, 0), 0.1, 29.8, 18), "W": ((8.7, 19.15, 0, -1), 0.33, 23.41, 14)}
# F1 brick-pier faces: frame, pier list, skipped bays
_LE = 51.19 - 2.67
F1_PIERS = {"E": ((58.3, 2.67, 0, 1), [0.25 + i * (_LE - 0.5) / 15 for i in range(16)], set()),
            "N": ((48.2, 51.75, -1, 0), [0.25, 3.35, 6.80, 10.04, 13.30, 16.60, 19.82, 23.10, 26.38, 29.65], {7, 8}),
            "W": ((8.7, 19.15, 0, -1), [0.42, 3.61, 6.88, 10.15, 13.41, 16.76, 19.94, 23.52], {5})}
UPPER = {("F2", "E"): "office", ("F2", "N"): "office", ("F2", "W"): "lab",
         ("F3", "S"): "office", ("F3", "E"): "office", ("F3", "N"): "lab", ("F3", "W"): "office"}
SKIP = {"F2": [(31.4, 42.5, 48.1, 51.8)], "F3": [], "F1": []}  # K.S. Fu Room furnished separately


def ok(lv, r, extra=()):
    x0, y0, x1, y1 = r
    if not inside(plates(lv, 0.5), x0, y0, x1, y1):
        return False
    if any(s[0] < x1 and x0 < s[2] and s[1] < y1 and y0 < s[3] for s in SKIP.get(lv, [])):
        return False
    return not hits_wall(x0, y0, x1, y1, WALLS.get(lv, []) + list(extra), m=0.05)


def perimeter():
    z_of = {"F1": Z1, "F2": Z2, "F3": Z3}
    for (lv, face), kind in UPPER.items():
        (ox, oy, tx, ty), sa, sb, n = PRECAST[face]
        F, m, z = Frame(ox, oy, tx, ty), (sb - sa) / n, z_of[lv]
        a = bucket(f"POTR_SP_Interior_{lv}_Perimeter_Furniture", "Est")
        for i in range(0, n - 1, 2):
            c = sa + (i + 1) * m
            if kind == "office":
                rd = rect(F, c - 0.72, c + 0.72, -0.86, -1.56)
                rc = rect(F, c - 0.3, c + 0.3, -1.65, -2.25)
                if ok(lv, rd) and ok(lv, rc):
                    desk(a, *rd, z)
                    p = F.P(c, -1.0, 0)
                    monitor(a, p.x, p.y, z, along_x=abs(F.t.x) > 0.5)
                    p = F.P(c, -1.95, 0)
                    chair(a, p.x, p.y, z, (round(F.n.x), round(F.n.y)))
            else:
                rb = rect(F, c - 1.35, c + 1.35, -0.86, -1.61)
                if ok(lv, rb):
                    bench(a, *rb, z)
                    for k in (-0.7, 0.7):
                        p = F.P(c + k, -1.95, 0)
                        if ok(lv, (p.x - 0.2, p.y - 0.2, p.x + 0.2, p.y + 0.2)):
                            stool(a, p.x, p.y, z)
    # F1 behind the brick-pier windows: lab benches, one per bay
    a = bucket("POTR_SP_Interior_F1_Perimeter_Furniture", "Est")
    for face, ((ox, oy, tx, ty), piers, skip) in F1_PIERS.items():
        F = Frame(ox, oy, tx, ty)
        for i in range(len(piers) - 1):
            if i in skip:
                continue
            c = (piers[i] + piers[i + 1]) / 2
            rb = rect(F, c - 1.2, c + 1.2, -0.75, -1.5)
            if ok("F1", rb):
                bench(a, *rb, Z1, shelf=(i % 2 == 0))
                p = F.P(c, -1.85, 0)
                if ok("F1", (p.x - 0.2, p.y - 0.2, p.x + 0.2, p.y + 0.2)):
                    stool(a, p.x, p.y, Z1)


def ks_fu_room():
    """K.S. Fu Room 234 (F2): 50 chairs at tables facing a projection screen on the west wall [E seats 50; Est layout]."""
    a = bucket("POTR_SP_Interior_F2_KSFu_Room234", "Est")
    z = Z2
    box(a, 31.58, 44.4, z + 0.95, 31.62, 49.6, z + 2.55, SCR)
    box(a, 31.58, 44.3, z + 2.55, 31.68, 49.7, z + 2.62, DARK)
    box(a, 32.4, 43.1, z, 33.0, 43.6, z + 1.1, WOOD)  # lectern
    for xr in (34.2, 35.9, 37.6, 39.3, 41.0):
        box(a, xr - 0.78, 43.05, z + 0.71, xr - 0.33, 50.75, z + 0.74, WOOD)
        for yl in (43.15, 46.9, 50.6):
            box(a, xr - 0.6, yl - 0.03, z, xr - 0.5, yl + 0.03, z + 0.71, MGREY)
        for k in range(10):
            chair(a, xr, 43.4 + k * 0.78, z, (-1, 0), UR if k % 2 else UB)


def malott_commons():
    """Malott Commons in lobby 1H01 (F1): lounge seating, low tables, donor wall [Est location and furnishing]."""
    a = bucket("POTR_SP_Interior_F1_Malott_Commons", "Est")
    z = Z1
    box(a, 46.48, 7.8, z + 0.25, 46.56, 12.2, z + 2.65, DONOR)
    for k in range(5):
        for j in range(3):
            y = 8.2 + k * 0.8
            box(a, 46.56, y, z + 1.0 + j * 0.5, 46.58, y + 0.5, z + 1.3 + j * 0.5, MGREY)
    box(a, 46.56, 8.6, z + 2.75 - 0.35, 46.6, 11.4, z + 2.75 - 0.15, MGREY)  # name band
    for (x0, y0, x1, y1, back) in ((47.6, 4.2, 49.8, 5.0, "S"), (47.6, 6.9, 49.8, 7.7, "N"), (50.6, 4.2, 51.4, 7.7, "E")):
        box(a, x0, y0, z + 0.1, x1, y1, z + 0.44, UB)
        if back == "S":
            box(a, x0, y0, z + 0.44, x1, y0 + 0.2, z + 0.82, UB)
        elif back == "N":
            box(a, x0, y1 - 0.2, z + 0.44, x1, y1, z + 0.82, UB)
        else:
            box(a, x1 - 0.2, y0, z + 0.44, x1, y1, z + 0.82, UB)
        box(a, x0, y0, z, x1, y1, z + 0.1, DARK)
    box(a, 48.1, 5.55, z, 49.3, 6.35, z + 0.42, WOOD)  # low table
    box(a, 52.3, 9.0, z, 53.0, 9.7, z + 0.45, WOOD)
    for (x, y) in ((51.6, 9.35), (52.65, 10.4)):
        chair(a, x, y, z, (1, 0) if x < 52 else (0, -1), UR)
    for (x, y) in ((47.0, 3.0), (52.9, 3.2)):
        box(a, x - 0.25, y - 0.25, z, x + 0.25, y + 0.25, z + 0.5, CAB)
        box(a, x - 0.35, y - 0.35, z + 0.5, x + 0.35, y + 0.35, z + 1.3, PLANT)


def room_141_lab():
    """Room 141 'POTR lab' (F1): 12 workstations, meeting table, tool benches, low shelving [E use; Est layout]."""
    a = bucket("POTR_SP_Interior_F1_Room141_POTR_Lab", "Est")
    z = Z1
    for y in (23.75, 26.25, 28.75, 31.25, 33.75, 36.25):  # six desks under the six west windows
        if y > 34.0:
            continue
        desk(a, 9.35, y - 0.7, 10.05, y + 0.7, z)
        monitor(a, 9.5, y, z, along_x=False)
        chair(a, 10.5, y, z, (-1, 0))
    for y in (24.6, 26.2, 27.8, 29.4, 31.0, 32.6, 26.2 + 7.0, 29.4 + 7.0):
        if y > 33.3:
            continue
        for side in (-1, 1):
            x0 = 13.0 if side < 0 else 13.7
            desk(a, x0, y - 0.7, x0 + 0.7, y + 0.7, z)
            monitor(a, x0 + (0.55 if side < 0 else 0.15), y, z, along_x=False)
            chair(a, x0 + (-0.45 if side < 0 else 1.15), y, z, (1, 0) if side < 0 else (-1, 0))
    box(a, 17.2, 27.0, z + 0.71, 20.4, 29.0, z + 0.75, WOOD)
    for (lx, ly) in ((17.4, 27.2), (20.2, 27.2), (17.4, 28.8), (20.2, 28.8)):
        box(a, lx - 0.03, ly - 0.03, z, lx + 0.03, ly + 0.03, z + 0.71, MGREY)
    for x in (17.7, 18.8, 19.9):
        chair(a, x, 26.55, z, (0, 1), UR)
        chair(a, x, 29.45, z, (0, -1), UR)
    for y in (23.4, 26.6, 29.8):
        bench(a, 29.6, y, 30.35, y + 2.6, z, shelf=True)
    for x in (22.0, 25.0):
        box(a, x, 22.68, z, x + 2.4, 23.08, z + 1.2, SHELF)
        for zs in (z + 0.3, z + 0.75):
            box(a, x + 0.05, 22.7, zs, x + 2.35, 23.0, zs + 0.3, BOOKS)
    bench(a, 22.6, 30.6, 25.6, 31.5, z, shelf=True)  # r02: tool bench (was a plain 1.4 m equipment block)
    for x in (23.2, 24.1, 25.0):
        stool(a, x, 30.05, z)


def room_205_spine():
    """Back panel and reagent shelf behind the kept first-pass room 205 vignette (it had no wall behind it)."""
    a = bucket("POTR_SP_Interior_F2_Room205_Lab", "Est")
    box(a, 42.2, 10.2, Z2, 44.5, 10.34, Z2 + 2.3, WALL)
    for (x0, y0, x1, y1) in ((39.0, 11.3, 44.0, 12.05), (45.0, 6.0, 48.8, 6.75), (45.0, 9.3, 48.8, 10.05)):
        bench(a, x0, y0, x1, y1, Z2, shelf=True)
    for x in (40.0, 41.6, 43.2):
        stool(a, x, 10.85, Z2)


def area_160():
    """Open lab/workshop area 160 behind the south storefront (F1): column grid and bench islands [E use; Est layout]."""
    a = bucket("POTR_SP_Interior_F1_Area160_Workshop", "Est")
    z = Z1
    for x in (28.65, 35.15, 41.65):
        box(a, x - 0.25, 8.4, z, x + 0.25, 8.9, z + 2.75, WALL)
    for x0 in (26.6, 31.0, 36.6, 41.0):
        bench(a, x0, 5.6, x0 + 3.0, 6.5, z, shelf=True)
        for k in (0.6, 1.5, 2.4):
            stool(a, x0 + k, 5.05, z)
    for (x0, y0, x1, y1, h) in ((27.0, 11.0, 29.0, 12.6, 1.6), (32.5, 11.2, 34.0, 12.4, 1.3), (37.5, 10.8, 40.0, 12.8, 1.9)):
        box(a, x0, y0, z, x1, y1, z + h, EQUIP)
        box(a, x0 + 0.2, y0 - 0.02, z + h * 0.55, x1 - 0.2, y0, z + h * 0.85, MON)
    for x in (43.0, 44.4):
        box(a, x, 13.6, z, x + 1.2, 14.2, z + 1.9, SHELF)


def build_int_c():
    perimeter()
    ks_fu_room()
    malott_commons()
    room_141_lab()
    room_205_spine()
    area_160()
