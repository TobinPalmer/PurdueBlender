"""Floor 2 East Pavilion Interiors for Joyful Journey: Executive Director & Care-Team Nursing Office + Family Consultation Suite."""
import math
from jj_core import (
    U_CE, U_E, V_ES, V_CN, Z_F2, Z_EAVE2,
    add_beveled_box, add_framed_art,
)
from jj_exterior import TW
from jj_interior_f1 import _add_lined_wall_v, _add_lined_wall_u, _add_plush_sofa


def _add_swivel_chair(mb, cu, cv, z0, facing="+u", mat="JJ_SofaSage"):
    """Grounded 5-star executive office swivel chair w/ curved backrest (0 SAT!)."""
    ang = {"+v": 0.0, "-v": math.pi, "+u": -math.pi * 0.5, "-u": math.pi * 0.5}[facing]
    ca, sa = math.cos(ang), math.sin(ang)
    def pt(lu, lv, lz): return (cu + lu * ca - lv * sa, cv + lu * sa + lv * ca, z0 + lz)
    mb.add_cyl(cu, cv, 0.030, z0 + 0.06, z0 + 0.44, "JJ_DarkBronze", segs=8)
    for k in range(5):
        a = k * 2 * math.pi / 5.0
        px, py = cu + 0.26 * math.cos(a), cv + 0.26 * math.sin(a)
        mb.add_cyl(px, py, 0.024, z0, z0 + 0.055, "JJ_DarkBronze", segs=6)
        mb.add_quad((cu, cv, z0 + 0.06), (px, py, z0 + 0.055), (px, py, z0 + 0.085), (cu, cv, z0 + 0.10), "JJ_DarkBronze")
    add_beveled_box(mb, cu - 0.23, cu + 0.23, cv - 0.23, cv + 0.23, z0 + 0.44, z0 + 0.51, 0.025, mat)
    # Solid twin backrest spine posts connecting seat cleanly to curved backrest!
    for lu in (-0.11, 0.11):
        p = pt(lu, -0.21, 0.0)
        mb.add_cyl(p[0], p[1], 0.016, z0 + 0.49, z0 + 0.72, "JJ_DarkBronze", segs=6)
    for k in range(5):
        a0, a1 = -0.65 + 1.30 * (k / 5.0), -0.65 + 1.30 * ((k + 1) / 5.0)
        x0, y0 = 0.32 * math.sin(a0), -0.23 + 0.32 * (1 - math.cos(a0)) * 0.35
        x1, y1 = 0.32 * math.sin(a1), -0.23 + 0.32 * (1 - math.cos(a1)) * 0.35
        t = 0.035
        mb.add_quad(pt(x0, y0, 0.56), pt(x1, y1, 0.56), pt(x1, y1, 0.94), pt(x0, y0, 0.94), mat)
        mb.add_quad(pt(x1, y1 - t, 0.56), pt(x0, y0 - t, 0.56), pt(x0, y0 - t, 0.94), pt(x1, y1 - t, 0.94), mat)
        mb.add_quad(pt(x0, y0, 0.94), pt(x1, y1, 0.94), pt(x1, y1 - t, 0.94), pt(x0, y0 - t, 0.94), mat)


