import math
from lsps_common import (
    A_FRM, Frame2D, Z_B, Z_L1, Z_L1C, Z_L2, Z_L2C, Z_ROOF, Z_PARA,
    Z_NLINK, Z_SLINK, T_WALL, W_MAIN, W_NLINK, W_SLINK,
)

def _wfr(s0, d0, s1, d1):
    return Frame2D(A_FRM.xy(s0, d0), A_FRM.xy(s1, d1))

def _add_stone_framed_win(mb, fr, sc, w, z0, z1, m_glass="glass", panes_x=1, has_horiz_bar=True, is_louver=False):
    """Authentic 1950 LSPS punched window (or mechanical louver) in thick pale Indiana limestone surround (sv_02!)."""
    hw = 0.5 * w; st = 0.16; ft = 0.048
    # Thick pale Indiana limestone surround (lintel, sill, left & right stone jambs proud 4cm of brick!)
    mb.fbox(fr, sc - hw - st, sc + hw + st, -0.045, 0.06, z0 - st, z0, "limestone")
    mb.fbox(fr, sc - hw - st, sc + hw + st, -0.045, 0.06, z1, z1 + st, "limestone")
    mb.fbox(fr, sc - hw - st, sc - hw, -0.045, 0.06, z0, z1, "limestone")
    mb.fbox(fr, sc + hw, sc + hw + st, -0.045, 0.06, z0, z1, "limestone")
    if is_louver:
        uv01 = [(0, 0), (1, 0), (1, 1), (0, 1)]
        mb.fbox(fr, sc - hw, sc + hw, 0.06, 0.24, z0, z1, "galv")
        mb.quad(fr.pt(sc - hw + 0.02, 0.056, z0 + 0.02), fr.pt(sc + hw - 0.02, 0.056, z0 + 0.02),
                fr.pt(sc + hw - 0.02, 0.056, z1 - 0.02), fr.pt(sc - hw + 0.02, 0.056, z1 - 0.02), "louver", uvs=uv01)
        return
    # Recessed silver-aluminum perimeter frame
    mb.fbox(fr, sc - hw, sc - hw + ft, 0.08, 0.22, z0, z1, "alum")
    mb.fbox(fr, sc + hw - ft, sc + hw, 0.08, 0.22, z0, z1, "alum")
    mb.fbox(fr, sc - hw + ft, sc + hw - ft, 0.08, 0.22, z0, z0 + ft, "alum")
    mb.fbox(fr, sc - hw + ft, sc + hw - ft, 0.08, 0.22, z1 - ft, z1, "alum")
    mb.fbox(fr, sc - hw - 0.02, sc + hw + 0.02, T_WALL - 0.02, T_WALL + 0.015, z0 - 0.035, z0, "limestone")
    # Split glass panes strictly around vertical/horizontal aluminum muntins (ZERO blocked glazing!)
    zm = 0.5 * (z0 + z1)
    z_spans = [(z0 + ft, zm - 0.018), (zm + 0.018, z1 - ft)] if has_horiz_bar else [(z0 + ft, z1 - ft)]
    if has_horiz_bar:
        mb.fbox(fr, sc - hw + ft, sc + hw - ft, 0.11, 0.19, zm - 0.018, zm + 0.018, "alum")
    iw = w - 2 * ft
    for ix in range(1, panes_x):
        sx = sc - hw + ft + iw * ix / panes_x
        mb.fbox(fr, sx - 0.016, sx + 0.016, 0.11, 0.19, z0 + ft, z1 - ft, "alum")
    for ix in range(panes_x):
        sa = sc - hw + ft + iw * ix / panes_x + (0.016 if ix > 0 else 0.0)
        sb = sc - hw + ft + iw * (ix + 1) / panes_x - (0.016 if ix < panes_x - 1 else 0.0)
        for za, zb in z_spans:
            mb.quad(fr.pt(sa, 0.15, za), fr.pt(sb, 0.15, za), fr.pt(sb, 0.15, zb), fr.pt(sa, 0.15, zb), m_glass)

