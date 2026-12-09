"""Second-pass museum-grade exterior shell, true 3D recessed windows, stacked corner glass bays,
roof equipment, entrance canopies, and organic landscaping for South Hall (Rank 191)."""
import math
from sh_core import (
    EXT_WALL_T, FLOOR_Z, H_L1, H_TYP, SLAB_T, Z_PARAPET, Z_ROOF,
    MeshGroup, ensure_ccw, load_polygons, offset_poly_inward,
)


def _edge_unit(p0, p1):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    if L < 1e-5:
        return 0.0, 1.0, 0.0, 0.0, 1.0
    ux, uy = dx / L, dy / L
    # CCW polygon -> inward normal is (-uy, ux), outward normal is (uy, -ux)
    return L, ux, uy, -uy, ux


def _is_corner_lounge_bay(x, y):
    """True if world XY point lies in one of South Hall's iconic 7-story limestone-framed glazed lounge bays."""
    # SE Corner Lounge (MacArthur & Harrison)
    if x >= 41.2 and y <= -46.8:
        return True
    # NE Corner Lounge (East Wing North-East)
    if x >= 41.2 and y >= -38.8:
        return True
    # North Courtyard Atrium Projection
    if 0.1 <= x <= 7.0 and y >= -16.8:
        return True
    # South Projection Lounges
    if y <= -39.5 and ((-32.8 <= x <= -27.2) or (-5.2 <= x <= -1.4)):
        return True
    # North Leg North Facade Lounge
    if y >= 4.5 and -20.8 <= x <= -8.0:
        return True
    # SW Diagonal Wing Apex Lounge (45-deg end wall)
    if x <= -59.5 and y <= -37.8 and (x + y) <= -109.5:
        return True
    return False


def _is_frosted_bay(x, y, floor_idx):
    """True for restroom exterior bays requiring frosted privacy glazing."""
    # L1 Central Restrooms along North face of Central Spine
    if floor_idx == 0 and -43.5 <= x <= -26.2 and -19.2 <= y <= -17.4:
        return True
    # Upper floor centralized pod restrooms (North side of Central Spine)
    if floor_idx >= 1 and -35.0 <= x <= -27.5 and -19.2 <= y <= -17.4:
        return True
    return False


def _add_single_glass_quad(mg, p0, ux, uy, inx, iny, t0, t1, z0, z1, inset, mat_key):
    """Add outward-facing single-sheet glazing quad (CCW when viewed from outside!)."""
    # Outward normal = (-inx, -iny). Looking from outside: left-to-right along edge is p0 -> p1!
    # Wait: for CCW polygon, walking p0 -> p1 has interior on LEFT, exterior on RIGHT.
    # Cross(p1-p0, +Z) = (ux, uy, 0) x (0, 0, 1) = (uy, -ux, 0) = (-inx, -iny, 0) = OUTWARD!
    # So (BL=t0,z0 -> BR=t1,z0 -> TR=t1,z1 -> TL=t0,z1) has normal (p1-p0) x (0,0,1) = OUTWARD!
    ox = p0[0] + inx * inset
    oy = p0[1] + iny * inset
    q0 = (ox + ux * t0, oy + uy * t0, z0)
    q1 = (ox + ux * t1, oy + uy * t1, z0)
    q2 = (ox + ux * t1, oy + uy * t1, z1)
    q3 = (ox + ux * t0, oy + uy * t0, z1)
    mg.quad_uv(q0, q1, q2, q3, mat_key)


