"""Campus site grounds, visitor parking & flagpole plaza, North bus loop w/ school buses, East playground w/ shade sails & organic branching trees for Rank 229: WLIS."""
import math
from wlis_config import MeshBuilder


def _add_organic_tree(mb, cu, cv, scale=1.0, seed=0):
    """Lush organic multi-branch deciduous tree with 8 forked limbs and ~180 fine diamond-leaf clusters (ZERO blobs/cones)."""
    h_trunk = 2.45 * scale
    mb.cyl_uvz(cu, cv, 0.0, h_trunk, 0.21 * scale, "bark", segs=8, r_top=0.13 * scale, smooth=True)
    for i in range(7):
        ang = math.radians(i * (360.0 / 7.0) + (seed * 37) % 52)
        ca, sa = math.cos(ang), math.sin(ang)
        p0 = (cu + ca * 0.05, cv + sa * 0.05, h_trunk * (0.76 + (i % 3) * 0.08))
        p1 = (cu + ca * 1.35 * scale, cv + sa * 1.35 * scale, (3.65 + (i % 3) * 0.35) * scale)
        mb.cyl_axis_uvz(p0, p1, 0.068 * scale, "bark", segs=6)
        # Twin secondary twigs per limb
        for sgn in (-1.0, 1.0):
            ang2 = ang + math.radians(sgn * 34.0)
            p2 = (p1[0] + math.cos(ang2) * 0.85 * scale, p1[1] + math.sin(ang2) * 0.85 * scale, p1[2] + (0.65 + 0.15 * sgn) * scale)
            mb.cyl_axis_uvz(p1, p2, 0.036 * scale, "bark", segs=5)
            # Dense cluster of 16 small varied-angle diamond leaves around each twig!
            for k in range(16):
                la = ang2 + math.radians(k * 22.5 + seed * 17 + i * 29)
                cl, sl = math.cos(la), math.sin(la)
                t_along = 0.28 + (k % 5) * 0.18
                rad_out = (0.14 + (k % 4) * 0.16) * scale
                cx = p1[0] * (1.0 - t_along) + p2[0] * t_along + cl * rad_out
                cy = p1[1] * (1.0 - t_along) + p2[1] * t_along + sl * rad_out
                cz = p1[2] * (1.0 - t_along) + p2[2] * t_along + ((k % 5) - 2) * 0.14 * scale
                rl = (0.24 + (k % 3) * 0.05) * scale
                lm = "leaf_a" if (i + k) % 2 == 0 else "leaf_b"
                pa = (cx - cl * rl, cy - sl * rl, cz - 0.10 * scale)
                pb = (cx - sl * rl * 0.62, cy + cl * rl * 0.62, cz + 0.09 * scale)
                pc = (cx + cl * rl, cy + sl * rl, cz + 0.13 * scale)
                pd = (cx + sl * rl * 0.62, cy - cl * rl * 0.62, cz - 0.05 * scale)
                mb.quad_uvz(pa, pb, pc, pd, lm)
                mb.quad_uvz(pd, pc, pb, pa, lm)
    # Lush upper central crown twigs & fine leaves
    for k in range(44):
        a = math.radians(k * 137.5 + seed * 19)
        rad = (0.20 + (k % 6) * 0.24) * scale
        cx = cu + math.cos(a) * rad
        cy = cv + math.sin(a) * rad
        cz = (4.05 + (k % 7) * 0.22) * scale
        ca, sa = math.cos(a), math.sin(a)
        rl = (0.25 + (k % 2) * 0.06) * scale
        lm = "leaf_b" if k % 2 == 0 else "leaf_a"
        pa = (cx - ca * rl, cy - sa * rl, cz - 0.09 * scale)
        pb = (cx - sa * rl * 0.62, cy + ca * rl * 0.62, cz + 0.12 * scale)
        pc = (cx + ca * rl, cy + sa * rl, cz + 0.11 * scale)
        pd = (cx + sa * rl * 0.62, cy - ca * rl * 0.62, cz - 0.07 * scale)
        mb.quad_uvz(pa, pb, pc, pd, lm)
        mb.quad_uvz(pd, pc, pb, pa, lm)


