import math
from acacia_common import (
    A_FRM, Frame2D, Z_L1, Z_L1C, Z_L2, Z_L2C, Z_L3, Z_L3C, Z_SUN,
    W_NORTH, W_MAIN, W_SUN, W_TOWER, add_area_light,
)
from acacia_furniture import (
    add_ceiling_fixture, add_chair, add_sofa, add_laptop, add_banker_lamp,
    add_bed_desk_set, add_shaker_desk, add_baby_grand_piano, add_potted_plant,
    add_candelabra, add_trophy_cup, add_bookcase, add_paneled_door,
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

def add_hollow_bath(ms, mf, s0, s1, d0, d1, z0, z1, n_sinks=3, lights_col=None, root=None, tag="1F", east_wins=(), west_door=None):
    """Full-height 4-wall white subway-tiled Bath w/ deeper hollow porcelain basins, soap dispensers, mirror,
    LED bar, stainless towel/bin, ajar 6-panel walnut door, open-view ADA toilet w/ grab bars & ceiling drum!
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
        # Articulated 6-panel walnut door opened cleanly +90 deg (+E) into restroom (parallel to A_FRM, 0 SAT!)
        add_paneled_door(mf, s0 + 0.08, wa + 0.06, z0 + 0.02, zt_d - 0.04, width=min(1.06, wb - wa - 0.14), yaw_deg=0.0)
    else:
        ms.box(s0 + 0.02, s0 + 0.06, d0 + 0.02, d1 - 0.06, z0, z1, "subway_tile")
    if east_wins:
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
    # Shaker walnut vanity along North tile wall
    vx0, vx1, vy0, vy1 = s0 + 0.35, s1 - 0.85, d1 - 0.66, d1 - 0.08
    vw = vx1 - vx0; step = vw / n_sinks
    mf.box(vx0, vx1, vy0 + 0.06, vy1, z0 + 0.012, z0 + 0.14, "walnut")
    mf.box(vx0, vx1, vy0, vy1, z0 + 0.14, z0 + 0.64, "walnut")
    mf.box(vx0, vx1, vy0, vy0 + 0.10, z0 + 0.64, z0 + 0.80, "walnut")
    zt, ztop = z0 + 0.80, z0 + 0.85
    cur = vx0 - 0.02
    for i in range(n_sinks):
        sc = vx0 + (i + 0.5) * step
        mf.box(vx0 + i * step + 0.04, vx0 + (i + 1) * step - 0.04, vy0 - 0.022, vy0, z0 + 0.18, z0 + 0.75, "oak_trim")
        mf.box(sc - 0.06, sc + 0.06, vy0 - 0.040, vy0 - 0.022, z0 + 0.60, z0 + 0.63, "chrome")
        # Counter strips around deep hollow recessed porcelain basin
        mf.box(cur, sc - 0.24, vy0 - 0.02, vy1, zt, ztop, "limestone")
        mf.box(sc - 0.24, sc + 0.24, vy0 - 0.02, vy0 + 0.10, zt, ztop, "limestone")
        mf.box(sc - 0.24, sc + 0.24, vy1 - 0.10, vy1, zt, ztop, "limestone")
        # True 5-wall deep hollow recessed porcelain sink basin w/ shaded bottom, chrome drain & soap dispenser!
        mf.box(sc - 0.24, sc + 0.24, vy0 + 0.10, vy1 - 0.10, zt - 0.16, zt - 0.12, "basin_shadow")
        mf.cyl_z(*A_FRM.xy(sc, 0.5*(vy0+vy1)), zt - 0.12, zt - 0.112, 0.028, 0.028, segs=12, mk="chrome")
        mf.box(sc - 0.24, sc - 0.20, vy0 + 0.10, vy1 - 0.10, zt - 0.12, ztop, "porcelain")
        mf.box(sc + 0.20, sc + 0.24, vy0 + 0.10, vy1 - 0.10, zt - 0.12, ztop, "porcelain")
        mf.box(sc - 0.20, sc + 0.20, vy0 + 0.10, vy0 + 0.14, zt - 0.12, ztop, "porcelain")
        mf.box(sc - 0.20, sc + 0.20, vy1 - 0.14, vy1 - 0.10, zt - 0.12, ztop, "porcelain")
        fx, fy = A_FRM.xy(sc, vy1 - 0.05)
        mf.cyl_z(fx, fy, ztop, ztop + 0.20, 0.016, 0.014, segs=12, mk="chrome")
        mf.cyl_axis(A_FRM.pt(sc, vy1 - 0.05, ztop + 0.20), A_FRM.pt(sc, vy1 - 0.21, ztop + 0.17), 0.013, "chrome", segs=10)
        # Chrome counter soap pump beside each faucet
        sx_p, sy_p = A_FRM.xy(sc + 0.16, vy1 - 0.05)
        mf.cyl_z(sx_p, sy_p, ztop, ztop + 0.11, 0.026, 0.022, segs=12, mk="stainless")
        mf.cyl_z(sx_p, sy_p, ztop + 0.11, ztop + 0.15, 0.008, 0.008, segs=8, mk="chrome")
        cur = sc + 0.24
    mf.box(cur, vx1 + 0.02, vy0 - 0.02, vy1, zt, ztop, "limestone")
    # Mirror + Linear LED Vanity Bar + Brushed-Stainless Towel Dispenser & Open-Chute Bin
    mf.box(vx0 + 0.04, vx1 - 0.04, d1 - 0.11, d1 - 0.08, z0 + 1.05, z0 + 1.98, "walnut")
    mf.box(vx0 + 0.12, vx1 - 0.12, d1 - 0.12, d1 - 0.11, z0 + 1.12, z0 + 1.91, "mirror")
    mf.box(vx0 + 0.18, vx1 - 0.18, d1 - 0.16, d1 - 0.08, z0 + 2.04, z0 + 2.12, "led_cool")
    mf.box(vx1 + 0.14, vx1 + 0.54, d1 - 0.20, d1 - 0.08, z0 + 1.18, z0 + 1.60, "stainless")
    mf.box(vx1 + 0.20, vx1 + 0.48, d1 - 0.21, d1 - 0.19, z0 + 1.21, z0 + 1.25, "charcoal")
    mf.box(vx1 + 0.16, vx1 + 0.52, d1 - 0.34, d1 - 0.09, z0 + 0.012, z0 + 0.62, "stainless")
    mf.box(vx1 + 0.20, vx1 + 0.48, d1 - 0.30, d1 - 0.13, z0 + 0.62, z0 + 0.635, "charcoal")
    # Open-View ADA Toilet Stall on SW corner (shortened privacy wing so toilet + grab bars read cleanly in int_09!)
    mf.box(s0 + 0.08, s0 + 1.18, d0 + 1.44, d0 + 1.50, z0 + 0.26, z0 + 2.02, "charcoal")
    tx, ty = A_FRM.xy(s0 + 0.62, d0 + 0.68)
    mf.box(s0 + 0.10, s0 + 0.34, d0 + 0.44, d0 + 0.92, z0 + 0.44, z0 + 0.92, "porcelain")
    mf.cyl_z(tx, ty, z0 + 0.012, z0 + 0.42, 0.15, 0.20, segs=18, mk="porcelain")
    mf.cyl_z(tx, ty, z0 + 0.42, z0 + 0.46, 0.20, 0.20, segs=18, mk="porcelain")
    mf.cyl_axis(A_FRM.pt(s0 + 0.14, d0 + 0.16, z0 + 0.88), A_FRM.pt(s0 + 1.22, d0 + 0.16, z0 + 0.88), 0.020, "chrome", segs=10)
    mf.cyl_axis(A_FRM.pt(s0 + 0.14, d0 + 0.35, z0 + 0.88), A_FRM.pt(s0 + 0.14, d0 + 1.25, z0 + 0.88), 0.020, "chrome", segs=10)
    mf.box(s0 + 0.42, s0 + 0.62, d0 + 1.36, d0 + 1.44, z0 + 0.66, z0 + 0.80, "stainless")  # TP dispenser
    add_ceiling_fixture(mf, 0.5 * (s0 + s1), 0.5 * (d0 + d1), z1, kind="drum")
    if lights_col:
        lx, ly = A_FRM.xy(0.5 * (s0 + s1), 0.5 * (d0 + d1))
        add_area_light(f"Light_Bath_{tag}", lights_col, root, lx, ly, z1 - 0.16, min(1.8, (s1-s0)-0.8), 1.4, 210.0, (0.98, 0.99, 1.0))

def build_interior_l1(ms, mf, lights_col, root):
    """Complete 1F matching acacia_plan_gallery_3.jpeg: 2-Story Entry Lobby w/ flush circular ACACIA Crest & Oak Staircase,
    Founders' Room, North Gallery & Butler's Kitchenette, Tudor Library w/ Brick Hearth & Curved Baby Grand Piano,
    Heritage Banquet Room w/ Branched Candelabras & Trophy Cups, Study Hall, SW Sun Room w/ Potted Plant,
    1F ADA Bath w/ Paneled Door, & North Wing Rooms 101..105!
    """
    z0, z1 = Z_L1, Z_L1C
    ins = 0.32; t = 0.14
    ns0, ns1, nd0, nd1 = W_NORTH; ms0, ms1, md0, md1 = W_MAIN; ss0, ss1, sd0, sd1 = W_SUN; ts0, ts1, td0, td1 = W_TOWER
    ms.box(ns0 + ins, ns1 - ins, nd0 + ins, nd1 - ins, z0 - t, z0, "oak_flr")
    ms.box(ms0 + ins, ms1 - ins, md0 + ins, nd0 + ins, z0 - t, z0, "oak_flr")
    ms.box(ms0 + ins, 2.80, -8.50, -2.20, z0, z0 + 0.012, "terrazzo")
    ms.box(ss0 + ins, ss1, sd0 + ins, md0 + ins, z0 - t, z0, "terrazzo")
    ms.box(ts0, ts1 - ins, td0 + ins, md0 + ins, z0 - t, z0, "terrazzo")
    # 1F Ceilings (open over 2-story Entry Lobby Atrium s=[-4.0..2.4], d=[-8.5..-2.2]!)
    ms.box(ns0 + ins, ns1 - ins, nd0 + ins, nd1 - ins, z1, z1 + t, "ceiling")
    ms.box(ms0 + ins, ms1 - ins, -2.20, nd0 + ins, z1, z1 + t, "ceiling")
    ms.box(2.40, ms1 - ins, -8.50, -2.20, z1, z1 + t, "ceiling")
    ms.box(ms0 + ins, ms1 - ins, md0 + ins, -8.50, z1, z1 + t, "ceiling")
    ms.box(ss0 + ins, ss1, sd0 + ins, md0 + ins, z1, z1 + t, "ceiling")

    # 1. COHERENT 1F PARTITIONS (ZERO doorway-wall slits!)
    add_partition(ms, -4.00, -8.50, 10.02, -8.50, z0, z1, doors=[(1.8, 3.8), (7.6, 9.4)], mk="plaster")  # Lobby/Library/Heritage (clear of s=6.00!)
    add_partition(ms, 2.40, -20.32, 2.40, -8.50, z0, z1, doors=[(1.5, 3.6), (8.2, 10.2)], mk="plaster")
    add_partition(ms, 6.80, -20.32, 6.80, -8.50, z0, z1, doors=[(1.8, 3.6), (8.0, 9.8)], mk="plaster")
    add_partition(ms, -4.00, -2.20, 10.02, -2.20, z0, z1, doors=[(0.5, 2.0)], mk="plaster")
    add_partition(ms, 2.80, -2.20, 2.80, 2.55, z0, z1, doors=[(1.2, 2.6)], mk="plaster")
    add_partition(ms, 5.80, -2.20, 5.80, 2.55, z0, z1, doors=[(1.4, 2.7)], mk="plaster")  # Gallery / Butler's Pantry divider!
    add_partition(ms, -8.38, 2.55, 10.02, 2.55, z0, z1, doors=[(10.0, 11.8)], mk="plaster")
    for sx in (-4.8, -1.2, 2.4, 6.0):
        add_partition(ms, sx, 2.55, sx, 7.10, z0, z1, doors=[(0.3, 1.3)], mk="plaster")
    add_partition(ms, 6.00, -8.50, 6.00, -2.20, z0, z1, doors=[(2.2, 3.4)], mk="plaster")

    # 2. GRAND 2-STORY ENTRY LOBBY w/ FLUSH CIRCULAR CREST (alpha-cut!), MONUMENTAL STAIR & RECEPTION ALCOVE!
    uv01 = [(0, 0), (1, 0), (1, 1), (0, 1)]
    mf.quad(A_FRM.pt(-2.1, -6.2, z0 + 0.016), A_FRM.pt(-0.3, -6.2, z0 + 0.016),
            A_FRM.pt(-0.3, -4.4, z0 + 0.016), A_FRM.pt(-2.1, -4.4, z0 + 0.016), "tex_crest", uvs=uv01)
    n_st = 14; dx = 3.80 / n_st; dz = (Z_L2 - Z_L1) / n_st
    for i in range(n_st):
        sa = -1.50 + i * dx; sb = sa + dx; zt = Z_L1 + (i + 1) * dz
        ms.box(sa, sb, -3.55, -2.35, Z_L1, zt, "oak_trim")
    mf.cyl_axis(A_FRM.pt(-1.50, -3.52, Z_L1 + 0.94), A_FRM.pt(2.30, -3.52, Z_L2 + 0.94), 0.028, "walnut", segs=10)
    for k in range(8):
        t_k = k / 7.0; px, py = A_FRM.xy(-1.50 + t_k * 3.80, -3.52); pz = Z_L1 + t_k * (Z_L2 - Z_L1)
        mf.cyl_z(px, py, pz, pz + 0.94, 0.018, 0.018, segs=8, mk="iron")
    fr_fw = Frame2D(A_FRM.xy(-0.05, -8.38), A_FRM.xy(2.25, -8.38))
    mf.art_panel(fr_fw, 0.15, 2.15, 0.0, 0.05, z0 + 1.35, z0 + 2.48, "+D", "tex_founders", "walnut")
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

    # 3. FOUNDERS' ROOM + FURNISHED NORTH GALLERY & BUTLER'S KITCHENETTE (ZERO barren room through int_03 doorway!)
    cx_f, cy_f = A_FRM.xy(-0.8, -0.3)
    mf.cyl_z(cx_f, cy_f, z0 + 0.72, z0 + 0.77, 0.78, 0.78, segs=24, mk="walnut")
    mf.cyl_z(cx_f, cy_f, z0, z0 + 0.72, 0.14, 0.10, segs=16, mk="walnut")
    for ang in (0, 90, 180, 270):
        r_c = 1.05; add_chair(mf, -0.8 + r_c*math.cos(math.radians(ang)), -0.3 + r_c*math.sin(math.radians(ang)), z0, yaw_deg=ang + 180)
    fr_fb = Frame2D(A_FRM.xy(1.60, 1.45), A_FRM.xy(-2.40, 1.45))
    add_bookcase(mf, fr_fb, 2.0, 2.6, z0, h=2.15, depth=0.34, seed=1907)
    add_ceiling_fixture(mf, -0.8, -0.3, z1, kind="pendant")
    add_area_light("Light_Founders", lights_col, root, cx_f, cy_f, z1 - 0.16, 2.2, 1.8, 240.0)
    # Furnished North Entry Gallery (s=[2.9..5.7], d=[-2.1..2.45]) visible through Founders' Room East doorway!
    mf.box(3.45, 5.15, -1.55, 1.45, z0, z0 + 0.012, "rug_gold")
    mf.box(3.55, 5.10, 1.92, 2.38, z0 + 0.44, z0 + 0.50, "walnut")
    for ox in (3.65, 5.00):
        mf.box(ox - 0.03, ox + 0.03, 1.96, 2.34, z0, z0 + 0.44, "walnut")
    fr_gl = Frame2D(A_FRM.xy(3.35, -2.08), A_FRM.xy(5.25, -2.08))
    mf.art_panel(fr_gl, 0.15, 1.75, 0.0, 0.05, z0 + 1.32, z0 + 2.38, "+D", "tex_comp", "walnut")
    add_ceiling_fixture(mf, 4.30, 0.10, z1, kind="drum")
    hx, hy = A_FRM.xy(4.30, 0.10)
    add_area_light("Light_Hall1F", lights_col, root, hx, hy, z1 - 0.16, 1.6, 2.2, 210.0)
    # Furnished Butler's Pantry / Chapter Kitchenette (s=[5.9..9.9], d=[-2.1..2.45])
    mf.box(9.20, 9.88, -1.90, 0.90, z0, z0 + 0.86, "walnut")
    mf.box(9.16, 9.88, -1.92, 0.92, z0 + 0.86, z0 + 0.91, "limestone")
    mf.box(9.12, 9.88, 1.15, 2.05, z0, z0 + 1.96, "stainless")  # French-door refrigerator
    mf.box(6.85, 8.25, -0.95, 0.25, z0 + 0.72, z0 + 0.77, "oak_trim")
    for ox in (6.95, 8.15):
        for oy in (-0.85, 0.15):
            mf.box(ox - 0.03, ox + 0.03, oy - 0.03, oy + 0.03, z0, z0 + 0.72, "walnut")
    add_chair(mf, 7.55, -1.35, z0, yaw_deg=90.0, mk="navy")
    add_chair(mf, 7.55, 0.65, z0, yaw_deg=-90.0, mk="navy")
    add_ceiling_fixture(mf, 7.80, -0.20, z1, kind="troffer")

    # 4. GRAND TUDOR LIBRARY w/ PROMINENT FIREWOOD/GRATE/EMBERS, CLEAN TERRY PRINT & CURVED BABY GRAND PIANO!
    mf.box(1.55, 2.30, -15.80, -15.10, z0, z1, "brick")
    mf.box(1.55, 2.30, -13.90, -13.20, z0, z1, "brick")
    mf.box(1.55, 2.30, -15.10, -13.90, z0 + 1.18, z1, "brick")
    mf.box(2.14, 2.30, -15.10, -13.90, z0, z0 + 1.18, "soot")
    mf.box(1.42, 1.55, -15.95, -13.05, z0 + 1.18, z0 + 1.32, "walnut")
    mf.box(1.36, 1.55, -15.85, -13.15, z0, z0 + 0.09, "limestone")
    mf.box(1.55, 2.14, -15.10, -13.90, z0, z0 + 0.09, "limestone")
    # Black wrought-iron 3-bar fire grate + twin brass andirons + glowing ember bed + 3 prominently crossed walnut logs!
    mf.box(1.66, 2.04, -14.88, -14.12, z0 + 0.09, z0 + 0.15, "ember")
    for gy in (-14.88, -14.50, -14.12):
        mf.box(1.60, 2.02, gy - 0.015, gy + 0.015, z0 + 0.15, z0 + 0.18, "iron")
    for ay in (-14.92, -14.08):
        mf.cyl_z(*A_FRM.xy(1.58, ay), z0 + 0.09, z0 + 0.34, 0.018, 0.016, segs=10, mk="brass")
        mf.uv_sphere(*A_FRM.xy(1.58, ay), z0 + 0.36, 0.032, "brass", segs=12, rings=8)
    mf.cyl_axis(A_FRM.pt(1.74, -14.88, z0 + 0.24), A_FRM.pt(1.94, -14.14, z0 + 0.24), 0.052, "walnut", segs=10)
    mf.cyl_axis(A_FRM.pt(1.70, -14.16, z0 + 0.35), A_FRM.pt(1.98, -14.84, z0 + 0.35), 0.048, "walnut", segs=10)
    mf.cyl_axis(A_FRM.pt(1.76, -14.72, z0 + 0.45), A_FRM.pt(1.92, -14.28, z0 + 0.45), 0.044, "walnut", segs=10)
    fx_h, fy_h = A_FRM.xy(1.78, -14.50)
    add_area_light("Light_Hearth_Glow", lights_col, root, fx_h, fy_h, z0 + 0.65, 0.35, 0.70, 65.0, (1.0, 0.48, 0.12))
    fr_tp = Frame2D(A_FRM.xy(1.54, -13.30), A_FRM.xy(1.54, -15.70))
    mf.art_panel(fr_tp, 0.20, 2.20, -0.05, 0.0, z0 + 1.48, z0 + 2.65, "-D", "tex_terry", "gold")
    for dy_b in (-10.0, -13.0, -17.2, -19.6):
        ms.box(-3.95, 2.30, dy_b - 0.10, dy_b + 0.10, z1 - 0.16, z1, "walnut")
    mf.box(-2.90, 0.80, -16.80, -12.20, z0, z0 + 0.014, "rug_gold")
    add_sofa(mf, -1.95, -14.50, z0 + 0.014, yaw_deg=0.0, L=2.25, mk="leather")
    add_chair(mf, -0.45, -16.10, z0 + 0.014, yaw_deg=90.0, mk="leather", style="club")
    add_chair(mf, -0.95, -12.35, z0 + 0.014, yaw_deg=-90.0, mk="leather", style="club")
    mf.box(-0.95, 0.05, -15.15, -13.85, z0 + 0.42, z0 + 0.47, "walnut")
    for ox in (-0.86, -0.04):
        for oy in (-15.06, -13.94):
            mf.box(ox - 0.03, ox + 0.03, oy - 0.03, oy + 0.03, z0 + 0.014, z0 + 0.42, "walnut")
    mf.box(-0.70, -0.35, -14.70, -14.32, z0 + 0.47, z0 + 0.51, "book_red")
    mf.box(-0.68, -0.38, -14.68, -14.34, z0 + 0.51, z0 + 0.545, "book_navy")
    mf.cyl_z(*A_FRM.xy(-0.22, -14.35), z0 + 0.47, z0 + 0.50, 0.12, 0.11, segs=16, mk="brass")
    add_baby_grand_piano(mf, -1.10, -18.40, z0)
    for dy_l in (-11.5, -15.8):
        add_ceiling_fixture(mf, -0.8, dy_l, z1, kind="pendant")
        lx, ly = A_FRM.xy(-0.8, dy_l)
        add_area_light(f"Light_Lib_{int(abs(dy_l))}", lights_col, root, lx, ly, z1 - 0.16, 2.8, 2.4, 320.0)

    # 5. HERITAGE BANQUET ROOM w/ BRANCHED BRASS CANDELABRAS, PLACE SETTINGS & SCULPTED CHALICE TROPHIES!
    mf.box(3.85, 5.45, -17.60, -11.40, z0 + 0.72, z0 + 0.78, "walnut")
    for dy_p in (-16.6, -14.5, -12.4):
        mf.box(4.35, 4.95, dy_p - 0.14, dy_p + 0.14, z0, z0 + 0.72, "walnut")
    for dy_c in (-16.8, -15.6, -14.4, -13.2, -12.0):
        add_chair(mf, 3.35, dy_c, z0, yaw_deg=0.0, mk="leather")
        add_chair(mf, 5.95, dy_c, z0, yaw_deg=180.0, mk="leather")
        # Crisp porcelain dinner plates & navy napkins at each place setting
        for px_p in (4.18, 5.12):
            mf.cyl_z(*A_FRM.xy(px_p, dy_c), z0 + 0.78, z0 + 0.796, 0.14, 0.16, segs=18, mk="porcelain")
            mf.box(px_p - 0.06, px_p + 0.06, dy_c - 0.09, dy_c + 0.09, z0 + 0.796, z0 + 0.808, "navy")
    add_chair(mf, 4.65, -18.25, z0, yaw_deg=90.0, mk="leather")
    add_chair(mf, 4.65, -10.75, z0, yaw_deg=-90.0, mk="leather")
    for dy_k in (-16.0, -14.5, -13.0):
        add_candelabra(mf, 4.65, dy_k, z0 + 0.78)
    # Sculpted Walnut Chapter Trophy Cabinet w/ stemmed handled championship cups & plaques!
    mf.box(6.34, 6.70, -16.0, -13.0, z0, z0 + 0.72, "walnut")
    mf.box(6.34, 6.70, -16.0, -15.92, z0 + 0.72, z0 + 2.35, "walnut")
    mf.box(6.34, 6.70, -13.08, -13.0, z0 + 0.72, z0 + 2.35, "walnut")
    mf.box(6.34, 6.70, -16.0, -13.0, z0 + 2.35, z0 + 2.45, "walnut")
    mf.box(6.65, 6.70, -15.92, -13.08, z0 + 0.72, z0 + 2.35, "walnut")
    for zs_t in (z0 + 1.24, z0 + 1.78):
        mf.box(6.36, 6.65, -15.92, -13.08, zs_t, zs_t + 0.03, "walnut")
        for dy_t in (-15.35, -14.50, -13.65):
            add_trophy_cup(mf, 6.50, dy_t, zs_t + 0.03)
    fr_ch = Frame2D(A_FRM.xy(2.55, -12.0), A_FRM.xy(2.55, -17.0))
    mf.art_panel(fr_ch, 0.4, 2.2, 0.0, 0.05, z0 + 1.35, z0 + 2.48, "+D", "tex_charter", "gold")
    mf.art_panel(fr_ch, 2.8, 4.6, 0.0, 0.05, z0 + 1.35, z0 + 2.48, "+D", "tex_comp", "walnut")
    add_ceiling_fixture(mf, 4.65, -14.5, z1, kind="pendant")
    lx, ly = A_FRM.xy(4.65, -14.5)
    add_area_light("Light_Heritage", lights_col, root, lx, ly, z1 - 0.16, 2.6, 4.2, 340.0)

    # 6. STUDY HALL w/ 3 STUDY TABLES, BANKERS LAMPS, LAPTOPS, NATURAL BOOKCASE & WHITEBOARD!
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
    add_bookcase(mf, fr_stbk, 1.15, 2.10, z0, h=2.15, depth=0.34, seed=1929)
    lx, ly = A_FRM.xy(8.5, -14.5)
    add_area_light("Light_StudyHall", lights_col, root, lx, ly, z1 - 0.16, 2.0, 5.0, 320.0, (0.98, 0.98, 1.0))

    # 7. SW ARCHED SUN ROOM w/ ORGANIC MULTI-LEAF POTTED PLANT + 1F ADA BATH + NORTH WING ROOMS 101..105!
    cx_sr, cy_sr = A_FRM.xy(-0.3, -22.2)
    mf.cyl_z(cx_sr, cy_sr, z0 + 0.72, z0 + 0.77, 0.72, 0.72, segs=22, mk="oak_trim")
    mf.cyl_z(cx_sr, cy_sr, z0, z0 + 0.72, 0.12, 0.09, segs=14, mk="walnut")
    add_potted_plant(mf, -0.3, -22.2, z0 + 0.77, seed=608)
    for ang in (0, 90, 180, 270):
        add_chair(mf, -0.3 + 0.98*math.cos(math.radians(ang)), -22.2 + 0.98*math.sin(math.radians(ang)), z0, yaw_deg=ang + 180, mk="navy")
    add_ceiling_fixture(mf, -0.3, -22.2, z1, kind="drum")
    add_area_light("Light_SunRoom", lights_col, root, cx_sr, cy_sr, z1 - 0.16, 3.4, 1.6, 240.0)

    add_hollow_bath(ms, mf, 6.08, 9.98, -8.42, -2.28, z0, z1, n_sinks=3, lights_col=lights_col, root=root, tag="1F",
                    east_wins=[(-8.22, -6.72), (-4.82, -3.32)], west_door=(-6.34, -5.06))
    for sx in (-6.6, -3.0, 0.6, 4.2, 7.8):
        add_bed_desk_set(mf, sx, 5.75, z0, face="+E")
        add_shaker_desk(mf, sx - 0.62, sx + 0.62, 2.95, 3.65, z0)
        add_chair(mf, sx, 4.12, z0, yaw_deg=-90.0, mk="navy")
    lx, ly = A_FRM.xy(0.6, 4.5)
    add_area_light("Light_North1F", lights_col, root, lx, ly, z1 - 0.16, 5.6, 2.2, 280.0)
