"""Museum-grade Mid-Century Modern 2-story exterior, roof & site for Rank 211:
Circle Pines Cooperative (massing_house_301841609_c6c9ac4, 1000 David Ross Rd, Purdue GIS FID 761)."""
import math
from cp_core import (
    EXT_WALL_T, F_TH, H_L1, RING_XY, SLAB_T, Z_CROWN, Z_L2, Z_PARAPET, Z_PENT, Z_ROOF,
    MeshGroup, f_xy, xy_to_f,
)

# 6 exact non-overlapping interior/roof zones strictly inset >= 0.28 m inside 44-vertex FID 761!
SLAB_ZONES = [
    (-18.72, -0.42,   1.96,  25.78),  # North Main Wing
    (-15.28, -3.92,  -8.48,   1.96),  # Central Entry & Stair Core
    (-18.35, -15.28, -10.20, -8.48),  # SW Bay North strip (strictly inside V39->V40 u=-18.69 -> 0 slab pokes!)
    (-18.72, -15.28, -16.34, -10.20), # SW Bay Main (seals 100% flush into V41->V42 u=-19.03 -> 0 sky leak in int_10!)
    (-15.28,  7.24,  -16.34, -8.48),  # SE Dormitory Wing (West)
    (  7.24, 22.40,  -16.34, -3.96),  # SE Dormitory Wing (Mid Wide)
    ( 22.40, 34.10,  -16.34, -8.62),  # SE Dormitory Wing (Far East)
]


def _edge_unit(p0, p1):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    if L < 1e-6:
        return 0.0, 1.0, 0.0, 0.0, 1.0
    ux, uy = dx / L, dy / L
    return L, ux, uy, -uy, ux


def _is_frosted_window(u, v):
    """Frosted privacy glass on 1F & 2F Communal Restrooms (u=7.2..13.5, v=-8.5..-3.6)."""
    return (6.8 <= u <= 13.8 and -8.8 <= v <= -3.2)


def _add_window_assembly(mg_trim, mg_glass, p0, ux, uy, inx, iny, t0, t1, z0, z1,
                         frosted=False, panes=2, ac_unit=False):
    """True 3D recessed silver-aluminum Mid-Century window w/ single-sheet Backfacing glass."""
    w, h = t1 - t0, z1 - z0
    tm, zm = 0.5 * (t0 + t1), 0.5 * (z0 + z1)
    rz = math.atan2(uy, ux)
    cx, cy = p0[0] + ux * tm, p0[1] + uy * tm
    # Limestone sill projecting slightly outward + silver perimeter aluminum frame + white interior jamb casing (0 raw brick!)
    mg_trim.box(cx + inx * 0.09, cy + iny * 0.09, z0 - 0.04, w + 0.14, 0.30, 0.08, "limestone", rz=rz)
    for zf in (z0 + 0.03, z1 - 0.03):
        mg_trim.box(cx + inx * 0.14, cy + iny * 0.14, zf, w + 0.02, 0.12, 0.06, "mullion_silver", rz=rz)
        mg_trim.box(cx + inx * 0.26, cy + iny * 0.26, zf, w + 0.06, 0.16, 0.055, "white_trim", rz=rz)
    for dt in (-w * 0.5 + 0.03, w * 0.5 - 0.03):
        mg_trim.box(cx + ux * dt + inx * 0.14, cy + uy * dt + iny * 0.14, zm, 0.06, 0.12, h, "mullion_silver", rz=rz)
        mg_trim.box(cx + ux * dt + inx * 0.26, cy + uy * dt + iny * 0.26, zm, 0.055, 0.16, h + 0.02, "white_trim", rz=rz)
    # Horizontal transom rail + optional vertical mullions
    z_rail = z0 + h * 0.28
    mg_trim.box(cx + inx * 0.14, cy + iny * 0.14, z_rail, w - 0.06, 0.07, 0.045, "mullion_silver", rz=rz)
    if panes >= 2:
        for k in range(1, panes):
            dt = -w * 0.5 + k * (w / panes)
            mg_trim.box(cx + ux * dt + inx * 0.14, cy + uy * dt + iny * 0.14, zm, 0.045, 0.08, h - 0.06, "mullion_silver", rz=rz)
    # Optional compact window AC louver unit neatly tucked inside lower sill (SW dorm wing gsv_06!)
    if ac_unit:
        mg_trim.box(cx + inx * 0.06, cy + iny * 0.06, z0 + 0.22, min(0.56, w - 0.12), 0.24, 0.32, "eyebrow_white", rz=rz)
        mg_trim.box(cx - inx * 0.065, cy - iny * 0.065, z0 + 0.22, min(0.48, w - 0.20), 0.02, 0.24, "charcoal", rz=rz)
    # Single-sheet outward-facing architectural glazing quad (normal = -in)
    gx0, gy0 = p0[0] + ux * (t0 + 0.04) + inx * 0.15, p0[1] + uy * (t0 + 0.04) + iny * 0.15
    gx1, gy1 = p0[0] + ux * (t1 - 0.04) + inx * 0.15, p0[1] + uy * (t1 - 0.04) + iny * 0.15
    mat_g = "glass_frosted" if frosted else "glass_ext"
    mg_glass.quad_uv((gx0, gy0, z0 + 0.04), (gx1, gy1, z0 + 0.04),
                     (gx1, gy1, z1 - 0.04), (gx0, gy0, z1 - 0.04), mat_g)


