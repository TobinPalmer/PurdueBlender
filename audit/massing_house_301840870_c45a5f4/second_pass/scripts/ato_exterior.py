"""r03 exterior of the 1920 Maltese Manor (house part only) for Rank 104: Alpha Tau Omega (massing_house_301840870_c45a5f4).

Current-state era (coordinator decision 2026-12-10): the 1940s NE kitchen wing, the 1963 south wing, the south chimney,
south/east dormers and the east parking were removed for the 2023-24 Revive 314/318 addition (see ato_addition.py).
Kept/fixed here:
- EXT-R2-3: paired casement + transom pattern (centre mullion, transom at 78 %, 4 lights across, 25 mm muntins).
- EXT-R2-4: broad flat 4-centred Tudor limestone portal with a 0.36 m chamfered reveal and an arched mahogany door.
- EXT-R2-2: real north oriel (wall opening, hollow cantilevered bay, glazed front + returns) and a real hipped dormer.
- Sixth bay (south of the tower): glass entry door + sidelite + transom under a lantern (gsv_03) and a 16-light DH above.
"""
from __future__ import annotations

from ato_core import MeshBuilder, add_wall_with_openings_uv
from ato_windows import (
    add_arch_frame,
    add_arched_slab,
    add_casement_pair_uv,
    add_dh_grid_uv,
    add_divided_window_uv,
    add_stone_surround,
    opening_outline,
)

U_TWR, U_TBK, V_T0, V_T1 = -11.52, -8.18, -0.84, 3.86
U_WN, U_EN, V_N = -9.65, 5.63, 18.79
U_WS, U_ES, V_S = -8.18, 4.53, -5.53
Z_PL, Z_EAVE = 1.12, 7.45


def _west_wall_dormer(B, vc: float) -> None:
    """Steep brick + limestone west wall dormer (nrhp_photo_01, gsv_03) - geometry kept from r02, new casement."""
    ext, trim, glass, f1 = B["ext"], B["trim"], B["glass"], B["f1"]
    u_f, u_b, hw, ze, z_top, zp = U_WN, -6.20, 1.48, Z_EAVE, 9.40, 11.05
    trim.add_box_uv(u_f - 0.055, u_f - 0.012, vc - 1.12, vc + 1.12, 6.72, 7.62, "limestone_ashlar")
    ext.add_box_uv(u_f, u_b, vc - hw, vc - hw + 0.16, ze + 0.014, z_top, "brick_clinker")
    ext.add_box_uv(u_f, u_b, vc + hw - 0.16, vc + hw, ze + 0.014, z_top, "brick_clinker")
    add_wall_with_openings_uv(ext, f1, "u", u_f, -1, vc - hw + 0.17, vc + hw - 0.17, ze + 0.014, z_top,
                              [(vc - 0.88, vc + 0.88, 8.05, 9.25)], "brick_clinker", "plaster_warm")
    add_casement_pair_uv(trim, glass, f1, "u", u_f, -1, vc - 0.88, vc + 0.88, 8.05, 9.25, rows_lo=2, rows_hi=1, surround="quoin")
    ext.add_prism_vz([(vc - hw, z_top + 0.014), (vc + hw, z_top + 0.014), (vc, zp - 0.12)], u_f, u_f + 0.18, "brick_clinker")
    trim.add_prism_vz([(vc - hw - 0.12, z_top - 0.04), (vc - 0.012, zp), (vc - 0.012, zp + 0.14), (vc - hw - 0.12, z_top + 0.10)], u_f - 0.14, u_f + 0.14, "limestone_trim")
    trim.add_prism_vz([(vc + 0.012, zp), (vc + hw + 0.12, z_top - 0.04), (vc + hw + 0.12, z_top + 0.10), (vc + 0.012, zp + 0.14)], u_f - 0.14, u_f + 0.14, "limestone_trim")
    p_l = [(vc - hw - 0.08, z_top - 0.04), (vc - 0.012, zp - 0.02), (vc - 0.012, zp + 0.12), (vc - hw - 0.08, z_top + 0.10)]
    p_r = [(vc + 0.012, zp - 0.02), (vc + hw + 0.08, z_top - 0.04), (vc + hw + 0.08, z_top + 0.10), (vc + 0.012, zp + 0.12)]
    ext.add_prism_vz(p_l, u_f + 0.19, u_b, "slate_shingle")
    ext.add_prism_vz(p_r, u_f + 0.19, u_b, "slate_shingle")


