"""Potter Engineering second pass: furnishing of the signature spaces and the rooms seen through the windows.

All furnishing is an estimate [Est] except where interior_layout.md names the use (K.S. Fu Room 234 seats 50,
Malott Commons, room 141 POTR lab with 12 workstations and a meeting table). Runs after int_b (uses int_b.WALLS).
"""
import math

from mathutils import Vector

from build_potter_engineering_lib import Frame, add_poly, box, bucket, fbox, fprism_sz, prism, quad_down, quad_up
from build_potter_engineering_ext_a import ZB, Z1, Z2, Z3, WALL
from build_potter_engineering_int_b import WAFFLE, WALLS, hits_wall, inside
from build_potter_engineering_int_a import CEIL_H, plates

WOOD, DARK, MGREY = "POTR_SP_Interior_Wood", "POTR_SP_Interior_Furniture_Dark", "POTR_SP_Interior_Metal_Grey"
TOP, CAB, MON = "POTR_SP_Interior_LabTop_Black", "POTR_SP_Interior_Cabinet", "POTR_SP_Interior_Monitor"
UB, UR, SCR = "POTR_SP_Interior_Upholstery_Blue", "POTR_SP_Interior_Upholstery_Rust", "POTR_SP_Interior_Screen"
SHELF, BOOKS, DONOR, PLANT = "POTR_SP_Interior_Shelving", "POTR_SP_Interior_Books", "POTR_SP_Interior_DonorWall", "POTR_SP_Interior_Plant"
EQUIP = "POTR_SP_Interior_AHU"
# r03 materials (interior_layout.md: smartlab_potr141 sheet; casework colours from the study2016 lab photos)
TAN, PEG, WB = "POTR_SP_Interior_Carpet_TanTile", "POTR_SP_Interior_Pegboard", "POTR_SP_Interior_Whiteboard"
BLUE, CUB, WATER, NET = "POTR_SP_Interior_Metal_Blue", "POTR_SP_Interior_Cubicle_Fabric", "POTR_SP_Interior_Water", "POTR_SP_Interior_Net"
LINER, POOLF = "POTR_SP_Interior_Pool_Liner", "POTR_SP_Interior_Pool_Frame"
REDCAB = "POTR_SP_Interior_Cabinet_RedOrange"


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
    frame = Frame(x, y, fx, fy)
    # Rounded upholstery and an inclined back on four distinct steel legs.
    plan = [(-0.21, -0.15), (-0.16, -0.21), (0.16, -0.21), (0.22, -0.15),
            (0.22, 0.15), (0.16, 0.21), (-0.16, 0.21), (-0.21, 0.15)]
    prism(a, [frame.P(u, v, z + 0.43) for u, v in plan], (0, 0, 0.055), mat)
    for u in (-0.15, 0.15):
        for v in (-0.16, 0.16):
            fbox(a, frame, u - 0.012, u + 0.012, v - 0.012, v + 0.012, z, z + 0.43, MGREY)
    back = [(-0.19, z + 0.52), (-0.21, z + 0.73), (-0.225, z + 0.9),
            (-0.27, z + 0.895), (-0.24, z + 0.72), (-0.23, z + 0.52)]
    fprism_sz(a, frame, back, -0.18, 0.18, mat)
    for v in (-0.14, 0.14):
        fbox(a, frame, -0.225, -0.195, v - 0.012, v + 0.012, z + 0.46, z + 0.66, MGREY)


def monitor(a, x, y, z, along_x=True):
    if along_x:
        box(a, x - 0.28, y - 0.02, z + 0.80, x + 0.28, y + 0.02, z + 1.12, MON)
    else:
        box(a, x - 0.02, y - 0.28, z + 0.80, x + 0.02, y + 0.28, z + 1.12, MON)
    box(a, x - 0.03, y - 0.03, z + 0.74, x + 0.03, y + 0.03, z + 0.80, MON)


