"""Reusable 0-SAT museum-grade interior fixtures & furnishings library for South Hall (Rank 191)."""
import math
import random


def add_partition(mg, p0, p1, z0, z1, doors=(), thickness=0.14, mat_key="drywall",
                  add_doors=True, door_mat="oak", frame_mat="bronze"):
    """Seamless partition wall (0 horizontal seams above doors!) with optional oak doors & frames."""
    mg.seamless_wall_with_doors(p0, p1, z0, z1, thickness, doors, mat_key)
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    if L < 1e-4:
        return
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    rz = math.atan2(uy, ux)
    # Continuous baseboard along solid segments (10 mm clear of door jambs)
    prev = 0.0
    for a, b, h in sorted(doors):
        if a - prev > 0.12:
            tc = 0.5 * (prev + a - 0.04)
            seg = (a - 0.04) - prev
            for side in (-1, 1):
                mg.box(x0 + ux * tc + nx * (side * (thickness * 0.5 + 0.012)),
                       y0 + uy * tc + ny * (side * (thickness * 0.5 + 0.012)),
                       z0 + 0.055, seg, 0.016, 0.10, "black_metal", rz=rz)
        prev = b + 0.04
    if L - prev > 0.12:
        tc = 0.5 * (prev + L)
        seg = L - prev
        for side in (-1, 1):
            mg.box(x0 + ux * tc + nx * (side * (thickness * 0.5 + 0.012)),
                   y0 + uy * tc + ny * (side * (thickness * 0.5 + 0.012)),
                   z0 + 0.055, seg, 0.016, 0.10, "black_metal", rz=rz)

    for a, b, h in doors:
        w = b - a
        tc = 0.5 * (a + b)
        # Perimeter jambs & head trim (clean 10 mm clear)
        mg.box(x0 + ux * (a + 0.02), y0 + uy * (a + 0.02), z0 + h * 0.5, 0.04, thickness + 0.03, h, frame_mat, rz=rz)
        mg.box(x0 + ux * (b - 0.02), y0 + uy * (b - 0.02), z0 + h * 0.5, 0.04, thickness + 0.03, h, frame_mat, rz=rz)
        mg.box(x0 + ux * tc, y0 + uy * tc, z0 + h - 0.02, w, thickness + 0.03, 0.04, frame_mat, rz=rz)
        if add_doors and w <= 1.25:
            # Slightly ajar oak door (22 deg open, >= 14 mm clear of jamb & floor!)
            dw = w - 0.10
            dh = h - 0.07
            ang = rz + 0.38
            hx = x0 + ux * (a + 0.06) + nx * (thickness * 0.5 + 0.04)
            hy = y0 + uy * (a + 0.06) + ny * (thickness * 0.5 + 0.04)
            cx = hx + math.cos(ang) * (dw * 0.5)
            cy = hy + math.sin(ang) * (dw * 0.5)
            mg.box(cx, cy, z0 + 0.02 + dh * 0.5, dw, 0.042, dh, door_mat, rz=ang)
            # Brushed steel kickplate & lever handle
            mg.box(cx, cy, z0 + 0.14, dw - 0.06, 0.048, 0.20, "steel", rz=ang)
            lx = hx + math.cos(ang) * (dw - 0.10)
            ly = hy + math.sin(ang) * (dw - 0.10)
            mg.box(lx, ly, z0 + 0.98, 0.12, 0.11, 0.032, "steel", rz=ang)


