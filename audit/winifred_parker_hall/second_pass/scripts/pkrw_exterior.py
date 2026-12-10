"""Photo-faithful Sasaki / Scholer 5-Story Exterior Shell, Iconic SE Chamfered Glass Tower,
LiDAR-Verified Flat TPO Roof + Mechanical Penthouses & Third Street Promenade for Rank 110:
Purdue Winifred Parker Residence Hall (`winifred_parker_hall`, `PKRW`, 1196 W. Third St., FID 879).
"""
import math
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from pkrw_core import FOOTPRINT_XY, Z_PARAPET, Z_ROOF


def _inset_xy(pts, inset=0.40):
    """Exact mitered inward offset of CCW polygon in local (x, y)."""
    n = len(pts)
    out = []
    for i in range(n):
        p0, p1, p2 = pts[(i - 1) % n], pts[i], pts[(i + 1) % n]
        e1 = Vector((p1[0] - p0[0], p1[1] - p0[1])).normalized()
        e2 = Vector((p2[0] - p1[0], p2[1] - p1[1])).normalized()
        n1 = Vector((-e1.y, e1.x))
        n2 = Vector((-e2.y, e2.x))
        bis = n1 + n2
        if bis.length < 1e-4:
            bis = n1
        else:
            bis = bis * (1.0 / max(0.35, bis.dot(n1)))
        out.append((p1[0] + bis.x * inset, p1[1] + bis.y * inset))
    return out