def bench(a, x0, y0, x1, y1, z, shelf=False, cab=CAB):
    box(a, x0 + 0.03, y0 + 0.03, z, x1 - 0.03, y1 - 0.03, z + 0.84, cab)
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
# r03: east bays k0 and k4 are blank, k1-k3 are the room 102 storefronts (no lab benches), k14 is the NE lobby
F1_PIERS = {"E": ((58.3, 2.67, 0, 1), [0.25 + i * (_LE - 0.5) / 15 for i in range(16)], {0, 1, 2, 3, 4, 14}),
            "N": ((48.2, 51.75, -1, 0), [0.25, 3.35, 6.80, 10.04, 13.30, 16.60, 19.82, 23.10, 26.38, 29.65], {7, 8}),
            "W": ((8.7, 19.15, 0, -1), [0.42, 3.61, 6.88, 10.15, 13.41, 16.76, 19.94, 23.52], {5})}
UPPER = {("F2", "E"): "office", ("F2", "N"): "office", ("F2", "W"): "lab",
         ("F3", "S"): "office", ("F3", "E"): "office", ("F3", "N"): "lab", ("F3", "W"): "office"}
SKIP = {"F2": [(31.7, 41.55, 48.45, 51.8)], "F3": [], "F1": []}  # K.S. Fu Room furnished separately (r03c outline)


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
    box(a, 31.88, 44.4, z + 0.95, 31.92, 49.6, z + 2.55, SCR)  # r03c: west wall x 31.8 (face 31.875)
    box(a, 31.88, 44.3, z + 2.55, 31.98, 49.7, z + 2.62, DARK)
    box(a, 32.4, 43.1, z, 33.0, 43.6, z + 1.1, WOOD)  # lectern
    for xr in (34.2, 35.9, 37.6, 39.3, 41.0):
        box(a, xr - 0.78, 43.05, z + 0.71, xr - 0.33, 50.75, z + 0.74, WOOD)
        for yl in (43.15, 46.9, 50.6):
            box(a, xr - 0.6, yl - 0.03, z, xr - 0.5, yl + 0.03, z + 0.71, MGREY)
        for k in range(10):
            chair(a, xr, 43.4 + k * 0.78, z, (-1, 0), UR if k % 2 else UB)


def couch(a, x0, y0, x1, y1, z, face):
    frame = Frame((x0 + x1) / 2, (y0 + y1) / 2, *face)
    span = max(x1 - x0, y1 - y0)
    for u in (-0.24, 0.24):
        for v in (-span / 2 + 0.14, span / 2 - 0.14):
            fbox(a, frame, u - 0.025, u + 0.025, v - 0.025, v + 0.025, z, z + 0.16, MGREY)
    fbox(a, frame, -0.35, 0.37, -span / 2, span / 2, z + 0.15, z + 0.32, UB)
    for sign in (-1, 1):
        rail = sign * (span / 2 - 0.059)
        fbox(a, frame, -0.34, 0.33, rail - 0.059, rail + 0.059, z + 0.29, z + 0.60, UB)
    count = 3 if span < 3 else 4
    bay = (span - 0.24) / count
    for i in range(count):
        lo = -span / 2 + 0.12 + i * bay + 0.009
        hi = lo + bay - 0.018
        seat = rounded_rect(-0.27, lo, 0.34, hi, 0.045, z + 0.32)
        prism(a, [frame.P(*p) for p in seat], (0, 0, 0.11), UB)
        back = [(-0.30, z + 0.40), (-0.37, z + 0.78), (-0.32, z + 0.84),
                (-0.205, z + 0.84), (-0.175, z + 0.78), (-0.17, z + 0.43)]
        fprism_sz(a, frame, back, lo, hi, UB)


