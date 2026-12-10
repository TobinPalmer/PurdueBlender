"""Level 1 Interiors (Lobby/Atrium, WSLR 116 Auditorium, Electron Microscopy, South Glass Greenhouse & 1F ADA Restroom)."""
from wslr_core import (
    GAP, Z_L1_FLR, Z_L1_CEIL, Z_L2_FLR, Z_GH_EAVE,
    MeshBuilder, add_wall_x, add_wall_y, add_swivel_chair, add_shrub, add_invisible_area_light,
)

WT = 0.30


def _add_drum(mb, cx, cy, z_ceil, mats, r=0.24):
    mb.add_cyl_z(cx, cy, z_ceil - 0.028, z_ceil - GAP, r + 0.02, mats["brass"], segs=16)
    mb.add_cyl_z(cx, cy, z_ceil - 0.072, z_ceil - 0.032, r, mats["led_warm"], segs=16)


def _add_troffer(mb, cx, cy, z_ceil, mats, sx=1.20, sy=0.60):
    mb.add_box(cx - sx * 0.5, cx + sx * 0.5, cy - sy * 0.5, cy + sy * 0.5, z_ceil - 0.048, z_ceil - 0.026, mats["led_cool"])


def _add_sofa(mb, x0, x1, y0, y1, z0, facing, mat_fab, mat_wood, pillow_mat=None):
    for lx in (x0 + 0.07, x1 - 0.07):
        for ly in (y0 + 0.07, y1 - 0.07):
            mb.add_cyl_z(lx, ly, z0 + GAP, z0 + 0.12, 0.026, mat_wood, segs=8)
    mb.add_bevel_box(x0, x1, y0, y1, z0 + 0.124, z0 + 0.30, mat_fab, 0.025)
    bw = 0.24
    if facing in ("+x", "-x"):
        bx0, bx1 = (x0, x0 + bw) if facing == "+x" else (x1 - bw, x1)
        sx0, sx1 = (x0 + bw + GAP, x1 - 0.04) if facing == "+x" else (x0 + 0.04, x1 - bw - GAP)
        mb.add_bevel_box(bx0, bx1, y0 + 0.02, y1 - 0.02, z0 + 0.304, z0 + 0.86, mat_fab, 0.035)
        mb.add_bevel_box(sx0, sx1, y0, y0 + 0.18, z0 + 0.304, z0 + 0.62, mat_fab, 0.03)
        mb.add_bevel_box(sx0, sx1, y1 - 0.18, y1, z0 + 0.304, z0 + 0.62, mat_fab, 0.03)
        mb.add_bevel_box(sx0, sx1, y0 + 0.19, y1 - 0.19, z0 + 0.304, z0 + 0.46, mat_fab, 0.03)
        if pillow_mat:
            px = (sx0 + 0.11) if facing == "+x" else (sx1 - 0.11)
            for py in (y0 + 0.38, y1 - 0.38):
                mb.add_bevel_box(px - 0.07, px + 0.07, py - 0.16, py + 0.16, z0 + 0.466, z0 + 0.74, pillow_mat, 0.035)
    else:
        by0, by1 = (y0, y0 + bw) if facing == "+y" else (y1 - bw, y1)
        sy0, sy1 = (y0 + bw + GAP, y1 - 0.04) if facing == "+y" else (y0 + 0.04, y1 - bw - GAP)
        mb.add_bevel_box(x0 + 0.02, x1 - 0.02, by0, by1, z0 + 0.304, z0 + 0.86, mat_fab, 0.035)
        mb.add_bevel_box(x0, x0 + 0.18, sy0, sy1, z0 + 0.304, z0 + 0.62, mat_fab, 0.03)
        mb.add_bevel_box(x1 - 0.18, x1, sy0, sy1, z0 + 0.304, z0 + 0.62, mat_fab, 0.03)
        mb.add_bevel_box(x0 + 0.19, x1 - 0.19, sy0, sy1, z0 + 0.304, z0 + 0.46, mat_fab, 0.03)
        if pillow_mat:
            py = (sy0 + 0.11) if facing == "+y" else (sy1 - 0.11)
            for px in (x0 + 0.38, x1 - 0.38):
                mb.add_bevel_box(px - 0.16, px + 0.16, py - 0.07, py + 0.07, z0 + 0.466, z0 + 0.74, pillow_mat, 0.035)


