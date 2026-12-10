"""1:1 Schmidt Associates / KJG Architecture exterior shell for Rank 229: WLIS r02 (0/0 ALL-mesh SAT, spandrel panels, 4-post red portal canopy w/ silver fascia, Media Center clerestory, watertight roofs)."""
from wlis_config import (
    MeshBuilder, WALL_T, Z_WING_ROOF, Z_WING_PARAPET, Z_SPINE_TOP,
    Z_MEDIA_ROOF, Z_CAFE_ROOF, Z_GYM_ROOF, commons_roof_z, canopy_roof_z
)


def _add_window_unit(mb, glz, axis, fixed_c, a0, a1, z0, z1, ext_sign, cols=4, rows=3,
                     is_kalwall=False, mullion_mat="alum_frame"):
    """Full 4-sided aluminum frame + mullions + inset single-sheet glazing (0/0 BVH overlaps w/ shell!)."""
    ft = 0.055
    fd = 0.09
    c0, c1 = fixed_c - fd * 0.5, fixed_c + fd * 0.5
    gm = "kalwall" if is_kalwall else "glass_clear"
    if axis == "u":
        mb.box_uvz(a0 + 0.006, a1 - 0.006, c0, c1, z0 + 0.006, z0 + ft, "alum_frame")
        mb.box_uvz(a0 + 0.006, a1 - 0.006, c0, c1, z1 - ft, z1 - 0.006, "alum_frame")
        mb.box_uvz(a0 + 0.006, a0 + ft, c0, c1, z0 + ft + 0.006, z1 - ft - 0.006, "alum_frame")
        mb.box_uvz(a1 - ft, a1 - 0.006, c0, c1, z0 + ft + 0.006, z1 - ft - 0.006, "alum_frame")
    else:
        mb.box_uvz(c0, c1, a0 + 0.006, a1 - 0.006, z0 + 0.006, z0 + ft, "alum_frame")
        mb.box_uvz(c0, c1, a0 + 0.006, a1 - 0.006, z1 - ft, z1 - 0.006, "alum_frame")
        mb.box_uvz(c0, c1, a0 + 0.006, a0 + ft, z0 + ft + 0.006, z1 - ft - 0.006, "alum_frame")
        mb.box_uvz(c0, c1, a1 - ft, a1 - 0.006, z0 + ft + 0.006, z1 - ft - 0.006, "alum_frame")
    ia0, ia1 = a0 + ft + 0.012, a1 - ft - 0.012
    iz0, iz1 = z0 + ft + 0.012, z1 - ft - 0.012
    mw = 0.036
    mc0 = fixed_c + 0.015 if ext_sign > 0 else fixed_c - 0.048
    mc1 = fixed_c + 0.048 if ext_sign > 0 else fixed_c - 0.015
    for i in range(1, cols):
        ma = ia0 + (ia1 - ia0) * i / cols
        mm = mullion_mat if (mullion_mat != "alum_frame" and i % 2 == 1) else "alum_frame"
        if axis == "u":
            mb.box_uvz(ma - mw * 0.5, ma + mw * 0.5, mc0, mc1, iz0, iz1, mm)
        else:
            mb.box_uvz(mc0, mc1, ma - mw * 0.5, ma + mw * 0.5, iz0, iz1, mm)
    for j in range(1, rows):
        mz = iz0 + (iz1 - iz0) * j / rows
        mcb0 = fixed_c - 0.048 if ext_sign > 0 else fixed_c + 0.015
        mcb1 = fixed_c - 0.015 if ext_sign > 0 else fixed_c + 0.048
        if axis == "u":
            mb.box_uvz(ia0, ia1, mcb0, mcb1, mz - mw * 0.5, mz + mw * 0.5, "alum_frame")
        else:
            mb.box_uvz(mcb0, mcb1, ia0, ia1, mz - mw * 0.5, mz + mw * 0.5, "alum_frame")
    # Cleanly inset single-sheet glazing quad (1.4 cm clear of frame bars -> 0/0 glazing/shell BVH overlap!)
    ga0, ga1, gz0, gz1 = a0 + ft + 0.014, a1 - ft - 0.014, z0 + ft + 0.014, z1 - ft - 0.014
    if axis == "u":
        if ext_sign < 0:
            glz.quad_uvz((ga0, fixed_c, gz0), (ga1, fixed_c, gz0), (ga1, fixed_c, gz1), (ga0, fixed_c, gz1), gm)
        else:
            glz.quad_uvz((ga1, fixed_c, gz0), (ga0, fixed_c, gz0), (ga0, fixed_c, gz1), (ga1, fixed_c, gz1), gm)
    else:
        if ext_sign > 0:
            glz.quad_uvz((fixed_c, ga0, gz0), (fixed_c, ga1, gz0), (fixed_c, ga1, gz1), (fixed_c, ga0, gz1), gm)
        else:
            glz.quad_uvz((fixed_c, ga1, gz0), (fixed_c, ga0, gz0), (fixed_c, ga0, gz1), (fixed_c, ga1, gz1), gm)