def malott_commons():
    """Lobby 1H01 (donor wall, lounge seating) and room 102, the COE Flex Space / Malott Commons: open to the lobby
    (no west wall), laptop counter along the east storefronts, small teaming tables [M: plans pp. 128, 143; E: use,
    p. 271 item 16 'laptop space; little tables for formal teaming'; Est: furniture layout]."""
    a = bucket("POTR_SP_Interior_F1_Malott_Commons", "Est")
    z = Z1
    box(a, 46.48, 7.8, z + 0.25, 46.56, 12.2, z + 2.65, DONOR)
    for k in range(5):
        for j in range(3):
            y = 8.2 + k * 0.8
            box(a, 46.56, y, z + 1.0 + j * 0.5, 46.58, y + 0.5, z + 1.3 + j * 0.5, MGREY)
    box(a, 46.56, 8.6, z + 2.75 - 0.35, 46.6, 11.4, z + 2.75 - 0.15, MGREY)  # name band
    for (x0, y0, x1, y1, angle) in ((47.6, 4.2, 49.8, 5.0, (0, 1)),
                                      (47.6, 6.9, 49.8, 7.7, (0, -1)),
                                      (50.6, 4.2, 51.4, 7.7, (-1, 0))):
        couch(a, x0, y0, x1, y1, z, angle)
    prism(a, rounded_rect(48.1, 5.55, 49.3, 6.35, 0.10, z + 0.36), (0, 0, 0.05), WOOD)
    for x in (48.24, 49.16):
        for y in (5.68, 6.22):
            box(a, x - 0.018, y - 0.018, z, x + 0.018, y + 0.018, z + 0.37, MGREY)
    # r03: room 102 laptop counter with stools along the storefronts, five 0.9 m teaming tables east of the diagonal
    box(a, 57.1, 6.5, z + 0.88, 57.65, 15.5, z + 0.92, WOOD)
    for y in (6.6, 9.5, 12.5, 15.4):
        box(a, 57.35, y - 0.03, z, 57.41, y + 0.03, z + 0.88, MGREY)
    for k in range(8):
        stool(a, 56.75, 6.95 + 1.15 * k, z)
    for (tx, ty) in ((54.0, 8.6), (55.6, 8.6), (54.0, 12.2), (55.6, 12.2), (53.1, 15.2)):
        box(a, tx - 0.45, ty - 0.45, z + 0.71, tx + 0.45, ty + 0.45, z + 0.74, WOOD)
        box(a, tx - 0.04, ty - 0.04, z + 0.03, tx + 0.04, ty + 0.04, z + 0.71, MGREY)
        box(a, tx - 0.25, ty - 0.25, z, tx + 0.25, ty + 0.25, z + 0.03, MGREY)
        chair(a, tx, ty - 0.7, z, (0, 1), UB)
        chair(a, tx, ty + 0.7, z, (0, -1), UR)
    for (x, y) in ((47.0, 3.0), (52.9, 3.2)):
        box(a, x - 0.25, y - 0.25, z, x + 0.25, y + 0.25, z + 0.5, CAB)
        box(a, x - 0.35, y - 0.35, z + 0.5, x + 0.35, y + 0.35, z + 1.3, PLANT)


def workbench(a, x0, y0, x1, y1, z, back):
    """r03: steel workbench (blue frame and lower shelf, grey top) with a rear pegboard upright and a bin rail
    [E: type, smartlab_potr141 sheet; Est: sizes]. back: side of the upright, 'E' or 'N'."""
    box(a, x0, y0, z + 0.86, x1, y1, z + 0.9, MGREY)
    for (lx, ly) in ((x0 + 0.03, y0 + 0.03), (x1 - 0.08, y0 + 0.03), (x0 + 0.03, y1 - 0.08), (x1 - 0.08, y1 - 0.08)):
        box(a, lx, ly, z, lx + 0.05, ly + 0.05, z + 0.86, BLUE)
    box(a, x0 + 0.08, y0 + 0.08, z + 0.15, x1 - 0.08, y1 - 0.08, z + 0.18, BLUE)
    if back == "E":
        box(a, x1 - 0.05, y0, z + 0.9, x1 - 0.03, y1, z + 1.95, PEG)
        box(a, x1 - 0.06, y0, z + 1.95, x1 - 0.02, y1, z + 1.99, BLUE)
        box(a, x1 - 0.08, y0 + 0.05, z + 1.5, x1 - 0.05, y1 - 0.05, z + 1.53, MGREY)
        yb = y0 + 0.1
        while yb + 0.12 < y1 - 0.08:
            box(a, x1 - 0.21, yb, z + 1.4, x1 - 0.08, yb + 0.12, z + 1.52, REDCAB)
            yb += 0.18
    else:
        box(a, x0, y1 - 0.05, z + 0.9, x1, y1 - 0.03, z + 1.95, PEG)
        box(a, x0, y1 - 0.06, z + 1.95, x1, y1 - 0.02, z + 1.99, BLUE)
        box(a, x0 + 0.05, y1 - 0.08, z + 1.5, x1 - 0.05, y1 - 0.05, z + 1.53, MGREY)
        xb = x0 + 0.1
        while xb + 0.12 < x1 - 0.08:
            box(a, xb, y1 - 0.21, z + 1.4, xb + 0.12, y1 - 0.08, z + 1.52, REDCAB)
            xb += 0.18


