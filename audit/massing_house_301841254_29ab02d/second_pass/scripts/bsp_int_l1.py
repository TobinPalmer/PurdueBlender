"""Level 1 Interiors (Grand Foyer, Great Room w/ Log Fireplace, Dining Hall, Commercial Kitchen & 1F ADA Restroom) for Beta Sigma Psi."""
from bsp_core import (
    GAP, Z_L1_FLR, Z_L1_CEIL, Z_L2_FLR,
    MeshBuilder, add_wall_u, add_wall_v, add_dining_chair, add_sofa, add_invisible_area_light,
)


def _add_drum(mb, cu, cv, z_ceil, mats, r=0.24):
    mb.add_cyl_z(cu, cv, z_ceil - 0.028, z_ceil - GAP, r + 0.02, mats["brass"], segs=16)
    mb.add_cyl_z(cu, cv, z_ceil - 0.072, z_ceil - 0.032, r, mats["led_warm"], segs=16)


def _add_troffer(mb, cu, cv, z_ceil, mats, su=1.10, sv=0.55):
    mb.add_box(cu - su * 0.5, cu + su * 0.5, cv - sv * 0.5, cv + sv * 0.5, z_ceil - 0.048, z_ceil - 0.026, mats["led_cool"])


def _add_door_casing_v(mb, u_face, v0, v1, zf, zh, side_plus_u: bool, mats):
    u0, u1 = (u_face + GAP, u_face + 0.032) if side_plus_u else (u_face - 0.032, u_face - GAP)
    mb.add_box(u0, u1, v0 - 0.07, v0, zf + 0.018, zh - GAP, mats["walnut"])
    mb.add_box(u0, u1, v1, v1 + 0.07, zf + 0.018, zh - GAP, mats["walnut"])
    mb.add_box(u0, u1, v0 - 0.07, v1 + 0.07, zh, zh + 0.07, mats["walnut"])


def _add_door_casing_u(mb, v_face, u0, u1, zf, zh, side_plus_v: bool, mats):
    v0, v1 = (v_face + GAP, v_face + 0.032) if side_plus_v else (v_face - 0.032, v_face - GAP)
    mb.add_box(u0 - 0.07, u0, v0, v1, zf + 0.018, zh - GAP, mats["walnut"])
    mb.add_box(u1, u1 + 0.07, v0, v1, zf + 0.018, zh - GAP, mats["walnut"])
    mb.add_box(u0 - 0.07, u1 + 0.07, v0, v1, zh, zh + 0.07, mats["walnut"])


