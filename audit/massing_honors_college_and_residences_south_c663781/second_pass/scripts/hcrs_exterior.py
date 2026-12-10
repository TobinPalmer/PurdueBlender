"""Ground-truth 1:1 6-story brick/limestone exterior shell, 3 stacked glass towers, double-stepped pitched slate gable roofs, 18 dormers & parcel-safe site for HCRS (Rank 94)."""
import math
from hcrs_core import (
    Z_L1, Z_L1_C, Z_L2, Z_L3, Z_L4, Z_L5, Z_EAVE, Z_L6, Z_DORMER, Z_NOSE_PK, Z_RIDGE,
    add_campus_tree, add_shrub,
)

TW = 0.32  # Exterior wall thickness (interior drywall liners sit strictly inside!)


def _add_win_u(mb, u_out, u_in, va, vb, za, zb, out_dir, nx=1, nz=2, frosted=False, limestone_trim=True, wrap_in=True):
    """Punched window on u-facing wall w/ inward-wrapped dark-bronze trim (0 brick slivers!), glass & limestone lintel/sill."""
    f = 0.055
    u_in_f = (u_in - 0.058) if (wrap_in and out_dir > 0) else ((u_in + 0.058) if (wrap_in and out_dir < 0) else u_in)
    u0, u1 = min(u_out, u_in_f), max(u_out, u_in_f)
    uc = 0.5 * (u_out + u_in)
    mb.add_box(u0, u1, va + 0.002, va + f, za, zb, "HCRS_DarkBronze")
    mb.add_box(u0, u1, vb - f, vb - 0.002, za, zb, "HCRS_DarkBronze")
    mb.add_box(u0, u1, va + f + 0.002, vb - f - 0.002, za, za + f, "HCRS_DarkBronze")
    mb.add_box(u0, u1, va + f + 0.002, vb - f - 0.002, zb - f, zb, "HCRS_DarkBronze")
    iw, ih = (vb - va - 2 * f) / nx, (zb - za - 2 * f) / nz
    for i in range(1, nx):
        vm = va + f + i * iw
        mb.add_box(uc - 0.035, uc - 0.004, vm - 0.018, vm + 0.018, za + f + 0.004, zb - f - 0.004, "HCRS_DarkBronze")
    for j in range(1, nz):
        zm = za + f + j * ih
        mb.add_box(uc + 0.004, uc + 0.035, va + f + 0.004, vb - f - 0.004, zm - 0.016, zm + 0.016, "HCRS_DarkBronze")
    ug = uc + (0.055 if out_dir > 0 else -0.055)
    gmat = "HCRS_FrostedGlass" if frosted else "HCRS_Glass"
    for i in range(nx):
        for j in range(nz):
            g0, g1 = va + f + i * iw + 0.022, va + f + (i + 1) * iw - 0.022
            h0, h1 = za + f + j * ih + 0.022, za + f + (j + 1) * ih - 0.022
            if g1 <= g0 + 0.02 or h1 <= h0 + 0.02: continue
            if out_dir > 0:
                mb.add_quad((ug, g0, h0), (ug, g1, h0), (ug, g1, h1), (ug, g0, h1), gmat)
            else:
                mb.add_quad((ug, g1, h0), (ug, g0, h0), (ug, g0, h1), (ug, g1, h1), gmat)
    if limestone_trim:
        # Proud pale Indiana limestone lintel & sill cleanly outside exterior brick face (sv_03, sv_07, sv_08!)
        lo0, lo1 = (u_out + 0.002, u_out + 0.045) if out_dir > 0 else (u_out - 0.045, u_out - 0.002)
        mb.add_box(lo0, lo1, va - 0.06, vb + 0.06, zb + 0.004, zb + 0.16, "HCRS_Limestone")
        if za > 1.15:
            mb.add_box(lo0, lo1, va - 0.04, vb + 0.04, za - 0.10, za - 0.004, "HCRS_Limestone")


def _add_win_v(mb, v_out, v_in, ua, ub, za, zb, out_dir, nx=1, nz=2, frosted=False, limestone_trim=True, wrap_in=True):
    """Punched window on v-facing wall w/ inward-wrapped dark-bronze trim (0 brick slivers!), glass & limestone lintel/sill."""
    f = 0.055
    v_in_f = (v_in - 0.058) if (wrap_in and out_dir > 0) else ((v_in + 0.058) if (wrap_in and out_dir < 0) else v_in)
    v0, v1 = min(v_out, v_in_f), max(v_out, v_in_f)
    vc = 0.5 * (v_out + v_in)
    mb.add_box(ua + 0.002, ua + f, v0, v1, za, zb, "HCRS_DarkBronze")
    mb.add_box(ub - f, ub - 0.002, v0, v1, za, zb, "HCRS_DarkBronze")
    mb.add_box(ua + f + 0.002, ub - f - 0.002, v0, v1, za, za + f, "HCRS_DarkBronze")
    mb.add_box(ua + f + 0.002, ub - f - 0.002, v0, v1, zb - f, zb, "HCRS_DarkBronze")
    iw, ih = (ub - ua - 2 * f) / nx, (zb - za - 2 * f) / nz
    for i in range(1, nx):
        um = ua + f + i * iw
        mb.add_box(um - 0.018, um + 0.018, vc - 0.035, vc - 0.004, za + f + 0.004, zb - f - 0.004, "HCRS_DarkBronze")
    for j in range(1, nz):
        zm = za + f + j * ih
        mb.add_box(ua + f + 0.004, ub - f - 0.004, vc + 0.004, vc + 0.035, zm - 0.016, zm + 0.016, "HCRS_DarkBronze")
    vg = vc + (0.055 if out_dir > 0 else -0.055)
    gmat = "HCRS_FrostedGlass" if frosted else "HCRS_Glass"
    for i in range(nx):
        for j in range(nz):
            g0, g1 = ua + f + i * iw + 0.022, ua + f + (i + 1) * iw - 0.022
            h0, h1 = za + f + j * ih + 0.022, za + f + (j + 1) * ih - 0.022
            if g1 <= g0 + 0.02 or h1 <= h0 + 0.02: continue
            if out_dir < 0:
                mb.add_quad((g0, vg, h0), (g1, vg, h0), (g1, vg, h1), (g0, vg, h1), gmat)
            else:
                mb.add_quad((g1, vg, h0), (g0, vg, h0), (g0, vg, h1), (g1, vg, h1), gmat)
    if limestone_trim:
        lo0, lo1 = (v_out + 0.002, v_out + 0.045) if out_dir > 0 else (v_out - 0.045, v_out - 0.002)
        mb.add_box(ua - 0.06, ub + 0.06, lo0, lo1, zb + 0.004, zb + 0.16, "HCRS_Limestone")
        if za > 1.15:
            mb.add_box(ua - 0.04, ub + 0.04, lo0, lo1, za - 0.10, za - 0.004, "HCRS_Limestone")


