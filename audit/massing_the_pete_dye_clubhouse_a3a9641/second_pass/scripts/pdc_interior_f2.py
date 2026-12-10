"""SHOWSTOPPING Floor 2 BOILERHOUSE PRIME interior (1:1 KTGY 2025 photography): Vaulted Slatted-Oak Cathedral Ceiling, Host Stand & Scorecard Collage, 4-Bay Glass Wine Cellar, Grand Curved Black-Marble Cocktail & Raw Bar w/ Suspended Steel Bottle Gantry, Ivy & 44 Undulating Glass Globes, Purdue-Plaid Steakhouse Dining Room w/ Layered Circular Cove Soffit & Backlit Whiskey Lockers, and Private Dining Boardroom w/ Two-Sided Fireplace."""
import math
import random
from pdc_config import HALF_U, HALF_V, Z_F2, Z_EAVE, Z_RIDGE, WALL_T, roof_z_at_v, uvz, add_invisible_area_light_uvz
from pdc_furniture import (
    add_curved_barstool, add_velvet_dining_chair, add_steakhouse_table_set,
    add_host_podium, add_wall_sconce, add_pleated_drape_uvz,
    add_sculpted_bottle, add_tufted_banquette_booth,
)
from pdc_site import _add_leaf_diamond


def _add_p2_u(b, u0, u1, vc, z0, z1, mat="WalnutDark", t=0.18):
    b.box_uvz(u0, u1, vc - t * 0.5, vc + t * 0.5, z0 + 0.012, z1 - 0.010, mat)


def _add_p2_v(b, uc, v0, v1, z0, z1, mat="WalnutDark", t=0.18):
    b.box_uvz(uc - t * 0.5, uc + t * 0.5, v0, v1, z0 + 0.012, z1 - 0.010, mat)


