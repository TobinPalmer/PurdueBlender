"""Exterior architecture, standing-seam roof, GIS-verified openings, and site for Rank 167 TREC."""
import math
from trec_core import (
    U_MIN, U_MAX, V_MIN, V_MAX,
    Z_GRADE, Z_L1, Z_BRICK_CAP_BOT, Z_BRICK_TOP,
    Z_CANOPY_BOT, Z_CANOPY_TOP, Z_CLER_BOT, Z_CLER_TOP, Z_EAVE,
    BAY_VS, roof_z, MeshBuilder,
)

W_THK = 0.22
U_EIN, U_WIN = U_MAX - W_THK, U_MIN + W_THK
V_NIN, V_SIN = V_MAX - W_THK, V_MIN + W_THK


def _add_rect_mullion_grid(mb, axis, coord, s0, s1, z0, z1, n_cols, n_rows, mat_frame,
                           depth=0.14, thick=0.065):
    """Build clean non-overlapping perimeter frame + vertical mullions + horizontal transoms."""
    d0, d1 = coord - depth * 0.5, coord + depth * 0.5
    # Perimeter head & sill
    if axis == "v":
        mb.add_box(s0, s1, d0, d1, z0, z0 + thick, mat_frame)
        mb.add_box(s0, s1, d0, d1, z1 - thick, z1, mat_frame)
    else:
        mb.add_box(d0, d1, s0, s1, z0, z0 + thick, mat_frame)
        mb.add_box(d0, d1, s0, s1, z1 - thick, z1, mat_frame)
    # Vertical mullions (strictly between sill top & head bottom -> 0 overlap)
    zv0, zv1 = z0 + thick + 0.002, z1 - thick - 0.002
    col_xs = [s0 + (s1 - s0) * i / n_cols for i in range(n_cols + 1)]
    for i, cx in enumerate(col_xs):
        a = cx if i == 0 else (cx - thick if i == n_cols else cx - thick * 0.5)
        b = a + thick
        if axis == "v":
            mb.add_box(a, b, d0, d1, zv0, zv1, mat_frame)
        else:
            mb.add_box(d0, d1, a, b, zv0, zv1, mat_frame)
    # Horizontal transoms (strictly between adjacent verticals -> 0 overlap)
    for r in range(1, n_rows):
        rz = z0 + (z1 - z0) * r / n_rows
        for i in range(n_cols):
            xa = (col_xs[i] + thick if i == 0 else col_xs[i] + thick * 0.5) + 0.002
            xb = (col_xs[i + 1] - thick if i + 1 == n_cols else col_xs[i + 1] - thick * 0.5) - 0.002
            if xb > xa + 0.01:
                if axis == "v":
                    mb.add_box(xa, xb, d0, d1, rz - thick * 0.45, rz + thick * 0.45, mat_frame)
                else:
                    mb.add_box(d0, d1, xa, xb, rz - thick * 0.45, rz + thick * 0.45, mat_frame)


def _add_louver(mb, axis, face_coord, outward_sign, s0, s1, z0, z1, mats):
    """Recessed aluminum-framed louvered HVAC grille with real 3D horizontal louver blades."""
    f = 0.06
    c0 = face_coord + outward_sign * 0.012
    c1 = face_coord + outward_sign * 0.065
    lo, hi = min(c0, c1), max(c0, c1)
    bl0 = face_coord + outward_sign * 0.022
    bl1 = face_coord + outward_sign * 0.036
    sl0 = face_coord + outward_sign * 0.044
    sl1 = face_coord + outward_sign * 0.062
    n_slats = max(3, int((z1 - z0 - 2 * f) / 0.11))
    if axis == "v":
        mb.add_box(s0, s1, lo, hi, z0, z0 + f, mats["alum_silver"])
        mb.add_box(s0, s1, lo, hi, z1 - f, z1, mats["alum_silver"])
        mb.add_box(s0, s0 + f, lo, hi, z0 + f + 0.002, z1 - f - 0.002, mats["alum_silver"])
        mb.add_box(s1 - f, s1, lo, hi, z0 + f + 0.002, z1 - f - 0.002, mats["alum_silver"])
        mb.add_box(s0 + f + 0.003, s1 - f - 0.003, min(bl0, bl1), max(bl0, bl1),
                   z0 + f + 0.003, z1 - f - 0.003, mats["metal_dark"])
        for i in range(n_slats):
            sz = z0 + f + 0.035 + (z1 - z0 - 2 * f - 0.07) * i / max(1, n_slats - 1)
            mb.add_box(s0 + f + 0.004, s1 - f - 0.004, min(sl0, sl1), max(sl0, sl1),
                       sz - 0.016, sz + 0.016, mats["alum_silver"])
    else:
        mb.add_box(lo, hi, s0, s1, z0, z0 + f, mats["alum_silver"])
        mb.add_box(lo, hi, s0, s1, z1 - f, z1, mats["alum_silver"])
        mb.add_box(lo, hi, s0, s0 + f, z0 + f + 0.002, z1 - f - 0.002, mats["alum_silver"])
        mb.add_box(lo, hi, s1 - f, s1, z0 + f + 0.002, z1 - f - 0.002, mats["alum_silver"])
        mb.add_box(min(bl0, bl1), max(bl0, bl1), s0 + f + 0.003, s1 - f - 0.003,
                   z0 + f + 0.003, z1 - f - 0.003, mats["metal_dark"])
        for i in range(n_slats):
            sz = z0 + f + 0.035 + (z1 - z0 - 2 * f - 0.07) * i / max(1, n_slats - 1)
            mb.add_box(min(sl0, sl1), max(sl0, sl1), s0 + f + 0.004, s1 - f - 0.004,
                       sz - 0.016, sz + 0.016, mats["alum_silver"])