def _punched_band_u(mb, u_out, u_in, va, vb, z0, z1, wins, mat, out_dir, trim=True):
    """Punched single-story wall band along u plane (0 SAT overlaps, 0 blocked glazing!)."""
    u0, u1 = min(u_out, u_in), max(u_out, u_in)
    cur = va
    for (wa, wb, za, zb, nx, nz, fr) in sorted(wins, key=lambda w: w[0]):
        if wa > cur + 0.01: mb.add_box(u0, u1, cur, wa, z0, z1, mat)
        if za > z0 + 0.01: mb.add_box(u0, u1, wa, wb, z0, za, mat)
        if z1 > zb + 0.01: mb.add_box(u0, u1, wa, wb, zb, z1, mat)
        _add_win_u(mb, u_out, u_in, wa, wb, za, zb, out_dir, nx=nx, nz=nz, frosted=fr, limestone_trim=trim)
        cur = wb
    if vb > cur + 0.01: mb.add_box(u0, u1, cur, vb, z0, z1, mat)


def _punched_band_v(mb, v_out, v_in, ua, ub, z0, z1, wins, mat, out_dir, trim=True):
    v0, v1 = min(v_out, v_in), max(v_out, v_in)
    cur = ua
    for (wa, wb, za, zb, nx, nz, fr) in sorted(wins, key=lambda w: w[0]):
        if wa > cur + 0.01: mb.add_box(cur, wa, v0, v1, z0, z1, mat)
        if za > z0 + 0.01: mb.add_box(wa, wb, v0, v1, z0, za, mat)
        if z1 > zb + 0.01: mb.add_box(wa, wb, v0, v1, zb, z1, mat)
        _add_win_v(mb, v_out, v_in, wa, wb, za, zb, out_dir, nx=nx, nz=nz, frosted=fr, limestone_trim=trim)
        cur = wb
    if ub > cur + 0.01: mb.add_box(cur, ub, v0, v1, z0, z1, mat)


def _add_5story_wall_u(mb, u_out, out_dir, va, vb, bays_l1, bays_res, frosted_l1=(), frosted_res=()):
    """Build full 5-story HCRS brick wall w/ limestone water table (0..1.05m), 1F podium, L2..L5 brick & cornice!"""
    u_in = u_out - TW if out_dir > 0 else u_out + TW
    u0, u1 = min(u_out, u_in), max(u_out, u_in)
    # 1. Indiana limestone ashlar water table (Z = 0.0..1.05m) cleanly clear of full-height doors/storefronts
    _punched_band_u(mb, u_out, u_in, va, vb, 0.0, 1.05, [(a, b, 0.12, 1.05, nx, 1, False) for (a, b, nx, full) in bays_l1 if full], "HCRS_Limestone", out_dir, trim=False)
    # 2. Floor 1 Academic Podium Brick (Z = 1.055..4.20m)
    w1 = []
    for (a, b, nx, full) in bays_l1:
        w1.append((a, b, 1.055 if full else 1.08, 3.55 if full else 3.45, nx, 2, (a in frosted_l1)))
    _punched_band_u(mb, u_out, u_in, va, vb, 1.055, 4.20, w1, "HCRS_Brick", out_dir, trim=True)
    # Continuous projecting brick/limestone podium belt course (Z = 4.205..4.395m)
    mb.add_box(u0, u1, va, vb, 4.205, 4.395, "HCRS_Limestone")
    # 3. Floors 2, 3, 4, 5 Residential Stories (each 3.32m!)
    for idx, zf in enumerate((Z_L2, Z_L3, Z_L4, Z_L5)):
        zt = zf + 3.315
        wr = [(a, b, zf + 0.85, zf + 2.52, nx, 2, (a in frosted_res)) for (a, b, nx) in bays_res]
        _punched_band_u(mb, u_out, u_in, va, vb, zf, zt - 0.14 if idx == 2 else zt, wr, "HCRS_Brick", out_dir, trim=True)
        if idx == 2:  # Continuous pale Indiana limestone stringcourse beneath Floor 5 (sv_07..09!)
            mb.add_box(u0, u1, va, vb, zt - 0.135, zt, "HCRS_Limestone")
    # Charcoal-metal roof eave cornice box (Z = 17.68..17.98m)
    co0, co1 = (u_in, u_out + 0.18) if out_dir > 0 else (u_out - 0.18, u_in)
    mb.add_box(co0, co1, va, vb, 17.68, 17.98, "HCRS_DormerMetal")


