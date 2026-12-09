"""Reusable 0-SAT museum-grade sorority interior fixtures & furnishings library matching real
Alpha Gamma Delta (Beta Xi, Purdue) FHC gallery photographs (`DSC_0154..0212`)."""
import math
import random


def add_partition(mg, p0, p1, z0, z1, doors=(), thickness=0.14, mat_key="wall_cream",
                  add_doors=True, door_mat="white_trim", frame_mat="white_trim"):
    """Seamless interior drywall partition w/ crisp white baseboards, door jambs & optional ajar doors."""
    mg.seamless_wall_with_doors(p0, p1, z0, z1, thickness, doors, mat_key)
    x0, y0 = p0; x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    if L < 1e-4:
        return
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    rz = math.atan2(uy, ux)
    prev = 0.0
    for a, b, h in sorted(doors):
        if a - prev > 0.12:
            tc, seg = 0.5 * (prev + a - 0.04), (a - 0.04) - prev
            for side in (-1, 1):
                mg.box(x0 + ux * tc + nx * (side * (thickness * 0.5 + 0.012)),
                       y0 + uy * tc + ny * (side * (thickness * 0.5 + 0.012)),
                       z0 + 0.065, seg, 0.018, 0.12, "white_trim", rz=rz)
        prev = b + 0.04
    if L - prev > 0.12:
        tc, seg = 0.5 * (prev + L), L - prev
        for side in (-1, 1):
            mg.box(x0 + ux * tc + nx * (side * (thickness * 0.5 + 0.012)),
                   y0 + uy * tc + ny * (side * (thickness * 0.5 + 0.012)),
                   z0 + 0.065, seg, 0.018, 0.12, "white_trim", rz=rz)
    for a, b, h in doors:
        w, tc = b - a, 0.5 * (a + b)
        mg.box(x0 + ux * (a + 0.02), y0 + uy * (a + 0.02), z0 + h * 0.5, 0.045, thickness + 0.03, h, frame_mat, rz=rz)
        mg.box(x0 + ux * (b - 0.02), y0 + uy * (b - 0.02), z0 + h * 0.5, 0.045, thickness + 0.03, h, frame_mat, rz=rz)
        mg.box(x0 + ux * tc, y0 + uy * tc, z0 + h - 0.02, w, thickness + 0.03, 0.045, frame_mat, rz=rz)
        if add_doors and w <= 1.25:
            dw, dh = w - 0.10, h - 0.07
            ang = rz + 0.36
            hx = x0 + ux * (a + 0.06) + nx * (thickness * 0.5 + 0.04)
            hy = y0 + uy * (a + 0.06) + ny * (thickness * 0.5 + 0.04)
            cx, cy = hx + math.cos(ang) * (dw * 0.5), hy + math.sin(ang) * (dw * 0.5)
            mg.box(cx, cy, z0 + 0.02 + dh * 0.5, dw, 0.042, dh, door_mat, rz=ang)
            mg.box(hx + math.cos(ang) * (dw - 0.10), hy + math.sin(ang) * (dw - 0.10), z0 + 0.96, 0.11, 0.10, 0.03, "brass", rz=ang)


def add_wall_art(mg, cx, cy, cz, w, h, rz, tex_key, frame_mat="espresso", framed=True):
    """Forward-reading UV quad facing +local_Y (viewed from +local_Y: left=+ca, right=-ca -> reads L-to-R!)."""
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca
    if framed:
        mg.box(cx, cy, cz, w + 0.08, 0.036, h + 0.08, frame_mat, rz=rz)
        off = 0.022
    else:
        off = 0.012
    fx, fy = cx + nx * off, cy + ny * off
    w2, h2 = w * 0.5, h * 0.5
    p0 = (fx + ca * w2, fy + sa * w2, cz - h2)
    p1 = (fx - ca * w2, fy - sa * w2, cz - h2)
    p2 = (fx - ca * w2, fy - sa * w2, cz + h2)
    p3 = (fx + ca * w2, fy + sa * w2, cz + h2)
    mg.quad_uv(p0, p1, p2, p3, tex_key)


