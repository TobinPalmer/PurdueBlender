"""Central 3-story Clerestory Atrium, Grand Reading Room, L1 West Commons, and L3 Walkway for WALC."""
import math
from mathutils import Vector
from .walc_geom import (
    LB, L1, L2, L3, TOP, FLOOR_T,
    GROUND, UPPER, WEST_X, ARCADE_D, ATRIUM, READING_VOID, MONITOR,
    seg_frame, wall, slab, strut, grid,
)


def reading_chair_3d(mb, cx, cy, z, ang, wood_mat="tablewood", cushion_mat="fabric"):
    """Detailed 3D wood-framed reading armchair with 4 legs, rails, cushion, contoured back, and armrests."""
    d = Vector((math.cos(ang), math.sin(ang)))
    p = Vector((-d.y, d.x))
    c = Vector((cx, cy))
    w, dp = 0.50, 0.48
    # Four tapered wooden legs
    for sx in (-1, 1):
        for sy in (-1, 1):
            lp = c + d * (sx * (dp / 2 - 0.04)) + p * (sy * (w / 2 - 0.04))
            zh = z + (0.86 if sx < 0 else 0.65)
            mb.box(wood_mat, lp - d * 0.022 - p * 0.022, d, p, 0.044, 0.044, z, zh)
    # Seat apron & upholstered seat cushion
    o = c - d * (dp / 2) - p * (w / 2)
    mb.box(wood_mat, o, d, p, dp, w, z + 0.39, z + 0.43)
    mb.box(cushion_mat, o + d * 0.03 + p * 0.03, d, p, dp - 0.06, w - 0.06, z + 0.43, z + 0.49)
    # Framed upholstered backrest (top & bottom wood rails + cushion panel)
    mb.box(wood_mat, o, d, p, 0.045, w, z + 0.82, z + 0.88)
    mb.box(wood_mat, o, d, p, 0.045, w, z + 0.48, z + 0.53)
    mb.box(cushion_mat, o + d * 0.01 + p * 0.04, d, p, 0.04, w - 0.08, z + 0.53, z + 0.82)
    # Wooden armrests on both sides
    for sy in (-1, 1):
        ao = c - d * (dp / 2) + p * (sy * (w / 2 - 0.025) - 0.025)
        mb.box(wood_mat, ao, d, p, dp, 0.05, z + 0.63, z + 0.67)


def office_chair_3d(mb, cx, cy, z, ang, mat="chair"):
    """Ergonomic 3D office task chair with pedestal base, upholstered seat, curved backrest, and armrests."""
    d = Vector((math.cos(ang), math.sin(ang)))
    p = Vector((-d.y, d.x))
    c = Vector((cx, cy))
    mb.cyl("steel", cx, cy, 0.032, z + 0.05, z + 0.44, n=6, cap=False, smooth=False)
    mb.box("steel", c - d * 0.24 - p * 0.025, d, p, 0.48, 0.05, z + 0.02, z + 0.06)
    mb.box("steel", c - d * 0.025 - p * 0.24, d, p, 0.05, 0.48, z + 0.02, z + 0.06)
    o = c - d * 0.22 - p * 0.23
    mb.box(mat, o, d, p, 0.44, 0.46, z + 0.44, z + 0.50)
    mb.box(mat, o - d * 0.02, d, p, 0.055, 0.44, z + 0.50, z + 0.96)
    for sy in (-1, 1):
        mb.box("steel", c - d * 0.14 + p * (sy * 0.22 - 0.02), d, p, 0.28, 0.04, z + 0.64, z + 0.67)


def _fritted_railing(mb, A, B, z, h=1.08):
    """Translucent vertically-fritted glass guardrail with smooth brushed stainless top handrail & stanchions."""
    A, B = Vector(A), Vector(B)
    _, t, n, L = seg_frame(A, B)
    if L < 0.2:
        return
    mb.box("steel", A, t, -n, L, 0.06, z, z + 0.07)
    mb.box("railglass", A - n * 0.015, t, -n, L, 0.022, z + 0.07, z + h - 0.06)
    mb.hcyl("stainless", Vector((A.x - n.x * 0.03, A.y - n.y * 0.03, z + h)),
            Vector((B.x - n.x * 0.03, B.y - n.y * 0.03, z + h)), 0.026, n=12)
    np_ = max(2, int(L / 1.8) + 1)
    for k in range(np_):
        q = A + t * (L * k / (np_ - 1)) - n * 0.03
        mb.cyl("stainless", q.x, q.y, 0.018, z + 0.05, z + h, n=10)


