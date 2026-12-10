import math
from bchm_common import (
    B_FRM, Frame2D, Z_L2, Z_L2C, Z_L3, Z_L3C, add_area_light,
)
from bchm_interior_l1 import (
    add_floor_ceiling_slabs, add_partition, add_ada_restroom,
    add_switchback_stair, add_office_chair, add_laptop,
)
from bchm_props import add_led_troffer, add_safety_shower, add_conf_table_props

def _add_wet_lab_bench(mf, sx0, sx1, dy, z0, with_sink=True):
    """Black-epoxy molecular biochemistry island bench w/ reagent shelf, pipettor rack, 28-seg flasks & hollow stainless sink."""
    has_sk = with_sink and (sx1 - sx0) > 3.0
    sk0, sk1 = sx1 - 0.92, sx1 - 0.24
    if has_sk:
        mf.box(sx0, sx1, dy - 0.72, dy + 0.72, z0, z0 + 0.64, "oak_trim")
        mf.box(sx0, sk0, dy - 0.72, dy + 0.72, z0 + 0.64, z0 + 0.86, "oak_trim")
        mf.box(sk1, sx1, dy - 0.72, dy + 0.72, z0 + 0.64, z0 + 0.86, "oak_trim")
        mf.box(sk0, sk1, dy - 0.72, dy - 0.30, z0 + 0.64, z0 + 0.86, "oak_trim")
        mf.box(sk0, sk1, dy + 0.30, dy + 0.72, z0 + 0.64, z0 + 0.86, "oak_trim")
    else:
        mf.box(sx0, sx1, dy - 0.72, dy + 0.72, z0, z0 + 0.86, "oak_trim")
    # Shaker under-bench drawer fronts + brushed-stainless bar pulls!
    n_dr = max(3, int((sx1 - sx0) / 0.95))
    dw = (sx1 - sx0 - 0.16) / n_dr
    for i in range(n_dr):
        xa = sx0 + 0.08 + i * dw
        for side, p_s in [(-0.74, -0.76), (0.72, 0.74)]:
            mf.box(xa + 0.03, xa + dw - 0.03, dy + side, dy + side + 0.02, z0 + 0.10, z0 + 0.78, "walnut")
            mf.box(xa + 0.34 * dw, xa + 0.66 * dw, dy + p_s, dy + p_s + 0.02, z0 + 0.64, z0 + 0.67, "stainless")
    # Black chemical-resistant epoxy benchtop (split cleanly around hollow stainless sink if has_sk!)
    if has_sk:
        mf.box(sx0 - 0.05, sk0, dy - 0.76, dy + 0.76, z0 + 0.86, z0 + 0.92, "epoxy_blk")
        mf.box(sk1, sx1 + 0.05, dy - 0.76, dy + 0.76, z0 + 0.86, z0 + 0.92, "epoxy_blk")
        mf.box(sk0, sk1, dy - 0.76, dy - 0.30, z0 + 0.86, z0 + 0.92, "epoxy_blk")
        mf.box(sk0, sk1, dy + 0.30, dy + 0.76, z0 + 0.86, z0 + 0.92, "epoxy_blk")
        # True recessed hollow stainless lab sink + chrome gooseneck lab faucet!
        mf.box(sk0, sk1, dy - 0.30, dy + 0.30, z0 + 0.64, z0 + 0.68, "stainless")
        mf.box(sk0, sk0 + 0.04, dy - 0.30, dy + 0.30, z0 + 0.68, z0 + 0.92, "stainless")
        mf.box(sk1 - 0.04, sk1, dy - 0.30, dy + 0.30, z0 + 0.68, z0 + 0.92, "stainless")
        mf.box(sk0 + 0.04, sk1 - 0.04, dy - 0.30, dy - 0.26, z0 + 0.68, z0 + 0.92, "stainless")
        mf.box(sk0 + 0.04, sk1 - 0.04, dy + 0.26, dy + 0.30, z0 + 0.68, z0 + 0.92, "stainless")
        fx, fy = B_FRM.xy(sk0 - 0.06, dy)
        mf.cyl_z(fx, fy, z0 + 0.92, z0 + 1.24, 0.020, 0.016, segs=12, mk="chrome")
        mf.cyl_axis(B_FRM.pt(sk0 - 0.06, dy, z0 + 1.24), B_FRM.pt(sk0 + 0.16, dy, z0 + 1.18), 0.015, "chrome", segs=10)
    else:
        mf.box(sx0 - 0.05, sx1 + 0.05, dy - 0.76, dy + 0.76, z0 + 0.86, z0 + 0.92, "epoxy_blk")

    # Center elevated stainless & oak reagent riser shelf + flasks, beakers & analytical balance!
    rs1 = sx1 - (1.20 if with_sink else 0.35)
    for sx in (sx0 + 0.25, 0.5 * (sx0 + rs1), rs1 - 0.15):
        mf.box(sx - 0.03, sx + 0.03, dy - 0.03, dy + 0.03, z0 + 0.92, z0 + 1.32, "stainless")
        mf.box(sx - 0.03, sx + 0.03, dy - 0.03, dy + 0.03, z0 + 1.36, z0 + 1.66, "stainless")
    mf.box(sx0 + 0.12, rs1, dy - 0.24, dy + 0.24, z0 + 1.32, z0 + 1.36, "oak_trim")
    mf.box(sx0 + 0.12, rs1, dy - 0.24, dy + 0.24, z0 + 1.66, z0 + 1.70, "oak_trim")
    # Glassware, reagent bottles & micropipette stand along bench & riser (28-seg smooth cylinders!)
    n_items = max(4, int((rs1 - sx0) / 0.85))
    for k in range(n_items):
        ix = sx0 + 0.45 + k * ((rs1 - sx0 - 0.70) / max(1, n_items - 1))
        wx, wy = B_FRM.xy(ix, dy + (0.42 if k % 2 == 0 else -0.42))
        if k % 3 == 0:
            mf.cyl_z(wx, wy, z0 + 0.92, z0 + 1.16, 0.075, 0.024, segs=28, mk="glass")     # Erlenmeyer flask
        elif k % 3 == 1:
            mf.cyl_z(wx, wy, z0 + 0.92, z0 + 1.12, 0.062, 0.062, segs=28, mk="lab_blue")  # reagent bottle
        else:
            mf.box(ix - 0.15, ix + 0.15, dy - 0.52, dy - 0.24, z0 + 0.92, z0 + 1.10, "stainless") # balance
        # Top shelf reagent bottles
        rx, ry = B_FRM.xy(ix, dy)
        mf.cyl_z(rx, ry, z0 + 1.36, z0 + 1.56, 0.048, 0.040, segs=24, mk=("book_red" if k % 2 else "book_green"))