def _tower(B) -> None:
    ext, trim, glass, f1 = B["ext"], B["trim"], B["glass"], B["f1"]
    vc = 0.5 * (V_T0 + V_T1)
    z_par, z_top = 9.45, 10.15
    ext.add_box_uv(U_TWR, U_TBK - 0.06, V_T0 + 0.02, V_T1 - 0.02, -0.06, Z_PL - 0.15, "limestone_ashlar")
    trim.add_box_uv(U_TWR - 0.04, U_TBK - 0.06, V_T0 + 0.02, V_T1 - 0.02, Z_PL - 0.14, Z_PL, "limestone_trim")
    # front wall: Tudor portal opening (filled by the limestone arch frame) + 2F three-light casement with transom
    portal = (vc - 1.30, vc + 1.30, 1.13, 4.47)
    win2 = (vc - 1.12, vc + 1.12, 5.10, 7.35)
    add_wall_with_openings_uv(ext, f1, "u", U_TWR, -1, V_T0, V_T1, Z_PL + 0.012, z_par, [portal, win2], "brick_clinker", "plaster_warm")
    # limestone panel framing the 2F window (gsv_03: the tower centre is a limestone field between brick piers)
    trim.add_box_uv(U_TWR - 0.040, U_TWR - 0.012, vc - 1.42, vc - 1.30, 4.58, 7.60, "limestone_ashlar")
    trim.add_box_uv(U_TWR - 0.040, U_TWR - 0.012, vc + 1.30, vc + 1.42, 4.58, 7.60, "limestone_ashlar")
    trim.add_box_uv(U_TWR - 0.040, U_TWR - 0.012, vc - 1.42, vc + 1.42, 7.61, 7.86, "limestone_ashlar")
    trim.add_box_uv(U_TWR - 0.040, U_TWR - 0.012, vc - 1.42, vc + 1.42, 4.48, 4.57, "limestone_ashlar")
    add_divided_window_uv(trim, glass, f1, "u", U_TWR, -1, *win2, [1 / 3, 2 / 3], [0.78],
                          lambda ix, iz: (1, 3 if iz == 0 else 1), surround="plain")
    # Tudor portal: flat 4-centred arch, 0.12 chamfer + 0.36 deep reveal, round-topped mahogany door (EXT-R2-4)
    pl = opening_outline(vc, 1.15, 3.25, 0.92, 0.52)
    d_front, d_back = U_TWR - 0.10, U_TWR + 0.26
    add_arch_frame(trim, "u", d_front, d_back, portal, pl, "limestone_ashlar", chamfer=0.12, sc=vc)
    add_arched_slab(trim, "u", U_TWR + 0.16, U_TWR + 0.215, pl, "door_mahogany", inset=0.010)
    d_face = U_TWR + 0.16
    for k in range(1, 6):  # vertical plank battens
        sv = vc - 0.92 + k * (1.84 / 6)
        top = 3.25 + 0.52 * (1 - (abs(sv - vc) / 0.92) ** 1.6) - 0.06
        trim.add_box_uv(d_face - 0.012, d_face - 0.002, sv - 0.012, sv + 0.012, 1.20, top, "timber_espresso")
    for hz in (1.45, 2.95):  # wrought strap hinges
        trim.add_box_uv(d_face - 0.024, d_face - 0.014, vc - 0.86, vc - 0.18, hz - 0.03, hz + 0.03, "iron_black")
        trim.add_cyl_uv(d_face - 0.026, vc - 0.18, hz - 0.03, hz + 0.03, 0.045, 0.045, "iron_black", segs=10)
    trim.add_box_uv(d_face - 0.026, d_face - 0.014, vc - 0.20, vc + 0.20, 2.62, 2.98, "charcoal_metal")  # speakeasy grille back
    for gv in (vc - 0.10, vc, vc + 0.10):
        trim.add_box_uv(d_face - 0.040, d_face - 0.030, gv - 0.010, gv + 0.010, 2.60, 3.00, "iron_black")
    trim.add_box_uv(d_face - 0.040, d_face - 0.030, vc - 0.21, vc + 0.21, 2.79, 2.81, "iron_black")
    trim.add_box_uv(d_face - 0.040, d_face - 0.016, vc + 0.56, vc + 0.64, 1.95, 2.25, "iron_black")  # ring pull plate
    trim.add_cyl_uv(d_face - 0.055, vc + 0.60, 2.02, 2.06, 0.055, 0.055, "iron_black", segs=14)
    trim.add_box_uv(U_TWR + 0.015, U_TWR + 0.255, vc - 0.92, vc + 0.92, 1.13, 1.15, "limestone_trim")  # threshold
    # Maltese-cross crest above the arch apex, plaque + lanterns on the brick piers beside the portal
    trim.add_sign_quad_uv(d_front - 0.012, vc, 4.17, 0.34, 0.34, "-u", "tex_maltese_crest")
    trim.add_sign_quad_uv(U_TWR - 0.022, vc + 1.66, 2.40, 0.30, 0.16, "-u", "tex_tower_plaque")
    for lv in (vc - 1.645, vc + 1.66):
        trim.add_box_uv(U_TWR - 0.30, U_TWR - 0.012, lv - 0.03, lv + 0.03, 3.36, 3.42, "iron_black")
        trim.add_box_uv(U_TWR - 0.34, U_TWR - 0.22, lv - 0.07, lv + 0.07, 2.98, 3.24, "lamp_shade")
        trim.add_box_uv(U_TWR - 0.36, U_TWR - 0.20, lv - 0.09, lv + 0.09, 3.25, 3.34, "iron_black")
    # returns: north 1F/2F casements; south (NRHP): 1F 16-light slider + transom, 2F 16-light double hung
    n_ops = [(-11.00, -9.95, 1.85, 3.65), (-11.00, -9.95, 5.20, 6.85)]
    s_ops = [(-10.85, -9.25, 1.85, 3.65), (-10.85, -9.25, 5.20, 6.85)]
    add_wall_with_openings_uv(ext, f1, "v", V_T1, +1, U_TWR + 0.275, -9.665, Z_PL + 0.012, z_par, n_ops, "brick_clinker", "plaster_warm")
    add_wall_with_openings_uv(ext, f1, "v", V_T0, -1, U_TWR + 0.275, U_TBK - 0.015, Z_PL + 0.012, z_par, s_ops, "brick_clinker", "plaster_warm")
    for ua, ub, za, zb in n_ops:
        add_casement_pair_uv(trim, glass, f1, "v", V_T1, +1, ua, ub, za, zb, rows_lo=3 if za < 3 else 2, rows_hi=1, cols_per_sash=1)
    add_divided_window_uv(trim, glass, f1, "v", V_T0, -1, *s_ops[0], [0.5], [0.78], lambda ix, iz: (4, 2) if iz == 0 else (4, 1))
    add_dh_grid_uv(trim, glass, f1, "v", V_T0, -1, *s_ops[1], cols=4, rows=2)
    # stepped limestone corner buttresses + quoined pilasters (nrhp_photo_01)
    for side_v in (V_T0, V_T1):
        sv_lo = side_v - 0.14 if side_v < vc else side_v - 0.36
        sv_hi = side_v + 0.36 if side_v < vc else side_v + 0.14
        trim.add_box_uv(U_TWR - 0.28, U_TWR - 0.012, sv_lo, sv_hi, Z_PL + 0.012, 4.35, "limestone_ashlar")
        trim.add_prism_uz([(U_TWR - 0.28, 4.36), (U_TWR - 0.012, 4.36), (U_TWR - 0.012, 4.72), (U_TWR - 0.14, 4.72)], sv_lo, sv_hi, "limestone_trim")
        trim.add_box_uv(U_TWR - 0.14, U_TWR - 0.012, sv_lo, sv_hi, 4.73, z_par, "limestone_ashlar")
    # stringcourse + crenellated parapet (kept from r02)
    trim.add_box_uv(U_TWR - 0.16, U_TBK + 0.04, V_T0 - 0.10, V_T1 + 0.10, 9.05, 9.22, "limestone_trim")
    ext.add_box_uv(U_TWR, U_TBK, V_T0, V_T1, 9.46, 9.58, "roof_flat_dark")
    for ma, mbv in ((V_T0, V_T0 + 1.05), (vc - 0.65, vc + 0.65), (V_T1 - 1.05, V_T1)):
        ext.add_box_uv(U_TWR, U_TWR + 0.34, ma, mbv, 9.59, 10.04, "brick_clinker")
        trim.add_box_uv(U_TWR - 0.05, U_TWR + 0.38, ma - 0.03, mbv + 0.03, 10.05, z_top, "limestone_trim")
    for ea, eb in ((V_T0 + 1.08, vc - 0.68), (vc + 0.68, V_T1 - 1.08)):
        trim.add_box_uv(U_TWR - 0.04, U_TWR + 0.36, ea, eb, 9.59, 9.72, "limestone_trim")
    for sv_p in (V_T0, V_T1 - 0.34):
        for ma, mbu in ((U_TWR + 0.45, U_TWR + 1.60), (U_TBK - 1.15, U_TBK - 0.02)):
            ext.add_box_uv(ma, mbu, sv_p, sv_p + 0.34, 9.59, 10.04, "brick_clinker")
            trim.add_box_uv(ma - 0.03, mbu + 0.03, sv_p - 0.04, sv_p + 0.38, 10.05, z_top, "limestone_trim")