def build_floors_and_columns(mb):
    """Floor slabs, ceilings, atrium guardrails, and continuous smooth full-height round concrete columns."""
    slab(mb, "slab", GROUND, [], LB - 0.05)
    slab(mb, "woodfloor", GROUND, [], L1, z_under=L1 - FLOOR_T, under_mat="white")
    # L1 West Commons commercial striped carpet overlay (turner_003.jpg)
    mb.abox("carpet_commons", WEST_X + ARCADE_D + 0.05, 5.45, -18.0, 16.4, L1 + 0.004, L1 + 0.016)
    slab(mb, "carpet", UPPER, [ATRIUM], L2, z_under=L2 - FLOOR_T, under_mat="white")
    slab(mb, "carpet", UPPER, [ATRIUM, READING_VOID], L3, z_under=L3 - FLOOR_T, under_mat="white")
    # L3 Walkway tile strip next to study pods (turner_004.jpg)
    mb.abox("tile_walk", 1.9, 5.4, -15.5, 15.5, L3 + 0.004, L3 + 0.015)
    # Top ceiling under roofs (open over atrium, reading room, and clerestory monitor)
    slab(mb, "white", UPPER, [ATRIUM, READING_VOID, MONITOR], TOP - 0.30, z_under=TOP - 0.31, under_mat="white")

    # Atrium perimeter fritted glass guardrails with stainless steel handrails (open at stair entry throats)
    x0, x1, y0, y1 = ATRIUM
    for z in (L2, L3):
        # West & east edges
        _fritted_railing(mb, (x0, y0), (x0, y1), z)
        _fritted_railing(mb, (x1, y0), (x1, y1), z)
        # North & south edges (leaving stair entry openings clean)
        if z == L2:
            _fritted_railing(mb, (x0, y1), (x0 + 0.6, y1), z)
            _fritted_railing(mb, (x0 + 3.0, y1), (x1, y1), z)
            _fritted_railing(mb, (x0, y0), (x1, y0), z)
        else:
            _fritted_railing(mb, (x0, y1), (x1, y1), z)
            _fritted_railing(mb, (x0, y0), (x1 - 3.0, y0), z)
            _fritted_railing(mb, (x1 - 0.6, y0), (x1, y0), z)
        # Crisp white architectural floor-edge fascia wrapping the atrium void (turner_002.jpg)
        for (a, b) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            A, B = Vector(a), Vector(b)
            _, t, n, L = seg_frame(A, B)
            mb.box("white", A - n * 0.02, t, n, L, 0.14, z - FLOOR_T - 0.12, z + 0.04)

    # Continuous full-height smooth-shaded round concrete columns (ZERO air gaps, strictly clear of stairs!)
    col_xs = (x0 - 0.45, x1 + 0.45)
    col_ys = (-12.4, -6.2, 0.0, 6.2, 12.2)
    for xx in col_xs:
        for yy in col_ys:
            mb.cyl("column", xx, yy, 0.36, L1, TOP - 0.25, n=28, cap=True, smooth=True)


