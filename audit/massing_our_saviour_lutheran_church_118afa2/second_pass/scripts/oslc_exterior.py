"""Ground-truth 1:1 Mid-Century Modern Exterior Shell, Concave-Sweeping Catenary Roofs, Triangular Stained-Glass Cross & Parcel-Safe Site for Our Saviour Lutheran Church (Rank 100)."""
import math
from oslc_core import (
    Z_FLR, Z_EAVE_SANC, Z_RIDGE_SANC, Z_PEAK_SOUTH, Z_PEAK_NORTH,
    Z_EAVE_WEST, Z_RIDGE_WEST, Z_EAVE_NART, Z_PEAK_NART,
    sanc_roof_z, sanc_roof_u_at_z, add_campus_tree, add_shrub,
)

TW = 0.34  # Exterior buff-brick wall thickness

# Exact diagonal SW Narthex coordinate basis matching OSM V1(-16.75,-0.45) -> V2(-20.80,-3.64) -> V3(-15.52,-10.32) -> V4(-12.07,-7.60)
N_OX, N_OY = -18.16, -6.98   # Center of SW front face V2..V3!
N_ANG = math.atan2(-10.32 - (-3.64), -15.52 - (-20.80))  # Along V2 -> V3 (front face +x direction)
NC, NS = math.cos(N_ANG), math.sin(N_ANG)
# Front face length |V3-V2| = 8.51m (x in [-4.25, +4.25]); depth back into West wing y in [0.0, +5.60] (+y points NE inward!)
def nart_pt(lx, ly, z):
    # +x = along V2->V3 (SE), +y = inward NE (perpendicular to V2->V3, rotated +90 deg CCW from +x!)
    return (N_OX + lx * NC - ly * NS, N_OY + lx * NS + ly * NC, z)


def _add_win_u(mb, u_out, u_in, va, vb, za, zb, out_dir, nx=1, nz=2, frosted=False, wrap_in=True):
    """Punched dark-bronze window on u-facing wall w/ deep inward-wrapped trim (0 brick slivers indoors!)."""
    f = 0.055
    u_in_f = (u_in - 0.095) if (wrap_in and out_dir > 0) else ((u_in + 0.095) if (wrap_in and out_dir < 0) else u_in)
    u0, u1 = min(u_out, u_in_f), max(u_out, u_in_f)
    uc = 0.5 * (u_out + u_in)
    mb.add_box(u0, u1, va + 0.002, va + f, za, zb, "OSLC_DarkBronze")
    mb.add_box(u0, u1, vb - f, vb - 0.002, za, zb, "OSLC_DarkBronze")
    mb.add_box(u0, u1, va + f + 0.002, vb - f - 0.002, za, za + f, "OSLC_DarkBronze")
    mb.add_box(u0, u1, va + f + 0.002, vb - f - 0.002, zb - f, zb, "OSLC_DarkBronze")
    iw, ih = (vb - va - 2*f) / nx, (zb - za - 2*f) / nz
    for i in range(1, nx):
        vm = va + f + i * iw
        mb.add_box(uc - 0.032, uc - 0.004, vm - 0.016, vm + 0.016, za + f + 0.004, zb - f - 0.004, "OSLC_DarkBronze")
    for j in range(1, nz):
        zm = za + f + j * ih
        mb.add_box(uc + 0.004, uc + 0.032, va + f + 0.004, vb - f - 0.004, zm - 0.014, zm + 0.014, "OSLC_DarkBronze")
    ug = uc + (0.05 if out_dir > 0 else -0.05)
    gmat = "OSLC_FrostedGlass" if frosted else "OSLC_Glass"
    for i in range(nx):
        for j in range(nz):
            g0, g1 = va + f + i*iw + 0.02, va + f + (i+1)*iw - 0.02
            h0, h1 = za + f + j*ih + 0.02, za + f + (j+1)*ih - 0.02
            if g1 <= g0 + 0.02 or h1 <= h0 + 0.02: continue
            if out_dir > 0:
                mb.add_quad((ug, g0, h0), (ug, g1, h0), (ug, g1, h1), (ug, g0, h1), gmat)
            else:
                mb.add_quad((ug, g1, h0), (ug, g0, h0), (ug, g0, h1), (ug, g1, h1), gmat)


def _add_win_v(mb, v_out, v_in, ua, ub, za, zb, out_dir, nx=1, nz=2, frosted=False, wrap_in=True):
    f = 0.055
    v_in_f = (v_in - 0.095) if (wrap_in and out_dir > 0) else ((v_in + 0.095) if (wrap_in and out_dir < 0) else v_in)
    v0, v1 = min(v_out, v_in_f), max(v_out, v_in_f)
    vc = 0.5 * (v_out + v_in)
    mb.add_box(ua + 0.002, ua + f, v0, v1, za, zb, "OSLC_DarkBronze")
    mb.add_box(ub - f, ub - 0.002, v0, v1, za, zb, "OSLC_DarkBronze")
    mb.add_box(ua + f + 0.002, ub - f - 0.002, v0, v1, za, za + f, "OSLC_DarkBronze")
    mb.add_box(ua + f + 0.002, ub - f - 0.002, v0, v1, zb - f, zb, "OSLC_DarkBronze")
    iw, ih = (ub - ua - 2*f) / nx, (zb - za - 2*f) / nz
    for i in range(1, nx):
        um = ua + f + i * iw
        mb.add_box(um - 0.016, um + 0.016, vc - 0.032, vc - 0.004, za + f + 0.004, zb - f - 0.004, "OSLC_DarkBronze")
    for j in range(1, nz):
        zm = za + f + j * ih
        mb.add_box(ua + f + 0.004, ub - f - 0.004, vc + 0.004, vc + 0.032, zm - 0.014, zm + 0.014, "OSLC_DarkBronze")
    vg = vc + (0.05 if out_dir > 0 else -0.05)
    gmat = "OSLC_FrostedGlass" if frosted else "OSLC_Glass"
    for i in range(nx):
        for j in range(nz):
            g0, g1 = ua + f + i*iw + 0.02, ua + f + (i+1)*iw - 0.02
            h0, h1 = za + f + j*ih + 0.02, za + f + (j+1)*ih - 0.02
            if g1 <= g0 + 0.02 or h1 <= h0 + 0.02: continue
            if out_dir < 0:
                mb.add_quad((g0, vg, h0), (g1, vg, h0), (g1, vg, h1), (g0, vg, h1), gmat)
            else:
                mb.add_quad((g1, vg, h0), (g0, vg, h0), (g0, vg, h1), (g1, vg, h1), gmat)