def _add_extruded_arc_wall(mg, u_front, u_back, cv, cz, r_in, r_out, a0, a1, mat_key, segs=24):
    """Razor-smooth connected mitered 3D arc ribbon extruded along U in the vertical (V, Z) wall plane!"""
    mi = mg._mi(mat_key)
    da = (a1 - a0) / segs
    for i in range(segs):
        t0, t1 = a0 + i * da, a0 + (i + 1) * da
        # Horizontal right = -V, vertical up = +Z
        pts = [
            (*f_xy(u_front, cv - math.cos(t0) * r_in),  cz + math.sin(t0) * r_in),
            (*f_xy(u_front, cv - math.cos(t0) * r_out), cz + math.sin(t0) * r_out),
            (*f_xy(u_front, cv - math.cos(t1) * r_out), cz + math.sin(t1) * r_out),
            (*f_xy(u_front, cv - math.cos(t1) * r_in),  cz + math.sin(t1) * r_in),
            (*f_xy(u_back,  cv - math.cos(t0) * r_in),  cz + math.sin(t0) * r_in),
            (*f_xy(u_back,  cv - math.cos(t0) * r_out), cz + math.sin(t0) * r_out),
            (*f_xy(u_back,  cv - math.cos(t1) * r_out), cz + math.sin(t1) * r_out),
            (*f_xy(u_back,  cv - math.cos(t1) * r_in),  cz + math.sin(t1) * r_in),
        ]
        vs = [mg.bm.verts.new(p) for p in pts]
        for idx in ((0, 3, 2, 1), (4, 5, 6, 7), (1, 2, 6, 5), (3, 0, 4, 7)):
            mg.bm.faces.new((vs[idx[0]], vs[idx[1]], vs[idx[2]], vs[idx[3]])).material_index = mi
        if i == 0:
            mg.bm.faces.new((vs[0], vs[1], vs[5], vs[4])).material_index = mi
        if i == segs - 1:
            mg.bm.faces.new((vs[2], vs[3], vs[7], vs[6])).material_index = mi


def _add_3d_cp_letters(mg, u, v, z_base):
    """Iconic Royal-Blue smooth sculpted overlapping serif 'C P' metal letters on SW front brick bay (gsv_02/10 1:1!)."""
    u_front, u_back = u - 0.11, u - 0.01
    ux_wall = 0.5 * (u_front + u_back)
    thick = u_back - u_front
    # Smooth 24-segment 'C' slightly higher-left (+V = left when facing wall from -U!)
    cv, cz = v + 0.34, z_base + 0.16
    _add_extruded_arc_wall(mg, u_front, u_back, cv, cz, 0.39, 0.56, math.radians(40), math.radians(320), "cp_blue", segs=24)
    for sgn in (1, -1):
        mg.fbox(ux_wall, cv - 0.38, cz + sgn * 0.35, thick, 0.09, 0.21, "cp_blue")

    # Smooth 'P' slightly lower-right tucked gracefully into the bowl of 'C'!
    pv, pz = v - 0.36, z_base - 0.16
    mg.fbox(ux_wall, pv + 0.24, pz, thick, 0.16, 1.06, "cp_blue")
    mg.fbox(ux_wall, pv + 0.24, pz + 0.51, thick, 0.34, 0.08, "cp_blue")
    mg.fbox(ux_wall, pv + 0.24, pz - 0.51, thick, 0.36, 0.08, "cp_blue")
    mg.fbox(ux_wall, pv + 0.06, pz + 0.46, thick, 0.42, 0.14, "cp_blue")
    mg.fbox(ux_wall, pv + 0.06, pz + 0.02, thick, 0.42, 0.14, "cp_blue")
    _add_extruded_arc_wall(mg, u_front, u_back, pv - 0.12, pz + 0.24, 0.15, 0.29, -math.pi * 0.5, math.pi * 0.5, "cp_blue", segs=16)