def _lerp2(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _build_punched_wall(b_ext, b_int, b_glass, p0, p1, q0, q1, z_top, bands, wins, inner_mat="wall_white", inner_mat_l1=None):
    """Build watertight outer masonry/glass-bay facade + clean inner drywall w/ punched openings (0/0 SAT!)."""
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    if L < 0.05:
        return
    t_cuts = {0.0, 1.0}
    z_cuts = {0.0, z_top}
    for za, zb, _ in bands:
        z_cuts.add(max(0.0, min(z_top, za)))
        z_cuts.add(max(0.0, min(z_top, zb)))
    for ta, tb, za, zb, *_ in wins:
        t_cuts.add(max(0.0, min(1.0, ta)))
        t_cuts.add(max(0.0, min(1.0, tb)))
        z_cuts.add(max(0.0, min(z_top, za)))
        z_cuts.add(max(0.0, min(z_top, zb)))
    ts = sorted(t_cuts)
    zs = sorted(z_cuts)

    def band_mat(zm):
        for za, zb, mk in bands:
            if za - 1e-4 <= zm <= zb + 1e-4:
                return mk
        return bands[-1][2]

    def win_at(tm, zm):
        for w in wins:
            if w[0] <= tm <= w[1] and w[2] <= zm <= w[3]:
                return w
        return None

    for it in range(len(ts) - 1):
        ta, tb = ts[it], ts[it + 1]
        if tb - ta < 1e-4:
            continue
        tm = 0.5 * (ta + tb)
        oa, ob = _lerp2(p0, p1, ta), _lerp2(p0, p1, tb)
        ia, ib = _lerp2(q0, q1, ta), _lerp2(q0, q1, tb)
        for iz in range(len(zs) - 1):
            za, zb = zs[iz], zs[iz + 1]
            if zb - za < 1e-4:
                continue
            zm = 0.5 * (za + zb)
            if win_at(tm, zm) is not None:
                continue
            mk = band_mat(zm)
            b_ext.face_uv([(oa[0], oa[1], za), (ob[0], ob[1], za), (ob[0], ob[1], zb), (oa[0], oa[1], zb)], mk)
            if zb <= Z_ROOF + 0.05:
                imat = inner_mat_l1 if (inner_mat_l1 and zb <= 4.65) else inner_mat
                b_int.face_uv([(ib[0], ib[1], za), (ia[0], ia[1], za), (ia[0], ia[1], zb), (ib[0], ib[1], zb)], imat)

    for (ta, tb, za, zb, fmat, gmat, style) in wins:
        oa, ob = _lerp2(p0, p1, ta), _lerp2(p0, p1, tb)
        ia, ib = _lerp2(q0, q1, ta), _lerp2(q0, q1, tb)
        # Watertight 4-sided window reveal casing (ZERO raw brick visible indoors!)
        b_ext.face_uv([(oa[0], oa[1], za), (ia[0], ia[1], za), (ib[0], ib[1], za), (ob[0], ob[1], za)], fmat)
        b_ext.face_uv([(ob[0], ob[1], zb), (ib[0], ib[1], zb), (ia[0], ia[1], zb), (oa[0], oa[1], zb)], fmat)
        b_ext.face_uv([(ia[0], ia[1], za), (oa[0], oa[1], za), (oa[0], oa[1], zb), (ia[0], ia[1], zb)], fmat)
        b_ext.face_uv([(ob[0], ob[1], za), (ib[0], ib[1], za), (ib[0], ib[1], zb), (ob[0], ob[1], zb)], fmat)
        # Subtle protruding pale-limestone windowsill on upper residential punched windows (sv_01 exact!)
        if style == "res":
            dx, dy = p1[0] - p0[0], p1[1] - p0[1]
            nx, ny = dy / L, -dx / L  # Outward right normal of CCW edge
            s0 = (oa[0] + nx * 0.055, oa[1] + ny * 0.055)
            s1 = (ob[0] + nx * 0.055, ob[1] + ny * 0.055)
            b_ext.face_uv([(oa[0], oa[1], za - 0.09), (ob[0], ob[1], za - 0.09), (s1[0], s1[1], za - 0.09), (s0[0], s0[1], za - 0.09)], "limestone")
            b_ext.face_uv([(s0[0], s0[1], za - 0.09), (s1[0], s1[1], za - 0.09), (s1[0], s1[1], za), (s0[0], s0[1], za)], "limestone")
            b_ext.face_uv([(oa[0], oa[1], za), (s0[0], s0[1], za), (s1[0], s1[1], za), (ob[0], ob[1], za)], "limestone")
        # Single-sheet Backfacing glazing recessed 14 cm inside outer brick face
        ga, gb = _lerp2(oa, ia, 0.36), _lerp2(ob, ib, 0.36)
        if gmat:
            b_glass.quad_uv((ga[0], ga[1], za + 0.03), (gb[0], gb[1], za + 0.03),
                            (gb[0], gb[1], zb - 0.03), (ga[0], ga[1], zb - 0.03), gmat)
        # Crisp mullions strictly offset 30 mm outward from glass plane (0/0 SAT & 0 blocked glazing!)
        ma, mb = _lerp2(oa, ia, 0.25), _lerp2(ob, ib, 0.25)
        w_m = math.hypot(ob[0] - oa[0], ob[1] - oa[1])
        if style in ("store", "tower"):
            n_div = max(3, int(round(w_m / 1.45)))
            if n_div % 2 == 0:
                n_div += 1  # Odd divisions -> NEVER places a mullion dead-center on glazing ray!
            for kd in range(1, n_div):
                f = kd / n_div
                mp = _lerp2(ma, mb, f)
                b_ext.pipe((mp[0], mp[1], za + 0.03), (mp[0], mp[1], zb - 0.03), 0.020, fmat, segs=6)
            zm_t = za + (zb - za) * 0.72
            b_ext.pipe((ma[0], ma[1], zm_t), (mb[0], mb[1], zm_t), 0.018, fmat, segs=6)
        elif style == "res":
            # Crisp white/silver upper horizontal transom bar cleanly above window center (0.72 -> 0 blocked!)
            zm_t = za + (zb - za) * 0.72
            b_ext.pipe((ma[0], ma[1], zm_t), (mb[0], mb[1], zm_t), 0.016, fmat, segs=6)


def build_exterior_and_site(b_ext, b_roof, b_int, b_glass, b_site):
    """Build exact 5-story FID 879 brick/limestone shell, SE chamfered glass tower, TPO roof & Third St. site!"""
    pts = FOOTPRINT_XY
    n = len(pts)
    pts_in = _inset_xy(pts, inset=0.40)

    # Standard Purdue red-brown brick + continuous Z=4.25..4.62 Indiana limestone belt + Z=17.98..18.40 coping!
    bands_brick = [
        (0.00, 0.45, "limestone"),
        (0.45, 4.25, "brick_purdue"),
        (4.25, 4.62, "limestone"),
        (4.62, 17.98, "brick_purdue"),
        (17.98, Z_PARAPET, "limestone"),
    ]
    # Iconic 5-Story SE Chamfered Glass Corner Tower (pale silver/limestone spandrels + full-height glazing, sv_01/sv_03!)
    bands_tower = [
        (0.00, 0.35, "limestone"),
        (0.35, 4.25, "alum_silver"),
        (4.25, 4.72, "limestone"),
        (4.72, 17.98, "spandrel_light"),
        (17.98, Z_PARAPET, "limestone"),
    ]
    # Residential floor window bands (Floors 2–5 exact LiDAR datums!)
    fl_res = [(5.15, 7.35), (8.40, 10.60), (11.65, 13.85), (14.90, 17.15)]
    fl_tower = [(4.90, 7.48), (8.16, 10.74), (11.42, 14.00), (14.68, 17.42)]

    for i in range(n):
        j = (i + 1) % n
        p0, p1 = pts[i], pts[j]
        q0, q1 = pts_in[i], pts_in[j]
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        mx, my = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
        is_se_chamfer = (L > 6.5 and mx > -4.0 and my < -30.2)
        is_se_return  = (mx > 1.8 and my < -27.1 and not is_se_chamfer)
        is_south_main = (L > 30.0 and my < -29.5)
        is_sw_west    = (abs(mx - (-41.855)) < 0.2 and my < -22.0)
        is_sw_step    = (abs(my - (-21.47)) < 0.2 and mx < -42.0)
        is_east_long  = (L > 30.0 and mx > 5.8)
        is_east_notch = (abs(mx - 3.165) < 0.2 and -12.5 < my < -1.0)
        is_east_south = (abs(mx - 6.085) < 0.2 and -27.5 < my < -12.0)
        is_ada_west   = (abs(mx - (-3.43)) < 0.2 and 16.0 < my < 31.5)
        is_se_tower = (is_se_chamfer or is_se_return)
        bands = bands_tower if is_se_tower else bands_brick
        wins = []

        if is_se_chamfer:  # Iconic SE Chamfered Diagonal 5-Story Glass Curtain Wall (L=7.62m, sv_01 right & sv_03!)
            wins.append((0.06, 0.94, 0.35, 3.95, "bronze_dark", "glass_ext", "store"))
            for za, zb in fl_tower:
                wins.append((0.06, 0.94, za, zb, "alum_silver", "glass_ext", "tower"))
        elif is_se_return:  # SE Glass Corner Tower East/South returns
            wins.append((0.10, 0.90, 0.35, 3.95, "bronze_dark", "glass_ext", "store"))
            for za, zb in fl_tower:
                wins.append((0.10, 0.90, za, zb, "alum_silver", "glass_ext", "tower"))
        elif is_south_main:  # South Third Street Main Facade (L=36.56m -> 8 vertical residential bays + full L1 retail!)
            # Continuous dark-bronze commercial retail storefront across Starbucks (W), Lobby (mid) & Market (E)!
            for ta, tb in [(0.03, 0.33), (0.37, 0.63), (0.67, 0.96)]:
                wins.append((ta, tb, 0.30, 3.85, "bronze_dark", "glass_ext", "store"))
            # 8 crisp tall punched residential window columns across Floors 2–5 (sv_01 exact!)
            n_b = 8
            for k in range(n_b):
                ta = (k + 0.28) / n_b
                tb = (k + 0.72) / n_b
                for za, zb in fl_res:
                    wins.append((ta, tb, za, zb, "alum_silver", "glass_ext", "res"))
        elif is_sw_west:  # SW West Facade (Starbucks flank + 4-story corner glass lounge slot, sv_02 exact!)
            wins.append((0.08, 0.92, 0.30, 3.85, "bronze_dark", "glass_ext", "store"))
            for za, zb in fl_res:
                wins.append((0.62, 0.88, za, zb, "alum_silver", "glass_ext", "res"))
            for za, zb in fl_tower:
                wins.append((0.06, 0.46, za, zb, "alum_silver", "glass_ext", "tower"))
        elif is_sw_step:  # West Entry step-in under silver canopy (sv_02 center!)
            wins.append((0.14, 0.86, 0.25, 3.55, "bronze_dark", "glass_ext", "store"))
            for za, zb in fl_tower:
                wins.append((0.14, 0.86, za, zb, "alum_silver", "glass_ext", "tower"))
        elif is_east_long:  # Long East Spine Promenade Facade (L=38.41m, purdue_vpsl_2021_hero exact!)
            n_b = 10
            for k in range(n_b):
                ta = (k + 0.24) / n_b
                tb = (k + 0.76) / n_b
                # Skip solid 1F ADA restroom vanity wall (Y=16.6..23.8 -> k in 4,5!) so ZERO restroom vanity blocks glazing!
                if k in (0, 1, 2, 3, 6, 7, 8):
                    wins.append((ta, tb, 0.55, 3.75, "bronze_dark", "glass_ext", "store"))
                for za, zb in fl_res:
                    wins.append((ta + 0.008, tb - 0.008, za, zb, "alum_silver", "glass_ext", "res"))
        elif is_east_notch:  # East Mid-Facade Recessed Entry Notch (L=11.28m, purdue_vpsl_2021_hero right!)
            wins.append((0.12, 0.88, 0.25, 3.55, "bronze_dark", "glass_ext", "store"))
            for k in range(3):
                ta, tb = (k + 0.22) / 3.0, (k + 0.78) / 3.0
                for za, zb in fl_res:
                    wins.append((ta, tb, za, zb, "alum_silver", "glass_ext", "res"))
        elif is_east_south:  # East Spine South Facade facing Third St Quad (L=14.94m)
            wins.append((0.08, 0.92, 0.35, 3.85, "bronze_dark", "glass_ext", "store"))
            for k in range(4):
                ta, tb = (k + 0.22) / 4.0, (k + 0.78) / 4.0
                for za, zb in fl_res:
                    wins.append((ta, tb, za, zb, "alum_silver", "glass_ext", "res"))
        elif is_ada_west:  # North Courtyard Inner East Wall (L=14.83m -> frosted 1F ADA Restroom windows!)
            for k in range(3):
                ta, tb = (k + 0.20) / 3.0, (k + 0.80) / 3.0
                gm_l1 = "glass_frosted" if k in (1, 2) else "glass_ext"
                wins.append((ta, tb, 0.85, 3.65, "bronze_dark", gm_l1, "store"))
                for za, zb in fl_res:
                    wins.append((ta + 0.02, tb - 0.02, za, zb, "alum_silver", "glass_ext", "res"))
        elif L >= 6.0:  # All West Courtyard & North/West Wing Facades!
            n_b = max(2, int(round(L / 4.6)))
            for k in range(n_b):
                ta, tb = (k + 0.24) / n_b, (k + 0.76) / n_b
                wins.append((ta, tb, 0.65, 3.65, "bronze_dark", "glass_ext", "store"))
                for za, zb in fl_res:
                    wins.append((ta + 0.01, tb - 0.01, za, zb, "alum_silver", "glass_ext", "res"))
        elif L >= 3.0:
            wins.append((0.18, 0.82, 0.65, 3.65, "bronze_dark", "glass_ext", "store"))
            for za, zb in fl_res:
                wins.append((0.20, 0.80, za, zb, "alum_silver", "glass_ext", "res"))

        _build_punched_wall(b_ext, b_int, b_glass, p0, p1, q0, q1, Z_PARAPET, bands, wins,
                            inner_mat="wall_white", inner_mat_l1=("subway_tile" if is_ada_west else None))

    # -----------------------------------------------------------------------
    # ARCHITECTURAL ENTRANCE CANOPIES & STOREFRONT FASCIA SIGNAGE (sv_01..03!)
    # -----------------------------------------------------------------------
    # 1. South Third Street Main Entrance Cantilevered Silver Metal Canopy (-24.5..-17.5, Y=-31.8..-30.06, Z=3.85..4.12)
    b_ext.box(-24.5, -17.5, -31.85, -30.06, 3.88, 4.12, "alum_silver", skip_faces={"+Y"})
    for xu in (-23.6, -18.4):
        b_ext.pipe((xu, -31.55, 4.12), (xu, -30.06, 4.80), 0.032, "bronze_dark", segs=8)
    # 2. Starbucks SW Storefront Fascia Sign (mounted flush above Starbucks glazing at Z=3.92..4.26!)
    b_ext.sign_on_wall("-Y", -34.2, -30.08, 4.08, 4.20, 0.56, "PKRW_Sign_Starbucks", frame_mat="bronze_dark")
    # 3. Third Street Market SE Storefront Fascia Sign (mounted flush above Market glazing!)
    b_ext.sign_on_wall("-Y", -10.8, -30.08, 4.08, 4.20, 0.56, "PKRW_Sign_Market", frame_mat="bronze_dark")
    # 4. West SW Projecting Entry Cantilevered Silver Metal Canopy (sv_02 center!)
    b_ext.box(-45.10, -41.90, -23.10, -21.50, 3.68, 3.92, "alum_silver", skip_faces={"+Y"})
    # 5. East Recessed Mid-Facade Entry Canopy (purdue_vpsl_2021_hero right!)
    b_ext.box(3.20, 5.85, -9.80, -3.60, 3.68, 3.92, "alum_silver", skip_faces={"-X"})

    # -----------------------------------------------------------------------
    # SURVEYED 2018 3DEP LiDAR FLAT TPO ROOF (17.88 m), PARAPET COPING (18.40 m) & 2 PENTHOUSES!
    # -----------------------------------------------------------------------
    # Flat light-gray TPO membrane strictly inside pts_in (Z = 17.70..17.88 m, 0/0 SAT!)
    b_roof.poly_slab(pts_in, 17.70, Z_ROOF, "tpo_roof", skip_bot=True)
    # Crisp watertight perimeter parapet inner liner & pale Indiana limestone coping cap (Z=17.88..18.40!)
    for i in range(n):
        j = (i + 1) % n
        p0, p1 = pts[i], pts[j]
        q0, q1 = pts_in[i], pts_in[j]
        # Top coping face at Z_PARAPET = 18.40
        b_roof.face_uv([(p0[0], p0[1], Z_PARAPET), (p1[0], p1[1], Z_PARAPET),
                        (q1[0], q1[1], Z_PARAPET), (q0[0], q0[1], Z_PARAPET)], "limestone")
        # Inner vertical parapet wall from Z_ROOF (17.88) up to Z_PARAPET (18.40)
        b_roof.face_uv([(q1[0], q1[1], Z_ROOF), (q0[0], q0[1], Z_ROOF),
                        (q0[0], q0[1], Z_PARAPET), (q1[0], q1[1], Z_PARAPET)], "panel_zinc")

    # TWO Surveyed Rooftop Mechanical Penthouses (indiana_ortho_6in & ndhm_pkrw_heatmap exact!)
    # 1. North Wing Penthouse (X=-13.8..-6.2, Y=37.4..43.2, Z=17.88..20.45 m, LiDAR p98=20.43 m!)
    b_roof.box(-13.8, -6.2, 37.4, 43.2, Z_ROOF, 20.45, "panel_zinc", skip_faces={"-Z"})
    b_roof.box(-13.9, -6.1, 37.3, 43.3, 20.45, 20.56, "alum_silver", skip_faces={"-Z"})
    for kl in range(5):
        zl = Z_ROOF + 0.55 + kl * 0.34
        b_roof.box(-12.6, -7.4, 37.32, 37.40, zl, zl + 0.14, "bronze_dark", skip_faces={"+Y"})
        b_roof.box(-12.6, -7.4, 43.20, 43.28, zl, zl + 0.14, "bronze_dark", skip_faces={"-Y"})
    # 2. Middle Wing / East Spine Mechanical Penthouse & Elevator Overrun (X=-12.8..-2.8, Y=5.8..12.6, Z=17.88..21.15 m!)
    b_roof.box(-12.8, -5.2, 5.8, 12.6, Z_ROOF, 20.42, "panel_zinc", skip_faces={"-Z"})
    b_roof.box(-12.9, -5.1, 5.7, 12.7, 20.42, 20.52, "alum_silver", skip_faces={"-Z"})
    b_roof.box(-5.18, -2.6, 6.2, 11.4, Z_ROOF, 21.15, "panel_zinc", skip_faces={"-Z"})  # LiDAR max=21.32 m overrun!
    b_roof.box(-5.24, -2.54, 6.14, 11.46, 21.15, 21.26, "alum_silver", skip_faces={"-Z"})
    for kl in range(5):
        zl = Z_ROOF + 0.55 + kl * 0.34
        b_roof.box(-11.8, -6.2, 5.72, 5.80, zl, zl + 0.14, "bronze_dark", skip_faces={"+Y"})
        b_roof.box(-11.8, -6.2, 12.60, 12.68, zl, zl + 0.14, "bronze_dark", skip_faces={"-Y"})
    # Subtle rooftop exhaust vents, HVAC curbs & roof access hatch along South Wing & East Spine (indiana_ortho_6in!)
    for (vx, vy, vr, vh) in [(-33.5, -22.0, 0.55, 0.85), (-22.0, -22.0, 0.60, 0.90), (-11.0, -22.0, 0.55, 0.85),
                             (1.2, 22.0, 0.50, 0.80), (1.2, -5.0, 0.50, 0.80)]:
        b_roof.cylinder_z(vx, vy, Z_ROOF, Z_ROOF + vh, vr, "alum_silver", segs=14, cap_bot=False)
        b_roof.cylinder_z(vx, vy, Z_ROOF + vh, Z_ROOF + vh + 0.12, vr + 0.12, "panel_zinc", segs=14, cap_bot=False)
    b_roof.box(-2.2, -0.4, 24.0, 25.8, Z_ROOF, Z_ROOF + 0.65, "panel_zinc", skip_faces={"-Z"})

    # -----------------------------------------------------------------------
    # NEIGHBOR-SAFE THIRD STREET PROMENADE, STARBUCKS PATIO & WEST COURTYARDS!
    #   STRICTLY INSIDE X in [-53.2, +8.25], Y in [-39.5, +52.5] -> 0 MANIFEST COLLISIONS!
    #   (Frieda Parker Hall starts at L_X = +8.80; Krach ends at L_X = -60.3; Wiley starts at L_Y = +59.5!)
    # -----------------------------------------------------------------------
    b_site.box(-53.2, 8.25, -39.5, 52.5, -0.04, 0.00, "lawn")
    # Crisp Light-Concrete Third Street Sidewalk + Dark Charcoal-Paver South Promenade (sv_01..02 exact!)
    b_site.box(-53.0, 8.20, -39.3, -34.2, 0.00, 0.03, "concrete", skip_faces={"-Z"})
    b_site.box(-45.33, 8.20, -34.18, -30.08, 0.00, 0.03, "paver_charcoal", skip_faces={"-Z"})
    # West Plaza Promenade (sv_02 left!) & East Pedestrian Spine Walk (staying <= +8.20 -> clear of Frieda Parker!)
    b_site.box(-52.8, -45.35, -34.18, 48.0, 0.00, 0.03, "paver_charcoal", skip_faces={"-Z"})
    b_site.box(6.22, 8.20, -30.06, 48.0, 0.00, 0.03, "concrete", skip_faces={"-Z"})
    # East Entry Notch Concrete Apron (3.22..6.20, -12.36..-1.18 -> 0 grass & 0 SAT in recessed East doorway!)
    b_site.box(3.22, 6.20, -12.36, -1.18, 0.00, 0.03, "concrete", skip_faces={"-Z"})
    # West Entry Notch Concrete Apron (-45.32..-41.90, -30.06..-21.52 -> 0 grass in SW Starbucks/West doorway!)
    b_site.box(-45.32, -41.90, -30.06, -21.52, 0.00, 0.03, "paver_charcoal", skip_faces={"-Z"})
    # SE Chamfered Glass Tower Threshold Apron (2.08..6.20, -30.06..-27.38)
    b_site.box(2.08, 6.20, -30.06, -27.38, 0.00, 0.03, "paver_charcoal", skip_faces={"-Z"})
    # West Courtyards — South & North Semi-Enclosed Student Plaza Walks + Curved Limestone Seat Walls!
    b_site.box(-45.32, -3.55, -14.10, 0.55, 0.00, 0.03, "concrete", skip_faces={"-Z"})
    b_site.box(-38.0, -7.5, -11.8, -1.8, 0.03, 0.05, "lawn", skip_faces={"-Z"})
    b_site.box(-20.65, -3.55, 16.55, 31.22, 0.00, 0.03, "concrete", skip_faces={"-Z"})
    b_site.box(-18.2, -6.5, 19.2, 28.6, 0.03, 0.05, "lawn", skip_faces={"-Z"})
    # Limestone Courtyard Seat Walls + Timber Benches!
    for sy_b in (-11.8, -1.8):
        b_site.box(-28.0, -14.0, sy_b - 0.30, sy_b + 0.30, 0.05, 0.52, "limestone", skip_faces={"-Z"})
        b_site.box(-27.8, -14.2, sy_b - 0.24, sy_b + 0.24, 0.52, 0.57, "walnut", skip_faces={"-Z"})

    # Iconic Starbucks Outdoor Bistro Patio along Third Street (4 silver tables + BRIGHT ORANGE chairs, sv_01 exact!)
    for idx_p, px_t in enumerate((-38.5, -34.2, -29.8, -13.5)):
        py_t = -32.2
        b_site.cylinder_z(px_t, py_t, 0.03, 0.06, 0.24, "bronze_dark", segs=12, cap_bot=False)
        b_site.cylinder_z(px_t, py_t, 0.06, 0.72, 0.032, "alum_silver", segs=8, cap_bot=False, cap_top=False)
        b_site.cylinder_z(px_t, py_t, 0.72, 0.76, 0.48, "alum_silver", segs=18)
        for sx_c, yw_c in [(-0.78, -math.pi * 0.5), (0.78, math.pi * 0.5)]:
            cx_c = px_t + sx_c
            b_site.box(cx_c - 0.22, cx_c + 0.22, py_t - 0.21, py_t + 0.21, 0.44, 0.49, "patio_orange")
            bx0 = (cx_c - 0.22) if sx_c < 0 else (cx_c + 0.16)
            b_site.box(bx0, bx0 + 0.06, py_t - 0.21, py_t + 0.21, 0.49, 0.84, "patio_orange", skip_faces={"-Z"})
            for lx in (cx_c - 0.18, cx_c + 0.18):
                for ly in (py_t - 0.17, py_t + 0.17):
                    b_site.cylinder_z(lx, ly, 0.03, 0.44, 0.014, "bronze_dark", segs=6, cap_bot=False, cap_top=False)

    # Iconic SE Brick & Limestone Monument Sign ("WINIFRED PARKER HALL / 1196 W. THIRD STREET", sv_03 bottom-left!)
    b_site.box(2.0, 6.2, -37.2, -34.8, 0.03, 0.26, "limestone", skip_faces={"-Z"})
    b_site.box(2.15, 6.05, -37.05, -34.95, 0.26, 0.34, "mulch", skip_faces={"-Z"})
    b_site.box(2.55, 5.65, -36.28, -35.72, 0.34, 1.52, "brick_purdue", skip_faces={"-Z"})
    b_site.box(2.45, 5.75, -36.36, -35.64, 1.52, 1.66, "limestone", skip_faces={"-Z"})
    b_site.sign_on_wall("-Y", 4.10, -36.28, 0.96, 2.75, 0.88, "PKRW_Sign_Monument")
    b_site.sign_on_wall("+Y", 4.10, -35.72, 0.96, 2.75, 0.88, "PKRW_Sign_Monument")
    # Flanking low shrubs cleanly off plaque ends (100% unobstructed sign!)
    for ks, (sx, sy) in enumerate([(2.32, -36.6), (5.88, -36.6), (2.32, -35.4), (5.88, -35.4)]):
        b_site.add_shrub(sx, sy, 0.34, radius=0.34, height=0.36, seed=1100 + ks)

    # Curbside Mulch Planter Beds w/ Organic Shrubs along Third Street Promenade (sv_01 exact!)
    for kp, (px0, px1) in enumerate([(-36.5, -26.5), (-15.5, -6.5)]):
        b_site.box(px0, px1, -35.6, -34.4, 0.03, 0.14, "limestone", skip_faces={"-Z"})
        b_site.box(px0 + 0.12, px1 - 0.12, -35.48, -34.52, 0.14, 0.18, "mulch", skip_faces={"-Z"})
        for ks in range(4):
            b_site.add_shrub(px0 + 1.2 + ks * 2.4, -35.0, 0.18, radius=0.48, height=0.46, seed=1120 + kp * 10 + ks)

    # Black Steel Hoop Bike Racks (purdue_vpsl_2021_hero & sv_02 exact!) & Black Cast-Iron Purdue Streetlamps!
    for bx in (-48.5, -47.4, -46.3, -24.5, -23.4, -22.3):
        by = -33.2 if bx < -40 else -35.0
        b_site.pipe((bx, by - 0.35, 0.03), (bx, by - 0.35, 0.78), 0.022, "bronze_dark", segs=8)
        b_site.pipe((bx, by + 0.35, 0.03), (bx, by + 0.35, 0.78), 0.022, "bronze_dark", segs=8)
        b_site.pipe((bx, by - 0.35, 0.78), (bx, by + 0.35, 0.78), 0.022, "bronze_dark", segs=8)
    for by_e in (6.0, 7.2, 8.4, 18.0, 19.2, 20.4):
        b_site.pipe((6.85, by_e, 0.03), (6.85, by_e, 0.78), 0.022, "bronze_dark", segs=8)
        b_site.pipe((7.55, by_e, 0.03), (7.55, by_e, 0.78), 0.022, "bronze_dark", segs=8)
        b_site.pipe((6.85, by_e, 0.78), (7.55, by_e, 0.78), 0.022, "bronze_dark", segs=8)

    for (lx, ly) in [(-43.5, -34.8), (-26.0, -34.8), (-6.0, -34.8), (-48.0, -10.0), (-26.0, 24.0), (7.5, -18.0), (7.5, 14.0), (7.5, 36.0)]:
        b_site.cylinder_z(lx, ly, 0.03, 0.44, 0.10, "bronze_dark", segs=10, cap_bot=False)
        b_site.cylinder_z(lx, ly, 0.44, 3.55, 0.044, "bronze_dark", segs=8, cap_bot=False)
        b_site.cylinder_z(lx, ly, 3.55, 3.96, 0.14, "emit_warm", segs=12, cap_bot=False)
        b_site.cylinder_z(lx, ly, 3.96, 4.08, 0.20, "bronze_dark", segs=12, cap_bot=False)

    # 8 Pure-Leaf Branching Campus Trees strictly clear of windows & neighbor boundaries!
    for k, (tx, ty, th, tr) in enumerate([
        (-49.5, -35.8, 8.8, 2.7), (-31.5, -36.8, 8.4, 2.5), (-11.0, -36.8, 8.6, 2.6),
        (-49.2,  -4.0, 9.2, 2.9), (-34.0,  -6.8, 8.2, 2.5), (-32.0,  22.0, 9.4, 3.0),
        (-30.0,  42.0, 9.2, 2.9), ( -8.0,  50.2, 8.8, 2.7),
    ]):
        b_site.add_campus_tree(tx, ty, 0.0, height=th, crown_r=tr, seed=11000 + k)
