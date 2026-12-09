"""Authentic 2-tier exterior shell, docks, roof mechanicals & site context for R189 PVAB (FID 524)."""
from pvab_config import (
    BMBuilder,
    U_WH0, U_WH1, U_NE_WALL, V_WH0, V_WH1, Z_EAVE, Z_RIDGE,
    U_OF0, U_OF1, V_OF0, V_OF1, U_NOTCH, V_NOTCH_N, V_NOTCH_S, Z_OF_ROOF, Z_OF_PAR, Z_OF_CEIL,
    U_DK0, U_DK1, V_DK0, V_DK1, Z_DOCK, roof_z_wh,
)
from pvab_furniture import add_organic_shrub

WT = 0.28


def _add_window_opening(b_ext, b_gl, plane, coord, a0, a1, z0, z1, n_bays=1, frosted=False):
    """Add dark bronze-anodized storefront window frame + single-sheet Backfacing glass with zero overlaps."""
    t = 0.055
    g = 0.008
    gmat = "GlassFrosted" if frosted else "GlassArch"
    if plane == "v+":  # Facing +V (NW facade)
        b_ext.box(a0 + g, a1 - g, coord - 0.14, coord + 0.02, z0 + g, z0 + t, "BronzeFrame")
        b_ext.box(a0 + g, a1 - g, coord - 0.14, coord + 0.02, z1 - t, z1 - g, "BronzeFrame")
        for k in range(n_bays + 1):
            u = a0 + g + ((a1 - g) - (a0 + g)) * k / n_bays
            u0_m = u if k == 0 else (u - t if k == n_bays else u - 0.5 * t)
            b_ext.box(u0_m, u0_m + t, coord - 0.14, coord + 0.02, z0 + t + g, z1 - t - g, "BronzeFrame")
        for k in range(n_bays):
            ga0 = a0 + g + ((a1 - g) - (a0 + g)) * k / n_bays + (t if k == 0 else 0.5 * t) + g
            ga1 = a0 + g + ((a1 - g) - (a0 + g)) * (k + 1) / n_bays - (t if k == n_bays - 1 else 0.5 * t) - g
            b_gl.quad((ga1, coord - 0.05, z0 + t + g), (ga0, coord - 0.05, z0 + t + g),
                      (ga0, coord - 0.05, z1 - t - g), (ga1, coord - 0.05, z1 - t - g), gmat)
    elif plane == "u-":  # Facing -U (SW facade)
        b_ext.box(coord - 0.02, coord + 0.14, a0 + g, a1 - g, z0 + g, z0 + t, "BronzeFrame")
        b_ext.box(coord - 0.02, coord + 0.14, a0 + g, a1 - g, z1 - t, z1 - g, "BronzeFrame")
        for k in range(n_bays + 1):
            v = a0 + g + ((a1 - g) - (a0 + g)) * k / n_bays
            v0_m = v if k == 0 else (v - t if k == n_bays else v - 0.5 * t)
            b_ext.box(coord - 0.02, coord + 0.14, v0_m, v0_m + t, z0 + t + g, z1 - t - g, "BronzeFrame")
        for k in range(n_bays):
            ga0 = a0 + g + ((a1 - g) - (a0 + g)) * k / n_bays + (t if k == 0 else 0.5 * t) + g
            ga1 = a0 + g + ((a1 - g) - (a0 + g)) * (k + 1) / n_bays - (t if k == n_bays - 1 else 0.5 * t) - g
            b_gl.quad((coord + 0.05, ga1, z0 + t + g), (coord + 0.05, ga0, z0 + t + g),
                      (coord + 0.05, ga0, z1 - t - g), (coord + 0.05, ga1, z1 - t - g), gmat)


