"""Photo-accurate second-pass exterior shell, dual pediment gables w/ circular medallions & 3D AGD letters,
hipped columned portico w/ red doors & white ADA ramp, 1-story flat-roofed sunroom, 2-story charcoal pitched
front roof + stepped white-TPO rear wings, rooftop mechanical penthouse, limestone monument sign & landscaping
for Rank 203: Alpha Gamma Delta — Beta Xi Chapter (1010 David Ross Rd, Purdue GIS FID 757)."""
import math
from agd_core import (
    EXT_WALL_T, F_TH, F_UX, F_UY, F_VX, F_VY, H_L1, SLAB_T, Z_EAVE, Z_L2,
    Z_REAR_PARAPET, Z_REAR_ROOF, Z_RIDGE, Z_SUN_PARAPET, Z_SUN_ROOF,
    MeshGroup, ensure_ccw, f_xy, load_gis_ring, offset_poly_inward, xy_to_f,
)


def _edge_unit(p0, p1):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    if L < 1e-5:
        return 0.0, 1.0, 0.0, 0.0, 1.0
    ux, uy = dx / L, dy / L
    return L, ux, uy, -uy, ux  # inward normal for CCW


def _add_3d_greek_letters(mg, cx, cy, z_bot, rz, scale=0.88):
    """Extruded 3D charcoal-metal 'Α Γ Δ' letters mounted 4 cm proud facing +local_Y (outward normal)."""
    # Viewed from +local_Y looking at wall: left-to-right is +local_X -> -local_X!
    # Wait: let's verify! Local +X = (ca, sa), local +Y = (-sa, ca) = outward normal!
    # Standing outside at +local_Y looking toward -local_Y: RIGHT is (-ca, -sa), LEFT is (+ca, +sa)!
    # So to read 'Α  Γ  Δ' left-to-right from outside: Α is at +d, Γ at 0, Δ at -d!
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca
    h = 0.88 * scale
    w = 0.56 * scale
    t = 0.095 * scale
    d = 0.065

    def bar(lx, lz, sx, sz, tilt=0.0):
        # Local (lx along wall, lz vertical), tilted in the wall plane around outward normal!
        px = cx + ca * lx + nx * (d * 0.5)
        py = cy + sa * lx + ny * (d * 0.5)
        if abs(tilt) < 1e-4:
            mg.box(px, py, z_bot + lz, sx, d, sz, "charcoal", rz=rz)
        else:
            # Tilted bar in (local_X, Z) plane using 8 vertices!
            ct, st = math.cos(tilt), math.sin(tilt)
            mi = mg._mi("charcoal")
            hx, hy, hz = sx * 0.5, d * 0.5, sz * 0.5
            pts = []
            for sy in (-hy, hy):
                for (dx0, dz0) in ((-hx, -hz), (hx, -hz), (hx, hz), (-hx, hz)):
                    rx0 = dx0 * ct - dz0 * st
                    rz0 = dx0 * st + dz0 * ct
                    pts.append((px + ca * rx0 + nx * sy, py + sa * rx0 + ny * sy, z_bot + lz + rz0))
            vs = [mg.bm.verts.new(p) for p in pts]
            for idx in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
                mg.bm.faces.new((vs[idx[0]], vs[idx[1]], vs[idx[2]], vs[idx[3]])).material_index = mi

    sp = 0.78 * scale
    # Alpha (Α) on LEFT (+sp): upright A-frame (top meets at center +sp, bottom splays outward!)
    bar(+sp + 0.14 * scale, h * 0.5, t, h * 1.03, tilt=+0.27)
    bar(+sp - 0.14 * scale, h * 0.5, t, h * 1.03, tilt=-0.27)
    bar(+sp, h * 0.34, w * 0.62, t)
    # Gamma (Γ) in CENTER (0): left vertical stem (+0.18) + top horizontal bar extending RIGHT (-0.18)
    bar(+0.18 * scale, h * 0.5, t, h)
    bar(0.0, h - t * 0.5, w * 0.88, t)
    # Delta (Δ) on RIGHT (-sp): upright triangle (top meets at -sp, bottom base connects splayed legs!)
    bar(-sp + 0.15 * scale, h * 0.5, t, h * 1.03, tilt=+0.28)
    bar(-sp - 0.15 * scale, h * 0.5, t, h * 1.03, tilt=-0.28)
    bar(-sp, t * 0.5, w * 0.96, t)


