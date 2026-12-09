"""Classrooms, Hiler Theater (1055), Library Stacks, Stair Towers, and Restroom Cores for WALC."""
import math
from mathutils import Vector
from .walc_geom import (
    LB, L1, L2, L3, TOP, FLOOR_T,
    GROUND, UPPER, R,
    seg_frame, wall, inside, strut, grid, clamp_box,
)
from .walc_interior_atrium import office_chair_3d, reading_chair_3d

FURN_POLY = None


def indoors(cx, cy, m=0.75):
    if FURN_POLY is None:
        return True
    pts = [(cx, cy)]
    for k in range(8):
        a = 2 * math.pi * k / 8.0
        pts.append((cx + m * math.cos(a), cy + m * math.sin(a)))
    return all(inside(p, FURN_POLY) for p in pts)


def round_table(mb, cx, cy, z, seats=6, r=0.80):
    if not indoors(cx, cy, r + 1.15):
        return
    mb.cyl("table", cx, cy, r, z + 0.72, z + 0.76, n=16)
    mb.cyl("steel", cx, cy, 0.06, z, z + 0.72, n=10, cap=False)
    for k in range(seats):
        a = 2 * math.pi * k / seats
        px, py = cx + math.cos(a) * (r + 0.45), cy + math.sin(a) * (r + 0.45)
        if indoors(px, py, 0.75):
            office_chair_3d(mb, px, py, z, a + math.pi)


def rect_table(mb, cx, cy, z, lx, ly, mat="table", chairs=True):
    pad = max(lx, ly) / 2 + (1.15 if chairs else 0.75)
    if not indoors(cx, cy, pad):
        return
    mb.abox(mat, cx - lx / 2, cx + lx / 2, cy - ly / 2, cy + ly / 2, z + 0.72, z + 0.76)
    for sx in (-1, 1):
        for sy in (-1, 1):
            px = cx + sx * (lx / 2 - 0.08)
            py = cy + sy * (ly / 2 - 0.08)
            mb.abox("steel", px - 0.025, px + 0.025, py - 0.025, py + 0.025, z, z + 0.72)
    if chairs:
        if lx >= ly:
            n = max(1, int(lx / 0.80))
            for k in range(n):
                xx = cx - lx / 2 + (k + 0.5) * lx / n
                if indoors(xx, cy - ly / 2 - 0.42, 0.75):
                    office_chair_3d(mb, xx, cy - ly / 2 - 0.42, z, math.pi / 2)
                if indoors(xx, cy + ly / 2 + 0.42, 0.75):
                    office_chair_3d(mb, xx, cy + ly / 2 + 0.42, z, -math.pi / 2)
        else:
            n = max(1, int(ly / 0.80))
            for k in range(n):
                yy = cy - ly / 2 + (k + 0.5) * ly / n
                if indoors(cx - lx / 2 - 0.42, yy, 0.75):
                    office_chair_3d(mb, cx - lx / 2 - 0.42, yy, z, 0.0)
                if indoors(cx + lx / 2 + 0.42, yy, 0.75):
                    office_chair_3d(mb, cx + lx / 2 + 0.42, yy, z, math.pi)