def _add_double_door(mb, glz, axis, fixed_c, a0, a1, z0, z1, ext_sign):
    """Recessed aluminum-and-glass double entrance door w/ full interior jamb lining & chrome pulls."""
    ft = 0.065
    c0, c1 = fixed_c - 0.055, fixed_c + 0.055
    # Full wall-depth interior aluminum doorway jamb casing (seals out any raw exterior brick!)
    jc0, jc1 = fixed_c - WALL_T * 0.48, fixed_c + WALL_T * 0.48
    amid = 0.5 * (a0 + a1)
    if axis == "u":
        mb.box_uvz(a0 + 0.004, a1 - 0.004, jc0, jc1, z1 - ft, z1 - 0.004, "alum_frame")
        mb.box_uvz(a0 + 0.004, a0 + ft, jc0, jc1, z0 + 0.004, z1 - ft - 0.004, "alum_frame")
        mb.box_uvz(a1 - ft, a1 - 0.004, jc0, jc1, z0 + 0.004, z1 - ft - 0.004, "alum_frame")
        for la0, la1 in ((a0 + ft + 0.014, amid - 0.015), (amid + 0.015, a1 - ft - 0.014)):
            mb.box_uvz(la0, la1, c0 + 0.01, c1 - 0.01, z0 + 0.01, z0 + 0.30, "alum_frame")
            mb.box_uvz(la0, la1, c0 + 0.01, c1 - 0.01, z0 + 1.02, z0 + 1.12, "alum_frame")
            mb.box_uvz(la0, la0 + 0.055, c0 + 0.01, c1 - 0.01, z0 + 0.31, z1 - ft - 0.015, "alum_frame")
            mb.box_uvz(la1 - 0.055, la1, c0 + 0.01, c1 - 0.01, z0 + 0.31, z1 - ft - 0.015, "alum_frame")
            ga0, ga1 = la0 + 0.068, la1 - 0.068
            if ext_sign < 0:
                glz.quad_uvz((ga0, fixed_c, z0 + 1.14), (ga1, fixed_c, z0 + 1.14), (ga1, fixed_c, z1 - ft - 0.025), (ga0, fixed_c, z1 - ft - 0.025), "glass_clear")
            else:
                glz.quad_uvz((ga1, fixed_c, z0 + 1.14), (ga0, fixed_c, z0 + 1.14), (ga0, fixed_c, z1 - ft - 0.025), (ga1, fixed_c, z1 - ft - 0.025), "glass_clear")
        hc = fixed_c + ext_sign * 0.095
        mb.cyl_uvz(amid - 0.14, hc, z0 + 0.90, z0 + 1.28, 0.016, "chrome", segs=8)
        mb.cyl_uvz(amid + 0.14, hc, z0 + 0.90, z0 + 1.28, 0.016, "chrome", segs=8)
    else:
        mb.box_uvz(jc0, jc1, a0 + 0.004, a1 - 0.004, z1 - ft, z1 - 0.004, "alum_frame")
        mb.box_uvz(jc0, jc1, a0 + 0.004, a0 + ft, z0 + 0.004, z1 - ft - 0.004, "alum_frame")
        mb.box_uvz(jc0, jc1, a1 - ft, a1 - 0.004, z0 + 0.004, z1 - ft - 0.004, "alum_frame")
        for la0, la1 in ((a0 + ft + 0.014, amid - 0.015), (amid + 0.015, a1 - ft - 0.014)):
            mb.box_uvz(c0 + 0.01, c1 - 0.01, la0, la1, z0 + 0.01, z0 + 0.30, "alum_frame")
            mb.box_uvz(c0 + 0.01, c1 - 0.01, la0, la1, z0 + 1.02, z0 + 1.12, "alum_frame")
            mb.box_uvz(c0 + 0.01, c1 - 0.01, la0, la0 + 0.055, z0 + 0.31, z1 - ft - 0.015, "alum_frame")
            mb.box_uvz(c0 + 0.01, c1 - 0.01, la1 - 0.055, la1, z0 + 0.31, z1 - ft - 0.015, "alum_frame")
            ga0, ga1 = la0 + 0.068, la1 - 0.068
            if ext_sign > 0:
                glz.quad_uvz((fixed_c, ga0, z0 + 1.14), (fixed_c, ga1, z0 + 1.14), (fixed_c, ga1, z1 - ft - 0.025), (fixed_c, ga0, z1 - ft - 0.025), "glass_clear")
            else:
                glz.quad_uvz((fixed_c, ga1, z0 + 1.14), (fixed_c, ga0, z0 + 1.14), (fixed_c, ga0, z1 - ft - 0.025), (fixed_c, ga1, z1 - ft - 0.025), "glass_clear")
        hc = fixed_c + ext_sign * 0.095
        mb.cyl_uvz(hc, amid - 0.14, z0 + 0.90, z0 + 1.28, 0.016, "chrome", segs=8)
        mb.cyl_uvz(hc, amid + 0.14, z0 + 0.90, z0 + 1.28, 0.016, "chrome", segs=8)


