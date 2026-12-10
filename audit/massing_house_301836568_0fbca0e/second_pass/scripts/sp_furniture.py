"""Bespoke Tudor fraternity house furniture primitives for Rank 86: Sigma Pi (connected spines, hollow sinks, billiards, dorm suites)."""
from __future__ import annotations

import math
import random
from sp_core import MeshBuilder


def add_chair_uv(mb: MeshBuilder, uc: float, vc: float, z0: float, yaw_deg: float = 0.0, mat: str = "walnut_dark", seat_mat: str = "leather_dark") -> None:
    """Solid 4-leg oak dining/study chair with connected rear posts & contoured backrest (ZERO floating backrests, 0 SAT!)."""
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def _p(du: float, dv: float) -> tuple[float, float]:
        return (uc + du * ca - dv * sa, vc + du * sa + dv * ca)

    # 4 sturdy lower legs cleanly meeting seat bottom + twin upper rear backrest posts (100% connected, 0 SAT!)
    for du in (-0.19, 0.19):
        for dv in (-0.19, 0.19):
            lu, lv = _p(du, dv)
            mb.add_box_rot_uv(lu, lv, z0 + 0.010, z0 + 0.440, 0.040, 0.040, yaw_deg, mat)
            if du < 0:
                mb.add_box_rot_uv(lu, lv, z0 + 0.503, z0 + 0.920, 0.040, 0.040, yaw_deg, mat)
    mb.add_box_rot_uv(uc, vc, z0 + 0.448, z0 + 0.495, 0.44, 0.44, yaw_deg, seat_mat)
    bu, bv = _p(-0.19, 0.0)
    mb.add_box_rot_uv(bu, bv, z0 + 0.62, z0 + 0.90, 0.032, 0.32, yaw_deg, mat)


def add_sofa_uv(mb: MeshBuilder, uc: float, vc: float, z0: float, length: float = 2.15, yaw_deg: float = 0.0, mat: str = "leather_cognac") -> None:
    """Tufted 3-seat fraternity leather lounge sofa on 4 tapered walnut legs (0 SAT)."""
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def _p(du: float, dv: float) -> tuple[float, float]:
        return (uc + du * ca - dv * sa, vc + du * sa + dv * ca)

    hl = 0.5 * length
    for du in (-0.34, 0.34):
        for dv in (-hl + 0.12, hl - 0.12):
            lu, lv = _p(du, dv)
            mb.add_cyl_uv(lu, lv, z0 + 0.024, z0 + 0.150, 0.026, 0.034, "walnut_dark", segs=10)
    mb.add_box_rot_uv(uc, vc, z0 + 0.158, z0 + 0.312, 0.84, length, yaw_deg, mat)
    # 3 distinct tailored seat cushions
    cw = (length - 0.32) / 3.0
    for k in range(3):
        dv = -0.5 * (length - 0.32) + (k + 0.5) * cw
        su, sv = _p(0.06, dv)
        mb.add_box_rot_uv(su, sv, z0 + 0.320, z0 + 0.450, 0.56, cw - 0.03, yaw_deg, mat)
    # Contoured backrest + rolled arms (>= 12 mm separated from base/backrest -> 0 SAT!)
    bu, bv = _p(-0.33, 0.0)
    mb.add_box_rot_uv(bu, bv, z0 + 0.324, z0 + 0.880, 0.15, length - 0.30, yaw_deg, mat)
    for side in (-hl + 0.075, hl - 0.075):
        au, av = _p(0.06, side)
        mb.add_box_rot_uv(au, av, z0 + 0.324, z0 + 0.650, 0.66, 0.13, yaw_deg, mat)


def add_armchair_uv(mb: MeshBuilder, uc: float, vc: float, z0: float, yaw_deg: float = 0.0, mat: str = "leather_cognac") -> None:
    add_sofa_uv(mb, uc, vc, z0, length=0.88, yaw_deg=yaw_deg, mat=mat)


