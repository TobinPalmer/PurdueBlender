import math
from du_common import (
    MeshBuilder, Frame2D, UPPER_INNER, STAIR_SLAB_POLY, offset_poly_inward,
    FW_S, FE_S, Z_F2, Z_EAVE, add_area_light,
)
from du_interior_f1 import _chandelier, _troffer, _drum_light, _chair, _sofa, _hollow_vanity, _toilet_stall

def _add_suite_furniture(furn, fr, s0, s1, d0, d1, z0, zc, flip_bed=False, art_mk="tex_purdue"):
    """100% furnished Brotherhood Bedroom Suite: beds, nightstands+lamps, articulated 4-drawer dressers, wall-clear desks+laptops+swivel chairs, art & ceiling drum!"""
    sm = 0.5 * (s0 + s1); dm = 0.5 * (d0 + d1)
    # Center navy/gold area rug
    furn.fbox(fr, s0 + 0.90, s1 - 0.90, d0 + 0.90, d1 - 0.90, z0 + 0.004, z0 + 0.018, "rug_navy")
    # Solid oak bed w/ 4 grounded corner legs, headboard, navy blanket & white pillows!
    b_d = (d0 + 0.95) if not flip_bed else (d1 - 0.95)
    furn.fbox(fr, s0 + 0.12, s0 + 0.22, b_d - 0.62, b_d + 0.62, z0 + 0.004, z0 + 1.12, "oak_trim")
    for lx in (s0 + 0.26, s0 + 2.06):
        for ly in (b_d - 0.54, b_d + 0.54):
            furn.fbox(fr, lx - 0.035, lx + 0.035, ly - 0.035, ly + 0.035, z0 + 0.004, z0 + 0.178, "oak_trim")
    furn.fbox(fr, s0 + 0.222, s0 + 2.12, b_d - 0.58, b_d + 0.58, z0 + 0.18, z0 + 0.36, "oak_trim")
    furn.fbox(fr, s0 + 0.24, s0 + 2.10, b_d - 0.56, b_d + 0.56, z0 + 0.362, z0 + 0.54, "linen")
    furn.fbox(fr, s0 + 0.72, s0 + 2.11, b_d - 0.57, b_d + 0.57, z0 + 0.542, z0 + 0.58, "du_blue")
    furn.fbox(fr, s0 + 0.28, s0 + 0.64, b_d - 0.44, b_d - 0.04, z0 + 0.542, z0 + 0.68, "linen")
    furn.fbox(fr, s0 + 0.28, s0 + 0.64, b_d + 0.04, b_d + 0.44, z0 + 0.542, z0 + 0.68, "linen")
    # Articulated Nightstand w/ 2 drawer fronts, brass pulls & glowing bedside lamp!
    nd = (b_d + 0.94) if not flip_bed else (b_d - 0.94)
    furn.fbox(fr, s0 + 0.14, s0 + 0.64, nd - 0.24, nd + 0.24, z0 + 0.004, z0 + 0.58, "oak_trim")
    for dz in (0.14, 0.36):
        furn.fbox(fr, s0 + 0.642, s0 + 0.66, nd - 0.20, nd + 0.20, z0 + dz, z0 + dz + 0.17, "walnut")
        furn.fbox(fr, s0 + 0.662, s0 + 0.68, nd - 0.05, nd + 0.05, z0 + dz + 0.07, z0 + dz + 0.10, "brass")
    lx, ly = fr.xy(s0 + 0.39, nd)
    furn.cyl_z(lx, ly, z0 + 0.582, z0 + 0.76, 0.06, 0.04, segs=10, mk="brass")
    furn.cyl_z(lx, ly, z0 + 0.762, z0 + 0.96, 0.14, 0.10, segs=12, mk="lamp_glow")
    # Articulated 4-Drawer Wardrobe/Dresser on right wall (s1 - 0.58..s1 - 0.12) w/ recessed drawer panels & brass pulls!
    wd = (d0 + 1.05) if not flip_bed else (d1 - 1.05)
    furn.fbox(fr, s1 - 0.58, s1 - 0.12, wd - 0.46, wd + 0.46, z0 + 0.004, z0 + 1.18, "walnut")
    furn.fbox(fr, s1 - 0.60, s1 - 0.10, wd - 0.48, wd + 0.48, z0 + 1.182, z0 + 1.22, "oak_trim")
    for di in range(4):
        zdr = z0 + 0.12 + di * 0.255
        furn.fbox(fr, s1 - 0.602, s1 - 0.582, wd - 0.41, wd + 0.41, zdr, zdr + 0.21, "oak_trim")
        furn.fbox(fr, s1 - 0.62, s1 - 0.604, wd - 0.08, wd + 0.08, zdr + 0.09, zdr + 0.12, "brass")
    # Wall-Clear Oak Study Desk + Open Brightspace Laptop + Spined Swivel Chair!
    dd = (d1 - 0.56) if not flip_bed else (d0 + 0.56)
    ds0, ds1 = sm - 0.65, sm + 0.65
    furn.fbox(fr, ds0, ds1, dd - 0.30, dd + 0.30, z0 + 0.70, z0 + 0.75, "oak_trim")
    furn.fbox(fr, ds0 + 0.04, ds0 + 0.38, dd - 0.28, dd + 0.28, z0 + 0.004, z0 + 0.698, "oak_trim")
    furn.fbox(fr, ds1 - 0.12, ds1 - 0.04, dd - 0.28, dd + 0.28, z0 + 0.004, z0 + 0.698, "oak_trim")
    # Open Brightspace Laptop (cleanly facing center of room!)
    furn.fbox(fr, sm - 0.18, sm + 0.18, dd - 0.12, dd + 0.10, z0 + 0.752, z0 + 0.768, "charcoal")
    s_d = (dd + 0.10) if not flip_bed else (dd - 0.10)
    furn.fbox(fr, sm - 0.18, sm + 0.18, s_d - 0.01, s_d + 0.01, z0 + 0.770, z0 + 1.00, "charcoal")
    uv01 = [(0, 0), (1, 0), (1, 1), (0, 1)]
    if not flip_bed:
        furn.quad(fr.pt(sm - 0.16, s_d - 0.014, z0 + 0.78), fr.pt(sm + 0.16, s_d - 0.014, z0 + 0.78),
                  fr.pt(sm + 0.16, s_d - 0.014, z0 + 0.98), fr.pt(sm - 0.16, s_d - 0.014, z0 + 0.98), "tex_laptop", uvs=uv01)
    else:
        furn.quad(fr.pt(sm + 0.16, s_d + 0.014, z0 + 0.78), fr.pt(sm - 0.16, s_d + 0.014, z0 + 0.78),
                  fr.pt(sm - 0.16, s_d + 0.014, z0 + 0.98), fr.pt(sm + 0.16, s_d + 0.014, z0 + 0.98), "tex_laptop", uvs=uv01)
    # Spined Swivel Chair w/ 5-star caster base + slim pneumatic cylinder (zero giant cone!)
    cd = (dd - 0.62) if not flip_bed else (dd + 0.62)
    cx, cy = fr.xy(sm, cd)
    furn.cyl_z(cx, cy, z0 + 0.06, z0 + 0.44, 0.028, 0.024, segs=10, mk="chrome")
    for sp_i in range(5):
        ang = 2 * math.pi * sp_i / 5.0
        px = cx + 0.24 * math.cos(ang); py = cy + 0.24 * math.sin(ang)
        furn.cyl_axis((cx, cy, z0 + 0.08), (px, py, z0 + 0.05), 0.016, "black_mat", segs=6)
        furn.cyl_z(px, py, z0 + 0.004, z0 + 0.05, 0.022, 0.022, segs=8, mk="black_mat")
    furn.fbox(fr, sm - 0.22, sm + 0.22, cd - 0.22, cd + 0.22, z0 + 0.442, z0 + 0.50, "navy_wall")
    bd_c = (cd - 0.22) if not flip_bed else (cd + 0.18)
    furn.fbox(fr, sm - 0.04, sm + 0.04, bd_c, bd_c + 0.04, z0 + 0.48, z0 + 0.86, "black_mat")
    furn.fbox(fr, sm - 0.21, sm + 0.21, bd_c - 0.01, bd_c + 0.05, z0 + 0.66, z0 + 0.94, "navy_wall")
    # Framed Wall Art on left wall above bed (facing +S into room!)
    p_art = Frame2D(fr.xy(s0 + 0.12, b_d + 0.55), fr.xy(s0 + 0.12, b_d - 0.55))
    furn.art_panel(p_art, 0.0, 1.10, 0.0, 0.036, z0 + 1.38, z0 + 2.20, "+D", art_mk, "walnut")
    # Visible flush-mount brass/opal ceiling drum light
    dcx, dcy = fr.xy(sm, dm)
    _drum_light(furn, dcx, dcy, zc, rad=0.22)

