"""Ground-truth 1:1 SW Diagonal Narthex Commons, West Wing Fellowship Hall & Kitchenette, Pastor's Study & 4-Wall Subway-Tiled ADA Restroom for OSLC (Rank 100)."""
import math
from oslc_core import Z_FLR, add_beveled_box, add_framed_art
from oslc_exterior import nart_pt

ZC = 3.85  # Clean acoustic ceiling height for West Wing & Narthex (ceiling slabs placed on mb_ceil so L1 cutaway reveals EVERY room!)


def _add_liner_u(mb, u0, u1, va, vb, z0, z1, wins, mat):
    cur = va
    for (wa, wb, za, zb) in sorted(wins, key=lambda w: w[0]):
        if wa > cur + 0.01: mb.add_box(u0, u1, cur, wa, z0, z1, mat)
        if za > z0 + 0.01: mb.add_box(u0, u1, wa, wb, z0, za, mat)
        if z1 > zb + 0.01: mb.add_box(u0, u1, wa, wb, zb, z1, mat)
        cur = wb
    if vb > cur + 0.01: mb.add_box(u0, u1, cur, vb, z0, z1, mat)


def _add_liner_v(mb, v0, v1, ua, ub, z0, z1, wins, mat):
    cur = ua
    for (wa, wb, za, zb) in sorted(wins, key=lambda w: w[0]):
        if wa > cur + 0.01: mb.add_box(cur, wa, v0, v1, z0, z1, mat)
        if za > z0 + 0.01: mb.add_box(wa, wb, v0, v1, z0, za, mat)
        if z1 > zb + 0.01: mb.add_box(wa, wb, v0, v1, zb, z1, mat)
        cur = wb
    if ub > cur + 0.01: mb.add_box(cur, ub, v0, v1, z0, z1, mat)


def _add_office_chair(mb, cu, cv, z0, facing="-y", seat_mat="OSLC_ChairTeal"):
    ang = {"+y": 0.0, "-y": math.pi, "+x": -math.pi * 0.5, "-x": math.pi * 0.5}[facing]
    ca, sa = math.cos(ang), math.sin(ang)
    def pt(lx, ly, lz): return (cu + lx*ca - ly*sa, cv + lx*sa + ly*ca, z0 + lz)
    mb.add_cyl(cu, cv, 0.025, z0 + 0.06, z0 + 0.44, "OSLC_Chrome", segs=8)
    for k in range(5):
        a = k * 2.0 * math.pi / 5.0
        px, py = cu + 0.22*math.cos(a), cv + 0.22*math.sin(a)
        mb.add_cyl(px, py, 0.02, z0, z0 + 0.055, "OSLC_Charcoal", segs=6)
        mb.add_quad((cu,cv,z0+0.06),(px,py,z0+0.055),(px,py,z0+0.085),(cu,cv,z0+0.095),"OSLC_Charcoal")
    add_beveled_box(mb, cu-0.21, cu+0.21, cv-0.21, cv+0.21, z0+0.44, z0+0.50, 0.02, seat_mat)
    for lx in (-0.09, 0.09):
        p = pt(lx, -0.22, 0.0)
        mb.add_cyl(p[0], p[1], 0.014, z0 + 0.46, z0 + 0.80, "OSLC_Charcoal", segs=6)
    mb.add_quad(pt(-0.20, -0.19, 0.56), pt(0.20, -0.19, 0.56), pt(0.20, -0.19, 0.90), pt(-0.20, -0.19, 0.90), seat_mat)
    mb.add_quad(pt(0.20, -0.22, 0.56), pt(-0.20, -0.22, 0.56), pt(-0.20, -0.22, 0.90), pt(0.20, -0.22, 0.90), "OSLC_Charcoal")


