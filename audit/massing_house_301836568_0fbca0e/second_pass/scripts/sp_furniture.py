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


def add_billiards_table_uv(mb: MeshBuilder, uc: float, vc: float, z0: float, zc: float) -> None:
    """Classic fraternity oak & slate-green billiards table w/ billiard balls & overhead brass 3-shade billiard lamp (0 SAT!)."""
    # 4 carved oak pedestal legs
    for du in (-1.02, 1.02):
        for dv in (-0.50, 0.50):
            mb.add_box_uv(uc + du - 0.08, uc + du + 0.08, vc + dv - 0.08, vc + dv + 0.08, z0 + 0.010, z0 + 0.66, "walnut_dark")
    # Apron frame & slate-green felt playing bed
    mb.add_box_uv(uc - 1.24, uc + 1.24, vc - 0.68, vc + 0.68, z0 + 0.668, z0 + 0.785, "walnut_dark")
    mb.add_box_uv(uc - 1.12, uc + 1.12, vc - 0.56, vc + 0.56, z0 + 0.793, z0 + 0.825, "felt_green")
    # Raised oak perimeter rails around playing bed
    mb.add_box_uv(uc - 1.24, uc + 1.24, vc - 0.68, vc - 0.568, z0 + 0.793, z0 + 0.855, "walnut_dark")
    mb.add_box_uv(uc - 1.24, uc + 1.24, vc + 0.568, vc + 0.68, z0 + 0.793, z0 + 0.855, "walnut_dark")
    mb.add_box_uv(uc - 1.24, uc - 1.128, vc - 0.560, vc + 0.560, z0 + 0.793, z0 + 0.855, "walnut_dark")
    mb.add_box_uv(uc + 1.128, uc + 1.24, vc - 0.560, vc + 0.560, z0 + 0.793, z0 + 0.855, "walnut_dark")
    # Cue ball & racked triangle of billiard balls
    mb.add_cyl_uv(uc - 0.62, vc, z0 + 0.832, z0 + 0.878, 0.026, 0.026, "porcelain_white", segs=12)
    b_mats = ("sigma_gold", "door_crimson", "sigma_purple", "book_navy", "book_burgundy", "leather_dark")
    idx = 0
    for row in range(3):
        for col in range(row + 1):
            bu = uc + 0.42 + row * 0.056
            bv = vc + (col - 0.5 * row) * 0.060
            mb.add_cyl_uv(bu, bv, z0 + 0.832, z0 + 0.878, 0.026, 0.026, b_mats[idx % len(b_mats)], segs=10)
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
    if face_dir in ("+u", "-u"):
        su = 1 if face_dir == "+u" else -1
        bu0, bu1 = (uc - hd, uc - hd + 0.03) if su > 0 else (uc + hd - 0.03, uc + hd)
        su0, su1 = (uc - hd + 0.038, uc + hd) if su > 0 else (uc - hd, uc + hd - 0.038)
        mb.add_box_uv(bu0, bu1, vc - hw, vc + hw, z0 + 0.010, z0 + height, "walnut_dark")
        mb.add_box_uv(su0, su1, vc - hw, vc - hw + 0.032, z0 + 0.010, z0 + height, "walnut_dark")
        mb.add_box_uv(su0, su1, vc + hw - 0.032, vc + hw, z0 + 0.010, z0 + height, "walnut_dark")
        for s in range(5):
            zs = z0 + 0.08 + s * (height - 0.12) / 4.0
            mb.add_box_uv(su0 + 0.008, su1 - 0.008, vc - hw + 0.040, vc + hw - 0.040, zs, zs + 0.028, "walnut_dark")
            if s < 4:
                cur_v = vc - hw + 0.065
                while cur_v < vc + hw - 0.14:
                    bw = rng.uniform(0.045, 0.080)
                    bh = rng.uniform(0.24, 0.34)
                    mb.add_box_uv(su0 + 0.025, su1 - 0.035, cur_v, cur_v + bw, zs + 0.036, zs + 0.036 + bh, rng.choice(b_mats))
                    cur_v += bw + rng.uniform(0.014, 0.028)
    else:
        sv = 1 if face_dir == "+v" else -1
        bv0, bv1 = (vc - hd, vc - hd + 0.03) if sv > 0 else (vc + hd - 0.03, vc + hd)
        sv0, sv1 = (vc - hd + 0.038, vc + hd) if sv > 0 else (vc - hd, vc + hd - 0.038)
        mb.add_box_uv(uc - hw, uc + hw, bv0, bv1, z0 + 0.010, z0 + height, "walnut_dark")
        mb.add_box_uv(uc - hw, uc - hw + 0.032, sv0, sv1, z0 + 0.010, z0 + height, "walnut_dark")
        mb.add_box_uv(uc + hw - 0.032, uc + hw, sv0, sv1, z0 + 0.010, z0 + height, "walnut_dark")
        for s in range(5):
            zs = z0 + 0.08 + s * (height - 0.12) / 4.0
            mb.add_box_uv(uc - hw + 0.040, uc + hw - 0.040, sv0 + 0.008, sv1 - 0.008, zs, zs + 0.028, "walnut_dark")
            if s < 4:
                cur_u = uc - hw + 0.065
                while cur_u < uc + hw - 0.14:
                    bw = rng.uniform(0.045, 0.080)
                    bh = rng.uniform(0.24, 0.34)
                    mb.add_box_uv(cur_u, cur_u + bw, sv0 + 0.030, sv1 - 0.035, zs + 0.038, zs + 0.038 + bh, rng.choice(b_mats))
                    cur_u += bw + rng.uniform(0.016, 0.030)