def add_glass_storefront_wall(mg_frame, mg_glass, p0, p1, z0, z1, door_spans=()):
    """Black-framed interior Data Mine glass storefront partition (matches MSKTD rendering!)."""
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    if L < 0.2:
        return
    ux, uy = dx / L, dy / L
    rz = math.atan2(uy, ux)
    # Top & bottom black aluminum tracks
    mg_frame.box((x0 + x1) * 0.5, (y0 + y1) * 0.5, z1 - 0.04, L, 0.09, 0.08, "black_metal", rz=rz)
    mg_frame.box((x0 + x1) * 0.5, (y0 + y1) * 0.5, z0 + 2.38, L, 0.08, 0.06, "black_metal", rz=rz)
    # Transom glass above 2.40 m
    q0 = (x0 + ux * 0.05, y0 + uy * 0.05, z0 + 2.42)
    q1 = (x1 - ux * 0.05, y1 - uy * 0.05, z0 + 2.42)
    q2 = (x1 - ux * 0.05, y1 - uy * 0.05, z1 - 0.08)
    q3 = (x0 + ux * 0.05, y0 + uy * 0.05, z1 - 0.08)
    mg_glass.quad_uv(q0, q1, q2, q3, "glass_int")
    # Solid glass panels between open doorways
    cur = 0.0
    spans = sorted(door_spans) + [(L, L)]
    for da, db in spans:
        if da - cur > 0.25:
            # Bottom rail
            tc = 0.5 * (cur + da)
            mg_frame.box(x0 + ux * tc, y0 + uy * tc, z0 + 0.045, da - cur, 0.09, 0.09, "black_metal", rz=rz)
            # Vertical black mullions every ~1.35 m
            n_pan = max(1, int(round((da - cur) / 1.35)))
            pw = (da - cur) / n_pan
            for k in range(n_pan + 1):
                tk = cur + k * pw
                mg_frame.box(x0 + ux * tk, y0 + uy * tk, (z0 + z1) * 0.5, 0.06, 0.09, z1 - z0, "black_metal", rz=rz)
            for k in range(n_pan):
                t0, t1 = cur + k * pw + 0.035, cur + (k + 1) * pw - 0.035
                p_a = (x0 + ux * t0, y0 + uy * t0, z0 + 0.095)
                p_b = (x0 + ux * t1, y0 + uy * t1, z0 + 0.095)
                p_c = (x0 + ux * t1, y0 + uy * t1, z0 + 2.34)
                p_d = (x0 + ux * t0, y0 + uy * t0, z0 + 2.34)
                mg_glass.quad_uv(p_a, p_b, p_c, p_d, "glass_int")
        cur = db


def add_curved_swivel_chair(mg, cx, cy, z0, facing_ang, mat_seat="fabric_char"):
    """Ergonomic swivel chair with curved_arc_shell backrest, 5-star caster base & armrests."""
    # 5-star base & casters
    mg.cyl(cx, cy, z0 + 0.08, z0 + 0.43, 0.03, "black_metal", segs=10)
    for i in range(5):
        a = facing_ang + i * (2.0 * math.pi / 5.0)
        ca, sa = math.cos(a), math.sin(a)
        mg.box(cx + ca * 0.14, cy + sa * 0.14, z0 + 0.09, 0.26, 0.035, 0.03, "black_metal", rz=a)
        mg.cyl(cx + ca * 0.25, cy + sa * 0.25, z0 + 0.015, z0 + 0.075, 0.025, "black_metal", segs=8)
    # Contoured seat cushion
    mg.cyl(cx, cy, z0 + 0.44, z0 + 0.50, 0.23, mat_seat, segs=14)
    # Curved ergonomic backrest shell behind facing direction
    back_a = facing_ang + math.pi
    mg.curved_arc_shell(cx, cy, z0 + 0.52, z0 + 0.94, 0.20, 0.25, back_a - 0.95, back_a + 0.95, mat_seat, segs=10)
    # Slim curved armrests
    for side in (-1, 1):
        aa = facing_ang + side * (math.pi * 0.5)
        ax, ay = cx + math.cos(aa) * 0.23, cy + math.sin(aa) * 0.23
        mg.box(ax, ay, z0 + 0.66, 0.26, 0.04, 0.035, "black_metal", rz=facing_ang)
        mg.cyl(ax, ay, z0 + 0.48, z0 + 0.64, 0.016, "black_metal", segs=8)


def add_club_chair(mg, cx, cy, z0, facing_ang, mat_key="fabric_sage"):
    """Curved modern barrel lounge club chair with tapered oak legs & seat cushion."""
    for a in (0.7, 2.4, 3.9, 5.6):
        lx, ly = cx + math.cos(facing_ang + a) * 0.27, cy + math.sin(facing_ang + a) * 0.27
        mg.cyl(lx, ly, z0 + 0.01, z0 + 0.20, 0.024, "oak", segs=8)
    mg.cyl(cx, cy, z0 + 0.21, z0 + 0.44, 0.34, mat_key, segs=16)
    back_a = facing_ang + math.pi
    mg.curved_arc_shell(cx, cy, z0 + 0.22, z0 + 0.78, 0.27, 0.37, back_a - 1.48, back_a + 1.48, mat_key, segs=12)