def _add_window_assembly(mg_trim, mg_glass, p0, ux, uy, inx, iny, t0, t1, z0, z1, frosted=False, is_lounge=False):
    """Recessed 3D dark-bronze window frame, limestone sill, mullions, and single-sheet outward glass."""
    rz = math.atan2(uy, ux)
    w = t1 - t0
    h = z1 - z0
    tc = 0.5 * (t0 + t1)
    zc = 0.5 * (z0 + z1)
    frame_d = 0.12
    glass_in = 0.20

    def place_box(t_c, ins, z_c, sx, sy, sz, mk):
        cx = p0[0] + ux * t_c + inx * ins
        cy = p0[1] + uy * t_c + iny * ins
        mg_trim.box(cx, cy, z_c, sx, sy, sz, mk, rz=rz)

    # Projecting Indiana limestone sill below residential windows
    if not is_lounge:
        place_box(tc, 0.14, z0 - 0.045, w + 0.14, 0.42, 0.09, "limestone")
    # Dark-bronze perimeter frame (jambs, head, sill track)
    fw = 0.065
    place_box(tc, glass_in, z0 + fw * 0.5, w, frame_d, fw, "bronze")
    place_box(tc, glass_in, z1 - fw * 0.5, w, frame_d, fw, "bronze")
    place_box(t0 + fw * 0.5, glass_in, zc, fw, frame_d, h, "bronze")
    place_box(t1 - fw * 0.5, glass_in, zc, fw, frame_d, h, "bronze")
    # Horizontal transom mullion
    z_mull = z0 + h * (0.32 if not is_lounge else 0.72)
    place_box(tc, glass_in, z_mull, w - fw, 0.08, 0.05, "bronze")
    # Vertical mullions for wide lounge bays
    if is_lounge and w > 2.2:
        n_div = max(2, int(round(w / 1.45)))
        for k in range(1, n_div):
            tk = t0 + w * (k / n_div)
            place_box(tk, glass_in, zc, 0.065, 0.10, h - fw, "bronze")
    # Outward-facing single-sheet glass pane
    gmat = "glass_frosted" if frosted else "glass_ext"
    _add_single_glass_quad(mg_glass, p0, ux, uy, inx, iny, t0 + fw * 0.6, t1 - fw * 0.6,
                           z0 + fw * 0.6, z1 - fw * 0.6, glass_in, gmat)


def _add_bike_rack(mg, cx, cy, z0, rz=0.0, n_loops=4):
    ca, sa = math.cos(rz), math.sin(rz)
    mg.box(cx, cy, z0 + 0.02, n_loops * 0.62 + 0.25, 0.46, 0.04, "black_metal", rz=rz)
    for i in range(n_loops):
        off = (i - (n_loops - 1) * 0.5) * 0.62
        lx = cx + ca * off
        ly = cy + sa * off
        mg.cyl(lx - sa * 0.16, ly + ca * 0.16, z0 + 0.04, z0 + 0.76, 0.022, "black_metal", segs=8)
        mg.cyl(lx + sa * 0.16, ly - ca * 0.16, z0 + 0.04, z0 + 0.76, 0.022, "black_metal", segs=8)
        mg.box(lx, ly, z0 + 0.76, 0.044, 0.36, 0.044, "black_metal", rz=rz)


def _add_bollard(mg, cx, cy, z0):
    mg.cyl(cx, cy, z0, z0 + 0.76, 0.08, "bronze", segs=12)
    mg.cyl(cx, cy, z0 + 0.76, z0 + 0.90, 0.072, "lamp_glow", segs=12)
    mg.cyl(cx, cy, z0 + 0.90, z0 + 0.96, 0.084, "bronze", segs=12)


def _add_canopy(mg, p_center, depth, width, z_bot, rz, sign_mat, face_dir=+1):
    """Cantilevered architectural dark-bronze entrance canopy with tie-rods & transparent RGBA sign."""
    cx, cy = p_center
    ca, sa = math.cos(rz), math.sin(rz)  # local X = along width, local Y = outward depth
    # Main canopy fascia deck (0.56 m tall so 0.44 m signage sits cleanly inside fascia with crisp bronze margin!)
    mg.box(cx, cy, z_bot + 0.28, width, depth, 0.56, "bronze", rz=rz)
    mg.box(cx, cy, z_bot + 0.015, width - 0.18, depth - 0.18, 0.03, "oak", rz=rz)
    # Recessed ceiling downlight panels under canopy
    for off in (-width * 0.28, 0.0, width * 0.28):
        mg.box(cx + ca * off, cy + sa * off, z_bot - 0.005, 0.42, 0.42, 0.015, "lamp_glow", rz=rz)
    # Slim steel tie-rods up to limestone belt course
    for off in (-width * 0.36, width * 0.36):
        rx = cx + ca * off - sa * (depth * 0.28)
        ry = cy + sa * off + ca * (depth * 0.28)
        mg.cyl(rx, ry, z_bot + 0.56, z_bot + 1.15, 0.022, "steel", segs=8)
    # Front fascia RGBA alpha-mapped signage quad (2.5 cm proud, strictly centered inside 0.56 m fascia!)
    sw = min(width - 0.80, 4.4)
    sh = 0.44
    fd = depth * 0.5 + 0.025
    fx = cx - sa * fd
    fy = cy + ca * fd
    p0 = (fx + ca * (sw * 0.5), fy + sa * (sw * 0.5), z_bot + 0.28 - sh * 0.5)
    p1 = (fx - ca * (sw * 0.5), fy - sa * (sw * 0.5), z_bot + 0.28 - sh * 0.5)
    p2 = (fx - ca * (sw * 0.5), fy - sa * (sw * 0.5), z_bot + 0.28 + sh * 0.5)
    p3 = (fx + ca * (sw * 0.5), fy + sa * (sw * 0.5), z_bot + 0.28 + sh * 0.5)
    mg.quad_uv(p0, p1, p2, p3, sign_mat)


