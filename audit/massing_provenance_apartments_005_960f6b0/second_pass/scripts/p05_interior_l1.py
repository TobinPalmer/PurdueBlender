"""Photo-faithful Level 1 Interiors for Rank 227: Provenance Apartments 005 — Building F / 143
(`massing_provenance_apartments_005_960f6b0`), matching official prov_web_01..18 gallery 1:1:
- Showcase Unit 101 Open Living Room (charcoal sofa, burnt-orange pillows, round marble table, fluted credenza!)
- Showcase Unit 101 Two-Tone White/Oak Waterfall Island Kitchen (3 black pendants, 4 barstools, stainless suite!)
- Showcase Unit 101 Primary Bedroom & Iconic Oak-Vanity / Striped-Curtain Bathroom (prov_web_16..18!)
- West Entry Lobby & Package/Mail Room + 1F Frosted-Window ADA Restroom + East Co-Working Lounge + All L1 Suites!
"""

import math
from p05_core import GABLE_BAYS, Z_L1_TOP, Z_L1_CEIL
from p05_mesh import (
    add_area_light, add_baseboard, add_chair, add_flush_led, add_hollow_sink,
    add_indoor_plant, add_island_pendant, add_sculpted_toilet, add_sofa, build_partition,
)


def add_provenance_kitchen(b, b_ceil, u0, u1, v_back, z0, z_ceil, facing_south=True):
    """Exact prov_web_03..09 Two-Tone Matte-White Upper / Natural-Oak Lower Kitchen + Waterfall Quartz Island (0/0 SAT!)."""
    sgn = -1.0 if facing_south else 1.0
    v_back = v_back + sgn * 0.04  # Extra 40 mm clearance from corridor partition!
    u_cab_end = u1 - 0.92          # Strictly 40 mm clear of stainless fridge (u1 - 0.88 .. u1)!
    va = min(v_back, v_back + sgn * 0.68)
    vc = max(v_back, v_back + sgn * 0.68)
    b.box(u0, u_cab_end, va + 0.04, vc - 0.04, z0 + 0.02, z0 + 0.11, "door_charcoal")
    b.box(u0, u_cab_end, va, vc, z0 + 0.13, z0 + 0.87, "oak_natural")
    b.box(u0 - 0.02, u_cab_end + 0.02, va - 0.02, vc + 0.02, z0 + 0.89, z0 + 0.94, "quartz_white")
    bs_a, bs_b = (v_back - 0.06, v_back - 0.02) if facing_south else (v_back + 0.02, v_back + 0.06)
    b.box(u0, u_cab_end, bs_a, bs_b, z0 + 0.96, z0 + 1.56, "subway_tile")
    n_cab = max(2, int((u_cab_end - u0) / 0.88))
    cw = (u_cab_end - u0) / float(n_cab)
    for k in range(n_cab):
        cu0 = u0 + k * cw
        ua, ub = min(v_back, v_back + sgn * 0.36), max(v_back, v_back + sgn * 0.36)
        pf_v0, pf_v1 = (va - 0.048, va - 0.020) if facing_south else (vc + 0.020, vc + 0.048)
        gl_v0, gl_v1 = (pf_v0 - 0.036, pf_v0 - 0.018) if facing_south else (pf_v1 + 0.018, pf_v1 + 0.036)
        mw_v0, mw_v1 = (ua - 0.036, ua - 0.018) if facing_south else (ub + 0.018, ub + 0.036)
        if k == 1:
            b.box(cu0 + 0.04, cu0 + cw - 0.04, pf_v0, pf_v1, z0 + 0.16, z0 + 0.84, "stainless")
            b.box(cu0 + 0.12, cu0 + cw - 0.12, gl_v0, gl_v1, z0 + 0.32, z0 + 0.66, "basin_dark")
            b.box(cu0 + 0.14, cu0 + cw - 0.14, gl_v0, gl_v1, z0 + 0.72, z0 + 0.76, "metal_black")
            b.box(cu0 + 0.08, cu0 + cw - 0.08, va + 0.10, vc - 0.10, z0 + 0.96, z0 + 0.985, "metal_black")
            b.box(cu0 + 0.04, cu0 + cw - 0.04, ua, ub, z0 + 1.58, z0 + 1.94, "stainless")
            b.box(cu0 + 0.12, cu0 + cw - 0.24, mw_v0, mw_v1, z0 + 1.64, z0 + 1.88, "basin_dark")
            b.box(cu0 + 0.02, cu0 + cw - 0.02, ua, ub, z0 + 1.96, z0 + 2.30, "cabinet_white")
        else:
            b.box(cu0 + 0.04, cu0 + cw - 0.04, pf_v0, pf_v1, z0 + 0.16, z0 + 0.84, "oak_natural")
            b.box(cu0 + cw - 0.16, cu0 + cw - 0.12, gl_v0, gl_v1, z0 + 0.62, z0 + 0.78, "metal_black")
            b.box(cu0 + 0.02, cu0 + cw - 0.02, ua, ub, z0 + 1.58, z0 + 2.30, "cabinet_white")
    # Countertop espresso machine & warm oak cutting board for magazine realism (strictly >=18 mm clear!)
    ec_v = 0.5 * (va + vc)
    b.box(u0 + 0.14, u0 + 0.42, ec_v - 0.14, ec_v + 0.14, z0 + 0.96, z0 + 1.24, "metal_black")
    b.cylinder_z(u0 + 0.50, ec_v, z0 + 0.96, z0 + 1.05, 0.036, "porcelain", segs=12)
    b.box(u_cab_end - 0.48, u_cab_end - 0.12, ec_v - 0.15, ec_v + 0.15, z0 + 0.96, z0 + 0.99, "oak_natural")
    # Tall Dual-Door Brushed Stainless Fridge strictly 40 mm clear of base/upper cabinets (u1 - 0.88 .. u1)
    b.box(u1 - 0.88, u1, va - 0.06 if facing_south else va, vc if facing_south else vc + 0.06, z0 + 0.02, z0 + 2.12, "stainless")
    fh_v = (va - 0.095) if facing_south else (vc + 0.095)
    b.box(u1 - 0.50, u1 - 0.46, fh_v - 0.012, fh_v + 0.012, z0 + 0.78, z0 + 1.64, "metal_black")
    b.box(u1 - 0.42, u1 - 0.38, fh_v - 0.012, fh_v + 0.012, z0 + 0.78, z0 + 1.64, "metal_black")

    # Signature White Quartz Waterfall Kitchen Island + True Hollow Recessed Sink + 3 Barstools + 3 Black Pendants!
    vi = v_back + sgn * 2.25
    iu0, iu1 = u0 + 0.20, u1 - 0.20
    b.box(iu0 + 0.08, iu1 - 0.08, vi - 0.32, vi + 0.32, z0 + 0.02, z0 + 0.88, "oak_natural")
    b.box(iu0, iu1, vi - 0.46, vi + 0.46, z0 + 0.90, z0 + 0.96, "quartz_white")
    b.box(iu0, iu0 + 0.055, vi - 0.46, vi + 0.46, z0 + 0.02, z0 + 0.88, "quartz_white")
    b.box(iu1 - 0.055, iu1, vi - 0.46, vi + 0.46, z0 + 0.02, z0 + 0.88, "quartz_white")
    mcu = 0.5 * (iu0 + iu1)
    add_hollow_sink(b, mcu, vi, z0 + 0.96, su=0.38, sv=0.22, mat_rim="stainless", mat_in="basin_dark")
    b.pipe((mcu, vi - sgn * 0.28, z0 + 0.98), (mcu, vi - sgn * 0.28, z0 + 1.32), 0.014, "metal_black", segs=8)
    b.pipe((mcu, vi - sgn * 0.28, z0 + 1.32), (mcu, vi - sgn * 0.06, z0 + 1.24), 0.012, "metal_black", segs=8)
    # Ceramic fruit bowl on island counter
    b.cylinder_z(iu0 + 0.42, vi, z0 + 0.978, z0 + 1.045, 0.14, "porcelain", segs=18)
    for k in range(3):
        su = iu0 + 0.55 + k * ((iu1 - iu0 - 1.10) / 2.0)
        add_chair(b, su, vi + sgn * 0.72, z0, yaw=(0.0 if facing_south else math.pi), mat_seat="door_charcoal", style="stool")
        add_island_pendant(b_ceil, su, vi, z_ceil, drop=0.80)


