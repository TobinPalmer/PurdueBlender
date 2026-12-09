"""Interior builder for Hillenbrand Hall (R185, r02) Twin 8-Story L-Towers (NW & SE Towers, 1F-8F):
- 1F Fireplace Living Room (charred logs/grate/stone hearth, beveled sofas, bookshelves, lamps, oak planks)
- 1F Billiards & Rec Lounge (16-seg spherical balls, rack, ping-pong table, pub stools, cues, Purdue art)
- 1F Elevator Lobbies, Community Kitchenette & Furnished SE Tower Data Mine Seminar Commons
- 2F Complete Furnished Floor (Showcase Suite 210A/B w/ 3-rail slatted Purdue beds, open computer-cube
  nightstands, 49x66\" hutch desks & dressers; 4-wall tiled Suite Bath w/ shower alcove; all remaining
  2F suites, Corner Study Lounge, Elevator Lobby & Community Kitchenette!)
- 3F-8F Opaque Partitioned Suites, Closed Doors & Corner Cores (ZERO see-through sky on upper towers!)."""
import math
from hill_core import (
    H_F1, H_FLOOR, NUM_FLOORS,
    add_curved_chair, add_plush_sofa, add_recessed_sink_vanity,
    add_grounded_toilet, add_invisible_area_light,
)


def _add_hill_hutch_desk(mb, cx, cy, z0, yaw_rad, include_chair=True):
    """Official Purdue Hillenbrand oak hutch desk (49\"W x 66\"H = 1.24 x 1.68m) w/ corkboard & laptop."""
    ca, sa = math.cos(yaw_rad), math.sin(yaw_rad)

    def pt(lx, ly):
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)

    for side in (-1.0, 1.0):
        px, py = pt(side * 0.44, 0.0)
        mb.obox(px, py, z0 + 0.37, 0.34, 0.62, 0.74, yaw_rad, "oak_wood")
        # Articulated drawer fronts w/ silver pulls on right pedestal
        if side > 0:
            for di in range(3):
                fx, fy = pt(side * 0.44, 0.318)
                mb.obox(fx, fy, z0 + 0.14 + di * 0.22, 0.28, 0.018, 0.18, yaw_rad, "walnut_wood")
    mb.obox(cx, cy, z0 + 0.762, 1.24, 0.66, 0.036, yaw_rad, "oak_wood")
    for side in (-1.0, 1.0):
        hx, hy = pt(side * 0.56, -0.17)
        mb.obox(hx, hy, z0 + 1.21, 0.036, 0.28, 0.84, yaw_rad, "oak_wood")
    tx, ty = pt(0.0, -0.17)
    mb.obox(tx, ty, z0 + 1.662, 1.22, 0.32, 0.036, yaw_rad, "oak_wood")
    sx, sy = pt(0.0, -0.17)
    mb.obox(sx, sy, z0 + 1.32, 1.08, 0.26, 0.032, yaw_rad, "oak_wood")
    cbx, cby = pt(0.0, -0.30)
    mb.obox(cbx, cby, z0 + 1.05, 1.08, 0.026, 0.48, yaw_rad, "corkboard")
    # Books on upper hutch shelf + open laptop on desktop
    for bi, bmat in enumerate(("upholstery_navy", "upholstery_gold", "upholstery_crimson")):
        bx, by = pt(-0.34 + bi * 0.08, -0.16)
        mb.obox(bx, by, z0 + 1.46, 0.055, 0.18, 0.22, yaw_rad, bmat)
    lx, ly = pt(-0.08, 0.04)
    mb.obox(lx, ly, z0 + 0.795, 0.36, 0.24, 0.018, yaw_rad, "bronze_metal")
    scx, scy = pt(-0.08, -0.07)
    mb.obox(scx, scy, z0 + 0.915, 0.36, 0.018, 0.23, yaw_rad, "bronze_metal")
    if include_chair:
        chx, chy = pt(0.0, 0.56)
        add_curved_chair(mb, chx, chy, z0, yaw_rad + math.pi, "upholstery_navy", "oak_wood")