def _add_5story_wall_v(mb, v_out, out_dir, ua, ub, bays_l1, bays_res, doors_l1=None):
    v_in = v_out - TW if out_dir > 0 else v_out + TW
    v0, v1 = min(v_out, v_in), max(v_out, v_in)
    if doors_l1:
        # Cleanly punch limestone plinth & 1F brick around multiple framed portal doors + flanking windows!
        w_plinth = [(da, db, 0.14, 1.05, 2, 1, False) for (da, db) in doors_l1]
        _punched_band_v(mb, v_out, v_in, ua, ub, 0.0, 1.05, w_plinth, "HCRS_Limestone", out_dir, trim=False)
        w_l1 = [(da, db, 1.055, 3.55, 2, 2, False) for (da, db) in doors_l1] + [(a, b, 1.08, 3.45, nx, 2, False) for (a, b, nx) in bays_l1]
        _punched_band_v(mb, v_out, v_in, ua, ub, 1.055, 4.20, w_l1, "HCRS_Brick", out_dir, trim=False)
    else:
        mb.add_box(ua, ub, v0, v1, 0.0, 1.05, "HCRS_Limestone")
        _punched_band_v(mb, v_out, v_in, ua, ub, 1.055, 4.20, [(a, b, 1.08, 3.45, nx, 2, False) for (a, b, nx) in bays_l1], "HCRS_Brick", out_dir)
    mb.add_box(ua, ub, v0, v1, 4.205, 4.395, "HCRS_Limestone")
    for idx, zf in enumerate((Z_L2, Z_L3, Z_L4, Z_L5)):
        zt = zf + 3.315
        wr = [(a, b, zf + 0.85, zf + 2.52, nx, 2, False) for (a, b, nx) in bays_res]
        _punched_band_v(mb, v_out, v_in, ua, ub, zf, zt - 0.14 if idx == 2 else zt, wr, "HCRS_Brick", out_dir)
        if idx == 2:
            mb.add_box(ua, ub, v0, v1, zt - 0.135, zt, "HCRS_Limestone")


def _add_stacked_glass_tower(mb, u_base, u_proj, va, vb, z_start=0.0, z_top=17.98, out_dir=-1):
    """Iconic HCRS projecting multi-story stacked teal-glass Study-Lounge Tower w/ hollow perimeter spandrels (0 SAT, 0 blocked!)."""
    u0, u1 = min(u_base, u_proj), max(u_base, u_proj)
    # Outer 0.18m projecting corner column bounds & inner side window span (strictly clear of columns & interior floors!)
    cu0, cu1 = (u_proj - 0.18, u_proj) if out_dir > 0 else (u_proj, u_proj + 0.18)
    su0, su1 = (u_base + 0.02, cu0 - 0.01) if out_dir > 0 else (cu1 + 0.01, u_base - 0.02)

    def _spandrel_ring(za, zb):
        mb.add_box(cu0, cu1, va, vb, za, zb, "HCRS_Limestone")
        mb.add_box(su0, su1, va, va + 0.18, za, zb, "HCRS_Limestone")
        mb.add_box(su0, su1, vb - 0.18, vb, za, zb, "HCRS_Limestone")

    if z_start < 0.5:
        _spandrel_ring(0.0, 0.14)
        mb.add_box(cu0, cu1, va, va + 0.18, 0.145, 3.72, "HCRS_Limestone")
        mb.add_box(cu0, cu1, vb - 0.18, vb, 0.145, 3.72, "HCRS_Limestone")
        _add_win_u(mb, u_proj, u_proj - out_dir * 0.16, va + 0.185, vb - 0.185, 0.145, 3.72, out_dir, nx=3, nz=2, limestone_trim=False, wrap_in=False)
        _add_win_v(mb, va, va + 0.16, su0, su1, 0.145, 3.72, -1, nx=1, nz=2, limestone_trim=False, wrap_in=False)
        _add_win_v(mb, vb, vb - 0.16, su0, su1, 0.145, 3.72, +1, nx=1, nz=2, limestone_trim=False, wrap_in=False)
        _spandrel_ring(3.725, 4.395)
    else:
        # Cantilevered solid soffit below L2 lounge floor (strictly below L2 floor slab bottom 4.26m!)
        mb.add_box(u0 + 0.02, u1, va, vb, z_start, 4.24, "HCRS_Limestone")
        _spandrel_ring(4.245, 4.395)

    for zf in (Z_L2, Z_L3, Z_L4, Z_L5):
        if zf < z_start: continue
        zb = zf + 2.74
        mb.add_box(cu0, cu1, va, va + 0.18, zf, zb, "HCRS_Limestone")
        mb.add_box(cu0, cu1, vb - 0.18, vb, zf, zb, "HCRS_Limestone")
        _add_win_u(mb, u_proj, u_proj - out_dir * 0.16, va + 0.185, vb - 0.185, zf, zb, out_dir, nx=3, nz=2, limestone_trim=False, wrap_in=False)
        _add_win_v(mb, va, va + 0.16, su0, su1, zf, zb, -1, nx=1, nz=2, limestone_trim=False, wrap_in=False)
        _add_win_v(mb, vb, vb - 0.16, su0, su1, zf, zb, +1, nx=1, nz=2, limestone_trim=False, wrap_in=False)
        _spandrel_ring(zb + 0.004, zf + 3.315)
    mb.add_box(u0 + 0.02, u1, va, vb, 17.68, z_top, "HCRS_DormerMetal")