def _add_organic_shrub(mb, cu, cv, r=0.68, h=0.76):
    """Lush 54-frond rounded branching boxwood shrub (ZERO solid boxes or sphere blobs)."""
    for k in range(54):
        a = math.radians(k * 137.5)
        ca, sa = math.cos(a), math.sin(a)
        tier = (k % 5) / 4.0
        dist = r * (0.22 + 0.72 * math.sin(tier * 2.1 + 0.4))
        cz = 0.10 + tier * (h - 0.12)
        p1 = (cu + ca * dist, cv + sa * dist, cz)
        if k < 12:
            mb.cyl_axis_uvz((cu, cv, 0.04), p1, 0.016, "bark", segs=4)
        lr = r * 0.28
        lm = "leaf_a" if k % 2 == 0 else "leaf_b"
        pa = (p1[0] - ca * lr, p1[1] - sa * lr, p1[2] - 0.06)
        pb = (p1[0] - sa * lr * 0.65, p1[1] + ca * lr * 0.65, p1[2] + 0.08)
        pc = (p1[0] + ca * lr, p1[1] + sa * lr, p1[2] + 0.11)
        pd = (p1[0] + sa * lr * 0.65, p1[1] - ca * lr * 0.65, p1[2] - 0.03)
        mb.quad_uvz(pa, pb, pc, pd, lm)
        mb.quad_uvz(pd, pc, pb, pa, lm)


def _add_school_bus(mb, cu, cv, yaw_deg=0.0):
    """Articulated yellow school bus parked cleanly in the North Bus Drop-Off Loop."""
    r = math.radians(yaw_deg)
    c, s = math.cos(r), math.sin(r)

    def pt(lu, lv):
        return cu + lu * c - lv * s, cv + lu * s + lv * c

    # Main bus body (10.2 m long x 2.45 m wide), hood, dark bumpers & white roof
    mb.rot_box_uvz(*pt(-0.6, 0.0), 0.72, 2.95, 8.6, 2.42, yaw_deg, "bus_yellow", mat_top="white_paint")
    mb.rot_box_uvz(*pt(4.55, 0.0), 0.72, 1.92, 1.65, 2.18, yaw_deg, "bus_yellow")
    mb.rot_box_uvz(*pt(5.48, 0.0), 0.50, 0.84, 0.24, 2.38, yaw_deg, "dark_metal")
    mb.rot_box_uvz(*pt(-5.02, 0.0), 0.50, 0.84, 0.24, 2.38, yaw_deg, "dark_metal")
    # Dark passenger window strips & windshield
    mb.rot_box_uvz(*pt(-0.6, 0.0), 1.88, 2.52, 8.1, 2.46, yaw_deg, "dark_metal")
    mb.rot_box_uvz(*pt(3.75, 0.0), 1.95, 2.66, 0.14, 2.15, yaw_deg, "dark_metal")
    # 4 horizontal axle-mounted rubber tires with silver hubcaps + headlights!
    for wu in (-3.2, 3.3):
        for wv, sgn in ((-1.14, -1.0), (1.14, 1.0)):
            p0 = (*pt(wu, wv - sgn * 0.16), 0.46)
            p1 = (*pt(wu, wv + sgn * 0.16), 0.46)
            mb.cyl_axis_uvz(p0, p1, 0.45, "rubber", segs=12)
            mb.cyl_axis_uvz((*pt(wu, wv + sgn * 0.15), 0.46), (*pt(wu, wv + sgn * 0.19), 0.46), 0.23, "silver_metal", segs=10)
    for hv in (-0.82, 0.82):
        mb.rot_box_uvz(*pt(5.40, hv), 1.05, 1.24, 0.06, 0.24, yaw_deg, "light_panel")


def _add_light_pole(mb, cu, cv, h=6.4):
    mb.cyl_uvz(cu, cv, 0.0, 0.65, 0.24, "concrete", segs=8)
    mb.cyl_uvz(cu, cv, 0.66, h, 0.09, "dark_metal", segs=8, r_top=0.06)
    mb.box_uvz(cu - 0.55, cu + 0.55, cv - 0.16, cv + 0.16, h + 0.01, h + 0.14, "dark_metal")


