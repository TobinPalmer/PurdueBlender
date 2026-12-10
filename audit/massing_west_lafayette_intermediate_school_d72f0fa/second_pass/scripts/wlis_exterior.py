"""Exact 45-node OSM way/772742586 exterior shell, sloped crimson truss entry canopy, Kalwall silver commons, 3x3 skylights & rooftop RTUs for Rank 229: WLIS."""
import math
from wlis_config import (
    MeshBuilder, WALL_T, Z_WING_ROOF, Z_WING_PARAPET, Z_SPINE_TOP,
    Z_MEDIA_ROOF, Z_CAFE_ROOF, Z_GYM_ROOF, commons_roof_z, canopy_roof_z
)


def _add_window_unit(mb, glz, axis, fixed_c, a0, a1, z0, z1, ext_sign, cols=4, rows=3, is_kalwall=False):
    """Build full 4-sided aluminum frame + mullions + single-sheet outward-facing glazing with 0/0 SAT."""
    ft = 0.055
    fd = 0.09
    c0, c1 = fixed_c - fd * 0.5, fixed_c + fd * 0.5
    gm = "kalwall" if is_kalwall else "glass_clear"
    # 4 perimeter frame bars (disjoint corners!)
    if axis == "u":
        mb.box_uvz(a0 + 0.004, a1 - 0.004, c0, c1, z0 + 0.004, z0 + ft, "alum_frame")
        mb.box_uvz(a0 + 0.004, a1 - 0.004, c0, c1, z1 - ft, z1 - 0.004, "alum_frame")
        mb.box_uvz(a0 + 0.004, a0 + ft, c0, c1, z0 + ft + 0.004, z1 - ft - 0.004, "alum_frame")
        mb.box_uvz(a1 - ft, a1 - 0.004, c0, c1, z0 + ft + 0.004, z1 - ft - 0.004, "alum_frame")
    else:
        mb.box_uvz(c0, c1, a0 + 0.004, a1 - 0.004, z0 + 0.004, z0 + ft, "alum_frame")
        mb.box_uvz(c0, c1, a0 + 0.004, a1 - 0.004, z1 - ft, z1 - 0.004, "alum_frame")
        mb.box_uvz(c0, c1, a0 + 0.004, a0 + ft, z0 + ft + 0.004, z1 - ft - 0.004, "alum_frame")
        mb.box_uvz(c0, c1, a1 - ft, a1 - 0.004, z0 + ft + 0.004, z1 - ft - 0.004, "alum_frame")
    # Vertical & horizontal mullions cleanly offset on exterior/interior side of glass plane
    ia0, ia1 = a0 + ft + 0.008, a1 - ft - 0.008
    iz0, iz1 = z0 + ft + 0.008, z1 - ft - 0.008
    mw = 0.036
    mc0 = fixed_c + 0.012 if ext_sign > 0 else fixed_c - 0.044
    mc1 = fixed_c + 0.044 if ext_sign > 0 else fixed_c - 0.012
    for i in range(1, cols):
        ma = ia0 + (ia1 - ia0) * i / cols
        if axis == "u":
            mb.box_uvz(ma - mw * 0.5, ma + mw * 0.5, mc0, mc1, iz0, iz1, "alum_frame")
        else:
            mb.box_uvz(mc0, mc1, ma - mw * 0.5, ma + mw * 0.5, iz0, iz1, "alum_frame")
    for j in range(1, rows):
        mz = iz0 + (iz1 - iz0) * j / rows
        mcb0 = fixed_c - 0.044 if ext_sign > 0 else fixed_c + 0.012
        mcb1 = fixed_c - 0.012 if ext_sign > 0 else fixed_c + 0.044
        if axis == "u":
            mb.box_uvz(ia0, ia1, mcb0, mcb1, mz - mw * 0.5, mz + mw * 0.5, "alum_frame")
        else:
            mb.box_uvz(mcb0, mcb1, ia0, ia1, mz - mw * 0.5, mz + mw * 0.5, "alum_frame")
    # Single-sheet glazing quad at fixed_c with outward normal pointing toward ext_sign
    ga0, ga1, gz0, gz1 = a0 + ft + 0.003, a1 - ft - 0.003, z0 + ft + 0.003, z1 - ft - 0.003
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
    """Recessed aluminum-and-glass double school entrance door with mid rails & vertical pull handles."""
    ft = 0.065
    c0, c1 = fixed_c - 0.05, fixed_c + 0.05
    amid = 0.5 * (a0 + a1)
    # Outer jambs & header
    if axis == "u":
        mb.box_uvz(a0 + 0.004, a1 - 0.004, c0, c1, z1 - ft, z1 - 0.004, "alum_frame")
        mb.box_uvz(a0 + 0.004, a0 + ft, c0, c1, z0 + 0.004, z1 - ft - 0.004, "alum_frame")
        mb.box_uvz(a1 - ft, a1 - 0.004, c0, c1, z0 + 0.004, z1 - ft - 0.004, "alum_frame")
        # Kickplates & mid push bars on each leaf
        for la0, la1 in ((a0 + ft + 0.012, amid - 0.015), (amid + 0.015, a1 - ft - 0.012)):
            mb.box_uvz(la0, la1, c0 + 0.01, c1 - 0.01, z0 + 0.01, z0 + 0.30, "alum_frame")
            mb.box_uvz(la0, la1, c0 + 0.01, c1 - 0.01, z0 + 1.02, z0 + 1.12, "alum_frame")
            mb.box_uvz(la0, la0 + 0.055, c0 + 0.01, c1 - 0.01, z0 + 0.31, z1 - ft - 0.015, "alum_frame")
            mb.box_uvz(la1 - 0.055, la1, c0 + 0.01, c1 - 0.01, z0 + 0.31, z1 - ft - 0.015, "alum_frame")
            # Glass door lite
            ga0, ga1 = la0 + 0.06, la1 - 0.06
            if ext_sign < 0:
                glz.quad_uvz((ga0, fixed_c, z0 + 1.13), (ga1, fixed_c, z0 + 1.13), (ga1, fixed_c, z1 - ft - 0.02), (ga0, fixed_c, z1 - ft - 0.02), "glass_clear")
            else:
                glz.quad_uvz((ga1, fixed_c, z0 + 1.13), (ga0, fixed_c, z0 + 1.13), (ga0, fixed_c, z1 - ft - 0.02), (ga1, fixed_c, z1 - ft - 0.02), "glass_clear")
        # Exterior pull handles
        hc = fixed_c + ext_sign * 0.09
        mb.cyl_uvz(amid - 0.14, hc, z0 + 0.90, z0 + 1.28, 0.016, "chrome", segs=8)
        mb.cyl_uvz(amid + 0.14, hc, z0 + 0.90, z0 + 1.28, 0.016, "chrome", segs=8)
    else:
        mb.box_uvz(c0, c1, a0 + 0.004, a1 - 0.004, z1 - ft, z1 - 0.004, "alum_frame")
        mb.box_uvz(c0, c1, a0 + 0.004, a0 + ft, z0 + 0.004, z1 - ft - 0.004, "alum_frame")
        mb.box_uvz(c0, c1, a1 - ft, a1 - 0.004, z0 + 0.004, z1 - ft - 0.004, "alum_frame")
        for la0, la1 in ((a0 + ft + 0.012, amid - 0.015), (amid + 0.015, a1 - ft - 0.012)):
            mb.box_uvz(c0 + 0.01, c1 - 0.01, la0, la1, z0 + 0.01, z0 + 0.30, "alum_frame")
            mb.box_uvz(c0 + 0.01, c1 - 0.01, la0, la1, z0 + 1.02, z0 + 1.12, "alum_frame")
            mb.box_uvz(c0 + 0.01, c1 - 0.01, la0, la0 + 0.055, z0 + 0.31, z1 - ft - 0.015, "alum_frame")
            mb.box_uvz(c0 + 0.01, c1 - 0.01, la1 - 0.055, la1, z0 + 0.31, z1 - ft - 0.015, "alum_frame")
            ga0, ga1 = la0 + 0.06, la1 - 0.06
            if ext_sign > 0:
                glz.quad_uvz((fixed_c, ga0, z0 + 1.13), (fixed_c, ga1, z0 + 1.13), (fixed_c, ga1, z1 - ft - 0.02), (fixed_c, ga0, z1 - ft - 0.02), "glass_clear")
            else:
                glz.quad_uvz((fixed_c, ga1, z0 + 1.13), (fixed_c, ga0, z0 + 1.13), (fixed_c, ga0, z1 - ft - 0.02), (fixed_c, ga1, z1 - ft - 0.02), "glass_clear")
        hc = fixed_c + ext_sign * 0.09
        mb.cyl_uvz(hc, amid - 0.14, z0 + 0.90, z0 + 1.28, 0.016, "chrome", segs=8)
        mb.cyl_uvz(hc, amid + 0.14, z0 + 0.90, z0 + 1.28, 0.016, "chrome", segs=8)


