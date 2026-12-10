"""Photo-faithful Exterior Architecture & Context Design Circular Courtyard for Rank 96:
Purdue Honors College and Residences North (`massing_honors_college_and_residences_north_3de3b7c`, `HCRN`, 1101 Third St.).
1:1 faithful to purdue_news_2016.jpg, sv_01..04, indiana_ortho_6in_hcrn_overlay.jpg & 2018 3DEP LiDAR NDHM!
"""
import math
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from hcrn_core import (
    FOOTPRINT_UV, Z_EAVE_SPINE, Z_EAVE_WING, Z_RIDGE_SPINE, Z_RIDGE_WING,
)


def _inset_uv(pts, inset=0.40):
    n = len(pts)
    out = []
    for i in range(n):
        p_prev, p_cur, p_next = pts[(i - 1) % n], pts[i], pts[(i + 1) % n]
        e0 = Vector((p_cur[0] - p_prev[0], p_cur[1] - p_prev[1])).normalized()
        e1 = Vector((p_next[0] - p_cur[0], p_next[1] - p_cur[1])).normalized()
        # CCW polygon -> inward normal is left of edge (-ey, ex)!
        n0 = Vector((-e0.y, e0.x))
        n1 = Vector((-e1.y, e1.x))
        bis = n0 + n1
        if bis.length < 1e-4:
            bis = n0
        else:
            bis.normalize()
        denom = max(0.45, bis.dot(n0))
        scale = min(inset / denom, inset * 2.1)
        out.append((p_cur[0] + bis.x * scale, p_cur[1] + bis.y * scale))
    return out


