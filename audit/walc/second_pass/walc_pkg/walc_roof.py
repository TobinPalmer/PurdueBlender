"""Roof geometry: terracotta hips/gable with closed valleys, 3D hip/ridge caps, dark EPDM flat roof, and monitor."""
from mathutils import Vector
from .walc_geom import (
    TOP, WEST_X, EAST_RECESS_X, MONITOR,
    seg_frame, wall, band, slab, strut, ccw,
)


def _ridge_cap(mb, P, Q, mat="roof", w=0.28, h=0.14):
    """3D terracotta semicircular-profile ridge/hip cap along line P -> Q."""
    P, Q = Vector(P), Vector(Q)
    d = Q - P
    if d.length < 0.05:
        return
    a = d.normalized()
    side = Vector((-a.y, a.x, 0))
    side = side.normalized() if side.length > 1e-5 else Vector((1, 0, 0))
    up = Vector((0, 0, 1))
    # 3-facet arched cap profile
    prof = [(-w / 2, 0.0), (-w / 4, h * 0.85), (w / 4, h * 0.85), (w / 2, 0.0)]
    for (s0, z0), (s1, z1) in zip(prof, prof[1:]):
        p0 = P + side * s0 + up * z0
        p1 = P + side * s1 + up * z1
        q1 = Q + side * s1 + up * z1
        q0 = Q + side * s0 + up * z0
        mb.poly(mat, [p0, p1, q1, q0], smooth=True)


def hip_roof(mb, x0, x1, y0, y1, z_eave, z_ridge, mat="roof", t=0.18):
    """Hip roof with 3D ridge/hip caps, bronze gutters, and dark soffit."""
    w, h = x1 - x0, y1 - y0
    half = min(w, h) / 2.0
    if w >= h:
        r0 = Vector((x0 + half, y0 + h / 2.0, z_ridge))
        r1 = Vector((x1 - half, y0 + h / 2.0, z_ridge))
    else:
        r0 = Vector((x0 + w / 2.0, y0 + half, z_ridge))
        r1 = Vector((x0 + w / 2.0, y1 - half, z_ridge))
    c = [
        Vector((x0, y0, z_eave)), Vector((x1, y0, z_eave)),
        Vector((x1, y1, z_eave)), Vector((x0, y1, z_eave)),
    ]
    if w >= h:
        faces = [[c[0], c[1], r1, r0], [c[1], c[2], r1], [c[2], c[3], r0, r1], [c[3], c[0], r0]]
        hips = [(c[0], r0), (c[3], r0), (c[1], r1), (c[2], r1)]
    else:
        faces = [[c[0], c[1], r0], [c[1], c[2], r1, r0], [c[2], c[3], r1], [c[3], c[0], r0, r1]]
        hips = [(c[0], r0), (c[1], r0), (c[2], r1), (c[3], r1)]

    for f in faces:
        mb.poly(mat, f)
    # 3D ridge and hip tile caps
    _ridge_cap(mb, r0, r1, mat=mat, w=0.34, h=0.16)
    for ha, hb in hips:
        _ridge_cap(mb, ha, hb, mat=mat, w=0.28, h=0.13)

    # Dark soffit and bronze fascia + gutter trough
    mb.poly("eave", [Vector((p.x, p.y, z_eave - t)) for p in c[::-1]])
    for k in range(4):
        a, b = c[k], c[(k + 1) % 4]
        mb.poly("gutter", [a - Vector((0, 0, t)), b - Vector((0, 0, t)), b, a])
        A2, B2 = Vector((a.x, a.y)), Vector((b.x, b.y))
        if (B2 - A2).length > 0.1:
            _, tt, nn, LL = seg_frame(A2, B2)
            mb.box("gutter", A2 - tt * 0.05 + nn * 0.14, tt, -nn, LL + 0.1, 0.16, z_eave - 0.12, z_eave + 0.04)