def add_floor_rug_uv(mg, cx, cy, z0, sx, sy, rz, tex_key):
    """Textured traditional parlor area rug resting cleanly 12 mm above hardwood floor."""
    ca, sa = math.cos(rz), math.sin(rz)
    hx, hy = sx * 0.5, sy * 0.5
    mg.box(cx, cy, z0 + 0.008, sx, sy, 0.010, "fabric_oatmeal", rz=rz)
    z = z0 + 0.0145
    pts = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]
    q = [(cx + ca * x - sa * y, cy + sa * x + ca * y, z) for x, y in pts]
    mg.quad_uv(q[0], q[1], q[2], q[3], tex_key)


def add_parlor_sofa(mg, cx, cy, z0, length=2.25, depth=0.90, rz=0.0, mat_key="fabric_oatmeal", pillow_mat="fabric_red"):
    """Traditional tufted parlor sofa w/ dark tapered legs, sculpted arms & angled square throw pillows (DSC_0154/0198)."""
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca  # faces +local_Y
    for sx in (-length * 0.44, length * 0.44):
        for sy in (-depth * 0.36, depth * 0.36):
            mg.cyl(cx + ca * sx - sa * sy, cy + sa * sx + ca * sy, z0 + 0.01, z0 + 0.16, 0.028, "espresso", segs=8, r_top=0.036)
    mg.box(cx, cy, z0 + 0.24, length - 0.04, depth - 0.06, 0.16, mat_key, rz=rz)
    n_c = 3 if length > 2.0 else 2
    cw = (length - 0.28) / n_c
    for i in range(n_c):
        off = -0.5 * (length - 0.28) + (i + 0.5) * cw
        mg.box(cx + ca * off + nx * 0.05, cy + sa * off + ny * 0.05, z0 + 0.40, cw - 0.025, depth - 0.22, 0.18, mat_key, rz=rz)
        mg.box(cx + ca * off - nx * (depth * 0.5 - 0.12), cy + sa * off - ny * (depth * 0.5 - 0.12), z0 + 0.68, cw - 0.02, 0.18, 0.44, mat_key, rz=rz)
    for side in (-1, 1):
        ax, ay = cx + ca * (side * (length * 0.5 - 0.08)), cy + sa * (side * (length * 0.5 - 0.08))
        mg.box(ax, ay, z0 + 0.46, 0.14, depth - 0.06, 0.36, mat_key, rz=rz)
        mg.cyl(ax, ay, z0 + 0.65 - depth * 0.46, z0 + 0.65 + depth * 0.46, 0.085, mat_key, segs=14, rx=math.pi * 0.5, rz=rz)
        # Soft plump rounded accent pillow tucked casually in sofa corners (ZERO sharp rectangular bricks!)
        tx = cx + ca * (side * (length * 0.5 - 0.34)) - nx * (depth * 0.5 - 0.32)
        ty = cy + sa * (side * (length * 0.5 - 0.34)) - ny * (depth * 0.5 - 0.32)
        mg.sphere(tx, ty, z0 + 0.58, 0.18, 0.14, 0.16, pillow_mat, segs=12, rings=8)


def add_nailhead_club_chair(mg, cx, cy, z0, rz=0.0, mat_key="fabric_red"):
    """Signature crimson-red nailhead-trimmed upholstered armchair w/ softly rolled top rails (DSC_0160 & DSC_0198!)."""
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca  # faces +local_Y
    for sx in (-0.31, 0.31):
        for sy in (-0.29, 0.29):
            mg.cyl(cx + ca * sx - sa * sy, cy + sa * sx + ca * sy, z0 + 0.01, z0 + 0.15, 0.026, "espresso", segs=8)
    mg.box(cx, cy, z0 + 0.28, 0.74, 0.72, 0.22, mat_key, rz=rz)
    mg.box(cx + nx * 0.04, cy + ny * 0.04, z0 + 0.43, 0.54, 0.56, 0.14, mat_key, rz=rz)
    mg.box(cx - nx * 0.28, cy - ny * 0.28, z0 + 0.66, 0.72, 0.15, 0.50, mat_key, rz=rz)
    mg.cyl(cx - nx * 0.28, cy - ny * 0.28, z0 + 0.91 - 0.35, z0 + 0.91 + 0.35, 0.075, mat_key, segs=12, ry=math.pi * 0.5, rz=rz)
    for side in (-1, 1):
        ax, ay = cx + ca * (side * 0.32), cy + sa * (side * 0.32)
        mg.box(ax, ay, z0 + 0.48, 0.11, 0.70, 0.30, mat_key, rz=rz)
        mg.cyl(ax, ay, z0 + 0.64 - 0.34, z0 + 0.64 + 0.34, 0.062, mat_key, segs=12, rx=math.pi * 0.5, rz=rz)
        mg.box(ax + nx * 0.355, ay + ny * 0.355, z0 + 0.42, 0.022, 0.018, 0.46, "steel", rz=rz)