def _build_grand_cocktail_raw_bar(b_arch, b_furn, z0):
    """Monumental KTGY Curved Black-Marble Cocktail & Raw Bar w/ Flush White Penny-Mosaic Apron, 20 Navy Barstools, Suspended Steel Bottle Gantry, Trailing Ivy & 44 Undulating Glass Globes (`ktgy_bhp_01`, `ces_web_03/05`!)"""
    bu, bv = 0.2, -2.0   # Center of grand curved bar right beneath the vaulted cathedral ceiling!
    # 1. Flush organic white penny-mosaic apron inset around the curved bar (`Z = z0+0.008..z0+0.016`)
    apron_pts = []
    for i in range(28):
        a = 2.0 * math.pi * i / 28.0
        ru, rv = 5.45 + 0.30 * math.cos(2 * a), 3.35 + 0.22 * math.sin(2 * a)
        apron_pts.append((bu + math.cos(a) * ru, bv + math.sin(a) * rv))
    b_arch.prism_uvz(apron_pts, z0 + 0.008, z0 + 0.016, "PennyMosaic")

    # 2. Continuous 24-Segment Extruded Curved Oval Bar Die-Wall + Warm Under-Glow + Veined Black-Marble Bar Top (0/0 SAT!)
    n_seg = 24
    ru_out, rv_out = 4.15, 2.10
    def _add_oval_ring(b, ru0, rv0, ru1, rv1, zb, zt, mat):
        ib, it, ob, ot = [], [], [], []
        for i in range(n_seg):
            a = 2.0 * math.pi * i / n_seg
            ca, sa = math.cos(a), math.sin(a)
            ib.append(b.bm.verts.new(uvz(bu + ca * ru0, bv + sa * rv0, zb)))
            it.append(b.bm.verts.new(uvz(bu + ca * ru0, bv + sa * rv0, zt)))
            ob.append(b.bm.verts.new(uvz(bu + ca * ru1, bv + sa * rv1, zb)))
            ot.append(b.bm.verts.new(uvz(bu + ca * ru1, bv + sa * rv1, zt)))
        mid = b._mid(mat)
        for i in range(n_seg):
            j = (i + 1) % n_seg
            for q in ((ob[i], ob[j], ot[j], ot[i]), (ib[j], ib[i], it[i], it[j]),
                      (it[i], ot[i], ot[j], it[j]), (ob[i], ib[i], ib[j], ob[j])):
                f = b.bm.faces.new(q)
                f.material_index = mid
                f.smooth = True

    _add_oval_ring(b_furn, ru_out - 0.62, rv_out - 0.62, ru_out - 0.14, rv_out - 0.14, z0 + 0.024, z0 + 0.990, "BlackMarble")
    _add_oval_ring(b_furn, ru_out - 0.24, rv_out - 0.24, ru_out - 0.12, rv_out - 0.12, z0 + 0.998, z0 + 1.022, "LightAmber")
    _add_oval_ring(b_furn, ru_out - 0.68, rv_out - 0.68, ru_out + 0.04, rv_out + 0.04, z0 + 1.030, z0 + 1.090, "BlackMarble")
    for i in range(0, n_seg, 3):
        a = 2.0 * math.pi * i / n_seg
        lu, lv = bu + math.cos(a) * (ru_out - 0.42), bv + math.sin(a) * (rv_out - 0.42)
        b_furn.cyl_uvz(lu, lv, z0 + 1.098, z0 + 1.200, 0.014, "BrassGold", segs=8)
        b_furn.cyl_uvz(lu, lv, z0 + 1.208, z0 + 1.242, 0.036, "LightWarm", segs=8)
        b_furn.cyl_uvz(lu, lv, z0 + 1.250, z0 + 1.340, 0.055, "BrassGold", segs=10, r_top=0.024)

    # Central Raw Bar Tiered Stainless & Brass Seafood Tower + Sculpted Glass Backbar Bottles (`ktgy_bhp_01.jpg`!)
    b_furn.cyl_uvz(bu - 0.85, bv, z0 + 0.022, z0 + 1.08, 0.72, "Stainless", segs=20)
    b_furn.cyl_uvz(bu - 0.85, bv, z0 + 1.088, z0 + 1.14, 0.75, "BrassGold", segs=20)
    b_furn.cyl_uvz(bu - 0.85, bv, z0 + 1.148, z0 + 1.38, 0.032, "BrassGold", segs=10)
    b_furn.cyl_uvz(bu - 0.85, bv, z0 + 1.388, z0 + 1.43, 0.44, "Stainless", segs=18)
    b_furn.cyl_uvz(bu - 0.85, bv, z0 + 1.438, z0 + 1.62, 0.024, "BrassGold", segs=10)
    b_furn.cyl_uvz(bu - 0.85, bv, z0 + 1.628, z0 + 1.67, 0.26, "Stainless", segs=16)
    b_furn.box_uvz(bu + 0.35, bu + 2.55, bv - 0.55, bv + 0.55, z0 + 0.022, z0 + 1.05, "WalnutDark", mat_top="BlackMarble")
    for k in range(9):
        bx = bu + 0.52 + k * 0.22
        add_sculpted_bottle(b_furn, bx, bv - 0.18, z0 + 1.058, ("BottleAmber", "BottleRuby", "BottleGreen", "BottleClear")[k % 4], h=0.31)
        add_sculpted_bottle(b_furn, bx, bv + 0.18, z0 + 1.058, ("BottleRuby", "BottleClear", "BottleAmber", "BottleGreen")[k % 4], h=0.34)

    # 20 Plush Curved Navy-Blue Upholstered Barstools orbiting the grand curved bar!
    for i in range(20):
        a = 2.0 * math.pi * i / 20.0
        su = bu + math.cos(a) * (ru_out + 0.44)
        sv = bv + math.sin(a) * (rv_out + 0.44)
        add_curved_barstool(b_furn, su, sv, z0 + 0.018, yaw_deg=math.degrees(a) + 180.0, mat="NavyVelvet")

    # 3. ICONIC SUSPENDED DOUBLE-TIER CURVED BLACK-STEEL BOTTLE GANTRY + TRAILING IVY + 44 UNDULATING GLASS GLOBES!
    z_sh1, z_sh2 = z0 + 2.68, z0 + 3.24
    _add_oval_ring(b_furn, ru_out - 0.42, rv_out - 0.42, ru_out - 0.08, rv_out - 0.08, z_sh1, z_sh1 + 0.045, "SteelDark")
    _add_oval_ring(b_furn, ru_out - 0.42, rv_out - 0.42, ru_out - 0.08, rv_out - 0.08, z_sh2, z_sh2 + 0.045, "SteelDark")
    for i in range(n_seg):
        a0 = 2.0 * math.pi * i / n_seg
        a1 = 2.0 * math.pi * (i + 1) / n_seg
        am = 0.5 * (a0 + a1)
        p0u, p0v = bu + math.cos(a0) * (ru_out - 0.25), bv + math.sin(a0) * (rv_out - 0.25)
        cu_s, cv_s = bu + math.cos(am) * (ru_out - 0.25), bv + math.sin(am) * (rv_out - 0.25)
        if i % 2 == 0:
            z_roof_hit = min(Z_RIDGE - 0.42, roof_z_at_v(p0v) - 0.38)
            b_furn.cyl_uvz(p0u, p0v, z_sh1 + 0.052, z_sh2 - 0.008, 0.018, "SteelDark", segs=6)
            b_furn.cyl_uvz(p0u, p0v, z_sh2 + 0.052, z_roof_hit, 0.018, "SteelDark", segs=6)
        # Rows of sculpted glossy glass liquor bottles cleanly spaced along lower shelf!
        for k_b, frac in enumerate((0.25, 0.50, 0.75)):
            ab = a0 + (a1 - a0) * frac
            btu, btv = bu + math.cos(ab) * (ru_out - 0.25), bv + math.sin(ab) * (rv_out - 0.25)
            bcol = ("BottleAmber", "BottleRuby", "BottleGreen", "BottleClear")[(i + k_b) % 4]
            add_sculpted_bottle(b_furn, btu, btv, z_sh1 + 0.054, bcol, h=0.30, r=0.030)
        # Delicate cascading multi-leaf dark-emerald ivy garlands draping gracefully off upper steel ring (zero round blobs!)
        rng_ivy = random.Random(700 + i)
        for k_l in range(10):
            al = a0 + (a1 - a0) * ((k_l + 0.5) / 10.0)
            rad_off = rng_ivy.uniform(-0.14, 0.18)
            lu = bu + math.cos(al) * (ru_out - 0.24 + rad_off)
            lv = bv + math.sin(al) * (rv_out - 0.24 + rad_off)
            lz = z_sh2 + rng_ivy.uniform(-0.20, 0.14)
            _add_leaf_diamond(
                b_furn, lu, lv, lz,
                rng_ivy.uniform(0.055, 0.095), rng_ivy.uniform(0.085, 0.145), rng_ivy.uniform(0.025, 0.050),
                math.degrees(al) + rng_ivy.uniform(-40, 40), rng_ivy.uniform(-45, 25),
                ("LeafA", "LeafB", "PineDark")[k_l % 3],
            )

    # 44 Smooth-Shaded Glowing Warm-White Spherical Glass Globe Pendants at undulating golf-contour heights!
    for ring_idx, (ru_g, rv_g, n_g) in enumerate(((4.55, 2.48, 28), (3.10, 1.25, 16))):
        for k in range(n_g):
            a = 2.0 * math.pi * k / n_g
            gu, gv = bu + math.cos(a) * ru_g, bv + math.sin(a) * rv_g
            # Rolling golf-course wave height!
            z_globe = z0 + 4.25 + 0.52 * math.sin(2.0 * a + ring_idx * 0.9) + 0.25 * math.cos(3.0 * a)
            z_ceil_g = min(Z_RIDGE - 0.42, roof_z_at_v(gv) - 0.38)
            b_furn.cyl_uvz(gu, gv, z_globe + 0.13, z_ceil_g, 0.008, "SteelDark", segs=6)
            b_furn.sphere_uvz(gu, gv, z_globe, 0.125, 0.125, 0.105, "LightWarm", subdivs=2, smooth=True)


