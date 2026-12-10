import math
from bchm_common import (
    B_FRM, Frame2D, Z_BASE, Z_L1C, Z_L2, Z_L2C, Z_L3, Z_L3C, Z_NW1, Z_IC1,
    W_EN, W_EP, W_SH, W_SP, W_CONN, W_W81, W_NW1, W_IC1, add_area_light,
)
from bchm_props import (
    add_led_troffer, add_ceiling_drum, add_ceiling_can, add_safety_shower,
    add_conf_table_props, add_potted_plant, add_lobby_vitrine_artifacts,
)

def add_floor_ceiling_slabs(ms, z_flr, z_ceil, mk_en="terrazzo", mk_sh="oak_flr", mk_w81="lab_flr",
                            floor_stair_hole=False, ceil_stair_hole=False, include_annexes=False):
    """Parallel flush interior floor & ceiling slabs tucked 0.02m inside 0.38m exterior walls (0 grass/sky leaks!)."""
    ins = 0.36; t = 0.14
    en_s0, en_s1, en_d0, en_d1 = W_EN
    ep_s0, ep_s1, ep_d0, ep_d1 = W_EP
    sh_s0, sh_s1, sh_d0, sh_d1 = W_SH
    sp_s0, sp_s1, sp_d0, sp_d1 = W_SP
    cn_s0, cn_s1, cn_d0, cn_d1 = W_CONN
    w8_s0, w8_s1, w8_d0, w8_d1 = W_W81

    # East-North Wing floor (split cleanly around stairwell s=[4.00..9.60], d=[12.80..17.60] if floor_stair_hole)
    if floor_stair_hole:
        ms.box(en_s0 + ins, en_s1 - ins, en_d0 + ins, 12.80, z_flr - t, z_flr, mk_en)
        ms.box(9.60, en_s1 - ins, 12.80, 17.60, z_flr - t, z_flr, mk_en)
        ms.box(en_s0 + ins, en_s1 - ins, 17.60, en_d1 - ins, z_flr - t, z_flr, mk_en)
        # Solid sealed stairwell fascia rim around opening!
        ms.box(en_s0 + ins, 9.60, 12.66, 12.80, z_flr - 0.24, z_flr + 0.02, "oak_trim")
        ms.box(en_s0 + ins, 9.60, 17.60, 17.74, z_flr - 0.24, z_flr + 0.02, "oak_trim")
        ms.box(9.60, 9.74, 12.66, 17.74, z_flr - 0.24, z_flr + 0.02, "oak_trim")
    else:
        ms.box(en_s0 + ins, en_s1 - ins, en_d0 + ins, en_d1 - ins, z_flr - t, z_flr, mk_en)
    # Center proud East alcove floor
    ms.box(en_s1 - ins, ep_s1 - ins, ep_d0 + ins, ep_d1 - ins, z_flr - t, z_flr, mk_en)
    # South Historic Wing + South Portico Pavilion + SE Glass Connector
    ms.box(sh_s0 + ins, en_s0 + ins, sh_d0 + ins, sh_d1 - ins, z_flr - t, z_flr, mk_sh)
    ms.box(sp_s0 + ins, sp_s1 - ins, sp_d0 + ins, en_d0 + ins, z_flr - t, z_flr, mk_sh)
    ms.box(cn_s0, sh_s0 + ins, cn_d0 + 0.24, cn_d1 - 0.24, z_flr - t, z_flr, mk_en)
    # 1981 West Wing floor
    ms.box(w8_s0 + ins, w8_s1 - ins, w8_d0 + ins, w8_d1 - ins, z_flr - t, z_flr, mk_w81)

    # Parallel Ceiling Slabs (every wing sealed edge-to-edge, open over stairwell when ceil_stair_hole!)
    if ceil_stair_hole:
        ms.box(en_s0 + ins, en_s1 - ins, en_d0 + ins, 12.80, z_ceil, z_ceil + t, "ceiling")
        ms.box(9.60, en_s1 - ins, 12.80, 17.60, z_ceil, z_ceil + t, "ceiling")
        ms.box(en_s0 + ins, en_s1 - ins, 17.60, en_d1 - ins, z_ceil, z_ceil + t, "ceiling")
    else:
        ms.box(en_s0 + ins, en_s1 - ins, en_d0 + ins, en_d1 - ins, z_ceil, z_ceil + t, "ceiling")
    ms.box(en_s1 - ins, ep_s1 - ins, ep_d0 + ins, ep_d1 - ins, z_ceil, z_ceil + t, "ceiling")
    ms.box(sh_s0 + ins, en_s0 + ins, sh_d0 + ins, sh_d1 - ins, z_ceil, z_ceil + t, "ceiling")
    ms.box(sp_s0 + ins, sp_s1 - ins, sp_d0 + ins, en_d0 + ins, z_ceil, z_ceil + t, "ceiling")
    ms.box(cn_s0, sh_s0 + ins, cn_d0 + 0.24, cn_d1 - 0.24, z_ceil, z_ceil + t, "ceiling")
    ms.box(w8_s0 + ins, w8_s1 - ins, w8_d0 + ins, w8_d1 - ins, z_ceil, z_ceil + t, "ceiling")

    if include_annexes:
        nw_s0, nw_s1, nw_d0, nw_d1 = W_NW1
        ic_s0, ic_s1, ic_d0, ic_d1 = W_IC1
        ms.box(nw_s0 + ins, nw_s1 + ins, nw_d0 + ins, nw_d1 - ins, z_flr - t, z_flr, "lab_flr")
        ms.box(nw_s0 + ins, nw_s1 + ins, nw_d0 + ins, nw_d1 - ins, Z_NW1 - 0.36, Z_NW1 - 0.22, "ceiling")
        ms.box(ic_s0 + ins, ic_s1 + ins, ic_d0 + ins, ic_d1 - ins, z_flr - t, z_flr, "lab_flr")
        ms.box(ic_s0 + ins, ic_s1 + ins, ic_d0 + ins, ic_d1 - ins, Z_IC1 - 0.36, Z_IC1 - 0.22, "ceiling")

