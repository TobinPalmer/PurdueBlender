"""Bespoke retail bank & office furniture primitives for Rank 231: Horizon Bank (0 SAT, hollow sinks, sculpted chairs)."""
from __future__ import annotations

import math
import random
from horizon_core import MeshBuilder


def add_office_chair_uv(mb: MeshBuilder, uc: float, vc: float, z0: float, yaw_deg: float = 0.0, mat: str = "leather_dark") -> None:
    """Sculpted 3-tier beveled executive bank swivel chair on chrome pedestal + 5-star base (0 SAT)."""
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def _p(du: float, dv: float) -> tuple[float, float]:
        return (uc + du * ca - dv * sa, vc + du * sa + dv * ca)

    # 5-star chrome base + casters (strictly >= 8 mm vertical clearances -> 0 SAT!)
    for k in range(5):
        a = yaw_deg + k * 72.0
        ra = math.radians(a)
        mb.add_box_rot_uv(uc + 0.14 * math.cos(ra), vc + 0.14 * math.sin(ra), z0 + 0.040, z0 + 0.068, 0.28, 0.04, a, "chrome_metal")
        mb.add_cyl_uv(uc + 0.26 * math.cos(ra), vc + 0.26 * math.sin(ra), z0 + 0.008, z0 + 0.032, 0.022, 0.022, "sign_charcoal", segs=10)
    mb.add_cyl_uv(uc, vc, z0 + 0.076, z0 + 0.420, 0.028, 0.024, "chrome_metal", segs=12)
    # Tiered beveled seat cushion
    mb.add_box_rot_uv(uc, vc, z0 + 0.428, z0 + 0.468, 0.50, 0.48, yaw_deg, mat)
    mb.add_box_rot_uv(uc, vc, z0 + 0.476, z0 + 0.508, 0.46, 0.44, yaw_deg, mat)
    # Sculpted contoured backrest & upper lumbar bolster
    bu, bv = _p(-0.22, 0.0)
    mb.add_box_rot_uv(bu, bv, z0 + 0.516, z0 + 0.960, 0.075, 0.46, yaw_deg, mat)
    hu, hv = _p(-0.22, 0.0)
    mb.add_box_rot_uv(hu, hv, z0 + 0.968, z0 + 1.032, 0.068, 0.36, yaw_deg, mat)
    # Armrests & chrome supports
    for side in (-0.24, 0.24):
        au, av = _p(-0.02, side)
        mb.add_box_rot_uv(au, av, z0 + 0.648, z0 + 0.684, 0.34, 0.055, yaw_deg, mat)
        su, sv = _p(0.02, side)
        mb.add_box_rot_uv(su, sv, z0 + 0.478, z0 + 0.640, 0.032, 0.032, yaw_deg, "chrome_metal")


def add_club_armchair_uv(mb: MeshBuilder, uc: float, vc: float, z0: float, yaw_deg: float = 0.0, mat: str = "leather_cognac") -> None:
    """Tailored beveled leather banking lounge armchair on 4 tapered walnut legs (>=8 mm clear joints -> 0 SAT!)."""
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def _p(du: float, dv: float) -> tuple[float, float]:
        return (uc + du * ca - dv * sa, vc + du * sa + dv * ca)

    for du in (-0.28, 0.28):
        for dv in (-0.30, 0.30):
            lu, lv = _p(du, dv)
            mb.add_cyl_uv(lu, lv, z0 + 0.028, z0 + 0.160, 0.026, 0.034, "walnut_trim", segs=10)
    mb.add_box_rot_uv(uc, vc, z0 + 0.168, z0 + 0.312, 0.72, 0.74, yaw_deg, mat)
    su, sv = _p(0.06, 0.0)
    mb.add_box_rot_uv(su, sv, z0 + 0.320, z0 + 0.440, 0.50, 0.50, yaw_deg, mat)
    bu, bv = _p(-0.28, 0.0)
    mb.add_box_rot_uv(bu, bv, z0 + 0.324, z0 + 0.840, 0.14, 0.68, yaw_deg, mat)
    for side in (-0.32, 0.32):
        au, av = _p(0.05, side)
        mb.add_box_rot_uv(au, av, z0 + 0.324, z0 + 0.620, 0.50, 0.09, yaw_deg, mat)