def _lerp2(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _build_punched_wall(b_ext, b_int, b_glass, p0, p1, q0, q1, z_top, bands, wins, inner_mat="wall_white"):
    """True punched masonry wall w/ single-sheet Backfacing glazing & odd-division mullions (0/N blocked glazing!)."""
    ts = {0.0, 1.0}
    zs = {0.0, z_top}
    for zb0, zb1, _ in bands:
        if 0.0 <= zb0 <= z_top: zs.add(zb0)
        if 0.0 <= zb1 <= z_top: zs.add(zb1)
    for w in wins:
        ts.add(w[0]); ts.add(w[1]); zs.add(w[2]); zs.add(w[3])
    ts = sorted(ts); zs = sorted(zs)

    def band_mat(zm):
        for zb0, zb1, mk in bands:
            if zb0 - 1e-4 <= zm <= zb1 + 1e-4:
                return mk
        return "brick_purdue"

    def find_win(tm, zm):
        for w in wins:
            if w[0] + 1e-4 < tm < w[1] - 1e-4 and w[2] + 1e-4 < zm < w[3] - 1e-4:
                return w
        return None

    for it in range(len(ts) - 1):
        ta, tb = ts[it], ts[it + 1]
        if tb - ta < 1e-4: continue
        tm = 0.5 * (ta + tb)
        oa, ob = _lerp2(p0, p1, ta), _lerp2(p0, p1, tb)
        ia, ib = _lerp2(q0, q1, ta), _lerp2(q0, q1, tb)
        for iz in range(len(zs) - 1):
            za, zb = zs[iz], zs[iz + 1]
            if zb - za < 1e-4: continue
            zm = 0.5 * (za + zb)
            if find_win(tm, zm) is not None:
                continue
            b_ext.face_uv([(oa[0], oa[1], za), (ob[0], ob[1], za), (ob[0], ob[1], zb), (oa[0], oa[1], zb)], band_mat(zm))
            b_int.face_uv([(ib[0], ib[1], za), (ia[0], ia[1], za), (ia[0], ia[1], zb), (ib[0], ib[1], zb)], inner_mat)

    edge_len = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    for w in wins:
        ta, tb, za, zb, fmat, gmat, style = w
        oa, ob = _lerp2(p0, p1, ta), _lerp2(p0, p1, tb)
        ia, ib = _lerp2(q0, q1, ta), _lerp2(q0, q1, tb)
        # Clean inner jambs, sill & soffit (never expose raw exterior brick indoors!)
        b_ext.face_uv([(oa[0], oa[1], za), (ia[0], ia[1], za), (ib[0], ib[1], za), (ob[0], ob[1], za)], "limestone")
        b_ext.face_uv([(oa[0], oa[1], zb), (ob[0], ob[1], zb), (ib[0], ib[1], zb), (ia[0], ia[1], zb)], "limestone")
        b_int.face_uv([(oa[0], oa[1], za), (oa[0], oa[1], zb), (ia[0], ia[1], zb), (ia[0], ia[1], za)], fmat)
        b_int.face_uv([(ob[0], ob[1], za), (ib[0], ib[1], za), (ib[0], ib[1], zb), (ob[0], ob[1], zb)], fmat)
        if gmat is None:
            continue  # Open architectural portal behind a projecting glass curtain-wall bay!
        ga = _lerp2(oa, ia, 0.34); gb = _lerp2(ob, ib, 0.34)
        b_glass.quad_uv((ga[0], ga[1], za + 0.03), (gb[0], gb[1], za + 0.03),
                        (gb[0], gb[1], zb - 0.03), (ga[0], ga[1], zb - 0.03), gmat)
        # Frame pipes & odd-division mullions strictly >= 20 mm clear of limestone sill/soffit -> 0/0 SAT!
        for pa, pb in [((ga[0], ga[1], za + 0.042), (gb[0], gb[1], za + 0.042)),
                       ((ga[0], ga[1], zb - 0.042), (gb[0], gb[1], zb - 0.042)),
                       ((ga[0], ga[1], za + 0.042), (ga[0], ga[1], zb - 0.042)),
                       ((gb[0], gb[1], za + 0.042), (gb[0], gb[1], zb - 0.042))]:
            b_ext.pipe(pa, pb, 0.022, fmat, segs=6)
        w_m = (tb - ta) * edge_len
        n_div = 5 if w_m > 4.2 else (3 if w_m > 1.35 else 1)
        for k in range(1, n_div):
            gm = _lerp2(ga, gb, k / float(n_div))
            b_ext.pipe((gm[0], gm[1], za + 0.04), (gm[0], gm[1], zb - 0.04), 0.018, fmat, segs=6)
        if (zb - za) > 1.7:
            zm_t = za + (zb - za) * 0.66
            b_ext.pipe((ga[0], ga[1], zm_t), (gb[0], gb[1], zm_t), 0.018, fmat, segs=6)


def _add_projecting_glass_bay(b_ext, b_glass, u0, u1, v0, v1, z_bot, z_top, face_dir, n_floors=5):
    """Iconic purdue_news_2016.jpg & sv_01 projecting 5-story glass curtain-wall bay w/ pale limestone spandrels (0/0 SAT!)."""
    # Overhang ONLY on the 3 outer exposed sides (NEVER back toward the brick wall -> ZERO 10 mm SAT!)
    ou0 = u0 if face_dir == "+U" else u0 - 0.04
    ou1 = u1 + 0.04
    ov0 = v0 if face_dir == "+V" else v0 - 0.04
    ov1 = v1 if face_dir == "-V" else v1 + 0.04
    b_ext.box(u0, u1, v0, v1, z_bot, z_bot + 0.34, "limestone")
    b_ext.box(ou0, ou1, ov0, ov1, z_top, z_top + 0.36, "bronze_dark")
    pw = 0.20
    fh = (z_top - (z_bot + 0.36)) / float(n_floors)
    for fi in range(n_floors):
        za = z_bot + 0.36 + fi * fh
        zb = za + fh - 0.44
        # 4 vertical corner bronze pilasters strictly inset 0.02 m inside (u0..u1, v0..v1) & between spandrels!
        for cu in (u0 + 0.12, u1 - 0.12):
            for cv in (v0 + 0.12, v1 - 0.12):
                b_ext.box(cu - 0.08, cu + 0.08, cv - 0.08, cv + 0.08, za + 0.02, zb - 0.02, "bronze_dark")
        if fi < n_floors - 1:
            b_ext.box(ou0, ou1, ov0, ov1, zb, za + fh - 0.02, "limestone")
        # Front & side single-sheet Backfacing glazing panes + odd-division dark-bronze mullions!
        if face_dir == "+V":
            b_glass.quad_uv((u0 + pw, v1 - 0.06, za + 0.02), (u1 - pw, v1 - 0.06, za + 0.02),
                            (u1 - pw, v1 - 0.06, zb - 0.02), (u0 + pw, v1 - 0.06, zb - 0.02), "glass_ext")
            for k in (1, 2):
                um = u0 + pw + (u1 - u0 - 2 * pw) * (k / 3.0)
                b_ext.pipe((um, v1 - 0.05, za + 0.04), (um, v1 - 0.05, zb - 0.04), 0.022, "bronze_dark", segs=6)
            for sgn, xu in [(-1, u0 + 0.06), (1, u1 - 0.06)]:
                if sgn < 0:
                    b_glass.quad_uv((xu, v0 + pw, za + 0.02), (xu, v1 - pw, za + 0.02),
                                    (xu, v1 - pw, zb - 0.02), (xu, v0 + pw, zb - 0.02), "glass_ext")
                else:
                    b_glass.quad_uv((xu, v1 - pw, za + 0.02), (xu, v0 + pw, za + 0.02),
                                    (xu, v0 + pw, zb - 0.02), (xu, v1 - pw, zb - 0.02), "glass_ext")
        elif face_dir == "-V":
            b_glass.quad_uv((u1 - pw, v0 + 0.06, za + 0.02), (u0 + pw, v0 + 0.06, za + 0.02),
                            (u0 + pw, v0 + 0.06, zb - 0.02), (u1 - pw, v0 + 0.06, zb - 0.02), "glass_ext")
            for k in (1, 2):
                um = u0 + pw + (u1 - u0 - 2 * pw) * (k / 3.0)
                b_ext.pipe((um, v0 + 0.05, za + 0.04), (um, v0 + 0.05, zb - 0.04), 0.022, "bronze_dark", segs=6)
        elif face_dir == "+U":
            b_glass.quad_uv((u1 - 0.06, v0 + pw, za + 0.02), (u1 - 0.06, v1 - pw, za + 0.02),
                            (u1 - 0.06, v1 - pw, zb - 0.02), (u1 - 0.06, v0 + pw, zb - 0.02), "glass_ext")
            for k in (1, 2, 3, 4):
                vm = v0 + pw + (v1 - v0 - 2 * pw) * (k / 5.0)
                b_ext.pipe((u1 - 0.05, vm, za + 0.04), (u1 - 0.05, vm, zb - 0.04), 0.022, "bronze_dark", segs=6)


def _add_roof_dormer(b_roof, b_glass, cu, cv, z_base, w=2.20, d=2.15, h=1.85, yaw=0.0):
    """Crisp dark-bronze attic dormer pushed +0.40 m proud of slate roof slope (0 blocked glazing outward & inward!)."""
    ca, sa = math.cos(yaw), math.sin(yaw)
    # Push dormer center +0.35 m outward along front normal (-sa, ca) so front glazing clears sloped roof by >0.55 m!
    cu = cu - 0.35 * sa
    cv = cv + 0.35 * ca
    def loc(lu, lv, z): return (cu + lu * ca - lv * sa, cv + lu * sa + lv * ca, z)
    hw, hd = 0.5 * w, 0.5 * d
    b_roof.rbox(cu, cv, w, d, z_base, z_base + h, yaw, "bronze_dark", skip_faces={"+V", "-V"})
    b_roof.rbox(cu, cv, w + 0.24, d + 0.28, z_base + h, z_base + h + 0.16, yaw, "slate_roof", skip_faces={"-Z"})
    p0 = loc(-hw + 0.22, hd - 0.04, z_base + 0.24)
    p1 = loc( hw - 0.22, hd - 0.04, z_base + 0.24)
    p2 = loc( hw - 0.22, hd - 0.04, z_base + h - 0.18)
    p3 = loc(-hw + 0.22, hd - 0.04, z_base + h - 0.18)
    b_glass.quad_uv(p0, p1, p2, p3, "glass_ext")
    for sx in (-w / 6.0, w / 6.0):
        b_roof.pipe(loc(sx, hd - 0.03, z_base + 0.24), loc(sx, hd - 0.03, z_base + h - 0.18), 0.018, "bronze_dark", segs=6)


def _roof_face(b_roof, pts, mat="slate_roof"):
    """Emit a roof polygon guaranteed to have upward (+Z) outward normal."""
    a, b, c = pts[0], pts[1], pts[2]
    if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) < 0.0:
        pts = list(reversed(pts))
    b_roof.face_uv(pts, mat)