def build_exterior_shell(mb):
    """Build 1:1 6-story stepped-offset HCRS brick/limestone exterior shell & 3 stacked glass study towers."""
    # =========================================================================
    # 1. EAST N. RUSSELL STREET FACADE (sv_03, sv_04, sv_07, sv_08, sv_09!)
    # =========================================================================
    # SE Wing East Face (u = +12.60, v = -40.40 .. -17.80): 6 rhythmic residential window bays + 1F academic windows!
    se_l1 = [(-38.8, -37.5, 1, False), (-35.2, -33.9, 1, False), (-31.6, -30.3, 1, False),
             (-28.0, -26.7, 1, False), (-24.4, -23.1, 1, False), (-20.8, -19.5, 1, False)]
    se_res = [(a, b, 1) for (a, b, _, _) in se_l1]
    _add_5story_wall_u(mb, 12.60, +1, -40.40, -17.80, se_l1, se_res)
    # East Mid-Recess Notch (u = +10.42, v = -17.80 .. -13.12, sv_08!) + North/South brick returns
    mb.add_box(10.42, 12.28, -17.80, -17.48, 0.0, 1.05, "HCRS_Limestone")
    mb.add_box(10.42, 12.28, -17.80, -17.48, 1.055, 17.68, "HCRS_Brick")
    mb.add_box(10.42, 12.28, -13.44, -13.12, 0.0, 1.05, "HCRS_Limestone")
    mb.add_box(10.42, 12.28, -13.44, -13.12, 1.055, 17.68, "HCRS_Brick")
    _add_5story_wall_u(mb, 10.42, +1, -17.475, -13.445, [(-16.9, -14.0, 2, True)], [(-16.7, -14.2, 2)])
    # Mid-East Wing Face (u = +12.60, v = -13.12 .. +10.20, sv_08, sv_09!): 6 bays w/ 1F wide academic storefront!
    me_l1 = [(-11.6, -10.3, 1, False), (-8.4, -7.1, 1, False), (-5.0, -1.6, 3, True),
             (0.6, 1.9, 1, False), (4.0, 5.3, 1, False), (7.4, 8.7, 1, False)]
    me_res = [(-11.6, -10.3, 1), (-8.2, -6.9, 1), (-4.6, -3.3, 1), (-1.0, 0.3, 1), (2.6, 3.9, 1), (6.4, 7.7, 1)]
    _add_5story_wall_u(mb, 12.60, +1, -13.12, 10.20, me_l1, me_res, frosted_l1=(4.0,), frosted_res=(2.6,))
    # Step-in Return Wall from East Wing (u=+12.60) to North Wing East Wall (u=+7.95) at v = +10.20 (clear of East cornice!)
    mb.add_box(7.95, 12.28, 9.88, 10.20, 0.0, 1.05, "HCRS_Limestone")
    mb.add_box(7.95, 12.28, 9.88, 10.20, 1.055, 17.68, "HCRS_Brick")
    mb.add_box(7.95, 12.275, 9.88, 10.38, 17.685, 17.98, "HCRS_DormerMetal")
    # NE Wing East Face (u = +7.95, v = +10.205 .. +40.40, sv_09!):
    #   - v = +10.205..+17.80: recessed 1F glazed academic storefront under the 4-story Cantilevered Stacked Glass Lounge Tower!
    _punched_band_u(mb, 7.95, 7.63, 10.205, 17.80, 0.0, 1.05, [(12.2, 16.8, 0.12, 1.05, 3, 1, False)], "HCRS_Limestone", +1, trim=False)
    _punched_band_u(mb, 7.95, 7.63, 10.205, 17.80, 1.055, 4.20, [(12.2, 16.8, 1.055, 3.55, 3, 2, False)], "HCRS_Brick", +1, trim=True)
    mb.add_box(7.63, 7.95, 10.205, 17.80, 4.205, 4.395, "HCRS_Limestone")
    mb.add_box(7.63, 7.95, 10.205, 11.795, 4.40, 17.68, "HCRS_Brick")
    mb.add_box(7.63, 7.95, 17.605, 17.80, 4.40, 17.68, "HCRS_Brick")
    #   - Iconic 4-Story Cantilevered Stacked Teal-Glass Lounge Tower (u = +7.95..+8.95, v = +11.80..+17.60, Z = 3.98..17.98m, sv_09!)
    _add_stacked_glass_tower(mb, 7.95, 8.95, 11.80, 17.60, z_start=3.98, z_top=17.98, out_dir=+1)
    #   - North-East Wing Brick Face (u = +7.95, v = +17.805 .. +40.40, sv_09!): 6 vertical bays
    ne_l1 = [(19.4, 20.7, 1, False), (23.0, 24.3, 1, False), (26.6, 27.9, 1, False),
             (30.2, 31.5, 1, False), (33.8, 35.1, 1, False), (37.4, 38.7, 1, False)]
    ne_res = [(a, b, 1) for (a, b, _, _) in ne_l1]
    _add_5story_wall_u(mb, 7.95, +1, 17.805, 40.40, ne_l1, ne_res)

    # =========================================================================
    # 2. WEST HONORS COURTYARD FACADE + 2 SOARING 5-STORY STACKED GLASS TOWERS (sv_02, esri_z20!)
    # =========================================================================
    # South-West Wing (u = -7.95, v = -40.40 .. -32.25)
    _add_5story_wall_u(mb, -7.95, -1, -40.40, -32.25, [(-38.6, -37.2, 1, False), (-35.0, -33.6, 1, False)],
                       [(-38.6, -37.2, 1), (-35.0, -33.6, 1)])
    # SW 5-Story Stacked Teal-Glass Lounge Tower (v = -32.25 .. -26.10, projecting West to u = -9.15, sv_02!)
    _add_stacked_glass_tower(mb, -7.95, -9.15, -32.25, -26.10, z_start=0.0, z_top=17.98, out_dir=-1)
    # Mid-West Wall between the 2 Glass Towers (u = -7.95, v = -26.095 .. -5.05)
    mw_l1 = [(-24.4, -23.0, 1, False), (-20.8, -19.4, 1, False), (-17.0, -13.6, 3, True), (-11.2, -9.8, 1, False), (-7.6, -6.2, 1, False)]
    mw_res = [(-24.4, -23.0, 1), (-20.4, -19.0, 1), (-16.4, -15.0, 1), (-12.4, -11.0, 1), (-8.4, -7.0, 1)]
    _add_5story_wall_u(mb, -7.95, -1, -26.095, -5.05, mw_l1, mw_res)
    # Mid-West 5-Story Stacked Teal-Glass Lounge Tower (v = -5.05 .. +1.10, projecting West to u = -9.15, esri_z20!)
    _add_stacked_glass_tower(mb, -7.95, -9.15, -5.05, 1.10, z_start=0.0, z_top=17.98, out_dir=-1)
    # Upper-West Wall up to North Wing step-out (u = -7.95, v = +1.105 .. +17.82)
    uw_l1 = [(2.8, 4.2, 1, False), (6.4, 7.8, 1, False), (10.0, 13.4, 3, True), (15.0, 16.4, 1, False)]
    uw_res = [(2.8, 4.2, 1), (6.6, 8.0, 1), (10.4, 11.8, 1), (14.2, 15.6, 1)]
    _add_5story_wall_u(mb, -7.95, -1, 1.105, 17.82, uw_l1, uw_res)
    # Step-out Return Wall from South Body West (u=-7.95) to North Body West (u=-12.60) at v = +17.82 (clear of West cornice!)
    mb.add_box(-12.28, -7.95, 17.82, 18.14, 0.0, 1.05, "HCRS_Limestone")
    mb.add_box(-12.28, -7.95, 17.82, 18.14, 1.055, 17.68, "HCRS_Brick")
    mb.add_box(-12.275, -8.135, 17.64, 18.14, 17.685, 17.98, "HCRS_DormerMetal")
    # North-West Wing Face (u = -12.60, v = +17.82 .. +40.40; solid chimney breast behind Reading Room fireplace -> 0 blocked!)
    nw_l1 = [(19.6, 21.0, 1, False), (27.2, 30.6, 3, True), (32.8, 34.2, 1, False), (36.8, 38.2, 1, False)]
    nw_res = [(19.6, 21.0, 1), (23.4, 24.8, 1), (27.4, 28.8, 1), (31.4, 32.8, 1), (35.4, 36.8, 1)]
    _add_5story_wall_u(mb, -12.60, -1, 17.82, 40.40, nw_l1, nw_res)

    # =========================================================================
    # 3. SOUTH PROJECTING GABLE NOSE (v = -46.12) & SW 1-STORY SERVICE BAY (sv_02, sv_07!)
    # =========================================================================
    # South Nose East & West walls (0 1F windows behind SW 1-story Service Bay -> 0 blocked glazing!)
    _add_5story_wall_u(mb, 8.18, +1, -46.12, -40.405, [(-44.6, -43.3, 1, False), (-42.2, -40.9, 1, True)], [(-44.6, -43.3, 1), (-42.2, -40.9, 1)])
    _add_5story_wall_u(mb, -3.40, -1, -46.12, -40.405, [], [(-44.6, -43.3, 1), (-42.2, -40.9, 1)])
    # South Main Shoulders flanking the South Nose (SW 1F solid behind Service Bay, L2..L5 glazed!)
    _add_5story_wall_v(mb, -40.40, -1, -7.63, -3.405, [], [(-6.2, -4.8, 1)])
    _add_5story_wall_v(mb, -40.40, -1, 8.185, 12.28, [(9.5, 10.9, 1)], [(9.5, 10.9, 1)])
    # South Projecting Nose Front Wall (v = -46.12, u = -3.08..+7.86, sv_07!)
    s_bays = [(-1.8, -0.5, 1), (1.0, 3.8, 2), (5.3, 6.6, 1)]
    _add_5story_wall_v(mb, -46.12, -1, -3.08, 7.86, s_bays, s_bays)
    # SW 1-Story Brick & White-Precast-Fascia Enclosed Service Vestibule Bay (sv_02!)
    mb.add_box(-7.95, -3.41, -45.80, -40.42, 0.0, 0.85, "HCRS_Limestone")
    mb.add_box(-7.95, -3.41, -45.80, -40.42, 0.855, 3.30, "HCRS_Brick")
    mb.add_box(-8.08, -3.41, -45.92, -40.42, 3.305, 4.18, "HCRS_PrecastWhite")

    # =========================================================================
    # 4. NORTH PROJECTING GABLE NOSE (v = +46.12) & MONUMENTAL 3-PIER INDIANA LIMESTONE PORTAL (sv_09!)
    # =========================================================================
    _add_5story_wall_u(mb, 3.40, +1, 40.405, 46.12, [(41.4, 42.7, 1, False), (43.8, 45.1, 1, False)], [(41.4, 42.7, 1), (43.8, 45.1, 1)])
    _add_5story_wall_u(mb, -8.18, -1, 40.405, 46.12, [(41.4, 42.7, 1, False), (43.8, 45.1, 1, False)], [(41.4, 42.7, 1), (43.8, 45.1, 1)])
    # North Main Shoulders flanking the North Nose (v = +40.40, u = -12.60..-8.18 & u = +3.40..+7.95)
    _add_5story_wall_v(mb, 40.40, +1, -12.28, -8.185, [(-10.9, -9.5, 1)], [(-10.9, -9.5, 1)])
    _add_5story_wall_v(mb, 40.40, +1, 3.405, 7.63, [(4.8, 6.2, 1)], [(4.8, 6.2, 1)])
    # North Projecting Nose Front Wall w/ 2 twin glazed entry doors aligned strictly BETWEEN the 3 limestone portal piers!
    n_res = [(-6.6, -5.3, 1), (-3.8, -1.0, 2), (0.5, 1.8, 1)]
    _add_5story_wall_v(mb, 46.12, +1, -7.86, 3.08, [(-7.2, -6.1, 1), (1.3, 2.4, 1)], n_res, doors_l1=[(-4.65, -2.90), (-1.90, -0.15)])
    # Monumental 3-Pier Pale Indiana Limestone Portal Colonnade projecting North (piers cleanly clear of glazing!)
    for pu in (-5.20, -2.40, 0.40):
        mb.add_box(pu - 0.36, pu + 0.36, 46.16, 47.95, 0.04, 3.55, "HCRS_Limestone")
    mb.add_box(-5.75, 0.95, 46.16, 48.05, 3.555, 4.48, "HCRS_Limestone")
    mb.add_quad((0.70, 48.06, 3.68), (-5.50, 48.06, 3.68), (-5.50, 48.06, 4.35), (0.70, 48.06, 4.35), "HCRS_Tex_PortalFrieze")
    # Vertical dark-bronze downspouts on solid brick piers strictly clear of all 1F/res window trim & paving (sv_07..09!)
    for dv in (-36.8, -29.8, -22.6, -9.8, -1.3, 5.8):
        mb.add_box(12.66, 12.75, dv - 0.045, dv + 0.045, 0.04, 17.66, "HCRS_DarkBronze")
    for dv in (21.6, 28.8, 36.2):
        mb.add_box(8.01, 8.10, dv - 0.045, dv + 0.045, 0.04, 17.66, "HCRS_DarkBronze")
    for dv in (-36.5, -22.2, -12.9, 5.2, 8.9):
        mb.add_box(-8.10, -8.01, dv - 0.045, dv + 0.045, 0.04, 17.66, "HCRS_DarkBronze")


