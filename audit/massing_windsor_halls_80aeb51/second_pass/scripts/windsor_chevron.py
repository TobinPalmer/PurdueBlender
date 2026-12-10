"""Walter Scholer Collegiate Tudor Revival Chevron Residence Hall Builder for Warren (FID 63), Wood (FID 64) & Vawter (FID 65)."""
import math
from windsor_core import (
    GAP, Frame, MeshBuilder, add_wall_u, add_wall_v, add_tudor_win_u, add_tudor_win_v,
)

WT = 0.34  # Exterior brick masonry wall thickness


def _add_wing_section(mb_sh, mb_tr, mb_gl, mb_rf, mb_in, fr_w: Frame, u0, u1, w_wing,
                      z_f1, z_f2, z_f3, z_eave, z_ridge, mats, is_right: bool,
                      n_bays=5, add_bay_win=False, add_chimney=True, end_gable=True, frosted_2f_in_bay=None):
    """Build one clean rectangular 45-deg chevron arm (u in [u0,u1], v in [-w_wing, 0]) w/ zero miter SAT overlap!"""
    # 1. Structural foundation plinth + EXTERIOR-ONLY limestone water-table strips (ZERO interior floor overlap!)
    mb_sh.add_box(u0 + 0.02, u1 - 0.02, -w_wing + 0.02, -0.02, 0.0, z_f1, mats["brick_tudor"], fr=fr_w)
    mb_tr.add_box(u0 - 0.03, u1 + 0.03, -0.02, +0.05, z_f1 - 0.06, z_f1 + 0.08, mats["limestone"], fr=fr_w)
    mb_tr.add_box(u0 - 0.03, u1 + 0.03, -w_wing - 0.05, -w_wing + 0.02, z_f1 - 0.06, z_f1 + 0.08, mats["limestone"], fr=fr_w)
    if is_right:
        mb_tr.add_box(u1 - 0.02, u1 + 0.05, -w_wing - 0.05, +0.05, z_f1 - 0.06, z_f1 + 0.08, mats["limestone"], fr=fr_w)
    else:
        mb_tr.add_box(u0 - 0.05, u0 + 0.02, -w_wing - 0.05, +0.05, z_f1 - 0.06, z_f1 + 0.08, mats["limestone"], fr=fr_w)
    for zf in (z_f2, z_f3):
        mb_sh.add_box(u0 + 0.04, u1 - 0.04, -w_wing + WT + 0.02, -WT - 0.02, zf - 0.16, zf, mats["concrete"], fr=fr_w)
    mb_sh.add_box(u0 + 0.04, u1 - 0.04, -w_wing + WT + 0.02, -WT - 0.02, z_eave - 0.16, z_eave, mats["concrete"], fr=fr_w)

    # 2. Compute rhythmic Tudor window bays along Outer (+v=0) and Courtyard (-v=-w_wing) facades!
    L = u1 - u0
    margin = 2.6
    step = (L - 2 * margin) / max(1, n_bays)
    win_ops_out, win_ops_in = [], []
    z_rows = [(z_f1 + 0.80, z_f1 + 2.85, True), (z_f2 + 0.82, z_f2 + 2.38, False), (z_f3 + 0.80, z_f3 + 2.32, False)]
    bay_centers = [u0 + margin + (k + 0.5) * step for k in range(n_bays)]
    for uc in bay_centers:
        for za, zb, is_1f in z_rows:
            hw = 0.92 if is_1f else 0.78
            win_ops_out.append((uc - hw, uc + hw, za, zb))
            win_ops_in.append((uc - hw, uc + hw, za, zb))

    # Outer brick wall (v in [-WT, 0]) & Courtyard brick wall (v in [-w_wing, -w_wing+WT])
    add_wall_u(mb_sh, -WT, 0.0, u0, u1, z_f1 + 0.084, z_eave, mats["brick_tudor"], openings=win_ops_out, fr=fr_w)
    add_wall_u(mb_sh, -w_wing, -w_wing + WT, u0, u1, z_f1 + 0.084, z_eave, mats["brick_tudor"], openings=win_ops_in, fr=fr_w)
    for bi, uc in enumerate(bay_centers):
        for za, zb, is_1f in z_rows:
            hw = 0.92 if is_1f else 0.78
            is_fr = (frosted_2f_in_bay is not None and bi == frosted_2f_in_bay and z_f2 < za < z_f3)
            add_tudor_win_u(mb_tr, mb_gl, uc - hw, uc + hw, 0.0, -WT, za, zb, True, mats, n_cols=2, transom=is_1f, fr=fr_w)
            add_tudor_win_u(mb_tr, mb_gl, uc - hw, uc + hw, -w_wing, -w_wing + WT, za, zb, False, mats, n_cols=2, transom=is_1f, frosted=is_fr, fr=fr_w)

    # Interior cream plaster drywall liners on BOTH walls + floor/ceiling finishes (ZERO raw brick indoors!)
    for zf, zc in ((z_f1, z_f2 - 0.16), (z_f2, z_f3 - 0.16), (z_f3, z_eave - 0.16)):
        add_wall_u(mb_in, -WT - 0.026, -WT - 0.006, u0 + 0.06, u1 - 0.06, zf + GAP, zc - 0.026, mats["drywall"], openings=win_ops_out, fr=fr_w)
        add_wall_u(mb_in, -w_wing + WT + 0.006, -w_wing + WT + 0.026, u0 + 0.06, u1 - 0.06, zf + GAP, zc - 0.026, mats["drywall"], openings=win_ops_in, fr=fr_w)
        mb_in.add_box(u0 + 0.06, u1 - 0.06, -w_wing + WT + 0.03, -WT - 0.03, zf + GAP, zf + 0.015, mats["carpet_warm"] if zf > z_f1 + 0.5 else mats["oak_floor"], fr=fr_w)
        mb_in.add_box(u0 + 0.06, u1 - 0.06, -w_wing + WT + 0.03, -WT - 0.03, zc - 0.022, zc - GAP, mats["ceil_white"], fr=fr_w)

    # 3. Outer End Brick Wall + Full-Width Limestone-Coped Tudor End Parapet Gable!
    u_end = u1 if is_right else u0
    ue0, ue1 = (u_end - WT, u_end) if is_right else (u_end, u_end + WT)
    end_ops = [(-7.4, -5.8, z_f1 + 0.80, z_f1 + 2.85), (-5.0, -3.4, z_f1 + 0.80, z_f1 + 2.85),
               (-7.4, -5.8, z_f2 + 0.82, z_f2 + 2.38), (-5.0, -3.4, z_f2 + 0.82, z_f2 + 2.38),
               (-7.4, -5.8, z_f3 + 0.80, z_f3 + 2.32), (-5.0, -3.4, z_f3 + 0.80, z_f3 + 2.32)]
    add_wall_v(mb_sh, ue0, ue1, -w_wing + WT + GAP, -WT - GAP, z_f1 + 0.084, z_eave, mats["brick_tudor"], openings=end_ops, fr=fr_w)
    for (va, vb, za, zb) in end_ops:
        add_tudor_win_v(mb_tr, mb_gl, va, vb, u_end, ue0 if is_right else ue1, za, zb, is_right, mats, n_cols=2, transom=(za < z_f2), fr=fr_w)
    for zf, zc in ((z_f1, z_f2 - 0.16), (z_f2, z_f3 - 0.16), (z_f3, z_eave - 0.16)):
        ui0, ui1 = (ue0 - 0.026, ue0 - 0.006) if is_right else (ue1 + 0.006, ue1 + 0.026)
        add_wall_v(mb_in, ui0, ui1, -w_wing + WT + 0.03, -WT - 0.03, zf + GAP, zc - 0.026, mats["drywall"], openings=end_ops, fr=fr_w)

    # Full-width triangular brick end gable + Indiana limestone coping & stone ball finial!
    vm = -w_wing * 0.5
    if end_gable:
        guv = ((0, 0), (w_wing * 0.5, 0), (w_wing * 0.25, (z_ridge - z_eave) * 0.5))
        if is_right:
            mb_sh.add_tri((u_end, -w_wing, z_eave + GAP), (u_end, 0.0, z_eave + GAP), (u_end, vm, z_ridge + 0.25), mats["brick_tudor"], uvs=guv, fr=fr_w)
            mb_sh.add_tri((ue0, 0.0, z_eave + GAP), (ue0, -w_wing, z_eave + GAP), (ue0, vm, z_ridge + 0.25), mats["brick_tudor"], uvs=guv, fr=fr_w)
        else:
            mb_sh.add_tri((u_end, 0.0, z_eave + GAP), (u_end, -w_wing, z_eave + GAP), (u_end, vm, z_ridge + 0.25), mats["brick_tudor"], uvs=guv, fr=fr_w)
            mb_sh.add_tri((ue1, -w_wing, z_eave + GAP), (ue1, 0.0, z_eave + GAP), (ue1, vm, z_ridge + 0.25), mats["brick_tudor"], uvs=guv, fr=fr_w)
        # Limestone gable rake coping & attic slit louver + top stone finial
        mb_tr.add_beam((u_end, -w_wing - 0.08, z_eave + 0.14), (u_end, vm - 0.14, z_ridge + 0.26), 0.26, 0.18, mats["limestone"], fr=fr_w)
        mb_tr.add_beam((u_end, +0.08, z_eave + 0.14), (u_end, vm + 0.14, z_ridge + 0.26), 0.26, 0.18, mats["limestone"], fr=fr_w)
        mb_tr.add_cyl_z(u_end, vm, z_ridge + 0.28, z_ridge + 0.72, 0.14, mats["limestone"], segs=10, r_top=0.08, fr=fr_w)
        lu0, lu1 = (u_end + 0.008, u_end + 0.06) if is_right else (u_end - 0.06, u_end - 0.008)
        mb_tr.add_box(lu0, lu1, vm - 0.45, vm + 0.45, z_eave + 2.2, z_eave + 3.4, mats["limestone"], fr=fr_w)
        mb_tr.add_box(lu0 + (0.054 if is_right else -0.015), lu1 + (0.015 if is_right else -0.054), vm - 0.34, vm + 0.34, z_eave + 2.32, z_eave + 3.28, mats["bronze_frame"], fr=fr_w)

    # 4. Steep Charcoal-Brown Slate Wing Roof Slopes (exact miter from u0..u1!) + Eave Copper Gutters
    z_eo = z_eave - 0.06
    du_r = (u1 - u0) * 0.5; sl_len = math.hypot(w_wing * 0.5 + 0.35, z_ridge - z_eo) * 0.5
    ruv = ((0, 0), (du_r, 0), (du_r, sl_len), (0, sl_len))
    mb_rf.add_quad((u0, +0.32, z_eo), (u1, +0.32, z_eo), (u1, vm, z_ridge), (u0, vm, z_ridge), mats["slate_roof"], uvs=ruv, fr=fr_w)
    mb_rf.add_quad((u1, -w_wing - 0.32, z_eo), (u0, -w_wing - 0.32, z_eo), (u0, vm, z_ridge), (u1, vm, z_ridge), mats["slate_roof"], uvs=ruv, fr=fr_w)
    mb_tr.add_box(u0, u1, +0.16, +0.34, z_eo - 0.14, z_eo + 0.02, mats["copper_pat"], fr=fr_w)
    mb_tr.add_box(u0, u1, -w_wing - 0.34, -w_wing - 0.16, z_eo - 0.14, z_eo + 0.02, mats["copper_pat"], fr=fr_w)

    # 5. Rhythmic Pointed Limestone-Coped Tudor 3F Wall-Gables (sv_01, sv_04, sv_07!) & Courtyard Pitched Slate Dormers!
    for idx_g in range(0, len(bay_centers), 2):
        gc = bay_centers[idx_g]
        gw = 2.65; gz0 = z_eave + 0.04; gz1 = z_eave + 2.55
        # Pointed brick wall-gable cresting above eave on Outer facade w/ limestone coping + pitched slate gable roof!
        mb_sh.add_tri((gc - gw * 0.5, +0.02, gz0), (gc + gw * 0.5, +0.02, gz0), (gc, +0.02, gz1), mats["brick_tudor"],
                      uvs=((0, 0), (gw * 0.5, 0), (gw * 0.25, (gz1 - gz0) * 0.5)), fr=fr_w)
        mb_tr.add_beam((gc - gw * 0.5 - 0.06, +0.06, gz0 + 0.04), (gc - 0.08, +0.06, gz1 + 0.04), 0.16, 0.14, mats["limestone"], fr=fr_w)
        mb_tr.add_beam((gc + gw * 0.5 + 0.06, +0.06, gz0 + 0.04), (gc + 0.08, +0.06, gz1 + 0.04), 0.16, 0.14, mats["limestone"], fr=fr_w)
        mb_rf.add_quad((gc - gw * 0.5, +0.04, gz0), (gc - gw * 0.5, -2.40, gz0 + 0.12), (gc, -2.40, gz1), (gc, +0.04, gz1), mats["slate_roof"], fr=fr_w)
        mb_rf.add_quad((gc + gw * 0.5, -2.40, gz0 + 0.12), (gc + gw * 0.5, +0.04, gz0), (gc, +0.04, gz1), (gc, -2.40, gz1), mats["slate_roof"], fr=fr_w)
    # 2 Pitched Slate Roof Dormers on Courtyard roof slope (cleanly above main roof slope plane — 0 glazing overlap!)
    for idx_d in (1, max(1, len(bay_centers) - 2)):
        dc = bay_centers[idx_d]
        dv0, dv1 = -w_wing + 0.72, -w_wing + 2.55; dz0, dz1 = z_eave + 1.98, z_eave + 3.22; dzp = dz1 + 0.65
        mb_tr.add_box(dc - 0.82, dc - 0.72, dv0, dv1, dz0, dz1, mats["limestone"], fr=fr_w)
        mb_tr.add_box(dc + 0.72, dc + 0.82, dv0, dv1, dz0, dz1, mats["limestone"], fr=fr_w)
        mb_tr.add_box(dc - 0.716, dc + 0.716, dv0, dv0 + 0.12, dz0, dz0 + 0.14, mats["limestone"], fr=fr_w)
        mb_tr.add_box(dc - 0.716, dc + 0.716, dv0, dv0 + 0.12, dz1 - 0.12, dz1, mats["limestone"], fr=fr_w)
        mb_tr.add_box(dc - 0.025, dc + 0.025, dv0 + 0.03, dv0 + 0.09, dz0 + 0.144, dz1 - 0.124, mats["bronze_frame"], fr=fr_w)
        for xa, xb in ((dc - 0.71, dc - 0.03), (dc + 0.03, dc + 0.71)):
            mb_gl.add_quad((xa, dv0 + 0.06, dz0 + 0.15), (xb, dv0 + 0.06, dz0 + 0.15),
                           (xb, dv0 + 0.06, dz1 - 0.13), (xa, dv0 + 0.06, dz1 - 0.13), mats["glass"], fr=fr_w)
        mb_rf.add_quad((dc - 0.90, dv1, dz1 + 0.02), (dc - 0.90, dv0 - 0.08, dz1 + 0.02), (dc, dv0 - 0.08, dzp), (dc, dv1, dzp), mats["slate_roof"], fr=fr_w)
        mb_rf.add_quad((dc + 0.90, dv0 - 0.08, dz1 + 0.02), (dc + 0.90, dv1, dz1 + 0.02), (dc, dv1, dzp), (dc, dv0 - 0.08, dzp), mats["slate_roof"], fr=fr_w)

    # 6. Optional 1-Story Projecting Polygonal Limestone Bay Window w/ Copper Roof + Tall Brick Tudor Chimney!
    if add_bay_win and len(bay_centers) >= 2:
        bc = bay_centers[1]
        mb_tr.add_box(bc - 1.55, bc + 1.55, +0.02, +1.05, 0.0, z_f1 + 0.78, mats["limestone"], fr=fr_w)
        mb_tr.add_box(bc - 1.55, bc + 1.55, +0.02, +1.05, z_f1 + 2.86, z_f1 + 3.22, mats["limestone"], fr=fr_w)
        mb_tr.add_box(bc - 1.62, bc + 1.62, +0.02, +1.12, z_f1 + 3.224, z_f1 + 3.42, mats["copper_pat"], fr=fr_w)
        for bx in (bc - 1.50, bc - 0.50, bc + 0.50, bc + 1.50):
            mb_tr.add_box(bx - 0.05, bx + 0.05, +0.94, +1.05, z_f1 + 0.784, z_f1 + 2.856, mats["limestone"], fr=fr_w)
    if add_chimney:
        ch_u = 0.5 * (u0 + u1)
        mb_rf.add_box(ch_u - 0.95, ch_u + 0.95, vm - 0.65, vm + 0.65, z_eave + 3.2, z_ridge + 1.10, mats["brick_tudor"], fr=fr_w)
        mb_rf.add_box(ch_u - 1.04, ch_u + 1.04, vm - 0.74, vm + 0.74, z_ridge + 1.104, z_ridge + 1.28, mats["limestone"], fr=fr_w)
        for cu in (ch_u - 0.42, ch_u + 0.42):
            mb_rf.add_cyl_z(cu, vm, z_ridge + 1.284, z_ridge + 1.56, 0.14, mats["limestone"], segs=10, fr=fr_w)


