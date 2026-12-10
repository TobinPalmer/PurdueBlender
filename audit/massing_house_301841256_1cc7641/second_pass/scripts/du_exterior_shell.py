import math
from du_common import (
    MeshBuilder, Frame2D, FID751_VERTS, INNER_VERTS, UPPER_VERTS, UPPER_INNER,
    FW_S, FW_N, FW_W, FE_S, FE_N, FE_E, FP_S, FP_W, FP_E, FC_S,
    Z_PLINTH, Z_F1, Z_F2, Z_EAVE, Z_RIDGE, Z_CHIM, Z_PORCH_EAVE, Z_PORCH_PEAK, T_WALL,
)

def _add_blue_window(mb, gl, fr, s0, s1, z0, z1, frosted=False):
    """Authentic 1300 W Stadium portrait 1-over-1 Royal-Blue sash window w/ pale stone sill & buff header (0 SAT!)."""
    gmk = "glass_frost" if frosted else "glass"
    mb.fbox(fr, s0 - 0.08, s1 + 0.08, -0.058, -0.004, z0 - 0.11, z0 - 0.004, "limestone")
    mb.fbox(fr, s0 - 0.04, s1 + 0.04, -0.028, -0.004, z1 + 0.004, z1 + 0.15, "brick_buff")
    fw = 0.052; fd = 0.048; dc = 0.10
    si0, si1, zi0, zi1 = s0 + 0.004, s1 - 0.004, z0 + 0.004, z1 - 0.004
    mb.fbox(fr, si0, si1, dc - fd, dc + fd, zi0, zi0 + fw, "du_blue")
    mb.fbox(fr, si0, si1, dc - fd, dc + fd, zi1 - fw, zi1, "du_blue")
    mb.fbox(fr, si0, si0 + fw, dc - fd, dc + fd, zi0 + fw + 0.002, zi1 - fw - 0.002, "du_blue")
    mb.fbox(fr, si1 - fw, si1, dc - fd, dc + fd, zi0 + fw + 0.002, zi1 - fw - 0.002, "du_blue")
    in_s0, in_s1 = s0 + fw + 0.005, s1 - fw - 0.005
    in_z0, in_z1 = z0 + fw + 0.005, z1 - fw - 0.005
    mz = 0.5 * (in_z0 + in_z1)
    mb.fbox(fr, in_s0, in_s1, dc - 0.022, dc + 0.022, mz - 0.018, mz + 0.018, "du_blue")
    dg = 0.14
    for za, zb in [(in_z0, mz - 0.020), (mz + 0.020, in_z1)]:
        gl.quad(fr.pt(in_s0, dg, za), fr.pt(in_s1, dg, za), fr.pt(in_s1, dg, zb), fr.pt(in_s0, dg, zb), gmk)