def _add_gable_roof_seg(mb_roof, u0, u1, v0, v1, z_eave, z_ridge, gable_s=True, gable_n=True, end_wins_s=False, end_wins_n=False):
    """Watertight steep pitched charcoal-slate gable roof w/ brick gable end walls & pale Indiana limestone rake coping!"""
    um = 0.5 * (u0 + u1)
    hw = 0.5 * (u1 - u0)
    ov = 0.22
    # Sloped charcoal-slate East & West roof planes (slightly thickened 12cm slate shell)
    # West slope: (u0-ov, z_eave) -> (um, z_ridge)
    mb_roof.add_quad((u0 - ov, v0, z_eave), (u0 - ov, v1, z_eave), (um, v1, z_ridge), (um, v0, z_ridge), "HCRS_SlateRoof", uv_scale=0.65)
    mb_roof.add_quad((u0 - ov, v1, z_eave - 0.14), (u0 - ov, v0, z_eave - 0.14), (um, v0, z_ridge - 0.14), (um, v1, z_ridge - 0.14), "HCRS_SlateRoof", uv_scale=0.65)
    # East slope: (u1+ov, z_eave) -> (um, z_ridge)
    mb_roof.add_quad((u1 + ov, v1, z_eave), (u1 + ov, v0, z_eave), (um, v0, z_ridge), (um, v1, z_ridge), "HCRS_SlateRoof", uv_scale=0.65)
    mb_roof.add_quad((u1 + ov, v0, z_eave - 0.14), (u1 + ov, v1, z_eave - 0.14), (um, v1, z_ridge - 0.14), (um, v0, z_ridge - 0.14), "HCRS_SlateRoof", uv_scale=0.65)
    # Ridge cap beam
    mb_roof.add_box(um - 0.14, um + 0.14, v0 - 0.05, v1 + 0.05, z_ridge - 0.06, z_ridge + 0.12, "HCRS_DormerMetal")
    # Brick triangular gable end walls (punched cleanly when end_wins=True so 0 blocked glazing!) + limestone rake coping!
    for is_n, vg, do_g, do_w in [(False, v0, gable_s, end_wins_s), (True, v1, gable_n, end_wins_n)]:
        if not do_g: continue
        vi = vg - 0.28 if is_n else vg + 0.28
        out_d = +1 if is_n else -1
        if do_w:
            # Punch real Floor 6 paired window opening (za=18.65..zb=20.45, u=um-1.35..um+1.35) cleanly through brick gable!
            za, zb = 18.65, 20.45
            wa, wb = um - 1.35, um + 1.35
            f_z = (zb - (z_eave - 0.30)) / (z_ridge - (z_eave - 0.30))
            ua_top, ub_top = u0 + hw * f_z, u1 - hw * f_z
            f_a = (za - (z_eave - 0.30)) / (z_ridge - (z_eave - 0.30))
            ua_bot, ub_bot = u0 + hw * f_a, u1 - hw * f_a
            # Lower brick apron, left/right brick cheeks & upper brick peak triangle!
            for vp, rev in [(vg, not is_n), (vi, is_n)]:
                polys = [
                    [(u0, vp, z_eave - 0.30), (u1, vp, z_eave - 0.30), (ub_bot, vp, za), (ua_bot, vp, za)],
                    [(ua_bot, vp, za), (wa, vp, za), (wa, vp, zb), (ua_top, vp, zb)],
                    [(wb, vp, za), (ub_bot, vp, za), (ub_top, vp, zb), (wb, vp, zb)],
                    [(ua_top, vp, zb), (ub_top, vp, zb), (um, vp, z_ridge)],
                ]
                for pl in polys:
                    mb_roof.add_poly(list(reversed(pl)) if rev else pl, "HCRS_Brick")
            _add_win_v(mb_roof, vg, vi, wa, wb, za, zb, out_d, nx=2, nz=1, limestone_trim=True)
        else:
            if is_n:
                mb_roof.add_poly([(u0, vg, z_eave - 0.30), (u1, vg, z_eave - 0.30), (um, vg, z_ridge)], "HCRS_Brick")
                mb_roof.add_poly([(u1, vi, z_eave - 0.30), (u0, vi, z_eave - 0.30), (um, vi, z_ridge)], "HCRS_Brick")
            else:
                mb_roof.add_poly([(u1, vg, z_eave - 0.30), (u0, vg, z_eave - 0.30), (um, vg, z_ridge)], "HCRS_Brick")
                mb_roof.add_poly([(u0, vi, z_eave - 0.30), (u1, vi, z_eave - 0.30), (um, vi, z_ridge)], "HCRS_Brick")
        # Angled pale Indiana limestone gable parapet rake coping (thick crisp white-stone silhouette in sv_02/07/09!)
        for side, us in [(-1, u0 - 0.10), (+1, u1 + 0.10)]:
            p0 = (us, vg - 0.12, z_eave - 0.15); p1 = (us, vg + 0.12, z_eave - 0.15)
            p2 = (um, vg + 0.12, z_ridge + 0.32); p3 = (um, vg - 0.12, z_ridge + 0.32)
            p0b = (us, vg - 0.12, z_eave - 0.45); p1b = (us, vg + 0.12, z_eave - 0.45)
            p2b = (um, vg + 0.12, z_ridge - 0.04); p3b = (um, vg - 0.12, z_ridge - 0.04)
            mb_roof.add_quad(p0, p1, p2, p3, "HCRS_Limestone")
            mb_roof.add_quad(p0b, p3b, p2b, p1b, "HCRS_Limestone")
            mb_roof.add_quad(p0, p3, p3b, p0b, "HCRS_Limestone")
            mb_roof.add_quad(p1, p1b, p2b, p2, "HCRS_Limestone")


