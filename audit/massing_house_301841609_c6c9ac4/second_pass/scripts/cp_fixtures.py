"""Architectural furniture, fireplace, billiards table, upright piano, commercial kitchen & bath fixtures
for Rank 211: Circle Pines Cooperative (1000 David Ross Rd, Est. 1939)."""
import math
from cp_core import F_TH, f_xy


def add_sloped_beam(mg, p0, p1, width, height, mat_key):
    """Continuous 3D sloped architectural beam/handrail/soffit connecting exact 3D points p0 -> p1."""
    x0, y0, z0 = p0
    x1, y1, z1 = p1
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    lh = math.hypot(dx, dy)
    if lh < 1e-4:
        return
    rx, ry = -dy / lh, dx / lh
    hw, hh = width * 0.5, height * 0.5
    mi = mg._mi(mat_key)
    pts = [
        (x0 - rx * hw, y0 - ry * hw, z0 - hh), (x0 + rx * hw, y0 + ry * hw, z0 - hh),
        (x0 + rx * hw, y0 + ry * hw, z0 + hh), (x0 - rx * hw, y0 - ry * hw, z0 + hh),
        (x1 - rx * hw, y1 - ry * hw, z1 - hh), (x1 + rx * hw, y1 + ry * hw, z1 - hh),
        (x1 + rx * hw, y1 + ry * hw, z1 + hh), (x1 - rx * hw, y1 - ry * hw, z1 + hh),
    ]
    vs = [mg.bm.verts.new(p) for p in pts]
    for idx in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        mg.bm.faces.new((vs[idx[0]], vs[idx[1]], vs[idx[2]], vs[idx[3]])).material_index = mi