def _add_vintage_cannon(mg, u, v, z0):
    """Signature historic black vintage cannon on large spoked iron wheels grounded solidly on front lawn (gsv_02/10!)."""
    cx, cy = f_xy(u, v)
    rz = F_TH + math.pi * 0.72
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca
    wheel_r = 0.54
    axle_z = z0 + wheel_r
    # Solid steel axle connecting twin spoked carriage wheels + carriage cheek blocks
    mg.cyl(cx, cy, axle_z - 0.56, axle_z + 0.56, 0.045, "cannon_iron", segs=10, rx=math.pi * 0.5, rz=rz)
    mg.box(cx, cy, axle_z + 0.06, 0.48, 0.36, 0.24, "cannon_iron", rz=rz)
    for side in (-0.52, 0.52):
        wx, wy = cx + nx * side, cy + ny * side
        mg.cyl(wx, wy, axle_z - 0.06, axle_z + 0.06, 0.085, "cannon_iron", segs=12, rx=math.pi * 0.5, rz=rz)
        for k in range(16):
            a0 = k * (2.0 * math.pi / 16.0)
            a1 = (k + 1) * (2.0 * math.pi / 16.0)
            am = 0.5 * (a0 + a1)
            seg_l = 2.0 * wheel_r * math.sin(math.pi / 16.0) + 0.02
            mg.box(wx + ca * (wheel_r * math.cos(am)), wy + sa * (wheel_r * math.cos(am)),
                   axle_z + wheel_r * math.sin(am), seg_l, 0.055, 0.045, "cannon_iron", ry=-am - math.pi * 0.5, rz=rz)
        for sp in range(8):
            ang = sp * (math.pi / 4.0)
            mg.box(wx + ca * (wheel_r * 0.5 * math.cos(ang)), wy + sa * (wheel_r * 0.5 * math.cos(ang)),
                   axle_z + wheel_r * 0.5 * math.sin(ang), wheel_r, 0.026, 0.026, "cannon_iron", ry=-ang, rz=rz)
    # Sloped iron carriage trail resting solidly from axle block down onto front lawn!
    mg.box(cx - ca * 0.72, cy - sa * 0.72, z0 + 0.32, 1.62, 0.14, 0.12, "cannon_iron", ry=0.33, rz=rz)
    mg.box(cx - ca * 1.48, cy - sa * 1.48, z0 + 0.06, 0.26, 0.22, 0.12, "cannon_iron", rz=rz)
    # Tapered cast-iron cannon barrel CENTERED directly on the trunnion block (axle_z + 0.20 -> 100% grounded on carriage!)
    bz = axle_z + 0.20
    mg.cyl(cx + ca * 0.16, cy + sa * 0.16, bz - 0.96, bz + 0.96, 0.135, "cannon_iron",
           segs=16, ry=math.pi * 0.43, rz=rz, r_top=0.086)
    mg.sphere(cx - ca * 0.78, cy - sa * 0.78, bz - 0.20, 0.095, 0.095, 0.095, "cannon_iron", segs=12, rings=8)