def add_fireplace_mantel(mg, cx, cy, z0, rz=0.0):
    """Formal white wood fireplace mantel w/ Carrara marble surround, brass chevron fire screen & triple-circle bronze mirror (DSC_0154!)."""
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca  # projects into room along +local_Y
    # Hearth plinth + white carved mantel surround + mantel shelf
    mg.box(cx + nx * 0.22, cy + ny * 0.22, z0 + 0.04, 2.05, 0.56, 0.08, "marble_white", rz=rz)
    mg.box(cx + nx * 0.14, cy + ny * 0.14, z0 + 0.66, 1.88, 0.28, 1.20, "white_trim", rz=rz)
    mg.box(cx + nx * 0.18, cy + ny * 0.18, z0 + 1.30, 2.04, 0.36, 0.10, "white_trim", rz=rz)
    # Recessed Carrara marble facing & dark firebox opening + brass chevron fire screen!
    mg.box(cx + nx * 0.29, cy + ny * 0.29, z0 + 0.60, 1.44, 0.04, 1.02, "marble_white", rz=rz)
    mg.box(cx + nx * 0.31, cy + ny * 0.31, z0 + 0.46, 0.96, 0.04, 0.74, "espresso", rz=rz)
    mg.box(cx + nx * 0.34, cy + ny * 0.34, z0 + 0.46, 0.98, 0.025, 0.72, "brass", rz=rz)
    mg.box(cx + nx * 0.355, cy + ny * 0.355, z0 + 0.46, 0.90, 0.015, 0.64, "espresso", rz=rz)
    for lx in (-0.28, 0.0, 0.28):
        mg.box(cx + ca * lx + nx * 0.362, cy + sa * lx + ny * 0.362, z0 + 0.46, 0.02, 0.015, 0.64, "brass", rz=rz)
    # Signature Triple-Interlocking Circular Bronze Mirror above mantel (DSC_0154 exact feature!)
    for (ox, oz, rad) in ((-0.44, 1.84, 0.30), (0.0, 1.94, 0.38), (0.44, 1.84, 0.30)):
        mx, my = cx + ca * ox + nx * 0.06, cy + sa * ox + ny * 0.06
        mg.cyl(mx, my, z0 + oz - 0.03, z0 + oz + 0.03, rad + 0.045, "brass", segs=22, rx=math.pi * 0.5, rz=rz)
        mg.cyl(mx + nx * 0.02, my + ny * 0.02, z0 + oz - 0.02, z0 + oz + 0.02, rad, "mirror", segs=22, rx=math.pi * 0.5, rz=rz)
    # Mantel decor: twin white pillar candles & miniature boxwood topiary
    for ox in (-0.78, -0.64):
        mg.cyl(cx + ca * ox + nx * 0.20, cy + sa * ox + ny * 0.20, z0 + 1.35, z0 + 1.56, 0.038, "white_trim", segs=10)
    mg.cyl(cx + ca * 0.72 + nx * 0.20, cy + sa * 0.72 + ny * 0.20, z0 + 1.35, z0 + 1.46, 0.06, "brass", segs=10)
    mg.sphere(cx + ca * 0.72 + nx * 0.20, cy + sa * 0.72 + ny * 0.20, z0 + 1.54, 0.09, 0.09, 0.09, "foliage_alt", segs=10, rings=6)