def add_modular_sofa(mg, cx, cy, z0, length=2.4, depth=0.88, rz=0.0, mat_key="fabric_sage"):
    """Multi-cushion lobby/lounge modular sofa with oak plinth & throw pillows."""
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca  # facing +local_Y
    # Oak plinth base
    mg.box(cx, cy, z0 + 0.09, length - 0.06, depth - 0.06, 0.16, "oak", rz=rz)
    # Seat deck & individual cushions (12 mm gap)
    n_c = max(2, int(round(length / 0.78)))
    cw = (length - 0.24) / n_c
    for i in range(n_c):
        off = -0.5 * (length - 0.24) + (i + 0.5) * cw
        px, py = cx + ca * off + nx * 0.05, cy + sa * off + ny * 0.05
        mg.box(px, py, z0 + 0.30, cw - 0.025, depth - 0.22, 0.22, mat_key, rz=rz)
        bx, by = cx + ca * off - nx * (depth * 0.5 - 0.12), cy + sa * off - ny * (depth * 0.5 - 0.12)
        mg.box(bx, by, z0 + 0.62, cw - 0.025, 0.18, 0.42, mat_key, rz=rz)
    # Sculpted side arms
    for side in (-1, 1):
        ax = cx + ca * (side * (length * 0.5 - 0.06))
        ay = cy + sa * (side * (length * 0.5 - 0.06))
        mg.box(ax, ay, z0 + 0.44, 0.12, depth, 0.52, mat_key, rz=rz)


def add_open_laptop(mg, cx, cy, z_surf, rz, screen_mat="tex_dm_screen"):
    """Sleek aluminum open laptop resting cleanly 12 mm above desk surface."""
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca
    z0 = z_surf + 0.012
    mg.box(cx, cy, z0 + 0.008, 0.34, 0.23, 0.014, "steel", rz=rz)
    mg.box(cx, cy, z0 + 0.017, 0.30, 0.14, 0.004, "black_metal", rz=rz)
    # Raised screen angled cleanly at back edge
    sx, sy = cx - nx * 0.115, cy - ny * 0.115
    mg.box(sx, sy, z0 + 0.125, 0.34, 0.014, 0.22, "steel", rz=rz)
    # Crisp glowing screen quad facing +local_Y (viewed from +local_Y: left=+ca, right=-ca!)
    w2, h2 = 0.155, 0.095
    fx, fy = sx + nx * 0.010, sy + ny * 0.010
    p0 = (fx + ca * w2, fy + sa * w2, z0 + 0.125 - h2)
    p1 = (fx - ca * w2, fy - sa * w2, z0 + 0.125 - h2)
    p2 = (fx - ca * w2, fy - sa * w2, z0 + 0.125 + h2)
    p3 = (fx + ca * w2, fy + sa * w2, z0 + 0.125 + h2)
    mg.quad_uv(p0, p1, p2, p3, screen_mat)


def add_wall_screen(mg, cx, cy, cz, w, h, rz, tex_key, frame_mat="black_metal"):
    """Framed wall TV, banner, whiteboard, or artwork facing +local_Y (rz = angle of wall X-axis)."""
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca
    # Frame backing box
    mg.box(cx, cy, cz, w + 0.07, 0.036, h + 0.07, frame_mat, rz=rz)
    # Front UV quad 22 mm proud of center (viewed from +local_Y: left=+ca, right=-ca -> reads L-to-R!)
    fx, fy = cx + nx * 0.022, cy + ny * 0.022
    w2, h2 = w * 0.5, h * 0.5
    p0 = (fx + ca * w2, fy + sa * w2, cz - h2)
    p1 = (fx - ca * w2, fy - sa * w2, cz - h2)
    p2 = (fx - ca * w2, fy - sa * w2, cz + h2)
    p3 = (fx + ca * w2, fy + sa * w2, cz + h2)
    mg.quad_uv(p0, p1, p2, p3, tex_key)


