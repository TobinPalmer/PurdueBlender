"""Golf complex site: curved Indiana limestone monument sign, 3 flagpoles (PGA/US/Purdue), 18th putting green & white sand bunkers, asphalt parking & lush smooth-shaded campus foliage for The Pete Dye Clubhouse (R217)."""
import math
import random
from pdc_config import HALF_U, HALF_V


def _add_leaf_diamond(b, cu, cv, cz, rx, ry, rz, yaw_deg, pitch_deg, mat):
    """Crisp angled organic multi-frond diamond leaf sprig (zero smooth balloon balls!)."""
    import math as _m
    cy, sy = _m.cos(_m.radians(yaw_deg)), _m.sin(_m.radians(yaw_deg))
    cp, sp = _m.cos(_m.radians(pitch_deg)), _m.sin(_m.radians(pitch_deg))
    from pdc_config import uvz as _uvz
    local = [
        (0.0, -ry, 0.0), (rx, 0.0, rz * 0.25), (0.0, ry, rz * 0.15), (-rx, 0.0, rz * 0.25),
        (0.0, 0.0, rz), (0.0, 0.0, -rz * 0.55),
    ]
    vs = []
    for lx, ly, lz in local:
        # pitch around x then yaw around z
        y1 = ly * cp - lz * sp
        z1 = ly * sp + lz * cp
        x2 = lx * cy - y1 * sy
        y2 = lx * sy + y1 * cy
        vs.append(b.bm.verts.new(_uvz(cu + x2, cv + y2, cz + z1)))
    mi = b._mid(mat)
    for tri in ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)):
        try:
            f = b.bm.faces.new([vs[i] for i in tri])
            f.material_index = mi
        except ValueError:
            pass


def _add_smooth_deciduous_tree(b, cu, cv, z0=0.0, scale=1.0, seed=1):
    """Organic branching deciduous golf-course tree w/ 12 limbs & 108 fine multi-tone leaf sprigs (zero balloon blobs!)."""
    rng = random.Random(seed)
    sc = scale * 1.12
    ht = 2.25 * sc
    b.cyl_uvz(cu, cv, z0 - 0.01, z0 + ht, 0.12 * sc, "Bark", segs=10, r_top=0.072 * sc)
    tips = [(cu, cv, z0 + ht + 2.15 * sc)]
    for k in range(6):
        ang = k * (2.0 * math.pi / 6.0) + rng.uniform(-0.22, 0.22)
        rad = rng.uniform(1.05, 1.45) * sc
        zt = z0 + ht + rng.uniform(1.05, 1.75) * sc
        tu, tv = cu + math.cos(ang) * rad, cv + math.sin(ang) * rad
        b.cyl_axis_uvz((cu, cv, z0 + ht * 0.78), (tu, tv, zt), 0.044 * sc, "Bark", segs=7)
        tips.append((tu, tv, zt))
        # Secondary fork sub-branch
        ang2 = ang + rng.uniform(-0.55, 0.55)
        tu2, tv2 = tu + math.cos(ang2) * 0.55 * sc, tv + math.sin(ang2) * 0.55 * sc
        zt2 = zt + rng.uniform(0.35, 0.65) * sc
        b.cyl_axis_uvz((tu, tv, zt), (tu2, tv2, zt2), 0.026 * sc, "Bark", segs=6)
        tips.append((tu2, tv2, zt2))
    mats = ("LeafA", "LeafB", "LeafC")
    for idx in range(110):
        au, av, az = tips[idx % len(tips)]
        ou = rng.uniform(-0.62, 0.62) * sc
        ov = rng.uniform(-0.62, 0.62) * sc
        oz = rng.uniform(-0.35, 0.55) * sc
        _add_leaf_diamond(
            b, au + ou, av + ov, az + oz,
            rng.uniform(0.24, 0.42) * sc, rng.uniform(0.34, 0.54) * sc, rng.uniform(0.14, 0.24) * sc,
            rng.uniform(0, 360), rng.uniform(-35, 35), mats[idx % 3],
        )


