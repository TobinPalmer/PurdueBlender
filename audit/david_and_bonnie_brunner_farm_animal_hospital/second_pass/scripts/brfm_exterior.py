"""
Exact 16-vertex Purdue GIS FID 408 Exterior Shell, Dual Terracotta Clay-Tile Hip Roofs,
Central Raised White TPO High-Bay Roof w/ AHU & Ducts, and Site Architecture for BRFM (R175).
"""
import math
from brfm_core import (
    U_W, U_SW_STEP, U_NW_STEP, U_REC_W, U_REC_E, U_E_SET, U_E_OUT,
    V_N_REC, V_N_MID, V_NW_BAY, V_E_N, V_E_S, V_S_SW, V_S_OUT,
    Z_FLR, Z_OFF_CEIL, Z_SURG_CEIL, Z_BARN_CEIL,
    Z_ROOF_LOW, Z_PARA_LOW, Z_ROOF_MID, Z_PARA_MID, Z_HIP_EAVE, Z_HIP_RIDGE,
)


def build_punched_wall(mg, obj_ext, obj_int, obj_win, obj_glass, p0, p1,
                       z_bot, z_top, openings, louvers=None,
                       frieze_z0=4.95, z_int_max=Z_BARN_CEIL,
                       int_mat="wall_cmu", int_trim_s=0.38, int_trim_e=0.38):
    """Watertight brick wall w/ limestone plinth, mid belt (2.24..2.50), limestone parapet frieze, and punched openings (0 SAT!)."""
    louvers = louvers or []
    u0, v0 = p0
    u1, v1 = p1
    du, dv = u1 - u0, v1 - v0
    L = math.hypot(du, dv)
    if L < 1e-4:
        return
    tx, ty = du / L, dv / L
    ix, iy = -ty, tx  # inward left normal for CCW ring

    def wpt(s, d, z):
        return (u0 + tx * s + ix * d, v0 + ty * s + iy * d, z)

    def wbox(obj, mat, sa, sb, da, db, za, zb):
        if sb <= sa + 1e-4 or db <= da + 1e-4 or zb <= za + 1e-4:
            return
        mg.quad_3d(obj, mat, [
            wpt(sa, da, za), wpt(sb, da, za), wpt(sb, db, za), wpt(sa, db, za),
            wpt(sa, da, zb), wpt(sb, da, zb), wpt(sb, db, zb), wpt(sa, db, zb),
        ])

    def cut_rects(s0, s1, z0, z1, holes):
        rects = [(s0, s1, z0, z1)]
        for ha, hb, hza, hzb in holes:
            nxt = []
            for ra, rb, rza, rzb in rects:
                if hb <= ra + 1e-4 or ha >= rb - 1e-4 or hzb <= rza + 1e-4 or hza >= rzb - 1e-4:
                    nxt.append((ra, rb, rza, rzb))
                    continue
                if ha > ra + 1e-4:
                    nxt.append((ra, ha, rza, rzb))
                if hb < rb - 1e-4:
                    nxt.append((hb, rb, rza, rzb))
                cs0, cs1 = max(ra, ha), min(rb, hb)
                if hza > rza + 1e-4:
                    nxt.append((cs0, cs1, rza, hza))
                if hzb < rzb - 1e-4:
                    nxt.append((cs0, cs1, hzb, rzb))
            rects = nxt
        return rects

    holes = [(a, b, za, zb) for (a, b, za, zb, _k) in openings] + [(a, b, za, zb) for (a, b, za, zb) in louvers]

    # Exterior horizontal material bands matching pvm_int_drive_through_unloading_02.jpg:
    # 0.00..0.38 limestone water table | 0.38..2.24 brick | 2.24..2.50 limestone belt | 2.50..frieze_z0 brick | frieze_z0..z_top limestone frieze
    bands = [
        (z_bot, 0.38, "limestone"),
        (0.38, 2.24, "brick"),
        (2.24, 2.50, "limestone"),
        (2.50, frieze_z0, "brick"),
        (frieze_z0, z_top, "limestone"),
    ]
    for za_b, zb_b, mat_b in bands:
        if zb_b <= za_b + 0.01:
            continue
        for ra, rb, rza, rzb in cut_rects(0.0, L, za_b, zb_b, holes):
            wbox(obj_ext, mat_b, ra, rb, 0.00, 0.24, rza, rzb)

    # Interior liner strictly inset (d = 0.246..0.366) -> 0 SAT with exterior brick & interior slabs!
    s_in0, s_in1 = int_trim_s, L - int_trim_e
    if s_in1 > s_in0 + 0.05:
        for ra, rb, rza, rzb in cut_rects(s_in0, s_in1, Z_FLR, z_int_max, holes):
            wbox(obj_int, int_mat, ra, rb, 0.246, 0.366, rza, rzb)

    # Recessed opening frames, single-sheet Backfacing glazing & sectional overhead doors
    for s0, s1, z0, z1, kind in openings:
        a0, a1 = s0 + 0.008, s1 - 0.008
        b0, b1 = z0 + 0.008, z1 - 0.008
        if kind in ("window", "window_frosted"):
            wbox(obj_win, "bronze_dark", a0, a1, 0.04, 0.25, b0, b0 + 0.055)
            wbox(obj_win, "bronze_dark", a0, a1, 0.04, 0.25, b1 - 0.055, b1)
            wbox(obj_win, "bronze_dark", a0, a0 + 0.055, 0.04, 0.25, b0 + 0.06, b1 - 0.06)
            wbox(obj_win, "bronze_dark", a1 - 0.055, a1, 0.04, 0.25, b0 + 0.06, b1 - 0.06)
            wbox(obj_win, "limestone", s0 - 0.02, s1 + 0.02, -0.045, -0.004, z0 - 0.055, z0 - 0.004)
            # Single-sheet outward glass (clear architectural or frosted privacy glass — 0 blocked glazing!)
            gmat = "glass_frosted" if kind == "window_frosted" else "glass_ext"
            mg.quad_glass_outward(obj_glass, gmat,
                                  wpt(a0 + 0.062, 0.14, b0 + 0.062), wpt(a1 - 0.062, 0.14, b0 + 0.062),
                                  wpt(a1 - 0.062, 0.14, b1 - 0.062), wpt(a0 + 0.062, 0.14, b1 - 0.062))
        elif kind == "entrance_d":
            # Recessed dark-bronze double glazed client doors matching Entrance D in photo!
            wbox(obj_win, "bronze_dark", a0, a1, 0.02, 0.30, b1 - 0.075, b1)
            wbox(obj_win, "bronze_dark", a0, a0 + 0.075, 0.02, 0.30, b0, b1 - 0.08)
            wbox(obj_win, "bronze_dark", a1 - 0.075, a1, 0.02, 0.30, b0, b1 - 0.08)
            sm = 0.5 * (a0 + a1)
            wbox(obj_win, "bronze_dark", sm - 0.032, sm + 0.032, 0.10, 0.24, b0, b1 - 0.085)
            for la, lb in [(a0 + 0.082, sm - 0.04), (sm + 0.04, a1 - 0.082)]:
                wbox(obj_win, "bronze_dark", la, lb, 0.12, 0.22, b0, b0 + 0.24)
                wbox(obj_win, "bronze_dark", la, lb, 0.12, 0.22, b0 + 0.96, b0 + 1.04)
                mg.quad_glass_outward(obj_glass, "glass_ext",
                                      wpt(la + 0.04, 0.17, b0 + 0.246), wpt(lb - 0.04, 0.17, b0 + 0.246),
                                      wpt(lb - 0.04, 0.17, b0 + 0.954), wpt(la + 0.04, 0.17, b0 + 0.954))
                mg.quad_glass_outward(obj_glass, "glass_ext",
                                      wpt(la + 0.04, 0.17, b0 + 1.046), wpt(lb - 0.04, 0.17, b0 + 1.046),
                                      wpt(lb - 0.04, 0.17, b1 - 0.086), wpt(la + 0.04, 0.17, b1 - 0.086))
                hx = lb - 0.10 if la < sm else la + 0.10
                wbox(obj_win, "chrome", hx - 0.014, hx + 0.014, 0.06, 0.11, b0 + 0.92, b0 + 1.24)
        elif kind in ("door_single", "door_double"):
            wbox(obj_win, "bronze_dark", a0, a1, 0.02, 0.28, b1 - 0.065, b1)
            wbox(obj_win, "bronze_dark", a0, a0 + 0.065, 0.02, 0.28, b0, b1 - 0.07)
            wbox(obj_win, "bronze_dark", a1 - 0.065, a1, 0.02, 0.28, b0, b1 - 0.07)
            leaves = [(a0 + 0.072, a1 - 0.072)] if kind == "door_single" else [
                (a0 + 0.072, 0.5 * (a0 + a1) - 0.014), (0.5 * (a0 + a1) + 0.014, a1 - 0.072)]
            for la, lb in leaves:
                if lb - la > 0.72:
                    # Solid lower steel + upper vision lite
                    wbox(obj_win, "rollup_bronze", la, lb, 0.12, 0.22, b0, b0 + 1.32)
                    wbox(obj_win, "rollup_bronze", la, lb, 0.12, 0.22, b1 - 0.24, b1 - 0.074)
                    wbox(obj_win, "rollup_bronze", la, la + 0.22, 0.12, 0.22, b0 + 1.326, b1 - 0.246)
                    wbox(obj_win, "rollup_bronze", lb - 0.22, lb, 0.12, 0.22, b0 + 1.326, b1 - 0.246)
                    mg.quad_glass_outward(obj_glass, "glass_ext",
                                          wpt(la + 0.226, 0.17, b0 + 1.332), wpt(lb - 0.226, 0.17, b0 + 1.332),
                                          wpt(lb - 0.226, 0.17, b1 - 0.252), wpt(la + 0.226, 0.17, b1 - 0.252))
                else:
                    wbox(obj_win, "rollup_bronze", la, lb, 0.12, 0.22, b0, b1 - 0.074)
                wbox(obj_win, "chrome", lb - 0.14, lb - 0.06, 0.07, 0.115, b0 + 0.96, b0 + 1.04)
        elif kind in ("rollup_closed", "rollup_open"):
            # Heavy institutional dark-bronze sectional roll-up door
            wbox(obj_win, "bronze_dark", a0, a1, 0.02, 0.32, b1 - 0.09, b1)
            wbox(obj_win, "bronze_dark", a0, a0 + 0.09, 0.02, 0.32, b0, b1 - 0.096)
            wbox(obj_win, "bronze_dark", a1 - 0.09, a1, 0.02, 0.32, b0, b1 - 0.096)
            z_shutter_bot = (b1 - 0.72) if kind == "rollup_open" else b0
            wbox(obj_win, "rollup_bronze", a0 + 0.096, a1 - 0.096, 0.15, 0.25, z_shutter_bot, b1 - 0.096)
            # Horizontal sectional slat shadow ribs
            z_cur = z_shutter_bot + 0.42
            while z_cur < b1 - 0.18:
                wbox(obj_win, "bronze_dark", a0 + 0.10, a1 - 0.10, 0.135, 0.148, z_cur, z_cur + 0.026)
                z_cur += 0.44

    # Recessed dark-bronze architectural HVAC louver banks
    for s0, s1, z0, z1 in louvers:
        a0, a1 = s0 + 0.008, s1 - 0.008
        b0, b1 = z0 + 0.008, z1 - 0.008
        wbox(obj_win, "louver_plenum", a0 + 0.04, a1 - 0.04, 0.19, 0.23, b0 + 0.04, b1 - 0.04)
        wbox(obj_win, "bronze_dark", a0, a1, 0.02, 0.18, b0, b0 + 0.048)
        wbox(obj_win, "bronze_dark", a0, a1, 0.02, 0.18, b1 - 0.048, b1)
        wbox(obj_win, "bronze_dark", a0, a0 + 0.048, 0.02, 0.18, b0 + 0.054, b1 - 0.054)
        wbox(obj_win, "bronze_dark", a1 - 0.048, a1, 0.02, 0.18, b0 + 0.054, b1 - 0.054)
        n_bl = max(6, int((b1 - b0 - 0.12) / 0.115))
        for bi in range(n_bl):
            zb_l = b0 + 0.08 + bi * ((b1 - b0 - 0.16) / max(1, n_bl - 1))
            mg.quad_3d(obj_win, "louver_blade", [
                wpt(a0 + 0.054, 0.036, zb_l - 0.026), wpt(a1 - 0.054, 0.036, zb_l - 0.026),
                wpt(a1 - 0.054, 0.148, zb_l + 0.024), wpt(a0 + 0.054, 0.148, zb_l + 0.024),
                wpt(a0 + 0.054, 0.036, zb_l - 0.012), wpt(a1 - 0.054, 0.036, zb_l - 0.012),
                wpt(a1 - 0.054, 0.148, zb_l + 0.038), wpt(a0 + 0.054, 0.148, zb_l + 0.038),
            ])