def _wall_with_openings(mb, glz, axis, c0, c1, a0, a1, z0, z1, ext_sign, openings,
                        mat_ext="brick_ext", mat_in="wall_white", add_bands=True,
                        add_spandrel=False, coping=True, pier_bands=False, mat_pier_in=None):
    """Exterior wall sliced cleanly around multi-tier openings (0/0 SAT), w/ spandrel panels & limestone bands."""
    # Group openings by horizontal interval (oa0, oa1) so stacked lower+clerestory windows share one vertical bay!
    bays = {}
    for op in openings:
        key = (round(op[0], 3), round(op[1], 3))
        bays.setdefault(key, []).append(op)
    bay_list = sorted(bays.items(), key=lambda kv: kv[0][0])

    cmid = 0.5 * (c0 + c1)
    cext = c1 if ext_sign > 0 else c0
    band_c0 = (cext + 0.008) if ext_sign > 0 else (cext - 0.036)
    band_c1 = (cext + 0.036) if ext_sign > 0 else (cext - 0.008)
    in_pier_m = mat_pier_in or mat_in

    def _emit_solid(sa0, sa1, sz0, sz1, is_pier=False, ext_override=None):
        if sa1 <= sa0 + 0.01 or sz1 <= sz0 + 0.01:
            return
        me = ext_override or mat_ext
        mi = in_pier_m if is_pier else mat_in
        kw = {"mat_top": "silver_metal" if (coping and sz1 >= z1 - 0.02) else me}
        if axis == "u":
            kw["mat_pos_v" if ext_sign > 0 else "mat_neg_v"] = me
            kw["mat_neg_v" if ext_sign > 0 else "mat_pos_v"] = mi
            mb.box_uvz(sa0, sa1, c0, c1, sz0, sz1, mi, **kw)
            if add_bands and sz0 <= 0.05 and sz1 >= 0.55:
                mb.box_uvz(sa0 + 0.004, sa1 - 0.004, band_c0, band_c1, 0.02, 0.52, "cast_stone")
            if add_bands and sz0 <= 0.90 and sz1 >= 1.18:
                mb.box_uvz(sa0 + 0.004, sa1 - 0.004, band_c0, band_c1, 0.92, 1.15, "limestone")
            if pier_bands and is_pier and sz0 <= 1.65 and sz1 >= 2.85:
                mb.box_uvz(sa0 + 0.004, sa1 - 0.004, band_c0, band_c1, 1.72, 1.88, "limestone")
                mb.box_uvz(sa0 + 0.004, sa1 - 0.004, band_c0, band_c1, 2.62, 2.78, "limestone")
            if add_bands and not ext_override and sz0 <= 3.56 and sz1 >= 3.88:
                mb.box_uvz(sa0 + 0.004, sa1 - 0.004, band_c0, band_c1, 3.58, 3.85, "limestone")
        else:
            kw["mat_pos_u" if ext_sign > 0 else "mat_neg_u"] = me
            kw["mat_neg_u" if ext_sign > 0 else "mat_pos_u"] = mi
            mb.box_uvz(c0, c1, sa0, sa1, sz0, sz1, mi, **kw)
            if add_bands and sz0 <= 0.05 and sz1 >= 0.55:
                mb.box_uvz(band_c0, band_c1, sa0 + 0.004, sa1 - 0.004, 0.02, 0.52, "cast_stone")
            if add_bands and sz0 <= 0.90 and sz1 >= 1.18:
                mb.box_uvz(band_c0, band_c1, sa0 + 0.004, sa1 - 0.004, 0.92, 1.15, "limestone")
            if pier_bands and is_pier and sz0 <= 1.65 and sz1 >= 2.85:
                mb.box_uvz(band_c0, band_c1, sa0 + 0.004, sa1 - 0.004, 1.72, 1.88, "limestone")
                mb.box_uvz(band_c0, band_c1, sa0 + 0.004, sa1 - 0.004, 2.62, 2.78, "limestone")
            if add_bands and not ext_override and sz0 <= 3.56 and sz1 >= 3.88:
                mb.box_uvz(band_c0, band_c1, sa0 + 0.004, sa1 - 0.004, 3.58, 3.85, "limestone")

    cur = a0
    for (oa0, oa1), ops_in_bay in bay_list:
        if oa0 > cur + 0.01:
            _emit_solid(cur, oa0, z0, z1, is_pier=True)
        z_cur = z0
        for op in sorted(ops_in_bay, key=lambda o: o[2]):
            _, _, oz0, oz1, kind = op[:5]
            extra = op[5:] if len(op) > 5 else ()
            if oz0 > z_cur + 0.01:
                _emit_solid(oa0, oa1, z_cur, oz0)
            if kind == "win":
                cols = extra[0] if len(extra) > 0 else 4
                rows = extra[1] if len(extra) > 1 else 3
                mm = extra[2] if len(extra) > 2 else "alum_frame"
                _add_window_unit(mb, glz, axis, cmid, oa0, oa1, oz0, oz1, ext_sign, cols=cols, rows=rows, mullion_mat=mm)
            elif kind == "kalwall":
                cols = extra[0] if len(extra) > 0 else 6
                rows = extra[1] if len(extra) > 1 else 2
                _add_window_unit(mb, glz, axis, cmid, oa0, oa1, oz0, oz1, ext_sign, cols=cols, rows=rows, is_kalwall=True)
            elif kind == "door":
                _add_double_door(mb, glz, axis, cmid, oa0, oa1, oz0, oz1, ext_sign)
            elif kind == "bay_door":
                # Storefront double door centered inside a glazed bay w/ flanking sidelights & transom!
                amid = 0.5 * (oa0 + oa1)
                _add_double_door(mb, glz, axis, cmid, amid - 0.95, amid + 0.95, oz0, min(oz1, oz0 + 2.35), ext_sign)
                _add_window_unit(mb, glz, axis, cmid, oa0, amid - 0.96, oz0, min(oz1, oz0 + 2.35), ext_sign, cols=1, rows=2)
                _add_window_unit(mb, glz, axis, cmid, amid + 0.96, oa1, oz0, min(oz1, oz0 + 2.35), ext_sign, cols=1, rows=2)
                if oz1 > oz0 + 2.45:
                    _add_window_unit(mb, glz, axis, cmid, oa0, oa1, oz0 + 2.37, oz1, ext_sign, cols=4, rows=1)
            z_cur = max(z_cur, oz1)
        if z1 > z_cur + 0.01:
            use_sp = add_spandrel and any(o[4] == "win" for o in ops_in_bay)
            _emit_solid(oa0, oa1, z_cur, z1, ext_override="spandrel_gray" if use_sp else None)
        cur = max(cur, oa1)
    if a1 > cur + 0.01:
        _emit_solid(cur, a1, z0, z1, is_pier=True)
    if coping:
        cc0, cc1 = c0 - 0.04, c1 + 0.04
        if axis == "u":
            mb.box_uvz(a0 - 0.02, a1 + 0.02, cc0, cc1, z1 + 0.006, z1 + 0.14, "silver_metal")
        else:
            mb.box_uvz(cc0, cc1, a0 - 0.02, a1 + 0.02, z1 + 0.006, z1 + 0.14, "silver_metal")


def _add_truss_uvz(mb, u_center, v0, v1, z_bot, z_top, mat="crimson_steel", chord=0.14, n_panels=8):
    hu = chord * 0.5
    mb.box_uvz(u_center - hu, u_center + hu, v0, v1, z_bot, z_bot + chord, mat)
    mb.box_uvz(u_center - hu, u_center + hu, v0, v1, z_top - chord, z_top, mat)
    dv = (v1 - v0) / n_panels
    for i in range(n_panels):
        va, vb = v0 + i * dv, v0 + (i + 1) * dv
        p0 = (u_center, va + 0.04, z_bot + chord + 0.02) if (i % 2 == 0) else (u_center, va + 0.04, z_top - chord - 0.02)
        p1 = (u_center, vb - 0.04, z_top - chord - 0.02) if (i % 2 == 0) else (u_center, vb - 0.04, z_bot + chord + 0.02)
        mb.cyl_axis_uvz(p0, p1, 0.036, mat, segs=6)