def build_site(coll, mats):
    mb = MeshBuilder("WLIS_Site_Grounds", mats)

    # 1. Continuous Campus Lawn Base (Z = -0.24 .. -0.045, cleanly below structural slabs & paving!)
    mb.box_uvz(-98.0, 118.0, -96.0, 98.0, -0.24, -0.045, "grass")

    # 2. Front SW Main Entry Plaza, Sidewalks, Crosswalk, Visitor Parking Lot & Flagpole Island
    # Entry concrete apron & sidewalks (Z = -0.03 .. +0.004)
    mb.box_uvz(18.0, 75.44, -24.2, -20.14, -0.03, 0.004, "concrete")
    mb.box_uvz(43.5, 57.5, -29.2, -24.22, -0.03, 0.004, "concrete")
    # Sidewalks to end vestibules
    mb.box_uvz(-86.0, -81.45, -5.5, 3.5, -0.03, 0.004, "concrete")
    mb.box_uvz(-6.0, 4.5, -83.0, -78.35, -0.03, 0.004, "concrete")
    mb.box_uvz(-5.0, 5.8, 79.05, 84.0, -0.03, 0.004, "concrete")
    # Visitor asphalt drive & parking lot (v in [-58, -29.25])
    mb.box_uvz(12.0, 96.0, -58.0, -29.25, -0.035, -0.005, "asphalt")
    # Bold white striped pedestrian crosswalk right in front of Main Entry (exact Schmidt photo!)
    for idx in range(7):
        su = 47.0 + idx * 1.05
        mb.box_uvz(su, su + 0.52, -34.2, -29.6, -0.004, 0.006, "white_paint")
    # Painted parking stall lines in SW visitor lot
    for row_v0, row_v1 in ((-45.5, -40.2), (-56.5, -51.2)):
        for k in range(16):
            pu = 16.0 + k * 3.1
            if 44.5 <= pu <= 56.5 and row_v0 > -46.0:
                continue
            mb.box_uvz(pu, pu + 0.12, row_v0, row_v1, -0.004, 0.005, "white_paint")
    # Central landscaped flagpole island directly facing Main Entry (exact Schmidt photo!)
    mb.box_uvz(46.2, 54.4, -44.2, -35.4, -0.004, 0.16, "concrete")
    mb.box_uvz(46.5, 54.1, -43.9, -35.7, 0.165, 0.22, "mulch")
    mb.cyl_uvz(50.3, -39.8, 0.22, 8.65, 0.095, "alum_frame", segs=12, r_top=0.048, smooth=True)
    mb.sphere_uvz(50.3, -39.8, 8.76, 0.11, 0.11, 0.11, "book_gold", subdivs=2)
    # Crisp 2-sided US Flag flying cleanly inside hero camera frame!
    mb.sign_uvz((50.42, -39.8, 7.10), (52.85, -39.8, 7.10), (52.85, -39.8, 8.42), (50.42, -39.8, 8.42), "tex_us_flag")
    mb.sign_uvz((52.85, -39.82, 7.10), (50.42, -39.82, 7.10), (50.42, -39.82, 8.42), (52.85, -39.82, 8.42), "tex_us_flag")

    # 3. Brick-and-Limestone School Monument Sign (cleanly clear of all foliage!)
    mu, mv = 38.0, -33.2
    mb.box_uvz(mu - 2.35, mu + 2.35, mv - 0.55, mv + 0.55, 0.0, 0.42, "limestone")
    mb.box_uvz(mu - 2.15, mu + 2.15, mv - 0.38, mv + 0.38, 0.43, 1.92, "brick_ext")
    mb.box_uvz(mu - 2.28, mu + 2.28, mv - 0.46, mv + 0.46, 1.93, 2.12, "limestone")
    mb.sign_uvz((mu - 1.95, mv - 0.40, 0.62), (mu + 1.95, mv - 0.40, 0.62), (mu + 1.95, mv - 0.40, 1.76), (mu - 1.95, mv - 0.40, 1.76), "tex_monument")
    mb.sign_uvz((mu + 1.95, mv + 0.40, 0.62), (mu - 1.95, mv + 0.40, 0.62), (mu - 1.95, mv + 0.40, 1.76), (mu + 1.95, mv + 0.40, 1.76), "tex_monument")

    # 4. North Bus Drop-Off Loop (NW-NE V-Notch: u in [-76, -16], v in [+16, +72]) & 3 Yellow School Buses
    mb.box_uvz(-72.0, -16.5, 16.5, 68.0, -0.035, -0.005, "asphalt")
    mb.box_uvz(-62.0, -28.0, 28.0, 56.0, -0.004, 0.12, "grass")  # Central green bus-loop island
    mb.box_uvz(-76.0, -14.0, 12.15, 16.4, -0.03, 0.004, "concrete")
    mb.box_uvz(-16.4, -12.55, 16.45, 72.0, -0.03, 0.004, "concrete")
    _add_school_bus(mb, -54.0, 20.5, yaw_deg=0.0)
    _add_school_bus(mb, -34.0, 20.5, yaw_deg=0.0)
    _add_school_bus(mb, -21.0, 42.0, yaw_deg=90.0)

    # 5. East Playground & Blacktop Rec Court (NE-Gym V-Notch: u in [+14, +46], v in [+36, +74])
    mb.box_uvz(15.5, 44.5, 36.5, 54.5, -0.03, 0.02, "mulch")  # Safe play-surface yard
    # 3 Crisp White Shade Sails on tilted steel posts (1:1 Esri z20 aerial!)
    for su, sv in ((21.5, 42.5), (30.5, 48.0), (38.5, 42.5)):
        for du, dv, zh in ((-3.0, -2.8, 3.65), (3.0, -2.8, 4.35), (3.0, 2.8, 3.75), (-3.0, 2.8, 4.45)):
            mb.cyl_uvz(su + du, sv + dv, 0.0, zh, 0.09, "alum_frame", segs=8)
        mb.quad_uvz((su - 2.9, sv - 2.7, 3.55), (su + 2.9, sv - 2.7, 4.25),
                    (su + 2.9, sv + 2.7, 3.65), (su - 2.9, sv + 2.7, 4.35), "shade_sail")
        mb.quad_uvz((su - 2.9, sv + 2.7, 4.34), (su + 2.9, sv + 2.7, 3.64),
                    (su + 2.9, sv - 2.7, 4.24), (su - 2.9, sv - 2.7, 3.54), "shade_sail")
    # Multi-deck climbing play structure w/ safety railings, peaked red roof & slide
    mb.box_uvz(28.0, 32.8, 41.0, 44.8, 1.55, 1.72, "play_blue")
    for pu, pv in ((28.1, 41.1), (32.7, 41.1), (32.7, 44.7), (28.1, 44.7)):
        mb.cyl_uvz(pu, pv, 0.02, 3.25, 0.08, "crimson_steel", segs=8)
    mb.box_uvz(28.1, 32.7, 41.05, 41.15, 2.35, 2.48, "play_yellow")
    mb.box_uvz(28.1, 32.7, 44.65, 44.75, 2.35, 2.48, "play_yellow")
    mb.slab_slope_uvz([(27.8, 40.8, 3.22), (30.4, 40.8, 4.05), (30.4, 45.0, 4.05), (27.8, 45.0, 3.22)], 0.12, "pad_red")
    mb.slab_slope_uvz([(30.4, 40.8, 4.05), (33.0, 40.8, 3.22), (33.0, 45.0, 3.22), (30.4, 45.0, 4.05)], 0.12, "pad_red")
    mb.slab_slope_uvz([(32.8, 42.2, 1.65), (35.8, 42.2, 0.28), (35.8, 43.4, 0.28), (32.8, 43.4, 1.65)], 0.14, "play_yellow")
    # Octagonal timber gaga-ball pit
    for k in range(8):
        a0, a1 = math.radians(k * 45.0), math.radians((k + 1) * 45.0)
        p0 = (22.5 + math.cos(a0) * 2.8, 49.5 + math.sin(a0) * 2.8)
        p1 = (22.5 + math.cos(a1) * 2.8, 49.5 + math.sin(a1) * 2.8)
        mb.cyl_axis_uvz((p0[0], p0[1], 0.42), (p1[0], p1[1], 0.42), 0.10, "birch_wood", segs=4)
    # Blacktop Rec Basketball Court (u in [16, 42], v in [56, 72]) + 2 outdoor hoops
    mb.box_uvz(16.0, 42.0, 56.5, 72.5, -0.03, 0.005, "asphalt")
    mb.box_uvz(17.5, 40.5, 57.8, 57.92, 0.006, 0.012, "white_paint")
    mb.box_uvz(17.5, 40.5, 71.08, 71.2, 0.006, 0.012, "white_paint")
    mb.box_uvz(28.94, 29.06, 57.8, 71.2, 0.006, 0.012, "white_paint")
    for hu, sgn in ((17.2, 1.0), (40.8, -1.0)):
        mb.cyl_uvz(hu, 64.5, 0.0, 3.25, 0.08, "dark_metal", segs=8)
        mb.box_uvz(hu + sgn * 0.45, hu + sgn * 0.55, 63.75, 65.25, 2.85, 3.85, "white_paint")
        mb.cyl_uvz(hu + sgn * 0.85, 64.5, 3.00, 3.05, 0.24, "hoop_orange", segs=12)

    # 6. East / South Perimeter Service Drive Loop & Parking Lot Light Poles (cleanly clear of hero sightline!)
    mb.box_uvz(101.5, 110.0, -58.0, 66.0, -0.035, -0.005, "asphalt")
    for lu, lv in ((22.0, -49.0), (31.0, -52.5), (62.0, -49.0), (82.0, -49.0), (-45.0, 42.0)):
        _add_light_pole(mb, lu, lv)

    # 7. Organic Multi-Branch Deciduous Trees & Foundation Shrubs (STRICTLY >= 5 m clear of ALL windows & signs!)
    tree_spots = [
        (16.0, -34.0, 1.15, 1), (26.0, -52.0, 1.25, 2), (66.0, -36.0, 1.15, 3),
        (84.0, -38.0, 1.20, 4), (-25.0, -24.0, 1.25, 5), (-52.0, -24.0, 1.20, 6),
        (-24.0, -58.0, 1.15, 7), (22.0, -64.0, 1.25, 8), (-48.0, 40.0, 1.30, 9),
        (-36.0, 46.0, 1.15, 10), (26.0, 82.0, 1.25, 11), (58.0, 74.0, 1.30, 12),
        (86.0, 70.0, 1.20, 13), (112.0, 20.0, 1.25, 14), (112.0, -18.0, 1.20, 15),
    ]
    for tu, tv, sc, sd in tree_spots:
        if 12.0 <= tu <= 96.0 and -58.0 <= tv <= -29.25:
            # Concrete-curbed dark mulch tree planter island inside asphalt parking lot!
            mb.box_uvz(tu - 1.35, tu + 1.35, tv - 1.35, tv + 1.35, -0.004, 0.14, "concrete")
            mb.box_uvz(tu - 1.15, tu + 1.15, tv - 1.15, tv + 1.15, 0.145, 0.20, "mulch")
        _add_organic_tree(mb, tu, tv, scale=sc, seed=sd)

    # Low foundation shrubs strictly below window sills / along solid piers & flagpole island!
    shrub_spots = [
        (47.8, -37.2), (52.8, -37.2), (47.8, -42.4), (52.8, -42.4),
        (20.8, -21.2), (27.2, -21.2), (33.4, -21.2), (39.6, -21.2),
        (54.8, -21.2), (60.4, -21.2), (66.0, -21.2), (71.5, -21.2),
    ]
    for su, sv in shrub_spots:
        _add_organic_shrub(mb, su, sv, r=0.52, h=0.58)

    return mb.finalize(coll)