def _add_overhead_door(b_ext, b_gl, plane, coord, a0, a1, z0, z1, with_windows=False):
    """White horizontal-ribbed sectional industrial overhead garage/dock door with true cutout vision lites."""
    g = 0.008
    if plane == "u+":
        b_ext.box(coord + g, coord + 0.08, a0 - 0.09, a0 - g, z0 + g, z1, "SteelDark")
        b_ext.box(coord + g, coord + 0.08, a1 + g, a1 + 0.09, z0 + g, z1, "SteelDark")
        b_ext.box(coord + g, coord + 0.08, a0 - 0.09, a1 + 0.09, z1 + g, z1 + 0.09, "SteelDark")
        if with_windows:
            # Cut true transparent window openings right through the door panel (0 blocked glass!)
            zw0, zw1 = z0 + 1.48, z0 + 1.88
            span = a1 - a0
            w1a, w1b = a0 + span * 0.30 - 0.42, a0 + span * 0.30 + 0.42
            w2a, w2b = a0 + span * 0.70 - 0.42, a0 + span * 0.70 + 0.42
            b_ext.box(coord - 0.05, coord + 0.02, a0 + g, a1 - g, z0 + g, zw0 - g, "OverheadDoor")
            b_ext.box(coord - 0.05, coord + 0.02, a0 + g, a1 - g, zw1 + g, z1 - g, "OverheadDoor")
            b_ext.box(coord - 0.05, coord + 0.02, a0 + g, w1a - g, zw0, zw1, "OverheadDoor")
            b_ext.box(coord - 0.05, coord + 0.02, w1b + g, w2a - g, zw0, zw1, "OverheadDoor")
            b_ext.box(coord - 0.05, coord + 0.02, w2b + g, a1 - g, zw0, zw1, "OverheadDoor")
            for wa, wb in ((w1a, w1b), (w2a, w2b)):
                b_ext.box(coord - 0.05, coord + 0.03, wa, wb, zw0, zw0 + 0.04, "BronzeFrame")
                b_ext.box(coord - 0.05, coord + 0.03, wa, wb, zw1 - 0.04, zw1, "BronzeFrame")
                b_ext.box(coord - 0.05, coord + 0.03, wa, wa + 0.04, zw0 + 0.045, zw1 - 0.045, "BronzeFrame")
                b_ext.box(coord - 0.05, coord + 0.03, wb - 0.04, wb, zw0 + 0.045, zw1 - 0.045, "BronzeFrame")
                b_gl.quad((coord, wa + 0.045, zw0 + 0.045), (coord, wb - 0.045, zw0 + 0.045),
                          (coord, wb - 0.045, zw1 - 0.045), (coord, wa + 0.045, zw1 - 0.045), "GlassArch")
        else:
            b_ext.box(coord - 0.05, coord + 0.02, a0 + g, a1 - g, z0 + g, z1 - g, "OverheadDoor")
        # Horizontal panel grooves strictly proud (+0.026..+0.034)
        n_pan = max(4, int((z1 - z0) / 0.52))
        for k in range(1, n_pan):
            zk = z0 + (z1 - z0) * k / n_pan
            if with_windows and (z0 + 1.44 < zk < z0 + 1.92):
                continue
            b_ext.box(coord + 0.026, coord + 0.036, a0 + 0.03, a1 - 0.03, zk - 0.01, zk + 0.01, "SteelDark")
    elif plane == "u-":
        b_ext.box(coord - 0.08, coord - g, a0 - 0.09, a0 - g, z0 + g, z1, "SteelDark")
        b_ext.box(coord - 0.08, coord - g, a1 + g, a1 + 0.09, z0 + g, z1, "SteelDark")
        b_ext.box(coord - 0.08, coord - g, a0 - 0.09, a1 + 0.09, z1 + g, z1 + 0.09, "SteelDark")
        b_ext.box(coord - 0.02, coord + 0.05, a0 + g, a1 - g, z0 + g, z1 - g, "OverheadDoor")
    elif plane == "v-":
        b_ext.box(a0 - 0.09, a0 - g, coord - 0.08, coord - g, z0 + g, z1, "SteelDark")
        b_ext.box(a1 + g, a1 + 0.09, coord - 0.08, coord - g, z0 + g, z1, "SteelDark")
        b_ext.box(a0 - 0.09, a1 + 0.09, coord - 0.08, coord - g, z1 + g, z1 + 0.09, "SteelDark")
        b_ext.box(a0 + g, a1 - g, coord - 0.02, coord + 0.05, z0 + g, z1 - g, "OverheadDoor")


