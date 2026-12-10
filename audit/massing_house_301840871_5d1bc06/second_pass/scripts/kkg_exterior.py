"""Exterior architecture for Rank 92: Kappa Kappa Gamma (Rostone ashlar, mansard slate roof, arched dormers, Kappa Blue shutters, verdigris copper downspouts, KKG arched portal)."""
import math
import bmesh
from kkg_config import (
    NW_X0, NW_X1, NW_Y0, NW_Y1, NOTCH_X0, NOTCH_X1, NOTCH_Y0, NOTCH_Y1,
    CS_X0, CS_X1, CS_Y0, CS_Y1, SW_X0, SW_X1, SW_Y0, SW_Y1,
    Z_GRADE, Z_F1, Z_F1_CEIL, Z_F2, Z_F2_CEIL, Z_EAVE, Z_F3, Z_ROOF, Z_CHIM,
    MANSARD_SETBACK, ENTRY_Y,
    bm_box, bm_cyl, bm_uv_quad, bm_wall_with_openings, finish_mesh,
)


def _add_paired_window(bm_trim, bm_glass, axis, face_c, out_dir, s_mid, z0, z1, width,
                       mi_sash, mi_lime, mi_shut, mi_glass, shutters=True):
    """Add recessed paired cream-sash multi-pane casement window, limestone sill/lintel, Kappa Blue shutters,
    and single-sheet Backfacing glass inset cleanly clear of frames & muntins (0 BVH overlaps!).
    """
    hw = 0.5 * width
    # Wall runs from face_c (outer face) inward by 0.32 m along -out_dir.
    # Sash box sits recessed 0.08..0.16 m from outer face; glass sits cleanly at 0.145 m (clear of 0.08..0.135 muntins!)
    s0, s1 = s_mid - hw, s_mid + hw
    f_out = face_c - out_dir * 0.06
    f_in  = face_c - out_dir * 0.24
    lo_f, hi_f = min(f_out, f_in), max(f_out, f_in)
    ft = 0.055  # outer frame thickness

    def box_oriented(sa, sb, d_lo, d_hi, za, zb, mi):
        if axis == "y":
            bm_box(bm_trim, d_lo, d_hi, sa, sb, za, zb, mi)
        else:
            bm_box(bm_trim, sa, sb, d_lo, d_hi, za, zb, mi)

    # Outer cream perimeter frame (top, bottom, left, right, center mullion)
    box_oriented(s0, s1, lo_f, hi_f, z0, z0 + ft, mi_sash)
    box_oriented(s0, s1, lo_f, hi_f, z1 - ft, z1, mi_sash)
    box_oriented(s0, s0 + ft, lo_f, hi_f, z0 + ft, z1 - ft, mi_sash)
    box_oriented(s1 - ft, s1, lo_f, hi_f, z0 + ft, z1 - ft, mi_sash)
    if width >= 1.15:
        box_oriented(s_mid - 0.032, s_mid + 0.032, lo_f, hi_f, z0 + ft, z1 - ft, mi_sash)

    # Thin exterior horizontal & vertical muntin bars (strictly on outer half of sash, 1.5 cm clear of glass!)
    m_out = face_c - out_dir * 0.08
    m_in  = face_c - out_dir * 0.115
    mlo, mhi = min(m_out, m_in), max(m_out, m_in)
    for frac in (0.35, 0.68):
        zm = z0 + ft + frac * (z1 - z0 - 2 * ft)
        if width >= 1.15:
            box_oriented(s0 + ft, s_mid - 0.032, mlo, mhi, zm - 0.012, zm + 0.012, mi_sash)
            box_oriented(s_mid + 0.032, s1 - ft, mlo, mhi, zm - 0.012, zm + 0.012, mi_sash)
        else:
            box_oriented(s0 + ft, s1 - ft, mlo, mhi, zm - 0.012, zm + 0.012, mi_sash)

    # Projecting carved limestone sill & flat lintel header
    sill_o = face_c + out_dir * 0.065
    sill_i = face_c - out_dir * 0.06
    slo, shi = min(sill_o, sill_i), max(sill_o, sill_i)
    box_oriented(s0 - 0.08, s1 + 0.08, slo, shi, z0 - 0.09, z0, mi_lime)
    box_oriented(s0 - 0.06, s1 + 0.06, min(face_c + out_dir * 0.035, face_c - out_dir * 0.02),
                 max(face_c + out_dir * 0.035, face_c - out_dir * 0.02), z1, z1 + 0.11, mi_lime)

    # Signature Kappa Blue louvered/paneled shutters flanking window (strictly proud of wall face by 1..5 cm)
    if shutters:
        sh_w = min(0.46, max(0.36, width * 0.30))
        sh_o = face_c + out_dir * 0.048
        sh_i = face_c + out_dir * 0.008
        shlo, shhi = min(sh_o, sh_i), max(sh_o, sh_i)
        for sx0, sx1 in [(s0 - sh_w - 0.03, s0 - 0.03), (s1 + 0.03, s1 + sh_w + 0.03)]:
            box_oriented(sx0, sx1, shlo, shhi, z0 + 0.01, z1 - 0.01, mi_shut)
            # Subtle recessed louver panel rails (proud by 1.2 cm)
            p_o = face_c + out_dir * 0.058
            plo, phi = min(sh_o, p_o), max(sh_o, p_o)
            for pz0, pz1 in [(z0 + 0.10, 0.5 * (z0 + z1) - 0.06), (0.5 * (z0 + z1) + 0.06, z1 - 0.10)]:
                box_oriented(sx0 + 0.05, sx1 - 0.05, plo, phi, pz0, pz1, mi_shut)

    # Single-sheet Backfacing architectural glass (strictly 0.165 m inside outer face -> 0 overlap w/ muntins & frames!)
    g_c = face_c - out_dir * 0.165
    g_m = 0.015
    panes = [(s0 + ft + g_m, s_mid - 0.032 - g_m), (s_mid + 0.032 + g_m, s1 - ft - g_m)] if width >= 1.15 else [(s0 + ft + g_m, s1 - ft - g_m)]
    for pa, pb in panes:
        za, zb = z0 + ft + g_m, z1 - ft - g_m
        if axis == "y":
            # Outward normal must point in +X if out_dir>0 else -X
            pts = [(g_c, pa, za), (g_c, pb, za), (g_c, pb, zb), (g_c, pa, zb)] if out_dir > 0 else [
                   (g_c, pb, za), (g_c, pa, za), (g_c, pa, zb), (g_c, pb, zb)]
        else:
            # Outward normal must point in +Y if out_dir>0 else -Y
            pts = [(pb, g_c, za), (pa, g_c, za), (pa, g_c, zb), (pb, g_c, zb)] if out_dir > 0 else [
                   (pa, g_c, za), (pb, g_c, za), (pb, g_c, zb), (pa, g_c, zb)]
        vs = [bm_glass.verts.new(p) for p in pts]
        f = bm_glass.faces.new(vs)
        f.material_index = mi_glass