def _punched_u(mb, u_out, u_in, va, vb, z0, z1, wins, mat, out_dir, spandrel_mat=None):
    u0, u1 = min(u_out, u_in), max(u_out, u_in)
    cur = va
    for (wa, wb, za, zb, nx, nz, fr) in sorted(wins, key=lambda w: w[0]):
        if wa > cur + 0.01: mb.add_box(u0, u1, cur, wa, z0, z1, mat)
        if za > z0 + 0.01:
            if spandrel_mat:
                # Iconic OSLC East wall: brick base below + recessed dusty teal vertical board-and-batten panel beneath window (sv_04!)
                mb.add_box(u0, u1, wa, wb, z0, z0 + 0.42, mat)
                mb.add_box(u0, u1 - 0.04 if out_dir > 0 else u1, wa, wb, z0 + 0.425, za - 0.004, spandrel_mat)
            else:
                mb.add_box(u0, u1, wa, wb, z0, za, mat)
        if z1 > zb + 0.01: mb.add_box(u0, u1, wa, wb, zb, z1, mat)
        _add_win_u(mb, u_out, u_in, wa, wb, za, zb, out_dir, nx=nx, nz=nz, frosted=fr)
        cur = wb
    if vb > cur + 0.01: mb.add_box(u0, u1, cur, vb, z0, z1, mat)


def _punched_v(mb, v_out, v_in, ua, ub, z0, z1, wins, mat, out_dir):
    v0, v1 = min(v_out, v_in), max(v_out, v_in)
    cur = ua
    for (wa, wb, za, zb, nx, nz, fr) in sorted(wins, key=lambda w: w[0]):
        if wa > cur + 0.01: mb.add_box(cur, wa, v0, v1, z0, z1, mat)
        if za > z0 + 0.01: mb.add_box(wa, wb, v0, v1, z0, za, mat)
        if z1 > zb + 0.01: mb.add_box(wa, wb, v0, v1, zb, z1, mat)
        _add_win_v(mb, v_out, v_in, wa, wb, za, zb, out_dir, nx=nx, nz=nz, frosted=fr)
        cur = wb
    if ub > cur + 0.01: mb.add_box(cur, ub, v0, v1, z0, z1, mat)