def tube(a, start, end, radius, mat, sides=10):
    start, end = Vector(start), Vector(end)
    axis = end - start
    radial = axis.normalized().orthogonal().normalized()
    second = axis.normalized().cross(radial)
    ring = [start + radius * (math.cos(k * math.tau / sides) * radial
                             + math.sin(k * math.tau / sides) * second)
            for k in range(sides)]
    prism(a, ring, axis, mat)


def rounded_rect(x0, y0, x1, y1, radius, z):
    corners = ((x1 - radius, y0 + radius, -math.pi / 2),
               (x1 - radius, y1 - radius, 0),
               (x0 + radius, y1 - radius, math.pi / 2),
               (x0 + radius, y0 + radius, math.pi))
    return [Vector((x + radius * math.cos(t + k * math.pi / 8),
                    y + radius * math.sin(t + k * math.pi / 8), z))
            for x, y, t in corners for k in range(5)]


def robot_pool(a, px0, py0, px1, py1, z, h=0.84):
    """Soft grey Intex pool wall, printed inner lining and rounded tubular rim."""
    def outline(margin, radius, height):
        return rounded_rect(px0 + margin, py0 + margin, px1 - margin, py1 - margin,
                            radius, z + height)
    lower = outline(0.06, 0.18, 0.03)
    weld = outline(0.015, 0.22, 0.36)
    rim = outline(0.025, 0.225, h - 0.045)
    for i, pt in enumerate(rim):
        j = (i + 1) % len(rim)
        # Model the lining from the floor to the rim, with the slight fabric
        # swelling seen halfway down the outer skirt.
        for lo, hi in ((lower, weld), (weld, rim)):
            face = [lo[i], lo[j], hi[j], hi[i]]
            inset = Vector(((px0 + px1) / 2, (py0 + py1) / 2, 0))
            inner = [Vector((v.x + 0.011 * math.copysign(1, inset.x - v.x),
                             v.y + 0.011 * math.copysign(1, inset.y - v.y), v.z))
                     for v in reversed(face)]
            add_poly(a, face, "POTR_SP_Interior_Pool_Fabric")
            add_poly(a, inner, LINER)
        tube(a, pt, rim[j], 0.037, POOLF)
    add_poly(a, [Vector((v.x, v.y, v.z + 0.008)) for v in lower], LINER)
    for x in (px0 + 0.05, px1 - 0.05):
        for y in (py0 + 0.4, (py0 + py1) / 2, py1 - 0.4):
            side = -1 if x < (px0 + px1) / 2 else 1
            tube(a, (x + side * 0.09, y, z + 0.025),
                 (x, y, z + h - 0.045), 0.022, POOLF)