def add_ada_restroom(mb_w, mb_f, x0, x1, y0, y1, zf, zc, mats, win_y0=+14.8, win_y1=+20.8, win_z0=2.65, win_z1=3.35):
    """Reusable 10/10 4-wall subway-tiled ADA Restroom (hollow porcelain undermount sinks + Sloan flushometer toilets!)."""
    zf2 = zf + 0.016
    mb_w.add_box(x0 + 0.04, x1 - 0.04, y0 + 0.04, y1 - 0.04, zf + GAP, zf2, mats["tile_floor"])
    # 4-Wall Subway Tile Liners (exact-fit East frosted window & West corridor entry doorway!)
    add_wall_y(mb_w, x1 - 0.055, x1 - 0.035, y0 + 0.06, y1 - 0.06, zf2 + GAP, zc - 0.03, mats["subway_tile"],
               openings=[(win_y0, win_y1, win_z0, win_z1)])
    add_wall_y(mb_w, x0 + 0.035, x0 + 0.055, y0 + 0.06, y1 - 0.06, zf2 + GAP, zc - 0.03, mats["subway_tile"],
               openings=[(y1 - 1.55, y1 - 0.45, zf, zf + 2.26)])
    add_wall_x(mb_w, y0 + 0.035, y0 + 0.055, x0 + 0.06, x1 - 0.06, zf2 + GAP, zc - 0.03, mats["subway_tile"])
    add_wall_x(mb_w, y1 - 0.055, y1 - 0.035, x0 + 0.06, x1 - 0.06, zf2 + GAP, zc - 0.03, mats["subway_tile"])

    # 2 Commercial Sloan Flushometer Toilets on East Tiled Wall (North Stall = Wide-Open ADA Stall clearly visible from entry!)
    for ty in (y0 + 1.35, y0 + 3.85):
        mb_f.add_cyl_z(x1 - 0.56, ty, zf2 + GAP, zf2 + 0.30, 0.14, mats["porcelain"], segs=16, r_top=0.18)
        mb_f.add_cyl_z(x1 - 0.56, ty, zf2 + 0.304, zf2 + 0.42, 0.195, mats["porcelain"], segs=18)
        mb_f.add_cyl_z(x1 - 0.34, ty, zf2 + 0.424, zf2 + 0.72, 0.022, mats["chrome"], segs=10)
        mb_f.add_cyl_y(x1 - 0.34, ty + 0.026, ty + 0.16, zf2 + 0.68, 0.014, mats["chrome"], segs=8)
    # Stainless ADA Grab Bars on East tiled wall behind wide-open North ADA Toilet (y0+3.85) + Chrome TP Holder!
    mb_f.add_cyl_y(x1 - 0.12, y0 + 3.20, y0 + 4.55, zf2 + 0.92, 0.020, mats["stainless"], segs=8)
    mb_f.add_box(x1 - 0.16, x1 - 0.06, y0 + 4.35, y0 + 4.52, zf2 + 0.64, zf2 + 0.74, mats["chrome"])
    # Grounded Slate Stall Dividers w/ Brushed-Stainless Floor Pilasters (between South Stall 2 & Open North ADA Stall 1!)
    mb_f.add_box(x1 - 1.68, x1 - 0.10, y0 + 2.55, y0 + 2.61, zf2 + 0.28, zf2 + 1.94, mats["lab_slate"])
    mb_f.add_box(x1 - 1.76, x1 - 1.684, y0 + 2.54, y0 + 2.62, zf2 + GAP, zf2 + 1.98, mats["stainless"])

    # Articulated 3-Sink Shaker Vanity w/ TRUE HOLLOW RECESSED PORCELAIN UNDERMOUNT BOWLS & Chrome Drains (West Wall!)
    vy0, vy1 = y0 + 0.70, y1 - 1.85
    mb_f.add_box(x0 + 0.08, x0 + 0.66, vy0 + 0.02, vy1 - 0.02, zf2 + GAP, zf2 + 0.09, mats["walnut"])
    mb_f.add_box(x0 + 0.08, x0 + 0.72, vy0, vy1, zf2 + 0.094, zf2 + 0.70, mats["oak"])
    mb_f.add_box(x0 + 0.66, x0 + 0.72, vy0, vy1, zf2 + 0.704, zf2 + 0.82, mats["oak"])
    mb_f.add_box(x0 + 0.08, x0 + 0.18, vy0, vy1, zf2 + 0.704, zf2 + 0.82, mats["oak"])
    for k in range(6):
        dy0 = vy0 + 0.04 + k * ((vy1 - vy0 - 0.08) / 6.0)
        dy1 = dy0 + ((vy1 - vy0 - 0.08) / 6.0) - 0.03
        mb_f.add_box(x0 + 0.724, x0 + 0.744, dy0, dy1, zf2 + 0.14, zf2 + 0.78, mats["walnut"])
        mb_f.add_box(x0 + 0.748, x0 + 0.766, 0.5*(dy0+dy1)-0.012, 0.5*(dy0+dy1)+0.012, zf2 + 0.54, zf2 + 0.70, mats["brass"])
    s_ys = (vy0 + 0.70, 0.5 * (vy0 + vy1), vy1 - 0.70)
    mb_f.add_box(x0 + 0.07, x0 + 0.25, vy0 - 0.04, vy1 + 0.04, zf2 + 0.824, zf2 + 0.88, mats["marble_wht"])
    mb_f.add_box(x0 + 0.63, x0 + 0.78, vy0 - 0.04, vy1 + 0.04, zf2 + 0.824, zf2 + 0.88, mats["marble_wht"])
    cuts = [vy0 - 0.04]
    for sy in s_ys:
        cuts += [sy - 0.214, sy + 0.214]
    cuts.append(vy1 + 0.04)
    for k in range(0, len(cuts), 2):
        mb_f.add_box(x0 + 0.254, x0 + 0.626, cuts[k], cuts[k + 1], zf2 + 0.824, zf2 + 0.88, mats["marble_wht"])
    for sy in s_ys:
        mb_f.add_box(x0 + 0.25, x0 + 0.63, sy - 0.21, sy + 0.21, zf2 + 0.73, zf2 + 0.75, mats["porcelain"])
        mb_f.add_box(x0 + 0.25, x0 + 0.27, sy - 0.21, sy + 0.21, zf2 + 0.754, zf2 + 0.82, mats["porcelain"])
        mb_f.add_box(x0 + 0.61, x0 + 0.63, sy - 0.21, sy + 0.21, zf2 + 0.754, zf2 + 0.82, mats["porcelain"])
        mb_f.add_box(x0 + 0.274, x0 + 0.606, sy - 0.21, sy - 0.19, zf2 + 0.754, zf2 + 0.82, mats["porcelain"])
        mb_f.add_box(x0 + 0.274, x0 + 0.606, sy + 0.19, sy + 0.21, zf2 + 0.754, zf2 + 0.82, mats["porcelain"])
        mb_f.add_cyl_z(x0 + 0.44, sy, zf2 + 0.754, zf2 + 0.762, 0.038, mats["iron_black"], segs=12)
        mb_f.add_cyl_z(x0 + 0.19, sy, zf2 + 0.884, zf2 + 1.11, 0.015, mats["chrome"], segs=8)
        mb_f.add_cyl_x(x0 + 0.210, x0 + 0.36, sy, zf2 + 1.09, 0.012, mats["chrome"], segs=8)
    mb_f.add_box(x0 + 0.07, x0 + 0.11, vy0 + 0.06, vy1 - 0.06, zf2 + 1.16, zf2 + 2.18, mats["brass"])
    mb_f.add_box(x0 + 0.112, x0 + 0.122, vy0 + 0.12, vy1 - 0.12, zf2 + 1.22, zf2 + 2.12, mats["mirror"])
    mb_f.add_box(x0 + 0.08, x0 + 0.16, vy0 + 0.18, vy1 - 0.18, zf2 + 2.24, zf2 + 2.34, mats["led_warm"])
    # Visible Brushed-Stainless Paper-Towel Dispenser (dark slot) & Open-Chute Waste Bin on South Tiled Wall!
    mb_f.add_box(x0 + 1.50, x0 + 1.94, y0 + 0.06, y0 + 0.18, zf2 + 1.24, zf2 + 1.68, mats["stainless"])
    mb_f.add_box(x0 + 1.56, x0 + 1.88, y0 + 0.08, y0 + 0.16, zf2 + 1.21, zf2 + 1.236, mats["iron_black"])
    mb_f.add_box(x0 + 1.54, x0 + 1.90, y0 + 0.06, y0 + 0.32, zf2 + GAP, zf2 + 0.66, mats["stainless"])
    mb_f.add_box(x0 + 1.58, x0 + 1.86, y0 + 0.10, y0 + 0.28, zf2 + 0.664, zf2 + 0.68, mats["iron_black"])
    _add_drum(mb_f, 0.5 * (x0 + x1), y0 + 1.85, zc - 0.026, mats, r=0.28)
    _add_drum(mb_f, 0.5 * (x0 + x1), y0 + 4.35, zc - 0.026, mats, r=0.28)