def add_grand_piano(mg, cx, cy, z0, rz=0.0):
    """Gleaming dark mahogany Baby Grand Piano w/ propped open lid, 88-key keyboard, brass pedals & bench (DSC_0154!)."""
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca  # pianist sits on +local_Y
    # Curved grand rim body + tapered legs + pedal lyre
    mg.box(cx, cy, z0 + 0.80, 1.46, 1.10, 0.28, "espresso", rz=rz)
    mg.cyl(cx - ca * 0.14 - nx * 0.58, cy - sa * 0.14 - ny * 0.58, z0 + 0.66, z0 + 0.94, 0.60, "espresso", segs=18)
    for (lx, ly) in ((-0.60, 0.42), (0.60, 0.42), (-0.12, -0.96)):
        mg.cyl(cx + ca * lx - sa * ly, cy + sa * lx + ca * ly, z0 + 0.01, z0 + 0.66, 0.048, "espresso", segs=10)
    # Keybed + ivory keys + black sharps
    mg.box(cx + nx * 0.62, cy + ny * 0.62, z0 + 0.72, 1.40, 0.26, 0.10, "espresso", rz=rz)
    mg.box(cx + nx * 0.68, cy + ny * 0.68, z0 + 0.78, 1.28, 0.14, 0.025, "porcelain", rz=rz)
    for k in range(-11, 12):
        if k % 7 not in (0, 3):
            mg.box(cx + ca * (k * 0.048) + nx * 0.64, cy + sa * (k * 0.048) + ny * 0.64, z0 + 0.80, 0.018, 0.08, 0.02, "black_metal", rz=rz)
    # TRUE 28-deg Hinged Propped Open Grand Piano Lid resting cleanly on sloped brass prop stick!
    tilt = math.radians(28.0)
    ct, st = math.cos(tilt), math.sin(tilt)
    mi_e = mg._mi("espresso")
    # Hinge runs along left rim x_loc = -0.68, z_hinge = z0 + 0.945; lid extends +1.36 across +x_loc!
    w_lid, l_lid, t_lid = 1.36, 1.32, 0.036
    z_h = z0 + 0.945
    lpts = []
    for dz0 in (0.0, t_lid):
        for (lx0, ly0) in ((0.0, -0.82), (w_lid, -0.82), (w_lid, 0.50), (0.0, 0.50)):
            rx = -0.68 + lx0 * ct - dz0 * st
            rz_p = z_h + lx0 * st + dz0 * ct
            lpts.append((cx + ca * rx - sa * ly0, cy + sa * rx + ca * ly0, rz_p))
    vs = [mg.bm.verts.new(p) for p in lpts]
    for idx in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        mg.bm.faces.new((vs[idx[0]], vs[idx[1]], vs[idx[2]], vs[idx[3]])).material_index = mi_e
    # Brass prop stick connecting right rim up to underside of tilted lid (lx0 = 1.15 -> z = z_h + 1.15*sin(28))
    px_loc = -0.68 + 1.15 * ct
    pz_top = z_h + 1.15 * st
    mg.cyl(cx + ca * px_loc - sa * (-0.15), cy + sa * px_loc + ca * (-0.15), z0 + 0.93, pz_top, 0.014, "brass", segs=8)
    # Upright music desk w/ crisp cream sheet music pages
    mg.box(cx + nx * 0.42, cy + ny * 0.42, z0 + 1.00, 0.66, 0.025, 0.24, "espresso", rz=rz)
    mg.box(cx + nx * 0.44, cy + ny * 0.44, z0 + 1.02, 0.50, 0.015, 0.22, "porcelain", rz=rz)
    # Brass pedal lyre & piano bench
    mg.box(cx + nx * 0.25, cy + ny * 0.25, z0 + 0.34, 0.22, 0.06, 0.56, "espresso", rz=rz)
    for px in (-0.06, 0.0, 0.06):
        mg.box(cx + ca * px + nx * 0.30, cy + sa * px + ny * 0.30, z0 + 0.08, 0.025, 0.08, 0.02, "brass", rz=rz)
    bx, by = cx + nx * 1.15, cy + ny * 1.15
    mg.box(bx, by, z0 + 0.48, 0.82, 0.36, 0.06, "espresso", rz=rz)
    for sx in (-0.34, 0.34):
        for sy in (-0.13, 0.13):
            mg.cyl(bx + ca * sx - sa * sy, by + sa * sx + ca * sy, z0 + 0.01, z0 + 0.45, 0.024, "espresso", segs=8)