def _add_fume_hood(mf, sx, dy, z0, z1, face_dir="+E"):
    """Ducted glass-sash chemical fume hood with glowing recessed work light & safety sash."""
    w = 1.85; d = 0.92
    x0, x1 = (sx, sx + d) if face_dir == "+E" else (sx - d, sx)
    y0, y1 = dy - 0.5 * w, dy + 0.5 * w
    # Base chemical storage cabinet (yellow NFPA flammable cabinet on one side, steel on other!)
    mf.box(x0, x1, y0, dy - 0.03, z0, z0 + 0.88, "safety_yel")
    mf.box(x0, x1, dy + 0.03, y1, z0, z0 + 0.88, "charcoal")
    mf.box(x0 - 0.02, x1 + 0.02, y0 - 0.02, y1 + 0.02, z0 + 0.88, z0 + 0.94, "epoxy_blk")
    # Hood upper enclosure (non-overlapping back, left/right cheeks, canopy & exhaust duct to ceiling!)
    xb0, xb1 = (x0, x0 + 0.10) if face_dir == "+E" else (x1 - 0.10, x1)
    xf = x1 if face_dir == "+E" else x0
    mf.box(xb0, xb1, y0 + 0.12, y1 - 0.12, z0 + 0.94, z0 + 2.38, "plaster")
    mf.box(x0, x1, y0, y0 + 0.12, z0 + 0.94, z0 + 2.38, "charcoal")
    mf.box(x0, x1, y1 - 0.12, y1, z0 + 0.94, z0 + 2.38, "charcoal")
    mf.box(x0, x1, y0, y1, z0 + 2.38, z0 + 2.75, "charcoal")
    mf.box(x0 + 0.18, x1 - 0.18, dy - 0.28, dy + 0.28, z0 + 2.75, z1, "galv")  # exhaust duct
    # Glowing recessed work light + partially lowered tempered-glass safety sash!
    mf.box(x0 + 0.18, x1 - 0.18, y0 + 0.24, y1 - 0.24, z0 + 2.32, z0 + 2.38, "led_cool")
    xs0, xs1 = (xf - 0.06, xf - 0.03) if face_dir == "+E" else (xf + 0.03, xf + 0.06)
    mf.box(xs0, xs1, y0 + 0.12, y1 - 0.12, z0 + 1.58, z0 + 2.36, "glass")
    mf.box(xs0 - 0.02, xs1 + 0.02, y0 + 0.12, y1 - 0.12, z0 + 1.52, z0 + 1.58, "stainless")
    # Erlenmeyer flasks inside the active hood!
    for oy in (-0.36, 0.0, 0.36):
        wx, wy = B_FRM.xy(0.5 * (x0 + x1), dy + oy)
        mf.cyl_z(wx, wy, z0 + 0.94, z0 + 1.22, 0.08, 0.025, segs=24, mk="glass")