def add_dorm_bed(mg, cx, cy, z0, rz=0.0, throw_mat="fabric_navy"):
    """Official Purdue South Hall oak student bed (2.06 m x 0.96 m) w/ mattress, pillows & folded throw."""
    ca, sa = math.cos(rz), math.sin(rz)
    L, W = 2.06, 0.96
    # Corner oak posts
    for sx in (-L * 0.5 + 0.04, L * 0.5 - 0.04):
        for sy in (-W * 0.5 + 0.04, W * 0.5 - 0.04):
            px = cx + ca * sx - sa * sy
            py = cy + sa * sx + ca * sy
            h_post = 1.02 if sx < 0 else 0.72
            mg.box(px, py, z0 + h_post * 0.5, 0.065, 0.065, h_post, "oak", rz=rz)
    # Headboard & footboard & side rails
    mg.box(cx - ca * (L * 0.5 - 0.04), cy - sa * (L * 0.5 - 0.04), z0 + 0.74, 0.04, W - 0.10, 0.48, "oak", rz=rz)
    mg.box(cx, cy, z0 + 0.44, L - 0.06, W - 0.04, 0.14, "oak", rz=rz)
    # Under-bed storage drawer
    mg.box(cx, cy, z0 + 0.19, 1.30, W - 0.14, 0.34, "oak_dark", rz=rz)
    # Quilted linen mattress
    mg.box(cx, cy, z0 + 0.63, L - 0.10, W - 0.08, 0.20, "fabric_linen", rz=rz)
    # Folded Boilermaker blanket at foot of bed
    mg.box(cx + ca * 0.52, cy + sa * 0.52, z0 + 0.745, 0.78, W - 0.06, 0.045, throw_mat, rz=rz)
    # Plush pillow at headboard
    mg.box(cx - ca * 0.68, cy - sa * 0.68, z0 + 0.79, 0.40, 0.64, 0.13, "white_gloss", rz=rz)


def add_dorm_desk(mg, cx, cy, z0, rz=0.0, chair_mat="fabric_char"):
    """Oak student study desk (1.20 m x 0.60 m) + pedestal drawers + open laptop + curved swivel chair."""
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca  # chair sits on +local_Y side
    # Tabletop & side legs + drawer pedestal
    mg.box(cx, cy, z0 + 0.75, 1.20, 0.60, 0.036, "oak", rz=rz)
    mg.box(cx - ca * 0.54, cy - sa * 0.54, z0 + 0.37, 0.05, 0.56, 0.72, "oak", rz=rz)
    mg.box(cx + ca * 0.36, cy + sa * 0.36, z0 + 0.37, 0.42, 0.56, 0.72, "oak", rz=rz)
    for dz in (0.18, 0.40, 0.60):
        mg.box(cx + ca * 0.36 + nx * 0.295, cy + sa * 0.36 + ny * 0.295, z0 + dz, 0.16, 0.02, 0.02, "steel", rz=rz)
    # Open laptop + warm desk lamp
    add_open_laptop(mg, cx - ca * 0.12, cy - sa * 0.12, z0 + 0.768, rz)
    lx, ly = cx + ca * 0.42 - nx * 0.16, cy + sa * 0.42 - ny * 0.16
    mg.cyl(lx, ly, z0 + 0.778, z0 + 0.80, 0.07, "bronze", segs=10)
    mg.cyl(lx, ly, z0 + 0.80, z0 + 1.14, 0.012, "bronze", segs=8)
    mg.cyl(lx, ly, z0 + 1.14, z0 + 1.26, 0.09, "lamp_glow", segs=10)
    # Ergonomic curved swivel chair facing -local_Y (into desk)
    add_curved_swivel_chair(mg, cx - ca * 0.12 + nx * 0.58, cy - sa * 0.12 + ny * 0.58,
                            z0, rz - math.pi * 0.5, mat_seat=chair_mat)


def add_wardrobe(mg, cx, cy, z0, rz=0.0):
    """Purdue South Hall student oak wardrobe (0.92 m x 0.58 m x 1.98 m) w/ twin doors & handles."""
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca
    mg.box(cx, cy, z0 + 0.99, 0.92, 0.58, 1.98, "oak", rz=rz)
    for side in (-0.22, 0.22):
        dx = cx + ca * side + nx * 0.305
        dy = cy + sa * side + ny * 0.305
        mg.box(dx, dy, z0 + 1.05, 0.41, 0.022, 1.80, "oak_dark", rz=rz)
    for side in (-0.06, 0.06):
        mg.cyl(cx + ca * side + nx * 0.33, cy + sa * side + ny * 0.33, z0 + 0.98, z0 + 1.24, 0.011, "steel", segs=8)


