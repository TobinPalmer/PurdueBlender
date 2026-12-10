"""SE 3-Story Residential Dormitory Bar Interiors (L1, L2, L3) for Rank 221: Zeta Beta Tau."""
from zbt_core import (
    GAP, U_SE_MIN, U_SE_MAX, V_SE_MIN, V_SE_MAX,
    Z_D1_FLR, Z_D1_CEIL, Z_D2_FLR, Z_D2_CEIL, Z_D3_FLR, Z_D3_CEIL,
    MeshBuilder, add_wall_u, add_wall_v, add_swivel_chair, add_invisible_area_light,
)
from zbt_exterior import WT, SE_BAYS


def _add_drum(mb, cu, cv, z_ceil, mats, r=0.20):
    mb.add_cyl_z(cu, cv, z_ceil - 0.026, z_ceil - GAP, r + 0.02, mats["brass"], segs=14)
    mb.add_cyl_z(cu, cv, z_ceil - 0.068, z_ceil - 0.030, r, mats["led_warm"], segs=14)


def _add_armoire(mb, u0, u1, v0, v1, z0, face_dir, mats):
    """Articulated twin-door walnut wardrobe (toe-kick, twin raised panel doors, center reveal, brass pulls, crown)."""
    mb.add_box(u0 + 0.03, u1 - 0.03, v0 + 0.03, v1 - 0.03, z0 + GAP, z0 + 0.09, mats["walnut"])
    mb.add_box(u0, u1, v0, v1, z0 + 0.094, z0 + 1.94, mats["walnut"])
    mb.add_box(u0 - 0.02, u1 + 0.02, v0 - 0.02, v1 + 0.02, z0 + 1.944, z0 + 2.02, mats["walnut"])
    if face_dir in ("+u", "-u"):
        fx = u1 + GAP if face_dir == "+u" else u0 - 0.024
        fx2 = fx + 0.020
        vm = 0.5 * (v0 + v1)
        for dv0, dv1 in ((v0 + 0.03, vm - 0.015), (vm + 0.015, v1 - 0.03)):
            mb.add_box(fx, fx2, dv0, dv1, z0 + 0.13, z0 + 1.90, mats["oak"])
        hx = fx2 + GAP if face_dir == "+u" else fx - 0.022
        for hv in (vm - 0.06, vm + 0.06):
            mb.add_box(hx, hx + 0.018, hv - 0.012, hv + 0.012, z0 + 0.94, z0 + 1.18, mats["brass"])
    else:
        fy = v1 + GAP if face_dir == "+v" else v0 - 0.024
        fy2 = fy + 0.020
        um = 0.5 * (u0 + u1)
        for du0, du1 in ((u0 + 0.03, um - 0.015), (um + 0.015, u1 - 0.03)):
            mb.add_box(du0, du1, fy, fy2, z0 + 0.13, z0 + 1.90, mats["oak"])
        hy = fy2 + GAP if face_dir == "+v" else fy - 0.022
        for hu in (um - 0.06, um + 0.06):
            mb.add_box(hu - 0.012, hu + 0.012, hy, hy + 0.018, z0 + 0.94, z0 + 1.18, mats["brass"])


def _add_nightstand(mb, u0, u1, v0, v1, z0, face_dir, mats):
    """Articulated 2-drawer walnut nightstand w/ brass pulls + warm ceramic bedside lamp."""
    mb.add_box(u0, u1, v0, v1, z0 + GAP, z0 + 0.58, mats["walnut"])
    for zd0, zd1 in ((z0 + 0.09, z0 + 0.29), (z0 + 0.33, z0 + 0.53)):
        if face_dir == "+u":
            mb.add_box(u1 + GAP, u1 + 0.020, v0 + 0.04, v1 - 0.04, zd0, zd1, mats["oak"])
            mb.add_box(u1 + 0.024, u1 + 0.042, 0.5*(v0+v1) - 0.07, 0.5*(v0+v1) + 0.07, 0.5*(zd0+zd1)-0.012, 0.5*(zd0+zd1)+0.012, mats["brass"])
        elif face_dir == "-u":
            mb.add_box(u0 - 0.020, u0 - GAP, v0 + 0.04, v1 - 0.04, zd0, zd1, mats["oak"])
            mb.add_box(u0 - 0.042, u0 - 0.024, 0.5*(v0+v1) - 0.07, 0.5*(v0+v1) + 0.07, 0.5*(zd0+zd1)-0.012, 0.5*(zd0+zd1)+0.012, mats["brass"])
        elif face_dir == "+v":
            mb.add_box(u0 + 0.04, u1 - 0.04, v1 + GAP, v1 + 0.020, zd0, zd1, mats["oak"])
            mb.add_box(0.5*(u0+u1) - 0.07, 0.5*(u0+u1) + 0.07, v1 + 0.024, v1 + 0.042, 0.5*(zd0+zd1)-0.012, 0.5*(zd0+zd1)+0.012, mats["brass"])
        else:
            mb.add_box(u0 + 0.04, u1 - 0.04, v0 - 0.020, v0 - GAP, zd0, zd1, mats["oak"])
            mb.add_box(0.5*(u0+u1) - 0.07, 0.5*(u0+u1) + 0.07, v0 - 0.042, v0 - 0.024, 0.5*(zd0+zd1)-0.012, 0.5*(zd0+zd1)+0.012, mats["brass"])
    cu, cv = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    mb.add_cyl_z(cu, cv, z0 + 0.584, z0 + 0.80, 0.075, mats["brass"], segs=10, r_top=0.045)
    mb.add_cyl_z(cu, cv, z0 + 0.804, z0 + 1.00, 0.145, mats["fabric_cream"], segs=12, r_top=0.105)