def build_chevron_hall(mb_sh, mb_tr, mb_gl, mb_rf, mb_in, fr_hall: Frame, cfg: dict, mats):
    """Build a complete Walter Scholer Tudor-Revival Chevron Residence Hall (Warren, Wood, or Vawter!)."""
    w_wing = 11.27
    z_f1, z_f2, z_f3 = cfg["z_f1"], cfg["z_f2"], cfg["z_f3"]
    z_eave, z_ridge, z_gable = cfg["z_eave"], cfg["z_ridge"], cfg["z_gable"]
    L_left, L_right = cfg["L_left"], cfg["L_right"]
    portal_on_courtyard = cfg.get("portal_on_courtyard", False)  # True for Wood (grand East 3-story limestone oriel!)

    # =========================================================================
    # 1. CENTRAL CORE BLOCK (Cleanly bounded by u in [-6.5, +6.5] front & ±45° miter planes!)
    # =========================================================================
    # Core 6-point hexagonal polygon matching exact Walter Scholer central lobby hub!
    core_poly = [(-6.50, 0.0), (-11.22, -4.72), (-3.25, -12.69), (-2.88, -13.32),
                 (+2.88, -13.32), (+3.25, -12.69), (+11.22, -4.72), (+6.50, 0.0)]
    mb_sh.add_prism(core_poly, 0.0, z_f1, mats["brick_tudor"], fr=fr_hall)
    mb_tr.add_box(-6.55, +6.55, -0.05, +0.06, z_f1 - 0.06, z_f1 + 0.08, mats["limestone"], fr=fr_hall)
    mb_tr.add_box(-3.00, +3.00, -13.37, -13.26, z_f1 - 0.06, z_f1 + 0.08, mats["limestone"], fr=fr_hall)
    # Interior central floor slabs (L2 split cleanly around Grand Stairwell u=[+1.45,+6.35], v=[-10.55,-8.70]!)
    core_in = [(-6.10, -0.36), (-10.65, -4.72), (-3.05, -12.35), (-2.65, -12.92),
               (+2.65, -12.92), (+3.05, -12.35), (+10.65, -4.72), (+6.10, -0.36)]
    # Split 2F core floor into 3 non-overlapping polygons around the oak staircase shaft (u in [+1.50, +6.30], v in [-10.50, -8.70])!
    core_f2_parts = [
        [(-6.10, -0.36), (-10.65, -4.72), (-3.05, -12.35), (-2.65, -12.92), (+1.48, -12.92), (+1.48, -0.36)],
        [(+1.50, -0.36), (+1.50, -8.68), (+6.70, -8.68), (+10.65, -4.72), (+6.10, -0.36)],
        [(+1.50, -12.92), (+2.65, -12.92), (+3.05, -12.35), (+4.85, -10.52), (+1.50, -10.52)],
    ]
    for p2 in core_f2_parts:
        mb_sh.add_prism(p2, z_f2 - 0.16, z_f2, mats["concrete"], fr=fr_hall)
        mb_in.add_prism(p2, z_f2 + GAP, z_f2 + 0.015, mats["oak_floor"], fr=fr_hall)
        mb_in.add_prism(p2, z_f2 - 0.182, z_f2 - 0.165, mats["ceil_white"], fr=fr_hall)
    for zf in (z_f3, z_eave):
        mb_sh.add_prism(core_in, zf - 0.16, zf, mats["concrete"], fr=fr_hall)
    mb_in.add_prism(core_in, z_f1 + GAP, z_f1 + 0.015, mats["lobby_tile"], fr=fr_hall)
    mb_in.add_prism(core_in, z_f3 - 0.182, z_f3 - 0.165, mats["ceil_white"], fr=fr_hall)
    mb_in.add_prism(core_in, z_f3 + GAP, z_f3 + 0.015, mats["carpet_warm"], fr=fr_hall)
    mb_in.add_prism(core_in, z_eave - 0.182, z_eave - 0.165, mats["ceil_white"], fr=fr_hall)

    # Outer Front Wall (v in [-WT, 0], u in [-6.50, +6.50]) — Main Portal for Warren/Vawter, West Tudor Gable for Wood!
    if not portal_on_courtyard:
        p_door = (-1.15, +1.15, z_f1, z_f1 + 2.85)
        f_wins = [(-5.4, -3.6, z_f1 + 0.80, z_f1 + 2.85), (+3.6, +5.4, z_f1 + 0.80, z_f1 + 2.85),
                  (-5.4, -3.6, z_f2 + 0.82, z_f2 + 2.38), (-1.55, +1.55, z_f2 + 0.82, z_f2 + 2.45), (+3.6, +5.4, z_f2 + 0.82, z_f2 + 2.38),
                  (-5.4, -3.6, z_f3 + 0.80, z_f3 + 2.32), (-1.55, +1.55, z_f3 + 0.80, z_f3 + 2.40), (+3.6, +5.4, z_f3 + 0.80, z_f3 + 2.32)]
        add_wall_u(mb_sh, -WT, 0.0, -6.50, +6.50, z_f1 + 0.084, z_eave, mats["brick_tudor"], openings=[p_door] + f_wins, fr=fr_hall)
        for zf, zc in ((z_f1, z_f2 - 0.16), (z_f2, z_f3 - 0.16), (z_f3, z_eave - 0.16)):
            add_wall_u(mb_in, -WT - 0.026, -WT - 0.006, -6.10, +6.10, zf + GAP, zc - 0.026, mats["drywall"], openings=[p_door] + f_wins, fr=fr_hall)
        for (u0, u1, za, zb) in f_wins:
            if abs(u0 + 1.55) < 0.05: continue  # Oriel windows glazed on projecting 3-sided bay!
            add_tudor_win_u(mb_tr, mb_gl, u0, u1, 0.0, -WT, za, zb, True, mats, n_cols=2, transom=(za < z_f2), fr=fr_hall)
        # Carved Indiana Limestone Tudor-Arched Portal + Dark Oak Door + Hanging Verdigris Lantern + Bronze Plaque!
        mb_tr.add_box(-1.62, -1.15, +0.006, +0.26, z_f1, z_f1 + 3.05, mats["limestone"], fr=fr_hall)
        mb_tr.add_box(+1.15, +1.62, +0.006, +0.26, z_f1, z_f1 + 3.05, mats["limestone"], fr=fr_hall)
        mb_tr.add_box(-1.68, +1.68, +0.006, +0.30, z_f1 + 3.054, z_f1 + 3.55, mats["limestone"], fr=fr_hall)
        mb_tr.add_box(-1.12, +1.12, -0.22, -0.08, z_f1 + 0.018, z_f1 + 2.84, mats["door_oak_dk"], fr=fr_hall)
        mb_tr.add_box(-0.04, +0.04, -0.075, -0.04, z_f1 + 1.05, z_f1 + 1.50, mats["brass"], fr=fr_hall)
        mb_tr.add_box(+1.75, +2.02, +0.06, +0.30, z_f1 + 2.35, z_f1 + 2.82, mats["copper_pat"], fr=fr_hall)  # Gothic lantern
        mb_tr.add_box(+1.80, +1.97, +0.10, +0.26, z_f1 + 2.42, z_f1 + 2.74, mats["led_warm"], fr=fr_hall)
        mb_tr.add_quad((-2.95, +0.02, z_f1 + 1.55), (-1.85, +0.02, z_f1 + 1.55),
                       (-1.85, +0.02, z_f1 + 2.15), (-2.95, +0.02, z_f1 + 2.15), mats[cfg["plaque_key"]],
                       uvs=((1, 0), (0, 0), (0, 1), (1, 1)), fr=fr_hall)
        # Iconic 2-Story Cantilevered 3-Sided Indiana Limestone Oriel Bay (F02–F03, sv_01 & sv_04!)
        mb_tr.add_box(-1.95, +1.95, +0.01, +0.85, z_f2 - 0.35, z_f2 + 0.05, mats["limestone"], fr=fr_hall)  # Stepped corbel
        mb_tr.add_box(-2.15, +2.15, +0.01, +1.25, z_f2 + 0.054, z_f2 + 0.80, mats["limestone"], fr=fr_hall)
        mb_tr.add_box(-2.15, +2.15, +0.01, +1.25, z_f2 + 2.46, z_f3 + 0.78, mats["limestone"], fr=fr_hall)  # Carved spandrel!
        mb_tr.add_box(-2.18, +2.18, +0.01, +1.28, z_f3 + 2.42, z_eave + 0.25, mats["limestone"], fr=fr_hall) # Crenellated parapet!
        for za, zb in ((z_f2 + 0.804, z_f2 + 2.456), (z_f3 + 0.784, z_f3 + 2.416)):
            for ox in (-2.12, -1.05, +1.05, +2.12):
                mb_tr.add_box(ox - 0.10, ox + 0.10, +1.10, +1.25, za, zb, mats["limestone"], fr=fr_hall)
            mb_tr.add_box(-2.15, -1.98, +0.02, +1.09, za, zb, mats["limestone"], fr=fr_hall)
            mb_tr.add_box(+1.98, +2.15, +0.02, +1.09, za, zb, mats["limestone"], fr=fr_hall)
            for ua, ub in ((-0.94, -0.04), (+0.04, +0.94)):
                mb_gl.add_quad((ub, +1.18, za + 0.02), (ua, +1.18, za + 0.02), (ua, +1.18, zb - 0.02), (ub, +1.18, zb - 0.02), mats["glass"], fr=fr_hall)
            for ua, ub in ((-1.96, -1.16), (+1.16, +1.96)):
                mb_gl.add_quad((ub, +1.18, za + 0.02), (ua, +1.18, za + 0.02), (ua, +1.18, zb - 0.02), (ub, +1.18, zb - 0.02), mats["glass"], fr=fr_hall)
        # Stepped Limestone Front Entry Stairs + Black Wrought-Iron Railings (sv_01, sv_04!)
        for s in range(6):
            zs_top = z_f1 - s * (z_f1 / 6.0)
            mb_tr.add_box(-2.10, +2.10, +0.06 + s * 0.42, +0.06 + (s + 1) * 0.42, 0.0, zs_top, mats["limestone"], fr=fr_hall)
        for ru in (-1.96, +1.96):
            mb_tr.add_cyl_z(ru, +0.25, z_f1 + GAP, z_f1 + 0.90, 0.022, mats["iron_black"], segs=8, fr=fr_hall)
            mb_tr.add_cyl_z(ru, +2.42, 0.22, 1.08, 0.022, mats["iron_black"], segs=8, fr=fr_hall)
            mb_tr.add_beam((ru, +0.25, z_f1 + 0.92), (ru, +2.42, 1.10), 0.044, 0.038, mats["iron_black"], fr=fr_hall)
        # Crow-Stepped Indiana Limestone-Coped Central Gable (18.77 m / 19.48 m LiDAR apex!) + Gothic Attic Louver!
        mb_sh.add_tri((-6.50, 0.0, z_eave + GAP), (+6.50, 0.0, z_eave + GAP), (0.0, 0.0, z_gable), mats["brick_tudor"],
                      uvs=((0, 0), (6.5, 0), (3.25, (z_gable - z_eave) * 0.5)), fr=fr_hall)
        mb_tr.add_box(-0.55, +0.55, +0.01, +0.10, z_eave + 2.40, z_eave + 4.10, mats["limestone"], fr=fr_hall)
        mb_tr.add_box(-0.38, +0.38, +0.08, +0.13, z_eave + 2.56, z_eave + 3.94, mats["bronze_frame"], fr=fr_hall)
        for k in range(5):
            frac = k / 5.0; xu = 6.50 * (1.0 - frac); zs = z_eave + frac * (z_gable - z_eave)
            mb_tr.add_box(-xu - 0.10, -xu + 0.90, -0.10, +0.14, zs, zs + 0.24, mats["limestone"], fr=fr_hall)
            mb_tr.add_box(+xu - 0.90, +xu + 0.10, -0.10, +0.14, zs, zs + 0.24, mats["limestone"], fr=fr_hall)
        mb_tr.add_cyl_z(0.0, +0.02, z_gable, z_gable + 0.55, 0.15, mats["limestone"], segs=10, r_top=0.08, fr=fr_hall)
    else:
        # WOOD HALL West Outer Face (v=0, facing West in sv_07!) — Full-Height Pointed Brick & Limestone Gable + Tall 1F Parlor Windows!
        f_wins = [(-5.0, -3.2, z_f1 + 0.80, z_f1 + 2.85), (-1.4, +1.4, z_f1 + 0.80, z_f1 + 2.85), (+3.2, +5.0, z_f1 + 0.80, z_f1 + 2.85),
                  (-5.0, -3.2, z_f2 + 0.82, z_f2 + 2.38), (-1.2, +1.2, z_f2 + 0.82, z_f2 + 2.38), (+3.2, +5.0, z_f2 + 0.82, z_f2 + 2.38),
                  (-5.0, -3.2, z_f3 + 0.80, z_f3 + 2.32), (-1.2, +1.2, z_f3 + 0.80, z_f3 + 2.32), (+3.2, +5.0, z_f3 + 0.80, z_f3 + 2.32)]
        add_wall_u(mb_sh, -WT, 0.0, -6.50, +6.50, z_f1 + 0.084, z_eave, mats["brick_tudor"], openings=f_wins, fr=fr_hall)
        for zf, zc in ((z_f1, z_f2 - 0.16), (z_f2, z_f3 - 0.16), (z_f3, z_eave - 0.16)):
            add_wall_u(mb_in, -WT - 0.026, -WT - 0.006, -6.10, +6.10, zf + GAP, zc - 0.026, mats["drywall"], openings=f_wins, fr=fr_hall)
        for (u0, u1, za, zb) in f_wins:
            add_tudor_win_u(mb_tr, mb_gl, u0, u1, 0.0, -WT, za, zb, True, mats, n_cols=(3 if (u1 - u0) > 2.2 else 2), transom=(za < z_f2), fr=fr_hall)
        mb_sh.add_tri((-6.50, 0.0, z_eave + GAP), (+6.50, 0.0, z_eave + GAP), (0.0, 0.0, z_gable), mats["brick_tudor"],
                      uvs=((0, 0), (6.5, 0), (3.25, (z_gable - z_eave) * 0.5)), fr=fr_hall)
        mb_tr.add_box(-0.55, +0.55, +0.01, +0.10, z_eave + 2.40, z_eave + 4.10, mats["limestone"], fr=fr_hall)
        mb_tr.add_box(-0.38, +0.38, +0.08, +0.13, z_eave + 2.56, z_eave + 3.94, mats["bronze_frame"], fr=fr_hall)
        mb_tr.add_beam((-6.55, +0.06, z_eave + 0.12), (-0.12, +0.06, z_gable + 0.04), 0.24, 0.18, mats["limestone"], fr=fr_hall)
        mb_tr.add_beam((+6.55, +0.06, z_eave + 0.12), (+0.12, +0.06, z_gable + 0.04), 0.24, 0.18, mats["limestone"], fr=fr_hall)
        mb_tr.add_cyl_z(0.0, +0.04, z_gable + 0.04, z_gable + 0.55, 0.15, mats["limestone"], segs=10, r_top=0.08, fr=fr_hall)

    # Inner Courtyard Central Wall (v in [-13.32, -13.32+WT], u in [-3.45, +3.45]) + Sealed Corner Piers (0 sky slits!)
    c_door = (-1.10, +1.10, z_f1, z_f1 + 2.85)
    c_wins = [(-1.80, +1.80, z_f2 + 0.82, z_f2 + 2.42), (-1.80, +1.80, z_f3 + 0.80, z_f3 + 2.38)]
    add_wall_u(mb_sh, -13.32, -13.32 + WT, -3.45, +3.45, z_f1 + 0.084, z_eave, mats["brick_tudor"], openings=[c_door] + c_wins, fr=fr_hall)
    # Watertight brick + interior cream-plaster corner piers sealing core-to-wing courtyard joints at (±3.25, -12.69)!
    for sgn in (-1, +1):
        u_a, u_b = (2.85, 3.65) if sgn > 0 else (-3.65, -2.85)
        mb_sh.add_box(u_a, u_b, -13.32, -12.50, z_f1, z_eave, mats["brick_tudor"], fr=fr_hall)
        di_a, di_b = (2.78, 3.35) if sgn > 0 else (-3.35, -2.78)
        for zf, zc in ((z_f1, z_f2 - 0.16), (z_f2, z_f3 - 0.16), (z_f3, z_eave - 0.16)):
            mb_in.add_box(di_a, di_b, -12.98, -12.42, zf + GAP, zc - 0.026, mats["drywall"], fr=fr_hall)
    for zf, zc in ((z_f1, z_f2 - 0.16), (z_f2, z_f3 - 0.16), (z_f3, z_eave - 0.16)):
        add_wall_u(mb_in, -13.32 + WT + 0.006, -13.32 + WT + 0.026, -3.15, +3.15, zf + GAP, zc - 0.026, mats["drywall"], openings=[c_door] + c_wins, fr=fr_hall)
    if portal_on_courtyard:
        # 3-STORY FULL-HEIGHT INDIANA LIMESTONE BAY PAVILION + TUDOR ARCHED PORTAL (purdue_housing_windsor_hero.jpg!)
        mb_tr.add_box(-2.55, -1.12, -14.70, -13.325, 0.0, z_f2 + 0.78, mats["limestone"], fr=fr_hall)
        mb_tr.add_box(+1.12, +2.55, -14.70, -13.325, 0.0, z_f2 + 0.78, mats["limestone"], fr=fr_hall)
        mb_tr.add_box(-2.55, +2.55, -14.70, -13.325, z_f1 + 2.86, z_f2 + 0.78, mats["limestone"], fr=fr_hall)
        mb_tr.add_box(-2.55, +2.55, -14.70, -13.325, z_f2 + 2.44, z_f3 + 0.76, mats["limestone"], fr=fr_hall)
        mb_tr.add_box(-2.62, +2.62, -14.74, -13.325, z_f3 + 2.40, z_eave + 0.35, mats["limestone"], fr=fr_hall)
        mb_tr.add_box(-1.10, +1.10, -13.45, -13.34, z_f1 + 0.018, z_f1 + 2.84, mats["door_oak_dk"], fr=fr_hall)
        mb_tr.add_box(-1.95, -1.72, -14.90, -14.71, z_f1 + 2.20, z_f1 + 2.68, mats["copper_pat"], fr=fr_hall)
        mb_tr.add_box(+1.72, +1.95, -14.90, -14.71, z_f1 + 2.20, z_f1 + 2.68, mats["copper_pat"], fr=fr_hall)
        mb_tr.add_quad((+1.40, -14.72, z_f1 + 1.35), (+2.42, -14.72, z_f1 + 1.35),
                       (+2.42, -14.72, z_f1 + 1.92), (+1.40, -14.72, z_f1 + 1.92), mats[cfg["plaque_key"]], fr=fr_hall)
        for za, zb in ((z_f2 + 0.784, z_f2 + 2.436), (z_f3 + 0.764, z_f3 + 2.396)):
            for ox in (-2.46, -1.25, +1.25, +2.46):
                mb_tr.add_box(ox - 0.11, ox + 0.11, -14.70, -14.52, za, zb, mats["limestone"], fr=fr_hall)
            mb_tr.add_box(-2.55, -2.35, -14.51, -13.33, za, zb, mats["limestone"], fr=fr_hall)
            mb_tr.add_box(+2.35, +2.55, -14.51, -13.33, za, zb, mats["limestone"], fr=fr_hall)
            for ua, ub in ((-1.12, -0.04), (+0.04, +1.12), (-2.30, -1.38), (+1.38, +2.30)):
                mb_gl.add_quad((ua, -14.60, za + 0.02), (ub, -14.60, za + 0.02), (ub, -14.60, zb - 0.02), (ua, -14.60, zb - 0.02), mats["glass"], fr=fr_hall)
        for s in range(5):
            mb_tr.add_box(-2.30, +2.30, -14.72 - (s + 1) * 0.36, -14.72 - s * 0.36, 0.0, z_f1 - s * (z_f1 / 5.0), mats["limestone"], fr=fr_hall)
        # Grand Central Courtyard Brick & Limestone Gable rising above 3-story limestone oriel (purdue_housing_windsor_hero.jpg!)
        mb_sh.add_tri((-4.20, -13.32, z_eave + GAP), (+4.20, -13.32, z_eave + GAP), (0.0, -13.32, z_gable), mats["brick_tudor"],
                      uvs=((0, 0), (4.2, 0), (2.1, (z_gable - z_eave) * 0.5)), fr=fr_hall)
        mb_tr.add_box(-0.50, +0.50, -13.42, -13.33, z_eave + 2.30, z_eave + 3.90, mats["limestone"], fr=fr_hall)
        mb_tr.add_box(-0.34, +0.34, -13.45, -13.40, z_eave + 2.46, z_eave + 3.74, mats["bronze_frame"], fr=fr_hall)
        mb_tr.add_beam((-4.25, -13.38, z_eave + 0.12), (-0.12, -13.38, z_gable + 0.04), 0.24, 0.18, mats["limestone"], fr=fr_hall)
        mb_tr.add_beam((+4.25, -13.38, z_eave + 0.12), (+0.12, -13.38, z_gable + 0.04), 0.24, 0.18, mats["limestone"], fr=fr_hall)
        mb_tr.add_cyl_z(0.0, -13.36, z_gable + 0.04, z_gable + 0.55, 0.15, mats["limestone"], segs=10, r_top=0.08, fr=fr_hall)
    else:
        mb_tr.add_box(-1.10, +1.10, -13.26, -13.12, z_f1 + 0.018, z_f1 + 2.84, mats["door_oak_dk"], fr=fr_hall)
        for (u0, u1, za, zb) in c_wins:
            add_tudor_win_u(mb_tr, mb_gl, u0, u1, -13.32, -13.32 + WT, za, zb, False, mats, n_cols=3, fr=fr_hall)
        mb_sh.add_tri((-3.20, -13.32, z_eave + GAP), (+3.20, -13.32, z_eave + GAP), (0.0, -13.32, z_ridge - 0.60), mats["brick_tudor"],
                      uvs=((0, 0), (3.2, 0), (1.6, (z_ridge - z_eave) * 0.5)), fr=fr_hall)

    # Central Core Angled Shoulders (45° links from ±6.50,0 to ±11.22,-4.72) + Cream-Plaster Drywall Liners (0 raw brick indoors!)
    for sgn in (-1, +1):
        fr_sh = fr_hall.child(sgn * 6.50, 0.0, -45.0 * sgn)
        ua, ub = (0.02, 6.66) if sgn > 0 else (-6.66, -0.02)
        sh_ops = ([(2.2, 4.4, z_f1 + 0.80, z_f1 + 2.85), (2.3, 4.3, z_f2 + 0.82, z_f2 + 2.38), (2.3, 4.3, z_f3 + 0.80, z_f3 + 2.32)]
                  if sgn > 0 else
                  [(-4.4, -2.2, z_f1 + 0.80, z_f1 + 2.85), (-4.3, -2.3, z_f2 + 0.82, z_f2 + 2.38), (-4.3, -2.3, z_f3 + 0.80, z_f3 + 2.32)])
        add_wall_u(mb_sh, -WT, 0.0, ua, ub, z_f1 + 0.084, z_eave, mats["brick_tudor"], openings=sh_ops, fr=fr_sh)
        mb_tr.add_box(ua, ub, -0.02, +0.06, z_f1 - 0.06, z_f1 + 0.08, mats["limestone"], fr=fr_sh)
        for zf, zc in ((z_f1, z_f2 - 0.16), (z_f2, z_f3 - 0.16), (z_f3, z_eave - 0.16)):
            add_wall_u(mb_in, -WT - 0.026, -WT - 0.006, ua, ub, zf + GAP, zc - 0.026, mats["drywall"], openings=sh_ops, fr=fr_sh)
            mb_in.add_box(ua, ub, -WT - 0.048, -WT - 0.026, zf + GAP, zf + 0.14, mats["walnut"], fr=fr_sh)
        for za, zb, is_1f in ((z_f1 + 0.80, z_f1 + 2.85, True), (z_f2 + 0.82, z_f2 + 2.38, False), (z_f3 + 0.80, z_f3 + 2.32, False)):
            wa, wb = (2.2, 4.4) if (sgn > 0 and is_1f) else ((2.3, 4.3) if sgn > 0 else ((-4.4, -2.2) if is_1f else (-4.3, -2.3)))
            add_tudor_win_u(mb_tr, mb_gl, wa, wb, 0.0, -WT, za, zb, True, mats, n_cols=2, transom=is_1f, fr=fr_sh)

    # Watertight Central Chevron Slate Roof joining BOTH 45° wing ridge lines cleanly at (±7.23, -8.70)!
    z_eo = z_eave - 0.06
    rL, rC, rR = (-7.23, -8.70, z_ridge), (0.0, -6.66, z_ridge), (+7.23, -8.70, z_ridge)
    # Front horizontal trapezoidal slope + Left/Right angled shoulder slopes + Courtyard inner slopes!
    mb_rf.add_quad((-6.65, +0.32, z_eo), (+6.65, +0.32, z_eo), (+4.50, -6.66, z_ridge), (-4.50, -6.66, z_ridge), mats["slate_roof"], fr=fr_hall)
    mb_rf.add_quad((+6.65, +0.32, z_eo), (+11.45, -4.48, z_eo), rR, (+4.50, -6.66, z_ridge), mats["slate_roof"], fr=fr_hall)
    mb_rf.add_quad((-11.45, -4.48, z_eo), (-6.65, +0.32, z_eo), (-4.50, -6.66, z_ridge), rL, mats["slate_roof"], fr=fr_hall)
    mb_rf.add_quad((+3.10, -13.60, z_eo), (-3.10, -13.60, z_eo), (-4.50, -6.66, z_ridge), (+4.50, -6.66, z_ridge), mats["slate_roof"], fr=fr_hall)
    mb_rf.add_tri((+3.10, -13.60, z_eo), (+4.50, -6.66, z_ridge), rR, mats["slate_roof"], fr=fr_hall)
    mb_rf.add_tri((-3.10, -13.60, z_eo), rL, (-4.50, -6.66, z_ridge), mats["slate_roof"], fr=fr_hall)
    # Central Cross-Gable pitched roof ridges connecting front/courtyard gable peaks back into main ridge!
    mb_rf.add_quad((-6.50, +0.02, z_eave), (-6.50, -6.66, z_eave), (0.0, -6.66, z_gable - 0.15), (0.0, +0.02, z_gable), mats["slate_roof"], fr=fr_hall)
    mb_rf.add_quad((+6.50, -6.66, z_eave), (+6.50, +0.02, z_eave), (0.0, +0.02, z_gable), (0.0, -6.66, z_gable - 0.15), mats["slate_roof"], fr=fr_hall)
    if portal_on_courtyard:
        mb_rf.add_quad((-4.20, -13.34, z_eave), (-4.20, -6.66, z_eave), (0.0, -6.66, z_gable - 0.15), (0.0, -13.34, z_gable), mats["slate_roof"], fr=fr_hall)
        mb_rf.add_quad((+4.20, -6.66, z_eave), (+4.20, -13.34, z_eave), (0.0, -13.34, z_gable), (0.0, -6.66, z_gable - 0.15), mats["slate_roof"], fr=fr_hall)

    # =========================================================================
    # 2. LEFT & RIGHT 45° CHEVRON WINGS (Strictly clear of core miter planes!)
    # =========================================================================
    fr_right = fr_hall.child(+11.22, -4.72, -45.0)
    fr_left  = fr_hall.child(-11.22, -4.72, +45.0)
    _add_wing_section(mb_sh, mb_tr, mb_gl, mb_rf, mb_in, fr_right, +0.02, L_right, w_wing,
                      z_f1, z_f2, z_f3, z_eave, z_ridge, mats, True, n_bays=cfg["n_bays_r"], add_bay_win=True, add_chimney=True)
    _add_wing_section(mb_sh, mb_tr, mb_gl, mb_rf, mb_in, fr_left, -L_left, -0.02, w_wing,
                      z_f1, z_f2, z_f3, z_eave, z_ridge, mats, False, n_bays=cfg["n_bays_l"], add_bay_win=True, add_chimney=True,
                      frosted_2f_in_bay=(1 if portal_on_courtyard else None))

    return {"core": fr_hall, "right": fr_right, "left": fr_left}
