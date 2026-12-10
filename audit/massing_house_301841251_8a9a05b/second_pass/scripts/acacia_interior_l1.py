import math
from acacia_common import (
    A_FRM, Frame2D, Z_L1, Z_L1C, Z_L2, Z_L2C, Z_L3, Z_L3C, Z_SUN,
    W_NORTH, W_MAIN, W_SUN, W_TOWER, add_area_light,
)

def add_partition(ms, s0, d0, s1, d1, z0, z1, doors=(), thick=0.14, mk="plaster", base=True):
    fr = Frame2D(A_FRM.xy(s0, d0), A_FRM.xy(s1, d1))
    holes = [(a, b, z0, min(z1 - 0.22, z0 + 2.25)) for a, b in doors]
    ms.wall_holes(fr, 0.0, fr.L, -0.5 * thick, 0.5 * thick, z0, z1, holes, mk, mk, "oak_trim")
    for a, b in doors:
        zt = min(z1 - 0.22, z0 + 2.25)
        ms.fbox(fr, a - 0.04, a, -0.5*thick - 0.014, 0.5*thick + 0.014, z0, zt + 0.05, "oak_trim")
        ms.fbox(fr, b, b + 0.04, -0.5*thick - 0.014, 0.5*thick + 0.014, z0, zt + 0.05, "oak_trim")
        ms.fbox(fr, a - 0.04, b + 0.04, -0.5*thick - 0.014, 0.5*thick + 0.014, zt, zt + 0.06, "oak_trim")
    if base:
        cur = 0.0
        for a, b in sorted(doors):
            if a - cur > 0.10:
                ms.fbox(fr, cur, a - 0.04, -0.5*thick - 0.012, 0.5*thick + 0.012, z0, z0 + 0.11, "oak_trim")
            cur = max(cur, b + 0.04)
        if fr.L - cur > 0.10:
            ms.fbox(fr, cur, fr.L, -0.5*thick - 0.012, 0.5*thick + 0.012, z0, z0 + 0.11, "oak_trim")

def add_ceiling_fixture(mf, sx, dy, z_ceil, kind="pendant"):
    wx, wy = A_FRM.xy(sx, dy)
    if kind == "pendant":
        mf.cyl_z(wx, wy, z_ceil - 0.62, z_ceil - 0.005, 0.018, 0.018, segs=12, mk="brass")
        mf.uv_sphere(wx, wy, z_ceil - 0.72, 0.20, "lamp_glow", segs=18, rings=10)
    elif kind == "drum":
        mf.cyl_z(wx, wy, z_ceil - 0.04, z_ceil - 0.005, 0.22, 0.22, segs=20, mk="brass")
        mf.cyl_z(wx, wy, z_ceil - 0.095, z_ceil - 0.04, 0.19, 0.20, segs=20, mk="lamp_glow")
    else:
        mf.box(sx - 0.55, sx + 0.55, dy - 0.26, dy + 0.26, z_ceil - 0.032, z_ceil - 0.004, "stainless")
        mf.box(sx - 0.50, sx + 0.50, dy - 0.21, dy + 0.21, z_ceil - 0.040, z_ceil - 0.032, "led_cool")

def add_chair(mf, cx, cy, z0, yaw_deg=0.0, mk="leather", style="dining"):
    fr = Frame2D(A_FRM.xy(cx, cy), A_FRM.xy(cx + math.cos(math.radians(yaw_deg)), cy + math.sin(math.radians(yaw_deg))))
    if style == "dining":
        for lx in (-0.20, 0.20):
            for ly in (-0.20, 0.20):
                mf.fbox(fr, lx - 0.025, lx + 0.025, ly - 0.025, ly + 0.025, z0, z0 + 0.44, "walnut")
        mf.fbox(fr, -0.23, 0.23, -0.23, 0.23, z0 + 0.44, z0 + 0.50, mk)
        mf.fbox(fr, -0.23, -0.17, -0.22, 0.22, z0 + 0.50, z0 + 0.96, "walnut")
    else:
        # Softly layered leather club armchair w/ rolled walnut/leather arms (zero harsh cubes!)
        mf.fbox(fr, -0.40, 0.40, -0.42, 0.42, z0, z0 + 0.10, "walnut")
        mf.fbox(fr, -0.40, 0.40, -0.42, 0.42, z0 + 0.10, z0 + 0.38, mk)
        mf.fbox(fr, -0.24, 0.38, -0.28, 0.28, z0 + 0.38, z0 + 0.48, mk)
        mf.fbox(fr, -0.40, -0.24, -0.29, 0.29, z0 + 0.38, z0 + 0.92, mk)
        for sy in (-0.36, 0.36):
            mf.fbox(fr, -0.36, 0.36, sy - 0.07, sy + 0.07, z0 + 0.38, z0 + 0.64, mk)

def add_sofa(mf, cx, cy, z0, yaw_deg=0.0, L=2.15, mk="leather"):
    fr = Frame2D(A_FRM.xy(cx, cy), A_FRM.xy(cx + math.cos(math.radians(yaw_deg)), cy + math.sin(math.radians(yaw_deg))))
    hl = 0.5 * L
    mf.fbox(fr, -0.44, 0.44, -hl, hl, z0, z0 + 0.10, "walnut")
    mf.fbox(fr, -0.44, 0.44, -hl, hl, z0 + 0.10, z0 + 0.38, mk)
    mf.fbox(fr, -0.44, -0.26, -hl + 0.14, hl - 0.14, z0 + 0.38, z0 + 0.92, mk)
    for sy in (-hl + 0.07, hl - 0.07):
        mf.fbox(fr, -0.42, 0.42, sy - 0.07, sy + 0.07, z0 + 0.38, z0 + 0.65, mk)
    # 3 distinct seat cushions
    cw = (L - 0.34) / 3.0
    for i in range(3):
        ya = -hl + 0.17 + i * cw
        mf.fbox(fr, -0.25, 0.42, ya + 0.015, ya + cw - 0.015, z0 + 0.38, z0 + 0.49, mk)

