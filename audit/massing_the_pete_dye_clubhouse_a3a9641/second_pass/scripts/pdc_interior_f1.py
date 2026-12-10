"""Complete Floor 1 interior for The Pete Dye Clubhouse: Two-Story Wine Tower & Pete/Alice Dye Portrait Vestibule, Open-Rise Oak/Cable Grand Stair, Golf Pro Shop, 19th Hole Grill & Lounge, Golfer Locker Room & 2-Stall Tiled ADA Restroom."""
from pdc_config import HALF_U, HALF_V, Z_F1, Z_F2, WALL_T, add_invisible_area_light_uvz
from pdc_furniture import (
    add_curved_barstool, add_velvet_dining_chair, add_wall_sconce,
    add_toilet_and_grab_bars, add_double_vanity, add_sculpted_bottle, add_plush_club_sofa,
)


def _add_part_u(b, u0, u1, vc, z0, z1, mat="Drywall", base_mat="WalnutDark", t=0.16):
    b.box_uvz(u0, u1, vc - t * 0.5, vc + t * 0.5, z0 + 0.012, z0 + 0.13, base_mat)
    b.box_uvz(u0, u1, vc - t * 0.5, vc + t * 0.5, z0 + 0.138, z1 - 0.010, mat)


def _add_part_v(b, uc, v0, v1, z0, z1, mat="Drywall", base_mat="WalnutDark", t=0.16):
    b.box_uvz(uc - t * 0.5, uc + t * 0.5, v0, v1, z0 + 0.012, z0 + 0.13, base_mat)
    b.box_uvz(uc - t * 0.5, uc + t * 0.5, v0, v1, z0 + 0.138, z1 - 0.010, mat)


def _add_door_wall_v(b, uc, v0, v1, z0, z1, door_vc, door_w=1.40, door_h=2.45, mat="Drywall"):
    da, db = door_vc - door_w * 0.5, door_vc + door_w * 0.5
    if da - v0 > 0.08:
        _add_part_v(b, uc, v0, da - 0.010, z0, z0 + door_h + 0.002, mat=mat)
        b.box_uvz(uc - 0.092, uc - 0.086, v0 + 0.02, da - 0.014, z0 + door_h - 0.022, z0 + door_h + 0.028, mat)
        b.box_uvz(uc + 0.086, uc + 0.092, v0 + 0.02, da - 0.014, z0 + door_h - 0.022, z0 + door_h + 0.028, mat)
    if v1 - db > 0.08:
        _add_part_v(b, uc, db + 0.010, v1, z0, z0 + door_h + 0.002, mat=mat)
        b.box_uvz(uc - 0.092, uc - 0.086, db + 0.014, v1 - 0.02, z0 + door_h - 0.022, z0 + door_h + 0.028, mat)
        b.box_uvz(uc + 0.086, uc + 0.092, db + 0.014, v1 - 0.02, z0 + door_h - 0.022, z0 + door_h + 0.028, mat)
    # Continuous full-span upper header band above door height (ZERO vertical seams & ZERO horizontal light leaks!)
    b.box_uvz(uc - 0.08, uc + 0.08, v0, v1, z0 + door_h + 0.008, z1 - 0.010, mat)
    b.box_uvz(uc - 0.085, uc + 0.085, da, da + 0.05, z0 + 0.012, z0 + door_h - 0.010, "BronzeFrame")
    b.box_uvz(uc - 0.085, uc + 0.085, db - 0.05, db, z0 + 0.012, z0 + door_h - 0.010, "BronzeFrame")
    b.box_uvz(uc - 0.085, uc + 0.085, da + 0.06, db - 0.06, z0 + door_h - 0.05, z0 + door_h - 0.010, "BronzeFrame")