def gable_roof_closed(mb, xw, xe, xr, y0, y1, zw, ze, zr, nb_eave_y, sb_eave_y, mat="roof", t=0.34):
    """West range gable intersecting N & S hipped roofs at exact mathematical valley lines (zero slivers or gaps)."""
    # Exact ridge-to-hip intersection Y coordinates (NB slope 4.5/11.95=0.37657, SB slope 5.0/12.45=0.40161)
    y_n_int = nb_eave_y + (zr - 17.3) / (4.5 / 11.95)   # +27.91
    y_s_int = sb_eave_y - (zr - 17.4) / (5.0 / 12.45)   # -22.08

    W0, W1 = Vector((xw, y_s_int, zw)), Vector((xw, y_n_int, zw))
    E0, E1 = Vector((xe, y_s_int, ze)), Vector((xe, y_n_int, ze))
    R0, R1 = Vector((xr, y_s_int, zr)), Vector((xr, y_n_int, zr))
    # Main west gable slopes clipped cleanly to exact ridge intersection so nothing pokes above the N/S hip planes
    mb.poly(mat, [W0, R0, R1, W1][::-1])
    mb.poly(mat, [R0, E0, E1, R1][::-1])
    _ridge_cap(mb, R0, R1, mat=mat, w=0.34, h=0.16)

    # Watertight terracotta valley saddles closing the height step between west eave (15.9) & N/S eaves (17.3/17.4)
    for y_j, y_in, z_hip in ((nb_eave_y, y_n_int, 17.3), (sb_eave_y, y_s_int, 17.4)):
        t_val = (z_hip - zw) / (zr - zw)
        x_val = xw + (xr - xw) * t_val
        p_w_low = Vector((xw, y_j, zw))
        p_w_hi = Vector((xw, y_j, z_hip))
        p_v = Vector((x_val, y_j, z_hip))
        p_r_in = Vector((xr, y_in, zr))
        # Terracotta sloped valley cap closing the outer west corner seamlessly from overhead & oblique views
        y_outer = y_j - (2.4 if y_j > 0 else -2.4)
        mb.poly(mat, [Vector((xw - 0.12, y_outer, zw)), p_v, Vector((xw - 0.12, y_j, z_hip))] if y_j > 0
                else [Vector((xw - 0.12, y_outer, zw)), Vector((xw - 0.12, y_j, z_hip)), p_v])
        mb.poly("eave", [p_w_low, p_v, p_w_hi] if y_j > 0 else [p_w_low, p_w_hi, p_v])
        _ridge_cap(mb, p_v, p_r_in, mat="roof", w=0.22, h=0.04)
        t_ve = (z_hip - ze) / (zr - ze)
        x_ve = xe - (xe - xr) * t_ve
        p_ve = Vector((x_ve, y_j, z_hip))
        p_e_low = Vector((xe, y_j, ze))
        p_e_hi = Vector((xe, y_j, z_hip))
        mb.poly(mat, [Vector((xe, y_outer, ze)), p_e_hi, p_ve] if y_j > 0 else [Vector((xe, y_outer, ze)), p_ve, p_e_hi])
        mb.poly("eave", [p_e_low, p_e_hi, p_ve] if y_j > 0 else [p_e_low, p_ve, p_e_hi])
        _ridge_cap(mb, p_ve, p_r_in, mat="roof", w=0.22, h=0.04)

    # Dark underside soffit under the deep west eave
    d = Vector((0, 0, 0.05))
    mb.poly("eave", [W0 - d, R0 - d, R1 - d, W1 - d])
    mb.poly("eave", [R0 - d, E0 - d, E1 - d, R1 - d])
    zx = zw + (zr - zw) * (WEST_X - xw) / (xr - xw) - t
    mb.poly("eave", [
        Vector((xw, sb_eave_y, zw - t)), Vector((WEST_X, sb_eave_y, zx)),
        Vector((WEST_X, nb_eave_y, zx)), Vector((xw, nb_eave_y, zw - t)),
    ])
    # West fascia & bronze gutter
    mb.poly("gutter", [
        Vector((xw, sb_eave_y, zw - t)), Vector((xw, nb_eave_y, zw - t)),
        Vector((xw, nb_eave_y, zw)), Vector((xw, sb_eave_y, zw)),
    ])
    mb.box("gutter", (xw - 0.14, sb_eave_y), (0, 1), (1, 0), nb_eave_y - sb_eave_y, 0.16, zw - 0.12, zw + 0.04)