def _build_communal_bath(arch, furn, z0, zc, col, root, tag):
    """Stacked 4-wall subway-tiled Communal Brotherhood Bathroom (F2 & F3) w/ vanity, frosted North window, walk-in shower & open stall!"""
    arch.fbox(FW_S, 20.46, 24.34, 6.52, 10.34, z0 + 0.002, z0 + 0.008, "bath_floor")
    arch.fbox(FW_S, 20.46, 22.36, 10.30, 10.34, z0 + 0.01, z0 + 2.25, "subway_tile")
    arch.fbox(FW_S, 22.36, 23.44, 10.30, 10.34, z0 + 0.01, z0 + 1.16, "subway_tile")
    arch.fbox(FW_S, 23.44, 24.34, 10.30, 10.34, z0 + 0.01, z0 + 2.25, "subway_tile")
    # 2-sink hollow porcelain Shaker vanity along West front wall (facing +S into room — 100% visible alongside shower, frosted window & toilet!)
    fr_bv = Frame2D(FW_S.xy(20.52, 8.38), FW_S.xy(20.52, 6.62))
    _hollow_vanity(furn, fr_bv, 0.0, 1.74, 0.0, 0.56, z0 + 0.008, sinks=2, face="+D")
    furn.fbox(FW_S, 21.75, 22.15, 10.14, 10.28, z0 + 1.25, z0 + 1.72, "stainless")
    furn.fbox(FW_S, 21.76, 22.14, 9.94, 10.28, z0 + 0.008, z0 + 0.72, "stainless")
    furn.fbox(FW_S, 21.80, 22.10, 9.98, 10.24, z0 + 0.722, z0 + 0.75, "black_mat")
    # Walk-in Tiled Shower Stall in NW corner (s = 20.48..21.52, d = 8.58..10.28) w/ chrome showerhead & drawn curtain!
    furn.fbox(FW_S, 20.48, 21.52, 8.58, 8.66, z0 + 0.008, z0 + 0.16, "marble_flr")
    furn.fbox(FW_S, 21.48, 21.54, 8.58, 10.28, z0 + 0.008, z0 + 2.15, "subway_tile")
    furn.cyl_axis(FW_S.pt(20.50, 8.62, z0 + 2.02), FW_S.pt(21.46, 8.62, z0 + 2.02), 0.015, "chrome", segs=8)
    furn.fbox(FW_S, 20.52, 20.88, 8.60, 8.64, z0 + 0.24, z0 + 2.00, "linen")
    furn.cyl_axis(FW_S.pt(20.52, 9.48, z0 + 1.96), FW_S.pt(20.72, 9.48, z0 + 1.88), 0.014, "chrome", segs=8)
    sx, sy = FW_S.xy(20.74, 9.48)
    furn.cyl_z(sx, sy, z0 + 1.82, z0 + 1.88, 0.065, 0.025, segs=10, mk="chrome")
    _toilet_stall(furn, FW_S, 22.92, 24.32, 8.48, 10.28, z0 + 0.008, open_door=True)
    bx, by = FW_S.xy(22.40, 8.35)
    _drum_light(furn, bx, by, zc, rad=0.24)
    add_area_light(f"L_{tag}_Bath", col, root, bx, by, zc - 0.28, 1.6, 1.4, 105.0, color=(0.98, 0.99, 1.0))