def add_partition(ms, s0, d0, s1, d1, z0, z1, doors=(), thick=0.14, mk="plaster", base=True):
    """Interior partition wall along (s0,d0)->(s1,d1) with open door frames & oak baseboards."""
    fr = Frame2D(B_FRM.xy(s0, d0), B_FRM.xy(s1, d1))
    holes = [(a, b, z0, min(z1 - 0.25, z0 + 2.35)) for a, b in doors]
    ms.wall_holes(fr, 0.0, fr.L, -0.5 * thick, 0.5 * thick, z0, z1, holes, mk, mk, "oak_trim")
    # Clean oak door jambs & headers
    for a, b in doors:
        zt = min(z1 - 0.25, z0 + 2.35)
        ms.fbox(fr, a - 0.04, a, -0.5 * thick - 0.015, 0.5 * thick + 0.015, z0, zt + 0.05, "oak_trim")
        ms.fbox(fr, b, b + 0.04, -0.5 * thick - 0.015, 0.5 * thick + 0.015, z0, zt + 0.05, "oak_trim")
        ms.fbox(fr, a - 0.04, b + 0.04, -0.5 * thick - 0.015, 0.5 * thick + 0.015, zt, zt + 0.06, "oak_trim")
    if base:
        cur = 0.0
        for a, b in sorted(doors):
            if a - cur > 0.10:
                ms.fbox(fr, cur, a - 0.04, -0.5 * thick - 0.012, 0.5 * thick + 0.012, z0, z0 + 0.11, "oak_trim")
            cur = max(cur, b + 0.04)
        if fr.L - cur > 0.10:
            ms.fbox(fr, cur, fr.L, -0.5 * thick - 0.012, 0.5 * thick + 0.012, z0, z0 + 0.11, "oak_trim")