def add_crystal_chandelier(mg, cx, cy, z_ceil, drop=1.10, r=0.48):
    """Tiered sparkling crystal & brass chandelier matching DSC_0212 & DSC_0200!"""
    mg.cyl(cx, cy, z_ceil - drop, z_ceil, 0.014, "brass", segs=8)
    mg.cyl(cx, cy, z_ceil - drop - 0.10, z_ceil - drop + 0.06, 0.07, "brass", segs=12)
    for ring_r, dz, n_b in ((r, 0.0, 8), (r * 0.62, -0.22, 6)):
        mg.curved_arc_shell(cx, cy, z_ceil - drop + dz - 0.015, z_ceil - drop + dz + 0.015,
                            ring_r - 0.02, ring_r + 0.02, 0.0, 2.0 * math.pi, "brass", segs=18)
        for i in range(n_b):
            a = i * (2.0 * math.pi / n_b)
            bx, by = cx + math.cos(a) * ring_r, cy + math.sin(a) * ring_r
            mg.cyl(bx, by, z_ceil - drop + dz, z_ceil - drop + dz + 0.10, 0.018, "white_trim", segs=8)
            mg.sphere(bx, by, z_ceil - drop + dz + 0.13, 0.032, 0.032, 0.045, "lamp_glow", segs=8, rings=6)


def add_ceiling_fan(mg, cx, cy, z_ceil):
    """Brushed-nickel dining-hall ceiling fan w/ frosted LED dome matching DSC_0200!"""
    mg.cyl(cx, cy, z_ceil - 0.42, z_ceil, 0.022, "steel", segs=8)
    mg.cyl(cx, cy, z_ceil - 0.56, z_ceil - 0.40, 0.14, "steel", segs=14)
    mg.cyl(cx, cy, z_ceil - 0.62, z_ceil - 0.55, 0.11, "lamp_glow", segs=14)
    for i in range(4):
        a = i * math.pi * 0.5 + 0.35
        mg.box(cx + math.cos(a) * 0.40, cy + math.sin(a) * 0.40, z_ceil - 0.48, 0.64, 0.14, 0.018, "steel", rz=a)


def add_dining_table_set(mg, cx, cy, z0, rz=0.0):
    """8-seat cherry rectangular chapter dining table w/ 8 slatted cherry dining chairs (DSC_0200!)."""
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca
    mg.box(cx, cy, z0 + 0.75, 2.40, 1.04, 0.045, "cherry", rz=rz)
    for sx in (-1.06, 1.06):
        for sy in (-0.42, 0.42):
            mg.box(cx + ca * sx - sa * sy, cy + sa * sx + ca * sy, z0 + 0.36, 0.07, 0.07, 0.72, "cherry", rz=rz)
    for side in (-1, 1):
        for ox in (-0.82, -0.28, 0.28, 0.82):
            chx = cx + ca * ox + nx * (side * 0.66)
            chy = cy + sa * ox + ny * (side * 0.66)
            crz = rz + (math.pi if side > 0 else 0.0)
            mg.box(chx, chy, z0 + 0.46, 0.44, 0.42, 0.04, "cherry", rz=crz)
            # Slatted traditional dining chair back (2 stiles + top rail + 3 vertical slats -> matches DSC_0200!)
            bx, by = chx + nx * (side * 0.19), chy + ny * (side * 0.19)
            mg.box(bx, by, z0 + 0.91, 0.44, 0.036, 0.075, "cherry", rz=crz)
            for sx in (-0.19, 0.19):
                mg.box(bx + ca * sx, by + sa * sx, z0 + 0.68, 0.038, 0.036, 0.46, "cherry", rz=crz)
            for sx in (-0.09, 0.0, 0.09):
                mg.box(bx + ca * sx, by + sa * sx, z0 + 0.68, 0.026, 0.022, 0.42, "cherry", rz=crz)
            for lx in (-0.18, 0.18):
                for ly in (-0.17, 0.17):
                    mg.box(chx + ca * lx - sa * ly, chy + sa * lx + ca * ly, z0 + 0.22, 0.035, 0.035, 0.44, "cherry", rz=crz)


def add_open_laptop(mg, cx, cy, z_surf, rz):
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca
    z0 = z_surf + 0.010
    mg.box(cx, cy, z0 + 0.008, 0.34, 0.23, 0.014, "steel", rz=rz)
    sx, sy = cx - nx * 0.115, cy - ny * 0.115
    mg.box(sx, sy, z0 + 0.125, 0.34, 0.014, 0.22, "steel", rz=rz)
    fx, fy = sx + nx * 0.010, sy + ny * 0.010
    w2, h2 = 0.155, 0.095
    mg.quad_uv((fx + ca * w2, fy + sa * w2, z0 + 0.125 - h2),
               (fx - ca * w2, fy - sa * w2, z0 + 0.125 - h2),
               (fx - ca * w2, fy - sa * w2, z0 + 0.125 + h2),
               (fx + ca * w2, fy + sa * w2, z0 + 0.125 + h2), "tex_laptop")