def build_atrium_features(mb):
    """Monumental open stairs, Boilerhouse sepia mural, glazed L2/L3 east curtain walls, L2 workstations, & elevator lobby."""
    x0, x1, y0, y1 = ATRIUM

    # Monumental open steel-and-wood atrium stairs with solid treads, stringers, fritted glass rails & stainless handrails
    flights = (
        # L1 -> L2 on west side of atrium (ascending north toward L2 north landing)
        (x0 + 0.75, x0 + 2.85, y0 + 2.0, y1 - 0.2, L1, L2),
        # L2 -> L3 on east side of atrium (ascending south toward L3 south landing)
        (x1 - 2.85, x1 - 0.75, y1 - 2.0, y0 + 0.2, L2, L3),
    )
    for (xa, xb, ya, yb, za, zb) in flights:
        n = 30
        dy = (yb - ya) / n
        dz = (zb - za) / n
        # Solid sloped structural soffit plate under treads
        mb.poly("steel", [(xa, ya, za - 0.32), (xb, ya, za - 0.32), (xb, yb, zb - 0.32), (xa, yb, zb - 0.32)])
        for k in range(n):
            yy0, yy1 = ya + dy * k, ya + dy * (k + 1)
            zz0, zz1 = za + dz * k, za + dz * (k + 1)
            # Solid tread + riser
            mb.abox("woodfloor", xa, xb, min(yy0, yy1), max(yy0, yy1), zz1 - 0.06, zz1)
            mb.abox("steel", xa, xb, min(yy0, yy1), max(yy0, yy1), zz0 - 0.16, zz1 - 0.06)
        # Heavy dark steel stringers + translucent fritted glass balustrades + smooth stainless handrails
        for xs in (xa - 0.10, xb):
            A, B = Vector((xs, ya, za)), Vector((xs, yb, zb))
            mb.poly("steel", [A + Vector((0, 0, -0.42)), B + Vector((0, 0, -0.42)), B + Vector((0, 0, 0.06)), A + Vector((0, 0, 0.06))])
            mb.poly("steel", [A + Vector((0.10, 0, 0.06)), B + Vector((0.10, 0, 0.06)), B + Vector((0.10, 0, -0.42)), A + Vector((0.10, 0, -0.42))])
            mb.poly("railglass", [A + Vector((0.05, 0, 0.06)), B + Vector((0.05, 0, 0.06)), B + Vector((0.05, 0, 1.06)), A + Vector((0.05, 0, 1.06))])
            mb.hcyl("stainless", A + Vector((0.05, 0, 1.08)), B + Vector((0.05, 0, 1.08)), 0.026, n=12)

    # Historic Purdue Boilerhouse sepia architectural mural (explicit 0..1 UVs, turner_002.jpg)
    # 1) Full-height feature mural on the north atrium wall (Y = y1 + 2.8, facing south across the atrium)
    ym_n = y1 + 2.8
    mb.poly("mural", [(x0 + 0.2, ym_n, L1 + 0.1), (x1 + 0.3, ym_n, L1 + 0.1), (x1 + 0.3, ym_n, TOP - 0.4), (x0 + 0.2, ym_n, TOP - 0.4)],
            uvs=[(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)])
    # 2) North-east atrium return mural bay (X = x1 + 0.55, Y = 5.0..12.5, visible looking east/north-east)
    xm_e = x1 + 0.65
    mb.poly("mural", [(xm_e, 12.6, L1 + 0.2), (xm_e, 5.2, L1 + 0.2), (xm_e, 5.2, TOP - 0.5), (xm_e, 12.6, TOP - 0.5)],
            uvs=[(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)])

    # Continuous floor-to-ceiling dark-framed interior glass curtain walls along east atrium opening into
    # L2 Library Stacks and L3 colorful Orange/Lime Active-Learning Classrooms (turner_002.jpg)
    xe = x1 + 0.85
    for (za, zb) in ((L2, L3 - FLOOR_T - 0.15), (L3, TOP - 0.45)):
        wall(mb, Vector((xe, 5.1)), Vector((xe, -12.6)), za, zb, 0.12,
             [(0.12, 17.58, za + 0.05, zb - 0.08, "win")],
             mat="white", inset=0.06, mull=1.35, frame="steel", inner="white", glass_mat="intglass")
    # Crisp white spandrel band between L2 & L3 glass curtain walls (turner_002.jpg)
    mb.abox("white", xe - 0.12, xe + 0.16, -12.8, 5.2, L3 - FLOOR_T - 0.20, L3 + 0.08)

    # Colorful Orange & Lime-Green accent interior walls inside L3 classrooms visible through the east atrium glass!
    mb.abox("orange", xe + 2.2, xe + 2.38, -2.5, 4.8, L3, TOP - 0.35)
    mb.abox("orange", xe + 0.2, xe + 5.0, 4.6, 4.78, L3, TOP - 0.35)
    mb.abox("lime", xe + 2.2, xe + 2.38, -11.5, -3.5, L3, TOP - 0.35)
    mb.abox("lime", xe + 0.2, xe + 5.0, -3.5, -3.32, L3, TOP - 0.35)
    # Recessed classroom ceiling light panels immediately behind the L2/L3 glass so interiors glow naturally
    for yy in (-10.0, -6.0, -2.0, 2.0):
        mb.abox("light", xe + 1.4, xe + 1.7, yy - 1.1, yy + 1.1, L3 - FLOOR_T - 0.06, L3 - FLOOR_T - 0.01)
        mb.abox("light", xe + 1.4, xe + 1.7, yy - 1.1, yy + 1.1, TOP - 0.36, TOP - 0.31)

    # L2 Atrium Computer Workstations on North & South atrium decks (turner_002.jpg)
    for y_desk in (y1 + 1.25, y0 - 1.65, y0 - 3.65):
        for cx in (x0 + 2.0, x0 + 5.8):
            mb.abox("table", cx - 1.5, cx + 1.5, y_desk - 0.55, y_desk + 0.55, L2 + 0.72, L2 + 0.76)
            for sx in (-1.4, 1.4):
                for sy in (-0.48, 0.48):
                    mb.abox("table", cx + sx - 0.03, cx + sx + 0.03, y_desk + sy - 0.03, y_desk + sy + 0.03, L2, L2 + 0.72)
            for dx in (-1.0, 0.0, 1.0):
                # Dual-sided widescreen monitors + keyboards + ergonomic task chairs
                for s_side, ang in ((-1, math.pi / 2), (1, -math.pi / 2)):
                    my = y_desk + s_side * 0.16
                    mb.abox("steel", cx + dx - 0.03, cx + dx + 0.03, my - 0.02, my + 0.02, L2 + 0.76, L2 + 0.94)
                    mb.abox("monitor", cx + dx - 0.28, cx + dx + 0.28, my - 0.02, my + 0.02, L2 + 0.90, L2 + 1.22)
                    mb.abox("chair", cx + dx - 0.20, cx + dx + 0.20, y_desk + s_side * 0.36 - 0.07, y_desk + s_side * 0.36 + 0.07, L2 + 0.76, L2 + 0.78)
                    office_chair_3d(mb, cx + dx, y_desk + s_side * 0.85, L2, ang)

    # South Atrium Elevator Lobby on L1, L2, L3 (turner_002.jpg & floor plans)
    ye = y0 - 6.8
    for z_fl in (L1, L2, L3):
        zh = (L2 if z_fl == L1 else (L3 if z_fl == L2 else TOP)) - FLOOR_T
        mb.abox("elev_dark", x0 + 1.8, x1 - 0.6, ye - 0.25, ye + 0.05, z_fl, zh)
        for ex in (x0 + 3.2, x0 + 5.8):
            # Brushed stainless elevator doors (two leaves + dark reveal seam)
            mb.abox("stainless", ex - 0.62, ex - 0.015, ye + 0.04, ye + 0.09, z_fl, z_fl + 2.35)
            mb.abox("stainless", ex + 0.015, ex + 0.62, ye + 0.04, ye + 0.09, z_fl, z_fl + 2.35)
            mb.abox("light", ex - 0.12, ex + 0.12, ye + 0.06, ye + 0.09, z_fl + 2.48, z_fl + 2.58)
        # Elevator call panel
        mb.abox("stainless", x0 + 4.42, x0 + 4.58, ye + 0.06, ye + 0.09, z_fl + 1.05, z_fl + 1.32)
        # Warm linear lobby ceiling cove lights
        mb.abox("light", x0 + 2.2, x1 - 1.0, ye + 0.8, ye + 1.05, zh - 0.06, zh - 0.01)


