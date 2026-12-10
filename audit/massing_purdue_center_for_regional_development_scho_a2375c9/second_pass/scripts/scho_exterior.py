"""Museum-grade English Cotswold / Tudor Revival exterior shell for Schowe House / PCRD (Rank 219)."""
from __future__ import annotations

from scho_core import (
    MeshBuilder,
    add_tudor_window_uv,
    add_wall_with_openings_uv,
)


def _add_quoin_column(mb: MeshBuilder, u_corner: float, v_corner: float, su: int, sv: int, z0: float, z1: float) -> None:
    """Alternating long-and-short rough-coursed pale Indiana limestone corner quoins (zero overlap with wall!)."""
    z = z0
    course = 0
    step = 0.28
    while z + 0.04 < z1:
        zt = min(z1, z + step - 0.012)
        lu = 0.42 if (course % 2 == 0) else 0.24
        lv = 0.24 if (course % 2 == 0) else 0.42
        # Place proud of brick exterior face by 2..28 mm (completely clear of brick box -> 0 SAT)
        if su > 0:
            u0, u1 = u_corner + 0.004, u_corner + 0.028
            u_ret0, u_ret1 = u_corner - lu, u_corner + 0.002
        else:
            u0, u1 = u_corner - 0.028, u_corner - 0.004
            u_ret0, u_ret1 = u_corner - 0.002, u_corner + lu
        if sv > 0:
            v0, v1 = v_corner + 0.004, v_corner + 0.028
            v_ret0, v_ret1 = v_corner - lv, v_corner + 0.002
        else:
            v0, v1 = v_corner - 0.028, v_corner - 0.004
            v_ret0, v_ret1 = v_corner - 0.002, v_corner + lv
        # Two crisp non-overlapping stone cap plates wrapping the corner
        mb.add_box_uv(u0, u1, min(v_ret0, v_ret1), max(v_ret0, v_ret1), z, zt, "limestone_coursed")
        mb.add_box_uv(min(u_ret0, u_ret1), max(u_ret0, u_ret1), v0, v1, z, zt, "limestone_coursed")
        z += step
        course += 1


def _add_gable_roof_ns(
    mb: MeshBuilder,
    u_min: float,
    u_max: float,
    v0: float,
    v1: float,
    z_eave: float,
    z_ridge: float,
    overhang_u: float = 0.36,
    overhang_v_neg: float = 0.32,
    overhang_v_pos: float = 0.32,
    thick: float = 0.22,
    east_clip_bands: list[tuple[float, float, float]] = (),
    west_clip_bands: list[tuple[float, float, float]] = (),
) -> None:
    """Steep matte weathered grey slate N-S gable roof with optional clean valley clips along East/West slopes."""
    uc = 0.5 * (u_min + u_max)
    half = 0.5 * (u_max - u_min)
    slope = (z_ridge - z_eave) / half
    ua = u_min - overhang_u
    ub = u_max + overhang_u
    za = z_eave - overhang_u * slope
    va = v0 - overhang_v_neg
    vb = v1 + overhang_v_pos

    # West slope prism (optionally valley-clipped so intersecting Central Link ceilings stay 100% slate-free!)
    if west_clip_bands:
        for b0, b1, u_stop in west_clip_bands:
            z_stop = z_ridge - (uc - u_stop) * slope
            wp = [(u_stop, z_stop), (uc - 0.003, z_ridge), (uc - 0.003, z_ridge + thick), (u_stop, z_stop + thick)]
            mb.add_prism_uz(wp, b0, b1, "slate_roof")
            if u_stop <= u_min - 0.05:
                mb.add_box_uv(u_stop - 0.09, u_stop - 0.005, b0 + 0.02, b1 - 0.02, z_stop - 0.04, z_stop + 0.08, "copper_dark")
    else:
        w_poly = [(ua, za), (uc - 0.003, z_ridge), (uc - 0.003, z_ridge + thick), (ua, za + thick)]
        mb.add_prism_uz(w_poly, va, vb, "slate_roof")
        mb.add_box_uv(ua - 0.09, ua - 0.005, va + 0.02, vb - 0.02, za - 0.04, za + 0.08, "copper_dark")

    # East slope prism: support clean valley clips so intersecting East Wing interiors are 100% roof-free!
    if east_clip_bands:
        for b0, b1, u_stop in east_clip_bands:
            z_stop = z_ridge - (u_stop - uc) * slope
            ep = [(uc + 0.003, z_ridge), (u_stop, z_stop), (u_stop, z_stop + thick), (uc + 0.003, z_ridge + thick)]
            mb.add_prism_uz(ep, b0, b1, "slate_roof")
            if u_stop >= u_max:
                mb.add_box_uv(u_stop + 0.005, u_stop + 0.09, b0 + 0.02, b1 - 0.02, z_stop - 0.04, z_stop + 0.08, "copper_dark")
    else:
        e_poly = [(uc + 0.003, z_ridge), (ub, za), (ub, za + thick), (uc + 0.003, z_ridge + thick)]
        mb.add_prism_uz(e_poly, va, vb, "slate_roof")
        mb.add_box_uv(ub + 0.005, ub + 0.09, va + 0.02, vb - 0.02, za - 0.04, za + 0.08, "copper_dark")

    mb.add_box_uv(uc - 0.09, uc + 0.09, va, vb, z_ridge + thick + 0.004, z_ridge + thick + 0.095, "copper_dark")