def _north_oriel_and_dormer(B) -> None:
    """EXT-R2-2: hollow cantilevered half-timbered oriel on limestone corbels + hipped north dormer with glazing."""
    ext, trim, glass, f1, f2, f3 = B["ext"], B["trim"], B["glass"], B["f1"], B["f2"], B["f3"]
    u0, u1, vo = -3.55, -0.65, 19.47
    for a, b in ((u0, u0 + 0.29), (u1 - 0.29, u1)):
        trim.add_prism_vz([(V_N + 0.012, 3.50), (V_N + 0.012, 4.04), (V_N + 0.62, 4.04)], a, b, "limestone_trim")
    trim.add_box_uv(u0, u1, V_N + 0.012, vo, 4.05, 4.22, "limestone_trim")
    f2.add_box_uv(-3.425, -0.775, 18.535, 19.34, 4.236, 4.256, "oak_floor")
    # lower stucco panels (front + returns) with espresso half-timber
    ext.add_box_uv(u0, u1, 19.35, vo, 4.232, 5.33, "stucco_cream")
    ext.add_box_uv(u0, u0 + 0.12, V_N + 0.012, 19.34, 4.232, 5.33, "stucco_cream")
    ext.add_box_uv(u1 - 0.12, u1, V_N + 0.012, 19.34, 4.232, 5.33, "stucco_cream")
    f2.add_box_uv(u0 + 0.13, u1 - 0.13, 19.328, 19.342, 4.262, 5.32, "oak_dark")  # inner panelled apron
    for tu in (-3.50, -2.62, -1.58, -0.70):
        trim.add_box_uv(tu - 0.05, tu + 0.05, vo + 0.008, vo + 0.045, 4.25, 5.325, "timber_espresso")
    for tz0, tz1 in ((4.24, 4.33), (5.24, 5.335)):
        trim.add_box_uv(u0 - 0.01, u1 + 0.01, vo + 0.014, vo + 0.035, tz0, tz1, "timber_espresso")
    for (a, b), (c, d) in (((-3.45, -2.67), (4.38, 5.20)), ((-2.57, -1.63), (4.38, 5.20)), ((-1.53, -0.75), (4.38, 5.20))):
        trim.add_prism_uz([(a, c), (a + 0.08, c), (b, d - 0.08), (b, d), (b - 0.08, d), (a, c + 0.08)], vo + 0.008, vo + 0.030, "timber_espresso")
    # glazed band 5.35..7.00: front 4-light casement row + transom, returns 1-light + transom, espresso corner posts
    add_divided_window_uv(trim, glass, None, "v", vo, +1, -3.43, -0.77, 5.36, 7.00, [0.25, 0.5, 0.75], [0.78],
                          lambda ix, iz: (1, 2 if iz == 0 else 1), surround=None, ft=0.050)
    for a, b in ((u0, -3.435), (-0.765, u1)):
        trim.add_box_uv(a, b, 19.33, vo + 0.02, 5.36, 7.005, "timber_espresso")
        trim.add_box_uv(a, b, V_N + 0.012, 18.905, 5.36, 7.005, "timber_espresso")
    trim.add_box_uv(u0 - 0.01, u1 + 0.01, 19.33, vo + 0.06, 5.342, 5.354, "timber_espresso")  # oriel sill board
    for a, b in ((u0 - 0.01, -3.42), (-0.78, u1 + 0.01)):
        trim.add_box_uv(a, b, V_N + 0.012, 19.32, 5.342, 5.354, "timber_espresso")
    for pos, out in ((u0, -1), (u1, +1)):
        add_divided_window_uv(trim, glass, None, "u", pos, out, 18.915, 19.325, 5.36, 7.00, [], [0.78],
                              lambda ix, iz: (1, 2 if iz == 0 else 1), surround=None, ft=0.050)
    trim.add_box_uv(u0 - 0.01, u1 + 0.01, V_N + 0.012, vo + 0.03, 7.012, 7.13, "timber_espresso")
    f2.add_box_uv(-3.40, -0.80, 18.80, 19.32, 6.985, 7.005, "ceiling_white")
    ext.add_quad_3d_thick([(-3.66, 19.60, 7.14), (-0.54, 19.60, 7.14), (-0.54, V_N + 0.012, 7.38), (-3.66, V_N + 0.012, 7.38)], 0.06, "slate_shingle")
    # reveal liners through the 0.26 m north wall around the oriel opening
    f2.add_box_uv(-3.448, -3.428, 18.52, 18.795, 4.262, 7.035, "oak_dark")
    f2.add_box_uv(-0.772, -0.752, 18.52, 18.795, 4.262, 7.035, "oak_dark")
    f2.add_box_uv(-3.448, -0.752, 18.52, 18.795, 7.038, 7.05, "oak_dark")
    # hipped north dormer (front flush with the wall, real casement, finished cavity)
    zt = 9.20
    add_wall_with_openings_uv(ext, f3, "v", V_N, +1, -3.10, -1.10, Z_EAVE + 0.015, 9.34, [(-2.75, -1.45, 7.80, 8.90)], "brick_clinker", "plaster_warm")
    add_casement_pair_uv(trim, glass, f3, "v", V_N, +1, -2.75, -1.45, 7.80, 8.90, rows_lo=2, rows_hi=1, cols_per_sash=2, surround="plain")
    for a, b in ((-3.22, -3.11), (-1.09, -0.98)):
        ext.add_prism_vz([(V_N, Z_EAVE + 0.015), (V_N, 9.27), (17.95, 9.27)], a, b, "brick_clinker")
    for a, b in ((-3.085, -3.065), (-1.135, -1.115)):
        f3.add_box_uv(a, b, 16.82, 18.52, 7.27, 9.225, "plaster_warm")
    f3.add_box_uv(-3.06, -1.14, 16.82, 18.52, 9.227, 9.247, "ceiling_white")
    ext.add_quad_3d_thick([(-3.30, 18.92, zt), (-0.90, 18.92, zt), (-2.10, 18.27, 9.95)], 0.08, "slate_shingle")
    ext.add_quad_3d_thick([(-3.30, 18.92, zt), (-2.10, 18.27, 9.95), (-2.10, 17.46, 9.95), (-3.30, 17.46, zt)], 0.08, "slate_shingle")
    ext.add_quad_3d_thick([(-0.90, 18.92, zt), (-0.90, 17.46, zt), (-2.10, 17.46, 9.95), (-2.10, 18.27, 9.95)], 0.08, "slate_shingle")


