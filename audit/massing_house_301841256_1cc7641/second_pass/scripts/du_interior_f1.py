import math
from du_common import (
    MeshBuilder, Frame2D, INNER_VERTS, UPPER_INNER, FULL_SLAB_POLY, STAIR_SLAB_POLY, offset_poly_inward,
    FW_S, FW_N, FW_W, FE_S, FE_N, FE_E, FP_S, FC_S,
    Z_F1, add_area_light,
)

def _chandelier(mb, cx, cy, z_ceil, arms=6, drop=0.62):
    """Warm multi-arm brass chandelier with glowing opal shades."""
    mb.cyl_z(cx, cy, z_ceil - drop, z_ceil - 0.01, 0.018, 0.018, segs=8, mk="brass")
    mb.cyl_z(cx, cy, z_ceil - 0.04, z_ceil - 0.004, 0.14, 0.10, segs=12, mk="brass")
    mb.cyl_z(cx, cy, z_ceil - drop - 0.05, z_ceil - drop + 0.03, 0.08, 0.06, segs=10, mk="brass")
    r_arm = 0.34
    for i in range(arms):
        a = 2 * math.pi * i / arms
        ax, ay = cx + r_arm * math.cos(a), cy + r_arm * math.sin(a)
        mb.cyl_axis((cx, cy, z_ceil - drop), (ax, ay, z_ceil - drop + 0.04), 0.010, "brass", segs=6)
        mb.cyl_z(ax, ay, z_ceil - drop + 0.04, z_ceil - drop + 0.18, 0.065, 0.048, segs=10, mk="lamp_glow")

def _troffer(mb, fr, sc, dc, z_ceil, w=0.60, l=1.18):
    """Recessed architectural LED ceiling troffer."""
    mb.fbox(fr, sc - l*0.5, sc + l*0.5, dc - w*0.5, dc + w*0.5, z_ceil - 0.032, z_ceil - 0.004, "white_trim")
    mb.fbox(fr, sc - l*0.44, sc + l*0.44, dc - w*0.42, dc + w*0.42, z_ceil - 0.036, z_ceil - 0.033, "lamp_glow")

def _drum_light(mb, cx, cy, z_ceil, rad=0.22):
    mb.cyl_z(cx, cy, z_ceil - 0.035, z_ceil - 0.004, rad + 0.02, rad + 0.02, segs=14, mk="brass")
    mb.cyl_z(cx, cy, z_ceil - 0.10, z_ceil - 0.036, rad, rad * 0.92, segs=14, mk="lamp_glow")

def _bevel_box(mb, fr, s0, s1, d0, d1, z0, z1, r, mk):
    """Softly chamfered/beveled cushion or pillow prism along frame `fr` (eliminates harsh 90-deg flat blocks!)."""
    r = min(r, 0.25 * (s1 - s0), 0.25 * (d1 - d0), 0.35 * (z1 - z0))
    # Octagonal horizontal profile extruded across 3 Z-tiers (bottom inset, mid full, top inset)
    def ring(ins, z):
        a0, a1 = s0 + ins, s1 - ins; b0, b1 = d0 + ins, d1 - ins
        c = max(r * 0.65, 0.01)
        return [fr.pt(a0 + c, b0, z), fr.pt(a1 - c, b0, z), fr.pt(a1, b0 + c, z), fr.pt(a1, b1 - c, z),
                fr.pt(a1 - c, b1, z), fr.pt(a0 + c, b1, z), fr.pt(a0, b1 - c, z), fr.pt(a0, b0 + c, z)]
    r_b = ring(r, z0); r_m0 = ring(0.0, z0 + r); r_m1 = ring(0.0, z1 - r); r_t = ring(r, z1)
    mb.poly(list(reversed(r_b)), mk); mb.poly(r_t, mk)
    for ra, rb in [(r_b, r_m0), (r_m0, r_m1), (r_m1, r_t)]:
        for i in range(8):
            j = (i + 1) % 8
            mb.quad(ra[i], ra[j], rb[j], rb[i], mk)

def _tilted_pillow(mb, fr, sc, dc, z0, w=0.38, h=0.34, t=0.11, tilt_d=0.07, face="+D", mk="du_gold"):
    """Softly beveled leaning throw pillow (never a rigid vertical cube!)."""
    sgn = 1.0 if face == "+D" else -1.0
    # 2x4 front/back faces with pinched edges & backward lean
    hw, ht = 0.5 * w, 0.5 * t
    def q(ds, dd, dz): return fr.pt(sc + ds, dc + sgn * dd, z0 + dz)
    # Soft pillow profile: fuller in center, tapered edges, leaning back by tilt_d
    b0, b1 = q(-hw, -ht*0.4, 0.0), q(hw, -ht*0.4, 0.0)
    b2, b3 = q(hw, ht*0.4, 0.0), q(-hw, ht*0.4, 0.0)
    m0, m1 = q(-hw*1.04, -ht - tilt_d*0.45, h*0.5), q(hw*1.04, -ht - tilt_d*0.45, h*0.5)
    m2, m3 = q(hw*1.04, ht - tilt_d*0.45, h*0.5), q(-hw*1.04, ht - tilt_d*0.45, h*0.5)
    t0, t1 = q(-hw*0.92, -ht*0.35 - tilt_d, h), q(hw*0.92, -ht*0.35 - tilt_d, h)
    t2, t3 = q(hw*0.92, ht*0.35 - tilt_d, h), q(-hw*0.92, ht*0.35 - tilt_d, h)
    mb.quad(b3, b2, b1, b0, mk); mb.quad(t0, t1, t2, t3, mk)
    for ra, rb in [((b0,b1,b2,b3), (m0,m1,m2,m3)), ((m0,m1,m2,m3), (t0,t1,t2,t3))]:
        for i in range(4):
            j = (i + 1) % 4
            mb.quad(ra[i], ra[j], rb[j], rb[i], mk)