def eave_brackets(mb, wall_rect, eave_rect, z_eave, step=1.8):
    wx0, wx1, wy0, wy1 = wall_rect
    ex0, ex1, ey0, ey1 = eave_rect
    zb, zt = z_eave - 0.75, z_eave - 0.18
    sides = (
        (wy1, wx0, wx1, wy1, ey1 - 0.15, "y"),
        (wy0, wx0, wx1, wy0, ey0 + 0.15, "y"),
        (wx0, wy0, wy1, wx0, ex0 + 0.15, "x"),
        (wx1, wy0, wy1, wx1, ex1 - 0.15, "x"),
    )
    for (_, a0, a1, out_from, out_to, axis) in sides:
        n = int((a1 - a0) / step)
        for k in range(1, n):
            a = a0 + (a1 - a0) * k / n
            if axis == "y":
                mb.abox("eave", a - 0.09, a + 0.09, min(out_from, out_to), max(out_from, out_to), zb + 0.35, zt)
                mb.abox("eave", a - 0.09, a + 0.09, min(out_from, out_from + (out_to - out_from) * 0.35),
                        max(out_from, out_from + (out_to - out_from) * 0.35), zb, zt)
            else:
                mb.abox("eave", min(out_from, out_to), max(out_from, out_to), a - 0.09, a + 0.09, zb + 0.35, zt)
                mb.abox("eave", min(out_from, out_from + (out_to - out_from) * 0.35),
                        max(out_from, out_from + (out_to - out_from) * 0.35), a - 0.09, a + 0.09, zb, zt)


def downpipe(mb, wx, wy, nx, ny, z_eave, reach):
    px, py = wx + nx * 0.30, wy + ny * 0.30
    mb.cyl("gutter", px, py, 0.072, 0.20, z_eave - 0.60, n=12, cap=False, smooth=True)
    strut(mb, Vector((px, py, z_eave - 0.60)), Vector((wx + nx * (reach - 0.10), wy + ny * (reach - 0.10), z_eave - 0.10)),
          0.14, 0.14, mat="gutter")