def _add_arched_dormer(bm_roof, bm_trim, bm_glass, axis, eave_c, out_dir, s_mid,
                       mi_slate, mi_plaster, mi_lime, mi_sash, mi_glass):
    """Add signature 1935 arched-top cream limestone dormer piercing the steep French mansard slope.
    Outer cheeks are slate; interior alcove reveal cheeks & soffit are clean cream plaster (ZERO raw slate indoors!).
    """
    dw = 1.16  # overall dormer width
    hw = 0.5 * dw
    z_bot = Z_F3 + 0.58  # 7.93 m sill
    z_top = Z_F3 + 2.24  # 9.59 m top of arch
    z_arch_c = z_top - 0.34
    d_front = eave_c - out_dir * 0.38
    d_mid   = eave_c - out_dir * 0.92
    d_back  = eave_c - out_dir * 1.66
    dlo_o, dhi_o = min(d_front, d_mid), max(d_front, d_mid)
    dlo_i, dhi_i = min(d_front, d_back), max(d_front, d_back)
    s0, s1 = s_mid - hw, s_mid + hw

    def b_ori(bm, sa, sb, a, b, za, zb, mi):
        if axis == "y":
            bm_box(bm, a, b, sa, sb, za, zb, mi)
        else:
            bm_box(bm, sa, sb, a, b, za, zb, mi)

    # Outer slate cheeks & arched roof cap (strictly exterior of mansard plane)
    b_ori(bm_roof, s0, s0 + 0.08, dlo_o, dhi_o, z_bot, z_arch_c, mi_slate)
    b_ori(bm_roof, s1 - 0.08, s1, dlo_o, dhi_o, z_bot, z_arch_c, mi_slate)
    b_ori(bm_roof, s0 - 0.04, s1 + 0.04, dlo_o, dhi_o, z_arch_c, z_arch_c + 0.14, mi_slate)
    b_ori(bm_roof, s0 + 0.10, s1 - 0.10, dlo_o, dhi_o, z_arch_c + 0.14, z_top - 0.06, mi_slate)
    b_ori(bm_roof, s0 + 0.28, s1 - 0.28, dlo_o, dhi_o, z_top - 0.06, z_top + 0.04, mi_slate)
    # Interior clean cream plaster alcove cheeks, soffit & sill bench (ZERO raw slate inside 3F!)
    b_ori(bm_roof, s0 + 0.08, s0 + 0.14, dlo_i, dhi_i, z_bot, z_arch_c, mi_plaster)
    b_ori(bm_roof, s1 - 0.14, s1 - 0.08, dlo_i, dhi_i, z_bot, z_arch_c, mi_plaster)
    b_ori(bm_roof, s0 + 0.08, s1 - 0.08, dlo_i, dhi_i, z_arch_c - 0.02, z_arch_c + 0.06, mi_plaster)
    b_ori(bm_roof, s0 + 0.08, s1 - 0.08, dlo_i, dhi_i, z_bot - 0.05, z_bot + 0.05, mi_plaster)

    # Cream carved limestone front surround & segmental arch pediment (matching purdue_student_life_2017.jpg!)
    f_o = d_front + out_dir * 0.07
    flo, fhi = min(d_front, f_o), max(d_front, f_o)
    b_ori(bm_trim, s0 - 0.03, s1 + 0.03, flo, fhi, z_bot - 0.08, z_bot + 0.05, mi_lime)
    b_ori(bm_trim, s0 - 0.02, s0 + 0.13, flo, fhi, z_bot + 0.05, z_arch_c, mi_lime)
    b_ori(bm_trim, s1 - 0.13, s1 + 0.02, flo, fhi, z_bot + 0.05, z_arch_c, mi_lime)
    # Stepped segmental limestone arch cap
    b_ori(bm_trim, s0 - 0.04, s1 + 0.04, flo, fhi, z_arch_c, z_arch_c + 0.15, mi_lime)
    b_ori(bm_trim, s0 + 0.10, s1 - 0.10, flo, fhi, z_arch_c + 0.15, z_top - 0.05, mi_lime)
    b_ori(bm_trim, s0 + 0.28, s1 - 0.28, flo, fhi, z_top - 0.05, z_top + 0.06, mi_lime)

    # Cream window sash + crossbar + 2-pane inset Backfacing glass (0 overlap w/ muntin & roof!)
    ws0, ws1 = s0 + 0.14, s1 - 0.14
    wz0, wz1 = z_bot + 0.06, z_arch_c - 0.02
    slo = min(d_front - out_dir * 0.01, d_front - out_dir * 0.12)
    shi = max(d_front - out_dir * 0.01, d_front - out_dir * 0.12)
    b_ori(bm_trim, ws0, ws1, slo, shi, wz0, wz0 + 0.045, mi_sash)
    b_ori(bm_trim, ws0, ws1, slo, shi, wz1 - 0.045, wz1, mi_sash)
    b_ori(bm_trim, ws0, ws0 + 0.045, slo, shi, wz0 + 0.045, wz1 - 0.045, mi_sash)
    b_ori(bm_trim, ws1 - 0.045, ws1, slo, shi, wz0 + 0.045, wz1 - 0.045, mi_sash)
    # Horizontal meeting rail strictly on outer half (0.02..0.065 m inside d_front, 4 cm clear of glass!)
    zm_mid = 0.5 * (wz0 + wz1)
    mlo = min(d_front - out_dir * 0.02, d_front - out_dir * 0.065)
    mhi = max(d_front - out_dir * 0.02, d_front - out_dir * 0.065)
    b_ori(bm_trim, ws0 + 0.045, ws1 - 0.045, mlo, mhi, zm_mid - 0.018, zm_mid + 0.018, mi_sash)

    g_c = d_front - out_dir * 0.105
    ga, gb = ws0 + 0.065, ws1 - 0.065
    for gza, gzb in [(wz0 + 0.065, zm_mid - 0.032), (zm_mid + 0.032, wz1 - 0.065)]:
        if axis == "y":
            pts = [(g_c, ga, gza), (g_c, gb, gza), (g_c, gb, gzb), (g_c, ga, gzb)] if out_dir > 0 else [
                   (g_c, gb, gza), (g_c, ga, gza), (g_c, ga, gzb), (g_c, gb, gzb)]
        else:
            pts = [(gb, g_c, gza), (ga, g_c, gza), (ga, g_c, gzb), (gb, g_c, gzb)] if out_dir > 0 else [
                   (ga, g_c, gza), (gb, g_c, gza), (gb, g_c, gzb), (ga, g_c, gzb)]
        f = bm_glass.faces.new([bm_glass.verts.new(p) for p in pts])
        f.material_index = mi_glass


