"""Exterior walls, accurate 4-facade opening schedules, west range, and canopies for WALC."""
import math
import bpy
from mathutils import Vector
from .walc_geom import (
    COLL, LB, L1, L2, L3, TOP,
    GROUND, UPPER, PIERS_Y, WEST_X, ARCADE_D, ARCADE_H, EAST_RECESS_X, RECESS_Y,
    seg_frame, wall, band, slab, strut, ccw,
)


def glass_canopy(mb, A, t, n, u0, u1, z_canopy, proj=1.8, tie_top_dz=1.05):
    """Translucent blue-green laminated glass canopy on dark steel outriggers, purlins, and diagonal tie-rods."""
    w = u1 - u0
    # Laminated translucent glass sheet
    mb.box("canopy", A + t * u0 + n * 0.06, t, n, w, proj, z_canopy, z_canopy + 0.035)
    # Dark steel front & rear edge purlins
    mb.box("frame", A + t * u0 + n * 0.08, t, n, w, 0.06, z_canopy - 0.09, z_canopy)
    mb.box("frame", A + t * u0 + n * (proj - 0.22), t, n, w, 0.06, z_canopy - 0.08, z_canopy)
    mb.box("frame", A + t * u0 + n * (proj * 0.50), t, n, w, 0.05, z_canopy - 0.08, z_canopy)
    # Outrigger cantilever steel arms + diagonal tension tie-rods bolted to wall
    n_arms = max(2, int(round(w / 1.35)) + 1)
    for k in range(n_arms):
        uu = u0 + 0.18 + (w - 0.36) * k / max(1, n_arms - 1)
        q = A + t * uu
        strut(mb, Vector((q.x, q.y, z_canopy - 0.12)), Vector((q.x + n.x * proj, q.y + n.y * proj, z_canopy - 0.05)),
              0.12, 0.07, mat="gutter")
        # Stainless glass standoff buttons on top of glass
        for frac in (0.25, 0.85):
            px, py = q.x + n.x * (proj * frac), q.y + n.y * (proj * frac)
            mb.cyl("stainless", px, py, 0.032, z_canopy + 0.03, z_canopy + 0.055, n=8)
        if k in (0, n_arms - 1) or (n_arms >= 4 and k in (1, n_arms - 2)):
            mb.hcyl("gutter", Vector((q.x + n.x * 0.04, q.y + n.y * 0.04, z_canopy + tie_top_dz)),
                    Vector((q.x + n.x * (proj * 0.86), q.y + n.y * (proj * 0.86), z_canopy + 0.02)), 0.018, n=8)


def band_skip_doors(mb, A, B, z0, z1, ops, proj=0.10, mat="stone", ext=0.05):
    """Stone plinth/base band cut cleanly around any ground-floor doorway so doors extend down to Z=0.0."""
    A, t, n, L = seg_frame(A, B)
    cuts = sorted((o[0] - 0.06, o[1] + 0.06) for o in ops if len(o) > 4 and o[4] == "door" and o[2] < z1 and o[3] > z0)
    if not cuts:
        band(mb, A, B, z0, z1, proj=proj, mat=mat, ext=ext)
        return
    # Merge adjacent double-door cuts so no tiny limestone nub remains between paired doors
    merged = [list(cuts[0])]
    for a, b in cuts[1:]:
        if a <= merged[-1][1] + 0.45:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    u = -ext
    for a, b in merged:
        if a > u + 0.02:
            mb.box(mat, A + t * u + n * proj, t, -n, a - u, proj + 0.05, z0, z1)
        u = max(u, b)
    if u < L + ext - 0.02:
        mb.box(mat, A + t * u + n * proj, t, -n, (L + ext) - u, proj + 0.05, z0, z1)


def trims(mb, A, t, n, ops):
    """Honed limestone sills, lintels, and ground-floor transom panels."""
    for o in ops:
        if len(o) > 4 and o[4] in ("void", "door"):
            continue
        u0, u1, za, zb = o[:4]
        mb.box("stone", A + t * (u0 - 0.12) + n * 0.10, t, -n, u1 - u0 + 0.24, 0.16, za - 0.16, za)
        mb.box("stone", A + t * (u0 - 0.15) + n * 0.10, t, -n, u1 - u0 + 0.30, 0.16, zb, zb + 0.30)
        if za < 1.5 and 3.0 < (zb - za) < 4.5:
            zp = za + (zb - za) * 0.66
            mb.box("stone", A + t * u0 + n * 0.03, t, -n, u1 - u0, 0.20, zp, zp + 0.32)