def _add_pediment_bay(mg_shell, mg_trim, cx, cy, rz):
    """Iconic AGD projecting pilaster bay + triangular pediment gable + circular stone medallion + 3D ΑΓΔ letters!"""
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca  # outward normal
    bw = 3.50
    # Flanking flat vertical stucco pilasters (full 2-story height)
    for side in (-1, 1):
        px = cx + ca * (side * (bw * 0.5)) + nx * 0.08
        py = cy + sa * (side * (bw * 0.5)) + ny * 0.08
        mg_trim.box(px, py, Z_EAVE * 0.5, 0.36, 0.22, Z_EAVE, "stucco_trim", rz=rz)
    # Horizontal entablature cornice beam below pediment
    mg_trim.box(cx + nx * 0.14, cy + ny * 0.14, Z_EAVE - 0.06, bw + 0.60, 0.34, 0.22, "white_trim", rz=rz)
    # Triangular pediment tympanum & pitched shingle roof return back into main roof!
    peak_h = 1.48
    hw = bw * 0.5 + 0.24
    depth_back = 2.60
    p_l = (cx + ca * hw + nx * 0.16, cy + sa * hw + ny * 0.16, Z_EAVE + 0.04)
    p_r = (cx - ca * hw + nx * 0.16, cy - sa * hw + ny * 0.16, Z_EAVE + 0.04)
    p_t = (cx + nx * 0.16, cy + ny * 0.16, Z_EAVE + peak_h)
    b_l = (p_l[0] - nx * depth_back, p_l[1] - ny * depth_back, Z_EAVE + 0.04)
    b_r = (p_r[0] - nx * depth_back, p_r[1] - ny * depth_back, Z_EAVE + 0.04)
    b_t = (p_t[0] - nx * depth_back, p_t[1] - ny * depth_back, Z_EAVE + peak_h)
    mg_shell.tri(p_l, p_r, p_t, "stucco")
    mg_shell.quad_uv(p_l, p_t, b_t, b_l, "shingle")
    mg_shell.quad_uv(p_t, p_r, b_r, b_t, "shingle")
    # Crisp white raking cornice eaves along both gable edges
    rlen = math.hypot(hw, peak_h) + 0.18
    for side in (-1, 1):
        mx = cx + ca * (side * hw * 0.5) + nx * 0.22
        my = cy + sa * (side * hw * 0.5) + ny * 0.22
        mz = Z_EAVE + peak_h * 0.5 + 0.05
        # Tilted trim quad along gable rake
        dx_r = -ca * (side * hw)
        dy_r = -sa * (side * hw)
        dz_r = peak_h
        q0 = (cx + ca * (side * hw) + nx * 0.25, cy + sa * (side * hw) + ny * 0.25, Z_EAVE)
        q1 = (cx + nx * 0.25, cy + ny * 0.25, Z_EAVE + peak_h + 0.06)
        q2 = (q1[0], q1[1], q1[2] + 0.14)
        q3 = (q0[0], q0[1], q0[2] + 0.14)
        mg_trim.quad_uv(q0, q1, q2, q3, "white_trim")
    # Recessed circular architectural stone medallion (centered at Z = 5.60 m!)
    mcx, mcy = cx + nx * 0.05, cy + ny * 0.05
    mg_trim.cyl(mcx, mcy, 5.60 - 0.07, 5.60 + 0.07, 0.74, "stucco_trim", segs=24, rx=math.pi * 0.5, rz=rz)
    mg_trim.cyl(mcx + nx * 0.03, mcy + ny * 0.03, 5.60 - 0.06, 5.60 + 0.06, 0.60, "stucco_groove", segs=24, rx=math.pi * 0.5, rz=rz)
    mg_trim.cyl(mcx + nx * 0.04, mcy + ny * 0.04, 5.60 - 0.05, 5.60 + 0.05, 0.54, "limestone", segs=24, rx=math.pi * 0.5, rz=rz)
    # Bold 3D extruded charcoal 'Α Γ Δ' letters mounted cleanly below the circular medallion!
    _add_3d_greek_letters(mg_trim, cx + nx * 0.03, cy + ny * 0.03, 3.72, rz, scale=0.92)


def _add_window_assembly(mg_trim, mg_glass, p0, ux, uy, inx, iny, t0, t1, z0, z1, frosted=False, hopper=True):
    """True 3D recessed white-cased AGD architectural window w/ lower hopper transom & single-sheet Backfacing glass."""
    rz = math.atan2(uy, ux)
    w = t1 - t0
    h = z1 - z0
    tc = 0.5 * (t0 + t1)
    zc = 0.5 * (z0 + z1)
    glass_in = 0.18
    fw = 0.06

    def pbox(t_c, ins, z_c, sx, sy, sz, mk):
        mg_trim.box(p0[0] + ux * t_c + inx * ins, p0[1] + uy * t_c + iny * ins, z_c, sx, sy, sz, mk, rz=rz)

    # White perimeter casing & projecting sill
    pbox(tc, 0.06, z0 - 0.04, w + 0.16, 0.24, 0.08, "white_trim")
    pbox(tc, glass_in, z0 + fw * 0.5, w, 0.12, fw, "white_trim")
    pbox(tc, glass_in, z1 - fw * 0.5, w, 0.12, fw, "white_trim")
    pbox(t0 + fw * 0.5, glass_in, zc, fw, 0.12, h, "white_trim")
    pbox(t1 - fw * 0.5, glass_in, zc, fw, 0.12, h, "white_trim")
    # Signature lower hopper transom bar (matches gsv_01 & DSC_0160!)
    if hopper:
        pbox(tc, glass_in, z0 + h * 0.28, w - fw, 0.08, 0.05, "white_trim")
    if w > 1.35:
        pbox(tc, glass_in, zc, 0.055, 0.09, h - fw, "white_trim")
    # Outward-facing single-sheet glass quad (CCW from outside!)
    ox, oy = p0[0] + inx * glass_in, p0[1] + iny * glass_in
    q0 = (ox + ux * (t0 + fw * 0.6), oy + uy * (t0 + fw * 0.6), z0 + fw * 0.6)
    q1 = (ox + ux * (t1 - fw * 0.6), oy + uy * (t1 - fw * 0.6), z0 + fw * 0.6)
    q2 = (ox + ux * (t1 - fw * 0.6), oy + uy * (t1 - fw * 0.6), z1 - fw * 0.6)
    q3 = (ox + ux * (t0 + fw * 0.6), oy + uy * (t0 + fw * 0.6), z1 - fw * 0.6)
    mg_glass.quad_uv(q0, q1, q2, q3, "glass_frosted" if frosted else "glass_ext")