def _add_end_vestibule(mb, glz, axis, edge_c, a0, a1, proj_dir, z_top=4.65):
    t = WALL_T
    p_len = 3.2
    c_far = edge_c + proj_dir * p_len
    c_lo, c_hi = min(edge_c, c_far), max(edge_c, c_far)
    mid_a = 0.5 * (a0 + a1)
    if axis == "u":
        mb.box_uvz(a0, a1, c_lo, c_hi, -0.035, 0.0, "concrete")
        mb.box_uvz(a0 + t, a1 - t, c_lo + t, c_hi - t, z_top - 0.32, z_top - 0.02, "tpo_roof", mat_bot="act_ceiling")
        _wall_with_openings(mb, glz, "v", a0, a0 + t, c_lo + t, c_hi - t, 0.0, z_top, -1, [], pier_bands=True)
        _wall_with_openings(mb, glz, "v", a1 - t, a1, c_lo + t, c_hi - t, 0.0, z_top, +1, [], pier_bands=True)
        fc0, fc1 = (c_far - t, c_far) if proj_dir > 0 else (c_far, c_far + t)
        _wall_with_openings(mb, glz, "u", fc0, fc1, a0, a1, 0.0, z_top, proj_dir, [(mid_a - 1.25, mid_a + 1.25, 0.0, 2.35, "door")], pier_bands=True)
        cc0 = c_far + 0.04 if proj_dir > 0 else c_far - 1.65
        cc1 = c_far + 1.65 if proj_dir > 0 else c_far - 0.04
        mb.box_uvz(mid_a - 2.1, mid_a + 2.1, cc0, cc1, 2.75, 2.98, "silver_metal")
    else:
        mb.box_uvz(c_lo, c_hi, a0, a1, -0.035, 0.0, "concrete")
        mb.box_uvz(c_lo + t, c_hi - t, a0 + t, a1 - t, z_top - 0.32, z_top - 0.02, "tpo_roof", mat_bot="act_ceiling")
        _wall_with_openings(mb, glz, "u", a0, a0 + t, c_lo + t, c_hi - t, 0.0, z_top, -1, [], pier_bands=True)
        _wall_with_openings(mb, glz, "u", a1 - t, a1, c_lo + t, c_hi - t, 0.0, z_top, +1, [], pier_bands=True)
        fc0, fc1 = (c_far - t, c_far) if proj_dir > 0 else (c_far, c_far + t)
        _wall_with_openings(mb, glz, "v", fc0, fc1, a0, a1, 0.0, z_top, proj_dir, [(mid_a - 1.25, mid_a + 1.25, 0.0, 2.35, "door")], pier_bands=True)
        cc0 = c_far + 0.04 if proj_dir > 0 else c_far - 1.65
        cc1 = c_far + 1.65 if proj_dir > 0 else c_far - 0.04
        mb.box_uvz(cc0, cc1, mid_a - 2.1, mid_a + 2.1, 2.75, 2.98, "silver_metal")


def _add_rtu(mb, u0, v0, du, dv, z_roof, h=1.25):
    mb.box_uvz(u0, u0 + du, v0, v0 + dv, z_roof + 0.02, z_roof + 0.24, "dark_metal")
    mb.box_uvz(u0 + 0.08, u0 + du - 0.08, v0 + 0.08, v0 + dv - 0.08, z_roof + 0.25, z_roof + h, "silver_metal")
    mb.box_uvz(u0 + 0.30, u0 + du - 0.30, v0 + 0.30, v0 + dv - 0.30, z_roof + h + 0.01, z_roof + h + 0.14, "dark_metal")