def room_walls(mb, box, z0, z1, glass=False, doors=1, skip_ext=True, skip_west=False):
    """Interior partition walls clipped cleanly inside exterior shell, using crystal-clear intglass."""
    x0, x1, y0, y1 = box
    poly = UPPER if z0 >= L2 else GROUND
    edges = [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]
    for ei, (a, b) in enumerate(edges):
        if skip_west and ei == 3:
            continue
        A, B = Vector(a), Vector(b)
        mid = (A + B) / 2
        if skip_ext and (
            not inside((mid.x + 0.9, mid.y), poly) or not inside((mid.x - 0.9, mid.y), poly)
            or not inside((mid.x, mid.y + 0.9), poly) or not inside((mid.x, mid.y - 0.9), poly)
        ):
            continue
        if skip_ext:
            L0 = (B - A).length
            d = (B - A) / L0
            nrm = Vector((-d.y, d.x))
            ok = [
                all(inside(tuple(A + d * s + v), poly) for v in (nrm * 0.5, -nrm * 0.5, d * 0.5, -d * 0.5))
                for s in [L0 * i / 40 for i in range(41)]
            ]
            best, cur = (0, -1), None
            for i, f in enumerate(ok):
                if f and cur is None:
                    cur = i
                if (not f or i == 40) and cur is not None:
                    e = i if f else i - 1
                    if e - cur > best[1] - best[0]:
                        best = (cur, e)
                    cur = None
            if best[1] <= best[0]:
                continue
            A, B = A + d * (L0 * best[0] / 40), A + d * (L0 * best[1] / 40)
        _, t, n, L = seg_frame(A, B)
        h = z1 - z0
        door = doors and L > 4.0
        if glass and door:
            ops = [
                (0.10, L / 2 - 1.0, 0.0, h - 0.35, "win"),
                (L / 2 - 0.90, L / 2 + 0.90, 0.0, 2.40, "door"),
                (L / 2 + 1.0, L - 0.10, 0.0, h - 0.35, "win"),
            ]
        elif glass:
            ops = [(0.10, L - 0.10, 0.0, h - 0.35, "win")]
        elif door:
            ops = [(L / 2 - 0.90, L / 2 + 0.90, 0.0, 2.40, "door")]
        else:
            ops = []
        ops = [(o[0], o[1], z0 + o[2], z0 + o[3], o[4]) for o in ops]
        wall(mb, A, B, z0, z1, 0.15, ops, mat="white", inset=0.07, mull=1.45, frame="steel", glass_mat="intglass")


def lights(mb, box, z):
    x0, x1, y0, y1 = box
    nx, ny = max(1, int((x1 - x0) / 3.8)), max(1, int((y1 - y0) / 3.8))
    for i in range(nx):
        for j in range(ny):
            cx = x0 + (i + 0.5) * (x1 - x0) / nx
            cy = y0 + (j + 0.5) * (y1 - y0) / ny
            if not indoors(cx, cy, 1.2):
                continue
            mb.abox("light", cx - 0.14, cx + 0.14, cy - 0.95, cy + 0.95, z - 0.05, z)