def netted_arena(a, x0, y0, x1, y1, z, h=2.5, step=0.125, open_w=False, s=0.006):
    """r03: safety-netted drone/robot arena, 2.5 m high [E: SMART Lab facilities page (RA8 e) gives 5.0 x 3.5 x 2.5 m;
    black floor-to-ceiling netting beside the pool in the smartlab_potr141 sheet photo; Est: footprint, dark frame,
    mesh drawn as 12 mm strings every ~0.125 m on the sides and the roof]. open_w: no net on the west side (the arena
    backs onto the room wall, RA10 c)."""
    zt = z + h
    mx = (x0 + x1) / 2
    for (x, y) in ((x0, y0), (x1 - 0.05, y0), (x0, y1 - 0.05), (x1 - 0.05, y1 - 0.05), (mx - 0.025, y0),
                   (mx - 0.025, y1 - 0.05), (x0, (y0 + y1) / 2 - 0.025), (x1 - 0.05, (y0 + y1) / 2 - 0.025)):
        box(a, x, y, z, x + 0.05, y + 0.05, zt - 0.05, DARK)
    box(a, x0, y0, zt - 0.05, x1, y0 + 0.05, zt, DARK)
    box(a, x0, y1 - 0.05, zt - 0.05, x1, y1, zt, DARK)
    box(a, x0, y0 + 0.05, zt - 0.05, x0 + 0.05, y1 - 0.05, zt, DARK)
    box(a, x1 - 0.05, y0 + 0.05, zt - 0.05, x1, y1 - 0.05, zt, DARK)
    nx, ny, nz = round((x1 - x0) / step), round((y1 - y0) / step), round(h / step)
    for k in range(1, nx):  # strings running N-S/vertical at each x: south and north sides, roof
        x = x0 + (x1 - x0) * k / nx
        if abs(x - mx) > 0.04:
            box(a, x - s, y0 + 0.019, z + 0.01, x + s, y0 + 0.031, zt - 0.04, NET)
            box(a, x - s, y1 - 0.031, z + 0.01, x + s, y1 - 0.019, zt - 0.04, NET)
        box(a, x - s, y0 + 0.04, zt - 0.031, x + s, y1 - 0.04, zt - 0.019, NET)
    for k in range(1, ny):  # at each y: west and east sides, roof (just below the N-S roof strings)
        y = y0 + (y1 - y0) * k / ny
        if abs(y - (y0 + y1) / 2) > 0.04:
            if not open_w:
                box(a, x0 + 0.019, y - s, z + 0.01, x0 + 0.031, y + s, zt - 0.04, NET)
            box(a, x1 - 0.031, y - s, z + 0.01, x1 - 0.019, y + s, zt - 0.04, NET)
        box(a, x0 + 0.04, y - s, zt - 0.045, x1 - 0.04, y + s, zt - 0.033, NET)
    for k in range(1, nz):  # horizontal strings, just outside the verticals
        hh = z + h * k / nz
        box(a, x0 + 0.04, y0 + 0.005, hh - s, x1 - 0.04, y0 + 0.017, hh + s, NET)
        box(a, x0 + 0.04, y1 - 0.017, hh - s, x1 - 0.04, y1 - 0.005, hh + s, NET)
        if not open_w:
            box(a, x0 + 0.005, y0 + 0.04, hh - s, x0 + 0.017, y1 - 0.04, hh + s, NET)
        box(a, x1 - 0.017, y0 + 0.04, hh - s, x1 - 0.005, y1 - 0.04, hh + s, NET)