def add_bsp_restroom(mb_w, mb_f, u0, u1, v0, v1, zf, zc, mats, n_sinks=2, win_ops_w=None, win_ops_n=None, door_s=None, add_stall=False):
    """Reusable 10/10 4-Wall Subway-Tiled Hollow-Sink ADA Restroom (hollow porcelain bowls, soap dispensers, Sloan toilet & optional stall!)."""
    zf2 = zf + 0.016
    mb_w.add_box(u0 + 0.03, u1 - 0.03, v0 + 0.03, v1 - 0.03, zf + GAP, zf2, mats["tile_floor"])
    # 4-Wall Full-Height Subway Tile Liners (exact-fit openings!)
    add_wall_v(mb_w, u0 + 0.032, u0 + 0.052, v0 + 0.055, v1 - 0.055, zf2 + GAP, zc - 0.03, mats["subway_tile"], openings=win_ops_w)
    add_wall_v(mb_w, u1 - 0.052, u1 - 0.032, v0 + 0.055, v1 - 0.055, zf2 + GAP, zc - 0.03, mats["subway_tile"])
    add_wall_u(mb_w, v1 - 0.052, v1 - 0.032, u0 + 0.055, u1 - 0.055, zf2 + GAP, zc - 0.03, mats["subway_tile"], openings=win_ops_n)
    add_wall_u(mb_w, v0 + 0.032, v0 + 0.052, u0 + 0.055, u1 - 0.055, zf2 + GAP, zc - 0.03, mats["subway_tile"], openings=door_s)
    # Articulated Shaker Vanity w/ TRUE HOLLOW RECESSED PORCELAIN UNDERMOUNT BOWLS & Chrome Soap Dispensers (East tiled wall u1!)
    vy0, vy1 = v0 + 0.55, v1 - 0.55
    mb_f.add_box(u1 - 0.64, u1 - 0.08, vy0 + 0.02, vy1 - 0.02, zf2 + GAP, zf2 + 0.09, mats["walnut"])
    mb_f.add_box(u1 - 0.70, u1 - 0.08, vy0, vy1, zf2 + 0.094, zf2 + 0.70, mats["oak"])
    mb_f.add_box(u1 - 0.70, u1 - 0.64, vy0, vy1, zf2 + 0.704, zf2 + 0.82, mats["oak"])
    mb_f.add_box(u1 - 0.18, u1 - 0.08, vy0, vy1, zf2 + 0.704, zf2 + 0.82, mats["oak"])
    nb = n_sinks * 2
    for k in range(nb):
        dy0 = vy0 + 0.04 + k * ((vy1 - vy0 - 0.08) / nb)
        dy1 = dy0 + ((vy1 - vy0 - 0.08) / nb) - 0.03
        mb_f.add_box(u1 - 0.724, u1 - 0.704, dy0, dy1, zf2 + 0.14, zf2 + 0.78, mats["walnut"])
        mb_f.add_box(u1 - 0.746, u1 - 0.728, 0.5*(dy0+dy1)-0.012, 0.5*(dy0+dy1)+0.012, zf2 + 0.54, zf2 + 0.70, mats["brass"])
    s_vs = [vy0 + (k + 0.5) * ((vy1 - vy0) / n_sinks) for k in range(n_sinks)]
    mb_f.add_box(u1 - 0.25, u1 - 0.07, vy0 - 0.04, vy1 + 0.04, zf2 + 0.824, zf2 + 0.88, mats["marble_wht"])
    mb_f.add_box(u1 - 0.76, u1 - 0.62, vy0 - 0.04, vy1 + 0.04, zf2 + 0.824, zf2 + 0.88, mats["marble_wht"])
    cuts = [vy0 - 0.04]
    for sv in s_vs: cuts += [sv - 0.214, sv + 0.214]
    cuts.append(vy1 + 0.04)
    for k in range(0, len(cuts), 2):
        mb_f.add_box(u1 - 0.616, u1 - 0.254, cuts[k], cuts[k + 1], zf2 + 0.824, zf2 + 0.88, mats["marble_wht"])
    for sv in s_vs:
        mb_f.add_box(u1 - 0.62, u1 - 0.25, sv - 0.21, sv + 0.21, zf2 + 0.73, zf2 + 0.75, mats["porcelain"])
        mb_f.add_box(u1 - 0.62, u1 - 0.60, sv - 0.21, sv + 0.21, zf2 + 0.754, zf2 + 0.82, mats["porcelain"])
        mb_f.add_box(u1 - 0.27, u1 - 0.25, sv - 0.21, sv + 0.21, zf2 + 0.754, zf2 + 0.82, mats["porcelain"])
        mb_f.add_box(u1 - 0.596, u1 - 0.274, sv - 0.21, sv - 0.19, zf2 + 0.754, zf2 + 0.82, mats["porcelain"])
        mb_f.add_box(u1 - 0.596, u1 - 0.274, sv + 0.19, sv + 0.21, zf2 + 0.754, zf2 + 0.82, mats["porcelain"])
        mb_f.add_cyl_z(u1 - 0.435, sv, zf2 + 0.754, zf2 + 0.762, 0.036, mats["iron_black"], segs=12)
        mb_f.add_cyl_z(u1 - 0.19, sv, zf2 + 0.884, zf2 + 1.11, 0.015, mats["chrome"], segs=8)
        mb_f.add_cyl_u(u1 - 0.36, u1 - 0.21, sv, zf2 + 1.09, 0.012, mats["chrome"], segs=8)
        mb_f.add_cyl_z(u1 - 0.18, sv + 0.28, zf2 + 0.884, zf2 + 1.03, 0.034, mats["stainless"], segs=10)
        mb_f.add_cyl_z(u1 - 0.18, sv + 0.28, zf2 + 1.034, zf2 + 1.07, 0.012, mats["chrome"], segs=8)
    mb_f.add_box(u1 - 0.11, u1 - 0.07, vy0 + 0.06, vy1 - 0.06, zf2 + 1.16, zf2 + 2.08, mats["brass"])
    mb_f.add_box(u1 - 0.122, u1 - 0.112, vy0 + 0.12, vy1 - 0.12, zf2 + 1.22, zf2 + 2.02, mats["mirror"])
    mb_f.add_box(u1 - 0.15, u1 - 0.09, vy0 + 0.24, vy1 - 0.24, zf2 + 2.15, zf2 + 2.21, mats["led_warm"])
    # Sculpted Porcelain Commercial Sloan Flushometer Toilet (West wall u0) + Bilateral Stainless ADA Grab Bars!
    tv = v1 - 1.05
    mb_f.add_cyl_z(u0 + 0.54, tv, zf2 + GAP, zf2 + 0.30, 0.14, mats["porcelain"], segs=16, r_top=0.18)
    mb_f.add_cyl_z(u0 + 0.54, tv, zf2 + 0.304, zf2 + 0.42, 0.195, mats["porcelain"], segs=18)
    mb_f.add_cyl_z(u0 + 0.32, tv, zf2 + 0.424, zf2 + 0.72, 0.022, mats["chrome"], segs=10)
    mb_f.add_cyl_v(u0 + 0.32, tv - 0.16, tv - 0.026, zf2 + 0.68, 0.014, mats["chrome"], segs=8)
    mb_f.add_cyl_v(u0 + 0.12, tv - 0.50, tv + 0.50, zf2 + 0.92, 0.020, mats["stainless"], segs=8)
    mb_f.add_box(u0 + 0.06, u0 + 0.16, tv - 0.54, tv - 0.40, zf2 + 0.64, zf2 + 0.74, mats["chrome"])
    if add_stall:
        # Brushed-slate floor-anchored toilet privacy stall enclosure (strictly North of West window [+2.4..+3.6]!)
        sv_s = tv - 0.66
        mb_f.add_box(u0 + 0.06, u0 + 1.56, sv_s - 0.02, sv_s + 0.02, zf2 + 0.28, zf2 + 2.08, mats["stall_slate"])
        mb_f.add_box(u0 + 1.564, u0 + 1.66, sv_s - 0.035, sv_s + 0.035, zf2 + GAP, zf2 + 2.12, mats["stall_slate"])
        mb_f.add_box(u0 + 1.564, u0 + 1.66, v1 - 0.16, v1 - 0.06, zf2 + GAP, zf2 + 2.12, mats["stall_slate"])
        mb_f.add_box(u0 + 1.564, u0 + 1.66, sv_s - 0.035, v1 - 0.06, zf2 + 2.124, zf2 + 2.18, mats["chrome"])
        # Slightly-ajar brushed-slate stall door revealing sculpted Sloan toilet inside!
        mb_f.add_rot_box(u0 + 1.38, sv_s + 0.42, zf2 + 1.18, 0.035, 0.80, 1.76, -28.0, mats["stall_slate"])
    # Brushed-Stainless Paper-Towel Dispenser (dark slot) & Waste Bin: North back tile wall if windowless (2F Bath int_11!), else solid West wall (1F Bath int_07!)
    if not win_ops_n:
        mu = 0.5 * (u0 + 1.68 + u1 - 0.76)  # Centered cleanly between toilet stall & marble vanity!
        mb_f.add_box(mu - 0.22, mu + 0.22, v1 - 0.18, v1 - 0.06, zf2 + 1.24, zf2 + 1.68, mats["stainless"])
        mb_f.add_box(mu - 0.16, mu + 0.16, v1 - 0.16, v1 - 0.08, zf2 + 1.21, zf2 + 1.236, mats["iron_black"])
        mb_f.add_box(mu - 0.18, mu + 0.18, v1 - 0.32, v1 - 0.06, zf2 + GAP, zf2 + 0.66, mats["stainless"])
        mb_f.add_box(mu - 0.14, mu + 0.14, v1 - 0.28, v1 - 0.10, zf2 + 0.664, zf2 + 0.68, mats["iron_black"])
    else:
        wv = v0 + 1.05
        mb_f.add_box(u0 + 0.06, u0 + 0.18, wv - 0.20, wv + 0.20, zf2 + 1.24, zf2 + 1.68, mats["stainless"])
        mb_f.add_box(u0 + 0.08, u0 + 0.16, wv - 0.15, wv + 0.15, zf2 + 1.21, zf2 + 1.236, mats["iron_black"])
        mb_f.add_box(u0 + 0.06, u0 + 0.30, wv - 0.18, wv + 0.18, zf2 + GAP, zf2 + 0.66, mats["stainless"])
        mb_f.add_box(u0 + 0.09, u0 + 0.27, wv - 0.14, wv + 0.14, zf2 + 0.664, zf2 + 0.68, mats["iron_black"])
    _add_drum(mb_f, 0.5 * (u0 + u1), 0.5 * (v0 + v1), zc - 0.026, mats, r=0.25)