def basketweave_panels(mb, A, t, n, L, ops, frieze_top=None):
    """45-degree basketweave brick spandrel panels strictly within window columns (never protruding above wall top)."""
    cols = {}
    for o in ops:
        if (len(o) > 4 and o[4] in ("void", "door")) or o[2] < L2:
            continue
        cols.setdefault((round(o[0], 2), round(o[1], 2)), []).append(o)
    for (u0, u1), wins in cols.items():
        a, b = max(0.08, u0 - 0.04), min(L - 0.08, u1 + 0.04)
        if b - a < 0.2:
            continue
        P0, P1 = A + t * a + n * 0.008, A + t * b + n * 0.008
        voids = [(o[0] - a - 0.18, o[1] - a + 0.18, o[2] - 0.17, o[3] + 0.31, "void") for o in wins]
        wall(mb, P0, P1, 5.56, 14.54, 0.008, voids, mat="brickd", inner="brickd")
        if frieze_top and frieze_top > 14.85:
            wall(mb, P0, P1, 14.81, frieze_top, 0.008, (), mat="brickd", inner="brickd")


def _north_openings(L, z0, z1):
    """North facade (V02 purdue_2018_facade.jpg): u=0 is NE corner, u=L (~55.7m) is NW corner."""
    ops = []
    # NW corner brick bay (u=46.5..55.7): 2 small stacked single windows on L2/L3 + L1 windows
    # NE corner brick bay (u=0..9.5): matching 2 small stacked single windows on L2/L3 + L1 windows
    for c in (3.0, 6.2, L - 6.2, L - 3.0):
        if z0 < 1.0:
            ops.append((c - 0.72, c + 0.72, 1.1, 4.4))
        else:
            ops.append((c - 0.62, c + 0.62, 6.6, 9.35))
            ops.append((c - 0.62, c + 0.62, 11.4, 14.15))
    # Two recessed vertical full-height dark stair slots flanking the central 4 bays
    for c in (11.5, L - 10.6):
        ops.append((c - 0.90, c + 0.90, max(z0, 0.0) + 1.0, min(z1, 14.3)))
    # 4 tall continuous 2-story vertical window bands across the middle (u=15.0..42.5)
    for b in range(4):
        c = 17.8 + b * 7.2
        if z0 < 1.0:
            if b == 1:
                # North ground-floor glazed entrance doors
                ops += [(c - 1.85, c - 0.15, 0.0, 2.55, "door"), (c + 0.15, c + 1.85, 0.0, 2.55, "door"),
                        (c - 1.85, c + 1.85, 2.70, 4.35, "win")]
            else:
                ops += [(c - 1.65, c - 0.15, 1.1, 4.45), (c + 0.15, c + 1.65, 1.1, 4.45)]
        else:
            ops.append((c - 1.75, c + 1.75, 6.2, 14.3))
    return [o for o in ops if o[0] > 0.45 and o[1] < L - 0.45]


def _south_openings(L, z0, z1):
    """South facade (V09 gallery_southeast_dean_2021.png): u=0 is SW bay junction, u=L (~35.4m) is SE corner."""
    ops = []
    # 6 narrow vertical single windows (1-1-1-1-1-1 rhythm) across west/center section
    for k in range(6):
        c = 3.4 + k * 3.45
        if z0 >= 1.0:
            ops.append((c - 0.56, c + 0.56, 6.6, 9.35))
            ops.append((c - 0.56, c + 0.56, 11.4, 14.15))
        elif k >= 4:
            ops.append((c - 0.56, c + 0.56, 1.4, 4.35))
    # SE corner bay (u=27.5..35.4): 2 paired wider windows per floor
    for c in (29.2, 32.6):
        if z0 < 1.0:
            ops.append((c - 0.85, c + 0.85, 1.1, 4.5))
        else:
            ops.append((c - 0.82, c + 0.82, 6.6, 9.35))
            ops.append((c - 0.82, c + 0.82, 11.4, 14.15))
    return [o for o in ops if o[0] > 0.45 and o[1] < L - 0.45]