def add_sculpted_toilet(mg, cx, cy, z0, rz=0.0, ada=False):
    """Multi-piece sculpted porcelain toilet w/ chrome flushometer, TP roll & optional ADA grab bars."""
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca  # faces +local_Y
    mg.cyl(cx + nx * 0.10, cy + ny * 0.10, z0 + 0.01, z0 + 0.39, 0.14, "porcelain", segs=12)
    mg.sphere(cx + nx * 0.18, cy + ny * 0.18, z0 + 0.38, 0.18, 0.23, 0.10, "porcelain", segs=12, rings=8)
    mg.cyl(cx + nx * 0.18, cy + ny * 0.18, z0 + 0.43, z0 + 0.46, 0.17, "white_gloss", segs=12)
    mg.box(cx - nx * 0.18, cy - ny * 0.18, z0 + 0.62, 0.42, 0.18, 0.38, "porcelain", rz=rz)
    mg.cyl(cx - nx * 0.18, cy - ny * 0.18, z0 + 0.82, z0 + 0.94, 0.022, "steel", segs=8)
    if ada:
        # Rear horizontal stainless ADA grab bar + side L-grab bar
        mg.box(cx, cy - ny * 0.34, z0 + 0.86, 0.92, 0.04, 0.04, "steel", rz=rz)
        mg.box(cx - ca * 0.44 + nx * 0.15, cy - sa * 0.44 + ny * 0.15, z0 + 0.86, 0.04, 0.96, 0.04, "steel", rz=rz)
        # TP dispenser on side
        mg.box(cx - ca * 0.44 + nx * 0.32, cy - sa * 0.44 + ny * 0.32, z0 + 0.62, 0.12, 0.14, 0.14, "steel", rz=rz)


def add_recessed_vanity(mg, cx, cy, z0, length=2.4, rz=0.0, n_sinks=3):
    """Floating quartz vanity with true 3D recessed porcelain sink basins, faucets & backlit mirror."""
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca  # users stand on +local_Y
    # Apron & floating quartz deck with flush recessed cutouts around porcelain basins (zero gaps!)
    mg.box(cx, cy, z0 + 0.72, length, 0.54, 0.16, "oak_dark", rz=rz)
    mg.box(cx, cy - ny * 0.18, z0 + 0.84, length, 0.20, 0.06, "quartz_white", rz=rz)
    mg.box(cx, cy + ny * 0.22, z0 + 0.84, length, 0.12, 0.06, "quartz_white", rz=rz)
    # Left & right end quartz caps closing outer edges cleanly
    sp = length / n_sinks
    end_w = max(0.08, (sp - 0.44) * 0.5 + 0.02)
    mg.box(cx - ca * (length * 0.5 - end_w * 0.5) + nx * 0.03,
           cy - sa * (length * 0.5 - end_w * 0.5) + ny * 0.03, z0 + 0.84, end_w, 0.34, 0.06, "quartz_white", rz=rz)
    mg.box(cx + ca * (length * 0.5 - end_w * 0.5) + nx * 0.03,
           cy + sa * (length * 0.5 - end_w * 0.5) + ny * 0.03, z0 + 0.84, end_w, 0.34, 0.06, "quartz_white", rz=rz)
    for i in range(n_sinks):
        off = -length * 0.5 + (i + 0.5) * sp
        sx, sy = cx + ca * off + nx * 0.03, cy + sa * off + ny * 0.03
        # True 3D recessed porcelain basin floor + 4 flush porcelain inner walls
        mg.box(sx, sy, z0 + 0.75, 0.46, 0.32, 0.02, "porcelain", rz=rz)
        mg.box(sx - ca * 0.23, sy - sa * 0.23, z0 + 0.81, 0.04, 0.32, 0.12, "porcelain", rz=rz)
        mg.box(sx + ca * 0.23, sy + sa * 0.23, z0 + 0.81, 0.04, 0.32, 0.12, "porcelain", rz=rz)
        mg.box(sx - nx * 0.15, sy - ny * 0.15, z0 + 0.81, 0.46, 0.04, 0.12, "porcelain", rz=rz)
        mg.box(sx + nx * 0.15, sy + ny * 0.15, z0 + 0.81, 0.46, 0.04, 0.12, "porcelain", rz=rz)
        # Gooseneck brushed steel faucet
        fx, fy = sx - nx * 0.19, sy - ny * 0.19
        mg.cyl(fx, fy, z0 + 0.87, z0 + 1.02, 0.016, "steel", segs=8)
        mg.box(fx + nx * 0.06, fy + ny * 0.06, z0 + 1.01, 0.024, 0.13, 0.024, "steel", rz=rz)
        # Fill quartz spacers cleanly between sinks
        if i < n_sinks - 1:
            mx, my = cx + ca * (off + sp * 0.5) + nx * 0.03, cy + sa * (off + sp * 0.5) + ny * 0.03
            mg.box(mx, my, z0 + 0.84, max(0.08, sp - 0.44), 0.34, 0.06, "quartz_white", rz=rz)
    # Backlit mirror above vanity
    mg.box(cx - nx * 0.23, cy - ny * 0.23, z0 + 1.56, length - 0.08, 0.03, 0.96, "mirror", rz=rz)
    mg.box(cx - nx * 0.24, cy - ny * 0.24, z0 + 2.06, length - 0.12, 0.04, 0.04, "lamp_glow", rz=rz)


