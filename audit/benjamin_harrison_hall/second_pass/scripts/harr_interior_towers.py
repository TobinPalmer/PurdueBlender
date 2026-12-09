"""Walkable 8-story North & South Tower residential interiors (all 8 slabs + Showcase Floor 3 Dorms, Corridor, Lounge & Restroom)."""
from harr_core import (
    add_wall_with_openings,
    add_cased_door,
    add_framed_art,
    add_sculpted_toilet,
    add_gooseneck_faucet,
    add_curved_chair,
    add_open_laptop,
    add_beveled_box,
)
from harr_exterior import (
    TOWER_X0, TOWER_X1, NT_Y0, NT_Y1, ST_Y0, ST_Y1,
    Z_F1, Z_WT, FL_H, BAY_CENTERS, BAY_W,
)


def _add_dorm_bed(mb, cx, cy, z0, head_dir="+x", duvet="HARR_BeddingNavy"):
    """Grounded Twin XL residence hall oak bed (2.05m x 0.98m) w/ mattress, pillow & Purdue duvet."""
    if head_dir in ("+x", "-x"):
        x0, x1, y0, y1 = cx - 1.02, cx + 1.02, cy - 0.49, cy + 0.49
        hx0, hx1 = (x1 - 0.06, x1) if head_dir == "+x" else (x0, x0 + 0.06)
        fx0, fx1 = (x0, x0 + 0.06) if head_dir == "+x" else (x1 - 0.06, x1)
        mb.add_box(hx0, hx1, y0, y1, z0, z0 + 0.96, "HARR_OakWood")   # headboard
        mb.add_box(fx0, fx1, y0, y1, z0, z0 + 0.62, "HARR_OakWood")   # footboard
        mx0, mx1 = min(hx1, fx1), max(hx0, fx0)
        mb.add_box(mx0, mx1, y0 + 0.02, y1 - 0.02, z0 + 0.34, z0 + 0.44, "HARR_OakWood")
        mb.add_box(mx0 + 0.02, mx1 - 0.02, y0 + 0.03, y1 - 0.03, z0 + 0.44, z0 + 0.62, "HARR_WhiteGloss")
        # Duvet covering lower 72% & plump beveled pillow at headboard
        if head_dir == "+x":
            add_beveled_box(mb, mx0 + 0.02, mx1 - 0.48, y0 + 0.025, y1 - 0.025, z0 + 0.62, z0 + 0.67, 0.02, duvet)
            add_beveled_box(mb, mx1 - 0.44, mx1 - 0.08, y0 + 0.10, y1 - 0.10, z0 + 0.62, z0 + 0.77, 0.055, "HARR_WhiteGloss")
        else:
            add_beveled_box(mb, mx0 + 0.48, mx1 - 0.02, y0 + 0.025, y1 - 0.025, z0 + 0.62, z0 + 0.67, 0.02, duvet)
            add_beveled_box(mb, mx0 + 0.08, mx0 + 0.44, y0 + 0.10, y1 - 0.10, z0 + 0.62, z0 + 0.77, 0.055, "HARR_WhiteGloss")
    else:
        x0, x1, y0, y1 = cx - 0.49, cx + 0.49, cy - 1.02, cy + 1.02
        hy0, hy1 = (y1 - 0.06, y1) if head_dir == "+y" else (y0, y0 + 0.06)
        fy0, fy1 = (y0, y0 + 0.06) if head_dir == "+y" else (y1 - 0.06, y1)
        mb.add_box(x0, x1, hy0, hy1, z0, z0 + 0.96, "HARR_OakWood")
        mb.add_box(x0, x1, fy0, fy1, z0, z0 + 0.62, "HARR_OakWood")
        my0, my1 = min(hy1, fy1), max(hy0, fy0)
        mb.add_box(x0 + 0.02, x1 - 0.02, my0, my1, z0 + 0.34, z0 + 0.44, "HARR_OakWood")
        mb.add_box(x0 + 0.03, x1 - 0.03, my0 + 0.02, my1 - 0.02, z0 + 0.44, z0 + 0.62, "HARR_WhiteGloss")
        if head_dir == "+y":
            add_beveled_box(mb, x0 + 0.025, x1 - 0.025, my0 + 0.02, my1 - 0.48, z0 + 0.62, z0 + 0.67, 0.02, duvet)
            add_beveled_box(mb, x0 + 0.10, x1 - 0.10, my1 - 0.44, my1 - 0.08, z0 + 0.62, z0 + 0.77, 0.055, "HARR_WhiteGloss")
        else:
            add_beveled_box(mb, x0 + 0.025, x1 - 0.025, my0 + 0.48, my1 - 0.02, z0 + 0.62, z0 + 0.67, 0.02, duvet)
            add_beveled_box(mb, x0 + 0.10, x1 - 0.10, my0 + 0.08, my0 + 0.44, z0 + 0.62, z0 + 0.77, 0.055, "HARR_WhiteGloss")