def _wall_with_openings(mb, glz, axis, c0, c1, a0, a1, z0, z1, ext_sign, openings,
                        mat_ext="brick_ext", mat_in="wall_white", add_bands=True, coping=True):
    """Build exterior wall sliced cleanly around openings (0/0 SAT), w/ twin limestone bands & metal coping."""
    ops = sorted(openings, key=lambda o: o[0])
    cmid = 0.5 * (c0 + c1)
    cext = c1 if ext_sign > 0 else c0
    band_c0 = (cext + 0.008) if ext_sign > 0 else (cext - 0.036)
    band_c1 = (cext + 0.036) if ext_sign > 0 else (cext - 0.008)

    def _emit_solid(sa0, sa1, sz0, sz1, is_pier=False):
        if sa1 <= sa0 + 0.01 or sz1 <= sz0 + 0.01:
            return
        kw = {"mat_top": "silver_metal" if (coping and sz1 >= z1 - 0.02) else mat_ext}
        if axis == "u":
            kw["mat_pos_v" if ext_sign > 0 else "mat_neg_v"] = mat_ext
            kw["mat_neg_v" if ext_sign > 0 else "mat_pos_v"] = mat_in
            mb.box_uvz(sa0, sa1, c0, c1, sz0, sz1, mat_ext, **kw)
            if add_bands and sz0 <= 0.05 and sz1 >= 0.55:
                mb.box_uvz(sa0 + 0.004, sa1 - 0.004, band_c0, band_c1, 0.02, 0.52, "cast_stone")
            if add_bands and sz0 <= 0.90 and sz1 >= 1.18:
                mb.box_uvz(sa0 + 0.004, sa1 - 0.004, band_c0, band_c1, 0.92, 1.15, "limestone")
            if add_bands and sz0 <= 3.56 and sz1 >= 3.88:
                mb.box_uvz(sa0 + 0.004, sa1 - 0.004, band_c0, band_c1, 3.58, 3.85, "limestone")
        else:
            kw["mat_pos_u" if ext_sign > 0 else "mat_neg_u"] = mat_ext
            kw["mat_neg_u" if ext_sign > 0 else "mat_pos_u"] = mat_in
            mb.box_uvz(c0, c1, sa0, sa1, sz0, sz1, mat_ext, **kw)
            if add_bands and sz0 <= 0.05 and sz1 >= 0.55:
                mb.box_uvz(band_c0, band_c1, sa0 + 0.004, sa1 - 0.004, 0.02, 0.52, "cast_stone")
            if add_bands and sz0 <= 0.90 and sz1 >= 1.18:
                mb.box_uvz(band_c0, band_c1, sa0 + 0.004, sa1 - 0.004, 0.92, 1.15, "limestone")
            if add_bands and sz0 <= 3.56 and sz1 >= 3.88:
                mb.box_uvz(band_c0, band_c1, sa0 + 0.004, sa1 - 0.004, 3.58, 3.85, "limestone")

    cur = a0
    for op in ops:
        oa0, oa1, oz0, oz1, kind = op[:5]
        extra = op[5:] if len(op) > 5 else ()
        if oa0 > cur + 0.01:
            _emit_solid(cur, oa0, z0, z1, is_pier=True)
        # Below & above opening
        if oz0 > z0 + 0.01:
            _emit_solid(oa0, oa1, z0, oz0)
        if z1 > oz1 + 0.01:
            _emit_solid(oa0, oa1, oz1, z1)
        if kind == "win":
            cols = extra[0] if len(extra) > 0 else 4
            rows = extra[1] if len(extra) > 1 else 3
            _add_window_unit(mb, glz, axis, cmid, oa0, oa1, oz0, oz1, ext_sign, cols=cols, rows=rows, is_kalwall=False)
        elif kind == "kalwall":
            cols = extra[0] if len(extra) > 0 else 6
            rows = extra[1] if len(extra) > 1 else 2
            _add_window_unit(mb, glz, axis, cmid, oa0, oa1, oz0, oz1, ext_sign, cols=cols, rows=rows, is_kalwall=True)
        elif kind == "door":
            _add_double_door(mb, glz, axis, cmid, oa0, oa1, oz0, oz1, ext_sign)
        cur = max(cur, oa1)
    if a1 > cur + 0.01:
        _emit_solid(cur, a1, z0, z1, is_pier=True)
    # Crisp protruding silver parapet metal coping cap
    if coping:
        cc0, cc1 = c0 - 0.04, c1 + 0.04
        if axis == "u":
            mb.box_uvz(a0 - 0.02, a1 + 0.02, cc0, cc1, z1 + 0.006, z1 + 0.12, "silver_metal")
        else:
            mb.box_uvz(cc0, cc1, a0 - 0.02, a1 + 0.02, z1 + 0.006, z1 + 0.12, "silver_metal")