def _east_block_openings(L, z0, z1, has_entry=True):
    """SE/NE East faces (V09 + user_provided_east_corner.jpg): 1 - 3 - 1 grouping + real recessed L1 door."""
    ops = []
    c_mid = L * 0.50
    c_s, c_n = 2.05, L - 2.05
    if z0 < 1.0:
        ops.append((c_s - 0.62, c_s + 0.62, 1.15, 4.4))
        ops.append((c_n - 0.62, c_n + 0.62, 1.15, 4.4))
        if has_entry:
            ops += [
                (c_mid - 1.95, c_mid - 0.12, 0.0, 2.50, "door"),
                (c_mid + 0.12, c_mid + 1.95, 0.0, 2.50, "door"),
                (c_mid - 1.95, c_mid + 1.95, 2.65, 3.65, "win"),
            ]
        else:
            for k in (-1, 0, 1):
                ops.append((c_mid + k * 1.45 - 0.58, c_mid + k * 1.45 + 0.58, 1.15, 4.4))
    else:
        for (za, zb) in ((6.6, 9.35), (11.4, 14.15)):
            ops.append((c_s - 0.58, c_s + 0.58, za, zb))
            ops.append((c_n - 0.58, c_n + 0.58, za, zb))
            # Center 3-window group
            ops.append((c_mid - 2.05, c_mid + 2.05, za, zb))
    return [o for o in ops if o[0] > 0.45 and o[1] < L - 0.45]


def facade_openings(kind, L, z0, z1):
    ops = []
    if kind == "north":
        return _north_openings(L, z0, z1)
    if kind == "south":
        return _south_openings(L, z0, z1)
    if kind == "sw_bay":
        # Glazed SW chamfered/canted bay on all 3 faces (V09)
        w = max(1.8, L - 2.1)
        c = L / 2.0
        if z0 < 1.0:
            ops.append((c - w / 2, c + w / 2, 1.3, 4.4))
        else:
            ops.append((c - w / 2, c + w / 2, 6.2, 9.4))
            ops.append((c - w / 2, c + w / 2, 11.2, 14.2))
        return ops
    if kind == "end":
        # West faces of NW & SW end blocks: single, double, double, single (V05)
        widths = [1.15, 2.45, 2.45, 1.15]
        cs = [L * f for f in (0.14, 0.38, 0.62, 0.86)]
        for c, w in zip(cs, widths):
            if z0 < 1.0:
                ops.append((c - 1.15, c + 1.15, 1.1, 4.55))
            else:
                ops += [(c - w / 2, c + w / 2, 6.6, 9.4), (c - w / 2, c + w / 2, 11.4, 14.2)]
    elif kind == "east_se":
        return _east_block_openings(L, z0, z1, has_entry=True)
    elif kind == "east_ne":
        return _east_block_openings(L, z0, z1, has_entry=True)
    elif kind == "east_stair":
        # 3-story glazed stair tower return (V09, user_provided_east_corner.jpg)
        w = min(3.4, L - 2.2)
        ops = [(L / 2 - w / 2, L / 2 + w / 2, max(z0, 0.0) + 1.0, min(z1, 14.35))]
    elif kind == "strip":
        ops = [(L / 2 - 0.75, L / 2 + 0.75, max(z0, 0.0) + 1.0, min(z1, 14.3))]
    elif kind == "strip2":
        ops = [(c - 0.72, c + 0.72, max(z0, 0.0) + 1.0, min(z1, 14.3)) for c in (L / 2 - 0.85, L / 2 + 0.85)]
    elif kind == "east_recess":
        nb = max(1, int(L / 4.2))
        bw = L / nb
        for b in range(nb):
            c = b * bw + bw / 2
            for (za, zb) in ((6.6, 9.4), (11.4, 14.2)):
                if z0 <= za and zb <= z1:
                    ops.append((c - 0.72, c + 0.72, za, zb))
    return [o for o in ops if o[0] > 0.4 and o[1] < L - 0.4]