def tiered_arcs(mb, box, z, front, rows, rise, seats_mat="table", theatre=False):
    """Curved tiered rows on SOLID stepped riser tiers down to base slab z (zero floating slabs in section!)."""
    x0, x1, y0, y1 = box
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    dirs = {"w": Vector((-1, 0)), "e": Vector((1, 0)), "s": Vector((0, -1)), "n": Vector((0, 1))}
    f = dirs[front]
    depth = (x1 - x0) if abs(f.x) > 0.5 else (y1 - y0)
    width = (y1 - y0) if abs(f.x) > 0.5 else (x1 - x0)
    C = Vector((cx, cy)) + f * (depth / 2 + width * 0.6)
    r0 = (C - (Vector((cx, cy)) + f * (depth / 2 - (3.5 if not theatre else 4.2)))).length
    step = (depth - (5.0 if not theatre else 5.5)) / rows
    half = math.asin(min(0.95, (width / 2 - 1.1) / (r0 + rows * step)))
    base = math.atan2(-f.y, -f.x)

    for i in range(rows):
        r = r0 + (i + 0.5) * step
        zr = z + (i + 1) * rise
        a0, a1 = base - half, base + half
        nseg = 14
        for k in range(nseg):
            u0 = a0 + (a1 - a0) * k / nseg
            u1 = a0 + (a1 - a0) * (k + 1) / nseg
            p0 = C + Vector((math.cos(u0), math.sin(u0))) * (r - step / 2)
            p1 = C + Vector((math.cos(u1), math.sin(u1))) * (r - step / 2)
            p2 = C + Vector((math.cos(u1), math.sin(u1))) * (r + step / 2)
            p3 = C + Vector((math.cos(u0), math.sin(u0))) * (r + step / 2)
            # Solid stepped riser block from floor z up to zr (top, front riser, back wall, side caps!)
            mb.poly("carpet", [(p0.x, p0.y, zr), (p1.x, p1.y, zr), (p2.x, p2.y, zr), (p3.x, p3.y, zr)])
            mb.poly("slab", [(p0.x, p0.y, z), (p1.x, p1.y, z), (p1.x, p1.y, zr), (p0.x, p0.y, zr)])
            mb.poly("slab", [(p2.x, p2.y, z), (p3.x, p3.y, z), (p3.x, p3.y, zr), (p2.x, p2.y, zr)])
            if k == 0:
                mb.poly("slab", [(p3.x, p3.y, z), (p0.x, p0.y, z), (p0.x, p0.y, zr), (p3.x, p3.y, zr)])
            if k == nseg - 1:
                mb.poly("slab", [(p1.x, p1.y, z), (p2.x, p2.y, z), (p2.x, p2.y, zr), (p1.x, p1.y, zr)])

        n = int((a1 - a0) * r / (0.60 if theatre else 0.78))
        for k in range(n):
            # Leave two clean radial aisles in Hiler Theater (turner_005.jpg)
            if theatre and n > 12 and (abs(k - n * 0.30) < 1.1 or abs(k - n * 0.70) < 1.1):
                continue
            a = a0 + (a1 - a0) * (k + 0.5) / n
            p = C + Vector((math.cos(a), math.sin(a))) * r
            face = a + math.pi
            d = Vector((math.cos(face), math.sin(face)))
            q = Vector((-d.y, d.x))
            if theatre:
                o = p - d * 0.25 - q * 0.26
                mb.box("seat", o, d, q, 0.48, 0.52, zr + 0.40, zr + 0.48)
                mb.box("seat", o - d * 0.03, d, q, 0.09, 0.52, zr + 0.42, zr + 0.98)
                # Warm wood aisle end-panels & armrests (turner_005.jpg)
                mb.box("wood", o, d, q, 0.48, 0.055, zr, zr + 0.64)
                mb.box("wood", o + q * 0.465, d, q, 0.48, 0.055, zr, zr + 0.64)
            else:
                mb.box(seats_mat, p + d * 0.45 - q * 0.37, d, q, 0.50, 0.74, zr + 0.72, zr + 0.76)
                mb.box("steel", p + d * 0.68 - q * 0.03, d, q, 0.06, 0.06, zr, zr + 0.72)
                office_chair_3d(mb, p.x, p.y, zr, face)