def build_floor2_suite(mb_f2, mb_roof):
    """Build complete walkable 2F East Pavilion Suite (placed on mb_f2 so F1 cutaway hides it cleanly, 2F ceiling on mb_roof!)."""
    z0 = Z_F2 + 0.02  # 3.20m top of oak 2F plank flooring
    zc = Z_EAVE2 - 0.14  # 5.81m 2F interior ceiling (strictly 6cm below 2F hip roof soffit zf=5.87m -> ZERO coplanar Z-fighting!)
    tl = 0.065

    # 1. 2F OAK PLANK FLOOR SLAB (matching exact stairwell opening cutout U=10.6..15.2, V=3.2..5.5!)
    mb_f2.add_box(U_CE + TW + tl, U_E - TW - tl, V_ES + TW + tl, 3.18, Z_F2 - 0.06, z0, "JJ_OakPlank")
    mb_f2.add_box(U_CE + TW + tl, 10.60, 3.18, V_CN - TW - tl, Z_F2 - 0.06, z0, "JJ_OakPlank")
    mb_f2.add_box(15.20, U_E - TW - tl, 3.18, V_CN - TW - tl, Z_F2 - 0.06, z0, "JJ_OakPlank")

    # 2. 2F FULL INTERIOR DRYWALL PERIMETER LINERS (0 raw exterior siding indoors, 0 blocked glazing!)
    _add_lined_wall_v(mb_f2, V_ES + TW + 0.005, V_ES + TW + tl, U_CE + TW + tl, U_E - TW - tl, z0, zc, [(11.10, 12.40, 3.95, 5.35), (14.80, 16.10, 3.95, 5.35)])
    _add_lined_wall_u(mb_f2, U_E - TW - tl, U_E - TW - 0.005, V_ES + TW + tl, V_CN - TW - tl, z0, zc, [(-1.05, 0.45, 3.80, 5.55)])
    _add_lined_wall_v(mb_f2, V_CN - TW - tl, V_CN - TW - 0.005, U_CE + TW + tl, U_E - TW - tl, z0, zc, [(12.50, 14.90, 4.00, 5.30)])
    mb_f2.add_box(U_CE + TW + 0.005, U_CE + TW + tl, V_ES + TW + tl, V_CN - TW - tl, z0, zc, "JJ_SageWall")

    # 2F Ceiling + Warm Flush LED Luminaires (placed on mb_roof so 2F cutaway hides ceiling cleanly, strictly below zf=5.87m!)
    mb_roof.add_box(U_CE + TW, U_E - TW, V_ES + TW, V_CN - TW, zc, zc + 0.05, "JJ_Drywall")
    for (lu, lv) in [(12.4, -3.2), (15.6, -3.2), (12.4, 0.8), (15.6, 0.8)]:
        mb_roof.add_cyl(lu, lv, 0.22, zc - 0.03, zc, "JJ_Brass", segs=12)
        mb_roof.add_cyl(lu, lv, 0.18, zc - 0.04, zc - 0.03, "JJ_LightEmit", segs=12)

    # Continuous White Baseboards around 2F perimeter (0 SAT, clear of bookcase & nursing cabinet!)
    mb_f2.add_box(U_CE + TW + tl + 0.002, U_E - TW - tl - 0.002, V_ES + TW + tl + 0.002, V_ES + TW + tl + 0.024, z0, z0 + 0.11, "JJ_WhiteTrim")
    mb_f2.add_box(U_E - TW - tl - 0.024, U_E - TW - tl - 0.002, V_ES + TW + tl + 0.026, 0.94, z0, z0 + 0.11, "JJ_WhiteTrim")
    mb_f2.add_box(U_E - TW - tl - 0.024, U_E - TW - tl - 0.002, 2.86, V_CN - TW - tl - 0.026, z0, z0 + 0.11, "JJ_WhiteTrim")
    mb_f2.add_box(15.26, U_E - TW - tl - 0.002, V_CN - TW - tl - 0.024, V_CN - TW - tl - 0.002, z0, z0 + 0.11, "JJ_WhiteTrim")
    mb_f2.add_box(U_CE + TW + tl + 0.002, U_CE + TW + tl + 0.024, -3.38, V_CN - TW - tl - 0.026, z0, z0 + 0.11, "JJ_WhiteTrim")
    mb_f2.add_box(U_CE + TW + tl + 0.002, 10.58, V_CN - TW - tl - 0.024, V_CN - TW - tl - 0.002, z0, z0 + 0.11, "JJ_WhiteTrim")

    # Stairwell Opening White Drywall Rim Fascia sealing all 4 joist edges (Z = 2.98..3.195, INT-R1-2!)
    mb_f2.add_box(10.60, 15.20, 3.165, 3.195, 2.98, z0 - 0.002, "JJ_Drywall")
    mb_f2.add_box(10.60, 15.20, V_CN - TW - tl - 0.025, V_CN - TW - tl - 0.002, 2.98, z0 - 0.002, "JJ_Drywall")
    mb_f2.add_box(10.585, 10.615, 3.20, V_CN - TW - tl - 0.03, 2.98, z0 - 0.002, "JJ_Drywall")
    mb_f2.add_box(15.185, 15.215, 3.20, V_CN - TW - tl - 0.03, 2.98, z0 - 0.002, "JJ_Drywall")

    # 3. 2F STAIRWELL GUARDRAIL BALUSTRADE (leaving U=9.8..10.8 open for stair egress!)
    mb_f2.add_box(10.60, 15.20, 3.04, 3.16, z0 + 0.96, z0 + 1.03, "JJ_Walnut")
    for pu in (10.66, 12.90, 15.14):
        mb_f2.add_box(pu - 0.05, pu + 0.05, 3.05, 3.15, z0, z0 + 0.955, "JJ_Walnut")
    for k in range(18):
        bu = 10.88 + k * 0.235
        mb_f2.add_box(bu - 0.018, bu + 0.018, 3.08, 3.12, z0, z0 + 0.955, "JJ_WhiteTrim")
    mb_f2.add_box(15.14, 15.24, 3.17, V_CN - TW - tl, z0 + 0.96, z0 + 1.03, "JJ_Walnut")
    for k in range(9):
        bv = 3.36 + k * 0.24
        mb_f2.add_box(15.17, 15.21, bv - 0.018, bv + 0.018, z0, z0 + 0.955, "JJ_WhiteTrim")

    # 4. EXECUTIVE DIRECTOR & CARE-TEAM NURSING OFFICE + FAMILY CONSULTATION SUITE!
    add_framed_art(mb_f2, "+u", U_CE + TW + tl, -1.60, z0 + 1.72, 1.85, 0.90, "JJ_Tex_NurseSign", "JJ_OakWood")
    add_framed_art(mb_f2, "+u", U_CE + TW + tl, 1.40, z0 + 1.72, 1.25, 1.25, "JJ_Tex_ArtWabash", "JJ_OakWood")  # Unique 5th artwork!
    # Articulated Executive Oak Desk w/ Toe-Kick, 3 Recessed Walnut Front Panels, Leather Blotter, Brass Desk Lamp & Care-Portal Monitor!
    mb_f2.add_box(11.46, 13.54, -2.04, -1.16, z0, z0 + 0.08, "JJ_DarkBronze")          # Recessed toe-kick
    mb_f2.add_box(11.40, 13.60, -2.10, -1.10, z0 + 0.08, z0 + 0.74, "JJ_Walnut")
    for pk in range(3):
        pu0 = 11.48 + pk * 0.69
        mb_f2.add_box(pu0, pu0 + 0.62, -2.122, -2.102, z0 + 0.14, z0 + 0.68, "JJ_OakWood")  # South recessed panels
        mb_f2.add_box(pu0, pu0 + 0.62, -1.098, -1.076, z0 + 0.14, z0 + 0.68, "JJ_OakWood")  # North front panels
    mb_f2.add_box(11.34, 13.66, -2.16, -1.04, z0 + 0.742, z0 + 0.79, "JJ_OakWood")
    mb_f2.add_box(12.10, 12.90, -1.48, -1.08, z0 + 0.792, z0 + 0.802, "JJ_Leather")         # Leather blotter pad
    # Warm Brass Banker's Desk Lamp on East corner of Executive Desk
    mb_f2.add_cyl(13.32, -1.78, 0.09, z0 + 0.792, z0 + 0.82, "JJ_Brass", segs=16)
    mb_f2.add_cyl(13.32, -1.78, 0.018, z0 + 0.822, z0 + 1.14, "JJ_Brass", segs=10)
    mb_f2.add_lathe(13.32, -1.78, [(z0 + 1.10, 0.16), (z0 + 1.24, 0.09)], "JJ_SofaSage", segs=20, smooth=True)
    # Grounded Care-Portal Monitor + Keyboard
    mb_f2.add_box(12.35, 12.65, -1.65, -1.482, z0 + 0.792, z0 + 0.81, "JJ_DarkBronze")
    mb_f2.add_box(12.47, 12.53, -1.58, -1.52, z0 + 0.812, z0 + 0.92, "JJ_DarkBronze")
    mb_f2.add_box(12.16, 12.84, -1.58, -1.53, z0 + 0.922, z0 + 1.32, "JJ_DarkBronze")
    mb_f2.add_quad((12.82, -1.525, z0 + 0.94), (12.18, -1.525, z0 + 0.94), (12.18, -1.525, z0 + 1.30), (12.82, -1.525, z0 + 1.30), "JJ_Tex_CareMonitor")
    mb_f2.add_box(12.28, 12.72, -1.32, -1.16, z0 + 0.804, z0 + 0.822, "JJ_DarkBronze")
    _add_swivel_chair(mb_f2, 12.50, -0.45, z0, facing="-v", mat="JJ_SofaSage")
    # Family Consultation Armchairs & Round Oak Side Table (South-East bay overlooking Salisbury & Lindberg!)
    mb_f2.add_box(11.00, 16.80, -5.60, -2.60, z0 + 0.002, z0 + 0.015, "JJ_RugBorder")
    mb_f2.add_box(11.25, 16.55, -5.35, -2.85, z0 + 0.016, z0 + 0.022, "JJ_RugWarm")
    _add_plush_sofa(mb_f2, 12.60, -4.75, z0 + 0.024, length=1.15, facing="+v", mat="JJ_SofaCream", pillow_mat="JJ_PillowGold")
    _add_plush_sofa(mb_f2, 15.20, -4.75, z0 + 0.024, length=1.15, facing="+v", mat="JJ_SofaSage", pillow_mat="JJ_PillowCoral")
    mb_f2.add_cyl(13.90, -4.55, 0.42, z0 + 0.50, z0 + 0.55, "JJ_OakWood", segs=28)
    mb_f2.add_cyl(13.90, -4.55, 0.06, z0 + 0.024, z0 + 0.498, "JJ_Walnut", segs=12)
    # Articulated Nursing Wellness Supply Cabinet (Shaker doors + brass pulls + vitals monitor) along East-North wall!
    mb_f2.add_box(16.90, 17.60, 1.00, 2.80, z0 + 0.08, z0 + 0.88, "JJ_CreamCab")
    mb_f2.add_box(16.95, 17.55, 1.04, 2.76, z0, z0 + 0.08, "JJ_DarkBronze")
    for k in range(3):
        kv = 1.06 + k * 0.58
        mb_f2.add_box(16.875, 16.898, kv, kv + 0.52, z0 + 0.13, z0 + 0.82, "JJ_CreamCab")
        mb_f2.add_box(16.855, 16.873, kv + 0.22, kv + 0.30, z0 + 0.62, z0 + 0.74, "JJ_Brass")
        mb_f2.add_box(17.125, 17.148, kv, kv + 0.52, z0 + 1.50, z0 + 2.10, "JJ_CreamCab")
        mb_f2.add_box(17.105, 17.123, kv + 0.22, kv + 0.30, z0 + 1.56, z0 + 1.68, "JJ_Brass")
    mb_f2.add_box(16.86, 17.62, 0.96, 2.84, z0 + 0.882, z0 + 0.93, "JJ_Granite")
    mb_f2.add_box(17.15, 17.60, 1.00, 2.80, z0 + 1.45, z0 + 2.15, "JJ_CreamCab")  # Upper medical cabinet
    mb_f2.add_box(17.02, 17.48, 1.30, 1.85, z0 + 0.935, z0 + 1.15, "JJ_PaintBlue") # Wellness vitals kit box
    mb_f2.add_box(17.06, 17.44, 2.05, 2.45, z0 + 0.935, z0 + 1.12, "JJ_Porcelain") # First-aid supply organizer
    # Stocked Care-Team Binder Bookcase on West wall (U=9.8..10.3, V=-5.4..-3.4)
    mb_f2.add_box(9.78, 9.83, -5.40, -3.40, z0, z0 + 1.88, "JJ_Walnut")
    mb_f2.add_box(9.835, 10.30, -5.40, -5.34, z0, z0 + 1.88, "JJ_Walnut")
    mb_f2.add_box(9.835, 10.30, -3.46, -3.40, z0, z0 + 1.88, "JJ_Walnut")
    mb_f2.add_box(9.78, 10.30, -5.40, -3.40, z0 + 1.882, z0 + 1.93, "JJ_Walnut")
    for sh in range(4):
        sz = z0 + 0.20 + sh * 0.42
        mb_f2.add_box(9.835, 10.28, -5.335, -3.465, sz, sz + 0.03, "JJ_OakWood")
        for bk in range(8):
            by = -5.24 + bk * 0.21
            mb_f2.add_box(9.88, 10.24, by, by + 0.14, sz + 0.035, sz + 0.28, "JJ_SofaSage" if bk % 3 == 0 else ("JJ_PaintBlue" if bk % 3 == 1 else "JJ_PillowGold"))