def build_exterior_shell(mb):
    """Build 1:1 9-vertex OSLC buff-brick lower walls, East 4-bay teal-spandrel flank, South ceremonial door & stained glass, West teal wing & SW diagonal Narthex!"""
    # =========================================================================
    # 1. EAST SANCTUARY LOWER BUFF-BRICK WALLS (u in [-6.18, +6.18], v in [-14.50, +14.46])
    # =========================================================================
    # South Fowler Ave. Buff-Brick Parapet Wall (v = -14.50..-14.16, z = 0..4.78m, oslc_photo_2020_0405_110e3.png!)
    mb.add_box(-6.18, -1.26, -14.50, -14.16, 0.0, 4.78, "OSLC_BuffBrick")
    mb.add_box( 1.26,  6.18, -14.50, -14.16, 0.0, 4.78, "OSLC_BuffBrick")
    mb.add_box(-1.255, 1.255, -14.50, -14.16, 3.16, 4.78, "OSLC_BuffBrick")
    # Recessed Teal Vertical-Plank Ceremonial Sanctuary Doors w/ proud dark-bronze lintel & sill (oslc_photo_2020_0405_110e3.png!)
    mb.add_box(-1.25, 1.25, -14.34, -14.16, 0.08, 3.15, "OSLC_TealSiding")
    mb.add_box(-1.32, 1.32, -14.56, -14.505, 3.14, 3.26, "OSLC_DarkBronze") # Proud segmental lintel cap (0 SAT!)
    mb.add_box(-1.26, 1.26, -14.52, -14.345, 0.0, 0.08, "OSLC_Limestone")   # Limestone door sill
    mb.add_box(-0.02, 0.02, -14.36, -14.342, 0.10, 3.12, "OSLC_DarkBronze") # Double-door meeting stile
    # Brushed-bronze "OUR SAVIOUR LUTHERAN" facade wall sign on right South buff-brick wall!
    mb.add_quad((2.30, -14.51, 2.55), (5.55, -14.51, 2.55), (5.55, -14.51, 3.05), (2.30, -14.51, 3.05), "OSLC_Tex_WallSign")
    # SE Buff-Brick Corner Vestibule Block (sv_03 & sv_04 left: clean masonry projection right under SE eave!)
    mb.add_box(5.84, 6.18, -14.155, -10.60, 0.0, 4.78, "OSLC_BuffBrick")
    mb.add_box(4.80, 5.835, -10.94, -10.60, 0.0, 4.78, "OSLC_BuffBrick")
    mb.add_box(4.80, 6.18, -14.50, -10.60, 4.782, 4.92, "OSLC_Limestone")   # Crisp limestone coping cap!
    # East Salisbury St. Sanctuary Flank (u = +6.18, v = -10.595..+14.46) — 4 iconic narrow vertical windows over teal board-and-batten spandrels (sv_04!)
    east_wins = [(-7.4, -6.2, 1.72, 3.92, 1, 2, False), (-2.0, -0.8, 1.72, 3.92, 1, 2, False),
                 ( 3.4,  4.6, 1.72, 3.92, 1, 2, False), ( 8.8, 10.0, 1.72, 3.92, 1, 2, False)]
    _punched_u(mb, 6.18, 5.84, -10.595, 14.46, 0.0, Z_EAVE_SANC, east_wins, "OSLC_BuffBrick", +1, spandrel_mat="OSLC_TealSiding")
    # North Sanctuary Rear Wall (v = +14.46, u = -6.18..+5.835) + Tall Exterior Buff-Brick Chimney Stack (sv_05!)
    mb.add_box(-6.18, 5.835, 14.12, 14.46, 0.0, Z_EAVE_SANC, "OSLC_BuffBrick")
    mb.add_box(-6.60, -5.20, 14.465, 15.35, 0.0, 14.90, "OSLC_BuffBrick")   # Tall NW sanctuary chimney stack (sv_05!)
    mb.add_box(-6.68, -5.12, 14.465, 15.43, 14.905, 15.14, "OSLC_Limestone")# Chimney limestone cap!
    # West Sanctuary Lower South Wall (V5 -> V6: u = -6.18..-5.84, v = -14.155..-7.60, facing SW courtyard!)
    mb.add_box(-6.18, -5.84, -14.155, -7.60, 0.0, 4.78, "OSLC_BuffBrick")
    mb.add_box(-6.22, -5.82, -14.50, -7.60, 4.782, 4.92, "OSLC_Limestone")

    # =========================================================================
    # 2. ICONIC SOUTH TRIANGULAR STAINED-GLASS CROSS WINDOW & NORTH CONCAVE TEAL GABLE!
    # =========================================================================
    # South Stained-Glass Cross Gable (v = -14.22, glowing multi-panel stained glass mapped cleanly into concave arch!)
    n_seg = 12
    hw_g = 4.55
    z_base_g = 4.78
    z_top_g = 17.55
    for i in range(n_seg):
        t0, t1 = i / n_seg, (i + 1) / n_seg
        # Sample concave curve symmetrically from left (-hw_g) to right (+hw_g)
        u_l0, u_l1 = -hw_g * (1.0 - t0), -hw_g * (1.0 - t1)
        z0 = sanc_roof_z(abs(u_l0), half_w=6.35, z_eave=Z_EAVE_SANC, z_ridge=z_top_g, power=2.20)
        z1 = sanc_roof_z(abs(u_l1), half_w=6.35, z_eave=Z_EAVE_SANC, z_ridge=z_top_g, power=2.20)
        if z0 < z_base_g: z0 = z_base_g
        if z1 < z_base_g: z1 = z_base_g
        # Map (u, z) -> texture UV (0..1, 0..1) so the central cross aligns dead-center!
        def guv(u, z): return (0.5 + u / (2.0 * hw_g), max(0.0, min(1.0, (z - z_base_g) / (z_top_g - z_base_g))))
        # Left half stained glass strip (outer -y & inner +y so it glows BOTH outside AND inside the sanctuary!)
        if z1 > z_base_g + 0.02:
            mb._add_face([(u_l0, -14.22, z_base_g), (u_l1, -14.22, z_base_g), (u_l1, -14.22, z1), (u_l0, -14.22, z0)],
                         "OSLC_StainedGlass", uvs=[guv(u_l0, z_base_g), guv(u_l1, z_base_g), guv(u_l1, z1), guv(u_l0, z0)])
            mb._add_face([(u_l1, -14.18, z_base_g), (u_l0, -14.18, z_base_g), (u_l0, -14.18, z0), (u_l1, -14.18, z1)],
                         "OSLC_StainedGlass", uvs=[guv(u_l1, z_base_g), guv(u_l0, z_base_g), guv(u_l0, z0), guv(u_l1, z1)])
        # Right half stained glass strip
        u_r0, u_r1 = hw_g * (1.0 - t1), hw_g * (1.0 - t0)
        zr0, zr1 = z1, z0
        if zr0 > z_base_g + 0.02:
            mb._add_face([(u_r0, -14.22, z_base_g), (u_r1, -14.22, z_base_g), (u_r1, -14.22, zr1), (u_r0, -14.22, zr0)],
                         "OSLC_StainedGlass", uvs=[guv(u_r0, z_base_g), guv(u_r1, z_base_g), guv(u_r1, zr1), guv(u_r0, zr0)])
            mb._add_face([(u_r1, -14.18, z_base_g), (u_r0, -14.18, z_base_g), (u_r0, -14.18, zr0), (u_r1, -14.18, zr1)],
                         "OSLC_StainedGlass", uvs=[guv(u_r1, z_base_g), guv(u_r0, z_base_g), guv(u_r0, zr0), guv(u_r1, zr1)])
    # Crisp white sill bar beneath the South triangular stained-glass gable (100% inside curved eave fascia, 0 corner needles!)
    mb.add_box(-4.55, 4.55, -14.32, -14.14, 4.785, 4.88, "OSLC_WhiteTrim")

    # North Rear Concave Teal Board-and-Batten Gable Wall (v = +14.14..+14.44, z = 4.25..18.40m, sv_05 1:1!)
    for i in range(n_seg):
        t0, t1 = i / n_seg, (i + 1) / n_seg
        u0, u1 = -6.18 + 12.36 * t0, -6.18 + 12.36 * t1
        z0 = sanc_roof_z(abs(u0), half_w=6.35, z_eave=Z_EAVE_SANC, z_ridge=Z_PEAK_NORTH - 0.12, power=2.25)
        z1 = sanc_roof_z(abs(u1), half_w=6.35, z_eave=Z_EAVE_SANC, z_ridge=Z_PEAK_NORTH - 0.12, power=2.25)
        mb.add_quad((u1, 14.44, Z_EAVE_SANC), (u0, 14.44, Z_EAVE_SANC), (u0, 14.44, z0), (u1, 14.44, z1), "OSLC_TealSiding", uv_scale=0.35)
        mb.add_quad((u0, 14.14, Z_EAVE_SANC), (u1, 14.14, Z_EAVE_SANC), (u1, 14.14, z1), (u0, 14.14, z0), "OSLC_OakWood", uv_scale=0.35)

    # =========================================================================
    # 3. WEST TRANSVERSE FELLOWSHIP & OFFICE WING (u in [-16.75, -6.18], v in [-0.45, +14.46], 14.25m Teal Gable!)
    # =========================================================================
    # West Buff-Brick Ground Wall (u = -16.75, v = -0.45..+14.46) w/ Fellowship & Pastor's Study windows (sv_06!)
    w_wins = [(1.8, 3.6, 1.05, 2.85, 2, 2, False), (5.6, 7.4, 1.05, 2.85, 2, 2, False), (10.8, 12.6, 1.05, 2.85, 2, 2, False)]
    _punched_u(mb, -16.75, -16.41, -0.45, 14.46, 0.0, Z_EAVE_WEST, w_wins, "OSLC_BuffBrick", -1)
    # North Buff-Brick Wall (v = +14.46, u = -16.405..-6.185) w/ Pastor's Study & Frosted ADA Restroom windows (clear of NE ADA stall!)
    n_wins = [(-14.6, -12.8, 1.05, 2.85, 2, 2, False), (-10.10, -8.90, 1.45, 2.85, 1, 2, True)]
    _punched_v(mb, 14.46, 14.12, -16.405, -6.185, 0.0, Z_EAVE_WEST, n_wins, "OSLC_BuffBrick", +1)
    # West Iconic Steep Teal Board-and-Batten Gable Triangle w/ REAL PUNCHED 2F Windows (u = -16.75, 0 blocked glass!, sv_06!)
    v_mid_w = 7.00
    # Lower horizontal teal band (5.45..6.20), punched window band (6.20..7.35), and upper teal triangle (7.35..14.25)!
    def _w_edge(z):
        t = (z - Z_EAVE_WEST) / (Z_RIDGE_WEST - Z_EAVE_WEST)
        return -0.45 + (v_mid_w - (-0.45)) * t, 14.46 - (14.46 - v_mid_w) * t
    va1, vb1 = _w_edge(6.20)
    va2, vb2 = _w_edge(7.35)
    mb.add_quad((-16.75, 14.46, Z_EAVE_WEST), (-16.75, -0.45, Z_EAVE_WEST), (-16.75, va1, 6.20), (-16.75, vb1, 6.20), "OSLC_TealSiding", uv_scale=0.35)
    # 3 solid piers around the 2 punched square windows (4.8..5.7 & 8.2..9.1, z=6.20..7.35)
    mb.add_quad((-16.75, 4.80, 6.20), (-16.75, va1, 6.20), (-16.75, va2, 7.35), (-16.75, 4.80, 7.35), "OSLC_TealSiding", uv_scale=0.35)
    mb.add_quad((-16.75, 8.20, 6.20), (-16.75, 5.70, 6.20), (-16.75, 5.70, 7.35), (-16.75, 8.20, 7.35), "OSLC_TealSiding", uv_scale=0.35)
    mb.add_quad((-16.75, vb1, 6.20), (-16.75, 9.10, 6.20), (-16.75, 9.10, 7.35), (-16.75, vb2, 7.35), "OSLC_TealSiding", uv_scale=0.35)
    mb.add_tri((-16.75, vb2, 7.35), (-16.75, va2, 7.35), (-16.75, v_mid_w, Z_RIDGE_WEST), "OSLC_TealSiding", uv_scale=0.35)
    # 2 Crisp Punched Second-Floor Square Windows w/ White Trim & Clear Glass (0 opaque wall behind glass!) + Attic Louvre Vent
    for (wa, wb) in [(4.80, 5.70), (8.20, 9.10)]:
        _add_win_u(mb, -16.75, -16.55, wa, wb, 6.20, 7.35, -1, nx=1, nz=2, wrap_in=False)
        mb.add_box(-16.81, -16.755, wa - 0.06, wb + 0.06, 7.352, 7.43, "OSLC_WhiteTrim")
        mb.add_box(-16.81, -16.755, wa - 0.06, wb + 0.06, 6.12, 6.198, "OSLC_WhiteTrim")
    mb.add_box(-16.81, -16.755, v_mid_w - 0.25, v_mid_w + 0.25, 12.20, 12.90, "OSLC_DarkBronze")  # Attic louvre vent!

    # =========================================================================
    # 4. SHELTERED MAIN GLASS ENTRY VESTIBULE (V4..V5: u = -12.07..-6.18, v = -7.60, sv_01!)
    # =========================================================================
    # South Vestibule Wall (v = -7.60..-7.26, u = -12.07..-6.185) w/ Double Glass Entry Doors + Welcome Transom & Side Window!
    mb.add_box(-12.07, -11.45, -7.60, -7.26, 0.0, 3.65, "OSLC_BuffBrick")
    mb.add_box(-8.85, -6.185, -7.60, -7.26, 0.0, 2.20, "OSLC_BuffBrick")
    mb.add_box(-8.85, -8.35, -7.60, -7.26, 2.205, 3.65, "OSLC_BuffBrick")
    mb.add_box(-7.05, -6.185, -7.60, -7.26, 2.205, 3.65, "OSLC_BuffBrick")
    mb.add_box(-8.35, -7.05, -7.60, -7.26, 3.25, 3.65, "OSLC_BuffBrick")
    _add_win_v(mb, -7.60, -7.26, -8.35, -7.05, 2.205, 3.25, -1, nx=2, nz=1)  # Small vestibule clerestory window (sv_01!)
    mb.add_box(-11.45, -8.85, -7.60, -7.26, 3.05, 3.65, "OSLC_BuffBrick")
    # Dark-Bronze Double Glass Entry Doors cleanly resting above Z_FLR=0.14m terrazzo slab (0 SAT!)
    mb.add_box(-11.45, -8.85, -7.60, -7.26, 0.0, 0.14, "OSLC_Limestone")
    _add_win_v(mb, -7.60, -7.26, -11.45, -8.85, 0.145, 3.05, -1, nx=2, nz=2)
    mb.add_box(-10.22, -10.18, -7.66, -7.22, 0.92, 1.24, "OSLC_Chrome")  # Vertical door pulls
    mb.add_box(-10.12, -10.08, -7.66, -7.22, 0.92, 1.24, "OSLC_Chrome")

    # =========================================================================
    # 5. SW DIAGONAL SWEPT-GABLE NARTHEX WING (V1..V2..V3..V4, 4-Bay Banner Storefront Window, sv_02 & sv_06!)
    # =========================================================================
    # SW Diagonal Front Wall (lx in [-4.25, +4.25], ly in [0.0, 0.34], z = 0..3.65m) punched w/ 4-Bay Dark-Bronze Storefront Window!
    mb.add_rbox(nart_pt, -4.25, -1.75, 0.0, 0.34, 0.0, Z_EAVE_NART, "OSLC_BuffBrick")
    mb.add_rbox(nart_pt,  1.75,  4.25, 0.0, 0.34, 0.0, Z_EAVE_NART, "OSLC_BuffBrick")
    mb.add_rbox(nart_pt, -1.75,  1.75, 0.0, 0.34, 0.0, 0.20, "OSLC_BuffBrick")
    mb.add_rbox(nart_pt, -1.75,  1.75, 0.0, 0.34, 3.22, Z_EAVE_NART, "OSLC_BuffBrick")
    # 4-Bay Dark-Bronze Window Frame + Single-Sheet Glass (lx = -1.75..+1.75, z = 0.20..3.22m!)
    mb.add_rbox(nart_pt, -1.745, -1.68, 0.0, 0.40, 0.205, 3.215, "OSLC_DarkBronze")
    mb.add_rbox(nart_pt,  1.68,  1.745, 0.0, 0.40, 0.205, 3.215, "OSLC_DarkBronze")
    mb.add_rbox(nart_pt, -1.675, 1.675, 0.0, 0.40, 0.205, 0.265, "OSLC_DarkBronze")
    mb.add_rbox(nart_pt, -1.675, 1.675, 0.0, 0.40, 3.155, 3.215, "OSLC_DarkBronze")
    for mx in (-0.84, 0.0, 0.84):
        mb.add_rbox(nart_pt, mx - 0.025, mx + 0.025, 0.12, 0.24, 0.27, 3.15, "OSLC_DarkBronze")
    mb.add_rbox(nart_pt, -1.67, 1.67, 0.15, 0.22, 0.92, 0.96, "OSLC_DarkBronze")  # Lower transom bar (oslc_photo_2020_0920_02.jpg!)
    # Single-sheet glass panes across the 4 storefront bays
    for bi in range(4):
        bx0 = -1.675 + bi * (3.35 / 4.0) + 0.025
        bx1 = -1.675 + (bi + 1) * (3.35 / 4.0) - 0.025
        mb.add_quad(nart_pt(bx0, 0.10, 0.28), nart_pt(bx1, 0.10, 0.28), nart_pt(bx1, 0.10, 3.14), nart_pt(bx0, 0.10, 3.14), "OSLC_Glass")
    # NW & SE Diagonal Narthex Side Walls (V2->V1 and V3->V4!)
    mb.add_rbox(nart_pt, -4.25, -3.91, 0.345, 5.20, 0.0, Z_EAVE_NART, "OSLC_BuffBrick")
    mb.add_rbox(nart_pt,  3.91,  4.25, 0.345, 4.42, 0.0, Z_EAVE_NART, "OSLC_BuffBrick")
    # Iconic SW Concave-Sweeping Dusty Teal Vertical Board-and-Batten Narthex Gable (interior plaster sits cleanly BETWEEN roof top z0 and oak soffit z0-0.20 -> 0 outdoor streak & 0 indoor black slit!)
    for i in range(10):
        t0, t1 = i / 10.0, (i + 1) / 10.0
        x0, x1 = -4.25 + 8.50 * t0, -4.25 + 8.50 * t1
        z0 = sanc_roof_z(abs(x0), half_w=4.65, z_eave=Z_EAVE_NART - 0.22, z_ridge=Z_PEAK_NART, power=2.30)
        z1 = sanc_roof_z(abs(x1), half_w=4.65, z_eave=Z_EAVE_NART - 0.22, z_ridge=Z_PEAK_NART, power=2.30)
        z0e = max(Z_EAVE_NART + 0.02, z0 - 0.06)
        z1e = max(Z_EAVE_NART + 0.02, z1 - 0.06)
        z0i = max(Z_EAVE_NART + 0.02, z0 - 0.14)
        z1i = max(Z_EAVE_NART + 0.02, z1 - 0.14)
        if z0e > Z_EAVE_NART + 0.02 or z1e > Z_EAVE_NART + 0.02:
            mb.add_quad(nart_pt(x0, 0.02, Z_EAVE_NART), nart_pt(x1, 0.02, Z_EAVE_NART), nart_pt(x1, 0.02, z1e), nart_pt(x0, 0.02, z0e), "OSLC_TealSiding", uv_scale=0.35)
        if z0i > Z_EAVE_NART + 0.02 or z1i > Z_EAVE_NART + 0.02:
            mb.add_quad(nart_pt(x1, 0.34, Z_EAVE_NART - 0.06), nart_pt(x0, 0.34, Z_EAVE_NART - 0.06), nart_pt(x0, 0.34, z0i), nart_pt(x1, 0.34, z1i), "OSLC_Plaster", uv_scale=0.35)