def _build_office_wing(b_ext, b_gl):
    """Build NW Administrative Office Wing (V0-V1-V2-V3-V4-V5) matching Building 74 photo + sv_04/06/01."""
    # Concrete base plinth (Z = -0.04..0.044)
    b_ext.box(U_OF0, U_OF1, V_OF0 + 0.01, V_OF1, -0.04, 0.044, "Concrete")

    # 1. NE Wall V2 -> V3 (full-height pale off-white vertically ribbed steel, u = U_OF1, v = V_NOTCH_N..V_OF1)
    b_ext.box(U_OF1 - WT, U_OF1, V_NOTCH_N, V_OF1 - WT - 0.008, 0.052, Z_OF_PAR, "MetalPale")
    # True 3D vertical ribs strictly proud (+0.006..+0.032)
    v = V_NOTCH_N + 0.28
    while v < V_OF1 - 0.34:
        b_ext.box(U_OF1 + 0.006, U_OF1 + 0.032, v, v + 0.055, 0.08, Z_OF_PAR - 0.06, "MetalPale")
        v += 0.44

    # 2. Recessed Entrance Storefront Wall at u = U_NOTCH (v = V_OF0..V_NOTCH_N, Z = 0.052..Z_OF_CEIL)
    b_ext.box(U_NOTCH - WT, U_NOTCH, V_OF0 + 0.01, 16.25, 0.052, Z_OF_CEIL - 0.008, "Brick")
    b_ext.box(U_NOTCH, U_OF1 - WT - 0.008, V_NOTCH_N, V_NOTCH_N + WT, 0.052, Z_OF_CEIL - 0.008, "MetalPale")
    b_ext.box(U_NOTCH + 0.25, U_NOTCH + 0.45, V_NOTCH_N - 0.068, V_NOTCH_N - 0.008, 1.18, 1.38, "Stainless")

    # Recessed Bronze Storefront (v = 16.26..V_NOTCH_N - 0.01, u = U_NOTCH)
    v_s0, v_s1 = 16.26, V_NOTCH_N - 0.01
    v_d0, v_d1 = 19.45, 21.55
    b_ext.box(U_NOTCH - 0.12, U_NOTCH + 0.02, v_s0, v_s1, 0.052, 0.106, "BronzeFrame")
    b_ext.box(U_NOTCH - 0.12, U_NOTCH + 0.02, v_s0, v_s1, Z_OF_CEIL - 0.08, Z_OF_CEIL - 0.014, "BronzeFrame")
    b_ext.box(U_NOTCH - 0.12, U_NOTCH + 0.02, v_s0, v_s1, 2.22, 2.284, "BronzeFrame")
    for mv in (v_s0, 17.32, 18.38, v_d0, 20.50, v_d1, v_s1 - 0.06):
        b_ext.box(U_NOTCH - 0.12, U_NOTCH + 0.02, mv, mv + 0.06, 0.114, 2.212, "BronzeFrame")
        if abs(mv - 20.50) > 0.05:
            b_ext.box(U_NOTCH - 0.12, U_NOTCH + 0.02, mv, mv + 0.06, 2.292, Z_OF_CEIL - 0.088, "BronzeFrame")
    # Double door bottom rails + chrome pull handles
    b_ext.box(U_NOTCH - 0.10, U_NOTCH + 0.01, v_d0 + 0.068, 20.492, 0.114, 0.236, "BronzeFrame")
    b_ext.box(U_NOTCH - 0.10, U_NOTCH + 0.01, 20.568, v_d1 - 0.008, 0.114, 0.236, "BronzeFrame")
    for hv in (20.38, 20.62):
        b_ext.cyl_z(U_NOTCH + 0.055, hv, 0.94, 1.34, 0.015, "Chrome", segs=8)
    # Single-sheet Backfacing storefront & door glass (100% unobstructed!)
    for ga0, ga1 in ((v_s0 + 0.068, 17.312), (17.388, 18.372), (18.448, v_d0 - 0.008),
                     (v_d0 + 0.068, 20.492), (20.568, v_d1 - 0.008), (v_d1 + 0.068, v_s1 - 0.068)):
        z_bot = 0.244 if (ga0 >= v_d0 and ga1 <= v_d1) else 0.114
        b_gl.quad((U_NOTCH - 0.04, ga0, z_bot), (U_NOTCH - 0.04, ga1, z_bot),
                  (U_NOTCH - 0.04, ga1, 2.212), (U_NOTCH - 0.04, ga0, 2.212), "GlassArch")
        if not (ga0 >= v_d0 and ga1 <= v_d1):
            b_gl.quad((U_NOTCH - 0.04, ga0, 2.292), (U_NOTCH - 0.04, ga1, 2.292),
                      (U_NOTCH - 0.04, ga1, Z_OF_CEIL - 0.088), (U_NOTCH - 0.04, ga0, Z_OF_CEIL - 0.088), "GlassArch")
    # Etched "Purdue Village" transom plaque above double doors (strictly clear of mullions & frame!)
    b_ext.box(U_NOTCH - 0.08, U_NOTCH + 0.008, v_d0 + 0.072, v_d1 - 0.012, 2.296, Z_OF_CEIL - 0.092, "BronzeFrame")
    b_ext.sign_quad((U_NOTCH + 0.028, v_d0 + 0.09, 2.31), (U_NOTCH + 0.028, v_d1 - 0.03, 2.31),
                    (U_NOTCH + 0.028, v_d1 - 0.03, Z_OF_CEIL - 0.105), (U_NOTCH + 0.028, v_d0 + 0.09, Z_OF_CEIL - 0.105), "TexTransom")

    # 3. Overhanging Pale Ribbed Fascia Band over Entrance Chamfer (V3 -> V4 -> V5)
    b_ext.box(U_NOTCH - 0.04, U_NOTCH + 0.28, V_OF0 + 0.01, V_NOTCH_S - 0.008, Z_OF_CEIL + 0.008, Z_OF_PAR, "MetalPale")
    p_a, p_b = (U_NOTCH + 0.28, V_NOTCH_S), (U_OF1, V_NOTCH_N - 0.008)
    p_ai, p_bi = (U_NOTCH, V_NOTCH_S), (U_OF1 - 0.28, V_NOTCH_N - 0.008)
    b_ext.quad((*p_a, Z_OF_CEIL + 0.008), (*p_b, Z_OF_CEIL + 0.008), (*p_b, Z_OF_PAR), (*p_a, Z_OF_PAR), "MetalPale")
    b_ext.quad((*p_ai, Z_OF_CEIL + 0.008), (*p_a, Z_OF_CEIL + 0.008), (*p_b, Z_OF_CEIL + 0.008), (*p_bi, Z_OF_CEIL + 0.008), "TrimWhite")
    b_ext.quad((*p_a, Z_OF_PAR), (*p_ai, Z_OF_PAR), (*p_bi, Z_OF_PAR), (*p_b, Z_OF_PAR), "TrimWhite")
    # Dark rectangular wall-pack sconce centered above entrance doors
    b_ext.box(U_NOTCH + 0.288, U_NOTCH + 0.44, 20.18, 20.78, 3.16, 3.48, "BronzeFrame")
    b_ext.quad((U_NOTCH + 0.448, 20.24, 3.21), (U_NOTCH + 0.448, 20.72, 3.21),
               (U_NOTCH + 0.448, 20.72, 3.43), (U_NOTCH + 0.448, 20.24, 3.43), "WallPackEmit")
    # Bench & trash receptacle on left of entrance under overhang
    b_ext.box(U_NOTCH + 0.40, U_NOTCH + 0.92, 17.50, 19.05, 0.428, 0.48, "WoodOak")
    b_ext.box(U_NOTCH + 0.40, U_NOTCH + 0.46, 17.50, 19.05, 0.488, 0.86, "WoodOak")
    for bv in (17.64, 18.90):
        b_ext.box(U_NOTCH + 0.44, U_NOTCH + 0.88, bv - 0.05, bv + 0.05, 0.052, 0.42, "Concrete")
    b_ext.box(U_NOTCH + 0.35, U_NOTCH + 0.85, 16.55, 17.05, 0.052, 0.88, "BronzeFrame")

    # 4. NW Office Facade (V1 -> V2, v = V_OF1, u = U_OF0..U_OF1)
    b_ext.box(U_OF0 - 0.26, U_OF1, V_OF1 - WT, V_OF1 + 0.26, Z_OF_CEIL + 0.008, Z_OF_PAR, "MetalPale")
    u = U_OF0
    while u < U_OF1 - 0.24:
        b_ext.box(u, u + 0.055, V_OF1 + 0.266, V_OF1 + 0.292, Z_OF_CEIL + 0.05, Z_OF_PAR - 0.06, "MetalPale")
        u += 0.44
    b_ext.box(14.30, U_OF1, V_OF1 - WT, V_OF1, 0.052, Z_OF_CEIL, "MetalPale")
    u = 14.52
    while u < U_OF1 - 0.24:
        b_ext.box(u, u + 0.055, V_OF1 + 0.006, V_OF1 + 0.032, 0.08, Z_OF_CEIL - 0.02, "MetalPale")
        u += 0.44
    _add_window_opening(b_ext, b_gl, "v+", V_OF1, 10.10, 14.30, 0.052, Z_OF_CEIL, n_bays=3)
    nw_wins = [(-2.35, -1.25), (0.85, 1.95), (4.05, 5.15), (7.25, 8.35)]
    cur = U_OF0 + WT + 0.008
    for w0, w1 in nw_wins:
        b_ext.box(cur, w0, V_OF1 - WT, V_OF1, 0.052, Z_OF_CEIL, "Brick")
        b_ext.box(w0 + 0.006, w1 - 0.006, V_OF1 - WT, V_OF1, 0.052, 0.214, "Concrete")
        _add_window_opening(b_ext, b_gl, "v+", V_OF1, w0, w1, 0.22, Z_OF_CEIL, n_bays=1)
        cur = w1
    b_ext.box(cur, 10.10, V_OF1 - WT, V_OF1, 0.052, Z_OF_CEIL, "Brick")

    # 5. SW Office Facade (V0 -> V1, u = U_OF0, v = V_OF0..V_OF1)
    b_ext.box(U_OF0 - 0.26, U_OF0 + WT, V_OF0 + 0.01, V_OF1 - WT - 0.008, Z_OF_CEIL + 0.008, Z_OF_PAR, "MetalPale")
    v = V_OF0 + 0.30
    while v < V_OF1 - 0.34:
        b_ext.box(U_OF0 - 0.292, U_OF0 - 0.266, v, v + 0.055, Z_OF_CEIL + 0.05, Z_OF_PAR - 0.06, "MetalPale")
        v += 0.44
    sw_wins = [(17.80, 18.90), (22.40, 23.50), (27.40, 28.50)]
    cur = V_OF0 + 0.01
    for w0, w1 in sw_wins:
        b_ext.box(U_OF0, U_OF0 + WT, cur, w0, 0.052, Z_OF_CEIL, "Brick")
        b_ext.box(U_OF0, U_OF0 + WT, w0 + 0.006, w1 - 0.006, 0.052, 0.214, "Concrete")
        _add_window_opening(b_ext, b_gl, "u-", U_OF0, w0, w1, 0.22, Z_OF_CEIL, n_bays=1)
        cur = w1
    b_ext.box(U_OF0, U_OF0 + WT, cur, V_OF1, 0.052, Z_OF_CEIL, "Brick")

    # 6. Office Flat Membrane Roof + Airtight V3-V4 Chamfer Cap + White Metal Parapet Coping Cap
    b_ext.box(U_OF0 + WT + 0.02, U_NOTCH - 0.06, V_OF0 + 0.06, V_OF1 - WT - 0.04, Z_OF_ROOF - 0.12, Z_OF_ROOF, "RoofMembrane")
    b_ext.box(U_NOTCH - 0.05, U_OF1 - WT - 0.04, V_NOTCH_N + WT + 0.04, V_OF1 - WT - 0.04, Z_OF_ROOF - 0.12, Z_OF_ROOF, "RoofMembrane")
    # Seal the overhanging V3-V4 entrance chamfer roof pocket solidly (0 aerial hole!)
    b_ext.quad((U_NOTCH - 0.05, V_NOTCH_S, Z_OF_ROOF), (U_OF1 - WT - 0.04, V_NOTCH_N + 0.02, Z_OF_ROOF),
               (U_NOTCH - 0.05, V_NOTCH_N + WT + 0.04, Z_OF_ROOF), (U_NOTCH - 0.05, V_NOTCH_S + 0.01, Z_OF_ROOF), "RoofMembrane")
    b_ext.quad((U_NOTCH - 0.05, V_OF0 + 0.06, Z_OF_ROOF), (U_NOTCH + 0.24, V_OF0 + 0.06, Z_OF_ROOF),
               (U_NOTCH + 0.24, V_NOTCH_S, Z_OF_ROOF), (U_NOTCH - 0.05, V_NOTCH_S, Z_OF_ROOF), "RoofMembrane")
    b_ext.box(U_OF0 - 0.30, U_OF1 + 0.04, V_OF1 - 0.08, V_OF1 + 0.30, Z_OF_PAR + 0.008, Z_OF_PAR + 0.068, "TrimWhite")
    b_ext.box(U_OF0 - 0.30, U_OF0 + 0.08, V_OF0 + 0.01, V_OF1 - 0.09, Z_OF_PAR + 0.008, Z_OF_PAR + 0.068, "TrimWhite")
    b_ext.box(U_OF1 - 0.08, U_OF1 + 0.04, V_NOTCH_N - 0.04, V_OF1 - 0.09, Z_OF_PAR + 0.008, Z_OF_PAR + 0.068, "TrimWhite")