def _add_ribbon_bank(mb, fr, sc, w, z0, z1, panes_x=4, m_glass="glass"):
    """Iconic 1950 mid-century horizontal aluminum ribbon window bank w/ continuous limestone sill & lintel (sv_01, sv_04!)."""
    hw = 0.5 * w; ft = 0.045
    mb.fbox(fr, sc - hw, sc - hw + ft, 0.08, 0.22, z0, z1, "alum")
    mb.fbox(fr, sc + hw - ft, sc + hw, 0.08, 0.22, z0, z1, "alum")
    mb.fbox(fr, sc - hw + ft, sc + hw - ft, 0.08, 0.22, z0, z0 + ft, "alum")
    mb.fbox(fr, sc - hw + ft, sc + hw - ft, 0.08, 0.22, z1 - ft, z1, "alum")
    mb.fbox(fr, sc - hw, sc + hw, T_WALL - 0.02, T_WALL + 0.015, z0 - 0.035, z0, "limestone")
    # Horizontal awning transom bar at 68% height + vertical mullions (all glass panes strictly split!)
    zm = z0 + 0.34 * (z1 - z0)
    mb.fbox(fr, sc - hw + ft, sc + hw - ft, 0.11, 0.19, zm - 0.016, zm + 0.016, "alum")
    iw = w - 2 * ft
    for ix in range(1, panes_x):
        sx = sc - hw + ft + iw * ix / panes_x
        mb.fbox(fr, sx - 0.018, sx + 0.018, 0.10, 0.20, z0 + ft, z1 - ft, "alum")
    for ix in range(panes_x):
        sa = sc - hw + ft + iw * ix / panes_x + (0.018 if ix > 0 else 0.0)
        sb = sc - hw + ft + iw * (ix + 1) / panes_x - (0.018 if ix < panes_x - 1 else 0.0)
        for za, zb in [(z0 + ft, zm - 0.016), (zm + 0.016, z1 - ft)]:
            mb.quad(fr.pt(sa, 0.15, za), fr.pt(sb, 0.15, za), fr.pt(sb, 0.15, zb), fr.pt(sa, 0.15, zb), m_glass)