def add_desk_workstation_uv(
    mb: MeshBuilder, uc: float, vc: float, z0: float,
    width: float = 1.68, depth: float = 0.80, face_dir: str = "-u",
    wood_mat: str = "walnut_trim", dual_monitor: bool = True,
) -> None:
    """Articulated executive banking desk w/ drawer fronts, brass pulls, active glowing Horizon terminal(s) & lamp."""
    # face_dir is the direction the seated banker faces!
    hw, hd = 0.5 * width, 0.5 * depth
    if face_dir in ("+u", "-u"):
        lu, lv = depth, width
        su = 1 if face_dir == "+u" else -1
        mb.add_box_uv(uc - hd, uc + hd, vc - hw, vc + hw, z0 + 0.72, z0 + 0.765, wood_mat)
        # Left & right drawer pedestals
        mb.add_box_uv(uc - hd + 0.03, uc + hd - 0.03, vc - hw + 0.04, vc - hw + 0.44, z0 + 0.024, z0 + 0.712, wood_mat)
        mb.add_box_uv(uc - hd + 0.03, uc + hd - 0.03, vc + hw - 0.44, vc + hw - 0.04, z0 + 0.024, z0 + 0.712, wood_mat)
        # Modesty panel on visitor side (+su)
        mb.add_box_uv(uc + su * (hd - 0.10), uc + su * (hd - 0.04), vc - hw + 0.45, vc + hw - 0.45, z0 + 0.14, z0 + 0.712, wood_mat)
        # Articulated drawer fronts + brass handles on banker side (-su)
        df_u0 = uc - su * (hd - 0.008)
        df_u1 = uc - su * (hd - 0.022)
        for p_v0, p_v1 in ((vc - hw + 0.06, vc - hw + 0.42), (vc + hw - 0.42, vc + hw - 0.06)):
            for dz in (0.08, 0.30, 0.52):
                mb.add_box_uv(min(df_u0, df_u1), max(df_u0, df_u1), p_v0, p_v1, z0 + dz, z0 + dz + 0.18, "oak_cabinet")
                p_h = uc - su * (hd + 0.008)
                mb.add_box_uv(min(p_h, df_u0), max(p_h, df_u0), 0.5 * (p_v0 + p_v1) - 0.06, 0.5 * (p_v0 + p_v1) + 0.06, z0 + dz + 0.08, z0 + dz + 0.105, "brass_metal")
        # Active glowing Horizon banking monitor(s) facing banker (-su)
        offs = (-0.28, 0.28) if dual_monitor else (0.0,)
        mu = uc + su * 0.16
        scr_dir = "-u" if su > 0 else "+u"
        for ov in offs:
            mb.add_box_uv(mu - 0.07, mu + 0.07, vc + ov - 0.09, vc + ov + 0.09, z0 + 0.774, z0 + 0.794, "sign_charcoal")
            mb.add_box_uv(mu - 0.025, mu + 0.025, vc + ov - 0.025, vc + ov + 0.025, z0 + 0.802, z0 + 0.90, "sign_charcoal")
            mb.add_box_uv(mu - 0.02, mu + 0.02, vc + ov - 0.25, vc + ov + 0.25, z0 + 0.908, z0 + 1.24, "sign_charcoal")
            mb.add_sign_quad_uv(mu - su * 0.032, vc + ov, z0 + 1.074, 0.46, 0.30, scr_dir, "tex_teller_screen")
        # Desk brass lamp
        lu_p, lv_p = uc + su * 0.16, vc + hw - 0.22
        mb.add_cyl_uv(lu_p, lv_p, z0 + 0.774, z0 + 0.798, 0.075, 0.075, "brass_metal", segs=16)
        mb.add_cyl_uv(lu_p, lv_p, z0 + 0.806, z0 + 1.06, 0.014, 0.014, "brass_metal", segs=10)
        mb.add_cyl_uv(lu_p, lv_p, z0 + 1.068, z0 + 1.22, 0.12, 0.085, "lamp_shade", segs=18)
    else:
        sv = 1 if face_dir == "+v" else -1
        mb.add_box_uv(uc - hw, uc + hw, vc - hd, vc + hd, z0 + 0.72, z0 + 0.765, wood_mat)
        mb.add_box_uv(uc - hw + 0.04, uc - hw + 0.44, vc - hd + 0.03, vc + hd - 0.03, z0 + 0.024, z0 + 0.712, wood_mat)
        mb.add_box_uv(uc + hw - 0.44, uc + hw - 0.04, vc - hd + 0.03, vc + hd - 0.03, z0 + 0.024, z0 + 0.712, wood_mat)
        mb.add_box_uv(uc - hw + 0.45, uc + hw - 0.45, vc + sv * (hd - 0.10), vc + sv * (hd - 0.04), z0 + 0.14, z0 + 0.712, wood_mat)
        offs = (-0.28, 0.28) if dual_monitor else (0.0,)
        mv = vc + sv * 0.16
        scr_dir = "-v" if sv > 0 else "+v"
        for ou in offs:
            mb.add_box_uv(uc + ou - 0.09, uc + ou + 0.09, mv - 0.07, mv + 0.07, z0 + 0.774, z0 + 0.794, "sign_charcoal")
            mb.add_box_uv(uc + ou - 0.025, uc + ou + 0.025, mv - 0.025, mv + 0.025, z0 + 0.802, z0 + 0.90, "sign_charcoal")
            mb.add_box_uv(uc + ou - 0.25, uc + ou + 0.25, mv - 0.02, mv + 0.02, z0 + 0.908, z0 + 1.24, "sign_charcoal")
            mb.add_sign_quad_uv(uc + ou, mv - sv * 0.032, z0 + 1.074, 0.46, 0.30, scr_dir, "tex_teller_screen")
        lu_p, lv_p = uc + hw - 0.22, vc + sv * 0.16
        mb.add_cyl_uv(lu_p, lv_p, z0 + 0.774, z0 + 0.798, 0.075, 0.075, "brass_metal", segs=16)
        mb.add_cyl_uv(lu_p, lv_p, z0 + 0.806, z0 + 1.06, 0.014, 0.014, "brass_metal", segs=10)
        mb.add_cyl_uv(lu_p, lv_p, z0 + 1.068, z0 + 1.22, 0.12, 0.085, "lamp_shade", segs=18)


