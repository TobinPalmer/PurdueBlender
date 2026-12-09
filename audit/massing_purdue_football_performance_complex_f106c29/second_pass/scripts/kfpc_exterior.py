"""
Exact 22-vertex Purdue GIS FID 1202 Exterior Shell, Populous V-Inflected Champagne-Gold Aerospace Roofline,
NW Canted Motion-P Prow Fin, 5 Parallel Splayed Brushed-Stainless SAF Columns, 2F Recruiting Balcony,
and West Entry Plaza / South Turf Sprint Strip for Rank 179: Kozuch Football Performance Complex (KFPC).
"""
import math
from kfpc_core import (
    U_W, U_MOLL_W, U_TOW_W, U_MOLL_E, U_TOW_E, U_EAST_W,
    U_REC1_W, U_REC1_E, U_REC2_W, U_EAST_ST, U_E,
    V_S_EAST, V_S_REC, V_E_STEP, V_S_MAIN, V_S_MOLL, V_N_MAIN, V_N_TOW,
    Z_L1, Z_L1_CEIL, Z_L2, Z_L2_CEIL, Z_L3, Z_L3_CEIL, Z_ROOF_DECK,
    Z_FASCIA_BOT, Z_PROW_TOP, fascia_top_z,
)


def _wbox(mg, obj, mat, u0, v0, tx, ty, ix, iy, sa, sb, da, db, za, zb):
    if sb <= sa + 1e-4 or db <= da + 1e-4 or zb <= za + 1e-4:
        return
    def p(s, d, z):
        return (u0 + tx * s + ix * d, v0 + ty * s + iy * d, z)
    mg.quad_3d(obj, mat, [
        p(sa, da, za), p(sb, da, za), p(sb, db, za), p(sa, db, za),
        p(sa, da, zb), p(sb, da, zb), p(sb, db, zb), p(sa, db, zb),
    ])


def _wbox_sloped_top(mg, obj, mat, u0, v0, tx, ty, ix, iy, sa, sb, da, db, z_bot, z_ta, z_tb):
    if sb <= sa + 1e-4 or db <= da + 1e-4:
        return
    def p(s, d, z):
        return (u0 + tx * s + ix * d, v0 + ty * s + iy * d, z)
    mg.quad_3d(obj, mat, [
        p(sa, da, z_bot), p(sb, da, z_bot), p(sb, db, z_bot), p(sa, db, z_bot),
        p(sa, da, z_ta), p(sb, da, z_tb), p(sb, db, z_tb), p(sa, db, z_ta),
    ])