def _build_warehouse_hall(b_ext, b_gl):
    """Build Main Shops, Maintenance & Storage Warehouse Hall (67.68m x 31.14m, 5.25/6.35m gable!)."""
    b_ext.box(U_WH0, U_NE_WALL, V_WH0, V_WH1, -0.048, 0.036, "Concrete")

    # 1. NW Warehouse Wall (V13 -> V0 & V5 -> V6, v = V_WH1)
    b_ext.box(U_WH0 + WT + 0.008, U_OF0 - 0.008, V_WH1 - WT, V_WH1, 0.044, 0.844, "Concrete")
    b_ext.box(U_WH0 + WT + 0.008, U_OF0 - 0.008, V_WH1 - WT, V_WH1, 0.852, Z_EAVE - 0.008, "MetalTaupe")
    b_ext.box(U_OF0 + 0.008, U_NOTCH - 0.008, V_WH1 - WT, V_WH1, Z_OF_PAR + 0.076, Z_EAVE - 0.008, "MetalTaupe")
    b_ext.box(U_NOTCH + 0.008, U_NOTCH + 4.80, V_WH1 - WT, V_WH1, 0.044, 2.944, "Brick")
    b_ext.box(U_NOTCH + 0.008, U_NOTCH + 4.80, V_WH1 - WT, V_WH1, 2.952, Z_EAVE - 0.008, "MetalTaupe")
    b_ext.box(U_NOTCH + 4.808, U_WH1 - 0.008, V_WH1 - WT, V_WH1, 0.044, 0.844, "Concrete")
    b_ext.box(U_NOTCH + 4.808, U_WH1 - 0.008, V_WH1 - WT, V_WH1, 0.852, Z_EAVE - 0.008, "MetalTaupe")
    for u_seg0, u_seg1 in ((U_WH0 + 0.5, U_OF0 - 0.35), (U_NOTCH + 5.2, U_WH1 - 0.45)):
        u = u_seg0
        while u < u_seg1:
            b_ext.box(u, u + 0.06, V_WH1 + 0.006, V_WH1 + 0.036, 0.88, Z_EAVE - 0.12, "MetalTaupe")
            u += 0.90

    # 2. SE Service Yard Wall (V7 -> V8, v = V_WH0, u = U_WH0..U_NE_WALL)
    b_ext.box(U_WH0 + WT + 0.008, -18.30, V_WH0, V_WH0 + WT, 0.044, 0.844, "Concrete")
    b_ext.box(-14.10, U_NE_WALL - WT - 0.008, V_WH0, V_WH0 + WT, 0.044, 0.844, "Concrete")
    b_ext.box(U_WH0 + WT + 0.008, -18.30, V_WH0, V_WH0 + WT, 0.852, Z_EAVE - 0.008, "MetalTaupe")
    b_ext.box(-18.29, -14.11, V_WH0, V_WH0 + WT, 3.75, Z_EAVE - 0.008, "MetalTaupe")
    b_ext.box(-14.10, U_NE_WALL - WT - 0.008, V_WH0, V_WH0 + WT, 0.852, Z_EAVE - 0.008, "MetalTaupe")
    _add_overhead_door(b_ext, b_gl, "v-", V_WH0, -18.20, -14.20, 0.044, 3.65, with_windows=False)
    b_ext.box(13.40, 14.55, V_WH0 - 0.05, V_WH0 - 0.008, 0.856, 2.95, "BronzeFrame")
    b_ext.box(13.10, 14.85, V_WH0 - 1.35, V_WH0 - 0.008, 0.0, 0.846, "Concrete")
    for sk in range(4):
        b_ext.box(14.86 + sk * 0.30, 15.15 + sk * 0.30, V_WH0 - 1.35, V_WH0 - 0.10, 0.0, 0.846 - (sk + 1) * 0.19, "Concrete")
    # Grounded steel pipe handrail on SE stoop stairs
    b_ext.cyl_z(14.82, V_WH0 - 1.25, 0.854, 1.78, 0.020, "SteelDark", segs=8)
    b_ext.cyl_z(15.98, V_WH0 - 1.25, 0.09, 1.02, 0.020, "SteelDark", segs=8)
    b_ext.cyl_axis((14.82, V_WH0 - 1.25, 1.78), (15.98, V_WH0 - 1.25, 1.02), 0.022, "SteelDark", segs=8)
    u = U_WH0 + 0.55
    while u < U_NE_WALL - 0.55:
        if not (-18.6 < u < -13.8) and not (13.0 < u < 15.0):
            b_ext.box(u, u + 0.06, V_WH0 - 0.036, V_WH0 - 0.006, 0.88, Z_EAVE - 0.12, "MetalTaupe")
        u += 0.90

    # 3. SW Gable End Wall (u = U_WH0) + Raised Concrete Loading Dock Projection (V9-V12)
    b_ext.box(U_WH0, U_WH0 + WT, V_WH0, V_DK0 - 0.008, 0.044, 0.844, "Concrete")
    b_ext.box(U_WH0, U_WH0 + WT, V_DK1 + 0.008, V_WH1, 0.044, 0.844, "Concrete")
    b_ext.box(U_WH0, U_WH0 + WT, V_WH0, -2.30, 0.852, Z_EAVE - 0.008, "MetalTaupe")
    b_ext.box(U_WH0, U_WH0 + WT, -2.29, 1.89, 4.05, Z_EAVE - 0.008, "MetalTaupe")
    b_ext.box(U_WH0, U_WH0 + WT, 1.90, V_WH1, 0.852, Z_EAVE - 0.008, "MetalTaupe")
    b_ext.tri((U_WH0, V_WH1, Z_EAVE), (U_WH0, V_WH0, Z_EAVE), (U_WH0, 0.0, Z_RIDGE), "MetalTaupe")
    b_ext.tri((U_WH0 + WT, V_WH0, Z_EAVE), (U_WH0 + WT, V_WH1, Z_EAVE), (U_WH0 + WT, 0.0, Z_RIDGE), "Drywall")
    b_ext.box(U_DK0, U_DK1 - 0.008, V_DK0, V_DK1, 0.028, Z_DOCK, "Concrete")
    _add_overhead_door(b_ext, b_gl, "u-", U_WH0, -2.20, 1.80, Z_DOCK, 3.95, with_windows=False)
    b_ext.box(U_WH0 - 0.06, U_WH0 - 0.008, 2.30, 3.30, Z_DOCK + 0.008, Z_DOCK + 2.15, "BronzeFrame")
    b_ext.box(U_DK0 - 0.10, U_DK1 - 0.008, V_DK0 - 0.20, V_DK1 + 0.20, 4.15, 4.30, "SteelDark")
    for dk_v in (V_DK0 + 0.20, V_DK1 - 0.20):
        b_ext.cyl_z(U_DK0 + 0.18, dk_v, Z_DOCK + 0.008, 4.142, 0.06, "SteelDark", segs=8)
    for sk in range(5):
        b_ext.box(U_DK0 + 0.20, U_DK1 - 0.20, V_DK1 + 0.008 + sk * 0.30, V_DK1 + (sk + 1) * 0.30, 0.028, Z_DOCK - (sk + 1) * 0.19, "Concrete")
    # Grounded vertical stanchion posts + rails on SW dock stairs & side guardrail!
    for hu in (U_DK0 + 0.24, U_DK1 - 0.24):
        b_ext.cyl_z(hu, V_DK1 - 0.06, Z_DOCK + 0.008, Z_DOCK + 0.92, 0.020, "SteelDark", segs=8)
        b_ext.cyl_z(hu, V_DK1 + 1.44, 0.12, 0.92, 0.020, "SteelDark", segs=8)
        b_ext.cyl_axis((hu, V_DK1 - 0.06, Z_DOCK + 0.92), (hu, V_DK1 + 1.44, 0.92), 0.022, "SteelDark", segs=8)
    for pu_g in (U_DK0 + 0.18, U_DK0 + 1.30, U_DK1 - 0.16):
        b_ext.cyl_z(pu_g, V_DK0 + 0.12, Z_DOCK + 0.008, Z_DOCK + 0.96, 0.020, "SteelDark", segs=8)
    b_ext.cyl_axis((U_DK0 + 0.18, V_DK0 + 0.12, Z_DOCK + 0.96), (U_DK1 - 0.16, V_DK0 + 0.12, Z_DOCK + 0.96), 0.024, "SteelDark", segs=8)
    b_ext.cyl_axis((U_DK0 + 0.18, V_DK0 + 0.12, Z_DOCK + 0.50), (U_DK1 - 0.16, V_DK0 + 0.12, Z_DOCK + 0.50), 0.018, "SteelDark", segs=8)

    # 4. NE Recessed Covered 4-Bay Loading Dock & Drive-In Portico (u = U_NE_WALL..U_WH1)
    b_ext.tri((U_NE_WALL, V_WH0, Z_EAVE), (U_NE_WALL, V_WH1, Z_EAVE), (U_NE_WALL, 0.0, Z_RIDGE), "MetalTaupe")
    b_ext.tri((U_NE_WALL - WT, V_WH1, Z_EAVE), (U_NE_WALL - WT, V_WH0, Z_EAVE), (U_NE_WALL - WT, 0.0, Z_RIDGE), "Drywall")
    b_ext.box(U_NE_WALL + 0.008, U_WH1 - 0.20, V_WH0 + 0.15, 6.40, 0.028, Z_DOCK, "Concrete")
    for sk in range(5):
        b_ext.box(U_NE_WALL + 0.25, U_NE_WALL + 1.65, 6.408 + sk * 0.30, 6.40 + (sk + 1) * 0.30, 0.028, Z_DOCK - (sk + 1) * 0.19, "Concrete")
    # Grounded vertical stanchion posts + rail on NE dock stairs!
    b_ext.cyl_z(U_NE_WALL + 1.55, 6.32, Z_DOCK + 0.008, Z_DOCK + 0.92, 0.020, "SteelDark", segs=8)
    b_ext.cyl_z(U_NE_WALL + 1.55, 7.82, 0.12, 0.92, 0.020, "SteelDark", segs=8)
    b_ext.cyl_axis((U_NE_WALL + 1.55, 6.32, Z_DOCK + 0.92), (U_NE_WALL + 1.55, 7.82, 0.92), 0.022, "SteelDark", segs=8)
    for bv in (-12.5, -8.5, -6.2, -2.2, 0.2, 4.2):
        b_ext.box(U_WH1 - 0.192, U_WH1 - 0.06, bv - 0.14, bv + 0.14, Z_DOCK - 0.42, Z_DOCK - 0.04, "TireRubber")
    ne_doors = [(-12.2, -8.8, Z_DOCK, 4.05, False), (-5.9, -2.5, Z_DOCK, 4.05, False),
                (0.4, 3.8, Z_DOCK, 4.05, False), (9.2, 13.4, 0.044, 3.65, True)]
    cur_v = V_WH0
    for d0, d1, dz0, dz1, has_w in ne_doors:
        b_ext.box(U_NE_WALL - WT, U_NE_WALL, cur_v, d0 - 0.098, 0.044, Z_EAVE - 0.008, "MetalTaupe")
        if dz0 > 0.1:
            b_ext.box(U_NE_WALL - WT, U_NE_WALL, d0 - 0.09, d1 + 0.09, 0.044, dz0 - 0.008, "Concrete")
        b_ext.box(U_NE_WALL - WT, U_NE_WALL, d0 - 0.09, d1 + 0.09, dz1 + 0.098, Z_EAVE - 0.008, "MetalTaupe")
        _add_overhead_door(b_ext, b_gl, "u+", U_NE_WALL, d0, d1, dz0, dz1, with_windows=has_w)
        cur_v = d1 + 0.098
    b_ext.box(U_NE_WALL - WT, U_NE_WALL, cur_v, V_WH1 - WT - 0.008, 0.044, Z_EAVE - 0.008, "MetalTaupe")
    b_ext.box(U_NE_WALL + 0.008, U_NE_WALL + 0.06, 5.00, 5.95, Z_DOCK + 0.008, Z_DOCK + 2.15, "BronzeFrame")
    for cv_c in (V_WH0 + 0.25, -6.5, 6.2, V_WH1 - 0.42):
        zc_bot = Z_DOCK + 0.008 if cv_c < 6.35 else 0.028
        b_ext.box(U_WH1 - 0.30, U_WH1 - 0.08, cv_c - 0.11, cv_c + 0.11, zc_bot, roof_z_wh(cv_c) - 0.16, "MetalTaupe")
    b_ext.tri((U_WH1, V_WH0, Z_EAVE), (U_WH1, V_WH1, Z_EAVE), (U_WH1, 0.0, Z_RIDGE), "MetalTaupe")
    b_ext.tri((U_WH1 - 0.14, V_WH1, Z_EAVE), (U_WH1 - 0.14, V_WH0, Z_EAVE), (U_WH1 - 0.14, 0.0, Z_RIDGE), "TrimWhite")

    # 5. True Low-Slope Gable Standing-Seam Metal Roof
    ru0, ru1 = U_WH0 - 0.16, U_WH1 + 0.16
    rt = 0.14
    for va, vb, za, zb in ((V_WH0 - 0.14, 0.0, Z_EAVE, Z_RIDGE), (0.0, V_WH1 + 0.14, Z_RIDGE, Z_EAVE)):
        b_ext.quad((ru0, va, za + rt), (ru1, va, za + rt), (ru1, vb, zb + rt), (ru0, vb, zb + rt), "RoofMetal")
        b_ext.quad((ru0, va, za), (ru0, vb, zb), (ru1, vb, zb), (ru1, va, za), "TrimWhite")
        b_ext.quad((ru0, va, za), (ru0, va, za + rt), (ru0, vb, zb + rt), (ru0, vb, zb), "TrimWhite")
        b_ext.quad((ru1, va, za), (ru1, vb, zb), (ru1, vb, zb + rt), (ru1, va, za + rt), "TrimWhite")
    b_ext.box(ru0, ru1, -0.18, 0.18, Z_RIDGE + rt + 0.008, Z_RIDGE + rt + 0.08, "TrimWhite")
    b_ext.box(ru0, ru1, V_WH0 - 0.25, V_WH0 - 0.148, Z_EAVE - 0.06, Z_EAVE + rt + 0.02, "TrimWhite")
    b_ext.box(ru0, ru1, V_WH1 + 0.148, V_WH1 + 0.25, Z_EAVE - 0.06, Z_EAVE + rt + 0.02, "TrimWhite")

    # 6. Rooftop Mechanicals (Exact match to Esri z19 aerial!)
    for ru_c in (11.8, 15.6):
        z_rb = roof_z_wh(-9.0) + rt
        b_ext.box(ru_c - 1.25, ru_c + 1.25, -10.4, -7.6, z_rb - 0.18, z_rb + 1.044, "HVACBody")
        b_ext.box(ru_c - 1.10, ru_c + 1.10, -10.2, -7.8, z_rb + 1.052, z_rb + 1.16, "SteelDark")
        for lz in range(4):
            b_ext.box(ru_c + 1.258, ru_c + 1.295, -10.1, -7.9, z_rb + 0.15 + lz * 0.20, z_rb + 0.23 + lz * 0.20, "SteelDark")
    for vu in (-24.0, -16.0, -8.0, 2.0, 12.0, 22.0):
        zv = roof_z_wh(9.5) + rt
        b_ext.box(vu - 0.38, vu + 0.38, 9.12, 9.88, zv - 0.12, zv + 0.414, "SteelGalv")
        b_ext.box(vu - 0.48, vu + 0.48, 9.02, 9.98, zv + 0.422, zv + 0.50, "TrimWhite")