def _add_suite(mb, u0, u1, v0, v1, z_flr, z_ceil, is_se_row, art_key, mats):
    """Complete 10/10 furnished ZBT Brother Suite (bed, armoire, nightstand, Brightspace desk, swivel chair, rug, art, drum!)."""
    zf = z_flr + 0.016
    # Area rug + continuous white baseboards on all 4 real walls + overhead flush brass/LED ceiling fixture
    mb.add_box(u0 + 0.55, u1 - 0.55, v0 + 0.85, v1 - 0.85, zf, zf + 0.010, mats["rug_navy" if is_se_row else "rug_stone"])
    mb.add_box(u0 + GAP, u0 + 0.018, v0 + 0.025, v1 - 0.025, zf, zf + 0.11, mats["trim_white"])
    mb.add_box(u1 - 0.018, u1 - GAP, v0 + 0.025, v1 - 0.025, zf, zf + 0.11, mats["trim_white"])
    ext_v0, ext_v1 = (v0 + GAP, v0 + 0.018) if is_se_row else (v1 - 0.018, v1 - GAP)
    cor_v0, cor_v1 = (v1 - 0.018, v1 - GAP) if is_se_row else (v0 + GAP, v0 + 0.018)
    mb.add_box(u0 + 0.025, u1 - 0.025, ext_v0, ext_v1, zf, zf + 0.11, mats["trim_white"])
    mb.add_box(u0 + 0.025, u0 + 0.48, cor_v0, cor_v1, zf, zf + 0.11, mats["trim_white"])
    mb.add_box(u0 + 1.60, u1 - 0.025, cor_v0, cor_v1, zf, zf + 0.11, mats["trim_white"])
    # Shift ceiling drum fixture cleanly toward window end so it frames visibly in BOTH int_09 & int_10!
    v_drum = (v0 + 1.42) if is_se_row else (v1 - 1.42)
    _add_drum(mb, 0.5 * (u0 + u1), v_drum, z_ceil - 0.024, mats, r=0.22)

    # Twin XL Walnut Bed along West partition wall (grounded cleanly above 1 cm rug!)
    zi = zf + 0.014
    bv0 = v0 + 0.50 if is_se_row else v1 - 1.54
    bv1 = bv0 + 1.04
    mb.add_box(u0 + 0.06, u0 + 0.13, bv0, bv1, zi, zi + 1.04, mats["walnut"])
    mb.add_box(u0 + 0.134, u0 + 2.12, bv0, bv1, zi + 0.14, zi + 0.34, mats["walnut"])
    for lx in (u0 + 0.18, u0 + 2.06):
        for ly in (bv0 + 0.06, bv1 - 0.06):
            mb.add_cyl_z(lx, ly, zi, zi + 0.136, 0.025, mats["walnut"], segs=8)
    mb.add_bevel_box(u0 + 0.15, u0 + 2.10, bv0 + 0.02, bv1 - 0.02, zi + 0.344, zi + 0.52, mats["fabric_cream"], 0.03)
    mb.add_bevel_box(u0 + 0.62, u0 + 2.11, bv0 + 0.01, bv1 - 0.01, zi + 0.524, zi + 0.60,
                     mats["zbt_royal" if is_se_row else "stone_fab"], 0.02)
    mb.add_bevel_box(u0 + 1.72, u0 + 2.06, bv0 + 0.01, bv1 - 0.01, zi + 0.604, zi + 0.635, mats["zbt_gold_fab"], 0.01)
    mb.add_bevel_box(u0 + 0.18, u0 + 0.56, bv0 + 0.12, bv1 - 0.12, zi + 0.524, zi + 0.66, mats["porcelain"], 0.04)

    # Drawered Nightstand w/ Brass Pulls & Lamp right beside headboard!
    nv0 = bv1 + 0.10 if is_se_row else bv0 - 0.58
    _add_nightstand(mb, u0 + 0.08, u0 + 0.54, nv0, nv0 + 0.48, zi, "+u", mats)

    # Articulated Twin-Door Walnut Armoire against corridor-side West wall
    av0 = v1 - 0.98 if is_se_row else v0 + 0.14
    _add_armoire(mb, u0 + 0.08, u0 + 0.66, av0, av0 + 0.88, zi, "+u", mats)

    # Study Desk (w/ articulated 3-drawer oak/brass pedestal!) + Glowing Brightspace Laptop + Spined Swivel Chair!
    dv0 = v0 + 0.72 if is_se_row else v1 - 2.04
    dv1 = dv0 + 1.32
    mb.add_box(u1 - 0.66, u1 - 0.06, dv0, dv1, zi + 0.72, zi + 0.76, mats["oak"])
    mb.add_box(u1 - 0.64, u1 - 0.08, dv0 + 0.02, dv0 + 0.44, zi, zi + 0.716, mats["walnut"])
    for k in range(3):
        dz0 = zi + 0.06 + k * 0.21
        mb.add_box(u1 - 0.664, u1 - 0.644, dv0 + 0.05, dv0 + 0.41, dz0, dz0 + 0.175, mats["oak"])
        mb.add_box(u1 - 0.684, u1 - 0.668, dv0 + 0.17, dv0 + 0.29, dz0 + 0.08, dz0 + 0.10, mats["brass"])
    mb.add_box(u1 - 0.64, u1 - 0.08, dv1 - 0.08, dv1 - 0.02, zi, zi + 0.716, mats["walnut"])
    # Open Brightspace Laptop facing -U into room
    mb.add_box(u1 - 0.48, u1 - 0.22, dv0 + 0.54, dv0 + 0.96, zi + 0.764, zi + 0.782, mats["ac_silver"])
    mb.add_box(u1 - 0.22, u1 - 0.18, dv0 + 0.54, dv0 + 0.96, zi + 0.784, zi + 1.04, mats["iron_black"])
    mb.add_quad_uv((u1 - 0.224, dv0 + 0.94, zi + 0.80), (u1 - 0.224, dv0 + 0.56, zi + 0.80),
                   (u1 - 0.224, dv0 + 0.56, zi + 1.02), (u1 - 0.224, dv0 + 0.94, zi + 1.02), mats["tex_laptop"])
    add_swivel_chair(mb, u1 - 0.96, dv0 + 0.76, zi, -90.0, mats["zbt_royal"], mats["chrome"])

    # Framed Unique Wall Art above Bed on West Wall (facing +U cleanly!)
    mb.add_box(u0 + 0.03, u0 + 0.06, bv0 + 0.02, bv1 - 0.02, zf + 1.24, zf + 2.18, mats["walnut"])
    mb.add_quad_uv((u0 + 0.066, bv0 + 0.08, zf + 1.30), (u0 + 0.066, bv1 - 0.08, zf + 1.30),
                   (u0 + 0.066, bv1 - 0.08, zf + 2.12), (u0 + 0.066, bv0 + 0.08, zf + 2.12), mats[art_key])