def add_ada_restroom(ms, mf, z_flr, z_ceil, lights_col, root, tag="L1"):
    """Full-height 4-wall white subway-tiled ADA Restroom at s=[4.00..10.20], d=[4.30..8.80]
    with frosted West daylight window, hollow porcelain Shaker double vanity, linear LED bar,
    brushed-stainless towel dispenser & open-chute bin, wide ADA stall w/ 3D toilet & chrome grab bars!
    """
    s0, s1, d0, d1 = 4.02, 10.16, 4.32, 8.78
    # Partitions framing restroom (door open on East corridor wall s=10.20 at d=[4.6..5.7])
    add_partition(ms, 4.00, 8.80, 10.20, 8.80, z_flr, z_ceil, doors=(), mk="subway_tile", base=False)
    add_partition(ms, 4.00, 4.30, 10.20, 4.30, z_flr, z_ceil, doors=(), mk="subway_tile", base=False)
    add_partition(ms, 10.20, 4.30, 10.20, 8.80, z_flr, z_ceil, doors=[(0.30, 1.40)], mk="plaster", base=True)
    # Full-height seamless subway_tile inner liner on ALL 4 walls (clean cutout on West window d=[5.80..7.30]!)
    ms.box(s0, s1, d1 - 0.08, d1 - 0.05, z_flr, z_ceil, "subway_tile")
    ms.box(s0, s1, d0 + 0.05, d0 + 0.08, z_flr, z_ceil, "subway_tile")
    ms.box(s1 - 0.08, s1 - 0.05, 5.74, d1 - 0.08, z_flr, z_ceil, "subway_tile")
    # West wall subway tile lining cleanly split around frosted window (d=[5.78..7.32], z_flr+0.80..z_flr+3.25)
    ms.box(s0, s0 + 0.03, d0 + 0.08, 5.76, z_flr, z_ceil, "subway_tile")
    ms.box(s0, s0 + 0.03, 7.34, d1 - 0.08, z_flr, z_ceil, "subway_tile")
    ms.box(s0, s0 + 0.03, 5.76, 7.34, z_flr, z_flr + 0.78, "subway_tile")
    ms.box(s0, s0 + 0.03, 5.76, 7.34, min(z_ceil, z_flr + 3.28), z_ceil, "subway_tile")
    # Restroom ceramic tile floor pad
    ms.box(s0, s1 - 0.06, d0 + 0.06, d1 - 0.06, z_flr, z_flr + 0.012, "lab_flr")

    # 1. Double Hollow-Porcelain Shaker Vanity along North tile wall (d=[8.06..8.68], s=[5.20..8.10])
    vx0, vx1, vy0, vy1 = 5.20, 8.10, 8.06, 8.68
    mf.box(vx0, vx1, vy0 + 0.06, vy1, z_flr + 0.012, z_flr + 0.14, "walnut")     # toe kick
    mf.box(vx0, vx1, vy0, vy1, z_flr + 0.14, z_flr + 0.66, "walnut")              # lower cabinet below recessed basins
    mf.box(vx0, vx1, vy0, vy0 + 0.10, z_flr + 0.66, z_flr + 0.80, "walnut")       # front apron rail
    mf.box(vx0, 5.65, vy0 + 0.10, vy1, z_flr + 0.66, z_flr + 0.80, "walnut")      # left side apron
    mf.box(6.25, 7.05, vy0 + 0.10, vy1, z_flr + 0.66, z_flr + 0.80, "walnut")     # center divider
    mf.box(7.65, vx1, vy0 + 0.10, vy1, z_flr + 0.66, z_flr + 0.80, "walnut")      # right side apron
    # Articulated Shaker drawer & cabinet doors on front face (d=vy0)
    for px in (5.26, 6.00, 6.72, 7.42):
        mf.box(px, px + 0.62, vy0 - 0.025, vy0, z_flr + 0.18, z_flr + 0.75, "oak_trim")
        mf.box(px + 0.25, px + 0.37, vy0 - 0.045, vy0 - 0.025, z_flr + 0.60, z_flr + 0.64, "chrome")
    # Countertop deck with TWO TRUE HOLLOW RECESSED PORCELAIN BASINS (zero solid cap!)
    zt = z_flr + 0.80; ztop = z_flr + 0.85
    mf.box(vx0 - 0.03, 5.65, vy0 - 0.02, vy1, zt, ztop, "limestone")
    mf.box(6.25, 7.05, vy0 - 0.02, vy1, zt, ztop, "limestone")
    mf.box(7.65, vx1 + 0.03, vy0 - 0.02, vy1, zt, ztop, "limestone")
    for sx_c in (5.95, 7.35):
        mf.box(sx_c - 0.30, sx_c + 0.30, vy0 - 0.02, vy0 + 0.12, zt, ztop, "limestone")
        mf.box(sx_c - 0.30, sx_c + 0.30, vy1 - 0.12, vy1, zt, ztop, "limestone")
        # Hollow recessed porcelain basin bottom & side walls
        mf.box(sx_c - 0.28, sx_c + 0.28, vy0 + 0.12, vy1 - 0.12, zt - 0.14, zt - 0.11, "porcelain")
        mf.box(sx_c - 0.28, sx_c - 0.24, vy0 + 0.12, vy1 - 0.12, zt - 0.11, ztop, "porcelain")
        mf.box(sx_c + 0.24, sx_c + 0.28, vy0 + 0.12, vy1 - 0.12, zt - 0.11, ztop, "porcelain")
        mf.box(sx_c - 0.24, sx_c + 0.24, vy0 + 0.12, vy0 + 0.16, zt - 0.11, ztop, "porcelain")
        mf.box(sx_c - 0.24, sx_c + 0.24, vy1 - 0.16, vy1 - 0.12, zt - 0.11, ztop, "porcelain")
        # Chrome drain + gooseneck faucet
        fx, fy = B_FRM.xy(sx_c, vy1 - 0.06)
        mf.cyl_z(fx, fy, ztop, ztop + 0.20, 0.018, 0.016, segs=12, mk="chrome")
        mf.cyl_axis(B_FRM.pt(sx_c, vy1 - 0.06, ztop + 0.20), B_FRM.pt(sx_c, vy1 - 0.22, ztop + 0.18), 0.014, "chrome", segs=10)
    # Framed Mirror + Linear LED Vanity Bar above double vanity
    mf.box(5.24, 8.06, d1 - 0.12, d1 - 0.09, z_flr + 1.05, z_flr + 2.02, "walnut")
    mf.box(5.32, 7.98, d1 - 0.13, d1 - 0.12, z_flr + 1.12, z_flr + 1.95, "mirror")
    mf.box(5.45, 7.85, d1 - 0.17, d1 - 0.09, z_flr + 2.10, z_flr + 2.18, "led_cool")

    # 2. Brushed-Stainless Paper Towel Dispenser (w/ recessed dark slot) & Open-Chute Waste Bin (s=[8.6..9.1])
    mf.box(8.62, 9.04, d1 - 0.22, d1 - 0.09, z_flr + 1.18, z_flr + 1.62, "stainless")
    mf.box(8.68, 8.98, d1 - 0.23, d1 - 0.21, z_flr + 1.21, z_flr + 1.25, "charcoal")
    # Open-chute stainless bin (hollow top lip!)
    mf.box(8.64, 9.02, d1 - 0.34, d1 - 0.10, z_flr + 0.012, z_flr + 0.62, "stainless")
    mf.box(8.68, 8.98, d1 - 0.30, d1 - 0.14, z_flr + 0.62, z_flr + 0.635, "charcoal")

    # 3. Wide-Open ADA Toilet Stall (South-West corner, s=[4.06..6.35], d=[4.40..6.05])
    mf.box(6.32, 6.38, d0 + 0.10, 5.90, z_flr + 0.28, z_flr + 2.08, "charcoal")   # privacy partition (stops flush at pilaster!)
    mf.box(6.32, 6.38, 5.90, 6.00, z_flr + 0.012, z_flr + 2.12, "stainless")       # pilaster post
    # 3D Porcelain ADA Toilet (grounded at s=5.05, d=4.72)
    tx, ty = B_FRM.xy(5.05, 4.86)
    mf.box(4.80, 5.30, d0 + 0.10, d0 + 0.34, z_flr + 0.44, z_flr + 0.90, "porcelain")  # tank
    mf.cyl_z(tx, ty, z_flr + 0.012, z_flr + 0.42, 0.15, 0.21, segs=18, mk="porcelain") # bowl pedestal
    mf.cyl_z(tx, ty, z_flr + 0.42, z_flr + 0.45, 0.21, 0.21, segs=18, mk="porcelain")  # seat rim
    # Chrome ADA Grab Bars mounted straight onto white subway tile!
    mf.cyl_axis(B_FRM.pt(4.50, d0 + 0.16, z_flr + 0.88), B_FRM.pt(5.65, d0 + 0.16, z_flr + 0.88), 0.020, "chrome", segs=10)
    mf.cyl_axis(B_FRM.pt(s0 + 0.10, 4.65, z_flr + 0.88), B_FRM.pt(s0 + 0.10, 5.75, z_flr + 0.88), 0.020, "chrome", segs=10)

    # Visible brass-rimmed flush ceiling drum light centered over vanity & stall!
    add_ceiling_drum(mf, 6.90, 6.95, z_ceil, r=0.22)
    lx, ly = B_FRM.xy(7.10, 6.55)
    add_area_light(f"Light_RR_{tag}", lights_col, root, lx, ly, z_ceil - 0.14, 2.2, 1.4, 240.0, (0.98, 0.99, 1.0))

