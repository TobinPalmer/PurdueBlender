"""Interior builder for Hillenbrand Hall (R185) Twin 8-Story L-Towers (NW & SE Towers, 1F-8F):
- 1F Community Living Room w/ Limestone Fireplace & Billiards Rec Lounge
- 1F Elevator Lobbies, Community Kitchenette & SE Data Mine Seminar Commons
- 2F Showcase Suite-Style Double Rooms (official Purdue Hillenbrand oak hutch desks, 3-drawer dressers,
  nightstands & loft beds) + Connecting Shared Suite Bathroom
- 3F-8F Partitioned Residential Suites & Corridors across both towers (0 raw brick indoors!)."""
import math
from hill_core import (
    H_F1, H_FLOOR, NUM_FLOORS,
    add_curved_chair, add_plush_sofa, add_recessed_sink_vanity,
    add_grounded_toilet, add_invisible_area_light,
)


def _add_hill_hutch_desk(mb, cx, cy, z0, yaw_rad):
    """Official Purdue Hillenbrand oak hutch desk (49\"W x 66\"H = 1.24 x 1.68m) w/ corkboard & laptop."""
    ca, sa = math.cos(yaw_rad), math.sin(yaw_rad)

    def pt(lx, ly):
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)

    # Left & right drawer pedestals (0.0 -> 0.74m) + desktop (0.744 -> 0.78m)
    for side in (-1.0, 1.0):
        px, py = pt(side * 0.44, 0.0)
        mb.obox(px, py, z0 + 0.37, 0.34, 0.62, 0.74, yaw_rad, "oak_wood")
    mb.obox(cx, cy, z0 + 0.762, 1.24, 0.66, 0.036, yaw_rad, "oak_wood")
    # Upper hutch sides, top shelf & corkboard back panel (non-overlapping 8mm clearances!)
    for side in (-1.0, 1.0):
        hx, hy = pt(side * 0.56, -0.17)
        mb.obox(hx, hy, z0 + 1.21, 0.036, 0.28, 0.84, yaw_rad, "oak_wood")
    tx, ty = pt(0.0, -0.17)
    mb.obox(tx, ty, z0 + 1.662, 1.22, 0.32, 0.036, yaw_rad, "oak_wood")
    sx, sy = pt(0.0, -0.17)
    mb.obox(sx, sy, z0 + 1.32, 1.08, 0.26, 0.032, yaw_rad, "oak_wood")
    cbx, cby = pt(0.0, -0.30)
    mb.obox(cbx, cby, z0 + 1.05, 1.08, 0.026, 0.48, yaw_rad, "corkboard")
    # Open laptop with glowing Data Mine screen on desktop
    lx, ly = pt(-0.08, 0.04)
    mb.obox(lx, ly, z0 + 0.795, 0.36, 0.24, 0.018, yaw_rad, "bronze_metal")
    scx, scy = pt(-0.08, -0.07)
    mb.obox(scx, scy, z0 + 0.915, 0.36, 0.018, 0.23, yaw_rad, "bronze_metal")
    # Blue-upholstered oak dorm chair
    chx, chy = pt(0.0, 0.56)
    add_curved_chair(mb, chx, chy, z0, yaw_rad + math.pi, "upholstery_navy", "oak_wood")