def build_curtain_wall(mg, p0, p1, mode="north_glazed", doors=None,
                       trim_s=0.0, trim_e=0.0, frosted_zones=None, z_bot=Z_L1):
    """Build Populous silver-mullioned 3-level curtain wall or charcoal metal/ribbon facade with 0 SAT & 0 blocked glazing!"""
    doors = doors or []
    frosted_zones = frosted_zones or []
    u0, v0 = p0
    u1, v1 = p1
    du, dv = u1 - u0, v1 - v0
    L = math.hypot(du, dv)
    if L < 0.20:
        return
    tx, ty = du / L, dv / L
    ix, iy = -ty, tx

    def wpt(s, d, z):
        return (u0 + tx * s + ix * d, v0 + ty * s + iy * d, z)

    s_a, s_b = trim_s, L - trim_e
    if s_b <= s_a + 0.15:
        return

    # 1. Inflected Champagne-Gold Aerospace Roof Fascia (z = Z_FASCIA_BOT..fascia_top_z(u), split at u=-46 valley!)
    ua, ub = u0 + tx * s_a, u0 + tx * s_b
    if abs(tx) > 0.5 and ((ua < -46.0 < ub) or (ub < -46.0 < ua)):
        s_val = (-46.0 - u0) / tx
        segs = [(s_a, s_val - 0.01), (s_val + 0.01, s_b)]
    else:
        segs = [(s_a, s_b)]
    for sa, sb in segs:
        if sb <= sa + 0.05:
            continue
        za_t = fascia_top_z(u0 + tx * sa)
        zb_t = fascia_top_z(u0 + tx * sb)
        fmat = "charcoal" if mode == "tower_charcoal" else "champagne"
        _wbox_sloped_top(mg, "KFPC_Ext_Fascia", fmat, u0, v0, tx, ty, ix, iy, sa, sb, -0.06, 0.24, Z_FASCIA_BOT, za_t, zb_t)

    # 2. Ground plinth curb cleanly above concrete foundation (-0.25..0.24 -> starts at 0.250 -> 0 SAT!)
    if mode == "solid_mollenkopf":
        _wbox(mg, "KFPC_Ext_Walls", "charcoal", u0, v0, tx, ty, ix, iy, s_a, s_b, 0.00, 0.24, z_bot + 0.006, Z_FASCIA_BOT - 0.012)
        return

    # 3. Continuous Horizontal Spandrels separating Level 1, Level 2, Level 3!
    if mode in ("west_entrance", "north_glazed"):
        if mode == "north_glazed":
            _wbox(mg, "KFPC_Ext_Walls", "charcoal", u0, v0, tx, ty, ix, iy, s_a, s_b, -0.02, 0.24, 4.35, 5.45)
            _wbox(mg, "KFPC_Win_Frames", "charcoal", u0, v0, tx, ty, ix, iy, s_a, s_b, 0.04, 0.24, 8.50, 8.70)
            bands = [(z_bot + 0.02, 4.33), (5.47, 8.48), (8.72, Z_FASCIA_BOT - 0.02)]
        else:
            for tz0, tz1 in [(4.37, 4.53), (8.47, 8.63)]:
                _wbox(mg, "KFPC_Win_Frames", "mullion_silver", u0, v0, tx, ty, ix, iy, s_a, s_b, 0.02, 0.24, tz0, tz1)
            bands = [(z_bot + 0.02, 4.35), (4.55, 8.45), (8.65, Z_FASCIA_BOT - 0.02)]
    elif mode == "tower_charcoal":
        _wbox(mg, "KFPC_Ext_Walls", "charcoal", u0, v0, tx, ty, ix, iy, s_a, s_b, 0.00, 0.24, 4.35, 5.45)
        _wbox(mg, "KFPC_Ext_Walls", "charcoal", u0, v0, tx, ty, ix, iy, s_a, s_b, 0.00, 0.24, 8.48, 9.20)
        bands = [(z_bot + 0.02, 4.33), (5.47, 8.46), (9.22, Z_FASCIA_BOT - 0.02)]
    else:
        _wbox(mg, "KFPC_Ext_Walls", "charcoal", u0, v0, tx, ty, ix, iy, s_a, s_b, 0.00, 0.24, z_bot + 0.006, 1.15)
        _wbox(mg, "KFPC_Ext_Walls", "charcoal", u0, v0, tx, ty, ix, iy, s_a, s_b, 0.00, 0.24, 3.85, 5.55)
        _wbox(mg, "KFPC_Ext_Walls", "champagne", u0, v0, tx, ty, ix, iy, s_a, s_b, 0.00, 0.24, 8.20, 9.45)
        bands = [(1.17, 3.83), (5.57, 8.18), (9.47, Z_FASCIA_BOT - 0.02)]

    # 4. Vertical Silver Anodized Mullions & Single-Sheet Outward Backfacing Glazing (strictly inset inside each band -> 0 SAT!)
    bay_w = 2.65
    n_bays = max(1, int(round((s_b - s_a) / bay_w)))
    step = (s_b - s_a) / n_bays
    for bz0, bz1 in bands:
        _wbox(mg, "KFPC_Win_Frames", "mullion_silver", u0, v0, tx, ty, ix, iy, s_a, s_b, 0.04, 0.22, bz0, bz0 + 0.036)
        _wbox(mg, "KFPC_Win_Frames", "mullion_silver", u0, v0, tx, ty, ix, iy, s_a, s_b, 0.04, 0.22, bz1 - 0.036, bz1)
        for bi in range(n_bays + 1):
            sm = s_a + bi * step
            _wbox(mg, "KFPC_Win_Frames", "mullion_silver", u0, v0, tx, ty, ix, iy,
                  max(s_a, sm - 0.042), min(s_b, sm + 0.042), 0.02, 0.22, bz0 + 0.046, bz1 - 0.046)
        for bi in range(n_bays):
            ga = s_a + bi * step + 0.052
            gb = s_a + (bi + 1) * step - 0.052
            if gb <= ga + 0.12:
                continue
            gmid = 0.5 * (ga + gb)
            is_frost = any(fa <= gmid <= fb and fz0 <= bz0 <= fz1 for fa, fb, fz0, fz1 in frosted_zones)
            is_door = (bz0 < 1.5) and any(da <= gmid <= db for da, db in doors)
            if is_door:
                gm = 0.5 * (ga + gb)
                _wbox(mg, "KFPC_Win_Frames", "mullion_silver", u0, v0, tx, ty, ix, iy, ga, gb, 0.06, 0.20, bz0 + 2.18, bz0 + 2.26)
                _wbox(mg, "KFPC_Win_Frames", "mullion_silver", u0, v0, tx, ty, ix, iy, gm - 0.03, gm + 0.03, 0.06, 0.20, bz0 + 0.046, bz0 + 2.17)
                for la, lb in [(ga + 0.02, gm - 0.04), (gm + 0.04, gb - 0.02)]:
                    _wbox(mg, "KFPC_Win_Frames", "mullion_silver", u0, v0, tx, ty, ix, iy, la, lb, 0.08, 0.18, bz0 + 0.046, bz0 + 0.22)
                    hx = lb - 0.12 if la < gm else la + 0.12
                    _wbox(mg, "KFPC_Win_Frames", "chrome", u0, v0, tx, ty, ix, iy, hx - 0.015, hx + 0.015, 0.02, 0.072, bz0 + 0.90, bz0 + 1.30)
                    mg.quad_glass_outward("KFPC_Glass_Ext", "glass_ext",
                                          wpt(la + 0.03, 0.13, bz0 + 0.23), wpt(lb - 0.03, 0.13, bz0 + 0.23),
                                          wpt(lb - 0.03, 0.13, bz0 + 2.16), wpt(la + 0.03, 0.13, bz0 + 2.16))
                mg.quad_glass_outward("KFPC_Glass_Ext", "glass_ext",
                                      wpt(ga + 0.02, 0.13, bz0 + 2.27), wpt(gb - 0.02, 0.13, bz0 + 2.27),
                                      wpt(gb - 0.02, 0.13, bz1 - 0.046), wpt(ga + 0.02, 0.13, bz1 - 0.046))
            else:
                gmat = "glass_frosted" if is_frost else "glass_ext"
                mg.quad_glass_outward("KFPC_Glass_Ext", gmat,
                                      wpt(ga, 0.13, bz0 + 0.046), wpt(gb, 0.13, bz0 + 0.046),
                                      wpt(gb, 0.13, bz1 - 0.046), wpt(ga, 0.13, bz1 - 0.046))