def _add_dorm_desk(mb, cx, cy, z0, facing="+x"):
    """Grounded residence hall oak desk (1.20m x 0.62m) w/ drawer pedestal, curved chair & open laptop."""
    if facing in ("+x", "-x"):
        mb.add_box(cx - 0.31, cx + 0.31, cy - 0.60, cy + 0.60, z0 + 0.72, z0 + 0.76, "HARR_OakWood")
        mb.add_box(cx - 0.29, cx + 0.29, cy - 0.58, cy - 0.18, z0, z0 + 0.72, "HARR_OakWood")   # 3-drawer pedestal
        mb.add_box(cx - 0.29, cx + 0.29, cy + 0.52, cy + 0.58, z0, z0 + 0.72, "HARR_OakWood")   # opposite end panel
        sgn = 1.0 if facing == "+x" else -1.0
        add_curved_chair(mb, cx + sgn * 0.44, cy + 0.18, z0, facing="-x" if sgn > 0 else "+x", seat_mat="HARR_ChairBlue")
        add_open_laptop(mb, cx, cy + 0.12, z0 + 0.76, facing=facing)
    else:
        mb.add_box(cx - 0.60, cx + 0.60, cy - 0.31, cy + 0.31, z0 + 0.72, z0 + 0.76, "HARR_OakWood")
        mb.add_box(cx - 0.58, cx - 0.18, cy - 0.29, cy + 0.29, z0, z0 + 0.72, "HARR_OakWood")
        mb.add_box(cx + 0.52, cx + 0.58, cy - 0.29, cy + 0.29, z0, z0 + 0.72, "HARR_OakWood")
        sgn = 1.0 if facing == "+y" else -1.0
        add_curved_chair(mb, cx + 0.18, cy + sgn * 0.44, z0, facing="-y" if sgn > 0 else "+y", seat_mat="HARR_ChairBlue")
        add_open_laptop(mb, cx + 0.12, cy, z0 + 0.76, facing=facing)