def build_hiler_theater(mb, box, z):
    """Hiler Theater 1055 (turner_005.jpg): pleated golden stage curtain, recessed black coffered ceiling under L2
    with bright linear white LED strips + projectors, acoustic beige/charcoal side panels, AV lectern, & tiered seats."""
    x0, x1, y0, y1 = box
    # Clamp ceiling cleanly below L2 slab (Z = L2 - FLOOR_T = 5.15) and strictly inside SW canted bay walls!
    z_ceil = L2 - FLOOR_T - 0.32  # 4.83 m white acoustic ceiling bays; black coffers rise to 5.12 m
    tiered_arcs(mb, (x0, x1, y0 + 5.6, y1), z, "s", 13, 0.14, theatre=True)

    # Warm wood performance stage deck + front fascia inside SW bay (strictly inside canted bay walls)
    z_st = z + 0.85
    mb.abox("tablewood", -11.4, -0.6, -43.2, -37.2, z, z_st)
    mb.abox("wood", -11.45, -0.55, -37.3, -37.1, z, z_st + 0.04)

    # Clean warm-beige proscenium flanking walls strictly inside exterior wall line (covers corner step cleanly, zero protrusion!)
    mb.abox("theater_wall", max(x0, -16.10), -10.8, -39.22, -38.95, z, z_ceil + 0.30)
    mb.abox("theater_wall", -0.8, min(x1, 3.30), -39.22, -38.95, z, z_ceil + 0.30)
    mb.abox("theater_wall", -10.6, -1.0, -43.45, -43.10, z, z_ceil + 0.30)
    # Dark charcoal blackout shades behind L1 SW canted-bay glass so zero exterior sunlight leaks onto stage!
    for (A_b, B_b) in (((-15.1, -39.6), (-10.7, -43.9)), ((-10.7, -43.9), (-1.0, -43.8)), ((-1.0, -43.8), (3.4, -39.6))):
        A2, t2, n2, L2_b = seg_frame(A_b, B_b)
        mb.box("acoustic", A2 - n2 * 0.16, t2, -n2, L2_b, 0.08, z, z_ceil + 0.28)

    # Smooth-shaded PLEATED golden-amber stage curtain (56 vertical folds + pleated upper proscenium valance!)
    cx0, cx1 = -10.8, -0.8
    cy_base = -42.45
    n_pleats = 56
    dx = (cx1 - cx0) / n_pleats
    for k in range(n_pleats):
        xa = cx0 + k * dx
        xb = xa + dx
        ya = cy_base + 0.14 * math.sin(k * math.pi * 0.85)
        yb = cy_base + 0.14 * math.sin((k + 1) * math.pi * 0.85)
        mb.poly("curtain", [(xa, ya, z_st), (xb, yb, z_st), (xb, yb, z_ceil - 0.05), (xa, ya, z_ceil - 0.05)], smooth=True)
        mb.poly("curtain", [(xa, ya + 0.22, z_ceil - 0.55), (xb, yb + 0.22, z_ceil - 0.55),
                            (xb, yb + 0.22, z_ceil + 0.04), (xa, ya + 0.22, z_ceil + 0.04)], smooth=True)
    # Framing side wing drapes + warm stage wash light bar behind valance
    for sx in (cx0 - 0.10, cx1 - 0.45):
        mb.abox("curtain", sx, sx + 0.52, -39.4, -39.0, z_st, z_ceil + 0.02)
    mb.abox("theater_led", cx0 + 0.4, cx1 - 0.4, -41.9, -41.7, z_ceil - 0.06, z_ceil + 0.01)

    # AV wooden/charcoal lectern/podium on stage left (turner_005.jpg)
    lx, ly = -12.4, -37.6
    mb.abox("acoustic", lx - 0.65, lx + 0.65, ly - 0.35, ly + 0.35, z, z + 1.05)
    mb.abox("tablewood", lx - 0.72, lx + 0.72, ly - 0.42, ly + 0.42, z + 1.05, z + 1.12)
    mb.abox("monitor", lx - 0.26, lx + 0.26, ly - 0.05, ly + 0.02, z + 1.12, z + 1.44)

    # Warm beige walls + vertical charcoal acoustic panels along east & west theater walls (turner_005.jpg)
    y_ceil_n = min(y1 - 0.15, -19.0)
    for wx, side_n in ((x0 + 0.12, 1), (x1 - 0.12, -1)):
        mb.abox("theater_wall", wx - 0.06, wx + 0.06, -39.2, y_ceil_n, z, z_ceil + 0.28)
        for py in (-36.5, -33.2, -29.9, -26.6, -23.3):
            mb.abox("acoustic", wx + side_n * 0.04, wx + side_n * 0.14, py - 1.1, py + 1.1, z + 1.0, z_ceil - 0.25)
            mb.abox("wood", wx + side_n * 0.03, wx + side_n * 0.16, py - 1.18, py - 1.10, z + 1.0, z_ceil - 0.25)
            mb.abox("wood", wx + side_n * 0.03, wx + side_n * 0.16, py + 1.10, py + 1.18, z + 1.0, z_ceil - 0.25)

    # Brightly lit coffered ceiling strictly inside Y = -39.1..-19.0 (zero SW bay or north corner protrusion!):
    y_ceil_n = min(y1 - 0.15, -19.0)
    mb.abox("eave", x0 + 0.1, x1 - 0.1, -39.1, y_ceil_n, z_ceil + 0.24, z_ceil + 0.30)
    x_strips = [(x0 + 0.15, x0 + 5.2), (x0 + 7.2, x1 - 7.2), (x1 - 5.2, x1 - 0.15)]
    for (xa, xb) in x_strips:
        mb.abox("white", xa, xb, -39.05, y_ceil_n, z_ceil, z_ceil + 0.06)
        mb.abox("eave", xa - 0.04, xa + 0.04, -39.05, y_ceil_n, z_ceil, z_ceil + 0.26)
        mb.abox("eave", xb - 0.04, xb + 0.04, -39.05, y_ceil_n, z_ceil, z_ceil + 0.26)
    # Bright linear white LED strip fixtures across the white ceiling panels & black coffers (turner_005.jpg)
    for ly_led in (-37.8, -34.6, -31.4, -28.2, -25.0, -21.8):
        for (xa, xb) in ((x0 + 1.0, x0 + 4.4), (x0 + 7.8, x1 - 7.8), (x1 - 4.4, x1 - 1.0)):
            mb.abox("theater_led", xa, xb, ly_led - 0.09, ly_led + 0.09, z_ceil - 0.04, z_ceil + 0.01)
    # 3 ceiling-mounted AV projectors hanging cleanly from black coffers
    for px in (-8.2, -5.8, -3.4):
        mb.cyl("steel", px, -31.5, 0.028, z_ceil - 0.35, z_ceil + 0.24, n=8)
        mb.abox("elev_dark", px - 0.34, px + 0.34, -31.85, -31.15, z_ceil - 0.52, z_ceil - 0.30)