def _sofa(mb, fr, sc, dc, z0, length=2.15, depth=0.88, face="+D", mk="leather"):
    """Plush rolled-arm leather fraternity sofa with softly beveled cushions & leaning throw pillows!"""
    hs, hd = 0.5 * length, 0.5 * depth
    _bevel_box(mb, fr, sc - hs, sc + hs, dc - hd, dc + hd, z0 + 0.10, z0 + 0.40, 0.035, mk)
    for sx in (sc - hs + 0.10, sc + hs - 0.10):
        for dy in (dc - hd + 0.10, dc + hd - 0.10):
            mb.fbox(fr, sx - 0.04, sx + 0.04, dy - 0.04, dy + 0.04, z0, z0 + 0.098, "walnut")
    # Softly beveled backrest cushions & cylindrical rolled bolster arms!
    bd0, bd1 = (dc - hd, dc - hd + 0.23) if face == "+D" else (dc + hd - 0.23, dc + hd)
    _bevel_box(mb, fr, sc - hs + 0.18, sc + hs - 0.18, bd0, bd1, z0 + 0.40, z0 + 0.88, 0.055, mk)
    for ax0, ax1 in [(sc - hs, sc - hs + 0.17), (sc + hs - 0.17, sc + hs)]:
        mb.fbox(fr, ax0 + 0.02, ax1 - 0.02, dc - hd + 0.02, dc + hd - 0.02, z0 + 0.402, z0 + 0.60, mk)
        ac = 0.5 * (ax0 + ax1)
        mb.cyl_axis(fr.pt(ac, dc - hd + 0.02, z0 + 0.62), fr.pt(ac, dc + hd - 0.02, z0 + 0.62), 0.098, mk, segs=16)
    # 3 softly beveled plush seat cushions
    cw = (length - 0.38) / 3.0
    sd0, sd1 = (bd1 + 0.01, dc + hd - 0.01) if face == "+D" else (dc - hd + 0.01, bd0 - 0.01)
    for i in range(3):
        c0 = sc - hs + 0.19 + i * cw + 0.012
        _bevel_box(mb, fr, c0, c0 + cw - 0.024, sd0, sd1, z0 + 0.402, z0 + 0.535, 0.042, mk)
    # 2 soft angled accent throw pillows nestled in sofa corners!
    pd = (bd1 + 0.10) if face == "+D" else (bd0 - 0.10)
    _tilted_pillow(mb, fr, sc - hs + 0.42, pd, z0 + 0.536, w=0.38, h=0.34, t=0.12, tilt_d=0.07, face=face, mk="navy_wall")
    _tilted_pillow(mb, fr, sc + hs - 0.42, pd, z0 + 0.536, w=0.38, h=0.34, t=0.12, tilt_d=0.07, face=face, mk="du_gold")

def _chair(mb, fr, sc, dc, z0, face="+D", mk_wood="oak_trim", mk_seat="navy_wall"):
    mb.fbox(fr, sc - 0.23, sc + 0.23, dc - 0.23, dc + 0.23, z0 + 0.44, z0 + 0.49, mk_seat)
    for sx in (sc - 0.20, sc + 0.20):
        for dy in (dc - 0.20, dc + 0.20):
            mb.fbox(fr, sx - 0.022, sx + 0.022, dy - 0.022, dy + 0.022, z0, z0 + 0.438, mk_wood)
    if face == "+D":
        mb.fbox(fr, sc - 0.22, sc + 0.22, dc - 0.23, dc - 0.18, z0 + 0.492, z0 + 0.90, mk_wood)
    elif face == "-D":
        mb.fbox(fr, sc - 0.22, sc + 0.22, dc + 0.18, dc + 0.23, z0 + 0.492, z0 + 0.90, mk_wood)
    elif face == "+S":
        mb.fbox(fr, sc - 0.23, sc - 0.18, dc - 0.22, dc + 0.22, z0 + 0.492, z0 + 0.90, mk_wood)
    else:
        mb.fbox(fr, sc + 0.18, sc + 0.23, dc - 0.22, dc + 0.22, z0 + 0.492, z0 + 0.90, mk_wood)

def _hollow_vanity(mb, fr, s0, s1, d0, d1, z0, sinks=2, face="+D"):
    """Stone-topped vanity with Shaker doors, recessed HOLLOW porcelain sink basins, mirror & linear LED bar!"""
    mb.fbox(fr, s0, s1, d0, d1, z0, z0 + 0.80, "oak_trim")
    sp = (s1 - s0) / sinks
    # Articulated Shaker cabinet doors + brass pulls on front face!
    fd_p = (d1 + 0.002) if face == "+D" else (d0 - 0.018)
    fh_p = (d1 + 0.018) if face == "+D" else (d0 - 0.032)
    for i in range(sinks * 2):
        dw = (s1 - s0 - 0.08) / (sinks * 2)
        da = s0 + 0.04 + i * dw + 0.015; db = s0 + 0.04 + (i + 1) * dw - 0.015
        mb.fbox(fr, da, db, fd_p, fd_p + 0.015, z0 + 0.08, z0 + 0.72, "walnut")
        mb.fbox(fr, 0.5*(da+db) - 0.012, 0.5*(da+db) + 0.012, fh_p, fh_p + 0.014, z0 + 0.54, z0 + 0.66, "brass")
    bw, bd = 0.44, 0.34
    mb.fbox(fr, s0 - 0.02, s1 + 0.02, d0, d1 + 0.02, z0 + 0.802, z0 + 0.85, "marble_flr")
    for i in range(sinks):
        sc = s0 + (i + 0.5) * sp; dc = 0.5 * (d0 + d1)
        mb.fbox(fr, sc - bw*0.5, sc + bw*0.5, dc - bd*0.5, dc + bd*0.5, z0 + 0.852, z0 + 0.868, "porcelain")
        for a, b, c, d in [(sc - bw*0.5, sc + bw*0.5, dc - bd*0.5, dc - bd*0.5 + 0.045),
                           (sc - bw*0.5, sc + bw*0.5, dc + bd*0.5 - 0.045, dc + bd*0.5),
                           (sc - bw*0.5, sc - bw*0.5 + 0.045, dc - bd*0.5 + 0.046, dc + bd*0.5 - 0.046),
                           (sc + bw*0.5 - 0.045, sc + bw*0.5, dc - bd*0.5 + 0.046, dc + bd*0.5 - 0.046)]:
            mb.fbox(fr, a, b, c, d, z0 + 0.869, z0 + 0.935, "porcelain")
        fd = d0 + 0.07 if face == "+D" else d1 - 0.07
        fx, fy = fr.xy(sc, fd)
        mb.cyl_z(fx, fy, z0 + 0.852, z0 + 1.04, 0.015, 0.015, segs=8, mk="chrome")
        mb.cyl_axis(fr.pt(sc, fd, z0 + 1.03), fr.pt(sc, dc, z0 + 1.00), 0.013, "chrome", segs=8)
    md = d0 + 0.02 if face == "+D" else d1 - 0.05
    mb.fbox(fr, s0 + 0.06, s1 - 0.06, md, md + 0.032, z0 + 1.08, z0 + 2.02, "charcoal")
    m_face = md + 0.035 if face == "+D" else md - 0.003
    mb.fbox(fr, s0 + 0.10, s1 - 0.10, m_face, m_face + 0.008, z0 + 1.12, z0 + 1.98, "mirror")
    mb.fbox(fr, s0 + 0.14, s1 - 0.14, md, md + 0.065, z0 + 2.08, z0 + 2.15, "chrome")
    mb.fbox(fr, s0 + 0.18, s1 - 0.18, md + 0.02, md + 0.075, z0 + 2.05, z0 + 2.08, "lamp_glow")