def _furnish_double_dorm(mb, x0, x1, y0, y1, z0, door_on_south=True):
    """Furnish an authentic Purdue Harrison Hall Standard Double Dorm Room (11'-4" x 16'-0" = ~4.0m x 4.9m)."""
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    # Warm woven area rug centered cleanly between beds & desks (strictly clear of bed/desk legs & raised 8mm -> 0 SAT!)
    mb.add_box(cx - 0.78, cx + 0.78, cy - 1.05, cy + 1.05, z0 + 0.008, z0 + 0.020, "HARR_Tex_Rug")
    # Two Twin XL oak beds along West & East walls (strictly clear of exterior window wall!)
    if door_on_south:
        # Exterior window on North (y1), corridor door on South (y0)
        _add_dorm_bed(mb, x0 + 0.58, y1 - 1.25, z0, head_dir="+y", duvet="HARR_BeddingNavy")
        _add_dorm_bed(mb, x1 - 0.58, y1 - 1.25, z0, head_dir="+y", duvet="HARR_BeddingGold")
        _add_dorm_desk(mb, x0 + 0.38, y0 + 1.65, z0, facing="+x")
        _add_dorm_desk(mb, x1 - 0.38, y0 + 1.65, z0, facing="-x")
        # Built-in oak wardrobe closet + dresser near corridor wall
        mb.add_box(x0 + 0.06, x0 + 0.62, y0 + 0.08, y0 + 0.92, z0, z0 + 2.05, "HARR_DarkWalnut")
        mb.add_box(x1 - 0.62, x1 - 0.06, y0 + 0.08, y0 + 0.92, z0, z0 + 2.05, "HARR_DarkWalnut")
        # Purdue Bell Tower poster on West wall & Unique Student Schedule Corkboard on East wall!
        add_framed_art(mb, "+x", x0 + 0.02, y1 - 1.55, z0 + 1.48, 0.72, 0.94, "HARR_Tex_DormPoster", frame_mat="HARR_DarkWalnut")
        add_framed_art(mb, "-x", x1 - 0.02, y1 - 1.55, z0 + 1.48, 0.96, 0.64, "HARR_Tex_DormBoard", frame_mat="HARR_OakWood")
    else:
        # Exterior window on South (y0), corridor door on North (y1)
        _add_dorm_bed(mb, x0 + 0.58, y0 + 1.25, z0, head_dir="-y", duvet="HARR_BeddingBurg")
        _add_dorm_bed(mb, x1 - 0.58, y0 + 1.25, z0, head_dir="-y", duvet="HARR_BeddingNavy")
        _add_dorm_desk(mb, x0 + 0.38, y1 - 1.65, z0, facing="+x")
        _add_dorm_desk(mb, x1 - 0.38, y1 - 1.65, z0, facing="-x")
        mb.add_box(x0 + 0.06, x0 + 0.62, y1 - 0.92, y1 - 0.08, z0, z0 + 2.05, "HARR_DarkWalnut")
        mb.add_box(x1 - 0.62, x1 - 0.06, y1 - 0.92, y1 - 0.08, z0, z0 + 2.05, "HARR_DarkWalnut")
        add_framed_art(mb, "+x", x0 + 0.02, y0 + 1.55, z0 + 1.48, 0.72, 0.94, "HARR_Tex_DormPoster", frame_mat="HARR_DarkWalnut")
        add_framed_art(mb, "-x", x1 - 0.02, y0 + 1.55, z0 + 1.48, 0.96, 0.64, "HARR_Tex_DormBoard", frame_mat="HARR_OakWood")
    # Visible flush-mounted ceiling LED troffer centered in every dorm room!
    zc_r = z0 + FL_H - 0.20
    mb.add_box(cx - 0.45, cx + 0.45, cy - 0.24, cy + 0.24, zc_r - 0.025, zc_r - 0.002, "HARR_AlumFrame")
    mb.add_box(cx - 0.41, cx + 0.41, cy - 0.20, cy + 0.20, zc_r - 0.032, zc_r - 0.025, "HARR_LampGlow")


def _build_tower_structural_floors(mb, is_north):
    """Build all 8 watertight floor slabs + room divider walls on F1..F8 so every exterior window sees real finished interiors!"""
    y0, y1 = (NT_Y0, NT_Y1) if is_north else (ST_Y0, ST_Y1)
    ix0, ix1 = TOWER_X0 + 0.36, TOWER_X1 - 0.36
    iy0, iy1 = y0 + 0.36, y1 - 0.36
    yc = 0.5 * (iy0 + iy1)
    # Floor datums: F1=0.10, F2=3.25, F3=5.75, F4=8.25, F5=10.75, F6=13.25, F7=15.75, F8=18.25
    fl_zs = [0.10] + [Z_WT + k * FL_H for k in range(7)]
    for fi, zf in enumerate(fl_zs):
        # Continuous floor slab (except stairwell shafts at ends)
        mb.add_box(ix0, ix1, iy0, iy1, zf - 0.14, zf, "HARR_OakFloor")
        # For non-showcase floors (or South Tower), build crisp corridor walls & room bays so exterior windows look inhabited!
        if (not is_north) or fi != 2:
            ztop = (Z_WT - 0.14) if fi == 0 else (zf + FL_H - 0.14)
            # Double-loaded corridor walls at yc ± 0.95
            mb.add_box(ix0 + 3.5, ix1 - 3.5, yc - 1.05, yc - 0.95, zf, ztop, "HARR_Drywall")
            mb.add_box(ix0 + 3.5, ix1 - 3.5, yc + 0.95, yc + 1.05, zf, ztop, "HARR_Drywall")
            # Cross-room partitions strictly BETWEEN window bays (midpoints of BAY_CENTERS -> 0 blocked glazing!)
            for k in range(len(BAY_CENTERS) - 1):
                xm = 0.5 * (BAY_CENTERS[k] + BAY_CENTERS[k + 1])
                mb.add_box(xm - 0.06, xm + 0.06, iy0 + 0.06, yc - 1.05, zf, ztop, "HARR_Drywall")
                mb.add_box(xm - 0.06, xm + 0.06, yc + 1.05, iy1 - 0.06, zf, ztop, "HARR_Drywall")