def room_141_lab():
    """Room 141 SMART lab (F1) after the smartlab_potr141 interior sheet [E: tan carpet tile, metal workbenches with
    pegboard and bin racks, 3D-printer table, grey cubicles, whiteboard, robot pool beside a netted arena; Est: layout
    and sizes; pool and arena sizes from the SMART Lab facilities page (RA8 e); r03: arena in the NW corner with the
    pool beside it (RA10 c, commit b724f5c8)].
    12 workstations: 6 at two long desks under the west window triplets + 6 cubicles."""
    a = bucket("POTR_SP_Interior_F1_Room141_POTR_Lab", "Est")
    z = Z1
    carpet = bucket("POTR_SP_Interior_F1_Room141_Carpet", "E")
    # r03: room outline after the NW core re-trace (stair y 31.95-38.45, north walls y 35.3 / 34.2); r03c: east wall
    # x 31.4, corridor wall y 39.0
    for (x0, y0, x1, y1) in ((9.21, 22.59, 31.32, 31.87), (9.21, 31.87, 15.42, 34.12), (9.21, 34.12, 13.32, 35.22),
                             (18.38, 31.87, 31.32, 38.92)):
        quad_up(carpet, x0, y0, x1, y1, z + 0.004, TAN)
    for (y0d, y1d) in ((23.2, 25.9), (28.1, 30.8)):  # long desks under the two window triplets
        desk(a, 9.35, y0d, 10.05, y1d, z)
        for k in range(3):
            yc = y0d + 0.45 + k * (y1d - y0d - 0.9) / 2
            monitor(a, 9.55, yc, z, along_x=False)
            chair(a, 10.5, yc, z, (-1, 0))
    xs, ys = (12.9, 14.7, 16.5), (24.0, 25.8, 27.6, 29.4)  # six grey fabric cubicles, 1.4 m panels
    for y in ys:
        box(a, xs[0], y - 0.03, z, xs[2], y + 0.03, z + 1.4, CUB)
    for i in range(3):
        y0c, y1c, yc = ys[i] + 0.03, ys[i + 1] - 0.03, (ys[i] + ys[i + 1]) / 2
        box(a, xs[1] - 0.03, y0c, z, xs[1] + 0.03, y1c, z + 1.4, CUB)
        desk(a, 13.95, y0c, 14.67, y1c, z, top=SHELF)
        desk(a, 14.73, y0c, 15.45, y1c, z, top=SHELF)
        monitor(a, 14.5, yc, z, along_x=False)
        monitor(a, 14.9, yc, z, along_x=False)
        chair(a, 13.45, yc, z, (1, 0))
        chair(a, 15.95, yc, z, (-1, 0))
    box(a, 17.3, 22.575, z + 0.9, 20.9, 22.595, z + 2.1, WB)  # whiteboard on the south wall
    box(a, 17.28, 22.575, z + 2.1, 20.92, 22.6, z + 2.13, MGREY)
    box(a, 17.3, 22.575, z + 0.86, 20.9, 22.65, z + 0.9, MGREY)
    desk(a, 22.0, 22.62, 26.4, 23.32, z, top=SHELF)  # 3D-printer table
    for k in range(4):
        px = 22.25 + k * 1.05
        box(a, px, 22.72, z + 0.74, px + 0.5, 23.22, z + 0.8, DARK)
        for (ux, uy) in ((px, 22.72), (px + 0.46, 22.72), (px, 23.18), (px + 0.46, 23.18)):
            box(a, ux, uy, z + 0.8, ux + 0.04, uy + 0.04, z + 1.3, DARK)
        box(a, px, 22.72, z + 1.3, px + 0.5, 23.22, z + 1.34, DARK)
        box(a, px + 0.1, 22.82, z + 0.8, px + 0.4, 23.12, z + 0.81, MGREY)
    for (y0w, y1w) in ((23.3, 25.7), (26.0, 28.4), (28.7, 31.1)):  # workbenches along the east wall
        workbench(a, 30.6, y0w, 31.3, y1w, z, "E")  # r03c: east wall x 31.4
    workbench(a, 22.6, 30.6, 25.6, 31.5, z, "N")
    # r03 (RA10 c, commit b724f5c8: smartlab_potr141 sheet photos): the arena fills the NW corner (x 9.25-13.2,
    # y 30.9-35.15), open to the blank west wall with the pilaster screen inside it and the window desk outside its
    # south net; the pool sits between the arena's east net and the stair wall, a file cabinet and a whiteboard on
    # the back wall beyond it [E: arrangement; Est: fitted sizes - arena ~3.95 x 4.25 m vs 5.0 x 3.5 m on the
    # facilities page (same ~17 m2), pool 2.0 x 3.0 m]. Earlier r03 drafts had them at the east wall (x 24.9-30.8).
    box(a, 9.17, 31.7, z, 9.47, 32.2, z + CEIL_H, WALL)  # west-wall pilaster [M: plan y 31.7-32.2; Est: depth]
    box(a, 9.48, 31.45, z + 0.9, 9.49, 32.45, z + 2.2, WB)  # projection screen hung on the pilaster
    box(a, 9.47, 31.42, z + 2.2, 9.55, 32.48, z + 2.28, DARK)  # screen roller case
    # r04 (review_r03 item 8; E: smartlab sheet dronearena.png, a view from inside the net looking west with the three
    # windows, the window desk and the pilaster screen all under the net): the arena now spans y 28.0-33.6 (encloses
    # the northern window triplet y 28.55-30.37 and the pilaster) and x 9.25-12.75 (clear of the cubicles at x 12.9;
    # ~5.6 x 3.5 m vs 5.0 x 3.5 m on the facilities page, Est); finer, thinner dark mesh.
    netted_arena(a, 9.25, 28.0, 12.75, 33.6, z, step=0.057, s=0.0016, open_w=True)
    robot_pool(a, 13.35, 30.25, 15.33, 33.25, z)
    box(a, 13.6, 33.55, z, 14.05, 34.1, z + 1.33, MGREY)  # file cabinet on the back wall
    box(a, 14.25, 34.105, z + 0.9, 15.3, 34.125, z + 2.1, WB)  # whiteboard on the back wall
    box(a, 14.23, 34.1, z + 2.1, 15.32, 34.125, z + 2.13, MGREY)
    box(a, 14.25, 34.05, z + 0.86, 15.3, 34.125, z + 0.9, MGREY)
    for (x0w, x1w) in ((21.2, 24.2), (25.0, 28.0)):  # r03: NE part, workbenches on the corridor wall [Est]
        workbench(a, x0w, 38.2, x1w, 38.88, z, "N")
    for x in (21.5, 25.5, 29.5):
        workbench(a, x - 1.05, 33.3, x + 1.05, 34.0, z, "N")  # r03c: corridor wall y 39.0
    box(a, 17.2, 27.0, z + 0.71, 20.4, 29.0, z + 0.75, WOOD)
    for (lx, ly) in ((17.4, 27.2), (20.2, 27.2), (17.4, 28.8), (20.2, 28.8)):
        box(a, lx - 0.03, ly - 0.03, z, lx + 0.03, ly + 0.03, z + 0.71, MGREY)
    for x in (17.7, 18.8, 19.9):
        chair(a, x, 26.55, z, (0, 1), UR)
        chair(a, x, 29.45, z, (0, -1), UR)
    for x in (23.2, 24.1, 25.0):  # stools at the island workbench
        stool(a, x, 30.05, z)