def add_open_bookcase_uv(
    mb: MeshBuilder, uc: float, vc: float, z0: float,
    width: float = 1.65, depth: float = 0.36, height: float = 2.05,
    face_dir: str = "+u", wood_mat: str = "walnut_trim", seed: int = 231,
) -> None:
    """Open-front walnut bookcase stocked with multi-color financial/legal binders (0 SAT)."""
    rng = random.Random(seed)
    hw, hd = 0.5 * width, 0.5 * depth
    b_mats = ("book_green", "book_navy", "book_burgundy", "book_tan")
    if face_dir in ("+u", "-u"):
        su = 1 if face_dir == "+u" else -1
        # Back panel + left/right sides + 5 shelves (>=8 mm clean joints -> 0 SAT!)
        bu0, bu1 = (uc - hd, uc - hd + 0.03) if su > 0 else (uc + hd - 0.03, uc + hd)
        su0, su1 = (uc - hd + 0.038, uc + hd) if su > 0 else (uc - hd, uc + hd - 0.038)
        mb.add_box_uv(bu0, bu1, vc - hw, vc + hw, z0 + 0.010, z0 + height, wood_mat)
        mb.add_box_uv(su0, su1, vc - hw, vc - hw + 0.032, z0 + 0.010, z0 + height, wood_mat)
        mb.add_box_uv(su0, su1, vc + hw - 0.032, vc + hw, z0 + 0.010, z0 + height, wood_mat)
        for s in range(5):
            zs = z0 + 0.08 + s * (height - 0.12) / 4.0
            mb.add_box_uv(su0 + 0.008, su1 - 0.008, vc - hw + 0.040, vc + hw - 0.040, zs, zs + 0.028, wood_mat)
            if s < 4:
                cur_v = vc - hw + 0.06
                while cur_v < vc + hw - 0.14:
                    bw = rng.uniform(0.045, 0.082)
                    bh = rng.uniform(0.24, 0.34)
                    mb.add_box_uv(su0 + 0.025, su1 - 0.035, cur_v, cur_v + bw, zs + 0.036, zs + 0.036 + bh, rng.choice(b_mats))
                    cur_v += bw + rng.uniform(0.012, 0.026)
    else:
        sv = 1 if face_dir == "+v" else -1
        bv0, bv1 = (vc - hd, vc - hd + 0.03) if sv > 0 else (vc + hd - 0.03, vc + hd)
        sv0, sv1 = (vc - hd + 0.038, vc + hd) if sv > 0 else (vc - hd, vc + hd - 0.038)
        mb.add_box_uv(uc - hw, uc + hw, bv0, bv1, z0 + 0.010, z0 + height, wood_mat)
        mb.add_box_uv(uc - hw, uc - hw + 0.032, sv0, sv1, z0 + 0.010, z0 + height, wood_mat)
        mb.add_box_uv(uc + hw - 0.032, uc + hw, sv0, sv1, z0 + 0.010, z0 + height, wood_mat)
        for s in range(5):
            zs = z0 + 0.08 + s * (height - 0.12) / 4.0
            mb.add_box_uv(uc - hw + 0.040, uc + hw - 0.040, sv0 + 0.008, sv1 - 0.008, zs, zs + 0.028, wood_mat)
            if s < 4:
                cur_u = uc - hw + 0.065
                while cur_u < uc + hw - 0.14:
                    bw = rng.uniform(0.045, 0.080)
                    bh = rng.uniform(0.24, 0.34)
                    mb.add_box_uv(cur_u, cur_u + bw, sv0 + 0.032, sv1 - 0.035, zs + 0.040, zs + 0.040 + bh, rng.choice(b_mats))
                    cur_u += bw + rng.uniform(0.018, 0.032)