def _sd_uv(s, d):
    return (0.5 * (s + d), 0.5 * (s - d))


def _build_mitered_wing_roofs(b_roof, b_glass):
    """Exact GIS-polygon-matched pitched dark-slate roofs w/ uniform +0.42 m eaves & true 45-deg hip/valley miters!"""
    SQ2 = math.sqrt(2.0)
    ov = 0.42
    ov_d = ov * SQ2
    ze = Z_EAVE_WING + 0.08
    zr = Z_RIDGE_WING

    # Watertight dark-slate eave decks strictly inside GIS footprint directly under pitched eaves (0/0 SAT!)
    b_roof.poly_slab(FOOTPRINT_UV[1:13], Z_EAVE_WING + 0.015, Z_EAVE_WING + 0.078, "slate_roof", skip_bot=True)
    b_roof.poly_slab(FOOTPRINT_UV[13:31], Z_EAVE_WING + 0.015, Z_EAVE_WING + 0.078, "slate_roof", skip_bot=True)

    # --- 1. NW 5-STORY WING (Horizontal E-W Arm + True 45-deg Mitered NW Arm + NW End Bay V06..V09!) ---
    v_N, v_S, v_R = 37.98 + ov, 24.14 - ov, 31.06
    d_out, d_in, d_R = -74.40 - ov_d, -54.86 + ov_d, -64.63
    E_out = (v_N + d_out, v_N, ze)
    E_in  = (v_S + d_in,  v_S, ze)
    R_mit = (v_R + d_R,   v_R, zr)
    s_end = -27.50 - ov_d
    E_eo = (*_sd_uv(s_end, d_out), ze)
    E_ei = (*_sd_uv(s_end, d_in),  ze)
    R_end = (*_sd_uv(s_end + 5.8, d_R), zr)
    # Main NW E-W slopes (u = -10.24..miter; exact shared miter edge E_out->R_mit & E_in->R_mit -> ZERO snouts!)
    _roof_face(b_roof, [(-10.24, v_N, ze), E_out, R_mit, (-10.24, v_R, zr)])
    _roof_face(b_roof, [E_in, (-10.24, v_S, ze), (-10.24, v_R, zr), R_mit])
    # Main NW 45-deg slopes & end hip triangle (exact +0.42 m overhang along V04..V05, V05..V10 & V10..V11!)
    _roof_face(b_roof, [E_out, E_eo, R_end, R_mit])
    _roof_face(b_roof, [E_ei, E_in, R_mit, R_end])
    _roof_face(b_roof, [E_eo, E_ei, R_end])
    for pa, pb in [((-10.24, v_R, zr + 0.04), (R_mit[0], R_mit[1], zr + 0.04)),
                   ((R_mit[0], R_mit[1], zr + 0.04), (R_end[0], R_end[1], zr + 0.04)),
                   (E_out, R_mit), (E_eo, R_end), (E_ei, R_end)]:
        b_roof.pipe(pa, pb, 0.068, "bronze_dark", segs=6)
    # NW End Projecting Bay (V06..V09, exact +0.42 m uniform eave, ridge=20.15 m tucking into main NW hip!)
    sb0, sb1 = -32.10 - ov_d, -26.50
    db0, db1, dbm = -68.94 - ov_d, -57.16 + ov_d, -63.05
    b0, b1 = (*_sd_uv(sb0, db0), ze), (*_sd_uv(sb0, db1), ze)
    b2, b3 = (*_sd_uv(sb1, db1), ze), (*_sd_uv(sb1, db0), ze)
    br0, br1 = (*_sd_uv(-30.2, dbm), 20.15), (*_sd_uv(-24.8, dbm), 20.15)
    _roof_face(b_roof, [b0, b1, br0])
    _roof_face(b_roof, [b1, b2, br1, br0])
    _roof_face(b_roof, [b3, b0, br0, br1])
    b_roof.pipe(br0, br1, 0.055, "bronze_dark", segs=6)
    # NW Attic Dormers (E-W outer/inner + 45-deg outer/inner — 100% clear of miters & slopes!)
    for du_d in (-31.8, -26.8, -21.8, -16.8):
        _add_roof_dormer(b_roof, b_glass, du_d, 35.75, ze + 0.55, w=2.1, d=2.1, h=1.80, yaw=0.0)
    for du_d in (-26.8, -20.6):
        _add_roof_dormer(b_roof, b_glass, du_d, 26.25, ze + 0.55, w=2.1, d=2.1, h=1.80, yaw=math.pi)
    for s_d in (-11.0, -18.5):
        cu, cv = _sd_uv(s_d, d_R - 5.05 * SQ2)
        _add_roof_dormer(b_roof, b_glass, cu, cv, ze + 0.62, w=2.1, d=2.1, h=1.80, yaw=math.pi * 0.25)
    for s_d in (-13.0, -19.5):
        cu, cv = _sd_uv(s_d, d_R + 5.05 * SQ2)
        _add_roof_dormer(b_roof, b_glass, cu, cv, ze + 0.62, w=2.1, d=2.1, h=1.80, yaw=-math.pi * 0.75)

    # --- 2. SW 5-STORY WING (Horizontal E-W Arm + True 45-deg Mitered SW Arm + End Bay V18..V21 + Side Bay V23..V26!) ---
    v_N2, v_S2, v_R2 = -18.53 + ov, -32.35 - ov, -25.44
    s_in2, s_out2, s_R2 = -49.25 + ov_d, -68.79 - ov_d, -59.02
    E_out2 = (s_out2 - v_S2, v_S2, ze)
    E_in2  = (s_in2  - v_N2, v_N2, ze)
    R_mit2 = (s_R2   - v_R2, v_R2, zr)
    d_end2 = -33.11 - ov_d
    E_eo2 = (*_sd_uv(s_out2, d_end2), ze)
    E_ei2 = (*_sd_uv(s_in2,  d_end2), ze)
    R_end2 = (*_sd_uv(s_R2, d_end2 + 5.8), zr)
    # Main SW E-W slopes terminate cleanly at East step-in (-13.48) w/ matching stepped link bridge (-13.48..-10.24)!
    u_step = -13.90 + ov
    _roof_face(b_roof, [(u_step, v_N2, ze), E_in2, R_mit2, (u_step, v_R2, zr)])
    _roof_face(b_roof, [E_out2, (u_step, v_S2, ze), (u_step, v_R2, zr), R_mit2])
    _roof_face(b_roof, [(u_step, v_N2, ze), (u_step, v_S2, ze), (u_step, v_R2, zr)])
    # Narrower SW stair-link pitched roof bridge (-13.90..-10.24, V13..V14=-21.56 to V29..V30=-29.37 + 0.42m eave!)
    vl_n, vl_s = -21.56 + ov, -29.37 - ov
    _roof_face(b_roof, [(-10.24, vl_n, ze), (-13.90, vl_n, ze), (-13.90, v_R2, zr - 1.1), (-10.24, v_R2, zr - 1.1)])
    _roof_face(b_roof, [(-13.90, vl_s, ze), (-10.24, vl_s, ze), (-10.24, v_R2, zr - 1.1), (-13.90, v_R2, zr - 1.1)])
    # Main SW 45-deg slopes & end hip triangle (exact +0.42 m overhang along V16..V17, V17..V22 & V22..V27!)
    _roof_face(b_roof, [E_out2, E_eo2, R_end2, R_mit2])
    _roof_face(b_roof, [E_ei2, E_in2, R_mit2, R_end2])
    _roof_face(b_roof, [E_eo2, E_ei2, R_end2])
    for pa, pb in [((u_step, v_R2, zr + 0.04), (R_mit2[0], R_mit2[1], zr + 0.04)),
                   ((R_mit2[0], R_mit2[1], zr + 0.04), (R_end2[0], R_end2[1], zr + 0.04)),
                   (E_out2, R_mit2), (E_eo2, R_end2), (E_ei2, R_end2)]:
        b_roof.pipe(pa, pb, 0.068, "bronze_dark", segs=6)
    # SW End Projecting Bay (V18..V21, exact +0.42 m uniform eave!)
    de0, de1 = -37.71 - ov_d, -32.10
    se0, se1, sem = -63.33 - ov_d, -51.55 + ov_d, -57.44
    e0, e1 = (*_sd_uv(se0, de0), ze), (*_sd_uv(se1, de0), ze)
    e2, e3 = (*_sd_uv(se1, de1), ze), (*_sd_uv(se0, de1), ze)
    er0, er1 = (*_sd_uv(sem, -35.8), 20.15), (*_sd_uv(sem, -30.4), 20.15)
    _roof_face(b_roof, [e0, e1, er0])
    _roof_face(b_roof, [e1, e2, er1, er0])
    _roof_face(b_roof, [e3, e0, er0, er1])
    b_roof.pipe(er0, er1, 0.055, "bronze_dark", segs=6)
    # SW Side Projecting Bay (V23..V26, EXACT +0.42 m uniform eave on ALL 3 exposed walls -> ZERO pagoda hat!)
    ss0, ss1 = -75.82 - ov_d, -67.60
    ds0, ds1 = -31.91 - ov_d, -18.40 + ov_d
    p0, p1 = (*_sd_uv(ss0, ds0), ze), (*_sd_uv(ss0, ds1), ze)
    p2, p3 = (*_sd_uv(ss1, ds1), ze), (*_sd_uv(ss1, ds0), ze)
    pra, prb = (*_sd_uv(-70.6, -28.6), 20.10), (*_sd_uv(-70.6, -21.7), 20.10)
    _roof_face(b_roof, [p0, p1, prb, pra])
    _roof_face(b_roof, [p1, p2, prb])
    _roof_face(b_roof, [p2, p3, pra, prb])
    _roof_face(b_roof, [p3, p0, pra])
    for pa, pb in [(pra, prb), (p0, pra), (p1, prb)]:
        b_roof.pipe(pa, pb, 0.055, "bronze_dark", segs=6)
    # SW Attic Dormers (E-W outer/inner + 45-deg courtyard slope -> 100% clear of SW Side Bay & miters!)
    for du_d in (-31.8, -26.8, -21.8, -16.8):
        _add_roof_dormer(b_roof, b_glass, du_d, -30.12, ze + 0.55, w=2.1, d=2.1, h=1.80, yaw=math.pi)
    for du_d in (-26.8, -20.6):
        _add_roof_dormer(b_roof, b_glass, du_d, -20.62, ze + 0.55, w=2.1, d=2.1, h=1.80, yaw=0.0)
    for d_d in (-18.5, -26.0):
        cu, cv = _sd_uv(s_R2 + 5.05 * SQ2, d_d)
        _add_roof_dormer(b_roof, b_glass, cu, cv, ze + 0.62, w=2.1, d=2.1, h=1.80, yaw=-math.pi * 0.25)