def _add_hill_dresser_and_bed(mb, bed_cx, bed_cy, dr_cx, dr_cy, ns_cx, ns_cy, z0, yaw_rad, duvet_mat="upholstery_navy"):
    """Official Purdue Hillenbrand oak bed, 3-drawer oak dresser (40\"x30.25\") & nightstand cube."""
    ca, sa = math.cos(yaw_rad), math.sin(yaw_rad)

    def pt(bx, by, lx, ly):
        return (bx + lx * ca - ly * sa, by + lx * sa + ly * ca)

    # Oak loftable bed frame (2.04m L x 0.98m W), headboard/footboard, mattress, duvet & pillow
    for side in (-1.0, 1.0):
        px, py = pt(bed_cx, bed_cy, side * 1.00, 0.0)
        mb.obox(px, py, z0 + 0.52, 0.05, 0.98, 1.04, yaw_rad, "oak_wood")
    mb.obox(bed_cx, bed_cy, z0 + 0.36, 1.92, 0.92, 0.09, yaw_rad, "oak_wood")
    mb.obox(bed_cx, bed_cy, z0 + 0.51, 1.90, 0.90, 0.18, yaw_rad, "bed_linen")
    dx, dy = pt(bed_cx, bed_cy, 0.25, 0.0)
    mb.obox(dx, dy, z0 + 0.628, 1.36, 0.92, 0.038, yaw_rad, duvet_mat)
    plx, ply = pt(bed_cx, bed_cy, -0.71, 0.0)
    mb.obox(plx, ply, z0 + 0.660, 0.36, 0.64, 0.10, yaw_rad, "bed_linen")

    # 3-Drawer Oak Dresser (1.02 x 0.59 x 0.77m) w/ articulated drawer fronts
    mb.obox(dr_cx, dr_cy, z0 + 0.385, 1.02, 0.56, 0.77, yaw_rad, "oak_wood")
    for di in range(3):
        dz = z0 + 0.15 + di * 0.23
        fx, fy = pt(dr_cx, dr_cy, 0.0, 0.295)
        mb.obox(fx, fy, dz, 0.94, 0.025, 0.19, yaw_rad, "walnut_wood")

    # Oak Nightstand / Computer Cube (0.69 x 0.52 x 0.76m)
    mb.obox(ns_cx, ns_cy, z0 + 0.38, 0.69, 0.52, 0.76, yaw_rad, "oak_wood")


def _build_tower_structural_slabs(mb, x0, x1, y0, y1):
    """Add clean interior floor slabs & acoustic ceiling soffits for all 8 floors inside exterior shell."""
    ix0, ix1, iy0, iy1 = x0 + 0.38, x1 - 0.38, y0 + 0.38, y1 - 0.38
    mb.box(ix0, ix1, iy0, iy1, 0.008, 0.044, "carpet_corridor")
    for fl in range(1, NUM_FLOORS):
        zf = H_F1 + (fl - 1) * H_FLOOR
        mb.box(ix0, ix1, iy0, iy1, zf - 0.18, zf - 0.04, "ceiling_white")
        mb.box(ix0, ix1, iy0, iy1, zf - 0.036, zf + 0.04, "carpet_corridor")
    # 8F top ceiling under roof deck
    z8 = H_F1 + (NUM_FLOORS - 1) * H_FLOOR
    mb.box(ix0, ix1, iy0, iy1, z8 - 0.36, z8 - 0.24, "ceiling_white")