def add_front_load_washer(mg, cx, cy, z0, rz=0.0):
    """Commercial stainless front-load washer/dryer with circular dark-glass porthole & chrome ring."""
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca  # door faces +local_Y
    mg.box(cx, cy, z0 + 0.49, 0.68, 0.70, 0.98, "steel", rz=rz)
    # Top control bezel & detergent drawer
    mg.box(cx, cy + ny * 0.355, z0 + 0.90, 0.64, 0.025, 0.14, "black_metal", rz=rz)
    mg.box(cx - ca * 0.18 + nx * 0.365, cy - sa * 0.18 + ny * 0.365, z0 + 0.90, 0.18, 0.015, 0.08, "white_gloss", rz=rz)
    mg.box(cx + ca * 0.14 + nx * 0.365, cy + sa * 0.14 + ny * 0.365, z0 + 0.90, 0.14, 0.012, 0.05, "lamp_glow", rz=rz)
    # Circular porthole chrome ring & dark inner drum glass (cylinder rotated horizontal along +local_Y)
    px, py = cx + nx * 0.355, cy + ny * 0.355
    mg.cyl(px, py, z0 + 0.47 - 0.025, z0 + 0.47 + 0.025, 0.22, "steel", segs=18, rx=math.pi * 0.5, rz=rz)
    mg.cyl(px + nx * 0.015, py + ny * 0.015, z0 + 0.47 - 0.018, z0 + 0.47 + 0.018, 0.17, "black_metal", segs=16, rx=math.pi * 0.5, rz=rz)


def add_upright_piano(mg, cx, cy, z0, rz=0.0):
    """Sculpted oak upright music practice piano w/ 88-key keyboard, music rack, pedals & bench."""
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca  # pianist sits on +local_Y
    mg.box(cx, cy, z0 + 0.64, 1.48, 0.40, 1.26, "oak_dark", rz=rz)
    mg.box(cx, cy + ny * 0.14, z0 + 0.72, 1.44, 0.34, 0.08, "oak_dark", rz=rz)
    # Ivory white key bed + ebony black sharp keys
    mg.box(cx, cy + ny * 0.22, z0 + 0.775, 1.28, 0.16, 0.028, "white_gloss", rz=rz)
    for k in range(-9, 10):
        if k % 3 != 0:
            kx = cx + ca * (k * 0.062) + nx * 0.18
            ky = cy + sa * (k * 0.062) + ny * 0.18
            mg.box(kx, ky, z0 + 0.798, 0.022, 0.09, 0.022, "black_metal", rz=rz)
    # Music desk & sheet music
    mg.box(cx, cy + ny * 0.21, z0 + 0.99, 0.52, 0.02, 0.28, "white_gloss", rz=rz)
    # 3 Brass foot pedals
    for p in (-0.11, 0.0, 0.11):
        mg.box(cx + ca * p + nx * 0.21, cy + sa * p + ny * 0.21, z0 + 0.07, 0.032, 0.09, 0.024, "gold", rz=rz)
    # Matching oak piano bench
    bx, by = cx + nx * 0.68, cy + ny * 0.68
    mg.box(bx, by, z0 + 0.47, 0.76, 0.34, 0.06, "fabric_char", rz=rz)
    for sx in (-0.32, 0.32):
        for sy in (-0.13, 0.13):
            mg.box(bx + ca * sx - sa * sy, by + sa * sx + ca * sy, z0 + 0.22, 0.045, 0.045, 0.44, "oak_dark", rz=rz)