def facade_kind(A, B):
    _, t, n, L = seg_frame(A, B)
    mid = (A + B) / 2
    # Detect SW chamfered/canted bay (all 3 faces: angled SW, flat S at y=-44.2, angled SE)
    if mid.y < -40.2:
        return "sw_bay"
    if n.x < -0.9:
        if 5.0 < L <= 15.0 and mid.y > 0:
            return "strip2"
        return "end" if L > 15.0 else ("strip" if L > 5.0 else "plain")
    if n.y > 0.9:
        return "north" if L > 15.0 else ("strip" if L > 5.0 else "plain")
    if n.y < -0.9:
        return "south" if L > 15.0 else ("strip" if L > 5.0 else "plain")
    if n.x > 0.9:
        if abs(mid.x - EAST_RECESS_X) < 0.5:
            return "east_recess"
        if 17.0 <= mid.y <= 25.5 or -26.8 <= mid.y <= -17.5:
            return "east_stair"
        if mid.y < -26.5 and L > 8.0:
            return "east_se"
        if mid.y > 25.0 and L > 8.0:
            return "east_ne"
    return "plain"


def east_wing_face(mb, A, B, L, zt):
    """One-story East Wing (Lecture Hall 1018) with trimmed entrance canopy (1.50m proj, respecting Potter gap)."""
    _, t, n, _ = seg_frame(A, B)
    entrance = n.x > 0.9 and abs(A.x - 42.1) < 0.25
    ops = []
    if entrance:
        c = L / 2.0
        ops = [
            (c - 1.95, c - 0.12, 0.0, 2.45, "door"),
            (c + 0.12, c + 1.95, 0.0, 2.45, "door"),
            (c - 1.95, c - 0.12, 2.60, 3.35, "win"),
            (c + 0.12, c + 1.95, 2.60, 3.35, "win"),
        ]
    else:
        ng = max(0, int((L - 2.0) / 5.0))
        for g in range(ng):
            cg = 1.0 + (L - 2.0) * (g + 0.5) / ng
            for k in (-1, 0, 1):
                ops.append((cg + k * 1.12 - 0.48, cg + k * 1.12 + 0.48, 4.75, 6.05))
        if L > 9.0:
            cg = L / 2.0
            for k in (-1, 0, 1):
                ops.append((cg + k * 1.12 - 0.48, cg + k * 1.12 + 0.48, 2.1, 3.6))
    ops = [o for o in ops if o[0] > 0.45 and o[1] < L - 0.45]
    wall(mb, A, B, LB, zt, 0.45, ops, mat="brick", frame="wframe", units=True)
    trims(mb, A, t, n, [o for o in ops if len(o) == 4])
    band_skip_doors(mb, A, B, -0.05, 1.60, ops, proj=0.12)
    band(mb, A, B, 4.20, 4.45, proj=0.08)
    band(mb, A, B, zt - 0.55, zt, proj=0.14)
    if L > 2.4 and not entrance:
        P0, P1 = A + t * 0.85 + n * 0.008, A + t * (L - 0.85) + n * 0.008
        voids = [(o[0] - 0.85 - 0.2, o[1] - 0.85 + 0.2, o[2] - 0.17, o[3] + 0.31, "void") for o in ops if o[2] < 4.2]
        wall(mb, P0, P1, 1.61, 4.19, 0.008, voids, mat="brickd", inner="brickd")
        wall(mb, P0, P1, 6.30, zt - 0.56, 0.008, (), mat="brickd", inner="brickd")
    if entrance:
        c = L / 2.0
        # Limestone entrance fascia panel above the doors (user_provided_east_entrance.jpg)
        mb.box("stone", A + t * (c - 2.2) + n * 0.10, t, -n, 4.4, 0.16, 3.45, zt - 0.55)
        # Trimmed translucent glass canopy (1.50 m projection instead of 2.69 m)
        glass_canopy(mb, A, t, n, c - 2.35, c + 2.35, 3.55, proj=1.50, tie_top_dz=0.95)
        # Concrete threshold pad
        mb.box("slab", A + t * (c - 2.4) + n * 0.02, t, n, 4.8, 1.60, -0.05, 0.06)