def _add_gable_roof_ew(
    mb: MeshBuilder,
    u0: float,
    u1: float,
    v_min: float,
    v_max: float,
    z_eave: float,
    z_ridge: float,
    overhang_v_neg: float = 0.36,
    overhang_v_pos: float = 0.36,
    overhang_u_neg: float = 0.32,
    overhang_u_pos: float = 0.32,
    thick: float = 0.22,
    north_dormer_cuts: list[tuple[float, float]] = (),
    south_u_max_clip: float | None = None,
) -> None:
    """Steep matte weathered grey slate E-W gable roof with sealed dormer aprons & clean wing valley clips."""
    vc = 0.5 * (v_min + v_max)
    half = 0.5 * (v_max - v_min)
    slope = (z_ridge - z_eave) / half
    va = v_min - overhang_v_neg
    vb = v_max + overhang_v_pos
    za_s = z_eave - overhang_v_neg * slope
    za_n = z_eave - overhang_v_pos * slope
    ua = u0 - overhang_u_neg
    ub = u1 + overhang_u_pos

    # South slope: if clipped at south_u_max_clip, keep lower eave strictly outside Connector/Kitchenette
    # while completing the upper roof triangle (v >= 1.85, z >= 6.31 m > 2F ceiling) cleanly to ub!
    if south_u_max_clip is not None:
        s_ub = south_u_max_clip
        v_split = 1.85
        z_split = z_eave + (v_split - v_min) * slope
        s_poly = [(va, za_s), (vc - 0.003, z_ridge), (vc - 0.003, z_ridge + thick), (va, za_s + thick)]
        mb.add_prism_vz(s_poly, ua, s_ub, "slate_roof")
        s_upper = [(v_split, z_split), (vc - 0.003, z_ridge), (vc - 0.003, z_ridge + thick), (v_split, z_split + thick)]
        mb.add_prism_vz(s_upper, s_ub + 0.004, ub, "slate_roof")
        if overhang_v_neg > 0.05:
            mb.add_box_uv(ua + 0.02, s_ub - 0.02, va - 0.09, va - 0.005, za_s - 0.04, za_s + 0.08, "copper_dark")
    else:
        s_poly = [(va, za_s), (vc - 0.003, z_ridge), (vc - 0.003, z_ridge + thick), (va, za_s + thick)]
        mb.add_prism_vz(s_poly, ua, ub, "slate_roof")
        if overhang_v_neg > 0.05:
            mb.add_box_uv(ua + 0.02, ub - 0.02, va - 0.09, va - 0.005, za_s - 0.04, za_s + 0.08, "copper_dark")

    # North slope: SEALED lower eave apron UNDERNEATH both dormers (zero rectangular hole!) + upper slope behind dormers!
    if north_dormer_cuts:
        v_cut_low = 6.32   # Behind dormer back wall
        v_cut_high = 8.24  # Directly beneath dormer front sill (z = 4.09 m)!
        z_cut_low = z_eave + (v_max - v_cut_low) * slope
        z_cut_high = z_eave + (v_max - v_cut_high) * slope
        n_full = [(vc + 0.003, z_ridge), (vb, za_n), (vb, za_n + thick), (vc + 0.003, z_ridge + thick)]
        n_upper = [(vc + 0.003, z_ridge), (v_cut_low, z_cut_low), (v_cut_low, z_cut_low + thick), (vc + 0.003, z_ridge + thick)]
        n_apron = [(v_cut_high, z_cut_high), (vb, za_n), (vb, za_n + thick), (v_cut_high, z_cut_high + thick)]
        cur = ua
        for du0, du1 in sorted(north_dormer_cuts):
            if du0 > cur + 0.02:
                mb.add_prism_vz(n_full, cur, du0 - 0.004, "slate_roof")
            mb.add_prism_vz(n_upper, du0, du1, "slate_roof")
            mb.add_prism_vz(n_apron, du0, du1, "slate_roof")
            cur = du1 + 0.004
        if cur < ub - 0.02:
            mb.add_prism_vz(n_full, cur, ub, "slate_roof")
    else:
        n_poly = [(vc + 0.003, z_ridge), (vb, za_n), (vb, za_n + thick), (vc + 0.003, z_ridge + thick)]
        mb.add_prism_vz(n_poly, ua, ub, "slate_roof")

    mb.add_box_uv(ua, ub, vc - 0.09, vc + 0.09, z_ridge + thick + 0.004, z_ridge + thick + 0.095, "copper_dark")
    if overhang_v_pos > 0.05:
        mb.add_box_uv(ua + 0.02, ub - 0.02, vb + 0.005, vb + 0.09, za_n - 0.04, za_n + 0.08, "copper_dark")


def _add_gable_wall_ns(
    mb_ext: MeshBuilder,
    mb_int: MeshBuilder,
    v_ext: float,
    out_sign: int,
    u_min: float,
    u_max: float,
    z_base: float,
    z_peak: float,
    ext_mat: str,
    openings: list[tuple[float, float, float, float]] = (),
    int_mat: str = "plaster_warm",
) -> None:
    """Triangular gable end wall with clean upper siding/masonry, rectangular 2F window band, and interior liner."""
    uc = 0.5 * (u_min + u_max)
    half = 0.5 * (u_max - u_min)
    slope = (z_peak - z_base) / half

    if openings:
        z_cut = max(op[3] for op in openings) + 0.38  # Strictly above 2F ceiling zc=5.82 -> ZERO ceiling gap slit!
        inset = (z_cut - z_base) / slope
        u_l_cut = u_min + inset
        u_r_cut = u_max - inset
        # Center rectangular band between u_l_cut and u_r_cut with window openings
        add_wall_with_openings_uv(
            mb_ext, mb_int, "v", v_ext, out_sign, u_l_cut, u_r_cut, z_base, z_cut, openings, ext_mat, int_mat=int_mat
        )
        # Left & right triangular spandrel wings flanking the window band (exterior cladding only; attic behind!)
        ea = min(v_ext, v_ext - out_sign * 0.14)
        eb = max(v_ext, v_ext - out_sign * 0.14)
        mb_ext.add_prism_uz([(u_min, z_base), (u_l_cut - 0.003, z_base), (u_l_cut - 0.003, z_cut)], ea, eb, ext_mat)
        mb_ext.add_prism_uz([(u_r_cut + 0.003, z_base), (u_max, z_base), (u_r_cut + 0.003, z_cut)], ea, eb, ext_mat)
        # Upper pure gable triangle above z_cut
        mb_ext.add_prism_uz([(u_l_cut, z_cut + 0.003), (u_r_cut, z_cut + 0.003), (uc, z_peak)], ea, eb, ext_mat)
    else:
        ea = min(v_ext, v_ext - out_sign * 0.14)
        eb = max(v_ext, v_ext - out_sign * 0.14)
        mb_ext.add_prism_uz([(u_min, z_base), (u_max, z_base), (uc, z_peak)], ea, eb, ext_mat)