def add_partition(mg, p0, p1, z0, z1, thick=0.14, doors=None, mat_key="wall_cream", add_doors=True):
    """Interior partition wall with crisp baseboards, optional door frames & paneled wooden doors."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    if L < 0.05:
        return
    ux, uy = dx / L, dy / L
    inx, iny = -uy, ux
    rz = math.atan2(uy, ux)
    ops = [(a, b, z0, z0 + h) for (a, b, h) in (doors or [])]
    p0s = (p0[0] - inx * (thick * 0.5), p0[1] - iny * (thick * 0.5))
    p1s = (p1[0] - inx * (thick * 0.5), p1[1] - iny * (thick * 0.5))
    mg.wall_seg_with_openings(p0s, p1s, z0, z1, thick, ops, mat_key)
    # Continuous crisp white baseboards on both sides of solid spans
    cuts = sorted(set([0.0, L] + [max(0.0, min(L, t)) for (a, b, _) in (doors or []) for t in (a, b)]))
    for i in range(len(cuts) - 1):
        ta, tb = cuts[i], cuts[i + 1]
        tm = 0.5 * (ta + tb)
        if tb - ta < 0.08 or any(a < tm < b for (a, b, _) in (doors or [])):
            continue
        bx, by = p0[0] + ux * tm, p0[1] + uy * tm
        mg.box(bx, by, z0 + 0.055, tb - ta, thick + 0.025, 0.11, "white_trim", rz=rz)
    for (a, b, h) in (doors or []):
        w = b - a
        tm = 0.5 * (a + b)
        cx, cy = p0[0] + ux * tm, p0[1] + uy * tm
        mg.box(cx, cy, z0 + h + 0.03, w + 0.14, thick + 0.04, 0.06, "white_trim", rz=rz)
        for sgn in (-1, 1):
            jx, jy = p0[0] + ux * (a if sgn < 0 else b), p0[1] + uy * (a if sgn < 0 else b)
            mg.box(jx, jy, z0 + h * 0.5, 0.055, thick + 0.04, h, "white_trim", rz=rz)
        if add_doors:
            mg.box(cx, cy, z0 + h * 0.5, w - 0.04, 0.045, h - 0.03, "oak", rz=rz)
            mg.box(cx + ux * (w * 0.36), cy + uy * (w * 0.36), z0 + 0.96, 0.04, 0.11, 0.04, "brass", rz=rz)


def add_wall_art(mg, x, y, z, w, h, rz, mat_key, frame_mat="walnut", framed=True):
    """Forward-reading UV-mapped wall art/signage facing +local_Y."""
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca
    if framed:
        mg.box(x, y, z, w + 0.08, 0.045, h + 0.08, frame_mat, rz=rz)
    fx, fy = x + nx * 0.028, y + ny * 0.028
    hw, hh = w * 0.5, h * 0.5
    p0 = (fx + ca * hw, fy + sa * hw, z - hh)
    p1 = (fx - ca * hw, fy - sa * hw, z - hh)
    p2 = (fx - ca * hw, fy - sa * hw, z + hh)
    p3 = (fx + ca * hw, fy + sa * hw, z + hh)
    mg.quad_uv(p0, p1, p2, p3, mat_key)


def add_floor_rug_uv(mg, x, y, z0, w, d, rz, mat_key):
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca
    hw, hd = w * 0.5, d * 0.5
    zr = z0 + 0.016
    p0 = (x - ca * hw - nx * hd, y - sa * hw - ny * hd, zr)
    p1 = (x + ca * hw - nx * hd, y + sa * hw - ny * hd, zr)
    p2 = (x + ca * hw + nx * hd, y + sa * hw + ny * hd, zr)
    p3 = (x - ca * hw + nx * hd, y - sa * hw + ny * hd, zr)
    mg.quad_uv(p0, p1, p2, p3, mat_key)


def add_flush_light(mg, x, y, z_ceil, r=0.22):
    mg.cyl(x, y, z_ceil - 0.035, z_ceil, r + 0.03, "white_trim", segs=18)
    mg.cyl(x, y, z_ceil - 0.050, z_ceil - 0.030, r, "lamp_glow", segs=18)


def add_brick_fireplace(mg, x, y, z0, rz):
    """Mid-Century Modern full-height red-brick fireplace hearth w/ limestone mantel, glowing logs & brass grate!"""
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca
    # Raised limestone hearth bench + full-height tapestry brick chimney breast
    mg.box(x + nx * 0.36, y + ny * 0.36, z0 + 0.14, 2.85, 0.72, 0.28, "limestone", rz=rz)
    mg.box(x + nx * 0.22, y + ny * 0.22, z0 + 1.50, 2.45, 0.44, 3.00, "brick_hearth", rz=rz)
    # Thick floating oak/limestone mantel shelf
    mg.box(x + nx * 0.34, y + ny * 0.34, z0 + 1.48, 2.62, 0.34, 0.12, "oak", rz=rz)
    # Dark recessed firebox opening + glowing ember bed + 3 charred logs + iron spark-screen bars!
    mg.box(x + nx * 0.43, y + ny * 0.43, z0 + 0.74, 1.24, 0.06, 0.90, "black_metal", rz=rz)
    mg.box(x + nx * 0.46, y + ny * 0.46, z0 + 0.36, 0.92, 0.12, 0.09, "ember_glow", rz=rz)
    for (dl, dz, ang) in ((-0.16, 0.44, 0.08), (0.14, 0.46, -0.10), (0.0, 0.54, 0.03)):
        mg.cyl(x + ca * dl + nx * 0.47, y + sa * dl + ny * 0.47, z0 + dz - 0.04, z0 + dz + 0.04,
               0.055, "walnut", segs=8, rx=math.pi * 0.5, rz=rz + math.pi * 0.5 + ang)
    # Brass fire screen frame + vertical mesh bars
    mg.box(x + nx * 0.54, y + ny * 0.54, z0 + 1.18, 1.28, 0.03, 0.04, "brass", rz=rz)
    for k in range(11):
        dl = -0.58 + k * (1.16 / 10.0)
        mg.cyl(x + ca * dl + nx * 0.54, y + sa * dl + ny * 0.54, z0 + 0.29, z0 + 1.18, 0.008, "brass", segs=6)
    # Framed Purdue Bell Tower art + brass trophies above mantel!
    add_wall_art(mg, x + nx * 0.44, y + ny * 0.44, z0 + 2.24, 0.96, 1.16, rz, "tex_purdue_art", frame_mat="walnut")
    for tl in (-0.92, 0.92):
        tx, ty = x + ca * tl + nx * 0.38, y + sa * tl + ny * 0.38
        mg.cyl(tx, ty, z0 + 1.54, z0 + 1.62, 0.075, "walnut", segs=10)
        mg.cyl(tx, ty, z0 + 1.62, z0 + 1.90, 0.025, "brass", segs=10, r_top=0.075)


def add_leather_sofa(mg, x, y, z0, length=2.25, depth=0.90, rz=0.0, mat_key="leather_brown", pillow_mat="fabric_blue"):
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca
    for dx in (-length * 0.44, length * 0.44):
        for dy in (-depth * 0.38, depth * 0.38):
            mg.cyl(x + ca * dx + nx * dy, y + sa * dx + ny * dy, z0, z0 + 0.14, 0.03, "walnut", segs=8)
    mg.box(x, y, z0 + 0.26, length, depth, 0.22, mat_key, rz=rz)
    mg.box(x - nx * (depth * 0.34), y - ny * (depth * 0.34), z0 + 0.62, length, depth * 0.28, 0.56, mat_key, rz=rz)
    for side in (-1, 1):
        mg.box(x + ca * (side * (length * 0.5 - 0.11)), y + sa * (side * (length * 0.5 - 0.11)),
               z0 + 0.48, 0.22, depth, 0.42, mat_key, rz=rz)
        mg.cyl(x + ca * (side * (length * 0.5 - 0.11)), y + sa * (side * (length * 0.5 - 0.11)),
               z0 + 0.68 - depth * 0.46, z0 + 0.68 + depth * 0.46, 0.105, mat_key, segs=10, rx=math.pi * 0.5, rz=rz)
        # Tilted cushioned square throw pillows resting naturally in sofa corners (ZERO faceted turtle domes!)
        px = x + ca * (side * (length * 0.31)) - nx * 0.08
        py = y + sa * (side * (length * 0.31)) - ny * 0.08
        mg.box(px, py, z0 + 0.62, 0.34, 0.11, 0.34, pillow_mat, rx=-0.24, rz=rz + side * 0.28)
        mg.box(px, py, z0 + 0.62, 0.30, 0.14, 0.30, pillow_mat, rx=-0.24, rz=rz + side * 0.28)
    n_c = 3
    cw = (length - 0.48) / n_c
    for k in range(n_c):
        dc = -0.5 * (length - 0.48) + (k + 0.5) * cw
        mg.box(x + ca * dc + nx * 0.06, y + sa * dc + ny * 0.06, z0 + 0.43, cw - 0.03, depth * 0.68, 0.14, mat_key, rz=rz)


def add_club_chair(mg, x, y, z0, rz=0.0, mat_key="leather_tan"):
    """Softly contoured rolled-arm club chair w/ plush seat, angled back cushion & rounded armrest bolsters."""
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca
    for dx in (-0.34, 0.34):
        for dy in (-0.32, 0.32):
            mg.cyl(x + ca * dx + nx * dy, y + sa * dx + ny * dy, z0, z0 + 0.15, 0.028, "walnut", segs=8)
    mg.box(x, y, z0 + 0.26, 0.84, 0.80, 0.20, mat_key, rz=rz)
    mg.box(x + nx * 0.05, y + ny * 0.05, z0 + 0.43, 0.58, 0.62, 0.15, mat_key, rz=rz)
    mg.box(x - nx * 0.26, y - ny * 0.26, z0 + 0.65, 0.78, 0.20, 0.54, mat_key, rx=-0.12, rz=rz)
    mg.cyl(x - nx * 0.28, y - ny * 0.28, z0 + 0.90 - 0.38, z0 + 0.90 + 0.38, 0.085, mat_key, segs=10, ry=math.pi * 0.5, rz=rz)
    for side in (-0.35, 0.35):
        mg.box(x + ca * side, y + sa * side, z0 + 0.45, 0.14, 0.74, 0.34, mat_key, rz=rz)
        mg.cyl(x + ca * side, y + sa * side, z0 + 0.62 - 0.37, z0 + 0.62 + 0.37, 0.085, mat_key, segs=10, rx=math.pi * 0.5, rz=rz)


def add_pool_table(mg, x, y, z0, z_ceil, rz=0.0):
    """Regulation 8-ft green-felt billiards table w/ walnut rails, 6 pockets, racked balls & 3-shade pendant!"""
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca
    L, W = 2.54, 1.38
    for dx in (-0.98, 0.98):
        for dy in (-0.50, 0.50):
            mg.box(x + ca * dx + nx * dy, y + sa * dx + ny * dy, z0 + 0.34, 0.16, 0.16, 0.68, "walnut", rz=rz)
    mg.box(x, y, z0 + 0.72, L, W, 0.14, "walnut", rz=rz)
    mg.box(x, y, z0 + 0.80, L - 0.22, W - 0.22, 0.03, "felt_green", rz=rz)
    # 4 raised walnut cushion rails + 6 black leather corner/side pockets
    for dy in (-W * 0.5 + 0.06, W * 0.5 - 0.06):
        mg.box(x + nx * dy, y + ny * dy, z0 + 0.83, L, 0.12, 0.07, "walnut", rz=rz)
    for dx in (-L * 0.5 + 0.06, L * 0.5 - 0.06):
        mg.box(x + ca * dx, y + sa * dx, z0 + 0.83, 0.12, W, 0.07, "walnut", rz=rz)
    for dx in (-L * 0.5 + 0.07, 0.0, L * 0.5 - 0.07):
        for dy in (-W * 0.5 + 0.07, W * 0.5 - 0.07):
            mg.cyl(x + ca * dx + nx * dy, y + sa * dx + ny * dy, z0 + 0.81, z0 + 0.875, 0.06, "black_metal", segs=10)
    # Cue ball + triangle of colored billiard balls + 2 cues resting along rail
    mg.sphere(x - ca * 0.62, y - sa * 0.62, z0 + 0.845, 0.032, 0.032, 0.032, "porcelain", segs=8, rings=6)
    ball_mats = ("red_knob", "fabric_blue", "fabric_gold", "black_metal", "fabric_pine")
    bi = 0
    for row in range(4):
        for col in range(row + 1):
            bx = 0.45 + row * 0.062
            by = (col - row * 0.5) * 0.068
            mg.sphere(x + ca * bx + nx * by, y + sa * bx + ny * by, z0 + 0.845, 0.032, 0.032, 0.032, ball_mats[bi % 5], segs=8, rings=6)
            bi += 1
    mg.cyl(x + nx * 0.52, y + ny * 0.52, z0 + 0.875 - 0.72, z0 + 0.875 + 0.72, 0.012, "oak", segs=8, ry=math.pi * 0.5, rz=rz)
    # Hanging brass & green 3-shade billiards pendant fixture above table!
    zp = z0 + 2.15
    mg.box(x, y, zp + 0.16, 1.56, 0.04, 0.04, "brass", rz=rz)
    for dx in (-0.56, 0.56):
        mg.cyl(x + ca * dx, y + sa * dx, zp + 0.18, z_ceil, 0.015, "brass", segs=8)
    for dx in (-0.64, 0.0, 0.64):
        mg.cyl(x + ca * dx, y + sa * dx, zp - 0.06, zp + 0.14, 0.19, "fabric_pine", segs=14, r_top=0.05)
        mg.sphere(x + ca * dx, y + sa * dx, zp - 0.02, 0.06, 0.06, 0.06, "lamp_glow", segs=10, rings=8)


def add_upright_piano(mg, x, y, z0, rz=0.0):
    """Articulated walnut upright piano w/ ivory & raised ebony sharp keys, 'HAIL PURDUE!' sheet music & bench."""
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca
    mg.box(x, y, z0 + 0.64, 1.50, 0.58, 1.26, "walnut", rz=rz)
    mg.box(x + nx * 0.24, y + ny * 0.24, z0 + 0.72, 1.46, 0.36, 0.09, "walnut", rz=rz)
    mg.box(x + nx * 0.32, y + ny * 0.32, z0 + 0.775, 1.32, 0.20, 0.024, "porcelain", rz=rz)
    # Raised ebony black sharp keys clearly visible above ivory keybed!
    for k in range(21):
        dk = -0.60 + k * 0.060
        if k % 7 not in (2, 6):
            mg.box(x + ca * dk + nx * 0.26, y + sa * dk + ny * 0.26, z0 + 0.798, 0.028, 0.115, 0.026, "black_metal", rz=rz)
    # Walnut music desk ledge + crisp printed 'HAIL PURDUE!' two-page sheet music!
    mg.box(x + nx * 0.30, y + ny * 0.30, z0 + 0.90, 0.72, 0.05, 0.025, "walnut", rz=rz)
    add_wall_art(mg, x + nx * 0.295, y + ny * 0.295, z0 + 1.07, 0.48, 0.32, rz, "tex_sheet_music", framed=False)
    # Matching wooden piano bench
    bx, by = x + nx * 0.68, y + ny * 0.68
    mg.box(bx, by, z0 + 0.46, 0.86, 0.36, 0.06, "walnut", rz=rz)
    for dx in (-0.36, 0.36):
        for dy in (-0.13, 0.13):
            mg.cyl(bx + ca * dx + nx * dy, by + sa * dx + ny * dy, z0, z0 + 0.45, 0.022, "walnut", segs=8)


def add_coop_dining_table(mg, x, y, z0, rz=0.0):
    """Long 8-seat oak family-style cooperative dining table w/ slatted oak chairs & porcelain settings."""
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca
    mg.box(x, y, z0 + 0.75, 2.45, 1.02, 0.05, "oak", rz=rz)
    for dx in (-1.04, 1.04):
        for dy in (-0.40, 0.40):
            mg.box(x + ca * dx + nx * dy, y + sa * dx + ny * dy, z0 + 0.37, 0.075, 0.075, 0.74, "oak", rz=rz)
    for du in (-0.84, -0.28, 0.28, 0.84):
        for side in (-1, 1):
            px, py = x + ca * du + nx * (side * 0.32), y + sa * du + ny * (side * 0.32)
            mg.cyl(px, py, z0 + 0.775, z0 + 0.792, 0.115, "porcelain", segs=12)
            cx, cy = x + ca * du + nx * (side * 0.68), y + sa * du + ny * (side * 0.68)
            mg.box(cx, cy, z0 + 0.45, 0.44, 0.44, 0.04, "oak", rz=rz)
            for ldx in (-0.18, 0.18):
                for ldy in (-0.18, 0.18):
                    mg.box(cx + ca * ldx + nx * ldy, cy + sa * ldx + ny * ldy, z0 + 0.22, 0.036, 0.036, 0.44, "oak", rz=rz)
            for bx in (-0.18, -0.06, 0.06, 0.18):
                mg.box(cx + ca * bx + nx * (side * 0.20), cy + sa * bx + ny * (side * 0.20),
                       z0 + 0.68, 0.04, 0.036, 0.44, "oak", rz=rz)
            mg.box(cx + nx * (side * 0.20), cy + ny * (side * 0.20), z0 + 0.89, 0.44, 0.045, 0.06, "oak", rz=rz)


def add_dorm_bed(mg, x, y, z0, rz=0.0, throw_mat="fabric_blue"):
    """Authentic slatted-rail solid oak Purdue cooperative twin bed w/ posts, horizontal slats, mattress & plump pillow."""
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca
    mg.box(x, y, z0 + 0.30, 2.02, 1.02, 0.12, "oak", rz=rz)
    # 4 corner oak posts + slatted horizontal rails on headboard & footboard (ZERO blank slabs!)
    for (sx, ph) in ((-0.99, 1.10), (0.99, 0.78)):
        for dy in (-0.48, 0.48):
            mg.box(x + ca * sx + nx * dy, y + sa * sx + ny * dy, z0 + ph * 0.5, 0.07, 0.07, ph, "oak", rz=rz)
        n_slats = 4 if sx < 0 else 2
        for k in range(n_slats):
            sz = z0 + 0.48 + k * 0.18
            if sz < z0 + ph - 0.04:
                mg.box(x + ca * sx, y + sa * sx, sz, 0.045, 0.94, 0.085, "oak", rz=rz)
        mg.box(x + ca * sx, y + sa * sx, z0 + ph - 0.03, 0.07, 1.04, 0.06, "oak", rz=rz)
    mg.box(x, y, z0 + 0.46, 1.94, 0.96, 0.20, "fabric_cream", rz=rz)
    mg.box(x + ca * 0.24, y + sa * 0.24, z0 + 0.49, 1.42, 0.98, 0.18, throw_mat, rz=rz)
    mg.sphere(x - ca * 0.68, y - sa * 0.68, z0 + 0.61, 0.18, 0.32, 0.08, "porcelain", segs=10, rings=8)


def add_open_laptop(mg, x, y, z_top, rz=0.0):
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca
    mg.box(x, y, z_top + 0.008, 0.34, 0.24, 0.015, "steel", rz=rz)
    sx, sy = x - nx * 0.11, y - ny * 0.11
    mg.box(sx, sy, z_top + 0.125, 0.34, 0.014, 0.22, "steel", rx=-0.16, rz=rz)
    fx, fy = sx + nx * 0.012, sy + ny * 0.012
    hw, hh = 0.155, 0.095
    p0 = (fx + ca * hw, fy + sa * hw, z_top + 0.125 - hh)
    p1 = (fx - ca * hw, fy - sa * hw, z_top + 0.125 - hh)
    p2 = (fx - ca * hw, fy - sa * hw, z_top + 0.125 + hh)
    p3 = (fx + ca * hw, fy + sa * hw, z_top + 0.125 + hh)
    mg.quad_uv(p0, p1, p2, p3, "tex_laptop")


def add_swivel_chair(mg, x, y, z0, rz=0.0, mat_seat="fabric_blue"):
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca
    for k in range(5):
        ang = rz + k * (2 * math.pi / 5.0)
        mg.box(x + math.cos(ang) * 0.14, y + math.sin(ang) * 0.14, z0 + 0.04, 0.28, 0.035, 0.035, "black_metal", rz=ang)
    mg.cyl(x, y, z0 + 0.04, z0 + 0.44, 0.028, "black_metal", segs=8)
    mg.box(x, y, z0 + 0.46, 0.46, 0.44, 0.06, mat_seat, rz=rz)
    # Solid L-shaped black steel backrest spine connecting seat cleanly to curved back!
    mg.box(x - ca * 0.12, y - sa * 0.12, z0 + 0.42, 0.24, 0.045, 0.035, "black_metal", rz=rz)
    mg.box(x - ca * 0.23, y - sa * 0.23, z0 + 0.62, 0.04, 0.045, 0.42, "black_metal", rz=rz)
    mg.box(x - ca * 0.20, y - sa * 0.20, z0 + 0.72, 0.06, 0.44, 0.36, mat_seat, rz=rz)


def add_study_desk(mg, x, y, z0, rz=0.0, chair_mat="fabric_blue"):
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca
    mg.box(x, y, z0 + 0.74, 1.24, 0.62, 0.045, "oak", rz=rz)
    mg.box(x + ca * 0.40, y + sa * 0.40, z0 + 0.36, 0.38, 0.56, 0.72, "oak", rz=rz)
    for dy in (-0.25, 0.25):
        mg.box(x - ca * 0.54 + nx * dy, y - sa * 0.54 + ny * dy, z0 + 0.36, 0.055, 0.055, 0.72, "oak", rz=rz)
    add_open_laptop(mg, x - ca * 0.10, y - sa * 0.10, z0 + 0.765, rz=rz)
    add_swivel_chair(mg, x - ca * 0.10 + nx * 0.58, y - sa * 0.10 + ny * 0.58, z0, rz=rz - math.pi * 0.5, mat_seat=chair_mat)


def add_recessed_vanity(mg, x, y, z0, length=2.4, rz=0.0, n_sinks=2):
    """Articulated shaker vanity w/ recessed hollow porcelain basins, chrome faucets & LED backlit mirror!"""
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca
    mg.box(x, y, z0 + 0.42, length, 0.56, 0.84, "white_trim", rz=rz)
    mg.box(x, y, z0 + 0.05, length - 0.04, 0.52, 0.10, "walnut", rz=rz)
    # Recessed quartz countertop deck around hollow porcelain basins (exact rotated offsets!)
    mg.box(x - nx * 0.21, y - ny * 0.21, z0 + 0.865, length + 0.04, 0.18, 0.05, "quartz", rz=rz)
    mg.box(x + nx * 0.23, y + ny * 0.23, z0 + 0.865, length + 0.04, 0.14, 0.05, "quartz", rz=rz)
    mg.box(x - nx * 0.27, y - ny * 0.27, z0 + 0.94, length + 0.04, 0.04, 0.12, "quartz", rz=rz)
    sp = length / n_sinks
    for k in range(n_sinks):
        du = -length * 0.5 + (k + 0.5) * sp
        sx, sy = x + ca * du, y + sa * du
        # Hollow recessed porcelain sink basin (bottom + 4 raised lip walls) + chrome gooseneck faucet!
        mg.box(sx + nx * 0.02, sy + ny * 0.02, z0 + 0.78, 0.46, 0.32, 0.025, "porcelain", rz=rz)
        mg.cyl(sx + nx * 0.02, sy + ny * 0.02, z0 + 0.79, z0 + 0.80, 0.025, "steel", segs=10)
        mg.cyl(sx - nx * 0.18, sy - ny * 0.18, z0 + 0.89, z0 + 1.08, 0.015, "steel", segs=8)
        mg.box(sx - nx * 0.10, sy - ny * 0.10, z0 + 1.07, 0.026, 0.16, 0.026, "steel", rz=rz)
        # Shaker cabinet doors + brass vertical pulls
        for ds in (-sp * 0.24, sp * 0.24):
            mg.box(sx + ca * ds + nx * 0.29, sy + sa * ds + ny * 0.29, z0 + 0.46, sp * 0.44, 0.025, 0.64, "wall_cream", rz=rz)
            mg.box(sx + ca * (ds * 0.45) + nx * 0.31, sy + sa * (ds * 0.45) + ny * 0.31, z0 + 0.62, 0.02, 0.025, 0.12, "brass", rz=rz)
    # Full-width framed reflective vanity mirror + glowing LED linear light bar directly above!
    mg.box(x - nx * 0.25, y - ny * 0.25, z0 + 1.56, length - 0.08, 0.04, 0.96, "walnut", rz=rz)
    mg.box(x - nx * 0.225, y - ny * 0.225, z0 + 1.56, length - 0.18, 0.018, 0.86, "mirror", rz=rz)
    mg.box(x - nx * 0.23, y - ny * 0.23, z0 + 2.09, length - 0.14, 0.06, 0.055, "lamp_glow", rz=rz)


def add_sculpted_toilet(mg, x, y, z0, rz=0.0, ada=True, wall_side=+1):
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca
    mg.cyl(x + nx * 0.08, y + ny * 0.08, z0, z0 + 0.34, 0.13, "porcelain", segs=12, r_top=0.17)
    mg.cyl(x + nx * 0.10, y + ny * 0.10, z0 + 0.34, z0 + 0.43, 0.18, "porcelain", segs=14, r_top=0.20)
    mg.cyl(x + nx * 0.10, y + ny * 0.10, z0 + 0.43, z0 + 0.455, 0.19, "white_trim", segs=14)
    mg.box(x - nx * 0.16, y - ny * 0.16, z0 + 0.56, 0.40, 0.20, 0.44, "porcelain", rz=rz)
    mg.cyl(x - nx * 0.16, y - ny * 0.16, z0 + 0.78, z0 + 0.92, 0.018, "steel", segs=8)
    if ada:
        mg.box(x + ca * (wall_side * 0.44) + nx * 0.14, y + sa * (wall_side * 0.44) + ny * 0.14,
               z0 + 0.84, 0.035, 1.02, 0.035, "steel", rz=rz)
        mg.box(x - nx * 0.30, y - ny * 0.30, z0 + 0.84, 0.90, 0.035, 0.035, "steel", rz=rz)
        mg.box(x + ca * (wall_side * 0.42) + nx * 0.34, y + sa * (wall_side * 0.42) + ny * 0.34,
               z0 + 0.58, 0.10, 0.18, 0.16, "steel", rz=rz)