def build_interior_f2(b_arch, b_furn, coll):
    """Build complete Floor 2 BOILERHOUSE PRIME interior (Bar, Host/Wine Wall, Steakhouse Dining, Private Dining & Vaulted Ceiling)."""
    z0 = Z_F2   # 4.35 m
    iu, iv = HALF_U - WALL_T - 0.02, HALF_V - WALL_T - 0.02

    # 1. Floor 2 Structural Slab split cleanly around the Open Grand Stairwell & Two-Story Wine Tower (`u in [-5.2..+1.5], v in [+2.3..+8.3]`)!
    b_arch.box_uvz(-iu, iu, -iv, 2.28, z0 - 0.28, z0, "WalnutFloor", mat_top="WalnutFloor", mat_bot="CeilingWhite")
    b_arch.box_uvz(-iu, -5.22, 2.30, iv, z0 - 0.28, z0, "WalnutFloor", mat_top="WalnutFloor", mat_bot="CeilingWhite")
    b_arch.box_uvz(1.52, iu, 2.30, iv, z0 - 0.28, z0, "WalnutFloor", mat_top="WalnutFloor", mat_bot="CeilingWhite")
    # Also project F2 slab cleanly into both central stone cross-gables!
    b_arch.box_uvz(-4.82, 4.82, -HALF_V - 1.42, -iv - 0.01, z0 - 0.28, z0, "WalnutFloor", mat_top="WalnutFloor", mat_bot="CeilingWhite")
    # Sealed stairwell overlook bronze & horizontal-cable guardrail (`ces_web_05.jpg` & `ces_web_06.jpg`!)
    b_arch.box_uvz(-1.82, 1.50, 2.30, 2.40, z0 + 0.01, z0 + 1.06, "BronzeFrame")  # Top rail support
    for pu in (-1.80, -0.70, 0.40, 1.48):
        b_arch.box_uvz(pu - 0.025, pu + 0.025, 4.78, 4.84, z0 + 0.01, z0 + 1.04, "BronzeFrame")
    b_arch.box_uvz(-1.82, 1.50, 4.77, 4.85, z0 + 1.05, z0 + 1.10, "BronzeFrame")
    for ck in range(6):
        b_arch.cyl_axis_uvz((-1.80, 4.81, z0 + 0.20 + ck * 0.14), (1.48, 4.81, z0 + 0.20 + ck * 0.14), 0.005, "Chrome", segs=6)

    # 2. Moody Steel-Teal Upper Clerestory Frieze Band (`Z = 7.52..7.90`, strictly clear of exterior window boxes!)
    for ua, ub in ((-iu + 0.04, -5.25), (5.25, iu - 0.04)):
        b_arch.box_uvz(ua, ub, iv - 0.12, iv - 0.08, 7.52, 7.90, "TealFrieze")
        b_arch.box_uvz(ua, ub, -iv + 0.08, -iv + 0.12, 7.52, 7.90, "TealFrieze")

    # =========================================================================
    # A. BOILERHOUSE PRIME HOST STAND, SCORECARD ART & 4-BAY WINE CELLAR (`ces_web_04.jpg`, `ktgy_bhp_09.jpg`!)
    # =========================================================================
    # Dark Espresso-Walnut Raised-Panel Backdrop Wall behind Host Stand (`u = +5.75`, `v in [+1.8..+8.2]`)
    _add_p2_v(b_arch, 5.80, 1.80, 8.20, z0, 7.55, mat="WalnutDark")
    b_arch.box_uvz(5.72, 5.88, 1.80, 8.10, 7.56, 8.30, "TealFrieze")
    # Fluted Charcoal & Brushed-Brass Oval Host Podium facing West (-u) toward stair & grand bar!
    add_host_podium(b_furn, 4.85, 5.00, z0, yaw_deg=180.0)
    # Giant Black-Framed Golf Scorecard Collage Mosaic directly behind Host Podium + Brass Picture Light + Twin Tube Sconces!
    b_arch.sign_uvz((5.64, 5.95, z0 + 1.25), (5.64, 4.05, z0 + 1.25),
                    (5.64, 4.05, z0 + 3.45), (5.64, 5.95, z0 + 3.45), "TexScorecardArt")
    b_furn.cyl_axis_uvz((5.48, 4.60, z0 + 3.55), (5.48, 5.40, z0 + 3.55), 0.018, "BrassGold", segs=8)
    add_wall_sconce(b_furn, 5.65, 3.15, z0 + 2.15, face_dir="u_neg")
    add_wall_sconce(b_furn, 5.65, 6.85, z0 + 2.15, face_dir="u_neg")
    # Crisp FORWARD-READING Brushed-Gold 'BOILERHOUSE PRIME' Plaque mounted 100% UNOBSTRUCTED on the solid walnut bar-gallery wall!
    b_arch.box_uvz(-6.102, -6.086, -0.46, 2.46, 6.14, 7.02, "SteelDark")
    b_arch.sign_uvz((-6.078, -0.40, 6.18), (-6.078, 2.40, 6.18), (-6.078, 2.40, 6.98), (-6.078, -0.40, 6.98), "TexBHPSign")
    # Sleek Dark-Bronze Architectural Ridge Beam running beneath vaulted slatted-oak cathedral ceiling!
    b_arch.box_uvz(-iu + 0.2, iu - 0.2, -0.10, 0.10, Z_RIDGE - 0.52, Z_RIDGE - 0.34, "BronzeFrame")

    # =========================================================================
    # B. MONUMENTAL GRAND CURVED COCKTAIL & RAW BAR (`ktgy_bhp_01.jpg`, `ces_web_03/05.jpg`!)
    # =========================================================================
    _build_grand_cocktail_raw_bar(b_arch, b_furn, z0)

    # =========================================================================
    # C. MAIN STEAKHOUSE DINING ROOM (`u in [+6.0..+19.7]`, 1:1 `ktgy_bhp_02.jpg`, `bhp_web_02/03.jpg`!)
    # =========================================================================
    # Iconic Purdue-Plaid Carpet (`TexPlaidCarpet`) laid flush across entire Dining Room!
    b_arch.box_uvz(6.0, 19.75, -8.25, 8.25, z0 + 0.008, z0 + 0.016, "TexPlaidCarpet")
    # SCULPTURAL LAYERED CIRCULAR WALNUT & AMBER-COVE CEILING SOFFIT (`ktgy_bhp_02.jpg` top!)
    b_arch.box_uvz(5.90, 19.75, -8.30, 8.30, 7.95, 8.18, "CeilingDark")  # Flat moody acoustic ceiling over dining wing
    dc_u, dc_v = 13.0, -0.4
    b_arch.cyl_uvz(dc_u, dc_v, 7.75, 7.94, 4.95, "WalnutFloor", segs=32)  # Outer warm walnut recessed drum
    b_arch.cyl_uvz(dc_u, dc_v, 7.718, 7.742, 4.78, "LightAmber", segs=28) # Outer amber cove glow ring
    b_arch.cyl_uvz(dc_u, dc_v, 7.54, 7.710, 3.25, "CeilingDark", segs=28) # Middle floating dark ring
    b_arch.cyl_uvz(dc_u, dc_v, 7.50, 7.532, 2.05, "LightAmber", segs=24)  # Inner amber cove glow ring
    # Recessed warm LED ceiling downlights ringing the dark charcoal dining soffit!
    for dl_u in (7.4, 11.0, 14.8, 18.2):
        for dl_v in (-6.8, 6.2):
            b_arch.cyl_uvz(dl_u, dl_v, 7.91, 7.94, 0.13, "BronzeFrame", segs=12)
            b_arch.cyl_uvz(dl_u, dl_v, 7.895, 7.905, 0.10, "LightWarm", segs=10)
    # Backlit Purdue Pennant Cubbies & Glowing Brass-Mesh Private Whiskey Lockers STRICTLY on solid North wall piers (ZERO window overlap!)
    # Solid piers between NE windows (`u=9.2` & `u=14.4`): `[6.0..7.8]`, `[10.6..13.0]`, `[15.8..19.6]`!
    for cu_c in (6.95, 11.20, 12.45):
        b_arch.box_uvz(cu_c - 0.50, cu_c + 0.50, 8.05, 8.20, z0 + 1.48, z0 + 2.86, "WalnutDark")
        b_arch.sign_uvz((cu_c - 0.43, 8.03, z0 + 1.56), (cu_c + 0.43, 8.03, z0 + 1.56),
                        (cu_c + 0.43, 8.03, z0 + 2.78), (cu_c - 0.43, 8.03, z0 + 2.78), "TexCubbyPennant")
    # Glowing Brass-Mesh Private Whiskey Locker Wall centered cleanly on huge `[15.8..19.6]` solid pier (`bhp_web_02.jpg`!)
    b_arch.box_uvz(15.95, 19.35, 8.02, 8.22, z0 + 1.24, z0 + 3.16, "WalnutDark")
    b_arch.sign_uvz((16.06, 8.00, z0 + 1.32), (19.24, 8.00, z0 + 1.32),
                    (19.24, 8.00, z0 + 3.08), (16.06, 8.00, z0 + 3.08), "TexWhiskeyLockers")
    # Deep Emerald-Teal Pleated Velvet Drapery along East Wall (`u = +19.55`, `ktgy_bhp_02.jpg` right!)
    add_pleated_drape_uvz(b_furn, 19.55, 3.2, z0 + 0.02, 7.90, width=7.2, along="v", mat="EmeraldDrape")
    # Plush Channel-Tufted Teal-Velvet Banquette Booths + Grounded Pedestal Tables w/ Place Settings (`ktgy_bhp_02.jpg`!)
    for bu_b in (8.8, 12.8, 17.4):
        add_tufted_banquette_booth(b_furn, bu_b, 7.45, z0 + 0.018, length=2.65, depth=0.86, double_sided=False, mat="TealVelvet")
        # Grounded black-steel pedestal base & column + crisp draped white-tablecloth tabletop + plates, wine glasses & candle!
        b_furn.cyl_uvz(bu_b, 6.24, z0 + 0.026, z0 + 0.056, 0.34, "SteelDark", segs=14)
        b_furn.cyl_uvz(bu_b, 6.24, z0 + 0.064, z0 + 0.41, 0.075, "SteelDark", segs=10)
        b_furn.box_uvz(bu_b - 0.74, bu_b + 0.74, 5.76, 6.72, z0 + 0.42, z0 + 0.76, "TableLinen")
        b_furn.cyl_uvz(bu_b, 6.24, z0 + 0.768, z0 + 0.85, 0.036, "LightAmber", segs=10)
        for du_p in (-0.38, 0.38):
            for dv_p in (-0.24, 0.24):
                b_furn.cyl_uvz(bu_b + du_p, 6.24 + dv_p, z0 + 0.768, z0 + 0.784, 0.11, "Porcelain", segs=14)
                b_furn.cyl_uvz(bu_b + du_p + 0.16, 6.24 + dv_p, z0 + 0.768, z0 + 0.855, 0.008, "Chrome", segs=6)
                b_furn.cyl_uvz(bu_b + du_p + 0.16, 6.24 + dv_p, z0 + 0.862, z0 + 0.94, 0.032, "Porcelain", segs=10, r_top=0.026)
        add_velvet_dining_chair(b_furn, bu_b - 0.42, 5.24, z0 + 0.018, yaw_deg=90.0, mat="TealVelvet")
        add_velvet_dining_chair(b_furn, bu_b + 0.42, 5.24, z0 + 0.018, yaw_deg=90.0, mat="TealVelvet")
    # Center Back-to-Back Channel-Tufted Teal Velvet Island Banquette (`u in [+11.4..+16.4], v = +0.8`)
    add_tufted_banquette_booth(b_furn, 13.9, 0.80, z0 + 0.018, length=5.0, depth=1.18, double_sided=True, mat="TealVelvet")
    # 6 White-Tablecloth Steakhouse Dining Table Sets w/ Wine Glasses & Teal Velvet Armchairs!
    for tu, tv in ((8.6, 2.2), (8.6, -2.4), (8.6, -5.8), (12.8, -4.4), (16.6, -4.4), (16.6, -1.0)):
        add_steakhouse_table_set(b_furn, tu, tv, z0 + 0.018, size=1.10, n_chairs=4, chair_mat="TealVelvet")

    # =========================================================================
    # D. PRIVATE DINING ROOM & EXECUTIVE BOARDROOM (`u in [-19.7..-6.2]`, `ces_web_03.jpg` left!)
    # =========================================================================
    # Dark Walnut Portal Wall w/ Glowing Overhead Book-Display Transom + Sloped Upper Gable Cap sealing cleanly to vaulted oak roof!
    _add_p2_v(b_arch, -6.20, -8.25, -4.20, z0, 7.55, mat="WalnutDark")
    _add_p2_v(b_arch, -6.20, -1.20, 8.25, z0, 7.55, mat="WalnutDark")
    # Sloped dark-walnut gable filler sealing from Z=7.56 straight up to the vaulted oak roof (ZERO dark ceiling gap in 01_int/02_int!)
    for sv_g in (-1.0, 1.0):
        va_g, vb_g = (0.12, 8.22) if sv_g > 0 else (-8.22, -0.12)
        za_g = Z_RIDGE - 0.54 if sv_g > 0 else roof_z_at_v(8.22) - 0.26
        zb_g = roof_z_at_v(8.22) - 0.26 if sv_g > 0 else Z_RIDGE - 0.54
        pts_g = [
            uvz(-6.29, va_g, 7.56), uvz(-6.11, va_g, 7.56), uvz(-6.11, vb_g, 7.56), uvz(-6.29, vb_g, 7.56),
            uvz(-6.29, va_g, za_g), uvz(-6.11, va_g, za_g), uvz(-6.11, vb_g, zb_g), uvz(-6.29, vb_g, zb_g),
        ]
        vs_g = [b_arch.bm.verts.new(pt) for pt in pts_g]
        mi_w = b_arch._mid("WalnutDark")
        for idxs in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)):
            f = b_arch.bm.faces.new([vs_g[i] for i in idxs])
            f.material_index = mi_w
    b_arch.box_uvz(-6.30, -6.10, -4.18, -1.22, z0 + 2.55, z0 + 3.20, "WalnutDark")
    # Glowing overhead book shelf niche inside portal transom!
    b_arch.box_uvz(-6.32, -6.08, -4.10, -1.30, z0 + 2.62, z0 + 2.70, "LightAmber")
    for bk in range(18):
        bv = -4.00 + bk * 0.145
        b_furn.box_uvz(-6.26, -6.12, bv, bv + 0.09, z0 + 2.71, z0 + 2.98 + (bk % 3) * 0.05,
                       ("BottleRuby", "PurdueGold", "NavyVelvet", "TableLinen")[bk % 4])
    add_wall_sconce(b_furn, -6.10, -4.85, z0 + 2.05, face_dir="u_pos")
    add_wall_sconce(b_furn, -6.10, 2.95, z0 + 2.05, face_dir="u_pos")
    # Emerald Velvet Drapes framing Private Dining Room
    add_pleated_drape_uvz(b_furn, -6.45, -4.45, z0 + 0.02, z0 + 2.52, width=0.95, along="v", mat="EmeraldDrape")
    add_pleated_drape_uvz(b_furn, -19.55, -0.5, z0 + 0.02, 7.60, width=7.5, along="v", mat="EmeraldDrape")
    # Long 12-Seat Dark Walnut Executive Private Dining Boardroom Table w/ Charger Plates, Wine Glasses & Brass Centerpieces!
    b_furn.box_uvz(-16.4, -10.0, -2.55, -0.65, z0 + 0.72, z0 + 0.78, "WalnutDark")
    for lu in (-15.2, -13.2, -11.2):
        b_furn.cyl_uvz(lu, -1.60, z0 + 0.012, z0 + 0.71, 0.22, "WalnutDark", segs=14)
        # Glowing brass & amber table centerpiece trio along center runner!
        b_furn.cyl_uvz(lu, -1.60, z0 + 0.788, z0 + 0.81, 0.14, "BrassGold", segs=14)
        b_furn.cyl_uvz(lu, -1.60, z0 + 0.818, z0 + 0.94, 0.040, "LightAmber", segs=10)
    for k in range(5):
        cu_ch = -15.6 + k * 1.20
        add_velvet_dining_chair(b_furn, cu_ch, -3.05, z0, yaw_deg=90.0, mat="CharcoalVelvet")
        add_velvet_dining_chair(b_furn, cu_ch, -0.15, z0, yaw_deg=-90.0, mat="CharcoalVelvet")
        # Executive dining charger plates & stemmed wine glasses at all 10 side seats!
        for pv_s in (-2.26, -0.94):
            b_furn.cyl_uvz(cu_ch, pv_s, z0 + 0.788, z0 + 0.804, 0.13, "Porcelain", segs=14)
            b_furn.cyl_uvz(cu_ch + 0.18, pv_s, z0 + 0.788, z0 + 0.875, 0.008, "Chrome", segs=6)
            b_furn.cyl_uvz(cu_ch + 0.18, pv_s, z0 + 0.882, z0 + 0.96, 0.032, "Porcelain", segs=10, r_top=0.026)
    add_velvet_dining_chair(b_furn, -16.95, -1.60, z0, yaw_deg=0.0, mat="CharcoalVelvet")
    add_velvet_dining_chair(b_furn, -9.45, -1.60, z0, yaw_deg=180.0, mat="CharcoalVelvet")
    # Continuous dark-walnut baseboards & vertical brass sconces in Private Dining Room
    b_arch.box_uvz(-19.72, -6.32, 8.20, 8.28, z0 + 0.012, z0 + 0.14, "WalnutDark")
    b_arch.box_uvz(-19.72, -6.32, -8.28, -8.20, z0 + 0.012, z0 + 0.14, "WalnutDark")
    add_wall_sconce(b_furn, -19.55, -5.0, z0 + 2.15, face_dir="u_pos")
    add_wall_sconce(b_furn, -19.55, 4.2, z0 + 2.15, face_dir="u_pos")
    # Two-Sided Open Fieldstone & Honed Black-Marble Hearth Fireplace ALIGNED ON SOLID PIER CLEAR OF NE WINDOWS & EXTENDING FULL HEIGHT TO VAULTED ROOF!
    fu0, fu1, fv0, fv1 = -12.80, -10.50, 3.10, 4.20
    b_arch.box_uvz(fu0, fu1, fv0, fv1, z0 + 0.012, z0 + 0.56, "BlackMarble")
    b_arch.box_uvz(fu0, fu0 + 0.52, fv0, fv1, z0 + 0.57, z0 + 1.54, "Fieldstone")
    b_arch.box_uvz(fu1 - 0.52, fu1, fv0, fv1, z0 + 0.57, z0 + 1.54, "Fieldstone")
    # Dark-bronze steel hearth lintel across firebox opening
    b_arch.box_uvz(fu0 + 0.53, fu1 - 0.53, fv0 + 0.02, fv1 - 0.02, z0 + 1.46, z0 + 1.54, "BronzeFrame")
    # Full-height sloped-top fieldstone chimney breast rising all the way to the vaulted oak ceiling (`Z ~ 12.1..13.0 m`)!
    z_ch_v0 = roof_z_at_v(fv0) - 0.24
    z_ch_v1 = roof_z_at_v(fv1) - 0.24
    pts_ch = [
        uvz(fu0, fv0, z0 + 1.55), uvz(fu1, fv0, z0 + 1.55), uvz(fu1, fv1, z0 + 1.55), uvz(fu0, fv1, z0 + 1.55),
        uvz(fu0, fv0, z_ch_v0),   uvz(fu1, fv0, z_ch_v0),   uvz(fu1, fv1, z_ch_v1),   uvz(fu0, fv1, z_ch_v1),
    ]
    vs_ch = [b_arch.bm.verts.new(pt) for pt in pts_ch]
    mi_fs = b_arch._mid("Fieldstone")
    for idxs in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)):
        f = b_arch.bm.faces.new([vs_ch[i] for i in idxs])
        f.material_index = mi_fs
    # Sleek matte-bronze ceiling collar hood trimming chimney into vaulted oak ceiling
    b_arch.box_uvz(fu0 - 0.06, fu1 + 0.06, fv0 - 0.06, fv1 + 0.06, z_ch_v1 - 0.22, z_ch_v1 - 0.06, "BronzeFrame")
    # Glowing amber ember bed & charred walnut fireplace logs visible from BOTH sides!
    b_furn.box_uvz(fu0 + 0.62, fu1 - 0.62, fv0 + 0.25, fv1 - 0.25, z0 + 0.57, z0 + 0.66, "FireGlow")
    for dy_l in (-0.12, 0.0, 0.12):
        b_furn.cyl_axis_uvz((fu0 + 0.72, 3.65 + dy_l, z0 + 0.72), (fu1 - 0.72, 3.65 - dy_l * 0.6, z0 + 0.78), 0.055, "WalnutDark", segs=8)
    # Suspended Warm Linear Chandelier over Private Dining Boardroom Table + Framed Course Art!
    b_furn.box_uvz(-15.5, -10.9, -1.78, -1.42, z0 + 2.85, z0 + 2.95, "BrassGold")
    b_furn.box_uvz(-15.4, -11.0, -1.72, -1.48, z0 + 2.81, z0 + 2.842, "LightWarm")
    b_furn.cyl_uvz(-14.8, -1.60, z0 + 2.96, 8.20, 0.014, "SteelDark", segs=6)
    b_furn.cyl_uvz(-11.6, -1.60, z0 + 2.96, 8.20, 0.014, "SteelDark", segs=6)
    b_arch.sign_uvz((-17.8, 8.22, z0 + 1.40), (-15.2, 8.22, z0 + 1.40),
                    (-15.2, 8.22, z0 + 3.15), (-17.8, 8.22, z0 + 3.15), "TexCourseMap")

    # Invisible native Cycles AREA lights illuminating EVERY Floor 2 Boilerhouse Prime zone!
    f2_lights = [
        ("L_F2_Bar1",      (0.2, -2.0, z0 + 4.4), 7.5, 4.8, 1600.0, (1.0, 0.90, 0.74)),
        ("L_F2_Bar2",      (0.2, -5.8, z0 + 3.8), 6.0, 3.0, 900.0, (1.0, 0.93, 0.80)),
        ("L_F2_Host",      (3.5, 5.0, z0 + 3.5), 3.6, 4.0, 850.0, (1.0, 0.91, 0.76)),
        ("L_F2_Dining1",   (9.5, 1.5, z0 + 3.0), 5.0, 6.0, 1150.0, (1.0, 0.91, 0.76)),
        ("L_F2_Dining2",   (15.5, 1.5, z0 + 3.0), 5.0, 6.0, 1150.0, (1.0, 0.91, 0.76)),
        ("L_F2_Dining3",   (12.5, -4.5, z0 + 3.0), 7.0, 4.0, 1050.0, (1.0, 0.92, 0.78)),
        ("L_F2_PDR1",      (-13.2, -1.6, z0 + 3.4), 7.5, 4.5, 1150.0, (1.0, 0.91, 0.76)),
        ("L_F2_PDR2",      (-13.0, 4.5, z0 + 3.4), 6.0, 4.0, 850.0, (1.0, 0.90, 0.74)),
    ]
    for nm, (lu, lv, lz), su, sv, en, col in f2_lights:
        add_invisible_area_light_uvz(coll, nm, lu, lv, lz, su, sv, en, color=col)
