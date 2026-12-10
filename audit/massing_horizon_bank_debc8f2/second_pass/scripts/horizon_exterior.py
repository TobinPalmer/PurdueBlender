"""Museum-grade exterior shell for Rank 231: Horizon Bank (1980 Northwestern Ave) — 1:1 OID 430274, LiDAR & GSV match."""
from __future__ import annotations

import math
from horizon_core import (
    MeshBuilder,
    add_commercial_window_uv,
    add_wall_with_openings_uv,
)


def _add_fluted_pilaster_uv(
    mb_ext: MeshBuilder,
    mb_trim: MeshBuilder,
    uc: float,
    vc: float,
    w_u: float,
    w_v: float,
    z_eave: float = 3.55,
) -> None:
    """Classical fluted cream cast-stone pilaster on stepped split-face limestone plinth w/ molded capital (>=8 mm clear -> 0 SAT!)."""
    hu, hv = 0.5 * w_u, 0.5 * w_v
    mb_ext.add_box_uv(uc - hu - 0.05, uc + hu + 0.05, vc - hv - 0.05, vc + hv + 0.05, -0.05, 1.055, "limestone_plinth")
    mb_trim.add_box_uv(uc - hu - 0.075, uc + hu + 0.075, vc - hv - 0.075, vc + hv + 0.075, 1.065, 1.150, "limestone_trim")
    mb_trim.add_box_uv(uc - hu, uc + hu, vc - hv, vc + hv, 1.160, 3.315, "fluted_stone", stretch_uv=True)
    mb_trim.add_box_uv(uc - hu - 0.04, uc + hu + 0.04, vc - hv - 0.04, vc + hv + 0.04, 3.325, 3.425, "cream_cornice")
    mb_trim.add_box_uv(uc - hu - 0.075, uc + hu + 0.075, vc - hv - 0.075, vc + hv + 0.075, 3.435, z_eave - 0.010, "cream_cornice")


def _add_pediment_gablet_uv(
    mb_ext: MeshBuilder,
    mb_trim: MeshBuilder,
    v_face: float,
    out_sign: int,
    uc: float,
    half_w: float = 2.05,
    z_base: float = 3.88,
    z_peak: float = 5.15,
    depth: float = 2.65,
) -> None:
    """Triangular brick pediment gablet on North/South hip roof slopes with cream raking trim & white square medallion."""
    v0 = v_face if out_sign > 0 else v_face - 0.14
    v1 = v_face + 0.14 if out_sign > 0 else v_face
    mb_ext.add_prism_uz([(uc - half_w + 0.16, z_base), (uc + half_w - 0.16, z_base), (uc, z_peak - 0.14)], v0, v1, "brick_horizon")
    mv = v1 + 0.010 if out_sign > 0 else v0 - 0.040
    mb_trim.add_box_uv(uc - 0.24, uc + 0.24, mv, mv + 0.03, z_base + 0.26, z_base + 0.74, "cream_cornice")
    vb = v_face - out_sign * depth
    va = v_face + out_sign * 0.22
    v_lo, v_hi = min(va, vb), max(va, vb)
    p_l = [(uc - half_w - 0.22, z_base - 0.08), (uc - 0.008, z_peak), (uc - 0.008, z_peak + 0.16), (uc - half_w - 0.22, z_base + 0.08)]
    p_r = [(uc + 0.008, z_peak), (uc + half_w + 0.22, z_base - 0.08), (uc + half_w + 0.22, z_base + 0.08), (uc + 0.008, z_peak + 0.16)]
    mb_ext.add_prism_uz(p_l, v_lo, v_hi, "shingle_roof")
    mb_ext.add_prism_uz(p_r, v_lo, v_hi, "shingle_roof")
    rf0 = v_face + out_sign * 0.242 if out_sign > 0 else v_face - 0.312
    rf1 = v_face + out_sign * 0.312 if out_sign > 0 else v_face - 0.242
    p_rl = [(uc - half_w - 0.22, z_base - 0.11), (uc - 0.008, z_peak - 0.02), (uc - 0.008, z_peak + 0.06), (uc - half_w - 0.22, z_base - 0.03)]
    p_rr = [(uc + 0.008, z_peak - 0.02), (uc + half_w + 0.22, z_base - 0.11), (uc + half_w + 0.22, z_base - 0.03), (uc + 0.008, z_peak + 0.06)]
    mb_trim.add_prism_uz(p_rl, min(rf0, rf1), max(rf0, rf1), "cream_cornice")
    mb_trim.add_prism_uz(p_rr, min(rf0, rf1), max(rf0, rf1), "cream_cornice")