def build_reading_room(mb):
    """Grand Reading Room (bsa_N103.jpg): 3D wood-slat vaulted ceiling coffers, detailed dark steel king-post trusses,
    cylindrical downlight pendants, framed historic north mural, east L3 truss gallery, wood tables, lamps, and 3D chairs."""
    x0, x1, y0, y1 = -10.2, 3.5, -16.5, 16.4
    xr, zr = -6.3, 18.6
    zw, ze = 14.5, 14.5

    # Vaulted acoustic wood-slat ceiling + 3D projecting wooden batten ribs between trusses
    for (xa, za, xb, zb) in ((x0, zw, xr, zr), (xr, zr, x1, ze)):
        mb.poly("slats", [(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za)])
        # 3D wood-slat acoustic ceiling coffers/battens running longitudinally
        n_ribs = 14
        for k in range(1, n_ribs):
            f = k / n_ribs
            rx = xa + (xb - xa) * f
            rz = za + (zb - za) * f
            mb.abox("wood", rx - 0.035, rx + 0.035, y0 + 0.1, y1 - 0.1, rz - 0.10, rz - 0.01)

    # End walls up to vaulted ceiling
    for yy in (y0, y1):
        mb.poly("white", [(x0, yy, L2), (x1, yy, L2), (x1, yy, ze), (xr, yy, zr), (x0, yy, zw)])

    # East wall: clear interior glass + bold dark steel Warren/V-truss gallery on L3 & open columns on L2 (bsa_N103.jpg)
    mb.abox("steel", x1 - 0.25, x1 + 0.15, y0, y1, L3 - 0.45, L3 + 0.15)  # heavy L3 gallery girder
    mb.abox("steel", x1 - 0.22, x1 + 0.12, y0, y1, TOP - 0.55, TOP - 0.22)  # top chord beam
    mb.abox("intglass", x1 + 0.02, x1 + 0.05, y0, y1, L3 + 0.15, TOP - 0.55)
    yy = y0
    while yy < y1 - 0.1:
        yn = min(y1, yy + 4.8)
        ym = (yy + yn) / 2.0
        # L3 steel V-bracing overlooking Reading Room (bsa_N103.jpg)
        strut(mb, Vector((x1 - 0.08, yy, L3 + 0.12)), Vector((x1 - 0.08, yy, TOP - 0.52)), 0.18, 0.16, mat="steel")
        strut(mb, Vector((x1 - 0.08, yy, L3 + 0.15)), Vector((x1 - 0.08, ym, TOP - 0.55)), 0.16, 0.14, mat="steel")
        strut(mb, Vector((x1 - 0.08, ym, TOP - 0.55)), Vector((x1 - 0.08, yn, L3 + 0.15)), 0.16, 0.14, mat="steel")
        # L2 open colonnade columns supporting L3 gallery
        mb.abox("steel", x1 - 0.18, x1 + 0.06, yy - 0.14, yy + 0.14, L2, L3 - 0.45)
        yy = yn

    # Detailed dark steel king-post roof trusses every 4.8 m + cylindrical black hanging downlight pendants
    yy = y0 + 2.4
    zc = zw - 0.55
    while yy < y1 - 1.2:
        members = (
            (x0, zw - 0.05, xr, zr - 0.05, 0.30),
            (xr, zr - 0.05, x1, ze - 0.05, 0.30),
            (x0 + 0.2, zc, x1 - 0.2, zc, 0.26),
            (xr, zc, xr, zr - 0.08, 0.22),
            (x0 + 2.2, zc, xr, zr - 0.95, 0.18),
            (x1 - 2.4, zc, xr, zr - 0.95, 0.18),
            (x0 + 2.2, zc, x0 + 2.2, zw + (zr - zw) * 2.2 / (xr - x0) - 0.1, 0.14),
            (x1 - 2.4, zc, x1 - 2.4, ze + (zr - ze) * 2.4 / (x1 - xr) - 0.1, 0.14),
        )
        for (xa, za, xb, zb, w) in members:
            strut(mb, Vector((xa, yy, za)), Vector((xb, yy, zb)), w, 0.22, mat="steel")
        # Gusset plates at truss joints
        mb.abox("steel", xr - 0.45, xr + 0.45, yy - 0.06, yy + 0.06, zc - 0.12, zc + 0.36)
        # Cylindrical black hanging downlight pendants (bsa_N103.jpg)
        for px in (-8.4, -6.3, -3.5, -0.6):
            mb.cyl("steel", px, yy + 2.4, 0.012, 11.4, zr - 1.0, n=6, cap=False)
            mb.cyl("steel", px, yy + 2.4, 0.14, 10.95, 11.45, n=14)
            mb.cyl("lampshade", px, yy + 2.4, 0.12, 10.91, 10.97, n=14)
        yy += 4.8

    # Rich dark wood wainscot + pilasters on north & south end walls + west pier sconces (bsa_N103.jpg)
    for yy in (y0 + 0.04, y1 - 0.22):
        mb.abox("wood", x0, x1, yy, yy + 0.18, L2, L2 + 2.65)
        mb.abox("wood", x0, x1, yy - 0.04, yy + 0.22, L2 + 2.60, L2 + 2.74)
    for py in (-13.6, -8.5, -3.45, 1.6, 6.7, 11.8):
        mb.abox("wood", x0 - 0.05, x0 + 0.35, py - 0.55, py + 0.55, L2, L2 + 2.65)
        # Tall frosted rectangular wall sconce on every west pier
        mb.abox("steel", x0 + 0.34, x0 + 0.44, py - 0.16, py + 0.16, L2 + 3.4, L2 + 4.8)
        mb.abox("lampshade", x0 + 0.38, x0 + 0.52, py - 0.13, py + 0.13, L2 + 3.48, L2 + 4.72)

    # Large framed historic oil mural on the NORTH end wall (y1, facing south — matches bsa_N103.jpg!)
    mx0, mx1, mz0, mz1 = x0 + 2.4, x1 - 4.2, L2 + 3.4, L2 + 7.4
    mb.abox("wood", mx0 - 0.22, mx1 + 0.22, y1 - 0.20, y1 - 0.04, mz0 - 0.22, mz1 + 0.22)
    mb.poly("painting", [(mx1, y1 - 0.21, mz0), (mx0, y1 - 0.21, mz0), (mx0, y1 - 0.21, mz1), (mx1, y1 - 0.21, mz1)],
            uvs=[(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)])

    # Two rows of study tables rotated ninety degrees in plan. The long table edge now runs
    # parallel to the north mural, which gives the camera a clean lateral flight across the room.
    for cy in (-12.9, -8.2, -3.5, 1.2, 5.9, 10.6):
        for cx in (-5.0, 0.0):
            tx0, tx1 = cx - 1.9, cx + 1.9
            # Rich wood study table with pedestal end panels
            mb.abox("tablewood", tx0, tx1, cy - 0.72, cy + 0.72, L2 + 0.73, L2 + 0.79)
            mb.abox("tablewood", tx0 + 0.08, tx0 + 0.18, cy - 0.65, cy + 0.65, L2, L2 + 0.73)
            mb.abox("tablewood", tx1 - 0.18, tx1 - 0.08, cy - 0.65, cy + 0.65, L2, L2 + 0.73)
            mb.abox("tablewood", tx0 + 0.18, tx1 - 0.18, cy - 0.08, cy + 0.08, L2 + 0.18, L2 + 0.73)
            # Continuous linear frosted table lamp bar follows the new long axis
            for px in (tx0 + 0.45, (tx0 + tx1) / 2.0, tx1 - 0.45):
                mb.cyl("steel", px, cy, 0.018, L2 + 0.79, L2 + 1.16, n=8)
            mb.abox("steel", tx0 + 0.35, tx1 - 0.35, cy - 0.07, cy + 0.07, L2 + 1.16, L2 + 1.22)
            mb.abox("lampshade", tx0 + 0.38, tx1 - 0.38, cy - 0.06, cy + 0.06, L2 + 1.12, L2 + 1.17)
            # Chairs now sit on the two long sides, facing the mural at the north end
            for kx in range(4):
                px = tx0 + 0.48 + kx * 0.94
                reading_chair_3d(mb, px, cy - 1.05, L2, math.pi / 2)
                reading_chair_3d(mb, px, cy + 1.05, L2, -math.pi / 2)