def _add_hip_roof(mg, obj, u0, u1, v0, v1, z_eave, z_ridge, ridge_axis="u"):
    """Watertight 4-sided UV-mapped terracotta clay-tile hip roof w/ dark-bronze fascia/soffit & 3D ridge/hip tiles."""
    # Overhanging dark-bronze eave soffit & perimeter fascia gutter
    mg.box(obj, "bronze_dark", u0, u1, v0, v1, z_eave - 0.14, z_eave)
    # Ridge endpoints
    if ridge_axis == "u":
        inset = 0.5 * (v1 - v0)
        ra = (u0 + inset, 0.5 * (v0 + v1), z_ridge)
        rb = (u1 - inset, 0.5 * (v0 + v1), z_ridge)
        # 4 sloped faces: South, North, West, East (outward CCW)
        faces = [
            ((u0, v0, z_eave + 0.01), (u1, v0, z_eave + 0.01), rb, ra),
            ((u1, v1, z_eave + 0.01), (u0, v1, z_eave + 0.01), ra, rb),
            ((u0, v1, z_eave + 0.01), (u0, v0, z_eave + 0.01), ra, None),
            ((u1, v0, z_eave + 0.01), (u1, v1, z_eave + 0.01), rb, None),
        ]
        hips = [((u0, v0, z_eave + 0.04), ra), ((u0, v1, z_eave + 0.04), ra),
                ((u1, v0, z_eave + 0.04), rb), ((u1, v1, z_eave + 0.04), rb)]
    else:
        inset = 0.5 * (u1 - u0)
        ra = (0.5 * (u0 + u1), v0 + inset, z_ridge)
        rb = (0.5 * (u0 + u1), v1 - inset, z_ridge)
        faces = [
            ((u1, v0, z_eave + 0.01), (u1, v1, z_eave + 0.01), rb, ra),
            ((u0, v1, z_eave + 0.01), (u0, v0, z_eave + 0.01), ra, rb),
            ((u0, v0, z_eave + 0.01), (u1, v0, z_eave + 0.01), ra, None),
            ((u1, v1, z_eave + 0.01), (u0, v1, z_eave + 0.01), rb, None),
        ]
        hips = [((u0, v0, z_eave + 0.04), ra), ((u1, v0, z_eave + 0.04), ra),
                ((u0, v1, z_eave + 0.04), rb), ((u1, v1, z_eave + 0.04), rb)]

    bm = mg._get(obj, "tile_roof")
    uv_l = bm.loops.layers.uv.verify()
    from brfm_core import W
    from mathutils import Vector

    def _lerp3(a, b, t):
        return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)

    for p0, p1, p2, p3 in faces:
        pts = [p0, p1, p2] if p3 is None else [p0, p1, p2, p3]
        vs = [bm.verts.new(W(*p)) for p in pts]
        f = bm.faces.new(vs)
        e_len = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        s_len = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
        uvs = [(0.0, 0.0), (e_len * 0.45, 0.0), (e_len * 0.225, s_len * 0.45)] if p3 is None else [
            (0.0, 0.0), (e_len * 0.45, 0.0), ((e_len - inset) * 0.45, s_len * 0.45), (inset * 0.45, s_len * 0.45)]
        for lp, uv in zip(f.loops, uvs):
            lp[uv_l].uv = uv
        # Physical 3D Spanish clay-tile barrel ribs strictly proud of the slope (+0.036 m along outward normal -> 0 SAT!)
        e01 = Vector((p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]))
        e02 = Vector((p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2]))
        nrm = e01.cross(e02).normalized()
        if nrm.z < 0:
            nrm = -nrm
        n_ribs = max(4, int(e_len / 0.56))
        for ri in range(1, n_ribs):
            s = ri * (e_len / n_ribs)
            t = s / e_len
            pb = _lerp3(p0, p1, t)
            if p3 is None:
                # Triangular hip face: rib rises straight up-slope until meeting nearest hip edge
                t_hip = (2.0 * s / e_len) if s <= 0.5 * e_len else (2.0 * (e_len - s) / e_len)
                if t_hip < 0.16:
                    continue
                pt_raw = _lerp3(pb, p2, 1.0) if abs(s - 0.5 * e_len) < 0.05 else (
                    _lerp3(p0, p2, t_hip) if s < 0.5 * e_len else _lerp3(p1, p2, t_hip)
                )
            else:
                if s <= inset:
                    t_hip = s / max(inset, 1e-4)
                    if t_hip < 0.16:
                        continue
                    pt_raw = _lerp3(p0, p3, t_hip)
                elif s >= e_len - inset:
                    t_hip = (e_len - s) / max(inset, 1e-4)
                    if t_hip < 0.16:
                        continue
                    pt_raw = _lerp3(p1, p2, t_hip)
                else:
                    t_r = (s - inset) / max(e_len - 2.0 * inset, 1e-4)
                    pt_raw = _lerp3(p3, p2, t_r)
            # Pull rib endpoints cleanly back from eave & hip/ridge caps so 0 SAT!
            rib_len = math.hypot(pt_raw[0] - pb[0], pt_raw[1] - pb[1])
            if rib_len < 0.65:
                continue
            f_start = 0.08 / rib_len
            f_end = 1.0 - 0.30 / rib_len
            if f_end <= f_start + 0.05:
                continue
            q0 = _lerp3(pb, pt_raw, f_start)
            q1 = _lerp3(pb, pt_raw, f_end)
            off = nrm * 0.036
            mg.pipe(obj, "tile_ridge", (q0[0] + off.x, q0[1] + off.y, q0[2] + off.z),
                    (q1[0] + off.x, q1[1] + off.y, q1[2] + off.z), 0.022, segs=6)

    # Prominent 3D terracotta ridge & 4 hip cap barrels w/ scalloped collar rings (strictly disjoint -> 0 SAT!)
    r_len = math.hypot(rb[0] - ra[0], rb[1] - ra[1])
    if r_len > 0.50:
        f_r = 0.16 / r_len
        r0 = _lerp3(ra, rb, f_r)
        r1 = _lerp3(ra, rb, 1.0 - f_r)
        mg.pipe(obj, "tile_ridge", (r0[0], r0[1], r0[2] + 0.135), (r1[0], r1[1], r1[2] + 0.135), 0.105, segs=10)
        n_cap = max(3, int(r_len / 0.62))
        for ci in range(1, n_cap):
            tc = ci / n_cap
            rc = _lerp3(r0, r1, tc)
            rc2 = _lerp3(r0, r1, min(0.99, tc + 0.06 / max(r_len, 1.0)))
            mg.pipe(obj, "tile_ridge", (rc[0], rc[1], rc[2] + 0.145), (rc2[0], rc2[1], rc2[2] + 0.145), 0.122, segs=10)
    for ha, hb in hips:
        hl = math.hypot(hb[0] - ha[0], hb[1] - ha[1])
        if hl > 0.60:
            h0 = _lerp3(ha, hb, 0.05 / hl)
            h1 = _lerp3(ha, hb, 1.0 - 0.24 / hl)
            mg.pipe(obj, "tile_ridge", (h0[0], h0[1], h0[2] + 0.105), (h1[0], h1[1], h1[2] + 0.105), 0.092, segs=8)