def _add_double_entry_door(mb, fr, sc, z0=0.0, z1=2.62, w=2.04, has_plaque=True):
    """Authentic LSPS West/East double light-gray half-glass aluminum doors in wide Indiana limestone portal (sv_02!)."""
    hw = 0.5 * w; st = 0.22; ft = 0.055
    mb.fbox(fr, sc - hw - st, sc + hw + st, -0.055, 0.08, z1, z1 + st, "limestone")
    mb.fbox(fr, sc - hw - st, sc - hw, -0.055, 0.08, z0, z1, "limestone")
    mb.fbox(fr, sc + hw, sc + hw + st, -0.055, 0.08, z0, z1, "limestone")
    mb.fbox(fr, sc - hw, sc + hw, -0.04, T_WALL + 0.02, z0, z0 + 0.04, "alum")
    # Frame + center mullion + lower solid gray door leaves (z0+0.04..z0+1.16) + upper glazed panels!
    mb.fbox(fr, sc - hw, sc - hw + ft, 0.08, 0.22, z0 + 0.04, z1, "door_gray")
    mb.fbox(fr, sc + hw - ft, sc + hw, 0.08, 0.22, z0 + 0.04, z1, "door_gray")
    mb.fbox(fr, sc - 0.032, sc + 0.032, 0.08, 0.22, z0 + 0.04, z1, "door_gray")
    mb.fbox(fr, sc - hw + ft, sc + hw - ft, 0.08, 0.22, z1 - 0.12, z1, "door_gray")
    mb.fbox(fr, sc - hw + ft, sc - 0.032, 0.10, 0.20, z0 + 0.04, z0 + 1.18, "door_gray")
    mb.fbox(fr, sc + 0.032, sc + hw - ft, 0.10, 0.20, z0 + 0.04, z0 + 1.18, "door_gray")
    # Horizontal chrome push bars + handles on both exterior & interior faces
    for side in (-1.0, 1.0):
        da, db = (sc - hw + 0.14, sc - 0.10) if side < 0 else (sc + 0.10, sc + hw - 0.14)
        mb.fbox(fr, da, db, 0.05, 0.10, z0 + 0.96, z0 + 1.02, "chrome")
        mb.fbox(fr, da, db, 0.20, 0.25, z0 + 0.96, z0 + 1.02, "chrome")
    # Clean upper door glass panes (strictly clear of lower panel & mullion -> 0 blocked glazing!)
    for sa, sb in [(sc - hw + ft + 0.02, sc - 0.04), (sc + 0.04, sc + hw - ft - 0.02)]:
        mb.quad(fr.pt(sa, 0.15, z0 + 1.20), fr.pt(sb, 0.15, z0 + 1.20),
                fr.pt(sb, 0.15, z1 - 0.14), fr.pt(sa, 0.15, z1 - 0.14), "glass")
    # Centered black-metal box wall lantern above doorway (sv_02!)
    mb.fbox(fr, sc - 0.12, sc + 0.12, -0.14, -0.02, z1 + st + 0.04, z1 + st + 0.28, "iron")
    mb.fbox(fr, sc - 0.08, sc + 0.08, -0.15, -0.13, z1 + st + 0.08, z1 + st + 0.24, "lamp_glow")
    if has_plaque:
        uv01 = [(0, 0), (1, 0), (1, 1), (0, 1)]
        mb.fbox(fr, sc + hw + 0.36, sc + hw + 1.12, -0.03, 0.01, z0 + 1.48, z0 + 1.98, "galv")
        mb.quad(fr.pt(sc + hw + 0.38, -0.034, z0 + 1.50), fr.pt(sc + hw + 1.10, -0.034, z0 + 1.50),
                fr.pt(sc + hw + 1.10, -0.034, z0 + 1.96), fr.pt(sc + hw + 0.38, -0.034, z0 + 1.96), "tex_plaque", uvs=uv01)