def add_switchback_stair(ms, mf, z0, z1):
    """Grounded oak & terrazzo switchback main staircase (s=[4.05..9.55], d=[12.85..17.55]) w/ closed risers & handrails."""
    zm = 0.5 * (z0 + z1); n = 10
    # Lower flight (South run d=[13.05..15.10], rising West->East s=[4.60..8.10] -> z0..zm)
    dx = 3.50 / n; dz = (zm - z0) / n
    for i in range(n):
        sa = 4.60 + i * dx; sb = sa + dx; zt = z0 + (i + 1) * dz
        ms.box(sa, sb, 13.05, 15.10, max(z0, zt - 0.26), zt, "terrazzo")
        ms.box(sa - 0.02, sb, 13.05, 15.10, zt, zt + 0.03, "oak_trim")
    # Solid East mid-landing (s=[8.10..9.55]) + twin grounded structural columns connecting cleanly to floor!
    ms.box(8.10, 9.55, 13.05, 17.40, zm - 0.20, zm, "terrazzo")
    ms.box(9.28, 9.54, 13.08, 13.34, z0, zm - 0.20, "terrazzo")
    ms.box(9.28, 9.54, 17.12, 17.38, z0, zm - 0.20, "terrazzo")
    # Upper flight (North run d=[15.35..17.40], rising East->West s=[8.10..4.60] -> zm..z1)
    dx2 = 3.50 / n
    for i in range(n):
        sb = 8.10 - i * dx2; sa = sb - dx2; zt = zm + (i + 1) * dz
        ms.box(sa, sb, 15.35, 17.40, max(zm, zt - 0.26), zt, "terrazzo")
        ms.box(sa, sb + 0.02, 15.35, 17.40, zt, zt + 0.03, "oak_trim")
    # Bronze & oak balustrades + center divider rail
    mf.cyl_axis(B_FRM.pt(4.60, 15.16, z0 + 0.96), B_FRM.pt(8.10, 15.16, zm + 0.96), 0.026, "oak_trim", segs=10)
    mf.cyl_axis(B_FRM.pt(8.10, 15.29, zm + 0.96), B_FRM.pt(4.60, 15.29, z1 + 0.96), 0.026, "oak_trim", segs=10)
    for s_p, d_p, z_p in [(4.60, 15.16, z0), (6.35, 15.16, 0.5*(z0+zm)), (8.10, 15.16, zm),
                          (8.10, 15.29, zm), (6.35, 15.29, 0.5*(zm+z1)), (4.60, 15.29, z1)]:
        px, py = B_FRM.xy(s_p, d_p)
        mf.cyl_z(px, py, z_p, z_p + 0.96, 0.022, 0.022, segs=10, mk="bronze")
    # Continuous oak-and-bronze safety guardrail across ENTIRE open East front edge of mid-landing!
    mf.box(9.42, 9.52, 13.08, 17.36, zm + 0.92, zm + 0.98, "oak_trim")
    mf.box(9.44, 9.50, 13.10, 17.34, zm + 0.12, zm + 0.16, "bronze")
    for k in range(10):
        dy_b = 13.16 + k * (4.12 / 9.0)
        bx, by = B_FRM.xy(9.47, dy_b)
        mf.cyl_z(bx, by, zm, zm + 0.92, 0.018, 0.018, segs=10, mk="bronze")
    # Warm brass stairwell wall sconce on North stairwell wall
    mf.box(7.30, 7.50, 17.45, 17.55, zm + 0.60, zm + 1.02, "bronze")
    mf.box(7.34, 7.46, 17.38, 17.45, zm + 0.68, zm + 0.96, "lamp_glow")

def add_office_chair(mf, cx, cy, z0, yaw_deg=0.0, mk_seat="navy"):
    """Grounded ergonomic / executive chair with 5-star chrome base & softly layered cushions."""
    fr = Frame2D(B_FRM.xy(cx, cy), B_FRM.xy(cx + math.cos(math.radians(yaw_deg)), cy + math.sin(math.radians(yaw_deg))))
    wx, wy = B_FRM.xy(cx, cy)
    mf.cyl_z(wx, wy, z0 + 0.05, z0 + 0.44, 0.03, 0.03, segs=12, mk="chrome")
    for k in range(5):
        a = 2 * math.pi * k / 5.0
        mf.cyl_axis((wx + 0.038 * math.cos(a), wy + 0.038 * math.sin(a), z0 + 0.07),
                    (wx + 0.27 * math.cos(a), wy + 0.27 * math.sin(a), z0 + 0.03), 0.016, "chrome", segs=8)
    mf.fbox(fr, -0.24, 0.24, -0.24, 0.24, z0 + 0.44, z0 + 0.50, mk_seat)
    mf.fbox(fr, -0.16, 0.22, -0.22, 0.22, z0 + 0.50, z0 + 0.53, mk_seat)
    mf.fbox(fr, -0.24, -0.17, -0.22, 0.22, z0 + 0.50, z0 + 1.00, mk_seat)
    for dy in (-0.25, 0.25):
        mf.fbox(fr, -0.18, 0.16, dy - 0.025, dy + 0.025, z0 + 0.64, z0 + 0.68, "charcoal")
        mf.fbox(fr, -0.04, 0.04, dy - 0.02, dy + 0.02, z0 + 0.48, z0 + 0.64, "chrome")