def roofs(mb):
    NB_W, NB_E = (-16.9, 38.8, 23.6, 43.9), (-18.7, 40.6, 21.8, 45.7)
    SB_W, SB_E = (-16.6, 39.1, -39.7, -18.4), (-18.4, 41.8, -41.5, -16.6)
    hip_roof(mb, NB_E[0], NB_E[1], NB_E[2], NB_E[3], 17.3, 21.8)
    hip_roof(mb, SB_E[0], SB_E[1], SB_E[2], SB_E[3], 17.4, 22.4)
    eave_brackets(mb, NB_W, NB_E, 17.3)
    eave_brackets(mb, SB_W, SB_E, 17.4)

    # Clean brick attic wall + stone cornice between wall plate (TOP=15.6) and hip eave soffit
    for (wr, ze) in ((NB_W, 17.3), (SB_W, 17.4)):
        x0, x1, y0, y1 = wr
        for (A, B) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            wall(mb, Vector(A), Vector(B), TOP, ze - 0.15, 0.40, mat="brick", inner="brick")
            band(mb, Vector(A), Vector(B), ze - 0.50, ze - 0.15, proj=0.12)

    # Downpipes strictly on exterior brick piers (NEVER inside the SW canted bay X=-15.4..3.7!)
    for xx in (-16.0, -3.0, 11.0, 25.0, 37.9):
        downpipe(mb, xx, 43.9, 0, 1, 17.3, 1.8)
    for xx in (28.5, 38.2):
        downpipe(mb, xx, -39.7, 0, -1, 17.4, 1.8)
    downpipe(mb, -16.6, -38.8, -1, 0, 17.4, 1.8)

    # West range gable extending deep into N & S hips with watertight valley closure
    gable_roof_closed(mb, -16.2, 3.5, -6.3, -24.5, 29.0, 15.9, 16.0, 19.6, NB_E[2], SB_E[3])

    # Central dark charcoal EPDM flat roof with perimeter coping, drainage crickets, and clerestory monitor
    mx0, mx1, my0, my1 = MONITOR
    flat = ccw([(3.5, -18.0), (EAST_RECESS_X, -18.0), (EAST_RECESS_X, 22.0), (3.5, 22.0)])
    slab(mb, "flat", flat, [MONITOR], 16.0, z_under=TOP)
    # East parapet wall & bronze coping along flat roof edge
    mb.abox("brick", EAST_RECESS_X - 0.35, EAST_RECESS_X + 0.05, -18.0, 22.0, 15.6, 16.55)
    mb.abox("stone", EAST_RECESS_X - 0.42, EAST_RECESS_X + 0.12, -18.0, 22.0, 16.55, 16.72)
    # Subtle EPDM drainage crickets & roof curbs (aerial_world_imagery.png)
    mb.poly("flat", [(18.0, -14.0, 16.02), (29.5, -14.0, 16.02), (29.5, 14.0, 16.02), (18.0, 14.0, 16.02)])
    mb.poly("flat", [(18.0, -14.0, 16.02), (29.5, -14.0, 16.02), (24.0, 0.0, 16.28)])
    mb.poly("flat", [(29.5, -14.0, 16.02), (29.5, 14.0, 16.02), (24.0, 0.0, 16.28)])
    mb.poly("flat", [(29.5, 14.0, 16.02), (18.0, 14.0, 16.02), (24.0, 0.0, 16.28)])
    mb.poly("flat", [(18.0, 14.0, 16.02), (18.0, -14.0, 16.02), (24.0, 0.0, 16.28)])
    # Low mechanical exhaust curb on north flat roof strip
    mb.abox("gutter", 21.0, 25.5, 15.5, 19.2, 16.0, 17.15)
    mb.abox("flat", 20.9, 25.6, 15.4, 19.3, 17.15, 17.25)

    # Clerestory daylight monitor over the 3-story atrium (dark charcoal EPDM cap + dark bronze mullions + real glass)
    for (A, B) in (((mx0, my0), (mx1, my0)), ((mx1, my0), (mx1, my1)), ((mx1, my1), (mx0, my1)), ((mx0, my1), (mx0, my0))):
        L_seg = (Vector(B) - Vector(A)).length
        wall(mb, Vector(A), Vector(B), 16.0, 19.1, 0.26, [(0.25, L_seg - 0.25, 16.45, 18.80, "win")],
             mat="gutter", mull=1.45, frame="frame", inner="white", glass_mat="glass")
    # Dark EPDM monitor roof deck + overhanging dark bronze coping fascia
    mb.abox("flat", mx0 - 0.15, mx1 + 0.15, my0 - 0.15, my1 + 0.15, 19.12, 19.32)
    mb.abox("gutter", mx0 - 0.32, mx1 + 0.32, my0 - 0.32, my1 + 0.32, 19.05, 19.38)
    mb.abox("flat", mx0 - 0.22, mx1 + 0.22, my0 - 0.22, my1 + 0.22, 19.36, 19.44)
    # Standing-seam ribs across monitor cap
    for k in range(1, 10):
        xx = mx0 + (mx1 - mx0) * k / 10.0
        mb.abox("gutter", xx - 0.03, xx + 0.03, my0 - 0.15, my1 + 0.15, 19.44, 19.49)

    # SW angled bay (Hiler Theater stage house): clean dark EPDM flat roof + neat limestone/bronze parapet coping
    bay = ccw([(-15.4, -39.7), (3.7, -39.7), (-0.9, -44.2), (-10.8, -44.3)])
    slab(mb, "flat", bay, [], TOP + 0.25, z_under=TOP)
    for (A, B) in (((-15.4, -39.7), (-10.8, -44.3)), ((-10.8, -44.3), (-0.9, -44.2)), ((-0.9, -44.2), (3.7, -39.7))):
        wall(mb, Vector(A), Vector(B), TOP, TOP + 0.55, 0.42, mat="brick", inner="flat")
        band(mb, Vector(A), Vector(B), TOP + 0.52, TOP + 0.70, proj=0.10)

    # NE & SE stair-tower flat roof caps (clean dark EPDM + parapet coping, zero stray battlement teeth!)
    for box_cap in (
        [(EAST_RECESS_X, 17.6), (39.9, 17.6), (39.9, 25.1), (EAST_RECESS_X, 25.1)],
        [(39.1, -26.6), (40.0, -26.6), (40.0, -18.0), (39.1, -18.0)],
    ):
        slab(mb, "flat", ccw(box_cap), [], TOP + 0.25, z_under=TOP)
        P = ccw(box_cap)
        for k in range(len(P)):
            A, B = Vector(P[k]), Vector(P[(k + 1) % len(P)])
            if (B - A).length > 0.2:
                band(mb, A, B, TOP, TOP + 0.35, proj=0.06)