def add_provenance_living(b, u0, u1, v_win, z0, facing_south=True, credenza_side="-U", art_mat="P05_Sign_ArtAbstract"):
    """Exact prov_web_01/10/11/13/14 Provenance Living Room: charcoal sofa facing coffee table & credenza,
    burnt-orange pillows, round white-marble table, textured cream rug, dark fluted credenza & potted ficus!"""
    cu = 0.5 * (u0 + u1)
    sgn = -1.0 if facing_south else 1.0
    cv_s = v_win - sgn * 2.55
    b.box(cu - 1.35, cu + 1.35, cv_s - 0.85, cv_s + 0.85, z0 + 0.014, z0 + 0.028, "rug_cream")
    # Charcoal 3-seat sofa oriented cleanly TOWARD coffee table, rug & sunlit South window!
    sf_v = cv_s - sgn * 1.55
    add_sofa(b, cu, sf_v, z0, length=2.15, yaw=(math.pi if facing_south else 0.0),
             mat="sofa_charcoal", pillow_a="pillow_orange", pillow_b="pillow_cream")
    # Round white-marble & black-iron coffee table (prov_web_01/11 exact!)
    b.cylinder_z(cu, cv_s, z0 + 0.42, z0 + 0.46, 0.54, "quartz_white", segs=28)
    for k in range(4):
        a = k * math.pi * 0.5 + 0.4
        b.pipe((cu + 0.46 * math.cos(a), cv_s + 0.46 * math.sin(a), z0 + 0.045),
               (cu + 0.46 * math.cos(a), cv_s + 0.46 * math.sin(a), z0 + 0.40), 0.012, "metal_black", segs=6)
    b.box(cu - 0.14, cu + 0.14, cv_s - 0.11, cv_s + 0.11, z0 + 0.48, z0 + 0.515, "pillow_orange")
    b.cylinder_z(cu + 0.24, cv_s + 0.16, z0 + 0.48, z0 + 0.58, 0.042, "gold_brass", segs=12)
    # Dark fluted-charcoal low media credenza along solid side wall + potted indoor olive/ficus tree!
    if credenza_side == "-U":
        b.box(u0 + 0.08, u0 + 0.56, cv_s - 0.95, cv_s + 0.95, z0 + 0.14, z0 + 0.62, "walnut_dark")
        for lu in (u0 + 0.14, u0 + 0.50):
            for lv in (cv_s - 0.88, cv_s + 0.88):
                b.cylinder_z(lu, lv, z0 + 0.02, z0 + 0.12, 0.016, "metal_black", segs=6)
        for dv in (cv_s - 0.58, cv_s, cv_s + 0.58):
            b.box(u0 + 0.578, u0 + 0.602, dv - 0.26, dv + 0.26, z0 + 0.18, z0 + 0.58, "door_charcoal")
            b.box(u0 + 0.618, u0 + 0.632, dv - 0.05, dv + 0.05, z0 + 0.36, z0 + 0.40, "gold_brass")
        b.cylinder_z(u0 + 0.32, cv_s + 0.65, z0 + 0.64, z0 + 0.88, 0.05, "gold_brass", segs=12)
        b.cylinder_z(u0 + 0.32, cv_s + 0.65, z0 + 0.90, z0 + 1.12, 0.15, "emit_warm", segs=16)
        b.sign_on_wall("+U", u0 + 0.02, cv_s, z0 + 1.56, 1.48, 0.98, art_mat, frame_mat="oak_natural")
        add_indoor_plant(b, u0 + 0.58, v_win - sgn * 0.72, z0, height=1.42, seed=int(abs(u0 * 13)) + 5)
    else:
        b.box(u1 - 0.56, u1 - 0.08, cv_s - 0.95, cv_s + 0.95, z0 + 0.14, z0 + 0.62, "walnut_dark")
        for lu in (u1 - 0.50, u1 - 0.14):
            for lv in (cv_s - 0.88, cv_s + 0.88):
                b.cylinder_z(lu, lv, z0 + 0.02, z0 + 0.12, 0.016, "metal_black", segs=6)
        b.sign_on_wall("-U", u1 - 0.02, cv_s, z0 + 1.56, 1.48, 0.98, art_mat, frame_mat="oak_natural")
        add_indoor_plant(b, u1 - 0.58, v_win - sgn * 0.72, z0, height=1.42, seed=int(abs(u1 * 13)) + 5)