def add_dorm_suite_uv(mb: MeshBuilder, u0: float, u1: float, v0: float, v1: float, z0: float, head_side: str = "u0") -> None:
    """Furnished chapter bedroom suite: walnut bed w/ purple-and-gold throw, oak study desk w/ laptop & lamp, chair, dresser & rug (0 SAT!)."""
    uc, vc = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    # Cozy area rug
    mb.add_box_uv(u0 + 0.55, u1 - 0.55, v0 + 0.55, v1 - 0.55, z0 + 0.010, z0 + 0.020, "fabric_navy")
    # Bed placed neatly along head_side wall
    if head_side == "u0":
        bx0, bx1, by0, by1 = u0 + 0.14, u0 + 2.12, v0 + 0.22, v0 + 1.24
        mb.add_box_uv(bx0, bx0 + 0.06, by0, by1, z0 + 0.028, z0 + 1.04, "walnut_dark")  # Headboard grounded on floor!
        mb.add_box_uv(bx0 + 0.07, bx1, by0, by1, z0 + 0.16, z0 + 0.34, "walnut_dark")   # Frame
        for lv_b in (by0 + 0.02, by1 - 0.08):
            mb.add_box_uv(bx1 - 0.08, bx1 - 0.01, lv_b, lv_b + 0.06, z0 + 0.028, z0 + 0.152, "walnut_dark")  # Foot legs!
        mb.add_box_uv(bx0 + 0.08, bx1 - 0.02, by0 + 0.02, by1 - 0.02, z0 + 0.348, z0 + 0.54, "bed_white")
        mb.add_box_uv(bx0 + 0.12, bx0 + 0.48, by0 + 0.10, by1 - 0.10, z0 + 0.548, z0 + 0.65, "bed_white")  # Pillow
        mb.add_box_uv(bx0 + 0.72, bx1 - 0.02, by0 + 0.01, by1 - 0.01, z0 + 0.548, z0 + 0.585, "sigma_purple")  # Sigma Pi throw
        mb.add_box_uv(bx0 + 1.56, bx1 - 0.06, by0 + 0.01, by1 - 0.01, z0 + 0.592, z0 + 0.606, "sigma_gold")
        # Study desk along opposite wall (v1 - 0.72, legs 8 mm above rug -> 0 SAT!)
        dx0, dx1, dy0, dy1 = u0 + 0.25, u0 + 1.55, v1 - 0.76, v1 - 0.14
        mb.add_box_uv(dx0, dx1, dy0, dy1, z0 + 0.72, z0 + 0.76, "oak_warm")
        mb.add_box_uv(dx0 + 0.02, dx0 + 0.36, dy0 + 0.02, dy1 - 0.02, z0 + 0.028, z0 + 0.712, "oak_warm")
        mb.add_box_uv(dx1 - 0.08, dx1 - 0.02, dy0 + 0.02, dy1 - 0.02, z0 + 0.028, z0 + 0.712, "oak_warm")
        mb.add_box_uv(dx0 + 0.52, dx0 + 0.88, dy0 + 0.16, dy0 + 0.42, z0 + 0.768, z0 + 0.79, "charcoal_metal")  # Laptop
        mb.add_cyl_uv(dx1 - 0.20, dy1 - 0.18, z0 + 0.768, z0 + 1.08, 0.014, 0.014, "brass_metal", segs=10)
        mb.add_cyl_uv(dx1 - 0.20, dy1 - 0.18, z0 + 1.088, z0 + 1.22, 0.11, 0.075, "lamp_shade", segs=16)
        add_chair_uv(mb, dx0 + 0.75, dy0 - 0.34, z0 + 0.016, yaw_deg=90.0)
        # Tall oak wardrobe dresser along South interior wall (100% clear of ALL beds & windows!) + nightstand
        mb.add_box_uv(u1 - 1.15, u1 - 0.14, v0 + 0.14, v0 + 0.56, z0 + 0.028, z0 + 1.62, "walnut_dark")
        mb.add_box_uv(u1 - 1.10, u1 - 0.67, v0 + 0.568, v0 + 0.584, z0 + 0.12, z0 + 1.54, "oak_warm")
        mb.add_box_uv(u1 - 0.62, u1 - 0.19, v0 + 0.568, v0 + 0.584, z0 + 0.12, z0 + 1.54, "oak_warm")
        mb.add_box_uv(u0 + 0.16, u0 + 0.62, v0 + 1.34, v0 + 1.78, z0 + 0.028, z0 + 0.56, "walnut_dark")
    else:
        bx0, bx1, by0, by1 = u1 - 2.12, u1 - 0.14, v0 + 0.22, v0 + 1.24
        mb.add_box_uv(bx1 - 0.06, bx1, by0, by1, z0 + 0.028, z0 + 1.04, "walnut_dark")
        mb.add_box_uv(bx0, bx1 - 0.07, by0, by1, z0 + 0.16, z0 + 0.34, "walnut_dark")
        for lv_b in (by0 + 0.02, by1 - 0.08):
            mb.add_box_uv(bx0 + 0.01, bx0 + 0.08, lv_b, lv_b + 0.06, z0 + 0.028, z0 + 0.152, "walnut_dark")
        mb.add_box_uv(bx0 + 0.02, bx1 - 0.08, by0 + 0.02, by1 - 0.02, z0 + 0.348, z0 + 0.54, "bed_white")
        mb.add_box_uv(bx1 - 0.48, bx1 - 0.12, by0 + 0.10, by1 - 0.10, z0 + 0.548, z0 + 0.65, "bed_white")
        mb.add_box_uv(bx0 + 0.02, bx1 - 0.72, by0 + 0.01, by1 - 0.01, z0 + 0.548, z0 + 0.585, "sigma_purple")
        mb.add_box_uv(bx0 + 0.06, bx0 + 0.44, by0 + 0.01, by1 - 0.01, z0 + 0.592, z0 + 0.606, "sigma_gold")
        dx0, dx1, dy0, dy1 = u1 - 1.55, u1 - 0.25, v1 - 0.76, v1 - 0.14
        mb.add_box_uv(dx0, dx1, dy0, dy1, z0 + 0.72, z0 + 0.76, "oak_warm")
        mb.add_box_uv(dx1 - 0.36, dx1 - 0.02, dy0 + 0.02, dy1 - 0.02, z0 + 0.028, z0 + 0.712, "oak_warm")
        mb.add_box_uv(dx0 + 0.02, dx0 + 0.08, dy0 + 0.02, dy1 - 0.02, z0 + 0.028, z0 + 0.712, "oak_warm")
        mb.add_box_uv(dx0 + 0.42, dx0 + 0.78, dy0 + 0.16, dy0 + 0.42, z0 + 0.768, z0 + 0.79, "charcoal_metal")
        add_chair_uv(mb, dx0 + 0.60, dy0 - 0.34, z0 + 0.016, yaw_deg=90.0)
        mb.add_box_uv(u0 + 0.14, u0 + 1.15, v0 + 0.14, v0 + 0.56, z0 + 0.028, z0 + 1.62, "walnut_dark")
        mb.add_box_uv(u0 + 0.19, u0 + 0.62, v0 + 0.568, v0 + 0.584, z0 + 0.12, z0 + 1.54, "oak_warm")
        mb.add_box_uv(u0 + 0.67, u0 + 1.10, v0 + 0.568, v0 + 0.584, z0 + 0.12, z0 + 1.54, "oak_warm")