def build_west_commons_l1(mb):
    """Level 1 West Commons (turner_003.jpg): modular wood-slat acoustic ceiling bays with track lights, sculpted
    red curved acoustic pod chairs cleanly inside the west glass, modular booths, and heritage wood display wall."""
    x_glass = WEST_X + ARCADE_D  # -7.7
    x0, x1, y0, y1 = x_glass + 0.35, 5.2, -17.6, 16.0  # strictly inside west glass!

    # Dark acoustic plenum + modular floating wood-slat ceiling bays with black track-light channels (turner_003.jpg)
    mb.abox("eave", x0, x1, y0, y1, L2 - 0.42, L2 - 0.36)
    for by in range(7):
        ya = y0 + by * 4.8 + 0.22
        yb = ya + 4.35
        mb.abox("slats", x0 + 0.15, x1 - 0.35, ya, yb, L2 - 0.88, L2 - 0.80)
        # Black track-light rail between ceiling bays with warm downlight heads
        yt = yb + 0.22
        mb.abox("steel", x0 + 0.4, x1 - 0.6, yt - 0.04, yt + 0.04, L2 - 0.84, L2 - 0.78)
        for lx in (-5.5, -2.8, 0.0, 2.8):
            mb.cyl("steel", lx, yt, 0.055, L2 - 0.94, L2 - 0.82, n=10)
            mb.cyl("lampshade", lx, yt, 0.042, L2 - 0.95, L2 - 0.92, n=10)

    # Smooth round concrete columns bordering the L1 atrium side (strictly clear of windows/booths)
    for yy in (-14.0, -7.5, -1.0, 5.5, 12.0):
        mb.cyl("column", 4.65, yy, 0.35, L1, L2 - 0.35, n=28, cap=True, smooth=True)

    # Sculpted bright RED curved high-back acoustic pod chairs cleanly inside west windows (X = -6.35, radius 0.56 -> X >= -6.91 > -7.7!)
    for py in (-12.5, -6.5, -0.5, 5.5, 11.5):
        px = -6.35
        r_out, r_in = 0.56, 0.46
        nseg = 16
        # Curved C-shell open toward east (+X, ang = 0), spanning 55 deg to 305 deg
        a0, a1 = math.radians(52), math.radians(308)
        for k in range(nseg):
            t0 = a0 + (a1 - a0) * k / nseg
            t1 = a0 + (a1 - a0) * (k + 1) / nseg
            z_top0 = L1 + 1.52 + 0.14 * math.cos(t0 - math.pi)
            z_top1 = L1 + 1.52 + 0.14 * math.cos(t1 - math.pi)
            po0 = Vector((px + r_out * math.cos(t0), py + r_out * math.sin(t0)))
            po1 = Vector((px + r_out * math.cos(t1), py + r_out * math.sin(t1)))
            pi0 = Vector((px + r_in * math.cos(t0), py + r_in * math.sin(t0)))
            pi1 = Vector((px + r_in * math.cos(t1), py + r_in * math.sin(t1)))
            mb.poly("red", [(po0.x, po0.y, L1), (po1.x, po1.y, L1), (po1.x, po1.y, z_top1), (po0.x, po0.y, z_top0)], smooth=True)
            mb.poly("fabric", [(pi1.x, pi1.y, L1), (pi0.x, pi0.y, L1), (pi0.x, pi0.y, z_top0), (pi1.x, pi1.y, z_top1)], smooth=True)
            mb.poly("red", [(po0.x, po0.y, z_top0), (po1.x, po1.y, z_top1), (pi1.x, pi1.y, z_top1), (pi0.x, pi0.y, z_top0)], smooth=True)
        # Round seat base & charcoal cushion inside the red pod
        mb.cyl("red", px, py, r_out - 0.01, L1, L1 + 0.42, n=18, smooth=True)
        mb.cyl("fabric", px, py, r_in - 0.01, L1 + 0.42, L1 + 0.48, n=18, smooth=True)

    # Modular gray/teal banquette booths & cafe tables strictly inside X = -3.8 .. +2.8 (NEVER near west glass!)
    for cy in (-11.0, -3.5, 4.0, 10.5):
        # Back-to-back banquette booth at X = -2.2
        bx = -2.2
        mb.abox("teal", bx - 1.1, bx + 1.1, cy - 0.65, cy + 0.65, L1 + 0.04, L1 + 0.44)
        mb.abox("fabric", bx - 1.1, bx + 1.1, cy - 0.14, cy + 0.14, L1 + 0.44, L1 + 1.18)
        # Flanking white cafe tables + chairs
        for sy in (-1.25, 1.25):
            mb.abox("table", bx - 0.95, bx + 0.95, cy + sy - 0.38, cy + sy + 0.38, L1 + 0.72, L1 + 0.76)
            mb.abox("steel", bx - 0.55, bx - 0.48, cy + sy - 0.04, cy + sy + 0.04, L1, L1 + 0.72)
            mb.abox("steel", bx + 0.48, bx + 0.55, cy + sy - 0.04, cy + sy + 0.04, L1, L1 + 0.72)
        # Cafe 4-top round table nearer the atrium at X = +2.2
        mb.cyl("table", 2.2, cy, 0.58, L1 + 0.72, L1 + 0.76, n=16)
        mb.cyl("steel", 2.2, cy, 0.05, L1, L1 + 0.72, n=10)
        for a_deg in (45, 135, 225, 315):
            a = math.radians(a_deg)
            office_chair_3d(mb, 2.2 + 0.85 * math.cos(a), cy + 0.85 * math.sin(a), L1, a + math.pi, mat="fabric")

    # North Heritage Wood Display Wall & Service Counter (turner_003.jpg)
    mb.abox("wood", -5.2, 3.6, 15.65, 15.95, L1, L2 - 0.45)
    for dx in (-3.8, -1.6, 0.6, 2.4):
        mb.abox("elev_dark", dx - 0.75, dx + 0.75, 15.55, 15.68, L1 + 0.9, L1 + 3.4)
        mb.abox("lampshade", dx - 0.62, dx + 0.62, 15.54, 15.58, L1 + 3.25, L1 + 3.35)
    mb.abox("wood", -4.0, 2.5, 13.8, 14.5, L1, L1 + 1.05)
    mb.abox("stone", -4.05, 2.55, 13.75, 14.55, L1 + 1.05, L1 + 1.12)