def build_int_l1(coll, root_obj, mats):
    mb_w = MeshBuilder("BSP_Int_L1_Walls")
    mb_f = MeshBuilder("BSP_Int_L1_Furn")
    zf, zc = Z_L1_FLR, Z_L1_CEIL

    # =========================================================================
    # 1. LEVEL 1 EXTERIOR DRYWALL LINERS (Exact-fit to ALL 1F windows & doors -> ZERO raw brick indoors!)
    # =========================================================================
    add_wall_v(mb_w, +10.175, +10.196, -9.68, -0.66, zf + GAP, zc - 0.026, mats["drywall"],
               openings=[(-8.65, -6.75, 1.05, 2.55), (-3.55, -1.65, 1.05, 2.55)])
    add_wall_u(mb_w, -0.676, -0.654, +4.48, +10.17, zf + GAP, zc - 0.026, mats["drywall"],
               openings=[(+7.2, +9.0, 1.05, 2.55)])
    add_wall_v(mb_w, +4.475, +4.496, -0.65, +10.96, zf + GAP, zc - 0.026, mats["drywall"],
               openings=[(+1.05, +2.35, zf, 2.75), (+4.55, +5.75, 1.05, 2.55), (+8.25, +9.45, 1.05, 2.55)])
    add_wall_u(mb_w, +10.954, +10.976, -10.22, +4.47, zf + GAP, zc - 0.026, mats["drywall"],
               openings=[(-7.6, -6.4, zf, 2.65), (-2.6, -0.4, 1.05, 2.55), (+1.4, +3.6, 1.05, 2.55)])
    add_wall_v(mb_w, -10.246, -10.224, -9.68, +10.95, zf + GAP, zc - 0.026, mats["drywall"],
               openings=[(-7.8, -6.2, 1.05, 2.55), (-3.2, -1.6, 1.05, 2.55), (+2.2, +3.8, 1.05, 2.55), (+7.2, +8.4, 1.05, 2.55)])
    add_wall_u(mb_w, -9.696, -9.674, -10.22, +10.17, zf + GAP, zc - 0.026, mats["drywall"],
               openings=[(-8.2, -6.6, 1.05, 2.55), (+2.6, +4.4, 1.05, 2.55), (+6.4, +8.4, 1.05, 2.55)])
    # Level 1 Ceiling Plaster (monolithic Great Room sheet -> 0 hairline ceiling seam in int_03/int_04!)
    mb_w.add_box(-10.21, +1.36, -9.66, -0.68, zc - 0.024, zc - GAP, mats["ceil_white"])
    mb_w.add_box(+1.38, +10.16, -9.66, -0.68, zc - 0.024, zc - GAP, mats["ceil_white"])
    mb_w.add_box(-10.21, +0.58, -0.68 + GAP, +10.94, zc - 0.024, zc - GAP, mats["ceil_white"])
    mb_w.add_box(+0.58 + GAP, +4.46, -0.68 + GAP, +4.18, zc - 0.024, zc - GAP, mats["ceil_white"])
    mb_w.add_box(+0.58 + GAP, +4.46, +7.02, +10.94, zc - 0.024, zc - GAP, mats["ceil_white"])
    mb_w.add_box(+4.12, +4.46, +4.20, +7.00, zc - 0.024, zc - GAP, mats["ceil_white"])
    # Sealed inter-floor drywall stairwell fascia rim around Foyer Stairwell opening (Z=3.16..3.32 m!)
    mb_w.add_box(+0.58, +0.62, +4.20, +7.00, Z_L1_CEIL, Z_L2_FLR, mats["drywall"])
    mb_w.add_box(+4.08, +4.12, +4.20, +7.00, Z_L1_CEIL, Z_L2_FLR, mats["drywall"])
    mb_w.add_box(+0.624, +4.076, +4.18, +4.22, Z_L1_CEIL, Z_L2_FLR, mats["drywall"])
    mb_w.add_box(+0.624, +4.076, +6.98, +7.02, Z_L1_CEIL, Z_L2_FLR, mats["drywall"])

    # Interior L1 Structural Partitions dividing Foyer, SE Great Room, SW Dining Hall, Commercial Kitchen & 1F Restroom!
    add_wall_v(mb_w, -2.38, -2.20, -0.50, +10.94, zf + GAP, zc - 0.026, mats["drywall"],
               openings=[(+1.10, +2.60, zf, zf + 2.28)])  # Kitchen / Foyer wall
    _add_door_casing_v(mb_w, -2.20, +1.10, +2.60, zf, zf + 2.28, True, mats)
    _add_door_casing_v(mb_w, -2.38, +1.10, +2.60, zf, zf + 2.28, False, mats)
    add_wall_u(mb_w, -0.68, -0.50, -10.21, +4.46, zf + GAP, zc - 0.026, mats["drywall"],
               openings=[(-7.2, -5.4, zf, zf + 2.28), (+1.6, +3.5, zf, zf + 2.38)])  # North wall of Dining & Great Room
    _add_door_casing_u(mb_w, -0.50, +1.6, +3.5, zf, zf + 2.38, True, mats)
    _add_door_casing_u(mb_w, -0.68, +1.6, +3.5, zf, zf + 2.38, False, mats)
    _add_door_casing_u(mb_w, -0.68, -7.2, -5.4, zf, zf + 2.28, False, mats)
    add_wall_v(mb_w, +1.20, +1.38, -9.66, -0.70, zf + GAP, zc - 0.026, mats["drywall"],
               openings=[(-2.90, -1.10, zf, zf + 2.38)])  # Great Room / Dining Hall dividing wall
    _add_door_casing_v(mb_w, +1.38, -2.90, -1.10, zf, zf + 2.38, True, mats)
    _add_door_casing_v(mb_w, +1.20, -2.90, -1.10, zf, zf + 2.38, False, mats)
    # 1F ADA Restroom Partition Enclosure (u=-2.18..+0.42, v=+7.12..+10.94) w/ Walnut Door Casing!
    add_wall_v(mb_w, +0.42, +0.58, +7.12, +10.94, zf + GAP, zc - 0.026, mats["drywall"])
    add_wall_u(mb_w, +7.04, +7.20, -2.18, +0.42, zf + GAP, zc - 0.026, mats["drywall"], openings=[(-1.35, -0.25, zf, zf + 2.22)])
    _add_door_casing_u(mb_w, +7.04, -1.35, -0.25, zf, zf + 2.22, False, mats)
    # Interior crisp white Georgian door casings around Front Red Entry Door (int_02!) & North Kitchen Service Door (int_06!)
    mb_w.add_box(+4.44, +4.472, +0.98, +1.05, zf + 0.018, 2.755, mats["trim_white"])
    mb_w.add_box(+4.44, +4.472, +2.35, +2.42, zf + 0.018, 2.755, mats["trim_white"])
    mb_w.add_box(+4.44, +4.472, +0.98, +2.42, 2.758, 2.84, mats["trim_white"])
    mb_w.add_box(-7.68, -7.60, +10.922, +10.950, zf + 0.020, 2.655, mats["trim_white"])
    mb_w.add_box(-6.40, -6.32, +10.922, +10.950, zf + 0.020, 2.655, mats["trim_white"])
    mb_w.add_box(-7.68, -6.32, +10.922, +10.950, 2.658, 2.74, mats["trim_white"])

    # =========================================================================
    # 2. GRAND COLONIAL FOYER & OAK MAIN STAIRCASE (int_01, int_02!)
    # =========================================================================
    mb_w.add_box(-2.18, +4.46, -0.48, +7.02, zf + GAP, zf + 0.014, mats["oak_floor"])
    mb_w.add_box(+0.60, +4.46, +7.02 + GAP, +10.94, zf + GAP, zf + 0.014, mats["oak_floor"])
    mb_f.add_box(-1.10, +3.40, +0.85, +2.65, zf + 0.018, zf + 0.026, mats["fabric_red"])  # Cardinal foyer welcome rug!
    # Continuous White Baseboards in Foyer
    mb_w.add_box(-2.196, -2.172, -0.46, +1.00, zf + 0.018, zf + 0.13, mats["trim_white"])
    mb_w.add_box(-2.196, -2.172, +2.70, +7.00, zf + 0.018, zf + 0.13, mats["trim_white"])
    # Framed Beta Sigma Psi Heritage Plaque (West foyer wall u=-2.18, facing +u: -v is LEFT!) & Wabash Art
    mb_f.add_box(-2.19, -2.12, +3.10, +5.40, zf + 1.25, zf + 2.35, mats["brass"])
    mb_f.add_quad((-2.114, +3.18, zf + 1.32), (-2.114, +5.32, zf + 1.32),
                  (-2.114, +5.32, zf + 2.28), (-2.114, +3.18, zf + 2.28), mats["tex_foyer_plaque"])
    # Articulated Walnut Trophy & IFC Honors Vitrine beneath Foyer Plaque (cleanly clear of baseboard!)
    mb_f.add_box(-2.14, -1.52, +3.15, +5.35, zf + 0.018, zf + 0.09, mats["walnut"])
    mb_f.add_box(-2.15, -1.50, +3.10, +5.40, zf + 0.094, zf + 0.88, mats["oak"])
    for k in range(3):
        dv0 = +3.18 + k * 0.72
        mb_f.add_box(-1.496, -1.476, dv0, dv0 + 0.66, zf + 0.14, zf + 0.82, mats["walnut"])
        mb_f.add_box(-1.472, -1.454, dv0 + 0.31, dv0 + 0.35, zf + 0.52, zf + 0.68, mats["brass"])
    mb_f.add_box(-2.15, -1.48, +3.08, +5.42, zf + 0.884, zf + 0.94, mats["marble_wht"])
    for tv in (+3.60, +4.25, +4.90):
        mb_f.add_cyl_z(-1.82, tv, zf + 0.944, zf + 0.98, 0.07, mats["walnut"], segs=12)
        mb_f.add_cyl_z(-1.82, tv, zf + 0.984, zf + 1.07, 0.022, mats["brass"], segs=10)
        mb_f.add_cyl_z(-1.82, tv, zf + 1.074, zf + 1.24, 0.035, mats["brass"], segs=14, r_top=0.075)
    # Framed Purdue IFC Honors Plaque (South Foyer Wall v=-0.46, facing +v: +u is LEFT!) & Wabash Valley Art (East Foyer Wall u=+4.46!)
    mb_f.add_box(-1.30, +0.90, -0.49, -0.43, zf + 1.25, zf + 2.35, mats["brass"])
    mb_f.add_quad((+0.84, -0.424, zf + 1.32), (-1.24, -0.424, zf + 1.32),
                  (-1.24, -0.424, zf + 2.28), (+0.84, -0.424, zf + 2.28), mats["tex_trophy"])
    mb_f.add_box(+4.41, +4.47, +2.65, +4.35, zf + 1.25, zf + 2.35, mats["walnut"])
    mb_f.add_quad((+4.404, +4.28, zf + 1.32), (+4.404, +2.72, zf + 1.32),
                  (+4.404, +2.72, zf + 2.28), (+4.404, +4.28, zf + 2.28), mats["tex_wabash_art"])
    # Grounded Oak & White-Riser Main Staircase rising L1 -> L2 w/ Exact Rail-Height Balusters & Clean Newel Termination!
    u_r0, z_r0, u_r1, z_r1 = +3.80, zf + 1.00, +0.665, Z_L2_FLR + 0.99
    for st in range(13):
        zs = zf + 0.04 + st * 0.215
        us = +3.82 - st * 0.245
        mb_f.add_box(us - 0.23, us, +4.45, +6.75, zs, zs + 0.045, mats["oak"])
        mb_f.add_box(us - 0.04, us, +4.45, +6.75, max(zf + 0.02, zs - 0.17), zs - GAP, mats["trim_white"])
        ub = us - 0.115
        if u_r1 + 0.06 < ub < u_r0 - 0.06:
            t_b = (u_r0 - ub) / (u_r0 - u_r1)
            z_top = z_r0 + t_b * (z_r1 - z_r0) - 0.050  # Meets sloped handrail underside cleanly (0 floating, 0 SAT!)
            mb_f.add_cyl_z(ub, +4.52, zs + 0.049, z_top, 0.015, mats["iron_black"], segs=8)
            mb_f.add_cyl_z(ub, +6.68, zs + 0.049, z_top, 0.015, mats["iron_black"], segs=8)
    for ny in (+4.52, +6.68):
        mb_f.add_box(+3.85, +3.94, ny - 0.045, ny + 0.045, zf + 0.018, zf + 1.06, mats["oak"])
    mb_f.add_beam((u_r0, +4.52, z_r0), (u_r1, +4.52, z_r1), 0.055, 0.048, mats["oak"])
    mb_f.add_beam((u_r0, +6.68, z_r0), (u_r1, +6.68, z_r1), 0.055, 0.048, mats["oak"])
    mb_f.add_beam((+3.88, +4.37, zf + 0.08), (+0.72, +4.37, Z_L2_FLR - 0.14), 0.06, 0.15, mats["walnut"])
    mb_f.add_beam((+3.88, +6.83, zf + 0.08), (+0.72, +6.83, Z_L2_FLR - 0.14), 0.06, 0.15, mats["walnut"])
    for fu, fv in ((+1.2, +1.8), (+2.6, +9.0), (-0.8, +2.0)):
        _add_drum(mb_f, fu, fv, zc - 0.026, mats, r=0.26)

    # =========================================================================
    # 3. SE FORMAL GREAT ROOM w/ RECESSED SOOT-LINED LOG FIREPLACE & UPRIGHT PIANO (int_03, int_04!)
    # =========================================================================
    mb_w.add_box(+1.40, +10.17, -9.66, -0.70, zf + GAP, zf + 0.014, mats["oak_floor"])
    mb_f.add_box(+3.30, +8.10, -8.20, -2.40, zf + 0.018, zf + 0.028, mats["fabric_red"])  # Deep cardinal woven area rug!
    # Continuous White Baseboards in Great Room (strictly clear of South drywall v=-9.696..-9.674!)
    mb_w.add_box(+1.40, +10.14, -9.668, -9.644, zf + 0.018, zf + 0.13, mats["trim_white"])
    mb_w.add_box(+10.145, +10.17, -9.64, -0.72, zf + 0.018, zf + 0.13, mats["trim_white"])
    # True Recessed Soot-Lined Georgian Brick Fireplace (West Great Room wall u=+1.40..+2.15, v=-6.25..-4.05!)
    mb_f.add_box(+1.40, +2.35, -6.45, -3.85, zf + 0.018, zf + 0.10, mats["limestone"])  # Raised limestone hearth!
    mb_f.add_box(+1.40, +2.10, -6.25, -5.65, zf + 0.104, zf + 1.05, mats["brick_bsp"])  # Left brick pier
    mb_f.add_box(+1.40, +2.10, -4.65, -4.05, zf + 0.104, zf + 1.05, mats["brick_bsp"])  # Right brick pier
    mb_f.add_box(+1.40, +1.58, -5.646, -4.654, zf + 0.104, zf + 1.05, mats["soot_dark"])  # Recessed soot back wall!
    mb_f.add_box(+1.40, +2.10, -6.25, -4.05, zf + 1.054, zf + 1.32, mats["brick_bsp"])  # Brick lintel header
    mb_f.add_box(+1.40, +2.22, -6.38, -3.92, zf + 1.324, zf + 1.44, mats["trim_white"])  # Carved white Georgian mantel!
    mb_f.add_box(+1.40, +2.06, -6.15, -4.15, zf + 1.444, zc - 0.03, mats["drywall"])    # Chimney breast above mantel!
    # Forged Dark-Iron Fireplace Grate + Warm Glowing Ember Coals + Crossed Dark Firewood Logs + Open-Bar Spark Screen!
    for gv in (-5.44, -5.25, -5.05, -4.86):
        mb_f.add_box(+1.62, +1.96, gv - 0.014, gv + 0.014, zf + 0.155, zf + 0.175, mats["iron_black"])
    for gu in (+1.66, +1.92):
        for gv in (-5.44, -4.86):
            mb_f.add_cyl_z(gu, gv, zf + 0.106, zf + 0.152, 0.015, mats["iron_black"], segs=6)
    for eu, ev, er in ((+1.74, -5.33, 0.030), (+1.84, -5.18, 0.032), (+1.73, -5.06, 0.028), (+1.85, -4.96, 0.030), (+1.77, -5.15, 0.026)):
        mb_f.add_sphere(eu, ev, zf + 0.130, er, mats["fire_glow"], subdivs=1)
    mb_f.add_beam((+1.69, -5.42, zf + 0.228), (+1.73, -4.88, zf + 0.228), 0.082, 0.080, mats["bark"])
    mb_f.add_beam((+1.84, -5.42, zf + 0.228), (+1.88, -4.88, zf + 0.228), 0.082, 0.080, mats["bark"])
    mb_f.add_beam((+1.70, -5.36, zf + 0.326), (+1.88, -4.94, zf + 0.326), 0.078, 0.076, mats["bark"])
    for sv in [-5.56 + k * 0.14 for k in range(7)]:
        mb_f.add_cyl_z(+2.06, sv, zf + 0.108, zf + 0.92, 0.008, mats["iron_black"], segs=6)
    # Framed Purdue Bell Tower Sunset Art cleanly above the Georgian fireplace mantel (facing +u: -v is LEFT!)
    mb_f.add_box(+2.064, +2.12, -5.72, -4.58, zf + 1.56, zf + 2.58, mats["brass"])
    mb_f.add_quad((+2.126, -5.66, zf + 1.62), (+2.126, -4.64, zf + 1.62),
                  (+2.126, -4.64, zf + 2.52), (+2.126, -5.66, zf + 2.52), mats["tex_bell_tower"])
    # Plush Cognac-Leather & Navy Sofas + Dressed Coffee Table + Hero Mahogany Upright Piano & Bench along East Wall!
    add_sofa(mb_f, +6.45, +7.40, -6.80, -3.50, zf + 0.032, "-u", mats["leather"], mats["walnut"], mats["brass"])
    add_sofa(mb_f, +3.85, +6.25, -8.35, -7.40, zf + 0.032, "+v", mats["fabric_navy"], mats["walnut"], mats["brass"])
    add_sofa(mb_f, +3.85, +6.25, -2.90, -1.95, zf + 0.032, "-v", mats["fabric_navy"], mats["walnut"], mats["brass"])
    mb_f.add_box(+4.40, +5.80, -6.05, -4.25, zf + 0.44, zf + 0.49, mats["walnut"])
    for lu in (+4.50, +5.70):
        for lv in (-5.95, -4.35):
            mb_f.add_cyl_z(lu, lv, zf + 0.032, zf + 0.436, 0.028, mats["walnut"], segs=8)
    # Coffee Table Styling: Brass Serving Tray, 2 Porcelain Mugs & Stacked Hardbound Purdue Books!
    mb_f.add_box(+4.75, +5.35, -5.55, -4.85, zf + 0.494, zf + 0.512, mats["brass"])
    mb_f.add_cyl_z(+4.94, -5.32, zf + 0.516, zf + 0.62, 0.044, mats["porcelain"], segs=12)
    mb_f.add_cyl_z(+5.16, -5.06, zf + 0.516, zf + 0.62, 0.044, mats["porcelain"], segs=12)
    mb_f.add_box(+4.82, +5.22, -4.68, -4.40, zf + 0.494, zf + 0.532, mats["fabric_navy"])
    mb_f.add_box(+4.86, +5.18, -4.65, -4.43, zf + 0.536, zf + 0.568, mats["fabric_red"])
    # Glossy Mahogany Upright Piano & Bench centered on solid SE East Wall between windows (u=+9.45..+10.10, v=-6.05..-4.25)!
    mb_f.add_box(+9.54, +10.10, -6.00, -4.30, zf + 0.018, zf + 1.28, mats["mahogany"])
    mb_f.add_box(+9.30, +9.536, -5.94, -4.36, zf + 0.72, zf + 0.78, mats["porcelain"])  # Ivory keyboard bed
    for k in range(16):
        if k % 7 in (2, 6): continue
        kv = -5.88 + k * 0.095
        mb_f.add_box(+9.36, +9.53, kv, kv + 0.036, zf + 0.784, zf + 0.808, mats["iron_black"])  # Raised black sharp keys!
    mb_f.add_box(+9.48, +9.536, -5.50, -4.80, zf + 0.94, zf + 1.18, mats["bed_white"])  # Sheet music on rack!
    for pv in (-5.28, -5.15, -5.02):
        mb_f.add_box(+9.45, +9.536, pv - 0.022, pv + 0.022, zf + 0.04, zf + 0.075, mats["brass"])  # 3 Brass pedals!
    mb_f.add_box(+8.68, +9.02, -5.58, -4.72, zf + 0.46, zf + 0.51, mats["mahogany"])   # Matching Piano Bench!
    for lu in (+8.73, +8.97):
        for lv in (-5.52, -4.78):
            mb_f.add_cyl_z(lu, lv, zf + 0.018, zf + 0.456, 0.022, mats["mahogany"], segs=8)
    for gu, gv in ((+4.5, -5.15), (+8.2, -5.15), (+6.2, -2.5)):
        _add_drum(mb_f, gu, gv, zc - 0.026, mats, r=0.28)

    # =========================================================================
    # 4. SW FORMAL CHAPTER DINING HALL (u=-10.21..+1.18, v=-9.66..-0.70, int_05!)
    # =========================================================================
    mb_w.add_box(-10.21, +1.18, -9.66, -0.70, zf + GAP, zf + 0.014, mats["oak_floor"])
    # Two Long Oak Fraternity Banquet Tables w/ Cardinal Runners, 16 Porcelain Place Settings, Brass Centerpieces & 16 Chairs!
    for tv in (-7.20, -3.50):
        mb_f.add_box(-7.80, -1.60, tv - 0.55, tv + 0.55, zf + 0.72, zf + 0.78, mats["oak"])
        mb_f.add_box(-7.65, -1.75, tv - 0.16, tv + 0.16, zf + 0.784, zf + 0.790, mats["fabric_red"])
        for lu in (-7.40, -4.70, -2.00):
            for lv in (tv - 0.42, tv + 0.42):
                mb_f.add_cyl_z(lu, lv, zf + 0.018, zf + 0.716, 0.035, mats["walnut"], segs=8)
        for cu in (-6.90, -5.50, -4.10, -2.70):
            add_dining_chair(mb_f, cu, tv - 0.88, zf + 0.018, 0.0, mats["oak"], mats["fabric_red"])
            add_dining_chair(mb_f, cu, tv + 0.88, zf + 0.018, 180.0, mats["oak"], mats["fabric_red"])
            mb_f.add_cyl_z(cu, tv - 0.34, zf + 0.784, zf + 0.798, 0.13, mats["porcelain"], segs=14)
            mb_f.add_cyl_z(cu, tv + 0.34, zf + 0.784, zf + 0.798, 0.13, mats["porcelain"], segs=14)
        for bu in (-6.20, -3.40):
            mb_f.add_cyl_z(bu, tv, zf + 0.794, zf + 0.86, 0.06, mats["brass"], segs=12, r_top=0.11)
            mb_f.add_cyl_z(bu, tv, zf + 0.864, zf + 0.99, 0.03, mats["bed_white"], segs=10)
    # Framed Beta Chapter Composite Photo Wall (East Dining Wall u=+1.16, facing -u: +v is LEFT!) & Weekly Menu!
    mb_f.add_box(+1.12, +1.19, -7.80, -4.20, zf + 1.15, zf + 2.38, mats["walnut"])
    mb_f.add_quad((+1.114, -4.28, zf + 1.22), (+1.114, -7.72, zf + 1.22),
                  (+1.114, -7.72, zf + 2.31), (+1.114, -4.28, zf + 2.31), mats["tex_composite"])
    mb_f.add_box(-4.20, -1.60, -0.76, -0.69, zf + 1.25, zf + 2.35, mats["walnut"])
    mb_f.add_quad((-4.12, -0.766, zf + 1.32), (-1.68, -0.766, zf + 1.32),
                  (-1.68, -0.766, zf + 2.28), (-4.12, -0.766, zf + 2.28), mats["tex_menu"])
    for du in (-7.2, -3.0):
        for dv in (-7.2, -3.5):
            _add_drum(mb_f, du, dv, zc - 0.026, mats, r=0.26)

    # =========================================================================
    # 5. COMMERCIAL FRATERNITY KITCHEN (u=-10.21..-2.40, v=-0.48..+10.94, int_06!)
    # =========================================================================
    mb_w.add_box(-10.21, -2.40, -0.48, +10.94, zf + GAP, zf + 0.016, mats["tile_floor"])
    # White Subway-Tile Backsplash on East Kitchen Wall (u=-2.42)
    mb_w.add_box(-2.43, -2.404, +3.00, +10.20, zf + 0.94, zf + 2.30, mats["subway_tile"])
    # Articulated Commercial Kitchen Counter along East Wall w/ Full-Height Base Cabinets, Shaker Doors & Hollow Stainless Sink!
    mb_f.add_box(-3.22, -2.44, +3.20, +6.60, zf + 0.018, zf + 0.09, mats["iron_black"])
    mb_f.add_box(-3.28, -2.44, +3.18, +6.62, zf + 0.094, zf + 0.72, mats["trim_white"])
    mb_f.add_box(-3.28, -2.44, +3.18, +4.26, zf + 0.724, zf + 0.88, mats["trim_white"])
    mb_f.add_box(-3.28, -2.44, +5.54, +6.62, zf + 0.724, zf + 0.88, mats["trim_white"])
    mb_f.add_box(-3.28, -3.12, +4.264, +5.536, zf + 0.724, zf + 0.88, mats["trim_white"])
    mb_f.add_box(-2.55, -2.44, +4.264, +5.536, zf + 0.724, zf + 0.88, mats["trim_white"])
    for k in range(5):
        dv0 = +3.24 + k * 0.67
        mb_f.add_box(-3.304, -3.284, dv0, dv0 + 0.63, zf + 0.14, zf + 0.84, mats["trim_white"])
        mb_f.add_box(-3.326, -3.308, dv0 + 0.29, dv0 + 0.34, zf + 0.60, zf + 0.74, mats["stainless"])
    mb_f.add_box(-3.30, -3.12, +3.16, +6.64, zf + 0.884, zf + 0.94, mats["stainless"])
    mb_f.add_box(-2.56, -2.42, +3.16, +6.64, zf + 0.884, zf + 0.94, mats["stainless"])
    for va, vb in ((+3.16, +4.28), (+5.52, +6.64)):
        mb_f.add_box(-3.116, -2.564, va, vb, zf + 0.884, zf + 0.94, mats["stainless"])
    # Hollow Stainless Commercial Sink Basin + Chrome Drain + Tall Gooseneck Faucet!
    mb_f.add_box(-3.11, -2.57, +4.284, +5.516, zf + 0.73, zf + 0.75, mats["stainless"])
    mb_f.add_box(-3.11, -3.09, +4.284, +5.516, zf + 0.754, zf + 0.88, mats["stainless"])
    mb_f.add_box(-2.59, -2.57, +4.284, +5.516, zf + 0.754, zf + 0.88, mats["stainless"])
    mb_f.add_box(-3.086, -2.594, +4.284, +4.31, zf + 0.754, zf + 0.88, mats["stainless"])
    mb_f.add_box(-3.086, -2.594, +5.49, +5.516, zf + 0.754, zf + 0.88, mats["stainless"])
    mb_f.add_cyl_z(-2.84, +4.90, zf + 0.754, zf + 0.762, 0.042, mats["iron_black"], segs=12)
    mb_f.add_cyl_z(-2.50, +4.90, zf + 0.944, zf + 1.36, 0.016, mats["chrome"], segs=8)
    mb_f.add_cyl_u(-2.78, -2.522, +4.90, zf + 1.34, 0.014, mats["chrome"], segs=8)
    # Commercial 6-Burner Stainless Range + Red Knobs + Stainless Exhaust Hood (v=+6.80..+8.30) + Double Stainless Fridge!
    mb_f.add_box(-3.32, -2.44, +6.80, +8.30, zf + 0.018, zf + 0.92, mats["stainless"])
    for kv in [+6.96 + k * 0.22 for k in range(6)]:
        mb_f.add_cyl_u(-3.36, -3.324, kv, zf + 0.84, 0.028, mats["cardinal_red"], segs=8)
    mb_f.add_box(-3.40, -2.44, +6.75, +8.35, zf + 2.02, zf + 2.48, mats["stainless"])  # Overhead exhaust hood!
    mb_f.add_box(-3.12, -2.50, +7.25, +7.85, zf + 2.484, zc - 0.028, mats["stainless"])  # Vertical ceiling exhaust duct!
    mb_f.add_box(-3.34, -2.44, +8.55, +10.15, zf + 0.018, zf + 2.15, mats["stainless"])  # Double commercial fridge!
    for hv in (+9.26, +9.44):
        mb_f.add_box(-3.39, -3.35, hv - 0.018, hv + 0.018, zf + 1.05, zf + 1.75, mats["chrome"])
    # Central Stainless Prep Island w/ Articulated Doors, Oak Cutting Board, Stockpot, Saucepan, Angled Knife Block & Pitcher!
    mb_f.add_box(-7.14, -5.66, +3.64, +7.56, zf + 0.018, zf + 0.09, mats["iron_black"])
    mb_f.add_box(-7.20, -5.60, +3.60, +7.60, zf + 0.094, zf + 0.88, mats["stainless"])
    for k in range(4):
        dv0 = +3.68 + k * 0.96
        mb_f.add_box(-7.224, -7.204, dv0, dv0 + 0.90, zf + 0.14, zf + 0.84, mats["trim_white"])
        mb_f.add_box(-7.246, -7.228, dv0 + 0.43, dv0 + 0.47, zf + 0.62, zf + 0.76, mats["stainless"])
    mb_f.add_box(-7.26, -5.54, +3.54, +7.66, zf + 0.884, zf + 0.94, mats["stainless"])
    mb_f.add_box(-6.80, -6.00, +4.40, +5.40, zf + 0.944, zf + 0.98, mats["oak"])
    mb_f.add_cyl_z(-6.40, +6.40, zf + 0.944, zf + 1.24, 0.16, mats["chrome"], segs=18)
    mb_f.add_cyl_z(-6.40, +6.40, zf + 1.244, zf + 1.268, 0.17, mats["stainless"], segs=18)
    mb_f.add_cyl_z(-6.40, +6.40, zf + 1.272, zf + 1.31, 0.025, mats["iron_black"], segs=10)
    mb_f.add_cyl_z(-6.35, +5.85, zf + 0.944, zf + 1.07, 0.12, mats["brass"], segs=16)
    # Flat-Bottomed Welded Slanted Oak Chef Knife Block seated flush on stainless island + 4 Knives & Pitcher!
    zb, zt = zf + 0.942, zf + 1.15
    u0b, u1b, u0t, u1t = -6.62, -6.48, -6.50, -6.36
    v0k, v1k = +3.97, +4.11
    vs_k = [mb_f._v(p) for p in [
        (u0b, v0k, zb), (u1b, v0k, zb), (u1b, v1k, zb), (u0b, v1k, zb),
        (u0t, v0k, zt), (u1t, v0k, zt), (u1t, v1k, zt), (u0t, v1k, zt),
    ]]
    mi_k = mb_f.mat_idx(mats["oak"])
    for idxs in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)):
        mb_f.bm.faces.new([vs_k[i] for i in idxs]).material_index = mi_k
    for kv in (+3.995, +4.025, +4.055, +4.085):
        mb_f.add_beam((-6.42, kv, zt + 0.018), (-6.35, kv, zt + 0.095), 0.016, 0.020, mats["iron_black"])
    mb_f.add_cyl_z(-6.18, +3.84, zf + 0.941, zf + 1.22, 0.075, mats["chrome"], segs=16, r_top=0.056)
    mb_f.add_box(-6.095, -6.05, +3.83, +3.85, zf + 1.02, zf + 1.18, mats["chrome"])  # Pitcher handle!
    for ku in (-8.0, -4.6):
        for kv in (+2.5, +7.5):
            _add_troffer(mb_f, ku, kv, zc, mats)

    # =========================================================================
    # 6. 1F 4-WALL SUBWAY-TILED HOLLOW-SINK ADA GUEST RESTROOM (int_07!)
    # =========================================================================
    add_bsp_restroom(mb_w, mb_f, -2.18, +0.42, +7.22, +10.94, zf, zc, mats, n_sinks=1,
                     win_ops_n=[(-2.6, -0.4, 1.05, 2.55)], door_s=[(-1.35, -0.25, zf, zf + 2.22)])

    # Invisible Native Cycles AREA Lights for ALL Level 1 Spaces!
    for nm, u, v, z, sx, sy, en, col in [
        ("BSP_Lt_Foyer",     +1.2, +2.4, zc - 0.18, 4.0, 5.0, 380.0, (1.00, 0.95, 0.86)),
        ("BSP_Lt_GreatRm_W", +4.4, -5.2, zc - 0.18, 4.5, 6.0, 440.0, (1.00, 0.94, 0.84)),
        ("BSP_Lt_GreatRm_E", +8.2, -5.2, zc - 0.18, 3.5, 6.0, 380.0, (1.00, 0.95, 0.86)),
        ("BSP_Lt_Dining_W",  -6.8, -5.2, zc - 0.18, 5.0, 6.0, 420.0, (1.00, 0.95, 0.86)),
        ("BSP_Lt_Dining_E",  -2.2, -5.2, zc - 0.18, 4.0, 6.0, 380.0, (1.00, 0.95, 0.86)),
        ("BSP_Lt_Kitchen",   -6.2, +5.4, zc - 0.18, 5.5, 7.5, 420.0, (0.98, 0.99, 1.00)),
        ("BSP_Lt_Bath_L1",   -0.9, +9.1, zc - 0.18, 2.0, 2.6, 155.0, (0.98, 0.98, 1.00)),
    ]:
        add_invisible_area_light(nm, coll, root_obj, u, v, z, sx, sy, en, col)

    return [mb.finish(coll, root_obj) for mb in (mb_w, mb_f)]