def _add_pine_tree(b, cu, cv, z0=0.0, scale=1.0, seed=50):
    """Organic multi-branch evergreen pine/spruce tree w/ 24 drooping boughs & 144 fine needle-cluster sprigs (ZERO stacked cones!)."""
    rng = random.Random(seed)
    sc = scale
    h_tot = 7.4 * sc
    b.cyl_uvz(cu, cv, z0 - 0.01, z0 + h_tot * 0.88, 0.14 * sc, "Bark", segs=8, r_top=0.035 * sc)
    mats = ("PineDark", "LeafA", "PineDark", "LeafB")
    # 6 vertical tiers of 4 radiating gently drooping evergreen boughs + dense needle-cluster sprigs!
    for tier in range(6):
        frac = tier / 5.0
        zb = z0 + (1.45 + frac * 5.1) * sc
        b_len = (2.10 * (1.0 - 0.68 * frac)) * sc
        for arm in range(4):
            ang = arm * (0.5 * math.pi) + tier * 0.55 + rng.uniform(-0.18, 0.18)
            su = cu + math.cos(ang) * 0.08 * sc
            sv = cv + math.sin(ang) * 0.08 * sc
            tu = cu + math.cos(ang) * b_len
            tv = cv + math.sin(ang) * b_len
            zt = zb - 0.28 * sc * (1.0 - 0.5 * frac)
            b.cyl_axis_uvz((su, sv, zb), (tu, tv, zt), 0.034 * sc * (1.0 - 0.45 * frac), "Bark", segs=6)
            # 6 layered needle-cluster diamond sprigs hugging each bough!
            for s in range(6):
                sf = (s + 1) / 6.0
                lu = cu + (tu - cu) * sf + rng.uniform(-0.26, 0.26) * sc
                lv = cv + (tv - cv) * sf + rng.uniform(-0.26, 0.26) * sc
                lz = zb + (zt - zb) * sf + rng.uniform(-0.14, 0.22) * sc
                _add_leaf_diamond(
                    b, lu, lv, lz,
                    rng.uniform(0.24, 0.40) * sc * (1.0 - 0.35 * frac),
                    rng.uniform(0.36, 0.58) * sc * (1.0 - 0.35 * frac),
                    rng.uniform(0.12, 0.22) * sc,
                    math.degrees(ang) + rng.uniform(-35, 35), rng.uniform(-22, 18),
                    mats[(tier + arm + s) % 4],
                )
    # Soft feathery spire crown at top
    for k in range(10):
        a = rng.uniform(0, 2 * math.pi)
        _add_leaf_diamond(b, cu + math.cos(a) * 0.22 * sc, cv + math.sin(a) * 0.22 * sc,
                          z0 + (6.65 + k * 0.09) * sc, 0.18 * sc, 0.26 * sc, 0.14 * sc,
                          math.degrees(a), rng.uniform(10, 40), "PineDark" if k % 2 == 0 else "LeafA")


def _add_rose_shrub(b, cu, cv, z0=0.0, rx=0.68, ry=0.58, h=0.60, seed=1, flowers=True):
    """Organic multi-frond foliage & white rose shrub bed (26 crisp leaf sprigs + blossoms, zero round blobs!)."""
    rng = random.Random(seed)
    mats = ("LeafA", "LeafB", "LeafC")
    for i in range(26):
        a = rng.uniform(0.0, 2.0 * math.pi)
        rr = rng.uniform(0.05, 0.85)
        lu = cu + math.cos(a) * rx * rr
        lv = cv + math.sin(a) * ry * rr
        lz = z0 + h * rng.uniform(0.22, 0.82)
        _add_leaf_diamond(
            b, lu, lv, lz,
            rng.uniform(0.12, 0.20), rng.uniform(0.18, 0.28), rng.uniform(0.07, 0.12),
            math.degrees(a) + rng.uniform(-30, 30), rng.uniform(-25, 35), mats[(i + seed) % 3],
        )
    if flowers:
        for i in range(8):
            a = 2.0 * math.pi * i / 8.0 + rng.uniform(-0.25, 0.25)
            rr = rng.uniform(0.12, 0.65)
            _add_leaf_diamond(
                b, cu + math.cos(a) * rx * rr, cv + math.sin(a) * ry * rr, z0 + h * rng.uniform(0.76, 0.94),
                0.065, 0.065, 0.045, rng.uniform(0, 180), rng.uniform(-15, 15), "FlowerWhite",
            )