def add_ada_restroom_fixtures_uv(mb: MeshBuilder, u0: float, u1: float, v0: float, v1: float, z0: float) -> None:
    """Museum-grade ADA restroom: true HOLLOW white porcelain undermount sink w/ dark drain, connected 1-piece toilet, grab bars, stainless towel/bin (clear of doorway!) & LED vanity bar."""
    # Vanity cleanly right of North doorway (doorway is u = -1.75..-0.65 -> place vanity centered at vu = +0.25!)
    vu = 0.25
    mb.add_box_uv(vu - 0.56, vu + 0.56, v1 - 0.54, v1 - 0.02, z0 + 0.010, z0 + 0.096, "walnut_trim")
    mb.add_box_uv(vu - 0.56, vu - 0.25, v1 - 0.54, v1 - 0.02, z0 + 0.104, z0 + 0.796, "walnut_trim")
    mb.add_box_uv(vu + 0.25, vu + 0.56, v1 - 0.54, v1 - 0.02, z0 + 0.104, z0 + 0.796, "walnut_trim")
    mb.add_box_uv(vu - 0.242, vu + 0.242, v1 - 0.54, v1 - 0.02, z0 + 0.104, z0 + 0.620, "walnut_trim")
    mb.add_box_uv(vu - 0.242, vu + 0.242, v1 - 0.05, v1 - 0.02, z0 + 0.628, z0 + 0.796, "walnut_trim")
    for du0, du1 in ((vu - 0.50, vu - 0.02), (vu + 0.02, vu + 0.50)):
        mb.add_box_uv(du0, du1, v1 - 0.564, v1 - 0.548, z0 + 0.13, z0 + 0.76, "oak_cabinet")
        pu = du1 - 0.05 if du0 < vu else du0 + 0.05
        mb.add_box_uv(pu - 0.012, pu + 0.012, v1 - 0.588, v1 - 0.572, z0 + 0.58, z0 + 0.69, "brass_metal")
    mb.add_box_uv(vu - 0.58, vu - 0.240, v1 - 0.56, v1 - 0.016, z0 + 0.804, z0 + 0.85, "quartz_counter")
    mb.add_box_uv(vu + 0.240, vu + 0.58, v1 - 0.56, v1 - 0.016, z0 + 0.804, z0 + 0.85, "quartz_counter")
    mb.add_box_uv(vu - 0.232, vu + 0.232, v1 - 0.56, v1 - 0.448, z0 + 0.804, z0 + 0.85, "quartz_counter")
    mb.add_box_uv(vu - 0.232, vu + 0.232, v1 - 0.132, v1 - 0.016, z0 + 0.804, z0 + 0.85, "quartz_counter")
    mb.add_box_uv(vu - 0.230, vu + 0.230, v1 - 0.440, v1 - 0.140, z0 + 0.64, z0 + 0.68, "porcelain_white")
    mb.add_box_uv(vu - 0.230, vu - 0.200, v1 - 0.402, v1 - 0.178, z0 + 0.688, z0 + 0.842, "porcelain_white")
    mb.add_box_uv(vu + 0.200, vu + 0.230, v1 - 0.402, v1 - 0.178, z0 + 0.688, z0 + 0.842, "porcelain_white")
    mb.add_box_uv(vu - 0.230, vu + 0.230, v1 - 0.440, v1 - 0.410, z0 + 0.688, z0 + 0.842, "porcelain_white")
    mb.add_box_uv(vu - 0.230, vu + 0.230, v1 - 0.170, v1 - 0.140, z0 + 0.688, z0 + 0.842, "porcelain_white")
    mb.add_cyl_uv(vu, v1 - 0.29, z0 + 0.688, z0 + 0.696, 0.032, 0.032, "sign_charcoal", segs=16)
    mb.add_cyl_uv(vu, v1 - 0.08, z0 + 0.858, z0 + 1.02, 0.016, 0.014, "chrome_metal", segs=14)
    mb.add_box_uv(vu - 0.014, vu + 0.014, v1 - 0.22, v1 - 0.098, z0 + 1.00, z0 + 1.025, "chrome_metal")
    mb.add_box_uv(vu - 0.46, vu + 0.46, v1 - 0.040, v1 - 0.014, z0 + 1.12, z0 + 1.98, "walnut_trim")
    mb.add_box_uv(vu - 0.41, vu + 0.41, v1 - 0.056, v1 - 0.048, z0 + 1.17, z0 + 1.93, "mirror_glass")
    mb.add_box_uv(vu - 0.34, vu + 0.34, v1 - 0.064, v1 - 0.014, z0 + 2.06, z0 + 2.12, "brass_metal")
    mb.add_box_uv(vu - 0.32, vu + 0.32, v1 - 0.098, v1 - 0.072, z0 + 2.065, z0 + 2.115, "lamp_shade")

    # Rich satin-stainless paper towel dispenser & matching waste receptacle RIGHT of vanity on North wall (100% clear of doorway!)
    tu = 1.25
    mb.add_box_uv(tu - 0.155, tu + 0.155, v1 - 0.140, v1 - 0.015, z0 + 1.19, z0 + 1.56, "stainless_satin")
    mb.add_box_uv(tu - 0.115, tu + 0.115, v1 - 0.150, v1 - 0.144, z0 + 1.46, z0 + 1.50, "sign_charcoal")
    mb.add_box_uv(tu - 0.11, tu + 0.11, v1 - 0.135, v1 - 0.04, z0 + 1.168, z0 + 1.182, "sign_charcoal")
    mb.add_box_uv(tu - 0.155, tu + 0.155, v1 - 0.265, v1 - 0.02, z0 + 0.010, z0 + 0.56, "stainless_satin")
    mb.add_box_uv(tu - 0.125, tu + 0.125, v1 - 0.235, v1 - 0.05, z0 + 0.568, z0 + 0.596, "sign_charcoal")

    # Connected 1-piece porcelain ADA toilet along West tiled wall (facing +u, centered nicely in frame!)
    tv = v0 + 1.15
    mb.add_box_uv(u0 + 0.024, u0 + 0.24, tv - 0.21, tv + 0.21, z0 + 0.428, z0 + 0.84, "porcelain_white")
    mb.add_box_uv(u0 + 0.016, u0 + 0.256, tv - 0.225, tv + 0.225, z0 + 0.848, z0 + 0.884, "porcelain_white")
    mb.add_box_uv(u0 + 0.248, u0 + 0.268, tv - 0.13, tv + 0.13, z0 + 0.010, z0 + 0.402, "porcelain_white")
    mb.add_cyl_uv(u0 + 0.46, tv, z0 + 0.010, z0 + 0.412, 0.14, 0.19, "porcelain_white", segs=22)
    mb.add_cyl_uv(u0 + 0.46, tv, z0 + 0.420, z0 + 0.452, 0.20, 0.20, "porcelain_white", segs=22)
    mb.add_box_uv(u0 + 0.24, u0 + 0.30, tv + 0.220, tv + 0.252, z0 + 0.76, z0 + 0.785, "chrome_metal")
    # Bilateral chrome ADA grab bars w/ wall mounting escutcheons
    mb.add_box_uv(u0 + 0.10, u0 + 0.98, v0 + 0.06, v0 + 0.095, z0 + 0.86, z0 + 0.895, "chrome_metal")
    mb.add_box_uv(u0 + 0.06, u0 + 0.095, tv - 0.42, tv + 0.56, z0 + 0.96, z0 + 0.995, "chrome_metal")
    # Sculpted Chrome Commercial TP Holder + Crisp White Toilet Paper Roll on West wall right beside toilet (visible in 20_int!)
    mb.add_box_uv(u0 + 0.016, u0 + 0.036, tv + 0.34, tv + 0.56, z0 + 0.62, z0 + 0.74, "stainless_satin")
    mb.add_box_uv(u0 + 0.044, u0 + 0.145, tv + 0.35, tv + 0.55, z0 + 0.725, z0 + 0.745, "chrome_metal")
    mb.add_cyl_uv(u0 + 0.092, tv + 0.45, z0 + 0.60, z0 + 0.716, 0.052, 0.052, "porcelain_white", segs=20)
    mb.add_box_uv(u0 + 0.56, u0 + 0.76, v0 + 0.024, v0 + 0.13, z0 + 0.60, z0 + 0.72, "stainless_satin")