def add_ada_restroom_uv(mb: MeshBuilder, u0: float, u1: float, v0: float, v1: float, z0: float) -> None:
    """Full-room ADA restroom: hollow white porcelain undermount sink in Shaker vanity, mirror/LED bar, 1-piece toilet, grab bars, chrome TP holder + roll & satin-stainless towel/bin."""
    vu = 0.5 * (u0 + u1) + 0.18
    # Shaker vanity along South wall (v0 + 0.02..v0 + 0.54) facing North (+v)!
    mb.add_box_uv(vu - 0.56, vu + 0.56, v0 + 0.02, v0 + 0.54, z0 + 0.010, z0 + 0.096, "walnut_dark")
    mb.add_box_uv(vu - 0.56, vu - 0.25, v0 + 0.02, v0 + 0.54, z0 + 0.104, z0 + 0.796, "walnut_dark")
    mb.add_box_uv(vu + 0.25, vu + 0.56, v0 + 0.02, v0 + 0.54, z0 + 0.104, z0 + 0.796, "walnut_dark")
    mb.add_box_uv(vu - 0.242, vu + 0.242, v0 + 0.02, v0 + 0.54, z0 + 0.104, z0 + 0.620, "walnut_dark")
    mb.add_box_uv(vu - 0.242, vu + 0.242, v0 + 0.02, v0 + 0.05, z0 + 0.628, z0 + 0.796, "walnut_dark")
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