def _add_flagpole(b, cu, cv, z0, h, mat_flag):
    """Tall white architectural flagpole w/ gold finial ball & double-sided forward-reading textured flag (ces_web_02.jpg!)."""
    b.cyl_uvz(cu, cv, z0 + 0.01, z0 + 0.35, 0.14, "ConcreteWalk", segs=12)
    b.cyl_uvz(cu, cv, z0 + 0.36, z0 + h, 0.068, "PoleWhite", segs=12, r_top=0.042)
    b.sphere_uvz(cu, cv, z0 + h + 0.08, 0.085, 0.085, 0.085, "BrassGold", subdivs=2, smooth=True)
    # 2-sided flag banner cleanly flying along -u toward the roundabout (forward-reading on BOTH +v & -v faces!)
    fw, fh = 2.25, 1.22
    zt = z0 + h - 0.18
    zb = zt - fh
    b.sign_uvz((cu - 0.08 - fw, cv + 0.008, zb), (cu - 0.08, cv + 0.008, zb),
               (cu - 0.08, cv + 0.008, zt), (cu - 0.08 - fw, cv + 0.008, zt), mat_flag, flip_u=True)
    b.sign_uvz((cu - 0.08, cv - 0.008, zb), (cu - 0.08 - fw, cv - 0.008, zb),
               (cu - 0.08 - fw, cv - 0.008, zt), (cu - 0.08, cv - 0.008, zt), mat_flag, flip_u=True)