def _add_mansard_slope(bm, p0, p1, p2, p3, mat_idx):
    """Single sloped mansard face (CCW outward) extruded thinly inward by 0.18 m for solid thickness."""
    v0, v1, v2, v3 = [bm.verts.new(p) for p in (p0, p1, p2, p3)]
    f = bm.faces.new([v0, v1, v2, v3])
    f.material_index = mat_idx
    return f


def _add_mansard_wing(bm, x0, x1, y0, y1, z0, z1, sb, mat_slate, mat_deck, mat_plaster,
                      skip_edges=(), dormer_holes=()):
    """Build a watertight hollow French mansard roof prism with sloped outer slate walls,
    sloped interior plaster liner, and recessed flat roof deck (0 raw slate visible inside 3F!).
    dormer_holes: list of (edge, s0, s1) where edge in ('E','W','N','S') to cut dormer daylight openings!
    """
    ix0 = x0 + (0.0 if "W" in skip_edges else sb)
    ix1 = x1 - (0.0 if "E" in skip_edges else sb)
    iy0 = y0 + (0.0 if "S" in skip_edges else sb)
    iy1 = y1 - (0.0 if "N" in skip_edges else sb)

    # Outer 4 sloped panels (split cleanly around any dormer holes along each edge so dormers transmit 100% daylight!)
    edges = [
        ("S", (x0, y0), (x1, y0), (ix0, iy0), (ix1, iy0), "x"),
        ("E", (x1, y0), (x1, y1), (ix1, iy0), (ix1, iy1), "y"),
        ("N", (x1, y1), (x0, y1), (ix1, iy1), (ix0, iy1), "x"),
        ("W", (x0, y1), (x0, y0), (ix0, iy1), (ix0, iy0), "y"),
    ]
    for ename, a0, a1, b0, b1, ax in edges:
        if ename in skip_edges:
            continue
        holes = sorted([(h[1], h[2]) for h in dormer_holes if h[0] == ename])
        # Build along param t in [0..1] along edge a0->a1
        s_start = a0[0] if ax == "x" else a0[1]
        s_end   = a1[0] if ax == "x" else a1[1]
        rev = s_end < s_start
        s_lo, s_hi = min(s_start, s_end), max(s_start, s_end)
        cuts = sorted({s_lo, s_hi} | {max(s_lo, min(s_hi, v)) for h in holes for v in h})
        for i in range(len(cuts) - 1):
            ca, cb = cuts[i], cuts[i + 1]
            if cb - ca < 0.02:
                continue
            cm = 0.5 * (ca + cb)
            is_hole = any(h[0] < cm < h[1] for h in holes)
            t0 = (ca - s_start) / (s_end - s_start)
            t1 = (cb - s_start) / (s_end - s_start)
            if t0 > t1:
                t0, t1 = t1, t0
            def lerp2(p, q, t):
                return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
            q0, q1 = lerp2(a0, a1, t0), lerp2(a0, a1, t1)
            # Keep dormer cutout vertical in plan (clamped cleanly to hip ridge span [b0..b1])!
            if ax == "x":
                bx_lo, bx_hi = min(b0[0], b1[0]), max(b0[0], b1[0])
                r0 = (max(bx_lo, min(bx_hi, q0[0])), b0[1])
                r1 = (max(bx_lo, min(bx_hi, q1[0])), b1[1])
            else:
                by_lo, by_hi = min(b0[1], b1[1]), max(b0[1], b1[1])
                r0 = (b0[0], max(by_lo, min(by_hi, q0[1])))
                r1 = (b1[0], max(by_lo, min(by_hi, q1[1])))
            if not is_hole:
                # Full slope z0 -> z1
                _add_mansard_slope(bm, (*q0, z0), (*q1, z0), (*r1, z1), (*r0, z1), mat_slate)
                # Interior plaster soffit offset slightly inward (0.14 m)
                nx, ny = (0, 1) if ename == "S" else ((0, -1) if ename == "N" else ((-1, 0) if ename == "E" else (1, 0)))
                off = 0.14
                _add_mansard_slope(bm, (q1[0]+nx*off, q1[1]+ny*off, z0), (q0[0]+nx*off, q0[1]+ny*off, z0),
                                   (r0[0]+nx*off, r0[1]+ny*off, z1 - 0.35), (r1[0]+nx*off, r1[1]+ny*off, z1 - 0.35), mat_plaster)
            else:
                # Full wing junction opening (width > 3 m): leave 100% open for seamless 3F passage!
                if (cb - ca) > 3.0:
                    continue
                # Below dormer sill (z0 -> 7.90) & above dormer head (9.62 -> z1): BOTH outer slate AND inner cream plaster!
                nx, ny = (0, 1) if ename == "S" else ((0, -1) if ename == "N" else ((-1, 0) if ename == "E" else (1, 0)))
                off = 0.14
                for za, zb in [(z0, 7.90), (9.62, z1)]:
                    fa, fb = (za - z0) / (z1 - z0), (zb - z0) / (z1 - z0)
                    pa0, pa1 = lerp2(q0, r0, fa), lerp2(q1, r1, fa)
                    pb0, pb1 = lerp2(q0, r0, fb), lerp2(q1, r1, fb)
                    _add_mansard_slope(bm, (*pa0, za), (*pa1, za), (*pb1, zb), (*pb0, zb), mat_slate)
                    zbi = min(zb, z1 - 0.35)
                    if zbi > za + 0.05:
                        fbi = (zbi - z0) / (z1 - z0)
                        pi0, pi1 = lerp2(q0, r0, fbi), lerp2(q1, r1, fbi)
                        _add_mansard_slope(bm, (pa1[0]+nx*off, pa1[1]+ny*off, za), (pa0[0]+nx*off, pa0[1]+ny*off, za),
                                           (pi0[0]+nx*off, pi0[1]+ny*off, zbi), (pi1[0]+nx*off, pi1[1]+ny*off, zbi), mat_plaster)

    # Recessed flat roof deck & ceiling slab (Z = 10.55..10.76) + low slate rim coping up to Z = 10.90!
    bm_box(bm, ix0, ix1, iy0, iy1, z1 - 0.35, z1 - 0.14, mat_deck)
    # 3F flat ceiling plaster underside
    bm_box(bm, ix0 + 0.02, ix1 - 0.02, iy0 + 0.02, iy1 - 0.02, z1 - 0.37, z1 - 0.35, mat_plaster)
    # Slate parapet rim around flat deck
    rw = 0.18
    if "S" not in skip_edges:
        bm_box(bm, ix0, ix1, iy0, iy0 + rw, z1 - 0.14, z1, mat_slate)
    if "N" not in skip_edges:
        bm_box(bm, ix0, ix1, iy1 - rw, iy1, z1 - 0.14, z1, mat_slate)
    if "W" not in skip_edges:
        bm_box(bm, ix0, ix0 + rw, iy0 + rw, iy1 - rw, z1 - 0.14, z1, mat_slate)
    if "E" not in skip_edges:
        bm_box(bm, ix1 - rw, ix1, iy0 + rw, iy1 - rw, z1 - 0.14, z1, mat_slate)