def _add_hill_dresser_and_bed(mb, bed_cx, bed_cy, dr_cx, dr_cy, ns_cx, ns_cy, z0, yaw_rad, duvet_mat="upholstery_navy"):
    """Official Purdue Hillenbrand 3-rail slatted oak bed (purdue_hill_04), 3-drawer oak dresser
    (purdue_hill_06) & open-cubby oak computer-cube nightstand (purdue_hill_07)."""
    ca, sa = math.cos(yaw_rad), math.sin(yaw_rad)

    def pt(bx, by, lx, ly):
        return (bx + lx * ca - ly * sa, by + lx * sa + ly * ca)

    # AUTHENTIC PURDUE 3-RAIL SLATTED OAK HEADBOARD & FOOTBOARD (purdue_hill_04_new_bed.jpg!)
    for side_x in (-1.00, 1.00):
        # 2 vertical oak corner posts at head/foot
        for side_y in (-0.46, 0.46):
            px, py = pt(bed_cx, bed_cy, side_x, side_y)
            mb.obox(px, py, z0 + 0.52, 0.065, 0.065, 1.04, yaw_rad, "oak_wood")
        # 3 crisp horizontal oak slats between corner posts!
        for rz in (0.20, 0.54, 0.88):
            rx, ry = pt(bed_cx, bed_cy, side_x, 0.0)
            mb.obox(rx, ry, z0 + rz, 0.042, 0.84, 0.11, yaw_rad, "oak_wood")
    # Side bed rails + mattress + draped duvet + rounded cylindrical pillow bolster!
    for side_y in (-0.45, 0.45):
        sx, sy = pt(bed_cx, bed_cy, 0.0, side_y)
        mb.obox(sx, sy, z0 + 0.36, 1.92, 0.045, 0.11, yaw_rad, "oak_wood")
    mb.obox(bed_cx, bed_cy, z0 + 0.38, 1.90, 0.84, 0.045, yaw_rad, "bronze_metal")
    mb.obox(bed_cx, bed_cy, z0 + 0.51, 1.88, 0.88, 0.19, yaw_rad, "bed_linen")
    dx, dy = pt(bed_cx, bed_cy, 0.24, 0.0)
    mb.obox(dx, dy, z0 + 0.632, 1.38, 0.92, 0.042, yaw_rad, duvet_mat)
    # Soft rounded pillow bolster
    p0 = pt(bed_cx, bed_cy, -0.70, -0.30) + (z0 + 0.675,)
    p1 = pt(bed_cx, bed_cy, -0.70, 0.30) + (z0 + 0.675,)
    mb.cyl_axis(p0, p1, 0.095, 0.095, 12, "bed_linen")

    # 3-Drawer Oak Dresser (purdue_hill_06: 1.02 x 0.56 x 0.77m) w/ shaker fronts & silver pulls
    if dr_cx is not None:
        mb.obox(dr_cx, dr_cy, z0 + 0.385, 1.02, 0.56, 0.77, yaw_rad, "oak_wood")
        for di in range(3):
            dz = z0 + 0.15 + di * 0.23
            fx, fy = pt(dr_cx, dr_cy, 0.0, 0.295)
            mb.obox(fx, fy, dz, 0.94, 0.024, 0.19, yaw_rad, "walnut_wood")
            hx, hy = pt(dr_cx, dr_cy, 0.0, 0.315)
            mb.obox(hx, hy, dz, 0.16, 0.018, 0.018, yaw_rad, "brushed_silver")

    # Open-Cubby Purdue Computer-Cube Nightstand (purdue_hill_07: open cubby facing +X into room, 0 SAT!)
    if ns_cx is not None:
        nyaw = yaw_rad + math.radians(-90.0)
        nca, nsa = math.cos(nyaw), math.sin(nyaw)
        def npt(lx, ly):
            return (ns_cx + lx * nca - ly * nsa, ns_cy + lx * nsa + ly * nca)
        mb.obox(ns_cx, ns_cy, z0 + 0.025, 0.60, 0.48, 0.042, nyaw, "oak_wood")
        for s_x in (-0.28, 0.28):
            px, py = npt(s_x, 0.0)
            mb.obox(px, py, z0 + 0.385, 0.036, 0.48, 0.65, nyaw, "oak_wood")
        mb.obox(ns_cx, ns_cy, z0 + 0.365, 0.51, 0.44, 0.032, nyaw, "oak_wood")
        mb.obox(ns_cx, ns_cy, z0 + 0.740, 0.62, 0.50, 0.036, nyaw, "oak_wood")
        bkx, bky = npt(0.0, -0.225)
        mb.obox(bkx, bky, z0 + 0.385, 0.51, 0.022, 0.64, nyaw, "oak_wood")
        ldx, ldy = npt(0.0, 0.21)
        mb.obox(ldx, ldy, z0 + 0.20, 0.50, 0.036, 0.25, nyaw, "walnut_wood")
        hx, hy = npt(0.0, 0.235)
        mb.obox(hx, hy, z0 + 0.20, 0.14, 0.016, 0.018, nyaw, "brushed_silver")
        mb.cyl(ns_cx, ns_cy, z0 + 0.764, z0 + 0.94, 0.045, 0.032, 10, "bronze_metal")
        mb.cyl(ns_cx, ns_cy, z0 + 0.946, z0 + 1.12, 0.11, 0.08, 12, "light_fixture")


def _build_tower_structural_slabs(mb, x0, x1, y0, y1):
    """Add clean interior floor slabs & acoustic ceiling soffits for all 8 floors inside exterior shell."""
    ix0, ix1, iy0, iy1 = x0 + 0.38, x1 - 0.38, y0 + 0.38, y1 - 0.38
    mb.box(ix0, ix1, iy0, iy1, 0.008, 0.044, "carpet_corridor")
    for fl in range(1, NUM_FLOORS):
        zf = H_F1 + (fl - 1) * H_FLOOR
        mb.box(ix0, ix1, iy0, iy1, zf - 0.18, zf - 0.04, "ceiling_white")
        mb.box(ix0, ix1, iy0, iy1, zf - 0.036, zf + 0.04, "carpet_corridor")
    z8 = H_F1 + (NUM_FLOORS - 1) * H_FLOOR
    mb.box(ix0, ix1, iy0, iy1, z8 - 0.36, z8 - 0.24, "ceiling_white")