def _toilet_stall(mb, fr, s0, s1, d0, d1, z0, open_door=True):
    """Royal-Blue pilastered restroom stall w/ sculpted 3D porcelain toilet & wall-mounted chrome ADA grab bar on subway tile!"""
    # Clean left Royal-Blue divider & front pilaster (NO redundant blue wall-cladding sheet on right subway-tiled wall!)
    mb.fbox(fr, s0, s0 + 0.045, d0 + 0.52, d1, z0 + 0.28, z0 + 1.96, "du_blue")
    mb.fbox(fr, s0, s0 + 0.06, d0 + 0.48, d0 + 0.56, z0, z0 + 2.04, "du_blue")
    sc = 0.5 * (s0 + s1)
    mb.fbox(fr, sc - 0.21, sc + 0.21, d1 - 0.24, d1 - 0.04, z0 + 0.42, z0 + 0.84, "porcelain")
    tx, ty = fr.xy(sc, d1 - 0.44)
    mb.cyl_z(tx, ty, z0, z0 + 0.34, 0.13, 0.16, segs=16, mk="porcelain")
    mb.cyl_z(tx, ty, z0 + 0.342, z0 + 0.43, 0.20, 0.22, segs=18, mk="porcelain")
    mb.cyl_z(tx, ty, z0 + 0.432, z0 + 0.455, 0.19, 0.19, segs=18, mk="white_trim")
    mb.cyl_axis(fr.pt(sc - 0.24, d1 - 0.18, z0 + 0.78), fr.pt(sc - 0.16, d1 - 0.18, z0 + 0.78), 0.012, "chrome", segs=8)
    # Chrome ADA grab bar + wall mounting flanges mounted directly onto right white subway-tiled wall!
    mb.cyl_axis(fr.pt(s1 - 0.075, d1 - 0.92, z0 + 0.86), fr.pt(s1 - 0.075, d1 - 0.14, z0 + 0.86), 0.019, "chrome", segs=10)
    for gd in (d1 - 0.90, d1 - 0.16):
        mb.cyl_axis(fr.pt(s1 - 0.075, gd, z0 + 0.86), fr.pt(s1 - 0.005, gd, z0 + 0.86), 0.018, "chrome", segs=8)

def _towel_and_bin(mb, fr, sc, dn, z0):
    """Brushed-stainless wall-mounted paper towel dispenser w/ dark bottom slot + open-chute stainless waste bin!"""
    # Brushed-stainless paper towel dispenser + recessed dark towel slot & white towel tip
    mb.fbox(fr, sc - 0.18, sc + 0.18, dn - 0.15, dn, z0 + 1.24, z0 + 1.72, "chrome")
    mb.fbox(fr, sc - 0.15, sc + 0.15, dn - 0.156, dn - 0.148, z0 + 1.28, z0 + 1.68, "stainless")
    mb.fbox(fr, sc - 0.13, sc + 0.13, dn - 0.14, dn - 0.06, z0 + 1.225, z0 + 1.242, "black_mat")
    mb.fbox(fr, sc - 0.10, sc + 0.10, dn - 0.12, dn - 0.10, z0 + 1.18, z0 + 1.226, "linen")
    # Open-chute brushed-stainless waste receptacle w/ recessed dark chute throat!
    mb.fbox(fr, sc - 0.19, sc + 0.19, dn - 0.34, dn - 0.02, z0 + 0.008, z0 + 0.68, "chrome")
    mb.fbox(fr, sc - 0.20, sc + 0.20, dn - 0.35, dn - 0.01, z0 + 0.682, z0 + 0.72, "stainless")
    mb.fbox(fr, sc - 0.14, sc + 0.14, dn - 0.28, dn - 0.08, z0 + 0.721, z0 + 0.735, "black_mat")