def exterior_walls(mb):
    for poly, z0, z1 in ((GROUND, LB, L2), (UPPER, L2, TOP)):
        P = [Vector(p) for p in poly]
        for k in range(len(P)):
            A, B = P[k], P[(k + 1) % len(P)]
            _, t, n, L = seg_frame(A, B)
            if L < 0.3:
                continue
            if n.x < -0.9 and abs(A.x - WEST_X) < 0.2:
                continue
            low_hall = (
                z0 < 0 and min(A.x, B.x) > EAST_RECESS_X - 0.1
                and RECESS_Y[0] < A.y < RECESS_Y[1] and RECESS_Y[0] < B.y < RECESS_Y[1] + 0.1
            )
            if low_hall:
                east_wing_face(mb, A, B, L, 7.2)
                continue
            if z0 < 0 and min(A.x, B.x) > EAST_RECESS_X - 0.1:
                ya, yb = max(min(A.y, B.y), RECESS_Y[0]), min(max(A.y, B.y), RECESS_Y[1])
                if yb - ya > 0.2:
                    P0, P1 = (Vector((A.x, ya)), Vector((A.x, yb))) if B.y > A.y else (Vector((A.x, yb)), Vector((A.x, ya)))
                    wall(mb, P0, P1, L2, 7.2, 0.45, (), mat="brick")
                    band(mb, P0, P1, 6.65, 7.2, proj=0.14)
            kind = facade_kind(A, B)
            ops = facade_openings(kind, L, max(z0, 0.0), z1)
            is_sw_bay = (kind == "sw_bay")
            in_mat = "theater_wall" if is_sw_bay else "white"
            end_m = "theater_wall" if is_sw_bay else None
            wall(mb, A, B, z0, z1, 0.45, ops, mat="brick", frame="wframe", units=True, inner=in_mat, end_mat=end_m)
            # Basketweave spandrels strictly on upper floors; NO frieze protruding above TOP on stepped stair towers or SW bay
            if z0 >= L2:
                # Only the main rectangular N & S end block faces (under the 17.3/17.4 hip eaves) get a frieze up to 16.75
                on_main_eave = kind in ("north", "south", "end")
                basketweave_panels(mb, A, t, n, L, ops, frieze_top=16.75 if on_main_eave else None)
            trims(mb, A, t, n, ops)
            if z0 < 0:
                band_skip_doors(mb, A, B, -0.05, 1.05, ops, proj=0.10)
                if kind not in ("strip", "strip2", "east_stair"):
                    band(mb, A, B, 5.00, 5.55, proj=0.12)
            else:
                band(mb, A, B, 14.55, 14.82, proj=0.08)
            # Shallow brick corner/bay pilasters
            if kind in ("north", "south", "end", "east_se", "east_ne", "sw_bay"):
                us = [0.0, L - 0.85]
                if kind == "north":
                    us += [10.0, 13.4, 20.9, 28.1, 35.3, 42.5]
                elif kind == "south":
                    us += [24.0]
                for u in us:
                    if 0.0 <= u <= L - 0.8:
                        mb.box("brick", A + t * u + n * 0.14, t, -n, 0.85, 0.16, z0 if z0 >= 0 else 1.05, z1)
            # Entrance canopies directly over real recessed glazed doors!
            if z0 < 0 and kind in ("east_se", "east_ne"):
                c_mid = L * 0.50
                glass_canopy(mb, A, t, n, c_mid - 2.30, c_mid + 2.30, 3.85, proj=1.60, tie_top_dz=1.00)
                mb.box("slab", A + t * (c_mid - 2.5) + n * 0.02, t, n, 5.0, 1.80, -0.05, 0.14)
                mb.box("slab", A + t * (c_mid - 2.6) + n * 1.82, t, n, 5.2, 0.45, -0.05, 0.07)
            if z0 < 0 and kind == "north":
                # North entrance canopy over b=1 doors (kept cleanly within north eave Y <= 44.62)
                c_n = 17.8 + 7.2
                glass_canopy(mb, A, t, n, c_n - 2.20, c_n + 2.20, 4.10, proj=0.70, tie_top_dz=0.80)
            if z0 < 0 and kind == "south":
                # Low stepped limestone retaining wall & plaza curb along south walkway (V09)
                mb.box("brick", A + t * 0.4 + n * 0.95, t, -n, 16.5, 0.35, -0.05, 1.25)
                mb.box("stone", A + t * 0.35 + n * 1.00, t, -n, 16.6, 0.45, 1.25, 1.42)
                mb.box("stone", A + t * 17.0 + n * 0.70, t, -n, L - 17.5, 0.70, -0.05, 0.45)

    # Low East Wing dark charcoal EPDM flat roof + parapet coping
    low = ccw([
        (EAST_RECESS_X, -18.0), (40.0, -18.0), (40.0, -12.7), (42.1, -12.7), (42.1, -7.8),
        (36.0, -7.8), (36.0, 10.7), (39.9, 10.7), (39.9, 17.6), (EAST_RECESS_X, 17.6),
    ])
    slab(mb, "flat", low, [], 6.95, z_under=6.60)