def build_exterior(M, coll):
    mg_shell = MeshGroup("CP_Ext_BrickShell", M, coll)
    mg_trim = MeshGroup("CP_Ext_Trim_Canopy_CP", M, coll)
    mg_glass = MeshGroup("CP_Ext_Windows_Glass", M, coll)
    mg_roof = MeshGroup("CP_Ext_Roof_HVAC", M, coll)
    mg_site = MeshGroup("CP_Ext_Site_Landscape", M, coll)

    # 1. Exact Non-Overlapping L1 Ground Slab, L2 Floor Slab (w/ Stairwell Cutout!) & White Flat TPO Roof Deck
    for (u0, u1, v0, v1) in SLAB_ZONES:
        mg_shell.fbox_mm(u0, v0, -0.06, u1, v1, 0.00, "concrete")
        mg_roof.fbox_mm(u0, v0, Z_ROOF - 0.24, u1, v1, Z_ROOF, "tpo_roof")
        # Split Central Core C around L2 stairwell opening (u=-9.8..-4.2, v=-4.2..+0.6)!
        if abs(u0 - (-15.28)) < 0.05 and abs(v1 - 1.96) < 0.05:
            mg_shell.fbox_mm(-15.28, -8.48, Z_L2 - SLAB_T, -9.80, 1.96, Z_L2, "wall_cream")
            mg_shell.fbox_mm(-9.80, -8.48, Z_L2 - SLAB_T, -3.92, -4.20, Z_L2, "wall_cream")
            mg_shell.fbox_mm(-9.80, 0.60, Z_L2 - SLAB_T, -3.92, 1.96, Z_L2, "wall_cream")
            mg_shell.fbox_mm(-4.20, -4.20, Z_L2 - SLAB_T, -3.92, 0.60, Z_L2, "wall_cream")
            # Sealed white drywall fascia rim wrapping ALL 4 vertical edges of stairwell floor cutout!
            mg_shell.fbox_mm(-9.82, -4.22, Z_L2 - SLAB_T - 0.02, -9.76, 0.62, Z_L2 + 0.01, "white_trim")
            mg_shell.fbox_mm(-4.24, -4.22, Z_L2 - SLAB_T - 0.02, -4.18, 0.62, Z_L2 + 0.01, "white_trim")
            mg_shell.fbox_mm(-9.82, -4.24, Z_L2 - SLAB_T - 0.02, -4.18, -4.18, Z_L2 + 0.01, "white_trim")
            mg_shell.fbox_mm(-9.82, 0.58, Z_L2 - SLAB_T - 0.02, -4.18, 0.64, Z_L2 + 0.01, "white_trim")
        else:
            mg_shell.fbox_mm(u0, v0, Z_L2 - SLAB_T, u1, v1, Z_L2, "wall_cream")

    # 2. Exact 44-Vertex FID 761 Exterior Dark Red-Brown Tapestry Brick Shell + Recessed Windows + Parapet Coping!
    n = len(RING_XY)
    capped_verts = set()
    for i in range(n):
        p0, p1 = RING_XY[i], RING_XY[(i + 1) % n]
        L, ux, uy, inx, iny = _edge_unit(p0, p1)
        if L < 0.04:
            continue
        rz = math.atan2(uy, ux)
        mx, my = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
        mu, mv = xy_to_f(mx, my)
        p_prev = RING_XY[(i - 1) % n]
        _, _, _, pinx, piny = _edge_unit(p_prev, p0)
        # True inward corner bisector (strictly inside BOTH adjacent edges -> 100% brick outside, 100% drywall/tile inside!)
        bx_in, by_in = inx + pinx, iny + piny
        inner_mk = "tile_bath" if _is_frosted_window(mu, mv) else "wall_cream"
        mg_shell.box(p0[0] + bx_in * 0.11, p0[1] + by_in * 0.11, Z_PARAPET * 0.5, 0.22, 0.22, Z_PARAPET, "brick", rz=rz)
        mg_shell.box(p0[0] + bx_in * 0.25, p0[1] + by_in * 0.25, Z_ROOF * 0.5, 0.18, 0.18, Z_ROOF - 0.12, inner_mk, rz=rz)
        mg_trim.box(mx + inx * 0.12, my + iny * 0.12, 0.14, L + 0.06, 0.38, 0.28, "limestone", rz=rz)

        # Non-overlapping dark-bronze parapet coping rail + ONE proud corner cap per vertex (ZERO coplanar black corners!)
        mg_trim.box(mx + inx * 0.16, my + iny * 0.16, Z_PARAPET + 0.035, max(0.08, L - 0.24), 0.42, 0.09, "coping_bronze", rz=rz)
        for vp in (p0, p1):
            vk = (round(vp[0], 2), round(vp[1], 2))
            if vk not in capped_verts:
                capped_verts.add(vk)
                mg_trim.box(vp[0] + inx * 0.16, vp[1] + iny * 0.16, Z_PARAPET + 0.048, 0.46, 0.46, 0.12, "coping_bronze", rz=rz)

        # SPECIAL CASE A: North-West Front Facade V25->V26 (u = -19.03, v = +26.09 -> +1.92, L = 24.17 m — gsv_03 1:1!)
        # 4 stepped dark-brick parapet crowns + crisp projecting white aluminum eyebrows + wide 1F & 2F picture windows!
        if mu < -18.5 and 1.5 < mv < 26.5 and L > 18.0:
            ops = []
            for k in range(4):
                tc = 3.25 + k * 5.85
                hw = 1.65
                # 1F & 2F wide picture windows
                ops.append((tc - hw, tc + hw, 0.72, 2.68))
                ops.append((tc - hw, tc + hw, Z_L2 + 0.65, Z_L2 + 2.68))
                _add_window_assembly(mg_trim, mg_glass, p0, ux, uy, inx, iny, tc - hw, tc + hw, 0.72, 2.68, panes=2)
                _add_window_assembly(mg_trim, mg_glass, p0, ux, uy, inx, iny, tc - hw, tc + hw, Z_L2 + 0.65, Z_L2 + 2.68, panes=2)
                # Raised brick parapet crown (+0.40 m) + projecting crisp white horizontal eyebrow sunshade!
                bx, by = p0[0] + ux * tc, p0[1] + uy * tc
                mg_shell.box(bx + inx * 0.14, by + iny * 0.14, 0.5 * (Z_PARAPET + Z_CROWN), 4.10, 0.42, Z_CROWN - Z_PARAPET, "brick", rz=rz)
                mg_trim.box(bx + inx * 0.14, by + iny * 0.14, Z_CROWN + 0.045, 4.22, 0.48, 0.09, "coping_bronze", rz=rz)
                mg_trim.box(bx - inx * 0.24, by - iny * 0.24, Z_L2 + 2.84, 3.68, 0.68, 0.14, "eyebrow_white", rz=rz)
            mg_shell.wall_seg_with_openings(p0, p1, 0.0, Z_PARAPET, EXT_WALL_T, ops, "brick", inner_mat_key="wall_cream")
            continue

        # SPECIAL CASE B: Recessed Main Entry Vestibule Wall V31->V32 (u = -15.57, v = -1.28 -> -5.02, L = 3.74 m — gsv_01!)
        if -16.0 < mu < -15.0 and -5.1 < mv < -1.2 and L > 3.2:
            dc = L * 0.5
            # Paired white-framed full-glass double entry doors + sidelights below + wide 3-pane 2F clerestory window above!
            ops = [
                (dc - 1.55, dc + 1.55, 0.04, 2.55),
                (dc - 1.55, dc + 1.55, Z_L2 + 0.65, Z_L2 + 2.62),
            ]
            mg_shell.wall_seg_with_openings(p0, p1, 0.0, Z_PARAPET, EXT_WALL_T, ops, "brick", inner_mat_key="wall_cream")
            # Raised central entry brick crown (+0.32 m)
            mg_shell.box(mx + inx * 0.16, my + iny * 0.16, Z_PARAPET + 0.16, L + 0.60, 0.42, 0.32, "brick", rz=rz)
            mg_trim.box(mx + inx * 0.16, my + iny * 0.16, Z_PARAPET + 0.36, L + 0.72, 0.48, 0.09, "coping_bronze", rz=rz)
            # Crisp white-framed glazed double entry doors + brass pulls + glass sidelights
            dpx, dpy = p0[0] + ux * dc + inx * 0.16, p0[1] + uy * dc + iny * 0.16
            mg_trim.box(dpx, dpy, 2.54, 3.16, 0.16, 0.10, "white_trim", rz=rz)
            for sx in (-1.52, -0.88, 0.0, 0.88, 1.52):
                mg_trim.box(dpx + ux * sx, dpy + uy * sx, 1.28, 0.08, 0.14, 2.54, "white_trim", rz=rz)
            for side in (-1, 1):
                # Door leaf top/bottom rails + vertical brass push/pull handle
                mg_trim.box(dpx + ux * (side * 0.44), dpy + uy * (side * 0.44), 0.18, 0.80, 0.08, 0.24, "white_trim", rz=rz)
                mg_trim.box(dpx + ux * (side * 0.44), dpy + uy * (side * 0.44), 2.38, 0.80, 0.08, 0.14, "white_trim", rz=rz)
                mg_trim.cyl(dpx + ux * (side * 0.10) - inx * 0.08, dpy + uy * (side * 0.10) - iny * 0.08, 0.92, 1.26, 0.015, "steel", segs=8)
            _add_window_assembly(mg_trim, mg_glass, p0, ux, uy, inx, iny, dc - 1.50, dc + 1.50, 0.26, 2.32, panes=4)
            _add_window_assembly(mg_trim, mg_glass, p0, ux, uy, inx, iny, dc - 1.55, dc + 1.55, Z_L2 + 0.65, Z_L2 + 2.62, panes=3)
            # Cantilevered flat dark-brick-fascia / bright-white-soffit Main Entry Canopy (gsv_01 1:1!)
            can_x, can_y = dpx - inx * 1.18, dpy - iny * 1.18
            mg_trim.box(can_x, can_y, 2.94, 4.35, 2.30, 0.34, "brick", rz=rz)
            mg_trim.box(can_x, can_y, 3.14, 4.44, 2.38, 0.07, "coping_bronze", rz=rz)
            mg_trim.box(can_x, can_y, 2.74, 4.42, 2.36, 0.08, "eyebrow_white", rz=rz)
            for sx in (-1.85, 1.85):
                mg_trim.box(can_x + ux * sx - inx * 0.85, can_y + uy * sx - iny * 0.85, 1.38, 0.11, 0.11, 2.72, "white_trim", rz=rz)
            continue

        # SPECIAL CASE C: Recessed Entry Flanking 2-Story Window Columns (V27->V28 & V35->V36, L ~ 2.1 m!)
        if -16.0 < mu < -15.0 and ((-8.5 < mv < -6.0) or (-0.3 < mv < 2.0)) and L > 1.7:
            hw = min(0.74, L * 0.38)
            tc = L * 0.5
            ops = [(tc - hw, tc + hw, 0.55, 2.65), (tc - hw, tc + hw, Z_L2 + 0.55, Z_L2 + 2.65)]
            _add_window_assembly(mg_trim, mg_glass, p0, ux, uy, inx, iny, tc - hw, tc + hw, 0.55, 2.65, panes=1)
            _add_window_assembly(mg_trim, mg_glass, p0, ux, uy, inx, iny, tc - hw, tc + hw, Z_L2 + 0.55, Z_L2 + 2.65, panes=1)
            mg_shell.wall_seg_with_openings(p0, p1, 0.0, Z_PARAPET, EXT_WALL_T, ops, "brick", inner_mat_key="wall_cream")
            continue

        # SPECIAL CASE D: SW Projecting Front Bay V41->V42 (u = -19.03, v = -10.17 -> -16.64, L = 6.47 m — Solid Brick w/ CP!)
        if mu < -18.5 and -16.8 < mv < -10.0 and L > 5.0:
            # Leftmost tall stacked window column (near V41, t = 0.25..1.55) + broad solid brick canvas for Royal-Blue 'CP'!
            ops = [(0.30, 1.50, 0.55, 2.68), (0.30, 1.50, Z_L2 + 0.55, Z_L2 + 2.68)]
            _add_window_assembly(mg_trim, mg_glass, p0, ux, uy, inx, iny, 0.30, 1.50, 0.55, 2.68, panes=1)
            _add_window_assembly(mg_trim, mg_glass, p0, ux, uy, inx, iny, 0.30, 1.50, Z_L2 + 0.55, Z_L2 + 2.68, panes=1)
            # Slightly raised brick parapet crown over the stacked window column (gsv_02!)
            wx, wy = p0[0] + ux * 0.90, p0[1] + uy * 0.90
            mg_shell.box(wx + inx * 0.14, wy + iny * 0.14, 0.5 * (Z_PARAPET + Z_CROWN), 1.95, 0.42, Z_CROWN - Z_PARAPET, "brick", rz=rz)
            mg_trim.box(wx + inx * 0.14, wy + iny * 0.14, Z_CROWN + 0.045, 2.06, 0.48, 0.09, "coping_bronze", rz=rz)
            mg_shell.wall_seg_with_openings(p0, p1, 0.0, Z_PARAPET, EXT_WALL_T, ops, "brick", inner_mat_key="wall_cream")
            continue

        # SPECIAL CASE E: Long SW Dormitory Wing V42->V43 (v = -16.64, u = -19.03 -> +34.39, L = 53.42 m — gsv_06 1:1!)
        # 11 rhythmic Mid-Century vertical projecting brick pilaster fins rising +0.36 m above parapet + stacked dorm windows!
        if mv < -16.2 and L > 45.0:
            n_bays = 11
            sp = (L - 1.4) / n_bays
            ops = []
            for k in range(n_bays + 1):
                tp = 0.7 + k * sp
                px, py = p0[0] + ux * tp, p0[1] + uy * tp
                # Projecting vertical brick pilaster fin + stepped crenellated crown cap!
                mg_shell.box(px - inx * 0.12, py - iny * 0.12, (Z_PARAPET + 0.36) * 0.5, 0.46, 0.34, Z_PARAPET + 0.36, "brick", rz=rz)
                mg_trim.box(px - inx * 0.12, py - iny * 0.12, Z_PARAPET + 0.405, 0.54, 0.42, 0.09, "coping_bronze", rz=rz)
                if k < n_bays:
                    tc = tp + sp * 0.5
                    hw = 0.52
                    ops.append((tc - hw, tc + hw, 0.88, 2.52))
                    ops.append((tc - hw, tc + hw, Z_L2 + 0.88, Z_L2 + 2.52))
                    _add_window_assembly(mg_trim, mg_glass, p0, ux, uy, inx, iny, tc - hw, tc + hw, 0.88, 2.52, panes=1, ac_unit=(k % 2 == 1))
                    _add_window_assembly(mg_trim, mg_glass, p0, ux, uy, inx, iny, tc - hw, tc + hw, Z_L2 + 0.88, Z_L2 + 2.52, panes=1, ac_unit=(k % 2 == 0))
            mg_shell.wall_seg_with_openings(p0, p1, 0.0, Z_PARAPET, EXT_WALL_T, ops, "brick", inner_mat_key="wall_cream")
            continue

        # STANDARD REAR & COURTYARD WALLS (V00..V24, V24->V25, V43->V00): Punched 1F/2F residential & frosted bath windows!
        ops = []
        if L >= 3.8:
            n_w = max(1, int(round((L - 1.0) / 3.4)))
            sp = (L - 1.0) / n_w
            is_north_dining = (mv > 25.5 and L > 15.0)
            is_stair_east = (-4.0 < mu < -3.3 and -8.5 < mv < 2.0)
            for b in range(n_w):
                tc = 0.5 + (b + 0.5) * sp
                bx, by = p0[0] + ux * tc, p0[1] + uy * tc
                bu, bv = xy_to_f(bx, by)
                fros = _is_frosted_window(bu, bv)
                hw = 0.54
                if is_stair_east and -4.5 < bv < 0.8:
                    continue  # solid East stairwell landing wall (ZERO sliced window behind stair landing!)
                if is_stair_east and bv <= -4.5:
                    # Rear East Courtyard steel-and-glass exit door connecting Foyer to East Picnic Patio!
                    ops.append((tc - 0.55, tc + 0.55, 0.04, 2.24))
                    mg_trim.box(bx + inx * 0.15, by + iny * 0.15, 1.14, 1.16, 0.16, 2.24, "white_trim", rz=rz)
                    mg_trim.box(bx + inx * 0.16, by + iny * 0.16, 1.12, 0.98, 0.08, 2.16, "coping_bronze", rz=rz)
                    mg_trim.box(bx + inx * 0.16, by + iny * 0.16, 1.62, 0.42, 0.10, 0.72, "glass_ext", rz=rz)
                    mg_trim.box(bx + ux * 0.34 - inx * 0.05, by + uy * 0.34 - iny * 0.05, 1.02, 0.04, 0.08, 0.16, "steel", rz=rz)
                    ops.append((tc - hw, tc + hw, Z_L2 + 0.88, Z_L2 + 2.55))
                    _add_window_assembly(mg_trim, mg_glass, p0, ux, uy, inx, iny, tc - hw, tc + hw, Z_L2 + 0.88, Z_L2 + 2.55, frosted=fros, panes=1)
                    continue
                if not (is_north_dining and b == n_w // 2):  # solid 1F brick center pier behind Dining Hall crest banner!
                    ops.append((tc - hw, tc + hw, 0.88, 2.55))
                    _add_window_assembly(mg_trim, mg_glass, p0, ux, uy, inx, iny, tc - hw, tc + hw, 0.88, 2.55, frosted=fros, panes=1)
                ops.append((tc - hw, tc + hw, Z_L2 + 0.88, Z_L2 + 2.55))
                _add_window_assembly(mg_trim, mg_glass, p0, ux, uy, inx, iny, tc - hw, tc + hw, Z_L2 + 0.88, Z_L2 + 2.55, frosted=fros, panes=1)
        # Short exterior pilaster step returns (L < 1.1 m) stay solid brick so zero white edges peek outside!
        wall_inner_mk = "brick" if L < 1.10 else inner_mk
        mg_shell.wall_seg_with_openings(p0, p1, 0.0, Z_PARAPET, EXT_WALL_T, ops, "brick", inner_mat_key=wall_inner_mk)

    # 3. Iconic Royal-Blue Overlapping Serif 'C P' Monogram Letters on SW Front Solid Brick Bay (gsv_02/10 1:1!)
    _add_3d_cp_letters(mg_trim, -19.03, -13.15, 5.15)

    # 4. Central Rooftop Stair/Mechanical Penthouse (visible above entry canopy in gsv_01!) + Louvered HVAC Units
    mg_roof.fbox_mm(-13.8, -6.2, Z_ROOF - 0.05, -6.8, 0.2, Z_PENT, "pent_stucco")
    mg_roof.fbox_mm(-13.92, -6.32, Z_PENT - 0.02, -6.68, 0.32, Z_PENT + 0.10, "coping_bronze")
    for (hu, hv, sx, sy, sh) in ((-9.5, 13.5, 2.4, 1.8, 1.05), (4.0, -12.5, 2.2, 1.6, 0.95), (21.5, -11.5, 2.0, 1.5, 0.92)):
        mg_roof.fbox(hu, hv, Z_ROOF + sh * 0.5, sx, sy, sh, "steel")
        mg_roof.fbox(hu, hv, Z_ROOF + sh + 0.03, sx + 0.06, sy + 0.06, 0.06, "charcoal")
        for k in range(3):
            lz = Z_ROOF + 0.22 + k * 0.24
            mg_roof.fbox(hu, hv - sy * 0.505, lz, sx - 0.32, 0.02, 0.11, "charcoal")
            mg_roof.fbox(hu, hv + sy * 0.505, lz, sx - 0.32, 0.02, 0.11, "charcoal")
            mg_roof.fbox(hu - sx * 0.505, hv, lz, 0.02, sy - 0.32, 0.11, "charcoal")
            mg_roof.fbox(hu + sx * 0.505, hv, lz, 0.02, sy - 0.32, 0.11, "charcoal")
        hx, hy = f_xy(hu, hv)
        mg_roof.cyl(hx, hy, Z_ROOF + sh + 0.05, Z_ROOF + sh + 0.15, min(sx, sy) * 0.34, "charcoal", segs=16)
        mg_roof.cyl(hx, hy, Z_ROOF + sh + 0.06, Z_ROOF + sh + 0.16, min(sx, sy) * 0.25, "black_metal", segs=16)

    # 5. Broad Front Asphalt Parking Lot, White Stalls, Curbs, Twin-Brick-Pier Monument Sign, Flagpole & Vintage Cannon!
    mg_site.fbox(4.0, 4.0, -0.06, 86.0, 74.0, 0.04, "grass")
    # Front asphalt parking lot (u = -47..-23.5, v = -21..+31) + David Ross Rd apron + concrete curbs!
    mg_site.fbox(-35.2, 5.0, -0.028, 23.4, 52.0, 0.04, "asphalt")
    mg_site.fbox(-23.4, 5.0, 0.02, 0.26, 52.0, 0.14, "concrete")
    mg_site.fbox(-47.0, 5.0, 0.02, 0.26, 40.0, 0.14, "concrete")
    # Crisp painted white parking stall stripes (both East & West rows of front parking lot!)
    for sv in [(-15.5 + k * 2.95) for k in range(15)]:
        mg_site.fbox(-26.3, sv, -0.004, 5.2, 0.11, 0.008, "stripe_white")
        if sv > -6.0:
            mg_site.fbox(-43.8, sv, -0.004, 5.2, 0.11, 0.008, "stripe_white")
    # Concrete front entry walkway connecting parking apron to recessed double glass doors!
    mg_site.fbox(-19.4, -3.15, -0.012, 8.2, 3.6, 0.06, "concrete")

    # Signature Twin-Brick-Pier Indiana Limestone 'CIRCLE PINES COOPERATIVE' Monument Sign on Curbed Grass Island (gsv_09/10!)
    msx, msy = f_xy(-36.5, -13.5)
    m_rz = F_TH + math.pi * 0.50  # faces David Ross Rd (-U) & parking drive!
    ca_m, sa_m = math.cos(m_rz), math.sin(m_rz)
    nx_m, ny_m = -sa_m, ca_m
    mg_site.box(msx, msy, 0.04, 5.20, 2.10, 0.14, "concrete", rz=m_rz)
    mg_site.box(msx, msy, 0.06, 4.86, 1.76, 0.13, "grass", rz=m_rz)
    mg_site.box(msx, msy, 0.16, 3.10, 0.62, 0.22, "concrete", rz=m_rz)
    mg_site.box(msx, msy, 0.92, 1.92, 0.26, 1.38, "limestone", rz=m_rz)
    for side in (-1, 1):
        px_p, py_p = msx + ca_m * (side * 1.18), msy + sa_m * (side * 1.18)
        mg_site.box(px_p, py_p, 0.96, 0.52, 0.52, 1.48, "brick", rz=m_rz)
        mg_site.box(px_p, py_p, 1.74, 0.60, 0.60, 0.10, "limestone", rz=m_rz)
    w2, h2 = 0.92, 0.61
    for sgn in (1, -1):
        fx, fy = msx + nx_m * (sgn * 0.145), msy + ny_m * (sgn * 0.145)
        if sgn > 0:
            pts = ((fx + ca_m * w2, fy + sa_m * w2, 0.96 - h2), (fx - ca_m * w2, fy - sa_m * w2, 0.96 - h2),
                   (fx - ca_m * w2, fy - sa_m * w2, 0.96 + h2), (fx + ca_m * w2, fy + sa_m * w2, 0.96 + h2))
        else:
            pts = ((fx - ca_m * w2, fy - sa_m * w2, 0.96 - h2), (fx + ca_m * w2, fy + sa_m * w2, 0.96 - h2),
                   (fx + ca_m * w2, fy + sa_m * w2, 0.96 + h2), (fx - ca_m * w2, fy - sa_m * w2, 0.96 + h2))
        mg_site.quad_uv(*pts, "tex_monument")

    # Tall Silver Flagpole flying the American Flag beside North Front Wing (gsv_01/03 1:1!)
    fpx, fpy = f_xy(-21.6, 8.2)
    mg_site.cyl(fpx, fpy, -0.02, 0.20, 0.34, "concrete", segs=12)
    mg_site.cyl(fpx, fpy, 0.20, 8.25, 0.065, "steel", segs=10, r_top=0.04)
    mg_site.sphere(fpx, fpy, 8.32, 0.09, 0.09, 0.09, "brass", segs=10, rings=8)
    # Crisp waving American flag panel facing both sides (UV mapped!)
    fw, fh = 1.85, 0.98
    f_ca, f_sa = math.cos(F_TH + 1.15), math.sin(F_TH + 1.15)
    p0 = (fpx + f_ca * 0.05, fpy + f_sa * 0.05, 7.12)
    p1 = (fpx + f_ca * (0.05 + fw), fpy + f_sa * (0.05 + fw), 7.06)
    p2 = (fpx + f_ca * (0.05 + fw), fpy + f_sa * (0.05 + fw), 7.06 + fh)
    p3 = (fpx + f_ca * 0.05, fpy + f_sa * 0.05, 7.12 + fh)
    mg_site.quad_uv(p0, p1, p2, p3, "tex_flag")
    mg_site.quad_uv(p1, p0, p3, p2, "tex_flag")

    # Historic Black Vintage Spoked-Wheel Lawn Cannon beneath SW Front Bay (gsv_02/10 1:1!)
    _add_vintage_cannon(mg_site, -21.1, -11.4, -0.01)
    # Ornamental golden-tan reed fountain grasses along SW solid brick base (gsv_02!)
    for gv in (-12.8, -13.9, -15.0):
        mg_site.add_grass_tuft(*f_xy(-19.8, gv), -0.02, r=0.45, h=1.18, seed=int(abs(gv) * 10))

    # 3 Signature Tall Pyramidal Evergreen Pine Trees directly along North Front Wing (gsv_03 1:1!)
    for (pu, pv, ph, pr, sd) in ((-21.4, 20.6, 6.2, 1.75, 41), (-21.4, 14.8, 6.5, 1.85, 42), (-21.4, 9.4, 5.9, 1.65, 43)):
        mg_site.add_pine_tree(*f_xy(pu, pv), -0.02, height=ph, base_r=pr, seed=sd)

    # Wooded East Cooperative Courtyard Patio w/ 2 Oak Picnic Tables + Non-Overlapping Concrete Walkway to Rear Exit Door!
    mg_site.fbox_mm(3.60,  2.30, -0.043, 11.40,  8.70, 0.007, "concrete")  # East courtyard picnic patio
    mg_site.fbox_mm(-3.65, -7.12, -0.043,  3.60, -5.28, 0.007, "concrete") # stoop & walk from rear courtyard exit door!
    mg_site.fbox_mm(3.60, -7.12, -0.043,  5.45,  2.30, 0.007, "concrete")  # strictly non-overlapping path to patio (0 Z-fighting!)
    for (tu, tv) in ((6.2, 4.2), (8.8, 6.8)):
        mg_site.fbox(tu, tv, 0.74, 1.80, 0.76, 0.05, "oak")
        for dv in (-0.64, 0.64):
            mg_site.fbox(tu, tv + dv, 0.44, 1.80, 0.30, 0.045, "oak")
        for du in (-0.68, 0.68):
            mg_site.fbox(tu + du, tv, 0.37, 0.08, 1.48, 0.72, "walnut")

    deciduous = [
        (-10.0, 32.5, 9.6, 3.6, 51), (6.5, 29.0, 10.2, 3.8, 52), (14.5, 16.5, 10.6, 4.0, 53),
        (22.0, 8.5, 9.8, 3.6, 54), (36.5, 1.5, 9.4, 3.5, 55), (41.0, -14.0, 9.2, 3.4, 56),
        (24.0, -24.5, 9.0, 3.4, 57), (2.0, -24.5, 9.4, 3.5, 58), (-23.5, -24.5, 8.6, 3.2, 59),
    ]
    for tu, tv, th, tr, sd in deciduous:
        mg_site.add_tree(*f_xy(tu, tv), -0.02, height=th, crown_r=tr, seed=sd)

    return [mg_shell.finalize(), mg_trim.finalize(), mg_glass.finalize(), mg_roof.finalize(), mg_site.finalize()]