def stacks(mb, box, z, along="x", gap=1.65):
    x0, x1, y0, y1 = box
    if along == "x":
        y = y0 + 1.5
        while y < y1 - 1.5:
            mb.abox("wood", x0 + 1.2, x1 - 4.5, y - 0.28, y + 0.28, z, z + 2.25)
            mb.abox("books", x0 + 1.25, x1 - 4.55, y - 0.31, y + 0.31, z + 0.18, z + 2.12)
            y += gap
        for (cx, cy) in grid((x1 - 4.2, x1 - 0.6, y0, y1), 1.8, 3.0, 0.8):
            rect_table(mb, cx, cy, z, 1.4, 2.4, mat="tablewood")


def stair_tower(mb, box, zb, zt):
    x0, x1, y0, y1 = box
    room_walls(mb, box, zb, zt, doors=1)
    levels = [LB, L1, L2, L3]
    long_x = (x1 - x0) >= (y1 - y0)
    for za, zb2 in zip(levels, levels[1:]):
        if za < zb - 0.01:
            continue
        mid = (za + zb2) / 2
        n = 14
        for side, (s0, s1) in enumerate(((za, mid), (mid, zb2))):
            for k in range(n):
                f = k / n
                if long_x:
                    xx = x0 + 2.0 + (x1 - x0 - 4.0) * (f if side == 0 else 1 - f)
                    yy0, yy1 = (y0 + 0.3, (y0 + y1) / 2 - 0.1) if side == 0 else ((y0 + y1) / 2 + 0.1, y1 - 0.3)
                    mb.abox("slab", xx, xx + (x1 - x0 - 4.0) / n, yy0, yy1, s0 + (s1 - s0) * f, s0 + (s1 - s0) * (f + 1 / n))
                else:
                    yy = y0 + 2.0 + (y1 - y0 - 4.0) * (f if side == 0 else 1 - f)
                    xx0, xx1 = (x0 + 0.3, (x0 + x1) / 2 - 0.1) if side == 0 else ((x0 + x1) / 2 + 0.1, x1 - 0.3)
                    mb.abox("slab", xx0, xx1, yy, yy + (y1 - y0 - 4.0) / n, s0 + (s1 - s0) * f, s0 + (s1 - s0) * (f + 1 / n))
        if long_x:
            mb.abox("slab", x1 - 2.0, x1 - 0.3, y0 + 0.3, y1 - 0.3, mid - 0.2, mid)
        else:
            mb.abox("slab", x0 + 0.3, x1 - 0.3, y1 - 2.0, y1 - 0.3, mid - 0.2, mid)