def add_laptop(mf, fr, sc, dc, z0):
    """Crisp modern laptop with glowing biochemistry UI screen."""
    mf.fbox(fr, sc - 0.18, sc + 0.18, dc - 0.12, dc + 0.12, z0, z0 + 0.018, "charcoal")
    mf.fbox(fr, sc - 0.18, sc + 0.18, dc + 0.10, dc + 0.12, z0 + 0.018, z0 + 0.25, "charcoal")
    uv01 = [(0, 0), (1, 0), (1, 1), (0, 1)]
    mf.quad(fr.pt(sc - 0.16, dc + 0.097, z0 + 0.035), fr.pt(sc + 0.16, dc + 0.097, z0 + 0.035),
            fr.pt(sc + 0.16, dc + 0.097, z0 + 0.235), fr.pt(sc - 0.16, dc + 0.097, z0 + 0.235), "tex_laptop", uvs=uv01)

def build_interior_l1(ms, mf, lights_col, root):
    """Build Level 1 (Z = 1.65 .. 5.45m): East Heritage Terrazzo Lobby + Switchback Staircase,
    South Vestibule & Room 120 Department Office Suite, 1F ADA Restroom, Core Instrument & 4C Cold-Room
    Prep Suite, and 1981 West Wing Tiered Biochemistry Lecture Auditorium!
    """
    z0, z1 = Z_BASE, Z_L1C
    add_floor_ceiling_slabs(ms, z0, z1, mk_en="terrazzo", mk_sh="terrazzo", mk_w81="oak_flr",
                            floor_stair_hole=False, ceil_stair_hole=True, include_annexes=True)

    # 1. INTERIOR PARTITIONS (coherent corridor spine s=[10.20..12.80] running full N-S & connecting E-W!)
    # East Lobby walls (solid wall panel at s=10.20, d=[8.80..12.80] anchoring oak wainscot & heritage plaque!)
    add_partition(ms, 10.20, 8.80, 10.20, 12.80, z0, z1, doors=(), mk="plaster")
    add_partition(ms, 10.20, 17.75, 10.20, 36.65, z0, z1, doors=[(4.0, 5.6), (12.0, 13.6)], mk="plaster")
    add_partition(ms, 12.80, 12.60, 12.80, 36.65, z0, z1, doors=[(6.5, 8.2), (16.5, 18.2)], mk="plaster")
    add_partition(ms, 12.80, 17.75, 22.52, 17.75, z0, z1, doors=(), mk="plaster")
    add_partition(ms, 4.00, 17.75, 10.20, 17.75, z0, z1, doors=[(2.2, 3.8)], mk="plaster")
    # Seal West projecting stair shaft cleanly behind Auditorium stage (s=-35.25, d=[-15.6..-12.1])
    add_partition(ms, -35.25, -15.60, -35.25, -12.10, z0, z1, doors=(), mk="plaster", base=False)
    # South Room 120 Department Office Suite partitions (door at s=[15.1..16.7], painting cleanly right of door!)
    add_partition(ms, 14.30, -12.50, 21.75, -12.50, z0, z1, doors=[(0.8, 2.4)], mk="plaster")
    add_partition(ms, 14.30, -22.25, 14.30, -12.50, z0, z1, doors=[(3.5, 5.3)], mk="plaster")
    add_partition(ms, -11.65, -12.50, 14.30, -12.50, z0, z1, doors=[(15.5, 18.0)], mk="plaster")
    add_partition(ms, 0.20, -22.25, 0.20, -12.50, z0, z1, doors=[(4.0, 5.6)], mk="plaster")
    # West Connector corridor doorway into 1981 Lecture Auditorium (strictly spans SE connector opening!)
    add_partition(ms, -14.65, -21.20, -14.65, -7.40, z0, z1, doors=[(2.5, 4.8), (8.5, 10.8)], mk="plaster")

    # 2. EAST HERITAGE TERRAZZO LOBBY (s=[10.40..22.40], d=[2.0..12.4])
    # Articulated Shaker oak wainscot (recessed panels + cap rail) + Illuminated Heritage Plaque on West Lobby Wall!
    mf.box(10.28, 10.35, 8.95, 12.35, z0, z0 + 1.12, "walnut")
    mf.box(10.28, 10.38, 8.92, 12.38, z0 + 1.12, z0 + 1.18, "oak_trim")
    for py in (9.08, 10.16, 11.24):
        mf.box(10.35, 10.375, py, py + 0.94, z0 + 0.14, z0 + 1.04, "oak_trim")
    fr_pl = Frame2D(B_FRM.xy(10.36, 12.10), B_FRM.xy(10.36, 9.20))
    mf.art_panel(fr_pl, 0.35, 2.55, 0.0, 0.05, z0 + 1.38, z0 + 2.48, "+D", "tex_plaque", "walnut")
    # Museum-grade Historic Biochemistry Display Vitrine w/ articulated flasks, brass microscope & analytical balance!
    add_lobby_vitrine_artifacts(mf, z0)
    # Carved Oak Heritage Reception Bench (centered in Lobby South side, clear of East doorway!)
    mf.box(14.80, 18.40, 3.20, 4.00, z0 + 0.44, z0 + 0.52, "oak_trim")
    mf.box(14.88, 18.32, 3.26, 3.94, z0 + 0.52, z0 + 0.58, "leather")
    for sx in (15.05, 18.15):
        mf.box(sx - 0.08, sx + 0.08, 3.26, 3.94, z0, z0 + 0.44, "oak_trim")
    # Warm Brass & Opal-Glass Heritage Lobby Pendant Chandeliers (2x)
    for sx, sy in [(16.5, 7.2), (19.5, 7.2)]:
        wx, wy = B_FRM.xy(sx, sy)
        mf.cyl_z(wx, wy, z1 - 0.95, z1, 0.022, 0.022, segs=12, mk="brass")
        mf.uv_sphere(wx, wy, z1 - 1.05, 0.24, "lamp_glow", segs=20, rings=12)
        add_area_light(f"Light_Lobby_{int(sx)}", lights_col, root, wx, wy, z1 - 0.16, 2.8, 2.4, 340.0, (1.0, 0.95, 0.86))

    # 3. GROUNDED SWITCHBACK MAIN STAIRCASE (L1 -> L2) w/ bright lighting & 1F ADA RESTROOM
    add_switchback_stair(ms, mf, Z_BASE, Z_L2)
    sx_st, sy_st = B_FRM.xy(7.2, 15.2)
    add_area_light("Light_Stairwell_L1", lights_col, root, sx_st, sy_st, Z_L2 - 0.18, 3.2, 2.8, 340.0, (1.0, 0.96, 0.88))
    add_ada_restroom(ms, mf, z0, z1, lights_col, root, tag="L1")

    # 4. SOUTH VESTIBULE & ROOM 120 DEPARTMENT OFFICE SUITE (s=[0.6..14.2], d=[-25.4..-12.7])
    # Articulated 3-Panel Shaker Oak Reception Desk w/ monitor, desk phone, visitor lounge & ceiling troffers!
    mf.box(5.60, 8.80, -16.60, -15.80, z0, z0 + 0.78, "walnut")
    mf.box(5.55, 8.85, -16.66, -15.74, z0 + 0.78, z0 + 0.83, "oak_trim")
    mf.box(5.60, 8.80, -16.62, -16.42, z0 + 0.83, z0 + 1.12, "oak_trim")
    for px in (5.72, 6.76, 7.80):
        mf.box(px, px + 0.88, -16.65, -16.60, z0 + 0.10, z0 + 0.72, "oak_trim")
    add_laptop(mf, Frame2D(B_FRM.xy(7.2, -16.15), B_FRM.xy(8.2, -16.15)), 0.0, 0.0, z0 + 0.83)
    mf.box(6.05, 6.32, -16.25, -16.02, z0 + 0.83, z0 + 0.92, "charcoal")  # office desk phone
    add_office_chair(mf, 7.20, -15.10, z0, yaw_deg=-90.0, mk_seat="navy")
    # Welcoming Right-Side Visitor Waiting Area (visible cleanly on right side of int_04!) + Potted Ficus + East Wall Art
    mf.box(10.30, 11.70, -18.50, -17.60, z0 + 0.42, z0 + 0.47, "oak_trim")
    for ox in (10.40, 11.60):
        for oy in (-18.42, -17.68):
            mf.box(ox - 0.03, ox + 0.03, oy - 0.03, oy + 0.03, z0, z0 + 0.42, "oak_trim")
    add_office_chair(mf, 11.00, -19.25, z0, yaw_deg=90.0, mk_seat="leather")
    add_office_chair(mf, 11.00, -16.85, z0, yaw_deg=-90.0, mk_seat="leather")
    add_potted_plant(mf, 12.60, -19.40, z0)
    mf.box(10.40, 13.40, -13.20, -12.68, z0, z0 + 0.78, "walnut")
    fr_rm120e = Frame2D(B_FRM.xy(14.20, -19.0), B_FRM.xy(14.20, -21.8))
    mf.art_panel(fr_rm120e, 0.2, 2.6, 0.0, 0.05, z0 + 1.35, z0 + 2.45, "-D", "tex_purdue", "walnut")
    # Visible recessed ceiling LED troffers in Room 120A & 120B
    for sx, sy in [(5.2, -18.5), (9.8, -18.5), (7.5, -14.8), (17.3, -18.8), (17.3, -15.6)]:
        add_led_troffer(mf, sx, sy, z1)
    # Furnished L1 South-West Graduate Advising Suite (s=[-11.0..-0.4], d=[-21.8..-13.0]) & NW L1 Offices
    for tx, ty in [(-8.2, -17.5), (-3.4, -17.5)]:
        mf.box(tx - 1.20, tx + 1.20, ty - 0.58, ty + 0.58, z0 + 0.72, z0 + 0.77, "oak_trim")
        for ox in (-1.10, 1.10):
            mf.box(tx + ox - 0.04, tx + ox + 0.04, ty - 0.50, ty + 0.50, z0, z0 + 0.72, "charcoal")
        add_office_chair(mf, tx, ty - 1.00, z0, yaw_deg=90.0, mk_seat="navy")
        add_office_chair(mf, tx, ty + 1.00, z0, yaw_deg=-90.0, mk_seat="navy")
    for dy in (22.5, 28.5, 33.5):
        mf.box(5.60, 7.60, dy - 0.45, dy + 0.45, z0 + 0.72, z0 + 0.77, "oak_trim")
        for ox in (5.70, 7.50):
            mf.box(ox - 0.04, ox + 0.04, dy - 0.38, dy + 0.38, z0, z0 + 0.72, "charcoal")
        add_office_chair(mf, 6.60, dy - 0.90, z0, yaw_deg=90.0, mk_seat="navy")
    # Department Head Conference Table + 6 Leather Chairs (East Room 120B, s=[14.8..21.2], d=[-21.6..-13.0])
    mf.box(15.20, 19.40, -18.20, -16.40, z0 + 0.72, z0 + 0.78, "walnut")
    for sx in (15.80, 18.80):
        mf.box(sx - 0.14, sx + 0.14, -17.65, -16.95, z0, z0 + 0.72, "walnut")
    for sx in (15.9, 17.3, 18.7):
        add_office_chair(mf, sx, -18.85, z0, yaw_deg=90.0, mk_seat="leather")
        add_office_chair(mf, sx, -15.75, z0, yaw_deg=-90.0, mk_seat="leather")
    add_conf_table_props(mf, 15.20, 19.40, -17.30, z0 + 0.78, add_laptop)
    # BCHM Faculty Composite & Purdue Heritage Art on North Room 120 Wall (cleanly clear of doorways!)
    fr_rm120 = Frame2D(B_FRM.xy(11.8, -12.60), B_FRM.xy(1.2, -12.60))
    mf.art_panel(fr_rm120, 1.5, 4.3, 0.0, 0.05, z0 + 1.35, z0 + 2.45, "+D", "tex_comp", "walnut")
    fr_rm120b = Frame2D(B_FRM.xy(21.2, -12.60), B_FRM.xy(14.5, -12.60))
    mf.art_panel(fr_rm120b, 0.4, 3.4, 0.0, 0.05, z0 + 1.35, z0 + 2.55, "+D", "tex_purdue", "walnut")
    for sx, sy, nm in [(6.2, -19.0, "Rm120A"), (17.3, -17.3, "Rm120B")]:
        wx, wy = B_FRM.xy(sx, sy)
        add_area_light(f"Light_{nm}", lights_col, root, wx, wy, z1 - 0.14, 3.2, 2.4, 320.0, (1.0, 0.96, 0.90))

    # 5. CORE INSTRUMENT & 4C COLD-ROOM PREP SUITE (North-East L1 Wing, s=[13.0..21.6], d=[18.2..36.2])
    for dy in (22.0, 27.5, 32.5):
        # Articulated bench w/ recessed dark toe-kick, Shaker walnut cabinet doors & brushed-stainless bar pulls!
        mf.box(14.54, 20.16, dy - 0.66, dy + 0.66, z0, z0 + 0.10, "charcoal")
        mf.box(14.50, 20.20, dy - 0.72, dy + 0.72, z0 + 0.10, z0 + 0.86, "oak_trim")
        for px in (14.62, 15.72, 16.82, 17.92, 19.02):
            for side, p_s in [(-0.74, -0.76), (0.72, 0.74)]:
                mf.box(px, px + 0.98, dy + side, dy + side + 0.02, z0 + 0.15, z0 + 0.78, "walnut")
                mf.box(px + 0.36, px + 0.62, dy + p_s, dy + p_s + 0.02, z0 + 0.66, z0 + 0.69, "stainless")
        mf.box(14.44, 20.26, dy - 0.76, dy + 0.76, z0 + 0.86, z0 + 0.92, "epoxy_blk")
        # Detailed Dual-Tier HPLC Chromatography Towers w/ dark display bezel, sample-vial bay & solvent bottles!
        for sx in (15.4, 17.5, 19.3):
            mf.box(sx - 0.34, sx + 0.34, dy - 0.30, dy + 0.30, z0 + 0.92, z0 + 1.24, "stainless")
            mf.box(sx - 0.32, sx + 0.32, dy - 0.28, dy + 0.28, z0 + 1.24, z0 + 1.50, "stainless")
            mf.box(sx - 0.28, sx + 0.28, dy - 0.32, dy - 0.30, z0 + 1.28, z0 + 1.46, "lab_blue")
            mf.box(sx - 0.24, sx + 0.02, dy - 0.32, dy - 0.30, z0 + 0.98, z0 + 1.18, "charcoal")  # sample bay
            mf.box(sx + 0.08, sx + 0.26, dy - 0.32, dy - 0.30, z0 + 1.04, z0 + 1.16, "led_cool")  # telemetry LCD
            # Solvent reservoir bottles on top of HPLC tower + flask on bench
            for ox, mk_b in [(-0.14, "amber_liq"), (0.04, "cobalt_liq"), (0.18, "glass")]:
                bx, by = B_FRM.xy(sx + ox, dy)
                mf.cyl_z(bx, by, z0 + 1.50, z0 + 1.66, 0.042, 0.024, segs=18, mk=mk_b)
            wx, wy = B_FRM.xy(sx + 0.54, dy + 0.20)
            mf.cyl_z(wx, wy, z0 + 0.92, z0 + 1.08, 0.075, 0.04, segs=22, mk="cobalt_liq")
            mf.cyl_z(wx, wy, z0 + 1.08, z0 + 1.20, 0.038, 0.022, segs=22, mk="glass")
    # Upright -80C Ultra-Low Freezers & Sealed Full-Height 4C COLD ROOM Insulated Door (ZERO top gap!)
    for dy in (20.2, 21.6):
        mf.box(12.92, 13.78, dy - 0.52, dy + 0.52, z0, z0 + 2.02, "stainless")
        mf.box(13.78, 13.84, dy - 0.08, dy + 0.38, z0 + 0.95, z0 + 1.45, "chrome")
    mf.box(12.88, 13.02, 29.00, 30.80, z0, z0 + 2.35, "stainless")
    mf.box(13.02, 13.10, 29.18, 29.32, z0 + 0.98, z0 + 1.22, "chrome")  # walk-in cooler heavy cam latch
    for zh in (0.45, 1.85):
        mf.box(13.02, 13.08, 30.62, 30.78, z0 + zh, z0 + zh + 0.14, "chrome")
    fr_cr = Frame2D(B_FRM.xy(13.04, 30.50), B_FRM.xy(13.04, 29.10))
    mf.art_panel(fr_cr, 0.20, 1.20, 0.0, 0.03, z0 + 1.48, z0 + 2.02, "+D", "tex_coldroom", "stainless")
    # Proper OSHA Green Emergency Safety Shower & Eyewash + Visible Linear Ceiling LED Troffers
    add_safety_shower(mf, 13.25, 25.0, z0, arm_dir="+E")
    for dy in (21.5, 25.5, 29.5, 33.5):
        add_led_troffer(mf, 17.4, dy, z1, w=2.20, h=0.45)
    for dy in (23.0, 31.0):
        wx, wy = B_FRM.xy(17.4, dy)
        add_area_light(f"Light_CoreLab_{int(dy)}", lights_col, root, wx, wy, z1 - 0.14, 4.2, 2.8, 380.0, (0.96, 0.98, 1.0))

    # 5B. LINED & FURNISHED INNER-COURT 4C COLD-ROOM STORAGE ANNEX (W_IC1: s=[-4.25..3.58], d=[-5.58..3.72])
    ms.box(-4.26, -4.20, -5.58, 3.72, z0, Z_IC1 - 0.36, "stainless")
    ms.box(-4.20, 3.58, 3.66, 3.72, z0, Z_IC1 - 0.36, "stainless")
    ms.box(-4.20, 3.58, -5.58, -5.52, z0, Z_IC1 - 0.36, "stainless")
    for sx in (-3.2, -1.0, 1.2):
        # Open 4-post stainless cold-room shelving rack (0 SAT overlaps w/ sample boxes!)
        for ox in (-0.52, 0.52):
            for oy in (-0.36, 2.56):
                mf.box(sx + ox - 0.025, sx + ox + 0.025, oy - 0.025, oy + 0.025, z0, z0 + 1.95, "stainless")
        for zs in (0.40, 1.00, 1.60):
            mf.box(sx - 0.49, sx + 0.49, -0.33, 2.53, z0 + zs, z0 + zs + 0.035, "stainless")
            mf.box(sx - 0.44, sx + 0.44, -0.24, 2.44, z0 + zs + 0.035, z0 + zs + 0.28, "lab_blue")
    for sx in (-2.6, -0.4):
        mf.box(sx - 0.75, sx + 0.75, -5.1, -4.1, z0, z0 + 1.02, "stainless")  # -80C chest freezers!

    # 6. 1981 WEST WING TIERED BIOCHEMISTRY LECTURE AUDITORIUM (s=[-35.1..-14.8], d=[-22.8..-0.4])
    ms.box(-35.10, -30.50, -21.50, -1.80, z0, z0 + 0.42, "walnut")
    fr_scr = Frame2D(B_FRM.xy(-35.15, -5.50), B_FRM.xy(-35.15, -17.50))
    mf.art_panel(fr_scr, 1.80, 10.20, 0.0, 0.08, z0 + 0.95, z0 + 3.45, "+D", "tex_lecture", "charcoal")
    # Articulated Walnut Presenter Lectern w/ sloped top, Shaker front panel, gold accent, gooseneck mic & laptop!
    mf.box(-31.82, -31.04, -12.32, -10.88, z0 + 0.42, z0 + 1.50, "walnut")
    mf.box(-31.04, -31.01, -12.16, -11.04, z0 + 0.54, z0 + 1.38, "oak_trim")
    mf.box(-31.01, -30.99, -12.10, -11.10, z0 + 1.24, z0 + 1.32, "gold")
    mf.box(-31.88, -30.98, -12.38, -10.82, z0 + 1.50, z0 + 1.56, "oak_trim")
    mf.cyl_axis(B_FRM.pt(-31.18, -11.30, z0 + 1.56), B_FRM.pt(-31.34, -11.35, z0 + 1.88), 0.010, "chrome", segs=10)
    add_laptop(mf, Frame2D(B_FRM.xy(-31.42, -11.70), B_FRM.xy(-31.42, -10.70)), 0.0, 0.0, z0 + 1.56)
    # Visible Recessed Circular Auditorium Ceiling Downlight Cans (4x3 grid!)
    for sx in (-31.5, -26.5, -21.5, -17.0):
        for dy in (-18.0, -11.6, -5.2):
            add_ceiling_can(mf, sx, dy, z1, r=0.14)
    # Acoustic Vertical Walnut Wall Slats on North & South Auditorium Walls (clear of North entry doorway!)
    for sx in range(-33, -16, 2):
        mf.box(sx - 0.14, sx + 0.14, -22.88, -22.76, z0 + 0.65, z1 - 0.25, "walnut")
        if sx < -21.2 or sx > -17.0:
            mf.box(sx - 0.14, sx + 0.14, -0.44, -0.32, z0 + 0.65, z1 - 0.25, "walnut")
    # 5 Raked Carpeted Auditorium Seating Tiers w/ oak stair-nosing contrast & grounded tablet-arm supports!
    for r in range(5):
        sa = -28.50 + r * 2.10; sb = sa + 2.05; zr = z0 + r * 0.26
        if r > 0:
            ms.box(sa, sb, -21.20, -2.00, z0, zr - 0.02, "carpet_aud")
            ms.box(sa, sa + 0.08, -21.20, -2.00, zr - 0.02, zr, "oak_trim")  # crisp stair-nosing strip!
            ms.box(sa + 0.08, sb, -21.20, -2.00, zr - 0.02, zr, "carpet_aud")
        for c in range(10):
            yc = -19.80 + c * 1.82
            if abs(yc + 11.6) < 1.25: continue  # wide center aisle!
            mf.box(sa + 0.45, sa + 1.00, yc - 0.34, yc + 0.34, zr + 0.42, zr + 0.48, "navy")
            mf.box(sa + 0.92, sa + 1.04, yc - 0.34, yc + 0.34, zr + 0.48, zr + 0.96, "navy")
            mf.box(sa + 0.65, sa + 0.85, yc - 0.26, yc + 0.26, zr, zr + 0.42, "charcoal")
            # Grounded steel armrest & tablet-arm bracket connecting tablet cleanly to seat pedestal!
            mf.box(sa + 0.48, sa + 0.56, yc - 0.34, yc - 0.28, zr + 0.48, zr + 0.68, "charcoal")
            mf.box(sa + 0.48, sa + 0.56, yc + 0.28, yc + 0.34, zr + 0.48, zr + 0.68, "charcoal")
            mf.box(sa + 0.18, sa + 0.56, yc - 0.34, yc + 0.34, zr + 0.68, zr + 0.72, "oak_trim")
    for sx, sy in [(-29.0, -11.6), (-22.0, -11.6), (-22.0, -5.5), (-22.0, -17.5)]:
        wx, wy = B_FRM.xy(sx, sy)
        add_area_light(f"Light_Aud_{int(abs(sx))}_{int(abs(sy))}", lights_col, root, wx, wy, z1 - 0.14, 3.6, 2.8, 360.0, (1.0, 0.96, 0.88))