def _add_hip_roof_box(mg_roof, mg_trim, u0, u1, v0, v1, z_eave, z_ridge, ov=0.42):
    """Clean overhanging hipped charcoal-shingle roof over rectangular Front Frame F zone."""
    eu0, eu1, ev0, ev1 = u0 - ov, u1 + ov, v0 - ov, v1 + ov
    vc = 0.5 * (ev0 + ev1)
    ru0, ru1 = eu0 + 0.5 * (ev1 - ev0), eu1 - 0.5 * (ev1 - ev0)
    if ru1 < ru0:
        ru0 = ru1 = 0.5 * (eu0 + eu1)
    p00 = (*f_xy(eu0, ev0), z_eave)
    p10 = (*f_xy(eu1, ev0), z_eave)
    p11 = (*f_xy(eu1, ev1), z_eave)
    p01 = (*f_xy(eu0, ev1), z_eave)
    r0 = (*f_xy(ru0, vc), z_ridge)
    r1 = (*f_xy(ru1, vc), z_ridge)
    # 4 pitched shingle planes
    mg_roof.quad_uv(p00, p10, r1, r0, "shingle")
    mg_roof.quad_uv(p11, p01, r0, r1, "shingle")
    mg_roof.tri(p01, p00, r0, "shingle")
    mg_roof.tri(p10, p11, r1, "shingle")
    # Under-soffit + crisp white fascia rim
    mg_trim.fbox_mm(eu0, ev0, z_eave - 0.16, eu1, ev1, z_eave, "white_trim")


def _is_frosted_window(u, v, floor_idx):
    # Stacked 1F & 2F Bathrooms along NW rear alcove (u=1..10, v=11.5..18.5)
    if 1.0 <= u <= 10.5 and 11.5 <= v <= 18.5:
        return True
    return False


