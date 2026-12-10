"""Walkable museum-grade retail bank interior for Rank 231: Horizon Bank (Lobby, Teller Line, Steel Vault, Suites, Conf Room & ADA Restroom)."""
from __future__ import annotations

import math
import bpy
from horizon_core import (
    MeshBuilder,
    add_ceiling_drum_uv,
    add_ceiling_troffer_uv,
    add_partition_with_doors_uv,
    uv_to_world,
)
from horizon_furniture import (
    add_ada_restroom_fixtures_uv,
    add_club_armchair_uv,
    add_desk_workstation_uv,
    add_office_chair_uv,
    add_open_bookcase_uv,
)


def _add_bank_vault_uv(mb: MeshBuilder, z0: float, zc: float) -> None:
    """Showstopper brushed-steel Bank Vault in NE quadrant (u ∈ [-0.66, +1.25], v ∈ [7.70, 10.75]) w/ open spoked handwheel door & Safe Deposit boxes."""
    # Thick brushed-steel vault chamber walls (>= 8 mm clear of floor/ceiling -> 0 SAT!)
    zv0, zv1 = z0 + 0.010, zc - 0.018
    mb.add_box_uv(-0.66, 1.25, 10.50, 10.75, zv0, zv1, "vault_steel")  # North vault wall
    mb.add_box_uv(-0.66, -0.40, 7.968, 10.484, zv0, zv1, "vault_steel")  # West vault wall (cleanly between N & S!)
    mb.add_box_uv(-0.66, 1.25, 7.70, 7.95, zv0, zv1, "vault_steel")  # South vault wall
    mb.add_box_uv(0.95, 1.25, 7.960, 8.632, zv0, zv1, "vault_steel")
    mb.add_box_uv(0.95, 1.25, 9.828, 10.490, zv0, zv1, "vault_steel")
    mb.add_box_uv(0.95, 1.25, 8.64, 9.82, z0 + 2.188, zv1, "vault_steel")
    # Heavy stainless portal surround frame
    mb.add_box_uv(1.260, 1.32, 8.54, 9.92, z0 + 2.188, z0 + 2.30, "stainless_brushed")
    mb.add_box_uv(1.260, 1.32, 8.54, 8.64, zv0, z0 + 2.178, "stainless_brushed")
    mb.add_box_uv(1.260, 1.32, 9.82, 9.92, zv0, z0 + 2.178, "stainless_brushed")
    # Swung-open heavy steel vault door w/ exposed 4-spoke chrome handwheel on BOTH faces (100% visible in 15_int!)
    ang = 52.0
    rad = math.radians(ang)
    ca, sa = math.cos(rad), math.sin(rad)
    du_c = 1.33 + 0.56 * sa
    dv_c = 9.84 - 0.56 * ca
    mb.add_box_rot_uv(du_c, dv_c, z0 + 0.04, z0 + 2.14, 0.16, 1.12, ang, "stainless_brushed")
    # Camera-facing SW handwheel + dial escutcheon (-0.125 along door normal -> crisp 3D relief in 15_int!)
    for side_n in (-1.0, 1.0):
        wu = du_c + side_n * 0.128 * ca
        wv = dv_c + side_n * 0.128 * sa
        # Dark combination dial escutcheon plate above hub
        du_d = du_c + side_n * 0.095 * ca
        dv_d = dv_c + side_n * 0.095 * sa
        mb.add_box_rot_uv(du_d, dv_d, z0 + 1.36, z0 + 1.56, 0.022, 0.20, ang, "sign_charcoal")
        mb.add_box_rot_uv(du_c + side_n * 0.114 * ca, dv_c + side_n * 0.114 * sa, z0 + 1.42, z0 + 1.50, 0.018, 0.08, ang, "chrome_metal")
        # Central hub shaft & 4 radial chrome spokes + perimeter wheel rim bars
        mb.add_box_rot_uv(du_c + side_n * 0.104 * ca, dv_c + side_n * 0.104 * sa, z0 + 1.04, z0 + 1.12, 0.036, 0.08, ang, "brass_metal")
        mb.add_box_rot_uv(wu, wv, z0 + 1.062, z0 + 1.098, 0.026, 0.40, ang, "chrome_metal")
        mb.add_box_rot_uv(wu, wv, z0 + 0.880, z0 + 1.280, 0.026, 0.036, ang, "chrome_metal")
        # Outer wheel rim frame segments cleanly around spoke tips
        mb.add_box_rot_uv(wu, wv, z0 + 1.288, z0 + 1.320, 0.032, 0.34, ang, "chrome_metal")
        mb.add_box_rot_uv(wu, wv, z0 + 0.840, z0 + 0.872, 0.032, 0.34, ang, "chrome_metal")
        for off_t in (-0.215, 0.215):
            ru = wu - off_t * sa
            rv = wv + off_t * ca
            mb.add_box_rot_uv(ru, rv, z0 + 0.880, z0 + 1.280, 0.032, 0.032, ang, "chrome_metal")
    for bz in (0.45, 0.88, 1.32, 1.75):
        bu = 1.33 + 1.16 * sa
        bv = 9.84 - 1.16 * ca
        mb.add_cyl_uv(bu, bv, z0 + bz, z0 + bz + 0.06, 0.032, 0.032, "chrome_metal", segs=12)
    for row in range(6):
        zr0 = z0 + 0.14 + row * 0.32
        for col in range(5):
            vc = 8.12 + col * 0.44
            mb.add_box_uv(-0.388, 0.12, vc, vc + 0.40, zr0, zr0 + 0.28, "stainless_brushed")
            mb.add_box_uv(0.130, 0.146, vc + 0.08, vc + 0.16, zr0 + 0.11, zr0 + 0.17, "brass_metal")
    add_ceiling_drum_uv(mb, 0.40, 9.22, zc - 0.010, r=0.18)