def add_swivel_chair(mg, cx, cy, z0, facing_ang, mat_seat="fabric_oatmeal"):
    mg.cyl(cx, cy, z0 + 0.08, z0 + 0.43, 0.028, "black_metal", segs=10)
    for i in range(5):
        a = facing_ang + i * (2.0 * math.pi / 5.0)
        mg.box(cx + math.cos(a) * 0.14, cy + math.sin(a) * 0.14, z0 + 0.08, 0.26, 0.032, 0.028, "black_metal", rz=a)
    mg.cyl(cx, cy, z0 + 0.44, z0 + 0.50, 0.22, mat_seat, segs=14)
    ba = facing_ang + math.pi
    mg.curved_arc_shell(cx, cy, z0 + 0.52, z0 + 0.92, 0.19, 0.24, ba - 0.95, ba + 0.95, mat_seat, segs=10)
    # Solid L-shaped black steel backrest support spine connecting seat pedestal directly to backrest (ZERO floating shells!)
    cb, sb = math.cos(ba), math.sin(ba)
    mg.box(cx + cb * 0.12, cy + sb * 0.12, z0 + 0.42, 0.24, 0.045, 0.032, "black_metal", rz=ba)
    mg.box(cx + cb * 0.23, cy + sb * 0.23, z0 + 0.56, 0.035, 0.045, 0.30, "black_metal", rz=ba)


def add_dorm_bed(mg, cx, cy, z0, rz=0.0, throw_mat="fabric_red"):
    """Sorority suite Twin XL bed w/ white-painted wood frame, quilted mattress, plump pillow & draped throw."""
    ca, sa = math.cos(rz), math.sin(rz)
    L, W = 2.02, 0.96
    for sx in (-L * 0.48, L * 0.48):
        for sy in (-W * 0.46, W * 0.46):
            hp = 1.04 if sx < 0 else 0.72
            mg.box(cx + ca * sx - sa * sy, cy + sa * sx + ca * sy, z0 + hp * 0.5, 0.06, 0.06, hp, "white_trim", rz=rz)
    mg.box(cx - ca * (L * 0.48), cy - sa * (L * 0.48), z0 + 0.76, 0.04, W - 0.10, 0.48, "white_trim", rz=rz)
    mg.box(cx, cy, z0 + 0.42, L - 0.06, W - 0.04, 0.14, "white_trim", rz=rz)
    mg.box(cx, cy, z0 + 0.60, L - 0.10, W - 0.08, 0.20, "fabric_linen", rz=rz)
    mg.box(cx + ca * 0.40, cy + sa * 0.40, z0 + 0.71, 0.96, W - 0.04, 0.04, throw_mat, rz=rz)
    for side in (-1, 1):
        mg.box(cx + ca * 0.40 - sa * (side * (W * 0.5 - 0.025)),
               cy + sa * 0.40 + ca * (side * (W * 0.5 - 0.025)), z0 + 0.61, 0.96, 0.025, 0.22, throw_mat, rz=rz)
    mg.sphere(cx - ca * 0.64, cy - sa * 0.64, z0 + 0.765, 0.22, 0.28, 0.085, "porcelain", segs=12, rings=8)


def add_dorm_desk(mg, cx, cy, z0, rz=0.0, chair_mat="fabric_oatmeal"):
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca
    mg.box(cx, cy, z0 + 0.75, 1.18, 0.58, 0.036, "white_trim", rz=rz)
    mg.box(cx - ca * 0.52, cy - sa * 0.52, z0 + 0.37, 0.05, 0.54, 0.72, "white_trim", rz=rz)
    mg.box(cx + ca * 0.36, cy + sa * 0.36, z0 + 0.37, 0.40, 0.54, 0.72, "white_trim", rz=rz)
    add_open_laptop(mg, cx - ca * 0.10, cy - sa * 0.10, z0 + 0.768, rz)
    lx, ly = cx + ca * 0.42 - nx * 0.14, cy + sa * 0.42 - ny * 0.14
    mg.cyl(lx, ly, z0 + 0.77, z0 + 1.12, 0.012, "brass", segs=8)
    mg.cyl(lx, ly, z0 + 1.12, z0 + 1.24, 0.085, "lamp_glow", segs=10)
    add_swivel_chair(mg, cx - ca * 0.10 + nx * 0.56, cy - sa * 0.10 + ny * 0.56, z0, rz - math.pi * 0.5, mat_seat=chair_mat)