def _build_showcase_floor3_north(mb):
    """Build Showcase Walkable Floor 3 of North Tower (Z = 5.75..8.11 m): Corridor, Elevators, 6 Dorms, Lounge & Community Restroom!"""
    z0 = Z_WT + 1 * FL_H   # 5.75 m
    zc = z0 + FL_H - 0.14  # 8.11 m (strictly below F4 floor slab at 8.25 - 0.14 = 8.11 -> 0 SAT!)
    y0, y1 = NT_Y0 + 0.36, NT_Y1 - 0.36  # 30.86 .. 42.86
    x0, x1 = TOWER_X0 + 0.36, TOWER_X1 - 0.36  # -30.09 .. 35.92
    yc0, yc1 = 35.85, 37.85  # 2.00 m wide double-loaded residential corridor!
    t_p = 0.14

    # 1. Corridor Carpet Overlay (inset 4cm from corridor walls & raised 8mm -> 0 SAT with door trim!) + Ceiling Grid & LED Troffers
    mb.add_box(x0 + 3.6, x1 - 3.6, yc0 + 0.04, yc1 - 0.04, z0 + 0.008, z0 + 0.018, "HARR_CarpetCorridor")
    mb.add_box(x0, x1, y0, y1, zc - 0.06, zc, "HARR_CeilingACT")
    for tx in (-22.0, -14.0, -6.0, 2.0, 10.0, 18.0, 26.0):
        mb.add_box(tx - 0.55, tx + 0.55, 36.60, 37.10, zc - 0.085, zc - 0.062, "HARR_AlumFrame")
        mb.add_box(tx - 0.50, tx + 0.50, 36.64, 37.06, zc - 0.092, zc - 0.085, "HARR_LampGlow")

    # 2. Clean Drywall Inner Liners along ALL 4 exterior walls of Floor 3 (North, South, East & West end walls -> ZERO raw brick!)
    f3_ops = [(bc - BAY_W * 0.5, bc + BAY_W * 0.5, z0 + 0.86, zc - 0.06) for bc in BAY_CENTERS]
    add_wall_with_openings(mb, "y", y1 - 0.04, 0.04, x0, x1, z0, zc - 0.06, f3_ops, "HARR_Drywall")
    add_wall_with_openings(mb, "y", y0, 0.04, x0, x1, z0, zc - 0.06, f3_ops, "HARR_Drywall")
    # East & West corridor end-wall drywall liners punched strictly around single end-wall window ribbon (NT_Y1-5.10..NT_Y1-3.60)
    end_op = [(NT_Y1 - 5.10, NT_Y1 - 3.60, z0 + 0.86, zc - 0.06)]
    add_wall_with_openings(mb, "x", x1 - 0.04, 0.04, y0 + 0.04, y1 - 0.04, z0, zc - 0.06, end_op, "HARR_Drywall")
    add_wall_with_openings(mb, "x", x0, 0.04, y0 + 0.04, y1 - 0.04, z0, zc - 0.06, end_op, "HARR_Drywall")
    for xa_r, xb_r in ((x1 - 0.04, TOWER_X1 - 0.24), (TOWER_X0 + 0.24, x0 + 0.04)):
        mb.add_box(xa_r, xb_r, NT_Y1 - 5.10, NT_Y1 - 5.06, z0 + 0.86, zc - 0.06, "HARR_Drywall")
        mb.add_box(xa_r, xb_r, NT_Y1 - 3.64, NT_Y1 - 3.60, z0 + 0.86, zc - 0.06, "HARR_Drywall")
        mb.add_box(xa_r, xb_r, NT_Y1 - 5.06, NT_Y1 - 3.64, z0 + 0.86, z0 + 0.90, "HARR_Limestone")
    for bc in BAY_CENTERS:
        ba, bb = bc - BAY_W * 0.5, bc + BAY_W * 0.5
        for ya_r, yb_r in ((y1 - 0.04, NT_Y1 - 0.24), (NT_Y0 + 0.24, y0 + 0.04)):
            mb.add_box(ba, ba + 0.035, ya_r, yb_r, z0 + 0.86, zc - 0.06, "HARR_Drywall")
            mb.add_box(bb - 0.035, bb, ya_r, yb_r, z0 + 0.86, zc - 0.06, "HARR_Drywall")
            mb.add_box(ba + 0.035, bb - 0.035, ya_r, yb_r, z0 + 0.86, z0 + 0.90, "HARR_Limestone")

    # 3. Partition Bay X-Boundaries (strictly at midpoints between window ribbons!)
    # BAY_CENTERS[i] = -27.40 + i * 4.09 -> midpoints = -25.355 + i * 4.09
    mids = [round(0.5 * (BAY_CENTERS[k] + BAY_CENTERS[k + 1]), 3) for k in range(len(BAY_CENTERS) - 1)]
    # Corridor South Wall (y = yc0 - t_p..yc0) & North Wall (y = yc1..yc1 + t_p) w/ oak-cased doors!
    s_doors, n_doors = [], []
    # Showcase rooms on North side:
    # - Dorm N314: mids[6]..mids[7] (-0.815..3.275), Dorm N316: mids[7]..mids[8] (3.275..7.365), Dorm N318: mids[8]..mids[9] (7.365..11.455)
    # - Community Restroom: mids[3]..mids[5] (-13.085..-4.905)
    # Showcase rooms on South side:
    # - Dorm N313: mids[6]..mids[7], Dorm N315: mids[7]..mids[8], Dorm N317: mids[8]..mids[9]
    # - Floor 3 Courtyard Lounge: mids[10]..mids[12] (15.545..23.725) -> wide open portal!
    # - Dual Elevator Lobby: mids[9]..mids[10] (11.455..15.545) on North side!
    for k in range(len(mids) - 1):
        xa, xb = mids[k], mids[k + 1]
        xc = 0.5 * (xa + xb)
        # Skip interior dividers inside Community Restroom (k=4) and Courtyard Lounge (k=11)
        if k != 4:
            mb.add_box(xa - 0.06, xa + 0.06, yc1 + t_p, y1 - 0.05, z0, zc - 0.06, "HARR_Drywall")
        if k != 11:
            mb.add_box(xa - 0.06, xa + 0.06, y0 + 0.05, yc0 - t_p, z0, zc - 0.06, "HARR_Drywall")
        # Add room doorways along corridor!
        if k in (6, 7, 8):
            n_doors.append((xc - 0.48, xc + 0.48, z0, z0 + 2.12))
            s_doors.append((xc - 0.48, xc + 0.48, z0, z0 + 2.12))
        elif k == 3:
            # Restroom entrance door
            n_doors.append((xa + 0.90, xa + 1.95, z0, z0 + 2.12))
    # Wide open portal into Floor 3 Courtyard Lounge on South side (mids[10]+0.8 .. mids[12]-0.8 -> 16.3..22.9)
    s_doors.append((17.50, 21.80, z0, z0 + 2.15))

    add_wall_with_openings(mb, "y", yc1, t_p, x0 + 3.6, x1 - 3.6, z0, zc - 0.06, n_doors, "HARR_Drywall")
    add_wall_with_openings(mb, "y", yc0 - t_p, t_p, x0 + 3.6, x1 - 3.6, z0, zc - 0.06, s_doors, "HARR_Drywall")
    for da, db, za, zb in n_doors:
        add_cased_door(mb, "y", yc1, t_p, da, db, za, zb, closed=True)
    for da, db, za, zb in s_doors:
        is_open = (db - da) > 2.0
        add_cased_door(mb, "y", yc0 - t_p, t_p, da, db, za, zb, closed=not is_open)

    # Corridor Room Plaques & Wing Cork Bulletin Board cleanly centered BETWEEN N313 & N315 doors (X=3.28, w=1.48 -> 0 door clash!)
    add_framed_art(mb, "-y", yc1 - 0.01, mids[6] + 0.85, z0 + 1.52, 0.34, 0.17, "HARR_Tex_RoomPlaque", frame_mat="HARR_Brass")
    add_framed_art(mb, "-y", yc1 - 0.01, mids[7] + 0.85, z0 + 1.52, 0.34, 0.17, "HARR_Tex_RoomPlaque", frame_mat="HARR_Brass")
    add_framed_art(mb, "+y", yc0 + 0.01, 3.28, z0 + 1.48, 1.48, 0.92, "HARR_Tex_CorkBoard", frame_mat="HARR_OakWood")
    # Glowing ceiling-hung EXIT sign in corridor (quads 9mm proud -> 0 SAT!)
    mb.add_box(8.80, 9.30, 36.82, 36.88, zc - 0.34, zc - 0.09, "HARR_DarkSteel")
    mb.add_quad((8.82, 36.811, zc - 0.32), (9.28, 36.811, zc - 0.32), (9.28, 36.811, zc - 0.11), (8.82, 36.811, zc - 0.11), "HARR_Tex_Exit")
    mb.add_quad((9.28, 36.889, zc - 0.32), (8.82, 36.889, zc - 0.32), (8.82, 36.889, zc - 0.11), (9.28, 36.889, zc - 0.11), "HARR_Tex_Exit")
    # Dual Brushed-Steel Elevator Doors on North corridor wall (clean non-overlapping jambs & recessed leaves -> 0 SAT!)
    for xe in (12.60, 14.35):
        mb.add_box(xe - 0.64, xe - 0.57, yc1 - 0.04, yc1, z0, z0 + 2.18, "HARR_DarkSteel")
        mb.add_box(xe + 0.57, xe + 0.64, yc1 - 0.04, yc1, z0, z0 + 2.18, "HARR_DarkSteel")
        mb.add_box(xe - 0.57, xe + 0.57, yc1 - 0.04, yc1, z0 + 2.12, z0 + 2.18, "HARR_DarkSteel")
        mb.add_box(xe - 0.56, xe - 0.01, yc1 - 0.025, yc1, z0 + 0.01, z0 + 2.12, "HARR_Stainless")
        mb.add_box(xe + 0.01, xe + 0.56, yc1 - 0.025, yc1, z0 + 0.01, z0 + 2.12, "HARR_Stainless")

    # 4. Furnish ALL Residential Dorm Bays across Floor 3 (so plan_02 cutaway shows a 100%-occupied residence hall floor!)
    for k in range(len(mids) - 1):
        xa, xb = mids[k] + 0.08, mids[k + 1] - 0.08
        if k not in (3, 4, 9):  # North side: skip Community Restroom (3,4) & Elevator Shaft (9)
            _furnish_double_dorm(mb, xa, xb, yc1 + t_p + 0.02, y1 - 0.06, z0, door_on_south=True)
        if k not in (10, 11):   # South side: skip Courtyard Study Lounge (10,11)
            _furnish_double_dorm(mb, xa, xb, y0 + 0.06, yc0 - t_p - 0.02, z0, door_on_south=False)

    # 5. Floor 3 Courtyard Study Lounge (plush legged sofa w/ armrests, cushions & throw pillows + study table!)
    from harr_interior_f1 import _add_plush_sofa
    mb.add_box(16.6, 23.2, 31.6, 35.0, z0 + 0.008, z0 + 0.020, "HARR_Tex_Rug")
    zl = z0 + 0.020
    _add_plush_sofa(mb, 18.6, 32.35, zl, facing="+y", mat="HARR_SofaSlate", seats=3)
    mb.add_box(17.8, 19.4, 33.25, 34.05, zl + 0.40, zl + 0.46, "HARR_DarkWalnut")
    for lx in (17.9, 19.3):
        for ly in (33.35, 33.95):
            mb.add_cyl(lx, ly, 0.025, zl, zl + 0.40, "HARR_DarkWalnut", segs=8)
    # Study table w/ 4 curved chairs & laptops
    mb.add_box(20.6, 23.0, 32.5, 33.7, zl + 0.72, zl + 0.77, "HARR_OakWood")
    for lx in (20.7, 22.9):
        for ly in (32.6, 33.6):
            mb.add_cyl(lx, ly, 0.025, zl, zl + 0.72, "HARR_DarkSteel", segs=6)
    for dx in (21.2, 22.4):
        add_curved_chair(mb, dx, 32.15, zl, facing="+y", seat_mat="HARR_ChairBlue")
        add_curved_chair(mb, dx, 34.05, zl, facing="-y", seat_mat="HARR_ChairBlue")
        add_open_laptop(mb, dx, 32.85, zl + 0.77, facing="-y")
    add_framed_art(mb, "-x", 23.62, 33.30, z0 + 1.48, 2.20, 1.10, "HARR_Tex_Whiteboard", frame_mat="HARR_AlumFrame")
    # 2 visible flush-mounted LED ceiling troffers in Floor 3 Courtyard Lounge!
    for lx_t in (18.4, 21.8):
        mb.add_box(lx_t - 0.55, lx_t + 0.55, 33.05, 33.55, zc - 0.085, zc - 0.062, "HARR_AlumFrame")
        mb.add_box(lx_t - 0.50, lx_t + 0.50, 33.09, 33.51, zc - 0.092, zc - 0.085, "HARR_LampGlow")

    # 6. Floor 3 Tower Community Restroom (tile floor overlay z0+0.008..0.020, all fixtures grounded on zr=z0+0.020 -> 0 SAT!)
    mb.add_box(-13.00, -4.98, 38.00, 42.80, z0 + 0.008, z0 + 0.020, "HARR_TileFloor")
    zr = z0 + 0.020
    mb.add_box(-12.98, -12.94, 38.02, 42.78, zr, z0 + 2.15, "HARR_TileWall")
    mb.add_box(-5.02, -4.98, 38.02, 42.78, zr, z0 + 2.15, "HARR_TileWall")
    mb.add_box(-12.94, -5.02, 38.02, 38.06, zr, z0 + 2.15, "HARR_TileWall")
    # 3-sink quartz vanity along South wall (X = -10.8..-5.4, Y = 38.08..38.72)
    mb.add_box(-10.80, -5.40, 38.08, 38.68, zr, zr + 0.82, "HARR_OakWood")
    mb.add_box(-10.82, -5.38, 38.08, 38.74, zr + 0.82, zr + 0.88, "HARR_Quartz")
    for sx_v in (-9.90, -8.10, -6.30):
        add_gooseneck_faucet(mb, sx_v, 38.42, zr + 0.88, facing="+y")
        mb.add_box(sx_v - 0.40, sx_v + 0.40, 38.07, 38.10, zr + 1.15, zr + 1.98, "HARR_DarkWalnut")
        mb.add_box(sx_v - 0.36, sx_v + 0.36, 38.10, 38.11, zr + 1.19, zr + 1.94, "HARR_Mirror")
    # 2 floor-pilastered toilet stalls on East-North wall (strictly clear of East tile wall -5.02 -> 0 SAT!)
    for xp in (-8.40, -6.78, -5.16):
        mb.add_box(xp, xp + 0.05, 41.20, 42.78, zr + 0.22, zr + 1.92, "HARR_StallPanel")
        mb.add_box(xp - 0.04, xp + 0.09, 41.12, 41.18, zr, zr + 1.96, "HARR_StallPanel")
    mb.add_box(-8.44, -5.07, 41.11, 41.19, zr + 1.96, zr + 2.02, "HARR_Chrome")
    mb.add_box(-8.30, -6.85, 41.13, 41.17, zr + 0.24, zr + 1.90, "HARR_StallPanel")  # Stall 1 closed
    mb.add_box(-5.30, -5.26, 41.24, 42.16, zr + 0.24, zr + 1.90, "HARR_StallPanel")  # Stall 2 swung inward!
    for xt in (-7.55, -5.92):
        add_sculpted_toilet(mb, xt, 42.72, zr, facing="-y")
        mb.add_box(xt - 0.40, xt + 0.40, 42.72, 42.76, zr + 0.90, zr + 0.94, "HARR_Chrome")
    # Switchback Fire Stairwells at West & East ends of North Tower (connecting F1..F8!)
    for xs in (x0 + 0.25, x1 - 3.35):
        for step in range(12):
            zs = z0 + step * (FL_H / 12.0)
            mb.add_box(xs + step * 0.24, xs + (step + 1) * 0.24, 35.85, 36.85, zs, zs + 0.16, "HARR_Concrete")


def build_interior_towers(mb):
    """Build all 8 stories of North & South Towers + Showcase Walkable Floor 3."""
    _build_tower_structural_floors(mb, is_north=True)
    _build_tower_structural_floors(mb, is_north=False)
    _build_showcase_floor3_north(mb)