def _emit_3story_facade(mb, gl, fr, po0, po1, pi0_lo, pi1_lo, pi0_hi, pi1_hi, win_specs, door_holes=(), z_top=Z_EAVE):
    """Watertight 3-story mitered FID 751 wall: split-face plinth + 3 brick tiers (lower/upper mitered, 0 SAT!)."""
    p_holes = [(a + 0.004, b - 0.004, za, min(zb, Z_PLINTH)) for a, b, za, zb in door_holes if za < Z_PLINTH]
    mb.wall_holes_mitered(fr, po0, po1, pi0_lo, pi1_lo, 0.0, Z_PLINTH, p_holes, "plinth", "plaster", mk_jamb="limestone")
    # Pale limestone water-table band proud of exterior (-0.028..-0.003), trimmed 2cm inside ends to prevent corner SAT
    wt_holes = [(a - 0.05, b + 0.05, 0.0, Z_PLINTH + 0.1) for a, b, za, zb in door_holes if za < Z_PLINTH + 0.05]
    mb.wall_holes(fr, 0.02, fr.L - 0.02, -0.028, -0.003, Z_PLINTH - 0.04, Z_PLINTH + 0.04,
                  wt_holes, "limestone", "limestone", mk_jamb="limestone")
    # 3 brick tiers: F1 (Z_PLINTH..Z_F1, lower miter), F2 (Z_F1..Z_PORCH_EAVE lower miter + Z_PORCH_EAVE..Z_F2 upper miter), F3 (Z_F2..z_top upper miter)
    # Split cleanly at Z_F1 and Z_F2 (using lower miter for F1, upper miter for F2/F3 when pi_hi==pi_lo, or split at Z_PORCH_EAVE if they differ!)
    same_miter = (math.hypot(pi0_lo[0]-pi0_hi[0], pi0_lo[1]-pi0_hi[1]) < 1e-4 and
                  math.hypot(pi1_lo[0]-pi1_hi[0], pi1_lo[1]-pi1_hi[1]) < 1e-4)
    if same_miter:
        tier_bands = [(Z_PLINTH + 0.004, Z_F1, pi0_lo, pi1_lo),
                      (Z_F1 + 0.004, Z_F2, pi0_hi, pi1_hi),
                      (Z_F2 + 0.004, z_top, pi0_hi, pi1_hi)]
    else:
        tier_bands = [(Z_PLINTH + 0.004, Z_F1, pi0_lo, pi1_lo),
                      (Z_F1 + 0.004, Z_PORCH_EAVE, pi0_lo, pi1_lo),
                      (Z_PORCH_EAVE + 0.004, Z_F2, pi0_hi, pi1_hi),
                      (Z_F2 + 0.004, z_top, pi0_hi, pi1_hi)]
    for za, zb, ia, ib in tier_bands:
        holes = [(a, b, max(za, wza), min(zb, wzb)) for a, b, wza, wzb, _ in win_specs if wzb > za + 0.01 and wza < zb - 0.01]
        holes += [(a, b, max(za, dza), min(zb, dzb)) for a, b, dza, dzb in door_holes if dzb > za + 0.01 and dza < zb - 0.01]
        mb.wall_holes_mitered(fr, po0, po1, ia, ib, za, zb, holes, "brick_red", "plaster", mk_jamb="plaster")
    for a, b, wza, wzb, frst in win_specs:
        _add_blue_window(mb, gl, fr, a, b, wza, wzb, frosted=frst)

def _add_front_gable_wall(mb, fr, sa, sb, z_base=Z_EAVE, z_peak=Z_RIDGE, has_du_letters=False, cross_gable=True):
    """Iconic 1300 W Stadium triangular gable wall w/ buff-brick tympanum & optional giant 3D Royal-Blue Δ Υ!"""
    sa_i, sb_i = (sa + 0.30, sb - 0.30) if cross_gable else (sa + 0.06, sb - 0.06)
    sm = 0.5 * (sa_i + sb_i)
    # Cross-gables sit strictly above main roof (+0.44m) & strictly below cross-gable roof planes -> 0 SAT!
    zb = (z_base + 0.44) if cross_gable else (z_base + 0.004)
    zp = (z_peak - 0.22) if cross_gable else (z_peak - 0.06)
    wt = 0.14 if cross_gable else T_WALL
    mb.poly([fr.pt(sa_i, 0.0, zb), fr.pt(sb_i, 0.0, zb), fr.pt(sm, 0.0, zp)], "brick_red")
    mb.poly([fr.pt(sb_i, wt, zb), fr.pt(sa_i, wt, zb), fr.pt(sm, wt, zp)], "plaster")
    mb.quad(fr.pt(sa_i, 0.0, zb), fr.pt(sm, 0.0, zp), fr.pt(sm, wt, zp), fr.pt(sa_i, wt, zb), "brick_red")
    mb.quad(fr.pt(sm, 0.0, zp), fr.pt(sb_i, 0.0, zb), fr.pt(sb_i, wt, zb), fr.pt(sm, wt, zp), "brick_red")
    if not has_du_letters:
        zt0 = zb + 0.45
        frac = (zt0 - zb) / (zp - zb)
        ta = sa_i + (sm - sa_i) * frac + 0.16
        tb = sb_i - (sb_i - sm) * frac - 0.16
        mb.poly([fr.pt(ta, -0.020, zt0), fr.pt(tb, -0.020, zt0), fr.pt(sm, -0.020, zp - 0.18)], "brick_buff")
        mb.fbox(fr, ta, tb, -0.036, -0.004, zt0 - 0.06, zt0 + 0.015, "limestone")
    else:
        # Giant raised 3D Royal-Blue "Δ Υ" Greek letters in Center-Left Gable Peak (bold classic flared Y-chalice Υ!)
        d0, d1 = -0.145, -0.012
        xa, xb, xm = sm - 1.44, sm - 0.16, sm - 0.80
        za, zt = zb + 0.18, zb + 1.66
        mb.fbox(fr, xa, xb, d0, d1, za, za + 0.20, "du_blue")
        for p0, p1 in [(fr.pt(xa + 0.10, -0.078, za + 0.21), fr.pt(xm, -0.078, zt)),
                       (fr.pt(xb - 0.10, -0.078, za + 0.21), fr.pt(xm, -0.078, zt))]:
            mb.cyl_axis(p0, p1, 0.108, "du_blue", segs=10)
        ux = sm + 0.80
        mb.fbox(fr, ux - 0.32, ux + 0.32, d0, d1, za, za + 0.16, "du_blue")
        mb.fbox(fr, ux - 0.15, ux + 0.15, d0, d1, za + 0.165, za + 0.82, "du_blue")
        for sgn in (-1.0, 1.0):
            mb.cyl_axis(fr.pt(ux, -0.078, za + 0.78), fr.pt(ux + sgn * 0.54, -0.078, zt - 0.08), 0.105, "du_blue", segs=10)
            mb.fbox(fr, ux + sgn * 0.54 - 0.20, ux + sgn * 0.54 + 0.20, d0, d1, zt - 0.16, zt, "du_blue")