def _add_bookcase_stocked(mf, fr, s0, s1, d0, d1, z0, h=2.18, face_dir="+D"):
    """Open-front walnut departmental biochemistry journal bookcase stocked with colorful volumes."""
    mf.fbox(fr, s0, s1, d0, d1, z0, z0 + 0.08, "walnut")
    mf.fbox(fr, s0, s0 + 0.06, d0, d1, z0 + 0.08, z0 + h - 0.06, "walnut")
    mf.fbox(fr, s1 - 0.06, s1, d0, d1, z0 + 0.08, z0 + h - 0.06, "walnut")
    mf.fbox(fr, s0, s1, d0, d1, z0 + h - 0.06, z0 + h, "walnut")
    if face_dir == "+D":
        mf.fbox(fr, s0 + 0.06, s1 - 0.06, d0, d0 + 0.04, z0 + 0.08, z0 + h - 0.06, "walnut")
        db0, db1 = d0 + 0.05, d1 - 0.04
    else:
        mf.fbox(fr, s0 + 0.06, s1 - 0.06, d1 - 0.04, d1, z0 + 0.08, z0 + h - 0.06, "walnut")
        db0, db1 = d0 + 0.04, d1 - 0.05
    b_mats = ("book_red", "navy", "book_green", "gold", "walnut", "lab_blue")
    for sh in range(5):
        zs = z0 + 0.10 + sh * 0.40
        if sh > 0:
            mf.fbox(fr, s0 + 0.06, s1 - 0.06, d0 + 0.04, d1 - 0.02, zs - 0.03, zs, "walnut")
        cur = s0 + 0.10; idx = sh * 7
        while cur < s1 - 0.20:
            bw = 0.055 + (idx % 3) * 0.016
            bh = 0.25 + (idx % 4) * 0.024
            mf.fbox(fr, cur, min(s1 - 0.10, cur + bw), db0, db1, zs, zs + bh, b_mats[idx % len(b_mats)])
            cur += bw + 0.012; idx += 1

def _add_bankers_lamp(mf, bx, by, z0):
    """Classic emerald-green glass shade & brass stem library bankers lamp."""
    wx, wy = B_FRM.xy(bx, by)
    mf.cyl_z(wx, wy, z0, z0 + 0.035, 0.09, 0.08, segs=18, mk="brass")
    mf.cyl_z(wx, wy, z0 + 0.035, z0 + 0.34, 0.014, 0.012, segs=12, mk="brass")
    mf.box(bx - 0.13, bx + 0.13, by - 0.075, by + 0.075, z0 + 0.31, z0 + 0.40, "banker_grn")