def _add_recessed_sink(mb, cu, cv, z_top, facing="+x", mat="OSLC_Porcelain", hx=0.165, hy=0.25, depth=0.14):
    dx, dy = {"+x": (1, 0), "-x": (-1, 0), "+y": (0, 1), "-y": (0, -1)}[facing]
    t, zb = 0.014, z_top - depth
    mb.add_box(cu-hx, cu+hx, cv-hy, cv+hy, zb, zb+t, mat)
    mb.add_box(cu-hx, cu-hx+t, cv-hy, cv+hy, zb+t+0.001, z_top-0.002, mat)
    mb.add_box(cu+hx-t, cu+hx, cv-hy, cv+hy, zb+t+0.001, z_top-0.002, mat)
    mb.add_box(cu-hx+t+0.001, cu+hx-t-0.001, cv-hy, cv-hy+t, zb+t+0.001, z_top-0.002, mat)
    mb.add_box(cu-hx+t+0.001, cu+hx-t-0.001, cv+hy-t, cv+hy, zb+t+0.001, z_top-0.002, mat)
    mb.add_cyl(cu, cv, 0.036, zb+t+0.001, zb+t+0.006, "OSLC_Chrome", segs=14)
    mb.add_cyl(cu, cv, 0.022, zb+t+0.006, zb+t+0.009, "OSLC_Charcoal", segs=12)
    fx, fy = cu - dx*(hx+0.065), cv - dy*(hy+0.065)
    mb.add_cyl(fx, fy, 0.022, z_top+0.001, z_top+0.022, "OSLC_Chrome", segs=12)
    mb.add_cyl(fx, fy, 0.016, z_top+0.023, z_top+0.19, "OSLC_Chrome", segs=12)
    if abs(dx) > 0.5:
        u0, u1 = (fx-0.015, fx+dx*0.17) if dx > 0 else (fx+dx*0.17, fx+0.015)
        mb.add_box(u0, u1, fy-0.015, fy+0.015, z_top+0.192, z_top+0.22, "OSLC_Chrome")
    else:
        v0, v1 = (fy-0.015, fy+dy*0.17) if dy > 0 else (fy+dy*0.17, fy+0.015)
        mb.add_box(fx-0.015, fx+0.015, v0, v1, z_top+0.192, z_top+0.22, "OSLC_Chrome")
    mb.add_cyl(fx+dx*0.15, fy+dy*0.15, 0.013, z_top+0.13, z_top+0.19, "OSLC_Chrome", segs=10)


def _add_toilet(mb, cu, cv, z0, facing="+y"):
    dx, dy = {"+x": (1, 0), "-x": (-1, 0), "+y": (0, 1), "-y": (0, -1)}[facing]
    bx, by = cu + dx*0.34, cv + dy*0.34
    mb.add_lathe(bx, by, [(z0, 0.11), (z0+0.18, 0.095), (z0+0.35, 0.18), (z0+0.41, 0.19)], "OSLC_Porcelain", segs=16, smooth=True)
    mb.add_lathe(bx, by, [(z0+0.41, 0.195), (z0+0.44, 0.18)], "OSLC_Porcelain", segs=16, smooth=True)
    fx, fy = cu + dx*0.12, cv + dy*0.12
    mb.add_cyl(fx, fy, 0.018, z0+0.42, z0+0.72, "OSLC_Chrome", segs=10)
    mb.add_cyl(fx, fy, 0.036, z0+0.68, z0+0.76, "OSLC_Chrome", segs=10)