def add_laptop(mf, fr, sc, dc, z0):
    mf.fbox(fr, sc - 0.18, sc + 0.18, dc - 0.12, dc + 0.12, z0, z0 + 0.018, "charcoal")
    mf.fbox(fr, sc - 0.18, sc + 0.18, dc + 0.10, dc + 0.12, z0 + 0.018, z0 + 0.25, "charcoal")
    uv01 = [(0, 0), (1, 0), (1, 1), (0, 1)]
    mf.quad(fr.pt(sc - 0.16, dc + 0.097, z0 + 0.035), fr.pt(sc + 0.16, dc + 0.097, z0 + 0.035),
            fr.pt(sc + 0.16, dc + 0.097, z0 + 0.235), fr.pt(sc - 0.16, dc + 0.097, z0 + 0.235), "tex_laptop", uvs=uv01)

def add_bed_desk_set(mf, sx, dy, z0, face="+E"):
    """Grounded student bedroom twin-XL bed (wood headboard, mattress, gold quilt, pillow) + Shaker study desk & chair."""
    sgn = 1.0 if face == "+E" else -1.0
    # Bed (2.05m x 1.05m)
    mf.box(sx - 1.02, sx + 1.02, dy - 0.52, dy + 0.52, z0, z0 + 0.34, "walnut")
    mf.box(sx - 0.98, sx + 0.98, dy - 0.48, dy + 0.48, z0 + 0.34, z0 + 0.54, "bed_linen")
    qa, qb = (sx - 0.35, sx + 0.98) if sgn > 0 else (sx - 0.98, sx + 0.35)
    mf.box(qa, qb, dy - 0.49, dy + 0.49, z0 + 0.54, z0 + 0.58, "navy")
    hb0, hb1 = (sx - 1.06, sx - 1.02) if sgn > 0 else (sx + 1.02, sx + 1.06)
    mf.box(hb0, hb1, dy - 0.54, dy + 0.54, z0, z0 + 1.04, "walnut")
    px = sx - 0.72 if sgn > 0 else sx + 0.72
    mf.box(px - 0.20, px + 0.20, dy - 0.34, dy + 0.34, z0 + 0.54, z0 + 0.66, "bed_linen")

def add_baby_grand_piano(mf, cx, cy, z0):
    """Sculpted glossy ebony Baby Grand Piano in Library corner (matching acacia_plan_gallery_3.jpeg!)."""
    # 3 tapered ebony legs + pedal lyre
    for ox, oy in [(-0.62, -0.52), (0.62, -0.52), (0.0, 0.78)]:
        wx, wy = A_FRM.xy(cx + ox, cy + oy)
        mf.cyl_z(wx, wy, z0, z0 + 0.72, 0.036, 0.052, segs=12, mk="ebony")
    mf.box(cx - 0.14, cx + 0.14, cy - 0.30, cy - 0.22, z0 + 0.05, z0 + 0.72, "brass")
    # Rim & curved tail body (stepped sculpted glossy ebony tiers)
    mf.box(cx - 0.74, cx + 0.74, cy - 0.62, cy + 0.15, z0 + 0.72, z0 + 0.98, "ebony")
    mf.box(cx - 0.54, cx + 0.54, cy + 0.15, cy + 0.88, z0 + 0.72, z0 + 0.98, "ebony")
    # Keyboard bed + white keys + crisp raised black sharp keys!
    mf.box(cx - 0.66, cx + 0.66, cy - 0.84, cy - 0.62, z0 + 0.72, z0 + 0.77, "porcelain")
    for k in range(18):
        if k % 7 in (2, 6): continue
        kx = cx - 0.58 + k * 0.068
        mf.box(kx - 0.016, kx + 0.016, cy - 0.74, cy - 0.63, z0 + 0.77, z0 + 0.80, "ebony")
    # Angled open ebony piano lid propped cleanly on brass lid stick!
    mf.quad(A_FRM.pt(cx - 0.72, cy - 0.56, z0 + 0.98), A_FRM.pt(cx + 0.72, cy - 0.56, z0 + 1.48),
            A_FRM.pt(cx + 0.52, cy + 0.86, z0 + 1.48), A_FRM.pt(cx - 0.52, cy + 0.86, z0 + 0.98), "ebony")
    mf.cyl_axis(A_FRM.pt(cx + 0.64, cy - 0.36, z0 + 0.98), A_FRM.pt(cx + 0.64, cy - 0.36, z0 + 1.44), 0.012, "brass", segs=8)
    # Matching ebony piano bench
    mf.box(cx - 0.36, cx + 0.36, cy - 1.24, cy - 0.94, z0 + 0.44, z0 + 0.50, "ebony")
    for ox in (-0.32, 0.32):
        for oy in (-1.20, -0.98):
            mf.box(cx + ox - 0.025, cx + ox + 0.025, cy + oy - 0.025, cy + oy + 0.025, z0, z0 + 0.44, "ebony")