def _add_eyebrow_gablet(mb, fr, sc, z_eave=Z_EAVE):
    """Crisp burgundy-crimson pitched mini-gable rooflet eyebrow sitting cleanly atop eave fascia (gsv_01_zoom!)."""
    hw = 0.74; zb = z_eave + 0.25; zp = zb + 0.48
    mb.poly([fr.pt(sc - hw, -0.32, zb), fr.pt(sc + hw, -0.32, zb), fr.pt(sc, -0.32, zp)], "brick_red")
    mb.quad(fr.pt(sc - hw - 0.06, -0.40, zb - 0.01), fr.pt(sc, -0.40, zp + 0.06),
            fr.pt(sc, -0.02, zp + 0.06), fr.pt(sc - hw - 0.06, -0.02, zb - 0.01), "burgundy")
    mb.quad(fr.pt(sc, -0.40, zp + 0.06), fr.pt(sc + hw + 0.06, -0.40, zb - 0.01),
            fr.pt(sc + hw + 0.06, -0.02, zb - 0.01), fr.pt(sc, -0.02, zp + 0.06), "burgundy")

def _add_end_chimney(mb, fr, sc, z_top=Z_CHIM):
    """Full-height stepped red-brick exterior chimney stack on West & East gable ends (gsv_02, gsv_05_zoom!)."""
    mb.fbox(fr, sc - 1.12, sc + 1.12, -0.74, -0.005, 0.0, Z_PLINTH, "plinth")
    mb.fbox(fr, sc - 1.08, sc + 1.08, -0.68, -0.005, Z_PLINTH + 0.004, 5.80, "brick_red")
    mb.fbox(fr, sc - 1.12, sc + 1.12, -0.72, -0.005, 5.804, 5.92, "limestone")
    mb.fbox(fr, sc - 0.86, sc + 0.86, -0.58, -0.005, 5.924, z_top - 0.20, "brick_red")
    mb.fbox(fr, sc - 0.94, sc + 0.94, -0.66, -0.005, z_top - 0.196, z_top - 0.05, "limestone")
    for off in (-0.32, 0.32):
        cx, cy = fr.xy(sc + off, -0.30)
        mb.cyl_z(cx, cy, z_top - 0.046, z_top + 0.18, 0.15, 0.14, segs=12, mk="iron")
    for off in (-1.55, 1.55):
        mb.fbox(fr, sc + off - 0.08, sc + off + 0.08, -0.025, -0.005, Z_PLINTH + 0.10, 8.20, "limestone")