def room_205_spine():
    """Back panel and reagent shelf behind the kept first-pass room 205 vignette (it had no wall behind it).
    r04 (review_r03 item 3): the r03 white 2.3 m panel (x 42.2-44.5) was wider than the casework and read as a
    partition slicing through it. The back is now a red-orange casework back exactly on the vignette's extents
    (x 42.326-44.376, top 7.105) with matching end panels and a cap, so the unit reads as one tall casework island."""
    a = bucket("POTR_SP_Interior_F2_Room205_Lab", "Est")
    x0, x1, yb, top = 42.326, 44.376, 10.2, 7.105
    box(a, x0, yb, Z2, x1, yb + 0.06, top, REDCAB)
    for (ea, eb) in ((x0 - 0.025, x0), (x1, x1 + 0.025)):
        box(a, ea, 9.462, Z2, eb, yb + 0.06, top, REDCAB)
    box(a, x0 - 0.025, 9.462, top, x1 + 0.025, yb + 0.06, top + 0.03, TOP)
    for (x0, y0, x1, y1) in ((39.0, 11.3, 44.0, 12.05), (45.0, 6.0, 48.2, 6.75), (45.0, 9.3, 48.2, 10.05)):  # r03c: x <= 48.2
        bench(a, x0, y0, x1, y1, Z2, shelf=True, cab=REDCAB)  # r03: red-orange casework (study2016 room 205 photos)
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
    for x, y in ((11.6, 0.2), (14.8, 0.2), (11.6, 5.1), (14.8, 5.1),
                 (11.6, 10.2), (14.8, 10.2), (23.0, 9.2), (22.0, 12.4),
                 (30.8, 16.6), (43.6, 16.8)):
        if ok("F1", (x - 1.1, y - 0.95, x + 1.1, y + 0.45)):
            bench(a, x - 1.1, y - 0.38, x + 1.1, y + 0.38, z, shelf=True)
            stool(a, x - 0.52, y - 0.75, z)
            stool(a, x + 0.52, y - 0.75, z)
    north = bucket("POTR_SP_Interior_F1_North_Room_Casework", "Est")
    for x, y in ((24.25, 44.2), (24.25, 49.9), (28.0, 49.8), (32.2, 50.4),
                 (36.2, 50.4), (40.3, 50.4), (40.3, 45.0)):
        if ok("F1", (x - 0.85, y - 0.45, x + 0.85, y + 0.45)):
            bench(north, x - 0.82, y - 0.41, x + 0.82, y + 0.41, z, shelf=True)
    for x in (43.0, 44.4):
        box(a, x, 13.6, z, x + 1.2, 14.2, z + 1.9, SHELF)