def build_roof_assembly(mb_roof):
    """Build surveyed 2018 LiDAR concave-sweeping A-frame Sanctuary roof (19.15m peak + white cross!), 14.25m West gable & 10.20m SW Narthex swept roof!"""
    # =========================================================================
    # 1. EAST SANCTUARY CONCAVE-SWEEPING CHESTNUT-SHINGLE A-FRAME ROOF (v = -15.65..+15.35!)
    # =========================================================================
    # Smoothly sweeps upward at South cantilever (v = -15.65 -> 19.15m!) & North cantilever (v = +15.35 -> 18.48m!)
    v_stations = [
        (-15.65, Z_PEAK_SOUTH, 6.85),  # Dramatic sweeping overhanging South gable peak (oslc_photo_2020_0405_110e3.png!)
        (-14.20, 18.55,        6.65),
        (-11.00, Z_RIDGE_SANC, 6.60),
        (  0.00, Z_RIDGE_SANC, 6.60),
        ( 11.00, Z_RIDGE_SANC, 6.60),
        ( 14.25, 18.38,        6.62),
        ( 15.25, Z_PEAK_NORTH, 6.75),  # Sweeping overhanging North rear gable peak (sv_05!)
    ]
    n_u = 14
    thick = 0.24
    for si in range(len(v_stations) - 1):
        va, za_pk, hwa = v_stations[si]
        vb, zb_pk, hwb = v_stations[si + 1]
        is_cantilever = (si == 0 or si == len(v_stations) - 2)
        under_mat = "OSLC_TealSiding" if is_cantilever else "OSLC_WoodDeck"
        for side in (-1, +1):
            for k in range(n_u):
                t0, t1 = k / n_u, (k + 1) / n_u
                ua0, ua1 = side * hwa * t0, side * hwa * t1
                ub0, ub1 = side * hwb * t0, side * hwb * t1
                za0 = sanc_roof_z(abs(ua0), hwa, Z_EAVE_SANC - 0.30, za_pk, 2.25)
                za1 = sanc_roof_z(abs(ua1), hwa, Z_EAVE_SANC - 0.30, za_pk, 2.25)
                zb0 = sanc_roof_z(abs(ub0), hwb, Z_EAVE_SANC - 0.30, zb_pk, 2.25)
                zb1 = sanc_roof_z(abs(ub1), hwb, Z_EAVE_SANC - 0.30, zb_pk, 2.25)
                # Explicit horizontal shingle UVs (v along ridge -> U, arc along slope -> V) + fixed ub1 on vb vertices!
                uv_s = [(va * 0.36, t1 * 4.8), (vb * 0.36, t1 * 4.8), (vb * 0.36, t0 * 4.8), (va * 0.36, t0 * 4.8)]
                uv_r = [(va * 0.36, t0 * 4.8), (vb * 0.36, t0 * 4.8), (vb * 0.36, t1 * 4.8), (va * 0.36, t1 * 4.8)]
                if side > 0:
                    mb_roof._add_face([(ua1, va, za1), (ub1, vb, zb1), (ub0, vb, zb0), (ua0, va, za0)], "OSLC_ShingleRoof", smooth=True, uvs=uv_s)
                    mb_roof._add_face([(ua0, va, za0-thick), (ub0, vb, zb0-thick), (ub1, vb, zb1-thick), (ua1, va, za1-thick)], under_mat, smooth=True, uvs=uv_r)
                else:
                    mb_roof._add_face([(ua0, va, za0), (ub0, vb, zb0), (ub1, vb, zb1), (ua1, va, za1)], "OSLC_ShingleRoof", smooth=True, uvs=uv_r)
                    mb_roof._add_face([(ua1, va, za1-thick), (ub1, vb, zb1-thick), (ub0, vb, zb0-thick), (ua0, va, za0-thick)], under_mat, smooth=True, uvs=uv_s)
                # Crisp curved dark-bronze rake fascia edge on South (-15.65) and North (+15.25) gable rims!
                if si == 0:
                    mb_roof.add_quad((ua0, va, za0-thick), (ua1, va, za1-thick), (ua1, va, za1), (ua0, va, za0), "OSLC_DarkBronze", uv_scale=0.5)
                if si == len(v_stations) - 2:
                    mb_roof.add_quad((ub1, vb, zb1-thick), (ub0, vb, zb0-thick), (ub0, vb, zb0), (ub1, vb, zb1), "OSLC_DarkBronze", uv_scale=0.5)
    # Ridge cap along Sanctuary peak + Iconic Slender White Rooftop Cross at South Peak (Z = 19.15..21.55m!)
    mb_roof.add_box(-0.14, 0.14, -15.66, 15.26, Z_RIDGE_SANC - 0.08, Z_RIDGE_SANC + 0.12, "OSLC_DarkBronze")
    mb_roof.add_box(-0.045, 0.045, -15.42, -15.33, 19.05, 21.55, "OSLC_WhiteTrim")  # Cross vertical post!
    mb_roof.add_box(-0.56, -0.048, -15.42, -15.33, 20.68, 20.78, "OSLC_WhiteTrim")  # Cross left arm (0 SAT!)
    mb_roof.add_box( 0.048,  0.56, -15.42, -15.33, 20.68, 20.78, "OSLC_WhiteTrim")  # Cross right arm (0 SAT!)

    # =========================================================================
    # 2. WEST TRANSVERSE EDUCATION / FELLOWSHIP GABLE ROOF (CONTOUR-CLIPPED TO SANCTUARY CURVE — 0 INTERIOR INTRUSION!)
    # =========================================================================
    v_m = 7.00
    u_w0 = -17.15
    z_we = Z_EAVE_WEST - 0.15
    n_ws = 12
    for k in range(n_ws):
        t0, t1 = k / n_ws, (k + 1) / n_ws
        z0 = z_we + (Z_RIDGE_WEST - z_we) * t0
        z1 = z_we + (Z_RIDGE_WEST - z_we) * t1
        # Exact Sanctuary outer West surface u_hit(z) — stop 0.02m outside Sanctuary vault so ZERO roof pokes indoors!
        uh0 = -sanc_roof_u_at_z(z0, half_w=6.60, z_eave=Z_EAVE_SANC - 0.30, z_ridge=Z_RIDGE_SANC, power=2.25) - 0.02
        uh1 = -sanc_roof_u_at_z(z1, half_w=6.60, z_eave=Z_EAVE_SANC - 0.30, z_ridge=Z_RIDGE_SANC, power=2.25) - 0.02
        # North slope (v: 14.85 -> 7.00): keep overhang past v=14.44 strictly West of Sanctuary wall (-6.18) so ZERO bar pokes North gable!
        vn0, vn1 = 14.85 + (v_m - 14.85) * t0, 14.85 + (v_m - 14.85) * t1
        un0 = min(uh0, -6.18) if vn0 > 14.42 else uh0
        un1 = min(uh1, -6.18) if vn1 > 14.42 else uh1
        uv_wn = [(u_w0*0.36, t0*3.2), (un0*0.36, t0*3.2), (un1*0.36, t1*3.2), (u_w0*0.36, t1*3.2)]
        mb_roof._add_face([(u_w0, vn0, z0), (un0, vn0, z0), (un1, vn1, z1), (u_w0, vn1, z1)], "OSLC_ShingleRoof", uvs=uv_wn)
        mb_roof._add_face([(un0, vn0, z0-0.22), (u_w0, vn0, z0-0.22), (u_w0, vn1, z1-0.22), (un1, vn1, z1-0.22)], "OSLC_TealSiding", uv_scale=0.35)
        # South slope (v: -0.85 -> 7.00) cleanly clipped along exact concave Sanctuary valley!
        vs0, vs1 = -0.85 + (v_m - (-0.85)) * t0, -0.85 + (v_m - (-0.85)) * t1
        uv_ws = [(uh0*0.36, t0*3.2), (u_w0*0.36, t0*3.2), (u_w0*0.36, t1*3.2), (uh1*0.36, t1*3.2)]
        mb_roof._add_face([(uh0, vs0, z0), (u_w0, vs0, z0), (u_w0, vs1, z1), (uh1, vs1, z1)], "OSLC_ShingleRoof", uvs=uv_ws)
        mb_roof._add_face([(u_w0, vs0, z0-0.22), (uh0, vs0, z0-0.22), (uh1, vs1, z1-0.22), (u_w0, vs1, z1-0.22)], "OSLC_TealSiding", uv_scale=0.35)
    # Seal West roof ridge cap cleanly to Sanctuary valley & close North/South eave fascias & North soffit!
    u_ridge_hit = -sanc_roof_u_at_z(Z_RIDGE_WEST, half_w=6.60, z_eave=Z_EAVE_SANC - 0.30, z_ridge=Z_RIDGE_SANC, power=2.25) - 0.04
    mb_roof.add_box(u_w0 - 0.04, u_ridge_hit, v_m - 0.12, v_m + 0.12, Z_RIDGE_WEST - 0.06, Z_RIDGE_WEST + 0.10, "OSLC_DarkBronze")
    mb_roof.add_box(u_w0, -6.605, 14.46, 14.86, z_we - 0.22, z_we, "OSLC_TealSiding")  # Sealed North eave soffit flush to chimney (0 SAT!)
    mb_roof.add_box(u_w0, -6.605, 14.865, 14.90, z_we - 0.22, z_we + 0.02, "OSLC_DarkBronze")
    mb_roof.add_box(u_w0, -5.85, -0.90, -0.85, z_we - 0.22, z_we + 0.02, "OSLC_DarkBronze")

    # =========================================================================
    # 3. SW DIAGONAL NARTHEX CONCAVE-SWEEPING SHINGLE ROOF (Z = 3.65..10.20m) & ENTRY CANOPY!
    # =========================================================================
    # Split into exterior overhang (ly=-0.75..0.32 -> teal soffit) & contour-clipped interior bay stopping cleanly at West Wing wall v=-0.46 (0 sky gap in int_06, 0 poke in int_07!)
    hw_n = 4.65
    def _nart_ly_end(x):
        return min(7.40, max(4.55, (6.52 + 0.7845 * x) / 0.620))
    for side in (-1, +1):
        for k in range(10):
            t0, t1 = k / 10.0, (k + 1) / 10.0
            x0, x1 = side * hw_n * t0, side * hw_n * t1
            z0 = sanc_roof_z(abs(x0), hw_n, Z_EAVE_NART - 0.22, Z_PEAK_NART, 2.30)
            z1 = sanc_roof_z(abs(x1), hw_n, Z_EAVE_NART - 0.22, Z_PEAK_NART, 2.30)
            # Exterior overhang (ly = -0.75..0.32, teal underside)
            ly_a, ly_b = -0.75, 0.32
            uv_e1 = [(ly_a*0.36, t1*2.8), (ly_b*0.36, t1*2.8), (ly_b*0.36, t0*2.8), (ly_a*0.36, t0*2.8)]
            uv_e2 = [(ly_a*0.36, t0*2.8), (ly_b*0.36, t0*2.8), (ly_b*0.36, t1*2.8), (ly_a*0.36, t1*2.8)]
            if side > 0:
                mb_roof._add_face([nart_pt(x1, ly_a, z1), nart_pt(x1, ly_b, z1), nart_pt(x0, ly_b, z0), nart_pt(x0, ly_a, z0)], "OSLC_ShingleRoof", smooth=True, uvs=uv_e1)
                mb_roof._add_face([nart_pt(x0, ly_a, z0-0.20), nart_pt(x0, ly_b, z0-0.20), nart_pt(x1, ly_b, z1-0.20), nart_pt(x1, ly_a, z1-0.20)], "OSLC_TealSiding", smooth=True, uvs=uv_e2)
            else:
                mb_roof._add_face([nart_pt(x0, ly_a, z0), nart_pt(x0, ly_b, z0), nart_pt(x1, ly_b, z1), nart_pt(x1, ly_a, z1)], "OSLC_ShingleRoof", smooth=True, uvs=uv_e2)
                mb_roof._add_face([nart_pt(x1, ly_a, z1-0.20), nart_pt(x1, ly_b, z1-0.20), nart_pt(x0, ly_b, z0-0.20), nart_pt(x0, ly_a, z0-0.20)], "OSLC_TealSiding", smooth=True, uvs=uv_e1)
            mb_roof.add_quad(nart_pt(x0, ly_a, z0-0.20), nart_pt(x1, ly_a, z1-0.20), nart_pt(x1, ly_a, z1), nart_pt(x0, ly_a, z0), "OSLC_DarkBronze", uv_scale=0.5)
            # Interior cathedral bay (ly = 0.32.._nart_ly_end(x), warm honey-oak underside, seamlessly meeting West Wing wall!)
            ye0, ye1 = _nart_ly_end(x0), _nart_ly_end(x1)
            uv_i1 = [(0.32*0.36, t1*2.8), (ye1*0.36, t1*2.8), (ye0*0.36, t0*2.8), (0.32*0.36, t0*2.8)]
            uv_i2 = [(0.32*0.36, t0*2.8), (ye0*0.36, t0*2.8), (ye1*0.36, t1*2.8), (0.32*0.36, t1*2.8)]
            if side > 0:
                mb_roof._add_face([nart_pt(x1, 0.32, z1), nart_pt(x1, ye1, z1), nart_pt(x0, ye0, z0), nart_pt(x0, 0.32, z0)], "OSLC_ShingleRoof", smooth=True, uvs=uv_i1)
                mb_roof._add_face([nart_pt(x0, 0.32, z0-0.20), nart_pt(x0, ye0, z0-0.20), nart_pt(x1, ye1, z1-0.20), nart_pt(x1, 0.32, z1-0.20)], "OSLC_WoodDeck", smooth=True, uvs=uv_i2)
            else:
                mb_roof._add_face([nart_pt(x0, 0.32, z0), nart_pt(x0, ye0, z0), nart_pt(x1, ye1, z1), nart_pt(x1, 0.32, z1)], "OSLC_ShingleRoof", smooth=True, uvs=uv_i2)
                mb_roof._add_face([nart_pt(x1, 0.32, z1-0.20), nart_pt(x1, ye1, z1-0.20), nart_pt(x0, ye0, z0-0.20), nart_pt(x0, 0.32, z0-0.20)], "OSLC_WoodDeck", smooth=True, uvs=uv_i1)
    # Sheltered Entry Vestibule Low Shingle Roof & Watertight Valley Bridge (0 sky triangle in int_06, 0 roof gap in ext_10!)
    mb_roof.add_box(-12.06, -6.20, -8.10, -0.45, 3.66, 3.92, "OSLC_DarkBronze")
    mb_roof._add_face([(-13.40, -8.05, 3.92), (-6.20, -8.05, 3.92), (-6.20, -0.45, 6.25), (-15.80, -0.45, 6.25)],
                      "OSLC_ShingleRoof", uvs=[(0.0, 0.0), (2.8, 0.0), (2.8, 2.8), (-0.8, 2.8)])
    mb_roof._add_face([(-15.80, -0.45, 6.05), (-6.20, -0.45, 6.05), (-6.20, -8.05, 3.72), (-13.40, -8.05, 3.72)],
                      "OSLC_WoodDeck", uvs=[(-0.8, 2.8), (2.8, 2.8), (2.8, 0.0), (0.0, 0.0)])