def build_exterior_site(b_site):
    """Build complete golf-complex grounds, monument sign, 3 flagpoles, parking, 18th green, bunkers & trees."""
    # 1. Expansive Fairway Lawn Base (`Z = -0.080..-0.036`, strictly disjoint Z tiers for 0/0 SAT!)
    b_site.box_uvz(-44.0, 44.0, -38.0, 32.0, -0.080, -0.036, "FairwayTurf")

    # 2. NE Parking Lot, Entry Drive Loop & Concrete Walkways (`+v`, matching esri_z19_aerial.png & ces_web_07.jpg!)
    b_site.box_uvz(-22.0, 38.0, 14.2, 29.0, -0.026, -0.004, "Asphalt")
    b_site.box_uvz(-38.0, -22.04, 14.2, 22.0, -0.026, -0.004, "Asphalt")
    # Crisp white parking stall striping lines (Z = 0.004..0.012)
    for pu in range(-6, 36, 3):
        b_site.box_uvz(pu - 0.05, pu + 0.05, 16.5, 21.8, 0.004, 0.012, "PoleWhite")
        b_site.box_uvz(pu - 0.05, pu + 0.05, 24.5, 28.6, 0.004, 0.012, "PoleWhite")
    # Concrete entry plaza sidewalk wrapping +v Entry Facade & both ends (`Z = -0.020..0.016`)
    b_site.box_uvz(-22.0, 24.0, 9.0, 14.16, -0.020, 0.016, "ConcreteWalk")
    # 6 matte-black security bollards flanking the '1295' Main Entry doors (`exterior_04.webp`!)
    for bu in (-4.4, -3.2, -2.0, 2.0, 3.2, 4.4):
        b_site.cyl_uvz(bu, 13.45, 0.024, 0.98, 0.075, "BronzeFrame", segs=10)

    # 3. ICONIC INDIANA LIMESTONE MONUMENT SIGN WALL (`exterior_04.webp` right foreground!)
    # Positioned prominently along the NW entry approach (`u in [-28.5..-21.2], v = +19.5..+20.2`, facing +v / Cherry Lane!)
    b_site.box_uvz(-28.6, -21.0, 19.3, 20.1, -0.01, 1.32, "Limestone")
    b_site.box_uvz(-28.75, -20.85, 19.2, 20.2, 1.33, 1.48, "Limestone")  # Overhanging cap coping
    # Crisp forward-reading 'BOILERHOUSE PRIME | P | THE PETE DYE CLUBHOUSE' sign on +v street face!
    b_site.sign_uvz((-21.3, 20.12, 0.16), (-28.3, 20.12, 0.16),
                    (-28.3, 20.12, 1.24), (-21.3, 20.12, 1.24), "TexMonument")
    # Mulch & white rose shrub bed hugging monument sign (`exterior_04.webp`!)
    b_site.box_uvz(-29.5, -19.5, 20.25, 23.0, -0.018, -0.008, "Mulch")
    for idx, su in enumerate((-28.4, -26.8, -25.2, -23.6, -22.0, -20.6)):
        _add_rose_shrub(b_site, su, 21.4 + (idx % 2) * 0.55, z0=-0.008, rx=0.72, ry=0.62, h=0.62, seed=40 + idx, flowers=True)

    # 4. 3 TALL WHITE ARCHITECTURAL FLAGPOLES (`ces_web_02.jpg` & `exterior_04.webp`: PGA left, tallest US center, Purdue right!)
    _add_flagpole(b_site, -5.8, 17.6, z0=0.0, h=9.4, mat_flag="TexFlagPGA")
    _add_flagpole(b_site, -9.8, 17.6, z0=0.0, h=11.0, mat_flag="TexFlagUS")
    _add_flagpole(b_site, -13.8, 17.6, z0=0.0, h=9.4, mat_flag="TexFlagPurdue")
    # Ornamental grass planting strip in front of flagpoles
    b_site.box_uvz(-18.5, -4.0, 16.4, 18.8, -0.018, -0.008, "Mulch")
    for idx in range(9):
        _add_rose_shrub(b_site, -17.5 + idx * 1.65, 17.6, z0=-0.008, rx=0.52, ry=0.48, h=0.52, seed=80 + idx, flowers=(idx % 2 == 0))

    # 5. SW COURSE WALKOUT PATIO, SE LIMESTONE RETAINING TERRACE & GOLF CART PATHS (`exterior_37.webp` & `ces_web_07.jpg`!)
    b_site.box_uvz(-20.8, 24.5, -15.6, -8.76, -0.020, 0.016, "ConcreteWalk")
    # SE stepped limestone retaining wall & cart staging apron (`u in [+20.3..+31.0], v in [-14.0..+10.0]`)
    b_site.box_uvz(20.3, 28.5, -14.0, 8.95, -0.024, 0.012, "ConcreteWalk")
    b_site.box_uvz(24.5, 29.5, -14.2, -13.6, 0.02, 0.78, "Limestone")
    b_site.box_uvz(28.8, 29.4, -13.5, 4.0, 0.02, 0.78, "Limestone")
    # 1F covered patio dining sets underneath 2F Boilerhouse Prime Terrace
    for tu in (-9.0, -4.5, 0.2, 3.4):
        b_site.box_uvz(tu - 0.50, tu + 0.50, -12.6, -11.6, 0.74, 0.78, "SteelDark")
        b_site.cyl_uvz(tu, -12.1, 0.024, 0.73, 0.04, "SteelDark", segs=8)

    # 6. ICONIC 18TH PUTTING GREEN, FLAGSTICK & ORGANIC KIDNEY-SHAPED WHITE SAND BUNKERS (`exterior_37.webp` & `ces_web_07.jpg`!)
    # Smooth 32-point organic multi-lobed Putting Green (`Z = -0.026..0.018`, cleanly above FairwayTurf `-0.036`!)
    green_pts = []
    for i in range(32):
        a = 2.0 * math.pi * i / 32.0
        ru = 16.5 + 1.8 * math.cos(2 * a) + 0.9 * math.sin(3 * a)
        rv = 6.8 + 0.9 * math.sin(2 * a) - 0.6 * math.cos(a)
        green_pts.append((1.2 + math.cos(a) * ru, -27.2 + math.sin(a) * rv))
    b_site.prism_uvz(green_pts, -0.026, 0.018, "PuttingGreen")
    # Flagstick + hole cup + gold Purdue pin flag centered on the 18th Green!
    b_site.cyl_uvz(2.5, -26.8, 0.022, 0.030, 0.08, "PoleWhite", segs=12)
    b_site.cyl_uvz(2.5, -26.8, 0.038, 2.38, 0.014, "PoleWhite", segs=8)
    b_site.box_uvz(2.52, 3.08, -26.82, -26.78, 2.02, 2.36, "PurdueGold")
    # Two sculpted 24-point organic kidney-shaped white sand bunkers cleanly clear of putting green (`ces_web_07/08.jpg`!)
    for (bcu, bcv, bru, brv, phase) in ((-24.2, -26.2, 4.0, 2.8, 0.4), (24.8, -25.8, 3.8, 2.7, -0.5)):
        bpts = []
        for i in range(24):
            a = 2.0 * math.pi * i / 24.0
            r_mod = 1.0 + 0.24 * math.sin(2 * a + phase) + 0.12 * math.cos(3 * a)
            bpts.append((bcu + math.cos(a) * bru * r_mod, bcv + math.sin(a) * brv * r_mod))
        b_site.prism_uvz(bpts, -0.012, 0.010, "BunkerSand")

    # 7. Exterior Pedestrian Lamp Posts (SW West pole shifted >4m clear of exterior egress stair landing!) & Organic Golf-Course Trees
    for lu, lv in ((-21.5, 13.5), (21.5, 13.5), (-20.2, -15.1), (18.5, -14.8), (-29.8, 19.6)):
        b_site.cyl_uvz(lu, lv, 0.026, 4.35, 0.062, "BronzeFrame", segs=10, r_top=0.045)
        b_site.cyl_uvz(lu, lv, 4.36, 4.60, 0.10, "LightWarm", segs=10)
        b_site.cyl_uvz(lu, lv, 4.61, 4.68, 0.14, "BronzeFrame", segs=10)

    # Deciduous & evergreen trees positioned cleanly to frame views without blocking lower corners of 05_ext/06_ext!
    for tu, tv, sc, sd in (
        (-35.5, -24.5, 1.05, 11), (-33.5, 8.0, 0.95, 12), (36.5, -23.0, 1.08, 13),
        (35.0, 7.5, 1.00, 14), (-34.0, -33.0, 1.15, 15), (32.0, -33.0, 1.10, 16),
    ):
        _add_smooth_deciduous_tree(b_site, tu, tv, z0=0.0, scale=sc, seed=sd)
    for idx_p, (pu, pv, sc) in enumerate(((-28.0, -33.0, 1.15), (26.5, -34.0, 1.20), (-36.5, -8.0, 1.05), (36.5, -6.0, 1.10))):
        _add_pine_tree(b_site, pu, pv, z0=0.0, scale=sc, seed=50 + idx_p)
    # Foundation shrubs along NE Entry & SW Course facades (strictly clear of walkways & doors!)
    for idx, su in enumerate((-18.2, -16.8, -11.8, -6.5, 6.5, 11.8, 17.5)):
        _add_rose_shrub(b_site, su, 9.65, z0=0.018, rx=0.58, ry=0.45, h=0.54, seed=200 + idx, flowers=(idx % 2 == 0))
    for idx, su in enumerate((-19.0, -17.4, 17.4, 19.0)):
        _add_rose_shrub(b_site, su, -9.45, z0=0.018, rx=0.56, ry=0.46, h=0.52, seed=300 + idx, flowers=True)