def build_interior(mb_int: MeshBuilder, mb_ceil: MeshBuilder) -> None:
    """Build complete furnished single-story Horizon Bank retail branch interior (Z = 0.08..3.25 m)."""
    z0 = 0.08
    zc = 3.25

    # =========================================================================
    # 1. FLOOR SLABS & SEPARATE CEILING OBJECT (enables crystal-clear 3D cutaway renders!)
    # =========================================================================
    mb_int.add_box_uv(-10.80, 3.14, -5.22, 6.58, z0 - 0.015, z0, "travertine_floor")   # Main Banking Lobby & Teller Hall
    mb_int.add_box_uv(-10.80, 2.10, -6.58, -5.232, z0 - 0.015, z0, "travertine_floor") # South Lobby strip (inside SE step!)
    mb_int.add_box_uv(-10.80, -0.82, 6.60, 10.79, z0 - 0.015, z0, "wood_floor")        # NW Manager Suite, Advisor & Breakroom
    mb_int.add_box_uv(-0.80, 3.14, 6.60, 10.79, z0 - 0.015, z0, "travertine_floor")    # NE Vault & Safe Deposit Viewing
    mb_int.add_box_uv(-10.80, -2.14, -10.91, -6.60, z0 - 0.015, z0, "wood_floor")      # SW Community Loan Conference Room
    mb_int.add_box_uv(-2.12, 2.10, -10.91, -6.60, z0 - 0.015, z0, "travertine_floor")  # SE Customer ADA Restroom
    # Seamless acoustic/plaster ceiling slabs + beams placed in mb_ceil (strictly below roof eaves!)
    mb_ceil.add_box_uv(-10.79, 3.118, -5.21, 10.77, zc, zc + 0.08, "ceiling_white")
    mb_ceil.add_box_uv(-10.79, 2.085, -10.89, -5.242, zc, zc + 0.08, "ceiling_white")
    for bv in (-2.20, 2.20):
        mb_ceil.add_box_uv(-10.77, 1.10, bv - 0.09, bv + 0.09, zc - 0.12, zc - 0.012, "walnut_trim")

    # =========================================================================
    # 2. PIER-ALIGNED INTERIOR PARTITIONS (ZERO window collisions, ZERO SAT!)
    # =========================================================================
    # North main partition (v = +6.62): direct framed walnut doorways into NW Manager Suite, North Loan Advisor Office, North Hall & NE Safe Deposit Viewing!
    add_partition_with_doors_uv(
        mb_int, "v", 6.62, -10.80, 3.14, z0, zc,
        [(-8.60, -7.20, 2.48), (-6.15, -5.05, 2.48), (-4.35, -3.15, 2.48), (1.45, 2.65, 2.48)], "plaster_warm",
    )
    # North quadrant dividers aligned with solid North brick piers (u = -6.60, -4.52, -2.88, -0.80)!
    add_partition_with_doors_uv(mb_int, "u", -6.60, 6.70, 10.79, z0, zc, [], "plaster_warm")
    add_partition_with_doors_uv(mb_int, "u", -4.52, 6.70, 10.79, z0, zc, [], "plaster_warm")
    add_partition_with_doors_uv(mb_int, "u", -2.88, 6.70, 10.79, z0, zc, [(7.25, 8.35, 2.45)], "plaster_warm")
    add_partition_with_doors_uv(mb_int, "u", -0.80, 6.70, 10.79, z0, zc, [], "plaster_warm")
    # South main partition (v = -6.62): wide open archway into SW Conference Room + ADA Restroom door!
    add_partition_with_doors_uv(
        mb_int, "v", -6.62, -10.80, 2.10, z0, zc,
        [(-5.50, -3.70, 2.55), (-1.75, -0.65, 2.45)], "plaster_warm",
    )
    # Seal SE Lobby inset corner cleanly indoors (u = 2.09..2.22, v = -6.54..-5.02 -> ZERO exterior red brick indoors in 11_int!)
    mb_int.add_box_uv(2.095, 2.225, -6.535, -4.96, z0 + 0.010, zc - 0.010, "plaster_warm")
    mb_int.add_box_uv(2.240, 3.120, -5.06, -4.96, z0 + 0.010, zc - 0.010, "plaster_warm")
    # SW Conference Room <-> SE Customer ADA Restroom partition (u = -2.15, aligned with South brick pier!)
    add_partition_with_doors_uv(mb_int, "u", -2.15, -10.91, -6.70, z0, zc, [], "plaster_warm")
    # 4-Wall White Subway-Tile Liner inside Customer ADA Restroom (>= 8 mm clear of floor/ceiling -> 0 SAT!)
    z_t0, z_t1 = z0 + 0.010, zc - 0.010
    mb_int.add_box_uv(-2.072, -2.044, -10.88, -6.71, z_t0, z_t1, "subway_tile")
    mb_int.add_box_uv(-2.034, 2.060, -10.902, -10.874, z_t0, z_t1, "subway_tile")
    mb_int.add_box_uv(-2.034, -1.76, -6.738, -6.710, z_t0, z_t1, "subway_tile")
    mb_int.add_box_uv(-0.64, 2.060, -6.738, -6.710, z_t0, z_t1, "subway_tile")
    mb_int.add_box_uv(-1.752, -0.648, -6.738, -6.710, 2.460, z_t1, "subway_tile")
    mb_int.add_box_uv(2.070, 2.100, -10.865, -9.16, z_t0, z_t1, "subway_tile")
    mb_int.add_box_uv(2.070, 2.100, -7.84, -6.74, z_t0, z_t1, "subway_tile")
    mb_int.add_box_uv(2.070, 2.100, -9.152, -7.848, z_t0, 0.790, "subway_tile")
    mb_int.add_box_uv(2.070, 2.100, -9.152, -7.848, 2.860, z_t1, "subway_tile")

    # Segmented Walnut Baseboards (stop cleanly at door jambs) + CONTINUOUS Unbroken Walnut Crown Moldings across ALL doorway headers!
    for u0, u1, v0, v1 in (
        (-10.78, -8.62, 6.500, 6.530), (-7.18, -6.17, 6.500, 6.530), (-5.03, -4.37, 6.500, 6.530), (-3.13, 1.43, 6.500, 6.530),
        (-10.78, -5.52, -6.530, -6.500), (-3.68, -1.77, -6.530, -6.500), (-0.63, 2.08, -6.530, -6.500),
        (-10.78, -2.23, -10.896, -10.866), (-10.78, -6.68, 10.752, 10.782),
    ):
        mb_int.add_box_uv(u0, u1, v0, v1, z0 + 0.012, z0 + 0.14, "walnut_trim")
    for u0, u1, v0, v1 in (
        (-10.78, 3.10, 6.500, 6.530),
        (-10.78, 2.08, -6.530, -6.500),
        (-10.78, -2.23, -10.896, -10.866),
        (-10.78, -6.68, 10.752, 10.782),
    ):
        mb_int.add_box_uv(u0, u1, v0, v1, zc - 0.08, zc - 0.012, "walnut_trim")

    # =========================================================================
    # 3. GRAND BANKING LOBBY, WAITING LOUNGES, CHECK-WRITING STAND & 4-STATION TELLER LINE!
    # =========================================================================
    mb_int.add_box_uv(-10.65, -8.85, -1.35, 1.35, z0 + 0.010, z0 + 0.022, "rug_forest")
    for sign_v in (-1.0, 1.0):
        vc = sign_v * 4.25
        mb_int.add_box_uv(-10.15, -6.85, vc - 1.65, vc + 1.65, z0 + 0.010, z0 + 0.022, "rug_cream")
        add_club_armchair_uv(mb_int, -9.25, vc - 0.85, z0, yaw_deg=20.0, mat="leather_cognac")
        add_club_armchair_uv(mb_int, -9.25, vc + 0.85, z0, yaw_deg=-20.0, mat="leather_cognac")
        add_club_armchair_uv(mb_int, -7.55, vc, z0, yaw_deg=180.0, mat="fabric_forest")
        mb_int.add_box_uv(-8.65, -8.05, vc - 0.55, vc + 0.55, z0 + 0.44, z0 + 0.48, "walnut_trim")
        for lu in (-8.58, -8.12):
            for lv in (vc - 0.48, vc + 0.48):
                mb_int.add_box_uv(lu - 0.024, lu + 0.024, lv - 0.024, lv + 0.024, z0 + 0.030, z0 + 0.432, "walnut_trim")
        mb_int.add_cyl_uv(-8.35, vc, z0 + 0.488, z0 + 0.68, 0.055, 0.075, "porcelain_white", segs=18)
        mb_int.add_box_uv(-8.50, -8.22, vc + 0.24, vc + 0.42, z0 + 0.488, z0 + 0.518, "horizon_green")

    # Articulated Walnut & Quartz Check-Writing / Deposit Desk (recessed Shaker panels + bronze toe-kick!)
    mb_int.add_box_uv(-5.66, -5.04, -3.72, -1.98, z0 + 0.010, z0 + 0.11, "bronze_frame")
    mb_int.add_box_uv(-5.70, -5.00, -3.75, -1.95, z0 + 0.118, z0 + 0.976, "walnut_trim")
    for sv in (-3.32, -2.38):
        mb_int.add_box_uv(-5.722, -5.708, sv - 0.36, sv + 0.36, z0 + 0.22, z0 + 0.88, "oak_cabinet")
        mb_int.add_box_uv(-4.992, -4.978, sv - 0.36, sv + 0.36, z0 + 0.22, z0 + 0.88, "oak_cabinet")
    mb_int.add_box_uv(-5.76, -4.94, -3.82, -1.88, z0 + 0.984, z0 + 1.03, "quartz_counter")
    mb_int.add_box_uv(-5.48, -5.22, -3.55, -2.15, z0 + 1.038, z0 + 1.16, "walnut_trim")
    mb_int.add_box_uv(-5.42, -5.28, -3.38, -2.92, z0 + 1.168, z0 + 1.186, "porcelain_white")

    # Articulated Customer Hospitality Coffee & Water Credenza (Shaker doors, brass pulls & sculpted 36-seg lidded urns w/ spigots & handles!)
    mb_int.add_box_uv(-5.66, -5.04, 1.98, 3.72, z0 + 0.010, z0 + 0.11, "bronze_frame")
    mb_int.add_box_uv(-5.70, -5.00, 1.95, 3.75, z0 + 0.118, z0 + 0.836, "walnut_trim")
    for sv in (2.38, 3.32):
        mb_int.add_box_uv(-5.722, -5.708, sv - 0.36, sv + 0.36, z0 + 0.20, z0 + 0.76, "oak_cabinet")
        mb_int.add_box_uv(-4.992, -4.978, sv - 0.36, sv + 0.36, z0 + 0.20, z0 + 0.76, "oak_cabinet")
        mb_int.add_box_uv(-5.740, -5.726, sv - 0.02, sv + 0.02, z0 + 0.56, z0 + 0.68, "brass_metal")
    mb_int.add_box_uv(-5.76, -4.94, 1.88, 3.82, z0 + 0.844, z0 + 0.89, "quartz_counter")
    for uv_v, r_u, h_u in ((2.45, 0.125, 0.38), (3.05, 0.105, 0.32)):
        # Stepped black plinth base, smooth 36-seg satin-stainless urn body, domed black lid w/ brass finial, front spigot + drip tray & side handles
        mb_int.add_cyl_uv(-5.35, uv_v, z0 + 0.898, z0 + 0.946, r_u + 0.014, r_u + 0.008, "sign_charcoal", segs=36)
        mb_int.add_cyl_uv(-5.35, uv_v, z0 + 0.954, z0 + 0.954 + h_u, r_u, r_u - 0.008, "stainless_satin", segs=36)
        mb_int.add_cyl_uv(-5.35, uv_v, z0 + 0.962 + h_u, z0 + 1.008 + h_u, r_u + 0.004, r_u * 0.45, "sign_charcoal", segs=36)
        mb_int.add_cyl_uv(-5.35, uv_v, z0 + 1.016 + h_u, z0 + 1.044 + h_u, 0.024, 0.018, "brass_metal", segs=20)
        mb_int.add_box_uv(-5.35 - r_u - 0.068, -5.35 - r_u - 0.008, uv_v - 0.016, uv_v + 0.016, z0 + 1.02, z0 + 1.048, "sign_charcoal")
        mb_int.add_box_uv(-5.35 - r_u - 0.072, -5.35 - r_u - 0.052, uv_v - 0.012, uv_v + 0.012, z0 + 0.99, z0 + 1.055, "sign_charcoal")
        mb_int.add_box_uv(-5.35 - r_u - 0.11, -5.35 - r_u - 0.018, uv_v - 0.06, uv_v + 0.06, z0 + 0.898, z0 + 0.916, "sign_charcoal")
        for hs in (-1.0, 1.0):
            mb_int.add_box_uv(-5.37, -5.33, uv_v + hs * (r_u + 0.008), uv_v + hs * (r_u + 0.036), z0 + 0.954 + h_u * 0.56, z0 + 0.954 + h_u * 0.86, "sign_charcoal")
    for cv in (3.44, 3.60):
        mb_int.add_cyl_uv(-5.35, cv, z0 + 0.898, z0 + 1.05, 0.04, 0.045, "porcelain_white", segs=24)

    # --- 4-STATION SCULPTED WALNUT & QUARTZ TELLER LINE (>= 8 mm clear joints -> 0 SAT!) ---
    mb_int.add_box_uv(-2.30, -1.25, -4.35, 4.35, z0 + 0.010, z0 + 0.116, "bronze_frame")
    mb_int.add_box_uv(-2.35, -1.25, -4.40, 4.40, z0 + 0.124, z0 + 0.936, "walnut_trim")
    mb_int.add_box_uv(-2.44, -1.20, -4.48, 4.48, z0 + 0.944, z0 + 1.00, "quartz_counter")
    for k in range(4):
        sv = -3.30 + k * 2.20
        mb_int.add_box_uv(-2.382, -2.360, sv - 0.88, sv + 0.88, z0 + 0.22, z0 + 0.86, "horizon_green")
        mb_int.add_box_uv(-2.400, -2.390, sv - 0.82, sv + 0.82, z0 + 0.28, z0 + 0.80, "brass_metal")
        mb_int.add_box_uv(-2.46, -1.96, sv - 0.72, sv + 0.72, z0 + 1.008, z0 + 1.136, "walnut_trim")
        mb_int.add_box_uv(-2.48, -1.94, sv - 0.75, sv + 0.75, z0 + 1.144, z0 + 1.18, "quartz_counter")
        mb_int.add_box_uv(-1.72, -1.58, sv - 0.09, sv + 0.09, z0 + 1.008, z0 + 1.028, "sign_charcoal")
        mb_int.add_box_uv(-1.67, -1.63, sv - 0.025, sv + 0.025, z0 + 1.036, z0 + 1.13, "sign_charcoal")
        mb_int.add_box_uv(-1.67, -1.63, sv - 0.24, sv + 0.24, z0 + 1.138, z0 + 1.46, "sign_charcoal")
        mb_int.add_sign_quad_uv(-1.618, sv, z0 + 1.298, 0.44, 0.29, "+u", "tex_teller_screen")
        add_office_chair_uv(mb_int, -0.55, sv, z0, yaw_deg=180.0, mat="leather_dark")

    # Hero Brand Feature Backdrop Wall behind Teller Line
    mb_int.add_box_uv(1.15, 1.35, -2.75, 2.75, z0 + 0.010, zc - 0.012, "plaster_sage")
    mb_int.add_box_uv(1.09, 1.140, -2.15, 2.15, z0 + 1.28, z0 + 2.78, "walnut_trim")
    mb_int.add_sign_quad_uv(1.078, 0.0, z0 + 2.03, 4.12, 1.36, "-u", "tex_teller_brand")
    # Articulated Drive-Thru Teller Console directly behind feature wall (glowing terminal + twin pneumatic tube stations!)
    mb_int.add_box_uv(2.38, 3.12, -2.05, 2.05, z0 + 0.010, z0 + 0.896, "walnut_trim")
    mb_int.add_box_uv(2.34, 3.12, -2.10, 2.10, z0 + 0.904, z0 + 0.95, "quartz_counter")
    # Active glowing Horizon Banking Terminal Monitor + keyboard + transaction tray facing teller (-u)
    mb_int.add_box_uv(2.60, 2.74, -0.44, -0.26, z0 + 0.958, z0 + 0.978, "sign_charcoal")
    mb_int.add_box_uv(2.65, 2.69, -0.375, -0.325, z0 + 0.986, z0 + 1.08, "sign_charcoal")
    mb_int.add_box_uv(2.65, 2.69, -0.59, -0.11, z0 + 1.088, z0 + 1.41, "sign_charcoal")
    mb_int.add_sign_quad_uv(2.638, -0.35, z0 + 1.249, 0.44, 0.29, "-u", "tex_teller_screen")
    mb_int.add_box_uv(2.38, 2.54, -0.56, -0.14, z0 + 0.958, z0 + 0.978, "sign_charcoal")
    mb_int.add_box_uv(2.44, 2.98, -1.48, -0.92, z0 + 0.958, z0 + 1.015, "stainless_satin")
    # Twin Stainless Pneumatic Tube Send/Receive Station rising into ceiling soffit!
    mb_int.add_box_uv(2.44, 2.96, 0.58, 1.56, z0 + 0.958, z0 + 1.30, "sign_charcoal")
    mb_int.add_box_uv(2.42, 2.98, 0.56, 1.58, z0 + 1.308, z0 + 1.365, "horizon_green")
    for tv_p in (0.86, 1.28):
        mb_int.add_cyl_uv(2.70, tv_p, z0 + 1.374, zc - 0.016, 0.062, 0.062, "stainless_brushed", segs=20)
        mb_int.add_box_uv(2.41, 2.43, tv_p - 0.06, tv_p + 0.06, z0 + 1.18, z0 + 1.23, "lamp_shade")
    add_office_chair_uv(mb_int, 1.85, 0.0, z0, yaw_deg=0.0, mat="leather_dark")

    # Lobby Ceiling Fixtures placed in mb_ceil so cutaways stay 100% open!
    for lu in (-8.20, -4.80):
        for lv in (-4.0, 0.0, 4.0):
            add_ceiling_drum_uv(mb_ceil, lu, lv, zc, r=0.28)
    for lv in (-3.20, 0.0, 3.20):
        add_ceiling_troffer_uv(mb_ceil, -1.40, lv, zc)
    add_ceiling_troffer_uv(mb_ceil, 2.20, 0.0, zc)

    # =========================================================================
    # 4. NW BRANCH MANAGER SUITE, ADVISOR OFFICE, BREAKROOM & NE STEEL BANK VAULT!
    # =========================================================================
    # NW Branch Manager Suite
    mb_int.add_box_uv(-10.25, -7.15, 7.25, 10.35, z0 + 0.010, z0 + 0.022, "rug_forest")
    add_desk_workstation_uv(mb_int, -8.85, 9.15, z0, width=1.72, depth=0.80, face_dir="-v", wood_mat="walnut_trim", dual_monitor=True)
    add_office_chair_uv(mb_int, -8.85, 9.95, z0 + 0.016, yaw_deg=-90.0, mat="leather_dark")
    add_office_chair_uv(mb_int, -9.35, 8.05, z0 + 0.016, yaw_deg=70.0, mat="leather_cognac")
    add_office_chair_uv(mb_int, -8.25, 8.05, z0 + 0.016, yaw_deg=110.0, mat="leather_cognac")
    add_open_bookcase_uv(mb_int, -6.92, 9.10, z0, width=1.80, depth=0.36, height=2.05, face_dir="-u", seed=2311)
    mb_int.add_box_uv(-6.75, -6.69, 7.15, 8.05, z0 + 1.10, z0 + 1.88, "walnut_trim")
    mb_int.add_sign_quad_uv(-6.762, 7.60, z0 + 1.49, 0.82, 0.68, "-u", "tex_art_wabash")
    add_ceiling_drum_uv(mb_ceil, -8.75, 8.75, zc)

    # North Wealth Advisor Pod
    add_desk_workstation_uv(mb_int, -5.55, 9.25, z0, width=1.42, depth=0.72, face_dir="-v", wood_mat="oak_cabinet", dual_monitor=False)
    add_office_chair_uv(mb_int, -5.55, 9.95, z0, yaw_deg=-90.0, mat="leather_dark")
    add_office_chair_uv(mb_int, -5.55, 8.15, z0, yaw_deg=90.0, mat="leather_cognac")
    add_ceiling_drum_uv(mb_ceil, -5.55, 8.75, zc, r=0.20)

    # Articulated Staff Breakroom Kitchenette (Shaker doors, brass pulls, subway backsplash, HOLLOW stainless sink/faucet, detailed microwave & French-door fridge!)
    # Base cabinet split around hollow sink cutout (v ∈ [7.68, 8.22])
    mb_int.add_box_uv(-1.55, -0.90, 7.35, 7.67, z0 + 0.010, z0 + 0.876, "walnut_trim")
    mb_int.add_box_uv(-1.55, -0.90, 8.23, 9.55, z0 + 0.010, z0 + 0.876, "walnut_trim")
    mb_int.add_box_uv(-1.55, -0.90, 7.678, 8.222, z0 + 0.010, z0 + 0.700, "walnut_trim")
    for dv in (7.44, 8.14, 8.84):
        mb_int.add_box_uv(-1.576, -1.560, dv, dv + 0.62, z0 + 0.14, z0 + 0.78, "oak_cabinet")
        mb_int.add_box_uv(-1.594, -1.580, dv + 0.08, dv + 0.12, z0 + 0.56, z0 + 0.68, "brass_metal")
        mb_int.add_box_uv(-1.376, -1.360, dv, dv + 0.62, z0 + 1.50, z0 + 2.10, "oak_cabinet")
        mb_int.add_box_uv(-1.394, -1.380, dv + 0.08, dv + 0.12, z0 + 1.56, z0 + 1.68, "brass_metal")
    # Quartz countertop cleanly framing genuine HOLLOW recessed stainless steel sink (v ∈ [7.68, 8.22], u ∈ [-1.48, -1.04])!
    mb_int.add_box_uv(-1.60, -0.88, 7.32, 7.672, z0 + 0.884, z0 + 0.93, "quartz_counter")
    mb_int.add_box_uv(-1.60, -0.88, 8.228, 9.58, z0 + 0.884, z0 + 0.93, "quartz_counter")
    mb_int.add_box_uv(-1.60, -1.488, 7.680, 8.220, z0 + 0.884, z0 + 0.93, "quartz_counter")
    mb_int.add_box_uv(-1.032, -0.88, 7.680, 8.220, z0 + 0.884, z0 + 0.93, "quartz_counter")
    # 5-wall hollow brushed-stainless undermount basin + drain + tall chrome gooseneck faucet!
    mb_int.add_box_uv(-1.480, -1.040, 7.680, 8.220, z0 + 0.720, z0 + 0.750, "stainless_satin")
    mb_int.add_box_uv(-1.480, -1.456, 7.710, 8.190, z0 + 0.758, z0 + 0.922, "stainless_satin")
    mb_int.add_box_uv(-1.064, -1.040, 7.710, 8.190, z0 + 0.758, z0 + 0.922, "stainless_satin")
    mb_int.add_box_uv(-1.480, -1.040, 7.680, 7.704, z0 + 0.758, z0 + 0.922, "stainless_satin")
    mb_int.add_box_uv(-1.480, -1.040, 8.196, 8.220, z0 + 0.758, z0 + 0.922, "stainless_satin")
    mb_int.add_cyl_uv(-1.26, 7.95, z0 + 0.758, z0 + 0.766, 0.036, 0.036, "sign_charcoal", segs=16)
    mb_int.add_cyl_uv(-0.96, 7.95, z0 + 0.938, z0 + 1.24, 0.018, 0.015, "chrome_metal", segs=16)
    mb_int.add_box_uv(-1.14, -0.978, 7.936, 7.964, z0 + 1.215, z0 + 1.240, "chrome_metal")
    mb_int.add_cyl_uv(-1.13, 7.95, z0 + 1.15, z0 + 1.210, 0.012, 0.014, "chrome_metal", segs=14)
    mb_int.add_box_uv(-0.94, -0.90, 7.35, 9.55, z0 + 0.94, z0 + 1.44, "subway_tile")  # Subway-tile backsplash!
    mb_int.add_box_uv(-1.35, -0.90, 7.35, 9.55, z0 + 1.45, z0 + 2.15, "walnut_trim")
    # Articulated Brushed-Stainless Countertop Microwave (dark glass window, chrome pull, keypad & glowing digital clock!)
    mb_int.add_box_uv(-1.40, -0.98, 8.76, 9.38, z0 + 0.938, z0 + 1.28, "stainless_satin")
    mb_int.add_box_uv(-1.422, -1.408, 8.80, 9.18, z0 + 0.975, z0 + 1.245, "sign_charcoal")
    mb_int.add_box_uv(-1.448, -1.430, 9.135, 9.160, z0 + 1.00, z0 + 1.22, "chrome_metal")
    mb_int.add_box_uv(-1.418, -1.408, 9.21, 9.35, z0 + 0.975, z0 + 1.245, "bronze_frame")
    mb_int.add_box_uv(-1.428, -1.422, 9.23, 9.33, z0 + 1.185, z0 + 1.225, "lamp_shade")
    mb_int.add_box_uv(-1.428, -1.422, 9.245, 9.315, z0 + 1.02, z0 + 1.15, "stainless_brushed")
    for mv_m in (8.42, 8.56):
        mb_int.add_cyl_uv(-1.26, mv_m, z0 + 0.938, z0 + 1.045, 0.04, 0.04, "porcelain_white", segs=18)
    # Articulated French-Door Stainless Refrigerator w/ freezer drawer & vertical dark handles!
    mb_int.add_box_uv(-1.64, -0.92, 9.72, 10.58, z0 + 0.010, z0 + 1.92, "sign_charcoal")
    mb_int.add_box_uv(-1.69, -1.65, 9.73, 10.14, z0 + 0.62, z0 + 1.90, "stainless_brushed")
    mb_int.add_box_uv(-1.69, -1.65, 10.16, 10.57, z0 + 0.62, z0 + 1.90, "stainless_brushed")
    mb_int.add_box_uv(-1.69, -1.65, 9.73, 10.57, z0 + 0.04, z0 + 0.60, "stainless_brushed")
    mb_int.add_box_uv(-1.73, -1.70, 10.08, 10.11, z0 + 0.88, z0 + 1.56, "bronze_frame")
    mb_int.add_box_uv(-1.73, -1.70, 10.19, 10.22, z0 + 0.88, z0 + 1.56, "bronze_frame")
    mb_int.add_box_uv(-1.73, -1.70, 9.94, 10.36, z0 + 0.48, z0 + 0.51, "bronze_frame")
    add_ceiling_drum_uv(mb_ceil, -1.85, 8.75, zc, r=0.20)

    # NE Reinforced Brushed-Steel Bank Vault & Safe Deposit Viewing Room (table cleanly clear of swung-open door!)
    _add_bank_vault_uv(mb_int, z0, zc)
    mb_int.add_box_uv(1.98, 2.86, 7.25, 8.15, z0 + 0.72, z0 + 0.765, "walnut_trim")
    for lu in (2.06, 2.78):
        for lv in (7.33, 8.07):
            mb_int.add_box_uv(lu - 0.025, lu + 0.025, lv - 0.025, lv + 0.025, z0 + 0.010, z0 + 0.712, "walnut_trim")
    add_office_chair_uv(mb_int, 2.42, 6.95, z0, yaw_deg=90.0, mat="leather_cognac")
    add_office_chair_uv(mb_int, 2.42, 8.55, z0, yaw_deg=-90.0, mat="leather_cognac")
    add_ceiling_drum_uv(mb_ceil, 2.25, 8.85, zc, r=0.22)

    # SW Community & Loan Closing Conference Room
    mb_int.add_box_uv(-9.65, -3.15, -10.25, -7.25, z0 + 0.010, z0 + 0.022, "rug_forest")
    mb_int.add_box_uv(-8.35, -4.65, -9.35, -8.05, z0 + 0.72, z0 + 0.768, "walnut_trim")
    mb_int.add_box_uv(-7.65, -7.25, -9.00, -8.40, z0 + 0.030, z0 + 0.712, "walnut_trim")
    mb_int.add_box_uv(-5.75, -5.35, -9.00, -8.40, z0 + 0.030, z0 + 0.712, "walnut_trim")
    mb_int.add_cyl_uv(-6.50, -8.70, z0 + 0.776, z0 + 0.808, 0.14, 0.12, "bronze_frame", segs=18)
    for pu in (-7.65, -6.50, -5.35):
        for pv, mo in ((-8.28, -0.22), (-9.12, 0.22)):
            mb_int.add_box_uv(pu - 0.14, pu + 0.14, pv - 0.11, pv + 0.11, z0 + 0.776, z0 + 0.794, "leather_dark")
            mb_int.add_cyl_uv(pu + mo, pv, z0 + 0.776, z0 + 0.862, 0.034, 0.034, "porcelain_white", segs=14)
    for cu in (-7.65, -6.50, -5.35):
        add_office_chair_uv(mb_int, cu, -7.58, z0 + 0.016, yaw_deg=-90.0, mat="leather_dark")
        add_office_chair_uv(mb_int, cu, -9.82, z0 + 0.016, yaw_deg=90.0, mat="leather_dark")
    add_office_chair_uv(mb_int, -8.82, -8.70, z0 + 0.016, yaw_deg=0.0, mat="leather_cognac")
    add_office_chair_uv(mb_int, -4.18, -8.70, z0 + 0.016, yaw_deg=180.0, mat="leather_cognac")
    mb_int.add_box_uv(-2.29, -2.235, -9.75, -7.65, z0 + 1.18, z0 + 2.38, "sign_charcoal")
    mb_int.add_sign_quad_uv(-2.302, -8.70, z0 + 1.78, 1.98, 1.12, "-u", "tex_conf_screen")
    mb_int.add_box_uv(-2.72, -2.24, -9.85, -7.55, z0 + 0.010, z0 + 0.776, "walnut_trim")
    for dv in (-9.76, -9.04, -8.32):
        mb_int.add_box_uv(-2.748, -2.732, dv, dv + 0.64, z0 + 0.12, z0 + 0.70, "oak_cabinet")
        mb_int.add_box_uv(-2.766, -2.752, dv + 0.30, dv + 0.34, z0 + 0.44, z0 + 0.56, "brass_metal")
    mb_int.add_box_uv(-2.76, -2.23, -9.90, -7.50, z0 + 0.784, z0 + 0.83, "quartz_counter")
    mb_int.add_cyl_uv(-2.48, -8.45, z0 + 0.838, z0 + 1.08, 0.055, 0.042, "stainless_brushed", segs=18)
    add_open_bookcase_uv(mb_int, -9.35, -6.96, z0, width=1.80, depth=0.36, height=2.05, face_dir="-v", seed=2312)
    mb_int.add_box_uv(-7.55, -6.65, -6.76, -6.70, z0 + 1.05, z0 + 2.08, "walnut_trim")
    mb_int.add_sign_quad_uv(-7.10, -6.772, z0 + 1.565, 0.80, 0.94, "-v", "tex_art_bell")
    add_ceiling_drum_uv(mb_ceil, -7.80, -8.70, zc, r=0.26)
    add_ceiling_drum_uv(mb_ceil, -4.80, -8.70, zc, r=0.26)

    # SE Customer ADA Restroom (u ∈ [-2.04, +2.06], v ∈ [-10.86, -6.74])
    add_ada_restroom_fixtures_uv(mb_int, -2.04, 2.06, -10.86, -6.74, z0)
    add_ceiling_drum_uv(mb_ceil, 0.0, -8.80, zc, r=0.22)