# Official furnished plan room schedule (WALC_Classroom_FloorPlans.pdf registered to GIS FID 906)
ROOMS = {
    L1: [
        ("1121", R(165, 385, 210, 355), "round"),
        ("1132", R(160, 385, 385, 650), "arcs_s"),
        ("1087", R(165, 390, 655, 885), "round"),
        ("1018", R(540, 830, 205, 460), "lecture_w"),
        ("1055", R(890, 1190, 620, 860), "theatre"),
        ("core_n1", R(195, 360, 660, 725), "restroom"),
        ("core_s1", R(920, 1140, 380, 610), "restroom"),
        ("offices_e1", R(1000, 1140, 205, 330), "office"),
    ],
    L2: [
        ("2121", R(140, 255, 195, 330), "rows"),
        ("2127", R(255, 360, 195, 330), "rows"),
        ("2124", R(200, 360, 370, 490), "round"),
        ("2088", R(200, 360, 490, 640), "rows"),
        ("2087", R(140, 370, 655, 865), "tablet"),
        ("stacks", R(450, 900, 330, 488), "stacks"),
        ("2051", R(890, 1080, 700, 860), "round"),
        ("2007", R(980, 1140, 185, 380), "tablet"),
        ("core_s2", R(920, 1140, 380, 600), "restroom"),
        ("offices_s2", R(1080, 1190, 600, 860), "office"),
    ],
    L3: [
        ("3121", R(150, 265, 205, 345), "rows"),
        ("3127", R(265, 380, 205, 345), "rows"),
        ("3122", R(185, 340, 385, 515), "round"),
        ("3132", R(340, 500, 385, 488), "rows"),
        ("3138", R(500, 620, 385, 488), "rows"),
        ("3148", R(620, 745, 385, 488), "rows"),
        ("3154", R(745, 905, 385, 488), "rows"),
        ("3090", R(185, 340, 515, 625), "rows"),
        ("3084", R(340, 470, 515, 625), "rows"),
        ("pods", R(470, 900, 625, 690), "pods"),
        ("3087", R(150, 380, 655, 890), "tablet"),
        ("offices_s3", R(905, 1190, 205, 600), "office"),
        ("core_s3", R(920, 1140, 380, 600), "restroom"),
    ],
    LB: [
        ("B093", R(215, 475, 400, 520, dx=40), "round"),
        ("B091", R(215, 475, 520, 640, dx=40), "round"),
        ("B074", R(525, 660, 285, 500, dx=40), "round"),
        ("B066", R(660, 785, 285, 500, dx=40), "rows"),
        ("B058", R(785, 935, 285, 500, dx=40), "round"),
        ("commons", R(520, 935, 545, 690, dx=40), "study"),
        ("mech_n", R(190, 520, 645, 875, dx=40), "core"),
        ("mech_s", R(990, 1190, 235, 880, dx=40), "core"),
    ],
}
STAIRS = [R(390, 475, 210, 355), R(390, 475, 725, 855), R(895, 985, 205, 355)]