def _add_truss_uvz(mb, u_center, v0, v1, z_bot, z_top, mat="crimson_steel", chord=0.14, n_panels=8):
    """Build a crisp open-web steel roof truss spanning v0..v1 at u_center."""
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
    """Build projecting end-of-wing vestibule bay with recessed double glass doors & crimson canopy."""
    t = WALL_T
    p_len = 3.2
    c_near = edge_c
    c_far = edge_c + proj_dir * p_len
    c_lo, c_hi = min(c_near, c_far), max(c_near, c_far)
    mid_a = 0.5 * (a0 + a1)
    # Slab & roof
    if axis == "u":
        mb.box_uvz(a0, a1, c_lo, c_hi, -0.035, 0.0, "concrete")
        mb.box_uvz(a0 + t, a1 - t, c_lo + t, c_hi - t, z_top - 0.32, z_top - 0.02, "tpo_roof", mat_bot="act_ceiling")
        # Side walls
        _wall_with_openings(mb, glz, "v", a0, a0 + t, c_lo + t, c_hi - t, 0.0, z_top, -1, [], coping=True)
        _wall_with_openings(mb, glz, "v", a1 - t, a1, c_lo + t, c_hi - t, 0.0, z_top, +1, [], coping=True)
        # Front door wall
        fc0, fc1 = (c_far - t, c_far) if proj_dir > 0 else (c_far, c_far + t)
        _wall_with_openings(mb, glz, "u", fc0, fc1, a0, a1, 0.0, z_top, proj_dir, [
            (mid_a - 1.25, mid_a + 1.25, 0.0, 2.35, "door"),
        ], coping=True)
        # Crimson cantilevered door overhang canopy
        cc0 = c_far + 0.04 if proj_dir > 0 else c_far - 1.65
        cc1 = c_far + 1.65 if proj_dir > 0 else c_far - 0.04
        mb.box_uvz(mid_a - 2.1, mid_a + 2.1, cc0, cc1, 2.75, 2.98, "crimson_steel")
    else:
        mb.box_uvz(c_lo, c_hi, a0, a1, -0.035, 0.0, "concrete")
        mb.box_uvz(c_lo + t, c_hi - t, a0 + t, a1 - t, z_top - 0.32, z_top - 0.02, "tpo_roof", mat_bot="act_ceiling")
        _wall_with_openings(mb, glz, "u", a0, a0 + t, c_lo + t, c_hi - t, 0.0, z_top, -1, [], coping=True)
        _wall_with_openings(mb, glz, "u", a1 - t, a1, c_lo + t, c_hi - t, 0.0, z_top, +1, [], coping=True)
        fc0, fc1 = (c_far - t, c_far) if proj_dir > 0 else (c_far, c_far + t)
        _wall_with_openings(mb, glz, "v", fc0, fc1, a0, a1, 0.0, z_top, proj_dir, [
            (mid_a - 1.25, mid_a + 1.25, 0.0, 2.35, "door"),
        ], coping=True)
        cc0 = c_far + 0.04 if proj_dir > 0 else c_far - 1.65
        cc1 = c_far + 1.65 if proj_dir > 0 else c_far - 0.04
        mb.box_uvz(cc0, cc1, mid_a - 2.1, mid_a + 2.1, 2.75, 2.98, "crimson_steel")


def _add_rtu(mb, u0, v0, du, dv, z_roof, h=1.25):
    mb.box_uvz(u0, u0 + du, v0, v0 + dv, z_roof + 0.02, z_roof + 0.24, "dark_metal")
    mb.box_uvz(u0 + 0.08, u0 + du - 0.08, v0 + 0.08, v0 + dv - 0.08, z_roof + 0.25, z_roof + h, "silver_metal")
    mb.box_uvz(u0 + 0.30, u0 + du - 0.30, v0 + 0.30, v0 + dv - 0.30, z_roof + h + 0.01, z_roof + h + 0.14, "dark_metal")