def _add_communal_bath(mb_w, mb_f, u0, u1, v0, v1, z_flr, z_ceil, z_win0, z_win1, mats):
    """Stacked 4-Wall Subway-Tiled Communal Bathroom & Walk-In Showers (Bays 4-5 SE, U=-12.92..-5.92, int_11!)."""
    zf = z_flr + 0.016
    mb_w.add_box(u0 + 0.04, u1 - 0.04, v0 + 0.04, v1 - 0.04, z_flr + GAP, zf, mats["tile_floor"])
    # 4-Wall Subway Tile Liners (exact-fit frosted SE windows so ZERO dark brick ring shows in int_11!)
    fr_ops = []
    for bi in (4, 5):
        uc = 0.5 * (SE_BAYS[bi][0] + SE_BAYS[bi][1])
        fr_ops += [(uc - 1.16, uc - 0.18, z_win0, z_win1), (uc + 0.18, uc + 1.16, z_win0, z_win1)]
    add_wall_u(mb_w, v0 + 0.06, v0 + 0.08, u0 + 0.05, u1 - 0.05, zf + GAP, z_ceil - 0.03, mats["subway_tile"], openings=fr_ops)
    add_wall_u(mb_w, v1 - 0.08, v1 - 0.06, u0 + 0.05, u1 - 0.05, zf + GAP, z_ceil - 0.03, mats["subway_tile"],
               openings=[(u0 + 0.55, u0 + 1.65, z_flr, z_flr + 2.24)])
    add_wall_v(mb_w, u0 + 0.05, u0 + 0.07, v0 + 0.09, v1 - 0.09, zf + GAP, z_ceil - 0.03, mats["subway_tile"])
    add_wall_v(mb_w, u1 - 0.07, u1 - 0.05, v0 + 0.09, v1 - 0.09, zf + GAP, z_ceil - 0.03, mats["subway_tile"])

    # Consistent Commercial Sloan Flushometer Toilets + Cleanly Separated Rear ADA Grab Bar (ZERO collision!)
    for sx in (u0 + 0.90, u0 + 2.45):
        mb_f.add_cyl_z(sx, v0 + 0.56, zf + GAP, zf + 0.30, 0.14, mats["porcelain"], segs=16, r_top=0.18)
        mb_f.add_cyl_z(sx, v0 + 0.56, zf + 0.304, zf + 0.42, 0.195, mats["porcelain"], segs=18)
        mb_f.add_cyl_z(sx, v0 + 0.34, zf + 0.424, zf + 0.72, 0.022, mats["chrome"], segs=10)
        mb_f.add_cyl_u(sx + 0.026, sx + 0.16, v0 + 0.34, zf + 0.68, 0.014, mats["chrome"], segs=8)
    # Stainless ADA L-Grab Bars cleanly at zf + 0.92 (20 cm ABOVE flushometer!)
    mb_f.add_cyl_u(u0 + 0.36, u0 + 1.44, v0 + 0.14, zf + 0.92, 0.020, mats["stainless"], segs=8)
    mb_f.add_cyl_v(u0 + 0.14, v0 + 0.20, v0 + 1.24, zf + 0.92, 0.020, mats["stainless"], segs=8)
    mb_f.add_box(u0 + 0.074, u0 + 0.16, v0 + 0.66, v0 + 0.82, zf + 0.64, zf + 0.74, mats["chrome"])
    # Slate privacy dividers grounded cleanly to floor via brushed-chrome pilasters!
    for px in (u0 + 1.72, u0 + 3.16):
        mb_f.add_box(px, px + 0.06, v0 + 0.12, v0 + 1.62, zf + 0.28, zf + 1.92, mats["stone_fab"])
        mb_f.add_box(px - 0.01, px + 0.07, v0 + 1.624, v0 + 1.70, zf + GAP, zf + 1.96, mats["stainless"])

    # Wide Tiled Walk-In Showers on East Side (U = u1-1.95..u1-0.08, V = v0+0.10..v0+1.95) w/ Half-Drawn Pleated Curtain!
    sh_u0, sh_u1, sh_v0, sh_v1 = u1 - 1.95, u1 - 0.08, v0 + 0.10, v0 + 1.85
    mb_f.add_box(sh_u0 + 0.084, sh_u1, sh_v1 - 0.10, sh_v1, zf + GAP, zf + 0.14, mats["marble_wht"])
    mb_f.add_box(sh_u0, sh_u0 + 0.08, sh_v0, sh_v1, zf + GAP, zf + 2.15, mats["subway_tile"])
    mb_f.add_cyl_u(sh_u0 + 0.09, sh_u1 - 0.04, sh_v1 - 0.05, zf + 2.08, 0.016, mats["chrome"], segs=8)
    # Pleated half-drawn cream shower curtain (East half drawn back so chrome mixing valve & showerhead gleam cleanly!)
    for pi in range(6):
        cu = sh_u1 - 0.14 - pi * 0.11
        mb_f.add_cyl_z(cu, sh_v1 - 0.05 + (0.025 if pi % 2 == 0 else -0.025), zf + 0.16, zf + 2.05, 0.046, mats["fabric_cream"], segs=8)
    # Gleaming Chrome Showerhead, Pipe & Mixing Valve on East Tiled Wall
    mb_f.add_cyl_z(sh_u1 - 0.09, sh_v0 + 0.90, zf + 1.12, zf + 1.18, 0.065, mats["chrome"], segs=10)
    mb_f.add_cyl_u(sh_u1 - 0.25, sh_u1 - 0.08, sh_v0 + 0.90, zf + 2.04, 0.015, mats["chrome"], segs=8)
    mb_f.add_cyl_z(sh_u1 - 0.28, sh_v0 + 0.90, zf + 1.94, zf + 2.018, 0.075, mats["chrome"], segs=12, r_top=0.028)
    mb_f.add_cyl_z(0.5 * (sh_u0 + sh_u1), 0.5 * (sh_v0 + sh_v1), zf + GAP, zf + 0.015, 0.06, mats["chrome"], segs=10)

    # Articulated 3-Sink Shaker Vanity w/ TRUE HOLLOW RECESSED PORCELAIN UNDERMOUNT BOWLS & Chrome Drains!
    vu0, vu1 = u0 + 2.10, u1 - 1.35
    mb_f.add_box(vu0 + 0.02, vu1 - 0.02, v1 - 0.66, v1 - 0.10, zf + GAP, zf + 0.09, mats["walnut"])
    mb_f.add_box(vu0, vu1, v1 - 0.72, v1 - 0.10, zf + 0.094, zf + 0.70, mats["oak"])
    mb_f.add_box(vu0, vu1, v1 - 0.72, v1 - 0.66, zf + 0.704, zf + 0.82, mats["oak"])
    mb_f.add_box(vu0, vu1, v1 - 0.18, v1 - 0.10, zf + 0.704, zf + 0.82, mats["oak"])
    for k in range(6):
        du0 = vu0 + 0.04 + k * ((vu1 - vu0 - 0.08) / 6.0)
        du1 = du0 + ((vu1 - vu0 - 0.08) / 6.0) - 0.03
        mb_f.add_box(du0, du1, v1 - 0.744, v1 - 0.724, zf + 0.14, zf + 0.78, mats["walnut"])
        mb_f.add_box(0.5*(du0+du1)-0.012, 0.5*(du0+du1)+0.012, v1 - 0.766, v1 - 0.748, zf + 0.54, zf + 0.70, mats["brass"])
    # Cutout Carrara Marble Countertop framing 3 true hollow recessed porcelain undermount basins!
    s_us = (vu0 + 0.62, 0.5 * (vu0 + vu1), vu1 - 0.62)
    mb_f.add_box(vu0 - 0.04, vu1 + 0.04, v1 - 0.25, v1 - 0.09, zf + 0.824, zf + 0.88, mats["marble_wht"])
    mb_f.add_box(vu0 - 0.04, vu1 + 0.04, v1 - 0.78, v1 - 0.63, zf + 0.824, zf + 0.88, mats["marble_wht"])
    cuts = [vu0 - 0.04]
    for su in s_us:
        cuts += [su - 0.214, su + 0.214]
    cuts.append(vu1 + 0.04)
    for k in range(0, len(cuts), 2):
        mb_f.add_box(cuts[k], cuts[k + 1], v1 - 0.626, v1 - 0.254, zf + 0.824, zf + 0.88, mats["marble_wht"])
    for su in s_us:
        mb_f.add_box(su - 0.21, su + 0.21, v1 - 0.63, v1 - 0.25, zf + 0.73, zf + 0.75, mats["porcelain"])
        mb_f.add_box(su - 0.21, su - 0.19, v1 - 0.63, v1 - 0.25, zf + 0.754, zf + 0.82, mats["porcelain"])
        mb_f.add_box(su + 0.19, su + 0.21, v1 - 0.63, v1 - 0.25, zf + 0.754, zf + 0.82, mats["porcelain"])
        mb_f.add_box(su - 0.186, su + 0.186, v1 - 0.63, v1 - 0.61, zf + 0.754, zf + 0.82, mats["porcelain"])
        mb_f.add_box(su - 0.186, su + 0.186, v1 - 0.27, v1 - 0.25, zf + 0.754, zf + 0.82, mats["porcelain"])
        mb_f.add_cyl_z(su, v1 - 0.44, zf + 0.754, zf + 0.762, 0.038, mats["iron_black"], segs=12)
        mb_f.add_cyl_z(su, v1 - 0.19, zf + 0.884, zf + 1.11, 0.015, mats["chrome"], segs=8)
        mb_f.add_cyl_v(su, v1 - 0.36, v1 - 0.210, zf + 1.09, 0.012, mats["chrome"], segs=8)
    mb_f.add_box(vu0 + 0.06, vu1 - 0.06, v1 - 0.13, v1 - 0.09, zf + 1.14, zf + 2.14, mats["brass"])
    mb_f.add_box(vu0 + 0.12, vu1 - 0.12, v1 - 0.142, v1 - 0.132, zf + 1.20, zf + 2.08, mats["mirror"])
    mb_f.add_box(vu0 + 0.18, vu1 - 0.18, v1 - 0.18, v1 - 0.10, zf + 2.20, zf + 2.30, mats["led_warm"])
    # Visible Stainless Paper-Towel Dispenser & Waste Bin + 2 Flush Brass/LED Ceiling Fixtures!
    mb_f.add_box(u1 - 1.10, u1 - 0.64, v1 - 0.20, v1 - 0.10, zf + 1.22, zf + 1.66, mats["stainless"])
    mb_f.add_box(u1 - 1.06, u1 - 0.68, v1 - 0.36, v1 - 0.11, zf + GAP, zf + 0.66, mats["stainless"])
    _add_drum(mb_f, u0 + 1.95, 0.5 * (v0 + v1), z_ceil - 0.024, mats, r=0.22)
    _add_drum(mb_f, u1 - 1.95, 0.5 * (v0 + v1), z_ceil - 0.024, mats, r=0.22)