def build_site_grounds(mb_site):
    """Build parcel-strict OSLC grounds (0 neighbor collisions!): Fowler Ave walk, curved limestone retaining wall, monument sign, SW hedge, East garden fence, parking & trees!"""
    # Strict parcel bounds: u in [-25.0, +11.8], v in [-19.5, +19.5] -> X in [422.5, 459.3], Y in [28.5, 67.5] (10m+ clear of ALL neighbors!)
    mb_site.add_box(-25.0, 11.8, -19.5, 19.5, -0.06, 0.0, "OSLC_Lawn")
    # Crisp Concrete Perimeter Sidewalks along South (W. Fowler Ave) & East (N. Salisbury St) + Entry Plaza right to Glass Entry Doors!
    mb_site.add_box(-24.8, 11.6, -19.2, -16.8, 0.002, 0.04, "OSLC_Sidewalk")  # South W. Fowler Ave sidewalk
    mb_site.add_box(9.6, 11.6, -16.79, 19.2, 0.002, 0.04, "OSLC_Sidewalk")    # East N. Salisbury St sidewalk
    mb_site.add_box(-12.2, -8.6, -16.79, -7.62, 0.002, 0.04, "OSLC_Sidewalk") # Entry walkway right to sheltered glass doors!
    # West Asphalt Church Parking Apron (ends at u=-22.8 leaving a crisp West green lawn strip for NW tree!) + NE Accessible Parking Pad (sv_05 & esri_z20!)
    mb_site.add_box(-22.8, -17.5, -10.0, 18.8, 0.002, 0.036, "OSLC_Asphalt")
    mb_site.add_box(6.4, 9.55, 13.8, 18.8, 0.002, 0.036, "OSLC_Asphalt")
    # Iconic Curved Dry-Stacked Pale Limestone Retaining Wall & Mulch Flowerbed w/ Low Ornamental Shrubs flanking ceremonial doors (0 SAT!)
    mb_site.add_box(-6.6, 6.6, -16.00, -14.52, 0.002, 0.44, "OSLC_Mulch")
    for k in range(16):
        u0, u1 = -6.75 + k * (13.50 / 16.0), -6.75 + (k + 1) * (13.50 / 16.0)
        um = 0.5 * (u0 + u1)
        curve_y = -16.35 + 0.16 * ((um / 6.75) ** 2)
        mb_site.add_box(u0 + 0.01, u1 - 0.01, curve_y - 0.16, curve_y + 0.16, 0.002, 0.48, "OSLC_DryStackStone")
    for bu in (-5.5, -4.1, -2.7, 2.7, 4.1, 5.5):
        add_shrub(mb_site, bu, -15.32, 0.442, rad=0.44, h=0.42, seed=int(abs(bu)*11)+9)
    # SE Corner Buff-Brick & Limestone Monument Sign: "OUR SAVIOUR LUTHERAN CHURCH • ALL ARE WELCOME" (sv_03!)
    mb_site.add_box(7.0, 9.0, -15.6, -14.9, 0.002, 0.56, "OSLC_BuffBrick")
    mb_site.add_box(6.92, 9.08, -15.68, -14.82, 0.562, 0.66, "OSLC_Limestone")
    mb_site.add_box(7.05, 8.95, -15.52, -14.98, 0.662, 1.72, "OSLC_TealPaint")
    mb_site.add_box(6.96, 9.04, -15.60, -14.90, 1.722, 1.84, "OSLC_Limestone")
    mb_site.add_quad((7.12, -15.53, 0.72), (8.88, -15.53, 0.72), (8.88, -15.53, 1.66), (7.12, -15.53, 1.66), "OSLC_Tex_Monument")
    mb_site.add_quad((8.88, -14.97, 0.72), (7.12, -14.97, 0.72), (7.12, -14.97, 1.66), (8.88, -14.97, 1.66), "OSLC_Tex_Monument")
    # Iconic Long SW Boxwood Hedge along Fowler Ave (sv_02 & sv_06!) + East Foundation Boxwood Shrubs (sv_04!)
    for su in (-23.2, -21.8, -20.4, -19.0, -17.6, -16.2, -14.8, -13.4):
        add_shrub(mb_site, su, -15.8, 0.002, rad=0.72, h=0.88, seed=int(abs(su)*5))
    for sv in (-9.2, -5.0, -0.5, 4.0, 8.5, 12.2):
        add_shrub(mb_site, 6.85, sv, 0.002, rad=0.58, h=0.74, seed=int(abs(sv)*7)+3)
    # East Green Garden Fence Posts & Rails along N. Salisbury St. Lawn (sv_04!)
    for fv in (-11.0, -7.0, -3.0, 1.0, 5.0, 9.0, 13.0):
        mb_site.add_cyl(9.25, fv, 0.032, 0.002, 1.15, "OSLC_FenceGreen", segs=8)
    mb_site.add_box(9.23, 9.27, -11.0, 13.0, 1.08, 1.12, "OSLC_FenceGreen")
    mb_site.add_box(9.23, 9.27, -11.0, 13.0, 0.56, 0.60, "OSLC_FenceGreen")
    # 6 Lush Branching Deciduous Campus Trees — ALL strictly on green grass lawn (0 trees in asphalt!)
    for idx, (tu, tv, h, r) in enumerate([
        (8.2, -8.5, 8.6, 2.55), (8.2, 1.2, 9.2, 2.75), (8.2, 11.2, 8.4, 2.45),
        (-23.8, -12.5, 7.6, 2.30), (-23.9, 10.5, 8.8, 2.65), (-14.2, -13.2, 5.2, 1.65),
    ], 1):
        add_campus_tree(mb_site, tu, tv, 0.002, height=h, crown_r=r, seed=idx * 23)