def furnish_room(mb, name, kind, box, z, h):
    x0, x1, y0, y1 = box
    if kind == "round":
        for (cx, cy) in grid(box, 3.6, 3.6):
            round_table(mb, cx, cy, z)
    elif kind == "rows":
        for (cx, cy) in grid(box, 3.2, 2.5):
            rect_table(mb, cx, cy, z, 1.6, 0.72)
    elif kind == "tablet":
        for (cx, cy) in grid(box, 0.95, 1.15, 1.6):
            if indoors(cx, cy, 0.75):
                office_chair_3d(mb, cx, cy, z, -math.pi / 2)
                mb.abox("table", cx - 0.24, cx + 0.16, cy - 0.34, cy - 0.06, z + 0.70, z + 0.73)
    elif kind == "study":
        for (cx, cy) in grid(box, 4.0, 3.2):
            rect_table(mb, cx, cy, z, 2.4, 1.0)
    elif kind == "office":
        for (cx, cy) in grid(box, 3.2, 3.2):
            rect_table(mb, cx, cy, z, 1.6, 0.8, chairs=False)
            if indoors(cx, cy - 0.8, 0.75):
                office_chair_3d(mb, cx, cy - 0.8, z, math.pi / 2)
    elif kind == "restroom":
        # Restroom stalls + vanity counter
        mb.abox("stone", x0 + 0.4, x0 + 1.0, y0 + 1.0, y1 - 1.0, z + 0.82, z + 0.90)
        for k in range(min(4, max(1, int((y1 - y0 - 2.0) / 1.5)))):
            yy = y0 + 1.2 + k * 1.5
            mb.abox("elev_dark", x1 - 2.2, x1 - 0.2, yy, yy + 0.06, z + 0.25, z + 2.1)
    elif kind == "pods":
        # L3 Glass-walled study pods (turner_004.jpg) with clear glass walls, frames, tables, chairs, monitors & bright LED troffers
        n = max(1, int((y1 - y0) / 4.2))
        for k in range(n):
            yy0 = y0 + k * (y1 - y0) / n
            yy1 = yy0 + (y1 - y0) / n
            room_walls(mb, (x0, x1, yy0, yy1), z, z + h, glass=True, doors=1, skip_ext=False)
            ym = (yy0 + yy1) / 2.0
            xm = (x0 + x1) / 2.0
            rect_table(mb, xm, ym, z, 1.5, 1.0)
            mb.abox("monitor", x0 + 0.16, x0 + 0.22, ym - 0.45, ym + 0.45, z + 1.15, z + 1.72)
            # Crisp linear white LED ceiling troffers inside each glass study pod (turner_004.jpg)
            mb.abox("theater_led", xm - 0.95, xm + 0.95, ym - 0.14, ym + 0.14, z + h - 0.06, z + h - 0.01)
            mb.abox("theater_led", xm - 0.75, xm + 0.75, ym - 1.05, ym - 0.88, z + h - 0.06, z + h - 0.01)
            mb.abox("theater_led", xm - 0.75, xm + 0.75, ym + 0.88, ym + 1.05, z + h - 0.06, z + h - 0.01)
    elif kind == "stacks":
        stacks(mb, box, z)
    elif kind == "arcs_s":
        tiered_arcs(mb, box, z, "s", 3, 0.40)
    elif kind == "lecture_w":
        tiered_arcs(mb, box, z, "w", 4, 0.45)
    elif kind == "theatre":
        build_hiler_theater(mb, box, z)

    if kind in ("rows", "round", "study"):
        sx = (x1 - 0.34) if name in ("3132", "3138", "3148", "3154") else (x0 + 0.28)
        mb.abox("screen", sx, sx + 0.06, (y0 + y1) / 2 - 2.0, (y0 + y1) / 2 + 2.0, z + 1.2, z + 3.0)


def build_rooms_and_stairs(mb):
    global FURN_POLY
    heights = {LB: L1 - FLOOR_T, L1: L2 - FLOOR_T, L2: L3 - FLOOR_T, L3: TOP - 0.30}
    for z, rooms in ROOMS.items():
        FURN_POLY = UPPER if z >= L2 else GROUND
        for (name, box, kind) in rooms:
            box = clamp_box(box, FURN_POLY)
            if kind not in ("pods", "theatre"):
                # Keep east atrium glass open into L2 stacks and L3 classrooms (3132..3154) with ZERO duplicate west walls!
                atrium_east = name in ("stacks", "3132", "3138", "3148", "3154")
                use_glass = kind in ("stacks", "study") or atrium_east
                room_walls(mb, box, z, heights[z], glass=use_glass, skip_west=atrium_east)
            furnish_room(mb, name, kind, box, z, heights[z] - z)
            if kind != "theatre":
                lights(mb, box, heights[z])
    for box in STAIRS:
        stair_tower(mb, box, LB, TOP - 0.30)