def central_rooms():
    """r04 (review_r03 item 8): furnish the central F2/F3 rooms that were empty in r03 [E: interior_layout.md 'lab
    benches in the labs, desks in the offices'; Est: layout]. A 3.2 x 3.0 m grid over the central blocks between the
    traced corridors; each spot gets a desk + chair + monitor (south blocks, offices) or a lab bench + two stools
    (north blocks, labs) when it fits inside the floor plate and clears every traced partition (int_b.WALLS).
    Room 205 and K.S. Fu are furnished separately and skipped."""
    bands = {"F2": [((5.6, 23.9), "office"), ((27.0, 38.8), "lab")],
             "F3": [((12.4, 23.9), "office"), ((27.0, 38.8), "lab")]}
    skip = {"F2": [(37.95, 5.2, 48.35, 14.7)], "F3": []}
    for lv, z in (("F2", Z2), ("F3", Z3)):
        a = bucket(f"POTR_SP_Interior_{lv}_Central_Rooms_Furniture", "Est")
        for (ya, yb), kind in bands[lv]:
            x = 22.6
            while x < 47.4:
                y = ya + 1.1
                while y + 0.45 < yb:
                    hw = 0.75 if kind == "office" else 1.25
                    fp = (x - hw, y - 1.05, x + hw, y + 0.42)
                    if not any(s[0] < fp[2] and fp[0] < s[2] and s[1] < fp[3] and fp[1] < s[3] for s in skip[lv]) \
                            and ok(lv, fp):
                        if kind == "office":
                            desk(a, x - 0.7, y - 0.35, x + 0.7, y + 0.35, z)
                            monitor(a, x, y + 0.15, z)
                            chair(a, x, y - 0.75, z, (0, 1))
                        else:
                            casework = REDCAB if lv == "F3" and 21.4 < x < 31.75 else CAB
                            bench(a, x - 1.2, y - 0.375, x + 1.2, y + 0.375, z,
                                  shelf=True, cab=casework)
                            for k in (-0.6, 0.6):
                                stool(a, x + k, y - 0.75, z)
                    y += 3.0
                x += 3.2


def waffle_ceilings():
    """r04: exposed grey two-way concrete waffle slab with suspended 2-lamp strip fluorescents in the rooms listed in
    int_b.WAFFLE [E: interior_layout.md, study2016 p. 242; Est: 0.9 m rib pitch, 0.15 m ribs, 0.33 m deep]. The soffit
    sits 3 mm under the tile ceiling plane so the tile is hidden; int_b leaves these rooms without troffers."""
    conc, lt = "POTR_SP_Concrete", "POTR_SP_Interior_StripLight"
    for lv, rooms in WAFFLE.items():
        zc = {"F1": Z1, "F2": Z2, "F3": Z3}[lv] + CEIL_H
        a = bucket(f"POTR_SP_Interior_{lv}_Waffle_Slab", "E")
        al = bucket(f"POTR_SP_Interior_{lv}_Waffle_Strip_Lights", "Est")
        for (rx0, ry0, rx1, ry1) in rooms:
            x0, y0, x1, y1 = rx0 + 0.08, ry0 + 0.08, rx1 - 0.08, ry1 - 0.08
            quad_down(a, x0, y0, x1, y1, zc - 0.003, conc)
            zr = zc - 0.33
            x = x0 + 0.45
            while x < x1 - 0.2:
                box(a, x - 0.075, y0, zr, x + 0.075, y1, zc - 0.006, conc)
                x += 0.9
            y = y0 + 0.45
            while y < y1 - 0.2:
                box(a, x0, y - 0.075, zr + 0.01, x1, y + 0.075, zc - 0.007, conc)
                y += 0.9
            y = y0 + 1.6
            while y < y1 - 1.0:
                xs = x0 + 1.0
                while xs + 2.4 < x1 - 0.6:
                    box(al, xs, y - 0.08, zc - 0.78, xs + 2.4, y + 0.08, zc - 0.72, lt)
                    for xr in (xs + 0.3, xs + 2.1):
                        box(al, xr - 0.008, y - 0.008, zc - 0.72, xr + 0.008, y + 0.008, zr, MGREY)
                    xs += 3.2
                y += 2.4


def build_int_c():
    perimeter()
    ks_fu_room()
    malott_commons()
    room_141_lab()
    room_205_spine()
    area_160()
    central_rooms()
    waffle_ceilings()