def add_recessed_vanity(mg, cx, cy, z0, length=2.4, rz=0.0, n_sinks=3):
    """Articulated white shaker & quartz vanity w/ crisp white porcelain recessed sinks (ZERO cabinet show-through!)."""
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca
    mg.box(cx - nx * 0.03, cy - ny * 0.03, z0 + 0.055, length - 0.06, 0.46, 0.10, "espresso", rz=rz)
    mg.box(cx, cy, z0 + 0.405, length, 0.54, 0.61, "white_trim", rz=rz)  # stops at z0+0.71 -> porcelain bowls show cleanly!
    mg.box(cx + nx * 0.23, cy + ny * 0.23, z0 + 0.765, length, 0.08, 0.11, "white_trim", rz=rz)
    n_d = n_sinks * 2
    dw = length / n_d
    for d in range(n_d):
        off = -length * 0.5 + (d + 0.5) * dw
        mg.box(cx + ca * off + nx * 0.28, cy + sa * off + ny * 0.28, z0 + 0.44, dw - 0.04, 0.022, 0.60, "wall_cream", rz=rz)
        mg.cyl(cx + ca * (off + (0.09 if d % 2 == 0 else -0.09)) + nx * 0.305,
               cy + sa * (off + (0.09 if d % 2 == 0 else -0.09)) + ny * 0.305, z0 + 0.56, z0 + 0.68, 0.008, "brass", segs=8)
    mg.box(cx - nx * 0.19, cy - ny * 0.19, z0 + 0.845, length, 0.18, 0.05, "quartz", rz=rz)
    mg.box(cx + nx * 0.22, cy + ny * 0.22, z0 + 0.845, length, 0.12, 0.05, "quartz", rz=rz)
    mg.box(cx - nx * 0.26, cy - ny * 0.26, z0 + 0.92, length, 0.03, 0.11, "quartz", rz=rz)
    sp = length / n_sinks
    end_w = max(0.08, (sp - 0.44) * 0.5)
    for sgn in (-1, 1):
        mg.box(cx + ca * (sgn * (length * 0.5 - end_w * 0.5)) + nx * 0.03,
               cy + sa * (sgn * (length * 0.5 - end_w * 0.5)) + ny * 0.03, z0 + 0.845, end_w, 0.26, 0.05, "quartz", rz=rz)
    for i in range(n_sinks):
        off = -length * 0.5 + (i + 0.5) * sp
        sx, sy = cx + ca * off + nx * 0.03, cy + sa * off + ny * 0.03
        mg.box(sx, sy, z0 + 0.725, 0.46, 0.28, 0.02, "porcelain", rz=rz)
        mg.box(sx - ca * 0.215, sy - sa * 0.215, z0 + 0.775, 0.03, 0.28, 0.09, "porcelain", rz=rz)
        mg.box(sx + ca * 0.215, sy + sa * 0.215, z0 + 0.775, 0.03, 0.28, 0.09, "porcelain", rz=rz)
        mg.box(sx - nx * 0.13, sy - ny * 0.13, z0 + 0.775, 0.46, 0.03, 0.09, "porcelain", rz=rz)
        mg.box(sx + nx * 0.13, sy + ny * 0.13, z0 + 0.775, 0.46, 0.03, 0.09, "porcelain", rz=rz)
        mg.cyl(sx, sy, z0 + 0.735, z0 + 0.744, 0.036, "steel", segs=12)
        fx, fy = sx - nx * 0.18, sy - ny * 0.18
        mg.cyl(fx, fy, z0 + 0.87, z0 + 1.05, 0.016, "steel", segs=10)
        mg.box(fx + nx * 0.065, fy + ny * 0.065, z0 + 1.04, 0.022, 0.14, 0.022, "steel", rz=rz)
        mg.cyl(fx + ca * 0.16, fy + sa * 0.16, z0 + 0.87, z0 + 0.99, 0.022, "steel", segs=10)
        if i < n_sinks - 1:
            mx, my = cx + ca * (off + sp * 0.5) + nx * 0.03, cy + sa * (off + sp * 0.5) + ny * 0.03
            mg.box(mx, my, z0 + 0.845, max(0.06, sp - 0.44), 0.26, 0.05, "quartz", rz=rz)
    mg.box(cx - nx * 0.24, cy - ny * 0.24, z0 + 1.56, length - 0.04, 0.03, 0.98, "brass", rz=rz)
    mg.box(cx - nx * 0.225, cy - ny * 0.225, z0 + 1.56, length - 0.12, 0.015, 0.90, "mirror", rz=rz)
    mg.box(cx - nx * 0.24, cy - ny * 0.24, z0 + 2.08, length - 0.10, 0.04, 0.035, "lamp_glow", rz=rz)