def add_provenance_bedroom(b, u0, u1, v0, v1, z0, art_mat="P05_Sign_ArtGeo", duvet_mat="duvet_sage"):
    """Modern Provenance primary bedroom w/ bed, 2-drawer oak nightstand, 4-drawer dresser, desk & potted plant!"""
    cv = 0.5 * (v0 + v1)
    b.box(u0 + 0.06, u0 + 0.12, cv - 0.86, cv + 0.86, z0 + 0.02, z0 + 1.16, "walnut_dark")
    b.box(u0 + 0.14, u0 + 2.12, cv - 0.84, cv + 0.84, z0 + 0.02, z0 + 0.34, "walnut_dark")
    b.bevel_box(u0 + 0.18, u0 + 2.08, cv - 0.80, cv + 0.80, z0 + 0.36, z0 + 0.55, "pillow_cream", bev=0.04)
    b.bevel_box(u0 + 0.64, u0 + 2.12, cv - 0.83, cv + 0.83, z0 + 0.57, z0 + 0.66, duvet_mat, bev=0.036)
    for dy in (-0.42, 0.42):
        b.bevel_box(u0 + 0.24, u0 + 0.58, cv + dy - 0.34, cv + dy + 0.34, z0 + 0.57, z0 + 0.72, "pillow_cream", bev=0.045)
    # Articulated 2-drawer natural oak nightstand + glowing brass bedside lamp!
    nv = cv - 1.24
    b.box(u0 + 0.10, u0 + 0.56, nv - 0.26, nv + 0.26, z0 + 0.02, z0 + 0.08, "door_charcoal")
    b.box(u0 + 0.08, u0 + 0.58, nv - 0.28, nv + 0.28, z0 + 0.10, z0 + 0.54, "oak_natural")
    b.box(u0 + 0.06, u0 + 0.60, nv - 0.30, nv + 0.30, z0 + 0.56, z0 + 0.59, "oak_natural")
    for dz0, dz1 in [(0.14, 0.30), (0.34, 0.50)]:
        b.box(u0 + 0.598, u0 + 0.622, nv - 0.22, nv + 0.22, z0 + dz0, z0 + dz1, "oak_natural")
        b.box(u0 + 0.638, u0 + 0.652, nv - 0.06, nv + 0.06, z0 + 0.5 * (dz0 + dz1) - 0.01, z0 + 0.5 * (dz0 + dz1) + 0.01, "metal_black")
    b.cylinder_z(u0 + 0.33, nv, z0 + 0.61, z0 + 0.79, 0.045, "gold_brass", segs=12)
    b.cylinder_z(u0 + 0.33, nv, z0 + 0.81, z0 + 1.04, 0.15, "emit_warm", segs=16)
    # Matching 3-drawer natural oak low dresser along solid West wall North of bed + potted ficus tree!
    dv = cv + 1.72
    if dv + 0.60 < v1 - 0.45:
        b.box(u0 + 0.10, u0 + 0.58, dv - 0.55, dv + 0.55, z0 + 0.02, z0 + 0.09, "door_charcoal")
        b.box(u0 + 0.08, u0 + 0.60, dv - 0.58, dv + 0.58, z0 + 0.11, z0 + 0.82, "oak_natural")
        b.box(u0 + 0.06, u0 + 0.62, dv - 0.60, dv + 0.60, z0 + 0.84, z0 + 0.88, "quartz_white")
        for dz0, dz1 in [(0.15, 0.34), (0.38, 0.57), (0.61, 0.79)]:
            b.box(u0 + 0.618, u0 + 0.640, dv - 0.52, dv + 0.52, z0 + dz0, z0 + dz1, "oak_natural")
            b.box(u0 + 0.656, u0 + 0.672, dv - 0.10, dv + 0.10, z0 + 0.5 * (dz0 + dz1) - 0.01, z0 + 0.5 * (dz0 + dz1) + 0.01, "metal_black")
    add_indoor_plant(b, u0 + 0.56, v1 - 0.62, z0, height=1.32, seed=int(abs(u0 * 19)) + 11)
    # Woven cream bedroom rug + articulated oak study desk w/ lit laptop + framed art on West wall!
    b.box(u0 + 2.35, u1 - 0.85, cv - 1.25, cv + 1.25, z0 + 0.014, z0 + 0.028, "rug_cream")
    du = u1 - 0.70
    b.box(du - 0.35, du + 0.35, cv - 0.75, cv + 0.75, z0 + 0.72, z0 + 0.77, "oak_natural")
    for lu in (du - 0.28, du + 0.28):
        for lv in (cv - 0.68, cv + 0.68):
            b.cylinder_z(lu, lv, z0 + 0.02, z0 + 0.70, 0.018, "metal_black", segs=6)
    b.box(du - 0.14, du + 0.14, cv - 0.18, cv + 0.18, z0 + 0.79, z0 + 0.81, "metal_black")
    b.box(du + 0.12, du + 0.14, cv - 0.18, cv + 0.18, z0 + 0.83, z0 + 1.04, "metal_black")
    b.quad_uv((du + 0.10, cv + 0.16, z0 + 0.85), (du + 0.10, cv - 0.16, z0 + 0.85),
              (du + 0.10, cv - 0.16, z0 + 1.02), (du + 0.10, cv + 0.16, z0 + 1.02), "P05_Sign_Monitor")
    add_chair(b, du - 0.72, cv, z0, yaw=-math.pi * 0.5, mat_seat="sofa_charcoal", style="office")
    b.sign_on_wall("+U", u0 + 0.02, cv, z0 + 1.76, 1.45, 0.96, art_mat, frame_mat="metal_black")