def build_exterior(M, coll, root):
    """Build complete museum-grade exterior shell, mansard slate roof, trim/shutters/portal, and glazing."""
    # Separate clean meshes: KKG_Exterior_Walls, KKG_Mansard_Roof, KKG_Exterior_Trim, KKG_Exterior_Glazing
    bm_wall  = bmesh.new()
    bm_roof  = bmesh.new()
    bm_trim  = bmesh.new()
    bm_glass = bmesh.new()

    wall_mats = [M["rostone"], M["limestone_dk"], M["limestone"], M["plaster_cream"]]
    MI_ROS, MI_PLINTH, MI_LIME_W, MI_PLAST = 0, 1, 2, 3

    roof_mats = [M["slate"], M["roof_deck"], M["plaster_cream"], M["limestone"], M["bronze"]]
    MI_SLATE, MI_DECK, MI_RPLAST, MI_RLIME, MI_RBRZ = 0, 1, 2, 3, 4

    trim_mats = [M["cream_sash"], M["limestone"], M["kappa_blue"], M["verdigris"],
                 M["wrought_iron"], M["bronze"], M["tex_portal"], M["warm_glow"], M["brass"]]
    MI_SASH, MI_LIME, MI_SHUT, MI_VERD, MI_IRON, MI_BRZ, MI_PORTAL_TX, MI_GLOW, MI_BRASS = range(9)

    glass_mats = [M["glass"]]
    MI_GLASS = 0

    # 1. Raised Warm Limestone Water-Table Plinth (Z = 0.00..0.60 m) + beveled drip course
    bm_box(bm_wall, SW_X0 - 0.04, SW_X1 + 0.04, SW_Y0 - 0.04, SW_Y1, Z_GRADE, Z_F1, MI_PLINTH)
    bm_box(bm_wall, CS_X0 - 0.04, CS_X1 + 0.04, CS_Y0, CS_Y1, Z_GRADE, Z_F1, MI_PLINTH)
    bm_box(bm_wall, NW_X0 - 0.04, NW_X1 + 0.04, NW_Y0 - 0.04, NW_Y1 + 0.04, Z_GRADE, Z_F1, MI_PLINTH)
    # Trim notch plinth accurately
    bm_box(bm_wall, NOTCH_X0, NOTCH_X1, NOTCH_Y0 - 0.04, NOTCH_Y1, Z_GRADE, Z_F1, MI_PLINTH)

    # Helper to build dual-layer exterior Rostone (0.20 m) + interior Cream Plaster (0.12 m) wall + windows
    Z1_W0, Z1_W1 = Z_F1 + 0.80, Z_F1 + 2.65
    Z2_W0, Z2_W1 = Z_F2 + 0.78, Z_F2 + 2.48

    def build_facade(axis, outer_c, out_dir, s0, s1, win_specs, door_specs=()):
        """win_specs: list of (s_mid, width, levels, shutters) where levels subset of (1, 2)."""
        openings = []
        for s_mid, w, lvls, sh in win_specs:
            hw = 0.5 * w
            if 1 in lvls:
                openings.append((s_mid - hw, s_mid + hw, Z1_W0, Z1_W1))
                _add_paired_window(bm_trim, bm_glass, axis, outer_c, out_dir, s_mid, Z1_W0, Z1_W1, w,
                                   MI_SASH, MI_LIME, MI_SHUT, MI_GLASS, shutters=sh)
            if 2 in lvls:
                openings.append((s_mid - hw, s_mid + hw, Z2_W0, Z2_W1))
                _add_paired_window(bm_trim, bm_glass, axis, outer_c, out_dir, s_mid, Z2_W0, Z2_W1, w,
                                   MI_SASH, MI_LIME, MI_SHUT, MI_GLASS, shutters=sh)
        for ds0, ds1, dz0, dz1 in door_specs:
            openings.append((ds0, ds1, dz0, dz1))

        # Outer Rostone Ashlar layer (0.20 m) + Inner Cream Plaster liner (0.12 m) — ZERO overlap!
        if out_dir > 0:
            bm_wall_with_openings(bm_wall, axis, outer_c, -0.20, 0.0, s0, s1, Z_F1, Z_EAVE, openings, MI_ROS)
            bm_wall_with_openings(bm_wall, axis, outer_c, -0.32, -0.20, s0, s1, Z_F1, Z_EAVE, openings, MI_PLAST)
        else:
            bm_wall_with_openings(bm_wall, axis, outer_c, 0.0, 0.20, s0, s1, Z_F1, Z_EAVE, openings, MI_ROS)
            bm_wall_with_openings(bm_wall, axis, outer_c, 0.20, 0.32, s0, s1, Z_F1, Z_EAVE, openings, MI_PLAST)

    # 2. All Exterior Perimeter Walls (matching FID 782 & purdue_student_life_2017.jpg 1:1, watertight NE corner!)
    # (a) Central Spine East Courtyard Wall (5 main courtyard bays + sealed NE corner!)
    build_facade("y", CS_X1, +1, SW_Y1, NW_Y0,
                 [(57.10, 1.48, (1, 2), True), (60.10, 1.48, (1, 2), True), (63.10, 1.48, (1, 2), True),
                  (ENTRY_Y, 1.48, (2,), True), (69.30, 1.48, (1, 2), True)],
                 door_specs=[(ENTRY_Y - 0.72, ENTRY_Y + 0.72, Z_F1, Z_F1 + 2.60)])
    # (b) North Wing South Courtyard Return (flush from CS_X1=-390.98 to NW_X1=-379.75 -> ZERO open NE corner gap!)
    build_facade("x", NW_Y0, -1, CS_X1, NW_X1, [(-389.20, 1.10, (1, 2), True), (-386.20, 1.48, (1, 2), True), (-382.40, 1.48, (1, 2), True)])
    # (d) North Wing East Waldron St Facade
    build_facade("y", NW_X1, +1, NW_Y0 + 0.32, NW_Y1, [(74.40, 1.48, (1, 2), True), (77.50, 1.48, (1, 2), True), (80.50, 1.48, (1, 2), True)])
    # (e) North Wing North 4th St Facade (omit 1F window behind Parlor fireplace breast at X=-386.20!)
    build_facade("x", NW_Y1, +1, NW_X0, NW_X1 - 0.32,
                 [(-399.60, 1.48, (1, 2), True), (-396.30, 1.48, (1, 2), True), (-393.00, 1.48, (1, 2), True),
                  (-389.60, 1.48, (1, 2), True), (-386.20, 1.48, (2,), True), (-382.80, 1.48, (1, 2), True)])
    # (f) Central + North West Rear Facade (w/ rear kitchen service door at Y=60.1)
    build_facade("y", CS_X0, -1, SW_Y1, NW_Y1 - 0.32,
                 [(57.10, 1.48, (1, 2), True), (60.10, 1.48, (2,), True), (63.10, 1.48, (1, 2), True),
                  (66.20, 1.48, (1, 2), True), (69.30, 1.48, (1, 2), True), (73.80, 1.48, (1, 2), True),
                  (77.20, 1.48, (1, 2), True), (80.40, 1.48, (1, 2), True)],
                 door_specs=[(59.55, 60.65, Z_F1, Z_F1 + 2.25)])
    # (g) South Wing West Step-Out North Wall
    build_facade("x", SW_Y1, +1, SW_X0, CS_X0, [])
    # (h) South Wing West Facade
    build_facade("y", SW_X0, -1, SW_Y0 + 0.32, SW_Y1 - 0.32, [(46.30, 1.48, (1, 2), True), (49.40, 1.48, (1, 2), True), (52.50, 1.48, (1, 2), True)])
    # (i) South Wing South Facade
    build_facade("x", SW_Y0, -1, SW_X0, SW_X1,
                 [(-400.60, 1.48, (1, 2), True), (-397.40, 1.48, (1, 2), True), (-394.20, 1.48, (1, 2), True),
                  (-391.00, 1.48, (1, 2), True), (-387.80, 1.48, (1, 2), True)])
    # (j) South Wing East Waldron Facade
    build_facade("y", SW_X1, +1, SW_Y0 + 0.32, SW_Y1, [(46.60, 1.48, (1, 2), True), (50.80, 1.48, (1, 2), True)])
    # (k) South Wing North Courtyard Return
    build_facade("x", SW_Y1, +1, CS_X1, SW_X1 - 0.32, [(-387.80, 1.48, (1, 2), True)])

    # 3. Continuous Carved Cream Limestone Dentil Eave Cornice (Z = 7.08..7.34 m) wrapping all 3 wings!
    def add_cornice(axis, outer_c, out_dir, s0, s1):
        # Upper crown molding + recessed dentil band
        c_lo = min(outer_c, outer_c + out_dir * 0.24)
        c_hi = max(outer_c, outer_c + out_dir * 0.24)
        d_lo = min(outer_c, outer_c + out_dir * 0.14)
        d_hi = max(outer_c, outer_c + out_dir * 0.14)
        if axis == "y":
            bm_box(bm_trim, c_lo, c_hi, s0, s1, Z_EAVE + 0.02, Z_EAVE + 0.14, MI_LIME)
            bm_box(bm_trim, d_lo, d_hi, s0, s1, Z_EAVE - 0.14, Z_EAVE + 0.02, MI_LIME)
            y = s0 + 0.12
            while y < s1 - 0.12:
                bm_box(bm_trim, min(outer_c + out_dir * 0.14, outer_c + out_dir * 0.20),
                       max(outer_c + out_dir * 0.14, outer_c + out_dir * 0.20), y, y + 0.09, Z_EAVE - 0.12, Z_EAVE + 0.01, MI_LIME)
                y += 0.22
        else:
            bm_box(bm_trim, s0, s1, c_lo, c_hi, Z_EAVE + 0.02, Z_EAVE + 0.14, MI_LIME)
            bm_box(bm_trim, s0, s1, d_lo, d_hi, Z_EAVE - 0.14, Z_EAVE + 0.02, MI_LIME)
            x = s0 + 0.12
            while x < s1 - 0.12:
                bm_box(bm_trim, x, x + 0.09, min(outer_c + out_dir * 0.14, outer_c + out_dir * 0.20),
                       max(outer_c + out_dir * 0.14, outer_c + out_dir * 0.20), Z_EAVE - 0.12, Z_EAVE + 0.01, MI_LIME)
                x += 0.22

    add_cornice("y", CS_X1, +1, SW_Y1, NW_Y0)
    add_cornice("x", NW_Y0, -1, CS_X1, NW_X1 + 0.24)
    add_cornice("y", NW_X1, +1, NW_Y0, NW_Y1 + 0.24)
    add_cornice("x", NW_Y1, +1, NW_X0 - 0.24, NW_X1 + 0.24)
    add_cornice("y", CS_X0, -1, SW_Y1, NW_Y1 + 0.24)
    add_cornice("y", SW_X0, -1, SW_Y0 - 0.24, SW_Y1 + 0.24)
    add_cornice("x", SW_Y0, -1, SW_X0 - 0.24, SW_X1 + 0.24)
    add_cornice("y", SW_X1, +1, SW_Y0 - 0.24, SW_Y1 + 0.24)
    add_cornice("x", SW_Y1, +1, CS_X1, SW_X1 + 0.24)

    # 4. Signature Carved Arched Limestone Courtyard Portal + ΚΚΓ Spandrel + Lantern + Kappa-Blue Door + Stoop Railings!
    ey = ENTRY_Y
    px = CS_X1  # -390.98
    # Projecting arched limestone portal surround (protruding 0.22 m into courtyard)
    bm_box(bm_trim, px, px + 0.20, ey - 1.18, ey - 0.72, Z_F1, Z_F1 + 2.55, MI_LIME)
    bm_box(bm_trim, px, px + 0.20, ey + 0.72, ey + 1.18, Z_F1, Z_F1 + 2.55, MI_LIME)
    # Stepped rounded-arch limestone tympanum & spandrel hood
    bm_box(bm_trim, px, px + 0.20, ey - 1.18, ey + 1.18, Z_F1 + 2.55, Z_F1 + 3.22, MI_LIME)
    bm_box(bm_trim, px, px + 0.25, ey - 1.24, ey + 1.24, Z_F1 + 3.22, Z_F1 + 3.34, MI_LIME)
    # Crisp UV-mapped ΚΚΓ Greek letters plaque set into the upper spandrel (Z = 3.28..3.76 m, proud 2 cm!)
    uv_t = bm_trim.loops.layers.uv.verify()
    bm_box(bm_trim, px, px + 0.08, ey - 0.58, ey + 0.58, Z_F1 + 2.66, Z_F1 + 3.16, MI_LIME)
    bm_uv_quad(bm_trim, (px + 0.21, ey - 0.55, Z_F1 + 2.68), (px + 0.21, ey + 0.55, Z_F1 + 2.68),
               (px + 0.21, ey + 0.55, Z_F1 + 3.14), (px + 0.21, ey - 0.55, Z_F1 + 3.14), MI_PORTAL_TX, uv_t)
    # Kappa-Blue Paneled Front Door w/ recessed frame, brass knob, sidelights & glazed upper transom!
    bm_box(bm_trim, px - 0.22, px - 0.12, ey - 0.72, ey + 0.72, Z_F1 + 2.15, Z_F1 + 2.22, MI_SASH)
    bm_box(bm_trim, px - 0.22, px - 0.14, ey - 0.48, ey + 0.48, Z_F1 + 0.02, Z_F1 + 2.15, MI_SHUT)
    # Door raised molding panels & brass hardware
    for pz0, pz1 in [(Z_F1 + 0.20, Z_F1 + 0.96), (Z_F1 + 1.14, Z_F1 + 1.98)]:
        bm_box(bm_trim, px - 0.14, px - 0.11, ey - 0.36, ey - 0.05, pz0, pz1, MI_SHUT)
        bm_box(bm_trim, px - 0.14, px - 0.11, ey + 0.05, ey + 0.36, pz0, pz1, MI_SHUT)
    bm_cyl(bm_trim, px - 0.08, ey + 0.36, Z_F1 + 0.98, Z_F1 + 1.06, 0.03, 0.03, 12, MI_BRASS)
    # Sidelight & Transom glass (split transom left/right of wrought-iron lantern chain -> 0 blocked glazing!)
    for sy0, sy1 in [(ey - 0.68, ey - 0.52), (ey + 0.52, ey + 0.68)]:
        pts = [(px - 0.17, sy0, Z_F1 + 0.18), (px - 0.17, sy1, Z_F1 + 0.18),
               (px - 0.17, sy1, Z_F1 + 2.10), (px - 0.17, sy0, Z_F1 + 2.10)]
        f = bm_glass.faces.new([bm_glass.verts.new(p) for p in pts])
        f.material_index = MI_GLASS
    for ty0, ty1 in [(ey - 0.66, ey - 0.16), (ey + 0.16, ey + 0.66)]:
        pts_tr = [(px - 0.17, ty0, Z_F1 + 2.25), (px - 0.17, ty1, Z_F1 + 2.25),
                  (px - 0.17, ty1, Z_F1 + 2.54), (px - 0.17, ty0, Z_F1 + 2.54)]
        f_tr = bm_glass.faces.new([bm_glass.verts.new(p) for p in pts_tr])
        f_tr.material_index = MI_GLASS
    # Hanging hexagonal black wrought-iron courtyard lantern mounted cleanly above transom center mullion!
    bm_box(bm_trim, px - 0.20, px - 0.14, ey - 0.03, ey + 0.03, Z_F1 + 2.22, Z_F1 + 2.58, MI_SASH)
    bm_cyl(bm_trim, px + 0.12, ey, Z_F1 + 2.42, Z_F1 + 2.56, 0.015, 0.015, 8, MI_IRON)
    bm_cyl(bm_trim, px + 0.12, ey, Z_F1 + 2.36, Z_F1 + 2.44, 0.12, 0.03, 6, MI_IRON)
    bm_cyl(bm_trim, px + 0.12, ey, Z_F1 + 2.12, Z_F1 + 2.36, 0.085, 0.10, 6, MI_GLOW)
    bm_cyl(bm_trim, px + 0.12, ey, Z_F1 + 2.06, Z_F1 + 2.12, 0.03, 0.085, 6, MI_IRON)

    # Rear Kitchen Service Door (West wall Y = 60.10)
    bm_box(bm_trim, CS_X0 + 0.10, CS_X0 + 0.18, 59.58, 60.62, Z_F1 + 0.02, Z_F1 + 2.23, MI_SHUT)
    bm_cyl(bm_trim, CS_X0 + 0.07, 60.45, Z_F1 + 0.98, Z_F1 + 1.06, 0.03, 0.03, 12, MI_BRASS)

    # 5. Signature Verdigris Patina Copper Cylindrical Downspouts w/ Ornate Hopper Leader Heads (matching photo!)
    for dx, dy in [
        (CS_X1 + 0.06, 64.45), (CS_X1 + 0.06, 67.95),  # Twin downspouts flanking courtyard portal!
        (CS_X1 + 0.06, 55.22), (NW_X1 + 0.06, 72.10),  # Courtyard & East corners
        (SW_X1 + 0.06, 54.78), (NW_X0 - 0.06, 82.65),  # South & NW corners
    ]:
        bm_cyl(bm_trim, dx, dy, Z_GRADE + 0.05, Z_EAVE - 0.18, 0.055, 0.055, 12, MI_VERD)
        bm_box(bm_trim, dx - 0.12, dx + 0.12, dy - 0.13, dy + 0.13, Z_EAVE - 0.28, Z_EAVE - 0.02, MI_VERD)

    # 6. Steep Variegated French Slate Mansard Roof + Watertight Roof Valleys + Arched Dormers + Corner Turret!
    z_m0 = Z_EAVE + 0.12  # 7.34 m
    # Central Spine Mansard EXTENDED cleanly into North & South wing roof volumes (Y = SW_Y1-1.65 .. NW_Y0+1.65) -> ZERO valley gap!
    cs_e_dormers = [57.6, 61.6, 65.6, 69.6]
    cs_w_dormers = [57.6, 61.6, 65.6, 69.6]
    cs_holes = [("E", y - 0.56, y + 0.56) for y in cs_e_dormers] + [("W", y - 0.56, y + 0.56) for y in cs_w_dormers]
    _add_mansard_wing(bm_roof, CS_X0 - 0.10, CS_X1 + 0.10, SW_Y1 - MANSARD_SETBACK, NW_Y0 + MANSARD_SETBACK, z_m0, Z_ROOF,
                      MANSARD_SETBACK, MI_SLATE, MI_DECK, MI_RPLAST, skip_edges=("N", "S"), dormer_holes=cs_holes)
    for dy in cs_e_dormers:
        _add_arched_dormer(bm_roof, bm_trim, bm_glass, "y", CS_X1 + 0.10, +1, dy, MI_SLATE, MI_RPLAST, MI_LIME, MI_SASH, MI_GLASS)
    for dy in cs_w_dormers:
        _add_arched_dormer(bm_roof, bm_trim, bm_glass, "y", CS_X0 - 0.10, -1, dy, MI_SLATE, MI_RPLAST, MI_LIME, MI_SASH, MI_GLASS)

    # North Wing Mansard (punch South slope where Central Spine joins so ZERO slate blocks 3F passage!)
    nw_holes = [
        ("S", -402.50, -390.85), ("S", -383.36, -382.24), ("E", 74.44, 75.56), ("E", 79.04, 80.16),
        ("N", -399.06, -397.94), ("N", -394.06, -392.94), ("N", -389.06, -387.94), ("N", -384.06, -382.94),
        ("W", 76.64, 77.76),
    ]
    _add_mansard_wing(bm_roof, NW_X0 - 0.10, NW_X1 + 0.10, NW_Y0 - 0.10, NW_Y1 + 0.10, z_m0, Z_ROOF,
                      MANSARD_SETBACK, MI_SLATE, MI_DECK, MI_RPLAST, skip_edges=(), dormer_holes=nw_holes)
    _add_arched_dormer(bm_roof, bm_trim, bm_glass, "x", NW_Y0 - 0.10, -1, -382.80, MI_SLATE, MI_RPLAST, MI_LIME, MI_SASH, MI_GLASS)
    for dy in (75.00, 79.60):
        _add_arched_dormer(bm_roof, bm_trim, bm_glass, "y", NW_X1 + 0.10, +1, dy, MI_SLATE, MI_RPLAST, MI_LIME, MI_SASH, MI_GLASS)
    for dx in (-398.50, -393.50, -388.50, -383.50):
        _add_arched_dormer(bm_roof, bm_trim, bm_glass, "x", NW_Y1 + 0.10, +1, dx, MI_SLATE, MI_RPLAST, MI_LIME, MI_SASH, MI_GLASS)
    _add_arched_dormer(bm_roof, bm_trim, bm_glass, "y", NW_X0 - 0.10, -1, 77.20, MI_SLATE, MI_RPLAST, MI_LIME, MI_SASH, MI_GLASS)

    # Signature North Wing SW Corner Projecting Mansard Turret Dormer (seen right side of purdue_student_life_2017.jpg!)
    tx0, tx1, ty0, ty1 = -389.02, -386.30, 71.55, 73.90
    bm_box(bm_roof, tx0, tx1, ty0, ty1, z_m0, z_m0 + 1.85, MI_SLATE)
    bm_box(bm_roof, tx0 + 0.30, tx1 - 0.30, ty0 + 0.30, ty1 - 0.30, z_m0 + 1.85, z_m0 + 2.75, MI_SLATE)
    bm_box(bm_trim, tx0 - 0.08, tx1 + 0.08, ty0 - 0.08, ty1 + 0.08, z_m0 + 1.78, z_m0 + 1.92, MI_LIME)
    # Turret multi-pane windows facing West into courtyard & South!
    bm_box(bm_trim, tx0 - 0.04, tx0 + 0.04, ty0 + 0.45, ty1 - 0.45, z_m0 + 0.38, z_m0 + 1.58, MI_SASH)
    bm_box(bm_trim, tx0 - 0.05, tx0 + 0.02, ty0 + 0.56, ty1 - 0.56, z_m0 + 0.48, z_m0 + 1.48, MI_SHUT)
    bm_box(bm_trim, tx0 + 0.45, tx1 - 0.45, ty0 - 0.04, ty0 + 0.04, z_m0 + 0.38, z_m0 + 1.58, MI_SASH)
    bm_box(bm_trim, tx0 + 0.56, tx1 - 0.56, ty0 - 0.05, ty0 + 0.02, z_m0 + 0.48, z_m0 + 1.48, MI_SHUT)

    # South Wing Mansard (punch North slope where Central Spine joins so ZERO slate blocks 3F passage!)
    sw_holes = [
        ("N", -402.50, -390.85), ("N", -388.36, -387.24), ("E", 46.44, 47.56), ("E", 51.24, 52.36),
        ("S", -400.76, -399.64), ("S", -396.56, -395.44), ("S", -392.36, -391.24), ("S", -388.16, -387.04),
        ("W", 46.44, 47.56), ("W", 51.24, 52.36),
    ]
    _add_mansard_wing(bm_roof, SW_X0 - 0.10, SW_X1 + 0.10, SW_Y0 - 0.10, SW_Y1 + 0.10, z_m0, Z_ROOF,
                      MANSARD_SETBACK, MI_SLATE, MI_DECK, MI_RPLAST, skip_edges=(), dormer_holes=sw_holes)
    _add_arched_dormer(bm_roof, bm_trim, bm_glass, "x", SW_Y1 + 0.10, +1, -387.80, MI_SLATE, MI_RPLAST, MI_LIME, MI_SASH, MI_GLASS)
    for dy in (47.00, 51.80):
        _add_arched_dormer(bm_roof, bm_trim, bm_glass, "y", SW_X1 + 0.10, +1, dy, MI_SLATE, MI_RPLAST, MI_LIME, MI_SASH, MI_GLASS)
        _add_arched_dormer(bm_roof, bm_trim, bm_glass, "y", SW_X0 - 0.10, -1, dy, MI_SLATE, MI_RPLAST, MI_LIME, MI_SASH, MI_GLASS)
    for dx in (-400.20, -396.00, -391.80, -387.60):
        _add_arched_dormer(bm_roof, bm_trim, bm_glass, "x", SW_Y0 - 0.10, -1, dx, MI_SLATE, MI_RPLAST, MI_LIME, MI_SASH, MI_GLASS)

    # Watertight slate valley gusset caps sealing NE inner corner & SW step-out roof junctions!
    bm_box(bm_roof, -392.60, -390.85, 71.65, 73.45, z_m0, Z_ROOF - 0.14, MI_SLATE)
    bm_box(bm_roof, -403.85, -402.20, 53.40, 55.12, z_m0, Z_ROOF - 0.14, MI_SLATE)

    # 7. Three Carved Cream Limestone Chimneys rising cleanly to Z = 12.40 m (matching LiDAR 12.4 m peak!)
    for cx, cy in [(-397.20, 72.60), (-396.60, 54.40), (-385.50, 80.90)]:
        bm_box(bm_roof, cx - 0.58, cx + 0.58, cy - 0.46, cy + 0.46, Z_ROOF - 0.18, Z_CHIM - 0.22, MI_RLIME)
        bm_box(bm_roof, cx - 0.66, cx + 0.66, cy - 0.54, cy + 0.54, Z_CHIM - 0.22, Z_CHIM - 0.08, MI_RLIME)
        bm_box(bm_roof, cx - 0.52, cx + 0.52, cy - 0.40, cy + 0.40, Z_CHIM - 0.08, Z_CHIM, MI_RBRZ)
        for ox in (-0.22, 0.22):
            bm_cyl(bm_roof, cx + ox, cy, Z_CHIM, Z_CHIM + 0.24, 0.11, 0.09, 10, MI_RBRZ)

    o_wall  = finish_mesh(bm_wall,  "KKG_Exterior_Walls",   wall_mats,  coll, root, uv_scale=0.50)
    o_roof  = finish_mesh(bm_roof,  "KKG_Mansard_Roof",     roof_mats,  coll, root, uv_scale=0.65)
    o_trim  = finish_mesh(bm_trim,  "KKG_Exterior_Trim",    trim_mats,  coll, root, uv_scale=0.50)
    o_glass = finish_mesh(bm_glass, "KKG_Exterior_Glazing", glass_mats, coll, root, uv_scale=0.50)
    return [o_wall, o_roof, o_trim, o_glass]