def _add_gable_wall_ew(
    mb_ext: MeshBuilder,
    mb_int: MeshBuilder,
    u_ext: float,
    out_sign: int,
    v_min: float,
    v_max: float,
    z_base: float,
    z_peak: float,
    ext_mat: str,
    openings: list[tuple[float, float, float, float]] = (),
    int_mat: str = "plaster_warm",
) -> None:
    """Triangular E-W gable end wall (normal +/- u) with clean 2F window band + upper gable triangle."""
    vc = 0.5 * (v_min + v_max)
    half = 0.5 * (v_max - v_min)
    slope = (z_peak - z_base) / half
    ea = min(u_ext, u_ext - out_sign * 0.14)
    eb = max(u_ext, u_ext - out_sign * 0.14)

    if openings:
        z_cut = max(op[3] for op in openings) + 0.38  # Strictly above 2F ceiling zc=5.82 -> ZERO ceiling gap slit!
        inset = (z_cut - z_base) / slope
        v_l_cut = v_min + inset
        v_r_cut = v_max - inset
        add_wall_with_openings_uv(
            mb_ext, mb_int, "u", u_ext, out_sign, v_l_cut, v_r_cut, z_base, z_cut, openings, ext_mat, int_mat=int_mat
        )
        mb_ext.add_prism_vz([(v_min, z_base), (v_l_cut - 0.003, z_base), (v_l_cut - 0.003, z_cut)], ea, eb, ext_mat)
        mb_ext.add_prism_vz([(v_r_cut + 0.003, z_base), (v_max, z_base), (v_r_cut + 0.003, z_cut)], ea, eb, ext_mat)
        mb_ext.add_prism_vz([(v_l_cut, z_cut + 0.003), (v_r_cut, z_cut + 0.003), (vc, z_peak)], ea, eb, ext_mat)
    else:
        mb_ext.add_prism_vz([(v_min, z_base), (v_max, z_base), (vc, z_peak)], ea, eb, ext_mat)


def _add_chimney(mb: MeshBuilder, u0: float, u1: float, v0: float, v1: float, z_trans: float, z_top: float) -> None:
    """Towering Cotswold Tudor chimney: rough-coursed pale Indiana limestone base + stepped dark brick shaft + crown + flue pots."""
    mb.add_box_uv(u0, u1, v0, v1, -0.06, z_trans, "limestone_coursed")
    # Sloped limestone weather cap collar
    mb.add_box_uv(u0 - 0.035, u1 + 0.035, v0 - 0.035, v1 + 0.035, z_trans + 0.005, z_trans + 0.14, "limestone_trim")
    # Tapered Tudor brick upper shaft
    du = 0.16
    dv = 0.06
    su0, su1 = u0 + du, u1 - du
    sv0, sv1 = v0 + dv, v1 - dv
    mb.add_box_uv(su0, su1, sv0, sv1, z_trans + 0.144, z_top - 0.45, "brick_tudor")
    # Corbeled flared brick chimney crown
    mb.add_box_uv(su0 - 0.05, su1 + 0.05, sv0 - 0.05, sv1 + 0.05, z_top - 0.446, z_top - 0.24, "brick_tudor")
    mb.add_box_uv(su0 - 0.09, su1 + 0.09, sv0 - 0.09, sv1 + 0.09, z_top - 0.236, z_top - 0.10, "limestone_trim")
    # Twin octagonal terracotta flue pots
    cu = 0.5 * (su0 + su1)
    cv = 0.5 * (sv0 + sv1)
    span_u = su1 - su0
    span_v = sv1 - sv0
    if span_u >= span_v:
        for off in (-span_u * 0.24, span_u * 0.24):
            mb.add_cyl_uv(cu + off, cv, z_top - 0.096, z_top + 0.28, 0.14, 0.12, "chimney_flue", segs=8)
    else:
        for off in (-span_v * 0.24, span_v * 0.24):
            mb.add_cyl_uv(cu, cv + off, z_top - 0.096, z_top + 0.28, 0.14, 0.12, "chimney_flue", segs=8)


def _add_north_dormer(mb_ext: MeshBuilder, mb_trim: MeshBuilder, mb_glass: MeshBuilder, mb_int: MeshBuilder, uc: float, v_front: float, z0: float) -> None:
    """Steep slate-roofed gabled North attic dormer on West 1990 wing (clean 0-SAT joints!)."""
    hw = 0.78
    h_wall = 1.65
    z_eave = z0 + h_wall
    z_peak = z_eave + 0.92
    v_back = 6.64  # Strictly behind 2F North knee wall (v=6.60) so zero cheek/notch pokes into 2F Collab Room!
    # Front dormer wall (exterior siding full width; interior plaster cleanly between cheek liners -> 0 SAT!)
    w_op = [(uc - 0.54, uc + 0.54, z0 + 0.22, z0 + 1.44)]
    add_wall_with_openings_uv(mb_ext, mb_int, "v", v_front, +1, uc - hw, uc + hw, z0, z_eave, w_op, "wood_lap_dark", "", wall_thick=0.20, ext_thick=0.12)
    add_wall_with_openings_uv(mb_int, mb_int, "v", v_front - 0.126, +1, uc - hw + 0.204, uc + hw - 0.204, z0 + 0.004, z_eave - 0.004, w_op, "plaster_warm", "", wall_thick=0.074, ext_thick=0.074)
    add_tudor_window_uv(mb_trim, mb_glass, mb_int, "v", v_front, +1, uc - 0.54, uc + 0.54, z0 + 0.22, z0 + 1.44, cols=2, rows=3)
    # Dormer gable triangle & side cheeks (strictly clear of front siding & plaster!)
    mb_ext.add_prism_uz([(uc - hw, z_eave + 0.004), (uc + hw, z_eave + 0.004), (uc, z_peak)], v_front - 0.12, v_front, "wood_lap_dark")
    mb_ext.add_box_uv(uc - hw, uc - hw + 0.12, v_back, v_front - 0.128, z0, z_eave, "wood_lap_dark")
    mb_ext.add_box_uv(uc + hw - 0.12, uc + hw, v_back, v_front - 0.128, z0, z_eave, "wood_lap_dark")
    mb_int.add_box_uv(uc - hw + 0.126, uc - hw + 0.20, v_back, v_front - 0.128, z0 + 0.004, z_eave - 0.004, "plaster_warm")
    mb_int.add_box_uv(uc + hw - 0.20, uc + hw - 0.126, v_back, v_front - 0.128, z0 + 0.004, z_eave - 0.004, "plaster_warm")
    # Dormer sill bench & ceiling soffit
    mb_int.add_box_uv(uc - hw + 0.204, uc + hw - 0.204, v_back, v_front - 0.205, z0 - 0.01, z0 + 0.04, "walnut_trim")
    mb_int.add_box_uv(uc - hw + 0.204, uc + hw - 0.204, v_back, v_front - 0.205, z_eave - 0.04, z_eave - 0.006, "ceiling_white")
    # Steep dormer slate roof (overhang_v_neg=0.0 so ZERO dormer eave pokes inside 2F Collab Room!)
    _add_gable_roof_ns(mb_ext, uc - hw, uc + hw, v_back, v_front, z_eave, z_peak, overhang_u=0.18, overhang_v_neg=0.0, overhang_v_pos=0.22, thick=0.14)