def build_exterior(coll, mats):
    mb = MeshBuilder("WLIS_Exterior_Shell", mats)
    glz = MeshBuilder("WLIS_Exterior_Glazing", mats)
    rf = MeshBuilder("WLIS_Roof_And_Canopy", mats)
    t = WALL_T

    # 1. Structural Foundation Slabs (non-overlapping exact 45-node orthogonal zones, Z = -0.18 .. 0.0)
    slab_zones = [
        (-78.2, -12.8, -12.0, 12.0),   # NW Wing
        (-12.8, 11.6, -74.3, -12.01), # SW Wing
        (-12.4, 11.8, 12.01, 75.4),   # NE Wing
        (-12.79, 19.5, -12.0, 12.0),  # Central X-Hub
        (19.51, 50.5, -20.1, 12.0),   # Admin + Spine
        (50.51, 75.5, -20.1, 12.0),   # Sloped Silver Commons Hall
        (19.51, 47.5, 12.01, 34.0),   # Media Center
        (47.51, 75.5, 12.01, 34.0),   # Core Link / Locker Corridor
        (75.51, 99.5, -27.0, 9.5),    # SE Cafeteria & Stage
        (75.51, 99.5, 9.51, 28.5),    # Kitchen / Mechanical
        (75.51, 79.49, 28.51, 33.99), # Core-to-Gym Connector Slab
        (47.51, 79.5, 34.01, 63.2),   # Robert "Lefty" Troyer Court Gymnasium
        (79.51, 93.0, 28.51, 57.2),   # Orchestra & Athletic Support
    ]
    for u0, u1, v0, v1 in slab_zones:
        mb.box_uvz(u0, u1, v0, v1, -0.035, 0.0, "concrete")

    # 2. THREE 1-STORY ACADEMIC WINGS (Grades 4, 5, 6) + Projecting End Vestibules
    # NW Wing (Grade 4): u in [-78.2, -12.8], v in [-12.0, +12.0]
    nw_wins = [(-74.0 + i * 10.2, -69.6 + i * 10.2, 1.18, 3.54, "win", 4, 3) for i in range(6)]
    _wall_with_openings(mb, glz, "u", -12.0, -12.0 + t, -78.2, -12.8, 0.0, Z_WING_PARAPET, -1, nw_wins)
    _wall_with_openings(mb, glz, "u", 12.0 - t, 12.0, -78.2, -12.8, 0.0, Z_WING_PARAPET, +1, nw_wins)
    _wall_with_openings(mb, glz, "v", -78.2, -78.2 + t, -12.0 + t, 12.0 - t, 0.0, Z_WING_PARAPET, -1, [
        (-4.2, 2.2, 0.0, 3.60, "open"),
    ])
    _add_end_vestibule(mb, glz, "v", -78.2, -4.2, 2.2, -1)
    rf.box_uvz(-77.8, -12.82, -11.6, 11.6, Z_WING_ROOF - 0.35, Z_WING_ROOF, "tpo_roof", mat_bot="act_ceiling")
    _add_rtu(rf, -62.0, -4.5, 4.2, 3.2, Z_WING_ROOF)
    _add_rtu(rf, -32.0, 2.2, 4.2, 3.2, Z_WING_ROOF)

    # SW Wing (Grade 5 — Showcase Classroom & STEM Lab!): u in [-12.8, +11.6], v in [-74.3, -12.0]
    sw_wins = [(-70.2 + i * 9.8, -65.8 + i * 9.8, 1.18, 3.54, "win", 4, 3) for i in range(6)]
    _wall_with_openings(mb, glz, "v", -12.8, -12.8 + t, -74.3, -12.01, 0.0, Z_WING_PARAPET, -1, sw_wins)
    _wall_with_openings(mb, glz, "v", 11.6 - t, 11.6, -74.3, -12.01, 0.0, Z_WING_PARAPET, +1, sw_wins)
    _wall_with_openings(mb, glz, "u", -74.3, -74.3 + t, -12.8 + t, 11.6 - t, 0.0, Z_WING_PARAPET, -1, [
        (-4.7, 3.1, 0.0, 3.60, "open"),
    ])
    _add_end_vestibule(mb, glz, "u", -74.3, -4.7, 3.1, -1)
    rf.box_uvz(-12.4, 11.2, -73.9, -12.05, Z_WING_ROOF - 0.35, Z_WING_ROOF, "tpo_roof", mat_bot="act_ceiling")
    _add_rtu(rf, -4.0, -56.0, 3.4, 4.2, Z_WING_ROOF)
    _add_rtu(rf, 2.5, -28.0, 3.4, 4.2, Z_WING_ROOF)

    # NE Wing (Grade 6): u in [-12.4, +11.8], v in [+12.0, +75.4]
    ne_wins = [(15.8 + i * 9.8, 20.2 + i * 9.8, 1.18, 3.54, "win", 4, 3) for i in range(6)]
    _wall_with_openings(mb, glz, "v", -12.4, -12.4 + t, 12.01, 75.4, 0.0, Z_WING_PARAPET, -1, ne_wins)
    _wall_with_openings(mb, glz, "v", 11.8 - t, 11.8, 12.01, 75.4, 0.0, Z_WING_PARAPET, +1, ne_wins)
    _wall_with_openings(mb, glz, "u", 75.4 - t, 75.4, -12.4 + t, 11.8 - t, 0.0, Z_WING_PARAPET, +1, [
        (-3.8, 4.5, 0.0, 3.60, "open"),
    ])
    _add_end_vestibule(mb, glz, "u", 75.4, -3.8, 4.5, +1)
    rf.box_uvz(-12.0, 11.4, 12.05, 75.0, Z_WING_ROOF - 0.35, Z_WING_ROOF, "tpo_roof", mat_bot="act_ceiling")
    _add_rtu(rf, -3.5, 32.0, 3.4, 4.2, Z_WING_ROOF)
    _add_rtu(rf, 2.5, 58.0, 3.4, 4.2, Z_WING_ROOF)

    # 3. CENTRAL X-HUB, FRONT ADMIN WING & SOARING CRIMSON-STEEL CLERESTORY SPINE
    # X-Hub perimeter corners connecting wings to Admin & Media Center
    _wall_with_openings(mb, glz, "u", -12.0, -12.0 + t, 11.62, 19.5, 0.0, Z_WING_PARAPET, -1, [(13.5, 17.5, 1.18, 3.54, "win", 3, 3)])
    _wall_with_openings(mb, glz, "u", 12.0 - t, 12.0, 11.82, 19.5, 0.0, Z_WING_PARAPET, +1, [(13.5, 17.5, 1.18, 3.54, "win", 3, 3)])
    # Lower roof decks flanking the central clerestory spine (spine v in [-4.2, +4.2] stays 100% open!)
    rf.box_uvz(-12.75, 19.48, -11.6, -4.25, Z_WING_ROOF - 0.35, Z_WING_ROOF, "tpo_roof", mat_bot="act_ceiling")
    rf.box_uvz(-12.75, 19.48, 4.25, 11.6, Z_WING_ROOF - 0.35, Z_WING_ROOF, "tpo_roof", mat_bot="act_ceiling")
    rf.box_uvz(-12.75, -4.05, -4.24, 4.24, Z_WING_ROOF - 0.35, Z_WING_ROOF, "tpo_roof", mat_bot="act_ceiling")
    rf.box_uvz(19.90, 50.45, -19.70, -4.25, Z_WING_ROOF - 0.35, Z_WING_ROOF, "tpo_roof", mat_bot="act_ceiling")
    rf.box_uvz(19.90, 50.45, 4.25, 11.95, Z_WING_ROOF - 0.35, Z_WING_ROOF, "tpo_roof", mat_bot="act_ceiling")

    # Front Admin SW Facade (left of Main Entry, 1:1 Schmidt Associates photo!)
    _wall_with_openings(mb, glz, "v", 19.5, 19.5 + t, -20.1, -12.01, 0.0, Z_WING_PARAPET, -1, [(-18.2, -14.2, 1.18, 3.54, "win", 3, 3)])
    admin_ops = [
        (22.0, 26.2, 1.18, 3.54, "win", 4, 3),
        (28.2, 32.4, 1.18, 3.54, "win", 4, 3),
        (34.4, 38.6, 1.18, 3.54, "win", 4, 3),
        (40.6, 44.6, 1.18, 3.54, "win", 4, 3),
        (46.2, 50.5, 0.0, 4.05, "open"),  # Left half of Main Entry Vestibule!
    ]
    _wall_with_openings(mb, glz, "u", -20.1, -20.1 + t, 19.5, 50.5, 0.0, Z_WING_PARAPET, -1, admin_ops)

    # Soaring Raised Crimson-Steel Clerestory Spine (u in [-4.0, 50.5], v in [-4.2, +4.2], Z = 4.68..8.45)
    spine_wins = [(-2.0 + i * 8.4, 4.8 + i * 8.4, 5.25, 7.55, "win", 4, 2) for i in range(6)]
    _wall_with_openings(mb, glz, "u", -4.2, -4.2 + t, -4.0, 50.5, Z_WING_ROOF + 0.04, Z_SPINE_TOP, -1, spine_wins, mat_ext="silver_metal", add_bands=False)
    _wall_with_openings(mb, glz, "u", 4.2 - t, 4.2, -4.0, 50.5, Z_WING_ROOF + 0.04, Z_SPINE_TOP, +1, spine_wins, mat_ext="silver_metal", add_bands=False)
    _wall_with_openings(mb, glz, "v", -4.0, -4.0 + t, -4.2 + t, 4.2 - t, Z_WING_ROOF + 0.04, Z_SPINE_TOP, -1, [(-2.8, 2.8, 5.25, 7.55, "win", 4, 2)], mat_ext="silver_metal", add_bands=False)
    rf.box_uvz(-3.6, 50.4, -3.8, 3.8, Z_SPINE_TOP - 0.35, Z_SPINE_TOP - 0.02, "tpo_roof", mat_bot="act_ceiling")
    # 13 Iconic Crimson-Red Open-Web Steel Trusses spanning the soaring spine corridor!
    for idx in range(13):
        _add_truss_uvz(rf, -1.5 + idx * 4.1, -3.82, 3.82, 6.95, 7.82, mat="crimson_steel", chord=0.14, n_panels=8)

    # 4. ICONIC CANTILEVERED SLOPED CRIMSON-RED STEEL MAIN ENTRY CANOPY & GLAZED VESTIBULE
    # Full-height glazed Main Entry Portal across u in [46.2, 54.4] at v = -20.1
    _add_double_door(mb, glz, "u", -19.92, 48.0, 50.4, 0.0, 2.45, -1)
    _add_double_door(mb, glz, "u", -19.92, 50.6, 53.0, 0.0, 2.45, -1)
    _add_window_unit(mb, glz, "u", -19.92, 46.22, 47.96, 0.0, 2.45, -1, cols=2, rows=2)
    _add_window_unit(mb, glz, "u", -19.92, 53.04, 54.38, 0.0, 2.45, -1, cols=2, rows=2)
    _add_window_unit(mb, glz, "u", -19.92, 46.22, 54.38, 2.48, 4.02, -1, cols=6, rows=1)
    # Crisp crimson 'WEST LAFAYETTE INTERMEDIATE SCHOOL' lettering cleanly centered between canopy piers!
    rf.box_uvz(47.1, 53.7, -20.32, -20.16, 4.10, 5.42, "limestone")
    rf.sign_uvz((47.5, -20.36, 4.18), (53.3, -20.36, 4.18), (53.3, -20.36, 5.34), (47.5, -20.36, 5.34), "tex_entry_letters")
    # Sloped Crimson-Steel Canopy Roof Deck (slopes UP left-to-right: u=45.6 Z=7.05 -> u=54.8 Z=9.45!)
    cu0, cu1, cv0, cv1 = 45.6, 54.8, -27.8, -20.15
    z_l, z_r = canopy_roof_z(cu0), canopy_roof_z(cu1)
    rf.slab_slope_uvz([(cu0, cv0, z_l), (cu1, cv0, z_r), (cu1, cv1, z_r), (cu0, cv1, z_l)], 0.36, "tpo_roof", mat_bot="silver_metal", mat_edge="crimson_steel")
    # Front crimson open-web steel fascia truss sloping left-to-right
    rf.cyl_axis_uvz((cu0 + 0.12, cv0 + 0.25, z_l - 0.42), (cu1 - 0.12, cv0 + 0.25, z_r - 0.42), 0.11, "crimson_steel", segs=8)
    rf.cyl_axis_uvz((cu0 + 0.12, cv0 + 0.25, z_l - 1.15), (cu1 - 0.12, cv0 + 0.25, z_r - 1.15), 0.11, "crimson_steel", segs=8)
    for k in range(7):
        ua = cu0 + 0.35 + k * ((cu1 - cu0 - 0.70) / 7.0)
        ub = cu0 + 0.35 + (k + 1) * ((cu1 - cu0 - 0.70) / 7.0)
        za = canopy_roof_z(ua)
        zb = canopy_roof_z(ub)
        pa = (ua, cv0 + 0.25, za - (0.46 if k % 2 == 0 else 1.10))
        pb = (ub, cv0 + 0.25, zb - (1.10 if k % 2 == 0 else 0.46))
        rf.cyl_axis_uvz(pa, pb, 0.045, "crimson_steel", segs=6)
    # Side & interior crimson open-web trusses supporting the canopy from building wall out to front piers
    for tu in (46.2, 49.0, 51.6, 54.2):
        zt = canopy_roof_z(tu)
        _add_truss_uvz(rf, tu, cv0 + 0.38, cv1 - 0.15, zt - 1.15, zt - 0.40, mat="crimson_steel", chord=0.11, n_panels=5)
    # Two iconic brick-and-limestone entry piers + crimson columns supporting canopy front
    for pu in (46.2, 54.2):
        zp = canopy_roof_z(pu)
        mb.box_uvz(pu - 0.44, pu + 0.44, -27.25, -26.35, 0.008, 2.08, "brick_ext")
        mb.box_uvz(pu - 0.50, pu + 0.50, -27.31, -26.29, 2.09, 2.26, "limestone")
        rf.cyl_uvz(pu, -26.80, 2.27, zp - 1.18, 0.15, "crimson_steel", segs=12, smooth=True)

    # 5. SLOPED SILVER-METAL COMMONS & KALWALL CLERESTORY ENTRY HALL (u in [50.5, 75.5], v in [-20.1, +12.0])
    # Sloped standing-seam silver roof (9.15 m at u=50.5 -> 6.35 m at u=75.46!)
    su0, su1, sv0, sv1 = 50.3, 75.46, -20.7, 12.2
    rf.slab_slope_uvz([(su0, sv0, commons_roof_z(su0)), (su1, sv0, commons_roof_z(su1)),
                       (su1, sv1, commons_roof_z(su1)), (su0, sv1, commons_roof_z(su0))],
                      0.34, "silver_metal", mat_bot="act_ceiling", mat_edge="silver_metal")
    # Standing-seam silver roof ribs
    for rv in range(-20, 12, 2):
        rf.cyl_axis_uvz((su0 + 0.15, rv + 0.5, commons_roof_z(su0) + 0.04),
                        (su1 - 0.15, rv + 0.5, commons_roof_z(su1) + 0.04), 0.035, "silver_metal", segs=4)
    # SW Front Facade (right of Main Entry): brick piers + storefront glass + continuous glowing Kalwall clerestory!
    comm_ops = [
        (50.5, 54.4, 0.0, 4.05, "open"),  # Right half of Main Entry Vestibule!
        (55.4, 59.8, 0.15, 3.65, "win", 4, 3),
        (61.0, 65.4, 0.15, 3.65, "win", 4, 3),
        (66.6, 71.0, 0.15, 3.65, "win", 4, 3),
        (72.0, 74.6, 0.15, 3.65, "win", 3, 3),
    ]
    _wall_with_openings(mb, glz, "u", -20.1, -20.1 + t, 50.5, 75.5, 0.0, 3.90, -1, comm_ops, coping=False)
    # Continuous Kalwall translucent polycarbonate ribbon (Z = 3.92..5.45) along u=54.5..75.4
    _wall_with_openings(mb, glz, "u", -20.1, -20.1 + t, 50.5, 75.5, 3.92, 5.48, -1, [
        (54.6, 75.0, 3.96, 5.42, "kalwall", 14, 2),
    ], mat_ext="silver_metal", add_bands=False, coping=False)
    # Sleek continuous sloped silver-metal upper facade trapezoid (ZERO stair-stepping!)
    z_sp_l = commons_roof_z(50.5) - 0.38
    z_sp_r = commons_roof_z(75.46) - 0.38
    mb.quad_uvz((50.5, -20.1, 5.50), (75.46, -20.1, 5.50), (75.46, -20.1, z_sp_r), (50.5, -20.1, z_sp_l), "silver_metal")
    mb.quad_uvz((75.46, -20.1 + t, 5.50), (50.5, -20.1 + t, 5.50), (50.5, -20.1 + t, z_sp_l), (75.46, -20.1 + t, z_sp_r), "wall_white")
    mb.quad_uvz((50.5, -20.1, z_sp_l), (75.46, -20.1, z_sp_r), (75.46, -20.1 + t, z_sp_r), (50.5, -20.1 + t, z_sp_l), "silver_metal")
    mb.quad_uvz((50.5, -20.1 + t, 5.50), (50.5, -20.1, 5.50), (50.5, -20.1, z_sp_l), (50.5, -20.1 + t, z_sp_l), "silver_metal")
    mb.quad_uvz((75.46, -20.1, 5.50), (75.46, -20.1 + t, 5.50), (75.46, -20.1 + t, z_sp_r), (75.46, -20.1, z_sp_r), "silver_metal")
    # Seal north roof-step transom at v = 11.98 between Sloped Silver Commons & Core Link (strictly u=50.5..71.5!)
    z_nl = commons_roof_z(50.5) - 0.42
    mb.quad_uvz((50.5, 11.98, 6.37), (71.5, 11.98, 6.37), (71.5, 11.98, 6.40), (50.5, 11.98, z_nl), "silver_metal")
    mb.quad_uvz((71.5, 11.66, 6.37), (50.5, 11.66, 6.37), (50.5, 11.66, z_nl), (71.5, 11.66, 6.40), "wall_white")
    # High West silver-metal clerestory closure wall at u = 50.5 above Admin Wing (cleanly below sloped roof soffit!)
    _wall_with_openings(mb, glz, "v", 50.5, 50.5 + t, -20.1 + t, -4.22, 5.18, 8.58, -1, [
        (-19.0, -5.4, 5.45, 7.65, "kalwall", 8, 2),
    ], mat_ext="silver_metal", add_bands=False, coping=False)
    _wall_with_openings(mb, glz, "v", 50.5, 50.5 + t, 4.22, 12.0, 6.38, 8.58, -1, [
        (5.0, 11.2, 6.55, 8.15, "kalwall", 4, 1),
    ], mat_ext="silver_metal", add_bands=False, coping=False)

    # 6. SUNLIT MEDIA CENTER / LIBRARY (u in [19.5, 47.5], v in [12.0, 34.0]) + 3x3 ROOF SKYLIGHT MONITORS!
    _wall_with_openings(mb, glz, "v", 19.5, 19.5 + t, 12.01, 34.0, 0.0, Z_MEDIA_ROOF + 0.50, -1, [
        (14.5, 20.0, 0.55, 3.55, "win", 4, 3),
        (21.8, 27.3, 0.55, 3.55, "win", 4, 3),
        (28.8, 32.6, 0.55, 3.55, "win", 3, 3),
    ])
    _wall_with_openings(mb, glz, "u", 34.0 - t, 34.0, 19.5 + t, 47.5, 0.0, Z_MEDIA_ROOF + 0.50, +1, [
        (21.4, 26.8, 0.55, 3.55, "win", 4, 3),
        (28.6, 34.0, 0.55, 3.55, "win", 4, 3),
        (35.8, 41.2, 0.55, 3.55, "win", 4, 3),
        (42.8, 46.2, 0.55, 3.55, "win", 3, 3),
    ])
    # Media Center white TPO roof deck + 9 Square Skylight Monitors (3x3 grid matching Esri z20 aerial!)
    rf.box_uvz(19.9, 47.4, 12.05, 33.6, Z_MEDIA_ROOF - 0.32, Z_MEDIA_ROOF, "tpo_roof", mat_bot="act_ceiling")
    for su in (25.0, 33.5, 42.0):
        for sv in (16.8, 23.0, 29.2):
            rf.box_uvz(su - 1.12, su + 1.12, sv - 1.12, sv + 1.12, Z_MEDIA_ROOF + 0.01, Z_MEDIA_ROOF + 0.55, "silver_metal")
            rf.box_uvz(su - 1.00, su + 1.00, sv - 1.00, sv + 1.00, Z_MEDIA_ROOF + 0.56, Z_MEDIA_ROOF + 0.68, "alum_frame")
            glz.quad_uvz((su - 0.94, sv - 0.94, Z_MEDIA_ROOF + 0.69), (su + 0.94, sv - 0.94, Z_MEDIA_ROOF + 0.69),
                         (su + 0.94, sv + 0.94, Z_MEDIA_ROOF + 0.69), (su - 0.94, sv + 0.94, Z_MEDIA_ROOF + 0.69), "kalwall")
    # Core link roof between Media Center & Kitchen + Core-to-Gym connector roof (watertight!)
    rf.box_uvz(47.52, 75.48, 12.05, 33.95, Z_MEDIA_ROOF - 0.32, Z_MEDIA_ROOF, "tpo_roof", mat_bot="act_ceiling")
    rf.box_uvz(75.52, 79.48, 28.55, 33.95, Z_MEDIA_ROOF - 0.32, Z_MEDIA_ROOF, "tpo_roof", mat_bot="act_ceiling")

    # 7. SE CAFETERIA & RAISED PERFORMANCE STAGE (u in [75.5, 99.5], v in [-27.0, +9.5], Z_roof=7.95)
    _wall_with_openings(mb, glz, "v", 75.5, 75.5 + t, -27.0, -20.11, 0.0, Z_CAFE_ROOF + 0.50, -1, [
        (-25.5, -21.5, 1.18, 3.54, "win", 3, 3),
    ])
    # Watertight upper west Cafeteria roof-step closure wall above Sloped Silver Commons (Z = 6.38..8.45)!
    _wall_with_openings(mb, glz, "v", 75.5, 75.5 + t, -20.10, 9.5, 6.38, Z_CAFE_ROOF + 0.50, -1, [], mat_in="wall_cmu", add_bands=False)
    _wall_with_openings(mb, glz, "u", -27.0, -27.0 + t, 75.5 + t, 99.5, 0.0, Z_CAFE_ROOF + 0.50, -1, [
        (78.2, 81.2, 0.0, 2.35, "door"),
        (83.5, 89.5, 4.65, 6.45, "win", 5, 2),
        (91.5, 97.2, 4.65, 6.45, "win", 5, 2),
    ])
    rf.box_uvz(77.4, 82.0, -28.65, -27.04, 2.75, 2.98, "crimson_steel")
    _wall_with_openings(mb, glz, "v", 99.5 - t, 99.5, -27.0 + t, 9.5, 0.0, Z_CAFE_ROOF + 0.50, +1, [
        (-24.0, -17.5, 4.65, 6.45, "win", 5, 2),
        (-15.0, -8.5, 4.65, 6.45, "win", 5, 2),
        (-6.0, 0.5, 4.65, 6.45, "win", 5, 2),
        (2.5, 7.8, 4.65, 6.45, "win", 4, 2),
    ])
    _wall_with_openings(mb, glz, "u", 9.5 - t, 9.5, 75.5 + t, 99.5 - t, 5.96, Z_CAFE_ROOF + 0.50, +1, [], add_bands=False)
    rf.box_uvz(75.9, 99.1, -26.6, 9.1, Z_CAFE_ROOF - 0.35, Z_CAFE_ROOF, "tpo_roof", mat_bot="truss_gray")
    _add_rtu(rf, 83.0, -14.0, 4.8, 3.8, Z_CAFE_ROOF, h=1.35)

    # 8. COMMERCIAL KITCHEN & SERVICE YARD (u in [75.5, 99.5], v in [9.5, 28.5], Z_roof=5.45)
    _wall_with_openings(mb, glz, "v", 99.5 - t, 99.5, 9.51, 28.5, 0.0, 5.95, +1, [
        (16.0, 19.0, 0.0, 2.45, "door"),
    ])
    _wall_with_openings(mb, glz, "u", 28.5 - t, 28.5, 93.01, 99.5 - t, 0.0, 5.95, +1, [])
    rf.box_uvz(75.55, 99.1, 9.55, 28.1, 5.12, 5.45, "tpo_roof", mat_bot="act_ceiling")
    _add_rtu(rf, 85.0, 16.0, 4.4, 3.6, 5.45, h=1.25)
    # Brick-walled mechanical screen yard east of Orchestra
    mb.box_uvz(93.1, 99.5, 28.52, 28.88, 0.0, 3.85, "brick_ext")
    mb.box_uvz(99.14, 99.5, 28.90, 35.8, 0.0, 3.85, "brick_ext")
    mb.box_uvz(93.1, 99.5, 35.82, 36.18, 0.0, 3.85, "brick_ext")
    _add_rtu(rf, 94.2, 30.2, 3.8, 4.0, 0.0, h=2.40)

    # 9. ROBERT "LEFTY" TROYER COURT GYMNASIUM (u in [47.5, 79.5], v in [34.0, 63.2], Z_roof=10.65)
    _wall_with_openings(mb, glz, "v", 47.5, 47.5 + t, 34.01, 63.2, 0.0, Z_GYM_ROOF + 0.55, -1, [
        (36.5, 44.5, 7.15, 9.45, "kalwall", 6, 2),
        (46.5, 54.5, 7.15, 9.45, "kalwall", 6, 2),
        (56.0, 61.5, 7.15, 9.45, "kalwall", 4, 2),
    ], mat_in="wall_cmu")
    _wall_with_openings(mb, glz, "u", 63.2 - t, 63.2, 47.5 + t, 79.5, 0.0, Z_GYM_ROOF + 0.55, +1, [
        (50.0, 58.0, 7.15, 9.45, "kalwall", 6, 2),
        (60.0, 68.0, 7.15, 9.45, "kalwall", 6, 2),
        (70.0, 77.5, 7.15, 9.45, "kalwall", 6, 2),
    ], mat_in="wall_cmu")
    _wall_with_openings(mb, glz, "v", 79.5 - t, 79.5, 57.22, 63.2 - t, 0.0, Z_GYM_ROOF + 0.55, +1, [
        (58.0, 62.2, 7.15, 9.45, "kalwall", 4, 2),
    ], mat_in="wall_cmu")
    _wall_with_openings(mb, glz, "v", 79.5 - t, 79.5, 34.01, 57.20, 6.88, Z_GYM_ROOF + 0.55, +1, [
        (37.0, 45.0, 7.25, 9.45, "kalwall", 6, 2),
        (47.0, 55.0, 7.25, 9.45, "kalwall", 6, 2),
    ], mat_in="wall_cmu", add_bands=False)
    _wall_with_openings(mb, glz, "u", 34.0, 34.0 + t, 47.5 + t, 79.5 - t, 0.0, Z_GYM_ROOF + 0.55, -1, [
        (59.0, 62.6, 0.0, 2.55, "open"),
        (50.5, 58.5, 7.25, 9.45, "kalwall", 6, 2),
        (60.5, 68.5, 7.25, 9.45, "kalwall", 6, 2),
        (70.5, 77.5, 7.25, 9.45, "kalwall", 6, 2),
    ], mat_ext="wall_white", mat_in="wall_cmu", add_bands=False)
    # Architectural brick pilasters cleanly centered on SOLID piers between Gym Kalwall bays!
    for pv in (45.5, 55.25):
        mb.box_uvz(47.18, 47.48, pv - 0.35, pv + 0.35, 0.02, 9.85, "brick_accent")
    for pu in (59.0, 69.0):
        mb.box_uvz(pu - 0.35, pu + 0.35, 63.22, 63.52, 0.02, 9.85, "brick_accent")
    rf.box_uvz(47.9, 79.1, 34.4, 62.8, Z_GYM_ROOF - 0.38, Z_GYM_ROOF, "tpo_roof", mat_bot="truss_gray")
    _add_rtu(rf, 56.0, 44.0, 5.2, 4.0, Z_GYM_ROOF, h=1.40)
    _add_rtu(rf, 67.0, 50.0, 5.2, 4.0, Z_GYM_ROOF, h=1.40)

    # 10. ORCHESTRA / STRINGS SUITE & ATHLETIC SUPPORT (u in [79.5, 93.0], v in [28.5, 57.2], Z_roof=6.35)
    _wall_with_openings(mb, glz, "v", 93.0 - t, 93.0, 28.51, 57.2, 0.0, Z_MEDIA_ROOF + 0.50, +1, [
        (31.0, 36.5, 3.95, 5.55, "win", 4, 2),
        (39.0, 46.5, 3.95, 5.55, "win", 5, 2),
        (48.5, 54.8, 3.95, 5.55, "win", 4, 2),
    ], mat_in="wall_cmu")
    _wall_with_openings(mb, glz, "u", 57.2 - t, 57.2, 79.51, 93.0 - t, 0.0, Z_MEDIA_ROOF + 0.50, +1, [
        (84.5, 87.5, 0.0, 2.35, "door"),
    ], mat_in="wall_cmu")
    rf.box_uvz(83.8, 88.2, 57.24, 58.85, 2.75, 2.98, "crimson_steel")
    rf.box_uvz(79.55, 92.6, 28.55, 56.8, Z_MEDIA_ROOF - 0.32, Z_MEDIA_ROOF, "tpo_roof", mat_bot="act_ceiling")

    return mb.finalize(coll), glz.finalize(coll), rf.finalize(coll)