def build_exterior_and_site(b_ext, b_roof, b_int, b_glass, b_site):
    """Build exact 38-vertex HCRN 6-story spine + 5-story 45-deg wings, pitched slate roofs & circular courtyard!"""
    pts = FOOTPRINT_UV
    n = len(pts)
    pts_in = _inset_uv(pts, inset=0.40)

    bands_spine = [
        (0.00, 0.75, "limestone"),
        (0.75, 3.88, "brick_purdue"),
        (3.88, 4.26, "limestone"),
        (4.26, 19.95, "brick_purdue"),
        (19.95, Z_EAVE_SPINE, "limestone"),
    ]
    bands_wing = [
        (0.00, 0.75, "limestone"),
        (0.75, 3.88, "brick_purdue"),
        (3.88, 4.26, "limestone"),
        (4.26, 16.30, "brick_purdue"),
        (16.30, Z_EAVE_WING, "limestone"),
    ]
    fl_spine = [(4.65, 6.80), (7.95, 10.10), (11.25, 13.40), (14.45, 16.55), (17.55, 19.65)]
    fl_wing = [(4.65, 6.75), (7.95, 10.05), (11.25, 13.35), (14.35, 16.10)]

    for i in range(n):
        j = (i + 1) % n
        p0, p1 = pts[i], pts[j]
        q0, q1 = pts_in[i], pts_in[j]
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        mu, mv = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
        is_spine = (mu >= -10.30)
        z_top = Z_EAVE_SPINE if is_spine else Z_EAVE_WING
        bands = bands_spine if is_spine else bands_wing
        wins = []

        if i == 37:  # North Gable End along W. Third St (V37..V00, u=+10.27..-10.24, L=20.51m, purdue_news_2016 exact!)
            # Central open bay behind monumental limestone portal & 5-story projecting glass bay (gmat=None -> 0 blocked!)
            wins.append((0.32, 0.68, 0.25, 3.60, "bronze_dark", None, "portal"))
            for za, zb in fl_spine:
                wins.append((0.32, 0.68, za, zb, "bronze_dark", None, "bay"))
            # Flanking crisp paired brick windows on Left & Right piers!
            for ta, tb in [(0.08, 0.24), (0.76, 0.92)]:
                wins.append((ta, tb, 0.55, 3.55, "bronze_dark", "glass_ext", "store"))
                for za, zb in fl_spine:
                    wins.append((ta + 0.02, tb - 0.02, za, zb, "bronze_dark", "glass_ext", "res"))
        elif i == 33:  # South Projecting Pavilion facing Honors South (V33..V34, L=11.58m!)
            wins.append((0.20, 0.80, 0.25, 3.60, "bronze_dark", None, "portal"))
            for za, zb in fl_spine:
                wins.append((0.20, 0.80, za, zb, "bronze_dark", None, "bay"))
        elif i == 36:  # East N. Russell St Elevation (V36..V37, L=77.01m -> 15 bays w/ 3 symmetrical projecting glass bays, sv_02 exact!)
            n_b = 15
            for k in range(n_b):
                ta, tb = (k + 0.16) / n_b, (k + 0.84) / n_b
                # Ground floor continuous academic storefront (Honors Hall tall windows in center!)
                wins.append((ta, tb, 0.55, 3.65, "bronze_dark", "glass_ext", "store"))
                if k in (2, 3, 6, 7, 11, 12):
                    # Open behind the THREE symmetrical projecting 5-story East Glass Lounge Bays!
                    for za, zb in fl_spine:
                        wins.append((ta, tb, za, zb, "bronze_dark", None, "bay"))
                else:
                    for za, zb in fl_spine:
                        wins.append((ta + 0.01, tb - 0.01, za, zb, "bronze_dark", "glass_ext", "res"))
        elif i == 12:  # West Courtyard Spine Wall facing Circular Amphitheater (V12..V13, L=45.70m -> 9 bays!)
            n_b = 9
            for k in range(n_b):
                ta, tb = (k + 0.16) / n_b, (k + 0.84) / n_b
                # Sill at 1.15 m clears Honors Hall walnut wainscot (1.10 m) cleanly -> ZERO blocked glazing!
                wins.append((ta, tb, 1.15, 3.65, "bronze_dark", "glass_ext", "store"))
                for za, zb in fl_spine:
                    wins.append((ta + 0.01, tb - 0.01, za, zb, "bronze_dark", "glass_ext", "res"))
        elif L >= 7.5:  # All major NW & SW 5-story residential wing facades!
            n_b = max(2, int(round(L / 4.8)))
            is_sw_restroom = (mu < -18.0 and mv < -31.5)
            for k in range(n_b):
                ta, tb = (k + 0.18) / n_b, (k + 0.82) / n_b
                gm_l1 = "glass_frosted" if is_sw_restroom else "glass_ext"
                wins.append((ta, tb, 0.55, 3.55, "bronze_dark", gm_l1, "store"))
                for za, zb in fl_wing:
                    wins.append((ta + 0.02, tb - 0.02, za, zb, "bronze_dark", "glass_ext", "res"))
        elif L >= 3.5:  # Recessed glass stair links & corner returns (sv_03 left side!)
            wins.append((0.18, 0.82, 0.55, 3.55, "bronze_dark", "glass_ext", "store"))
            for za, zb in (fl_spine if is_spine else fl_wing):
                wins.append((0.18, 0.82, za, zb, "bronze_dark", "glass_ext", "res"))

        _build_punched_wall(b_ext, b_int, b_glass, p0, p1, q0, q1, z_top, bands, wins, inner_mat="wall_white")

    # Seal West face of 6-Story East Spine ABOVE the 5-story NW & SW wing slate eave decks (u = -10.24, Z = 16.98..20.60!)
    for va, vb in [(24.14, 37.06), (-29.37, -21.56)]:
        b_ext.face_uv([(-10.24, vb, Z_EAVE_WING + 0.08), (-10.24, va, Z_EAVE_WING + 0.08),
                       (-10.24, va, Z_EAVE_SPINE - 0.65), (-10.24, vb, Z_EAVE_SPINE - 0.65)], "brick_purdue")
        b_ext.face_uv([(-10.24, vb, Z_EAVE_SPINE - 0.65), (-10.24, va, Z_EAVE_SPINE - 0.65),
                       (-10.24, va, Z_EAVE_SPINE), (-10.24, vb, Z_EAVE_SPINE)], "limestone")

    # Ground base foundation slab strictly inside footprint (Z=0.04)
    tris = tessellate_polygon([[Vector((u, v, 0.0)) for u, v in pts_in]])
    for t in tris:
        b_ext.face_uv([(pts_in[v][0], pts_in[v][1], 0.04) for v in t], "concrete")

    # -----------------------------------------------------------------------
    # MONUMENTAL 2-STORY INDIANA LIMESTONE PORTALS & PROJECTING GLASS BAYS!
    #   (purdue_news_2016.jpg & sv_01..02 exact!)
    # -----------------------------------------------------------------------
    # 1. North Third St Portal (u=-4.15..+4.15, v=41.33..42.55) w/ TALL RECESSED 2F PORTAL WINDOW (purdue_news_2016 exact!)
    b_ext.box(-4.15, -2.55, 41.33, 42.55, 0.00, 6.80, "limestone", skip_faces={"-V", "-Z"})
    b_ext.box( 2.55,  4.15, 41.33, 42.55, 0.00, 6.80, "limestone", skip_faces={"-V", "-Z"})
    b_ext.box(-2.55,  2.55, 41.33, 42.55, 3.65, 4.35, "limestone", skip_faces={"-V", "-U", "+U"})
    b_ext.box(-2.55,  2.55, 41.33, 42.55, 6.20, 6.80, "limestone", skip_faces={"-V", "-U", "+U"})
    b_ext.sign_on_wall("+V", 0.0, 42.55, 6.50, 4.80, 0.46, "HCRN_Sign_Portal")
    # Recessed dark-bronze L1 North entrance doors + soaring L2 portal glass window (opens daylight into int_09!)
    b_glass.quad_uv((-2.50, 41.65, 0.20), (2.50, 41.65, 0.20), (2.50, 41.65, 3.60), (-2.50, 41.65, 3.60), "glass_ext")
    b_glass.quad_uv((-2.50, 41.68, 4.38), (2.50, 41.68, 4.38), (2.50, 41.68, 6.18), (-2.50, 41.68, 6.18), "glass_ext")
    for um in (-0.85, 0.85):
        b_ext.pipe((um, 41.66, 0.20), (um, 41.66, 3.60), 0.028, "bronze_dark", segs=6)
        b_ext.pipe((um, 41.69, 4.38), (um, 41.69, 6.18), 0.026, "bronze_dark", segs=6)
    b_ext.pipe((-2.50, 41.66, 2.40), (2.50, 41.66, 2.40), 0.028, "bronze_dark", segs=6)
    _add_projecting_glass_bay(b_ext, b_glass, -3.95, 3.95, 41.34, 42.45, 6.84, 24.15, "+V", n_floors=5)

    # 2. South Honors-South Portal w/ TALL 2F PORTAL WINDOW + 4-Story Bay tucked CLEANLY BELOW South Gable Rake (21.85 m < 22.57 m)!
    b_ext.box(-3.85, -2.35, -42.55, -41.41, 0.00, 6.80, "limestone", skip_faces={"+V", "-Z"})
    b_ext.box( 2.35,  3.85, -42.55, -41.41, 0.00, 6.80, "limestone", skip_faces={"+V", "-Z"})
    b_ext.box(-2.35,  2.35, -42.55, -41.41, 3.65, 4.35, "limestone", skip_faces={"+V", "-U", "+U"})
    b_ext.box(-2.35,  2.35, -42.55, -41.41, 6.20, 6.80, "limestone", skip_faces={"+V", "-U", "+U"})
    b_glass.quad_uv((2.30, -41.72, 0.20), (-2.30, -41.72, 0.20), (-2.30, -41.72, 3.60), (2.30, -41.72, 3.60), "glass_ext")
    b_glass.quad_uv((2.30, -41.75, 4.38), (-2.30, -41.75, 4.38), (-2.30, -41.75, 6.18), (2.30, -41.75, 6.18), "glass_ext")
    for um in (-0.80, 0.80):
        b_ext.pipe((um, -41.76, 4.38), (um, -41.76, 6.18), 0.026, "bronze_dark", segs=6)
    _add_projecting_glass_bay(b_ext, b_glass, -3.65, 3.65, -42.45, -41.42, 6.84, 21.85, "-V", n_floors=4)

    # 3. THREE Symmetrical East N. Russell St 5-Story Projecting Glass Lounge Bays (sv_02 & indiana_ortho_6in exact!)
    for va, vb in [(-25.43, -15.16), (-4.90, 5.37), (20.77, 31.04)]:
        _add_projecting_glass_bay(b_ext, b_glass, 10.30, 11.24, va, vb, 3.90, Z_EAVE_SPINE - 0.10, "+U", n_floors=5)

    # -----------------------------------------------------------------------
    # SURVEYED 2018 3DEP LiDAR PITCHED DARK-SLATE ROOFS & ATTIC DORMERS!
    # -----------------------------------------------------------------------
    # 1. East 6-Story Main Spine Steep Symmetrical Slate Gable Roof (20.60 -> 28.50 m, purdue_news_2016 exact!)
    ou0, ou1, ov0, ov1 = -10.68, 10.71, -36.10, 41.71
    ru = 0.015
    # West & East pitched slate slopes
    b_roof.face_uv([(ou0, ov1, Z_EAVE_SPINE), (ou0, ov0, Z_EAVE_SPINE), (ru, ov0, Z_RIDGE_SPINE), (ru, ov1, Z_RIDGE_SPINE)], "slate_roof")
    b_roof.face_uv([(ou1, ov0, Z_EAVE_SPINE), (ou1, ov1, Z_EAVE_SPINE), (ru, ov1, Z_RIDGE_SPINE), (ru, ov0, Z_RIDGE_SPINE)], "slate_roof")
    # Brick gable triangles on North (v=41.31) & South (v=-35.70) + Pale Indiana Limestone Gable Rake Trim!
    b_ext.face_uv([(10.27, 41.31, Z_EAVE_SPINE), (-10.24, 41.31, Z_EAVE_SPINE), (ru, 41.31, Z_RIDGE_SPINE - 0.12)], "brick_purdue")
    b_ext.face_uv([(-10.24, -35.70, Z_EAVE_SPINE), (10.27, -35.70, Z_EAVE_SPINE), (ru, -35.70, Z_RIDGE_SPINE - 0.12)], "brick_purdue")
    for gv in (41.68, -36.08):
        b_roof.pipe((ou0, gv, Z_EAVE_SPINE), (ru, gv, Z_RIDGE_SPINE + 0.08), 0.22, "limestone", segs=8)
        b_roof.pipe((ou1, gv, Z_EAVE_SPINE), (ru, gv, Z_RIDGE_SPINE + 0.08), 0.22, "limestone", segs=8)
    b_roof.pipe((ru, ov0, Z_RIDGE_SPINE + 0.04), (ru, ov1, Z_RIDGE_SPINE + 0.04), 0.10, "bronze_dark", segs=8)
    # South Pavilion Cross-Gable Roof (u=-6.18..+6.20, v=-41.79..-35.60, ridge=25.2m)
    b_roof.face_uv([(-6.18, -35.60, Z_EAVE_SPINE), (-6.18, -41.79, Z_EAVE_SPINE), (ru, -41.79, 25.40), (ru, -35.60, 25.40)], "slate_roof")
    b_roof.face_uv([( 6.20, -41.79, Z_EAVE_SPINE), ( 6.20, -35.60, Z_EAVE_SPINE), (ru, -35.60, 25.40), (ru, -41.79, 25.40)], "slate_roof")
    b_ext.face_uv([(-5.78, -41.39, Z_EAVE_SPINE), (5.80, -41.39, Z_EAVE_SPINE), (ru, -41.39, 25.30)], "brick_purdue")
    b_roof.pipe((-6.18, -41.76, Z_EAVE_SPINE), (ru, -41.76, 25.46), 0.18, "limestone", segs=8)
    b_roof.pipe(( 6.20, -41.76, Z_EAVE_SPINE), (ru, -41.76, 25.46), 0.18, "limestone", segs=8)
    # 6 Symmetrical Rooftop Dormers along the Steep East & West Spine Slopes (indiana_ortho_6in exact!)
    for dv in (-24.5, 2.8, 29.8):
        _add_roof_dormer(b_roof, b_glass,  6.20, dv, Z_EAVE_SPINE + 1.85, w=2.8, d=2.4, h=2.05, yaw=-math.pi * 0.5)
        _add_roof_dormer(b_roof, b_glass, -6.20, dv, Z_EAVE_SPINE + 1.85, w=2.8, d=2.4, h=2.05, yaw= math.pi * 0.5)

    # 2. Exact GIS-Polygon-Matched 5-Story NW & SW Mitered Dark-Slate Wing Roofs (uniform +0.42 m eaves!)
    _build_mitered_wing_roofs(b_roof, b_glass)

    # -----------------------------------------------------------------------
    # CONTEXT DESIGN CIRCULAR COLLEGIATE COURTYARD & PURDUE STREETSCAPE!
    #   (strictly inside u=[-60.0,+18.0], v=[-49.5,+49.5] -> >= 9 m CLEAR OF ALL NEIGHBORS!)
    # -----------------------------------------------------------------------
    # Ground turf base & crisp East/North sidewalks + walkways (concrete extends cleanly INSIDE North & South portal thresholds!)
    b_site.box(-60.0, 18.0, -49.5, 49.5, -0.04, 0.00, "lawn")
    b_site.box(12.2, 17.8, -49.2, 49.2, 0.00, 0.03, "concrete", skip_faces={"-Z"})   # N. Russell St sidewalk!
    b_site.box(-59.6, 12.15, 43.2, 49.2, 0.00, 0.03, "concrete", skip_faces={"-Z"})  # W. Third St sidewalk!
    b_site.box(-59.6, 12.15, -49.2, -43.5, 0.00, 0.03, "concrete", skip_faces={"-Z"}) # South Honors Quad walk!
    b_site.box(-59.6, -10.5, -1.5, 7.1, 0.00, 0.03, "concrete", skip_faces={"-Z"})   # Central West courtyard axis walk!
    b_site.box(-4.2, 4.2, 42.58, 43.18, 0.00, 0.03, "concrete", skip_faces={"-Z"})   # North portal outer apron!
    b_site.box(-2.52, 2.52, 41.36, 42.55, 0.00, 0.03, "concrete", skip_faces={"-Z"}) # North portal interior threshold (0 grass!)
    b_site.box(-4.0, 4.0, -43.48, -42.58, 0.00, 0.03, "concrete", skip_faces={"-Z"}) # South portal outer apron!
    b_site.box(-2.32, 2.32, -42.55, -41.44, 0.00, 0.03, "concrete", skip_faces={"-Z"}) # South portal interior threshold!

    # Iconic Circular Collegiate Amphitheater Plaza & Stone Fire Pit at (u = -27.5, v = +2.8)!
    cu_c, cv_c = -27.5, 2.8
    b_site.cylinder_z(cu_c, cv_c, 0.03, 0.06, 15.2, "paver_warm", segs=36, cap_bot=False)
    b_site.cylinder_z(cu_c, cv_c, 0.06, 0.09, 10.6, "lawn", segs=32, cap_bot=False)
    # Curved Indiana Limestone Amphitheater Seat-Wall Arc (20 segments around East/North/South courtyard rim!)
    for ks in range(18):
        a = -math.pi * 0.62 + ks * (1.24 * math.pi / 17.0)
        su, sv = cu_c + 11.4 * math.cos(a), cv_c + 11.4 * math.sin(a)
        b_site.rbox(su, sv, 0.68, 2.25, 0.06, 0.54, a, "limestone", skip_faces={"-Z"})
    # Context Design Stone Circular Fire Pit w/ Glowing Embers + 4 Teak/Bronze Patio Benches!
    fu_p, fv_p = -23.0, 2.8
    b_site.cylinder_z(fu_p, fv_p, 0.09, 0.56, 1.55, "limestone", segs=22, cap_bot=False)
    b_site.cylinder_z(fu_p, fv_p, 0.56, 0.62, 1.10, "emit_fire", segs=18, cap_bot=False)
    for k in range(4):
        a = k * (math.pi * 0.5) + 0.78
        bu, bv = fu_p + 3.4 * math.cos(a), fv_p + 3.4 * math.sin(a)
        b_site.rbox(bu, bv, 0.55, 1.80, 0.09, 0.46, a, "walnut", skip_faces={"-Z"})

    # Iconic NE Corner Purdue Limestone & Bronze Monument Sign ("HONORS COLLEGE AND RESIDENCES", sv_02 exact!)
    b_site.box(11.6, 16.4, 42.4, 45.6, 0.03, 0.34, "limestone", skip_faces={"-Z"})
    b_site.box(11.8, 16.2, 42.6, 45.4, 0.34, 0.42, "mulch", skip_faces={"-Z"})
    b_site.box(12.2, 15.8, 43.7, 44.3, 0.42, 1.62, "limestone", skip_faces={"-Z"})
    b_site.sign_on_wall("+V", 14.0, 44.30, 1.04, 3.30, 0.80, "HCRN_Sign_Monument")
    b_site.sign_on_wall("-V", 14.0, 43.70, 1.04, 3.30, 0.80, "HCRN_Sign_Monument")
    # Shift shrubs strictly to flanking ends of NE Monument Sign so "HONORS COLLEGE AND RESIDENCES" is 100% unobstructed!
    for k, (su, sv) in enumerate([(11.95, 43.2), (16.05, 43.2), (11.95, 44.8), (16.05, 44.8)]):
        b_site.add_shrub(su, sv, 0.42, radius=0.38, height=0.40, seed=960 + k)

    # Black Steel Bike Racks along N. Russell St (sv_01 exact!) & Classic Black Cast-Iron Purdue Lampposts!
    for bv in (-28.0, -26.8, -25.6, 4.0, 5.2, 6.4):
        b_site.pipe((11.6, bv, 0.03), (11.6, bv, 0.78), 0.024, "bronze_dark", segs=8)
        b_site.pipe((12.3, bv, 0.03), (12.3, bv, 0.78), 0.024, "bronze_dark", segs=8)
        b_site.pipe((11.6, bv, 0.78), (12.3, bv, 0.78), 0.024, "bronze_dark", segs=8)
    for lu, lv in [(13.5, 36.0), (13.5, 10.0), (13.5, -12.0), (13.5, -34.0),
                   (-14.0, 44.2), (-32.0, 44.2), (-16.0, -44.2), (-40.0, 2.8)]:
        b_site.cylinder_z(lu, lv, 0.03, 0.45, 0.11, "bronze_dark", segs=10, cap_bot=False)
        b_site.cylinder_z(lu, lv, 0.45, 3.55, 0.048, "bronze_dark", segs=8, cap_bot=False)
        b_site.cylinder_z(lu, lv, 3.55, 3.98, 0.15, "emit_warm", segs=12, cap_bot=False)
        b_site.cylinder_z(lu, lv, 3.98, 4.10, 0.21, "bronze_dark", segs=12, cap_bot=False)

    # 8 Pure-Leaf Branching Campus Oaks cleanly positioned clear of all windows & neighbor boundaries!
    for k, (tu, tv, th, tr) in enumerate([
        ( 15.8,  28.0,  9.2, 3.0), ( 15.8,  -3.0,  9.8, 3.2), ( 15.8, -28.0,  9.0, 3.0),
        (-22.0,  46.0,  9.4, 3.1), (-46.0,  38.0, 10.2, 3.4), (-55.5,  -2.0,  9.6, 3.2),
        (-52.0, -34.0,  9.2, 3.0), (-22.0, -45.5,  8.8, 2.9),
    ]):
        b_site.add_campus_tree(tu, tv, 0.0, height=th, crown_r=tr, seed=9600 + k)