def build_interior_upper(ms, mf, lights_col, root):
    """Build Level 2 (Flagship Wet Research Labs, South Portico Biochemistry Library, 1981 Mass-Spec
    Proteomics Core, Stacked 2F ADA Restroom) & Level 3 (Undergraduate Teaching Lab, SE Thesis Defense
    Colloquium Boardroom, Graduate Computational Suite, Stacked 3F ADA Restroom)!
    """
    # =========================================================================
    # LEVEL 2 (Z = 5.65 .. 9.55m)
    # =========================================================================
    z0, z1 = Z_L2, Z_L2C
    add_floor_ceiling_slabs(ms, z0, z1, mk_en="lab_flr", mk_sh="oak_flr", mk_w81="lab_flr",
                            floor_stair_hole=True, ceil_stair_hole=True, include_annexes=False)
    add_switchback_stair(ms, mf, Z_L2, Z_L3)
    add_ada_restroom(ms, mf, z0, z1, lights_col, root, tag="L2")

    # Level 2 Corridor & Suite Partitions
    add_partition(ms, 10.20, 17.75, 10.20, 36.65, z0, z1, doors=[(4.0, 5.8), (12.5, 14.3)], mk="plaster")
    add_partition(ms, 12.80, -12.50, 12.80, 36.65, z0, z1, doors=[(15.5, 17.5), (34.0, 36.0), (43.5, 45.5)], mk="plaster")
    add_partition(ms, 12.80, 17.75, 22.52, 17.75, z0, z1, doors=(), mk="plaster")
    add_partition(ms, -11.65, -12.50, 21.75, -12.50, z0, z1, doors=[(15.5, 18.2), (26.0, 28.0)], mk="plaster")
    # Corridor partition separating 1981 Mass-Spec Core + seal West projecting stair shaft!
    add_partition(ms, -14.65, -21.20, -14.65, -7.40, z0, z1, doors=[(5.0, 7.8)], mk="plaster")
    add_partition(ms, -35.25, -15.60, -35.25, -12.10, z0, z1, doors=(), mk="plaster", base=False)
    # Cohesive warm oak floor finish across ENTIRE South Library (s=[3.98..21.75], d=[-22.25..-12.55])!
    ms.box(3.98, 21.75, -22.25, -12.56, z0, z0 + 0.010, "oak_flr")
    # Furnished L2 NW Faculty Research Offices (s=[4.2..9.8], d=[18.2..36.2])
    for dy in (22.5, 28.5, 33.5):
        mf.box(5.60, 7.60, dy - 0.45, dy + 0.45, z0 + 0.72, z0 + 0.77, "oak_trim")
        for ox in (5.70, 7.50):
            mf.box(ox - 0.04, ox + 0.04, dy - 0.38, dy + 0.38, z0, z0 + 0.72, "charcoal")
        add_office_chair(mf, 6.60, dy - 0.90, z0, yaw_deg=90.0, mk_seat="navy")

    # 2A. FLAGSHIP MOLECULAR BIOCHEMISTRY WET LAB (BCHM 218, East-North Wing s=[13.0..21.6], d=[18.2..36.2])
    for dy in (21.5, 26.8, 32.2):
        _add_wet_lab_bench(mf, 14.80, 20.60, dy, z0, with_sink=True)
        # Lab stools tucked cleanly beside benches
        for sx in (15.8, 17.6, 19.2):
            for oy in (-1.08, 1.08):
                wx, wy = B_FRM.xy(sx, dy + oy)
                mf.cyl_z(wx, wy, z0, z0 + 0.62, 0.028, 0.028, segs=12, mk="chrome")
                mf.cyl_z(wx, wy, z0 + 0.04, z0 + 0.07, 0.22, 0.22, segs=16, mk="chrome")
                mf.cyl_z(wx, wy, z0 + 0.62, z0 + 0.68, 0.19, 0.19, segs=18, mk="charcoal")
    # Twin Ducted Glass-Sash Chemical Fume Hoods along West Interior Partition (s=12.92)
    _add_fume_hood(mf, 12.92, 23.6, z0, z1, face_dir="+E")
    _add_fume_hood(mf, 12.92, 29.4, z0, z1, face_dir="+E")
    # BCHM 218 Whiteboard + NFPA Safety Poster on South Lab Partition (d=17.85)
    fr_wb = Frame2D(B_FRM.xy(13.6, 17.86), B_FRM.xy(21.4, 17.86))
    mf.art_panel(fr_wb, 0.8, 4.4, 0.0, 0.05, z0 + 1.15, z0 + 2.48, "+D", "tex_wb", "stainless")
    mf.art_panel(fr_wb, 5.2, 6.9, 0.0, 0.05, z0 + 1.25, z0 + 2.45, "+D", "tex_safety", "charcoal")
    # Proper OSHA Green Emergency Safety Shower & Visible Linear Ceiling LED Troffers
    add_safety_shower(mf, 13.25, 34.4, z0, arm_dir="+E")
    for dy in (21.5, 26.8, 32.2):
        add_led_troffer(mf, 17.6, dy, z1, w=2.40, h=0.46)
    for dy in (22.0, 29.5):
        wx, wy = B_FRM.xy(17.4, dy)
        add_area_light(f"Light_WetLab2_{int(dy)}", lights_col, root, wx, wy, z1 - 0.14, 4.4, 3.0, 420.0, (0.96, 0.98, 1.0))

    # 2B. SECOND RESEARCH LAB (East-Center Wing s=[13.0..22.2], d=[-12.0..17.2])
    for dy in (-7.2, -1.5, 4.5, 10.5):
        _add_wet_lab_bench(mf, 14.80, 20.60, dy, z0, with_sink=(dy > 0))
    _add_fume_hood(mf, 12.92, 1.5, z0, z1, face_dir="+E")
    for dy in (-4.0, 7.5):
        wx, wy = B_FRM.xy(17.8, dy)
        add_area_light(f"Light_WetLab2B_{int(abs(dy))}", lights_col, root, wx, wy, z1 - 0.14, 4.0, 2.8, 360.0, (0.96, 0.98, 1.0))

    # 2C. SOUTH PORTICO DEPARTMENTAL BIOCHEMISTRY LIBRARY & GRAD STUDY COMMONS (s=[-11.4..12.4], d=[-25.4..-12.7])
    # Open-front stocked walnut journal bookcases cleanly CLEAR of North corridor doorway (s_loc=[5.05..7.75])!
    fr_bk = Frame2D(B_FRM.xy(11.6, -12.66), B_FRM.xy(-10.8, -12.66))
    for sa, sb in [(0.4, 4.4), (8.3, 11.7), (15.2, 18.6), (19.0, 22.0)]:
        _add_bookcase_stocked(mf, fr_bk, sa, sb, 0.0, 0.44, z0, h=2.25, face_dir="+D")
    # Framed Purdue Ag Mall Painting cleanly centered between bookcases
    mf.art_panel(fr_bk, 12.1, 14.8, 0.0, 0.05, z0 + 1.25, z0 + 2.48, "+D", "tex_purdue", "walnut")
    # Warm Heritage Brass & Opal-Glass Pendant Chandeliers down the 2F Library + Interior Oak Baseboards!
    for sx, sy in [(-6.2, -17.6), (0.0, -17.6), (6.0, -17.6)]:
        wx, wy = B_FRM.xy(sx, sy)
        mf.cyl_z(wx, wy, z1 - 0.85, z1 - 0.01, 0.020, 0.020, segs=12, mk="brass")
        mf.uv_sphere(wx, wy, z1 - 0.95, 0.22, "lamp_glow", segs=18, rings=10)
    ms.box(-11.65, 0.16, -22.26, -22.22, z0 + 0.01, z0 + 0.13, "oak_trim")
    ms.box(10.14, 21.74, -22.26, -22.22, z0 + 0.01, z0 + 0.13, "oak_trim")
    # L2 Central Landing Study Bench & Side Table (plan_02 richness!)
    mf.box(5.60, 8.60, -2.80, -2.05, z0 + 0.44, z0 + 0.50, "oak_trim")
    for ox in (5.80, 8.40):
        mf.box(ox - 0.06, ox + 0.06, -2.74, -2.11, z0, z0 + 0.44, "oak_trim")
    mf.box(5.60, 8.60, -8.80, -8.05, z0 + 0.44, z0 + 0.50, "oak_trim")
    for ox in (5.80, 8.40):
        mf.box(ox - 0.06, ox + 0.06, -8.74, -8.11, z0, z0 + 0.44, "oak_trim")
    # 3 Solid Oak Library Reading Tables w/ Emerald Bankers Lamps, PyMOL Laptops & Leather Chairs!
    for tx, ty in [(-6.2, -17.6), (5.1, -18.5), (5.1, -22.6)]:
        mf.box(tx - 1.55, tx + 1.55, ty - 0.72, ty + 0.72, z0 + 0.72, z0 + 0.78, "oak_trim")
        for dx in (-1.35, 1.35):
            for dy2 in (-0.56, 0.56):
                mf.box(tx + dx - 0.05, tx + dx + 0.05, ty + dy2 - 0.05, ty + dy2 + 0.05, z0, z0 + 0.72, "oak_trim")
        _add_bankers_lamp(mf, tx, ty, z0 + 0.78)
        add_laptop(mf, Frame2D(B_FRM.xy(tx - 0.85, ty - 0.25), B_FRM.xy(tx + 0.15, ty - 0.25)), 0.0, 0.0, z0 + 0.78)
        for ox in (-0.85, 0.85):
            add_office_chair(mf, tx + ox, ty - 1.18, z0, yaw_deg=90.0, mk_seat="leather")
            add_office_chair(mf, tx + ox, ty + 1.18, z0, yaw_deg=-90.0, mk_seat="leather")
    for sx, sy in [(-5.5, -17.5), (5.1, -19.5)]:
        wx, wy = B_FRM.xy(sx, sy)
        add_area_light(f"Light_Lib_{int(abs(sx))}", lights_col, root, wx, wy, z1 - 0.14, 4.0, 3.0, 340.0, (1.0, 0.94, 0.82))

    # 2D. 1981 WEST WING MASS-SPECTROMETRY & PROTEOMICS CORE (s=[-35.0..-14.9], d=[-22.6..-0.5])
    # 6 Articulated Orbitrap LC-MS/MS Islands w/ cabinet doors/pulls, sample inlet manifold, solvent rack, keyboard & LED troffers!
    for sx in (-31.0, -25.2, -19.4):
        for dy in (-17.0, -7.2):
            mf.box(sx - 1.76, sx + 1.76, dy - 0.84, dy + 0.84, z0, z0 + 0.10, "charcoal")
            mf.box(sx - 1.80, sx + 1.80, dy - 0.90, dy + 0.90, z0 + 0.10, z0 + 0.86, "charcoal")
            for px in (sx - 1.66, sx - 0.78, sx + 0.10, sx + 0.98):
                mf.box(px, px + 0.76, dy - 0.92, dy - 0.90, z0 + 0.16, z0 + 0.78, "bronze")
                mf.box(px + 0.24, px + 0.52, dy - 0.94, dy - 0.92, z0 + 0.66, z0 + 0.69, "stainless")
            mf.box(sx - 1.85, sx + 1.85, dy - 0.94, dy + 0.94, z0 + 0.86, z0 + 0.92, "epoxy_blk")
            # Detailed Orbitrap Mass Spectrometer chassis + inlet manifold + solvent bottles + status LEDs!
            mf.box(sx - 1.40, sx + 0.35, dy - 0.56, dy + 0.56, z0 + 0.92, z0 + 1.72, "stainless")
            mf.box(sx - 1.40, sx + 0.35, dy - 0.61, dy - 0.56, z0 + 1.38, z0 + 1.66, "lab_blue")
            mf.box(sx - 1.24, sx - 0.66, dy - 0.61, dy - 0.56, z0 + 1.00, z0 + 1.30, "charcoal")  # ion inlet bay
            mf.box(sx - 0.48, sx + 0.18, dy - 0.60, dy - 0.56, z0 + 1.18, z0 + 1.24, "led_cool")  # status strip
            for ox, mk_b in [(-1.0, "amber_liq"), (-0.7, "cobalt_liq"), (-0.4, "glass")]:
                bx, by = B_FRM.xy(sx + ox, dy)
                mf.cyl_z(bx, by, z0 + 1.72, z0 + 1.92, 0.048, 0.026, segs=18, mk=mk_b)
            # Live LC-MS/MS Spectrum Workstation Monitor + Keyboard + Mouse
            fr_m = Frame2D(B_FRM.xy(sx + 0.60, dy + 0.20), B_FRM.xy(sx + 1.55, dy + 0.20))
            mf.art_panel(fr_m, 0.05, 0.88, 0.0, 0.05, z0 + 1.08, z0 + 1.56, "-D", "tex_ms", "charcoal")
            mf.box(sx + 0.98, sx + 1.16, dy + 0.18, dy + 0.30, z0 + 0.92, z0 + 1.08, "charcoal")
            mf.box(sx + 0.72, sx + 1.28, dy - 0.52, dy - 0.30, z0 + 0.92, z0 + 0.945, "charcoal")  # keyboard
            mf.box(sx + 1.38, sx + 1.48, dy - 0.46, dy - 0.34, z0 + 0.92, z0 + 0.945, "stainless") # mouse
            add_office_chair(mf, sx + 1.05, dy - 1.38, z0, yaw_deg=90.0, mk_seat="navy")
            add_led_troffer(mf, sx, dy, z1, w=1.80, h=0.52)
    # Glass-Front Proteomics Compute Server Rack along West Wall (s=-34.9)
    for dy in (-14.5, -12.0, -9.5):
        mf.box(-35.05, -34.10, dy - 0.45, dy + 0.45, z0, z0 + 2.15, "charcoal")
        mf.box(-34.06, -34.03, dy - 0.38, dy + 0.38, z0 + 0.14, z0 + 2.02, "glass")
        for k in range(6):
            mf.box(-34.10, -34.065, dy - 0.30, dy + 0.30, z0 + 0.28 + k * 0.28, z0 + 0.33 + k * 0.28, "led_cool")
    for sx, sy in [(-28.0, -12.0), (-19.5, -12.0)]:
        wx, wy = B_FRM.xy(sx, sy)
        add_area_light(f"Light_MS_{int(abs(sx))}", lights_col, root, wx, wy, z1 - 0.14, 4.6, 4.0, 420.0, (0.96, 0.98, 1.0))

    # =========================================================================
    # LEVEL 3 (Z = 9.75 .. 12.65m)
    # =========================================================================
    z0, z1 = Z_L3, Z_L3C
    add_floor_ceiling_slabs(ms, z0, z1, mk_en="lab_flr", mk_sh="oak_flr", mk_w81="oak_flr",
                            floor_stair_hole=True, ceil_stair_hole=False, include_annexes=False)
    add_ada_restroom(ms, mf, z0, z1, lights_col, root, tag="L3")

    # Level 3 Partitions + cohesive warm oak floor finish in SE Thesis Boardroom + seal West stair shaft!
    add_partition(ms, 12.80, -12.50, 12.80, 36.65, z0, z1, doors=[(15.5, 17.5), (34.0, 36.0)], mk="plaster")
    add_partition(ms, 12.80, 17.75, 22.52, 17.75, z0, z1, doors=(), mk="plaster")
    add_partition(ms, -11.65, -12.50, 21.75, -12.50, z0, z1, doors=[(15.5, 18.2), (26.0, 28.0)], mk="plaster")
    add_partition(ms, 3.60, -22.25, 3.60, -12.50, z0, z1, doors=[(4.0, 5.6)], mk="plaster")
    add_partition(ms, -35.25, -15.60, -35.25, -12.10, z0, z1, doors=(), mk="plaster", base=False)
    ms.box(3.72, 21.75, -22.25, -12.58, z0, z0 + 0.010, "oak_flr")
    # L3 East-Center Prep/Research Lab benches + L3 South-West Seminar Suite & NW Offices (full 3F cutaway richness!)
    for dy in (-7.2, -1.0, 5.2, 11.4):
        _add_wet_lab_bench(mf, 14.80, 20.60, dy, z0, with_sink=(dy > 0))
    for tx, ty in [(-7.5, -17.5), (-1.5, -17.5)]:
        mf.box(tx - 1.40, tx + 1.40, ty - 0.65, ty + 0.65, z0 + 0.72, z0 + 0.77, "oak_trim")
        for ox in (-1.28, 1.28):
            mf.box(tx + ox - 0.04, tx + ox + 0.04, ty - 0.56, ty + 0.56, z0, z0 + 0.72, "charcoal")
        add_office_chair(mf, tx, ty - 1.08, z0, yaw_deg=90.0, mk_seat="navy")
        add_office_chair(mf, tx, ty + 1.08, z0, yaw_deg=-90.0, mk_seat="navy")
    for dy in (22.5, 28.5, 33.5):
        mf.box(5.60, 7.60, dy - 0.45, dy + 0.45, z0 + 0.72, z0 + 0.77, "oak_trim")
        for ox in (5.70, 7.50):
            mf.box(ox - 0.04, ox + 0.04, dy - 0.38, dy + 0.38, z0, z0 + 0.72, "charcoal")
        add_office_chair(mf, 6.60, dy - 0.90, z0, yaw_deg=90.0, mk_seat="navy")

    # 3A. UNDERGRADUATE BIOCHEMISTRY TEACHING LAB (North-East L3 Wing, s=[13.0..21.6], d=[18.2..36.2])
    for dy in (22.0, 27.5, 32.8):
        _add_wet_lab_bench(mf, 14.80, 20.60, dy, z0, with_sink=True)
    _add_fume_hood(mf, 12.92, 24.8, z0, z1, face_dir="+E")
    fr_wb3 = Frame2D(B_FRM.xy(13.6, 17.86), B_FRM.xy(21.4, 17.86))
    mf.art_panel(fr_wb3, 0.8, 4.4, 0.0, 0.05, z0 + 1.00, z0 + 2.25, "+D", "tex_wb", "stainless")
    mf.art_panel(fr_wb3, 5.2, 6.9, 0.0, 0.05, z0 + 1.05, z0 + 2.22, "+D", "tex_safety", "charcoal")
    wx, wy = B_FRM.xy(17.4, 27.5)
    add_area_light("Light_TeachLab3", lights_col, root, wx, wy, z1 - 0.12, 4.8, 4.0, 420.0, (0.96, 0.98, 1.0))

    # L3 Central Landing Study Benches (plan_03 richness!) & Oak Baseboard on South Boardroom Wall
    mf.box(5.60, 8.60, -2.80, -2.05, z0 + 0.44, z0 + 0.50, "oak_trim")
    for ox in (5.80, 8.40):
        mf.box(ox - 0.06, ox + 0.06, -2.74, -2.11, z0, z0 + 0.44, "oak_trim")
    ms.box(10.14, 21.74, -22.26, -22.22, z0 + 0.01, z0 + 0.13, "oak_trim")
    # 3B. SE THESIS DEFENSE COLLOQUIUM BOARDROOM (s=[4.0..21.5], d=[-22.1..-12.7])
    # 14-Seat Dressed Walnut Executive Boardroom Table + Beveled Leather Chairs + 4K Projection Display!
    mf.box(8.80, 17.20, -18.50, -16.10, z0 + 0.72, z0 + 0.79, "walnut")
    add_conf_table_props(mf, 8.80, 17.20, -17.30, z0 + 0.79, add_laptop)
    for sx in (10.0, 13.0, 16.0):
        mf.box(sx - 0.16, sx + 0.16, -17.75, -16.85, z0, z0 + 0.72, "walnut")
    for sx in (9.6, 11.2, 12.8, 14.4, 16.0):
        add_office_chair(mf, sx, -19.15, z0, yaw_deg=90.0, mk_seat="leather")
        add_office_chair(mf, sx, -15.45, z0, yaw_deg=-90.0, mk_seat="leather")
    add_office_chair(mf, 8.05, -17.30, z0, yaw_deg=0.0, mk_seat="leather")
    add_office_chair(mf, 17.95, -17.30, z0, yaw_deg=180.0, mk_seat="leather")
    # Linear Brass/LED Architectural Pendant above conference table
    mf.box(9.60, 16.40, -17.42, -17.18, z1 - 0.42, z1 - 0.34, "brass")
    mf.box(9.68, 16.32, -17.38, -17.22, z1 - 0.435, z1 - 0.42, "led_cool")
    for sx in (10.4, 15.6):
        px, py = B_FRM.xy(sx, -17.30)
        mf.cyl_z(px, py, z1 - 0.34, z1, 0.014, 0.014, segs=10, mk="brass")
    # 4K Thesis Defense Projection Screen on West Boardroom Wall (s=3.74) & Purdue Art on North Wall!
    fr_bd = Frame2D(B_FRM.xy(3.75, -14.10), B_FRM.xy(3.75, -20.50))
    mf.art_panel(fr_bd, 1.0, 5.4, 0.0, 0.06, z0 + 0.92, z0 + 2.38, "+D", "tex_lecture", "charcoal")
    fr_bn = Frame2D(B_FRM.xy(19.5, -12.66), B_FRM.xy(5.0, -12.66))
    mf.art_panel(fr_bn, 5.2, 8.8, 0.0, 0.05, z0 + 1.05, z0 + 2.30, "+D", "tex_purdue", "walnut")
    wx, wy = B_FRM.xy(13.0, -17.3)
    add_area_light("Light_Boardroom3", lights_col, root, wx, wy, z1 - 0.12, 5.6, 2.8, 380.0, (1.0, 0.95, 0.86))

    # 3C. GRADUATE COMPUTATIONAL BIOCHEMISTRY OFFICE SUITE (1981 West Wing L3, s=[-34.5..-15.5], d=[-22.0..-1.2])
    for sx in (-31.0, -25.0, -19.0):
        for dy in (-17.5, -11.5, -5.5):
            mf.box(sx - 0.95, sx + 0.95, dy - 0.45, dy + 0.45, z0 + 0.72, z0 + 0.77, "oak_trim")
            for ox in (-0.88, 0.88):
                mf.box(sx + ox - 0.04, sx + ox + 0.04, dy - 0.40, dy + 0.40, z0, z0 + 0.72, "charcoal")
            add_laptop(mf, Frame2D(B_FRM.xy(sx - 0.35, dy), B_FRM.xy(sx + 0.65, dy)), 0.0, 0.0, z0 + 0.77)
            add_office_chair(mf, sx, dy - 0.88, z0, yaw_deg=90.0, mk_seat="navy")
    wx, wy = B_FRM.xy(-25.0, -11.5)
    add_area_light("Light_Grad3", lights_col, root, wx, wy, z1 - 0.12, 5.0, 4.0, 380.0, (0.98, 0.97, 0.94))