def _build_floor_partitions(arch, fr, z0, zc, s_list, d_lo, d_hi, d_cor_lo, d_cor_hi, east_mode=False):
    """Build pier-aligned suite partitions + double-loaded corridor walls w/ continuous white baseboards."""
    def p_s(sc, da, db, holes=(), mkl="plaster", mkr="plaster"):
        pf = Frame2D(fr.xy(sc + 0.065, da), fr.xy(sc + 0.065, db))
        arch.wall_holes(pf, 0.0, db - da, 0.0, 0.13, z0 + 0.009, zc - 0.012, holes, mkr, mkl)
        arch.wall_holes(pf, 0.0, db - da, -0.014, -0.002, z0 + 0.009, z0 + 0.14, holes, "white_trim", "white_trim")
        arch.wall_holes(pf, 0.0, db - da, 0.132, 0.144, z0 + 0.009, z0 + 0.14, holes, "white_trim", "white_trim")
    def p_d(dc, sa, sb, holes=(), mks="plaster", mkn="plaster"):
        arch.wall_holes(fr, sa, sb, dc - 0.065, dc + 0.065, z0 + 0.009, zc - 0.012, holes, mks, mkn)
        arch.wall_holes(fr, sa, sb, dc - 0.079, dc - 0.067, z0 + 0.009, z0 + 0.14, holes, "white_trim", "white_trim")
        arch.wall_holes(fr, sa, sb, dc + 0.067, dc + 0.079, z0 + 0.009, z0 + 0.14, holes, "white_trim", "white_trim")
    return p_s, p_d