def _build_site_context(b_ext):
    """Tight, clean immediate site apron, entry sidewalk, monument plaque, foundation plantings & outdoor HVAC."""
    b_ext.box(U_NOTCH + 0.04, U_NOTCH + 11.5, 19.35, 21.85, -0.026, 0.028, "ConcreteWalk")
    b_ext.box(U_OF1 + 0.04, U_OF1 + 1.85, V_NOTCH_N + 0.04, V_OF1 + 0.19, -0.022, 0.026, "Mulch")
    b_ext.box(U_OF0 - 0.20, U_OF1 + 1.85, V_OF1 + 0.20, V_OF1 + 1.90, -0.022, 0.026, "Mulch")
    for idx, sv in enumerate((23.1, 24.7, 26.3, 27.9, 29.5, 31.1)):
        add_organic_shrub(b_ext, U_OF1 + 0.95, sv, 0.032, rad=0.62, h=0.64, seed=idx, with_flowers=True)
    for idx, su in enumerate((-2.2, 0.4, 3.0, 5.6, 8.2, 11.4, 15.2, 17.5)):
        add_organic_shrub(b_ext, su, V_OF1 + 1.05, 0.032, rad=0.64, h=0.72, seed=idx + 12, with_flowers=(idx % 2 == 0))
    b_ext.box(22.60, 23.02, 22.35, 24.45, 0.0, 0.474, "Concrete")
    b_ext.box(22.64, 22.98, 22.45, 24.35, 0.482, 1.474, "ConcreteWalk")
    b_ext.box(22.58, 23.04, 22.38, 24.42, 1.482, 1.58, "Concrete")
    b_ext.sign_quad((23.005, 22.58, 0.58), (23.005, 24.22, 0.58), (23.005, 24.22, 1.40), (23.005, 22.58, 1.40), "TexMonument")
    b_ext.sign_quad((22.615, 24.22, 0.58), (22.615, 22.58, 0.58), (22.615, 22.58, 1.40), (22.615, 24.22, 1.40), "TexMonument")
    b_ext.box(U_WH1 + 0.02, U_WH1 + 4.80, V_WH0, V_WH1, -0.026, 0.02, "ConcreteWalk")
    b_ext.box(U_DK0 - 3.60, U_WH0 - 0.02, V_DK0 - 2.0, V_DK1 + 2.5, -0.026, 0.02, "ConcreteWalk")
    b_ext.box(-10.8, -7.4, V_WH1 + 0.15, V_WH1 + 1.45, -0.022, 0.074, "Concrete")
    for cu_h in (-9.9, -8.3):
        b_ext.box(cu_h - 0.52, cu_h + 0.52, V_WH1 + 0.28, V_WH1 + 1.28, 0.082, 1.174, "HVACBody")
        b_ext.cyl_z(cu_h, V_WH1 + 0.78, 1.182, 1.24, 0.36, "SteelDark", segs=12)


def build_exterior(coll, mats):
    b_ext = BMBuilder("PVAB_Exterior_Shell", mats)
    b_gl = BMBuilder("PVAB_Exterior_Glazing", mats)
    _build_office_wing(b_ext, b_gl)
    _build_warehouse_hall(b_ext, b_gl)
    _build_site_context(b_ext)
    return [b_ext.finalize(coll), b_gl.finalize(coll)]