def _sixth_bay(B) -> None:
    """Brick bay south of the tower: recessed 15-light glass door + sidelite + transom (Revive/house entry, gsv_03)."""
    ext, trim, glass, f1 = B["ext"], B["trim"], B["glass"], B["f1"]
    door = (-3.40, -1.80, 1.15, 3.72)
    win2 = (-3.30, -1.90, 5.00, 6.70)
    add_wall_with_openings_uv(ext, f1, "u", U_WS, -1, V_S + 0.015, V_T0, Z_PL + 0.012, Z_EAVE, [door, win2], "brick_clinker", "plaster_warm")
    add_stone_surround(trim, "u", U_WS, -1, door[0], door[1], door[2] + 0.02, door[3], quoins=True)
    for a, b in ((door[0] + 0.004, door[0] + 0.05), (door[1] - 0.05, door[1] - 0.004)):
        trim.add_box_uv(U_WS - 0.002, U_WS + 0.115, a, b, 1.16, 3.71, "limestone_trim")
    trim.add_box_uv(U_WS - 0.002, U_WS + 0.115, door[0] + 0.06, door[1] - 0.06, 3.66, 3.71, "limestone_trim")
    add_divided_window_uv(trim, glass, None, "u", U_WS + 0.12, -1, door[0] + 0.055, door[1] - 0.055, 1.16, 3.65, [0.64], [0.80],
                          lambda ix, iz: ((3, 5) if ix == 0 else (1, 5)) if iz == 0 else ((3, 1) if ix == 0 else (1, 1)),
                          surround=None, wall_thick=0.14, liner_mat="paint_white")
    trim.add_box_uv(U_WS + 0.035, U_WS + 0.085, -2.47, -2.44, 2.05, 2.55, "brass_metal")  # pull handle
    trim.add_box_uv(U_WS - 0.30, U_WS - 0.012, -2.63, -2.57, 4.02, 4.08, "iron_black")  # lantern above the door
    trim.add_box_uv(U_WS - 0.34, U_WS - 0.22, -2.67, -2.53, 3.80, 4.00, "lamp_shade")
    trim.add_box_uv(U_WS - 0.36, U_WS - 0.20, -2.69, -2.51, 4.01, 4.09, "iron_black")
    add_dh_grid_uv(trim, glass, f1, "u", U_WS, -1, *win2, cols=4, rows=2)