def build_interior_f1(b_arch, b_furn, coll):
    """Build complete Ground Floor (F1) interior + Two-Story Wine Wall & Grand Staircase rising to F2!"""
    z0 = Z_F1
    zc = Z_F2 - 0.28   # 4.07 m F1 ceiling height

    # 1. Watertight Ground Floor Slab covering main rectangle + both projecting stone cross-gables!
    iu, iv = HALF_U - WALL_T - 0.02, HALF_V - WALL_T - 0.02
    b_arch.box_uvz(-iu, iu, -iv, iv, -0.22, 0.0, "WalnutFloor", mat_top="WalnutFloor", mat_bot="ConcreteWalk")
    b_arch.box_uvz(-4.82, 4.82, iv + 0.01, HALF_V + 2.04, -0.22, 0.0, "WalnutFloor")
    b_arch.box_uvz(-4.82, 4.82, -HALF_V - 1.42, -iv - 0.01, -0.22, 0.0, "WalnutFloor")

    # =========================================================================
    # A. MAIN ENTRY VESTIBULE, TWO-STORY WINE TOWER & GRAND OAK/CABLE STAIRCASE (`ces_web_06.jpg`!)
    # Located in Central Entry Bay: u in [-5.4..+5.4], v in [-1.5..+10.7]
    # =========================================================================
    # ICONIC TWO-STORY DARK-WALNUT & BACKLIT WINE TOWER (`u in [-4.55..-1.85], v in [+2.40..+3.55]`, rising Z=0.01..8.05 m!)
    b_arch.box_uvz(-4.55, -1.85, 2.40, 3.55, 0.012, 8.05, "WalnutDark")
    b_arch.box_uvz(-4.68, -1.72, 2.28, 3.67, 8.06, 8.32, "WalnutDark")  # Crown molding capital
    # Lower F1 backlit wine rack display (`Z = 0.28..2.32`) facing +v (Entry/Stair!)
    b_arch.sign_uvz((-1.98, 3.568, 0.28), (-4.42, 3.568, 0.28),
                    (-4.42, 3.568, 2.32), (-1.98, 3.568, 2.32), "TexWineCellar")
    # Center Recessed Oak Frame w/ ICONIC PETE & ALICE DYE PORTRAIT (`Z = 2.55..4.15`, matching ces_web_06.jpg!)
    b_arch.box_uvz(-4.15, -2.25, 3.56, 3.64, 2.50, 4.20, "OakLight")
    b_arch.sign_uvz((-2.35, 3.652, 2.60), (-4.05, 3.652, 2.60),
                    (-4.05, 3.652, 4.10), (-2.35, 3.652, 4.10), "TexPeteAlice")
    # Upper F2 towering backlit glass wine showcase (`Z = 4.45..7.80`, visible from BOTH F1 stair & F2 Boilerhouse Prime!)
    b_arch.sign_uvz((-1.98, 3.568, 4.45), (-4.42, 3.568, 4.45),
                    (-4.42, 3.568, 7.80), (-1.98, 3.568, 7.80), "TexWineCellar")
    # Also backlit wine rack facing -v into F2 Boilerhouse Prime Bar (`ces_web_04.jpg`!)
    b_arch.sign_uvz((-4.42, 2.382, 4.55), (-1.98, 2.382, 4.55),
                    (-1.98, 2.382, 7.85), (-4.42, 2.382, 7.85), "TexWineCellar")

    # GRAND OPEN-RISE OAK-TREAD & DARK-BRONZE FLOATING STAIRCASE ascending West-to-East right beside the Wine Tower (`ces_web_06.jpg`!)
    n_steps = 20
    run_total = 6.00
    step_du = run_total / n_steps
    step_dz = Z_F2 / n_steps
    # Twin sleek dark-bronze sloped structural steel stringers supporting floating warm-oak treads!
    for sv_str in (5.06, 6.64):
        b_arch.cyl_axis_uvz((-4.52, sv_str, 0.10), (1.32, sv_str, Z_F2 - 0.14), 0.085, "BronzeFrame", segs=8)
    for i in range(n_steps):
        su0 = -4.60 + i * step_du
        sz_top = (i + 1) * step_dz
        b_arch.box_uvz(su0 - 0.02, su0 + step_du - 0.006, 4.88, 6.82, sz_top - 0.068, sz_top, "OakLight")
    # Matte-bronze sloped stair handrails + stainless horizontal tension cables on BOTH sides (`ces_web_06.jpg`!)
    for sv_rail in (4.80, 6.90):
        b_arch.cyl_axis_uvz((-4.60, sv_rail, 1.02), (1.40, sv_rail, Z_F2 + 1.02), 0.028, "BronzeFrame", segs=8)
        for pk in (0, 5, 10, 15, 20):
            pu = -4.60 + pk * step_du
            pz = pk * step_dz
            b_arch.box_uvz(pu - 0.024, pu + 0.024, sv_rail - 0.024, sv_rail + 0.024, pz + 0.01, pz + 1.00, "BronzeFrame")
        for ck in range(6):
            off_z = 0.22 + ck * 0.13
            b_arch.cyl_axis_uvz((-4.60, sv_rail, off_z), (1.40, sv_rail, Z_F2 + off_z), 0.005, "Chrome", segs=6)
    # Welcoming Lobby Credenza, East-Wall Course Map & Brushed-Gold Wall Sconces inside Entry Vestibule
    b_furn.box_uvz(2.40, 4.60, 7.60, 8.20, 0.012, 0.88, "WalnutDark", mat_top="BlackMarble")
    b_arch.sign_uvz((5.32, 6.60, 1.45), (5.32, 4.20, 1.45), (5.32, 4.20, 2.75), (5.32, 6.60, 2.75), "TexCourseMap")
    b_arch.sign_uvz((2.40, 8.30, 3.05), (1.20, 8.30, 3.05), (1.20, 8.30, 3.55), (2.40, 8.30, 3.55), "TexExitSign")
    # Sleek Dark-Walnut Stairwell Backdrop Wall on West side (`u = -5.45`) w/ twin brass wall sconces!
    _add_door_wall_v(b_arch, -5.45, -1.6, 8.30, z0, zc, door_vc=0.8, door_w=1.80, door_h=2.55, mat="WalnutDark")
    add_wall_sconce(b_furn, -5.34, 3.4, 2.15, face_dir="u_pos")
    add_wall_sconce(b_furn, -5.34, 7.2, 2.15, face_dir="u_pos")
    # Plush Central F1 Clubhouse Welcome Lounge (`u in [-3.6..+3.6], v in [-6.8..-1.6]` — lushly populates 13_cutaway & SW views!)
    b_arch.box_uvz(-3.4, 3.4, -6.4, -2.0, 0.008, 0.018, "TexPlaidCarpet")
    add_plush_club_sofa(b_furn, 0.0, -2.65, 0.018, yaw_deg=-90.0, length=2.35, mat="NavyVelvet")
    add_plush_club_sofa(b_furn, 0.0, -5.75, 0.018, yaw_deg=90.0, length=2.35, mat="NavyVelvet")
    add_velvet_dining_chair(b_furn, -2.35, -4.20, 0.018, yaw_deg=0.0, mat="CharcoalVelvet")
    add_velvet_dining_chair(b_furn, 2.35, -4.20, 0.018, yaw_deg=180.0, mat="CharcoalVelvet")
    b_furn.box_uvz(-0.82, 0.82, -4.62, -3.78, 0.42, 0.48, "WalnutDark", mat_top="BlackMarble")
    for cx in (-0.68, 0.68):
        for cy in (-4.48, -3.92):
            b_furn.cyl_uvz(cx, cy, 0.024, 0.41, 0.025, "BrassGold", segs=8)
    b_furn.box_uvz(-0.32, 0.14, -4.35, -4.02, 0.488, 0.54, "PurdueGold")
    b_furn.cyl_uvz(0.42, -4.18, 0.488, 0.62, 0.045, "LightAmber", segs=10)

    # =========================================================================
    # B. PURDUE GOLF PRO SHOP (1F SE Half: u in [+5.4..+19.7], v in [-8.3..+8.3])
    # =========================================================================
    # Bright warm oak plank flooring inside Pro Shop (`Z = 0.008..0.018`)
    b_arch.box_uvz(5.55, 19.80, -8.30, 8.30, 0.008, 0.018, "OakLight")
    _add_door_wall_v(b_arch, 5.45, -8.30, 8.30, z0, zc, door_vc=1.5, door_w=2.40, door_h=2.75, mat="Drywall")
    # Curved/L-Shaped Walnut & Black-Marble Pro Shop Check-In Counter w/ POS Terminal & Brass Desk Lamp
    b_furn.box_uvz(14.8, 18.6, 3.2, 4.0, 0.026, 1.02, "WalnutDark", mat_top="BlackMarble")
    b_furn.box_uvz(14.8, 15.6, 1.2, 3.18, 0.026, 1.02, "WalnutDark", mat_top="BlackMarble")
    b_furn.box_uvz(16.2, 16.8, 3.48, 3.56, 1.12, 1.48, "SteelDark")
    b_furn.cyl_uvz(16.5, 3.52, 1.028, 1.11, 0.032, "SteelDark", segs=8)
    b_furn.cyl_uvz(17.7, 3.60, 1.028, 1.38, 0.018, "BrassGold", segs=8)
    b_furn.cyl_uvz(17.7, 3.60, 1.388, 1.50, 0.14, "LightWarm", segs=12, r_top=0.06)
    # Back Feature Wall behind Pro Shop counter w/ 'PETE DYE CLUBHOUSE • GOLF PRO SHOP' Sign & Seamless East Walnut Liner!
    _add_part_u(b_arch, 13.8, 19.7, 6.20, z0 + 0.018, zc, mat="WalnutDark")
    b_arch.sign_uvz((14.6, 6.10, 2.25), (18.8, 6.10, 2.25), (18.8, 6.10, 3.45), (14.6, 6.10, 3.45), "TexProShopSign")
    # Seamless continuous walnut liner along East Pro Shop wall (seals exterior stone/limestone joint cleanly!)
    b_arch.box_uvz(19.73, 19.78, -8.25, 6.10, 0.148, zc - 0.01, "WalnutDark")
    b_arch.box_uvz(19.72, 19.79, -8.25, 6.10, 0.022, 0.140, "WalnutDark")
    b_arch.sign_uvz((19.715, -2.5, 1.45), (19.715, 0.8, 1.45), (19.715, 0.8, 3.30), (19.715, -2.5, 3.30), "TexCourseMap", flip_u=True)
    # Pro Shop Display Tables w/ Recessed Dark-Steel Plinth Toe-Kicks, Folded Polos & Golf Caps!
    for tu, tv in ((8.8, -2.4), (12.2, -2.4), (8.8, 2.2), (12.2, 2.2)):
        b_furn.box_uvz(tu - 0.78, tu + 0.78, tv - 0.45, tv + 0.45, 0.026, 0.115, "SteelDark")
        b_furn.box_uvz(tu - 0.85, tu + 0.85, tv - 0.52, tv + 0.52, 0.123, 0.78, "WalnutDark", mat_top="QuartzWhite")
        for dx, col in ((-0.54, "PurdueGold"), (-0.18, "NavyVelvet"), (0.18, "TableLinen"), (0.54, "TealVelvet")):
            for layer in range(3):
                zl = 0.788 + layer * 0.036
                b_furn.box_uvz(tu + dx - 0.14, tu + dx + 0.14, tv - 0.22, tv + 0.10, zl, zl + 0.028, col)
            b_furn.sphere_uvz(tu + dx, tv + 0.28, 0.84, 0.095, 0.11, 0.065, col, subdivs=2, smooth=True)
    # Articulated Tapered Golf Stand Bags & Angled Drivers/Irons on Display Island (`u in [+14.8..+18.4], v in [-5.8..-3.4]`)
    b_furn.box_uvz(15.0, 18.4, -5.6, -3.8, 0.026, 0.18, "WalnutDark", mat_top="OakLight")
    for idx, bu in enumerate((15.5, 16.3, 17.1, 17.9)):
        bmat = "PurdueGold" if idx % 2 == 0 else "NavyVelvet"
        b_furn.cyl_uvz(bu, -4.7, 0.19, 1.05, 0.135, bmat, segs=14, r_top=0.11, smooth=True)
        b_furn.box_uvz(bu - 0.06, bu + 0.06, -4.55, -4.46, 0.34, 0.82, "SteelDark")
        b_furn.cyl_uvz(bu, -4.7, 1.062, 1.11, 0.115, "SteelDark", segs=12)
        for k_c, cu_off in enumerate((-0.05, 0.0, 0.05)):
            ch = 1.38 + (k_c == 1) * 0.12
            b_furn.cyl_uvz(bu + cu_off, -4.7 + cu_off * 0.5, 1.12, ch, 0.008, "Chrome", segs=6)
            b_furn.sphere_uvz(bu + cu_off, -4.7 + cu_off * 0.5, ch + 0.035, 0.042, 0.028, 0.032, "SteelDark" if k_c == 1 else "Chrome", subdivs=1, smooth=True)
    # Recessed LED Ceiling Lights across Pro Shop
    for lu in (8.5, 12.5, 16.5):
        for lv in (-4.0, 0.5, 4.5):
            b_arch.cyl_uvz(lu, lv, zc - 0.032, zc - 0.010, 0.14, "BronzeFrame", segs=14)
            b_arch.cyl_uvz(lu, lv, zc - 0.042, zc - 0.036, 0.11, "LightWarm", segs=12)

    # =========================================================================
    # C. 19TH HOLE CLUBHOUSE GRILL & LOUNGE (1F SW Wing: u in [-19.7..-5.6], v in [-8.3..-1.2])
    # =========================================================================
    _add_part_u(b_arch, -19.7, -5.6, -1.20, z0, zc, mat="WalnutDark")
    # Casual Clubhouse Bar w/ Draft Beer Tower, Back-Bar Sculpted Bottles & Leaderboard TV
    b_furn.box_uvz(-17.4, -12.0, -3.45, -2.75, 0.012, 1.06, "Fieldstone", mat_top="BlackMarble")
    b_furn.box_uvz(-17.4, -12.0, -1.85, -1.32, 0.012, 0.92, "WalnutDark", mat_top="BlackMarble")
    # Chrome 4-tap draft beer tower on front bar + 12 sculpted glass bottles on back-bar!
    b_furn.cyl_uvz(-14.7, -3.02, 1.068, 1.44, 0.048, "Chrome", segs=12)
    b_furn.box_uvz(-14.95, -14.45, -3.08, -2.96, 1.448, 1.52, "Chrome")
    for tu_t in (-14.88, -14.76, -14.64, -14.52):
        b_furn.cyl_uvz(tu_t, -3.12, 1.46, 1.62, 0.012, "BrassGold", segs=6)
    for k in range(12):
        add_sculpted_bottle(b_furn, -17.1 + k * 0.44, -1.58, 0.928, ("BottleAmber", "BottleRuby", "BottleGreen", "BottleClear")[k % 4], h=0.32)
    b_arch.sign_uvz((-16.2, -1.30, 1.45), (-13.2, -1.30, 1.45), (-13.2, -1.30, 3.15), (-16.2, -1.30, 3.15), "TexTV")
    # Continuous dark walnut baseboard sealing SW window wall perimeter + UNIQUE Purdue Golf Heritage Poster on West wall!
    b_arch.box_uvz(-19.66, -5.60, -8.32, -8.24, 0.008, 0.14, "WalnutDark")
    b_arch.box_uvz(-19.76, -19.68, -8.20, -1.32, 0.008, 0.14, "WalnutDark")
    b_arch.sign_uvz((-19.64, -6.2, 1.45), (-19.64, -3.2, 1.45), (-19.64, -3.2, 3.05), (-19.64, -6.2, 3.05), "TexArtBoilerGolf")
    for bu in (-16.8, -15.8, -14.8, -13.8, -12.8):
        add_curved_barstool(b_furn, bu, -3.95, z0, yaw_deg=90.0, mat="NavyVelvet")
    # 3 Casual High-Top Pub Tables w/ Velvet Chairs & Glassware overlooking 18th Green Patio
    for tu in (-16.5, -12.5, -8.5):
        b_furn.cyl_uvz(tu, -6.2, 0.012, 0.74, 0.055, "SteelDark", segs=10)
        b_furn.cyl_uvz(tu, -6.2, 0.748, 0.79, 0.56, "OakLight", segs=18)
        b_furn.cyl_uvz(tu, -6.2, 0.798, 0.87, 0.032, "LightAmber", segs=10)
        b_furn.cyl_uvz(tu + 0.22, -6.12, 0.798, 0.92, 0.032, "BottleClear", segs=8)
        b_furn.cyl_uvz(tu - 0.20, -6.28, 0.798, 0.92, 0.032, "BottleAmber", segs=8)
        for a_deg in (0, 90, 180, 270):
            import math
            ar = math.radians(a_deg)
            add_velvet_dining_chair(b_furn, tu + math.cos(ar) * 0.82, -6.2 + math.sin(ar) * 0.82, z0, yaw_deg=a_deg + 180.0, mat="CharcoalVelvet")
    # Linear Warm Ceiling Luminaires in 19th Hole Grill
    for lu in (-16.0, -12.0, -8.0):
        b_arch.box_uvz(lu - 0.10, lu + 0.10, -6.5, -3.5, zc - 0.14, zc - 0.08, "BronzeFrame")
        b_arch.box_uvz(lu - 0.08, lu + 0.08, -6.4, -3.6, zc - 0.155, zc - 0.145, "LightWarm")

    # =========================================================================
    # D. GOLFER LOCKER ROOM & 4-WALL SUBWAY-TILED 2-STALL ADA RESTROOM (1F NW Wing: u in [-19.7..-5.6], v in [-1.1..+8.3])
    # Restroom aligned 100% to frosted NW entry window (`u = -14.4`, `v = +8.3`)!
    # =========================================================================
    # Golfer Locker Room (`u in [-11.4..-5.6], v in [-1.0..+8.3]`): Articulated walnut lockers, towels, framed art & LED downlights!
    _add_door_wall_v(b_arch, -11.50, -1.10, 8.30, z0, zc, door_vc=1.8, door_w=1.10, door_h=2.30)
    b_furn.box_uvz(-10.85, -6.28, -1.04, -0.40, 2.09, 2.18, "WalnutDark")  # Locker crown molding
    for k in range(6):
        lu = -10.8 + k * 0.76
        b_furn.box_uvz(lu, lu + 0.72, -1.04, -0.46, 0.012, 2.08, "WalnutDark")
        b_furn.box_uvz(lu + 0.06, lu + 0.66, -0.45, -0.43, 0.14, 1.98, "WalnutDark")
        b_furn.box_uvz(lu + 0.28, lu + 0.44, -0.42, -0.40, 1.82, 1.92, "BrassGold")
        b_furn.box_uvz(lu + 0.56, lu + 0.60, -0.42, -0.40, 1.05, 1.24, "BrassGold")
    b_furn.box_uvz(-10.2, -6.8, 1.2, 1.72, 0.44, 0.50, "OakLight")
    b_furn.box_uvz(-10.0, -9.88, 1.26, 1.66, 0.012, 0.43, "SteelDark")
    b_furn.box_uvz(-7.12, -7.00, 1.26, 1.66, 0.012, 0.43, "SteelDark")
    # Folded crisp white golf towels on oak locker bench + UNIQUE Pete Dye Quote Print on West wall + recessed LED downlights!
    b_furn.box_uvz(-9.4, -8.8, 1.32, 1.60, 0.508, 0.57, "TableLinen")
    b_furn.box_uvz(-8.2, -7.6, 1.32, 1.60, 0.508, 0.57, "TableLinen")
    b_arch.sign_uvz((-11.38, 2.55, 1.38), (-11.38, 4.45, 1.38), (-11.38, 4.45, 2.62), (-11.38, 2.55, 2.62), "TexArtPeteQuote")
    for lku, lkv in ((-9.5, 1.5), (-7.5, 1.5), (-9.5, 4.8), (-7.5, 4.8)):
        b_arch.cyl_uvz(lku, lkv, zc - 0.032, zc - 0.010, 0.12, "BronzeFrame", segs=12)
        b_arch.cyl_uvz(lku, lkv, zc - 0.042, zc - 0.036, 0.095, "LightWarm", segs=10)
    # Golf Bag Storage Room (`u in [-19.6..-11.6], v in [-1.0..+2.2]` — eliminates empty NW alcove & brightens Locker doorway!)
    b_furn.box_uvz(-18.8, -12.4, -0.95, -0.15, 0.012, 0.16, "WalnutDark")
    for bk in range(7):
        bu = -18.2 + bk * 0.88
        b_furn.cyl_uvz(bu, -0.55, 0.17, 1.06, 0.13, "PurdueGold" if bk % 2 == 0 else "NavyVelvet", segs=10, r_top=0.11)
        b_furn.cyl_uvz(bu, -0.55, 1.07, 1.36, 0.010, "Chrome", segs=6)

    # 4-WALL SUBWAY-TILED 2-STALL ADA RESTROOM (`u in [-19.7..-11.6], v in [+2.4..+8.3]`, aligned to frosted window at u=-14.4!)
    _add_part_u(b_arch, -19.7, -11.6, 2.32, z0, zc)
    b_arch.box_uvz(-19.75, -11.60, 2.42, 8.32, 0.008, 0.018, "TileFloorBath")
    # 4-wall glossy white horizontal subway tile wainscot (`Z = 0.026..1.65`) + crisp warm greige plaster above (`Z = 1.66..zc-0.02`)!
    b_arch.box_uvz(-19.72, -11.64, 2.42, 2.50, 0.026, 1.65, "TileSubway")
    b_arch.box_uvz(-19.72, -15.72, 8.24, 8.32, 0.026, 1.65, "TileSubway")
    b_arch.box_uvz(-13.08, -11.64, 8.24, 8.32, 0.026, 1.65, "TileSubway")
    b_arch.box_uvz(-19.75, -19.67, 2.52, 8.22, 0.026, 1.65, "TileSubway")
    b_arch.box_uvz(-11.68, -11.60, 2.52, 8.22, 0.026, 1.65, "TileSubway")
    # Crisp warm architectural greige plaster upper walls FLUSH into ALL 4 corners (0/0 SAT!)
    b_arch.box_uvz(-19.72, -15.72, 8.24, 8.32, 1.66, zc - 0.01, "RestroomPaint")
    b_arch.box_uvz(-13.08, -11.64, 8.24, 8.32, 1.66, zc - 0.01, "RestroomPaint")
    b_arch.box_uvz(-19.75, -19.67, 2.41, 8.23, 1.66, zc - 0.01, "RestroomPaint")
    b_arch.box_uvz(-11.68, -11.60, 2.41, 8.23, 1.66, zc - 0.01, "RestroomPaint")
    # Articulated Walnut 3D Shaker Double-Sink Vanity + Mirror + Twin Brass Vanity Sconces on South tiled wall!
    add_double_vanity(b_furn, -14.8, 2.86, z0 + 0.018, yaw_deg=90.0, width=2.45)
    add_wall_sconce(b_furn, -16.22, 2.58, 1.72, face_dir="v_pos")
    add_wall_sconce(b_furn, -13.38, 2.58, 1.72, face_dir="v_pos")
    b_furn.box_uvz(-13.15, -12.70, 2.52, 2.66, 1.18, 1.64, "Stainless")
    b_furn.box_uvz(-13.18, -12.68, 2.52, 2.84, 0.026, 0.68, "Stainless")
    # Grounded 2-Stall Partition Assembly along West tiled wall (`u in [-19.6..-16.6]`, clear of frosted window!)
    # Stall 2 CLOSED (`v = +6.0..+8.2`) + ADA Stall 1 WIDE OPEN (`v = +3.0..+6.0`) framing unobstructed toilet & grab bars!
    b_furn.cyl_axis_uvz((-17.20, 2.50, 2.08), (-17.20, 8.22, 2.08), 0.022, "Chrome", segs=8)
    b_furn.box_uvz(-19.64, -17.28, 5.96, 6.04, 0.30, 2.02, "CharcoalVelvet")
    b_furn.box_uvz(-17.26, -17.14, 5.94, 6.06, 0.026, 2.10, "CharcoalVelvet")
    b_furn.box_uvz(-17.26, -17.14, 2.94, 3.06, 0.026, 2.10, "CharcoalVelvet")
    # Grounded wall-return panel anchoring the left ADA pilaster solidly into the South tiled wall!
    b_furn.box_uvz(-17.23, -17.17, 2.59, 2.93, 0.30, 2.02, "CharcoalVelvet")
    b_furn.box_uvz(-17.24, -17.16, 2.51, 2.58, 0.55, 0.65, "Stainless")
    b_furn.box_uvz(-17.24, -17.16, 2.51, 2.58, 1.75, 1.85, "Stainless")
    # Stall 2 CLOSED door w/ chrome latch (`v = +6.10..+8.16`)
    b_furn.box_uvz(-17.23, -17.17, 6.10, 8.16, 0.30, 2.00, "CharcoalVelvet")
    b_furn.box_uvz(-17.16, -17.13, 6.24, 6.38, 1.05, 1.18, "Chrome")
    # ADA Stall 1 door swung 70° inward from North pilaster -> 100% unobstructed view of toilet & grab bars!
    b_furn.rot_box_uvz(-17.75, 5.65, 0.30, 2.00, 0.055, 0.96, 70.0, "CharcoalVelvet")
    add_toilet_and_grab_bars(b_furn, -19.12, 4.45, z0 + 0.020, yaw_deg=0.0)
    # Recessed brushed-brass & cool-white LED ceiling downlights in ADA Restroom
    for rlu in (-18.2, -15.6, -13.2):
        for rlv in (4.2, 6.6):
            b_arch.cyl_uvz(rlu, rlv, zc - 0.032, zc - 0.010, 0.12, "BronzeFrame", segs=12)
            b_arch.cyl_uvz(rlu, rlv, zc - 0.042, zc - 0.036, 0.095, "LightCool", segs=10)

    # Invisible native Cycles AREA lights illuminating EVERY Floor 1 zone (incl. Bag Room & Central Lounge!)
    f1_lights = [
        ("L_F1_Vestibule", (0.2, 6.2, 3.85), 4.5, 4.0, 950.0, (1.0, 0.94, 0.84)),
        ("L_F1_Lounge",    (0.0, -4.0, 3.85), 5.0, 4.5, 950.0, (1.0, 0.93, 0.82)),
        ("L_F1_ProShop1",  (10.5, 0.0, 3.85), 6.0, 6.0, 1200.0, (1.0, 0.96, 0.88)),
        ("L_F1_ProShop2",  (16.5, -1.0, 3.85), 4.5, 6.0, 1000.0, (1.0, 0.96, 0.88)),
        ("L_F1_Grill1",    (-14.5, -4.8, 3.85), 5.0, 4.0, 950.0, (1.0, 0.93, 0.82)),
        ("L_F1_BagRoom",   (-15.5, 0.6, 3.85), 4.5, 2.2, 650.0, (1.0, 0.94, 0.84)),
        ("L_F1_Locker",    (-8.5, 3.5, 3.85), 3.5, 4.5, 850.0, (1.0, 0.95, 0.86)),
        ("L_F1_Restroom",  (-15.5, 5.2, 3.85), 4.0, 3.5, 850.0, (0.98, 0.98, 1.0)),
    ]
    for nm, (lu, lv, lz), su, sv, en, col in f1_lights:
        add_invisible_area_light_uvz(coll, nm, lu, lv, lz, su, sv, en, color=col)