def add_bookcase(mf, fr, sc, w, z0, h=2.05, depth=0.34):
    """Walnut Tudor bookcase stocked cleanly with alternating red, navy & forest-green bound books."""
    hw = 0.5 * w; t = 0.036
    mf.fbox(fr, sc - hw, sc - hw + t, 0.0, depth, z0, z0 + h, "walnut")
    mf.fbox(fr, sc + hw - t, sc + hw, 0.0, depth, z0, z0 + h, "walnut")
    mf.fbox(fr, sc - hw + t, sc + hw - t, 0.0, 0.025, z0, z0 + h, "walnut")
    b_mats = ("book_red", "navy", "book_green", "walnut", "book_red", "navy")
    for k in range(5):
        zs = z0 + 0.06 + k * ((h - 0.12) / 4.0)
        mf.fbox(fr, sc - hw + t, sc + hw - t, 0.025, depth, zs, zs + 0.030, "walnut")
        if k < 4:
            n_bk = max(6, int((w - 2 * t) / 0.12))
            bw = (w - 2 * t - 0.08) / n_bk
            for bi in range(n_bk):
                bx0 = sc - hw + t + 0.04 + bi * bw
                bh = 0.24 + 0.07 * ((bi * 3 + k) % 3) / 2.0
                mf.fbox(fr, bx0 + 0.005, bx0 + bw - 0.005, 0.06, depth - 0.05, zs + 0.030, zs + 0.030 + bh, b_mats[(bi + k) % len(b_mats)])

def add_banker_lamp(mf, sx, dy, z0):
    """Classic brass & emerald-glass library/study bankers lamp."""
    wx, wy = A_FRM.xy(sx, dy)
    mf.cyl_z(wx, wy, z0, z0 + 0.03, 0.09, 0.08, segs=14, mk="brass")
    mf.cyl_z(wx, wy, z0 + 0.03, z0 + 0.34, 0.014, 0.012, segs=10, mk="brass")
    mf.box(sx - 0.13, sx + 0.13, dy - 0.07, dy + 0.07, z0 + 0.34, z0 + 0.42, "banker_grn")