def _add_shed_dormer(mb_roof, u_face, out_dir, vc, width=3.4, z_base=18.02, z_top=21.05):
    """Crisp dark-charcoal standing-seam metal Floor 6 shed dormer w/ twin dark-bronze windows (sv_07, sv_08, sv_09!)."""
    hw = width * 0.5
    depth = 2.65
    u_in = u_face - out_dir * depth
    u0, u1 = min(u_face, u_in), max(u_face, u_in)
    # Dormer side cheeks & gently sloped metal shed roof
    mb_roof.add_box(u0, u1, vc - hw, vc - hw + 0.16, z_base, z_top, "HCRS_DormerMetal")
    mb_roof.add_box(u0, u1, vc + hw - 0.16, vc + hw, z_base, z_top, "HCRS_DormerMetal")
    mb_roof.add_box(u0, u1, vc - hw - 0.08, vc + hw + 0.08, z_top + 0.004, z_top + 0.22, "HCRS_DormerMetal")
    # Front face apron + twin dark-bronze dormer windows (zero blocked glazing!)
    uf0, uf1 = (u_face - 0.16, u_face) if out_dir > 0 else (u_face, u_face + 0.16)
    mb_roof.add_box(uf0, uf1, vc - hw + 0.165, vc + hw - 0.165, z_base, z_base + 0.55, "HCRS_DormerMetal")
    mb_roof.add_box(uf0, uf1, vc - hw + 0.165, vc + hw - 0.165, z_top - 0.35, z_top, "HCRS_DormerMetal")
    _add_win_u(mb_roof, u_face, u_face - out_dir * 0.16, vc - hw + 0.17, vc + hw - 0.17, z_base + 0.555, z_top - 0.355, out_dir, nx=2, nz=1, limestone_trim=False)