def _build_residential_floor_partitions(mb, x0, x1, y0, y1, orient, z0, z1, detailed=False):
    """Partition a tower wing floor into a central corridor + flanking suite-style double rooms."""
    # orient='NS' (North/South wing: corridor runs along Y) or 'EW' (West/East wing: corridor runs along X)
    zt = z1 - 0.20
    if orient == "NS":
        cx = 0.5 * (x0 + x1)
        # Corridor walls at cx - 1.15 and cx + 1.15 with doorway breaks every 4.2m
        n_rooms = max(2, int((y1 - y0 - 2.0) // 4.8))
        step = (y1 - y0 - 1.2) / n_rooms
        for i in range(n_rooms):
            ya = y0 + 0.6 + i * step
            yb = ya + step
            # Cross-wall separating suites (kept clear of outer windows by starting 0.40m inside exterior walls)
            if i > 0:
                mb.box(x0 + 0.42, cx - 1.20, ya - 0.06, ya + 0.06, z0 + 0.042, zt, "int_wall")
                mb.box(cx + 1.20, x1 - 0.42, ya - 0.06, ya + 0.06, z0 + 0.042, zt, "int_wall")
            # Corridor side walls with 1.05m open doorway into each suite
            for wx in (cx - 1.15, cx + 1.15):
                mb.box(wx - 0.06, wx + 0.06, ya + 0.08, ya + step - 1.25, z0 + 0.042, zt, "int_wall")
                mb.box(wx - 0.06, wx + 0.06, ya + step - 1.25, yb - 0.08, z0 + 2.22, zt, "int_wall")
            if detailed:
                # Suite carpet overlays (skip bay i=1 West side in NW North Wing where Suite Bathroom tile sits!)
                if not (abs(x0 - (-1130.06)) < 0.1 and i == 1):
                    mb.box(x0 + 0.44, cx - 1.24, ya + 0.08, yb - 0.08, z0 + 0.048, z0 + 0.062, "carpet_dorm")
                mb.box(cx + 1.24, x1 - 0.44, ya + 0.08, yb - 0.08, z0 + 0.048, z0 + 0.062, "carpet_dorm")
    else:
        cy = 0.5 * (y0 + y1)
        n_rooms = max(2, int((x1 - x0 - 2.0) // 4.8))
        step = (x1 - x0 - 1.2) / n_rooms
        for i in range(n_rooms):
            xa = x0 + 0.6 + i * step
            xb = xa + step
            if i > 0:
                mb.box(xa - 0.06, xa + 0.06, y0 + 0.42, cy - 1.20, z0 + 0.042, zt, "int_wall")
                mb.box(xa - 0.06, xa + 0.06, cy + 1.20, y1 - 0.42, z0 + 0.042, zt, "int_wall")
            for wy in (cy - 1.15, cy + 1.15):
                mb.box(xa + 0.08, xa + step - 1.25, wy - 0.06, wy + 0.06, z0 + 0.042, zt, "int_wall")
                mb.box(xa + step - 1.25, xb - 0.08, wy - 0.06, wy + 0.06, z0 + 2.22, zt, "int_wall")


def build_interior_towers(mb, collection, root_obj):
    """Build complete interiors for BOTH NW & SE 8-Story L-Towers (1F-8F)."""
    # === 1. STRUCTURAL FLOOR SLABS & CEILINGS ACROSS ALL 8 FLOORS ===
    # NW Tower blocks
    _build_tower_structural_slabs(mb, -1130.06, -1115.52, -65.23, -50.46)
    _build_tower_structural_slabs(mb, -1130.06, -1115.52, -50.45, -22.78)
    _build_tower_structural_slabs(mb, -1158.56, -1130.07, -65.23, -50.46)
    # SE Tower blocks
    _build_tower_structural_slabs(mb, -1089.53, -1075.31, -105.85, -91.30)
    _build_tower_structural_slabs(mb, -1089.53, -1075.31, -134.11, -105.86)
    _build_tower_structural_slabs(mb, -1075.30, -1046.80, -105.85, -91.30)

    # === 2. 1F NW WEST WING: COMMUNITY LIVING ROOM w/ FIREPLACE & BILLIARDS REC LOUNGE ===
    # X in [-1158.0, -1130.5], Y in [-64.8, -50.9], Z in [0.04, 3.65]
    mb.box(-1157.8, -1130.8, -64.7, -51.0, 0.042, 0.06, "oak_wood")
    # Decorative area rug in fireplace lounge
    mb.box(-1144.8, -1134.5, -61.8, -54.0, 0.062, 0.074, "carpet_datamine")
    # Indiana Limestone Fireplace Hearth & Chimney Breast against West partition wall (X=-1145.6)
    mb.box(-1146.2, -1145.0, -60.2, -55.6, 0.062, 0.42, "limestone")  # raised hearth
    mb.box(-1146.2, -1145.4, -59.8, -56.0, 0.424, 3.62, "limestone")  # chimney breast
    mb.box(-1145.4, -1145.15, -59.0, -56.8, 0.424, 1.32, "ebony_piano")  # firebox recess backing
    mb.box(-1145.32, -1145.06, -58.6, -57.2, 0.45, 0.68, "fireplace_glow")  # warm hearth glow
    mb.box(-1146.25, -1144.95, -60.0, -55.8, 1.48, 1.62, "walnut_wood")  # walnut mantle shelf
    # Framed Campus Art Print above fireplace mantle
    mb.quad_uv((-1145.38, -58.65, 1.78), (-1145.38, -57.15, 1.78),
               (-1145.38, -57.15, 3.38), (-1145.38, -58.65, 3.38), "tex_campus_art")
    # Plush Beveled Sofas (solid full rear backs!) & Oak Coffee Table facing fireplace
    add_plush_sofa(mb, -1138.8, -57.9, 0.076, math.radians(90.0), 2.40, "upholstery_navy", "walnut_wood")
    add_plush_sofa(mb, -1141.6, -54.8, 0.076, math.radians(180.0), 2.10, "upholstery_gold", "walnut_wood")
    add_plush_sofa(mb, -1141.6, -61.0, 0.076, 0.0, 2.10, "upholstery_crimson", "walnut_wood")
    # Legged Oak Coffee Table (4 tapered bronze legs + lower shelf + tabletop books!) facing fireplace
    for lx in (-1142.20, -1141.00):
        for ly in (-58.65, -57.15):
            mb.cyl(lx, ly, 0.076, 0.42, 0.025, 0.020, 8, "bronze_metal")
    mb.box(-1142.22, -1140.98, -58.68, -57.12, 0.16, 0.20, "oak_wood")
    mb.box(-1142.30, -1140.90, -58.78, -57.02, 0.424, 0.47, "oak_wood")
    mb.box(-1141.90, -1141.45, -58.25, -57.85, 0.474, 0.51, "upholstery_navy")  # coffee-table book
    mb.box(-1141.86, -1141.50, -58.20, -57.90, 0.514, 0.54, "upholstery_gold")
    # Recessed LED ceiling downlights in Fireplace Living Room & Billiards Lounge
    for lx in (-1137.0, -1142.0, -1148.0, -1154.0):
        for ly in (-61.5, -54.5):
            mb.cyl(lx, ly, 3.63, 3.666, 0.16, 0.16, 12, "light_fixture")
    # Championship Billiards Table in West Rec Zone (X=-1152.2, Y=-57.9) w/ pockets, balls, cue rack & pendant rods!
    mb.box(-1153.6, -1150.8, -58.7, -57.1, 0.72, 0.84, "walnut_wood")
    mb.box(-1153.45, -1150.95, -58.55, -57.25, 0.844, 0.87, "billiards_felt")
    for px in (-1153.44, -1152.20, -1150.96):
        for py in (-58.54, -57.26):
            mb.cyl(px, py, 0.872, 0.885, 0.065, 0.065, 10, "ebony_piano")
    # Colorful billiard balls racked + cue ball
    for b_i, (bx, by, bmat) in enumerate([
        (-1152.80, -57.90, "porcelain_white"), (-1151.60, -57.90, "upholstery_gold"),
        (-1151.48, -57.82, "upholstery_crimson"), (-1151.48, -57.98, "upholstery_navy"),
        (-1151.36, -57.90, "ebony_piano"),
    ]):
        mb.cyl(bx, by, 0.872, 0.930, 0.032, 0.032, 10, bmat)
    for lx in (-1153.35, -1151.05):
        for ly in (-58.50, -57.30):
            mb.cyl(lx, ly, 0.062, 0.718, 0.065, 0.055, 10, "walnut_wood")
    # Overhead billiards bar pendant cleanly suspended on 2 dark-bronze ceiling rods!
    mb.box(-1153.0, -1151.4, -58.05, -57.75, 2.55, 2.75, "purdue_gold")
    mb.box(-1152.9, -1151.5, -58.00, -57.80, 2.52, 2.548, "light_fixture")
    for rx in (-1152.80, -1151.60):
        mb.cyl(rx, -57.90, 2.754, 3.666, 0.020, 0.020, 8, "bronze_metal")
    # Walnut wall cue rack with 4 oak pool cues + framed campus art on West wall (X=-1158.1)
    mb.box(-1158.14, -1158.04, -59.2, -56.6, 0.65, 2.15, "walnut_wood")
    for cy_c in (-58.8, -58.2, -57.6, -57.0):
        mb.cyl(-1157.98, cy_c, 0.70, 2.08, 0.016, 0.010, 8, "oak_wood")
    add_invisible_area_light("Light_NW_LivingRoom", collection, root_obj,
                             (-1141.2, -57.9, 3.45), (0.0, 0.0, 0.0), 5.0, 4.5, 1650.0)
    add_invisible_area_light("Light_NW_RecBilliards", collection, root_obj,
                             (-1152.2, -57.9, 3.45), (0.0, 0.0, 0.0), 4.5, 4.5, 1500.0)

    # === 3. 1F NW CORNER ELEVATOR LOBBY & FLOOR COMMUNITY KITCHENETTE ===
    # Dual brushed-stainless elevator doors inside NW Corner Core (X=-1126.0..-1121.0, Y=-58.5)
    mb.box(-1126.8, -1120.2, -60.8, -58.6, 0.042, 3.64, "int_wall")  # elevator shaft front wall
    for ex in (-1125.0, -1122.0):
        mb.box(ex - 0.65, ex + 0.65, -58.60, -58.52, 0.042, 2.28, "walnut_wood")
        mb.box(ex - 0.56, ex - 0.02, -58.51, -58.47, 0.042, 2.20, "stainless")
        mb.box(ex + 0.02, ex + 0.56, -58.51, -58.47, 0.042, 2.20, "stainless")
    add_invisible_area_light("Light_NW_ElevLobby", collection, root_obj,
                             (-1123.5, -55.0, 3.45), (0.0, 0.0, 0.0), 3.6, 3.6, 1100.0)

    # Community Kitchenette in NW North Wing 1F (X[-1129.6, -1123.5], Y[-49.5, -42.5])
    mb.box(-1129.6, -1123.5, -49.5, -42.5, 0.042, 0.06, "bath_tile")
    mb.box(-1129.6, -1123.5, -42.62, -42.48, 0.062, 3.64, "int_wall")
    # Shaker lower/upper oak cabinets + granite countertop w/ recessed sink + stainless double fridge
    add_recessed_sink_vanity(mb, -1126.8, -42.95, 0.062, math.radians(180.0), width=2.40, bowls=1)
    mb.box(-1128.4, -1125.2, -43.15, -42.65, 1.55, 2.38, "oak_wood")  # upper cabinets
    mb.box(-1128.4, -1125.2, -42.64, -42.625, 0.94, 1.54, "subway_tile")  # backsplash
    mb.box(-1125.0, -1124.0, -43.45, -42.66, 0.062, 2.05, "stainless")  # stainless fridge
    add_invisible_area_light("Light_NW_Kitchenette", collection, root_obj,
                             (-1126.5, -46.0, 3.45), (0.0, 0.0, 0.0), 3.4, 3.4, 1150.0)

    # === 3B. 1F SE TOWER: DATA MINE SEMINAR COMMONS, STUDY LOUNGE & ELEVATOR LOBBY ===
    # Furnish SE Tower 1F so plan_01 has ZERO empty wings!
    mb.box(-1089.0, -1075.8, -133.5, -106.2, 0.048, 0.062, "carpet_datamine")
    for sy in (-129.0, -121.0, -113.0):
        mb.box(-1085.0, -1080.0, sy - 0.7, sy + 0.7, 0.72, 0.77, "oak_wood")
        for lx in (-1084.6, -1080.4):
            for ly in (sy - 0.5, sy + 0.5):
                mb.cyl(lx, ly, 0.064, 0.718, 0.03, 0.03, 8, "bronze_metal")
            add_curved_chair(mb, lx, sy - 1.05, 0.064, 0.0, "upholstery_navy", "oak_wood")
            add_curved_chair(mb, lx, sy + 1.05, 0.064, math.pi, "upholstery_navy", "oak_wood")
    # SE East Wing 1F Lounge Sofas & Study Tables
    mb.box(-1074.8, -1047.2, -105.4, -91.8, 0.048, 0.062, "oak_wood")
    for sx in (-1069.0, -1061.0, -1053.0):
        add_plush_sofa(mb, sx, -96.5, 0.064, math.pi, 2.1, "upholstery_navy", "walnut_wood")
        add_plush_sofa(mb, sx, -100.8, 0.064, 0.0, 2.1, "upholstery_gold", "walnut_wood")
        mb.box(sx - 0.7, sx + 0.7, -99.1, -98.2, 0.064, 0.45, "oak_wood")
    # SE Corner Dual Elevator Lobby
    mb.box(-1085.5, -1079.0, -99.8, -97.8, 0.048, 3.64, "int_wall")
    for ex in (-1083.8, -1080.8):
        mb.box(ex - 0.56, ex + 0.56, -97.78, -97.74, 0.048, 2.20, "stainless")

    # === 4. 2F SHOWCASE SUITE-STYLE DOUBLE ROOMS + SHARED SUITE BATHROOM (NW NORTH WING 2F) ===
    z2 = H_F1  # 3.85m
    z3 = H_F1 + H_FLOOR  # 6.95m
    # Build full floor partitions on ALL upper residential floors (2F-8F) across BOTH towers!
    for fl in range(1, NUM_FLOORS):
        zf = H_F1 + (fl - 1) * H_FLOOR
        zt = zf + H_FLOOR
        det = (fl == 1)
        _build_residential_floor_partitions(mb, -1130.06, -1115.52, -50.45, -22.78, "NS", zf, zt, detailed=det)
        _build_residential_floor_partitions(mb, -1158.56, -1130.07, -65.23, -50.46, "EW", zf, zt, detailed=det)
        _build_residential_floor_partitions(mb, -1089.53, -1075.31, -134.11, -105.86, "NS", zf, zt, detailed=det)
        _build_residential_floor_partitions(mb, -1075.30, -1046.80, -105.85, -91.30, "EW", zf, zt, detailed=det)

    # Furnish Showcase Suite 210A & 210B + Close Y=-50.40 Wing End Wall separating Suites from NW Corner Core!
    mb.box(-1129.65, -1124.00, -50.42, -50.28, z2 + 0.046, z3 - 0.20, "int_wall")
    mb.box(-1121.55, -1115.90, -50.42, -50.28, z2 + 0.046, z3 - 0.20, "int_wall")
    zf2 = z2 + 0.064
    _add_hill_dresser_and_bed(mb, -1128.2, -48.6, -1126.4, -49.2, -1128.8, -47.4, zf2, 0.0, "upholstery_navy")
    _add_hill_dresser_and_bed(mb, -1128.2, -45.8, -1126.4, -45.2, -1128.8, -46.8, zf2, 0.0, "upholstery_gold")
    _add_hill_hutch_desk(mb, -1125.0, -48.9, zf2, 0.0)
    _add_hill_hutch_desk(mb, -1125.0, -45.5, zf2, math.pi)
    # Recessed LED ceiling downlight in Suite 210A & Suite Bathroom
    mb.cyl(-1126.8, -47.2, z3 - 0.21, z3 - 0.184, 0.16, 0.16, 12, "light_fixture")
    mb.cyl(-1126.8, -42.1, z3 - 0.21, z3 - 0.184, 0.16, 0.16, 12, "light_fixture")
    # Suite 210B (East side across corridor): mirrored complete double suite!
    _add_hill_dresser_and_bed(mb, -1117.3, -48.6, -1119.2, -49.2, -1116.7, -47.4, zf2, math.pi, "upholstery_navy")
    _add_hill_dresser_and_bed(mb, -1117.3, -45.8, -1119.2, -45.2, -1116.7, -46.8, zf2, math.pi, "upholstery_crimson")
    _add_hill_hutch_desk(mb, -1120.5, -48.9, zf2, 0.0)
    _add_hill_hutch_desk(mb, -1120.5, -45.5, zf2, math.pi)
    # Suite Door Plaque mounted in 2F corridor outside Suite 210A
    mb.quad_uv((-1123.92, -46.2, z2 + 1.42), (-1123.92, -45.6, z2 + 1.42),
               (-1123.92, -45.6, z2 + 1.72), (-1123.92, -46.2, z2 + 1.72), "tex_suite_plaque")

    # Shared Connecting Suite Bathroom (X[-1129.6, -1124.0], Y[-44.3, -40.0], Z=z2+0.048)
    mb.box(-1129.5, -1124.1, -44.2, -40.1, z2 + 0.048, z2 + 0.064, "bath_tile")
    mb.box(-1129.5, -1124.1, -44.28, -44.22, z2 + 0.062, z2 + 2.15, "subway_tile")
    add_recessed_sink_vanity(mb, -1126.6, -43.85, z2 + 0.064, 0.0, width=1.80, bowls=2)
    mb.box(-1127.55, -1125.65, -44.20, -44.16, z2 + 1.14, z2 + 2.10, "mirror_glass")
    add_grounded_toilet(mb, -1128.8, -41.0, z2 + 0.064, 0.0)
    # Tiled shower alcove with clear glass partition
    mb.box(-1126.2, -1124.2, -41.4, -40.2, z2 + 0.064, z2 + 0.16, "porcelain_white")
    mb.glass_sheet((-1126.2, -41.4, z2 + 0.16), (-1124.2, -41.4, z2 + 0.16),
                   (-1124.2, -41.4, z2 + 2.10), (-1126.2, -41.4, z2 + 2.10), "glass_arch")

    # Invisible interior lights for Showcase 2F Suite 210A, 210B, Suite Bathroom & Corridor
    add_invisible_area_light("Light_Suite_210A", collection, root_obj,
                             (-1126.8, -47.2, z3 - 0.30), (0.0, 0.0, 0.0), 3.6, 3.6, 1150.0)
    add_invisible_area_light("Light_Suite_210B", collection, root_obj,
                             (-1118.7, -47.2, z3 - 0.30), (0.0, 0.0, 0.0), 3.6, 3.6, 1150.0)
    add_invisible_area_light("Light_Suite_210Bath", collection, root_obj,
                             (-1126.8, -42.1, z3 - 0.30), (0.0, 0.0, 0.0), 2.8, 2.8, 900.0)
    add_invisible_area_light("Light_2F_Corridor", collection, root_obj,
                             (-1122.8, -44.0, z3 - 0.30), (0.0, 0.0, 0.0), 1.8, 8.0, 1100.0)
    # Ambient warm tower interior fill across upper floors so windows glow warmly from outside
    for fl in (2, 4, 6):
        zf = H_F1 + fl * H_FLOOR - 0.35
        add_invisible_area_light(f"Light_NW_F{fl+1}", collection, root_obj,
                                 (-1122.8, -36.5, zf), (0.0, 0.0, 0.0), 8.0, 16.0, 2200.0)
        add_invisible_area_light(f"Light_SE_F{fl+1}", collection, root_obj,
                                 (-1082.4, -120.0, zf), (0.0, 0.0, 0.0), 8.0, 16.0, 2200.0)