def build_l3_walkway(mb):
    """Level 3 Walkway & Glass Study Rooms (turner_004.jpg): clear glass study pods, diagonal dark steel
    braced curtain wall overlooking atrium, stainless handrail, round cafe lounge nooks, & banquette booths."""
    # Diagonal dark steel X-braced glass overlook on west edge of atrium (X = 5.45, Y = -12.6..12.2, Z = L3..TOP-0.35)
    xw = ATRIUM[0] - 0.08
    mb.abox("intglass", xw, xw + 0.025, -12.4, 12.0, L3, TOP - 0.35)
    mb.hcyl("stainless", Vector((xw - 0.12, -12.4, L3 + 1.06)), Vector((xw - 0.12, 12.0, L3 + 1.06)), 0.024, n=12)
    yy = -12.4
    while yy < 11.8:
        yn = min(12.0, yy + 4.8)
        ym = (yy + yn) / 2.0
        strut(mb, Vector((xw - 0.04, yy, L3)), Vector((xw - 0.04, yy, TOP - 0.35)), 0.14, 0.14, mat="steel")
        strut(mb, Vector((xw - 0.04, yy, L3 + 0.05)), Vector((xw - 0.04, ym, TOP - 0.40)), 0.14, 0.12, mat="steel")
        strut(mb, Vector((xw - 0.04, ym, TOP - 0.40)), Vector((xw - 0.04, yn, L3 + 0.05)), 0.14, 0.12, mat="steel")
        yy = yn

    # Cozy cafe lounge nooks & banquette monitor booths along L3 walkway (X = 2.6..4.8, Y = -11..11)
    for cy in (-9.0, -2.5, 4.0, 9.5):
        # Round cafe table + 2 curved swivel lounge chairs (turner_004.jpg)
        mb.cyl("table", 3.9, cy, 0.50, L3 + 0.70, L3 + 0.74, n=16)
        mb.cyl("steel", 3.9, cy, 0.045, L3, L3 + 0.70, n=10)
        office_chair_3d(mb, 3.9, cy - 0.85, L3, math.pi / 2, mat="fabric")
        office_chair_3d(mb, 3.9, cy + 0.85, L3, -math.pi / 2, mat="fabric")
        # High-back banquette booth with mounted monitor
        by = cy + 2.4
        if by < 11.2:
            mb.abox("fabric", 2.75, 4.45, by - 0.28, by + 0.28, L3, L3 + 1.25)
            mb.abox("table", 2.85, 4.35, by + 0.45, by + 1.15, L3 + 0.72, L3 + 0.76)
            mb.abox("monitor", 2.78, 2.84, by + 0.55, by + 1.05, L3 + 0.98, L3 + 1.32)
        # Crisp linear white LED ceiling troffers along L3 walkway & ceiling grid (turner_004.jpg)
        mb.abox("theater_led", 3.15, 3.42, cy - 1.8, cy + 1.8, TOP - 0.36, TOP - 0.31)
        mb.abox("theater_led", 4.35, 4.55, cy - 1.4, cy + 1.4, TOP - 0.36, TOP - 0.31)