def add_hollow_bath(ms, mf, s0, s1, d0, d1, z0, z1, n_sinks=3, lights_col=None, root=None, tag="1F", east_wins=(), west_door=None):
    """Full-height 4-wall white subway-tiled Bath w/ hollow porcelain Shaker vanity, mirror, LED bar,
    stainless towel dispenser/open-chute bin, ADA stall w/ 3D porcelain toilet, chrome grab bars & ceiling drum!
    """
    ms.box(s0 + 0.02, s1 - 0.02, d0 + 0.02, d1 - 0.02, z0, z0 + 0.012, "bath_flr")
    ms.box(s0 + 0.02, s1 - 0.02, d1 - 0.06, d1 - 0.02, z0, z1, "subway_tile")
    if west_door:
        wa, wb = west_door
        if wa - (d0 + 0.02) > 0.05:
            ms.box(s0 + 0.02, s0 + 0.06, d0 + 0.02, wa, z0, z1, "subway_tile")
        if (d1 - 0.06) - wb > 0.05:
            ms.box(s0 + 0.02, s0 + 0.06, wb, d1 - 0.06, z0, z1, "subway_tile")
        zt_d = min(z1 - 0.22, z0 + 2.25)
        ms.box(s0 + 0.02, s0 + 0.06, wa, wb, zt_d, z1, "subway_tile")
    else:
        ms.box(s0 + 0.02, s0 + 0.06, d0 + 0.02, d1 - 0.06, z0, z1, "subway_tile")
    if east_wins:
        # Tile cleanly around East exterior frosted windows (wainscot + header + inter-window piers)
        ms.box(s1 - 0.06, s1 - 0.02, d0 + 0.02, d1 - 0.06, z0, 1.40, "subway_tile")
        ms.box(s1 - 0.06, s1 - 0.02, d0 + 0.02, d1 - 0.06, 3.22, z1, "subway_tile")
        cur_d = d0 + 0.02
        for wa, wb in sorted(east_wins):
            if wa - cur_d > 0.06:
                ms.box(s1 - 0.06, s1 - 0.02, cur_d, wa, 1.40, 3.22, "subway_tile")
            cur_d = max(cur_d, wb)
        if (d1 - 0.06) - cur_d > 0.06:
            ms.box(s1 - 0.06, s1 - 0.02, cur_d, d1 - 0.06, 1.40, 3.22, "subway_tile")
    else:
        ms.box(s1 - 0.06, s1 - 0.02, d0 + 0.02, d1 - 0.06, z0, z1, "subway_tile")
    # Shaker walnut vanity along North tile wall (d=[d1-0.66..d1-0.08], s=[s0+0.35..s1-0.95])
    vx0, vx1, vy0, vy1 = s0 + 0.35, s1 - 0.95, d1 - 0.66, d1 - 0.08
    vw = vx1 - vx0; step = vw / n_sinks
    mf.box(vx0, vx1, vy0 + 0.06, vy1, z0 + 0.012, z0 + 0.14, "walnut")
    mf.box(vx0, vx1, vy0, vy1, z0 + 0.14, z0 + 0.66, "walnut")
    mf.box(vx0, vx1, vy0, vy0 + 0.10, z0 + 0.66, z0 + 0.80, "walnut")
    zt, ztop = z0 + 0.80, z0 + 0.85
    cur = vx0 - 0.02
    for i in range(n_sinks):
        sc = vx0 + (i + 0.5) * step
        mf.box(vx0 + i * step + 0.04, vx0 + (i + 1) * step - 0.04, vy0 - 0.022, vy0, z0 + 0.18, z0 + 0.75, "oak_trim")
        mf.box(sc - 0.06, sc + 0.06, vy0 - 0.040, vy0 - 0.022, z0 + 0.60, z0 + 0.63, "chrome")
        # Counter strips around hollow porcelain basin
        mf.box(cur, sc - 0.24, vy0 - 0.02, vy1, zt, ztop, "limestone")
        mf.box(sc - 0.24, sc + 0.24, vy0 - 0.02, vy0 + 0.11, zt, ztop, "limestone")
        mf.box(sc - 0.24, sc + 0.24, vy1 - 0.11, vy1, zt, ztop, "limestone")
        # True 5-wall hollow recessed porcelain sink basin + chrome faucet!
        mf.box(sc - 0.24, sc + 0.24, vy0 + 0.11, vy1 - 0.11, zt - 0.13, zt - 0.10, "porcelain")
        mf.box(sc - 0.24, sc - 0.20, vy0 + 0.11, vy1 - 0.11, zt - 0.10, ztop, "porcelain")
        mf.box(sc + 0.20, sc + 0.24, vy0 + 0.11, vy1 - 0.11, zt - 0.10, ztop, "porcelain")
        mf.box(sc - 0.20, sc + 0.20, vy0 + 0.11, vy0 + 0.15, zt - 0.10, ztop, "porcelain")
        mf.box(sc - 0.20, sc + 0.20, vy1 - 0.15, vy1 - 0.11, zt - 0.10, ztop, "porcelain")
        fx, fy = A_FRM.xy(sc, vy1 - 0.05)
        mf.cyl_z(fx, fy, ztop, ztop + 0.19, 0.016, 0.014, segs=12, mk="chrome")
        mf.cyl_axis(A_FRM.pt(sc, vy1 - 0.05, ztop + 0.19), A_FRM.pt(sc, vy1 - 0.20, ztop + 0.17), 0.013, "chrome", segs=10)
        cur = sc + 0.24
    mf.box(cur, vx1 + 0.02, vy0 - 0.02, vy1, zt, ztop, "limestone")
    # Mirror + Linear LED Vanity Bar + Brushed-Stainless Towel Dispenser & Open-Chute Bin
    mf.box(vx0 + 0.04, vx1 - 0.04, d1 - 0.11, d1 - 0.08, z0 + 1.05, z0 + 1.98, "walnut")
    mf.box(vx0 + 0.12, vx1 - 0.12, d1 - 0.12, d1 - 0.11, z0 + 1.12, z0 + 1.91, "mirror")
    mf.box(vx0 + 0.18, vx1 - 0.18, d1 - 0.16, d1 - 0.08, z0 + 2.04, z0 + 2.12, "led_cool")
    mf.box(vx1 + 0.18, vx1 + 0.58, d1 - 0.20, d1 - 0.08, z0 + 1.18, z0 + 1.60, "stainless")
    mf.box(vx1 + 0.24, vx1 + 0.52, d1 - 0.21, d1 - 0.19, z0 + 1.21, z0 + 1.25, "charcoal")
    mf.box(vx1 + 0.20, vx1 + 0.56, d1 - 0.34, d1 - 0.09, z0 + 0.012, z0 + 0.62, "stainless")
    mf.box(vx1 + 0.24, vx1 + 0.52, d1 - 0.30, d1 - 0.13, z0 + 0.62, z0 + 0.635, "charcoal")
    # Wide-Open ADA Toilet Stall on West side w/ sculpted 3D porcelain toilet & chrome grab bars!
    mf.box(s0 + 0.08, s0 + 1.45, d0 + 1.38, d0 + 1.44, z0 + 0.26, z0 + 2.04, "charcoal")
    tx, ty = A_FRM.xy(s0 + 0.62, d0 + 0.68)
    mf.box(s0 + 0.10, s0 + 0.34, d0 + 0.44, d0 + 0.92, z0 + 0.44, z0 + 0.90, "porcelain")
    mf.cyl_z(tx, ty, z0 + 0.012, z0 + 0.42, 0.15, 0.20, segs=18, mk="porcelain")
    mf.cyl_z(tx, ty, z0 + 0.42, z0 + 0.45, 0.20, 0.20, segs=18, mk="porcelain")
    mf.cyl_axis(A_FRM.pt(s0 + 0.14, d0 + 0.16, z0 + 0.88), A_FRM.pt(s0 + 1.20, d0 + 0.16, z0 + 0.88), 0.019, "chrome", segs=10)
    mf.cyl_axis(A_FRM.pt(s0 + 0.14, d0 + 0.35, z0 + 0.88), A_FRM.pt(s0 + 0.14, d0 + 1.25, z0 + 0.88), 0.019, "chrome", segs=10)
    # Visible brass flush ceiling drum + invisible AREA light
    add_ceiling_fixture(mf, 0.5 * (s0 + s1), 0.5 * (d0 + d1), z1, kind="drum")
    if lights_col:
        lx, ly = A_FRM.xy(0.5 * (s0 + s1), 0.5 * (d0 + d1))
        add_area_light(f"Light_Bath_{tag}", lights_col, root, lx, ly, z1 - 0.12, 2.0, 1.4, 210.0, (0.98, 0.99, 1.0))