def west_range(mb):
    """Iconic glazed west range: 6 limestone piers, 7 bays, projecting dark olive-bronze shadow-box frames
    with accurate 65% lower (4 tall panes + low muntin) / 35% upper (2x4 grid) divisions, translucent blue-green
    glass canopies on steel outriggers + tie-rods, and bronze name lettering (purdue_2026_entry.png)."""
    ys = [-18.4] + [v for p in PIERS_Y for v in p] + [16.6]
    bays = [(ys[i], ys[i + 1]) for i in range(0, len(ys), 2)]
    x = WEST_X
    xs = x + ARCADE_D
    zr = 15.9 + (19.6 - 15.9) * (x - (-16.2)) / (-6.3 - (-16.2)) - 0.35

    for (y0, y1) in bays:
        y0 = max(y0, -17.4)
        y1 = min(y1, 15.6)
        A, B = Vector((x, y1)), Vector((x, y0))
        L = y1 - y0
        # Recessed limestone backing around the full-height reading-room window bay
        wall(mb, A, B, ARCADE_H, zr, 0.32, [(0.26, L - 0.26, 5.90, 14.95, "void")], mat="stone", inner="white")

        # Continuous semi-transparent reading-room window glazing plane
        wy0, wy1 = y0 + 0.28, y1 - 0.28
        ww = wy1 - wy0
        wmid = (wy0 + wy1) / 2.0
        mb.abox("glass", x - 0.14, x - 0.11, wy0, wy1, 5.95, 14.90)

        # Bold projecting dark olive-charcoal shadow-box perimeter casing (~0.50 m forward of glass!)
        xf_out, xf_in = x - 0.88, x - 0.08
        mb.abox("frame", xf_out, xf_in, y1 - 0.34, y1 - 0.18, 5.75, 15.08)   # north jamb
        mb.abox("frame", xf_out, xf_in, y0 + 0.18, y0 + 0.34, 5.75, 15.08)   # south jamb
        mb.abox("frame", xf_out, xf_in, y0 + 0.18, y1 - 0.18, 14.92, 15.14)  # top head hood
        mb.abox("frame", xf_out, xf_in, y0 + 0.18, y1 - 0.18, 5.68, 5.95)    # projecting sill box

        # Accurate 65% lower (Z=5.95..11.75) / 35% upper (Z=11.98..14.92) muntin rhythm (purdue_2026_entry.png)
        # Heavy central vertical mullion + horizontal transom bar at 65% height
        mb.abox("frame", x - 0.36, x - 0.06, wmid - 0.075, wmid + 0.075, 5.95, 14.92)
        mb.abox("frame", x - 0.34, x - 0.06, wy0, wy1, 11.74, 11.98)
        # Secondary vertical mullions dividing each half into 2 panes -> 4 tall lower panes across
        for q_frac in (0.25, 0.75):
            yy = wy0 + ww * q_frac
            mb.abox("frame", x - 0.22, x - 0.08, yy - 0.032, yy + 0.032, 5.95, 14.92)
        # Single low horizontal muntin near sill (Z=6.75) in lower section
        mb.abox("frame", x - 0.22, x - 0.08, wy0, wy1, 6.72, 6.78)
        # Single mid-transom horizontal muntin (Z=13.45) in upper section -> clean 2 rows x 4 cols upper grid!
        mb.abox("frame", x - 0.22, x - 0.08, wy0, wy1, 13.42, 13.48)

        # Ground floor arcade shopfront set back at xs = -7.7
        S0, S1 = Vector((xs, y1 - 0.45)), Vector((xs, y0 + 0.45))
        Ls = (S1 - S0).length
        mid_bay = abs((y0 + y1) / 2) < 9.0
        if mid_bay:
            ops = [
                (0.10, Ls / 2 - 0.95, 0.0, ARCADE_H - 0.28, "win"),
                (Ls / 2 - 0.90, Ls / 2 + 0.90, 0.0, 2.45, "door"),
                (Ls / 2 - 0.90, Ls / 2 + 0.90, 2.60, ARCADE_H - 0.28, "win"),
                (Ls / 2 + 0.95, Ls - 0.10, 0.0, ARCADE_H - 0.28, "win"),
            ]
        else:
            ops = [(0.10, Ls - 0.10, 0.0, ARCADE_H - 0.28, "win")]
        wall(mb, S0, S1, L1, ARCADE_H, 0.25, ops, mat="brick", mull=1.0, frame="frame")
        mb.abox("brick", xs - 0.10, xs + 0.35, y1 - 0.45, y1 + 0.10, L1, ARCADE_H)
        mb.abox("brick", xs - 0.10, xs + 0.35, y0 - 0.10, y0 + 0.45, L1, ARCADE_H)
        if mid_bay:
            for yy in (S0.y - (Ls / 2 - 0.90), S0.y - Ls / 2, S0.y - (Ls / 2 + 0.90)):
                mb.abox("frame", xs - 0.12, xs - 0.04, yy - 0.045, yy + 0.045, 0.0, 2.45)
        mb.abox("stone", x - 0.05, xs, y0, y1, ARCADE_H - 0.06, ARCADE_H)
        mb.abox("stone", x, x + 0.30, y0, y1, LB, L1)

        # Suspended translucent blue-green glass entrance canopy with steel outriggers & diagonal tie-rods
        glass_canopy(mb, Vector((x - 0.05, y1)), Vector((0, -1)), Vector((-1, 0)), 0.12, L - 0.12, 4.12, proj=2.15, tie_top_dz=1.02)

    # Six freestanding honed limestone piers + two end piers with chamfered bases and splayed dark steel eave struts
    for (p0, p1) in PIERS_Y + [(16.6 - 1.0, 16.6), (-18.4, -17.4)]:
        mb.abox("stone", x - 1.30, x + 0.10, p0, p1, -0.05, TOP + 0.20)
        mb.abox("stone", x - 0.05, x + 0.30, p0 - 0.05, p1 + 0.05, TOP, zr + 0.05)
        mb.abox("stone", x - 1.48, x + 0.20, p0 - 0.14, p1 + 0.14, -0.05, 0.95)
        mb.abox("stone", x - 1.40, x + 0.16, p0 - 0.08, p1 + 0.08, 0.95, 1.10)
        c = (p0 + p1) / 2.0
        for s_ in (-1, 1):
            strut(mb, Vector((x - 1.30, c + s_ * 0.22, TOP - 1.35)), Vector((-15.85, c + s_ * 0.55, 15.95)), 0.12, 0.10, mat="gutter")
        strut(mb, Vector((x - 1.30, c, TOP + 0.15)), Vector((-15.85, c, 16.00)), 0.10, 0.10, mat="gutter")

    # Continuous honed limestone name band across the piers
    mb.abox("stone", x - 1.52, x + 0.10, -16.8, 15.0, 4.60, 5.62)
    mb.abox("stone", x - 0.35, x + 0.10, -18.4, 16.6, 4.60, 5.65)


def name_letters(M, root):
    cu = bpy.data.curves.new("WALC_SP_Name", "FONT")
    cu.body = "THOMAS S. AND HARVEY D. WILMETH ACTIVE LEARNING CENTER"
    cu.size = 0.52
    cu.extrude = 0.035
    cu.align_x = "CENTER"
    cu.materials.append(M["letter"])
    ob = bpy.data.objects.new("WALC_SP_Name_Letters", cu)
    ob.location = (WEST_X - 1.56, -0.9, 4.92)
    ob.rotation_euler = (math.radians(90), 0, math.radians(270))
    bpy.data.collections[COLL].objects.link(ob)
    ob.parent = root