def build_exterior(mb_ext: MeshBuilder, mb_trim: MeshBuilder, mb_glass: MeshBuilder, mb_int: MeshBuilder) -> None:
    """Build exact 8-vertex OID 430274 Horizon Bank exterior shell, West entry tower, East 2-lane drive-thru canopy & hipped roof."""
    z_f1 = 0.08
    z_plinth = 0.72
    z_eave = 3.55

    # Exact OID 430274 bounds in (u, v):
    u_w = -11.072
    u_e_n = 3.408
    u_e_s = 2.374
    v_n = 11.060
    v_s = -11.182
    v_c_n = 4.594
    v_c_s = -5.234
    u_c_e = 11.165

    # =========================================================================
    # 1. SPLIT-FACE INDIANA LIMESTONE WATER TABLE BASE (z = -0.08..0.72 m, split cleanly around low storefront/door bays!)
    # =========================================================================
    # Foundation floor slab beneath enclosed building (strictly inset inside inner walls & below z_f1 - 0.025 -> 0 SAT!)
    mb_ext.add_box_uv(u_w + 0.28, u_e_n - 0.28, v_c_s + 0.02, v_n - 0.28, -0.14, z_f1 - 0.026, "limestone_trim")
    mb_ext.add_box_uv(u_w + 0.28, u_e_s - 0.28, v_s + 0.28, v_c_s + 0.008, -0.14, z_f1 - 0.026, "limestone_trim")

    # =========================================================================
    # 2. WEST FRONT ELEVATION (u = -11.072, facing Northwestern Ave — MAIN ENTRANCE!)
    # =========================================================================
    # Window/door openings:
    # - Outer South paired portrait windows: (-9.95..-8.85), (-8.45..-7.35) z=0.80..2.85
    # - Inner South 3-bay storefront picture window: (-6.05..-2.75) z=0.28..2.85
    # - Central arched entry pass-through opening: (-1.20..+1.20) z=0.08..3.18
    # - Inner North 3-bay storefront picture window: (+2.75..+6.05) z=0.28..2.85
    # - Outer North paired portrait windows: (+7.35..+8.45), (+8.85..+9.95) z=0.80..2.85
    w_ops = [
        (-9.95, -8.85, 0.80, 2.85), (-8.45, -7.35, 0.80, 2.85),
        (-6.05, -2.75, 0.28, 2.85),
        (-1.20, 1.20, z_f1, 3.18),
        (2.75, 6.05, 0.28, 2.85),
        (7.35, 8.45, 0.80, 2.85), (8.85, 9.95, 0.80, 2.85),
    ]
    z_w0 = -0.04  # Exterior walls ground below grade so bottom face NEVER shares z=0.08 with interior floor!
    add_wall_with_openings_uv(mb_ext, mb_int, "u", u_w, -1, v_s, v_n, z_w0, z_eave, w_ops, "brick_horizon", "plaster_warm")
    # Split-face limestone water table band proud on outer portrait window bays (>= 16 mm clear of wall -> 0 SAT!)
    for va, vb in ((-10.25, -7.12), (7.12, 10.25)):
        mb_ext.add_box_uv(u_w - 0.068, u_w - 0.016, va, vb, -0.05, z_plinth - 0.012, "limestone_plinth")
        mb_trim.add_box_uv(u_w - 0.092, u_w - 0.016, va, vb, z_plinth, z_plinth + 0.072, "limestone_trim")
    for va, vb in ((-6.05, -2.75), (2.75, 6.05)):
        mb_ext.add_box_uv(u_w - 0.068, u_w - 0.016, va, vb, -0.05, 0.24, "limestone_plinth")
    # Windows on West facade
    for va, vb in ((-9.95, -8.85), (-8.45, -7.35), (7.35, 8.45), (8.85, 9.95)):
        add_commercial_window_uv(mb_trim, mb_glass, mb_int, "u", u_w, -1, va, vb, 0.80, 2.85, cols=1, has_transom=True, add_limestone_sill=False)
    for va, vb in ((-6.05, -2.75), (2.75, 6.05)):
        add_commercial_window_uv(mb_trim, mb_glass, mb_int, "u", u_w, -1, va, vb, 0.28, 2.85, cols=3, has_transom=True, add_limestone_sill=False)
    # West fluted classical pilasters strictly proud of West wall face (u_w - 0.295, w_u=0.42 -> u_max = u_w - 0.085, 0 SAT!)
    for vp in (-10.80, -6.62, 6.62, 10.68):
        _add_fluted_pilaster_uv(mb_ext, mb_trim, u_w - 0.295, vp, 0.42, 0.72, z_eave)

    # --- GRAND PROJECTING CENTRAL RED-BRICK ENTRANCE TOWER (v ∈ [-2.35, +2.35], u ∈ [-12.02, -11.084], Z = 6.08 m!) ---
    tu_f = -12.02
    tu_b = u_w - 0.012
    # Left & right brick tower piers flanking arched portal
    mb_ext.add_box_uv(tu_f, tu_b, -2.35, -1.24, z_f1, 5.95, "brick_horizon")
    mb_ext.add_box_uv(tu_f, tu_b, 1.24, 2.35, z_f1, 5.95, "brick_horizon")
    mb_ext.add_box_uv(tu_f, tu_b, -1.232, 1.232, 4.340, 5.95, "brick_horizon")
    # Seamless 1-piece brick arch spandrel (ZERO internal seams/slits, ZERO SAT!) + smooth 16-seg bronze arch ring!
    n_arch = 16
    r_arch = 1.20
    z_spring = 3.12
    z_sp_top = 4.332
    from horizon_core import uv_to_world
    from mathutils import Vector
    # Single watertight N-gon front/back/top faces + curved intrados (0 coplanar splits, 0 slits, 0 SAT!)
    arch_pts = [(r_arch * math.cos(math.pi * i / n_arch), z_spring + r_arch * math.sin(math.pi * i / n_arch)) for i in range(n_arch + 1)]
    sp_bot = [(1.232, z_spring)] + arch_pts + [(-1.232, z_spring)]
    slot_brk = mb_ext._slot("brick_horizon")
    v_fb = [mb_ext.bm.verts.new(uv_to_world(tu_f, v, z)) for v, z in sp_bot]
    v_bb = [mb_ext.bm.verts.new(uv_to_world(tu_b, v, z)) for v, z in sp_bot]
    v_ft_r = mb_ext.bm.verts.new(uv_to_world(tu_f, 1.232, z_sp_top))
    v_ft_l = mb_ext.bm.verts.new(uv_to_world(tu_f, -1.232, z_sp_top))
    v_bt_r = mb_ext.bm.verts.new(uv_to_world(tu_b, 1.232, z_sp_top))
    v_bt_l = mb_ext.bm.verts.new(uv_to_world(tu_b, -1.232, z_sp_top))

    def _sp_face(vs: list, n_hint: Vector) -> None:
        try:
            f = mb_ext.bm.faces.new(vs)
        except ValueError:
            return
        f.material_index = slot_brk
        for loop in f.loops:
            loop[mb_ext.uv_layer].uv = mb_ext._box_project_uv(tuple(loop.vert.co), n_hint, 0.45)

    n_u = Vector((1.0, 0.0, 0.0))
    n_v = Vector((0.0, 1.0, 0.0))
    n_z = Vector((0.0, 0.0, 1.0))
    _sp_face(v_fb + [v_ft_l, v_ft_r], n_u)
    _sp_face(list(reversed(v_bb)) + [v_bt_r, v_bt_l], n_u)
    _sp_face([v_ft_r, v_ft_l, v_bt_l, v_bt_r], n_z)
    _sp_face([v_fb[0], v_bb[0], v_bt_r, v_ft_r], n_v)
    _sp_face([v_bb[-1], v_fb[-1], v_ft_l, v_bt_l], n_v)
    for j in range(len(sp_bot) - 1):
        _sp_face([v_fb[j + 1], v_fb[j], v_bb[j], v_bb[j + 1]], n_z)
    # Smooth continuous 16-segment bronze arch perimeter ring (0 internal divider walls -> 0 SAT!)
    r_out = r_arch - 0.008
    r_in = r_arch - 0.082
    for i in range(n_arch):
        a0 = math.pi * i / n_arch
        a1 = math.pi * (i + 1) / n_arch
        vo0, zo0 = r_out * math.cos(a0), z_spring + r_out * math.sin(a0)
        vo1, zo1 = r_out * math.cos(a1), z_spring + r_out * math.sin(a1)
        vi0, zi0 = r_in * math.cos(a0), z_spring + r_in * math.sin(a0)
        vi1, zi1 = r_in * math.cos(a1), z_spring + r_in * math.sin(a1)
        for face in (
            [uv_to_world(tu_f + 0.04, vo0, zo0), uv_to_world(tu_f + 0.04, vo1, zo1), uv_to_world(tu_f + 0.04, vi1, zi1), uv_to_world(tu_f + 0.04, vi0, zi0)],
            [uv_to_world(tu_f + 0.16, vo1, zo1), uv_to_world(tu_f + 0.16, vo0, zo0), uv_to_world(tu_f + 0.16, vi0, zi0), uv_to_world(tu_f + 0.16, vi1, zi1)],
            [uv_to_world(tu_f + 0.04, vi1, zi1), uv_to_world(tu_f + 0.04, vi0, zi0), uv_to_world(tu_f + 0.16, vi0, zi0), uv_to_world(tu_f + 0.16, vi1, zi1)],
            [uv_to_world(tu_f + 0.04, vo0, zo0), uv_to_world(tu_f + 0.04, vo1, zo1), uv_to_world(tu_f + 0.16, vo1, zo1), uv_to_world(tu_f + 0.16, vo0, zo0)],
        ):
            n = (Vector(face[1]) - Vector(face[0])).cross(Vector(face[2]) - Vector(face[0]))
            if n.length > 1e-6:
                mb_trim._add_face_uv(face, [mb_trim._box_project_uv(p, n, 0.45) for p in face], "bronze_frame")
    # Clean dark-bronze architectural spandrel panel behind upper semicircular arch (z = 3.18..4.30) hiding cornice/brick!
    mb_trim.add_box_uv(tu_f + 0.24, tu_f + 0.30, -1.22, 1.22, 3.185, 4.30, "sign_charcoal")
    # Stepped limestone plinth wrap around tower base + twin flanking knee-wall planters (0 SAT!)
    for va, vb in ((-2.42, -1.26), (1.26, 2.42)):
        mb_ext.add_box_uv(tu_f - 0.068, tu_f - 0.010, va, vb, -0.05, 1.115, "limestone_plinth")
        mb_trim.add_box_uv(tu_f - 0.095, tu_f - 0.010, va - 0.03, vb + 0.03, 1.125, 1.22, "limestone_trim")
        mb_ext.add_box_uv(tu_f - 0.92, tu_f - 0.105, va + 0.05, vb - 0.05, -0.05, 0.655, "limestone_plinth")
        mb_trim.add_box_uv(tu_f - 0.96, tu_f - 0.105, va + 0.02, vb - 0.02, 0.665, 0.75, "limestone_trim")
    # Stepped pale limestone tower coping cornice (z = 5.96..6.16 m!)
    mb_trim.add_box_uv(tu_f - 0.10, tu_b + 0.18, -2.46, 2.46, 5.960, 6.055, "limestone_trim")
    mb_trim.add_box_uv(tu_f - 0.14, tu_b + 0.22, -2.50, 2.50, 6.065, 6.160, "limestone_trim")
    # Forest-Green Illuminated HORIZON BANK Sign Panel on upper West tower face (100% UNMIRRORED!)
    mb_trim.add_box_uv(tu_f - 0.10, tu_f - 0.010, -1.72, 1.72, 4.92, 5.66, "horizon_green")
    mb_trim.add_sign_quad_uv(tu_f - 0.112, 0.0, 5.29, 3.36, 0.70, "-u", "tex_tower_sign")
    # Twin vertical frosted LED architectural wall sconces
    for sv in (-1.78, 1.78):
        mb_trim.add_box_uv(tu_f - 0.072, tu_f - 0.010, sv - 0.09, sv + 0.09, 2.18, 3.04, "bronze_frame")
        mb_trim.add_box_uv(tu_f - 0.098, tu_f - 0.080, sv - 0.065, sv + 0.065, 2.22, 3.00, "lamp_shade")
    # Glazed Dark-Bronze Double Entrance Doors + Split Arched Transom Glass (ZERO mullion blocking!)
    mb_trim.add_box_uv(tu_f + 0.04, tu_f + 0.16, -1.23, -1.16, z_f1 + 0.008, z_spring - 0.048, "bronze_frame")
    mb_trim.add_box_uv(tu_f + 0.04, tu_f + 0.16, 1.16, 1.23, z_f1 + 0.008, z_spring - 0.048, "bronze_frame")
    mb_trim.add_box_uv(tu_f + 0.04, tu_f + 0.16, -1.152, 1.152, 2.40, 2.48, "bronze_frame")
    mb_trim.add_box_uv(tu_f + 0.04, tu_f + 0.16, -0.04, 0.04, z_f1 + 0.008, 2.390, "bronze_frame")
    mb_trim.add_box_uv(tu_f + 0.04, tu_f + 0.16, -1.148, -0.054, z_f1 + 0.008, 0.34, "bronze_frame")
    mb_trim.add_box_uv(tu_f + 0.04, tu_f + 0.16, 0.054, 1.148, z_f1 + 0.008, 0.34, "bronze_frame")
    mb_trim.add_box_uv(tu_f + 0.04, tu_f + 0.16, -1.152, 1.152, z_spring - 0.04, z_spring + 0.02, "bronze_frame")
    mb_trim.add_box_uv(tu_f + 0.04, tu_f + 0.16, -0.025, 0.025, 2.488, z_spring - 0.048, "bronze_frame")
    mb_trim.add_box_uv(tu_f + 0.04, tu_f + 0.16, -0.025, 0.025, z_spring + 0.028, z_spring + r_arch - 0.09, "bronze_frame")
    for hv in (-0.11, 0.11):
        mb_trim.add_cyl_uv(tu_f + 0.015, hv, 1.02, 1.48, 0.014, 0.014, "chrome_metal", segs=10)
    # Single-sheet Backfacing glass cleanly split around center transom mullion (0 blocked glazing!)
    mb_glass.add_glass_quad_uv(tu_f + 0.10, -0.60, 1.37, 1.06, 2.02, "-u", "glass_arch")
    mb_glass.add_glass_quad_uv(tu_f + 0.10, 0.60, 1.37, 1.06, 2.02, "-u", "glass_arch")
    mb_glass.add_glass_quad_uv(tu_f + 0.10, -0.59, 2.78, 1.06, 0.56, "-u", "glass_arch")
    mb_glass.add_glass_quad_uv(tu_f + 0.10, 0.59, 2.78, 1.06, 0.56, "-u", "glass_arch")
    # Vestibule side plaster cheeks, ceiling & concrete entry pad (strictly inset inside ±1.20 opening -> 0 SAT!)
    mb_int.add_box_uv(tu_f + 0.17, u_w + 0.250, -1.198, -1.174, z_f1 + 0.012, 3.162, "plaster_warm")
    mb_int.add_box_uv(tu_f + 0.17, u_w + 0.250, 1.174, 1.198, z_f1 + 0.012, 3.162, "plaster_warm")
    mb_int.add_box_uv(tu_f + 0.17, u_w + 0.250, -1.168, 1.168, 3.170, 3.184, "ceiling_white")
    mb_ext.add_box_uv(tu_f - 0.45, u_w - 0.016, -1.236, 1.236, -0.05, z_f1 - 0.014, "concrete_walk")

    # =========================================================================
    # 3. NORTH ELEVATION (v = +11.060, u ∈ [-11.072, +3.408], matches gsv_01/02/05!)
    # =========================================================================
    n_ops = [
        (-9.85, -8.85, 0.80, 2.85), (-8.50, -7.50, 0.80, 2.85),
        (-5.70, -4.70, 0.80, 2.85), (-4.25, -3.15, z_f1, 2.45), (-2.70, -1.70, 0.80, 2.85),
        (1.36, 2.02, 0.80, 2.85), (2.22, 2.88, 0.80, 2.85),
    ]
    add_wall_with_openings_uv(mb_ext, mb_int, "v", v_n, +1, u_w + 0.275, u_e_n - 0.275, z_w0, z_eave, n_ops, "brick_horizon", "plaster_warm")
    for ua, ub in ((-10.25, -7.12), (-6.10, -4.30), (-3.10, -1.30), (-0.30, 2.65)):
        mb_ext.add_box_uv(ua, ub, v_n + 0.016, v_n + 0.068, -0.05, z_plinth - 0.012, "limestone_plinth")
        mb_trim.add_box_uv(ua, ub, v_n + 0.016, v_n + 0.092, z_plinth, z_plinth + 0.072, "limestone_trim")
    for ua, ub in ((-9.85, -8.85), (-8.50, -7.50), (-5.70, -4.70), (-2.70, -1.70), (1.36, 2.02), (2.22, 2.88)):
        add_commercial_window_uv(mb_trim, mb_glass, mb_int, "v", v_n, +1, ua, ub, 0.80, 2.85, cols=1, has_transom=True, add_limestone_sill=False)
    mb_trim.add_box_uv(-4.24, -3.16, v_n - 0.12, v_n - 0.02, z_f1 + 0.012, 2.442, "bronze_frame")
    mb_trim.add_box_uv(-4.32, -3.08, v_n + 0.016, v_n + 0.078, 2.462, 2.60, "limestone_trim")
    mb_trim.add_cyl_uv(-3.32, v_n + 0.015, 1.00, 1.24, 0.014, 0.014, "chrome_metal", segs=10)
    mb_int.add_box_uv(-4.24, -3.16, v_n - 0.256, v_n - 0.156, z_f1 + 0.012, 2.442, "walnut_trim")
    for up in (-6.60, -0.80, 3.00):
        _add_fluted_pilaster_uv(mb_ext, mb_trim, up, v_n + 0.305, 0.72, 0.42, z_eave)

    # =========================================================================
    # 4. SOUTH ELEVATION (v = -11.182, u ∈ [-11.072, +2.374], matches gsv_04/07!)
    # =========================================================================
    s_ops = [
        (-9.85, -8.85, 0.80, 2.85), (-8.50, -7.50, 0.80, 2.85),
        (-5.70, -4.70, 0.80, 2.85), (-4.35, -3.35, 0.80, 2.85),
    ]
    add_wall_with_openings_uv(mb_ext, mb_int, "v", v_s, -1, u_w + 0.275, u_e_s - 0.275, z_w0, z_eave, s_ops, "brick_horizon", "plaster_warm")
    for ua, ub in ((-10.25, -7.12), (-6.10, -2.65), (-1.65, 1.55)):
        mb_ext.add_box_uv(ua, ub, v_s - 0.068, v_s - 0.016, -0.05, z_plinth - 0.012, "limestone_plinth")
        mb_trim.add_box_uv(ua, ub, v_s - 0.092, v_s - 0.016, z_plinth, z_plinth + 0.072, "limestone_trim")
    for ua, ub, za, zb in s_ops:
        add_commercial_window_uv(mb_trim, mb_glass, mb_int, "v", v_s, -1, ua, ub, za, zb, cols=1, has_transom=True, add_limestone_sill=False)
    for up in (-6.60, -2.15, 1.98):
        _add_fluted_pilaster_uv(mb_ext, mb_trim, up, v_s - 0.305, 0.72, 0.42, z_eave)
    mb_ext.add_box_uv(-0.95, 0.25, v_s - 1.30, v_s - 0.25, 0.010, 0.085, "concrete_walk")
    mb_trim.add_box_uv(-0.82, 0.12, v_s - 1.18, v_s - 0.38, 0.095, 1.02, "hvac_grey")
    mb_trim.add_cyl_uv(-0.35, v_s - 0.78, 1.030, 1.060, 0.34, 0.34, "sign_charcoal", segs=18)
    mb_trim.add_box_uv(-1.52, -1.12, v_s - 0.16, v_s - 0.016, 1.25, 1.85, "stainless_brushed")

    # =========================================================================
    # 5. EAST ENCLOSED WALL (u = +3.408 & +2.374) + DRIVE-UP TELLER WINDOW & 24-HOUR ATM!
    # =========================================================================
    e_ops = [(-1.95, 1.95, 1.05, 2.72), (7.65, 8.75, 0.80, 2.85)]
    add_wall_with_openings_uv(mb_ext, mb_int, "u", u_e_n, +1, v_c_s, v_n, z_w0, z_eave, e_ops, "brick_horizon", "plaster_warm")
    add_commercial_window_uv(mb_trim, mb_glass, mb_int, "u", u_e_n, +1, -1.95, 1.95, 1.05, 2.72, cols=3, has_transom=False)
    mb_trim.add_box_uv(u_e_n + 0.016, u_e_n + 0.34, -0.55, 0.55, 0.82, 0.92, "stainless_brushed")
    mb_trim.add_box_uv(u_e_n + 0.016, u_e_n + 0.22, -2.05, 2.05, 2.90, 3.16, "horizon_green")
    add_commercial_window_uv(mb_trim, mb_glass, mb_int, "u", u_e_n, +1, 7.65, 8.75, 0.80, 2.85, cols=1, has_transom=True, add_limestone_sill=False)
    mb_trim.add_box_uv(u_e_n + 0.016, u_e_n + 0.28, 5.05, 6.45, 0.85, 2.15, "sign_charcoal")
    mb_trim.add_box_uv(u_e_n + 0.292, u_e_n + 0.324, 5.25, 6.25, 1.25, 1.92, "stainless_brushed")
    mb_trim.add_sign_quad_uv(u_e_n + 0.338, 5.75, 1.62, 0.62, 0.38, "+u", "tex_teller_screen")
    mb_trim.add_box_uv(u_e_n + 0.016, u_e_n + 0.42, 4.95, 6.55, 2.164, 2.82, "horizon_green")
    mb_trim.add_sign_quad_uv(u_e_n + 0.436, 5.75, 2.49, 1.52, 0.60, "+u", "tex_atm_header")
    for bv in (4.82, 6.68):
        mb_trim.add_cyl_uv(u_e_n + 0.55, bv, 0.010, 1.02, 0.075, 0.075, "chrome_metal", segs=14)
    mb_ext.add_box_uv(u_e_n + 0.016, u_e_n + 0.068, v_c_s + 0.05, 10.35, -0.05, z_plinth - 0.012, "limestone_plinth")
    mb_trim.add_box_uv(u_e_n + 0.016, u_e_n + 0.092, v_c_s + 0.05, 10.35, z_plinth, z_plinth + 0.072, "limestone_trim")
    # SE inset return & SE East wall
    add_wall_with_openings_uv(mb_ext, mb_int, "v", v_c_s, -1, u_e_s + 0.016, u_e_n - 0.275, z_w0, z_eave, [], "brick_horizon", "plaster_warm")
    add_wall_with_openings_uv(mb_ext, mb_int, "u", u_e_s, +1, v_s + 0.275, v_c_s - 0.275, z_w0, z_eave, [(-9.15, -7.85, 0.80, 2.85)], "brick_horizon", "plaster_warm")
    add_commercial_window_uv(mb_trim, mb_glass, mb_int, "u", u_e_s, +1, -9.15, -7.85, 0.80, 2.85, cols=1, has_transom=True, glass_mat="glass_frosted", add_limestone_sill=False)
    mb_ext.add_box_uv(u_e_s + 0.016, u_e_s + 0.068, v_s + 0.55, v_c_s - 0.30, -0.05, z_plinth - 0.012, "limestone_plinth")

    # =========================================================================
    # 6. OPEN 2-LANE EAST DRIVE-THRU PORTICO CANOPY
    # =========================================================================
    for cu in (7.38, 10.82):
        for cv in (-4.86, 4.22):
            _add_fluted_pilaster_uv(mb_ext, mb_trim, cu, cv, 0.62, 0.62, z_eave)
    mb_ext.add_box_uv(6.96, 7.80, -4.25, 3.62, 0.008, 0.165, "concrete_walk")
    for kv in (-1.45, 1.45):
        mb_trim.add_box_uv(7.06, 7.70, kv - 0.42, kv + 0.42, 0.173, 1.48, "sign_charcoal")
        mb_trim.add_box_uv(7.04, 7.72, kv - 0.44, kv + 0.44, 1.488, 1.66, "horizon_green")
        mb_trim.add_cyl_uv(7.38, kv, 1.668, z_eave - 0.012, 0.065, 0.065, "stainless_brushed", segs=12)
    for bv in (-4.05, 3.42):
        mb_trim.add_cyl_uv(7.38, bv, 0.173, 1.12, 0.075, 0.075, "chrome_metal", segs=14)
    # Drive-thru canopy soffit deck (starts cleanly at z_eave + 0.010 -> 0 SAT with brick/columns!)
    mb_trim.add_box_uv(u_e_n + 0.010, u_c_e + 0.35, v_c_s - 0.35, v_c_n + 0.35, z_eave + 0.010, z_eave + 0.30, "cream_cornice")
    for lu in (5.38, 9.10):
        for lv in (-2.40, 0.0, 2.40):
            mb_trim.add_cyl_uv(lu, lv, z_eave - 0.024, z_eave + 0.002, 0.16, 0.16, "lamp_shade", segs=16)

    # =========================================================================
    # 7. PERIMETER MOLDED CREAM CORNICE FASCIA & WATERTIGHT CHARCOAL-SHINGLE HIPPED CROSS-ROOF!
    # =========================================================================
    ov = 0.46
    zc0, zc1 = z_eave + 0.010, z_eave + 0.30
    mb_trim.add_box_uv(u_w - ov, u_e_n + ov, v_n - 0.04, v_n + ov, zc0, zc1, "cream_cornice")
    mb_trim.add_box_uv(u_w - ov, u_e_n + ov, v_s - ov, v_s + 0.04, zc0, zc1, "cream_cornice")
    mb_trim.add_box_uv(u_w - ov, u_w + 0.04, v_s + 0.048, v_n - 0.048, zc0, zc1, "cream_cornice")
    mb_trim.add_box_uv(u_e_n - 0.04, u_e_n + ov, v_c_n + 0.360, v_n - 0.048, zc0, zc1, "cream_cornice")
    mb_trim.add_box_uv(u_e_s - 0.04, u_e_n + ov, v_s + 0.048, v_c_s - 0.360, zc0, zc1, "cream_cornice")

    # Main Hipped Charcoal-Shingle Roof (Z_eave = 3.860 m, Z_ridge = 6.65 m)
    ru0, ru1 = u_w - ov - 0.04, u_e_n + ov + 0.04
    rv0, rv1 = v_s - ov - 0.04, v_n + ov + 0.04
    rm_u = 0.5 * (ru0 + ru1)
    rm_v0, rm_v1 = -3.90, 3.78
    ze, zr = 3.862, 6.65
    mb_ext.add_quad_3d_thick([(ru0, rv0, ze), (rm_u - 0.008, rm_v0, zr), (rm_u - 0.008, rm_v1, zr), (ru0, rv1, ze)], 0.16, "shingle_roof")
    mb_ext.add_quad_3d_thick([(rm_u + 0.008, rm_v0, zr), (ru1, rv0, ze), (ru1, rv1, ze), (rm_u + 0.008, rm_v1, zr)], 0.16, "shingle_roof")
    mb_ext.add_quad_3d_thick([(ru0 + 0.010, rv1, ze), (rm_u, rm_v1 + 0.010, zr), (ru1 - 0.010, rv1, ze)], 0.16, "shingle_roof")
    mb_ext.add_quad_3d_thick([(ru0 + 0.010, rv0, ze), (ru1 - 0.010, rv0, ze), (rm_u, rm_v0 - 0.010, zr)], 0.16, "shingle_roof")
    mb_trim.add_box_uv(rm_u - 0.10, rm_u + 0.10, rm_v0, rm_v1, zr + 0.168, zr + 0.24, "bronze_frame")
    for vv in (-1.65, 1.95):
        mb_trim.add_box_uv(rm_u - 0.18, rm_u + 0.18, vv - 0.18, vv + 0.18, zr + 0.248, zr + 0.44, "stainless_brushed")

    # East Drive-Thru Hipped Shingle Roof
    cu1 = u_c_e + 0.42
    cv0, cv1 = v_c_s - 0.42, v_c_n + 0.42
    cm_v = 0.5 * (cv0 + cv1)
    cu_in = rm_u + 2.25
    cu_pk = 6.25
    zr_c = 5.85
    mb_ext.add_quad_3d_thick([(cu_in, cm_v + 0.008, zr_c), (cu_pk, cm_v + 0.008, zr_c), (cu1, cv1, ze), (ru1 + 0.010, cv1, ze)], 0.16, "shingle_roof")
    mb_ext.add_quad_3d_thick([(ru1 + 0.010, cv0, ze), (cu1, cv0, ze), (cu_pk, cm_v - 0.008, zr_c), (cu_in, cm_v - 0.008, zr_c)], 0.16, "shingle_roof")
    mb_ext.add_quad_3d_thick([(cu_pk + 0.010, cm_v, zr_c), (cu1, cv0 + 0.010, ze), (cu1, cv1 - 0.010, ze)], 0.16, "shingle_roof")
    mb_trim.add_box_uv(cu_in + 0.20, cu_pk, cm_v - 0.09, cm_v + 0.09, zr_c + 0.168, zr_c + 0.23, "bronze_frame")

    # Twin North & South Brick Pediment Gablets
    _add_pediment_gablet_uv(mb_ext, mb_trim, v_n + 0.02, +1, -3.70, half_w=2.05, z_base=3.88, z_peak=5.15, depth=2.65)
    _add_pediment_gablet_uv(mb_ext, mb_trim, v_s - 0.02, -1, -3.70, half_w=2.05, z_base=3.88, z_peak=5.15, depth=2.65)