def build_exterior_and_site(mg):
    # Exact 22-vertex CCW GIS FID 1202 orthogonal polygon!
    ring_22 = [
        (U_W, V_N_MAIN), (U_W, V_S_MAIN), (U_MOLL_W, V_S_MAIN), (U_MOLL_W, V_S_MOLL),
        (U_MOLL_E, V_S_MOLL), (U_MOLL_E, V_S_MAIN), (U_EAST_W, V_S_MAIN), (U_EAST_W, V_S_EAST),
        (U_REC1_W, V_S_EAST), (U_REC1_W, V_S_REC), (U_REC1_E, V_S_REC), (U_REC1_E, V_S_EAST),
        (U_REC2_W, V_S_EAST), (U_REC2_W, V_S_REC), (U_EAST_ST, V_S_REC), (U_EAST_ST, V_E_STEP),
        (U_E, V_E_STEP), (U_E, V_N_MAIN), (U_TOW_E, V_N_MAIN), (U_TOW_E, V_N_TOW),
        (U_TOW_W, V_N_TOW), (U_TOW_W, V_N_MAIN),
    ]
    mg.prism_z("KFPC_Slabs", "concrete", ring_22, -0.25, 0.24)
    ins = 0.26
    ring_l1 = [
        (U_W + ins, V_N_MAIN - ins), (U_W + ins, V_S_MAIN + ins), (U_MOLL_W - ins, V_S_MAIN + ins),
        (U_MOLL_W - ins, V_S_MOLL + ins), (U_MOLL_E + ins, V_S_MOLL + ins), (U_MOLL_E + ins, V_S_MAIN + ins),
        (U_EAST_W + ins, V_S_MAIN + ins), (U_EAST_W + ins, V_S_EAST + ins), (U_REC1_W - ins, V_S_EAST + ins),
        (U_REC1_W - ins, V_S_REC + ins), (U_REC1_E + ins, V_S_REC + ins), (U_REC1_E + ins, V_S_EAST + ins),
        (U_REC2_W - ins, V_S_EAST + ins), (U_REC2_W - ins, V_S_REC + ins), (U_EAST_ST - ins, V_S_REC + ins),
        (U_EAST_ST - ins, V_E_STEP + ins), (U_E - ins, V_E_STEP + ins), (U_E - ins, V_N_MAIN - ins),
        (U_TOW_E - ins, V_N_MAIN - ins), (U_TOW_E - ins, V_N_TOW - ins), (U_TOW_W + ins, V_N_TOW - ins),
        (U_TOW_W + ins, V_N_MAIN - ins),
    ]
    mg.prism_z("KFPC_Slabs", "floor_lobby", ring_l1, 0.244, Z_L1)

    # Level 2 Floor Plates (open over 3-story Blake Lobby atrium u=-82.5..-54.0 AND double-height North Weight Room!)
    mg.box("KFPC_Slabs", "ceil_grid", -54.0, U_MOLL_W - ins, V_S_MAIN + ins, V_N_MAIN - ins, Z_L1_CEIL, Z_L2 - 0.05)
    mg.box("KFPC_Slabs", "floor_carpet", -54.0, U_MOLL_W - ins, V_S_MAIN + ins, V_N_MAIN - ins, Z_L2 - 0.045, Z_L2)
    mg.box("KFPC_Slabs", "ceil_grid", U_MOLL_W - ins + 0.006, U_MOLL_E + ins, V_S_MOLL + ins, V_N_MAIN - ins, Z_L1_CEIL, Z_L2 - 0.05)
    mg.box("KFPC_Slabs", "floor_carpet", U_MOLL_W - ins + 0.006, U_MOLL_E + ins, V_S_MOLL + ins, V_N_MAIN - ins, Z_L2 - 0.045, Z_L2)
    mg.box("KFPC_Slabs", "ceil_grid", U_MOLL_E + ins + 0.006, U_EAST_W + ins, V_S_MAIN + ins, V_N_MAIN - ins, Z_L1_CEIL, Z_L2 - 0.05)
    mg.box("KFPC_Slabs", "floor_carpet", U_MOLL_E + ins + 0.006, U_EAST_W + ins, V_S_MAIN + ins, V_N_MAIN - ins, Z_L2 - 0.045, Z_L2)
    mg.box("KFPC_Slabs", "ceil_grid", U_TOW_W + ins, U_TOW_E - ins, V_N_MAIN - ins + 0.006, V_N_TOW - ins, Z_L1_CEIL, Z_L2 - 0.05)
    mg.box("KFPC_Slabs", "floor_carpet", U_TOW_W + ins, U_TOW_E - ins, V_N_MAIN - ins + 0.006, V_N_TOW - ins, Z_L2 - 0.045, Z_L2)
    # East Wing Level 2 South Mezzanine overlooking the soaring 2-story Dauch Weight Room (v = -25.7..-2.0)
    mg.box("KFPC_Slabs", "ceil_grid", U_EAST_W + ins + 0.006, U_EAST_ST - ins, V_S_REC + ins, -2.0, Z_L1_CEIL, Z_L2 - 0.05)
    mg.box("KFPC_Slabs", "floor_carpet", U_EAST_W + ins + 0.006, U_EAST_ST - ins, V_S_REC + ins, -2.0, Z_L2 - 0.045, Z_L2)
    # Blake Lobby 2F North Overlook Balcony Deck (starts cleanly at u = -65.20 where open stair lands!)
    mg.box("KFPC_Slabs", "ceil_grid", -65.20, -54.02, 16.50, V_N_MAIN - ins, Z_L1_CEIL, Z_L2 - 0.05)
    mg.box("KFPC_Slabs", "concrete", -65.20, -54.02, 16.50, V_N_MAIN - ins, Z_L2 - 0.045, Z_L2)

    # Level 3 Floor Plates (spans u = -54.0..+83.3, leaving Blake Lobby u=-82.5..-54.0 soaring 3 stories high!)
    mg.box("KFPC_Slabs", "ceil_grid", -54.0, U_MOLL_W - ins, V_S_MAIN + ins, V_N_MAIN - ins, Z_L2_CEIL, Z_L3 - 0.05)
    mg.box("KFPC_Slabs", "floor_carpet", -54.0, U_MOLL_W - ins, V_S_MAIN + ins, V_N_MAIN - ins, Z_L3 - 0.045, Z_L3)
    mg.box("KFPC_Slabs", "ceil_grid", U_MOLL_W - ins + 0.006, U_MOLL_E + ins, V_S_MOLL + ins, V_N_MAIN - ins, Z_L2_CEIL, Z_L3 - 0.05)
    mg.box("KFPC_Slabs", "floor_carpet", U_MOLL_W - ins + 0.006, U_MOLL_E + ins, V_S_MOLL + ins, V_N_MAIN - ins, Z_L3 - 0.045, Z_L3)
    mg.box("KFPC_Slabs", "ceil_grid", U_MOLL_E + ins + 0.006, U_EAST_W + ins, V_S_MAIN + ins, V_N_MAIN - ins, Z_L2_CEIL, Z_L3 - 0.05)
    mg.box("KFPC_Slabs", "floor_carpet", U_MOLL_E + ins + 0.006, U_EAST_W + ins, V_S_MAIN + ins, V_N_MAIN - ins, Z_L3 - 0.045, Z_L3)
    mg.box("KFPC_Slabs", "ceil_grid", U_TOW_W + ins, U_TOW_E - ins, V_N_MAIN - ins + 0.006, V_N_TOW - ins, Z_L2_CEIL, Z_L3 - 0.05)
    mg.box("KFPC_Slabs", "floor_carpet", U_TOW_W + ins, U_TOW_E - ins, V_N_MAIN - ins + 0.006, V_N_TOW - ins, Z_L3 - 0.045, Z_L3)
    # East Wing Level 3 full plate (forming soaring 8.2 m ceiling above Dauch Weight Room!)
    mg.box("KFPC_Slabs", "ceil_dark", U_EAST_W + ins + 0.006, U_EAST_ST - ins, V_S_REC + ins, V_N_MAIN - ins, Z_L2_CEIL, Z_L3 - 0.05)
    mg.box("KFPC_Slabs", "floor_carpet", U_EAST_W + ins + 0.006, U_EAST_ST - ins, V_S_REC + ins, V_N_MAIN - ins, Z_L3 - 0.045, Z_L3)
    mg.box("KFPC_Slabs", "ceil_dark", U_EAST_ST - ins + 0.006, U_E - ins, V_E_STEP + ins, V_N_MAIN - ins, Z_L2_CEIL, Z_L3 - 0.05)
    mg.box("KFPC_Slabs", "floor_carpet", U_EAST_ST - ins + 0.006, U_E - ins, V_E_STEP + ins, V_N_MAIN - ins, Z_L3 - 0.045, Z_L3)

    # Main Roof Deck (clean flat white TPO matching esri_aerial_kfpc_z19_detail.jpg!) + authentic low-profile white/silver vents & curbs!
    mg.prism_z("KFPC_Roof", "ceil_grid", ring_l1, Z_L3_CEIL + 0.004, Z_L3_CEIL + 0.12)
    mg.prism_z("KFPC_Roof", "roof_tpo", ring_l1, Z_ROOF_DECK, Z_ROOF_DECK + 0.16)
    zr = Z_ROOF_DECK + 0.175
    # Authentic linear row of 11 small square white/silver exhaust curbs along center-south edge above Mollenkopf (Esri aerial!)
    for vi in range(11):
        vu = -17.5 + vi * 1.95
        mg.box("KFPC_Roof_HVAC", "stainless_saf", vu - 0.42, vu + 0.42, 4.10, 4.94, zr, zr + 0.48)
        mg.box("KFPC_Roof_HVAC", "roof_tpo", vu - 0.46, vu + 0.46, 4.06, 4.98, zr + 0.492, zr + 0.56)
    # Subtle low-profile white/silver rooftop exhaust curbs & roof hatch matching exact small dots on esri_aerial_kfpc_z19_detail.jpg
    for cu, cv, cw, ch in [(-55.0, 14.5, 0.72, 0.44), (-55.0, 4.5, 0.72, 0.44), (-34.0, 13.0, 1.25, 0.46),
                           (-6.0, 16.2, 0.85, 0.46), (22.0, 14.0, 0.85, 0.46), (56.0, 11.0, 0.90, 0.48),
                           (56.0, -8.0, 0.90, 0.48), (68.0, 2.0, 0.80, 0.44)]:
        mg.box("KFPC_Roof_HVAC", "stainless_saf", cu - cw * 0.5, cu + cw * 0.5, cv - cw * 0.5, cv + cw * 0.5, zr, zr + ch)
        mg.box("KFPC_Roof_HVAC", "roof_tpo", cu - cw * 0.54, cu + cw * 0.54, cv - cw * 0.54, cv + cw * 0.54, zr + ch + 0.012, zr + ch + 0.07)

    # ALL 22 EXACT EXTERIOR WALLS (Watertight corner trims T = 0.25 -> 0 SAT!)
    T = 0.25
    build_curtain_wall(mg, (U_W, V_N_MAIN), (U_W, V_S_MAIN), mode="west_entrance", doors=[(10.0, 16.5)], trim_s=0.0, trim_e=0.0)
    build_curtain_wall(mg, (U_W, V_S_MAIN), (U_MOLL_W, V_S_MAIN), mode="east_south_ribbon", trim_s=T, trim_e=0.0)
    build_curtain_wall(mg, (U_MOLL_W, V_S_MAIN), (U_MOLL_W, V_S_MOLL), mode="solid_mollenkopf", trim_s=T, trim_e=T)
    build_curtain_wall(mg, (U_MOLL_W, V_S_MOLL), (U_MOLL_E, V_S_MOLL), mode="solid_mollenkopf", trim_s=0.0, trim_e=0.0)
    build_curtain_wall(mg, (U_MOLL_E, V_S_MOLL), (U_MOLL_E, V_S_MAIN), mode="solid_mollenkopf", trim_s=T, trim_e=T)
    build_curtain_wall(mg, (U_MOLL_E, V_S_MAIN), (U_EAST_W, V_S_MAIN), mode="solid_mollenkopf", trim_s=0.0, trim_e=0.0)
    build_curtain_wall(mg, (U_EAST_W, V_S_MAIN), (U_EAST_W, V_S_EAST), mode="east_south_ribbon", trim_s=T, trim_e=0.0)
    build_curtain_wall(mg, (U_EAST_W, V_S_EAST), (U_REC1_W, V_S_EAST), mode="east_south_ribbon",
                       frosted_zones=[(1.0, 17.0, 0.5, 4.5)], trim_s=T, trim_e=0.0)
    build_curtain_wall(mg, (U_REC1_W, V_S_EAST), (U_REC1_W, V_S_REC), mode="east_south_ribbon", trim_s=T, trim_e=T)
    build_curtain_wall(mg, (U_REC1_W, V_S_REC), (U_REC1_E, V_S_REC), mode="east_south_ribbon", doors=[(2.5, 5.8)], trim_s=0.0, trim_e=0.0)
    build_curtain_wall(mg, (U_REC1_E, V_S_REC), (U_REC1_E, V_S_EAST), mode="east_south_ribbon", trim_s=T, trim_e=T)
    build_curtain_wall(mg, (U_REC1_E, V_S_EAST), (U_REC2_W, V_S_EAST), mode="east_south_ribbon", trim_s=0.0, trim_e=0.0)
    build_curtain_wall(mg, (U_REC2_W, V_S_EAST), (U_REC2_W, V_S_REC), mode="east_south_ribbon", trim_s=T, trim_e=T)
    build_curtain_wall(mg, (U_REC2_W, V_S_REC), (U_EAST_ST, V_S_REC), mode="east_south_ribbon", trim_s=0.0, trim_e=0.0)
    build_curtain_wall(mg, (U_EAST_ST, V_S_REC), (U_EAST_ST, V_E_STEP), mode="east_south_ribbon", trim_s=T, trim_e=T)
    build_curtain_wall(mg, (U_EAST_ST, V_E_STEP), (U_E, V_E_STEP), mode="east_south_ribbon", trim_s=0.0, trim_e=0.0)
    build_curtain_wall(mg, (U_E, V_E_STEP), (U_E, V_N_MAIN), mode="east_south_ribbon", doors=[(11.5, 16.5)], trim_s=T, trim_e=0.0)
    build_curtain_wall(mg, (U_E, V_N_MAIN), (U_TOW_E, V_N_MAIN), mode="north_glazed", doors=[(20.0, 25.0), (42.0, 47.0)], trim_s=T, trim_e=0.0)
    build_curtain_wall(mg, (U_TOW_E, V_N_MAIN), (U_TOW_E, V_N_TOW), mode="tower_charcoal", trim_s=T, trim_e=T)
    build_curtain_wall(mg, (U_TOW_E, V_N_TOW), (U_TOW_W, V_N_TOW), mode="tower_charcoal", doors=[(9.5, 15.0)], trim_s=0.0, trim_e=0.0)
    build_curtain_wall(mg, (U_TOW_W, V_N_TOW), (U_TOW_W, V_N_MAIN), mode="tower_charcoal", trim_s=T, trim_e=T)
    build_curtain_wall(mg, (U_TOW_W, V_N_MAIN), (U_W, V_N_MAIN), mode="north_glazed", doors=[(16.0, 21.0), (40.0, 45.0)], trim_s=0.0, trim_e=T)
    # Watertight full-height structural corner seal mullions closing ALL 4 inner step-corner daylight slits (0 leaks in int_11/12/14, 0 SAT!)
    for su0, su1, sv0, sv1 in [
        (U_MOLL_W - 0.23, U_MOLL_W - 0.012, V_S_MOLL + 0.012, V_S_MOLL + 0.23),   # SW Mollenkopf step corner
        (U_MOLL_E + 0.012, U_MOLL_E + 0.23, V_S_MOLL + 0.012, V_S_MOLL + 0.23),   # SE Mollenkopf step corner (seals int_12 sunlight slit!)
        (U_TOW_W + 0.012, U_TOW_W + 0.23, V_N_MAIN - 0.23, V_N_MAIN + 0.23),      # NW North-tower step corner (seals int_11/14 daylight gap!)
        (U_TOW_E - 0.23, U_TOW_E - 0.012, V_N_MAIN - 0.23, V_N_MAIN + 0.23),      # NE North-tower step corner
    ]:
        mg.box("KFPC_Ext_Walls", "charcoal", su0, su1, sv0, sv1, Z_L1 + 0.006, Z_FASCIA_BOT - 0.012)

    # ICONIC POPULOUS WEST CANTILEVERED AEROSPACE CANOPY, 5 PARALLEL SPLAYED SAF COLUMNS, NW MOTION-P FIN & 1228 SIGN!
    u_can_out = -89.20
    u_can_in = U_W - 0.08
    v_can_s = V_S_MAIN - 0.85
    v_can_n = V_N_MAIN + 0.55
    mg.quad_3d("KFPC_Canopy", "champagne", [
        (u_can_out, v_can_s, 12.60), (u_can_in, v_can_s, 12.50), (u_can_in, v_can_n, 13.30), (u_can_out, v_can_n, 13.55),
        (u_can_out, v_can_s, 13.55), (u_can_in, v_can_s, 13.50), (u_can_in, v_can_n, 14.30), (u_can_out, v_can_n, Z_PROW_TOP),
    ])
    mg.quad_3d("KFPC_Canopy", "champagne_soffit", [
        (u_can_out + 0.12, v_can_s + 0.12, 12.54), (u_can_in - 0.04, v_can_s + 0.12, 12.44),
        (u_can_in - 0.04, v_can_n - 0.12, 13.24), (u_can_out + 0.12, v_can_n - 0.12, 13.49),
        (u_can_out + 0.12, v_can_s + 0.12, 12.59), (u_can_in - 0.04, v_can_s + 0.12, 12.49),
        (u_can_in - 0.04, v_can_n - 0.12, 13.29), (u_can_out + 0.12, v_can_n - 0.12, 13.54),
    ])
    for dv_l in (-2.0, 3.0, 8.0, 13.0, 18.0):
        t_v = (dv_l - v_can_s) / (v_can_n - v_can_s)
        zl_s = 12.46 + t_v * 0.90
        mg.cyl("KFPC_Canopy", "led_white", -85.80, dv_l, zl_s - 0.08, zl_s - 0.04, 0.16, segs=12)

    # 5 PARALLEL Splayed Brushed-Stainless SAF M1000 Cylindrical Columns (all leaning parallel ~9 deg South!)
    for cv in (-2.2, 3.2, 8.6, 14.0, 19.4):
        t_v = (cv - v_can_s) / (v_can_n - v_can_s)
        z_top_col = 12.48 + t_v * 0.92
        mg.cyl("KFPC_Canopy", "concrete", -87.40, cv + 1.45, -0.05, 0.28, 0.44, segs=16)
        mg.pipe("KFPC_Canopy", "stainless_saf", (-87.40, cv + 1.45, 0.295), (-87.40, cv - 0.55, z_top_col - 0.04), 0.28, 0.28, segs=18)

    # Iconic NW Canted Trapezoidal Champagne-Gold Aerospace Fin Wall w/ Giant Recessed Black Motion P (strictly disjoint -> 0 SAT!)
    mg.quad_3d("KFPC_Canopy", "champagne", [
        (-87.90, V_N_MAIN + 0.58, 3.85), (-76.40, V_N_MAIN + 0.58, 3.85), (-76.40, V_N_MAIN + 1.04, 3.85), (-87.90, V_N_MAIN + 1.04, 3.85),
        (u_can_out, V_N_MAIN + 0.58, Z_PROW_TOP - 0.01), (-72.60, V_N_MAIN + 0.58, fascia_top_z(-72.60)),
        (-72.60, V_N_MAIN + 1.04, fascia_top_z(-72.60)), (u_can_out, V_N_MAIN + 1.04, Z_PROW_TOP - 0.01),
    ])
    mg.quad_uv("KFPC_Signage", "tex_motion_p_ext",
               (-78.40, V_N_MAIN + 1.06, 5.20), (-87.60, V_N_MAIN + 1.06, 5.20),
               (-88.70, V_N_MAIN + 1.06, 12.90), (-79.50, V_N_MAIN + 1.06, 12.90))

    # Horizontal Champagne-Gold Entrance Fascia Beam ('1228' + 'KOZUCH FOOTBALL PERFORMANCE COMPLEX' — frp_kfpc_entrance_photo.jpg!)
    mg.box("KFPC_Canopy", "champagne", -87.95, -86.65, 4.20, V_N_MAIN + 0.55, 3.85, 4.95)
    mg.box("KFPC_Canopy", "champagne_soffit", -86.62, U_W - 0.08, 16.80, V_N_MAIN + 0.52, 3.88, 4.06)
    mg.quad_uv("KFPC_Signage", "tex_1228",
               (-87.968, 22.10, 3.92), (-87.968, 18.60, 3.92),
               (-87.968, 18.60, 4.88), (-87.968, 22.10, 4.88))
    mg.quad_uv("KFPC_Signage", "tex_ent_name",
               (-87.968, 17.60, 3.95), (-87.968, 5.10, 3.95),
               (-87.968, 5.10, 4.85), (-87.968, 17.60, 4.85))

    # 2F Outdoor Recruiting Balcony Horizontal Stainless Steel Cable Railings (populous_01_ext_hero_radecic.jpg!)
    for ru in (-72.5, -69.5, -66.5, -63.5, -60.5, -57.5, -54.5):
        mg.cyl("KFPC_Site_Details", "stainless_saf", ru, V_N_MAIN + 0.34, Z_L2 + 0.01, Z_L2 + 1.12, 0.025, segs=8)
    for rz in (0.24, 0.48, 0.72, 0.96, 1.10):
        mg.pipe("KFPC_Site_Details", "stainless_saf", (-72.5, V_N_MAIN + 0.34, Z_L2 + rz), (-54.5, V_N_MAIN + 0.34, Z_L2 + rz), 0.012 if rz < 1.05 else 0.024, segs=6)

    # WEST ENTRY PLAZA, TERRACED CONCRETE PLANTERS, ORNAMENTAL PRAIRIE GRASSES, BOLLARDS & SOUTH TURF SPRINT LANE!
    mg.box("KFPC_Site_Plaza", "concrete", -93.40, U_W - 0.04, V_S_MAIN - 1.40, V_N_MAIN + 1.40, -0.25, -0.02)
    for ti in range(3):
        mg.box("KFPC_Site_Plaza", "concrete", -92.00 + ti * 0.44, -89.40, 9.20, 16.40, -0.01 + ti * 0.085, 0.07 + ti * 0.085)
    for rv in (9.45, 16.15):
        mg.pipe("KFPC_Site_Details", "steel_black", (-91.80, rv, 0.92), (-89.60, rv, 1.18), 0.022, segs=8)
        mg.cyl("KFPC_Site_Details", "steel_black", -91.80, rv, 0.02, 0.92, 0.020, segs=8)
        mg.cyl("KFPC_Site_Details", "steel_black", -89.60, rv, 0.24, 1.18, 0.020, segs=8)
    for pv0, pv1, sd in [(17.0, 22.4, 11), (1.0, 8.6, 23), (-5.8, 0.4, 37)]:
        mg.box("KFPC_Site_Plaza", "concrete", -92.80, -89.40, pv0, pv1, -0.01, 0.54)
        mg.box("KFPC_Site_Plaza", "mulch", -92.62, -89.58, pv0 + 0.18, pv1 - 0.18, 0.46, 0.56)
        n_g = max(6, int((pv1 - pv0) / 0.58))
        for gi in range(n_g):
            gv = pv0 + 0.48 + gi * ((pv1 - pv0 - 0.96) / max(1, n_g - 1))
            for ri, ru_g in enumerate((-91.85, -90.35)):
                mg.ornamental_grass("KFPC_Site_Foliage", ru_g + 0.18 * (((gi + ri) % 3) - 1), gv, 0.56,
                                    scale=1.28 + 0.16 * ((gi + ri) % 2), seed=sd + gi * 13 + ri * 41)
    for bv in (-4.8, 0.7, 9.0, 16.7, 22.6):
        mg.cyl("KFPC_Site_Details", "steel_black", -93.10, bv, -0.01, 0.88, 0.085, segs=12)
        mg.cyl("KFPC_Site_Details", "led_white", -93.10, bv, 0.884, 1.18, 0.082, segs=12)
        mg.cyl("KFPC_Site_Details", "steel_black", -93.10, bv, 1.184, 1.26, 0.086, segs=12)
    mg.cyl("KFPC_Site_Plaza", "mulch", -90.80, -7.25, -0.008, 0.06, 0.85, segs=14)
    mg.organic_tree("KFPC_Site_Foliage", -90.80, -7.25, 0.05, height=5.8, seed=179)
    mg.cyl("KFPC_Site_Plaza", "mulch", 81.20, -16.50, -0.008, 0.06, 0.85, segs=14)
    mg.organic_tree("KFPC_Site_Foliage", 81.20, -16.50, 0.05, height=5.6, seed=211)
    mg.box("KFPC_Site_Plaza", "concrete", U_EAST_W + 0.20, U_EAST_ST + 0.40, V_S_EAST - 3.60, V_S_EAST - 0.06, -0.25, -0.02)
    mg.box("KFPC_Site_Plaza", "turf_ext", U_EAST_W + 0.60, U_EAST_ST, V_S_EAST - 3.20, V_S_EAST - 0.46, -0.008, 0.018)
    mg.box("KFPC_Site_Plaza", "concrete", U_W, U_E, V_N_MAIN + 0.06, V_N_MAIN + 2.40, -0.25, -0.02)