def build_exterior(coll, mats):
    mb = MeshBuilder("WLIS_Exterior_Shell", mats)
    glz = MeshBuilder("WLIS_Exterior_Glazing", mats)
    rf = MeshBuilder("WLIS_Roof_And_Canopy", mats)
    t = WALL_T

    # 1. Exact 45-Node Orthogonal Structural Slabs
    for u0, u1, v0, v1 in (
        (-78.2, -12.8, -12.0, 12.0), (-12.8, 11.6, -74.3, -12.01), (-12.4, 11.8, 12.01, 75.4),
        (-12.79, 19.5, -12.0, 12.0), (19.51, 50.5, -20.1, 12.0), (50.51, 75.5, -20.1, 12.0),
        (19.51, 47.5, 12.01, 34.0), (47.51, 75.5, 12.01, 34.0), (75.51, 99.5, -27.0, 9.5),
        (75.51, 99.5, 9.51, 28.5), (75.51, 79.49, 28.51, 33.99), (47.51, 79.5, 34.01, 63.2),
        (79.51, 93.0, 28.51, 57.2),
    ):
        mb.box_uvz(u0, u1, v0, v1, -0.035, 0.0, "concrete")

    # 2. THREE ACADEMIC WINGS (Grades 4-6) w/ smooth light-gray metal spandrel panels + twin limestone pier bands!
    nw_wins = [(-74.0 + i * 10.2, -69.6 + i * 10.2, 1.18, 3.54, "win", 4, 3) for i in range(6)]
    _wall_with_openings(mb, glz, "u", -12.0, -12.0 + t, -78.2, -12.8, 0.0, Z_WING_PARAPET, -1, nw_wins, add_spandrel=True, pier_bands=True)
    _wall_with_openings(mb, glz, "u", 12.0 - t, 12.0, -78.2, -12.8, 0.0, Z_WING_PARAPET, +1, nw_wins, add_spandrel=True, pier_bands=True)
    _wall_with_openings(mb, glz, "v", -78.2, -78.2 + t, -12.0 + t, 12.0 - t, 0.0, Z_WING_PARAPET, -1, [(-4.2, 2.2, 0.0, 3.60, "open")], pier_bands=True)
    _add_end_vestibule(mb, glz, "v", -78.2, -4.2, 2.2, -1)
    rf.box_uvz(-77.8, -12.82, -11.6, 11.6, Z_WING_ROOF - 0.35, Z_WING_ROOF, "tpo_roof", mat_bot="act_ceiling")
    _add_rtu(rf, -62.0, -4.5, 4.2, 3.2, Z_WING_ROOF)
    _add_rtu(rf, -32.0, 2.2, 4.2, 3.2, Z_WING_ROOF)

    sw_wins = [(-70.2 + i * 9.8, -65.8 + i * 9.8, 1.18, 3.54, "win", 4, 3) for i in range(6)]
    _wall_with_openings(mb, glz, "v", -12.8, -12.8 + t, -74.3, -12.01, 0.0, Z_WING_PARAPET, -1, sw_wins, add_spandrel=True, pier_bands=True)
    _wall_with_openings(mb, glz, "v", 11.6 - t, 11.6, -74.3, -12.01, 0.0, Z_WING_PARAPET, +1, sw_wins, add_spandrel=True, pier_bands=True)
    _wall_with_openings(mb, glz, "u", -74.3, -74.3 + t, -12.8 + t, 11.6 - t, 0.0, Z_WING_PARAPET, -1, [(-4.7, 3.1, 0.0, 3.60, "open")], pier_bands=True)
    _add_end_vestibule(mb, glz, "u", -74.3, -4.7, 3.1, -1)
    rf.box_uvz(-12.4, 11.2, -73.9, -12.05, Z_WING_ROOF - 0.35, Z_WING_ROOF, "tpo_roof", mat_bot="act_ceiling")
    _add_rtu(rf, -4.0, -56.0, 3.4, 4.2, Z_WING_ROOF)
    _add_rtu(rf, 2.5, -28.0, 3.4, 4.2, Z_WING_ROOF)

    ne_wins = [(15.8 + i * 9.8, 20.2 + i * 9.8, 1.18, 3.54, "win", 4, 3) for i in range(6)]
    _wall_with_openings(mb, glz, "v", -12.4, -12.4 + t, 12.01, 75.4, 0.0, Z_WING_PARAPET, -1, ne_wins, add_spandrel=True, pier_bands=True)
    _wall_with_openings(mb, glz, "v", 11.8 - t, 11.8, 12.01, 75.4, 0.0, Z_WING_PARAPET, +1, ne_wins, add_spandrel=True, pier_bands=True)
    _wall_with_openings(mb, glz, "u", 75.4 - t, 75.4, -12.4 + t, 11.8 - t, 0.0, Z_WING_PARAPET, +1, [(-3.8, 4.5, 0.0, 3.60, "open")], pier_bands=True)
    _add_end_vestibule(mb, glz, "u", 75.4, -3.8, 4.5, +1)
    rf.box_uvz(-12.0, 11.4, 12.05, 75.0, Z_WING_ROOF - 0.35, Z_WING_ROOF, "tpo_roof", mat_bot="act_ceiling")
    _add_rtu(rf, -3.5, 32.0, 3.4, 4.2, Z_WING_ROOF)
    _add_rtu(rf, 2.5, 58.0, 3.4, 4.2, Z_WING_ROOF)

    # 3. CENTRAL X-HUB, FRONT ADMIN WING & FULLY ENCLOSED CLERESTORY SPINE
    _wall_with_openings(mb, glz, "u", -12.0, -12.0 + t, 11.62, 19.5, 0.0, Z_WING_PARAPET, -1, [(13.5, 17.5, 1.18, 3.54, "win", 3, 3)], add_spandrel=True, pier_bands=True)
    _wall_with_openings(mb, glz, "u", 12.0 - t, 12.0, 11.82, 19.5, 0.0, Z_WING_PARAPET, +1, [(13.5, 17.5, 1.18, 3.54, "win", 3, 3)], add_spandrel=True, pier_bands=True)
    rf.box_uvz(-12.75, 19.48, -11.6, -4.25, Z_WING_ROOF - 0.35, Z_WING_ROOF, "tpo_roof", mat_bot="act_ceiling")
    rf.box_uvz(-12.75, 19.48, 4.25, 11.6, Z_WING_ROOF - 0.35, Z_WING_ROOF, "tpo_roof", mat_bot="act_ceiling")
    rf.box_uvz(-12.75, -4.05, -4.24, 4.24, Z_WING_ROOF - 0.35, Z_WING_ROOF, "tpo_roof", mat_bot="act_ceiling")
    rf.box_uvz(19.90, 50.45, -19.70, -4.25, Z_WING_ROOF - 0.35, Z_WING_ROOF, "tpo_roof", mat_bot="act_ceiling")
    rf.box_uvz(19.90, 50.45, 4.25, 11.95, Z_WING_ROOF - 0.35, Z_WING_ROOF, "tpo_roof", mat_bot="act_ceiling")

    _wall_with_openings(mb, glz, "v", 19.5, 19.5 + t, -20.1, -12.01, 0.0, Z_WING_PARAPET, -1, [(-18.2, -14.2, 1.18, 3.54, "win", 3, 3)], add_spandrel=True, pier_bands=True)
    _wall_with_openings(mb, glz, "u", -20.1, -20.1 + t, 19.5, 50.5, 0.0, Z_WING_PARAPET, -1, [
        (22.0, 26.2, 1.18, 3.54, "win", 4, 3), (28.2, 32.4, 1.18, 3.54, "win", 4, 3),
        (34.4, 38.6, 1.18, 3.54, "win", 4, 3), (40.6, 44.6, 1.18, 3.54, "win", 4, 3),
        (46.2, 50.5, 0.0, 4.25, "open"),
    ], add_spandrel=True, pier_bands=True)

    # Raised Clerestory Spine (100% enclosed west, east & both sides — ZERO sky-through gaps!)
    spine_wins = [(-2.0 + i * 8.4, 4.8 + i * 8.4, 5.35, 7.50, "win", 4, 2) for i in range(6)]
    _wall_with_openings(mb, glz, "u", -4.2, -4.2 + t, -4.0, 50.5, Z_WING_ROOF + 0.02, Z_SPINE_TOP, -1, spine_wins, mat_ext="silver_metal", add_bands=False)
    _wall_with_openings(mb, glz, "u", 4.2 - t, 4.2, -4.0, 50.5, Z_WING_ROOF + 0.02, Z_SPINE_TOP, +1, spine_wins, mat_ext="silver_metal", add_bands=False)
    _wall_with_openings(mb, glz, "v", -4.0, -4.0 + t, -4.2 + t, 4.2 - t, Z_WING_ROOF + 0.02, Z_SPINE_TOP, -1, [(-2.8, 2.8, 5.35, 7.50, "win", 4, 2)], mat_ext="silver_metal", add_bands=False)
    _wall_with_openings(mb, glz, "v", 50.5 - t, 50.5, -4.2 + t, 4.2 - t, 6.20, Z_SPINE_TOP, +1, [(-2.8, 2.8, 6.40, 7.65, "kalwall", 4, 1)], mat_ext="silver_metal", add_bands=False, coping=False)
    rf.box_uvz(-3.6, 50.1, -3.8, 3.8, Z_SPINE_TOP - 0.35, Z_SPINE_TOP - 0.02, "tpo_roof", mat_bot="act_ceiling")
    for idx in range(13):
        _add_truss_uvz(rf, -1.5 + idx * 4.1, -3.80, 3.80, 6.95, 7.82, mat="crimson_steel", chord=0.14, n_panels=8)

    # 4. 1:1 SCHMIDT ASSOCIATES MAIN ENTRY CANOPY: 4-POST CRIMSON PORTAL FRAME + SILVER METAL ROOF FASCIA + OPEN RED LETTERING!
    _add_double_door(mb, glz, "u", -19.92, 48.0, 50.4, 0.0, 2.45, -1)
    _add_double_door(mb, glz, "u", -19.92, 50.6, 53.0, 0.0, 2.45, -1)
    _add_window_unit(mb, glz, "u", -19.92, 46.22, 47.96, 0.0, 2.45, -1, cols=2, rows=2)
    _add_window_unit(mb, glz, "u", -19.92, 53.04, 54.38, 0.0, 2.45, -1, cols=2, rows=2)
    _add_window_unit(mb, glz, "u", -19.92, 46.22, 50.44, 2.48, 3.88, -1, cols=3, rows=2)
    _add_window_unit(mb, glz, "u", -19.92, 50.56, 54.38, 2.48, 3.88, -1, cols=3, rows=2)
    # Sloped Canopy Roof Deck: SILVER/GRAY CORRUGATED METAL FASCIA & SOFFIT (exact schmidt_exterior_main_entry.jpg!)
    cu0, cu1, cv0, cv1 = 45.6, 54.8, -27.8, -20.18
    z_l, z_r = canopy_roof_z(cu0), canopy_roof_z(cu1)
    rf.slab_slope_uvz([(cu0, cv0, z_l), (cu1, cv0, z_r), (cu1, cv1, z_r), (cu0, cv1, z_l)], 0.36, "tpo_roof", mat_bot="silver_metal", mat_edge="silver_metal")
    # Front AND Rear crimson steel open-web fascia trusses + diagonal cross-bracing!
    for tv in (cv0 + 0.28, cv1 - 0.36):
        rf.cyl_axis_uvz((cu0 + 0.14, tv, z_l - 0.42), (cu1 - 0.14, tv, z_r - 0.42), 0.10, "crimson_steel", segs=8)
        rf.cyl_axis_uvz((cu0 + 0.14, tv, z_l - 1.15), (cu1 - 0.14, tv, z_r - 1.15), 0.10, "crimson_steel", segs=8)
        for k in range(7):
            ua = cu0 + 0.35 + k * ((cu1 - cu0 - 0.70) / 7.0)
            ub = cu0 + 0.35 + (k + 1) * ((cu1 - cu0 - 0.70) / 7.0)
            rf.cyl_axis_uvz((ua, tv, canopy_roof_z(ua) - (0.46 if k % 2 == 0 else 1.10)),
                            (ub, tv, canopy_roof_z(ub) - (1.10 if k % 2 == 0 else 0.46)), 0.042, "crimson_steel", segs=6)
    # 4 Longitudinal crimson open-web roof trusses connecting front portal beam cleanly to rear portal beam!
    for tu in (46.2, 49.0, 51.6, 54.2):
        zt = canopy_roof_z(tu)
        _add_truss_uvz(rf, tu, cv0 + 0.34, cv1 - 0.38, zt - 1.14, zt - 0.42, mat="crimson_steel", chord=0.10, n_panels=5)
    # Horizontal front crimson steel portal sign frame cleanly bracketing open red lettering (ZERO bar crossing text!)
    rf.box_uvz(46.36, 54.04, -26.86, -26.74, 4.76, 4.86, "crimson_steel")
    rf.box_uvz(46.36, 54.04, -26.86, -26.74, 5.98, 6.08, "crimson_steel")
    rf.sign_uvz((47.0, -26.90, 4.90), (53.4, -26.90, 4.90), (53.4, -26.90, 5.94), (47.0, -26.90, 5.94), "tex_entry_letters")
    # 4 Crimson Portal Columns (2 front on banded brick piers + 2 rear anchored to entrance plaza!) + dark-charcoal bollards!
    for pu in (46.2, 54.2):
        zp = canopy_roof_z(pu)
        # Front brick pier w/ 3 crisp pale-limestone horizontal bands & limestone cap!
        mb.box_uvz(pu - 0.44, pu + 0.44, -27.25, -26.35, 0.008, 2.08, "brick_ext")
        for bz in (0.56, 1.22, 1.86):
            mb.box_uvz(pu - 0.465, pu + 0.465, -27.275, -26.325, bz, bz + 0.12, "limestone")
        mb.box_uvz(pu - 0.50, pu + 0.50, -27.31, -26.29, 2.09, 2.26, "limestone")
        # Front flanking dark-charcoal masonry bollard pedestal (1:1 schmidt_exterior_main_entry.jpg!)
        mb.box_uvz(pu - 0.22, pu + 0.22, -27.92, -27.48, 0.008, 0.96, "bollard_dark")
        mb.box_uvz(pu - 0.24, pu + 0.24, -27.94, -27.46, 0.965, 1.04, "limestone")
        # Front & Rear crimson steel columns rising cleanly into the open-web trusses!
        rf.cyl_uvz(pu, -26.80, 2.27, zp - 1.16, 0.145, "crimson_steel", segs=12, smooth=True)
        rf.cyl_uvz(pu, -20.54, 0.012, zp - 1.16, 0.145, "crimson_steel", segs=12, smooth=True)

    # 5. SLOPED SILVER-METAL COMMONS & KALWALL CLERESTORY HALL (cleanly starting at u=50.52 -> ZERO floating ramp!)
    su0, su1, sv0, sv1 = 50.52, 75.46, -20.6, 12.15
    rf.slab_slope_uvz([(su0, sv0, commons_roof_z(su0)), (su1, sv0, commons_roof_z(su1)),
                       (su1, sv1, commons_roof_z(su1)), (su0, sv1, commons_roof_z(su0))],
                      0.34, "silver_metal", mat_bot="act_ceiling", mat_edge="silver_metal")
    for rv in range(-20, 12, 2):
        rf.cyl_axis_uvz((su0 + 0.15, rv + 0.5, commons_roof_z(su0) + 0.04),
                        (su1 - 0.15, rv + 0.5, commons_roof_z(su1) + 0.04), 0.032, "silver_metal", segs=4)
    # First glazed bay right of Main Entry (55.4..59.8) has the iconic DOUBLE ALUMINUM STOREFRONT DOOR!
    _wall_with_openings(mb, glz, "u", -20.1, -20.1 + t, 50.5, 75.5, 0.0, 3.90, -1, [
        (50.5, 54.4, 0.0, 4.25, "open"),
        (55.4, 59.8, 0.0, 3.65, "bay_door"),
        (61.0, 65.4, 0.15, 3.65, "win", 4, 3),
        (66.6, 71.0, 0.15, 3.65, "win", 4, 3),
        (72.0, 74.6, 0.15, 3.65, "win", 3, 3),
    ], coping=False, pier_bands=True)
    _wall_with_openings(mb, glz, "u", -20.1, -20.1 + t, 50.5, 75.5, 3.92, 5.48, -1, [
        (54.6, 75.0, 3.96, 5.42, "kalwall", 14, 2),
    ], mat_ext="silver_metal", add_bands=False, coping=False)
    z_sp_l, z_sp_r = commons_roof_z(50.52) - 0.38, commons_roof_z(75.46) - 0.38
    mb.quad_uvz((50.52, -20.1, 5.50), (75.46, -20.1, 5.50), (75.46, -20.1, z_sp_r), (50.52, -20.1, z_sp_l), "silver_metal")
    mb.quad_uvz((75.46, -20.1 + t, 5.50), (50.52, -20.1 + t, 5.50), (50.52, -20.1 + t, z_sp_l), (75.46, -20.1 + t, z_sp_r), "wall_white")
    mb.quad_uvz((50.52, -20.1, z_sp_l), (75.46, -20.1, z_sp_r), (75.46, -20.1 + t, z_sp_r), (50.52, -20.1 + t, z_sp_l), "silver_metal")
    z_nl = commons_roof_z(50.52) - 0.42
    mb.quad_uvz((50.52, 11.98, 6.37), (71.5, 11.98, 6.37), (71.5, 11.98, 6.40), (50.52, 11.98, z_nl), "silver_metal")
    mb.quad_uvz((71.5, 11.66, 6.37), (50.52, 11.66, 6.37), (50.52, 11.66, z_nl), (71.5, 11.66, 6.40), "wall_white")
    # Seal West wall of Commons cleanly from Z = 4.30..8.62 (ZERO dark corner void in 01_ext/12_int/13_int!)
    _wall_with_openings(mb, glz, "v", 50.52, 50.52 + t, -20.1 + t, -4.22, 4.32, 8.58, -1, [
        (-19.0, -5.4, 5.45, 7.65, "kalwall", 8, 2),
    ], mat_ext="silver_metal", mat_in="wall_white", add_bands=False, coping=False)
    _wall_with_openings(mb, glz, "v", 50.52, 50.52 + t, 4.22, 12.0, 4.32, 8.58, -1, [
        (5.0, 11.2, 6.55, 8.15, "kalwall", 4, 1),
    ], mat_ext="silver_metal", mat_in="wall_white", add_bands=False, coping=False)

    # 6. SUNLIT MEDIA CENTER w/ LOWER WINDOWS + UPPER CLERESTORY RIBBON (red accent mullions!) + WATERTIGHT 3x3 SKYLIGHTS!
    _wall_with_openings(mb, glz, "v", 19.5, 19.5 + t, 12.01, 34.0, 0.0, Z_MEDIA_ROOF + 0.50, -1, [
        (14.5, 20.0, 0.55, 3.55, "win", 4, 3), (14.5, 20.0, 4.35, 5.55, "win", 4, 1, "crimson_steel"),
        (21.8, 27.3, 0.55, 3.55, "win", 4, 3), (21.8, 27.3, 4.35, 5.55, "win", 4, 1, "crimson_steel"),
        (28.8, 32.6, 0.55, 3.55, "win", 3, 3), (28.8, 32.6, 4.35, 5.55, "win", 3, 1, "crimson_steel"),
    ], mat_pier_in="brick_ext", pier_bands=True)
    _wall_with_openings(mb, glz, "u", 34.0 - t, 34.0, 19.5 + t, 47.5, 0.0, Z_MEDIA_ROOF + 0.50, +1, [
        (21.4, 26.8, 0.55, 3.55, "win", 4, 3), (21.4, 26.8, 4.35, 5.55, "win", 4, 1, "crimson_steel"),
        (28.6, 34.0, 0.55, 3.55, "win", 4, 3), (28.6, 34.0, 4.35, 5.55, "win", 4, 1, "crimson_steel"),
        (35.8, 41.2, 0.55, 3.55, "win", 4, 3), (35.8, 41.2, 4.35, 5.55, "win", 4, 1, "crimson_steel"),
        (42.8, 46.2, 0.55, 3.55, "win", 3, 3), (42.8, 46.2, 4.35, 5.55, "win", 3, 1, "crimson_steel"),
    ], mat_pier_in="brick_ext", pier_bands=True)
    # Seal Media Center South clerestory step wall above X-Hub roof (v = 12.0, Z = 4.68..6.85 -> ZERO roof gap in 09_ext!)
    _wall_with_openings(mb, glz, "u", 12.0 - t, 12.0, 19.5 + t, 47.5, Z_WING_ROOF + 0.02, Z_MEDIA_ROOF + 0.50, -1, [], mat_ext="silver_metal", add_bands=False)
    rf.box_uvz(19.9, 47.4, 12.05, 33.6, Z_MEDIA_ROOF - 0.32, Z_MEDIA_ROOF, "tpo_roof", mat_bot="act_ceiling")
    for su in (25.0, 33.5, 42.0):
        for sv in (16.8, 23.0, 29.2):
            rf.box_uvz(su - 1.12, su + 1.12, sv - 1.12, sv + 1.12, Z_MEDIA_ROOF + 0.01, Z_MEDIA_ROOF + 0.55, "silver_metal")
            rf.box_uvz(su - 1.00, su + 1.00, sv - 1.00, sv + 1.00, Z_MEDIA_ROOF + 0.56, Z_MEDIA_ROOF + 0.68, "alum_frame")
            glz.quad_uvz((su - 0.94, sv - 0.94, Z_MEDIA_ROOF + 0.70), (su + 0.94, sv - 0.94, Z_MEDIA_ROOF + 0.70),
                         (su + 0.94, sv + 0.94, Z_MEDIA_ROOF + 0.70), (su - 0.94, sv + 0.94, Z_MEDIA_ROOF + 0.70), "kalwall")
    rf.box_uvz(47.52, 75.48, 12.05, 33.95, Z_MEDIA_ROOF - 0.32, Z_MEDIA_ROOF, "tpo_roof", mat_bot="act_ceiling")
    rf.box_uvz(75.52, 79.48, 28.55, 33.95, Z_MEDIA_ROOF - 0.32, Z_MEDIA_ROOF, "tpo_roof", mat_bot="act_ceiling")

    # 7. SE CAFETERIA & STAGE (NO clerestory windows behind rear stage back wall v in [-17.5..2.5] -> ZERO foliage behind stage!)
    _wall_with_openings(mb, glz, "v", 75.5, 75.5 + t, -27.0, -20.11, 0.0, Z_CAFE_ROOF + 0.50, -1, [(-25.5, -21.5, 1.18, 3.54, "win", 3, 3)], mat_in="wall_cmu", pier_bands=True)
    _wall_with_openings(mb, glz, "v", 75.5, 75.5 + t, -20.10, 9.5, 6.38, Z_CAFE_ROOF + 0.50, -1, [], mat_in="wall_cmu", add_bands=False)
    _wall_with_openings(mb, glz, "u", -27.0, -27.0 + t, 75.5 + t, 99.5, 0.0, Z_CAFE_ROOF + 0.50, -1, [
        (78.2, 81.2, 0.0, 2.35, "door"), (83.5, 89.5, 4.65, 6.45, "win", 5, 2), (91.5, 97.2, 4.65, 6.45, "win", 5, 2),
    ], mat_in="wall_cmu")
    rf.box_uvz(77.4, 82.0, -28.65, -27.04, 2.75, 2.98, "silver_metal")
    _wall_with_openings(mb, glz, "v", 99.5 - t, 99.5, -27.0 + t, 9.5, 0.0, Z_CAFE_ROOF + 0.50, +1, [
        (-24.8, -19.0, 4.65, 6.45, "win", 4, 2), (4.6, 8.2, 4.65, 6.45, "win", 3, 2),
    ], mat_in="wall_cmu")
    _wall_with_openings(mb, glz, "u", 9.5 - t, 9.5, 75.5 + t, 99.5 - t, 5.96, Z_CAFE_ROOF + 0.50, +1, [], add_bands=False)
    rf.box_uvz(75.9, 99.1, -26.6, 9.1, Z_CAFE_ROOF - 0.35, Z_CAFE_ROOF, "tpo_roof", mat_bot="truss_gray")
    _add_rtu(rf, 83.0, -14.0, 4.8, 3.8, Z_CAFE_ROOF, h=1.35)

    # 8. COMMERCIAL KITCHEN & SERVICE COURT
    _wall_with_openings(mb, glz, "v", 99.5 - t, 99.5, 9.51, 28.5, 0.0, 5.95, +1, [(16.0, 19.0, 0.0, 2.45, "door")], mat_in="wall_cmu")
    _wall_with_openings(mb, glz, "u", 28.5 - t, 28.5, 93.01, 99.5 - t, 0.0, 5.95, +1, [], mat_in="wall_cmu")
    rf.box_uvz(75.55, 99.1, 9.55, 28.1, 5.12, 5.45, "tpo_roof", mat_bot="act_ceiling")
    _add_rtu(rf, 85.0, 16.0, 4.4, 3.6, 5.45, h=1.25)
    mb.box_uvz(93.1, 99.5, 28.52, 28.88, 0.0, 3.85, "brick_ext")
    mb.box_uvz(99.14, 99.5, 28.90, 35.8, 0.0, 3.85, "brick_ext")
    mb.box_uvz(93.1, 99.5, 35.82, 36.18, 0.0, 3.85, "brick_ext")
    _add_rtu(rf, 94.2, 30.2, 3.8, 4.0, 0.0, h=2.40)

    # 9. ROBERT "LEFTY" TROYER COURT GYMNASIUM (100% sealed interior CMU walls — ZERO raw brick seams!)
    _wall_with_openings(mb, glz, "v", 47.5, 47.5 + t, 34.01, 63.2, 0.0, Z_GYM_ROOF + 0.55, -1, [
        (36.5, 44.5, 7.25, 9.45, "kalwall", 6, 2), (46.5, 54.5, 7.25, 9.45, "kalwall", 6, 2), (56.0, 61.5, 7.25, 9.45, "kalwall", 4, 2),
    ], mat_in="wall_cmu")
    _wall_with_openings(mb, glz, "u", 63.2 - t, 63.2, 47.5 + t, 79.5, 0.0, Z_GYM_ROOF + 0.55, +1, [
        (50.0, 58.0, 7.25, 9.45, "kalwall", 6, 2), (60.0, 68.0, 7.25, 9.45, "kalwall", 6, 2), (70.0, 77.5, 7.25, 9.45, "kalwall", 4, 2),
    ], mat_in="wall_cmu")
    _wall_with_openings(mb, glz, "v", 79.5 - t, 79.5, 57.22, 63.2 - t, 0.0, Z_GYM_ROOF + 0.55, +1, [
        (58.0, 62.2, 7.25, 9.45, "kalwall", 4, 2),
    ], mat_in="wall_cmu")
    _wall_with_openings(mb, glz, "v", 79.5 - t, 79.5, 34.01, 57.20, 6.88, Z_GYM_ROOF + 0.55, +1, [
        (37.0, 45.0, 7.25, 9.45, "kalwall", 6, 2), (47.0, 55.0, 7.25, 9.45, "kalwall", 6, 2),
    ], mat_in="wall_cmu", add_bands=False)
    _wall_with_openings(mb, glz, "u", 34.0, 34.0 + t, 47.5 + t, 79.5 - t, 0.0, Z_GYM_ROOF + 0.55, -1, [
        (59.0, 62.4, 0.0, 2.55, "open"), (50.5, 58.2, 7.25, 9.45, "kalwall", 6, 2),
        (63.0, 69.5, 7.25, 9.45, "kalwall", 5, 2), (71.0, 77.5, 7.25, 9.45, "kalwall", 5, 2),
    ], mat_ext="wall_white", mat_in="wall_cmu", add_bands=False)
    for pv in (45.5, 55.25):
        mb.box_uvz(47.18, 47.48, pv - 0.35, pv + 0.35, 0.02, 9.85, "brick_accent")
    for pu in (59.0, 69.0):
        mb.box_uvz(pu - 0.35, pu + 0.35, 63.22, 63.52, 0.02, 9.85, "brick_accent")
    rf.box_uvz(47.9, 79.1, 34.4, 62.8, Z_GYM_ROOF - 0.38, Z_GYM_ROOF, "tpo_roof", mat_bot="truss_gray")
    _add_rtu(rf, 56.0, 44.0, 5.2, 4.0, Z_GYM_ROOF, h=1.40)
    _add_rtu(rf, 67.0, 50.0, 5.2, 4.0, Z_GYM_ROOF, h=1.40)

    # 10. ORCHESTRA / STRINGS SUITE (full aluminum door jamb lining -> ZERO raw brick inside!)
    _wall_with_openings(mb, glz, "v", 93.0 - t, 93.0, 28.51, 57.2, 0.0, Z_MEDIA_ROOF + 0.50, +1, [
        (31.0, 36.5, 3.95, 5.55, "win", 4, 2), (39.0, 46.5, 3.95, 5.55, "win", 5, 2), (48.5, 54.8, 3.95, 5.55, "win", 4, 2),
    ], mat_in="wall_cmu")
    _wall_with_openings(mb, glz, "u", 57.2 - t, 57.2, 79.51, 93.0 - t, 0.0, Z_MEDIA_ROOF + 0.50, +1, [
        (84.5, 87.5, 0.0, 2.35, "door"),
    ], mat_in="wall_cmu")
    rf.box_uvz(83.8, 88.2, 57.24, 58.85, 2.75, 2.98, "silver_metal")
    rf.box_uvz(79.55, 92.6, 28.55, 56.8, Z_MEDIA_ROOF - 0.32, Z_MEDIA_ROOF, "tpo_roof", mat_bot="act_ceiling")

    return mb.finalize(coll), glz.finalize(coll), rf.finalize(coll)