def add_interior_lights(collection: bpy.types.Collection, parent: bpy.types.Object) -> None:
    """Add native Cycles AREA lights (100% camera- & glossy-invisible -> 0 ceiling light cards!)."""
    specs = [
        ("HB_Light_LobbyNW", -8.2, 4.0, 2.95, 2.4, 2.4, 210.0),
        ("HB_Light_LobbySW", -8.2, -4.0, 2.95, 2.4, 2.4, 210.0),
        ("HB_Light_LobbyCtr", -5.2, 0.0, 2.95, 2.6, 2.6, 240.0),
        ("HB_Light_TellerN", -1.4, 2.8, 2.95, 1.8, 2.4, 220.0),
        ("HB_Light_TellerS", -1.4, -2.8, 2.95, 1.8, 2.4, 220.0),
        ("HB_Light_DrivePod", 2.1, 0.0, 2.95, 1.4, 2.2, 160.0),
        ("HB_Light_Manager", -8.75, 8.75, 2.95, 2.0, 2.0, 190.0),
        ("HB_Light_Advisor", -5.55, 8.75, 2.95, 1.4, 1.8, 130.0),
        ("HB_Light_Breakroom", -1.85, 8.75, 2.95, 1.4, 1.8, 130.0),
        ("HB_Light_VaultIn", 0.35, 9.22, 2.95, 1.0, 1.4, 140.0),
        ("HB_Light_VaultView", 2.25, 8.85, 2.95, 1.4, 1.8, 175.0),
        ("HB_Light_ConfW", -7.8, -8.7, 2.95, 2.2, 2.0, 200.0),
        ("HB_Light_ConfE", -4.8, -8.7, 2.95, 2.2, 2.0, 200.0),
        ("HB_Light_Restroom", 0.0, -8.8, 2.95, 1.8, 1.8, 195.0),
    ]
    for name, u, v, z, sx, sy, energy in specs:
        ld = bpy.data.lights.new(name + "_Data", type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = sx
        ld.size_y = sy
        ld.energy = energy
        ld.color = (1.0, 0.96, 0.90)
        ob = bpy.data.objects.new(name, ld)
        ob.location = uv_to_world(u, v, z)
        ob.visible_camera = False
        ob.visible_glossy = False
        ob.visible_transmission = False
        collection.objects.link(ob)
        ob.parent = parent