def build_interior_upper(mats, col, root):
    arch = MeshBuilder("DU_Int_Upper_Arch", mats)
    furn = MeshBuilder("DU_Int_Upper_Furn", mats)
    uv01 = [(0, 0), (1, 0), (1, 1), (0, 1)]

    # ==================== LEVEL 2 (Z0 = 3.58, ZC = 6.55) ====================
    Z2, Z2C = 3.58, Z_F2
    arch.prism(STAIR_SLAB_POLY, Z2 - 0.01, Z2, "oak_flr")
    arch.prism(STAIR_SLAB_POLY, Z2C - 0.01, Z2C + 0.12, "ceiling")
    furn.fbox(FW_S, 24.56, 28.75, 6.66, 6.76, Z2, Z2 + 0.96, "walnut")

    # West Wing 2F Corridor (d = 4.45..6.35) + 6 Furnished West Suites + Stacked 2F Communal Bath!
    ps2, pd2 = _build_floor_partitions(arch, FW_S, Z2, Z2C, [], 0.44, 10.34, 4.45, 6.35)
    pd2(4.45, 0.62, 23.50, holes=[(4.2, 5.2, Z2, Z2+2.28), (11.2, 12.2, Z2, Z2+2.28), (19.0, 20.0, Z2, Z2+2.28)])
    pd2(6.42, 0.62, 20.28, holes=[(4.2, 5.2, Z2, Z2+2.28), (11.2, 12.2, Z2, Z2+2.28), (16.8, 17.8, Z2, Z2+2.28)])
    pd2(6.42, 20.44, 24.34, holes=[(21.75, 22.75, Z2, Z2+2.28)], mks="plaster", mkn="subway_tile")
    for sc in (7.65, 15.48):
        ps2(sc, 0.44, 4.36)
    for sc in (7.65, 13.78):
        ps2(sc, 6.52, 10.34)
    ps2(20.36, 6.52, 10.34, mkl="plaster", mkr="subway_tile")
    ps2(24.44, 6.52, 10.34, mkl="subway_tile", mkr="plaster")
    furn.fbox(FW_S, 0.80, 24.20, 4.88, 5.92, Z2 + 0.004, Z2 + 0.016, "rug_navy")
    furn.fbox(FW_S, 0.90, 24.10, 4.98, 5.82, Z2 + 0.017, Z2 + 0.020, "rug_gold")
    # Crisp walnut door casings along 2F Corridor doorways!
    for dc_w, holes_c in [(4.45, [4.2, 11.2, 19.0]), (6.42, [4.2, 11.2, 16.8])]:
        for ds_a in holes_c:
            arch.fbox(FW_S, ds_a - 0.06, ds_a, dc_w - 0.09, dc_w + 0.09, Z2 + 0.006, Z2 + 2.34, "walnut")
            arch.fbox(FW_S, ds_a + 1.00, ds_a + 1.06, dc_w - 0.09, dc_w + 0.09, Z2 + 0.006, Z2 + 2.34, "walnut")
            arch.fbox(FW_S, ds_a - 0.06, ds_a + 1.06, dc_w - 0.09, dc_w + 0.09, Z2 + 2.28, Z2 + 2.36, "walnut")
    # Furnished 2F Central V-Apex Brotherhood Social Lounge (populates plan_02 central apex!)
    furn.fbox(FW_S, 24.2, 28.6, 1.8, 5.4, Z2 + 0.004, Z2 + 0.018, "rug_navy")
    _sofa(furn, FW_S, 26.4, 2.25, Z2 + 0.020, 2.15, 0.86, face="+D", mk="leather")
    _sofa(furn, FW_S, 26.4, 4.95, Z2 + 0.020, 2.15, 0.86, face="-D", mk="leather")
    furn.fbox(FW_S, 25.65, 27.15, 3.25, 3.95, Z2 + 0.42, Z2 + 0.48, "walnut")
    for sx in (25.75, 27.05):
        for dy in (3.35, 3.85):
            furn.fbox(FW_S, sx - 0.03, sx + 0.03, dy - 0.03, dy + 0.03, Z2 + 0.020, Z2 + 0.418, "brass")
    for cs in (3.5, 9.5, 15.5, 21.5):
        cx, cy = FW_S.xy(cs, 5.40); _drum_light(furn, cx, cy, Z2C, rad=0.20)
        add_area_light(f"L_F2_CorW_{int(cs)}", col, root, cx, cy, Z2C - 0.25, 1.8, 1.0, 75.0)
    arch.fbox(FW_S, 0.62, 23.50, 0.40, 0.42, Z2 + 0.006, Z2 + 0.14, "white_trim")
    arch.fbox(FW_S, 0.62, 20.26, 10.32, 10.34, Z2 + 0.006, Z2 + 0.14, "white_trim")
    for i, (sa, sb, da, db, flp, art) in enumerate([
        (0.66, 7.52, 0.44, 4.32, False, "tex_purdue"), (7.78, 15.36, 0.44, 4.32, False, "tex_crest"),
        (15.62, 23.42, 0.44, 4.32, False, "tex_purdue"), (0.66, 7.52, 6.54, 10.28, True, "tex_crest"),
        (7.78, 13.66, 6.54, 10.28, True, "tex_purdue"), (13.90, 20.24, 6.54, 10.28, True, "tex_crest"),
    ]):
        _add_suite_furniture(furn, FW_S, sa, sb, da, db, Z2, Z2C, flip_bed=flp, art_mk=art)
        cx, cy = FW_S.xy(0.5*(sa+sb), 0.5*(da+db))
        add_area_light(f"L_F2_Sw_{i}", col, root, cx, cy, Z2C - 0.28, 1.8, 1.5, 85.0)
    _build_communal_bath(arch, furn, Z2, Z2C, col, root, "F2")

    # East Wing 2F: SIGNATURE BAY-WINDOW CHAPTER STUDY LIBRARY (FE_S: s=3.60..11.65, d=0.44..4.40) + 4 Furnished East Suites!
    ps2e, pd2e = _build_floor_partitions(arch, FE_S, Z2, Z2C, [], 0.44, 10.50, 4.48, 6.38)
    pd2e(4.48, 0.55, 14.20, holes=[(1.6, 2.6, Z2, Z2+2.28), (6.8, 8.6, Z2, Z2+2.42), (12.6, 13.6, Z2, Z2+2.28)])
    pd2e(6.42, 0.55, 14.20, holes=[(2.8, 3.8, Z2, Z2+2.28), (9.8, 10.8, Z2, Z2+2.28)])
    ps2e(3.55, 0.44, 4.38); ps2e(11.72, 0.44, 4.38); ps2e(7.45, 6.52, 10.50)
    furn.fbox(FE_S, 0.65, 14.00, 4.92, 5.96, Z2 + 0.004, Z2 + 0.016, "rug_navy")
    arch.fbox(FE_S, 0.55, 6.54, 0.40, 0.42, Z2 + 0.006, Z2 + 0.14, "white_trim")
    arch.fbox(FE_S, 8.86, 14.20, 0.40, 0.42, Z2 + 0.006, Z2 + 0.14, "white_trim")
    arch.fbox(FE_S, 0.55, 14.20, 10.48, 10.50, Z2 + 0.006, Z2 + 0.14, "white_trim")

    # 2F East Bay-Window Academic Study Library!
    # Bench cabinet strictly inside room (d=0.38..0.92), cushion + pillows resting on cantilevered bay sill (Z=4.20..4.56 > 4.18 corbel!)
    furn.fbox(FE_S, 6.66, 8.74, 0.38, 0.92, Z2 + 0.004, 4.17, "oak_trim")
    furn.fbox(FE_S, 6.68, 8.72, -0.60, 0.90, 4.195, 4.30, "du_blue")
    for ps in (6.94, 7.70, 8.46):
        furn.fbox(FE_S, ps - 0.17, ps + 0.17, -0.56, -0.40, 4.302, 4.62, "du_gold")
    # Navy Library Rug, 2 Oak Study Tables w/ Stepped-Brass Deep-Emerald Bankers Lamps & Brightspace Laptops!
    furn.fbox(FE_S, 4.35, 10.95, 0.90, 3.85, Z2 + 0.004, Z2 + 0.018, "rug_navy")
    for ts in (5.65, 9.65):
        furn.fbox(FE_S, ts - 1.15, ts + 1.15, 1.85, 2.95, Z2 + 0.72, Z2 + 0.78, "oak_trim")
        for lx in (ts - 1.02, ts + 1.02):
            for ly in (1.96, 2.84):
                furn.fbox(FE_S, lx - 0.04, lx + 0.04, ly - 0.04, ly + 0.04, Z2 + 0.019, Z2 + 0.718, "walnut")
        for cs in (ts - 0.62, ts + 0.62):
            _chair(furn, FE_S, cs, 1.50, Z2 + 0.019, face="+D", mk_wood="walnut", mk_seat="leather")
            _chair(furn, FE_S, cs, 3.30, Z2 + 0.019, face="-D", mk_wood="walnut", mk_seat="leather")
        # Stepped-Brass Emerald Bankers Lamp in center of each table!
        blx, bly = FE_S.xy(ts, 2.40)
        furn.cyl_z(blx, bly, Z2 + 0.782, Z2 + 0.82, 0.09, 0.075, segs=12, mk="brass")
        furn.cyl_z(blx, bly, Z2 + 0.822, Z2 + 1.14, 0.016, 0.016, segs=8, mk="brass")
        furn.fbox(FE_S, ts - 0.14, ts + 0.14, 2.31, 2.49, Z2 + 1.10, Z2 + 1.20, "banker_grn")
        # Open Brightspace Laptop
        furn.fbox(FE_S, ts - 0.78, ts - 0.42, 2.02, 2.26, Z2 + 0.782, Z2 + 0.798, "charcoal")
        furn.fbox(FE_S, ts - 0.78, ts - 0.42, 2.25, 2.27, Z2 + 0.80, Z2 + 1.04, "charcoal")
        furn.quad(FE_S.pt(ts - 0.76, 2.245, Z2 + 0.81), FE_S.pt(ts - 0.44, 2.245, Z2 + 0.81),
                  FE_S.pt(ts - 0.44, 2.245, Z2 + 1.02), FE_S.pt(ts - 0.76, 2.245, Z2 + 1.02), "tex_laptop", uvs=uv01)
    # Open-Front Floor-to-Ceiling Walnut Stocked Bookcases on West (s=3.64) & East (s=11.24) Library Walls!
    b_mks = ["book_red", "du_blue", "book_gold", "book_green", "walnut"]
    for bs0, bs1, back_left in [(3.64, 4.02, True), (11.24, 11.62, False)]:
        bk0, bk1 = (bs0, bs0 + 0.04) if back_left else (bs1 - 0.04, bs1)
        sh0, sh1 = (bs0 + 0.042, bs1) if back_left else (bs0, bs1 - 0.042)
        furn.fbox(FE_S, bk0, bk1, 0.65, 4.10, Z2 + 0.006, Z2 + 2.55, "walnut")
        furn.fbox(FE_S, bs0, bs1, 0.65, 0.72, Z2 + 0.006, Z2 + 2.55, "walnut")
        furn.fbox(FE_S, bs0, bs1, 4.03, 4.10, Z2 + 0.006, Z2 + 2.55, "walnut")
        furn.fbox(FE_S, bs0, bs1, 0.65, 4.10, Z2 + 2.50, Z2 + 2.58, "walnut")
        for sh in range(5):
            zsh = Z2 + 0.35 + sh * 0.44
            furn.fbox(FE_S, sh0, sh1, 0.722, 4.028, zsh, zsh + 0.03, "oak_trim")
            for bi in range(18):
                bd0 = 0.78 + bi * 0.18
                bh = 0.24 + 0.05 * ((bi + sh) % 3)
                furn.fbox(FE_S, sh0 + 0.03, sh1 - 0.03, bd0, bd0 + 0.13, zsh + 0.032, zsh + 0.032 + bh, b_mks[(bi + sh) % 5])
    # Framed "DELTA UPSILON ACADEMIC STUDY CENTER" Whiteboard on North Library Wall (clear of double door!)
    furn.art_panel(FE_S, 4.15, 6.55, 4.35, 4.40, Z2 + 1.05, Z2 + 2.38, "-D", "tex_wb", "charcoal")
    furn.art_panel(FE_S, 8.85, 11.15, 4.35, 4.40, Z2 + 1.15, Z2 + 2.35, "-D", "tex_comp", "walnut")
    for ts in (5.65, 9.65):
        _troffer(furn, FE_S, ts, 2.40, Z2C)
        cx, cy = FE_S.xy(ts, 2.40)
        add_area_light(f"L_F2_Study_{int(ts)}", col, root, cx, cy, Z2C - 0.26, 2.0, 1.6, 115.0)
    # Furnish remaining 4 East 2F Suites!
    for i, (sa, sb, da, db, flp, art) in enumerate([
        (0.58, 3.44, 0.44, 4.34, False, "tex_crest"), (11.84, 14.18, 0.44, 4.34, False, "tex_purdue"),
        (0.58, 7.34, 6.54, 10.44, True, "tex_purdue"), (7.56, 14.18, 6.54, 10.44, True, "tex_crest"),
    ]):
        _add_suite_furniture(furn, FE_S, sa, sb, da, db, Z2, Z2C, flip_bed=flp, art_mk=art)
        cx, cy = FE_S.xy(0.5*(sa+sb), 0.5*(da+db))
        add_area_light(f"L_F2_Se_{i}", col, root, cx, cy, Z2C - 0.28, 1.8, 1.5, 85.0)

    # ==================== LEVEL 3 (Z0 = 6.68, ZC = 9.45 — 20cm below eave!) ====================
    Z3, Z3C = 6.68, Z_EAVE - 0.20
    arch.prism(STAIR_SLAB_POLY, Z3 - 0.01, Z3, "oak_flr")
    arch.fbox(FE_S, 2.66, 14.20, 0.44, 10.44, Z3 + 0.002, Z3 + 0.008, "walnut_flr")
    arch.prism(offset_poly_inward(UPPER_INNER, 0.055), Z3C, Z3C + 0.14, "ceiling")
    furn.fbox(FW_S, 24.56, 28.75, 6.66, 6.76, Z3, Z3 + 0.96, "walnut")

    # West Wing 3F: 6 Furnished Brotherhood Suites + Stacked 3F Communal Bathroom!
    ps3, pd3 = _build_floor_partitions(arch, FW_S, Z3, Z3C, [], 0.44, 10.34, 4.45, 6.35)
    pd3(4.45, 0.62, 23.50, holes=[(4.2, 5.2, Z3, Z3+2.28), (11.2, 12.2, Z3, Z3+2.28), (19.0, 20.0, Z3, Z3+2.28)])
    pd3(6.42, 0.62, 20.28, holes=[(4.2, 5.2, Z3, Z3+2.28), (11.2, 12.2, Z3, Z3+2.28), (16.8, 17.8, Z3, Z3+2.28)])
    pd3(6.42, 20.44, 24.34, holes=[(21.75, 22.75, Z3, Z3+2.28)], mks="plaster", mkn="subway_tile")
    for sc in (7.65, 15.48): ps3(sc, 0.44, 4.36)
    for sc in (7.65, 13.78): ps3(sc, 6.52, 10.34)
    ps3(20.36, 6.52, 10.34, mkl="plaster", mkr="subway_tile")
    ps3(24.44, 6.52, 10.34, mkl="subway_tile", mkr="plaster")
    furn.fbox(FW_S, 0.80, 24.20, 4.88, 5.92, Z3 + 0.004, Z3 + 0.016, "rug_navy")
    arch.fbox(FW_S, 0.62, 23.50, 0.40, 0.42, Z3 + 0.006, Z3 + 0.14, "white_trim")
    arch.fbox(FW_S, 0.62, 20.26, 10.32, 10.34, Z3 + 0.006, Z3 + 0.14, "white_trim")
    for cs in (3.5, 9.5, 15.5, 21.5):
        cx, cy = FW_S.xy(cs, 5.40); _drum_light(furn, cx, cy, Z3C, rad=0.20)
    for i, (sa, sb, da, db, flp, art) in enumerate([
        (0.66, 7.52, 0.44, 4.32, False, "tex_crest"), (7.78, 15.36, 0.44, 4.32, False, "tex_purdue"),
        (15.62, 23.42, 0.44, 4.32, False, "tex_crest"), (0.66, 7.52, 6.54, 10.28, True, "tex_purdue"),
        (7.78, 13.66, 6.54, 10.28, True, "tex_crest"), (13.90, 20.24, 6.54, 10.28, True, "tex_purdue"),
    ]):
        _add_suite_furniture(furn, FW_S, sa, sb, da, db, Z3, Z3C, flip_bed=flp, art_mk=art)
        cx, cy = FW_S.xy(0.5*(sa+sb), 0.5*(da+db))
        add_area_light(f"L_F3_Sw_{i}", col, root, cx, cy, Z3C - 0.28, 1.8, 1.5, 85.0)
    _build_communal_bath(arch, furn, Z3, Z3C, col, root, "F3")

    # East Wing 3F: GRAND FORMAL CHAPTER & RITUAL MEETING ROOM (FE_S: s = 2.66..14.20, d = 0.44..10.44!)
    ps3e, _ = _build_floor_partitions(arch, FE_S, Z3, Z3C, [], 0.44, 10.50, 4.48, 6.38)
    ps3e(2.55, 0.44, 10.50, holes=[(4.25, 6.55, Z3, Z3 + 2.48)])
    arch.fbox(FE_S, 2.68, 14.20, 0.40, 0.42, Z3 + 0.006, Z3 + 0.14, "white_trim")
    arch.fbox(FE_S, 2.68, 14.20, 10.44, 10.46, Z3 + 0.006, Z3 + 0.14, "white_trim")
    furn.fbox(FE_S, 2.90, 12.05, 4.65, 6.25, Z3 + 0.004, Z3 + 0.018, "rug_navy")
    furn.fbox(FE_S, 3.05, 11.90, 4.78, 6.12, Z3 + 0.019, Z3 + 0.023, "rug_gold")
    furn.fbox(FE_S, 12.15, 14.18, 2.40, 8.50, Z3 + 0.004, Z3 + 0.24, "oak_trim")
    furn.fbox(FE_S, 12.55, 13.15, 5.05, 5.85, Z3 + 0.242, Z3 + 1.38, "walnut")
    furn.fbox(FE_S, 12.49, 13.21, 4.98, 5.92, Z3 + 1.382, Z3 + 1.44, "oak_trim")
    # Furnished 3F Central V-Apex Executive Pre-Function Lounge (populates plan_03 central apex!)
    ex, ey = FW_S.xy(26.4, 3.65)
    furn.cyl_z(ex, ey, Z3 + 0.004, Z3 + 0.018, 2.15, 2.15, segs=24, mk="rug_navy")
    furn.cyl_z(ex, ey, Z3 + 0.019, Z3 + 0.023, 1.85, 1.85, segs=24, mk="rug_gold")
    furn.cyl_z(ex, ey, Z3 + 0.024, Z3 + 0.72, 0.22, 0.12, segs=12, mk="walnut")
    furn.cyl_z(ex, ey, Z3 + 0.722, Z3 + 0.78, 0.92, 0.92, segs=20, mk="walnut")
    for dx_c, dy_c, fc in [(0, -1.25, "+D"), (0, 1.25, "-D"), (-1.25, 0, "+S"), (1.25, 0, "-S")]:
        _chair(furn, FW_S, 26.4 + dx_c, 3.65 + dy_c, Z3 + 0.024, face=fc, mk_wood="walnut", mk_seat="leather")
    p_ch = Frame2D(FE_S.xy(14.18, 4.45), FE_S.xy(14.18, 6.45))
    furn.art_panel(p_ch, 0.0, 2.00, 0.0, 0.04, Z3 + 0.85, Z3 + 2.48, "+D", "tex_crest", "walnut")
    # Ceremonial American Flag (left/North) & Delta Upsilon Fraternity Flag (right/South) on Brass Spear-Finial Floor Stands!
    for fd, fmk in [(7.55, "tex_us_flag"), (3.35, "tex_du_flag")]:
        fx, fy = FE_S.xy(13.65, fd)
        furn.cyl_z(fx, fy, Z3 + 0.242, Z3 + 0.34, 0.20, 0.14, segs=12, mk="brass")
        furn.cyl_z(fx, fy, Z3 + 0.342, Z3 + 2.52, 0.024, 0.020, segs=10, mk="brass")
        furn.uv_sphere(fx, fy, Z3 + 2.58, 0.055, "du_gold", segs=8, rings=6)
        # Draped flag banner hanging forward from pole
        furn.quad(FE_S.pt(13.62, fd - 0.03, Z3 + 1.25), FE_S.pt(12.68, fd - 0.14, Z3 + 1.25),
                  FE_S.pt(12.68, fd - 0.14, Z3 + 2.42), FE_S.pt(13.62, fd - 0.03, Z3 + 2.42), fmk, uvs=uv01)
        furn.quad(FE_S.pt(12.68, fd + 0.14, Z3 + 1.25), FE_S.pt(13.62, fd + 0.03, Z3 + 1.25),
                  FE_S.pt(13.62, fd + 0.03, Z3 + 2.42), FE_S.pt(12.68, fd + 0.14, Z3 + 2.42), fmk, uvs=uv01)
    # 24 Symmetrical Chapter Chairs arranged in 4 rows flanking center aisle (facing +S toward Dais!)
    for row_i, rs in enumerate([4.40, 6.20, 8.00, 9.80]):
        for cd in (1.75, 2.75, 3.75, 7.15, 8.15, 9.15):
            _chair(furn, FE_S, rs, cd, Z3 + 0.004, face="+S", mk_wood="walnut", mk_seat="navy_wall")
    # 3 Warm Brass Chandeliers suspended cleanly from Z3C = 9.45m!
    for cs in (5.0, 8.5, 12.0):
        cx, cy = FE_S.xy(cs, 5.45)
        _chandelier(furn, cx, cy, Z3C, arms=6, drop=0.58)
        add_area_light(f"L_F3_Chapter_{int(cs)}", col, root, cx, cy, Z3C - 0.34, 2.2, 2.4, 130.0)

    return arch.to_object(col, root, recalc=False), furn.to_object(col, root, recalc=False)