def build_interior_west(mb, mb_ceil):
    """Build SW Diagonal Narthex Commons, West Wing Fellowship Hall + Kitchenette, Pastor's Study & 4-Wall Subway-Tiled ADA Restroom!"""
    # =========================================================================
    # 1. FLOOR SLABS & FULL PERIMETER DRYWALL/TILE LINERS (0 raw brick indoors!)
    # =========================================================================
    # West Wing Floor (u = -16.38..-6.18, v = -0.45..+14.08) + Entry Vestibule Floor (u = -12.06..-6.18, v = -7.24..-0.455)
    mb.add_box(-16.38, -6.18, -0.45, 9.45, 0.02, Z_FLR, "OSLC_Terrazzo", uv_scale=0.35)
    mb.add_box(-16.38, -10.80, 9.455, 14.08, 0.02, Z_FLR, "OSLC_CarpetWarm")        # Pastor's Study carpet
    mb.add_box(-10.795, -6.18, 9.455, 14.08, 0.02, Z_FLR, "OSLC_TileFloor")          # 1F ADA Restroom tile
    mb.add_box(-12.06, -6.18, -7.24, -0.455, 0.02, Z_FLR, "OSLC_Terrazzo", uv_scale=0.35)
    # SW Diagonal Narthex Floor (exact rotated rectangle strictly inside diagonal walls!) + seamless terrazzo bridge triangle into Vestibule & West Wing (0 grass indoors!)
    mb.add_rbox(nart_pt, -3.90, 3.90, 0.35, 5.10, 0.02, Z_FLR, "OSLC_Terrazzo", uv_scale=0.35)
    mb.add_tri((-16.65, -0.45, Z_FLR), (-12.06, -7.24, Z_FLR), (-12.06, -0.45, Z_FLR), "OSLC_Terrazzo", uv_scale=0.35)
    mb.add_quad(nart_pt(-3.90, 5.05, Z_FLR), nart_pt(3.90, 4.35, Z_FLR), (-12.06, -7.24, Z_FLR), (-16.65, -0.45, Z_FLR), "OSLC_Terrazzo", uv_scale=0.35)

    # West Exterior Liner (u = -16.40..-16.36, v = -0.44..+14.08) punched cleanly around West windows!
    _add_liner_u(mb, -16.40, -16.36, -0.44, 14.08, Z_FLR + 0.002, ZC, [
        (1.8, 3.6, 1.02, 2.88), (5.6, 7.4, 1.02, 2.88), (10.8, 12.6, 1.02, 2.88),
    ], "OSLC_Plaster")
    # North Exterior Liner (v = +14.06..+14.11): Pastor's Study plaster (-16.36..-10.80) + ADA Restroom subway tile (-10.76..-6.20, window clear of stall!)
    _add_liner_v(mb, 14.06, 14.11, -16.36, -10.80, Z_FLR + 0.002, ZC, [(-14.6, -12.8, 1.02, 2.88)], "OSLC_Plaster")
    _add_liner_v(mb, 14.06, 14.11, -10.76, -6.20, Z_FLR + 0.002, ZC, [(-10.10, -8.90, 1.42, 2.88)], "OSLC_SubwayTile")
    # South Entry Vestibule Liner (v = -7.25..-7.20, u = -12.06..-6.19) punched around double glass entry doors & side window!
    _add_liner_v(mb, -7.25, -7.20, -12.06, -6.19, Z_FLR + 0.002, 3.65, [(-11.45, -8.85, 0.06, 3.08), (-8.35, -7.05, 2.18, 3.28)], "OSLC_Plaster")
    # SW Diagonal Narthex Interior Plaster Liners (strictly inside diagonal buff-brick walls, leaving 4-bay window 100% open!)
    mb.add_rbox(nart_pt, -3.90, -1.75, 0.345, 0.39, Z_FLR + 0.002, 3.62, "OSLC_Plaster")
    mb.add_rbox(nart_pt,  1.75,  3.90, 0.345, 0.39, Z_FLR + 0.002, 3.62, "OSLC_Plaster")
    mb.add_rbox(nart_pt, -1.75,  1.75, 0.345, 0.39, 3.23, 3.62, "OSLC_Plaster")
    mb.add_rbox(nart_pt, -3.90, -3.86, 0.395, 5.10, Z_FLR + 0.002, 3.62, "OSLC_Plaster")
    mb.add_rbox(nart_pt,  3.86,  3.90, 0.395, 4.35, Z_FLR + 0.002, 3.62, "OSLC_Plaster")

    # =========================================================================
    # 2. SW DIAGONAL NARTHEX & WELCOME COMMONS (4 Iconic Hanging Banners, Hospitality Counter & Board!)
    # =========================================================================
    # 4 Colorful Vertical Hanging Banners ("Invite / Equip / Encourage / Inspire") positioned 0.72m inside storefront glass (0 blocked glazing!)
    mb.add_rbox(nart_pt, -1.65, 1.65, 0.72, 0.76, 3.12, 3.16, "OSLC_DarkBronze")  # Banner hanging rod
    mb.add_quad(nart_pt(-1.60, 0.74, 0.90), nart_pt(1.60, 0.74, 0.90), nart_pt(1.60, 0.74, 3.10), nart_pt(-1.60, 0.74, 3.10), "OSLC_Tex_SWBanners")
    mb.add_quad(nart_pt(1.60, 0.77, 0.90), nart_pt(-1.60, 0.77, 0.90), nart_pt(-1.60, 0.77, 3.10), nart_pt(1.60, 0.77, 3.10), "OSLC_Tex_SWBanners")
    # Narthex Walnut Welcome Credenza w/ Guestbook, Bulletins & Floral Vase along NW Diagonal Wall (visible in int_06!)
    mb.add_rbox(nart_pt, -3.84, -3.26, 1.45, 3.55, Z_FLR + 0.002, Z_FLR + 0.84, "OSLC_Walnut")
    mb.add_rbox(nart_pt, -3.85, -3.22, 1.42, 3.58, Z_FLR + 0.842, Z_FLR + 0.89, "OSLC_Granite")
    mb.add_rbox(nart_pt, -3.68, -3.38, 1.85, 2.25, Z_FLR + 0.892, Z_FLR + 0.94, "OSLC_AltarWhite")  # Stacked Sunday bulletins!
    mb.add_rbox(nart_pt, -3.65, -3.40, 2.60, 2.95, Z_FLR + 0.892, Z_FLR + 0.96, "OSLC_HymnalRed")   # Visitor guestbook!
    # Framed "WELCOME TO OUR SAVIOUR LUTHERAN" Board prominently mounted on NW Narthex Wall above Credenza (readable in int_06!)
    mb.add_rbox(nart_pt, -3.85, -3.81, 1.75, 3.25, 1.48, 2.58, "OSLC_OakWood")
    mb.add_quad(nart_pt(-3.805, 1.78, 1.51), nart_pt(-3.805, 3.22, 1.51), nart_pt(-3.805, 3.22, 2.55), nart_pt(-3.805, 1.78, 2.55), "OSLC_Tex_WelcomeBoard")
    # Oak Welcome & Hospitality Counter in Narthex Commons (u = -10.8..-8.2, v = -2.4..-1.7) w/ Coffee Urn & Welcome Board!
    mb.add_box(-10.80, -8.20, -2.40, -1.70, Z_FLR + 0.002, Z_FLR + 0.96, "OSLC_OakWood")
    mb.add_box(-10.86, -8.14, -2.46, -1.64, Z_FLR + 0.962, Z_FLR + 1.02, "OSLC_Granite")
    mb.add_cyl(-9.05, -2.05, 0.14, Z_FLR + 1.022, Z_FLR + 1.44, "OSLC_Stainless", segs=14)  # Stainless church coffee urn!
    mb.add_cyl(-9.50, -2.05, 0.042, Z_FLR + 1.022, Z_FLR + 1.12, "OSLC_Porcelain", segs=10)
    mb.add_cyl(-9.64, -2.05, 0.042, Z_FLR + 1.022, Z_FLR + 1.12, "OSLC_ChairTeal", segs=10)
    add_framed_art(mb, "-x", -6.18, -1.60, 2.05, 1.55, 1.10, "OSLC_Tex_WelcomeBoard", frame_mat="OSLC_OakWood")
    # Illuminated Red EXIT sign above South Glass Entry Doors!
    mb.add_box(-10.45, -9.85, -7.12, -7.04, 3.22, 3.52, "OSLC_Charcoal")
    mb.add_quad((-10.42, -7.035, 3.24), (-9.88, -7.035, 3.24), (-9.88, -7.035, 3.50), (-10.42, -7.035, 3.50), "OSLC_Tex_Exit")

    # =========================================================================
    # 3. WEST WING FELLOWSHIP HALL & HOSPITALITY KITCHENETTE (u = -16.35..-6.18, v = -0.45..+9.45)
    # =========================================================================
    # Open-Arch Wall between Narthex & Fellowship Hall (v = -0.45..-0.29, u = -12.40..-6.18) w/ wide 2.8m walnut-cased arch!
    mb.add_box(-12.40, -10.80, -0.45, -0.29, Z_FLR + 0.002, ZC, "OSLC_Plaster")
    mb.add_box(-8.00, -6.18, -0.45, -0.29, Z_FLR + 0.002, ZC, "OSLC_Plaster")
    mb.add_box(-10.80, -8.00, -0.45, -0.29, Z_FLR + 2.40, ZC, "OSLC_Plaster")
    mb.add_box(-10.80, -10.74, -0.46, -0.28, Z_FLR + 0.002, Z_FLR + 2.398, "OSLC_Walnut")
    mb.add_box(-8.06, -8.00, -0.46, -0.28, Z_FLR + 0.002, Z_FLR + 2.398, "OSLC_Walnut")
    mb.add_box(-10.738, -8.062, -0.46, -0.28, Z_FLR + 2.33, Z_FLR + 2.398, "OSLC_Walnut")
    # Partition separating Fellowship Hall from Pastor's Study & ADA Restroom (v = +9.45..+9.61, u = -16.35..-6.18)
    # Dual-leaf on Restroom side (v=9.45..9.528 Plaster facing Fellowship; v=9.532..9.61 SubwayTile facing Restroom!) w/ 2 doorways!
    mb.add_box(-16.35, -12.80, 9.45, 9.61, Z_FLR + 0.002, ZC, "OSLC_Plaster")
    mb.add_box(-11.60, -10.80, 9.45, 9.61, Z_FLR + 0.002, ZC, "OSLC_Plaster")
    mb.add_box(-12.80, -11.60, 9.45, 9.61, Z_FLR + 2.28, ZC, "OSLC_Plaster")  # Pastor's Study doorway!
    mb.add_box(-10.79, -9.80, 9.45, 9.528, Z_FLR + 0.002, ZC, "OSLC_Plaster")
    mb.add_box(-8.65, -6.18, 9.45, 9.528, Z_FLR + 0.002, ZC, "OSLC_Plaster")
    mb.add_box(-9.80, -8.65, 9.45, 9.528, Z_FLR + 2.28, ZC, "OSLC_Plaster")   # ADA Restroom doorway (drywall outside)!
    mb.add_box(-10.79, -9.80, 9.532, 9.61, Z_FLR + 0.002, ZC, "OSLC_SubwayTile")
    mb.add_box(-8.65, -6.18, 9.532, 9.61, Z_FLR + 0.002, ZC, "OSLC_SubwayTile")
    mb.add_box(-9.80, -8.65, 9.532, 9.61, Z_FLR + 2.28, ZC, "OSLC_SubwayTile")
    for (da, db) in [(-12.80, -11.60), (-9.80, -8.65)]:
        mb.add_box(da, da + 0.06, 9.44, 9.62, Z_FLR + 0.002, Z_FLR + 2.278, "OSLC_Walnut")
        mb.add_box(db - 0.06, db, 9.44, 9.62, Z_FLR + 0.002, Z_FLR + 2.278, "OSLC_Walnut")
        mb.add_box(da + 0.062, db - 0.062, 9.44, 9.62, Z_FLR + 2.21, Z_FLR + 2.278, "OSLC_Walnut")
    # Continuous Walnut Baseboards in Fellowship Hall!
    mb.add_box(-6.198, -6.182, -0.28, 4.18, Z_FLR + 0.002, Z_FLR + 0.11, "OSLC_Walnut")
    mb.add_box(-6.198, -6.182, 6.22, 9.44, Z_FLR + 0.002, Z_FLR + 0.11, "OSLC_Walnut")
    mb.add_box(-16.358, -16.342, -0.28, 8.60, Z_FLR + 0.002, Z_FLR + 0.11, "OSLC_Walnut")
    # 4 Round Fellowship Banquet Tables w/ 16 Teal Chairs + Centerpiece Vases/Mugs + "FELLOWSHIP HALL" Board & Centered Mosaic Art!
    add_framed_art(mb, "-x", -6.18, 1.80, 2.05, 2.15, 1.30, "OSLC_Tex_FellowBoard", frame_mat="OSLC_OakWood")
    add_framed_art(mb, "-y", 9.445, -10.70, 2.05, 1.00, 0.72, "OSLC_Tex_MosaicArt", frame_mat="OSLC_Walnut")
    for (tu, tv) in [(-13.8, 2.0), (-9.4, 2.0), (-13.8, 6.0), (-9.4, 6.0)]:
        mb.add_cyl(tu, tv, 0.88, Z_FLR + 0.72, Z_FLR + 0.765, "OSLC_AltarWhite", segs=20)
        mb.add_cyl(tu, tv, 0.08, Z_FLR + 0.02, Z_FLR + 0.718, "OSLC_Chrome", segs=12)
        mb.add_cyl(tu, tv, 0.34, Z_FLR + 0.002, Z_FLR + 0.02, "OSLC_Charcoal", segs=14)
        # Table centerpiece brass bud vase & teal ceramic coffee mugs
        mb.add_cyl(tu, tv, 0.055, Z_FLR + 0.767, Z_FLR + 0.94, "OSLC_Brass", segs=10)
        mb.add_cyl(tu + 0.34, tv - 0.18, 0.038, Z_FLR + 0.767, Z_FLR + 0.86, "OSLC_ChairTeal", segs=10)
        mb.add_cyl(tu - 0.30, tv + 0.22, 0.038, Z_FLR + 0.767, Z_FLR + 0.86, "OSLC_Porcelain", segs=10)
        for (du, dv, f) in [(0, -1.18, "+y"), (0, 1.18, "-y"), (-1.18, 0, "+x"), (1.18, 0, "-x")]:
            _add_office_chair(mb, tu + du, tv + dv, Z_FLR + 0.002, facing=f, seat_mat="OSLC_ChairTeal")
    # Articulated Fellowship Hospitality Kitchenette along North Wall (u = -16.20..-12.90, v = +8.75..+9.44)!
    cz0, cz1 = Z_FLR + 0.004, Z_FLR + 0.90
    ck = cz0 + 0.10
    mb.add_box(-16.18, -12.92, 8.85, 9.44, cz0, ck - 0.002, "OSLC_Charcoal")  # Recessed toe-kick
    mb.add_box(-16.20, -14.85, 8.78, 9.44, ck, cz1, "OSLC_OakWood")
    mb.add_box(-14.35, -12.90, 8.78, 9.44, ck, cz1, "OSLC_OakWood")
    mb.add_box(-14.85, -14.35, 8.78, 8.935, ck, cz1, "OSLC_OakWood")
    mb.add_box(-14.85, -14.35, 9.265, 9.44, ck, cz1, "OSLC_OakWood")
    for pu in (-15.85, -15.20, -13.95, -13.25):
        mb.add_box(pu - 0.05, pu + 0.05, 8.755, 8.778, cz1 - 0.10, cz1 - 0.08, "OSLC_Chrome")
        mb.add_box(pu - 0.012, pu + 0.012, 8.755, 8.778, cz1 - 0.42, cz1 - 0.25, "OSLC_Chrome")
    mb.add_box(-16.22, -14.85, 8.76, 9.44, cz1 + 0.002, cz1 + 0.05, "OSLC_Granite")
    mb.add_box(-14.35, -12.88, 8.76, 9.44, cz1 + 0.002, cz1 + 0.05, "OSLC_Granite")
    mb.add_box(-14.85, -14.35, 8.76, 8.935, cz1 + 0.002, cz1 + 0.05, "OSLC_Granite")
    mb.add_box(-14.85, -14.35, 9.265, 9.44, cz1 + 0.002, cz1 + 0.05, "OSLC_Granite")
    _add_recessed_sink(mb, -14.60, 9.10, cz1 + 0.05, facing="-y", mat="OSLC_Stainless", hx=0.25, hy=0.165, depth=0.15)
    mb.add_box(-16.20, -12.90, 9.41, 9.44, cz1 + 0.055, Z_FLR + 1.54, "OSLC_SubwayTile")  # Backsplash!
    for cu0, cu1 in [(-16.20, -15.05), (-14.15, -12.90)]:
        mb.add_box(cu0, cu1, 9.04, 9.44, Z_FLR + 1.545, Z_FLR + 2.38, "OSLC_OakWood")
        for di in range(2):
            dx = cu0 + (di + 0.5) * ((cu1 - cu0) / 2.0)
            mb.add_box(dx - 0.012, dx + 0.012, 9.02, 9.038, Z_FLR + 1.62, Z_FLR + 1.78, "OSLC_Chrome")
    # Microwave & Coffee Urn on Fellowship Kitchenette counter + Stainless Fridge!
    mb.add_box(-13.85, -13.20, 8.88, 9.34, cz1 + 0.055, cz1 + 0.40, "OSLC_Stainless")
    mb.add_box(-13.80, -13.42, 8.865, 8.878, cz1 + 0.11, cz1 + 0.34, "OSLC_Charcoal")
    mb.add_cyl(-15.55, 9.08, 0.13, cz1 + 0.055, cz1 + 0.46, "OSLC_Stainless", segs=12)
    mb.add_box(-16.20, -15.40, 7.80, 8.55, Z_FLR + 0.002, Z_FLR + 1.88, "OSLC_Stainless")
    mb.add_box(-15.395, -15.375, 8.12, 8.15, Z_FLR + 1.15, Z_FLR + 1.55, "OSLC_Chrome")
    for lv in (2.0, 6.0):
        mb.add_box(-15.2, -7.2, lv - 0.10, lv + 0.10, ZC - 0.14, ZC - 0.04, "OSLC_LightEmit")

    # =========================================================================
    # 4. PASTOR'S STUDY & CHURCH OFFICE (u = -16.35..-10.82, v = +9.62..+14.05)
    # =========================================================================
    # Dual-leaf partition between Pastor's Study (Plaster) & ADA Restroom (SubwayTile) at u = -10.82..-10.66!
    mb.add_box(-10.82, -10.742, 9.62, 14.05, Z_FLR + 0.002, ZC, "OSLC_Plaster")
    mb.add_box(-10.738, -10.66, 9.62, 14.05, Z_FLR + 0.002, ZC, "OSLC_SubwayTile")
    # Executive Walnut Pastor's Desk, Un-Mirrored Monitor, Brass Desk Lamp, Woven Rug, Swivel Chair & 2 Guest Chairs!
    mb.add_box(-15.00, -12.10, 10.30, 13.15, Z_FLR + 0.002, Z_FLR + 0.012, "OSLC_RugCream")
    mb.add_box(-14.60, -12.60, 11.40, 12.25, Z_FLR + 0.72, Z_FLR + 0.77, "OSLC_Walnut")
    mb.add_box(-14.56, -14.08, 11.44, 12.21, Z_FLR + 0.014, Z_FLR + 0.718, "OSLC_Walnut")
    mb.add_box(-13.12, -12.64, 11.44, 12.21, Z_FLR + 0.014, Z_FLR + 0.718, "OSLC_Walnut")
    mb.add_box(-13.75, -13.45, 11.72, 11.96, Z_FLR + 0.772, Z_FLR + 0.79, "OSLC_Charcoal")
    mb.add_box(-13.63, -13.57, 11.81, 11.87, Z_FLR + 0.792, Z_FLR + 0.90, "OSLC_Charcoal")
    mb.add_box(-13.90, -13.30, 11.81, 11.87, Z_FLR + 0.902, Z_FLR + 1.26, "OSLC_Charcoal")
    # Un-mirrored front-facing monitor screen (-y normal, left=-13.88 -> right=-13.32!)
    mb.add_quad((-13.88, 11.805, Z_FLR+0.92), (-13.32, 11.805, Z_FLR+0.92), (-13.32, 11.805, Z_FLR+1.24), (-13.88, 11.805, Z_FLR+1.24), "OSLC_Tex_Livestream")
    mb.add_cyl(-12.92, 11.96, 0.08, Z_FLR + 0.772, Z_FLR + 0.80, "OSLC_Brass", segs=12)
    mb.add_cyl(-12.92, 11.96, 0.014, Z_FLR + 0.802, Z_FLR + 1.14, "OSLC_Brass", segs=8)
    mb.add_cyl(-12.92, 11.96, 0.11, Z_FLR + 1.08, Z_FLR + 1.24, "OSLC_LightEmit", segs=12)
    _add_office_chair(mb, -13.60, 12.75, Z_FLR + 0.014, facing="-y", seat_mat="OSLC_Charcoal")
    _add_office_chair(mb, -14.10, 10.75, Z_FLR + 0.014, facing="+y", seat_mat="OSLC_ChairTeal")
    _add_office_chair(mb, -13.10, 10.75, Z_FLR + 0.014, facing="+y", seat_mat="OSLC_ChairTeal")
    # Open-Front 5-Shelf Walnut Theological Bookcase facing WEST (-x) w/ Colorful Theological Books + Framed Luther Rose Art!
    mb.add_box(-10.87, -10.83, 10.40, 13.20, Z_FLR + 0.002, Z_FLR + 1.96, "OSLC_Walnut")       # Back panel against East wall
    mb.add_box(-11.24, -10.872, 10.40, 10.46, Z_FLR + 0.002, Z_FLR + 1.96, "OSLC_Walnut")      # South side cheek
    mb.add_box(-11.24, -10.872, 13.14, 13.20, Z_FLR + 0.002, Z_FLR + 1.96, "OSLC_Walnut")      # North side cheek
    book_mats = ["OSLC_HymnalRed", "OSLC_BookNavy", "OSLC_BookGold", "OSLC_BookGreen", "OSLC_OakWood"]
    for si, sz in enumerate([0.04, 0.42, 0.80, 1.18, 1.56, 1.92]):
        mb.add_box(-11.24, -10.872, 10.462, 13.138, Z_FLR + sz, Z_FLR + sz + 0.036, "OSLC_Walnut")
        if si < 5:
            bv = 10.54
            bi = 0
            while bv < 12.98:
                bw = 0.048 + 0.014 * ((si + bi) % 3)
                bh = 0.22 + 0.045 * ((si * 3 + bi) % 3)
                bm = book_mats[(si * 2 + bi) % len(book_mats)]
                if (si + bi) % 7 != 4:
                    mb.add_box(-11.18, -10.90, bv, bv + bw, Z_FLR + sz + 0.038, Z_FLR + sz + 0.038 + bh, bm)
                bv += bw + 0.012
                bi += 1
    add_framed_art(mb, "-x", -10.825, 11.80, 2.75, 0.72, 0.88, "OSLC_Tex_OfficeArt", frame_mat="OSLC_OakWood")
    mb.add_cyl(-13.60, 11.80, 0.28, ZC - 0.09, ZC - 0.01, "OSLC_LightEmit", segs=16)

    # =========================================================================
    # 5. 4-WALL SUBWAY-TILED 1F ADA RESTROOM (u = -10.65..-6.20, v = +9.62..+14.05, Window 100% CLEAR of Stall!)
    # =========================================================================
    mb.add_box(-6.24, -6.185, 9.62, 14.05, Z_FLR + 0.002, ZC, "OSLC_SubwayTile")  # East restroom subway tile wall!
    # West-Wall Oak & Granite Vanity w/ Genuine Hollow Recessed Porcelain Sink, Chrome Faucet, Soap Dispenser & Mirror!
    vz0, vz1 = Z_FLR + 0.74, Z_FLR + 0.86
    mb.add_box(-10.64, -10.02, 10.42, 13.08, Z_FLR + 0.58, Z_FLR + 0.715, "OSLC_OakWood")  # Warm oak vanity apron cleanly clear of sink bowl!
    mb.add_box(-10.64, -9.96, 10.40, 11.55, vz0, vz1, "OSLC_Granite")
    mb.add_box(-10.64, -9.96, 12.05, 13.10, vz0, vz1, "OSLC_Granite")
    mb.add_box(-10.64, -10.465, 11.55, 12.05, vz0, vz1, "OSLC_Granite")
    mb.add_box(-10.135, -9.96, 11.55, 12.05, vz0, vz1, "OSLC_Granite")
    _add_recessed_sink(mb, -10.30, 11.80, vz1, facing="+x", mat="OSLC_Porcelain", hx=0.165, hy=0.25, depth=0.14)
    mb.add_cyl(-10.50, 12.14, 0.032, vz1 + 0.002, vz1 + 0.14, "OSLC_Chrome", segs=12)  # Soap dispenser!
    mb.add_box(-10.65, -10.62, 10.60, 12.90, Z_FLR + 1.08, Z_FLR + 2.08, "OSLC_Chrome")
    mb.add_quad((-10.618, 10.64, Z_FLR+1.12), (-10.618, 12.86, Z_FLR+1.12), (-10.618, 12.86, Z_FLR+2.04), (-10.618, 10.64, Z_FLR+2.04), "OSLC_Mirror")
    mb.add_box(-10.64, -10.56, 10.75, 12.75, Z_FLR + 2.14, Z_FLR + 2.22, "OSLC_LightEmit")
    # Stainless Paper Towel Dispenser & Waste Bin
    mb.add_box(-10.64, -10.46, 13.25, 13.68, Z_FLR + 1.16, Z_FLR + 1.66, "OSLC_Stainless")
    mb.add_box(-10.64, -10.30, 13.23, 13.70, Z_FLR + 0.002, Z_FLR + 0.68, "OSLC_Stainless")
    # Complete Enclosed-Ajar NE ADA Stall (u=-8.36..-6.24, 100% CLEAR of North frosted window u=-10.10..-8.90!) w/ Toilet & Grab Bars!
    mb.add_box(-8.36, -8.30, 12.22, 14.02, Z_FLR + 0.30, Z_FLR + 2.00, "OSLC_StallSlate")
    mb.add_box(-8.38, -8.26, 12.11, 12.21, Z_FLR + 0.142, Z_FLR + 2.06, "OSLC_StallSlate")
    mb.add_box(-8.40, -8.24, 12.09, 12.23, Z_FLR + 0.002, Z_FLR + 0.14, "OSLC_Stainless")
    mb.add_box(-6.36, -6.24, 12.11, 12.21, Z_FLR + 0.142, Z_FLR + 2.06, "OSLC_StallSlate")
    mb.add_box(-6.38, -6.24, 12.09, 12.23, Z_FLR + 0.002, Z_FLR + 0.14, "OSLC_Stainless")
    mb.add_box(-8.38, -6.24, 12.13, 12.20, Z_FLR + 2.065, Z_FLR + 2.12, "OSLC_Stainless")  # Top stainless headrail!
    # Solid 6-face closed ajar ADA stall door (0 hollow edge slit!)
    da = math.atan2(-0.72, -0.20)
    dca, dsa = math.cos(da), math.sin(da)
    def door_pt(lx, ly, lz): return (-8.32 + lx*dca - ly*dsa, 12.10 + lx*dsa + ly*dca, lz)
    mb.add_rbox(door_pt, 0.0, 0.75, -0.016, 0.016, Z_FLR + 0.30, Z_FLR + 1.98, "OSLC_StallSlate")
    _add_toilet(mb, -7.25, 14.02, Z_FLR + 0.002, facing="-y")
    mb.add_cyl(-7.80, -6.70, 0.018, 13.96, Z_FLR + 0.88, "OSLC_Chrome", segs=10, axis="x")
    mb.add_cyl(-6.30, 12.60, 0.018, 13.90, Z_FLR + 0.88, "OSLC_Chrome", segs=10, axis="y")
    mb.add_box(-6.34, -6.25, 13.05, 13.25, Z_FLR + 0.62, Z_FLR + 0.74, "OSLC_Chrome")  # TP dispenser
    mb.add_cyl(-8.40, 11.40, 0.28, ZC - 0.09, ZC - 0.01, "OSLC_LightEmit", segs=16)

    # =========================================================================
    # 6. WEST WING & ENTRY VESTIBULE ACOUSTIC CEILING SLABS ON mb_ceil (SW Narthex opens upward to honey-oak cathedral vault!)
    # =========================================================================
    mb_ceil.add_box(-16.40, -6.185, -0.448, 14.115, ZC + 0.005, ZC + 0.08, "OSLC_AcousticCeil")
    mb_ceil.add_box(-12.06, -6.185, -7.24, -0.452, 3.60, 3.65, "OSLC_AcousticCeil")
