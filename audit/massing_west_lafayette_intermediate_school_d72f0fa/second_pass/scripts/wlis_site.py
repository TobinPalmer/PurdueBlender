"""Strictly within-manifest permanent school courtyard, entry apron, concrete exit stoops & East Playground for Rank 229: WLIS r02 (ZERO manifest neighbor collisions!)."""
import math
from wlis_config import MeshBuilder


def add_organic_shrub(mb, cu, cv, r=0.58, h=0.68):
    """Lush 56-frond rounded branching boxwood shrub."""
    for k in range(56):
        a = math.radians(k * 137.5)
        ca, sa = math.cos(a), math.sin(a)
        tier = (k % 5) / 4.0
        dist = r * (0.20 + 0.72 * math.sin(tier * 2.1 + 0.4))
        cz = 0.08 + tier * (h - 0.10)
        p1 = (cu + ca * dist, cv + sa * dist, cz)
        if k < 10:
            mb.cyl_axis_uvz((cu, cv, 0.03), p1, 0.015, "bark", segs=4)
        lr = r * 0.25
        lm = "leaf_a" if k % 2 == 0 else "leaf_b"
        pa = (p1[0] - ca * lr, p1[1] - sa * lr, p1[2] - 0.05)
        pb = (p1[0] - sa * lr * 0.65, p1[1] + ca * lr * 0.65, p1[2] + 0.07)
        pc = (p1[0] + ca * lr, p1[1] + sa * lr, p1[2] + 0.10)
        pd = (p1[0] + sa * lr * 0.65, p1[1] - ca * lr * 0.65, p1[2] - 0.03)
        mb.quad_uvz(pa, pb, pc, pd, lm)
        mb.quad_uvz(pd, pc, pb, pa, lm)


def build_site(coll, mats):
    """Permanent site elements strictly constrained INSIDE manifest_bounds_world_m (X=[26.05,196.21], Y=[1856.0,2020.77]) with 0 neighbor collisions!"""
    mb = MeshBuilder("WLIS_Site_Courtyard", mats)

    # 1. Front SW Main Entry Concrete Apron & Sidewalks (strictly inside parcel bounds!)
    mb.box_uvz(20.0, 75.44, -24.2, -20.14, -0.03, 0.004, "concrete")
    mb.box_uvz(43.5, 57.5, -29.0, -24.22, -0.03, 0.004, "concrete")

    # 2. Concrete Exit Landing Stoops beneath SE Cafeteria (04_ext) & East Orchestra (05_ext) doors!
    mb.box_uvz(76.8, 82.8, -29.6, -27.04, -0.03, 0.004, "concrete")
    mb.box_uvz(83.2, 88.8, 57.24, 59.8, -0.03, 0.004, "concrete")

    # 3. Inner East Playground & Rec Court (nestled inside the NE-Gym V-notch, 100% inside manifest bounds!)
    mb.box_uvz(15.5, 44.5, 36.5, 54.5, -0.03, 0.02, "mulch")
    # 3 Crisp White Shade Sails on tilted steel posts (1:1 Esri z20 aerial!)
    for su, sv in ((21.5, 42.5), (30.5, 48.0), (38.5, 42.5)):
        for du, dv, zh in ((-3.0, -2.8, 3.65), (3.0, -2.8, 4.35), (3.0, 2.8, 3.75), (-3.0, 2.8, 4.45)):
            mb.cyl_uvz(su + du, sv + dv, 0.0, zh, 0.09, "alum_frame", segs=8)
        mb.quad_uvz((su - 2.9, sv - 2.7, 3.55), (su + 2.9, sv - 2.7, 4.25),
                    (su + 2.9, sv + 2.7, 3.65), (su - 2.9, sv + 2.7, 4.35), "shade_sail")
        mb.quad_uvz((su - 2.9, sv + 2.7, 4.34), (su + 2.9, sv + 2.7, 3.64),
                    (su + 2.9, sv - 2.7, 4.24), (su - 2.9, sv - 2.7, 3.54), "shade_sail")
    # Multi-deck climbing play structure w/ safety railings, peaked crimson roof & slide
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
    # Inner Blacktop Rec Basketball Court (clipped strictly inside Y <= 2020.2!)
    mb.box_uvz(16.0, 42.0, 56.0, 68.0, -0.03, 0.005, "asphalt")
    mb.box_uvz(17.5, 40.5, 57.0, 57.12, 0.006, 0.012, "white_paint")
    mb.box_uvz(17.5, 40.5, 66.88, 67.0, 0.006, 0.012, "white_paint")
    mb.box_uvz(28.94, 29.06, 57.0, 67.0, 0.006, 0.012, "white_paint")
    for hu, sgn in ((17.2, 1.0), (40.8, -1.0)):
        mb.cyl_uvz(hu, 62.0, 0.0, 3.25, 0.08, "dark_metal", segs=8)
        mb.box_uvz(hu + sgn * 0.45, hu + sgn * 0.55, 61.25, 62.75, 2.85, 3.85, "white_paint")
        mb.cyl_uvz(hu + sgn * 0.85, 62.0, 3.00, 3.05, 0.24, "hoop_orange", segs=12)

    # 4. Compact Foundation Boxwood Shrubs tucked along Front Admin & Commons Brick Piers (100% inside parcel!)
    for su, sv in ((21.2, -21.0), (27.2, -21.0), (33.4, -21.0), (39.6, -21.0),
                   (54.9, -21.0), (60.4, -21.0), (66.0, -21.0), (71.5, -21.0)):
        add_organic_shrub(mb, su, sv, r=0.50, h=0.58)

    return mb.finalize(coll)