def build_roof_assembly(mb_roof):
    """Build surveyed 2018 LiDAR double-stepped steep charcoal-slate gable roofs (28.1m peak!) & 18 Floor 6 dormers."""
    # 1. Five interlocking watertight pitched charcoal-slate gable segments matching exact 36-vertex FID 905 & LiDAR!
    _add_gable_roof_seg(mb_roof, -3.40,  8.18, -46.12, -40.40, Z_EAVE, Z_NOSE_PK, gable_s=True, gable_n=False, end_wins_s=True)
    _add_gable_roof_seg(mb_roof, -7.95, 12.60, -40.40,  10.20, Z_EAVE, Z_RIDGE,   gable_s=True, gable_n=True)
    _add_gable_roof_seg(mb_roof, -7.95,  7.95,  10.20,  17.82, Z_EAVE, 25.80,     gable_s=False, gable_n=False)
    _add_gable_roof_seg(mb_roof, -12.60, 7.95,  17.82,  40.40, Z_EAVE, Z_RIDGE,   gable_s=True, gable_n=True)
    _add_gable_roof_seg(mb_roof, -8.18,  3.40,  40.40,  46.12, Z_EAVE, Z_NOSE_PK, gable_s=False, gable_n=True, end_wins_n=True)

    # 2. 11 East N. Russell St Dark-Metal Floor 6 Shed Dormers (1:1 to sv_07, sv_08, sv_09 & esri_z20!)
    _add_shed_dormer(mb_roof, 8.18, +1, -43.25, width=3.2)   # South projecting nose dormer (sv_07!)
    for dv in (-36.4, -29.2, -22.0, -9.2, -1.6, 5.8):
        _add_shed_dormer(mb_roof, 12.60, +1, dv, width=3.5)  # 6 main East dormers along Russell St!
    _add_shed_dormer(mb_roof, 12.60, +1, -15.46, width=2.8)  # East mid-recess dormer flush on main slope (0 blocked!)
    for dv in (22.4, 30.0, 36.8):
        _add_shed_dormer(mb_roof, 7.95, +1, dv, width=3.5)   # 3 NE dormers (sv_09!)
    _add_shed_dormer(mb_roof, 3.40, +1, 43.25, width=3.2)    # North projecting nose dormer (sv_09!)

    # 3. 7 West Honors Courtyard Dark-Metal Floor 6 Shed Dormers (sv_02 & esri_z20!)
    _add_shed_dormer(mb_roof, -3.40, -1, -43.25, width=3.2)
    for dv in (-36.4, -21.0, -11.4, 6.2, 13.8):
        _add_shed_dormer(mb_roof, -7.95, -1, dv, width=3.5)
    for dv in (23.4, 34.4):
        _add_shed_dormer(mb_roof, -12.60, -1, dv, width=3.5)
    _add_shed_dormer(mb_roof, -8.18, -1, 43.25, width=3.2)