def build_exterior(B: dict[str, MeshBuilder]) -> None:
    ext, trim, glass, f1 = B["ext"], B["trim"], B["glass"], B["f1"]
    # 1. limestone plinths + water table (east/south sides now abut the addition party walls)
    ext.add_box_uv(U_WN, U_EN, V_T1 + 0.012, V_N, -0.06, Z_PL - 0.15, "limestone_ashlar")
    ext.add_box_uv(U_WS, U_ES, V_S + 0.015, V_T1 - 0.012, -0.06, Z_PL - 0.15, "limestone_ashlar")
    trim.add_box_uv(U_WN - 0.05, U_EN - 0.01, V_T1 + 0.012, V_N + 0.05, Z_PL - 0.14, Z_PL, "limestone_trim")
    trim.add_box_uv(U_WS - 0.05, U_ES - 0.01, V_S + 0.015, V_T1 - 0.012, Z_PL - 0.14, Z_PL, "limestone_trim")
    # 2. raised west terrace + low brick walls with limestone coping (gsv_03/04), side steps to the sixth-bay entry
    ext.add_box_uv(-11.65, U_WN - 0.015, 3.90, 18.80, -0.06, 1.05, "brick_clinker")
    trim.add_box_uv(-11.72, U_WN - 0.015, 3.89, 18.88, 1.06, 1.14, "limestone_trim")
    ext.add_box_uv(-11.65, -11.32, 3.90, 18.80, 1.15, 1.62, "brick_clinker")
    trim.add_box_uv(-11.72, -11.26, 3.89, 18.88, 1.63, 1.72, "limestone_trim")
    ext.add_box_uv(-11.30, -5.20, 18.82, 19.18, -0.06, 1.56, "brick_clinker")
    trim.add_box_uv(-11.36, -5.14, 18.78, 19.24, 1.57, 1.66, "limestone_trim")
    ext.add_box_uv(-11.35, U_WS - 0.015, V_S + 0.015, -0.88, -0.06, 1.05, "brick_clinker")
    trim.add_box_uv(-11.42, U_WS - 0.015, V_S + 0.015, -0.88, 1.06, 1.14, "limestone_trim")
    for a, b in ((V_S + 0.015, -2.12), (-0.98, -0.88)):
        ext.add_box_uv(-11.35, -11.02, a, b, 1.15, 1.62, "brick_clinker")
        trim.add_box_uv(-11.42, -10.96, a, b, 1.63, 1.72, "limestone_trim")
    for k in range(6):  # side steps west from the terrace (assumed access, see dossier)
        su1 = -11.43 - k * 0.30
        trim.add_box_uv(su1 - 0.29, su1, -2.05, -1.05, 0.008, 1.12 - (k + 1) * 0.185 + 0.185, "concrete_walk")
    for hv in (-2.08, -1.02):
        trim.add_prism_uz([(-13.30, 0.92), (-11.40, 2.07), (-11.40, 2.11), (-13.30, 0.96)], hv - 0.02, hv + 0.02, "iron_black")
        for hu in (-13.25, -11.45):
            trim.add_box_uv(hu - 0.02, hu + 0.02, hv - 0.02, hv + 0.02, 0.05 if hu < -12 else 1.15, 0.94 if hu < -12 else 2.08, "iron_black")
    for step in range(6):  # main tower stair (kept)
        su0 = -13.45 + step * 0.31
        trim.add_box_uv(su0, su0 + 0.298, 0.15, 2.85, 0.008, 0.18 + step * 0.185, "concrete_walk")
    trim.add_box_uv(-13.55, -11.54, -0.22, 0.13, 0.008, 1.18, "limestone_ashlar")
    trim.add_box_uv(-13.55, -11.54, 2.87, 3.22, 0.008, 1.18, "limestone_ashlar")
    # 3. tower
    _tower(B)
    # 4. west front north of the tower (casements: 1F 3+1 rows, 2F 2+1 rows, 4 lights across)
    w_ops = [(4.80, 6.60), (7.60, 9.40), (12.10, 13.90), (15.00, 16.80)]
    ops = [(a, b, 1.75, 3.72) for a, b in w_ops] + [(a, b, 4.95, 6.55) for a, b in w_ops]
    add_wall_with_openings_uv(ext, f1, "u", U_WN, -1, V_T1, V_N, Z_PL + 0.012, Z_EAVE, ops, "brick_clinker", "plaster_warm", int_s1=V_N - 0.270)
    for a, b, za, zb in ops:
        add_casement_pair_uv(trim, glass, f1, "u", U_WN, -1, a, b, za, zb, rows_lo=3 if za < 3 else 2, rows_hi=1)
    _west_wall_dormer(B, 8.50)
    _west_wall_dormer(B, 13.00)
    # 5. north (W. 4th St.) facade: casements, oriel opening at 2F, chimney
    n_ops = [(-7.80, -5.80, 1.85, 3.72), (-3.10, -1.10, 1.85, 3.72), (2.70, 4.50, 1.85, 3.72), (-7.80, -5.80, 4.95, 6.55), (2.70, 4.50, 4.95, 6.55)]
    add_wall_with_openings_uv(ext, f1, "v", V_N, +1, U_WN + 0.148, U_EN - 0.148, Z_PL + 0.012, Z_EAVE, n_ops + [(-3.45, -0.75, 4.23, 7.05)],
                              "brick_clinker", "plaster_warm", int_s0=U_WN + 0.270, int_s1=U_EN - 0.270)
    for a, b, za, zb in n_ops:
        add_casement_pair_uv(trim, glass, f1, "v", V_N, +1, a, b, za, zb, rows_lo=3 if za < 3 else 2, rows_hi=1)
    _north_oriel_and_dormer(B)
    ext.add_box_uv(-0.05, 2.05, V_N + 0.012, V_N + 0.96, -0.06, 4.45, "brick_clinker")
    trim.add_prism_uz([(-0.08, 4.46), (0.268, 4.80), (0.268, 4.46)], V_N + 0.012, V_N + 0.98, "limestone_trim")
    trim.add_prism_uz([(1.732, 4.46), (2.08, 4.46), (1.732, 4.80)], V_N + 0.012, V_N + 0.98, "limestone_trim")
    ext.add_box_uv(0.28, 1.72, V_N + 0.012, V_N + 0.86, 4.46, 15.10, "brick_clinker")
    trim.add_box_uv(0.20, 1.80, V_N + 0.012, V_N + 0.94, 15.11, 15.26, "limestone_trim")
    # 6. east wall: exposed only north of the addition (v 17.52..18.79); party wall with doors further south
    add_wall_with_openings_uv(ext, f1, "u", U_EN, +1, 17.51, V_N, Z_PL + 0.012, Z_EAVE, [], "brick_clinker", "plaster_warm", int_s1=V_N - 0.270)
    add_wall_with_openings_uv(ext, f1, "u", U_EN, +1, V_T1 + 0.012, 17.495, Z_PL + 0.012, Z_EAVE,
                              [(11.40, 12.80, 1.15, 3.45), (11.40, 12.80, 4.25, 6.55)], "brick_clinker", "plaster_warm")
    _sixth_bay(B)
    # 7. roofs - north part hip (ridge 13.10 @ u=-2.0, v 3.90..15.24), split around the wall dormers and the north dormer
    ze, ur = Z_EAVE + 0.014, -2.00
    uw = U_WN - 0.42
    z_db = ze + (-6.20 - uw) / (ur - uw) * (13.10 - ze)
    ext.add_quad_3d_thick([(uw, 3.90, ze), (ur - 0.015, 3.90, 13.10), (ur - 0.015, 7.00, 13.10), (uw, 7.00, ze)], 0.18, "slate_shingle")
    ext.add_quad_3d_thick([(uw, 10.00, ze), (ur - 0.015, 10.00, 13.10), (ur - 0.015, 11.50, 13.10), (uw, 11.50, ze)], 0.18, "slate_shingle")
    ext.add_quad_3d_thick([(uw, 14.50, ze), (ur - 0.015, 14.50, 13.10), (ur - 0.015, 15.23, 13.10), (uw, 19.21, ze)], 0.18, "slate_shingle")
    ext.add_quad_3d_thick([(-6.18, 7.012, z_db), (ur - 0.015, 7.012, 13.10), (ur - 0.015, 9.988, 13.10), (-6.18, 9.988, z_db)], 0.18, "slate_shingle")
    ext.add_quad_3d_thick([(-6.18, 11.512, z_db), (ur - 0.015, 11.512, 13.10), (ur - 0.015, 14.488, 13.10), (-6.18, 14.488, z_db)], 0.18, "slate_shingle")
    # east plane z = 7.46 + (6.05-u)*0.7006: clipped at the addition wall (u 5.60) south of v 17.53, full eave north of it
    ext.add_quad_3d_thick([(ur + 0.022, 3.90, 13.10), (5.60, 3.90, 7.775), (5.60, 17.53, 7.775), (2.64, 17.53, 9.849), (ur + 0.022, 15.25, 13.10)], 0.18, "slate_shingle")
    ext.add_quad_3d_thick([(2.674, 17.545, 9.825), (6.05, 17.545, 7.46), (6.05, 19.20, 7.46)], 0.18, "slate_shingle")
    # north hip z = 7.46 + (19.21-v)*1.4207 with the dormer hole (u -3.235..-0.965, v >= 17.975)
    hz = lambda v: 7.46 + (19.21 - v) * 1.4207  # noqa: E731
    ext.add_quad_3d_thick([(uw + 0.03, 19.21, 7.46), (-3.245, 19.21, 7.46), (-3.245, 15.853, hz(15.853))], 0.18, "slate_shingle")
    ext.add_quad_3d_thick([(-3.235, 17.975, hz(17.975)), (-0.965, 17.975, hz(17.975)), (-0.965, 15.75, hz(15.75)), (-2.0, 15.245, hz(15.245)), (-3.235, 15.858, hz(15.858))], 0.18, "slate_shingle")
    ext.add_quad_3d_thick([(-0.955, 19.21, 7.46), (6.02, 19.21, 7.46), (-0.955, 15.755, hz(15.755))], 0.18, "slate_shingle")
    # gable closure where the 13.10 north ridge steps down to the 12.00 south ridge
    # split around the 3F corridor door (u -2.42..-0.37, z <= 9.62) so the north attic links to the ritual hall
    ext.add_prism_uz([(-9.95, 7.50), (-2.42, 7.50), (-2.42, 12.766)], 3.78, 3.88, "slate_shingle")
    ext.add_prism_uz([(-2.40, 9.62), (-0.37, 9.62), (-0.37, 11.92), (-2.0, 13.06), (-2.40, 12.78)], 3.78, 3.88, "slate_shingle")
    ext.add_prism_uz([(-0.35, 7.50), (5.58, 7.50), (5.58, 7.76), (-0.35, 11.906)], 3.78, 3.88, "slate_shingle")
    # south part (v -5.51..3.62): ridge 12.00 @ u=-1.6; dies into the addition north wall at v=-5.53
    zr, urs = 12.00, -1.60
    sw = (zr - 7.464) / (urs + 8.60)
    ext.add_quad_3d_thick([(-8.60, -5.51, 7.464), (urs - 0.015, -5.51, zr), (urs - 0.015, -0.86, zr), (-8.60, -0.86, 7.464)], 0.18, "slate_shingle")
    ext.add_quad_3d_thick([(-8.165, -0.85, 7.464 + 0.435 * sw), (urs - 0.015, -0.85, zr), (urs - 0.015, 3.70, zr), (-8.165, 3.70, 7.464 + 0.435 * sw)], 0.18, "slate_shingle")
    ext.add_quad_3d_thick([(urs + 0.015, -5.51, zr), (4.50, -5.51, 8.03), (4.50, 3.70, 8.03), (urs + 0.015, 3.70, zr)], 0.18, "slate_shingle")
    # lead/aluminium counter-flashing where the house roofs die into the addition walls (closes the junction gaps)
    trim.add_box_uv(5.585, 5.640, 3.90, 17.53, 7.80, 7.99, "alum_dark")
    trim.add_box_uv(4.485, 4.540, -5.50, 3.70, 8.06, 8.26, "alum_dark")
    for pts in ([(-8.60, 7.58), (urs, 12.12), (urs, 12.30), (-8.60, 7.76)], [(urs, 12.12), (4.50, 8.15), (4.50, 8.33), (urs, 12.30)]):
        trim.add_prism_uz(pts, -5.525, -5.495, "alum_dark")
    # central chimney (base buried in the roof, fixes the r02 floating base)
    ext.add_box_uv(-2.45, -1.35, 0.85, 2.15, 11.30, 13.72, "brick_clinker")
    trim.add_box_uv(-2.52, -1.28, 0.78, 2.22, 13.73, 13.88, "limestone_trim")