def build_interior_l1(ms, mf, lights_col, root):
    """Complete 1F matching acacia_plan_gallery_3.jpeg: 2-Story Entry Lobby w/ inlaid ACACIA Crest & Oak Staircase,
    Founders' Room, Tudor Library w/ Brick Hearth & Baby Grand Piano, Heritage Banquet Room w/ Trophy Cases,
    Study Hall, SW Arched Sun Room, North Wing Rooms 101..105 & 4-Wall Subway-Tiled ADA Bath!
    """
    z0, z1 = Z_L1, Z_L1C
    ins = 0.32; t = 0.14
    ns0, ns1, nd0, nd1 = W_NORTH; ms0, ms1, md0, md1 = W_MAIN; ss0, ss1, sd0, sd1 = W_SUN; ts0, ts1, td0, td1 = W_TOWER
    # Flush parallel 1F floor slabs & 1F ceiling (open-to-below 2-story Lobby Atrium over s=[-4.0..2.2], d=[-8.4..-2.4]!)
    ms.box(ns0 + ins, ns1 - ins, nd0 + ins, nd1 - ins, z0 - t, z0, "oak_flr")
    ms.box(ms0 + ins, ms1 - ins, md0 + ins, nd0 + ins, z0 - t, z0, "oak_flr")
    ms.box(ms0 + ins, 2.80, -8.50, -2.20, z0, z0 + 0.012, "terrazzo")  # Grand Lobby terrazzo floor!
    ms.box(ss0 + ins, ss1, sd0 + ins, md0 + ins, z0 - t, z0, "terrazzo")  # SW Sun Room floor!
    ms.box(ts0, ts1 - ins, td0 + ins, md0 + ins, z0 - t, z0, "terrazzo")  # SE Stair Tower floor!
    # 1F Ceilings (open over 2-story Entry Lobby Atrium s=[-4.0..2.4], d=[-8.5..-2.2]!)
    ms.box(ns0 + ins, ns1 - ins, nd0 + ins, nd1 - ins, z1, z1 + t, "ceiling")
    ms.box(ms0 + ins, ms1 - ins, -2.20, nd0 + ins, z1, z1 + t, "ceiling")
    ms.box(2.40, ms1 - ins, -8.50, -2.20, z1, z1 + t, "ceiling")
    ms.box(ms0 + ins, ms1 - ins, md0 + ins, -8.50, z1, z1 + t, "ceiling")
    ms.box(ss0 + ins, ss1, sd0 + ins, md0 + ins, z1, z1 + t, "ceiling")

    # 1. COHERENT 1F PARTITIONS (matching acacia_plan_gallery_3.jpeg!)
    add_partition(ms, -4.00, -8.50, 10.02, -8.50, z0, z1, doors=[(1.8, 3.8), (8.2, 10.2)], mk="plaster")  # Lobby/Library divider
    add_partition(ms, 2.40, -20.32, 2.40, -8.50, z0, z1, doors=[(1.5, 3.6), (8.2, 10.2)], mk="plaster")   # Library/Heritage divider
    add_partition(ms, 6.80, -20.32, 6.80, -8.50, z0, z1, doors=[(1.8, 3.6), (8.0, 9.8)], mk="plaster")    # Heritage/Study Hall divider
    add_partition(ms, -4.00, -2.20, 10.02, -2.20, z0, z1, doors=[(0.5, 2.0)], mk="plaster")               # North side of Lobby/Founders (clear of stairs!)
    add_partition(ms, 2.80, -2.20, 2.80, 1.55, z0, z1, doors=[(1.2, 2.6)], mk="plaster")                  # Founders' Room East wall
    add_partition(ms, -8.38, 2.55, 10.02, 2.55, z0, z1, doors=[(10.0, 11.8)], mk="plaster")               # North Wing corridor wall
    for sx in (-4.8, -1.2, 2.4, 6.0):
        add_partition(ms, sx, 2.55, sx, 7.10, z0, z1, doors=[(0.3, 1.3)], mk="plaster")                   # Rooms 101..105 dividers!
    add_partition(ms, 6.00, -8.50, 6.00, -2.20, z0, z1, doors=[(2.2, 3.4)], mk="plaster")                 # ADA Bath East wall

    # 2. GRAND 2-STORY ENTRY LOBBY (s=[-4.0..2.4], d=[-8.4..-2.3]) w/ INLAID ACACIA CREST & MONUMENTAL OAK STAIRCASE!
    uv01 = [(0, 0), (1, 0), (1, 1), (0, 1)]
    mf.quad(A_FRM.pt(-2.1, -6.2, z0 + 0.018), A_FRM.pt(-0.3, -6.2, z0 + 0.018),
            A_FRM.pt(-0.3, -4.4, z0 + 0.018), A_FRM.pt(-2.1, -4.4, z0 + 0.018), "tex_crest", uvs=uv01)
    # Grand Straight-Run Monumental Oak Staircase rising West->East along North Lobby wall (s=[-1.5..2.3], d=[-3.6..-2.35], Z_L1->Z_L2)!
    n_st = 14; dx = 3.80 / n_st; dz = (Z_L2 - Z_L1) / n_st
    for i in range(n_st):
        sa = -1.50 + i * dx; sb = sa + dx; zt = Z_L1 + (i + 1) * dz
        ms.box(sa, sb, -3.55, -2.35, Z_L1, zt, "oak_trim")
    mf.cyl_axis(A_FRM.pt(-1.50, -3.52, Z_L1 + 0.94), A_FRM.pt(2.30, -3.52, Z_L2 + 0.94), 0.028, "walnut", segs=10)
    for k in range(8):
        t_k = k / 7.0; px, py = A_FRM.xy(-1.50 + t_k * 3.80, -3.52); pz = Z_L1 + t_k * (Z_L2 - Z_L1)
        mf.cyl_z(px, py, pz, pz + 0.94, 0.018, 0.018, segs=8, mk="iron")
    # Founders' Wall Bronze Plaque + East Lobby Reception Console, Framed Charter & Leather Accent Chair!
    fr_fw = Frame2D(A_FRM.xy(-0.05, -8.38), A_FRM.xy(2.25, -8.38))
    mf.art_panel(fr_fw, 0.15, 2.15, 0.0, 0.05, z0 + 1.35, z0 + 2.48, "+D", "tex_founders", "walnut")
    # East Lobby Reception Console against North wall (s=[3.15..5.15], d=[-2.85..-2.35]) + Brass Lamp + Framed Charter
    mf.box(3.15, 5.15, -2.85, -2.35, z0 + 0.78, z0 + 0.84, "walnut")
    for ox in (3.25, 5.05):
        for oy in (-2.78, -2.42):
            mf.box(ox - 0.035, ox + 0.035, oy - 0.035, oy + 0.035, z0, z0 + 0.78, "walnut")
    add_banker_lamp(mf, 3.65, -2.60, z0 + 0.84)
    fr_lc = Frame2D(A_FRM.xy(5.05, -2.32), A_FRM.xy(3.25, -2.32))
    mf.art_panel(fr_lc, 0.25, 1.55, 0.0, 0.05, z0 + 1.42, z0 + 2.38, "+D", "tex_charter", "gold")
    add_chair(mf, 4.15, -5.60, z0, yaw_deg=180.0, mk="leather", style="club")
    add_ceiling_fixture(mf, -0.8, -5.3, Z_L2C, kind="pendant")
    lx, ly = A_FRM.xy(-0.8, -5.3)
    add_area_light("Light_Lobby_Atrium", lights_col, root, lx, ly, Z_L2C - 0.35, 3.0, 2.6, 420.0, (1.0, 0.94, 0.82))

    # 3. FOUNDERS' ROOM (s=[-3.9..2.6], d=[-2.1..1.5]) w/ Built-In Walnut Bookcase & Lit Hallway!
    cx_f, cy_f = A_FRM.xy(-0.8, -0.3)
    mf.cyl_z(cx_f, cy_f, z0 + 0.72, z0 + 0.77, 0.78, 0.78, segs=24, mk="walnut")
    mf.cyl_z(cx_f, cy_f, z0, z0 + 0.72, 0.14, 0.10, segs=16, mk="walnut")
    for ang in (45, 135, 225, 315):
        r_c = 1.05; add_chair(mf, -0.8 + r_c*math.cos(math.radians(ang)), -0.3 + r_c*math.sin(math.radians(ang)), z0, yaw_deg=ang + 180)
    fr_fb = Frame2D(A_FRM.xy(1.60, 1.45), A_FRM.xy(-2.40, 1.45))
    add_bookcase(mf, fr_fb, 2.0, 2.6, z0, h=2.15, depth=0.34)
    add_ceiling_fixture(mf, -0.8, -0.3, z1, kind="pendant")
    add_area_light("Light_Founders", lights_col, root, cx_f, cy_f, z1 - 0.14, 2.2, 1.8, 240.0)
    hx, hy = A_FRM.xy(4.8, -0.4)
    add_area_light("Light_Hall1F", lights_col, root, hx, hy, z1 - 0.14, 2.0, 2.0, 180.0)

    # 4. GRAND TUDOR LIBRARY & LIVING HALL (s=[-4.0..2.3], d=[-20.3..-8.6] — Fireplace, Baby Grand Piano, Leather Sofas!)
    # Recessed Dark-Soot Tudor Brick Fireplace on East Partition (s=[1.55..2.30], d=[-15.8..-13.2]) + Glowing Embers + Terry House Oil Painting!
    mf.box(1.55, 2.30, -15.80, -15.10, z0, z1, "brick")
    mf.box(1.55, 2.30, -13.90, -13.20, z0, z1, "brick")
    mf.box(1.55, 2.30, -15.10, -13.90, z0 + 1.18, z1, "brick")
    mf.box(2.14, 2.30, -15.10, -13.90, z0, z0 + 1.18, "soot")
    mf.box(1.42, 1.55, -15.95, -13.05, z0 + 1.18, z0 + 1.32, "walnut")   # carved walnut mantel shelf
    mf.box(1.36, 1.55, -15.85, -13.15, z0, z0 + 0.08, "limestone")       # limestone hearth apron
    mf.box(1.55, 2.14, -15.10, -13.90, z0, z0 + 0.08, "limestone")       # firebox hearth floor
    mf.box(1.75, 2.08, -14.85, -14.15, z0 + 0.08, z0 + 0.24, "ember")    # warm glowing fireplace logs!
    mf.cyl_axis(A_FRM.pt(1.88, -14.82, z0 + 0.29), A_FRM.pt(1.98, -14.18, z0 + 0.29), 0.055, "walnut", segs=10)
    mf.cyl_axis(A_FRM.pt(1.84, -14.22, z0 + 0.31), A_FRM.pt(2.02, -14.78, z0 + 0.29), 0.050, "walnut", segs=10)
    fr_tp = Frame2D(A_FRM.xy(1.54, -13.30), A_FRM.xy(1.54, -15.70))
    mf.art_panel(fr_tp, 0.20, 2.20, -0.05, 0.0, z0 + 1.48, z0 + 2.65, "-D", "tex_terry", "gold")
    # Dark Tudor Walnut Ceiling Beams across Library ceiling (cleanly clear of pendants at -11.5 & -15.8!)
    for dy_b in (-10.0, -13.0, -17.2, -19.6):
        ms.box(-3.95, 2.30, dy_b - 0.10, dy_b + 0.10, z1 - 0.16, z1, "walnut")
    # Plush Leather Sofa Grouping & Oak Coffee Table w/ Hardcover Books facing Fireplace on Gold-Bordered Rug!
    mf.box(-2.90, 0.80, -16.80, -12.20, z0, z0 + 0.014, "rug_gold")
    add_sofa(mf, -1.95, -14.50, z0 + 0.014, yaw_deg=0.0, L=2.25, mk="leather")
    add_chair(mf, -0.45, -16.10, z0 + 0.014, yaw_deg=90.0, mk="leather", style="club")
    add_chair(mf, -0.45, -12.90, z0 + 0.014, yaw_deg=-90.0, mk="leather", style="club")
    mf.box(-0.95, 0.05, -15.15, -13.85, z0 + 0.42, z0 + 0.47, "walnut")
    mf.box(-0.70, -0.35, -14.70, -14.32, z0 + 0.47, z0 + 0.51, "book_red")
    mf.box(-0.68, -0.38, -14.68, -14.34, z0 + 0.51, z0 + 0.545, "navy")
    mf.cyl_z(*A_FRM.xy(-0.22, -14.35), z0 + 0.47, z0 + 0.50, 0.12, 0.11, segs=16, mk="brass")
    for ox in (-0.86, -0.04):
        for oy in (-15.06, -13.94):
            mf.box(ox - 0.03, ox + 0.03, oy - 0.03, oy + 0.03, z0 + 0.014, z0 + 0.42, "walnut")
    # Sculpted Glossy Ebony Baby Grand Piano in South Library Corner (s=-1.2, d=-18.4, exact acacia_plan_gallery_3.jpeg!)
    add_baby_grand_piano(mf, -1.10, -18.40, z0)
    # Visible Heritage Brass Chandeliers + Library Lights
    for dy_l in (-11.5, -15.8):
        add_ceiling_fixture(mf, -0.8, dy_l, z1, kind="pendant")
        lx, ly = A_FRM.xy(-0.8, dy_l)
        add_area_light(f"Light_Lib_{int(abs(dy_l))}", lights_col, root, lx, ly, z1 - 0.14, 3.0, 2.6, 320.0)

    # 5. HERITAGE BANQUET ROOM (s=[2.5..6.7], d=[-20.3..-8.6] — 12-Seat Dressed Walnut Table & Twin Trophy Cases!)
    mf.box(3.85, 5.45, -17.60, -11.40, z0 + 0.72, z0 + 0.78, "walnut")
    for dy_p in (-16.6, -14.5, -12.4):
        mf.box(4.35, 4.95, dy_p - 0.14, dy_p + 0.14, z0, z0 + 0.72, "walnut")
    for dy_c in (-16.8, -15.6, -14.4, -13.2, -12.0):
        add_chair(mf, 3.35, dy_c, z0, yaw_deg=0.0, mk="leather")
        add_chair(mf, 5.95, dy_c, z0, yaw_deg=180.0, mk="leather")
    add_chair(mf, 4.65, -18.25, z0, yaw_deg=90.0, mk="leather")
    add_chair(mf, 4.65, -10.75, z0, yaw_deg=-90.0, mk="leather")
    # Dressed table centerpieces (gold candelabra, navy folios & glasses)
    for dy_k in (-16.0, -14.5, -13.0):
        kx, ky = A_FRM.xy(4.65, dy_k)
        mf.cyl_z(kx, ky, z0 + 0.78, z0 + 1.02, 0.055, 0.032, segs=16, mk="gold")
        mf.box(4.05, 4.32, dy_k - 0.14, dy_k + 0.14, z0 + 0.78, z0 + 0.80, "navy")
        mf.box(4.98, 5.25, dy_k - 0.14, dy_k + 0.14, z0 + 0.78, z0 + 0.80, "navy")
    # Illuminated Walnut Chapter Trophy Display Cabinet on East Wall (s=6.32..6.70, d=-16.0..-13.0) + Charter & Composite!
    mf.box(6.34, 6.70, -16.0, -13.0, z0, z0 + 0.72, "walnut")
    mf.box(6.34, 6.70, -16.0, -15.92, z0 + 0.72, z0 + 2.35, "walnut")
    mf.box(6.34, 6.70, -13.08, -13.0, z0 + 0.72, z0 + 2.35, "walnut")
    mf.box(6.34, 6.70, -16.0, -13.0, z0 + 2.35, z0 + 2.45, "walnut")
    mf.box(6.65, 6.70, -15.92, -13.08, z0 + 0.72, z0 + 2.35, "walnut")
    for zs_t in (z0 + 1.24, z0 + 1.78):
        mf.box(6.36, 6.65, -15.92, -13.08, zs_t, zs_t + 0.03, "walnut")
        for dy_t in (-15.3, -14.5, -13.7):
            tx, ty = A_FRM.xy(6.50, dy_t)
            mf.cyl_z(tx, ty, zs_t + 0.03, zs_t + 0.14, 0.06, 0.03, segs=14, mk="gold")
            mf.cyl_z(tx, ty, zs_t + 0.14, zs_t + 0.32, 0.04, 0.09, segs=14, mk="gold")
    fr_ch = Frame2D(A_FRM.xy(2.55, -12.0), A_FRM.xy(2.55, -17.0))
    mf.art_panel(fr_ch, 0.4, 2.2, 0.0, 0.05, z0 + 1.35, z0 + 2.48, "+D", "tex_charter", "gold")
    mf.art_panel(fr_ch, 2.8, 4.6, 0.0, 0.05, z0 + 1.35, z0 + 2.48, "+D", "tex_comp", "walnut")
    add_ceiling_fixture(mf, 4.65, -14.5, z1, kind="pendant")
    lx, ly = A_FRM.xy(4.65, -14.5)
    add_area_light("Light_Heritage", lights_col, root, lx, ly, z1 - 0.14, 2.8, 4.4, 340.0)

    # 6. STUDY HALL (s=[6.9..10.0], d=[-20.3..-8.6] — 3 Chapter Study Tables w/ Bankers Lamps, Laptops, Bookcase & Whiteboard!)
    for dy_s in (-17.8, -14.5, -11.2):
        mf.box(7.65, 9.35, dy_s - 0.62, dy_s + 0.62, z0 + 0.72, z0 + 0.77, "oak_trim")
        for ox in (7.75, 9.25):
            for oy in (-0.54, 0.54):
                mf.box(ox - 0.035, ox + 0.035, dy_s + oy - 0.035, dy_s + oy + 0.035, z0, z0 + 0.72, "walnut")
        add_laptop(mf, Frame2D(A_FRM.xy(8.50, dy_s - 0.15), A_FRM.xy(9.50, dy_s - 0.15)), 0.0, 0.0, z0 + 0.77)
        add_banker_lamp(mf, 7.92, dy_s + 0.34, z0 + 0.77)
        add_chair(mf, 8.50, dy_s - 1.02, z0, yaw_deg=90.0, mk="navy")
        add_chair(mf, 8.50, dy_s + 1.02, z0, yaw_deg=-90.0, mk="navy")
        add_ceiling_fixture(mf, 8.50, dy_s, z1, kind="troffer")
    fr_sb = Frame2D(A_FRM.xy(6.95, -12.6), A_FRM.xy(6.95, -16.4))
    mf.art_panel(fr_sb, 0.3, 3.5, 0.0, 0.05, z0 + 1.25, z0 + 2.48, "+D", "tex_study", "stainless")
    fr_stbk = Frame2D(A_FRM.xy(9.55, -8.62), A_FRM.xy(7.25, -8.62))
    add_bookcase(mf, fr_stbk, 1.15, 2.10, z0, h=2.15, depth=0.34)
    lx, ly = A_FRM.xy(8.5, -14.5)
    add_area_light("Light_StudyHall", lights_col, root, lx, ly, z1 - 0.14, 2.2, 5.2, 320.0, (0.98, 0.98, 1.0))

    # 7. SW ARCHED SUN ROOM (s=[-4.0..3.6], d=[-23.5..-20.8]) & 1F ADA BATH + NORTH WING ROOMS 101..105!
    cx_sr, cy_sr = A_FRM.xy(-0.3, -22.2)
    mf.cyl_z(cx_sr, cy_sr, z0 + 0.72, z0 + 0.77, 0.72, 0.72, segs=22, mk="oak_trim")
    mf.cyl_z(cx_sr, cy_sr, z0, z0 + 0.72, 0.12, 0.09, segs=14, mk="walnut")
    mf.cyl_z(cx_sr, cy_sr, z0 + 0.77, z0 + 0.94, 0.11, 0.14, segs=16, mk="porcelain")
    mf.uv_sphere(cx_sr, cy_sr, z0 + 1.04, 0.16, "foliage_lt", segs=12, rings=8)
    for ang in (30, 150, 210, 330):
        add_chair(mf, -0.3 + 0.98*math.cos(math.radians(ang)), -22.2 + 0.98*math.sin(math.radians(ang)), z0, yaw_deg=ang + 180, mk="navy")
    add_ceiling_fixture(mf, -0.3, -22.2, z1, kind="drum")
    add_area_light("Light_SunRoom", lights_col, root, cx_sr, cy_sr, z1 - 0.14, 3.6, 1.8, 240.0)

    # 1F ADA Bath (s=[6.08..9.98], d=[-8.42..-2.28]) w/ 3 hollow porcelain basins, open West door & frosted East windows!
    add_hollow_bath(ms, mf, 6.08, 9.98, -8.42, -2.28, z0, z1, n_sinks=3, lights_col=lights_col, root=root, tag="1F",
                    east_wins=[(-8.22, -6.72), (-4.82, -3.32)], west_door=(-6.34, -5.06))
    # North Wing 1F Student Rooms 101..105 (s=[-8.3..9.9], d=[2.65..7.0])
    for sx in (-6.6, -3.0, 0.6, 4.2, 7.8):
        add_bed_desk_set(mf, sx, 5.75, z0, face="+E")
        mf.box(sx - 0.60, sx + 0.60, 2.95, 3.65, z0 + 0.72, z0 + 0.77, "oak_trim")
        for ox in (sx - 0.54, sx + 0.54):
            mf.box(ox - 0.03, ox + 0.03, 3.02, 3.58, z0, z0 + 0.72, "walnut")
        add_chair(mf, sx, 4.12, z0, yaw_deg=-90.0, mk="navy")
    lx, ly = A_FRM.xy(0.6, 4.5)
    add_area_light("Light_North1F", lights_col, root, lx, ly, z1 - 0.14, 6.0, 2.4, 280.0)