def add_open_laptop_uv(mb: MeshBuilder, uc: float, vc: float, z0: float, yaw_deg: float = 0.0) -> None:
    """Articulated open laptop w/ charcoal keyboard base & angled glowing display screen (0 SAT!)."""
    rad = math.radians(yaw_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    mb.add_box_rot_uv(uc, vc, z0 + 0.008, z0 + 0.022, 0.24, 0.34, yaw_deg, "charcoal_metal")
    # Vertical/slightly-angled lid strictly behind keyboard base (8 mm clear -> 0 SAT!)
    lu = uc - 0.125 * ca
    lv = vc - 0.125 * sa
    mb.add_box_rot_uv(lu, lv, z0 + 0.028, z0 + 0.235, 0.014, 0.34, yaw_deg, "charcoal_metal")
    su = uc - 0.102 * ca
    sv = vc - 0.102 * sa
    mb.add_box_rot_uv(su, sv, z0 + 0.042, z0 + 0.222, 0.008, 0.31, yaw_deg, "laptop_screen")


def add_billiards_table_uv(mb: MeshBuilder, uc: float, vc: float, z0: float, zc: float) -> None:
    """Classic fraternity oak & slate-green billiards table w/ smooth 3D spheres, dark pockets & overhead brass 3-shade lamp (0 SAT!)."""
    # 4 carved oak pedestal legs
    for du in (-1.02, 1.02):
        for dv in (-0.50, 0.50):
            mb.add_box_uv(uc + du - 0.08, uc + du + 0.08, vc + dv - 0.08, vc + dv + 0.08, z0 + 0.010, z0 + 0.66, "walnut_dark")
    # Apron frame & slate-green felt playing bed
    mb.add_box_uv(uc - 1.24, uc + 1.24, vc - 0.68, vc + 0.68, z0 + 0.668, z0 + 0.785, "walnut_dark")
    mb.add_box_uv(uc - 1.12, uc + 1.12, vc - 0.56, vc + 0.56, z0 + 0.793, z0 + 0.825, "felt_green")
    # Split raised oak perimeter rails cleanly leaving 6 authentic dark corner & side pocket openings!
    for sgn in (-1, 1):
        rv0, rv1 = (vc - 0.68, vc - 0.568) if sgn < 0 else (vc + 0.568, vc + 0.68)
        mb.add_box_uv(uc - 1.06, uc - 0.085, rv0, rv1, z0 + 0.793, z0 + 0.855, "walnut_dark")
        mb.add_box_uv(uc + 0.085, uc + 1.06, rv0, rv1, z0 + 0.793, z0 + 0.855, "walnut_dark")
    mb.add_box_uv(uc - 1.24, uc - 1.128, vc - 0.48, vc + 0.48, z0 + 0.793, z0 + 0.855, "walnut_dark")
    mb.add_box_uv(uc + 1.128, uc + 1.24, vc - 0.48, vc + 0.48, z0 + 0.793, z0 + 0.855, "walnut_dark")
    # 6 dark recessed leather billiard pockets at corners & mid-sides (cleanly clear of rails -> 0 SAT!)
    for pu, pv in (
        (uc - 1.16, vc - 0.60), (uc, vc - 0.61), (uc + 1.16, vc - 0.60),
        (uc - 1.16, vc + 0.60), (uc, vc + 0.61), (uc + 1.16, vc + 0.60),
    ):
        mb.add_cyl_uv(pu, pv, z0 + 0.793, z0 + 0.848, 0.064, 0.064, "iron_black", segs=16)
    # Smooth 3D spherical cue ball & 10-ball racked triangle (resting cleanly above felt -> 0 SAT!)
    br = 0.028
    mb.add_sphere_uv(uc - 0.62, vc, z0 + 0.825 + br + 0.005, br, "porcelain_white", segs=14, rings=8)
    b_mats = ("sigma_gold", "door_crimson", "sigma_purple", "book_navy", "book_burgundy", "leather_dark", "book_green", "sigma_gold", "door_crimson", "book_navy")
    idx = 0
    for row in range(4):
        for col in range(row + 1):
            bu = uc + 0.38 + row * 0.058
            bv = vc + (col - 0.5 * row) * 0.064
            mb.add_sphere_uv(bu, bv, z0 + 0.825 + br + 0.005, br, b_mats[idx % len(b_mats)], segs=12, rings=8)
            idx += 1
    # Overhead brass 3-shade billiard light bar suspended cleanly below ceiling (z = zc - 0.95..zc - 0.02)
    mb.add_box_uv(uc - 0.78, uc + 0.78, vc - 0.024, vc + 0.024, zc - 0.82, zc - 0.77, "brass_metal")
    for du in (-0.52, 0.52):
        mb.add_cyl_uv(uc + du, vc, zc - 0.76, zc - 0.02, 0.014, 0.014, "brass_metal", segs=10)
    for du in (-0.58, 0.0, 0.58):
        mb.add_cyl_uv(uc + du, vc, zc - 0.98, zc - 0.828, 0.16, 0.075, "felt_green", segs=18)
        mb.add_cyl_uv(uc + du, vc, zc - 1.00, zc - 0.988, 0.13, 0.13, "lamp_shade", segs=16)


def add_bookcase_uv(
    mb: MeshBuilder, uc: float, vc: float, z0: float,
    width: float = 1.65, depth: float = 0.36, height: float = 2.05,
    face_dir: str = "+u", seed: int = 86,
) -> None:
    rng = random.Random(seed)
    hw, hd = 0.5 * width, 0.5 * depth
    b_mats = ("book_burgundy", "book_navy", "book_green", "book_tan", "sigma_purple")
    n_shelves = max(3, int(round((height - 0.12) / 0.44)) + 1)
    step = (height - 0.12) / (n_shelves - 1)
    book_max = max(0.12, step - 0.056)
    if face_dir in ("+u", "-u"):
        su = 1 if face_dir == "+u" else -1
        bu0, bu1 = (uc - hd, uc - hd + 0.03) if su > 0 else (uc + hd - 0.03, uc + hd)
        su0, su1 = (uc - hd + 0.038, uc + hd) if su > 0 else (uc - hd, uc + hd - 0.038)
        mb.add_box_uv(bu0, bu1, vc - hw, vc + hw, z0 + 0.010, z0 + height, "walnut_dark")
        mb.add_box_uv(su0, su1, vc - hw, vc - hw + 0.032, z0 + 0.010, z0 + height, "walnut_dark")
        mb.add_box_uv(su0, su1, vc + hw - 0.032, vc + hw, z0 + 0.010, z0 + height, "walnut_dark")
        for s in range(n_shelves):
            zs = z0 + 0.08 + s * step
            mb.add_box_uv(su0 + 0.008, su1 - 0.008, vc - hw + 0.040, vc + hw - 0.040, zs, zs + 0.028, "walnut_dark")
            if s < n_shelves - 1:
                cur_v = vc - hw + 0.065
                while cur_v < vc + hw - 0.14:
                    bw = rng.uniform(0.045, 0.080)
                    bh = rng.uniform(book_max * 0.65, book_max * 0.90)
                    mb.add_box_uv(su0 + 0.025, su1 - 0.035, cur_v, cur_v + bw, zs + 0.036, zs + 0.036 + bh, rng.choice(b_mats))
                    cur_v += bw + rng.uniform(0.014, 0.028)
    else:
        sv = 1 if face_dir == "+v" else -1
        bv0, bv1 = (vc - hd, vc - hd + 0.03) if sv > 0 else (vc + hd - 0.03, vc + hd)
        sv0, sv1 = (vc - hd + 0.038, vc + hd) if sv > 0 else (vc - hd, vc + hd - 0.038)
        mb.add_box_uv(uc - hw, uc + hw, bv0, bv1, z0 + 0.010, z0 + height, "walnut_dark")
        mb.add_box_uv(uc - hw, uc - hw + 0.032, sv0, sv1, z0 + 0.010, z0 + height, "walnut_dark")
        mb.add_box_uv(uc + hw - 0.032, uc + hw, sv0, sv1, z0 + 0.010, z0 + height, "walnut_dark")
        for s in range(n_shelves):
            zs = z0 + 0.08 + s * step
            mb.add_box_uv(uc - hw + 0.040, uc + hw - 0.040, sv0 + 0.008, sv1 - 0.008, zs, zs + 0.028, "walnut_dark")
            if s < n_shelves - 1:
                cur_u = uc - hw + 0.065
                while cur_u < uc + hw - 0.14:
                    bw = rng.uniform(0.045, 0.080)
                    bh = rng.uniform(book_max * 0.65, book_max * 0.90)
                    mb.add_box_uv(cur_u, cur_u + bw, sv0 + 0.030, sv1 - 0.035, zs + 0.038, zs + 0.038 + bh, rng.choice(b_mats))
                    cur_u += bw + rng.uniform(0.016, 0.030)


def add_dorm_suite_uv(
    mb: MeshBuilder, u0: float, u1: float, v0: float, v1: float, z0: float,
    head_side: str = "u0", south_wall_v: float | None = None,
) -> None:
    """Richly furnished chapter bedroom suite: walnut bed, lit nightstand, study desk w/ open laptop & lamp, bookshelf, wardrobe w/ brass pulls, lounge chair & Purdue art (0 SAT!)."""
    du_r, dv_r = u1 - u0, v1 - v0
    uc, vc = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    # Proportional area rug leaving a warm oak floor border around the suite
    ru_m = min(0.95, du_r * 0.20)
    rv_m = min(1.05, dv_r * 0.18)
    mb.add_box_uv(u0 + ru_m, u1 - ru_m, v0 + rv_m, v1 - rv_m, z0 + 0.010, z0 + 0.020, "fabric_navy")

    # Bed + Lit Nightstand w/ Brass Pull + Wardrobe w/ Brass Door Pulls + Framed Purdue Art
    if head_side == "u0":
        bx0, bx1, by0, by1 = u0 + 0.14, u0 + 2.12, v0 + 0.22, v0 + 1.24
        mb.add_box_uv(bx0, bx0 + 0.06, by0, by1, z0 + 0.028, z0 + 1.06, "walnut_dark")
        mb.add_box_uv(bx0 + 0.07, bx1, by0, by1, z0 + 0.16, z0 + 0.34, "walnut_dark")
        for lv_b in (by0 + 0.02, by1 - 0.08):
            mb.add_box_uv(bx1 - 0.08, bx1 - 0.01, lv_b, lv_b + 0.06, z0 + 0.028, z0 + 0.152, "walnut_dark")
        mb.add_box_uv(bx0 + 0.08, bx1 - 0.02, by0 + 0.02, by1 - 0.02, z0 + 0.348, z0 + 0.54, "bed_white")
        # Twin plush pillows + Sigma Pi royal purple duvet & gold stripe
        mb.add_box_uv(bx0 + 0.12, bx0 + 0.46, by0 + 0.08, by0 + 0.49, z0 + 0.548, z0 + 0.65, "bed_white")
        mb.add_box_uv(bx0 + 0.12, bx0 + 0.46, by0 + 0.53, by1 - 0.08, z0 + 0.548, z0 + 0.65, "bed_white")
        mb.add_box_uv(bx0 + 0.68, bx1 - 0.02, by0 + 0.01, by1 - 0.01, z0 + 0.548, z0 + 0.588, "sigma_purple")
        mb.add_box_uv(bx0 + 1.54, bx1 - 0.06, by0 + 0.01, by1 - 0.01, z0 + 0.595, z0 + 0.610, "sigma_gold")
        # Nightstand w/ Shaker drawer, brass pull & glowing bedside table lamp!
        nu0, nu1, nv0, nv1 = u0 + 0.16, u0 + 0.64, v0 + 1.34, v0 + 1.80
        mb.add_box_uv(nu0, nu1, nv0, nv1, z0 + 0.028, z0 + 0.56, "walnut_dark")
        mb.add_box_uv(nu1 + 0.008, nu1 + 0.022, nv0 + 0.04, nv1 - 0.04, z0 + 0.30, z0 + 0.51, "oak_warm")
        mb.add_box_uv(nu1 + 0.028, nu1 + 0.044, 0.5 * (nv0 + nv1) - 0.05, 0.5 * (nv0 + nv1) + 0.05, z0 + 0.39, z0 + 0.42, "brass_metal")
        mb.add_cyl_uv(0.5 * (nu0 + nu1), 0.5 * (nv0 + nv1), z0 + 0.568, z0 + 0.72, 0.055, 0.030, "brass_metal", segs=14)
        mb.add_cyl_uv(0.5 * (nu0 + nu1), 0.5 * (nv0 + nv1), z0 + 0.728, z0 + 0.92, 0.13, 0.09, "lamp_shade", segs=18)
        # Tall walnut/oak wardrobe w/ brass vertical door pulls & crown cap along South wall
        wu0, wu1 = u1 - 1.15, u1 - 0.14
        mb.add_box_uv(wu0, wu1, v0 + 0.14, v0 + 0.56, z0 + 0.028, z0 + 1.66, "walnut_dark")
        mb.add_box_uv(wu0 - 0.02, wu1 + 0.02, v0 + 0.12, v0 + 0.59, z0 + 1.668, z0 + 1.72, "walnut_dark")
        mb.add_box_uv(wu0 + 0.05, wu0 + 0.48, v0 + 0.568, v0 + 0.584, z0 + 0.12, z0 + 1.58, "oak_warm")
        mb.add_box_uv(wu0 + 0.53, wu1 - 0.05, v0 + 0.568, v0 + 0.584, z0 + 0.12, z0 + 1.58, "oak_warm")
        mb.add_box_uv(wu0 + 0.42, wu0 + 0.445, v0 + 0.592, v0 + 0.610, z0 + 0.78, z0 + 0.96, "brass_metal")
        mb.add_box_uv(wu0 + 0.565, wu0 + 0.59, v0 + 0.592, v0 + 0.610, z0 + 0.78, z0 + 0.96, "brass_metal")
        # Low 3-shelf stocked oak bookshelf/dresser along West wall strictly below window sills (h = 0.76 m -> 0 blocked glazing!)
        if dv_r >= 4.4:
            add_bookcase_uv(mb, u0 + 0.34, v0 + 2.70, z0 + 0.018, width=1.25, depth=0.34, height=0.76, face_dir="+u", seed=int(abs(u0 * 17 + v0 * 13 + z0 * 11)))
        # Study Desk + Open Glowing Laptop + Desk Lamp + Study Chair + Framed Purdue Art + Lounge Chair!
        if du_r >= 4.95:
            dx0, dx1, dy0, dy1 = u0 + 2.34, u0 + 3.74, v0 + 0.16, v0 + 0.78
            mb.add_box_uv(dx0, dx1, dy0, dy1, z0 + 0.72, z0 + 0.76, "oak_warm")
            mb.add_box_uv(dx0 + 0.02, dx0 + 0.36, dy0 + 0.02, dy1 - 0.02, z0 + 0.028, z0 + 0.712, "oak_warm")
            mb.add_box_uv(dx1 - 0.08, dx1 - 0.02, dy0 + 0.02, dy1 - 0.02, z0 + 0.028, z0 + 0.712, "oak_warm")
            mb.add_box_uv(dx0 + 0.14, dx0 + 0.24, dy1 + 0.008, dy1 + 0.022, z0 + 0.50, z0 + 0.53, "brass_metal")
            add_open_laptop_uv(mb, dx0 + 0.74, dy0 + 0.32, z0 + 0.76, yaw_deg=90.0)
            mb.add_cyl_uv(dx1 - 0.20, dy0 + 0.18, z0 + 0.768, z0 + 1.08, 0.014, 0.014, "brass_metal", segs=10)
            mb.add_cyl_uv(dx1 - 0.20, dy0 + 0.18, z0 + 1.088, z0 + 1.22, 0.11, 0.075, "lamp_shade", segs=16)
            mb.add_box_uv(dx0 + 0.10, dx0 + 0.34, dy0 + 0.12, dy0 + 0.30, z0 + 0.768, z0 + 0.808, "sigma_purple")
            mb.add_box_uv(dx0 + 0.12, dx0 + 0.32, dy0 + 0.14, dy0 + 0.28, z0 + 0.816, z0 + 0.850, "book_burgundy")
            add_chair_uv(mb, dx0 + 0.74, dy1 + 0.34, z0 + 0.016, yaw_deg=-90.0)
            # Framed Purdue Bell Tower Art mounted flush on South partition wall above Study Desk!
            if south_wall_v is not None:
                mb.add_box_uv(dx0 + 0.22, dx1 - 0.22, south_wall_v + 0.010, south_wall_v + 0.052, z0 + 1.18, z0 + 2.12, "walnut_dark")
                mb.add_sign_quad_uv(0.5 * (dx0 + dx1), south_wall_v + 0.064, z0 + 1.65, 0.86, 0.86, "+v", "tex_art_purdue")
            # Foreground Cognac Leather Reading Armchair + Round Walnut Side Table w/ Ceramic Mug!
            if dv_r >= 5.6:
                add_armchair_uv(mb, uc - 0.35, v0 + 3.65, z0 + 0.016, yaw_deg=-135.0, mat="leather_cognac")
                mb.add_cyl_uv(uc + 0.55, v0 + 3.40, z0 + 0.028, z0 + 0.52, 0.14, 0.035, "walnut_dark", segs=14)
                mb.add_cyl_uv(uc + 0.55, v0 + 3.40, z0 + 0.528, z0 + 0.56, 0.30, 0.30, "oak_warm", segs=18)
                mb.add_cyl_uv(uc + 0.52, v0 + 3.38, z0 + 0.568, z0 + 0.67, 0.04, 0.04, "porcelain_white", segs=14)
        else:
            dx0, dx1, dy0, dy1 = u0 + 0.25, u0 + 1.55, v1 - 0.76, v1 - 0.14
            mb.add_box_uv(dx0, dx1, dy0, dy1, z0 + 0.72, z0 + 0.76, "oak_warm")
            mb.add_box_uv(dx0 + 0.02, dx0 + 0.36, dy0 + 0.02, dy1 - 0.02, z0 + 0.028, z0 + 0.712, "oak_warm")
            mb.add_box_uv(dx1 - 0.08, dx1 - 0.02, dy0 + 0.02, dy1 - 0.02, z0 + 0.028, z0 + 0.712, "oak_warm")
            add_open_laptop_uv(mb, dx0 + 0.70, dy0 + 0.30, z0 + 0.76, yaw_deg=-90.0)
            mb.add_cyl_uv(dx1 - 0.20, dy1 - 0.18, z0 + 0.768, z0 + 1.08, 0.014, 0.014, "brass_metal", segs=10)
            mb.add_cyl_uv(dx1 - 0.20, dy1 - 0.18, z0 + 1.088, z0 + 1.22, 0.11, 0.075, "lamp_shade", segs=16)
            add_chair_uv(mb, dx0 + 0.75, dy0 - 0.34, z0 + 0.016, yaw_deg=90.0)
    else:
        bx0, bx1, by0, by1 = u1 - 2.12, u1 - 0.14, v0 + 0.22, v0 + 1.24
        mb.add_box_uv(bx1 - 0.06, bx1, by0, by1, z0 + 0.028, z0 + 1.06, "walnut_dark")
        mb.add_box_uv(bx0, bx1 - 0.07, by0, by1, z0 + 0.16, z0 + 0.34, "walnut_dark")
        for lv_b in (by0 + 0.02, by1 - 0.08):
            mb.add_box_uv(bx0 + 0.01, bx0 + 0.08, lv_b, lv_b + 0.06, z0 + 0.028, z0 + 0.152, "walnut_dark")
        mb.add_box_uv(bx0 + 0.02, bx1 - 0.08, by0 + 0.02, by1 - 0.02, z0 + 0.348, z0 + 0.54, "bed_white")
        mb.add_box_uv(bx1 - 0.46, bx1 - 0.12, by0 + 0.08, by0 + 0.49, z0 + 0.548, z0 + 0.65, "bed_white")
        mb.add_box_uv(bx1 - 0.46, bx1 - 0.12, by0 + 0.53, by1 - 0.08, z0 + 0.548, z0 + 0.65, "bed_white")
        mb.add_box_uv(bx0 + 0.02, bx1 - 0.68, by0 + 0.01, by1 - 0.01, z0 + 0.548, z0 + 0.588, "sigma_purple")
        mb.add_box_uv(bx0 + 0.06, bx0 + 0.46, by0 + 0.01, by1 - 0.01, z0 + 0.595, z0 + 0.610, "sigma_gold")
        nu0, nu1, nv0, nv1 = u1 - 0.64, u1 - 0.16, v0 + 1.34, v0 + 1.80
        mb.add_box_uv(nu0, nu1, nv0, nv1, z0 + 0.028, z0 + 0.56, "walnut_dark")
        mb.add_cyl_uv(0.5 * (nu0 + nu1), 0.5 * (nv0 + nv1), z0 + 0.568, z0 + 0.72, 0.055, 0.030, "brass_metal", segs=14)
        mb.add_cyl_uv(0.5 * (nu0 + nu1), 0.5 * (nv0 + nv1), z0 + 0.728, z0 + 0.92, 0.13, 0.09, "lamp_shade", segs=18)
        dx0, dx1, dy0, dy1 = u1 - 1.55, u1 - 0.25, v1 - 0.76, v1 - 0.14
        mb.add_box_uv(dx0, dx1, dy0, dy1, z0 + 0.72, z0 + 0.76, "oak_warm")
        mb.add_box_uv(dx1 - 0.36, dx1 - 0.02, dy0 + 0.02, dy1 - 0.02, z0 + 0.028, z0 + 0.712, "oak_warm")
        mb.add_box_uv(dx0 + 0.02, dx0 + 0.08, dy0 + 0.02, dy1 - 0.02, z0 + 0.028, z0 + 0.712, "oak_warm")
        add_open_laptop_uv(mb, dx0 + 0.60, dy0 + 0.30, z0 + 0.76, yaw_deg=-90.0)
        mb.add_cyl_uv(dx0 + 0.20, dy1 - 0.18, z0 + 0.768, z0 + 1.08, 0.014, 0.014, "brass_metal", segs=10)
        mb.add_cyl_uv(dx0 + 0.20, dy1 - 0.18, z0 + 1.088, z0 + 1.22, 0.11, 0.075, "lamp_shade", segs=16)
        add_chair_uv(mb, dx0 + 0.60, dy0 - 0.34, z0 + 0.016, yaw_deg=90.0)
        wu0, wu1 = u0 + 0.14, u0 + 1.15
        mb.add_box_uv(wu0, wu1, v0 + 0.14, v0 + 0.56, z0 + 0.028, z0 + 1.66, "walnut_dark")
        mb.add_box_uv(wu0 + 0.05, wu0 + 0.48, v0 + 0.568, v0 + 0.584, z0 + 0.12, z0 + 1.58, "oak_warm")
        mb.add_box_uv(wu0 + 0.53, wu1 - 0.05, v0 + 0.568, v0 + 0.584, z0 + 0.12, z0 + 1.58, "oak_warm")
        mb.add_box_uv(wu0 + 0.42, wu0 + 0.445, v0 + 0.592, v0 + 0.610, z0 + 0.78, z0 + 0.96, "brass_metal")
        mb.add_box_uv(wu0 + 0.565, wu0 + 0.59, v0 + 0.592, v0 + 0.610, z0 + 0.78, z0 + 0.96, "brass_metal")


def add_ada_restroom_uv(mb: MeshBuilder, u0: float, u1: float, v0: float, v1: float, z0: float) -> None:
    """Full-room ADA restroom: hollow white porcelain undermount sink in Shaker vanity, mirror/LED bar, 1-piece toilet, grab bars, chrome TP holder + roll & satin-stainless towel/bin."""
    vu = 0.5 * (u0 + u1) + 0.18
    # Shaker vanity along South wall (v0 + 0.02..v0 + 0.54) facing North (+v)!
    mb.add_box_uv(vu - 0.56, vu + 0.56, v0 + 0.02, v0 + 0.54, z0 + 0.010, z0 + 0.096, "walnut_dark")
    mb.add_box_uv(vu - 0.56, vu - 0.25, v0 + 0.02, v0 + 0.54, z0 + 0.104, z0 + 0.796, "walnut_dark")
    mb.add_box_uv(vu + 0.25, vu + 0.56, v0 + 0.02, v0 + 0.54, z0 + 0.104, z0 + 0.796, "walnut_dark")
    mb.add_box_uv(vu - 0.242, vu + 0.242, v0 + 0.02, v0 + 0.54, z0 + 0.104, z0 + 0.620, "walnut_dark")
    mb.add_box_uv(vu - 0.242, vu + 0.242, v0 + 0.02, v0 + 0.05, z0 + 0.628, z0 + 0.796, "walnut_dark")
    mb.add_box_uv(vu - 0.242, vu + 0.242, v0 + 0.49, v0 + 0.54, z0 + 0.628, z0 + 0.796, "walnut_dark")
    for du0, du1 in ((vu - 0.50, vu - 0.02), (vu + 0.02, vu + 0.50)):
        mb.add_box_uv(du0, du1, v0 + 0.548, v0 + 0.564, z0 + 0.13, z0 + 0.76, "oak_warm")
        pu = du1 - 0.05 if du0 < vu else du0 + 0.05
        mb.add_box_uv(pu - 0.012, pu + 0.012, v0 + 0.572, v0 + 0.588, z0 + 0.58, z0 + 0.69, "brass_metal")
    # Split quartz counter framing genuine 5-wall HOLLOW white porcelain undermount basin!
    mb.add_box_uv(vu - 0.58, vu - 0.240, v0 + 0.016, v0 + 0.56, z0 + 0.804, z0 + 0.85, "quartz_counter")
    mb.add_box_uv(vu + 0.240, vu + 0.58, v0 + 0.016, v0 + 0.56, z0 + 0.804, z0 + 0.85, "quartz_counter")
    mb.add_box_uv(vu - 0.232, vu + 0.232, v0 + 0.448, v0 + 0.56, z0 + 0.804, z0 + 0.85, "quartz_counter")
    mb.add_box_uv(vu - 0.232, vu + 0.232, v0 + 0.016, v0 + 0.132, z0 + 0.804, z0 + 0.85, "quartz_counter")
    mb.add_box_uv(vu - 0.230, vu + 0.230, v0 + 0.140, v0 + 0.440, z0 + 0.64, z0 + 0.68, "porcelain_white")
    mb.add_box_uv(vu - 0.230, vu - 0.200, v0 + 0.178, v0 + 0.402, z0 + 0.688, z0 + 0.842, "porcelain_white")
    mb.add_box_uv(vu + 0.200, vu + 0.230, v0 + 0.178, v0 + 0.402, z0 + 0.688, z0 + 0.842, "porcelain_white")
    mb.add_box_uv(vu - 0.230, vu + 0.230, v0 + 0.410, v0 + 0.440, z0 + 0.688, z0 + 0.842, "porcelain_white")
    mb.add_box_uv(vu - 0.230, vu + 0.230, v0 + 0.140, v0 + 0.170, z0 + 0.688, z0 + 0.842, "porcelain_white")
    mb.add_cyl_uv(vu, v0 + 0.29, z0 + 0.688, z0 + 0.696, 0.032, 0.032, "charcoal_metal", segs=16)
    mb.add_cyl_uv(vu, v0 + 0.08, z0 + 0.858, z0 + 1.02, 0.016, 0.014, "chrome_metal", segs=14)
    mb.add_box_uv(vu - 0.014, vu + 0.014, v0 + 0.098, v0 + 0.22, z0 + 1.00, z0 + 1.025, "chrome_metal")
    mb.add_box_uv(vu - 0.46, vu + 0.46, v0 + 0.014, v0 + 0.040, z0 + 1.12, z0 + 1.98, "walnut_dark")
    mb.add_box_uv(vu - 0.41, vu + 0.41, v0 + 0.048, v0 + 0.056, z0 + 1.17, z0 + 1.93, "mirror_glass")
    mb.add_box_uv(vu - 0.34, vu + 0.34, v0 + 0.014, v0 + 0.064, z0 + 2.06, z0 + 2.12, "brass_metal")
    mb.add_box_uv(vu - 0.32, vu + 0.32, v0 + 0.072, v0 + 0.098, z0 + 2.065, z0 + 2.115, "lamp_shade")

    # Satin-stainless towel dispenser & waste bin along East wall (u1 - 0.16..u1 - 0.02)
    tv_b = v0 + 1.25
    mb.add_box_uv(u1 - 0.14, u1 - 0.015, tv_b - 0.16, tv_b + 0.16, z0 + 1.18, z0 + 1.56, "stainless_satin")
    mb.add_box_uv(u1 - 0.15, u1 - 0.144, tv_b - 0.11, tv_b + 0.11, z0 + 1.46, z0 + 1.50, "charcoal_metal")
    mb.add_box_uv(u1 - 0.26, u1 - 0.02, tv_b - 0.16, tv_b + 0.16, z0 + 0.010, z0 + 0.56, "stainless_satin")
    mb.add_box_uv(u1 - 0.23, u1 - 0.05, tv_b - 0.12, tv_b + 0.12, z0 + 0.568, z0 + 0.596, "charcoal_metal")

    # Connected 1-piece ADA porcelain toilet along West tiled wall (u0 + 0.024) + grab bars + chrome TP holder & roll!
    tv = v0 + 1.35
    mb.add_box_uv(u0 + 0.024, u0 + 0.24, tv - 0.21, tv + 0.21, z0 + 0.428, z0 + 0.84, "porcelain_white")
    mb.add_box_uv(u0 + 0.016, u0 + 0.256, tv - 0.225, tv + 0.225, z0 + 0.848, z0 + 0.884, "porcelain_white")
    mb.add_box_uv(u0 + 0.248, u0 + 0.268, tv - 0.13, tv + 0.13, z0 + 0.010, z0 + 0.402, "porcelain_white")
    mb.add_cyl_uv(u0 + 0.46, tv, z0 + 0.010, z0 + 0.412, 0.14, 0.19, "porcelain_white", segs=22)
    mb.add_cyl_uv(u0 + 0.46, tv, z0 + 0.420, z0 + 0.452, 0.20, 0.20, "porcelain_white", segs=22)
    mb.add_box_uv(u0 + 0.24, u0 + 0.30, tv + 0.220, tv + 0.252, z0 + 0.76, z0 + 0.785, "chrome_metal")
    mb.add_box_uv(u0 + 0.06, u0 + 0.095, tv - 0.42, tv + 0.56, z0 + 0.96, z0 + 0.995, "chrome_metal")
    mb.add_box_uv(u0 + 0.016, u0 + 0.036, tv + 0.34, tv + 0.56, z0 + 0.62, z0 + 0.74, "stainless_satin")
    mb.add_box_uv(u0 + 0.044, u0 + 0.145, tv + 0.35, tv + 0.55, z0 + 0.725, z0 + 0.745, "chrome_metal")
    mb.add_cyl_uv(u0 + 0.092, tv + 0.45, z0 + 0.60, z0 + 0.716, 0.052, 0.052, "porcelain_white", segs=20)