def _add_service_door(mb, axis, face_coord, outward_sign, s0, s1, z0, z1, mats, double=False, door_mat=None):
    """Exterior hollow-metal service/exit door with crisp frame, leaf reveal, push bar, and sconce."""
    dmat = door_mat or mats["door_maroon"]
    f = 0.06
    c_in = face_coord - outward_sign * 0.06
    c_out = face_coord + outward_sign * 0.03
    lo, hi = min(c_in, c_out), max(c_in, c_out)
    dl0 = face_coord - outward_sign * 0.02
    dl1 = face_coord + outward_sign * 0.015
    dlo, dhi = min(dl0, dl1), max(dl0, dl1)
    h_off = face_coord + outward_sign * 0.045
    if axis == "v":
        mb.add_box(s0, s1, lo, hi, z1 - f, z1, mats["metal_dark"])
        mb.add_box(s0, s0 + f, lo, hi, z0, z1 - f - 0.002, mats["metal_dark"])
        mb.add_box(s1 - f, s1, lo, hi, z0, z1 - f - 0.002, mats["metal_dark"])
        if double:
            sm = 0.5 * (s0 + s1)
            mb.add_box(s0 + f + 0.004, sm - 0.006, dlo, dhi, z0 + 0.01, z1 - f - 0.004, dmat)
            mb.add_box(sm + 0.006, s1 - f - 0.004, dlo, dhi, z0 + 0.01, z1 - f - 0.004, dmat)
            mb.add_box(sm - 0.09, sm - 0.04, min(h_off, h_off + outward_sign * 0.02),
                       max(h_off, h_off + outward_sign * 0.02), z0 + 0.95, z0 + 1.18, mats["stainless"])
            mb.add_box(sm + 0.04, sm + 0.09, min(h_off, h_off + outward_sign * 0.02),
                       max(h_off, h_off + outward_sign * 0.02), z0 + 0.95, z0 + 1.18, mats["stainless"])
        else:
            mb.add_box(s0 + f + 0.004, s1 - f - 0.004, dlo, dhi, z0 + 0.01, z1 - f - 0.004, dmat)
            mb.add_box(s1 - f - 0.14, s1 - f - 0.09, min(h_off, h_off + outward_sign * 0.02),
                       max(h_off, h_off + outward_sign * 0.02), z0 + 0.96, z0 + 1.16, mats["stainless"])
    else:
        mb.add_box(lo, hi, s0, s1, z1 - f, z1, mats["metal_dark"])
        mb.add_box(lo, hi, s0, s0 + f, z0, z1 - f - 0.002, mats["metal_dark"])
        mb.add_box(lo, hi, s1 - f, s1, z0, z1 - f - 0.002, mats["metal_dark"])
        if double:
            sm = 0.5 * (s0 + s1)
            mb.add_box(dlo, dhi, s0 + f + 0.004, sm - 0.006, z0 + 0.01, z1 - f - 0.004, dmat)
            mb.add_box(dlo, dhi, sm + 0.006, s1 - f - 0.004, z0 + 0.01, z1 - f - 0.004, dmat)
            mb.add_box(min(h_off, h_off + outward_sign * 0.02), max(h_off, h_off + outward_sign * 0.02),
                       sm - 0.09, sm - 0.04, z0 + 0.95, z0 + 1.18, mats["stainless"])
            mb.add_box(min(h_off, h_off + outward_sign * 0.02), max(h_off, h_off + outward_sign * 0.02),
                       sm + 0.04, sm + 0.09, z0 + 0.95, z0 + 1.18, mats["stainless"])
        else:
            mb.add_box(dlo, dhi, s0 + f + 0.004, s1 - f - 0.004, z0 + 0.01, z1 - f - 0.004, dmat)
            mb.add_box(min(h_off, h_off + outward_sign * 0.02), max(h_off, h_off + outward_sign * 0.02),
                       s1 - f - 0.14, s1 - f - 0.09, z0 + 0.96, z0 + 1.16, mats["stainless"])


def _add_wall_sconce(mb, axis, face_coord, outward_sign, sc, zc, mats):
    """Dark architectural bronze exterior LED wall-pack sconce."""
    c0 = face_coord + outward_sign * 0.012
    c1 = face_coord + outward_sign * 0.18
    lo, hi = min(c0, c1), max(c0, c1)
    if axis == "v":
        mb.add_box(sc - 0.18, sc + 0.18, lo, hi, zc - 0.10, zc + 0.12, mats["metal_dark"])
    else:
        mb.add_box(lo, hi, sc - 0.18, sc + 0.18, zc - 0.10, zc + 0.12, mats["metal_dark"])