def build_exterior(mb_ext: MeshBuilder, mb_trim: MeshBuilder, mb_glass: MeshBuilder, mb_int: MeshBuilder) -> None:
    """Build exact 40-vertex FID 295 3-wing Schowe House exterior + inner wall liners (0 raw brick indoors!)."""
    z_f1 = 0.25
    z_eave = 3.55

    # =========================================================================
    # 0. FOUNDATION PLINTH (coursed pale limestone water table z = -0.06..0.245, non-overlapping & clear of site Z=0.0!)
    # =========================================================================
    mb_ext.add_box_uv(-9.48, 0.58, -0.16, 8.66, -0.06, 0.245, "limestone_coursed")       # West Wing
    mb_ext.add_box_uv(-8.76, -4.18, -2.72, -0.165, -0.06, 0.245, "limestone_coursed")    # West South Bay
    mb_ext.add_box_uv(-1.16, 7.97, -10.53, -0.165, -0.06, 0.245, "limestone_coursed")    # South Cross-Wing
    mb_ext.add_box_uv(0.585, 5.415, -0.16, 3.04, -0.06, 0.245, "limestone_coursed")      # Central Connector
    mb_ext.add_box_uv(5.42, 10.12, 0.16, 7.47, -0.06, 0.245, "limestone_coursed")        # NE Main Wing
    mb_ext.add_box_uv(7.975, 11.24, -7.63, 0.155, -0.06, 0.245, "limestone_coursed")     # East NW Ave Wing

    # =========================================================================
    # 1. WEST 1990 WING (u ∈ [-9.45, +0.55], v ∈ [-0.13, +8.63], ridge 9.65 m)
    # =========================================================================
    # West End Wall (u = -9.45, out -u): split cleanly at v=2.85 (subway_tile in 1F restroom, plaster in office!)
    add_wall_with_openings_uv(mb_ext, mb_int, "u", -9.45, -1, -0.13, 2.85, z_f1, z_eave, [(0.85, 2.05, 1.35, 2.60)], "brick_tudor", "subway_tile")
    add_wall_with_openings_uv(mb_ext, mb_int, "u", -9.45, -1, 2.854, 8.63, z_f1, z_eave, [(3.40, 5.10, 0.95, 2.65), (6.05, 7.65, 0.95, 2.65)], "brick_tudor", "plaster_warm")
    add_tudor_window_uv(mb_trim, mb_glass, mb_int, "u", -9.45, -1, 0.85, 2.05, 1.35, 2.60, cols=2, rows=2, glass_mat="glass_frosted")
    add_tudor_window_uv(mb_trim, mb_glass, mb_int, "u", -9.45, -1, 3.40, 5.10, 0.95, 2.65, cols=3, rows=3)
    add_tudor_window_uv(mb_trim, mb_glass, mb_int, "u", -9.45, -1, 6.05, 7.65, 0.95, 2.65, cols=3, rows=3)
    # 2F West Dark Chocolate-Brown Wood-Lap Gable Wall (matches gsv_06!)
    w_ops_f2 = [(2.10, 3.20, 4.35, 5.55), (4.65, 6.15, 4.20, 5.55)]
    _add_gable_wall_ew(mb_ext, mb_int, -9.45, -1, -0.13, 8.63, z_eave + 0.004, 9.65, "wood_lap_dark", w_ops_f2, "plaster_warm")
    add_tudor_window_uv(mb_trim, mb_glass, mb_int, "u", -9.45, -1, 2.10, 3.20, 4.35, 5.55, cols=2, rows=2, glass_mat="glass_frosted")
    add_tudor_window_uv(mb_trim, mb_glass, mb_int, "u", -9.45, -1, 4.65, 6.15, 4.20, 5.55, cols=3, rows=3)

    # North Wall of West Wing (v = +8.63, out +v): twin dark-brown carriage doors + 1F office windows
    nw_ops = [(-3.65, -2.05, 0.95, 2.65), (-1.55, -0.05, 0.95, 2.65)]
    add_wall_with_openings_uv(mb_ext, mb_int, "v", 8.63, +1, -9.20, 0.55, z_f1, z_eave, nw_ops, "brick_tudor", "plaster_warm")
    for op in nw_ops:
        add_tudor_window_uv(mb_trim, mb_glass, mb_int, "v", 8.63, +1, op[0], op[1], op[2], op[3], cols=3, rows=3)
    # Articulated Tudor Carriage-House Garage Doors on NW end (recessed panels, rails/stiles, strap hinges & dark smoked glass!)
    for gd_u0 in (-8.55, -6.25):
        gd_u1 = gd_u0 + 2.05
        mb_trim.add_box_uv(gd_u0, gd_u1, 8.634, 8.668, z_f1, 2.58, "garage_brown")
        mb_trim.add_box_uv(gd_u0 - 0.08, gd_u1 + 0.08, 8.636, 8.705, 2.584, 2.74, "limestone_trim")
        mb_trim.add_box_uv(gd_u0, gd_u0 + 0.09, 8.672, 8.698, z_f1, 2.576, "bronze_frame")
        mb_trim.add_box_uv(gd_u1 - 0.09, gd_u1, 8.672, 8.698, z_f1, 2.576, "bronze_frame")
        mid_g = 0.5 * (gd_u0 + gd_u1)
        mb_trim.add_box_uv(mid_g - 0.04, mid_g + 0.04, 8.672, 8.698, z_f1, 1.096, "bronze_frame")
        mb_trim.add_box_uv(mid_g - 0.04, mid_g + 0.04, 8.672, 8.698, 1.184, 1.936, "bronze_frame")
        mb_trim.add_box_uv(gd_u0 + 0.094, gd_u1 - 0.094, 8.672, 8.698, 1.94, 2.04, "bronze_frame")
        mb_trim.add_box_uv(gd_u0 + 0.094, gd_u1 - 0.094, 8.672, 8.698, 1.10, 1.18, "bronze_frame")
        for lp0, lp1 in ((gd_u0 + 0.14, mid_g - 0.08), (mid_g + 0.08, gd_u1 - 0.14)):
            mb_trim.add_box_uv(lp0, lp1, 8.672, 8.686, 0.36, 1.06, "garage_panel")
            mb_trim.add_box_uv(lp0, lp1, 8.672, 8.686, 1.22, 1.90, "garage_panel")
        for hz in (0.65, 1.65):
            mb_trim.add_box_uv(gd_u0 + 0.094, gd_u0 + 0.42, 8.690, 8.706, hz, hz + 0.045, "sign_black")
            mb_trim.add_box_uv(gd_u1 - 0.42, gd_u1 - 0.094, 8.690, 8.706, hz, hz + 0.045, "sign_black")
        mb_trim.add_box_uv(mid_g - 0.12, mid_g - 0.08, 8.690, 8.712, 1.32, 1.48, "sign_black")
        mb_trim.add_box_uv(mid_g + 0.08, mid_g + 0.12, 8.690, 8.712, 1.32, 1.48, "sign_black")
        for k in range(4):
            pu0 = gd_u0 + 0.11 + k * 0.46
            mb_trim.add_box_uv(pu0, pu0 + 0.40, 8.672, 8.696, 2.06, 2.50, "bronze_frame")
            mb_trim.add_box_uv(pu0 + 0.035, pu0 + 0.365, 8.698, 8.706, 2.095, 2.465, "garage_glass")

    # East Return of West Wing (u = +0.55, out +u, v ∈ [+2.90, +8.38])
    we_ops = [(3.85, 5.45, 0.95, 2.65), (6.15, 7.65, 0.95, 2.65)]
    add_wall_with_openings_uv(mb_ext, mb_int, "u", 0.55, +1, 2.90, 8.38, z_f1, z_eave, we_ops, "brick_tudor", "plaster_warm")
    for op in we_ops:
        add_tudor_window_uv(mb_trim, mb_glass, mb_int, "u", 0.55, +1, op[0], op[1], op[2], op[3], cols=3, rows=3)
    _add_gable_wall_ew(mb_ext, mb_int, 0.55, +1, -0.13, 8.63, z_eave + 0.004, 9.65, "wood_lap_dark", [], "")

    # South Wall of West Wing (v = -0.13, out -v, u ∈ [-9.20, -1.14]): opening into South bay alcove!
    ws_ops = [(-7.85, -5.05, z_f1, 2.75), (-3.75, -1.75, 0.95, 2.65)]
    add_wall_with_openings_uv(mb_ext, mb_int, "v", -0.13, -1, -9.20, -1.14, z_f1, z_eave, ws_ops, "brick_tudor", "plaster_warm")
    add_tudor_window_uv(mb_trim, mb_glass, mb_int, "v", -0.13, -1, -3.75, -1.75, 0.95, 2.65, cols=3, rows=3)

    # 1-Story West Wing South Bay Projection (V36..V39: u ∈ [-8.73, -4.20], v ∈ [-2.69, -0.14])
    sb_s = [(-7.85, -5.05, 0.95, 2.65)]
    add_wall_with_openings_uv(mb_ext, mb_int, "v", -2.69, -1, -8.73, -4.20, z_f1, 3.25, sb_s, "brick_tudor", "plaster_warm")
    add_tudor_window_uv(mb_trim, mb_glass, mb_int, "v", -2.69, -1, -7.85, -5.05, 0.95, 2.65, cols=4, rows=3)
    add_wall_with_openings_uv(mb_ext, mb_int, "u", -8.73, -1, -2.44, -0.15, z_f1, 3.25, [(-1.95, -0.75, 0.95, 2.65)], "brick_tudor", "plaster_warm")
    add_tudor_window_uv(mb_trim, mb_glass, mb_int, "u", -8.73, -1, -1.95, -0.75, 0.95, 2.65, cols=2, rows=3)
    add_wall_with_openings_uv(mb_ext, mb_int, "u", -4.20, +1, -2.44, -0.15, z_f1, 3.25, [(-1.95, -0.75, 0.95, 2.65)], "brick_tudor", "plaster_warm")
    add_tudor_window_uv(mb_trim, mb_glass, mb_int, "u", -4.20, +1, -1.95, -0.75, 0.95, 2.65, cols=2, rows=3)
    mb_ext.add_prism_vz([(-2.98, 3.12), (-0.14, 4.65), (-0.14, 4.82), (-2.98, 3.28)], -8.98, -3.95, "slate_roof")

    # West Wing Main Steep E-W Slate Roof (sealed lower dormer aprons + clean split South slope -> ZERO gap in 06_ext, ZERO spur in 01/07!)
    _add_gable_roof_ew(
        mb_ext, -9.45, 0.55, -0.13, 8.63, z_eave, 9.65,
        overhang_v_neg=0.36, overhang_v_pos=0.38, overhang_u_neg=0.36, overhang_u_pos=0.36,
        north_dormer_cuts=[(-7.44, -5.86), (-3.14, -1.56)],
        south_u_max_clip=0.30,
    )
    _add_north_dormer(mb_ext, mb_trim, mb_glass, mb_int, -6.65, 8.25, 4.30)
    _add_north_dormer(mb_ext, mb_trim, mb_glass, mb_int, -2.35, 8.25, 4.30)

    # =========================================================================
    # 2. CENTRAL CONNECTOR & HISTORIC NE LIMESTONE ENTRY PORTAL
    # =========================================================================
    cn_ops = [(1.35, 3.55, 0.95, 2.65)]
    add_wall_with_openings_uv(mb_ext, mb_int, "v", 2.90, +1, 0.56, 5.41, z_f1, z_eave, cn_ops, "brick_tudor", "plaster_warm")
    add_tudor_window_uv(mb_trim, mb_glass, mb_int, "v", 2.90, +1, 1.35, 3.55, 0.95, 2.65, cols=4, rows=3)
    add_wall_with_openings_uv(mb_ext, mb_int, "v", 2.90, +1, 0.56, 5.41, z_eave + 0.004, 5.82, [(1.65, 3.25, 4.15, 5.35)], "wood_lap_dark", "plaster_warm")
    add_tudor_window_uv(mb_trim, mb_glass, mb_int, "v", 2.90, +1, 1.65, 3.25, 4.15, 5.35, cols=3, rows=2)
    # Seal inside brick re-entrant corner (u=5.42, v=2.90) w/ authentic Tudor copper downspout + corner masonry closer!
    mb_trim.add_box_uv(5.335, 5.415, 2.904, 2.984, z_f1, 5.82, "copper_dark")
    mb_ext.add_box_uv(5.412, 5.426, 2.898, 2.918, z_f1, 5.82, "brick_tudor")
    # West closure wall of Central Kitchenette (sealing v ∈ [-2.455, +0.115], strictly clear of v=-2.52 partition!)
    add_wall_with_openings_uv(mb_ext, mb_int, "u", 0.13, -1, -2.455, 0.115, z_f1, z_eave, [], "brick_tudor", "plaster_warm", wall_thick=0.22, ext_thick=0.12)
    # Connector slate roof strictly above 2F Central Link ceiling (z = 5.82..7.35 -> 0 roof visible in 19_int!)
    mb_ext.add_prism_vz([(0.15, 7.35), (3.25, 5.80), (3.25, 5.98), (0.15, 7.53)], 0.56, 5.41, "slate_roof")
    mb_ext.add_prism_uz([(0.56, 7.35), (5.41, 7.35), (3.405, 9.75)], 0.156, 0.30, "wood_lap_cedar")

    # =========================================================================
    # 3. NORTH-EAST HISTORIC 1929 FRONT-GABLE WING (u ∈ [+5.42, +10.09], v ∈ [+0.15, +7.44])
    # =========================================================================
    z_ne_eave = 5.88  # Strictly ABOVE 2F NE Gallery ceiling (5.82 m) so ZERO dark slate shows inside 19!
    ne_n_f1 = [(6.20, 7.55, 0.95, 2.70), (8.05, 9.30, 0.95, 2.70)]
    ne_n_f2 = [(6.35, 7.55, 4.05, 5.35), (8.00, 9.20, 4.05, 5.35)]
    add_wall_with_openings_uv(mb_ext, mb_int, "v", 7.44, +1, 5.42, 10.09, z_f1, z_eave, ne_n_f1, "brick_tudor", "plaster_warm")
    add_wall_with_openings_uv(mb_ext, mb_int, "v", 7.44, +1, 5.42, 10.09, z_eave + 0.004, z_ne_eave, ne_n_f2, "brick_tudor", "plaster_warm")
    for op in ne_n_f1 + ne_n_f2:
        add_tudor_window_uv(mb_trim, mb_glass, mb_int, "v", 7.44, +1, op[0], op[1], op[2], op[3], cols=2, rows=3)
    _add_gable_wall_ns(mb_ext, mb_int, 7.44, +1, 5.42, 10.09, z_ne_eave + 0.004, 9.30, "brick_tudor", [], "")
    mb_trim.add_box_uv(7.45, 8.05, 7.445, 7.50, 6.85, 7.55, "limestone_trim")

    # West Wall of NE Wing (u = +5.42, out -u, v ∈ [+2.92, +7.19]): GRAND ARCHED LIMESTONE ENTRY PORTAL!
    add_wall_with_openings_uv(mb_ext, mb_int, "u", 5.42, -1, 2.92, 7.19, z_f1, z_eave, [(4.65, 6.35, z_f1, 2.75)], "brick_tudor", "plaster_warm")
    add_wall_with_openings_uv(mb_ext, mb_int, "u", 5.42, -1, 2.92, 7.19, z_eave + 0.004, z_ne_eave, [(4.85, 6.15, 4.05, 5.35)], "brick_tudor", "plaster_warm")
    add_tudor_window_uv(mb_trim, mb_glass, mb_int, "u", 5.42, -1, 4.85, 6.15, 4.05, 5.35, cols=2, rows=3)
    mb_ext.add_box_uv(3.85, 5.41, 4.15, 6.95, -0.06, 0.245, "limestone_coursed")
    mb_ext.add_box_uv(3.35, 3.845, 4.45, 6.65, -0.06, 0.13, "limestone_trim")
    mb_ext.add_box_uv(5.16, 5.41, 4.25, 4.64, z_f1, 2.756, "limestone_coursed")
    mb_ext.add_box_uv(5.16, 5.41, 6.36, 6.75, z_f1, 2.756, "limestone_coursed")
    mb_ext.add_box_uv(5.12, 5.41, 4.18, 6.82, 2.76, 3.35, "limestone_coursed")
    mb_trim.add_box_uv(5.06, 5.41, 4.12, 6.88, 3.354, 3.52, "limestone_trim")
    # Sealed Tudor Oak & Glass Front Entrance Assembly (paneled oak door + sidelight kick-panels + glazed 4-pane transom!)
    mb_trim.add_box_uv(5.22, 5.40, 5.02, 5.98, z_f1 + 0.005, 2.38, "door_oak")
    mb_trim.add_box_uv(5.195, 5.218, 5.14, 5.86, 0.45, 1.15, "walnut_trim")      # Lower raised oak panel
    mb_trim.add_box_uv(5.195, 5.218, 5.14, 5.86, 1.32, 2.22, "bronze_frame")     # Upper door glazing frame
    mb_trim.add_box_uv(5.18, 5.218, 5.10, 5.16, 1.12, 1.44, "brass_metal")       # Brass door pull
    # Sidelight solid oak kick-panels (z = 0.25..0.55) & mullion stiles sealing full opening cleanly!
    mb_trim.add_box_uv(5.22, 5.41, 4.65, 5.015, z_f1 + 0.005, 0.545, "door_oak")
    mb_trim.add_box_uv(5.22, 5.41, 5.985, 6.35, z_f1 + 0.005, 0.545, "door_oak")
    mb_trim.add_box_uv(5.22, 5.41, 4.65, 6.35, 2.385, 2.435, "door_oak")         # Horizontal transom bar
    # Glazed sidelights & 4-pane glazed transom (built cleanly without overlapping sills/casings -> 0 SAT!)
    for sv0, sv1 in ((4.68, 5.00), (6.00, 6.32)):
        mb_trim.add_box_uv(5.22, 5.41, sv0, sv0 + 0.035, 0.55, 2.38, "bronze_frame")
        mb_trim.add_box_uv(5.22, 5.41, sv1 - 0.035, sv1, 0.55, 2.38, "bronze_frame")
        for r in range(1, 4):
            zr = 0.55 + (2.38 - 0.55) * r / 4.0
            mb_trim.add_box_uv(5.32, 5.36, sv0 + 0.038, sv1 - 0.038, zr - 0.012, zr + 0.012, "bronze_frame")
        mb_glass.add_glass_quad_uv(5.375, 0.5 * (sv0 + sv1), 0.5 * (0.55 + 2.38), (sv1 - sv0) - 0.08, (2.38 - 0.55) - 0.02, "-u", "glass_arch")
    # 4-pane glazed upper transom (z = 2.44..2.74)
    mb_trim.add_box_uv(5.22, 5.41, 4.66, 6.34, 2.71, 2.745, "bronze_frame")
    for k in range(5):
        mv = 4.66 + (6.34 - 4.66) * k / 4.0
        mb_trim.add_box_uv(5.32, 5.36, mv - 0.016, mv + 0.016, 2.44, 2.706, "bronze_frame")
    mb_glass.add_glass_quad_uv(5.375, 5.50, 2.575, 1.62, 0.26, "-u", "glass_arch")
    # Interior walnut perimeter door casing & full-depth jamb liners sealing ALL exterior brick inside Foyer doorway!
    mb_int.add_box_uv(5.664, 5.70, 4.56, 4.645, z_f1, 2.75, "walnut_trim")
    mb_int.add_box_uv(5.664, 5.70, 6.355, 6.44, z_f1, 2.75, "walnut_trim")
    mb_int.add_box_uv(5.664, 5.70, 4.56, 6.44, 2.754, 2.84, "walnut_trim")
    mb_int.add_box_uv(5.416, 5.656, 4.652, 4.676, z_f1 + 0.004, 2.742, "walnut_trim")
    mb_int.add_box_uv(5.416, 5.656, 6.324, 6.348, z_f1 + 0.004, 2.742, "walnut_trim")
    mb_int.add_box_uv(5.416, 5.656, 4.678, 6.322, 2.724, 2.746, "walnut_trim")
    for lv in (4.42, 6.58):
        mb_trim.add_box_uv(5.00, 5.15, lv - 0.10, lv + 0.10, 2.15, 2.52, "bronze_frame")
        mb_trim.add_box_uv(5.03, 5.12, lv - 0.07, lv + 0.07, 2.20, 2.46, "lamp_shade")

    # East Wall of NE Wing (u = +10.09, out +u, v ∈ [+0.16, +7.19])
    ne_e_f1 = [(1.55, 3.15, 0.95, 2.70), (4.35, 5.95, 0.95, 2.70)]
    ne_e_f2 = [(1.75, 3.05, 4.05, 5.35), (4.45, 5.75, 4.05, 5.35)]
    add_wall_with_openings_uv(mb_ext, mb_int, "u", 10.09, +1, 0.16, 7.19, z_f1, z_eave, ne_e_f1, "brick_tudor", "plaster_warm")
    add_wall_with_openings_uv(mb_ext, mb_int, "u", 10.09, +1, 0.16, 7.19, z_eave + 0.004, z_ne_eave, ne_e_f2, "brick_tudor", "plaster_warm")
    for op in ne_e_f1 + ne_e_f2:
        add_tudor_window_uv(mb_trim, mb_glass, mb_int, "u", 10.09, +1, op[0], op[1], op[2], op[3], cols=2, rows=3)

    # NE Front-Gable Roof: West overhang clipped at u=5.42 over Central Link (v<2.90) so ZERO dark slate enters 19_int!
    _add_gable_roof_ns(
        mb_ext, 5.42, 10.09, -1.85, 7.44, z_ne_eave, 9.30,
        overhang_u=0.34, overhang_v_neg=0.0, overhang_v_pos=0.36,
        west_clip_bands=[(-1.85, 2.895, 5.42), (2.90, 7.80, 5.08)],
    )
    mb_ext.add_prism_uz([(5.42, z_ne_eave + 0.004), (10.09, z_ne_eave + 0.004), (7.755, 9.30)], -1.84, -1.70, "wood_lap_cedar")
    mb_ext.add_box_uv(4.65, 10.15, -2.30, 0.145, 6.02, 6.18, "slate_roof")

    # =========================================================================
    # 4. EAST NORTHWESTERN AVE WING (u ∈ [+7.94, +11.21], v ∈ [-7.60, +0.15], ridge 9.30 m)
    # =========================================================================
    z_e_eave = 3.85
    ee_f1 = [(-6.35, -4.45, 0.95, 2.75), (-3.85, -1.95, 0.95, 2.75)]
    add_wall_with_openings_uv(mb_ext, mb_int, "u", 11.21, +1, -7.60, 0.15, z_f1, z_e_eave, ee_f1, "brick_tudor", "plaster_warm")
    for op in ee_f1:
        add_tudor_window_uv(mb_trim, mb_glass, mb_int, "u", 11.21, +1, op[0], op[1], op[2], op[3], cols=3, rows=3)
    mb_ext.add_box_uv(11.244, 11.514, -0.43, 0.15, -0.056, z_e_eave - 0.004, "limestone_coursed")
    mb_ext.add_box_uv(11.244, 11.514, -7.59, -7.01, -0.056, z_e_eave - 0.004, "limestone_coursed")
    ee_f2 = [(-4.80, -2.65, 4.25, 5.55)]
    _add_gable_wall_ew(mb_ext, mb_int, 11.21, +1, -7.60, 0.15, z_e_eave + 0.004, 9.30, "wood_lap_cedar", ee_f2, "plaster_warm")
    add_tudor_window_uv(mb_trim, mb_glass, mb_int, "u", 11.21, +1, -4.80, -2.65, 4.25, 5.55, cols=3, rows=3)
    add_wall_with_openings_uv(mb_ext, mb_int, "v", 0.15, +1, 9.86, 10.96, z_f1, z_e_eave, [], "brick_tudor", "plaster_warm")
    mb_ext.add_box_uv(10.095, 11.06, -0.15, 0.138, z_e_eave + 0.010, z_ne_eave - 0.010, "brick_tudor")
    add_wall_with_openings_uv(mb_ext, mb_int, "v", -7.60, -1, 7.95, 10.96, z_f1, z_e_eave, [(8.55, 10.35, 0.95, 2.70)], "brick_tudor", "plaster_warm")
    add_tudor_window_uv(mb_trim, mb_glass, mb_int, "v", -7.60, -1, 8.55, 10.35, 0.95, 2.70, cols=3, rows=3)
    # East Wing Roof split cleanly at u=5.95:
    # - Main span (u >= 5.95) runs full eave-to-ridge (100% outside 2F South Suite!)
    # - Upper valley extension (u ∈ [3.90, 5.946]) stays strictly ABOVE z=6.02 m (100% watertight exterior valley, ZERO slate in 20_int!)
    _add_gable_roof_ew(
        mb_ext, 5.95, 11.21, -7.60, 0.142, z_e_eave, 9.30,
        overhang_v_neg=0.36, overhang_v_pos=0.0, overhang_u_neg=0.0, overhang_u_pos=0.36,
    )
    mb_ext.add_prism_vz([(-6.06, 6.02), (-3.732, 9.30), (-3.732, 9.52), (-6.06, 6.24)], 3.90, 5.946, "slate_roof")
    mb_ext.add_prism_vz([(-3.726, 9.30), (-1.40, 6.02), (-1.40, 6.24), (-3.726, 9.52)], 3.90, 5.946, "slate_roof")
    mb_ext.add_box_uv(3.90, 5.946, -3.819, -3.639, 9.524, 9.615, "copper_dark")
    _add_chimney(mb_ext, 11.26, 11.96, -1.45, -0.50, z_e_eave - 0.006, 10.50)

    # =========================================================================
    # 5. GRAND SOUTH CROSS-WING (u ∈ [-1.13, +7.94], v ∈ [-10.50, -0.13], ridge 9.85 m)
    # =========================================================================
    s_ops_f1 = [(2.65, 5.05, 0.95, 2.75)]
    add_wall_with_openings_uv(mb_ext, mb_int, "v", -10.50, -1, -1.13, 5.65, z_f1, z_eave, s_ops_f1, "brick_tudor", "plaster_warm")
    add_tudor_window_uv(mb_trim, mb_glass, mb_int, "v", -10.50, -1, 2.65, 5.05, 0.95, 2.75, cols=4, rows=3)

    mb_ext.add_box_uv(7.18, 7.94, -10.50, -9.74, z_f1, z_eave, "limestone_coursed")
    mb_ext.add_box_uv(5.655, 7.175, -10.50, -10.26, 2.85, z_eave, "limestone_coursed")
    mb_ext.add_box_uv(5.655, 7.175, -10.256, -10.12, 2.85, 3.32, "limestone_coursed")
    mb_ext.add_box_uv(7.56, 7.94, -9.735, -7.605, 2.85, z_eave, "limestone_coursed")
    mb_ext.add_box_uv(5.66, 7.92, -10.115, -7.62, 3.18, 3.32, "oak_cabinet")
    add_wall_with_openings_uv(mb_ext, mb_int, "v", -7.62, -1, 5.66, 7.92, z_f1, 3.27, [(6.05, 7.45, z_f1, 2.55)], "brick_tudor", "plaster_warm")
    add_tudor_window_uv(mb_trim, mb_glass, mb_int, "v", -7.62, -1, 6.05, 7.45, z_f1 + 0.04, 2.55, cols=2, rows=4)
    add_wall_with_openings_uv(mb_ext, mb_int, "u", 5.65, +1, -10.25, -7.63, z_f1, 3.27, [], "brick_tudor", "plaster_warm")

    s_ops_f2 = [(2.30, 3.80, 4.20, 5.50), (4.25, 5.65, 4.20, 5.50)]
    _add_gable_wall_ns(mb_ext, mb_int, -10.50, -1, -1.13, 7.94, z_eave + 0.004, 9.85, "wood_lap_cedar", s_ops_f2, "plaster_warm")
    add_tudor_window_uv(mb_trim, mb_glass, mb_int, "v", -10.50, -1, 2.30, 3.80, 4.20, 5.50, cols=3, rows=3)
    add_tudor_window_uv(mb_trim, mb_glass, mb_int, "v", -10.50, -1, 4.25, 5.65, 4.20, 5.50, cols=3, rows=3)
    mb_trim.add_box_uv(3.08, 3.72, -10.54, -10.504, 7.55, 8.45, "bronze_frame")

    _add_chimney(mb_ext, -0.02, 2.17, -11.30, -10.55, z_eave - 0.006, 10.50)

    sw_ops = [(-9.15, -7.25, 0.95, 2.75), (-5.30, -2.63, z_f1, 2.95)]
    add_wall_with_openings_uv(mb_ext, mb_int, "u", -1.13, -1, -10.25, -0.14, z_f1, z_eave, sw_ops, "brick_tudor", "plaster_warm")
    add_tudor_window_uv(mb_trim, mb_glass, mb_int, "u", -1.13, -1, -9.15, -7.25, 0.95, 2.75, cols=3, rows=3)
    mb_ext.add_box_uv(-1.60, -1.164, -5.30, -2.63, -0.056, 0.94, "limestone_coursed")
    add_wall_with_openings_uv(mb_ext, mb_int, "u", -1.59, -1, -5.30, -2.63, 0.95, 2.95, [(-5.05, -2.88, 0.96, 2.78)], "brick_tudor", "plaster_warm", wall_thick=0.18, ext_thick=0.11)
    add_tudor_window_uv(mb_trim, mb_glass, mb_int, "u", -1.59, -1, -5.05, -2.88, 0.96, 2.78, cols=4, rows=3)
    mb_ext.add_box_uv(-1.404, -1.14, -5.30, -5.18, 0.954, 2.946, "brick_tudor")
    mb_ext.add_box_uv(-1.404, -1.14, -2.75, -2.63, 0.954, 2.946, "brick_tudor")
    # Clean warm plaster interior reveals lining the SW Bay window alcove & SE loggia inner corner (0 raw brick, 0 SAT!)
    mb_int.add_box_uv(-1.404, -0.896, -5.176, -5.140, z_f1 + 0.004, 2.946, "plaster_warm")
    mb_int.add_box_uv(-1.404, -0.896, -2.790, -2.754, z_f1 + 0.004, 2.946, "plaster_warm")
    mb_int.add_box_uv(-1.404, -0.896, -5.136, -2.794, 2.946, 2.98, "ceiling_white")
    mb_int.add_box_uv(-1.404, -0.896, -5.136, -2.794, z_f1, 0.95, "plaster_warm")
    mb_int.add_box_uv(5.40, 5.655, -7.63, -7.37, z_f1, 3.246, "plaster_warm")
    mb_trim.add_prism_uz([(-1.72, 2.95), (-1.135, 3.46), (-1.135, 3.55), (-1.72, 3.04)], -5.42, -2.51, "copper_dark")

    # Grand South Cross-Wing Steep Matte Grey Slate Roof:
    # - Zero North overhang past v=+0.15 (so ZERO slate pokes into 2F NE Heritage Gallery!)
    # - East slope cleanly valley-clipped at u=6.05 across East Wing (v ∈ [-7.58, +0.15]) — seals valley AND 0 East Suite poke!
    _add_gable_roof_ns(
        mb_ext, -1.13, 7.94, -10.50, 0.15, z_eave, 9.85,
        overhang_u=0.38, overhang_v_neg=0.40, overhang_v_pos=0.0,
        east_clip_bands=[
            (-10.90, -7.58, 8.32),
            (-7.575, -5.42, 7.92),
            (-5.415, -2.02, 5.88),
            (-2.015, 0.15, 7.80),
        ],
    )

    # =========================================================================
    # 6. ROUGH-COURSED PALE INDIANA LIMESTONE CORNER QUOINS
    # =========================================================================
    _add_quoin_column(mb_trim, -1.13, -10.50, -1, -1, z_f1, z_eave)
    _add_quoin_column(mb_trim, -9.45, 8.63, -1, +1, z_f1, z_eave)
    _add_quoin_column(mb_trim, -9.45, -0.13, -1, -1, z_f1, z_eave)
    _add_quoin_column(mb_trim, 5.42, 7.44, -1, +1, z_f1, z_ne_eave)
    _add_quoin_column(mb_trim, 10.09, 7.44, +1, +1, z_f1, z_ne_eave)
    _add_quoin_column(mb_trim, -8.73, -2.69, -1, -1, z_f1, 3.25)
    _add_quoin_column(mb_trim, -4.20, -2.69, +1, -1, z_f1, 3.25)