def build_exterior_shell(mats, col, root):
    mb = MeshBuilder("DU_Ext_Shell", mats)
    gl = MeshBuilder("DU_Ext_Glazing", mats)
    uv01 = [(0, 0), (1, 0), (1, 1), (0, 1)]
    WH = [(1.18, 2.76), (4.24, 5.82), (7.30, 8.88)]
    V, IV, UI = FID751_VERTS, INNER_VERTS, UPPER_INNER

    # 1. WEST WING SOUTH FRONT FACADE (FW_S: V1 -> V2, L = 23.968m)
    ws_bays = [1.65, 3.90, 6.15, 9.35, 11.50, 13.65, 17.05, 19.55, 22.05]
    ws_wins = [(sc - 0.43, sc + 0.43, za, zb, False) for i, sc in enumerate(ws_bays)
               for t_i, (za, zb) in enumerate(WH) if not (i == 7 and t_i == 0)]
    ws_doors = [(18.65, 20.45, 0.15, 2.76)]
    _emit_3story_facade(mb, gl, FW_S, V[1], V[2], IV[1], IV[2], UI[1], UI[2], ws_wins, door_holes=ws_doors)
    for da, db in [(18.68, 19.53), (19.57, 20.42)]:
        mb.fbox(FW_S, da, db, 0.10, 0.18, 0.16, 0.72, "du_blue")
        mb.fbox(FW_S, da, da + 0.12, 0.10, 0.18, 0.724, 2.74, "du_blue")
        mb.fbox(FW_S, db - 0.12, db, 0.10, 0.18, 0.724, 2.74, "du_blue")
        mb.fbox(FW_S, da + 0.124, db - 0.124, 0.10, 0.18, 2.60, 2.74, "du_blue")
        gl.quad(FW_S.pt(da+0.124, 0.14, 0.724), FW_S.pt(db-0.124, 0.14, 0.724),
                FW_S.pt(db-0.124, 0.14, 2.596), FW_S.pt(da+0.124, 0.14, 2.596), "glass")
    for pa, pb in [(0.04, 0.54), (7.32, 7.84), (15.20, 15.72), (23.40, 23.92)]:
        mb.fbox(FW_S, pa, pb, -0.056, -0.005, Z_PLINTH + 0.045, Z_EAVE - 0.18, "brick_buff")
    for pc in (2.78, 5.02, 10.42, 12.58, 18.30, 20.80):
        mb.fbox(FW_S, pc - 0.11, pc + 0.11, -0.025, -0.005, Z_PLINTH + 0.045, Z_EAVE - 0.18, "brick_buff")
    _add_front_gable_wall(mb, FW_S, 0.02, 7.84, Z_EAVE, Z_RIDGE, has_du_letters=False)
    _add_front_gable_wall(mb, FW_S, 15.20, 23.94, Z_EAVE, Z_RIDGE, has_du_letters=True)
    for sc in (9.35, 11.50, 13.65):
        _add_eyebrow_gablet(mb, FW_S, sc)

    # 2. PROJECTING SOUTH CENTRAL GOTHIC-GABLE ENTRY PAVILION (V2-V3-V4-V5) + UPPER CONNECTOR WALL (FC_S: V2->V5)
    fc_wins = [(1.15 - 0.40, 1.15 + 0.40, 7.30, 8.88, False), (2.85 - 0.40, 2.85 + 0.40, 7.30, 8.88, False)]
    mb.wall_holes_mitered(FC_S, V[2], V[5], UI[2], UI[3], Z_PORCH_EAVE + 0.004, Z_F2, [], "brick_red", "plaster", mk_jamb="plaster")
    mb.wall_holes_mitered(FC_S, V[2], V[5], UI[2], UI[3], Z_F2 + 0.004, Z_EAVE,
                          [(a, b, za, zb) for a, b, za, zb, _ in fc_wins], "brick_red", "plaster", mk_jamb="plaster")
    for a, b, za, zb, frst in fc_wins:
        _add_blue_window(mb, gl, FC_S, a, b, za, zb, frosted=frst)
    # Projecting Porch Side Walls (FP_W: V2->V3 & FP_E: V4->V5, Z = 0..Z_PORCH_EAVE) mitered cleanly!
    for fr_p, po0, po1, pi0, pi1 in [(FP_W, V[2], V[3], IV[2], IV[3]), (FP_E, V[4], V[5], IV[4], IV[5])]:
        mb.wall_holes_mitered(fr_p, po0, po1, pi0, pi1, 0.0, Z_PLINTH, [], "plinth", "plaster", mk_jamb="limestone")
        mb.wall_holes_mitered(fr_p, po0, po1, pi0, pi1, Z_PLINTH + 0.004, Z_PORCH_EAVE,
                              [(1.15, 2.55, 1.25, 3.65)], "brick_buff", "plaster", mk_jamb="du_blue")
        gl.quad(fr_p.pt(1.16, 0.14, 1.26), fr_p.pt(2.54, 0.14, 1.26),
                fr_p.pt(2.54, 0.14, 3.64), fr_p.pt(1.16, 0.14, 3.64), "glass")
    # Front Pointed-Arch Buff-Brick Entry Porch Frame (FP_S: V3->V4, mitered at V3 & V4, open center arch s=[0.72..3.28]!)
    mb.wall_holes_mitered(FP_S, V[3], V[4], IV[3], IV[4], 0.0, Z_PLINTH, [(0.72, 3.28, 0.0, Z_PLINTH)], "plinth", "plaster", mk_jamb="limestone")
    mb.wall_holes_mitered(FP_S, V[3], V[4], IV[3], IV[4], Z_PLINTH + 0.004, Z_PORCH_EAVE, [(0.72, 3.28, Z_PLINTH + 0.004, Z_PORCH_EAVE)], "brick_buff", "brick_buff", mk_jamb="brick_buff")
    # Pointed Gothic-gable front pediment spandrels framing open triangular arch (Z = Z_PORCH_EAVE..Z_PORCH_PEAK - 0.05)
    pm = 0.5 * FP_S.L; zpe = Z_PORCH_EAVE + 0.004; zpk = Z_PORCH_PEAK - 0.05
    for side in (-1, 1):
        s_out = 0.04 if side < 0 else FP_S.L - 0.04
        s_in = 0.72 if side < 0 else 3.28
        pts_f = [FP_S.pt(s_out, 0.0, zpe), FP_S.pt(s_in, 0.0, zpe), FP_S.pt(pm, 0.0, zpk - 0.85), FP_S.pt(pm, 0.0, zpk)]
        mb.poly(pts_f if side < 0 else list(reversed(pts_f)), "brick_buff")
        pts_b = [FP_S.pt(s_out, T_WALL, zpe), FP_S.pt(s_in, T_WALL, zpe), FP_S.pt(pm, T_WALL, zpk - 0.85), FP_S.pt(pm, T_WALL, zpk)]
        mb.poly(list(reversed(pts_b)) if side < 0 else pts_b, "brick_buff")
        mb.quad(FP_S.pt(s_in, 0.0, zpe), FP_S.pt(pm, 0.0, zpk - 0.85),
                FP_S.pt(pm, T_WALL, zpk - 0.85), FP_S.pt(s_in, T_WALL, zpe), "limestone")
    # Recessed Vaulted Royal-Blue Glass Entry Portal & 6-Panel Warm Oak Door at d = 0.92m (gsv_01_zoom!)
    dp = 0.92
    mb.fbox(FP_S, 0.72, 3.28, dp - 0.04, dp + 0.04, 0.85, 0.92, "du_blue")
    mb.fbox(FP_S, 0.72, 3.28, dp - 0.04, dp + 0.04, 3.05, 3.14, "du_blue")
    for sx in (0.76, 1.46, 2.54, 3.24):
        mb.fbox(FP_S, sx - 0.038, sx + 0.038, dp - 0.04, dp + 0.04, 0.924, 3.046, "du_blue")
        mb.fbox(FP_S, sx - 0.038, sx + 0.038, dp - 0.04, dp + 0.04, 3.144, 4.446, "du_blue")
    mb.fbox(FP_S, 0.72, 3.28, dp - 0.04, dp + 0.04, 4.45, 4.52, "du_blue")
    mb.fbox(FP_S, 1.502, 2.498, dp - 0.03, dp + 0.04, 0.924, 3.046, "oak_door")
    for px0, px1 in [(1.60, 1.94), (2.06, 2.40)]:
        for pz0, pz1 in [(1.12, 1.62), (1.74, 2.24), (2.36, 2.86)]:
            mb.fbox(FP_S, px0, px1, dp - 0.046, dp - 0.033, pz0, pz1, "oak_trim")
    mb.fbox(FP_S, 1.54, 2.46, dp - 0.042, dp - 0.033, 0.94, 1.10, "brass")
    mb.cyl_axis(FP_S.pt(2.38, dp - 0.052, 1.92), FP_S.pt(2.26, dp - 0.052, 1.92), 0.015, "brass", segs=8)
    for sa, sb, za, zb in [(0.80, 1.42, 0.93, 3.04), (2.58, 3.20, 0.93, 3.04),
                           (0.80, 1.42, 3.15, 4.44), (1.50, 2.50, 3.15, 4.44), (2.58, 3.20, 3.15, 4.44)]:
        gl.quad(FP_S.pt(sa, dp, za), FP_S.pt(sb, dp, za), FP_S.pt(sb, dp, zb), FP_S.pt(sa, dp, zb), "glass")
    # White "1300" Address Plaque on East Entry Pier (gsv_01_zoom!)
    mb.fbox(FP_S, 3.36, 3.84, -0.028, -0.005, 2.52, 2.78, "white_trim")
    mb.quad(FP_S.pt(3.38, -0.032, 2.54), FP_S.pt(3.82, -0.032, 2.54),
            FP_S.pt(3.82, -0.032, 2.76), FP_S.pt(3.38, -0.032, 2.76), "tex_1300", uvs=uv01)

    # 3. EAST WING SOUTH FRONT FACADE (FE_S: V5 -> V6, L = 15.096m — Signature Gable + 2F Cantilevered Bay Window!)
    es_bays = [1.85, 5.30, 7.70, 10.10, 13.40]
    es_wins = [(sc - 0.43, sc + 0.43, za, zb, False) for i, sc in enumerate(es_bays)
               for t_i, (za, zb) in enumerate(WH) if not (i == 2 and t_i in (0, 1))]
    es_doors = [(6.65, 8.75, 0.15, 2.76), (6.58, 8.82, 4.18, 5.95)]
    _emit_3story_facade(mb, gl, FE_S, V[5], V[6], IV[5], IV[6], UI[3], UI[4], es_wins, door_holes=es_doors)
    for da, db in [(6.68, 7.68), (7.72, 8.72)]:
        mb.fbox(FE_S, da, db, 0.10, 0.18, 0.16, 0.68, "du_blue")
        mb.fbox(FE_S, da, da + 0.12, 0.10, 0.18, 0.684, 2.74, "du_blue")
        mb.fbox(FE_S, db - 0.12, db, 0.10, 0.18, 0.684, 2.74, "du_blue")
        mb.fbox(FE_S, da + 0.124, db - 0.124, 0.10, 0.18, 2.60, 2.74, "du_blue")
        gl.quad(FE_S.pt(da+0.124, 0.14, 0.684), FE_S.pt(db-0.124, 0.14, 0.684),
                FE_S.pt(db-0.124, 0.14, 2.596), FE_S.pt(da+0.124, 0.14, 2.596), "glass")
    # 2F Cantilevered Royal-Blue Bay Window on Burgundy Corbel Base (gsv_01_wide & gsv_03!)
    mb.fbox(FE_S, 6.52, 8.88, -0.84, -0.005, 3.45, 4.178, "burgundy")
    mb.fbox(FE_S, 6.46, 8.94, -0.90, -0.005, 5.952, 6.12, "burgundy")
    mb.prism([FE_S.xy(6.48, -0.86), FE_S.xy(8.92, -0.86), FE_S.xy(8.92, -0.005), FE_S.xy(6.48, -0.005)], 6.124, 6.46, "shingle")
    mb.fbox(FE_S, 6.58, 8.82, -0.82, -0.72, 4.182, 4.30, "du_blue")
    mb.fbox(FE_S, 6.58, 8.82, -0.82, -0.72, 5.82, 5.948, "du_blue")
    for ms in (6.63, 7.34, 8.06, 8.77):
        mb.fbox(FE_S, ms - 0.048, ms + 0.048, -0.84, -0.70, 4.304, 5.816, "du_blue")
    for ba, bb in [(6.68, 7.29), (7.39, 8.01), (8.11, 8.72)]:
        gl.quad(FE_S.pt(ba, -0.77, 4.304), FE_S.pt(bb, -0.77, 4.304),
                FE_S.pt(bb, -0.77, 5.816), FE_S.pt(ba, -0.77, 5.816), "glass")
    for sd in (6.58, 8.82):
        mb.fbox(FE_S, sd - 0.055, sd + 0.055, -0.695, -0.005, 4.182, 5.948, "burgundy")
    for pa, pb in [(0.04, 0.52), (3.45, 3.95), (11.40, 11.90), (14.54, 15.04)]:
        mb.fbox(FE_S, pa, pb, -0.056, -0.005, Z_PLINTH + 0.045, Z_EAVE - 0.18, "brick_buff")
    _add_front_gable_wall(mb, FE_S, 3.45, 11.90, Z_EAVE, Z_RIDGE, has_du_letters=False)
    for sc in (1.85, 13.40):
        _add_eyebrow_gablet(mb, FE_S, sc)

    # 4. TWIN FULL-HEIGHT CHIMNEY GABLE ENDS (West FW_W: V0->V1 & East FE_E: V6->V7)
    ww_wins = [(2.65 - 0.42, 2.65 + 0.42, 4.24, 5.82, False), (2.65 - 0.42, 2.65 + 0.42, 7.30, 8.88, False),
               (8.65 - 0.42, 8.65 + 0.42, 4.24, 5.82, False), (8.65 - 0.42, 8.65 + 0.42, 7.30, 8.88, False)]
    _emit_3story_facade(mb, gl, FW_W, V[0], V[1], IV[0], IV[1], UI[0], UI[1], ww_wins, door_holes=[(8.12, 9.22, 0.14, 2.38)])
    # Sealed full-depth perimeter door jamb & seamless Royal-Blue West door leaf (ZERO perimeter light slivers or mid-door seam!)
    mb.fbox(FW_W, 8.122, 8.172, 0.04, 0.335, 0.142, 2.378, "du_blue")
    mb.fbox(FW_W, 9.168, 9.218, 0.04, 0.335, 0.142, 2.378, "du_blue")
    mb.fbox(FW_W, 8.174, 9.166, 0.04, 0.335, 2.33, 2.378, "du_blue")
    mb.fbox(FW_W, 8.174, 9.166, 0.04, 0.335, 0.142, 0.18, "limestone")
    # Crisp interior white door casing framing West door cleanly on Parlor side!
    mb.fbox(FW_W, 8.05, 8.17, 0.342, 0.365, 0.10, 2.46, "white_trim")
    mb.fbox(FW_W, 9.17, 9.29, 0.342, 0.365, 0.10, 2.46, "white_trim")
    mb.fbox(FW_W, 8.172, 9.168, 0.342, 0.365, 2.36, 2.46, "white_trim")
    # Seamless blue door leaf (full-height side stiles + solid bottom/top rails -> ZERO horizontal mid-door line!)
    mb.fbox(FW_W, 8.174, 8.41, 0.10, 0.18, 0.182, 2.328, "du_blue")
    mb.fbox(FW_W, 8.93, 9.166, 0.10, 0.18, 0.182, 2.328, "du_blue")
    mb.fbox(FW_W, 8.412, 8.928, 0.10, 0.18, 0.182, 1.475, "du_blue")
    mb.fbox(FW_W, 8.412, 8.928, 0.10, 0.18, 2.185, 2.328, "du_blue")
    gl.quad(FW_W.pt(8.414, 0.14, 1.478), FW_W.pt(8.926, 0.14, 1.478), FW_W.pt(8.926, 0.14, 2.182), FW_W.pt(8.414, 0.14, 2.182), "glass")
    _add_front_gable_wall(mb, FW_W, 0.02, FW_W.L - 0.02, Z_EAVE, Z_RIDGE, has_du_letters=False, cross_gable=False)
    _add_end_chimney(mb, FW_W, 0.5 * FW_W.L)

    ee_wins = [(2.70 - 0.42, 2.70 + 0.42, 4.24, 5.82, False), (2.70 - 0.42, 2.70 + 0.42, 7.30, 8.88, False),
               (8.70 - 0.42, 8.70 + 0.42, 4.24, 5.82, False), (8.70 - 0.42, 8.70 + 0.42, 7.30, 8.88, False)]
    _emit_3story_facade(mb, gl, FE_E, V[6], V[7], IV[6], IV[7], UI[4], UI[5], ee_wins)
    _add_front_gable_wall(mb, FE_E, 0.02, FE_E.L - 0.02, Z_EAVE, Z_RIDGE, has_du_letters=False, cross_gable=False)
    _add_end_chimney(mb, FE_E, 0.5 * FE_E.L)

    # 5. NORTH REAR ELEVATIONS (FW_N: V8->V0 & FE_N: V7->V8 — frosted bath windows + rear doors!)
    wn_bays = [2.80, 5.80, 8.80, 12.60, 16.40, 20.20, 24.40, 28.40]
    wn_wins = [(sc - 0.43, sc + 0.43, za, zb, (i == 2)) for i, sc in enumerate(wn_bays)
               for t_i, (za, zb) in enumerate(WH) if not (i == 0 and t_i == 0)]
    _emit_3story_facade(mb, gl, FW_N, V[8], V[0], IV[8], IV[0], UI[6], UI[0], wn_wins, door_holes=[(2.10, 3.60, 0.14, 2.48)])
    mb.fbox(FW_N, 2.14, 3.56, 0.10, 0.18, 0.15, 1.30, "du_blue")
    mb.fbox(FW_N, 2.14, 3.56, 0.10, 0.18, 2.30, 2.46, "du_blue")
    mb.fbox(FW_N, 2.14, 2.36, 0.10, 0.18, 1.304, 2.296, "du_blue")
    mb.fbox(FW_N, 3.34, 3.56, 0.10, 0.18, 1.304, 2.296, "du_blue")
    gl.quad(FW_N.pt(2.38, 0.14, 1.32), FW_N.pt(3.32, 0.14, 1.32), FW_N.pt(3.32, 0.14, 2.28), FW_N.pt(2.38, 0.14, 2.28), "glass")
    for pa, pb in [(0.06, 0.52), (10.50, 11.00), (22.00, 22.50), (30.92, 31.44)]:
        mb.fbox(FW_N, pa, pb, -0.056, -0.005, Z_PLINTH + 0.045, Z_EAVE - 0.18, "brick_buff")
    # 2 North rear sawtooth gables on West-North wing (gis_footprint_overlay_z20.jpg!)
    _add_front_gable_wall(mb, FW_N, 11.05, 19.20, Z_EAVE, Z_RIDGE - 0.15, has_du_letters=False)
    _add_front_gable_wall(mb, FW_N, 22.55, 30.88, Z_EAVE, Z_RIDGE - 0.15, has_du_letters=False)

    en_bays = [2.80, 6.80, 10.60, 14.40, 18.00]
    en_wins = [(sc - 0.43, sc + 0.43, za, zb, False) for sc in en_bays for za, zb in WH]
    _emit_3story_facade(mb, gl, FE_N, V[7], V[8], IV[7], IV[8], UI[5], UI[6], en_wins)
    for pa, pb in [(0.06, 0.52), (8.60, 9.10), (16.10, 16.60), (20.16, 20.64)]:
        mb.fbox(FE_N, pa, pb, -0.056, -0.005, Z_PLINTH + 0.045, Z_EAVE - 0.18, "brick_buff")
    # 2 North rear sawtooth gables on East-North wing (gis_footprint_overlay_z20.jpg!)
    _add_front_gable_wall(mb, FE_N, 0.56, 8.55, Z_EAVE, Z_RIDGE - 0.15, has_du_letters=False)
    _add_front_gable_wall(mb, FE_N, 9.15, 16.05, Z_EAVE, Z_RIDGE - 0.15, has_du_letters=False)

    # 6. SIGNATURE DEEP BURGUNDY VERTICAL RAINWATER DOWNSPOUTS (gsv_01..05!)
    for fr, slist in [(FW_S, [0.60, 7.90, 15.12, 23.34]), (FE_S, [0.58, 4.02, 11.96, 14.48]),
                      (FW_N, [0.60, 11.08, 22.58, 30.84]), (FE_N, [0.60, 9.18, 16.68, 20.08])]:
        for ds in slist:
            dx, dy = fr.xy(ds, -0.088)
            mb.cyl_z(dx, dy, 0.05, Z_EAVE - 0.18, 0.042, 0.042, segs=10, mk="burgundy")

    return mb.to_object(col, root, recalc=False), gl.to_object(col, root, recalc=False)