def build_exterior(M, coll, root):
    l1_poly = ensure_ccw(load_polygons()[0])
    up_poly = ensure_ccw(load_polygons()[1])
    up_in = offset_poly_inward(up_poly, 0.14)
    l1_in = offset_poly_inward(l1_poly, 0.14)

    mg_shell = MeshGroup("SH_Ext_Masonry_Shell", M, coll, root)
    mg_trim = MeshGroup("SH_Ext_Limestone_Trim", M, coll, root)
    mg_glass = MeshGroup("SH_Ext_Glazing", M, coll, root)
    mg_roof = MeshGroup("SH_Ext_Roof_Mechanical", M, coll, root)
    mg_site = MeshGroup("SH_Ext_Site_Landscape", M, coll, root)

    # 1. Exact GIS Floor Slabs & Roof Decks
    mg_shell.prism(l1_poly, -0.06, 0.00, "concrete")
    mg_shell.prism(l1_in, -0.004, 0.002, "terrazzo")  # L1 finished floor top inside shell
    for fi in range(1, 8):
        zf = FLOOR_Z[fi]
        mg_shell.prism(up_in, zf - SLAB_T, zf, "concrete")
    # Main 8-Story Roof Slab (Z_ROOF = 25.603 m)
    mg_roof.prism(up_poly, Z_ROOF - 0.30, Z_ROOF, "tpo_roof")
    # 1-Story North Dining Link Roof Slab (Y >= 4.90)
    link_poly = [(-22.30, 14.80), (-20.53, 12.96), (-21.58, 11.92), (-21.92, 9.33),
                 (-21.32, 5.00), (-7.22, 5.00), (-3.77, 5.37), (-3.75, 16.80),
                 (-6.95, 16.81), (-13.58, 23.46)]
    mg_roof.prism(link_poly, H_L1 - 0.24, H_L1, "tpo_roof")

    # 2. Level 1 Podium Walls, Limestone Plinths, Storefront Curtain Wall & Belt Course
    n1 = len(l1_poly)
    for i in range(n1):
        p0, p1 = l1_poly[i], l1_poly[(i + 1) % n1]
        L, ux, uy, inx, iny = _edge_unit(p0, p1)
        if L < 0.05:
            continue
        rz = math.atan2(uy, ux)
        # Watertight Indiana limestone corner pier at p0 (eliminates all corner light leaks!)
        mg_trim.box(p0[0] + inx * 0.20, p0[1] + iny * 0.20, H_L1 * 0.5, 0.44, 0.44, H_L1, "limestone", rz=rz)
        # Continuous Indiana limestone belt course at top of L1 podium (3.98..4.40 m)
        mx, my = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
        mg_trim.box(mx + inx * 0.14, my + iny * 0.14, 4.19, L + 0.18, 0.52, 0.42, "limestone", rz=rz)
        # Check if this is part of the 1-story North Dining Link roof parapet (Y > 5.05)
        if my > 5.05:
            mg_trim.box(mx + inx * 0.18, my + iny * 0.18, H_L1 + 0.24, L + 0.14, 0.38, 0.48, "limestone", rz=rz)

        # Short edges -> solid Indiana limestone masonry wall
        if L < 2.6:
            mg_trim.wall_seg_with_openings(p0, p1, 0.0, 3.98, EXT_WALL_T, [], "limestone")
            continue

        # Long L1 Podium edges -> punched dark-bronze architectural storefront bays + limestone piers
        frosted = _is_frosted_bay(mx, my, 0)
        is_east_entry = (p0[0] > 47.5 and p1[0] > 47.5)
        is_north_link = (my > 5.05)
        n_bays = max(1, int(round((L - 0.8) / 2.65)))
        bay_span = (L - 0.8) / n_bays
        ops = []
        for b in range(n_bays):
            t0 = 0.40 + b * bay_span + 0.16
            t1 = 0.40 + (b + 1) * bay_span - 0.16
            if t1 - t0 < 0.8:
                continue
            # Full-height glazing at East Main Entry & North Dining Link, 0.48 m limestone plinth elsewhere
            z_sill = 0.04 if (is_east_entry or is_north_link) else 0.48
            z_head = 3.88
            ops.append((t0, t1, z_sill, z_head))
            _add_window_assembly(mg_trim, mg_glass, p0, ux, uy, inx, iny, t0, t1, z_sill, z_head,
                                 frosted=frosted, is_lounge=True)
        mg_trim.wall_seg_with_openings(p0, p1, 0.0, 3.98, EXT_WALL_T, ops, "limestone")

    # 3. Upper 7-Story Variegated Purdue Brick Tower (L2..L8) + True 3D Recessed Windows + Stacked Corner Lounges
    nu = len(up_poly)
    for i in range(nu):
        p0, p1 = up_poly[i], up_poly[(i + 1) % nu]
        L, ux, uy, inx, iny = _edge_unit(p0, p1)
        if L < 0.05:
            continue
        rz = math.atan2(uy, ux)
        mx, my = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
        corner_lounge_v0 = _is_corner_lounge_bay(p0[0], p0[1])

        # Watertight full-height corner pier at p0 (0.28 m outer brick leaf + clean drywall inside -> ZERO raw brick indoors!)
        cmat = "limestone" if corner_lounge_v0 else "brick"
        mg_shell.box(p0[0] + inx * 0.14, p0[1] + iny * 0.14, (H_L1 + Z_PARAPET) * 0.5,
                     0.30, 0.30, Z_PARAPET - H_L1, cmat, rz=rz)
        mg_shell.box(p0[0] + inx * 0.30, p0[1] + iny * 0.30, (H_L1 + Z_ROOF) * 0.5,
                     0.26, 0.26, Z_ROOF - H_L1, "drywall", rz=rz)

        # Roofline parapet wall + projecting Indiana limestone cornice & coping (25.52..26.32 m)
        mg_shell.wall_seg_with_openings(p0, p1, Z_ROOF - 0.08, Z_PARAPET - 0.14, EXT_WALL_T, [], "brick")
        mg_trim.box(mx + inx * 0.16, my + iny * 0.16, Z_PARAPET - 0.07, L + 0.20, 0.50, 0.16, "limestone", rz=rz)
        mg_trim.box(mx + inx * 0.12, my + iny * 0.12, Z_ROOF - 0.04, L + 0.16, 0.46, 0.18, "limestone", rz=rz)

        # Short edges (< 2.5 m): solid brick (or narrow vertical stairwell slit if 1.6..2.5 m)
        if L < 2.5:
            mg_shell.wall_seg_with_openings(p0, p1, H_L1, Z_ROOF, EXT_WALL_T, [], "brick")
            continue

        # Long edges: iterate each residential floor L2..L8 (fi = 1..7)
        for fi in range(1, 8):
            zf = FLOOR_Z[fi]
            zt = zf + H_TYP
            # Subdivide edge into architectural bays (~3.2 m residential rhythm, wider for lounge corners)
            n_bays = max(1, int(round((L - 0.7) / 3.25)))
            bay_span = (L - 0.7) / n_bays
            brick_ops = []
            stone_ops = []
            for b in range(n_bays):
                bt0 = 0.35 + b * bay_span
                bt1 = 0.35 + (b + 1) * bay_span
                btc = 0.5 * (bt0 + bt1)
                bx = p0[0] + ux * btc
                by = p0[1] + uy * btc
                is_lng = _is_corner_lounge_bay(bx, by)
                fros = _is_frosted_bay(bx, by, fi)
                if is_lng:
                    # Full-height limestone-framed corner social lounge glass bay!
                    wt0, wt1 = bt0 + 0.14, bt1 - 0.14
                    z_sill, z_head = zf + 0.28, zt - 0.34
                    brick_ops.append((bt0, bt1, zf, zt))  # cut out brick -> replaced by limestone frame
                    stone_ops.append((bt0, bt1, wt0, wt1, z_sill, z_head))
                    _add_window_assembly(mg_trim, mg_glass, p0, ux, uy, inx, iny, wt0, wt1, z_sill, z_head,
                                         frosted=False, is_lounge=True)
                else:
                    # True 3D recessed residential bedroom window (1.50 m x 1.66 m)
                    win_w = min(1.52, (bt1 - bt0) - 0.72)
                    if win_w >= 0.75:
                        wt0 = btc - win_w * 0.5
                        wt1 = btc + win_w * 0.5
                        z_sill, z_head = zf + 0.80, zf + 2.46
                        brick_ops.append((wt0, wt1, z_sill, z_head))
                        _add_window_assembly(mg_trim, mg_glass, p0, ux, uy, inx, iny, wt0, wt1, z_sill, z_head,
                                             frosted=fros, is_lounge=False)

            # Solid variegated russet brick exterior + clean warm drywall interior backer
            mg_shell.wall_seg_with_openings(p0, p1, zf, zt, EXT_WALL_T * 0.78, brick_ops, "brick")
            p0_in = (p0[0] + inx * (EXT_WALL_T * 0.78), p0[1] + iny * (EXT_WALL_T * 0.78))
            p1_in = (p1[0] + inx * (EXT_WALL_T * 0.78), p1[1] + iny * (EXT_WALL_T * 0.78))
            mg_shell.wall_seg_with_openings(p0_in, p1_in, zf, zt, EXT_WALL_T * 0.22, brick_ops, "drywall")

            # Limestone surround piers & spandrel bands for corner lounge bays (seal top cleanly to roofline!)
            z_spandrel_top = Z_ROOF + 0.06 if fi == 7 else zt
            for (bt0, bt1, wt0, wt1, z_sill, z_head) in stone_ops:
                # Left/right limestone piers & top/bottom spandrels
                p_sub0 = (p0[0] + ux * bt0, p0[1] + uy * bt0)
                p_sub1 = (p0[0] + ux * bt1, p0[1] + uy * bt1)
                mg_trim.wall_seg_with_openings(
                    p_sub0, p_sub1, zf, z_spandrel_top, EXT_WALL_T + 0.04,
                    [(wt0 - bt0, wt1 - bt0, z_sill, z_head)], "limestone")

    # 4. Rooftop Mechanical Screen Enclosures, Elevator Overrun & Low-Profile AHUs (Clean & Realistic!)
    # East Wing Mechanical Screen & AHU
    mg_roof.box_mm(17.5, -47.0, Z_ROOF, 29.5, -39.5, Z_ROOF + 1.65, "bronze")
    mg_roof.box_mm(18.0, -46.5, Z_ROOF, 29.0, -40.0, Z_ROOF + 1.48, "white_gloss")
    for rx in (19.5, 22.8, 26.2):
        mg_roof.cyl(rx, -43.2, Z_ROOF + 1.48, Z_ROOF + 1.72, 0.55, "steel", segs=12)
    # Central Spine Mechanical Screen & AHU
    mg_roof.box_mm(-25.0, -32.0, Z_ROOF, -13.0, -24.5, Z_ROOF + 1.65, "bronze")
    mg_roof.box_mm(-24.5, -31.5, Z_ROOF, -13.5, -25.0, Z_ROOF + 1.48, "white_gloss")
    for rx in (-22.5, -19.0, -15.8):
        mg_roof.cyl(rx, -28.2, Z_ROOF + 1.48, Z_ROOF + 1.72, 0.55, "steel", segs=12)
    # Central Elevator Overrun Penthouse
    mg_roof.box_mm(6.0, -38.5, Z_ROOF, 12.2, -33.6, Z_ROOF + 1.95, "brick")
    mg_roof.box_mm(5.9, -38.6, Z_ROOF + 1.95, 12.3, -33.5, Z_ROOF + 2.10, "limestone")
    # SW Wing Exhaust Curbs
    mg_roof.box(-56.5, -34.5, Z_ROOF + 0.45, 3.2, 2.2, 0.90, "steel", rz=-math.pi * 0.25)

    # 5. Architectural Cantilevered Entrance Canopies (MacArthur East + Data Mine West)
    # East MacArthur Drive Main Entrance Canopy (faces +X = local_Y when rz = -pi/2)
    _add_canopy(mg_trim, (49.75, -44.2), depth=3.10, width=7.80, z_bot=3.48,
                rz=-math.pi * 0.5, sign_mat="tex_ext_main")
    # West Data Mine Entrance Canopy (North-West courtyard face at Y = -18.08, faces +Y when rz = 0)
    _add_canopy(mg_trim, (-40.5, -16.65), depth=2.85, width=6.60, z_bot=3.48,
                rz=0.0, sign_mat="tex_ext_dm")

    # 6. Ground-Plane Plazas, Seat Walls, Bike Racks, Bollards & Organic Landscaping (Strict Site Bounds!)
    # East MacArthur Entrance Plaza (X = 48.25..52.2, Y = -53.8..-34.5)
    mg_site.box_mm(48.25, -53.8, -0.05, 52.3, -34.5, 0.00, "concrete")
    # Limestone seat walls flanking East entry
    mg_site.box_mm(49.2, -52.5, 0.00, 51.8, -51.9, 0.48, "limestone")
    mg_site.box_mm(49.2, -36.4, 0.00, 51.8, -35.8, 0.48, "limestone")
    # South Harrison Walkway & Sushi Boss Terrace
    mg_site.box_mm(3.5, -56.6, -0.05, 48.5, -53.78, 0.00, "concrete")
    # West Data Mine Entry Plaza
    mg_site.box_mm(-51.0, -18.04, -0.05, -26.5, -14.0, 0.00, "concrete")
    # Bike racks & architectural bollards
    _add_bike_rack(mg_site, 50.8, -38.4, 0.0, rz=math.pi * 0.5, n_loops=5)
    _add_bike_rack(mg_site, 50.8, -49.8, 0.0, rz=math.pi * 0.5, n_loops=5)
    _add_bike_rack(mg_site, -32.0, -15.4, 0.0, rz=0.0, n_loops=5)
    for bx, by in ((51.6, -40.8), (51.6, -47.6), (34.0, -56.0), (16.0, -56.0),
                   (-36.5, -14.8), (-44.5, -14.8)):
        _add_bollard(mg_site, bx, by, 0.0)

    # Dense Botanical Hedges along plazas (zero intrusion north of Y = +23.5!)
    mg_site.botanical_hedge(49.4, -53.4, 51.6, -53.4, 0.0, h=0.70, w=0.65, seed=11)
    mg_site.botanical_hedge(49.4, -35.0, 51.6, -35.0, 0.0, h=0.70, w=0.65, seed=12)
    mg_site.botanical_hedge(10.0, -54.5, 22.0, -54.5, 0.0, h=0.65, w=0.60, seed=13)
    mg_site.botanical_hedge(28.0, -54.5, 40.0, -54.5, 0.0, h=0.65, w=0.60, seed=14)
    mg_site.botanical_hedge(-26.0, -40.8, -12.0, -40.8, 0.0, h=0.72, w=0.68, seed=15)
    mg_site.botanical_hedge(-48.0, -16.8, -44.8, -16.8, 0.0, h=0.68, w=0.64, seed=16)
    mg_site.botanical_hedge(18.0, -31.8, 36.0, -31.8, 0.0, h=0.74, w=0.70, seed=17)

    # Organic Multi-Branch Deciduous Campus Trees framing South Hall
    trees = [
        (51.4, -55.8, 7.6, 101), (36.5, -56.2, 6.8, 102), (7.5, -56.0, 7.2, 103),
        (-16.0, -43.5, 7.8, 104), (-38.0, -43.0, 7.4, 105), (-65.0, -53.5, 7.2, 106),
        (-65.5, -24.0, 7.5, 107), (-33.0, -10.0, 6.8, 108), (11.0, -10.5, 7.6, 109),
        (26.5, -26.5, 7.4, 110), (41.0, -28.0, 6.9, 111), (-2.0, 11.5, 6.2, 112),
    ]
    for tx, ty, th, sd in trees:
        mg_site.organic_tree(tx, ty, 0.0, height=th, seed=sd)

    return [mg_shell.finalize(), mg_trim.finalize(), mg_glass.finalize(),
            mg_roof.finalize(), mg_site.finalize()]