def add_sculpted_toilet(mg, cx, cy, z0, rz=0.0, ada=False, wall_side=+1):
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca
    mg.cyl(cx + nx * 0.06, cy + ny * 0.06, z0 + 0.01, z0 + 0.33, 0.13, "porcelain", segs=14)
    mg.sphere(cx + nx * 0.14, cy + ny * 0.14, z0 + 0.35, 0.18, 0.23, 0.11, "porcelain", segs=14, rings=8)
    mg.curved_arc_shell(cx + nx * 0.14, cy + ny * 0.14, z0 + 0.42, z0 + 0.455, 0.11, 0.175, 0.0, 2.0 * math.pi, "porcelain", segs=16)
    mg.cyl(cx + nx * 0.14, cy + ny * 0.14, z0 + 0.31, z0 + 0.34, 0.08, "black_metal", segs=10)
    mg.box(cx - nx * 0.18, cy - ny * 0.18, z0 + 0.62, 0.40, 0.18, 0.38, "porcelain", rz=rz)
    mg.box(cx - nx * 0.18, cy - ny * 0.18, z0 + 0.82, 0.43, 0.20, 0.03, "porcelain", rz=rz)
    mg.cyl(cx - nx * 0.18, cy - ny * 0.18, z0 + 0.83, z0 + 0.96, 0.022, "steel", segs=10)
    if ada:
        rx0, ry0 = cx - nx * 0.32, cy - ny * 0.32
        mg.box(rx0, ry0, z0 + 0.88, 0.92, 0.035, 0.035, "steel", rz=rz)
        sw = wall_side * 0.48
        sx0, sy0 = cx + ca * sw + nx * 0.16, cy + sa * sw + ny * 0.16
        mg.box(sx0, sy0, z0 + 0.88, 0.035, 0.94, 0.035, "steel", rz=rz)
        mg.box(cx + ca * (wall_side * 0.46) + nx * 0.36, cy + sa * (wall_side * 0.46) + ny * 0.36, z0 + 0.62, 0.10, 0.24, 0.24, "steel", rz=rz)


def add_potted_floral(mg, cx, cy, z0, bloom_mat="fabric_red", scale=1.0, seed=1):
    """Elegant ceramic vase / planter w/ lush foliage & red/white sorority floral blooms."""
    rng = random.Random(seed)
    mg.cyl(cx, cy, z0 + 0.01, z0 + 0.42 * scale, 0.18 * scale, "porcelain", segs=14)
    for i in range(14):
        a = rng.uniform(0.0, 2.0 * math.pi)
        d = rng.uniform(0.03, 0.18) * scale
        mg.add_leaf_tuft(cx + math.cos(a) * d, cy + math.sin(a) * d, z0 + rng.uniform(0.45, 0.72) * scale,
                         0.09 * scale, 0.07 * scale, 0.06 * scale, a, "foliage_alt")
    for i in range(5):
        a = i * (2.0 * math.pi / 5.0)
        mg.sphere(cx + math.cos(a) * 0.09 * scale, cy + math.sin(a) * 0.09 * scale, z0 + 0.66 * scale,
                  0.065 * scale, 0.065 * scale, 0.055 * scale, bloom_mat, segs=8, rings=6)


def add_flush_light(mg, cx, cy, z_ceil, r=0.22):
    mg.cyl(cx, cy, z_ceil - 0.045, z_ceil, r + 0.03, "white_trim", segs=16)
    mg.cyl(cx, cy, z_ceil - 0.055, z_ceil - 0.042, r, "lamp_glow", segs=14)