def _add_sconce(mg, obj, uc, vc, z0, face_dir):
    ang = {"-V": 0.0, "+V": 180.0, "+U": 90.0, "-U": -90.0}[face_dir]
    mg.box_rot(obj, "bronze_dark", uc, vc, z0 + 0.22, z0 + 0.28, ang, -0.15, 0.15, -0.15, -0.01)
    mg.box_rot(obj, "bronze_dark", uc, vc, z0, z0 + 0.05, ang, -0.15, 0.15, -0.12, -0.01)
    mg.box_rot(obj, "bronze_dark", uc, vc, z0 + 0.056, z0 + 0.214, ang, -0.15, -0.10, -0.12, -0.01)
    mg.box_rot(obj, "bronze_dark", uc, vc, z0 + 0.056, z0 + 0.214, ang, 0.10, 0.15, -0.12, -0.01)
    mg.box_rot(obj, "led_warm", uc, vc, z0 + 0.058, z0 + 0.212, ang, -0.09, 0.09, -0.10, -0.03)


def build_exterior_and_site(mg):
    # Exact 16-vertex CCW footprint polygon matching Purdue GIS FID 408!
    ring_16 = [
        (U_REC_W, V_N_REC), (U_REC_W, V_N_MID), (U_NW_STEP, V_N_MID), (U_NW_STEP, V_NW_BAY),
        (U_W, V_NW_BAY), (U_W, V_S_SW), (U_SW_STEP, V_S_SW), (U_SW_STEP, V_S_OUT),
        (U_E_SET, V_S_OUT), (U_E_SET, V_E_S), (U_E_OUT, V_E_S), (U_E_OUT, V_E_N),
        (U_E_SET, V_E_N), (U_E_SET, V_N_MID), (U_REC_E, V_N_MID), (U_REC_E, V_N_REC),
    ]
    # 1. Foundation Sub-Slab (-0.24..-0.008 m)
    mg.prism_z("BRFM_Slabs", "concrete", ring_16, -0.24, -0.008)

    # 2. Monolithic Seamless Interior Floor Slab (inset 0.378 m strictly inside walls -> 0 SAT!)
    ins = 0.378
    ring_in = [
        (U_REC_W + ins, V_N_REC - ins), (U_REC_W + ins, V_N_MID - ins),
        (U_NW_STEP + ins, V_N_MID - ins), (U_NW_STEP + ins, V_NW_BAY - ins),
        (U_W + ins, V_NW_BAY - ins), (U_W + ins, V_S_SW + ins),
        (U_SW_STEP + ins, V_S_SW + ins), (U_SW_STEP + ins, V_S_OUT + ins),
        (U_E_SET - ins, V_S_OUT + ins), (U_E_SET - ins, V_E_S + ins),
        (U_E_OUT - ins, V_E_S + ins), (U_E_OUT - ins, V_E_N - ins),
        (U_E_SET - ins, V_E_N - ins), (U_E_SET - ins, V_N_MID - ins),
        (U_REC_E - ins, V_N_MID - ins), (U_REC_E - ins, V_N_REC - ins),
    ]
    mg.prism_z("BRFM_Slabs", "floor_barn", ring_in, 0.000, Z_FLR)

    # 3. Monolithic Interior Ceilings (overhangs interior wall liner top at z+0.002 -> ZERO ceiling-wall hairlines, 0 SAT!)
    # 3a. North Client Reception / Office / Restroom Gypsum Ceiling (v = 14.50..V_N_REC, Z = Z_OFF_CEIL + 0.002)
    inc = 0.252
    ring_ceil_off = [
        (U_REC_W + inc, V_N_REC - inc), (U_REC_W + inc, V_N_MID - inc),
        (U_NW_STEP + inc, V_N_MID - inc), (U_NW_STEP + inc, 14.50),
        (U_E_SET - inc, 14.50), (U_E_SET - inc, V_N_MID - inc),
        (U_REC_E - inc, V_N_MID - inc), (U_REC_E - inc, V_N_REC - inc),
    ]
    mg.prism_z("BRFM_Slabs", "ceiling", ring_ceil_off, Z_OFF_CEIL + 0.002, Z_OFF_CEIL + 0.092)
    # 3b. Corrugated White Metal Barn / Treatment / Drive-Through / Cattle Stalls Ceiling (Z = Z_BARN_CEIL + 0.002)
    ring_ceil_barn = [
        (U_NW_STEP + inc, 14.48), (U_NW_STEP + inc, V_NW_BAY - inc),
        (U_W + inc, V_NW_BAY - inc), (U_W + inc, V_S_SW + inc),
        (U_SW_STEP + inc, V_S_SW + inc), (U_SW_STEP + inc, V_S_OUT + inc),
        (U_E_SET - inc, V_S_OUT + inc), (U_E_SET - inc, V_E_S + inc),
        (U_E_OUT - inc, V_E_S + inc), (U_E_OUT - inc, V_E_N - inc),
        (U_E_SET - inc, V_E_N - inc), (U_E_SET - inc, 14.48),
    ]
    mg.prism_z("BRFM_Slabs", "ceil_corrugated", ring_ceil_barn, Z_BARN_CEIL + 0.002, Z_BARN_CEIL + 0.092)
    # Step closure fascia sealing Z_OFF_CEIL..Z_BARN_CEIL along v = 14.49!
    mg.box("BRFM_Slabs", "wall_cmu", U_NW_STEP + ins, U_E_SET - ins, 14.44, 14.52, Z_OFF_CEIL + 0.098, Z_BARN_CEIL - 0.006)

    # 4. ALL 16 EXACT ORTHOGONAL EXTERIOR WALLS (Watertight corner trim T = 0.248, 0 SAT!)
    T = 0.248
    z_hip_w = Z_HIP_EAVE - 0.14  # 6.11 m top of limestone cornice under hip eave
    # Edge 15->0: North Reception Wing Facade (u: 15.70 -> -7.04 at v = 25.99, L = 22.74 m) — 7 narrow vertical punch windows!
    n_rec_wins = []
    for k in range(7):
        s_w = 2.00 + k * 2.95
        n_rec_wins.append((s_w - 0.44, s_w + 0.44, 0.96, 2.66, "window"))
    build_punched_wall(mg, "BRFM_Ext_Walls", "BRFM_Int_Liner", "BRFM_Win_Frames", "BRFM_Glass_Ext",
                       (U_REC_E, V_N_REC), (U_REC_W, V_N_REC), 0.00, z_hip_w, n_rec_wins,
                       frieze_z0=5.15, z_int_max=Z_OFF_CEIL, int_mat="wall_office", int_trim_s=0.38, int_trim_e=0.38)
    # Edge 0->1: Reception West Return Wall — ENTRANCE D! (v: 25.99-T -> 22.33 at u = -7.04, L = 3.41 m)
    build_punched_wall(mg, "BRFM_Ext_Walls", "BRFM_Int_Liner", "BRFM_Win_Frames", "BRFM_Glass_Ext",
                       (U_REC_W, V_N_REC - T), (U_REC_W, V_N_MID), 0.00, z_hip_w,
                       [(0.72, 2.72, 0.04, 2.36, "entrance_d")],
                       frieze_z0=5.15, z_int_max=Z_OFF_CEIL, int_mat="wall_slate", int_trim_s=0.14, int_trim_e=0.02)
    # Edge 1->2: North Flat-Roof Middle West Wall (u: -7.04-0.008 -> -17.60 at v = 22.33, L = 10.55 m) — solid brick matching hero photo!
    build_punched_wall(mg, "BRFM_Ext_Walls", "BRFM_Int_Liner", "BRFM_Win_Frames", "BRFM_Glass_Ext",
                       (U_REC_W - 0.008, V_N_MID), (U_NW_STEP, V_N_MID), 0.00, Z_PARA_LOW, [],
                       frieze_z0=4.95, z_int_max=Z_OFF_CEIL, int_mat="wall_office", int_trim_s=0.02, int_trim_e=0.38)
    # Edge 2->3: NW Inner Corner Step — Recessed Personnel Door 1H10 (v: 22.33-T -> 19.29 at u = -17.60, L = 2.80 m)
    build_punched_wall(mg, "BRFM_Ext_Walls", "BRFM_Int_Liner", "BRFM_Win_Frames", "BRFM_Glass_Ext",
                       (U_NW_STEP, V_N_MID - T), (U_NW_STEP, V_NW_BAY), 0.00, Z_PARA_LOW,
                       [(1.45, 2.55, 0.04, 2.24, "door_single")],
                       frieze_z0=4.95, z_int_max=Z_OFF_CEIL, int_mat="wall_cmu", int_trim_s=0.14, int_trim_e=0.02)
    # Edge 3->4: NW Drive-Through EXIT Facade (u: -17.60-0.008 -> -30.40 at v = 19.29, L = 12.79 m)
    # Closed roll-up 128A (s=1.0..4.2) + WIDE OPEN Drive-Through EXIT Bay 1H11 (s=6.8..11.6)!
    build_punched_wall(mg, "BRFM_Ext_Walls", "BRFM_Int_Liner", "BRFM_Win_Frames", "BRFM_Glass_Ext",
                       (U_NW_STEP - 0.008, V_NW_BAY), (U_W, V_NW_BAY), 0.00, Z_PARA_LOW,
                       [(1.00, 4.20, 0.04, 3.85, "rollup_closed"), (6.80, 11.60, 0.04, 3.95, "rollup_open")],
                       frieze_z0=4.95, z_int_max=Z_BARN_CEIL, int_mat="wall_cmu", int_trim_s=0.02, int_trim_e=0.38)
    # Edge 4->5: West Drive-Through Wall (v: 19.29-T -> -22.50 at u = -30.40, L = 41.54 m)
    # NW return louver (exact photo match!) + 5 motorized barn intake louvers matching pvm_int_drive_through_01.jpg!
    w_louv = [(1.45, 3.45, 0.68, 2.86)] + [(7.0 + k * 6.8, 10.6 + k * 6.8, 1.35, 3.25) for k in range(5)]
    build_punched_wall(mg, "BRFM_Ext_Walls", "BRFM_Int_Liner", "BRFM_Win_Frames", "BRFM_Glass_Ext",
                       (U_W, V_NW_BAY - T), (U_W, V_S_SW), 0.00, Z_PARA_LOW, [], w_louv,
                       frieze_z0=4.95, z_int_max=Z_BARN_CEIL, int_mat="wall_cmu", int_trim_s=0.14, int_trim_e=0.38)
    # Edge 5->6: SW Drive-Through ENTRANCE Facade (u: -30.40+T -> -18.12 at v = -22.50, L = 12.03 m)
    build_punched_wall(mg, "BRFM_Ext_Walls", "BRFM_Int_Liner", "BRFM_Win_Frames", "BRFM_Glass_Ext",
                       (U_W + T, V_S_SW), (U_SW_STEP, V_S_SW), 0.00, Z_PARA_LOW,
                       [(0.95, 5.75, 0.04, 3.95, "rollup_closed"), (8.80, 10.10, 0.04, 2.24, "door_single")],
                       frieze_z0=4.95, z_int_max=Z_BARN_CEIL, int_mat="wall_cmu", int_trim_s=0.14, int_trim_e=0.02)
    # Edge 6->7: Short South Step (v: -22.50-0.008 -> -23.40 at u = -18.12, L = 0.89 m)
    build_punched_wall(mg, "BRFM_Ext_Walls", "BRFM_Int_Liner", "BRFM_Win_Frames", "BRFM_Glass_Ext",
                       (U_SW_STEP, V_S_SW - 0.008), (U_SW_STEP, V_S_OUT), 0.00, Z_PARA_LOW, [],
                       frieze_z0=4.95, z_int_max=Z_BARN_CEIL, int_mat="wall_cmu", int_trim_s=0.02, int_trim_e=0.38)
    # Edge 7->8: South Cattle Barn Alley Facade (u: -18.12+T -> 26.26 at v = -23.40, L = 44.13 m)
    s_open = [(2.20, 4.40, 0.04, 2.34, "door_double"), (40.40, 42.60, 0.04, 2.34, "door_double")]
    s_louv = [(8.0 + k * 6.4, 11.4 + k * 6.4, 1.35, 3.25) for k in range(5)]
    build_punched_wall(mg, "BRFM_Ext_Walls", "BRFM_Int_Liner", "BRFM_Win_Frames", "BRFM_Glass_Ext",
                       (U_SW_STEP + T, V_S_OUT), (U_E_SET, V_S_OUT), 0.00, Z_PARA_LOW, s_open, s_louv,
                       frieze_z0=4.95, z_int_max=Z_BARN_CEIL, int_mat="wall_cmu", int_trim_s=0.14, int_trim_e=0.38)
    # Edge 8->9: SE Setback Wall (v: -23.40+T -> -15.46 at u = 26.26, L = 7.69 m)
    build_punched_wall(mg, "BRFM_Ext_Walls", "BRFM_Int_Liner", "BRFM_Win_Frames", "BRFM_Glass_Ext",
                       (U_E_SET, V_S_OUT + T), (U_E_SET, V_E_S), 0.00, Z_PARA_LOW,
                       [(2.40, 4.80, 1.05, 2.55, "window")],
                       frieze_z0=4.95, z_int_max=Z_BARN_CEIL, int_mat="wall_cmu", int_trim_s=0.14, int_trim_e=0.02)
    # Edge 9->10: East Wing South Return (u: 26.26+0.008 -> 30.73 at v = -15.46, L = 4.46 m)
    build_punched_wall(mg, "BRFM_Ext_Walls", "BRFM_Int_Liner", "BRFM_Win_Frames", "BRFM_Glass_Ext",
                       (U_E_SET + 0.008, V_E_S), (U_E_OUT, V_E_S), 0.00, z_hip_w, [],
                       frieze_z0=5.15, z_int_max=Z_BARN_CEIL, int_mat="wall_cmu", int_trim_s=0.02, int_trim_e=0.38)
    # Edge 10->11: East S. Grant St. Hip Wing Facade (v: -15.46+T -> 14.41 at u = 30.73, L = 29.62 m)
    e_open = [(3.4, 4.6, 0.04, 2.24, "door_single"), (9.0, 10.6, 2.55, 3.65, "window"),
              (14.5, 16.1, 2.55, 3.65, "window"), (20.0, 21.6, 2.55, 3.65, "window"), (25.2, 26.4, 0.04, 2.24, "door_single")]
    e_louv = [(6.2, 8.2, 1.15, 2.95), (22.6, 24.4, 1.15, 2.95)]
    build_punched_wall(mg, "BRFM_Ext_Walls", "BRFM_Int_Liner", "BRFM_Win_Frames", "BRFM_Glass_Ext",
                       (U_E_OUT, V_E_S + T), (U_E_OUT, V_E_N), 0.00, z_hip_w, e_open, e_louv,
                       frieze_z0=5.15, z_int_max=Z_BARN_CEIL, int_mat="wall_cmu", int_trim_s=0.14, int_trim_e=0.38)
    # Edge 11->12: East Wing North Return (u: 30.73-T -> 26.26 at v = 14.41, L = 4.22 m)
    build_punched_wall(mg, "BRFM_Ext_Walls", "BRFM_Int_Liner", "BRFM_Win_Frames", "BRFM_Glass_Ext",
                       (U_E_OUT - T, V_E_N), (U_E_SET, V_E_N), 0.00, z_hip_w, [],
                       frieze_z0=5.15, z_int_max=Z_BARN_CEIL, int_mat="wall_cmu", int_trim_s=0.14, int_trim_e=0.02)
    # Edge 12->13: NE Setback Wall (v: 14.41+0.008 -> 22.33 at u = 26.26, L = 7.91 m) — frosted restroom privacy windows!
    build_punched_wall(mg, "BRFM_Ext_Walls", "BRFM_Int_Liner", "BRFM_Win_Frames", "BRFM_Glass_Ext",
                       (U_E_SET, V_E_N + 0.008), (U_E_SET, V_N_MID), 0.00, Z_PARA_LOW,
                       [(3.40, 4.70, 1.15, 2.55, "window_frosted"), (5.30, 6.60, 1.15, 2.55, "window_frosted")],
                       frieze_z0=4.95, z_int_max=Z_OFF_CEIL, int_mat="wall_office", int_trim_s=0.02, int_trim_e=0.38)
    # Edge 13->14: North Flat-Roof Middle East Wall (u: 26.26-T -> 15.70 at v = 22.33, L = 10.31 m) — frosted restroom privacy windows!
    build_punched_wall(mg, "BRFM_Ext_Walls", "BRFM_Int_Liner", "BRFM_Win_Frames", "BRFM_Glass_Ext",
                       (U_E_SET - T, V_N_MID), (U_REC_E, V_N_MID), 0.00, Z_PARA_LOW,
                       [(2.10, 3.15, 1.15, 2.66, "window_frosted"), (7.20, 8.25, 1.15, 2.66, "window_frosted")],
                       frieze_z0=4.95, z_int_max=Z_OFF_CEIL, int_mat="wall_office", int_trim_s=0.14, int_trim_e=0.02)
    # Edge 14->15: Reception East Return Wall (v: 22.33+0.008 -> 25.99-T at u = 15.70, L = 3.40 m)
    build_punched_wall(mg, "BRFM_Ext_Walls", "BRFM_Int_Liner", "BRFM_Win_Frames", "BRFM_Glass_Ext",
                       (U_REC_E, V_N_MID + 0.008), (U_REC_E, V_N_REC - T), 0.00, z_hip_w, [],
                       frieze_z0=5.15, z_int_max=Z_OFF_CEIL, int_mat="wall_office", int_trim_s=0.02, int_trim_e=0.14)

    # 5. LOWER WHITE TPO FLAT ROOF DECK & LIMESTONE PARAPET COPING (Z_ROOF_LOW = 5.15, Z_PARA_LOW = 5.65..5.74)
    ring_roof_in = [
        (U_REC_W + 0.25, V_N_REC - 0.25), (U_REC_W + 0.25, V_N_MID - 0.25),
        (U_NW_STEP + 0.25, V_N_MID - 0.25), (U_NW_STEP + 0.25, V_NW_BAY - 0.25),
        (U_W + 0.25, V_NW_BAY - 0.25), (U_W + 0.25, V_S_SW + 0.25),
        (U_SW_STEP + 0.25, V_S_SW + 0.25), (U_SW_STEP + 0.25, V_S_OUT + 0.25),
        (U_E_SET - 0.25, V_S_OUT + 0.25), (U_E_SET - 0.25, V_E_S + 0.25),
        (U_E_OUT - 0.25, V_E_S + 0.25), (U_E_OUT - 0.25, V_E_N - 0.25),
        (U_E_SET - 0.25, V_E_N - 0.25), (U_E_SET - 0.25, V_N_MID - 0.25),
        (U_REC_E - 0.25, V_N_MID - 0.25), (U_REC_E - 0.25, V_N_REC - 0.25),
    ]
    mg.prism_z("BRFM_Roof_Flat", "roof_tpo", ring_roof_in, Z_ROOF_LOW - 0.10, Z_ROOF_LOW)
    # Continuous Limestone Parapet Coping on all flat-roof parapets (strictly disjoint corners -> 0 SAT!)
    zc0, zc1 = Z_PARA_LOW + 0.008, Z_PARA_LOW + 0.10
    mg.box("BRFM_Roof_Coping", "limestone", U_NW_STEP - 0.04, U_REC_W - 0.02, V_N_MID - 0.28, V_N_MID + 0.04, zc0, zc1)
    mg.box("BRFM_Roof_Coping", "limestone", U_NW_STEP - 0.04, U_NW_STEP + 0.28, V_NW_BAY + 0.05, V_N_MID - 0.29, zc0, zc1)
    mg.box("BRFM_Roof_Coping", "limestone", U_W - 0.04, U_NW_STEP + 0.28, V_NW_BAY - 0.28, V_NW_BAY + 0.04, zc0, zc1)
    mg.box("BRFM_Roof_Coping", "limestone", U_W - 0.04, U_W + 0.28, V_S_SW - 0.04, V_NW_BAY - 0.29, zc0, zc1)
    mg.box("BRFM_Roof_Coping", "limestone", U_W + 0.29, U_SW_STEP + 0.28, V_S_SW - 0.04, V_S_SW + 0.28, zc0, zc1)
    mg.box("BRFM_Roof_Coping", "limestone", U_SW_STEP - 0.04, U_SW_STEP + 0.28, V_S_OUT - 0.04, V_S_SW - 0.05, zc0, zc1)
    mg.box("BRFM_Roof_Coping", "limestone", U_SW_STEP + 0.29, U_E_SET + 0.04, V_S_OUT - 0.04, V_S_OUT + 0.28, zc0, zc1)
    mg.box("BRFM_Roof_Coping", "limestone", U_E_SET - 0.28, U_E_SET + 0.04, V_S_OUT + 0.29, V_E_S - 0.02, zc0, zc1)
    mg.box("BRFM_Roof_Coping", "limestone", U_E_SET - 0.28, U_E_SET + 0.04, V_E_N + 0.02, V_N_MID + 0.04, zc0, zc1)
    mg.box("BRFM_Roof_Coping", "limestone", U_REC_E + 0.02, U_E_SET - 0.29, V_N_MID - 0.28, V_N_MID + 0.04, zc0, zc1)

    # 6. BOTH FOUR-SIDED TERRACOTTA CLAY-TILE HIP ROOFS (Exact match to esri_aerial_brfm_z19_detail.jpg!)
    # Watertight limestone clerestory drum walls sealing hip wings down to Z_ROOF_LOW
    mg.box("BRFM_Roof_Hip", "limestone", U_REC_W + 0.02, U_REC_E - 0.02, 16.00, 16.24, Z_ROOF_LOW + 0.01, z_hip_w)
    mg.box("BRFM_Roof_Hip", "limestone", U_REC_W + 0.02, U_REC_W + 0.24, 16.25, V_N_MID - 0.02, Z_ROOF_LOW + 0.01, z_hip_w)
    mg.box("BRFM_Roof_Hip", "limestone", U_REC_E - 0.24, U_REC_E - 0.02, 16.25, V_N_MID - 0.02, Z_ROOF_LOW + 0.01, z_hip_w)
    _add_hip_roof(mg, "BRFM_Roof_Hip", U_REC_W - 0.42, U_REC_E + 0.42, 15.60, V_N_REC + 0.42, Z_HIP_EAVE, Z_HIP_RIDGE, ridge_axis="u")

    mg.box("BRFM_Roof_Hip", "limestone", 21.85, 22.09, V_E_S + 0.02, V_E_N - 0.02, Z_ROOF_LOW + 0.01, z_hip_w)
    mg.box("BRFM_Roof_Hip", "limestone", 22.10, U_E_SET - 0.02, V_E_S + 0.02, V_E_S + 0.24, Z_ROOF_LOW + 0.01, z_hip_w)
    mg.box("BRFM_Roof_Hip", "limestone", 22.10, U_E_SET - 0.02, V_E_N - 0.24, V_E_N - 0.02, Z_ROOF_LOW + 0.01, z_hip_w)
    _add_hip_roof(mg, "BRFM_Roof_Hip", 21.45, U_E_OUT + 0.42, V_E_S - 0.42, V_E_N + 0.42, Z_HIP_EAVE, Z_HIP_RIDGE, ridge_axis="v")

    # 7. CENTRAL RAISED WHITE TPO HIGH-BAY ROOF + SILVER AHU PENTHOUSE & TWIN DUCTS (Exact Esri z19 match!)
    mg.box("BRFM_Roof_Mid", "limestone", -6.20, 20.40, -12.20, 14.60, Z_ROOF_LOW + 0.01, Z_ROOF_MID - 0.01)
    mg.box("BRFM_Roof_Mid", "roof_tpo", -5.92, 20.12, -11.92, 14.32, Z_ROOF_MID, Z_ROOF_MID + 0.08)
    for pu0, pu1, pv0, pv1 in [(-6.22, 20.42, -12.22, -11.94), (-6.22, 20.42, 14.34, 14.62),
                               (-6.22, -5.94, -11.93, 14.33), (20.14, 20.42, -11.93, 14.33)]:
        mg.box("BRFM_Roof_Mid", "limestone", pu0, pu1, pv0, pv1, Z_ROOF_MID, Z_PARA_MID)
    # Central Silver Rooftop AHU + Twin Insulated Rooftop Ducts + Exhaust Mushrooms
    mg.box("BRFM_Roof_HVAC", "steel_dark", 1.40, 7.60, -5.80, 5.80, Z_ROOF_MID + 0.088, Z_ROOF_MID + 0.26)
    mg.box("BRFM_Roof_HVAC", "duct_insul", 1.50, 7.50, -5.70, 5.70, Z_ROOF_MID + 0.268, Z_ROOF_MID + 1.88)
    mg.box("BRFM_Roof_HVAC", "duct_insul", 1.44, 7.56, -5.76, 5.76, Z_ROOF_MID + 1.888, Z_ROOF_MID + 1.96)
    # Twin Insulated Supply/Return Rooftop Ducts looping North & East (matching Esri z19 aerial!)
    mg.box("BRFM_Roof_HVAC", "duct_insul", 4.80, 6.20, 5.78, 12.20, Z_ROOF_MID + 0.42, Z_ROOF_MID + 1.32)
    mg.box("BRFM_Roof_HVAC", "duct_insul", 6.28, 14.60, 10.80, 12.20, Z_ROOF_MID + 0.42, Z_ROOF_MID + 1.32)
    mg.box("BRFM_Roof_HVAC", "duct_insul", 13.20, 14.60, 3.60, 10.72, Z_ROOF_MID + 0.42, Z_ROOF_MID + 1.32)
    mg.box("BRFM_Roof_HVAC", "duct_insul", 1.80, 3.20, 5.78, 9.60, Z_ROOF_MID + 0.42, Z_ROOF_MID + 1.18)
    mg.box("BRFM_Roof_HVAC", "duct_insul", -3.40, 1.72, 8.20, 9.60, Z_ROOF_MID + 0.42, Z_ROOF_MID + 1.18)
    for mu, mv in [(-24.0, 10.0), (-24.0, -4.0), (-24.0, -16.0), (-14.0, -16.5), (12.0, -17.5)]:
        mg.cyl("BRFM_Roof_HVAC", "galvanized", mu, mv, Z_ROOF_LOW + 0.01, Z_ROOF_LOW + 0.48, 0.22, segs=12)
        mg.cyl("BRFM_Roof_HVAC", "bronze_dark", mu, mv, Z_ROOF_LOW + 0.49, Z_ROOF_LOW + 0.62, 0.34, segs=12, r_top=0.14)

    # 8. EXTERIOR SIGNAGE ('ENTRANCE D', 'EXIT', PURDUE PLAQUE), SCONCES, DOWNSPOUTS & SITE CONTEXT!
    # 'ENTRANCE D' sign centered cleanly above recessed double doors on West return wall (u = U_REC_W = -7.04)
    mg.box("BRFM_Signage", "bronze_dark", U_REC_W - 0.055, U_REC_W - 0.01, 23.02, 25.02, 2.58, 3.04)
    mg.quad_uv("BRFM_Signage", "tex_ent_d", (U_REC_W - 0.068, 24.98, 2.61), (U_REC_W - 0.068, 23.06, 2.61),
               (U_REC_W - 0.068, 23.06, 3.01), (U_REC_W - 0.068, 24.98, 3.01))
    # Purdue Bronze Exterior Plaque right beside Entrance D
    mg.box("BRFM_Signage", "bronze_dark", U_REC_W - 0.055, U_REC_W - 0.01, 25.12, 25.88, 1.38, 1.84)
    mg.quad_uv("BRFM_Signage", "tex_plaque", (U_REC_W - 0.068, 25.85, 1.40), (U_REC_W - 0.068, 25.15, 1.40),
               (U_REC_W - 0.068, 25.15, 1.82), (U_REC_W - 0.068, 25.85, 1.82))
    # 'EXIT' Drive-Through Bay Sign centered cleanly above NW open bay (u = -29.2..-24.4, v = V_NW_BAY = 19.29)
    mg.box("BRFM_Signage", "bronze_dark", -28.00, -25.60, V_NW_BAY + 0.01, V_NW_BAY + 0.055, 4.10, 4.62)
    mg.quad_uv("BRFM_Signage", "tex_exit_bay", (-25.64, V_NW_BAY + 0.068, 4.13), (-27.96, V_NW_BAY + 0.068, 4.13),
               (-27.96, V_NW_BAY + 0.068, 4.59), (-25.64, V_NW_BAY + 0.068, 4.59))
    # Exterior Wall-Pack Sconces (matching hero photo!)
    _add_sconce(mg, "BRFM_Site_Details", U_REC_W, 24.02, 3.30, "-U")
    _add_sconce(mg, "BRFM_Site_Details", -16.40, V_N_MID, 4.15, "+V")
    _add_sconce(mg, "BRFM_Site_Details", -20.20, V_NW_BAY, 4.25, "+V")
    _add_sconce(mg, "BRFM_Site_Details", -29.90, V_NW_BAY, 4.25, "+V")
    _add_sconce(mg, "BRFM_Site_Details", U_W, 18.60, 4.25, "-U")
    _add_sconce(mg, "BRFM_Site_Details", -26.80, V_S_SW, 4.25, "-V")
    _add_sconce(mg, "BRFM_Site_Details", 23.90, V_S_OUT, 2.85, "-V")
    # NW Asphalt Maneuvering Apron, Concrete Entry Walk, Blue ADA Drop-Off Zone & South Concrete Service Apron!
    mg.box("BRFM_Site_Apron", "asphalt", U_W - 2.40, U_REC_W - 0.04, V_NW_BAY + 0.02, V_N_MID - 0.02, -0.14, 0.00)
    mg.box("BRFM_Site_Apron", "asphalt", U_W - 2.40, -14.20, V_N_MID, V_N_REC + 2.40, -0.14, 0.00)
    mg.box("BRFM_Site_Apron", "concrete", -14.18, U_REC_W - 0.02, V_N_MID + 0.02, V_N_REC + 0.20, -0.14, 0.01)
    mg.box("BRFM_Site_Apron", "grass", -14.18, U_REC_E + 2.20, V_N_REC + 0.22, V_N_REC + 3.10, -0.14, 0.01)
    # Blue ADA accessible diagonal stripes on NW asphalt apron (strictly disjoint -> 0 SAT!)
    for bi in range(4):
        bu = -19.50 + bi * 1.15
        mg.box("BRFM_Site_Details", "ada_blue", bu, bu + 0.14, 24.48, 27.20, 0.004, 0.010)
    mg.box("BRFM_Site_Details", "ada_blue", -19.50, -15.90, 24.30, 24.44, 0.004, 0.010)
    # South Concrete Service Apron & Perimeter Concrete Walk
    mg.box("BRFM_Site_Apron", "concrete", U_W - 1.60, U_E_SET + 1.60, V_S_OUT - 3.60, V_S_OUT - 0.02, -0.14, 0.00)
    mg.box("BRFM_Site_Apron", "concrete", U_W - 1.60, U_SW_STEP - 0.02, V_S_OUT, V_S_SW - 0.02, -0.14, 0.00)
    # Iconic Dark-Brown 4-Rail Wooden Pasture Fence wrapping NW Lawn (exact photo match!)
    for fi_u in (-13.6, -11.4, -9.2, -7.2, -4.6, -2.0, 0.6, 3.2, 5.8, 8.4, 11.0, 13.6, 16.2):
        mg.box("BRFM_Site_Fence", "fence_dark", fi_u - 0.06, fi_u + 0.06, V_N_REC + 2.58, V_N_REC + 2.70, 0.01, 1.42)
    for rz in (0.34, 0.68, 1.02, 1.34):
        mg.box("BRFM_Site_Fence", "fence_dark", -13.60, 16.20, V_N_REC + 2.705, V_N_REC + 2.75, rz, rz + 0.11)
    # Crisp dark-bronze vertical corner seal at Entrance D concave inner corner (0 pinhole, 0 SAT!)
    mg.box("BRFM_Ext_Walls", "bronze_dark", U_REC_W - 0.042, U_REC_W - 0.008, V_N_MID + 0.008, V_N_MID + 0.042, 0.02, Z_PARA_LOW - 0.02)
    # Ornamental young landscape tree in mulch ring further North/East along pasture fence (100% clear of ENTRANCE D!) + evergreen shrubs!
    mg.cyl("BRFM_Site_Planters", "mulch", -5.80, V_N_REC + 1.85, 0.012, 0.072, 0.56, segs=16)
    mg.organic_tree("BRFM_Site_Foliage", -5.80, V_N_REC + 1.85, 0.07, height=3.15, seed=175)
    for pu0, pu1, pv0, pv1, n_sh, sd in [
        (-4.0, 14.2, V_N_REC + 0.26, V_N_REC + 1.25, 7, 19),
        (U_E_OUT + 0.24, U_E_OUT + 1.35, -13.5, 12.5, 8, 43),
    ]:
        mg.box("BRFM_Site_Planters", "limestone", pu0, pu1, pv0, pv1, 0.008, 0.20)
        mg.box("BRFM_Site_Planters", "mulch", pu0 + 0.08, pu1 - 0.08, pv0 + 0.08, pv1 - 0.08, 0.16, 0.22)
        if (pu1 - pu0) > (pv1 - pv0):
            for k in range(n_sh):
                su = pu0 + 0.8 + k * ((pu1 - pu0 - 1.6) / max(1, n_sh - 1))
                mg.organic_shrub("BRFM_Site_Foliage", su, 0.5 * (pv0 + pv1), 0.22, scale=0.92, seed=sd + k * 5)
        else:
            for k in range(n_sh):
                sv = pv0 + 0.9 + k * ((pv1 - pv0 - 1.8) / max(1, n_sh - 1))
                mg.organic_shrub("BRFM_Site_Foliage", 0.5 * (pu0 + pu1), sv, 0.22, scale=0.92, seed=sd + k * 5)