def build_exterior(M, coll):
    raw_ring, _ = load_gis_ring()
    raw_ring = ensure_ccw(raw_ring)
    # Exact L1 enclosed polygon: replace open entry portico notch V01..V02..V03 with recessed front door wall at v=0.02!
    # V00..V01 = SW left bay; V01 -> (13.28, 0.02) = recessed foyer entry wall; (13.28, 0.02) -> V03 -> V04 -> V05 -> V06 = 1F Sunroom!
    p_foyer_r = f_xy(13.28, 0.02)
    l1_poly = ensure_ccw([raw_ring[0], raw_ring[1], p_foyer_r] + raw_ring[3:])
    # Exact L2 enclosed polygon: steps back straight along v=0.02 over BOTH portico (V01..V03) & 1F Sunroom (V03..V06)!
    p_sun_se_back = f_xy(23.39, 0.02)
    l2_poly = ensure_ccw([raw_ring[0], p_sun_se_back] + raw_ring[6:])

    l1_in = offset_poly_inward(l1_poly, 0.16)
    l2_in = offset_poly_inward(l2_poly, 0.16)

    mg_shell = MeshGroup("AGD_Ext_Stucco_Shell", M, coll)
    mg_trim = MeshGroup("AGD_Ext_Trim_Portico", M, coll)
    mg_glass = MeshGroup("AGD_Ext_Glazing", M, coll)
    mg_roof = MeshGroup("AGD_Ext_Roof_Mechanical", M, coll)
    mg_site = MeshGroup("AGD_Ext_Site_Landscape", M, coll)

    # 1. Exact GIS Floor Slabs & Multi-Tier Roof Decks
    mg_shell.prism(l1_poly, -0.06, 0.00, "concrete")
    mg_shell.prism(l1_in, -0.004, 0.002, "hardwood")  # Base dark walnut hardwood floor across L1
    # L2 floor slab (with open 2-story stairwell cut-out handled cleanly by splitting front slab? Keep continuous L2 slab & carve stair opening!)
    # Split L2 slab cleanly into Left (u <= 8.0), Back/Rear (v >= 5.2), and Right (u >= 13.6) so 2-story Grand Foyer (u=8.0..13.6, v=0.0..5.2) is TRUE 2-STORY OPEN!!
    l2_no_foyer = []
    # Build L2 floor slab across all rooms cleanly: front left (0..8.0, 0..5.4), front right (13.5..33.2, -2.2..5.4), and entire rear polygon v>=5.2!
    # Wait: even cleaner — use l2_in for the main slab and clip the foyer opening (u=8.2..13.2, v=0.2..5.2) via 3 simple polygons?
    # Actually let's check: the L2 polygon minus a single rectangle at the front SW edge (u=8.2..13.2, v=0.02..5.0) is STILL ONE SIMPLE POLYGON by indenting the front edge!
    p_fl0 = f_xy(8.20, 0.02)
    p_fl1 = f_xy(8.20, 5.10)
    p_fl2 = f_xy(13.25, 5.10)
    p_fl3 = f_xy(13.25, 0.02)
    l2_slab_poly = ensure_ccw([raw_ring[0], p_fl0, p_fl1, p_fl2, p_fl3, p_sun_se_back] + raw_ring[6:])
    mg_shell.prism(offset_poly_inward(l2_slab_poly, 0.16), Z_L2 - SLAB_T, Z_L2, "concrete", top_mat_key="carpet_corr")
    # L2 & Rear flat white-TPO roof decks inset 0.18 m strictly INSIDE exterior stucco walls (ZERO coplanar zebra stripes!)
    mg_roof.prism(offset_poly_inward(l2_poly, 0.18), Z_EAVE - 0.22, Z_EAVE, "tpo_roof")
    rear_poly = ensure_ccw([f_xy(0.0, 8.8), f_xy(33.2, 8.8)] + raw_ring[10:29])
    mg_roof.prism(offset_poly_inward(rear_poly, 0.18), Z_EAVE - 0.05, Z_REAR_ROOF, "tpo_roof")

    # 1-Story Flat-Roofed SW Sunroom Pavilion Roof & Parapet (inset roof deck 0.18 m + mitered corner caps!)
    sun_poly = ensure_ccw([f_xy(13.46, 0.02), f_xy(13.46, -4.08), f_xy(23.27, -4.15), f_xy(23.22, 0.02)])
    mg_roof.prism(sun_poly, Z_SUN_ROOF - 0.24, Z_SUN_ROOF, "tpo_roof")
    sun_edges = [(f_xy(13.28, 0.02), f_xy(13.28, -4.25)),
                 (f_xy(13.28, -4.25), f_xy(23.45, -4.32)),
                 (f_xy(23.45, -4.32), f_xy(23.40, -2.30))]
    for pa, pb in sun_edges:
        mg_shell.wall_seg_with_openings(pa, pb, Z_SUN_ROOF - 0.12, Z_SUN_PARAPET - 0.06, 0.32, [], "stucco")
        L, ux, uy, inx, iny = _edge_unit(pa, pb)
        rz = math.atan2(uy, ux)
        mx, my = 0.5 * (pa[0] + pb[0]), 0.5 * (pa[1] + pb[1])
        # Non-overlapping coping rail + slightly proud corner pier caps (ZERO coplanar black corners!)
        mg_trim.box(mx + inx * 0.15, my + iny * 0.15, Z_SUN_PARAPET - 0.015, max(0.10, L - 0.16), 0.42, 0.10, "stucco_trim", rz=rz)
        mg_trim.box(pa[0] + inx * 0.15, pa[1] + iny * 0.15, Z_SUN_PARAPET - 0.005, 0.46, 0.46, 0.125, "stucco_trim", rz=rz)
        if pb == sun_edges[-1][1]:
            mg_trim.box(pb[0] + inx * 0.15, pb[1] + iny * 0.15, Z_SUN_PARAPET - 0.005, 0.46, 0.46, 0.125, "stucco_trim", rz=rz)

    # 2. Level 1 Exterior Stucco Walls + True 3D Recessed Windows (100% Exact FID 757 Shell!)
    n1 = len(l1_poly)
    for i in range(n1):
        p0, p1 = l1_poly[i], l1_poly[(i + 1) % n1]
        L, ux, uy, inx, iny = _edge_unit(p0, p1)
        if L < 0.05:
            continue
        rz = math.atan2(uy, ux)
        mx, my = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
        mu, mv = xy_to_f(mx, my)
        # Watertight corner stucco pier
        mg_shell.box(p0[0] + inx * 0.17, p0[1] + iny * 0.17, H_L1 * 0.5, 0.38, 0.38, H_L1, "stucco", rz=rz)
        # Subtle limestone foundation watertable & horizontal stucco stringcourse grooves on front facades!
        mg_trim.box(mx + inx * 0.12, my + iny * 0.12, 0.16, L + 0.10, 0.38, 0.32, "stucco_trim", rz=rz)
        if mv < 10.0:
            mg_trim.box(mx + inx * 0.01, my + iny * 0.01, 3.68, L + 0.06, 0.06, 0.08, "stucco_groove", rz=rz)

        # Special Case A: Recessed Main Entry Wall behind Portico (u = 8.07..13.28, v = 0.02)
        if 7.5 < mu < 13.8 and -0.5 < mv < 0.6 and L > 4.0:
            # Paired crimson-red double doors + sidelights + glass transom centered in bay!
            dc = L * 0.5
            ops = [(dc - 1.55, dc + 1.55, 0.04, 2.95)]
            mg_shell.wall_seg_with_openings(p0, p1, 0.0, H_L1, EXT_WALL_T, ops, "stucco", inner_mat_key="wall_cream")
            # White door surround frame + paired crimson-red doors + brass handles + glazed sidelights & transom!
            dpx, dpy = p0[0] + ux * dc + inx * 0.16, p0[1] + uy * dc + iny * 0.16
            mg_trim.box(dpx, dpy, 2.94, 3.24, 0.24, 0.12, "white_trim", rz=rz)
            mg_trim.box(dpx, dpy, 2.28, 3.16, 0.18, 0.09, "white_trim", rz=rz)
            for sx in (-1.52, -0.92, 0.0, 0.92, 1.52):
                mg_trim.box(dpx + ux * sx, dpy + uy * sx, 1.48, 0.09, 0.18, 2.96, "white_trim", rz=rz)
            # Paired crimson-red double entry door leaves (each 0.84 m wide!)
            for side in (-1, 1):
                lx, ly = dpx + ux * (side * 0.45), dpy + uy * (side * 0.45)
                mg_trim.box(lx, ly, 1.14, 0.84, 0.08, 2.22, "red_door", rz=rz)
                mg_trim.box(lx - inx * 0.05, ly - iny * 0.05, 0.14, 0.78, 0.02, 0.22, "brass", rz=rz)
                mg_trim.cyl(dpx + ux * (side * 0.11) - inx * 0.09, dpy + uy * (side * 0.11) - iny * 0.09, 0.90, 1.24, 0.015, "brass", segs=10)
            # Sidelights & top glass transom
            for sa0, sa1 in ((dc - 1.47, dc - 0.96), (dc + 0.96, dc + 1.47)):
                _add_window_assembly(mg_trim, mg_glass, p0, ux, uy, inx, iny, sa0, sa1, 0.15, 2.22, frosted=False, hopper=False)
            _add_window_assembly(mg_trim, mg_glass, p0, ux, uy, inx, iny, dc - 1.47, dc + 1.47, 2.32, 2.88, frosted=False, hopper=False)
            continue

        # Special Case B: Projecting 1F Sunroom SW Front Wall (u = 13.3..23.4, v = -4.25 -> 4 signature tall windows!)
        if 13.0 < mu < 23.8 and mv < -3.8 and L > 8.0:
            ops = []
            for k in range(4):
                tc = 1.45 + k * 2.40
                wt0, wt1 = tc - 0.56, tc + 0.56
                ops.append((wt0, wt1, 0.82, 2.86))
                _add_window_assembly(mg_trim, mg_glass, p0, ux, uy, inx, iny, wt0, wt1, 0.82, 2.86, frosted=False, hopper=True)
            mg_shell.wall_seg_with_openings(p0, p1, 0.0, Z_SUN_ROOF, EXT_WALL_T, ops, "stucco", inner_mat_key="wall_greige")
            continue

        # Special Case C: NW Return Wall of Sunroom beside Portico (u = 13.28, v = -4.25..0.02 -> 2 tall windows!)
        if 12.8 < mu < 13.8 and -3.8 < mv < -0.5 and L > 2.5:
            ops = []
            for tc in (1.25, 2.85):
                if tc + 0.50 < L - 0.30:
                    wt0, wt1 = tc - 0.48, tc + 0.48
                    ops.append((wt0, wt1, 0.82, 2.86))
                    _add_window_assembly(mg_trim, mg_glass, p0, ux, uy, inx, iny, wt0, wt1, 0.82, 2.86, frosted=False, hopper=True)
            mg_shell.wall_seg_with_openings(p0, p1, 0.0, Z_SUN_ROOF, EXT_WALL_T, ops, "stucco", inner_mat_key="wall_greige")
            continue

        # Special Case C2: SE Return Wall of Sunroom (u ~ 23.4, v = -4.3..-2.3 -> solid greige wall up to Z_SUN_ROOF!)
        if 22.8 < mu < 24.0 and -4.5 < mv < -2.0 and L < 3.0:
            mg_shell.wall_seg_with_openings(p0, p1, 0.0, Z_SUN_ROOF, EXT_WALL_T, [], "stucco", inner_mat_key="wall_greige")
            continue

        # Special Case D: NW End Pediment Wall (V29->V00) & SW Left Pediment Wall (V00->V01): solid monumental stucco under ΑΓΔ!
        if (mu < 0.5 and 0.0 < mv < 9.2) or (0.0 < mu < 8.2 and -0.5 < mv < 0.5):
            # Solid stucco on left pediment bay, twin low windows only on SW bay (matching gsv_01!)
            ops = []
            if mu > 0.5:  # SW front bay V00->V01: 2 crisp windows on left side clear of red chair
                for tc in (1.85, 3.35):
                    ops.append((tc - 0.50, tc + 0.50, 0.92, 2.48))
                    _add_window_assembly(mg_trim, mg_glass, p0, ux, uy, inx, iny, tc - 0.50, tc + 0.50, 0.92, 2.48, hopper=True)
            mg_shell.wall_seg_with_openings(p0, p1, 0.0, H_L1, EXT_WALL_T, ops, "stucco", inner_mat_key="wall_cream")
            continue

        # Standard L1 Perimeter Edges: punched architectural windows on edges >= 3.8 m!
        ops = []
        if L >= 3.8:
            n_w = max(1, int(round((L - 1.2) / 3.1)))
            sp = (L - 1.2) / n_w
            for b in range(n_w):
                tc = 0.6 + (b + 0.5) * sp
                bx, by = p0[0] + ux * tc, p0[1] + uy * tc
                bu, bv = xy_to_f(bx, by)
                fros = _is_frosted_window(bu, bv, 0)
                hw = 0.54
                ops.append((tc - hw, tc + hw, 0.92, 2.65))
                _add_window_assembly(mg_trim, mg_glass, p0, ux, uy, inx, iny, tc - hw, tc + hw, 0.92, 2.65, frosted=fros, hopper=True)
        mg_shell.wall_seg_with_openings(p0, p1, 0.0, H_L1, EXT_WALL_T, ops, "stucco", inner_mat_key="wall_cream")

    # 3. Level 2 Exterior Stucco Walls + Windows + Rear Parapets (Exact L2 Outline!)
    n2 = len(l2_poly)
    capped_rear_verts = set()
    for i in range(n2):
        p0, p1 = l2_poly[i], l2_poly[(i + 1) % n2]
        L, ux, uy, inx, iny = _edge_unit(p0, p1)
        if L < 0.05:
            continue
        rz = math.atan2(uy, ux)
        mx, my = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
        mu, mv = xy_to_f(mx, my)
        is_rear = (mv > 8.6)
        z_top = Z_REAR_PARAPET if is_rear else Z_EAVE
        mg_shell.box(p0[0] + inx * 0.17, p0[1] + iny * 0.17, 0.5 * (H_L1 + z_top), 0.38, 0.38, z_top - H_L1, "stucco", rz=rz)
        if is_rear:
            # Non-overlapping parapet coping rail + ONE proud limestone pier cap per corner vertex (ZERO coplanar black squares!)
            mg_trim.box(mx + inx * 0.16, my + iny * 0.16, Z_REAR_PARAPET + 0.032, max(0.10, L - 0.22), 0.44, 0.10, "stucco_trim", rz=rz)
            for vp in (p0, p1):
                vk = (round(vp[0], 2), round(vp[1], 2))
                if vk not in capped_rear_verts:
                    capped_rear_verts.add(vk)
                    mg_trim.box(vp[0] + inx * 0.16, vp[1] + iny * 0.16, Z_REAR_PARAPET + 0.048, 0.48, 0.48, 0.132, "stucco_trim", rz=rz)

        # Special Case: SE Front 2F Wall V06->V07 (u=23.39..33.25, v=-2.30) -> 2 centered suite windows clear of u=28.0 partition!
        if 23.0 < mu < 33.5 and -2.8 < mv < -1.8 and L > 8.0:
            ops = []
            for tc in (2.30, 7.05):
                hw = 0.62
                ops.append((tc - hw, tc + hw, Z_L2 + 0.95, Z_L2 + 2.45))
                _add_window_assembly(mg_trim, mg_glass, p0, ux, uy, inx, iny, tc - hw, tc + hw, Z_L2 + 0.95, Z_L2 + 2.45, hopper=True)
            mg_shell.wall_seg_with_openings(p0, p1, H_L1, z_top, EXT_WALL_T, ops, "stucco", inner_mat_key="wall_cream")
            continue

        # Special Case: Long SW Front 2F Wall (V00 -> (23.39, 0.02), L = 23.39 m) — matches gsv_01/02/03 1:1!!
        if -0.5 < mv < 0.6 and L > 18.0:
            # Left paired window (u=2.2), solid pediment bay (u=4.2..7.8), 4 crisp windows above portico (u=8.8..12.6),
            # 2 paired window groups above sunroom roof (u=15.4 & u=20.2)!
            win_centers = [
                (2.2, 0.68, 4.95, 6.45),
                (9.0, 0.44, 5.05, 6.45), (10.1, 0.44, 5.05, 6.45), (11.2, 0.44, 5.05, 6.45), (12.3, 0.44, 5.05, 6.45),
                (15.6, 0.68, 5.05, 6.45), (20.2, 0.68, 5.05, 6.45),
            ]
            ops = []
            for tc, hw, za, zb in win_centers:
                ops.append((tc - hw, tc + hw, za, zb))
                _add_window_assembly(mg_trim, mg_glass, p0, ux, uy, inx, iny, tc - hw, tc + hw, za, zb, hopper=True)
            mg_shell.wall_seg_with_openings(p0, p1, H_L1, Z_EAVE, EXT_WALL_T, ops, "stucco", inner_mat_key="wall_cream")
            continue

        # NW End Pediment Wall (V29 -> V00): solid stucco behind medallion & ΑΓΔ!
        if mu < 0.5 and 0.0 < mv < 9.2:
            mg_shell.wall_seg_with_openings(p0, p1, H_L1, Z_EAVE, EXT_WALL_T, [], "stucco", inner_mat_key="wall_cream")
            continue

        # Standard L2 Edges: regular residential suite windows!
        ops = []
        if L >= 3.8:
            n_w = max(1, int(round((L - 1.2) / 3.2)))
            sp = (L - 1.2) / n_w
            for b in range(n_w):
                tc = 0.6 + (b + 0.5) * sp
                bx, by = p0[0] + ux * tc, p0[1] + uy * tc
                bu, bv = xy_to_f(bx, by)
                fros = _is_frosted_window(bu, bv, 1)
                hw = 0.54
                ops.append((tc - hw, tc + hw, Z_L2 + 0.95, Z_L2 + 2.45))
                _add_window_assembly(mg_trim, mg_glass, p0, ux, uy, inx, iny, tc - hw, tc + hw, Z_L2 + 0.95, Z_L2 + 2.45, frosted=fros, hopper=True)
        mg_shell.wall_seg_with_openings(p0, p1, H_L1, z_top, EXT_WALL_T, ops, "stucco", inner_mat_key="wall_cream")

    # 4. Iconic Front 2-Story Charcoal Pitched Hip Roof + Dual Pediment Gables + Medallions + 3D ΑΓΔ Letters!
    _add_hip_roof_box(mg_roof, mg_trim, 0.0, 33.25, 0.0, 9.0, Z_EAVE, Z_RIDGE, ov=0.44)
    # SE front step hip extension over u=23.39..33.25, v=-2.30..0.05
    _add_hip_roof_box(mg_roof, mg_trim, 23.39, 33.25, -2.30, 4.5, Z_EAVE, Z_RIDGE - 0.12, ov=0.40)

    # Pediment 1: NW End Facade (V29 -> V00) facing NW (-U -> rz = F_TH + pi/2)
    nx1, ny1 = f_xy(-0.34, 4.50)
    _add_pediment_bay(mg_shell, mg_trim, nx1, ny1, F_TH + math.pi * 0.5)
    # Pediment 2: SW Front Facade (V00 -> V01) facing SW (-V -> rz = F_TH + pi)
    nx2, ny2 = f_xy(6.00, 0.00)
    _add_pediment_bay(mg_shell, mg_trim, nx2, ny2, F_TH + math.pi)

    # 5. Columned Hipped Entry Portico (u = 8.08..13.25, v = -3.13..0.00) + Concrete Steps + White ADA Switchback Ramp!
    mg_trim.fbox_mm(8.08, -3.13, -0.06, 13.25, 0.02, 0.14, "concrete")
    for cu in (8.38, 12.95):
        mg_trim.fbox(cu, -2.85, 1.80, 0.44, 0.44, 3.32, "stucco_trim")
        mg_trim.fbox(cu, -2.85, 0.24, 0.54, 0.54, 0.20, "white_trim")
        mg_trim.fbox(cu, -2.85, 3.44, 0.54, 0.54, 0.16, "white_trim")
    _add_hip_roof_box(mg_roof, mg_trim, 8.08, 13.25, -3.13, 0.05, 3.60, 4.78, ov=0.34)
    # Concrete front entry steps + white tubular metal ADA switchback ramp (matches gsv_01 & gsv_02!)
    for st in range(3):
        mg_trim.fbox(10.65, -3.32 - st * 0.34, 0.09 - st * 0.05, 2.80, 0.34, 0.08, "concrete")
    # ADA ramp deck along front lawn (u = 4.2..9.6, v = -3.5..-2.3) + white railings
    mg_trim.fbox_mm(4.2, -3.55, -0.04, 8.2, -2.35, 0.12, "concrete")
    for ru in (4.3, 5.6, 6.9, 8.1):
        px, py = f_xy(ru, -3.50)
        mg_trim.cyl(px, py, 0.10, 1.04, 0.024, "white_trim", segs=8)
        px2, py2 = f_xy(ru, -2.42)
        mg_trim.cyl(px2, py2, 0.10, 1.04, 0.024, "white_trim", segs=8)
    mg_trim.fbox(6.2, -3.50, 1.02, 3.90, 0.045, 0.045, "white_trim")
    mg_trim.fbox(6.2, -3.50, 0.56, 3.90, 0.035, 0.035, "white_trim")
    mg_trim.fbox(6.2, -2.42, 1.02, 3.90, 0.045, 0.045, "white_trim")
    # Classic bronze globe-top entry lamp post beside the ramp (gsv_01!)
    lpx, lpy = f_xy(13.6, -5.1)
    mg_trim.cyl(lpx, lpy, 0.0, 2.45, 0.055, "charcoal", segs=10)
    mg_trim.sphere(lpx, lpy, 2.60, 0.18, 0.18, 0.20, "lamp_glow", segs=14, rings=10)

    # 6. Rooftop Mechanical / Stair Penthouse (gsv_03 & LiDAR!) + Louvered Fan-Shrouded Rooftop HVAC Condensers
    mg_roof.fbox_mm(6.0, 17.0, Z_REAR_ROOF - 0.10, 11.4, 22.8, 10.65, "stucco")
    mg_roof.fbox_mm(5.88, 16.88, 10.62, 11.52, 22.92, 10.76, "stucco_trim")
    for (hu, hv, sx, sy, sh) in ((16.5, 22.0, 2.4, 1.8, 1.15), (24.0, 14.5, 2.2, 1.7, 1.05), (24.5, 32.5, 1.9, 1.5, 0.95)):
        mg_roof.fbox(hu, hv, Z_REAR_ROOF + sh * 0.5, sx, sy, sh, "steel")
        mg_roof.fbox(hu, hv, Z_REAR_ROOF + sh + 0.03, sx + 0.06, sy + 0.06, 0.06, "charcoal")
        # Dark louver grille slots on all 4 sides + circular brushed-steel fan shroud on top!
        for k in range(3):
            lz = Z_REAR_ROOF + 0.25 + k * 0.26
            mg_roof.fbox(hu, hv - sy * 0.505, lz, sx - 0.34, 0.02, 0.12, "charcoal")
            mg_roof.fbox(hu, hv + sy * 0.505, lz, sx - 0.34, 0.02, 0.12, "charcoal")
            mg_roof.fbox(hu - sx * 0.505, hv, lz, 0.02, sy - 0.34, 0.12, "charcoal")
            mg_roof.fbox(hu + sx * 0.505, hv, lz, 0.02, sy - 0.34, 0.12, "charcoal")
        hx, hy = f_xy(hu, hv)
        mg_roof.cyl(hx, hy, Z_REAR_ROOF + sh + 0.05, Z_REAR_ROOF + sh + 0.16, min(sx, sy) * 0.34, "charcoal", segs=16)
        mg_roof.cyl(hx, hy, Z_REAR_ROOF + sh + 0.06, Z_REAR_ROOF + sh + 0.17, min(sx, sy) * 0.26, "black_metal", segs=16)

    # 7. Site Lawn, Curved Asphalt Entry Drive, Limestone AGD Monument Sign, Red Photo Chair & Organic Landscaping!
    mg_site.fbox(13.5, 13.0, -0.055, 58.0, 62.0, 0.03, "grass")
    # Front SW & NW asphalt entry driveway (non-overlapping flush join at v = -7.4 -> ZERO coplanar Z-fighting!)
    mg_site.fbox(14.0, -10.5, -0.03, 54.0, 6.2, 0.04, "asphalt")
    mg_site.fbox(-8.5, 8.1, -0.03, 7.5, 31.0, 0.04, "asphalt")
    # Concrete entry walk from driveway to portico steps
    mg_site.fbox(10.65, -5.8, -0.025, 2.8, 5.2, 0.04, "concrete")

    # Signature Indiana Limestone 'Alpha Gamma Delta' Monument Sign at NW driveway corner (gsv_01!)
    msx, msy = f_xy(-3.2, -5.4)
    m_rz = F_TH + math.pi * 0.78  # angled nicely toward arriving visitors on David Ross Rd!
    ca_m, sa_m = math.cos(m_rz), math.sin(m_rz)
    nx_m, ny_m = -sa_m, ca_m
    mg_site.box(msx, msy, 0.14, 3.60, 0.56, 0.28, "limestone", rz=m_rz)
    mg_site.box(msx, msy, 1.04, 2.40, 0.30, 1.52, "limestone", rz=m_rz)
    for side in (-1, 1):
        mg_site.box(msx + ca_m * (side * 1.48), msy + sa_m * (side * 1.48), 0.72, 0.52, 0.52, 1.18, "stucco_trim", rz=m_rz)
    # Crisp forward-reading engraved limestone tablet UV quad on BOTH faces of monument!
    w2, h2 = 1.12, 0.56
    for sgn in (1, -1):
        fx, fy = msx + nx_m * (sgn * 0.165), msy + ny_m * (sgn * 0.165)
        if sgn > 0:
            p0 = (fx + ca_m * w2, fy + sa_m * w2, 1.06 - h2)
            p1 = (fx - ca_m * w2, fy - sa_m * w2, 1.06 - h2)
            p2 = (fx - ca_m * w2, fy - sa_m * w2, 1.06 + h2)
            p3 = (fx + ca_m * w2, fy + sa_m * w2, 1.06 + h2)
        else:
            p0 = (fx - ca_m * w2, fy - sa_m * w2, 1.06 - h2)
            p1 = (fx + ca_m * w2, fy + sa_m * w2, 1.06 - h2)
            p2 = (fx + ca_m * w2, fy + sa_m * w2, 1.06 + h2)
            p3 = (fx - ca_m * w2, fy - sa_m * w2, 1.06 + h2)
        mg_site.quad_uv(p0, p1, p2, p3, "tex_monument")

    # Iconic Oversized Slatted Crimson-Red Wooden Adirondack AGD Photo Chair on front lawn (gsv_01!)
    rcu, rcv = 4.5, -5.2
    # 5 individual slatted wooden seat boards + front/back aprons + 4 grounded legs w/ side stretcher rails
    for si in range(5):
        mg_site.fbox(rcu, rcv - 0.44 + si * 0.22, 0.72 - si * 0.025, 1.96, 0.17, 0.055, "red_door")
    # 7 individual vertical slatted backrest boards w/ arched Adirondack silhouette + 2 horizontal back cleats!
    for bi in range(7):
        du = -0.78 + bi * 0.26
        bh = 1.48 - abs(bi - 3) * 0.08
        mg_site.fbox(rcu + du, rcv + 0.54, 0.64 + bh * 0.5, 0.19, 0.055, bh, "red_door")
    mg_site.fbox(rcu, rcv + 0.60, 1.05, 1.90, 0.06, 0.10, "red_door")
    mg_site.fbox(rcu, rcv + 0.60, 1.72, 1.82, 0.06, 0.10, "red_door")
    for side in (-0.96, 0.96):
        mg_site.fbox(rcu + side, rcv - 0.42, 0.54, 0.12, 0.14, 1.08, "red_door")       # front vertical arm posts
        mg_site.fbox(rcu + side, rcv + 0.48, 0.36, 0.12, 0.14, 0.72, "red_door")       # rear legs
        mg_site.fbox(rcu + side, rcv + 0.03, 0.40, 0.09, 0.96, 0.12, "red_door")       # lower side stretcher rails
        mg_site.fbox(rcu + side, rcv + 0.08, 1.08, 0.24, 1.24, 0.065, "red_door")      # wide paddle armrests

    # Mature Multi-Branch Deciduous Campus Trees (strictly clear of building & hero camera sightlines!)
    trees = [
        (-5.5, 16.5, 9.2, 3.6, 11), (1.0, 29.5, 9.6, 3.8, 12), (16.5, 42.0, 10.2, 4.0, 13),
        (36.5, 36.0, 9.8, 3.8, 14), (41.0, 18.0, 9.4, 3.6, 15), (41.0, 1.0, 8.8, 3.4, 16),
        (36.5, -8.5, 8.2, 3.2, 17), (-15.0, 10.5, 8.6, 3.3, 18),
    ]
    for tu, tv, th, tr, sd in trees:
        tx, ty = f_xy(tu, tv)
        mg_site.add_tree(tx, ty, -0.02, height=th, crown_r=tr, seed=sd)

    # Lush Foundation Boxwood Shrub Beds along NW/SW/Sunroom perimeters (gsv_01..02!)
    shrubs = [
        (-1.4, 1.5, 0.9, 0.9, 0.95, 21), (-1.5, 4.5, 1.0, 0.9, 1.05, 22), (-1.4, 7.2, 0.85, 0.85, 0.88, 23),
        (1.6, -1.5, 0.95, 0.85, 0.95, 24), (15.2, -5.4, 0.85, 0.75, 0.82, 25), (17.5, -5.5, 0.90, 0.80, 0.88, 26),
        (19.8, -5.5, 0.90, 0.80, 0.85, 27), (22.0, -5.4, 0.85, 0.75, 0.80, 28),
        (26.2, -3.6, 0.85, 0.75, 0.82, 29), (29.5, -3.6, 0.90, 0.80, 0.85, 30),
        (-2.2, -6.6, 0.70, 0.65, 0.62, 31), (-4.5, -4.4, 0.70, 0.65, 0.62, 32),
    ]
    for su, sv, rx, ry, rz_h, sd in shrubs:
        sx, sy = f_xy(su, sv)
        mg_site.add_shrub(sx, sy, -0.02, rx=rx, ry=ry, rz=rz_h, seed=sd)

    return [mg_shell.finalize(), mg_trim.finalize(), mg_glass.finalize(), mg_roof.finalize(), mg_site.finalize()]