def add_billiards_table(mg, cx, cy, z0, rz=0.0):
    """8-ft regulation Purdue billiards table w/ oak rails, green felt, billiard balls & linear pendant."""
    ca, sa = math.cos(rz), math.sin(rz)
    mg.box(cx, cy, z0 + 0.77, 2.52, 1.38, 0.14, "oak_dark", rz=rz)
    mg.box(cx, cy, z0 + 0.845, 2.26, 1.12, 0.02, "felt_green", rz=rz)
    # Raised oak perimeter cushion rails (cleanly above table deck, rotated for any rz)
    mg.box(cx - sa * 0.62, cy + ca * 0.62, z0 + 0.875, 2.50, 0.12, 0.06, "oak", rz=rz)
    mg.box(cx + sa * 0.62, cy - ca * 0.62, z0 + 0.875, 2.50, 0.12, 0.06, "oak", rz=rz)
    mg.box(cx - ca * 1.19, cy - sa * 1.19, z0 + 0.875, 0.12, 1.10, 0.06, "oak", rz=rz)
    mg.box(cx + ca * 1.19, cy + sa * 1.19, z0 + 0.875, 0.12, 1.10, 0.06, "oak", rz=rz)
    for sx in (-1.04, 1.04):
        for sy in (-0.48, 0.48):
            mg.box(cx + ca * sx - sa * sy, cy + sa * sx + ca * sy, z0 + 0.35, 0.14, 0.14, 0.70, "oak_dark", rz=rz)
    # Racked billiard balls on felt
    for bi, (bx, by, mk) in enumerate([(-0.55, 0.0, "white_gloss"), (0.48, 0.0, "gold"),
                                       (0.56, 0.05, "sushi_orange"), (0.56, -0.05, "fabric_navy"),
                                       (0.64, 0.0, "black_metal")]):
        mg.sphere(cx + ca * bx - sa * by, cy + sa * bx + ca * by, z0 + 0.885, 0.03, 0.03, 0.03, mk, segs=8, rings=6)
    # Suspended architectural linear pool-table pendant
    mg.box(cx, cy, z0 + 2.38, 1.65, 0.32, 0.14, "bronze", rz=rz)
    mg.box(cx, cy, z0 + 2.30, 1.56, 0.26, 0.02, "lamp_glow", rz=rz)
    for sx in (-0.65, 0.65):
        mg.cyl(cx + ca * sx, cy + sa * sx, z0 + 2.45, z0 + 3.85, 0.012, "black_metal", segs=6)


def add_ping_pong_table(mg, cx, cy, z0, rz=0.0):
    """Tournament blue ping-pong table w/ white lines, thin net & paddles."""
    ca, sa = math.cos(rz), math.sin(rz)
    mg.box(cx, cy, z0 + 0.76, 2.74, 1.52, 0.04, "pingpong_blue", rz=rz)
    mg.box(cx, cy, z0 + 0.785, 2.70, 0.02, 0.006, "white_gloss", rz=rz)
    mg.box(cx, cy, z0 + 0.86, 0.014, 1.68, 0.15, "white_gloss", rz=rz)
    for sx in (-0.95, 0.95):
        for sy in (-0.52, 0.52):
            mg.cyl(cx + ca * sx - sa * sy, cy + sa * sx + ca * sy, z0 + 0.01, z0 + 0.74, 0.028, "black_metal", segs=8)


def add_potted_plant(mg, cx, cy, z0, scale=1.0, seed=1):
    """Ceramic architectural indoor planter with sculpted organic foliage."""
    rng = random.Random(seed)
    mg.cyl(cx, cy, z0 + 0.01, z0 + 0.48 * scale, 0.22 * scale, "white_gloss", segs=14)
    mg.cyl(cx, cy, z0 + 0.44 * scale, z0 + 0.49 * scale, 0.19 * scale, "mulch", segs=12)
    for i in range(6):
        a = i * (2.0 * math.pi / 6.0) + rng.uniform(-0.2, 0.2)
        ox = cx + math.cos(a) * 0.14 * scale
        oy = cy + math.sin(a) * 0.14 * scale
        oz = z0 + (0.72 + rng.uniform(0.0, 0.34)) * scale
        mg.sphere(ox, oy, oz, 0.16 * scale, 0.14 * scale, 0.10 * scale,
                  "foliage" if i % 2 == 0 else "foliage_alt", segs=8, rings=6)