def build_interior_f1(mats, col, root):
    arch = MeshBuilder("DU_Int_F1_Arch", mats)
    furn = MeshBuilder("DU_Int_F1_Furn", mats)
    uv01 = [(0, 0), (1, 0), (1, 1), (0, 1)]
    Z0, ZC = 0.08, Z_F1  # 0.08m floor finish, 3.45m ceiling

    # 1. SEALED F1 FLOOR SLAB & F1/F2 CEILING SLAB (flush 5mm parallel along ALL walls -> ZERO grass/ceiling gaps!)
    flr_poly = FULL_SLAB_POLY
    def part_const_s(fr, s_c, d0, d1, holes=(), mk_l="plaster", mk_r="plaster"):
        pf = Frame2D(fr.xy(s_c + 0.07, d0), fr.xy(s_c + 0.07, d1))
        arch.wall_holes(pf, 0.0, d1 - d0, 0.0, 0.14, Z0 + 0.009, ZC - 0.012, holes, mk_r, mk_l)
        arch.wall_holes(pf, 0.0, d1 - d0, -0.014, -0.002, Z0 + 0.009, Z0 + 0.14, holes, "white_trim", "white_trim")
        arch.wall_holes(pf, 0.0, d1 - d0, 0.142, 0.154, Z0 + 0.009, Z0 + 0.14, holes, "white_trim", "white_trim")

    def part_const_d(fr, d_c, s0, s1, holes=(), mk_s="plaster", mk_n="plaster"):
        arch.wall_holes(fr, s0, s1, d_c - 0.07, d_c + 0.07, Z0 + 0.009, ZC - 0.012, holes, mk_s, mk_n)
        arch.wall_holes(fr, s0, s1, d_c - 0.084, d_c - 0.072, Z0 + 0.009, Z0 + 0.14, holes, "white_trim", "white_trim")
        arch.wall_holes(fr, s0, s1, d_c + 0.072, d_c + 0.084, Z0 + 0.009, Z0 + 0.14, holes, "white_trim", "white_trim")

    arch.prism(flr_poly, 0.005, Z0, "oak_flr")
    arch.fbox(FW_S, 15.58, 23.60, 0.42, 6.80, Z0 + 0.002, Z0 + 0.008, "marble_flr")
    arch.fbox(FP_S, 0.65, FP_S.L - 0.65, 0.98, 3.32, 0.005, Z0 + 0.008, "marble_flr")
    arch.fbox(FW_S, 7.76, 13.70, 6.08, 10.34, Z0 + 0.002, Z0 + 0.008, "quarry_tile")
    arch.fbox(FW_S, 20.86, 24.34, 6.98, 10.34, Z0 + 0.002, Z0 + 0.008, "bath_floor")
    arch.prism(STAIR_SLAB_POLY, ZC - 0.01, ZC + 0.12, "ceiling")

    # Pier-aligned F1 partitions
    part_const_s(FW_S, 7.65, 0.44, 10.34, holes=[(2.05, 4.45, Z0, 2.52)])                 # Parlor <-> Rec/Kitchen
    part_const_d(FW_S, 5.98, 7.75, 15.36, holes=[(14.05, 15.15, Z0, 2.38)], mk_s="plaster", mk_n="subway_tile")  # Rec <-> Kitchen/Pantry
    part_const_s(FW_S, 13.78, 6.08, 10.34, holes=[(1.20, 2.40, Z0, 2.38)], mk_l="subway_tile", mk_r="plaster")   # Kitchen <-> Serving Pantry
    part_const_s(FW_S, 15.48, 0.44, 5.88, holes=[(1.90, 3.90, Z0, 2.52)])                 # Rec Lounge <-> Foyer
    # 4-Wall Subway-Tiled 1F ADA Restroom (s_W = 20.80..24.42, d = 6.90..10.34 around frosted North window s_W=22.9!)
    part_const_s(FW_S, 20.78, 6.94, 10.34, holes=[], mk_l="plaster", mk_r="subway_tile")
    part_const_s(FW_S, 24.44, 6.94, 10.34, holes=[], mk_l="subway_tile", mk_r="plaster")
    part_const_d(FW_S, 6.88, 20.88, 24.34, holes=[(21.80, 22.85, Z0, 2.34)], mk_s="plaster", mk_n="subway_tile")
    # 4-Wall Full-Height Subway-Tiled North Kitchen Wall (seals floor-to-ceiling w/ clean North window opening -> ZERO upper gap!)
    arch.fbox(FW_S, 7.73, 7.765, 6.08, 10.30, Z0 + 0.01, 2.25, "subway_tile")
    arch.wall_holes(FW_S, 7.75, 13.70, 10.30, 10.42, Z0 + 0.009, 2.25, [(10.95, 12.05, 1.15, 2.25)], "subway_tile", "plaster", mk_jamb="plaster")
    arch.wall_holes(FW_S, 7.75, 13.70, 10.30, 10.42, 2.254, ZC - 0.012, [(10.95, 12.05, 2.254, 2.80)], "plaster", "plaster", mk_jamb="plaster")
    # 4-Wall FULL-HEIGHT Level Subway Tile on North 1F Restroom Wall (matches side walls to ceiling -> ZERO uneven steps!)
    arch.wall_holes(FW_S, 20.86, 24.36, 10.30, 10.42, Z0 + 0.009, ZC - 0.012, [(22.38, 23.42, 1.15, 2.80)], "subway_tile", "plaster", mk_jamb="subway_tile")
    # Flush continuous white baseboards (d=0.345..0.365) & East Dining Hall ceiling crown molding -> ZERO grass/ceiling slivers!
    arch.fbox(FW_S, 0.62, 7.52, 0.348, 0.372, Z0 + 0.006, Z0 + 0.145, "white_trim")
    arch.fbox(FW_S, 7.76, 15.36, 0.348, 0.372, Z0 + 0.006, Z0 + 0.145, "white_trim")
    arch.fbox(FE_S, 0.55, 6.62, 0.348, 0.372, Z0 + 0.006, Z0 + 0.145, "white_trim")
    arch.fbox(FE_S, 6.62, 8.78, 0.348, 0.382, Z0 + 0.004, 0.148, "oak_trim")  # Sealed oak threshold under East French doors!
    arch.fbox(FE_S, 8.78, 14.22, 0.348, 0.372, Z0 + 0.006, Z0 + 0.145, "white_trim")
    arch.fbox(FE_S, 0.55, 14.22, 0.348, 0.388, ZC - 0.075, ZC - 0.012, "white_trim")  # Crisp white Dining Hall ceiling crown!

    # 3. FORMAL FIREPLACE & PIANO SOCIAL PARLOR (FW_S: s = 0.62..7.52, d = 0.44..10.34)
    # West Chimney Fireplace Hearth with TRUE 3-PIECE OPEN RECESSED SOOT-LINED FIREBOX + GLOWING LOGS & EMBERS!
    furn.fbox(FW_S, 0.62, 1.40, 4.18, 6.66, Z0 + 0.004, Z0 + 0.16, "limestone")
    # 3-piece brick surround framing open firebox alcove (d = 4.82..6.02, Z = 0.24..1.20)
    furn.fbox(FW_S, 0.62, 1.20, 4.34, 4.82, Z0 + 0.162, 1.56, "brick_red")
    furn.fbox(FW_S, 0.62, 1.20, 6.02, 6.50, Z0 + 0.162, 1.56, "brick_red")
    furn.fbox(FW_S, 0.62, 1.20, 4.822, 6.018, 1.202, 1.56, "brick_red")
    furn.fbox(FW_S, 0.62, 1.28, 4.24, 6.60, 1.562, 1.72, "oak_trim")
    furn.fbox(FW_S, 0.62, 1.12, 4.50, 6.34, 1.724, ZC - 0.02, "plaster")
    # Dark soot-lined recessed firebox alcove (35cm deep!) + iron andiron grate + charred oak logs + glowing firelight!
    furn.fbox(FW_S, 0.66, 0.80, 4.824, 6.016, Z0 + 0.162, 1.20, "black_mat")
    furn.fbox(FW_S, 0.802, 1.196, 4.824, 4.88, Z0 + 0.162, 1.20, "black_mat")
    furn.fbox(FW_S, 0.802, 1.196, 5.96, 6.016, Z0 + 0.162, 1.20, "black_mat")
    furn.fbox(FW_S, 0.802, 1.196, 4.882, 5.958, 1.16, 1.20, "black_mat")
    furn.fbox(FW_S, 0.84, 1.14, 4.98, 5.86, Z0 + 0.165, Z0 + 0.25, "fire_glow")
    for ly in (5.14, 5.42, 5.70):
        furn.cyl_axis(FW_S.pt(0.92, ly - 0.16, Z0 + 0.28), FW_S.pt(1.06, ly + 0.16, Z0 + 0.36), 0.062, "walnut", segs=10)
    furn.cyl_axis(FW_S.pt(0.94, 5.05, Z0 + 0.36), FW_S.pt(1.04, 5.78, Z0 + 0.42), 0.055, "walnut", segs=10)
    for fx_e, fy_e, fh_e in [(0.96, 5.22, 0.22), (1.02, 5.44, 0.28), (0.98, 5.64, 0.20)]:
        ex_f, ey_f = FW_S.xy(fx_e, fy_e)
        furn.cyl_z(ex_f, ey_f, Z0 + 0.26, Z0 + 0.26 + fh_e, 0.07, 0.01, segs=8, mk="fire_glow")
    # Open wrought-iron spark screen (perimeter frame + slim vertical bars in front of recessed fire!)
    furn.fbox(FW_S, 1.21, 1.23, 4.76, 6.08, Z0 + 0.165, Z0 + 0.20, "iron")
    furn.fbox(FW_S, 1.21, 1.23, 4.76, 6.08, 1.16, 1.20, "iron")
    for by_b in [4.78 + k * 0.16 for k in range(9)]:
        bx_b, by_w = FW_S.xy(1.22, by_b)
        furn.cyl_z(bx_b, by_w, Z0 + 0.20, 1.16, 0.008, 0.008, segs=8, mk="iron")
    # Framed ΔΥ Coat of Arms above Fireplace Mantel (facing +S into Parlor!)
    p_fp = Frame2D(FW_S.xy(1.14, 6.05), FW_S.xy(1.14, 4.79))
    furn.art_panel(p_fp, 0.0, 1.26, 0.0, 0.04, 1.88, 3.16, "+D", "tex_crest", "walnut")
    furn.fbox(FW_S, 1.95, 6.05, 2.55, 8.30, Z0 + 0.004, Z0 + 0.022, "rug_navy")
    furn.fbox(FW_S, 2.12, 5.88, 2.72, 8.13, Z0 + 0.023, Z0 + 0.027, "rug_gold")
    _sofa(furn, FW_S, 4.00, 2.95, Z0 + 0.028, 2.35, 0.90, face="+D", mk="leather")
    _sofa(furn, FW_S, 4.00, 7.90, Z0 + 0.028, 2.35, 0.90, face="-D", mk="leather")
    furn.fbox(FW_S, 3.25, 4.75, 4.95, 5.90, Z0 + 0.44, Z0 + 0.50, "walnut")
    for sx in (3.34, 4.66):
        for dy in (5.04, 5.81):
            furn.fbox(FW_S, sx - 0.03, sx + 0.03, dy - 0.03, dy + 0.03, Z0 + 0.028, Z0 + 0.438, "brass")
    # UPRIGHT MAHOGANY PIANO on solid East Parlor Wall (s = 6.86..7.46, clear of s=7.65 baseboard!) + Printed Sheet Music!
    furn.fbox(FW_S, 6.86, 7.46, 6.45, 8.05, Z0 + 0.004, Z0 + 1.28, "walnut")
    furn.fbox(FW_S, 6.60, 6.86, 6.48, 8.02, Z0 + 0.68, Z0 + 0.77, "walnut")
    furn.fbox(FW_S, 6.62, 6.84, 6.56, 7.94, Z0 + 0.772, Z0 + 0.80, "linen")
    for ki in range(18):
        ky = 6.62 + ki * 0.072
        if ki % 7 not in (2, 6):
            furn.fbox(FW_S, 6.70, 6.83, ky, ky + 0.028, Z0 + 0.802, Z0 + 0.822, "black_mat")
    p_sm = Frame2D(FW_S.xy(6.82, 6.92), FW_S.xy(6.82, 7.58))
    furn.quad(p_sm.pt(0.0, 0.0, Z0 + 0.86), p_sm.pt(0.66, 0.0, Z0 + 0.86),
              p_sm.pt(0.66, 0.04, Z0 + 1.24), p_sm.pt(0.0, 0.04, Z0 + 1.24), "tex_sheet", uvs=uv01)
    furn.fbox(FW_S, 6.02, 6.40, 6.82, 7.68, Z0 + 0.46, Z0 + 0.52, "walnut")
    for sx in (6.06, 6.36):
        for dy in (6.86, 7.64):
            furn.fbox(FW_S, sx - 0.025, sx + 0.025, dy - 0.025, dy + 0.025, Z0 + 0.004, Z0 + 0.458, "walnut")
    # Framed Purdue Bell Tower Print on solid East Parlor Wall above Piano!
    p_pp = Frame2D(FW_S.xy(7.52, 6.45), FW_S.xy(7.52, 8.05))
    furn.art_panel(p_pp, 0.0, 1.60, 0.0, 0.04, 1.68, 2.88, "+D", "tex_purdue", "walnut")
    for sc in (2.90, 5.65):
        cx, cy = FW_S.xy(sc, 5.42)
        _chandelier(furn, cx, cy, ZC)
        add_area_light(f"L_F1_Parlor_{int(sc)}", col, root, cx, cy, ZC - 0.38, 1.8, 1.8, 115.0)

    # 4. BILLIARDS & GAME-DAY REC LOUNGE (FW_S: s = 7.75..15.38, d = 0.40..5.88)
    # Slate-bed Billiards Table centered at (s = 11.45, d = 2.85) w/ 3D spherical racked balls!
    bs0, bs1, bd0, bd1 = 10.15, 12.75, 2.15, 3.55
    furn.fbox(FW_S, bs0, bs1, bd0, bd1, Z0 + 0.72, Z0 + 0.82, "walnut")
    furn.fbox(FW_S, bs0 + 0.10, bs1 - 0.10, bd0 + 0.10, bd1 - 0.10, Z0 + 0.822, Z0 + 0.842, "billiard")
    for a, b, c, d in [(bs0, bs1, bd0, bd0+0.10), (bs0, bs1, bd1-0.10, bd1),
                       (bs0, bs0+0.10, bd0+0.10, bd1-0.10), (bs1-0.10, bs1, bd0+0.10, bd1-0.10)]:
        furn.fbox(FW_S, a, b, c, d, Z0 + 0.822, Z0 + 0.875, "walnut")
    for sx in (bs0 + 0.16, bs1 - 0.16):
        for dy in (bd0 + 0.16, bd1 - 0.16):
            furn.fbox(FW_S, sx - 0.06, sx + 0.06, dy - 0.06, dy + 0.06, Z0 + 0.004, Z0 + 0.718, "walnut")
    # 10 genuine 3D spherical racked billiard balls + cue ball
    b_cols = ["book_gold", "du_blue", "book_red", "book_green", "black_mat", "book_gold", "du_blue", "book_red", "book_green", "du_blue"]
    bi = 0
    for row in range(4):
        for col_i in range(row + 1):
            bx, by = FW_S.xy(11.95 + row * 0.064, 2.85 + (col_i - 0.5 * row) * 0.068)
            furn.uv_sphere(bx, by, Z0 + 0.875, 0.030, b_cols[bi % len(b_cols)], segs=10, rings=7); bi += 1
    qbx, qby = FW_S.xy(10.85, 2.85)
    furn.uv_sphere(qbx, qby, Z0 + 0.875, 0.030, "white_trim", segs=10, rings=7)
    # Smooth 28-segment 3-shade Brass & Emerald Billiard Pendant above pool table!
    p0x, p0y = FW_S.xy(10.65, 2.85); p1x, p1y = FW_S.xy(12.25, 2.85)
    furn.cyl_axis((p0x, p0y, ZC - 0.76), (p1x, p1y, ZC - 0.76), 0.018, "brass", segs=12)
    for px in (10.75, 11.45, 12.15):
        sx_p, sy_p = FW_S.xy(px, 2.85)
        furn.cyl_z(sx_p, sy_p, ZC - 0.96, ZC - 0.76, 0.185, 0.058, segs=28, mk="banker_grn")
        furn.cyl_z(sx_p, sy_p, ZC - 0.972, ZC - 0.958, 0.188, 0.185, segs=28, mk="brass")
        furn.uv_sphere(sx_p, sy_p, ZC - 0.88, 0.055, "lamp_glow", segs=12, rings=8)
    for rx in (10.85, 12.05):
        sx_p, sy_p = FW_S.xy(rx, 2.85)
        furn.cyl_z(sx_p, sy_p, ZC - 0.76, ZC - 0.01, 0.012, 0.012, segs=8, mk="brass")
    # 75" Wall-Mounted Mackey Arena Game-Day TV on North Rec Partition (d = 5.84, facing -D) + Leather Viewing Sofa!
    furn.fbox(FW_S, 9.75, 11.85, 5.82, 5.90, 1.38, 2.58, "black_mat")
    furn.quad(FW_S.pt(9.82, 5.814, 1.44), FW_S.pt(11.78, 5.814, 1.44),
              FW_S.pt(11.78, 5.814, 2.52), FW_S.pt(9.82, 5.814, 2.52), "tex_tv", uvs=uv01)
    # Articulated Walnut Media Console w/ 3 Shaker Doors + Brass Pulls & Wall Cue Rack!
    furn.fbox(FW_S, 9.85, 11.75, 5.38, 5.86, Z0 + 0.004, Z0 + 0.62, "walnut")
    for ci in range(3):
        ca = 9.92 + ci * 0.59; cb = ca + 0.54
        furn.fbox(FW_S, ca, cb, 5.362, 5.378, Z0 + 0.08, Z0 + 0.55, "oak_trim")
        furn.fbox(FW_S, 0.5*(ca+cb) - 0.05, 0.5*(ca+cb) + 0.05, 5.348, 5.360, Z0 + 0.44, Z0 + 0.47, "brass")
    # Wall-mounted Billiard Cue Rack w/ 4 wooden pool cues
    furn.fbox(FW_S, 12.45, 13.35, 5.82, 5.88, 0.45, 1.95, "walnut")
    for qx in (12.60, 12.80, 13.00, 13.20):
        cx_q, cy_q = FW_S.xy(qx, 5.79)
        furn.cyl_z(cx_q, cy_q, 0.48, 1.92, 0.015, 0.009, segs=8, mk="oak_trim")
    _sofa(furn, FW_S, 14.35, 3.15, Z0 + 0.004, 1.75, 0.84, face="-D", mk="leather")
    rcx, rcy = FW_S.xy(11.45, 3.20)
    add_area_light("L_F1_RecLounge", col, root, rcx, rcy, ZC - 0.35, 2.2, 1.8, 125.0)

    # 5. COMMERCIAL CHAPTER KITCHEN (FW_S: s = 7.75..13.70, d = 6.08..10.42)
    # 6-Burner Stainless Range w/ Control Knobs, Twin Oven Handles + Exhaust Hood on West tiled wall!
    furn.fbox(FW_S, 7.78, 8.64, 7.25, 9.55, Z0 + 0.008, Z0 + 0.90, "stainless")
    furn.fbox(FW_S, 7.78, 8.62, 7.25, 9.55, Z0 + 0.902, Z0 + 0.94, "charcoal")
    for kd in (7.48, 7.78, 8.08, 8.72, 9.02, 9.32):
        furn.fbox(FW_S, 8.642, 8.675, kd - 0.04, kd + 0.04, Z0 + 0.78, Z0 + 0.85, "black_mat")
    for oa, ob in [(7.36, 8.32), (8.48, 9.44)]:
        furn.fbox(FW_S, 8.642, 8.655, oa, ob, Z0 + 0.14, Z0 + 0.70, "charcoal")
        furn.cyl_axis(FW_S.pt(8.69, oa + 0.08, Z0 + 0.64), FW_S.pt(8.69, ob - 0.08, Z0 + 0.64), 0.016, "chrome", segs=8)
    for bi_s in (7.65, 8.40, 9.15):
        for bi_d in (8.02, 8.42):
            gx, gy = FW_S.xy(bi_d, bi_s)
            furn.cyl_z(gx, gy, Z0 + 0.942, Z0 + 0.965, 0.13, 0.13, segs=12, mk="iron")
    furn.fbox(FW_S, 7.78, 8.78, 7.15, 9.65, 2.15, 2.65, "stainless")
    furn.fbox(FW_S, 7.78, 8.38, 7.95, 8.85, 2.652, ZC - 0.015, "stainless")
    # Double-Door Stainless Commercial Cooler + 3-Bay Stainless Sink along South Kitchen Wall (d = 6.08..6.86, clear of door!)
    furn.fbox(FW_S, 8.15, 9.65, 6.09, 6.92, Z0 + 0.008, 2.28, "stainless")
    furn.fbox(FW_S, 8.88, 8.92, 6.922, 6.94, Z0 + 0.15, 2.20, "charcoal")
    for hx in (8.76, 9.04):
        furn.cyl_axis(FW_S.pt(hx, 6.95, 1.05), FW_S.pt(hx, 6.95, 1.72), 0.016, "chrome", segs=8)
    # TRUE 3-Bay Recessed Hollow Stainless Commercial Sink (deep hollow basins + chrome drains, ZERO raised gray pads!)
    furn.fbox(FW_S, 10.10, 12.85, 6.09, 6.84, Z0 + 0.008, Z0 + 0.64, "stainless")
    # Front & rear stainless deck rails + 4 divider rails framing 3 true 26cm-deep hollow basins!
    furn.fbox(FW_S, 10.10, 12.85, 6.09, 6.21, Z0 + 0.642, Z0 + 0.91, "stainless")
    furn.fbox(FW_S, 10.10, 12.85, 6.72, 6.84, Z0 + 0.642, Z0 + 0.91, "stainless")
    for ra, rb in [(10.10, 10.22), (10.94, 11.08), (11.86, 12.00), (12.73, 12.85)]:
        furn.fbox(FW_S, ra, rb, 6.212, 6.718, Z0 + 0.642, Z0 + 0.91, "stainless")
    # Recessed dark stainless basin bottoms & chrome basket-strainer drains inside all 3 hollow bays!
    for ba, bb in [(10.222, 10.938), (11.082, 11.858), (12.002, 12.728)]:
        furn.fbox(FW_S, ba, bb, 6.212, 6.718, Z0 + 0.642, Z0 + 0.652, "charcoal")
        dx_d, dy_d = FW_S.xy(0.5 * (ba + bb), 6.46)
        furn.cyl_z(dx_d, dy_d, Z0 + 0.653, Z0 + 0.662, 0.055, 0.055, segs=14, mk="chrome")
    fx, fy = FW_S.xy(11.48, 6.16)
    furn.cyl_z(fx, fy, Z0 + 0.912, Z0 + 1.48, 0.018, 0.018, segs=10, mk="chrome")
    furn.cyl_axis(FW_S.pt(11.48, 6.16, Z0 + 1.46), FW_S.pt(11.48, 6.48, Z0 + 1.32), 0.015, "chrome", segs=10)
    # Central Stainless & Oak Butcher-Block Prep Island + Smooth 28-Seg Hanging Copper & Steel Pots!
    furn.fbox(FW_S, 9.95, 12.65, 7.92, 9.02, Z0 + 0.008, Z0 + 0.86, "stainless")
    furn.fbox(FW_S, 9.90, 12.70, 7.88, 9.06, Z0 + 0.862, Z0 + 0.94, "oak_trim")
    furn.fbox(FW_S, 10.25, 12.35, 8.20, 8.74, 2.44, 2.49, "iron")
    for px in (10.32, 12.28):
        for py in (8.26, 8.68):
            cx, cy = FW_S.xy(px, py)
            furn.cyl_z(cx, cy, 2.492, ZC - 0.015, 0.010, 0.010, segs=8, mk="iron")
    for idx, ps in enumerate([10.55, 11.05, 11.55, 12.05]):
        cx, cy = FW_S.xy(ps, 8.47)
        furn.cyl_z(cx, cy, 2.28, 2.435, 0.008, 0.008, segs=8, mk="iron")
        mk_p = "brass" if idx % 2 == 0 else "stainless"
        furn.cyl_z(cx, cy, 2.13, 2.28, 0.145, 0.155, segs=28, mk=mk_p, cap_t=False)
        furn.cyl_axis(FW_S.pt(ps, 8.62, 2.26), FW_S.pt(ps, 8.84, 2.34), 0.012, "iron", segs=8)
    for ts in (9.65, 12.15):
        _troffer(furn, FW_S, ts, 8.35, ZC)
    kcx, kcy = FW_S.xy(10.80, 8.35)
    add_area_light("L_F1_Kitchen", col, root, kcx, kcy, ZC - 0.28, 2.4, 1.6, 130.0, color=(0.98, 0.98, 1.0))

    # 6. 1F SUBWAY-TILED GUEST / ADA RESTROOM (FW_S: s = 20.88..24.34, d = 6.98..10.30)
    fr_bv = Frame2D(FW_S.xy(20.90, 9.90), FW_S.xy(20.90, 7.45))
    _hollow_vanity(furn, fr_bv, 0.0, 2.44, 0.0, 0.56, Z0 + 0.008, sinks=2, face="+D")
    _towel_and_bin(furn, FW_S, 21.85, 10.28, Z0)
    _toilet_stall(furn, FW_S, 23.12, 24.34, 8.42, 10.28, Z0 + 0.008, open_door=True)
    bx, by = FW_S.xy(22.55, 8.65)
    _drum_light(furn, bx, by, ZC, rad=0.22)
    add_area_light("L_F1_Bath", col, root, bx, by, ZC - 0.28, 1.4, 1.4, 95.0, color=(0.98, 0.99, 1.0))

    # 7. GRAND ENTRY FOYER, OPEN-FRONT TROPHY CASE, COMPOSITE WALL, CENTRAL RECEPTION TABLE & SWITCHBACK STAIR!
    furn.fbox(FP_S, 1.45, 2.55, 1.10, 3.30, Z0 + 0.009, Z0 + 0.020, "rug_navy")
    # Open-Front Illuminated Chapter Trophy Case on West Foyer Partition (s = 15.60, facing +S into Foyer!)
    p_fw = Frame2D(FW_S.xy(15.60, 5.75), FW_S.xy(15.60, 4.00))
    furn.fbox(p_fw, 0.08, 1.66, 0.0, 0.44, Z0 + 0.008, 0.84, "walnut")
    for td in (0.14, 0.66, 1.18):
        furn.fbox(p_fw, td, td + 0.42, 0.442, 0.458, Z0 + 0.08, 0.78, "oak_trim")
        furn.fbox(p_fw, td + 0.18, td + 0.24, 0.460, 0.474, 0.62, 0.70, "brass")
    # Open upper display cabinet (back panel 0..0.05 + left/right stiles + crown + interior light + gold trophies!)
    furn.fbox(p_fw, 0.08, 1.66, 0.0, 0.05, 0.842, 2.42, "navy_wall")
    furn.fbox(p_fw, 0.08, 0.16, 0.052, 0.42, 0.842, 2.42, "walnut")
    furn.fbox(p_fw, 1.58, 1.66, 0.052, 0.42, 0.842, 2.42, "walnut")
    furn.fbox(p_fw, 0.06, 1.68, 0.0, 0.46, 2.422, 2.52, "walnut")
    furn.fbox(p_fw, 0.18, 1.56, 0.14, 0.28, 2.38, 2.41, "lamp_glow")
    for sh_z in (1.28, 1.72, 2.12):
        furn.fbox(p_fw, 0.162, 1.578, 0.055, 0.38, sh_z, sh_z + 0.025, "oak_trim")
        for ts in (0.42, 0.88, 1.32):
            tx, ty = p_fw.xy(ts, 0.24)
            furn.cyl_z(tx, ty, sh_z + 0.026, sh_z + 0.14, 0.07, 0.03, segs=10, mk="du_gold")
            furn.cyl_z(tx, ty, sh_z + 0.142, sh_z + 0.30, 0.04, 0.095, segs=12, mk="du_gold")
    p_comp = Frame2D(FW_S.xy(15.59, 1.85), FW_S.xy(15.59, 0.45))
    furn.art_panel(p_comp, 0.0, 1.40, 0.0, 0.04, 1.32, 2.34, "+D", "tex_comp", "walnut")
    # Furnished Central V-Apex Foyer Greeting Table & Reception Seating (populates plan_01 central apex!)
    gx, gy = FW_S.xy(25.2, 3.85)
    furn.cyl_z(gx, gy, Z0 + 0.004, Z0 + 0.018, 2.15, 2.15, segs=24, mk="rug_navy")
    furn.cyl_z(gx, gy, Z0 + 0.019, Z0 + 0.023, 1.85, 1.85, segs=24, mk="rug_gold")
    furn.cyl_z(gx, gy, Z0 + 0.024, Z0 + 0.72, 0.24, 0.12, segs=12, mk="walnut")
    furn.cyl_z(gx, gy, Z0 + 0.722, Z0 + 0.78, 0.82, 0.82, segs=20, mk="walnut")
    furn.cyl_z(gx, gy, Z0 + 0.782, Z0 + 1.24, 0.12, 0.20, segs=14, mk="du_gold")
    _sofa(furn, FW_S, 28.4, 4.10, Z0 + 0.004, 1.90, 0.86, face="+D", mk="leather")
    _chair(furn, FW_S, 22.8, 4.85, Z0 + 0.004, face="+S", mk_wood="walnut", mk_seat="leather")
    _chair(furn, FW_S, 22.8, 2.85, Z0 + 0.004, face="+S", mk_wood="walnut", mk_seat="leather")
    # Grounded Switchback Oak Staircase (F1 0.08 -> F2 3.58 -> F3 6.68 inside s_W=24.65..28.75, d=6.92..10.35!)
    def _stair_flight(fr, s0, s1, d0, d1, z_a, z_b, steps=10):
        dz = (z_b - z_a) / steps; ds = (s1 - s0) / steps
        for i in range(steps):
            sa = s0 + i * ds; sb = sa + ds
            za = z_a + i * dz; zb = za + dz
            furn.fbox(fr, min(sa, sb), max(sa, sb), d0, d1, max(z_a, za - 0.18), zb, "oak_trim")
        # Continuous sloped walnut handrail on inner edge!
        d_rail = d0 + 0.06 if s1 > s0 else d1 - 0.06
        furn.cyl_axis(fr.pt(s0, d_rail, z_a + 0.92), fr.pt(s1, d_rail, z_b + 0.92), 0.028, "walnut", segs=8)
        for p_i in range(0, steps + 1, 2):
            ps = s0 + p_i * ds; pz = z_a + p_i * dz
            px, py = fr.xy(ps, d_rail)
            furn.cyl_z(px, py, pz, pz + 0.92, 0.018, 0.018, segs=8, mk="walnut")
    # F1 -> F2 switchback
    _stair_flight(FW_S, 24.85, 27.65, 7.05, 8.48, Z0, 1.83, steps=10)
    furn.fbox(FW_S, 27.66, 28.78, 7.00, 10.20, 1.66, 1.83, "oak_trim")
    _stair_flight(FW_S, 27.65, 24.85, 8.70, 10.15, 1.83, 3.58, steps=10)
    # F2 -> F3 switchback
    _stair_flight(FW_S, 24.85, 27.65, 7.05, 8.48, 3.58, 5.13, steps=9)
    furn.fbox(FW_S, 27.66, 28.78, 7.00, 10.20, 4.96, 5.13, "oak_trim")
    _stair_flight(FW_S, 27.65, 24.85, 8.70, 10.15, 5.13, 6.68, steps=9)
    fx, fy = FW_S.xy(20.20, 3.85)
    _chandelier(furn, fx, fy, ZC, arms=8, drop=0.68)
    add_area_light("L_F1_Foyer", col, root, fx, fy, ZC - 0.38, 2.2, 2.0, 145.0)

    # 8. EAST WING FORMAL CHAPTER DINING HALL (FE_S: s = 0.55..14.40, d = 0.42..10.50 — 36 SEATS!)
    # East Chimney Fireplace with TRUE 3-PIECE OPEN RECESSED SOOT-LINED FIREBOX + GLOWING LOGS & EMBERS!
    furn.fbox(FE_S, 13.62, 14.38, 4.30, 6.80, Z0 + 0.004, Z0 + 0.16, "limestone")
    furn.fbox(FE_S, 13.78, 14.38, 4.46, 4.94, Z0 + 0.162, 1.56, "brick_red")
    furn.fbox(FE_S, 13.78, 14.38, 6.16, 6.64, Z0 + 0.162, 1.56, "brick_red")
    furn.fbox(FE_S, 13.78, 14.38, 4.942, 6.158, 1.202, 1.56, "brick_red")
    furn.fbox(FE_S, 13.70, 14.38, 4.36, 6.74, 1.562, 1.72, "oak_trim")
    furn.fbox(FE_S, 13.88, 14.38, 4.62, 6.48, 1.724, ZC - 0.02, "plaster")
    furn.fbox(FE_S, 14.20, 14.34, 4.944, 6.156, Z0 + 0.162, 1.20, "black_mat")
    furn.fbox(FE_S, 13.784, 14.198, 4.944, 5.00, Z0 + 0.162, 1.20, "black_mat")
    furn.fbox(FE_S, 13.784, 14.198, 6.10, 6.156, Z0 + 0.162, 1.20, "black_mat")
    furn.fbox(FE_S, 13.784, 14.198, 5.002, 6.098, 1.16, 1.20, "black_mat")
    furn.fbox(FE_S, 13.84, 14.14, 5.10, 6.00, Z0 + 0.165, Z0 + 0.25, "fire_glow")
    for ly in (5.26, 5.55, 5.84):
        furn.cyl_axis(FE_S.pt(13.92, ly - 0.16, Z0 + 0.28), FE_S.pt(14.08, ly + 0.16, Z0 + 0.36), 0.062, "walnut", segs=10)
    for fx_e, fy_e, fh_e in [(14.00, 5.34, 0.22), (13.96, 5.55, 0.28), (14.00, 5.76, 0.20)]:
        ex_f, ey_f = FE_S.xy(fx_e, fy_e)
        furn.cyl_z(ex_f, ey_f, Z0 + 0.26, Z0 + 0.26 + fh_e, 0.07, 0.01, segs=8, mk="fire_glow")
    furn.fbox(FE_S, 13.75, 13.77, 4.88, 6.22, Z0 + 0.165, Z0 + 0.20, "iron")
    furn.fbox(FE_S, 13.75, 13.77, 4.88, 6.22, 1.16, 1.20, "iron")
    for by_b in [4.90 + k * 0.16 for k in range(9)]:
        bx_b, by_w = FE_S.xy(13.76, by_b)
        furn.cyl_z(bx_b, by_w, Z0 + 0.20, 1.16, 0.008, 0.008, segs=8, mk="iron")
    p_dfp = Frame2D(FE_S.xy(13.86, 4.92), FE_S.xy(13.86, 6.18))
    furn.art_panel(p_dfp, 0.0, 1.26, 0.0, 0.04, 1.88, 3.16, "+D", "tex_crest", "walnut")
    # 3 Long Gleaming Oak Refectory Dining Tables (36 Chairs total!)
    for t_idx, td in enumerate([2.55, 5.45, 8.35]):
        ts0, ts1 = 2.40, 11.40
        furn.fbox(FE_S, ts0, ts1, td - 0.52, td + 0.52, Z0 + 0.72, Z0 + 0.78, "oak_trim")
        for lx in (ts0 + 0.65, 0.5*(ts0+ts1), ts1 - 0.65):
            furn.fbox(FE_S, lx - 0.08, lx + 0.08, td - 0.36, td + 0.36, Z0 + 0.004, Z0 + 0.718, "walnut")
        # Table centerpiece brass candelabra & linen runner
        furn.fbox(FE_S, ts0 + 0.35, ts1 - 0.35, td - 0.16, td + 0.16, Z0 + 0.782, Z0 + 0.790, "linen")
        for cs in (4.5, 6.9, 9.3):
            cx, cy = FE_S.xy(cs, td)
            furn.cyl_z(cx, cy, Z0 + 0.792, Z0 + 1.04, 0.055, 0.025, segs=10, mk="brass")
        # 12 dining chairs per table (6 South facing +D, 6 North facing -D!)
        for ci in range(6):
            cs = ts0 + 0.85 + ci * 1.46
            _chair(furn, FE_S, cs, td - 0.78, Z0 + 0.004, face="+D")
            _chair(furn, FE_S, cs, td + 0.78, Z0 + 0.004, face="-D")
    # Oak Sideboard Buffet along North Wall (clear of windows!) w/ Brass Chafing Dishes
    furn.fbox(FE_S, 4.40, 9.40, 9.88, 10.50, Z0 + 0.004, Z0 + 0.88, "walnut")
    furn.fbox(FE_S, 4.35, 9.45, 9.84, 10.52, Z0 + 0.882, Z0 + 0.92, "marble_flr")
    for chs in (5.20, 6.45, 7.70, 8.85):
        furn.fbox(FE_S, chs - 0.28, chs + 0.28, 9.98, 10.38, Z0 + 0.922, Z0 + 1.14, "brass")
    # Framed Purdue Bell Tower Print on solid West Dining pier
    p_dp = Frame2D(FE_S.xy(0.55, 4.10), FE_S.xy(0.55, 6.10))
    furn.art_panel(p_dp, 0.0, 2.00, 0.0, 0.04, 1.38, 2.68, "+D", "tex_purdue", "walnut")
    for ds in (3.6, 7.2, 10.8):
        cx, cy = FE_S.xy(ds, 5.45)
        _chandelier(furn, cx, cy, ZC, arms=6, drop=0.64)
        add_area_light(f"L_F1_Dining_{int(ds)}", col, root, cx, cy, ZC - 0.36, 2.2, 2.4, 130.0)

    return arch.to_object(col, root, recalc=False), furn.to_object(col, root, recalc=False)