def add_provenance_bath(b, u0, u1, v0, v1, z0, win_u_range=None):
    """Exact prov_web_16..18 Provenance Suite Bathroom: natural oak vanity on 100% solid drywall,
    true hollow porcelain sink, black-framed mirror + LED bar, sculpted white porcelain toilet,
    full-height subway-tiled walk-in shower w/ frosted privacy window, bathmat & iconic striped curtain!"""
    # Natural white-oak vanity strictly on solid drywall (v0 + 1.48 .. v0 + 3.22 -> clear of v=1.55..2.45 doorway!)
    b.box(u0 + 0.14, u0 + 0.64, v0 + 1.52, v0 + 3.18, z0 + 0.02, z0 + 0.10, "door_charcoal")
    b.box(u0 + 0.12, u0 + 0.68, v0 + 1.48, v0 + 3.22, z0 + 0.12, z0 + 0.80, "oak_natural")
    b.box(u0 + 0.10, u0 + 0.72, v0 + 1.44, v0 + 3.26, z0 + 0.82, z0 + 0.88, "quartz_white")
    for k in range(3):
        dv0 = v0 + 1.54 + k * 0.56
        b.box(u0 + 0.698, u0 + 0.724, dv0, dv0 + 0.50, z0 + 0.18, z0 + 0.74, "oak_natural")
        b.box(u0 + 0.740, u0 + 0.756, dv0 + 0.38, dv0 + 0.42, z0 + 0.56, z0 + 0.70, "metal_black")
    # True hollow recessed white porcelain sink + matte-black gooseneck faucet + soap dispenser + mirror + LED bar!
    sv = v0 + 2.35
    add_hollow_sink(b, u0 + 0.42, sv, z0 + 0.88, su=0.20, sv=0.28, mat_rim="porcelain", mat_in="porcelain")
    b.pipe((u0 + 0.18, sv, z0 + 0.90), (u0 + 0.18, sv, z0 + 1.14), 0.014, "metal_black", segs=8)
    b.pipe((u0 + 0.18, sv, z0 + 1.14), (u0 + 0.36, sv, z0 + 1.07), 0.012, "metal_black", segs=8)
    b.cylinder_z(u0 + 0.24, sv + 0.42, z0 + 0.90, z0 + 1.04, 0.032, "metal_black", segs=10)
    b.box(u0 + 0.10, u0 + 0.15, v0 + 1.66, v0 + 3.04, z0 + 1.14, z0 + 2.18, "metal_black")
    b.quad_uv((u0 + 0.172, v0 + 1.72, z0 + 1.20), (u0 + 0.172, v0 + 2.98, z0 + 1.20),
              (u0 + 0.172, v0 + 2.98, z0 + 2.12), (u0 + 0.172, v0 + 1.72, z0 + 2.12), "mirror_glass")
    b.box(u0 + 0.12, u0 + 0.24, v0 + 1.82, v0 + 2.88, z0 + 2.24, z0 + 2.31, "emit_cool")
    # Sculpted gleaming white porcelain close-coupled toilet + TP holder!
    tv = v0 + 4.02
    add_sculpted_toilet(b, u0 + 0.56, tv, z0, back_dir="-U")
    b.pipe((u0 + 0.14, tv - 0.48, z0 + 0.66), (u0 + 0.24, tv - 0.48, z0 + 0.66), 0.010, "metal_black", segs=6)
    b.cylinder_z(u0 + 0.22, tv - 0.48, z0 + 0.61, z0 + 0.71, 0.048, "porcelain", segs=12)
    # Matte-black towel bar & folded charcoal bath towel on East wall + plush woven cream bathmat!
    b.pipe((u1 - 0.14, v0 + 3.20, z0 + 1.22), (u1 - 0.14, v0 + 4.00, z0 + 1.22), 0.012, "metal_black", segs=8)
    b.bevel_box(u1 - 0.21, u1 - 0.16, v0 + 3.32, v0 + 3.88, z0 + 0.84, z0 + 1.20, "sofa_charcoal", bev=0.012)
    b.box(u0 + 0.90, u1 - 0.55, v1 - 2.15, v1 - 1.50, z0 + 0.014, z0 + 0.030, "rug_cream")
    # Walk-in white shower enclosure at North end (v1 - 1.35 .. v1 - 0.14) w/ full-height Z=2.20 m subway tile surround!
    b.box(u0 + 0.14, u1 - 0.14, v1 - 1.35, v1 - 0.14, z0 + 0.02, z0 + 0.14, "porcelain")
    b.box(u0 + 0.14, u0 + 0.24, v1 - 1.35, v1 - 0.14, z0 + 0.16, z0 + 2.20, "subway_tile")
    b.box(u1 - 0.24, u1 - 0.14, v1 - 1.35, v1 - 0.14, z0 + 0.16, z0 + 2.20, "subway_tile")
    # Back shower wall subway tile cleanly up to Z=2.20 m around frosted window (0 blocked glass, >=20 mm SAT clear!)
    b.box(u0 + 0.26, u1 - 0.26, v1 - 0.24, v1 - 0.14, z0 + 0.16, z0 + 0.56, "subway_tile")
    if win_u_range is not None:
        wu0, wu1 = win_u_range
        if wu0 - 0.08 > u0 + 0.30:
            b.box(u0 + 0.26, wu0 - 0.08, v1 - 0.24, v1 - 0.14, z0 + 0.58, z0 + 2.20, "subway_tile")
        if u1 - 0.26 > wu1 + 0.12:
            b.box(wu1 + 0.08, u1 - 0.26, v1 - 0.24, v1 - 0.14, z0 + 0.58, z0 + 2.20, "subway_tile")
    b.pipe((u1 - 0.26, v1 - 0.74, z0 + 2.02), (u1 - 0.46, v1 - 0.74, z0 + 1.94), 0.014, "metal_black", segs=8)
    b.cylinder_z(u1 - 0.48, v1 - 0.74, z0 + 1.88, z0 + 1.93, 0.065, "metal_black", segs=12)
    b.cylinder_z(u1 - 0.28, v1 - 0.74, z0 + 1.18, z0 + 1.28, 0.055, "metal_black", segs=12)
    b.pipe((u0 + 0.18, v1 - 1.34, z0 + 2.14), (u1 - 0.18, v1 - 1.34, z0 + 2.14), 0.015, "metal_black", segs=8)
    for k in range(5):
        cu0 = u0 + 0.26 + k * 0.22
        dv = 0.045 if (k % 2 == 0) else -0.045
        b.quad_uv((cu0, v1 - 1.34 + dv, z0 + 0.18), (cu0 + 0.22, v1 - 1.34 - dv, z0 + 0.18),
                  (cu0 + 0.22, v1 - 1.34 - dv, z0 + 2.10), (cu0, v1 - 1.34 + dv, z0 + 2.10), "shower_curtain")
    b.cylinder_z(u0 + 0.40, v0 + 1.15, z0 + 0.02, z0 + 0.36, 0.13, "stainless", segs=16)