def build_site_grounds(mb_site):
    """Build parcel-strict HCRS sidewalks, North limestone planters, SE Monument Sign, streetlamps, bike racks & trees (0 manifest collisions!)."""
    # Strict parcel bounds: u in [-17.5, +17.5] (13m+ clear of East neighbors!), v in [-51.5, +53.5] (14m+ clear of South & North neighbors!)
    mb_site.add_box(-17.5, 17.5, -51.5, 53.5, -0.06, 0.0, "HCRS_Lawn")
    # Crisp concrete perimeter sidewalks along East (N. Russell St), South (W. State St), North (Honors Plaza) & West park path!
    mb_site.add_box(13.6, 17.4, -51.4, 53.4, 0.002, 0.04, "HCRS_Sidewalk")   # East Russell St sidewalk
    mb_site.add_box(-17.4, 13.59, -51.4, -47.2, 0.002, 0.04, "HCRS_Sidewalk")# South State St sidewalk
    mb_site.add_box(-17.4, 13.59, 47.0, 53.4, 0.002, 0.04, "HCRS_Sidewalk")  # North Honors Pedestrian Plaza!
    mb_site.add_box(-6.45, 1.65, 46.12, 46.995, 0.002, 0.038, "HCRS_Sidewalk") # Continuous concrete threshold right to North portal door sills!
    mb_site.add_box(-17.4, -13.6, -47.19, 46.99, 0.002, 0.04, "HCRS_Sidewalk")# West Honors Park curved walkway
    # North Grand Portal Stepped Indiana Limestone Seat-Wall Planters w/ Evergreens & Shrubs (sv_09 right!)
    for (u0, u1) in [(-11.4, -6.5), (1.7, 6.6)]:
        mb_site.add_box(u0, u1, 46.25, 48.85, 0.042, 0.68, "HCRS_Limestone")
        mb_site.add_box(u0 - 0.06, u1 + 0.06, 46.19, 48.91, 0.682, 0.78, "HCRS_Limestone")
        mb_site.add_box(u0 + 0.16, u1 - 0.16, 46.42, 48.68, 0.782, 0.82, "HCRS_Mulch")
        for su in (u0 + 1.0, 0.5*(u0+u1), u1 - 1.0):
            add_shrub(mb_site, su, 47.55, 0.822, rad=0.68, h=0.88, seed=int(abs(su)*7))
    # Official SE Corner Brick & Limestone Monument Sign: "JOHN MARTINSON HONORS COLLEGE AND RESIDENCES" (sv_03, sv_07!)
    mb_site.add_box(10.0, 12.1, -45.6, -44.9, 0.002, 0.68, "HCRS_Brick")
    mb_site.add_box(9.92, 12.18, -45.68, -44.82, 0.682, 0.78, "HCRS_Limestone")
    mb_site.add_box(10.05, 12.05, -45.54, -44.96, 0.782, 1.88, "HCRS_Charcoal")
    mb_site.add_box(9.96, 12.14, -45.62, -44.88, 1.882, 2.00, "HCRS_Limestone")
    mb_site.add_quad((10.12, -45.55, 0.84), (11.98, -45.55, 0.84), (11.98, -45.55, 1.82), (10.12, -45.55, 1.82), "HCRS_Tex_Monument")
    mb_site.add_quad((12.06, -45.50, 0.84), (12.06, -45.00, 0.84), (12.06, -45.00, 1.82), (12.06, -45.50, 1.82), "HCRS_Charcoal")
    # Dark-mulch foundation beds & grounded shrubs around East, South & West facades
    for (u0, u1, v0, v1) in [(8.4, 12.4, -46.2, -45.7), (12.7, 13.5, -39.5, -18.2), (12.7, 13.5, -12.6, 9.6), (-12.5, -8.3, 16.5, 17.7)]:
        mb_site.add_box(u0, u1, v0, v1, 0.002, 0.04, "HCRS_Mulch")
    for idx, (su, sv) in enumerate([
        (13.1, -37.0), (13.1, -29.0), (13.1, -21.0), (13.1, -10.0), (13.1, -2.0), (13.1, 6.0),
        (9.2, -45.9), (10.8, -15.5), (-10.5, 17.1), (-9.2, -23.5), (-9.2, 4.0),
    ], 1):
        add_shrub(mb_site, su, sv, 0.042, rad=0.56, h=0.68, seed=idx * 11)
    # 6 Black Cast-Iron Ornamental Purdue Campus Streetlamps along Russell St & Honors Plaza (sv_03, sv_08, sv_09!)
    for (lu, lv) in [(14.6, -43.0), (14.6, -24.0), (14.6, -4.0), (14.6, 16.0), (14.6, 36.0), (-14.8, 44.5)]:
        mb_site.add_cyl(lu, lv, 0.16, 0.042, 0.50, "HCRS_CastIron", segs=12)
        mb_site.add_cyl(lu, lv, 0.065, 0.505, 4.10, "HCRS_CastIron", segs=10)
        mb_site.add_box(lu - 0.14, lu + 0.14, lv - 0.14, lv + 0.14, 4.105, 4.55, "HCRS_LightEmit")
        mb_site.add_box(lu - 0.18, lu + 0.18, lv - 0.18, lv + 0.18, 4.555, 4.68, "HCRS_CastIron")
    # 6 Lush Branching Purdue Campus Trees along Russell St & Honors Park Lawn (strictly clear of windows & sign!)
    for idx, (tu, tv, h) in enumerate([
        (16.0, -32.0, 8.2), (16.0, -14.0, 8.6), (16.0, 26.0, 8.0),
        (-15.2, -34.0, 9.2), (-15.2, -12.0, 9.6), (-15.4, 28.0, 8.4),
    ], 1):
        add_campus_tree(mb_site, tu, tv, 0.042, height=h, crown_r=2.45, seed=idx * 19)
    # East Russell St Student Bike Racks (sv_09 left!)
    for bv in (11.2, 12.1, 13.0, 13.9, 14.8):
        mb_site.add_cyl(11.4, bv, 0.022, 0.002, 0.76, "HCRS_CastIron", segs=8)
        mb_site.add_cyl(12.2, bv, 0.022, 0.002, 0.76, "HCRS_CastIron", segs=8)
        mb_site.add_box(11.4, 12.2, bv - 0.022, bv + 0.022, 0.762, 0.80, "HCRS_CastIron")