def _build_residential_floor_partitions(mb, x0, x1, y0, y1, orient, z0, z1, detailed=False, close_doors=False):
    """Partition tower wing floor into central corridor + flanking suites.
    When close_doors=True (3F-8F), closes suite doors solidly so zero blue sky ever shines through!"""
    zt = z1 - 0.184
    duvets = ("upholstery_navy", "upholstery_gold", "upholstery_crimson", "upholstery_teal")
    if orient == "NS":
        cx = 0.5 * (x0 + x1)
        n_rooms = max(2, int((y1 - y0 - 2.0) // 4.8))
        step = (y1 - y0 - 1.2) / n_rooms
        for i in range(n_rooms):
            ya = y0 + 0.6 + i * step
            yb = ya + step
            if i > 0:
                mb.box(x0 + 0.40, cx - 1.20, ya - 0.06, ya + 0.06, z0 + 0.042, zt, "int_wall")
                mb.box(cx + 1.20, x1 - 0.40, ya - 0.06, ya + 0.06, z0 + 0.042, zt, "int_wall")
            for wx in (cx - 1.15, cx + 1.15):
                mb.box(wx - 0.06, wx + 0.06, ya + 0.08, ya + step - 1.25, z0 + 0.042, zt, "int_wall")
                mb.box(wx - 0.06, wx + 0.06, ya + step - 1.25, yb - 0.08, z0 + 2.22, zt, "int_wall")
                if close_doors:
                    mb.box(wx - 0.03, wx + 0.03, ya + step - 1.24, yb - 0.09, z0 + 0.046, z0 + 2.214, "oak_wood")
            if detailed:
                is_nw_n = abs(x0 - (-1130.06)) < 0.1
                if not (is_nw_n and i == 1):
                    mb.box(x0 + 0.44, cx - 1.24, ya + 0.08, yb - 0.08, z0 + 0.048, z0 + 0.062, "carpet_dorm")
                mb.box(cx + 1.24, x1 - 0.44, ya + 0.08, yb - 0.08, z0 + 0.048, z0 + 0.062, "carpet_dorm")
                # Furnish ALL remaining 2F NS suites (including East bay i=1 across from Suite Bathroom -> 100% populated plan_02!)
                ym = 0.5 * (ya + yb)
                zf = z0 + 0.066
                if not (is_nw_n and i in (0, 1)):
                    _add_hill_dresser_and_bed(mb, x0 + 1.85, ym - 1.25, x0 + 3.40, ym - 1.95, None, None, zf, 0.0, duvets[i % 4])
                    _add_hill_dresser_and_bed(mb, x0 + 1.85, ym + 1.25, None, None, None, None, zf, 0.0, duvets[(i + 1) % 4])
                    _add_hill_hutch_desk(mb, cx - 2.20, ym - 1.80, zf, 0.0, include_chair=True)
                if not (is_nw_n and i == 0):
                    _add_hill_dresser_and_bed(mb, x1 - 1.85, ym - 1.25, x1 - 3.40, ym - 1.95, None, None, zf, math.pi, duvets[(i + 2) % 4])
                    _add_hill_dresser_and_bed(mb, x1 - 1.85, ym + 1.25, None, None, None, None, zf, math.pi, duvets[(i + 3) % 4])
                    _add_hill_hutch_desk(mb, cx + 2.20, ym + 1.80, zf, math.pi, include_chair=True)
    else:
        cy = 0.5 * (y0 + y1)
        n_rooms = max(2, int((x1 - x0 - 2.0) // 4.8))
        step = (x1 - x0 - 1.2) / n_rooms
        for i in range(n_rooms):
            xa = x0 + 0.6 + i * step
            xb = xa + step
            if i > 0:
                mb.box(xa - 0.06, xa + 0.06, y0 + 0.40, cy - 1.20, z0 + 0.042, zt, "int_wall")
                mb.box(xa - 0.06, xa + 0.06, cy + 1.20, y1 - 0.40, z0 + 0.042, zt, "int_wall")
            for wy in (cy - 1.15, cy + 1.15):
                mb.box(xa + 0.08, xa + step - 1.25, wy - 0.06, wy + 0.06, z0 + 0.042, zt, "int_wall")
                mb.box(xa + step - 1.25, xb - 0.08, wy - 0.06, wy + 0.06, z0 + 2.22, zt, "int_wall")
                if close_doors:
                    mb.box(xa + step - 1.24, xb - 0.09, wy - 0.03, wy + 0.03, z0 + 0.046, z0 + 2.214, "oak_wood")
            if detailed:
                mb.box(xa + 0.08, xb - 0.08, y0 + 0.44, cy - 1.24, z0 + 0.048, z0 + 0.062, "carpet_dorm")
                mb.box(xa + 0.08, xb - 0.08, cy + 1.24, y1 - 0.44, z0 + 0.048, z0 + 0.062, "carpet_dorm")
                xm = 0.5 * (xa + xb)
                zf = z0 + 0.066
                # South & North EW suites fully furnished for plan_02!
                _add_hill_dresser_and_bed(mb, xm - 1.25, y0 + 1.85, None, None, None, None, zf, math.radians(90.0), duvets[i % 4])
                _add_hill_dresser_and_bed(mb, xm + 1.25, y0 + 1.85, None, None, None, None, zf, math.radians(90.0), duvets[(i + 1) % 4])
                _add_hill_hutch_desk(mb, xm - 1.50, cy - 2.15, zf, math.radians(-90.0), include_chair=True)
                _add_hill_dresser_and_bed(mb, xm - 1.25, y1 - 1.85, None, None, None, None, zf, math.radians(-90.0), duvets[(i + 2) % 4])
                _add_hill_dresser_and_bed(mb, xm + 1.25, y1 - 1.85, None, None, None, None, zf, math.radians(-90.0), duvets[(i + 3) % 4])
                _add_hill_hutch_desk(mb, xm + 1.50, cy + 2.15, zf, math.radians(90.0), include_chair=True)


def _build_corner_core_opaque(mb, x0, x1, y0, y1, z0, z1, furnish_2f=False):
    """Opaque central elevator core & lounge partitions on 2F-8F (blocks 100% of straight-through sky!)."""
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    zt = z1 - 0.184
    # Solid opaque elevator core box inside corner (blocks every diagonal/straight window sightline!)
    mb.box(cx - 2.8, cx + 2.8, cy - 2.2, cy + 1.2, z0 + 0.044, zt, "int_wall")
    for ex in (cx - 1.4, cx + 1.4):
        mb.box(ex - 0.56, ex + 0.56, cy + 1.205, cy + 1.245, z0 + 0.046, z0 + 2.20, "stainless")
    if furnish_2f:
        zf = z0 + 0.048
        # 2F Floor Study Lounge sofas, coffee table, study table & 2F Community Kitchenette!
        mb.box(x0 + 0.8, cx - 3.2, y0 + 0.8, y1 - 0.8, zf, zf + 0.014, "carpet_datamine")
        add_plush_sofa(mb, x0 + 2.2, cy - 1.8, zf + 0.016, 0.0, 2.0, "upholstery_navy", "walnut_wood")
        add_plush_sofa(mb, x0 + 2.2, cy + 1.8, zf + 0.016, math.pi, 2.0, "upholstery_gold", "walnut_wood")
        mb.box(x0 + 1.6, x0 + 2.8, cy - 0.45, cy + 0.45, zf + 0.016, zf + 0.44, "oak_wood")
        # 2F Kitchenette counter & fridge cleanly separated on East side of core (0 SAT!)
        mb.box(cx + 3.2, x1 - 0.8, y0 + 0.8, y0 + 5.2, zf, zf + 0.014, "bath_tile")
        add_recessed_sink_vanity(mb, cx + 4.30, y0 + 1.35, zf + 0.018, 0.0, width=1.80, bowls=1)
        mb.box(x1 - 1.75, x1 - 0.88, y0 + 1.0, y0 + 1.9, zf + 0.018, zf + 2.02, "stainless")


def build_interior_towers(mb, collection, root_obj):
    """Build complete interiors for BOTH NW & SE 8-Story L-Towers (1F-8F)."""
    # === 1. STRUCTURAL FLOOR SLABS & CEILINGS ACROSS ALL 8 FLOORS ===
    for blk in [
        (-1130.06, -1115.52, -65.23, -50.46), (-1130.06, -1115.52, -50.45, -22.78),
        (-1158.56, -1130.07, -65.23, -50.46), (-1089.53, -1075.31, -105.85, -91.30),
        (-1089.53, -1075.31, -134.11, -105.86), (-1075.30, -1046.80, -105.85, -91.30),
    ]:
        _build_tower_structural_slabs(mb, *blk)

    # === 2. 1F NW WEST WING: FIREPLACE LIVING ROOM & BILLIARDS REC LOUNGE ===
    mb.box(-1158.0, -1130.6, -64.8, -50.9, 0.048, 0.066, "oak_floor", uv_scale=0.35)
    # Continuous walnut baseboards along North & South walls
    mb.box(-1158.0, -1130.6, -64.82, -64.76, 0.068, 0.22, "walnut_wood")
    mb.box(-1158.0, -1130.6, -50.94, -50.88, 0.068, 0.22, "walnut_wood")
    mb.box(-1144.8, -1134.5, -61.8, -54.0, 0.070, 0.082, "carpet_datamine")
    # Textured Limestone Ashlar Fireplace Hearth, Chimney Breast, Charred Oak Logs, Grate & Spark Screen!
    mb.box(-1146.2, -1145.0, -60.2, -55.6, 0.070, 0.42, "limestone_hearth")
    mb.box(-1146.2, -1145.4, -59.8, -56.0, 0.424, 3.66, "limestone_hearth")
    mb.box(-1145.4, -1145.18, -59.0, -56.8, 0.424, 1.34, "ebony_piano")
    # Wrought-iron fireplace grate + glowing ember bed + 3 crossed cylindrical charred oak logs!
    mb.box(-1145.14, -1144.78, -58.55, -57.25, 0.424, 0.49, "fireplace_glow")
    for gy in (-58.45, -58.10, -57.70, -57.35):
        mb.box(-1145.12, -1144.76, gy - 0.018, gy + 0.018, 0.494, 0.56, "bronze_metal")
    mb.cyl_axis((-1145.05, -58.45, 0.61), (-1144.95, -57.35, 0.61), 0.068, 0.062, 10, "charred_log")
    mb.cyl_axis((-1144.92, -58.35, 0.66), (-1145.08, -57.45, 0.74), 0.060, 0.055, 10, "charred_log")
    mb.cyl_axis((-1145.02, -57.50, 0.62), (-1144.86, -58.25, 0.76), 0.056, 0.050, 10, "charred_log")
    # Subtle wrought-iron fireplace spark screen frame
    mb.box(-1144.72, -1144.68, -58.95, -56.85, 1.24, 1.28, "bronze_metal")
    mb.box(-1144.72, -1144.68, -58.95, -58.90, 0.424, 1.24, "bronze_metal")
    mb.box(-1144.72, -1144.68, -56.90, -56.85, 0.424, 1.24, "bronze_metal")
    mb.box(-1146.25, -1144.92, -60.0, -55.8, 1.48, 1.62, "walnut_wood")
    mb.quad_uv((-1145.38, -58.65, 1.78), (-1145.38, -57.15, 1.78),
               (-1145.38, -57.15, 3.38), (-1145.38, -58.65, 3.38), "tex_campus_art")
    # Built-in Stocked Oak Bookshelves flanking both sides of the Limestone Fireplace!
    for by0, by1 in ((-63.0, -60.4), (-55.4, -52.8)):
        mb.box(-1146.15, -1145.45, by0, by1, 0.070, 2.35, "oak_wood")
        for sz in (0.65, 1.20, 1.75):
            mb.box(-1145.44, -1145.22, by0 + 0.12, by1 - 0.12, sz, sz + 0.04, "oak_wood")
            for bi, bmat in enumerate(("upholstery_navy", "upholstery_gold", "upholstery_crimson", "upholstery_teal")):
                mb.box(-1145.40, -1145.26, by0 + 0.28 + bi * 0.48, by0 + 0.56 + bi * 0.48, sz + 0.044, sz + 0.34, bmat)
    # Beveled Plush Sofas w/ Throw Pillows + Walnut End Tables w/ Brass Lamps + Legged Coffee Table
    add_plush_sofa(mb, -1138.8, -57.9, 0.084, math.radians(90.0), 2.40, "upholstery_navy", "walnut_wood")
    add_plush_sofa(mb, -1141.6, -54.8, 0.084, math.radians(180.0), 2.10, "upholstery_gold", "walnut_wood")
    add_plush_sofa(mb, -1141.6, -61.0, 0.084, 0.0, 2.10, "upholstery_crimson", "walnut_wood")
    for et_y in (-59.5, -56.3):
        mb.cyl(-1138.8, et_y, 0.084, 0.62, 0.032, 0.028, 10, "bronze_metal")
        mb.cyl(-1138.8, et_y, 0.624, 0.66, 0.28, 0.28, 14, "walnut_wood")
        mb.cyl(-1138.8, et_y, 0.664, 0.94, 0.04, 0.03, 10, "purdue_gold")
        mb.cyl(-1138.8, et_y, 0.944, 1.20, 0.16, 0.12, 14, "light_fixture")
    for lx in (-1142.20, -1141.00):
        for ly in (-58.65, -57.15):
            mb.cyl(lx, ly, 0.084, 0.42, 0.025, 0.020, 8, "bronze_metal")
    mb.box(-1142.22, -1140.98, -58.68, -57.12, 0.16, 0.20, "oak_wood")
    mb.box(-1142.30, -1140.90, -58.78, -57.02, 0.424, 0.47, "oak_wood")
    mb.box(-1141.90, -1141.45, -58.25, -57.85, 0.474, 0.51, "upholstery_navy")
    mb.box(-1141.86, -1141.50, -58.20, -57.90, 0.514, 0.54, "upholstery_gold")
    for lx in (-1137.0, -1142.0, -1148.0, -1154.0):
        for ly in (-61.5, -54.5):
            mb.cyl(lx, ly, 3.63, 3.666, 0.16, 0.16, 12, "light_fixture")

    # Championship Billiards Rec Zone (16-SEG SPHERICAL BALLS + PING-PONG TABLE + PUB STOOLS + ART!)
    mb.box(-1155.2, -1149.2, -60.2, -55.6, 0.070, 0.080, "carpet_datamine")
    mb.box(-1153.6, -1150.8, -58.7, -57.1, 0.72, 0.84, "walnut_wood")
    mb.box(-1153.45, -1150.95, -58.55, -57.25, 0.844, 0.87, "billiards_felt")
    for px in (-1153.44, -1152.20, -1150.96):
        for py in (-58.54, -57.26):
            mb.cyl(px, py, 0.872, 0.885, 0.065, 0.065, 10, "ebony_piano")
    # TRUE 16-segment 3D Spherical Billiard Balls (r=0.032m) racked in triangle + white cue ball!
    ball_spots = [
        (-1152.85, -57.90, "porcelain_white"),
        (-1151.72, -57.90, "upholstery_gold"),
        (-1151.64, -57.85, "upholstery_crimson"), (-1151.64, -57.95, "upholstery_navy"),
        (-1151.56, -57.80, "upholstery_teal"), (-1151.56, -57.90, "ebony_piano"), (-1151.56, -58.00, "upholstery_gold"),
        (-1151.48, -57.75, "upholstery_crimson"), (-1151.48, -57.85, "upholstery_navy"),
        (-1151.48, -57.95, "upholstery_teal"), (-1151.48, -58.05, "upholstery_crimson"),
    ]
    for bx, by, bmat in ball_spots:
        mb.sphere(bx, by, 0.903, 0.032, segs=16, rings=10, mat=bmat)
    # Pool cue resting neatly along the billiards rail
    mb.cyl_axis((-1153.30, -57.18, 0.885), (-1151.85, -57.18, 0.885), 0.015, 0.008, 8, "oak_wood")
    for lx in (-1153.35, -1151.05):
        for ly in (-58.50, -57.30):
            mb.cyl(lx, ly, 0.082, 0.718, 0.065, 0.055, 10, "walnut_wood")
    mb.box(-1153.0, -1151.4, -58.05, -57.75, 2.55, 2.75, "purdue_gold")
    mb.box(-1152.9, -1151.5, -58.00, -57.80, 2.52, 2.548, "light_fixture")
    for rx in (-1152.80, -1151.60):
        mb.cyl(rx, -57.90, 2.754, 3.666, 0.020, 0.020, 8, "bronze_metal")
    # Regulation Ping-Pong Table w/ thin net & paddles (X=-1155.2..-1152.4, Y=-63.2..-61.6)
    mb.box(-1155.2, -1152.4, -63.2, -61.6, 0.74, 0.78, "pingpong_blue")
    mb.box(-1155.15, -1152.45, -62.42, -62.38, 0.782, 0.788, "bed_linen")
    mb.box(-1153.82, -1153.78, -63.26, -61.54, 0.782, 0.94, "bronze_metal")
    for lx in (-1154.9, -1152.7):
        for ly in (-63.0, -61.8):
            mb.cyl(lx, ly, 0.070, 0.738, 0.022, 0.022, 8, "bronze_metal")
    # Pub High-Top Table w/ 2 footed barstools (X=-1149.2, Y=-61.8)
    mb.cyl(-1149.2, -61.8, 0.070, 0.10, 0.28, 0.26, 14, "bronze_metal")
    mb.cyl(-1149.2, -61.8, 0.104, 1.02, 0.042, 0.042, 10, "bronze_metal")
    mb.cyl(-1149.2, -61.8, 1.024, 1.06, 0.45, 0.45, 18, "oak_wood")
    for sx in (-1149.95, -1148.45):
        mb.cyl(sx, -61.8, 0.070, 0.74, 0.025, 0.025, 8, "bronze_metal")
        mb.cyl(sx, -61.8, 0.070, 0.095, 0.20, 0.18, 12, "bronze_metal")
        mb.cyl(sx, -61.8, 0.744, 0.80, 0.18, 0.18, 14, "upholstery_crimson")
    # Walnut wall cue rack + Framed Purdue Campus Art on West wall (X=-1158.1)
    mb.box(-1158.14, -1158.04, -59.2, -56.6, 0.65, 2.15, "walnut_wood")
    for cy_c in (-58.8, -58.2, -57.6, -57.0):
        mb.cyl(-1157.98, cy_c, 0.70, 2.08, 0.016, 0.010, 8, "oak_wood")
    mb.quad_uv((-1158.02, -62.2, 1.15), (-1158.02, -60.4, 1.15),
               (-1158.02, -60.4, 3.10), (-1158.02, -62.2, 3.10), "tex_campus_art")
    add_invisible_area_light("Light_NW_LivingRoom", collection, root_obj,
                             (-1141.2, -57.9, 3.45), (0.0, 0.0, 0.0), 5.0, 4.5, 1700.0)
    add_invisible_area_light("Light_NW_RecBilliards", collection, root_obj,
                             (-1152.2, -57.9, 3.45), (0.0, 0.0, 0.0), 4.8, 4.8, 1650.0)

    # === 3. 1F NW CORNER ELEVATOR LOBBY, COMMUNITY KITCHENETTE & SE TOWER COMMONS ===
    mb.box(-1126.8, -1120.2, -60.8, -58.6, 0.048, 3.66, "int_wall")
    for ex in (-1125.0, -1122.0):
        mb.box(ex - 0.65, ex + 0.65, -58.60, -58.52, 0.048, 2.28, "walnut_wood")
        mb.box(ex - 0.56, ex - 0.02, -58.51, -58.47, 0.048, 2.20, "stainless")
        mb.box(ex + 0.02, ex + 0.56, -58.51, -58.47, 0.048, 2.20, "stainless")
    add_invisible_area_light("Light_NW_ElevLobby", collection, root_obj,
                             (-1123.5, -55.0, 3.45), (0.0, 0.0, 0.0), 3.6, 3.6, 1150.0)
    # 1F NW Community Kitchenette + Furnished 1F NW North Wing Study Suites (no empty bays in plan_01!)
    mb.box(-1129.6, -1123.5, -49.5, -42.5, 0.048, 0.064, "bath_tile")
    mb.box(-1129.6, -1123.5, -42.62, -42.48, 0.066, 3.66, "int_wall")
    add_recessed_sink_vanity(mb, -1126.8, -42.95, 0.066, math.radians(180.0), width=2.40, bowls=1)
    mb.box(-1128.4, -1125.2, -43.15, -42.65, 1.55, 2.38, "oak_wood")
    mb.box(-1128.4, -1125.2, -42.64, -42.625, 0.94, 1.54, "subway_tile")
    mb.box(-1125.0, -1124.0, -43.45, -42.66, 0.066, 2.05, "stainless")
    add_invisible_area_light("Light_NW_Kitchenette", collection, root_obj,
                             (-1126.5, -46.0, 3.45), (0.0, 0.0, 0.0), 3.4, 3.4, 1150.0)

    # 1F SE Tower Seminar Commons, Data Mine Study Rooms & Lounge (fully populated in plan_01!)
    mb.box(-1089.0, -1075.8, -133.5, -106.2, 0.048, 0.064, "carpet_datamine")
    for sy in (-129.0, -121.0, -113.0):
        mb.box(-1085.0, -1080.0, sy - 0.7, sy + 0.7, 0.72, 0.77, "oak_wood")
        for lx in (-1084.6, -1080.4):
            for ly in (sy - 0.5, sy + 0.5):
                mb.cyl(lx, ly, 0.066, 0.718, 0.03, 0.03, 8, "bronze_metal")
            add_curved_chair(mb, lx, sy - 1.05, 0.066, 0.0, "upholstery_navy", "oak_wood")
            add_curved_chair(mb, lx, sy + 1.05, 0.066, math.pi, "upholstery_navy", "oak_wood")
    mb.box(-1074.8, -1047.2, -105.4, -91.8, 0.048, 0.064, "oak_floor", uv_scale=0.35)
    for sx in (-1069.0, -1061.0, -1053.0):
        add_plush_sofa(mb, sx, -96.5, 0.066, math.pi, 2.1, "upholstery_navy", "walnut_wood")
        add_plush_sofa(mb, sx, -100.8, 0.066, 0.0, 2.1, "upholstery_gold", "walnut_wood")
        mb.box(sx - 0.7, sx + 0.7, -99.1, -98.2, 0.066, 0.45, "oak_wood")
    mb.box(-1085.5, -1079.0, -99.8, -97.8, 0.048, 3.66, "int_wall")
    for ex in (-1083.8, -1080.8):
        mb.box(ex - 0.56, ex + 0.56, -97.78, -97.74, 0.048, 2.20, "stainless")

    # === 4. ALL UPPER FLOORS (2F-8F): COMPLETE FURNISHED 2F + OPAQUE 3F-8F CORES & CLOSED DOORS ===
    z2 = H_F1  # 3.85m
    z3 = H_F1 + H_FLOOR  # 6.95m
    for fl in range(1, NUM_FLOORS):
        zf = H_F1 + (fl - 1) * H_FLOOR
        zt = zf + H_FLOOR
        det = (fl == 1)
        cd = (fl >= 2)  # close doors on 3F-8F -> ZERO see-through blue sky anywhere!
        _build_residential_floor_partitions(mb, -1130.06, -1115.52, -50.45, -22.78, "NS", zf, zt, detailed=det, close_doors=cd)
        _build_residential_floor_partitions(mb, -1158.56, -1130.07, -65.23, -50.46, "EW", zf, zt, detailed=det, close_doors=cd)
        _build_residential_floor_partitions(mb, -1089.53, -1075.31, -134.11, -105.86, "NS", zf, zt, detailed=det, close_doors=cd)
        _build_residential_floor_partitions(mb, -1075.30, -1046.80, -105.85, -91.30, "EW", zf, zt, detailed=det, close_doors=cd)
        # Opaque corner cores (furnished lounge + kitchenette + elevators on 2F!)
        _build_corner_core_opaque(mb, -1130.06, -1115.52, -65.23, -50.46, zf, zt, furnish_2f=det)
        _build_corner_core_opaque(mb, -1089.53, -1075.31, -105.85, -91.30, zf, zt, furnish_2f=det)

    # === 5. 2F SHOWCASE SUITE 210A/B & WATER-TIGHT 4-WALL TILED SUITE BATHROOM ===
    # Seal 2F ceiling & floor bridge across NW Corner Core <-> North Wing junction (Y=-50.82..-50.08 -> ZERO ceiling gap in int_13!)
    mb.box(-1129.68, -1115.90, -50.82, -50.08, z3 - 0.18, z3 - 0.04, "ceiling_white")
    mb.box(-1129.68, -1115.90, -50.82, -50.08, z2 - 0.036, z2 + 0.04, "carpet_corridor")
    mb.box(-1129.66, -1123.98, -50.42, -50.28, z2 + 0.056, z3 - 0.188, "int_wall")
    mb.box(-1121.55, -1115.90, -50.42, -50.28, z2 + 0.056, z3 - 0.188, "int_wall")
    zf2 = z2 + 0.066
    # Showcase Suite 210A: dressers cleanly clear of hutch desks & Y=-44.56 partition -> 0 SAT!
    _add_hill_dresser_and_bed(mb, -1128.4, -48.9, -1124.8, -49.70, -1129.1, -47.65, zf2, 0.0, "upholstery_navy")
    _add_hill_dresser_and_bed(mb, -1128.4, -45.6, -1124.8, -45.10, -1129.1, -46.85, zf2, 0.0, "upholstery_gold")
    _add_hill_hutch_desk(mb, -1126.4, -49.70, zf2, 0.0)
    _add_hill_hutch_desk(mb, -1126.4, -45.10, zf2, math.pi)
    # Forward-reading Purdue poster on South wall (facing +Y: viewer-LEFT is +X=-1127.4, viewer-RIGHT is -X=-1128.4!)
    mb.quad_uv((-1127.4, -50.26, z2 + 1.25), (-1128.4, -50.26, z2 + 1.25),
               (-1128.4, -50.26, z2 + 2.45), (-1127.4, -50.26, z2 + 2.45), "tex_campus_art")
    # Individual crisp window mini-blind valances cleanly over each portrait window (not over solid brick pier!)
    for wy0, wy1 in ((-49.62, -48.72), (-48.36, -47.46)):
        mb.box(-1129.68, -1129.62, wy0, wy1, z3 - 0.56, z3 - 0.36, "bed_linen")
    mb.cyl(-1126.8, -47.2, z3 - 0.27, z3 - 0.184, 0.26, 0.28, 16, "bronze_metal")
    mb.cyl(-1126.8, -47.2, z3 - 0.29, z3 - 0.268, 0.24, 0.24, 16, "light_fixture")
    # Suite 210B (East side across corridor — nightstands cleanly spaced 0.80m apart -> 0 SAT!)
    _add_hill_dresser_and_bed(mb, -1117.3, -48.6, -1119.2, -49.2, -1116.7, -47.65, zf2, math.pi, "upholstery_navy")
    _add_hill_dresser_and_bed(mb, -1117.3, -45.8, -1119.2, -45.2, -1116.7, -46.85, zf2, math.pi, "upholstery_crimson")
    _add_hill_hutch_desk(mb, -1120.5, -48.9, zf2, 0.0)
    _add_hill_hutch_desk(mb, -1120.5, -45.5, zf2, math.pi)
    mb.quad_uv((-1123.92, -46.2, z2 + 1.42), (-1123.92, -45.6, z2 + 1.42),
               (-1123.92, -45.6, z2 + 1.72), (-1123.92, -46.2, z2 + 1.72), "tex_suite_plaque")

    # Shared Connecting Suite Bathroom (X[-1129.6, -1124.0], Y[-44.3, -39.9], 4-wall tile + SHOWER ALCOVE!)
    # Close rear North partition wall cleanly to ceiling (ZERO mirror-reflected gap in int_14!)
    mb.box(-1129.66, -1123.98, -39.98, -39.84, z2 + 0.044, z3 - 0.182, "int_wall")
    mb.box(-1129.62, -1124.02, -44.30, -39.99, z2 + 0.048, z2 + 0.064, "bath_tile", uv_scale=0.65)
    # 4-Wall Subway Tile Wainscot (South vanity wall, North shower/toilet wall, East wall & West below window!)
    mb.box(-1129.60, -1124.04, -44.29, -44.23, z2 + 0.066, z2 + 2.20, "subway_tile")
    mb.box(-1129.60, -1124.04, -40.06, -40.00, z2 + 0.066, z2 + 2.25, "subway_tile")
    mb.box(-1124.10, -1124.04, -44.22, -40.06, z2 + 0.066, z2 + 2.25, "subway_tile")
    mb.box(-1129.64, -1129.58, -44.22, -40.06, z2 + 0.066, z2 + 0.86, "subway_tile")
    # Grounded 2-bowl Granite Vanity w/ chrome soap pumps + Bronze-Framed Mirror + Linear LED Vanity Light Bar!
    add_recessed_sink_vanity(mb, -1126.6, -43.88, z2 + 0.066, 0.0, width=1.85, bowls=2)
    mb.box(-1127.60, -1125.60, -44.22, -44.18, z2 + 1.12, z2 + 2.12, "bronze_metal")
    mb.box(-1127.54, -1125.66, -44.178, -44.15, z2 + 1.17, z2 + 2.07, "mirror_glass")
    mb.box(-1127.35, -1125.85, -44.20, -44.08, z2 + 2.18, z2 + 2.28, "light_fixture")
    # Chrome Wall Towel Bar w/ Folded Purdue Navy Bath Towel on left of vanity
    mb.cyl_axis((-1129.20, -44.14, z2 + 1.32), (-1128.45, -44.14, z2 + 1.32), 0.014, 0.014, 8, "stainless")
    mb.box(-1129.08, -1128.58, -44.16, -44.10, z2 + 0.78, z2 + 1.33, "upholstery_navy")
    # Sculpted Grounded Porcelain Toilet prominently framed in int_14 left of shower divider!
    add_grounded_toilet(mb, -1128.0, -40.60, z2 + 0.066, 0.0)
    # 3-Wall Subway-Tiled Walk-In Shower Alcove (X=-1126.3..-1124.1, Y=-41.6..-40.06) w/ chrome showerhead & glass door!
    mb.box(-1126.35, -1126.22, -41.65, -40.06, z2 + 0.066, z2 + 2.25, "subway_tile")  # shower divider wall
    mb.box(-1126.20, -1124.10, -41.62, -40.08, z2 + 0.066, z2 + 0.16, "porcelain_white")  # shower curb & pan
    mb.cyl(-1125.15, -40.85, z2 + 0.162, z2 + 0.172, 0.045, 0.045, 10, "stainless")  # chrome shower drain
    # Chrome shower mixer valve, riser & showerhead on East tiled wall
    mb.cyl_axis((-1124.12, -40.85, z2 + 1.15), (-1124.22, -40.85, z2 + 1.15), 0.065, 0.055, 12, "stainless")
    mb.cyl_axis((-1124.12, -40.85, z2 + 2.02), (-1124.38, -40.85, z2 + 1.94), 0.016, 0.016, 8, "stainless")
    mb.cyl(-1124.42, -40.85, z2 + 1.88, z2 + 1.94, 0.075, 0.032, 12, "stainless")
    # Framed glass shower door along Y=-41.62
    mb.box(-1126.20, -1124.12, -41.64, -41.58, z2 + 2.08, z2 + 2.14, "stainless")
    mb.glass_sheet((-1126.18, -41.61, z2 + 0.164), (-1124.14, -41.61, z2 + 0.164),
                   (-1124.14, -41.61, z2 + 2.075), (-1126.18, -41.61, z2 + 2.075), "glass_arch")
    mb.cyl(-1126.8, -42.1, z3 - 0.21, z3 - 0.184, 0.18, 0.18, 12, "light_fixture")

    # Invisible interior lights for Showcase 2F Suite 210A, 210B, Suite Bathroom, Corridor & Upper Floors
    add_invisible_area_light("Light_Suite_210A", collection, root_obj,
                             (-1126.8, -47.2, z3 - 0.32), (0.0, 0.0, 0.0), 3.6, 3.6, 1250.0)
    add_invisible_area_light("Light_Suite_210B", collection, root_obj,
                             (-1118.7, -47.2, z3 - 0.32), (0.0, 0.0, 0.0), 3.6, 3.6, 1150.0)
    add_invisible_area_light("Light_Suite_210Bath", collection, root_obj,
                             (-1126.8, -42.1, z3 - 0.32), (0.0, 0.0, 0.0), 2.8, 2.8, 1050.0)
    add_invisible_area_light("Light_2F_Corridor", collection, root_obj,
                             (-1122.8, -44.0, z3 - 0.32), (0.0, 0.0, 0.0), 1.8, 8.0, 1100.0)
    for fl in (2, 4, 6):
        zf = H_F1 + fl * H_FLOOR - 0.35
        add_invisible_area_light(f"Light_NW_F{fl+1}", collection, root_obj,
                                 (-1122.8, -36.5, zf), (0.0, 0.0, 0.0), 8.0, 16.0, 2200.0)
        add_invisible_area_light(f"Light_SE_F{fl+1}", collection, root_obj,
                                 (-1082.4, -120.0, zf), (0.0, 0.0, 0.0), 8.0, 16.0, 2200.0)