def build_exterior(col, mats):
    """Construct complete TREC exterior envelope, roof, curtain walls, service features, and site."""
    wb = MeshBuilder("Ext_Walls_Brick", col)
    wm = MeshBuilder("Ext_Walls_Metal", col)
    wf = MeshBuilder("Ext_Window_Mullions", col)
    wg = MeshBuilder("Ext_Glazing_Curtain", col)
    wd = MeshBuilder("Ext_Trim_Details", col)

    # =========================================================================
    # 1. NORTH GABLE WALL (v in [V_NIN, V_MAX], u in [U_MIN, U_MAX])
    # Exact GIS openings:
    #   - NE Glazed Lobby Corner: u in [17.90, U_MAX], Z in [0.15, 8.95]
    #   - Control Office Window:  u in [10.18, 13.03], Z in [1.15, 3.55]
    #   - Drinking Fountain Alcove: u in [4.70, 6.12], Z in [0.00, 2.75], depth 0.46 m
    #   - Exterior Restroom Vestibule: u in [-7.49, -5.25], Z in [0.00, 2.75], depth 1.60 m
    # =========================================================================
    # Brick lower wall segments (Z = 0.00 .. Z_BRICK_CAP_BOT)
    wb.add_box(U_MIN, -7.49, V_NIN, V_MAX, 0.0, Z_BRICK_CAP_BOT, mats["brick"])
    wb.add_box(-7.49, -5.25, V_NIN, V_MAX, 2.75, Z_BRICK_CAP_BOT, mats["brick"])
    wb.add_box(-5.25, 4.70, V_NIN, V_MAX, 0.0, Z_BRICK_CAP_BOT, mats["brick"])
    wb.add_box(4.70, 6.12, V_NIN, V_MAX, 2.75, Z_BRICK_CAP_BOT, mats["brick"])
    wb.add_box(6.12, 10.18, V_NIN, V_MAX, 0.0, Z_BRICK_CAP_BOT, mats["brick"])
    wb.add_box(10.18, 13.03, V_NIN, V_MAX, 0.0, 1.15, mats["brick"])
    wb.add_box(13.03, 17.90, V_NIN, V_MAX, 0.0, Z_BRICK_CAP_BOT, mats["brick"])
    # Low curb under NE north glass (Z = 0.00 .. 0.15)
    wb.add_box(17.90, U_MAX, V_NIN, V_MAX, 0.0, 0.15, mats["concrete"])

    # Soldier-course brick cap (Z = 3.58 .. 3.85, proud +0.015 m)
    wb.add_box(U_MIN - 0.015, 17.90, V_NIN, V_MAX + 0.015, Z_BRICK_CAP_BOT, Z_BRICK_TOP, mats["brick_soldier"])

    # Drinking Fountain Alcove (recessed 0.46 m: v in [V_MAX - 0.46, V_NIN])
    v_df = V_MAX - 0.46
    wb.add_box(4.52, 4.70, v_df, V_NIN - 0.002, 0.0, 2.75, mats["brick"])
    wb.add_box(6.12, 6.30, v_df, V_NIN - 0.002, 0.0, 2.75, mats["brick"])
    wb.add_box(4.52, 6.30, v_df - 0.18, v_df, 0.0, 2.93, mats["brick"])
    wb.add_box(4.70, 6.12, v_df, V_NIN - 0.002, 2.75, 2.93, mats["brick"])
    # Stainless backing plate + dual hi-lo stainless drinking fountains + red FDC
    wd.add_box(4.92, 5.90, v_df + 0.012, v_df + 0.04, 0.65, 1.28, mats["stainless"])
    for fu, fz in ((5.18, 0.96), (5.66, 0.80)):
        wd.add_box(fu - 0.16, fu + 0.16, v_df + 0.042, v_df + 0.34, fz - 0.12, fz + 0.04, mats["stainless"])
        wd.add_cyl(fu, v_df + 0.22, fz + 0.04, fz + 0.11, 0.016, mats["stainless"], segs=8)
    wd.add_cyl_axis((6.55, V_MAX + 0.01, 0.72), (6.55, V_MAX + 0.24, 0.72), 0.055, mats["red_fdc"], segs=10)
    _add_wall_sconce(wd, "v", V_MAX, 1.0, 6.55, 3.15, mats)

    # Exterior Restroom Vestibule (recessed 1.60 m: v in [V_MAX - 1.60, V_NIN])
    v_rv = V_MAX - 1.60
    wb.add_box(-7.67, -7.49, v_rv, V_NIN - 0.002, 0.0, 2.75, mats["brick"])
    wb.add_box(-5.25, -5.07, v_rv, V_NIN - 0.002, 0.0, 2.75, mats["brick"])
    wb.add_box(-7.67, -5.07, v_rv - 0.18, v_rv, 0.0, 2.93, mats["brick"])
    # White vestibule ceiling soffit + recessed LED light
    wd.add_box(-7.48, -5.26, v_rv + 0.005, V_NIN - 0.005, 2.74, 2.86, mats["downspout_white"])
    wd.add_box(-6.52, -6.22, v_rv + 0.65, v_rv + 0.95, 2.72, 2.738, mats["led_emissive"])
    # Opposing maroon restroom doors tucked into East & West cheeks
    _add_service_door(wd, "u", -7.49, 1.0, v_rv + 0.22, v_rv + 1.24, 0.02, 2.22, mats, double=False)
    _add_service_door(wd, "u", -5.25, -1.0, v_rv + 0.22, v_rv + 1.24, 0.02, 2.22, mats, double=False)

    # North Upper Metal Gable Wall (Z_BRICK_TOP .. roof_z(u) - 0.02)
    z_gable = lambda u: roof_z(u) - 0.02
    wm.add_gable_prism_v(U_MIN, 17.90, V_NIN, V_MAX, Z_BRICK_TOP, z_gable, mats["metal_cream"], uv_scale=1.0)
    # Strip above NE 2nd-story curtain wall (Z = 8.95 .. roof_z(u) - 0.02)
    wm.add_gable_prism_v(17.90, U_MAX, V_NIN, V_MAX, Z_CLER_TOP, z_gable, mats["metal_cream"], uv_scale=1.0)

    # North Upper HVAC Louver Banks (3 verified horizontal louvers in sv_01/sv_ne_entry_close!)
    _add_louver(wd, "v", V_MAX, 1.0, 9.60, 13.70, 6.45, 7.65, mats)
    _add_louver(wd, "v", V_MAX, 1.0, -2.20, 1.10, 6.70, 7.60, mats)
    _add_louver(wd, "v", V_MAX, 1.0, -14.20, -11.60, 6.75, 7.50, mats)
    # North wall sconces cleanly on solid brick piers (clear of Control Office 2x2 window u in [10.18, 13.03]!)
    for su in (-13.0, -0.5, 14.5):
        _add_wall_sconce(wd, "v", V_MAX, 1.0, su, 3.30, mats)

    # North Control Office 2x2 Punched Window (u in [10.18, 13.03], Z in [1.15, 3.55])
    _add_rect_mullion_grid(wf, "v", V_MAX - 0.11, 10.18, 13.03, 1.15, 3.55, 2, 2, mats["alum_silver"], depth=0.14, thick=0.06)
    wg.add_quad((10.22, V_MAX - 0.11, 1.20), (12.99, V_MAX - 0.11, 1.20),
                (12.99, V_MAX - 0.11, 3.50), (10.22, V_MAX - 0.11, 3.50), mats["glass_curtain"])

    # =========================================================================
    # 2. EAST LONG WALL (u in [U_EIN, U_MAX], v in [V_SIN, V_NIN])
    # Openings:
    #   - NE Glazed Lobby Corner: v in [32.31, V_NIN], Z in [0.15, 8.95]
    #   - Continuous High Clerestory: v in [-35.20, 31.80], Z in [7.35, 8.95]
    #   - SE Recessed Double Exit: v in [-33.63, -31.70], Z in [0.00, 2.35]
    #   - Mid-East Exit Door: v in [-5.40, -4.30], Z in [0.00, 2.25]
    # =========================================================================
    wb.add_box(U_EIN, U_MAX, V_SIN, -33.63, 0.0, Z_BRICK_CAP_BOT, mats["brick"])
    wb.add_box(U_EIN, U_MAX, -33.63, -31.70, 2.35, Z_BRICK_CAP_BOT, mats["brick"])
    wb.add_box(U_EIN, U_MAX, -31.70, -5.40, 0.0, Z_BRICK_CAP_BOT, mats["brick"])
    wb.add_box(U_EIN, U_MAX, -5.40, -4.30, 2.25, Z_BRICK_CAP_BOT, mats["brick"])
    wb.add_box(U_EIN, U_MAX, -4.30, 32.31, 0.0, Z_BRICK_CAP_BOT, mats["brick"])
    wb.add_box(U_EIN, U_MAX, 32.31, V_NIN, 0.0, 0.15, mats["concrete"])
    # East Soldier Cap
    wb.add_box(U_EIN, U_MAX + 0.015, V_SIN, 32.31, Z_BRICK_CAP_BOT, Z_BRICK_TOP, mats["brick_soldier"])

    # East Upper Metal Cladding (below & above clerestory + corner piers)
    wm.add_box(U_EIN, U_MAX, V_SIN, 32.31, Z_BRICK_TOP, Z_CLER_BOT, mats["metal_cream"])
    wm.add_box(U_EIN, U_MAX, V_SIN, -35.20, Z_CLER_BOT, Z_CLER_TOP, mats["metal_cream"])
    wm.add_box(U_EIN, U_MAX, 31.80, 32.31, Z_CLER_BOT, Z_CLER_TOP, mats["metal_cream"])
    wm.add_box(U_EIN, U_MAX, V_SIN, V_NIN, Z_CLER_TOP, Z_EAVE - 0.02, mats["metal_cream"])

    # East Continuous High Clerestory Glazing (v in [-35.20, 31.80], Z in [7.35, 8.95])
    _add_rect_mullion_grid(wf, "u", U_MAX - 0.10, -35.20, 31.80, Z_CLER_BOT, Z_CLER_TOP, 28, 1, mats["alum_silver"], depth=0.14, thick=0.055)
    wg.add_quad((U_MAX - 0.10, -35.15, Z_CLER_BOT + 0.05), (U_MAX - 0.10, 31.75, Z_CLER_BOT + 0.05),
                (U_MAX - 0.10, 31.75, Z_CLER_TOP - 0.05), (U_MAX - 0.10, -35.15, Z_CLER_TOP - 0.05), mats["glass_curtain"])

    # East Doors, Vertical Louvers under Clerestory (verified in sv_01!), & Sconces
    _add_service_door(wd, "u", U_MAX, 1.0, -33.63, -31.70, 0.02, 2.35, mats, double=True)
    _add_service_door(wd, "u", U_MAX, 1.0, -5.40, -4.30, 0.02, 2.25, mats, double=False)
    for lv in (16.5, -13.5):
        _add_louver(wd, "u", U_MAX, 1.0, lv - 0.75, lv + 0.75, 4.10, 7.15, mats)
    for sv in (-26.0, -12.0, 2.0, 16.0, 27.0):
        _add_wall_sconce(wd, "u", U_MAX, 1.0, sv, 3.25, mats)

    # =========================================================================
    # 3. WEST LONG WALL (u in [U_MIN, U_WIN], v in [V_SIN, V_NIN])
    # Verified sv_05 / sv_06 openings:
    #   - High Clerestory Ribbon: v in [-35.20, 32.00], Z in [7.35, 8.95]
    #   - Maroon Service Door:    v in [25.40, 26.55], Z in [0.00, 2.25]
    #   - White Roll-Up Overhead Garage Door: v in [19.60, 23.20], Z in [0.00, 3.52]
    #   - SW Emergency Exit:      v in [-33.40, -31.50], Z in [0.00, 2.35]
    # =========================================================================
    wb.add_box(U_MIN, U_WIN, V_SIN, -33.40, 0.0, Z_BRICK_CAP_BOT, mats["brick"])
    wb.add_box(U_MIN, U_WIN, -33.40, -31.50, 2.35, Z_BRICK_CAP_BOT, mats["brick"])
    wb.add_box(U_MIN, U_WIN, -31.50, 19.60, 0.0, Z_BRICK_CAP_BOT, mats["brick"])
    wb.add_box(U_MIN, U_WIN, 19.60, 23.20, 3.52, Z_BRICK_CAP_BOT, mats["brick"])
    wb.add_box(U_MIN, U_WIN, 23.20, 25.40, 0.0, Z_BRICK_CAP_BOT, mats["brick"])
    wb.add_box(U_MIN, U_WIN, 25.40, 26.55, 2.25, Z_BRICK_CAP_BOT, mats["brick"])
    wb.add_box(U_MIN, U_WIN, 26.55, V_NIN, 0.0, Z_BRICK_CAP_BOT, mats["brick"])
    wb.add_box(U_MIN - 0.015, U_WIN, V_SIN, V_NIN, Z_BRICK_CAP_BOT, Z_BRICK_TOP, mats["brick_soldier"])

    wm.add_box(U_MIN, U_WIN, V_SIN, V_NIN, Z_BRICK_TOP, Z_CLER_BOT, mats["metal_cream"])
    wm.add_box(U_MIN, U_WIN, V_SIN, -35.20, Z_CLER_BOT, Z_CLER_TOP, mats["metal_cream"])
    wm.add_box(U_MIN, U_WIN, 32.00, V_NIN, Z_CLER_BOT, Z_CLER_TOP, mats["metal_cream"])
    wm.add_box(U_MIN, U_WIN, V_SIN, V_NIN, Z_CLER_TOP, Z_EAVE - 0.02, mats["metal_cream"])

    _add_rect_mullion_grid(wf, "u", U_MIN + 0.10, -35.20, 32.00, Z_CLER_BOT, Z_CLER_TOP, 28, 1, mats["alum_silver"], depth=0.14, thick=0.055)
    wg.add_quad((U_MIN + 0.10, 31.95, Z_CLER_BOT + 0.05), (U_MIN + 0.10, -35.15, Z_CLER_BOT + 0.05),
                (U_MIN + 0.10, -35.15, Z_CLER_TOP - 0.05), (U_MIN + 0.10, 31.95, Z_CLER_TOP - 0.05), mats["glass_curtain"])

    # West Service Doors, White Sectional Roll-Up Overhead Door, Louver, Gas Meter & Bollards
    _add_service_door(wd, "u", U_MIN, -1.0, -33.40, -31.50, 0.02, 2.35, mats, double=True)
    _add_service_door(wd, "u", U_MIN, -1.0, 25.40, 26.55, 0.02, 2.25, mats, double=False)
    _add_service_door(wd, "u", U_MIN, -1.0, 19.60, 23.20, 0.02, 3.52, mats, double=False, door_mat=mats["door_white"])
    _add_louver(wd, "u", U_MIN, -1.0, 24.80, 26.40, 4.10, 7.15, mats)
    _add_louver(wd, "u", U_MIN, -1.0, -14.20, -12.60, 4.10, 7.15, mats)
    for sv in (-25.0, -8.0, 10.0, 26.0):
        _add_wall_sconce(wd, "u", U_MIN, -1.0, sv, 3.25, mats)
    # Gas meter + vertical black standpipe + yellow steel pipe bollards (verified sv_05 & sv_06!)
    wd.add_box(U_MIN - 0.34, U_MIN - 0.04, 32.00, 32.55, 0.55, 1.08, mats["transformer_gray"])
    wd.add_cyl(U_MIN - 0.14, 32.28, 0.0, 6.20, 0.032, mats["metal_dark"], segs=8)
    for bv in (33.30, 30.80, 23.55, 19.25):
        wd.add_cyl(U_MIN - 0.45, bv, 0.0, 1.05, 0.075, mats["bollard_yellow"], segs=10)

    # =========================================================================
    # 4. SOUTH GABLE WALL (v in [V_MIN, V_SIN], u in [U_MIN, U_MAX])
    # =========================================================================
    wb.add_box(U_MIN, -15.50, V_MIN, V_SIN, 0.0, Z_BRICK_CAP_BOT, mats["brick"])
    wb.add_box(-15.50, -13.50, V_MIN, V_SIN, 2.35, Z_BRICK_CAP_BOT, mats["brick"])
    wb.add_box(-13.50, 13.50, V_MIN, V_SIN, 0.0, Z_BRICK_CAP_BOT, mats["brick"])
    wb.add_box(13.50, 15.50, V_MIN, V_SIN, 2.35, Z_BRICK_CAP_BOT, mats["brick"])
    wb.add_box(15.50, U_MAX, V_MIN, V_SIN, 0.0, Z_BRICK_CAP_BOT, mats["brick"])
    wb.add_box(U_MIN - 0.015, U_MAX + 0.015, V_MIN - 0.015, V_SIN, Z_BRICK_CAP_BOT, Z_BRICK_TOP, mats["brick_soldier"])
    wm.add_gable_prism_v(U_MIN, U_MAX, V_MIN, V_SIN, Z_BRICK_TOP, z_gable, mats["metal_cream"], uv_scale=1.0)
    _add_service_door(wd, "v", V_MIN, -1.0, -15.50, -13.50, 0.02, 2.35, mats, double=True)
    _add_service_door(wd, "v", V_MIN, -1.0, 13.50, 15.50, 0.02, 2.35, mats, double=True)
    _add_louver(wd, "v", V_MIN, -1.0, -12.50, -9.00, 6.50, 7.60, mats)
    _add_louver(wd, "v", V_MIN, -1.0, 9.00, 12.50, 6.50, 7.60, mats)
    for su in (-14.5, 0.0, 14.5):
        _add_wall_sconce(wd, "v", V_MIN, -1.0, su, 3.30, mats)

    # =========================================================================
    # 5. NE CORNER 2-STORY GLAZED LOBBY CURTAIN WALL & CANTILEVERED ACM CANOPY
    # =========================================================================
    # Corner structural silver mullion post
    wf.add_box(U_MAX - 0.18, U_MAX, V_MAX - 0.18, V_MAX, 0.15, Z_CLER_TOP, mats["alum_silver"])
    # L1 North Curtain Wall (2 bays x 3 lites, Z = 0.15 .. 3.55)
    _add_rect_mullion_grid(wf, "v", V_MAX - 0.09, 17.90, U_MAX - 0.185, 0.15, Z_CANOPY_BOT, 2, 3, mats["alum_silver"], depth=0.14, thick=0.065)
    wg.add_quad((17.95, V_MAX - 0.09, 0.20), (U_MAX - 0.22, V_MAX - 0.09, 0.20),
                (U_MAX - 0.22, V_MAX - 0.09, Z_CANOPY_BOT - 0.05), (17.95, V_MAX - 0.09, Z_CANOPY_BOT - 0.05), mats["glass_curtain"])
    # L2 North Curtain Wall (2 bays x 3 lites, Z = 4.05 .. 8.95)
    _add_rect_mullion_grid(wf, "v", V_MAX - 0.09, 17.90, U_MAX - 0.185, Z_CANOPY_TOP, Z_CLER_TOP, 2, 3, mats["alum_silver"], depth=0.14, thick=0.065)
    wg.add_quad((17.95, V_MAX - 0.09, Z_CANOPY_TOP + 0.05), (U_MAX - 0.22, V_MAX - 0.09, Z_CANOPY_TOP + 0.05),
                (U_MAX - 0.22, V_MAX - 0.09, Z_CLER_TOP - 0.05), (17.95, V_MAX - 0.09, Z_CLER_TOP - 0.05), mats["glass_curtain"])

    # L1 East Entry Curtain Wall (3 bays, double glass entry doors in center bays, Z = 0.15 .. 3.55)
    _add_rect_mullion_grid(wf, "u", U_MAX - 0.09, 32.31, V_MAX - 0.185, 0.15, Z_CANOPY_BOT, 3, 2, mats["alum_silver"], depth=0.14, thick=0.065)
    # Aluminum door stiles & horizontal stainless push bars on main entry doors
    for dv in (33.85, 35.15):
        wf.add_box(U_MAX - 0.04, U_MAX + 0.04, dv - 0.55, dv + 0.55, 1.02, 1.08, mats["stainless"])
    wg.add_quad((U_MAX - 0.09, 32.36, 0.20), (U_MAX - 0.09, V_MAX - 0.22, 0.20),
                (U_MAX - 0.09, V_MAX - 0.22, Z_CANOPY_BOT - 0.05), (U_MAX - 0.09, 32.36, Z_CANOPY_BOT - 0.05), mats["glass_curtain"])
    # L2 East Curtain Wall (3 bays x 3 lites, Z = 4.05 .. 8.95)
    _add_rect_mullion_grid(wf, "u", U_MAX - 0.09, 32.31, V_MAX - 0.185, Z_CANOPY_TOP, Z_CLER_TOP, 3, 3, mats["alum_silver"], depth=0.14, thick=0.065)
    wg.add_quad((U_MAX - 0.09, 32.36, Z_CANOPY_TOP + 0.05), (U_MAX - 0.09, V_MAX - 0.22, Z_CANOPY_TOP + 0.05),
                (U_MAX - 0.09, V_MAX - 0.22, Z_CLER_TOP - 0.05), (U_MAX - 0.09, 32.36, Z_CLER_TOP - 0.05), mats["glass_curtain"])

    # Cantilevered Silver ACM Corner Canopy (Z = 3.55 .. 4.05) + recessed soffit LED downlights
    wd.add_box(17.55, U_MAX + 1.55, 31.85, V_MAX + 1.25, Z_CANOPY_BOT, Z_CANOPY_TOP, mats["canopy_acm"])
    # Crisp fascia seam trim band
    wd.add_box(17.53, U_MAX + 1.57, 31.83, V_MAX + 1.27, Z_CANOPY_TOP - 0.06, Z_CANOPY_TOP + 0.02, mats["alum_silver"])
    for cu, cv in ((19.0, V_MAX + 0.65), (20.8, V_MAX + 0.65), (U_MAX + 0.80, 36.2), (U_MAX + 0.80, 34.4), (U_MAX + 0.80, 32.8)):
        wd.add_cyl(cu, cv, Z_CANOPY_BOT - 0.015, Z_CANOPY_BOT - 0.002, 0.11, mats["led_emissive"], segs=10)
    # Brushed-silver ADA push-button bollard + Exterior TREC Plaque near NE entry
    wd.add_box(U_MAX + 1.35, U_MAX + 1.51, 35.95, 36.11, 0.06, 1.08, mats["alum_silver"])
    wd.add_box(U_MAX + 1.512, U_MAX + 1.53, 35.98, 36.08, 0.86, 0.98, mats["stainless"])
    # Exterior TREC bronze/gold signage plaque mounted on brick south of NE entry (v in [30.1, 31.5], Z = 1.85..2.45)
    wd.add_box(U_MAX + 0.015, U_MAX + 0.055, 30.05, 31.55, 1.82, 2.48, mats["metal_dark"])
    wd.add_quad((U_MAX + 0.066, 30.10, 1.86), (U_MAX + 0.066, 31.50, 1.86),
                (U_MAX + 0.066, 31.50, 2.44), (U_MAX + 0.066, 30.10, 2.44),
                mats["tex_ext_plaque"], uv_rect=(0.0, 0.0, 1.0, 1.0))

    # =========================================================================
    # 6. STANDING-SEAM GABLE ROOF, EAVE GUTTERS & 8-BAY WHITE DOWNSPOUTS
    # =========================================================================
    rb = MeshBuilder("Ext_Roof", col)
    rt = MeshBuilder("Ext_RoofTrim", col)
    u_ow, u_oe = U_MIN - 0.52, U_MAX + 0.52
    v_os, v_on = V_MIN - 0.50, V_MAX + 0.50
    z_r0 = roof_z(0.0)
    z_ew = roof_z(u_ow)
    z_ee = roof_z(u_oe)
    # West & East sloped standing-seam roof planes (thickness 0.16 m; peaks at 14.46 m <= 14.51 m)
    rb.add_sloped_slab(u_ow, -0.01, v_os, v_on, z_ew, z_r0, 0.16, mats["roof_seam"], uv_scale=0.5)
    rb.add_sloped_slab(0.01, u_oe, v_os, v_on, z_r0, z_ee, 0.16, mats["roof_seam"], uv_scale=0.5)
    # Ridge cap
    rt.add_box(-0.24, 0.24, v_os - 0.02, v_on + 0.02, z_r0 + 0.162, z_r0 + 0.22, mats["downspout_white"])
    # Transverse E-W standing-seam roof batten ribs (matching esri_z19_trec_aerial.jpg!)
    n_ribs = 36
    for i in range(n_ribs + 1):
        rv = v_os + 0.25 + (v_on - v_os - 0.50) * i / n_ribs
        rt.add_sloped_slab(u_ow + 0.06, -0.26, rv - 0.025, rv + 0.025, z_ew + 0.164, z_r0 + 0.164, 0.045, mats["alum_silver"])
        rt.add_sloped_slab(0.26, u_oe - 0.06, rv - 0.025, rv + 0.025, z_r0 + 0.164, z_ee + 0.164, 0.045, mats["alum_silver"])
    # North & South gable rake trim fascia boards
    for gv0, gv1 in ((v_on - 0.08, v_on + 0.03), (v_os - 0.03, v_os + 0.08)):
        rt.add_sloped_slab(u_ow - 0.02, -0.01, gv0, gv1, z_ew - 0.14, z_r0 - 0.14, 0.34, mats["downspout_white"])
        rt.add_sloped_slab(0.01, u_oe + 0.02, gv0, gv1, z_r0 - 0.14, z_ee - 0.14, 0.34, mats["downspout_white"])
    # Continuous East & West eave gutters + 8-bay white square downspouts with black bottom boots
    rt.add_box(u_oe + 0.01, u_oe + 0.18, v_os, v_on, z_ee - 0.08, z_ee + 0.12, mats["downspout_white"])
    rt.add_box(u_ow - 0.18, u_ow - 0.01, v_os, v_on, z_ew - 0.08, z_ew + 0.12, mats["downspout_white"])
    for side_u, sgn in ((U_MAX, 1.0), (U_MIN, -1.0)):
        ds_vs = [-36.2, -27.6, -19.0, -10.4, -1.8, 6.8, 15.4, 24.0, 31.6] if sgn > 0 else [-36.2, -27.6, -19.0, -10.4, -1.8, 6.8, 15.4, 27.6, 36.2]
        for dv in ds_vs:
            d0 = side_u + sgn * 0.025
            d1 = side_u + sgn * 0.165
            lo, hi = min(d0, d1), max(d0, d1)
            rt.add_box(lo, hi, dv - 0.065, dv + 0.065, 0.45, Z_EAVE - 0.08, mats["downspout_white"])
            rt.add_box(lo - 0.008, hi + 0.008, dv - 0.075, dv + 0.075, 0.048, 0.448, mats["metal_dark"])

    # =========================================================================
    # 7. SITE APRON, GRAVEL SPLASH STRIPS, SIDEWALKS, BENCHES, BIKE RACKS & SHRUBS
    # =========================================================================
    sb = MeshBuilder("Ext_Site", col)
    # Disjoint perimeter gravel splash strips (Z = 0.00 .. 0.04, strictly outside walls by 0.02 m)
    g_w = 1.15
    # North gravel strip (broken cleanly by drinking fountain walk & restroom walk)
    for gu0, gu1 in ((U_MIN - g_w, -7.50), (-5.24, 4.68), (6.14, 17.88), (17.90, U_MAX + 0.02)):
        sb.add_box(gu0, gu1, V_MAX + 0.02, V_MAX + g_w, 0.0, 0.04, mats["gravel"])
    # Concrete walk pads extending cleanly INSIDE both recessed North alcoves (zero green ground peeking!)
    sb.add_box(-7.48, -5.26, V_MAX - 1.59, V_MAX + g_w, 0.0, 0.06, mats["concrete"])
    sb.add_box(4.70, 6.12, V_MAX - 0.45, V_MAX + g_w, 0.0, 0.06, mats["concrete"])
    # East gravel strip (stops south of NE entry apron)
    sb.add_box(U_MAX + 0.02, U_MAX + g_w, V_MIN - g_w, 32.20, 0.0, 0.04, mats["gravel"])
    # West gravel strip (broken at overhead garage door pad)
    sb.add_box(U_MIN - g_w, U_MIN - 0.02, V_MIN - g_w, 19.40, 0.0, 0.04, mats["gravel"])
    sb.add_box(U_MIN - g_w, U_MIN - 0.02, 23.40, V_MAX, 0.0, 0.04, mats["gravel"])
    sb.add_box(U_MIN - g_w, U_MIN - 0.02, 19.42, 23.38, 0.0, 0.06, mats["concrete"])
    # South gravel strip
    sb.add_box(U_MIN, U_MAX, V_MIN - g_w, V_MIN - 0.02, 0.0, 0.04, mats["gravel"])

    # Concrete NE Entry Plaza Apron & North / East / West Perimeter Sidewalks (disjoint from gravel!)
    sb.add_box(U_MAX + 0.02, U_MAX + 4.40, 32.22, V_MAX + 3.20, 0.0, 0.06, mats["concrete"])
    sb.add_box(U_MIN - 2.60, U_MAX + 0.00, V_MAX + g_w + 0.02, V_MAX + 3.20, 0.0, 0.06, mats["concrete"])
    sb.add_box(U_MAX + g_w + 0.02, U_MAX + 3.40, V_MIN - 1.20, 32.20, 0.0, 0.06, mats["concrete"])
    sb.add_box(U_MIN - 3.00, U_MIN - g_w - 0.02, V_MIN - 1.20, V_MAX + g_w, 0.0, 0.06, mats["concrete"])

    # West Pad-Mounted Electrical Transformer on concrete pad (within tight site edge, verified sv_05!)
    sb.add_box(U_MIN - 2.85, U_MIN - 1.45, 16.40, 18.20, 0.062, 0.18, mats["concrete"])
    sb.add_box(U_MIN - 2.68, U_MIN - 1.62, 16.60, 18.00, 0.182, 1.38, mats["transformer_gray"])
    sb.add_cyl(U_MIN - 2.80, 16.30, 0.062, 1.05, 0.07, mats["bollard_yellow"], segs=8)
    sb.add_cyl(U_MIN - 2.80, 18.30, 0.062, 1.05, 0.07, mats["bollard_yellow"], segs=8)

    # East Site Benches & U-Loop Bike Racks (verified sv_01 & sv_02!)
    for bv in (24.5, 11.5, -1.5):
        sb.add_box(U_MAX + 2.55, U_MAX + 3.05, bv - 0.90, bv + 0.90, 0.44, 0.49, mats["metal_dark"])
        sb.add_box(U_MAX + 2.98, U_MAX + 3.04, bv - 0.90, bv + 0.90, 0.50, 0.86, mats["metal_dark"])
        for lv in (bv - 0.72, bv + 0.72):
            sb.add_box(U_MAX + 2.62, U_MAX + 2.98, lv - 0.04, lv + 0.04, 0.062, 0.438, mats["metal_dark"])
    for k in range(6):
        rv = 27.2 + k * 0.68
        sb.add_cyl(U_MAX + 2.65, rv, 0.062, 0.78, 0.024, mats["metal_dark"], segs=8)
        sb.add_cyl(U_MAX + 3.15, rv, 0.062, 0.78, 0.024, mats["metal_dark"], segs=8)
        sb.add_cyl_axis((U_MAX + 2.65, rv, 0.78), (U_MAX + 3.15, rv, 0.78), 0.024, mats["metal_dark"], segs=8)

    # Organic Multi-Frond Shrubs in Mulch Planter Beds flanking NE Plaza & East Walk (ZERO spheres/cubes!)
    lb = MeshBuilder("Ext_Landscaping", col)
    lb.add_box(U_MAX + 3.41, U_MAX + 4.55, 21.5, 32.18, 0.0, 0.055, mats["mulch"])
    for idx, (sv, rad, hgt) in enumerate(((22.5, 0.72, 0.96), (24.6, 0.68, 0.88), (26.8, 0.75, 1.02), (29.0, 0.70, 0.94), (31.0, 0.66, 0.86))):
        lb.add_organic_shrub(U_MAX + 3.98, sv, 0.058, radius=rad, height=hgt,
                             mat_foliage=mats["shrub_leaf"], mat_wood=mats["shrub_wood"], seed=idx + 1)

    return [wb.build(), wm.build(), wf.build(), wg.build(), wd.build(), rb.build(), rt.build(), sb.build(), lb.build()]