def build_int_dorm(coll, root_obj, mats):
    mb_w = MeshBuilder("ZBT_Int_Dorm_Walls")
    mb_f = MeshBuilder("ZBT_Int_Dorm_Furn")

    ui0, ui1 = U_SE_MIN + WT + GAP, U_SE_MAX - WT - GAP
    vi0, vi1 = V_SE_MIN + WT + GAP, V_SE_MAX - WT - GAP
    vc_s, vc_n = -11.96, -9.76  # Double-loaded corridor walls (2.20 m clear corridor width!)
    wt_p = 0.12

    floors = [
        (0, Z_D1_FLR, Z_D1_CEIL, 1.02, 2.58, 1.38),
        (1, Z_D2_FLR, Z_D2_CEIL, 4.10, 5.66, 4.46),
        (2, Z_D3_FLR, Z_D3_CEIL, 7.20, 8.76, 7.56),
    ]

    for fi, zf, zc, zw0, zw1, zfr0 in floors:
        # 1. Warm Oak Flooring (cleanly split around Bays 4-5 tiled Communal Baths!) + Royal-Blue Runner + White Ceiling
        mb_w.add_box(ui0 + 0.03, SE_BAYS[4][0] - 0.02, vi0 + 0.03, vc_s - wt_p - GAP, zf + GAP, zf + 0.014, mats["wood_floor"])
        mb_w.add_box(SE_BAYS[5][1] + 0.02, ui1 - 0.03, vi0 + 0.03, vc_s - wt_p - GAP, zf + GAP, zf + 0.014, mats["wood_floor"])
        mb_w.add_box(ui0 + 0.03, ui1 - 0.03, vc_s, vc_n, zf + GAP, zf + 0.014, mats["wood_floor"])
        mb_w.add_box(SE_BAYS[1][0] + 0.04, SE_BAYS[10][1] - 0.04, vc_n + wt_p + GAP, vi1 - 0.03, zf + GAP, zf + 0.014, mats["wood_floor"])
        mb_w.add_box(ui0 + 0.80, ui1 - 0.80, vc_s + 0.34, vc_n - 0.34, zf + 0.018, zf + 0.026, mats["rug_navy"])
        # Ceiling plaster (leaving open NW stairwell shafts at Bay 0 & Bay 11 on L1 & L2!)
        if fi < 2:
            mb_w.add_box(ui0 + 0.03, ui1 - 0.03, vi0 + 0.03, vc_n - GAP, zc - 0.022, zc - GAP, mats["ceil_white"])
            mb_w.add_box(SE_BAYS[1][0] + 0.04, SE_BAYS[10][1] - 0.04, vc_n, vi1 - 0.03, zc - 0.022, zc - GAP, mats["ceil_white"])
            # Sealed drywall inter-floor stairwell fascia rims (strictly clear of L2/L3 concrete floor slab!)
            mb_w.add_box(SE_BAYS[1][0] - 0.044, SE_BAYS[1][0] - GAP, vc_n, vi1 - 0.03, zc, zc + 0.12, mats["drywall"])
            mb_w.add_box(SE_BAYS[10][1] + GAP, SE_BAYS[10][1] + 0.044, vc_n, vi1 - 0.03, zc, zc + 0.12, mats["drywall"])
        else:
            mb_w.add_box(ui0 + 0.03, ui1 - 0.03, vi0 + 0.03, vi1 - 0.03, zc - 0.022, zc - GAP, mats["ceil_white"])

        # 2. Exterior Wall Drywall Liners (exact-fit paired portrait windows — ZERO dark brick ring indoors!)
        se_ops, nw_ops = [], []
        for bi, (bu0, bu1) in enumerate(SE_BAYS):
            uc = 0.5 * (bu0 + bu1)
            z0_w = zfr0 if bi in (4, 5) else zw0
            se_ops += [(uc - 1.16, uc - 0.18, z0_w, zw1), (uc + 0.18, uc + 1.16, z0_w, zw1)]
            if fi == 2 or bi <= 6 or bi >= 10:
                nw_ops += [(uc - 1.16, uc - 0.18, zw0, zw1), (uc + 0.18, uc + 1.16, zw0, zw1)]
        if fi == 0:
            nw_ops.append((+1.35, +4.35, zf, zf + 2.82))
        add_wall_u(mb_w, vi0, vi0 + 0.022, ui0, ui1, zf + 0.016, zc - 0.024, mats["drywall"], openings=se_ops)
        add_wall_u(mb_w, vi1 - 0.022, vi1, ui0, ui1, zf + 0.016, zc - 0.024, mats["drywall"], openings=nw_ops)
        add_wall_v(mb_w, ui0, ui0 + 0.022, vi0 + 0.026, vi1 - 0.026, zf + 0.016, zc - 0.024, mats["drywall"])
        ne_ops = [(-11.46, -10.26, zf, zf + 2.24)] if fi == 0 else [(-11.56, -10.16, zw0, zw1)]
        add_wall_v(mb_w, ui1 - 0.022, ui1, vi0 + 0.026, vi1 - 0.026, zf + 0.016, zc - 0.024, mats["drywall"], openings=ne_ops)

        # 3. Double-Loaded Corridor Walls w/ Doorway Openings, White Baseboards & Proud Walnut Doorway Casings!
        s_doors, n_doors = [], []
        for bi, (bu0, bu1) in enumerate(SE_BAYS):
            if bi != 5:  # Bays 4 & 5 combine into 7.0 m Communal Bathroom (entry in Bay 4!)
                s_doors.append((bu0 + 0.60, bu0 + 1.60, zf, zf + 2.22))
            if bi == 8 and fi == 0:
                n_doors.append((+1.40, +4.30, zf, zf + 2.70))
            elif bi not in (7, 9) or fi == 2:
                n_doors.append((bu0 + 0.60, bu0 + 1.60, zf, zf + 2.22))
        add_wall_u(mb_w, vc_s - wt_p, vc_s, ui0 + 0.03, ui1 - 0.03, zf + 0.016, zc - 0.024, mats["drywall"], openings=s_doors)
        add_wall_u(mb_w, vc_n, vc_n + wt_p, ui0 + 0.03, ui1 - 0.03, zf + 0.016, zc - 0.024, mats["drywall"], openings=n_doors)
        # Continuous corridor white baseboards + proud outer-face walnut doorway casings (ZERO wall intersection!)
        add_wall_u(mb_w, vc_s + GAP, vc_s + 0.020, ui0 + 0.04, ui1 - 0.04, zf + 0.018, zf + 0.13, mats["trim_white"], openings=s_doors)
        add_wall_u(mb_w, vc_n - 0.020, vc_n - GAP, ui0 + 0.04, ui1 - 0.04, zf + 0.018, zf + 0.13, mats["trim_white"], openings=n_doors)
        for (d0, d1, dz0, dz1) in s_doors:
            mb_w.add_box(d0 - 0.08, d1 + 0.08, vc_s + GAP, vc_s + 0.020, dz1 + GAP, dz1 + 0.08, mats["walnut"])
            mb_w.add_box(d0 - 0.08, d0 - GAP, vc_s + GAP, vc_s + 0.020, zf + 0.135, dz1, mats["walnut"])
            mb_w.add_box(d1 + GAP, d1 + 0.08, vc_s + GAP, vc_s + 0.020, zf + 0.135, dz1, mats["walnut"])
        for (d0, d1, dz0, dz1) in n_doors:
            if d1 - d0 < 1.5:
                mb_w.add_box(d0 - 0.08, d1 + 0.08, vc_n - 0.020, vc_n - GAP, dz1 + GAP, dz1 + 0.08, mats["walnut"])
                mb_w.add_box(d0 - 0.08, d0 - GAP, vc_n - 0.020, vc_n - GAP, zf + 0.135, dz1, mats["walnut"])
                mb_w.add_box(d1 + GAP, d1 + 0.08, vc_n - 0.020, vc_n - GAP, zf + 0.135, dz1, mats["walnut"])
        # Flush brass/LED corridor ceiling drums + Framed ZBT Bulletin Board on solid L2 Corridor Wall (int_08!)
        for cu in [-24.5 + k * 5.2 for k in range(8)]:
            _add_drum(mb_f, cu, 0.5 * (vc_s + vc_n), zc - 0.024, mats, r=0.20)
        if fi == 1:
            mb_f.add_box(-14.60, -12.80, vc_n - 0.055, vc_n - GAP, zf + 1.24, zf + 2.26, mats["walnut"])
            mb_f.add_quad_uv((-14.54, vc_n - 0.060, zf + 1.30), (-12.86, vc_n - 0.060, zf + 1.30),
                             (-12.86, vc_n - 0.060, zf + 2.20), (-14.54, vc_n - 0.060, zf + 2.20), mats["tex_bulletin"])

        # 4. Suite Pier Partition Walls + Furnish EVERY Suite, Communal Bathroom & Internal Stairwell!
        for bi in range(1, 12):
            pu = SE_BAYS[bi][0]
            if bi != 5:  # Keep Bays 4-5 open as 7.0 m Communal Bathroom
                add_wall_v(mb_w, pu - 0.06, pu + 0.06, vi0 + 0.03, vc_s - wt_p - GAP, zf + 0.016, zc - 0.024, mats["drywall"])
            if bi not in (8, 9) or fi == 2:
                add_wall_v(mb_w, pu - 0.06, pu + 0.06, vc_n + wt_p + GAP, vi1 - 0.03, zf + 0.016, zc - 0.024, mats["drywall"])

        # SE Row Suites (Bays 0..3 & 6..11) + Stacked Communal Bathroom (Bays 4-5!)
        for bi, (bu0, bu1) in enumerate(SE_BAYS):
            su0 = (ui0 + 0.03) if bi == 0 else (bu0 + 0.065)
            su1 = (ui1 - 0.03) if bi == 11 else (bu1 - 0.065)
            if bi == 4:
                _add_communal_bath(mb_w, mb_f, bu0 + 0.065, SE_BAYS[5][1] - 0.065, vi0 + 0.03, vc_s - wt_p - GAP,
                                   zf, zc, zfr0, zw1, mats)
            elif bi != 5:
                _add_suite(mb_f, su0, su1, vi0 + 0.04, vc_s - wt_p - 0.04, zf, zc, True,
                           "tex_suite1" if bi % 2 == 0 else "tex_suite2", mats)

        # NW Row Suites (Bays 1..6 & 10; plus Bays 7..9 on L3; L2 Study Lounge on L2; Link Passage on L1!)
        for bi, (bu0, bu1) in enumerate(SE_BAYS):
            su0, su1 = bu0 + 0.065, bu1 - 0.065
            if bi in (0, 11):
                # Internal Grounded Stairwells rising L1->L2 & L2->L3 (zero floating treads!)
                if fi < 2:
                    st_u0 = ui0 + 0.25 if bi == 0 else bu0 + 0.25
                    for st in range(15):
                        zs = zf + 0.04 + st * 0.202
                        vs = vc_n + 0.35 + st * 0.245
                        mb_f.add_box(st_u0, st_u0 + 1.45, vs, vs + 0.23, zs, zs + 0.045, mats["oak"])
                        mb_f.add_box(st_u0, st_u0 + 1.45, vs, vs + 0.04, max(zf + 0.02, zs - 0.155), zs - GAP, mats["trim_white"])
                else:
                    _add_drum(mb_f, 0.5 * (su0 + su1), -7.65, zc - 0.024, mats, r=0.20)
            elif bi in (7, 8, 9) and fi < 2:
                if fi == 1 and bi == 8:
                    # L2 Brother Study & Game Alcove (U=-2.35..+8.00, behind Link Bridge roof!)
                    mb_f.add_box(+0.80, +4.80, -8.35, -6.95, zf + 0.72, zf + 0.77, mats["oak"])
                    for lu in (+0.95, +4.65):
                        for lv in (-8.25, -7.05):
                            mb_f.add_cyl_z(lu, lv, zf + 0.018, zf + 0.716, 0.03, mats["iron_black"], segs=8)
                    for cu in (+1.80, +3.80):
                        add_swivel_chair(mb_f, cu, -8.65, zf + 0.018, 0.0, mats["zbt_royal"], mats["chrome"])
                        add_swivel_chair(mb_f, cu, -6.65, zf + 0.018, 180.0, mats["zbt_royal"], mats["chrome"])
                    _add_drum(mb_f, +2.80, -7.65, zc - 0.024, mats, r=0.22)
                elif fi == 0 and bi == 8:
                    _add_drum(mb_f, +2.80, -7.65, zc - 0.024, mats, r=0.22)
            else:
                _add_suite(mb_f, su0, su1, vc_n + wt_p + 0.04, vi1 - 0.04, zf, zc, False,
                           "tex_suite2" if (bi == 8 and fi == 2) else ("tex_suite1" if bi % 2 == 1 else "tex_suite2"), mats)

        # 5. Invisible Native Cycles AREA Lights along Corridor, Showcases & Communal Baths (Zero Visible Artifacts!)
        z_lt = zc - 0.16
        for ki, lu in enumerate((-21.0, -9.4, +2.8, +12.0)):
            add_invisible_area_light(f"ZBT_Lt_D{fi+1}_Corr_{ki}", coll, root_obj, lu, -10.86, z_lt, 3.6, 1.4, 175.0, (1.0, 0.96, 0.89))
        add_invisible_area_light(f"ZBT_Lt_D{fi+1}_Bath", coll, root_obj, -9.42, -14.10, z_lt, 4.4, 2.4, 260.0, (0.98, 0.98, 1.00))
        for ki, lu in enumerate((-18.2, -0.6, +9.8)):
            add_invisible_area_light(f"ZBT_Lt_D{fi+1}_SE_{ki}", coll, root_obj, lu, -14.10, z_lt, 2.4, 2.6, 185.0, (1.0, 0.96, 0.89))
            add_invisible_area_light(f"ZBT_Lt_D{fi+1}_NW_{ki}", coll, root_obj, lu, -7.65, z_lt, 2.4, 2.6, 185.0, (1.0, 0.96, 0.89))
        if fi == 2:
            add_invisible_area_light("ZBT_Lt_D3_HeroSuite", coll, root_obj, +2.83, -7.65, z_lt, 2.2, 2.6, 210.0, (1.0, 0.96, 0.89))

    return [mb.finish(coll, root_obj) for mb in (mb_w, mb_f)]