def build_exterior(mb):
    """Build 100% ground-truth 1950 Purdue LSPS 2-story red-brick & Indiana limestone lab exterior
    matching sv_01, sv_02, sv_04, 2023 6-in Indiana ortho & 2018 5-ft 3DEP LiDAR NDHM!
    """
    ms0, ms1, md0, md1 = W_MAIN
    ns0, ns1, nd0, nd1 = W_NLINK
    ss0, ss1, sd0, sd1 = W_SLINK
    uv01 = [(0, 0), (1, 0), (1, 1), (0, 1)]

    # =========================================================================
    # 1. WEST MAIN ENTRY FACADE (s=-30.83, d=[3.72..-12.91], L=16.63m — 1:1 sv_02!, split 1F/2F bands!)
    # =========================================================================
    fr_w = _wfr(ms0, md1, ms0, md0)
    bays_w = (2.40, 6.25, 10.25, 14.05)  # exact 4-bay symmetrical rhythm from sv_02!
    h_w1 = [
        (bays_w[0] - 0.68, bays_w[0] + 0.68, 0.90, 2.85),
        (bays_w[1] - 1.02, bays_w[1] + 1.02, 0.00, 2.62),  # Bay #2 Main Double Entry Door!
        (bays_w[2] - 0.68, bays_w[2] + 0.68, 0.90, 2.85),
        (bays_w[3] - 0.68, bays_w[3] + 0.68, 0.90, 2.85),
    ]
    h_w2 = [(sc - 0.68, sc + 0.68, 4.62, 6.58) for sc in bays_w]
    mb.wall_holes(fr_w, 0.0, fr_w.L, 0.0, T_WALL, 0.0, Z_L2, h_w1, "brick", "plaster", "plaster")
    mb.wall_holes(fr_w, 0.0, fr_w.L, 0.0, T_WALL, Z_L2, Z_ROOF, h_w2, "brick", "plaster", "plaster")
    for idx, sc in enumerate(bays_w):
        if idx == 1:
            _add_double_entry_door(mb, fr_w, sc, z0=0.0, z1=2.62, w=2.04, has_plaque=True)
        else:
            _add_stone_framed_win(mb, fr_w, sc, 1.36, 0.90, 2.85, panes_x=1)
        _add_stone_framed_win(mb, fr_w, sc, 1.36, 4.62, 6.58, panes_x=1, is_louver=(idx == 3))
    # Official dark-slate "PLANT & PEST DIAGNOSTIC LABORATORY" wall sign between Bays #3 & #4 (exact sv_02!)
    mb.fbox(fr_w, 11.42, 12.88, -0.04, 0.01, 1.35, 2.18, "charcoal")
    mb.quad(fr_w.pt(11.45, -0.044, 1.38), fr_w.pt(12.85, -0.044, 1.38),
            fr_w.pt(12.85, -0.044, 2.15), fr_w.pt(11.45, -0.044, 2.15), "tex_ppdl", uvs=uv01)
    mb.fbox(fr_w, -0.04, fr_w.L + 0.04, -0.06, T_WALL + 0.02, Z_ROOF, Z_PARA, "limestone")

    # =========================================================================
    # 2. EAST LOADING & SERVICE FACADE (s=+30.98, d=[-12.91..3.72], L=16.63m, split 1F/2F bands!)
    # =========================================================================
    fr_e = _wfr(ms1, md0, ms1, md1)
    bays_e = (2.55, 6.35, 10.35, 14.20)
    h_e1 = [
        (bays_e[0] - 0.68, bays_e[0] + 0.68, 0.90, 2.85),
        (bays_e[1] - 1.02, bays_e[1] + 1.02, 0.00, 2.62),  # East double loading/service doors
        (bays_e[2] - 0.68, bays_e[2] + 0.68, 0.90, 2.85),
        (bays_e[3] - 0.68, bays_e[3] + 0.68, 0.90, 2.85),
    ]
    h_e2 = [(sc - 0.68, sc + 0.68, 4.62, 6.58) for sc in bays_e]
    mb.wall_holes(fr_e, 0.0, fr_e.L, 0.0, T_WALL, 0.0, Z_L2, h_e1, "brick", "plaster", "plaster")
    mb.wall_holes(fr_e, 0.0, fr_e.L, 0.0, T_WALL, Z_L2, Z_ROOF, h_e2, "brick", "plaster", "plaster")
    for idx, sc in enumerate(bays_e):
        if idx == 1:
            _add_double_entry_door(mb, fr_e, sc, z0=0.0, z1=2.62, w=2.04, has_plaque=False)
        else:
            _add_stone_framed_win(mb, fr_e, sc, 1.36, 0.90, 2.85, panes_x=1)
        _add_stone_framed_win(mb, fr_e, sc, 1.36, 4.62, 6.58, panes_x=1, is_louver=(idx == 0))
    mb.fbox(fr_e, -0.04, fr_e.L + 0.04, -0.06, T_WALL + 0.02, Z_ROOF, Z_PARA, "limestone")

    # =========================================================================
    # 3. NORTH LONG ELEVATION (d=+3.72, 61.81m — Continuous Ribbon Windows 1:1 sv_01/sv_04!)
    # =========================================================================
    fr_n = _wfr(ms1, md1, ms0, md1)  # s_loc=0 is s=+30.98, s_loc=61.81 is s=-30.83; NLink=[30.56..33.98]
    n_east_scs = (3.4, 8.2, 13.0, 17.8, 22.6, 27.4)
    n_west_scs = (37.2, 42.0, 46.8, 51.6, 56.4)
    bw_r = 4.10
    h_ne = [(sc - 0.5*bw_r, sc + 0.5*bw_r, za, zb) for sc in n_east_scs for za, zb in [(1.05, 2.85), (4.75, 6.55)]]
    h_nw = [(sc - 0.5*bw_r, sc + 0.5*bw_r, za, zb) for sc in n_west_scs for za, zb in [(1.05, 2.85), (4.75, 6.55)]]
    mb.wall_holes(fr_n, T_WALL, 30.56, 0.0, T_WALL, 0.0, Z_ROOF, h_ne, "brick", "plaster", "plaster")
    mb.wall_holes(fr_n, 33.98, fr_n.L - T_WALL, 0.0, T_WALL, 0.0, Z_ROOF, h_nw, "brick", "plaster", "plaster")
    for sc in n_east_scs + n_west_scs:
        # Frosted glass on 1F/2F restroom bay (s_loc=27.4 -> s=+3.58)
        mg = "glass_frost" if abs(sc - 27.4) < 0.2 else "glass"
        _add_ribbon_bank(mb, fr_n, sc, bw_r, 1.05, 2.85, panes_x=4, m_glass=mg)
        _add_ribbon_bank(mb, fr_n, sc, bw_r, 4.75, 6.55, panes_x=4, m_glass=mg)
    # Continuous pale Indiana limestone ribbon sill & lintel bands + roof coping!
    for seg_a, seg_b in [(0.0, 30.56), (33.98, fr_n.L)]:
        for za, zb in [(0.91, 1.05), (2.85, 2.98), (4.61, 4.75), (6.55, 6.68)]:
            mb.fbox(fr_n, seg_a + 0.30, seg_b - 0.30, -0.05, 0.05, za, zb, "limestone")
        mb.fbox(fr_n, seg_a, seg_b, -0.06, T_WALL + 0.02, Z_ROOF, Z_PARA, "limestone")

    # =========================================================================
    # 4. SOUTH LONG ELEVATION (d=-12.91, 61.81m — Ribbon Windows + South Greenhouse Link!)
    # =========================================================================
    fr_s = _wfr(ms0, md0, ms1, md0)  # s_loc=0 is s=-30.83, s_loc=61.81 is s=+30.98; SLink=[27.17..31.39]
    s_west_scs = (4.6, 9.4, 14.2, 19.0, 23.8)
    s_east_scs = (34.6, 39.4, 44.2, 49.0, 53.8, 58.2)
    h_s1 = [(sc - 0.5*bw_r, sc + 0.5*bw_r, 1.05, 2.85) for sc in s_west_scs + s_east_scs]
    h_s1.append((27.51, 31.05, 0.0, 3.20))  # Open passage into South 1-story Greenhouse Link!
    h_s2 = [(sc - 0.5*bw_r, sc + 0.5*bw_r, 4.75, 6.55) for sc in s_west_scs + (29.2,) + s_east_scs]
    mb.wall_holes(fr_s, T_WALL, fr_s.L - T_WALL, 0.0, T_WALL, 0.0, Z_ROOF, h_s1 + h_s2, "brick", "plaster", "plaster")
    for sc in s_west_scs + s_east_scs:
        _add_ribbon_bank(mb, fr_s, sc, bw_r, 1.05, 2.85, panes_x=4)
    for sc in s_west_scs + (29.2,) + s_east_scs:
        _add_ribbon_bank(mb, fr_s, sc, bw_r, 4.75, 6.55, panes_x=4)
    for za, zb in [(0.91, 1.05), (2.85, 2.98)]:
        mb.fbox(fr_s, 0.30, 27.10, -0.05, 0.05, za, zb, "limestone")
        mb.fbox(fr_s, 31.46, fr_s.L - 0.30, -0.05, 0.05, za, zb, "limestone")
    for za, zb in [(4.61, 4.75), (6.55, 6.68)]:
        mb.fbox(fr_s, 0.30, fr_s.L - 0.30, -0.05, 0.05, za, zb, "limestone")
    mb.fbox(fr_s, 0.0, fr_s.L, -0.06, T_WALL + 0.02, Z_ROOF, Z_PARA, "limestone")

    # =========================================================================
    # 5. 2-STORY NORTH LILLY HALL CONNECTOR (W_NLINK: Z=0..8.38m, LiDAR p50=8.42m!)
    # =========================================================================
    fr_nlw = _wfr(ns0, nd1, ns0, nd0)  # West face of North Link (L=14.12m)
    fr_nle = _wfr(ns1, nd0, ns1, nd1)  # East face of North Link (L=14.12m)
    nl_scs = (3.2, 7.0, 10.8)
    h_nl = [(sc - 0.62, sc + 0.62, za, zb) for sc in nl_scs for za, zb in [(1.05, 2.75), (4.75, 6.45)]]
    mb.wall_holes(fr_nlw, 0.0, fr_nlw.L, 0.0, T_WALL, 0.0, Z_NLINK - 0.22, h_nl, "brick", "plaster", "plaster")
    mb.wall_holes(fr_nle, 0.0, fr_nle.L, 0.0, T_WALL, 0.0, Z_NLINK - 0.22, h_nl, "brick", "plaster", "plaster")
    for fr_side in (fr_nlw, fr_nle):
        for sc in nl_scs:
            _add_stone_framed_win(mb, fr_side, sc, 1.24, 1.05, 2.75, panes_x=1)
            _add_stone_framed_win(mb, fr_side, sc, 1.24, 4.75, 6.45, panes_x=1)
    # North end closure meeting Lilly Hall (brick outside, plaster inside, glazed 1F & 2F connector doors!)
    fr_nln = _wfr(ns1, nd1, ns0, nd1)
    mb.wall_holes(fr_nln, T_WALL, fr_nln.L - T_WALL, 0.0, T_WALL, 0.0, Z_L2, [(0.75, 2.67, 0.0, 2.50)], "brick", "plaster", "plaster")
    mb.wall_holes(fr_nln, T_WALL, fr_nln.L - T_WALL, 0.0, T_WALL, Z_L2, Z_NLINK - 0.22, [(0.75, 2.67, Z_L2, Z_L2 + 2.50)], "brick", "plaster", "plaster")
    _add_double_entry_door(mb, fr_nln, 1.71, z0=0.0, z1=2.50, w=1.92, has_plaque=False)
    _add_double_entry_door(mb, fr_nln, 1.71, z0=Z_L2, z1=Z_L2 + 2.50, w=1.92, has_plaque=False)
    mb.box(ns0 - 0.05, ns1 + 0.05, nd0, nd1 + 0.05, Z_NLINK - 0.22, Z_NLINK, "limestone")
    mb.box(ns0 + 0.28, ns1 - 0.28, nd0 + 0.28, nd1 - 0.28, Z_NLINK - 0.42, Z_NLINK - 0.24, "tpo_roof")

    # =========================================================================
    # 6. 1-STORY SOUTH GREENHOUSE HEADHOUSE LINK (W_SLINK: Z=0..3.64m, LiDAR p50=3.61m!)
    # =========================================================================
    fr_slw = _wfr(ss0, sd1, ss0, sd0)  # L=4.88m
    fr_sle = _wfr(ss1, sd0, ss1, sd1)
    h_sl = [(0.65, 4.23, 0.95, 2.90)]
    mb.wall_holes(fr_slw, 0.0, fr_slw.L, 0.0, T_WALL, 0.0, Z_SLINK - 0.18, h_sl, "brick", "plaster", "plaster")
    mb.wall_holes(fr_sle, 0.0, fr_sle.L, 0.0, T_WALL, 0.0, Z_SLINK - 0.18, h_sl, "brick", "plaster", "plaster")
    for fr_side in (fr_slw, fr_sle):
        _add_ribbon_bank(mb, fr_side, 2.44, 3.58, 0.95, 2.90, panes_x=3)
    # South end closure meeting Life Science Ranges Greenhouses (brick outside, plaster inside, glazed double doors -> 0 raw brick indoors!)
    fr_sls = _wfr(ss0, sd0, ss1, sd0)
    mb.wall_holes(fr_sls, T_WALL, fr_sls.L - T_WALL, 0.0, T_WALL, 0.0, Z_SLINK - 0.18, [(1.15, 3.07, 0.0, 2.50)], "brick", "plaster", "plaster")
    _add_double_entry_door(mb, fr_sls, 2.11, z0=0.0, z1=2.50, w=1.92, has_plaque=False)
    mb.box(ss0 - 0.05, ss1 + 0.05, sd0 - 0.05, sd1, Z_SLINK - 0.18, Z_SLINK, "limestone")
    mb.box(ss0 + 0.28, ss1 - 0.28, sd0 + 0.28, sd1 - 0.28, Z_SLINK - 0.34, Z_SLINK - 0.20, "tpo_roof")

    # =========================================================================
    # 7. BRIGHT WHITE TPO FLAT ROOF, 14 GALVANIZED FUME-HOOD EXHAUST STACKS & 4 HATCHES!
    # =========================================================================
    mb.box(ms0 + 0.28, ms1 - 0.28, md0 + 0.28, md1 - 0.28, Z_ROOF - 0.18, Z_ROOF, "tpo_roof")
    # 14 tall cylindrical light-gray galvanized fume-hood exhaust stacks (exact 2023 ortho + sv_01/02 + LiDAR max=10.61m!)
    stacks = [
        (-24.8, -4.5, 2.72), (-21.2, -9.2, 2.65), (-19.5, -2.5, 2.40), (-13.2, -3.8, 2.75),
        ( -6.8, -5.5, 2.55), ( -3.2, -8.2, 2.70), (  1.8, -1.8, 2.60), (  2.4, -9.5, 2.82),
        (  4.8,-10.2, 2.35), (  7.2, -6.0, 2.65), ( 12.5, -7.5, 2.55), ( 18.2, -7.2, 2.45),
        ( 24.8, -3.5, 2.60), ( 26.2, -8.5, 2.40),
    ]
    for sx, sy, sh in stacks:
        wx, wy = A_FRM.xy(sx, sy)
        mb.box(sx - 0.42, sx + 0.42, sy - 0.42, sy + 0.42, Z_ROOF, Z_ROOF + 0.36, "galv")
        mb.cyl_z(wx, wy, Z_ROOF + 0.36, Z_ROOF + sh - 0.35, 0.20, 0.19, segs=16, mk="galv")
        mb.cyl_z(wx, wy, Z_ROOF + sh - 0.35, Z_ROOF + sh, 0.19, 0.14, segs=16, mk="stainless")  # velocity discharge cone
    # 4 galvanized rooftop air-handler / skylight curbs + connecting duct runs (gis_footprint_overlay.jpg!)
    for cx, cy, cw, cd, ch in [
        (-28.0, -4.2, 1.50, 1.50, 0.62),
        (-23.2, -1.5, 1.35, 1.15, 0.52),
        (  1.8, -3.6, 2.10, 1.60, 0.85),
        ( 27.8, -4.5, 1.50, 1.50, 0.65),
    ]:
        mb.box(cx - 0.5*cw, cx + 0.5*cw, cy - 0.5*cd, cy + 0.5*cd, Z_ROOF, Z_ROOF + ch, "galv")
        mb.box(cx - 0.44*cw, cx + 0.44*cw, cy - 0.44*cd, cy + 0.44*cd, Z_ROOF + ch, Z_ROOF + ch + 0.06, "charcoal")
    # Below-grade basement outer concrete foundation wall (Z_B=-3.45..0.0, cleanly sealing Basement Seed Vault!)
    mb.box(ms0, ms0 + T_WALL, md0, md1, Z_B - 0.18, 0.0, "concrete")
    mb.box(ms1 - T_WALL, ms1, md0, md1, Z_B - 0.18, 0.0, "concrete")
    mb.box(ms0 + T_WALL, ms1 - T_WALL, md0, md0 + T_WALL, Z_B - 0.18, 0.0, "concrete")
    mb.box(ms0 + T_WALL, ms1 - T_WALL, md1 - T_WALL, md1, Z_B - 0.18, 0.0, "concrete")