def build_level1_interiors(col, root, b_int, b_ceil, b_furn):
    """Build ALL Level 1 Provenance Building F interiors strictly >=0.24 m inside FID 506 walls!"""
    z0 = Z_L1_TOP

    # 1. FLOOR SLABS & UNIFIED CEILINGS (strictly inset inside 32-vertex FID 506 inner shell -> 0/0 SAT!)
    b_int.box(-24.45, -21.60, -3.72, 8.20, 0.09, z0, "concrete")       # West Stairwell Tower
    b_int.box(-21.48, -15.22, -9.12, -1.12, 0.09, z0, "tile_floor")    # West Entry Lobby & Package Lounge
    b_int.box(-21.48, -15.22, -1.08, 1.28, 0.09, z0, "wood_smoked")    # West Corridor Entry
    b_int.box(-21.48, -15.22, 1.32, 9.12, 0.09, z0, "tile_floor")      # 1F Frosted-Window ADA Community Restroom!
    b_int.box(-15.18, 24.48, -1.08, 1.28, 0.09, z0, "wood_smoked")     # Central Double-Loaded Corridor
    b_int.box(-15.18, 20.18, -9.12, -1.12, 0.09, z0, "wood_smoked")    # South 4-Gable Suites (101–104 Living/Kitchen)
    b_int.box(-15.18, -10.12, 1.32, 9.12, 0.09, z0, "wood_smoked")     # Unit 101 Primary Bedroom
    b_int.box(-10.08, -6.38, 1.32, 9.12, 0.09, z0, "tile_floor")       # Unit 101 Signature Bathroom!
    b_int.box(-6.32, 20.18, 1.32, 9.12, 0.09, z0, "wood_smoked")       # North Suites (102–104 Bedrooms)
    b_int.box(20.22, 24.48, -9.12, -1.12, 0.09, z0, "wood_smoked")     # East Co-Working & Study Lounge!
    b_int.box(20.22, 24.48, 1.32, 9.12, 0.09, z0, "wood_smoked")       # East Resident Fitness & Bike Alcove!

    b_ceil.box(-24.45, -21.60, -3.72, 8.20, Z_L1_CEIL, Z_L1_CEIL + 0.10, "wall_white")
    b_ceil.box(-21.48, 24.48, -9.12, 9.12, Z_L1_CEIL, Z_L1_CEIL + 0.10, "wall_white")

    # 2. CORRIDOR & PIER-ALIGNED SUITE PARTITIONS (strictly >=30 mm T-junction clearance -> 0/0 SAT!)
    build_partition(b_int, "V", -1.12, -21.40, 24.40, z0 + 0.02, Z_L1_CEIL + 0.04,
                    doors=[(-18.8, -17.2), (-11.6, -10.2), (-2.6, -1.2), (6.2, 7.6), (15.0, 16.4), (21.6, 23.0)], close_doors=False)
    build_partition(b_int, "V", 1.30, -21.40, 24.40, z0 + 0.02, Z_L1_CEIL + 0.04,
                    doors=[(-18.8, -17.4), (-11.6, -10.2), (-2.6, -1.2), (6.2, 7.6), (15.0, 16.4), (21.6, 23.0)], close_doors=False)
    for pu in (-21.36, -15.20, -6.35, 2.50, 11.35, 20.20):
        build_partition(b_int, "U", pu, -9.08, -1.22, z0 + 0.02, Z_L1_CEIL + 0.04,
                        doors=([(-3.5, -2.1)] if pu == -21.36 else []))
        build_partition(b_int, "U", pu, 1.40, 9.04, z0 + 0.02, Z_L1_CEIL + 0.04)
    # Unit 101 North Bedroom/Bath internal divider at u=-10.10 (doorway strictly clear of bathroom vanity!)
    build_partition(b_int, "U", -10.10, 1.40, 9.04, z0 + 0.02, Z_L1_CEIL + 0.04, doors=[(1.55, 2.45)])

    # 3. SHOWCASE UNIT 101 SOUTH (u=-15.20..-6.35): LIVING ROOM + TWO-TONE WATERFALL ISLAND KITCHEN!
    add_provenance_living(b_furn, -15.10, -10.80, -9.12, z0, facing_south=True, credenza_side="-U", art_mat="P05_Sign_ArtAbstract")
    add_provenance_kitchen(b_furn, b_ceil, -10.15, -6.50, -1.22, z0, Z_L1_CEIL, facing_south=True)
    b_furn.sign_on_wall("-U", -6.44, -4.40, z0 + 1.66, 1.32, 0.88, "P05_Sign_ArtBotanical", frame_mat="oak_natural")
    add_baseboard(b_furn, "U", -15.13, -8.90, -1.25, z0, "door_charcoal", side=1)
    add_baseboard(b_furn, "U", -6.42, -8.90, -1.25, z0, "door_charcoal", side=-1)
    add_baseboard(b_furn, "V", -1.19, -15.05, -11.70, z0, "door_charcoal", side=-1)
    add_flush_led(b_ceil, col, root, "L_U101_Liv", -12.9, -5.2, Z_L1_CEIL, 0.22, 240.0)
    add_flush_led(b_ceil, col, root, "L_U101_Kit", -8.3, -4.6, Z_L1_CEIL, 0.22, 240.0)

    # 4. SHOWCASE UNIT 101 NORTH (u=-15.20..-6.35): PRIMARY BEDROOM + STRIPED-CURTAIN BATHROOM!
    add_provenance_bedroom(b_furn, -15.10, -10.20, 1.40, 9.05, z0, art_mat="P05_Sign_ArtGeo", duvet_mat="duvet_sage")
    add_provenance_bath(b_furn, -10.02, -6.45, 1.40, 9.05, z0, win_u_range=(-9.925, -8.125))
    add_baseboard(b_furn, "U", -15.13, 1.44, 8.85, z0, "door_charcoal", side=1)
    add_baseboard(b_furn, "U", -10.17, 2.50, 8.85, z0, "door_charcoal", side=-1)
    add_baseboard(b_furn, "V", 9.05, -15.05, -10.24, z0, "door_charcoal", side=-1)
    add_flush_led(b_ceil, col, root, "L_U101_Bed", -12.6, 5.2, Z_L1_CEIL, 0.22, 220.0)
    add_flush_led(b_ceil, col, root, "L_U101_Bath", -8.2, 5.0, Z_L1_CEIL, 0.20, 220.0)

    # 5. WEST ENTRY LOBBY, MAIL/PACKAGE LOUNGE & STAIRWELL (u=-21.8..-15.2, v=-9.1..-1.15)
    b_furn.sign_on_wall("-U", -15.28, -3.55, z0 + 1.72, 2.30, 1.02, "P05_Sign_Lobby", frame_mat="gold_brass")
    # Matte-black & Gold-Trimmed Smart Parcel Locker Bank prominently on visible East Lobby Wall (v=-8.6..-5.6)!
    b_furn.box(-15.86, -15.32, -8.55, -5.65, z0 + 0.02, z0 + 2.08, "door_charcoal")
    for kz in (0.48, 0.96, 1.44, 1.88):
        b_furn.box(-15.90, -15.88, -8.48, -5.72, z0 + kz, z0 + kz + 0.024, "gold_brass")
    for kv in (-7.82, -7.10, -6.38):
        b_furn.box(-15.90, -15.88, kv - 0.012, kv + 0.012, z0 + 0.08, z0 + 2.04, "gold_brass")
    # Smart Parcel Kiosk Touchscreen embedded cleanly in center locker column!
    b_furn.quad_uv((-15.912, -6.48, z0 + 1.10), (-15.912, -7.02, z0 + 1.10),
                   (-15.912, -7.02, z0 + 1.40), (-15.912, -6.48, z0 + 1.40), "P05_Sign_Monitor")
    # Cushioned Oak Welcome Bench + Woven Cream Rug + Potted Olive Tree in West Lobby!
    b_furn.box(-19.2, -16.9, -6.6, -4.4, z0 + 0.014, z0 + 0.028, "rug_cream")
    b_furn.box(-18.6, -16.8, -5.8, -5.2, z0 + 0.42, z0 + 0.47, "oak_natural")
    b_furn.bevel_box(-18.55, -16.85, -5.76, -5.24, z0 + 0.488, z0 + 0.56, "sofa_charcoal", bev=0.026)
    for lu in (-18.4, -17.0):
        for lv in (-5.7, -5.3):
            b_furn.cylinder_z(lu, lv, z0 + 0.042, z0 + 0.40, 0.022, "metal_black", segs=8)
    add_indoor_plant(b_furn, -16.0, -1.9, z0, height=1.50, seed=61)
    b_furn.sign_on_wall("-V", -19.8, -1.20, z0 + 2.38, 0.50, 0.22, "P05_Sign_Exit", frame_mat="metal_black")
    add_baseboard(b_furn, "U", -15.27, -5.60, -1.25, z0, "door_charcoal", side=-1)
    add_baseboard(b_furn, "V", -9.06, -17.00, -15.32, z0, "door_charcoal", side=1)
    add_flush_led(b_ceil, col, root, "L_Lobby_W", -18.5, -5.2, Z_L1_CEIL, 0.24, 240.0)
    # 3D Concrete Switchback Stair Treads inside West Stairwell (u=-24.3..-22.1)
    for ks in range(9):
        b_furn.box(-24.2, -22.2, -3.0 + ks * 0.34, -2.70 + ks * 0.34, z0 + 0.02 + ks * 0.17, z0 + 0.17 + ks * 0.17, "concrete")

    # 6. 1F FROSTED-WINDOW ADA COMMUNITY RESTROOM (u=-21.8..-15.2, v=1.35..9.05!)
    b_furn.box(-21.25, -15.32, 8.88, 9.00, z0 + 0.02, z0 + 1.00, "subway_tile")
    b_furn.box(-21.26, -21.16, 1.46, 8.84, z0 + 0.02, z0 + 1.45, "subway_tile")
    b_furn.box(-15.42, -15.30, 1.46, 8.84, z0 + 0.02, z0 + 1.45, "subway_tile")
    # 2-Sink Oak & Quartz Vanity on West Wall (u=-21.12..-20.45, v=2.6..6.2) w/ True Hollow Porcelain Basins!
    b_furn.box(-21.10, -20.52, 2.65, 6.15, z0 + 0.02, z0 + 0.12, "door_charcoal")
    b_furn.box(-21.12, -20.48, 2.60, 6.20, z0 + 0.14, z0 + 0.80, "oak_natural")
    b_furn.box(-21.14, -20.44, 2.55, 6.25, z0 + 0.82, z0 + 0.88, "quartz_white")
    for k in range(4):
        dv0 = 2.68 + k * 0.86
        b_furn.box(-20.46, -20.43, dv0, dv0 + 0.78, z0 + 0.18, z0 + 0.74, "oak_natural")
        b_furn.box(-20.41, -20.39, dv0 + 0.64, dv0 + 0.68, z0 + 0.56, z0 + 0.70, "metal_black")
    b_furn.box(-21.12, -21.06, 2.75, 6.05, z0 + 1.12, z0 + 2.20, "metal_black")
    b_furn.quad_uv((-21.038, 2.82, z0 + 1.18), (-21.038, 5.98, z0 + 1.18),
                   (-21.038, 5.98, z0 + 2.14), (-21.038, 2.82, z0 + 2.14), "mirror_glass")
    b_furn.box(-21.10, -20.98, 2.95, 5.85, z0 + 2.26, z0 + 2.34, "emit_cool")
    for sv in (3.55, 5.25):
        add_hollow_sink(b_furn, -20.76, sv, z0 + 0.88, su=0.20, sv=0.28, mat_rim="porcelain", mat_in="porcelain")
        b_furn.pipe((-21.02, sv, z0 + 0.90), (-21.02, sv, z0 + 1.14), 0.014, "metal_black", segs=8)
        b_furn.pipe((-21.02, sv, z0 + 1.14), (-20.82, sv, z0 + 1.07), 0.012, "metal_black", segs=8)
    # Brushed-Stainless Paper Towel Dispenser (w/ dark slot) + Clearly Visible Grounded Open-Top Waste Bin on NW North Wall!
    # Positioned left of the North frosted window (-19.40..-17.20) so BOTH fixtures are 100% unobstructed & uncropped in int_06!
    b_furn.box(-20.42, -19.90, 8.60, 8.84, z0 + 1.28, z0 + 1.74, "stainless")
    b_furn.box(-20.36, -19.96, 8.64, 8.82, z0 + 1.24, z0 + 1.262, "basin_dark")
    b_furn.box(-20.46, -19.86, 8.32, 8.82, z0 + 0.02, z0 + 0.78, "stainless")
    b_furn.box(-20.41, -19.91, 8.37, 8.77, z0 + 0.798, z0 + 0.818, "basin_dark")
    # Properly Enclosed ADA Stall 1 (v=2.95..5.40, wide-open ADA entrance!) + Closed Stall 2 (v=5.40..7.60) on East Wall!
    b_furn.box(-17.40, -17.30, 2.88, 7.65, z0 + 2.08, z0 + 2.15, "chrome")
    for sv in (4.20, 6.50):
        add_sculpted_toilet(b_furn, -16.10, sv, z0, back_dir="+U")
        # Rear horizontal chrome ADA grab bar cleanly 10.5 cm ABOVE tank lid (z0 + 1.00 -> ZERO pipe collision!)
        b_furn.pipe((-15.58, sv - 0.48, z0 + 1.00), (-15.58, sv + 0.48, z0 + 1.00), 0.018, "chrome", segs=8)
    # South ADA Stall enclosure partition & grounded pilaster (enclosing ADA Toilet #1 cleanly!)
    b_furn.box(-17.28, -15.48, 2.92, 2.98, z0 + 0.24, z0 + 2.04, "door_charcoal")
    b_furn.box(-17.44, -17.30, 2.88, 3.04, z0 + 0.02, z0 + 2.06, "door_charcoal")
    # Divider partition between Stall 1 & Stall 2 + pilaster + Stall 2 closed door + North stall partition
    b_furn.box(-17.28, -15.48, 5.37, 5.43, z0 + 0.24, z0 + 2.04, "door_charcoal")
    b_furn.box(-17.44, -17.30, 5.34, 5.46, z0 + 0.02, z0 + 2.06, "door_charcoal")
    b_furn.box(-17.41, -17.33, 5.52, 7.50, z0 + 0.24, z0 + 2.02, "door_charcoal")
    b_furn.box(-17.28, -15.48, 7.57, 7.63, z0 + 0.24, z0 + 2.04, "door_charcoal")
    # Side ADA chrome grab bar & brushed-stainless TP dispenser inside ADA Stall 1 (v=5.30)
    b_furn.pipe((-17.10, 5.30, z0 + 0.94), (-15.85, 5.30, z0 + 0.94), 0.018, "chrome", segs=8)
    b_furn.cylinder_z(-16.48, 5.26, z0 + 0.62, z0 + 0.78, 0.085, "stainless", segs=12)
    add_flush_led(b_ceil, col, root, "L_ADA_1F", -18.6, 5.2, Z_L1_CEIL, 0.22, 230.0)

    # 7. EAST CO-WORKING & STUDY LOUNGE (u=20.25..24.45, v=-9.1..-1.15) + NE RESIDENT LOUNGE (v=1.35..9.05)
    b_furn.box(21.4, 23.2, -7.2, -3.2, z0 + 0.72, z0 + 0.77, "oak_natural")
    for lu in (21.55, 23.05):
        for lv in (-7.0, -5.2, -3.4):
            b_furn.cylinder_z(lu, lv, z0 + 0.02, z0 + 0.70, 0.022, "metal_black", segs=8)
    for lv in (-6.2, -4.4):
        add_chair(b_furn, 20.88, lv, z0, yaw=-math.pi * 0.5, mat_seat="sofa_charcoal", style="office")
        add_chair(b_furn, 23.72, lv, z0, yaw=math.pi * 0.5, mat_seat="sofa_charcoal", style="office")
        b_furn.box(21.95, 22.25, lv - 0.16, lv + 0.16, z0 + 0.79, z0 + 0.81, "metal_black")
        b_furn.box(22.23, 22.25, lv - 0.16, lv + 0.16, z0 + 0.83, z0 + 1.03, "metal_black")
        b_furn.quad_uv((22.21, lv + 0.14, z0 + 0.85), (22.21, lv - 0.14, z0 + 0.85),
                       (22.21, lv - 0.14, z0 + 1.01), (22.21, lv + 0.14, z0 + 1.01), "P05_Sign_Monitor")
        # Ceramic coffee mug & notebook beside each laptop!
        b_furn.cylinder_z(21.72, lv + 0.24, z0 + 0.79, z0 + 0.89, 0.042, "porcelain", segs=12)
        b_furn.box(22.55, 22.85, lv - 0.12, lv + 0.12, z0 + 0.79, z0 + 0.815, "pillow_orange")
    add_indoor_plant(b_furn, 20.82, -8.35, z0, height=1.45, seed=77)
    b_furn.sign_on_wall("+U", 20.28, -5.2, z0 + 1.72, 1.85, 1.20, "P05_Sign_ArtPurdue", frame_mat="gold_brass")
    add_baseboard(b_furn, "U", 20.27, -8.90, -1.25, z0, "door_charcoal", side=1)
    add_baseboard(b_furn, "V", -1.19, 20.32, 21.52, z0, "door_charcoal", side=-1)
    add_baseboard(b_furn, "V", -1.19, 23.08, 24.35, z0, "door_charcoal", side=-1)
    add_flush_led(b_ceil, col, root, "L_Study_E", 22.3, -5.2, Z_L1_CEIL, 0.22, 230.0)
    # East North Resident Study/Lounge Sofa + Bookcase on South Corridor Wall (100% clear of East L1 North window!)
    add_sofa(b_furn, 22.3, 6.2, z0, length=2.05, yaw=math.pi, mat="sofa_charcoal", pillow_a="pillow_orange", pillow_b="pillow_cream")
    b_furn.box(20.42, 21.42, 1.48, 1.96, z0 + 0.02, z0 + 2.05, "walnut_dark")
    add_flush_led(b_ceil, col, root, "L_Lounge_NE", 22.3, 5.2, Z_L1_CEIL, 0.22, 200.0)

    # 8. POPULATE REMAINING L1 APARTMENTS (Bays 2, 3, 4 South & North -> 100% populated plan_01!)
    for idx, (gu0, gu1) in enumerate(GABLE_BAYS[1:], 2):
        add_provenance_living(b_furn, gu0 + 0.12, gu0 + 4.40, -9.12, z0, facing_south=True, credenza_side="-U",
                              art_mat=("P05_Sign_ArtBotanical" if idx % 2 == 0 else "P05_Sign_ArtSkyline"))
        add_provenance_kitchen(b_furn, b_ceil, gu0 + 4.95, gu1 - 0.15, -1.22, z0, Z_L1_CEIL, facing_south=True)
        add_provenance_bedroom(b_furn, gu0 + 0.12, gu1 - 0.15, 1.40, 9.05, z0,
                               art_mat="P05_Sign_ArtPurdue", duvet_mat=("duvet_navy" if idx % 2 == 0 else "duvet_sage"))
    for lu in (-12.0, -2.0, 8.0, 18.0):
        add_flush_led(b_ceil, col, root, f"L_Corr1_{int(lu)}", lu, 0.10, Z_L1_CEIL, 0.20, 175.0)