def build_int_l1(coll, root_obj, mats):
    mb_w = MeshBuilder("WSLR_Int_L1_Walls")
    mb_f = MeshBuilder("WSLR_Int_L1_Furn")
    mb_g = MeshBuilder("WSLR_Int_Greenhouse_Furn")

    zf, zc = Z_L1_FLR, Z_L1_CEIL
    # =========================================================================
    # 1. LEVEL 1 EXTERIOR DRYWALL LINERS (Exact-fit to exterior windows -> ZERO raw brick indoors!)
    # =========================================================================
    # NW Wing liners (X=-15.05..-9.60, Y=+9.12..+33.70)
    add_wall_y(mb_w, -15.04, -15.018, +9.14, +33.68, zf + GAP, zc - 0.026, mats["drywall"],
               openings=[(+10.20, +26.40, 1.15, 3.55), (+28.20, +32.60, 0.02, 2.95)])
    add_wall_x(mb_w, +9.13, +9.152, -15.01, -9.60, zf + GAP, zc - 0.026, mats["drywall"],
               openings=[(-14.4, -10.6, 1.15, 3.55)])
    add_wall_x(mb_w, +33.678, +33.70, -15.01, -9.90, zf + GAP, zc - 0.026, mats["drywall"])
    # Central West & SW Wing liners + East Long Wall liner
    add_wall_y(mb_w, -9.59, -9.568, -14.70, +9.12, zf + GAP, zc - 0.026, mats["drywall"],
               openings=[(-13.8, +7.8, 0.14, 0.72), (-13.8, +7.8, 2.65, 3.35)])
    add_wall_y(mb_w, -15.54, -15.518, -27.68, -15.01, zf + GAP, zc - 0.026, mats["drywall"],
               openings=[(-26.4, -15.6, 2.65, 3.35)])
    add_wall_y(mb_w, +15.518, +15.54, -31.53, +33.98, zf + GAP, zc - 0.026, mats["drywall"],
               openings=[(-30.4, -28.4, 0.02, 2.50), (-27.0, -15.5, 2.65, 3.35), (-12.5, +8.5, 2.65, 3.35),
                         (+14.8, +20.8, 2.65, 3.35), (+22.5, +32.5, 2.65, 3.35)])
    add_wall_x(mb_w, -31.54, -31.518, -6.45, +15.51, zf + GAP, zc - 0.026, mats["drywall"],
               openings=[(+4.80, +8.40, 0.02, 2.65)])
    # Level 1 Ceiling Plaster (leaving open NW Atrium Stairwell shaft X=-15.00..-10.16, Y=+24.16..+27.84!)
    mb_w.add_box(-9.56, +15.50, -31.50, +33.95, zc - 0.024, zc - GAP, mats["ceil_white"])
    mb_w.add_box(-15.00, -9.56 - GAP, +9.16, +24.16, zc - 0.024, zc - GAP, mats["ceil_white"])
    mb_w.add_box(-15.00, -9.56 - GAP, +27.84, +33.66, zc - 0.024, zc - GAP, mats["ceil_white"])
    mb_w.add_box(-10.16, -9.56 - GAP, +24.18, +27.82, zc - 0.024, zc - GAP, mats["ceil_white"])
    mb_w.add_box(-15.50, -9.56 - GAP, -27.66, -15.02, zc - 0.024, zc - GAP, mats["ceil_white"])
    # North Link L1 Drywall Liners & Ceiling Plaster (X=-9.88..+15.53, Y=+34.02..+43.07)
    add_wall_y(mb_w, -9.89, -9.868, +34.02, +43.07, zf + GAP, zc - 0.026, mats["drywall"], openings=[(+35.5, +41.5, 2.65, 3.35)])
    add_wall_y(mb_w, +15.518, +15.54, +34.02, +43.07, zf + GAP, zc - 0.026, mats["drywall"], openings=[(+35.5, +41.5, 2.65, 3.35)])
    add_wall_x(mb_w, +43.058, +43.08, -9.86, +15.51, zf + GAP, zc - 0.026, mats["drywall"])
    mb_w.add_box(-9.86, +15.50, +34.04, +43.05, zc - 0.024, zc - GAP, mats["ceil_white"])
    # Sealed inter-floor drywall stairwell fascia rim around NW Stairwell opening (Z=4.25..4.42 m!) + West wall band!
    mb_w.add_box(-10.22, -10.18, +24.18, +27.82, Z_L1_CEIL, Z_L2_FLR, mats["drywall"])
    mb_w.add_box(-14.98, -10.22 - GAP, +24.18, +24.22, Z_L1_CEIL, Z_L2_FLR, mats["drywall"])
    mb_w.add_box(-14.98, -10.22 - GAP, +27.78, +27.82, Z_L1_CEIL, Z_L2_FLR, mats["drywall"])
    mb_w.add_box(-15.04, -15.018, +24.16, +27.84, Z_L1_CEIL - 0.022, Z_L2_FLR, mats["drywall"])
    # West closure wall sealing WSLR 116 Auditorium from NW Lounge (X=-9.59..-9.568, Y=+9.16..+13.84)
    add_wall_y(mb_w, -9.59, -9.568, +9.16, +13.84, zf + GAP, zc - 0.026, mats["drywall"])

    # Interior L1 Structural Partitions dividing Lobby, WSLR 116 Auditorium, Electron Microscopy & 1F Restroom!
    # North Auditorium Wall (Y=+13.86..+14.04) w/ double entry doors cleanly flanking BOTH projection screens!
    aud_n_doors = [(-8.4, -6.4, zf, 2.65), (+11.2, +13.2, zf, 2.65)]
    add_wall_x(mb_w, +13.86, +14.04, -9.56, +15.50, zf + GAP, zc - 0.026, mats["drywall"], openings=aud_n_doors)
    # Proud Walnut Door Casings on North & South Auditorium Doorways + Lobby Feature Wall Doorways!
    for dx0, dx1, _, dz1 in aud_n_doors:
        for fy0, fy1 in ((+13.825, +13.856), (+14.044, +14.075)):
            mb_w.add_box(dx0 - 0.07, dx0, fy0, fy1, zf + 0.018, dz1 - GAP, mats["walnut"])
            mb_w.add_box(dx1, dx1 + 0.07, fy0, fy1, zf + 0.018, dz1 - GAP, mats["walnut"])
            mb_w.add_box(dx0 - 0.07, dx1 + 0.07, fy0, fy1, dz1, dz1 + 0.07, mats["walnut"])
    # Architectural Walnut Acoustic Service Door Leaf w/ Stainless Crash Bar sealing NE Auditorium opening (+11.2..+13.2) cleanly!
    mb_f.add_box(+11.22, +13.18, +13.92, +13.98, zf + 0.018, 2.63, mats["walnut"])
    mb_f.add_box(+11.50, +12.90, +13.86, +13.916, 1.02, 1.10, mats["stainless"])
    # South Auditorium Wall (Y=-4.36..-4.18) separating WSLR 116 from Electron Microscopy Center
    aud_s_doors = [(-8.4, -6.6, zf, 2.65), (+5.4, +7.6, zf, 2.65)]
    add_wall_x(mb_w, -4.36, -4.18, -9.56, +15.50, zf + GAP, zc - 0.026, mats["drywall"], openings=aud_s_doors)
    for dx0, dx1, _, dz1 in aud_s_doors:
        for fy0, fy1 in ((-4.395, -4.364), (-4.176, -4.145)):
            mb_w.add_box(dx0 - 0.07, dx0, fy0, fy1, zf + 0.018, dz1 - GAP, mats["walnut"])
            mb_w.add_box(dx1, dx1 + 0.07, fy0, fy1, zf + 0.018, dz1 - GAP, mats["walnut"])
            mb_w.add_box(dx0 - 0.07, dx1 + 0.07, fy0, fy1, dz1, dz1 + 0.07, mats["walnut"])
    # Architectural Walnut Exit Door Leaf w/ Stainless Crash Bar seated cleanly inside SW Auditorium doorway (-8.4..-6.6)!
    mb_f.add_box(-8.38, -6.62, -4.30, -4.24, zf + 0.018, 2.63, mats["walnut"])
    mb_f.add_box(-8.10, -6.90, -4.236, -4.19, 1.02, 1.10, mats["stainless"])
    # Lobby Feature Wall separating NW Atrium from 1F Restroom & East Office Corridor (X=+7.00..+7.18, Y=+14.06..+29.5)
    add_wall_y(mb_w, +7.00, +7.18, +14.06, +29.50, zf + GAP, zc - 0.026, mats["drywall"],
               openings=[(+19.85, +20.95, zf, 2.26), (+24.2, +26.4, zf, 2.65)])
    for dy0, dy1, dz1 in ((+19.85, +20.95, 2.26), (+24.2, +26.4, 2.65)):
        mb_w.add_box(+6.965, +6.996, dy0 - 0.07, dy0, zf + GAP, dz1 - GAP, mats["walnut"])
        mb_w.add_box(+6.965, +6.996, dy1, dy1 + 0.07, zf + GAP, dz1 - GAP, mats["walnut"])
        mb_w.add_box(+6.965, +6.996, dy0 - 0.07, dy1 + 0.07, dz1, dz1 + 0.07, mats["walnut"])
    add_wall_x(mb_w, +21.38, +21.56, +7.20, +15.50, zf + GAP, zc - 0.026, mats["drywall"])

    # =========================================================================
    # 2. NW MAIN ENTRY LOBBY & ROY L. WHISTLER HERITAGE ATRIUM (int_01, int_02!)
    # =========================================================================
    # Walnut Feature Heritage Wall Paneling on West face of X=+7.00 wall (Y=+21.6..+29.2)
    mb_f.add_box(+6.92, +6.99, +21.60, +24.00, zf + 0.14, 3.65, mats["walnut"])
    mb_f.add_box(+6.92, +6.99, +26.60, +29.40, zf + 0.14, 3.65, mats["walnut"])
    # Backlit Lobby Feature Plaque, Roy L. Whistler Tribute Portrait & Directory (facing -X: +Y is LEFT!)
    mb_f.add_box(+6.86, +6.915, +26.80, +29.20, 1.55, 2.95, mats["brass"])
    mb_f.add_quad((+6.854, +29.12, 1.63), (+6.854, +26.88, 1.63), (+6.854, +26.88, 2.87), (+6.854, +29.12, 2.87), mats["tex_lobby_sign"])
    mb_f.add_box(+6.86, +6.915, +21.85, +23.75, 1.25, 3.15, mats["walnut"])
    mb_f.add_quad((+6.854, +23.68, 1.32), (+6.854, +21.92, 1.32), (+6.854, +21.92, 3.08), (+6.854, +23.68, 3.08), mats["tex_tribute"])
    # Building Directory & Purdue Agriculture Hanging Heritage Banner on North Auditorium Lobby Wall (Y=+14.06, facing +Y: +X is LEFT!)
    mb_f.add_box(-0.80, +1.00, +14.05, +14.12, 1.18, 3.08, mats["brass"])
    mb_f.add_quad((+0.93, +14.126, 1.25), (-0.73, +14.126, 1.25), (-0.73, +14.126, 3.01), (+0.93, +14.126, 3.01), mats["tex_dir_l1"])
    mb_f.add_box(-5.40, -3.70, +14.06, +14.11, 1.15, 3.45, mats["walnut"])
    mb_f.add_quad((-3.76, +14.116, 1.22), (-5.34, +14.116, 1.22), (-5.34, +14.116, 3.38), (-3.76, +14.116, 3.38), mats["tex_ag_banner"])
    # Illuminated Carbohydrate Molecular Model Display Vitrine (X=-2.6..+1.8, Y=+22.4..+23.4)
    mb_f.add_box(-2.55, +1.75, +22.44, +23.36, zf + GAP, 0.10, mats["walnut"])
    mb_f.add_box(-2.60, +1.80, +22.40, +23.40, 0.104, 0.88, mats["walnut"])
    for k in range(4):
        dx0 = -2.50 + k * 1.06
        for fy0, fy1 in ((+22.376, +22.396), (+23.404, +23.424)):
            mb_f.add_box(dx0, dx0 + 0.96, fy0, fy1, 0.14, 0.82, mats["oak"])
    mb_f.add_box(-2.60, +1.80, +22.40, +23.40, 0.884, 0.94, mats["marble_wht"])
    # 3D Ball-and-Stick Carbohydrate Molecular Models inside Lobby Display!
    for mx, mc in ((-1.70, mats["brass"]), (-0.40, mats["reagent_blue"]), (+0.90, mats["crimson_metal"])):
        mb_f.add_cyl_z(mx, +22.90, 0.944, 1.18, 0.022, mats["chrome"], segs=8)
        mb_f.add_sphere(mx, +22.90, 1.32, 0.11, mc)
        for dx, dy, dz in ((0.24, 0.0, 0.10), (-0.24, 0.0, 0.10), (0.0, 0.22, 0.14), (0.0, -0.22, 0.14)):
            mb_f.add_sphere(mx + dx, +22.90 + dy, 1.32 + dz, 0.072, mats["porcelain"])
    # Modern Atrium Lounge Seating facing the 12-pane NW Curtain Wall (X=-14.2..-9.8, Y=+14.6..+21.6)
    mb_f.add_box(-13.80, -8.80, +15.00, +21.60, zf + GAP, zf + 0.014, mats["carpet_slate"])
    _add_sofa(mb_f, -13.30, -12.35, +16.40, +19.80, zf + 0.018, "+x", mats["seat_charcoal"], mats["walnut"], mats["brass"])
    _add_sofa(mb_f, -10.45, -9.50, +16.40, +19.80, zf + 0.018, "-x", mats["seat_crimson"], mats["walnut"], mats["brass"])
    mb_f.add_box(-11.85, -10.95, +17.10, +19.10, 0.44, 0.49, mats["oak"])
    for lx in (-11.75, -11.05):
        for ly in (+17.20, +19.00):
            mb_f.add_cyl_z(lx, ly, zf + 0.018, 0.436, 0.028, mats["iron_black"], segs=8)
    mb_f.add_box(-11.60, -11.20, +17.70, +18.20, 0.494, 0.53, mats["brass"])
    # Grounded Oak & Dark-Steel Main Staircase (X=-14.70..-10.30, Y=+24.4..+27.6, rising L1 -> L2!)
    for st in range(18):
        zs = zf + 0.04 + st * 0.242
        xs = -14.70 + st * 0.245
        mb_f.add_box(xs, xs + 0.23, +24.55, +27.45, zs, zs + 0.045, mats["oak"])
        mb_f.add_box(xs, xs + 0.04, +24.55, +27.45, max(zf + 0.02, zs - 0.195), zs - GAP, mats["trim_white"])
        if st % 2 == 0:
            mb_f.add_cyl_z(xs + 0.11, +24.62, zs + 0.05, zs + 0.88, 0.016, mats["iron_black"], segs=8)
            mb_f.add_cyl_z(xs + 0.11, +27.38, zs + 0.05, zs + 0.88, 0.016, mats["iron_black"], segs=8)
    # Matching Twin Oak Bottom Newel Posts + Continuous Smooth Sloped Oak Handrails on BOTH Sides + Dark-Steel Under-Stringers!
    for ny in (+24.62, +27.38):
        mb_f.add_box(-14.80, -14.71, ny - 0.045, ny + 0.045, zf + GAP, zf + 1.08, mats["oak"])
    mb_f.add_beam((-14.68, +24.62, zf + 1.03), (-10.18, +24.62, Z_L2_FLR + 1.03), 0.058, 0.052, mats["oak"])
    mb_f.add_beam((-14.68, +27.38, zf + 1.03), (-10.18, +27.38, Z_L2_FLR + 1.03), 0.058, 0.052, mats["oak"])
    mb_f.add_beam((-14.65, +24.47, zf + 0.08), (-10.35, +24.47, zf + 4.10), 0.06, 0.16, mats["iron_black"])
    mb_f.add_beam((-14.65, +27.53, zf + 0.08), (-10.35, +27.53, zf + 4.10), 0.06, 0.16, mats["iron_black"])
    # Continuous White Baseboards across Lobby & EMC walls (cleanly trimmed around doorways!)
    mb_w.add_box(-14.98, -9.95, +33.65, +33.675, zf + GAP, zf + 0.12, mats["trim_white"])
    mb_w.add_box(-6.30, +6.95, +14.045, +14.07, zf + GAP, zf + 0.12, mats["trim_white"])
    mb_w.add_box(+6.97, +6.996, +14.12, +19.75, zf + GAP, zf + 0.12, mats["trim_white"])
    mb_w.add_box(+6.97, +6.996, +21.05, +24.10, zf + GAP, zf + 0.12, mats["trim_white"])
    mb_w.add_box(+6.97, +6.996, +26.50, +29.45, zf + GAP, zf + 0.12, mats["trim_white"])
    mb_w.add_box(-6.50, +5.30, -4.39, -4.365, zf + 0.018, zf + 0.13, mats["trim_white"])
    mb_w.add_box(+7.70, +15.45, -4.39, -4.365, zf + 0.018, zf + 0.13, mats["trim_white"])
    for lx, ly in ((-11.2, +18.2), (-4.0, +24.0), (+2.0, +28.0), (+2.0, +18.5), (-4.0, +30.5)):
        _add_drum(mb_f, lx, ly, zc - 0.026, mats, r=0.28)

    # =========================================================================
    # 3. ICONIC WSLR 116 TIERED SEMINAR & LECTURE AUDITORIUM (int_03, int_04!)
    # =========================================================================
    mb_w.add_box(-9.50, +15.46, -4.14, +13.82, zf + GAP, zf + 0.014, mats["carpet_slate"])
    # Acoustic Warm-Oak Vertical Slat Side Panels on West & East Auditorium Walls (below ribbon windows Z=0.14..2.55!)
    for sy in [-3.4 + k * 0.65 for k in range(26)]:
        mb_f.add_box(-9.54, -9.49, sy, sy + 0.16, 0.80, 2.58, mats["oak"])
        mb_f.add_box(+15.46, +15.51, sy, sy + 0.16, 0.18, 2.58, mats["oak"])
    # Front Seminar Presentation Stage (Y=+10.2..+13.78) + Curved Walnut Lectern + Dual Projection Screens!
    mb_f.add_box(-9.40, +15.36, +10.20, +13.78, zf + 0.018, 0.28, mats["oak"])
    mb_f.add_box(+1.20, +2.40, +10.55, +11.20, 0.284, 1.38, mats["walnut"])
    mb_f.add_box(+1.12, +2.48, +10.48, +11.28, 1.384, 1.44, mats["oak"])
    mb_f.add_cyl_z(+1.80, +10.70, 1.444, 1.66, 0.012, mats["iron_black"], segs=8)
    # Dual Glowing Projection Screens on North Wall (Y=+13.82, facing -Y: -X is LEFT — 100% clear of BOTH doorways!)
    mb_f.add_box(-5.20, +3.20, +13.76, +13.84, 1.15, 3.85, mats["iron_black"])
    mb_f.add_quad((-5.12, +13.754, 1.23), (+3.12, +13.754, 1.23), (+3.12, +13.754, 3.77), (-5.12, +13.754, 3.77), mats["tex_116_main"])
    mb_f.add_box(+4.20, +10.20, +13.76, +13.84, 1.25, 3.75, mats["iron_black"])
    mb_f.add_quad((+4.28, +13.754, 1.33), (+10.12, +13.754, 1.33), (+10.12, +13.754, 3.67), (+4.28, +13.754, 3.67), mats["tex_116_mol"])
    # 5 Stepped Tiered Rows of Crimson Auditorium Seats (w/ solid steel rear spine posts!) & Oak Writing Tablets!
    for r in range(5):
        ry0 = 6.80 - r * 2.10
        ry1 = ry0 + 1.85
        zr = zf + 0.018 + r * 0.18
        if r > 0:
            mb_w.add_box(-8.60, +14.20, ry0, ry1, zf + 0.018, zr, mats["carpet_slate"])
        for blk_x0, blk_x1 in ((-8.2, +0.8), (+3.8, +13.6)):
            # Continuous oak lecture writing desk + steel modesty legs
            mb_f.add_box(blk_x0, blk_x1, ry0 + 1.18, ry0 + 1.62, zr + 0.72, zr + 0.76, mats["oak"])
            for lx in (blk_x0 + 0.25, 0.5*(blk_x0+blk_x1), blk_x1 - 0.25):
                mb_f.add_cyl_z(lx, ry0 + 1.40, zr + GAP, zr + 0.716, 0.028, mats["iron_black"], segs=8)
            n_s = int((blk_x1 - blk_x0) / 1.12)
            for k in range(n_s):
                sx = blk_x0 + 0.55 + k * 1.10
                mb_f.add_cyl_z(sx, ry0 + 0.65, zr + GAP, zr + 0.40, 0.032, mats["iron_black"], segs=8)
                # Sturdy steel under-seat support bar + twin vertical rear spine posts joining seat pan & backrest!
                mb_f.add_box(sx - 0.04, sx + 0.04, ry0 + 0.34, ry0 + 0.72, zr + 0.404, zr + 0.422, mats["iron_black"])
                mb_f.add_box(sx - 0.04, sx + 0.04, ry0 + 0.33, ry0 + 0.356, zr + 0.426, zr + 0.76, mats["iron_black"])
                mb_f.add_bevel_box(sx - 0.24, sx + 0.24, ry0 + 0.44, ry0 + 0.88, zr + 0.426, zr + 0.50, mats["seat_crimson"], 0.02)
                mb_f.add_bevel_box(sx - 0.24, sx + 0.24, ry0 + 0.36, ry0 + 0.436, zr + 0.504, zr + 0.92, mats["seat_crimson"], 0.02)
    for ax in (-5.0, +2.4, +10.0):
        for ay in (+0.5, +6.5, +11.8):
            _add_troffer(mb_f, ax, ay, zc, mats, sx=1.40, sy=0.65)

    # =========================================================================
    # 4. PURDUE ELECTRON MICROSCOPY CENTER (WSLR S042/120, int_05!)
    # =========================================================================
    mb_w.add_box(-9.50, +15.46, -31.48, -4.40, zf + GAP, zf + 0.014, mats["lab_vct"])
    # Framed EMC High-Voltage Safety Plaque & Agronomy Poster on North EMC Wall (Y=-4.38, facing -Y!)
    mb_f.add_box(-4.20, +0.40, -4.44, -4.37, 1.55, 3.05, mats["iron_black"])
    mb_f.add_quad((-4.12, -4.446, 1.62), (+0.32, -4.446, 1.62), (+0.32, -4.446, 2.98), (-4.12, -4.446, 2.98), mats["tex_em_safety"])
    mb_f.add_box(+1.80, +4.40, -4.44, -4.37, 1.45, 3.10, mats["walnut"])
    mb_f.add_quad((+1.88, -4.446, 1.52), (+4.32, -4.446, 1.52), (+4.32, -4.446, 3.03), (+1.88, -4.446, 3.03), mats["tex_poster_agro"])
    # Twin Towering Precision Electron Microscope Columns (TEM-2100F & FE-SEM QUANTA) + Dual-Monitor Consoles!
    for ex, ey, tex_em in ((-3.4, -14.8, "tex_em_1"), (+6.6, -14.8, "tex_em_2")):
        # Heavy anti-vibration steel & epoxy isolation base
        mb_f.add_box(ex - 1.15, ex + 1.15, ey - 1.10, ey + 1.10, zf + 0.018, 0.86, mats["lab_slate"])
        mb_f.add_box(ex - 1.20, ex + 1.20, ey - 1.15, ey + 1.15, 0.864, 0.94, mats["epoxy_black"])
        # Multi-stage stacked cylindrical stainless/slate electron optical vacuum column!
        mb_f.add_cyl_z(ex, ey, 0.944, 1.42, 0.44, mats["stainless"], segs=20)
        mb_f.add_cyl_z(ex, ey, 1.424, 1.52, 0.48, mats["brass"], segs=20)
        mb_f.add_cyl_z(ex, ey, 1.524, 2.28, 0.30, mats["lab_slate"], segs=20)
        mb_f.add_cyl_z(ex, ey, 2.284, 2.40, 0.34, mats["chrome"], segs=20)
        mb_f.add_cyl_z(ex, ey, 2.404, 2.98, 0.22, mats["stainless"], segs=20, r_top=0.16)
        # Cryo-EM liquid nitrogen dewar cylinder beside column
        mb_f.add_cyl_z(ex + 1.65, ey + 0.40, zf + 0.018, 1.18, 0.28, mats["stainless"], segs=16)
        mb_f.add_cyl_z(ex + 1.65, ey + 0.40, 1.184, 1.38, 0.11, mats["chrome"], segs=12)
        # Dual-Monitor Operator Control Desk right in front of microscope column (Y = ey - 2.6)!
        mb_f.add_box(ex - 1.55, ex + 1.55, ey - 2.95, ey - 2.05, 0.72, 0.77, mats["oak"])
        mb_f.add_box(ex - 1.50, ex - 0.95, ey - 2.90, ey - 2.10, zf + 0.018, 0.716, mats["lab_slate"])
        mb_f.add_box(ex + 0.95, ex + 1.50, ey - 2.90, ey - 2.10, zf + 0.018, 0.716, mats["lab_slate"])
        for mx in (ex - 0.56, ex + 0.56):
            mb_f.add_cyl_z(mx, ey - 2.35, 0.774, 0.94, 0.032, mats["iron_black"], segs=8)
            mb_f.add_box(mx - 0.48, mx + 0.48, ey - 2.38, ey - 2.32, 0.944, 1.52, mats["iron_black"])
            mb_f.add_quad((mx - 0.45, ey - 2.386, 0.97), (mx + 0.45, ey - 2.386, 0.97),
                          (mx + 0.45, ey - 2.386, 1.49), (mx - 0.45, ey - 2.386, 1.49), mats[tex_em])
        add_swivel_chair(mb_f, ex, ey - 3.35, zf + 0.018, 0.0, mats["seat_charcoal"], mats["chrome"])
    # Specimen Prep Black-Epoxy Bench along East EMC Wall + Central Cryo-Sample Prep Island & SW Wing Benches!
    mb_f.add_box(+14.45, +15.46, -26.0, -8.0, zf + 0.018, 0.88, mats["lab_slate"])
    mb_f.add_box(+14.40, +15.48, -26.04, -7.96, 0.884, 0.94, mats["epoxy_black"])
    mb_f.add_box(-0.60, +3.60, -25.20, -24.10, zf + 0.018, 0.88, mats["lab_slate"])
    mb_f.add_box(-0.66, +3.66, -25.26, -24.04, 0.884, 0.94, mats["epoxy_black"])
    for sx in (-0.1, +1.5, +3.1):
        mb_f.add_cyl_z(sx, -24.65, 0.944, 1.18, 0.06, mats["reagent_blue" if sx < 2 else "reagent_amber"], segs=10, r_top=0.025)
    mb_f.add_box(-14.60, -10.80, -24.20, -23.00, zf + 0.018, 0.88, mats["lab_slate"])
    mb_f.add_box(-14.66, -10.74, -24.26, -22.94, 0.884, 0.94, mats["epoxy_black"])
    mb_f.add_box(-14.60, -10.80, -19.20, -18.00, zf + 0.018, 0.88, mats["lab_slate"])
    mb_f.add_box(-14.66, -10.74, -19.26, -17.94, 0.884, 0.94, mats["epoxy_black"])
    for ex in (-4.0, +2.0, +8.5):
        for ey in (-24.0, -16.5, -9.0):
            _add_troffer(mb_f, ex, ey, zc, mats, sx=1.30, sy=0.60)

    # =========================================================================
    # 5. ICONIC ATTACHED SOUTH GLASS RESEARCH GREENHOUSE (X=-1.32..+14.97, Y=-43.11..-31.87, int_06..07!)
    # =========================================================================
    # Dark-steel central drainage grate running N-S down main greenhouse aisle
    mb_g.add_box(+6.35, +6.95, -42.60, -32.20, zf + GAP, zf + 0.018, mats["iron_black"])
    # Framed "WSLR RESEARCH GREENHOUSE • CLIMATE LOG" lowered cleanly clear of overhead grow-light bar (facing -Y!)
    mb_g.add_box(+0.40, +3.20, -31.93, -31.87, 1.12, 2.42, mats["alum_gh"])
    mb_g.add_quad((+0.48, -31.936, 1.19), (+3.12, -31.936, 1.19), (+3.12, -31.936, 2.35), (+0.48, -31.936, 2.35), mats["tex_gh_log"])
    # 4 Rolling Galvanized-Steel Research Plant Benches stocked w/ 48 Potted Hybrid Maize, Soybean & Wheat Specimens + Overhead LED Grow-Lights!
    for bx0, bx1 in ((+0.15, +5.35), (+8.15, +13.35)):
        for by0, by1 in ((-41.80, -38.20), (-36.40, -32.80)):
            for lx in (bx0 + 0.18, 0.5*(bx0+bx1), bx1 - 0.18):
                for ly in (by0 + 0.18, by1 - 0.18):
                    mb_g.add_cyl_z(lx, ly, zf + GAP, 0.80, 0.028, mats["galv_steel"], segs=8)
            mb_g.add_box(bx0, bx1, by0, by1, 0.804, 0.87, mats["alum_gh"])
            # 12 research pots & lush multi-frond crop specimens per bench (48 total!)
            for r in range(2):
                for c in range(6):
                    px = bx0 + 0.45 + c * 0.86
                    py = by0 + 0.85 + r * 1.90
                    mb_g.add_cyl_z(px, py, 0.874, 1.08, 0.12, mats["terracotta" if (c + r) % 2 == 0 else "iron_black"], segs=10, r_top=0.155)
                    mb_g.add_cyl_z(px, py, 1.084, 1.10, 0.145, mats["soil_dark"], segs=10)
                    add_shrub(mb_g, px, py, 1.10, 0.55 + 0.12 * (c % 3), 0.30, mats["bark"],
                              mats["crop_bright" if (c + r) % 2 == 0 else "leaf_mid"], seed=101 + c * 7 + r * 19, with_mulch=False)
            # Suspended Overhead Full-Spectrum Aluminum LED Grow-Light Bar cleanly above each bench!
            mb_g.add_box(bx0 + 0.35, bx1 - 0.35, 0.5*(by0+by1) - 0.22, 0.5*(by0+by1) + 0.22, 2.58, 2.66, mats["alum_gh"])
            mb_g.add_box(bx0 + 0.42, bx1 - 0.42, 0.5*(by0+by1) - 0.16, 0.5*(by0+by1) + 0.16, 2.556, 2.578, mats["led_grow"])
            for cx in (bx0 + 0.65, bx1 - 0.65):
                mb_g.add_cyl_z(cx, 0.5*(by0+by1), 2.664, Z_GH_EAVE - 0.08, 0.010, mats["galv_steel"], segs=6)

    # =========================================================================
    # 6. 1F 4-WALL SUBWAY-TILED HOLLOW-SINK ADA RESTROOM (int_08) & NORTH LINK OPS OFFICE
    # =========================================================================
    add_ada_restroom(mb_w, mb_f, +7.20, +15.50, +14.06, +21.36, zf, zc, mats,
                     win_y0=+14.8, win_y1=+20.8, win_z0=2.65, win_z1=3.35)
    # Furnished North Link Operations Office (WSLR 128, X=-9.5..+15.0, Y=+34.5..+42.5) so plan_01 is 100% populated!
    for ox in (-5.5, +1.5, +9.0):
        mb_f.add_box(ox - 1.10, ox + 1.10, +37.50, +38.40, 0.72, 0.77, mats["oak"])
        mb_f.add_box(ox - 1.05, ox - 0.60, +37.55, +38.35, zf + GAP, 0.716, mats["walnut"])
        mb_f.add_box(ox + 0.60, ox + 1.05, +37.55, +38.35, zf + GAP, 0.716, mats["walnut"])
        add_swivel_chair(mb_f, ox, +38.85, zf + GAP, 180.0, mats["seat_charcoal"], mats["chrome"])

    # Invisible Native Cycles AREA Lights for Level 1 & South Glass Research Greenhouse!
    for nm, x, y, z, sx, sy, en, col in [
        ("WSLR_Lt_Lobby_N",  -4.0, +27.5, 4.05, 6.0, 5.0, 420.0, (1.0, 0.96, 0.90)),
        ("WSLR_Lt_Lobby_S",  -6.5, +18.2, 4.05, 6.0, 5.0, 420.0, (1.0, 0.96, 0.90)),
        ("WSLR_Lt_Aud_N",    +2.5, +9.5,  4.05, 8.0, 4.5, 520.0, (1.0, 0.95, 0.88)),
        ("WSLR_Lt_Aud_S",    +2.5, +1.0,  4.05, 8.0, 5.0, 480.0, (1.0, 0.95, 0.88)),
        ("WSLR_Lt_EM_W",     -3.0, -16.0, 4.05, 5.5, 8.0, 460.0, (0.96, 0.98, 1.00)),
        ("WSLR_Lt_EM_E",     +7.0, -16.0, 4.05, 5.5, 8.0, 460.0, (0.96, 0.98, 1.00)),
        ("WSLR_Lt_GH_W",     +2.8, -37.5, 3.00, 4.5, 7.5, 320.0, (1.0, 0.97, 0.98)),
        ("WSLR_Lt_GH_E",    +10.8, -37.5, 3.00, 4.5, 7.5, 320.0, (1.0, 0.97, 0.98)),
        ("WSLR_Lt_Bath_L1", +11.4, +17.7, 4.05, 3.6, 4.2, 340.0, (0.98, 0.98, 1.00)),
    ]:
        add_invisible_area_light(nm, coll, root_obj, x, y, z, sx, sy, en, col)

    return [mb.finish(coll, root_obj) for mb in (mb_w, mb_f, mb_g)]
