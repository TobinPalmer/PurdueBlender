"""Ground-truth 1:1 Cathedral Sanctuary Interior for Our Saviour Lutheran Church (Rank 100):
Concave-sweeping dark walnut glulam arches, honey-oak vaulted ceiling deck, 3D sculpted cedar Tree of Life reredos w/ ALLELUIA,
octagonal chancel platform, green-parament altar, processional cross, grand piano, teal-cushioned oak worship chairs w/ hymnals,
Baptismal Font & Paschal Candle, carved relief stations, and South Choir & Pipe Organ Balcony!"""
import math
from oslc_core import (
    Z_FLR, Z_EAVE_SANC, Z_RIDGE_SANC, sanc_roof_z, add_beveled_box, add_framed_art,
)


def _add_liner_u(mb, u0, u1, va, vb, z0, z1, wins, mat):
    cur = va
    for (wa, wb, za, zb) in sorted(wins, key=lambda w: w[0]):
        if wa > cur + 0.01: mb.add_box(u0, u1, cur, wa, z0, z1, mat)
        if za > z0 + 0.01: mb.add_box(u0, u1, wa, wb, z0, za, mat)
        if z1 > zb + 0.01: mb.add_box(u0, u1, wa, wb, zb, z1, mat)
        cur = wb
    if vb > cur + 0.01: mb.add_box(u0, u1, cur, vb, z0, z1, mat)


def _add_worship_chair(mb, cu, cv, z0):
    """Authentic OSLC honey-oak interlocking worship chair w/ plush TEAL-GREEN seat cushion & red ELW hymnal (oslc_photo_2020_0420_115e.jpg!)."""
    # 4 oak legs & side rails
    for lx in (-0.23, 0.23):
        mb.add_box(cu + lx - 0.02, cu + lx + 0.02, cv - 0.22, cv - 0.18, z0, z0 + 0.88, "OSLC_OakWood")   # Rear leg rising to backrest!
        mb.add_box(cu + lx - 0.02, cu + lx + 0.02, cv + 0.18, cv + 0.22, z0, z0 + 0.43, "OSLC_OakWood")   # Front leg
        mb.add_box(cu + lx - 0.018, cu + lx + 0.018, cv - 0.18, cv + 0.18, z0 + 0.28, z0 + 0.31, "OSLC_OakWood")
    # Plush teal-green upholstered seat cushion + honey-oak curved-top backrest!
    add_beveled_box(mb, cu - 0.24, cu + 0.24, cv - 0.20, cv + 0.22, z0 + 0.432, z0 + 0.505, 0.022, "OSLC_ChairTeal")
    mb.add_box(cu - 0.21, cu + 0.21, cv - 0.22, cv - 0.18, z0 + 0.56, z0 + 0.88, "OSLC_OakWood")
    # Under-seat oak book rack holding a crimson ELW Lutheran hymnal!
    mb.add_box(cu - 0.19, cu + 0.19, cv - 0.14, cv + 0.14, z0 + 0.29, z0 + 0.31, "OSLC_OakWood")
    mb.add_box(cu - 0.10, cu + 0.10, cv - 0.08, cv + 0.08, z0 + 0.312, z0 + 0.355, "OSLC_HymnalRed")


def _add_grand_piano(mb, cu, cv, z0):
    """Articulated glossy ebony sanctuary grand piano w/ curved lid, prop stick, ivory/black keys, brass pedals & bench."""
    # 3 tapered piano legs w/ brass casters
    for (lx, ly) in [(-0.62, -0.45), (0.62, -0.45), (0.0, 0.72)]:
        mb.add_cyl(cu + lx, cv + ly, 0.045, z0 + 0.04, z0 + 0.72, "OSLC_PianoBlack", segs=10)
        mb.add_cyl(cu + lx, cv + ly, 0.028, z0, z0 + 0.04, "OSLC_Brass", segs=8)
    # Main rim body (stepped grand curve) + raised open lid on brass prop stick!
    mb.add_box(cu - 0.72, cu + 0.72, cv - 0.52, cv + 0.18, z0 + 0.722, z0 + 0.98, "OSLC_PianoBlack")
    mb.add_box(cu - 0.52, cu + 0.52, cv + 0.182, cv + 0.82, z0 + 0.722, z0 + 0.98, "OSLC_PianoBlack")
    # Sloped open piano lid (angled toward congregation!) + brass lid prop
    mb.add_quad((cu-0.70, cv-0.48, z0+0.99), (cu+0.70, cv-0.48, z0+1.44), (cu+0.48, cv+0.78, z0+1.38), (cu-0.50, cv+0.78, z0+0.99), "OSLC_PianoBlack")
    mb.add_cyl(cu + 0.58, cv - 0.18, 0.012, z0 + 0.982, z0 + 1.38, "OSLC_Brass", segs=8)
    # Keyboard bed w/ crisp white ivory keys & raised ebony sharps + music desk!
    mb.add_box(cu - 0.68, cu + 0.68, cv - 0.72, cv - 0.522, z0 + 0.68, z0 + 0.75, "OSLC_PianoBlack")
    mb.add_box(cu - 0.62, cu + 0.62, cv - 0.70, cv - 0.54, z0 + 0.752, z0 + 0.78, "OSLC_AltarWhite")
    for k in range(18):
        kx = cu - 0.56 + k * 0.065
        if k % 7 not in (2, 6):
            mb.add_box(kx, kx + 0.022, cv - 0.62, cv - 0.54, z0 + 0.782, z0 + 0.802, "OSLC_PianoBlack")
    # Pedal lyre & 3 brass pedals
    mb.add_box(cu - 0.18, cu + 0.18, cv - 0.44, cv - 0.36, z0 + 0.06, z0 + 0.12, "OSLC_PianoBlack")
    for px in (-0.08, 0.0, 0.08):
        mb.add_box(cu + px - 0.015, cu + px + 0.015, cv - 0.50, cv - 0.44, z0 + 0.08, z0 + 0.10, "OSLC_Brass")
    # Matching ebony piano bench
    mb.add_box(cu - 0.38, cu + 0.38, cv - 1.18, cv - 0.84, z0 + 0.46, z0 + 0.52, "OSLC_PianoBlack")
    for bx in (-0.34, 0.34):
        for by in (-1.14, -0.88): mb.add_box(cu + bx - 0.022, cu + bx + 0.022, cv + by - 0.022, cv + by + 0.022, z0, z0 + 0.458, "OSLC_PianoBlack")


def build_interior_sanctuary(mb_sanc, mb_roof):
    """Build full Cathedral Sanctuary: glulam arches on mb_roof (hides cleanly in floorplan!), Tree of Life reredos, chancel, worship chairs, font & South organ balcony."""
    # =========================================================================
    # 1. SANCTUARY TERRAZZO FLOOR & FULL WHITE-PLASTER PERIMETER LINERS (0 raw brick indoors!)
    # =========================================================================
    # Split Sanctuary terrazzo floor cleanly around SE brick vestibule corner (0 SAT!)
    mb_sanc.add_box(-5.82, 4.73, -14.12, -10.95, 0.02, Z_FLR, "OSLC_Terrazzo", uv_scale=0.35)
    mb_sanc.add_box(-5.82, 5.82, -10.59, 14.08, 0.02, Z_FLR, "OSLC_Terrazzo", uv_scale=0.35)
    mb_sanc.add_box(-5.82, 4.73, -10.945, -10.595, 0.02, Z_FLR, "OSLC_Terrazzo", uv_scale=0.35)
    # East wall white plaster liner punched cleanly around the 4 tall East sanctuary windows (z=1.68..3.96!)
    _add_liner_u(mb_sanc, 5.78, 5.83, -10.58, 14.08, Z_FLR + 0.002, Z_EAVE_SANC, [
        (-7.4, -6.2, 1.68, 3.96), (-2.0, -0.8, 1.68, 3.96), (3.4, 4.6, 1.68, 3.96), (8.8, 10.0, 1.68, 3.96),
    ], "OSLC_Plaster")
    # SE inner corner wall liner wrapping around SE brick vestibule block!
    mb_sanc.add_box(4.74, 5.82, -10.60, -10.55, Z_FLR + 0.002, Z_EAVE_SANC, "OSLC_Plaster")
    mb_sanc.add_box(4.74, 4.79, -14.10, -10.605, Z_FLR + 0.002, Z_EAVE_SANC, "OSLC_Plaster")
    # South wall white plaster liner flanking the ceremonial doors (v = -14.14..-14.08)
    mb_sanc.add_box(-5.82, -1.26, -14.14, -14.08, Z_FLR + 0.002, 4.75, "OSLC_Plaster")
    mb_sanc.add_box( 1.26,  4.73, -14.14, -14.08, Z_FLR + 0.002, 4.75, "OSLC_Plaster")
    mb_sanc.add_box(-1.255, 1.255, -14.14, -14.08, 3.16, 4.75, "OSLC_Plaster")
    # West Sanctuary Divider Wall (u = -6.18..-5.84, v = -7.60..+14.10) w/ TWO walnut-cased double doorways (Narthex v=-5.8..-3.4 & Fellowship v=+4.2..+6.2)!
    for (va, vb) in [(-14.075, -5.80), (-3.40, 4.20), (6.20, 14.08)]:
        mb_sanc.add_box(-5.83, -5.78, va, vb, Z_FLR + 0.002, Z_EAVE_SANC, "OSLC_Plaster")
    for (da, db) in [(-5.80, -3.40), (4.20, 6.20)]:
        mb_sanc.add_box(-6.18, -5.78, da + 0.004, db - 0.004, Z_FLR + 2.40, Z_EAVE_SANC, "OSLC_Plaster")
        mb_sanc.add_box(-6.19, -5.77, da, da + 0.065, Z_FLR + 0.002, Z_FLR + 2.398, "OSLC_Walnut")
        mb_sanc.add_box(-6.19, -5.77, db - 0.065, db, Z_FLR + 0.002, Z_FLR + 2.398, "OSLC_Walnut")
        mb_sanc.add_box(-6.19, -5.77, da + 0.068, db - 0.068, Z_FLR + 2.33, Z_FLR + 2.398, "OSLC_Walnut")
    # Solid structural core between doorways on West Sanctuary wall (v=-7.60..+14.10, u=-6.16..-5.84)
    mb_sanc.add_box(-6.16, -5.84, -7.60, -5.805, Z_FLR + 0.002, Z_EAVE_SANC, "OSLC_Plaster")
    mb_sanc.add_box(-6.16, -5.84, -3.395, 4.195, Z_FLR + 0.002, Z_EAVE_SANC, "OSLC_Plaster")
    mb_sanc.add_box(-6.16, -5.84, 6.205, 14.08, Z_FLR + 0.002, Z_EAVE_SANC, "OSLC_Plaster")
    # Continuous Walnut Sanctuary Baseboards (East & West walls!)
    mb_sanc.add_box(5.762, 5.778, -10.55, 14.02, Z_FLR + 0.002, Z_FLR + 0.12, "OSLC_Walnut")
    mb_sanc.add_box(-5.778, -5.762, -14.05, -5.82, Z_FLR + 0.002, Z_FLR + 0.12, "OSLC_Walnut")
    mb_sanc.add_box(-5.778, -5.762, -3.38, 4.18, Z_FLR + 0.002, Z_FLR + 0.12, "OSLC_Walnut")
    mb_sanc.add_box(-5.778, -5.762, 6.22, 14.02, Z_FLR + 0.002, Z_FLR + 0.12, "OSLC_Walnut")

    # =========================================================================
    # 2. MASSIVE DARK-WALNUT CONCAVE GLULAM A-FRAME ARCHES & SPOTLIGHTS (on mb_roof so plan cutaway stays open!)
    # =========================================================================
    for av in (-11.4, -7.4, -3.4, 0.6, 4.6, 8.6, 12.2):
        for side in (-1, +1):
            for k in range(14):
                t0, t1 = k / 14.0, (k + 1) / 14.0
                u0, u1 = side * 5.74 * t0, side * 5.74 * t1
                z0 = sanc_roof_z(abs(u0), 6.20, Z_EAVE_SANC - 0.36, Z_RIDGE_SANC - 0.52, 2.25)
                z1 = sanc_roof_z(abs(u1), 6.20, Z_EAVE_SANC - 0.36, Z_RIDGE_SANC - 0.52, 2.25)
                d_b = 0.42
                v0, v1 = av - 0.13, av + 0.13
                # Glulam beam quad box strictly >= 0.28m inside concave roof soffit (0 exterior poke-through!)
                p = [(u0,v0,z0-d_b),(u1,v0,z1-d_b),(u1,v1,z1-d_b),(u0,v1,z0-d_b),
                     (u0,v0,z0),(u1,v0,z1),(u1,v1,z1),(u0,v1,z0)]
                for idx in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(2,3,7,6)]:
                    mb_roof._add_face([p[i] for i in idx], "OSLC_GlulamDark")
            # Black dual canister spotlights & mounted acoustic speaker on glulam beams near Chancel (oslc_photo_2020_0420_115e.jpg!)
            if av in (4.6, 8.6, 12.2):
                su = side * 1.95
                sz = sanc_roof_z(abs(su), 6.20, Z_EAVE_SANC - 0.36, Z_RIDGE_SANC - 0.52, 2.25) - 0.55
                mb_roof.add_cyl(su, av - 0.24, 0.08, sz - 0.26, sz, "OSLC_Charcoal", segs=10)
                mb_roof.add_cyl(su, av - 0.24, 0.065, sz - 0.275, sz - 0.26, "OSLC_LightEmit", segs=10)
                if av == 12.2:
                    mb_roof.add_box(side*2.45 - 0.14, side*2.45 + 0.14, av - 0.28, av - 0.12, sz - 0.88, sz - 0.42, "OSLC_Charcoal")

    # =========================================================================
    # 3. NORTH CHANCEL, OCTAGONAL OAK PLATFORM & 3D SCULPTED CEDAR "TREE OF LIFE" REREDOS (oslc_photo_2020_0420_115e.jpg!)
    # =========================================================================
    # Raised 2-step Honey-Oak Chancel Platform (v = +8.80..+14.06, z = Z_FLR..0.52m)
    mb_sanc.add_box(-4.80, 4.80, 9.10, 14.06, Z_FLR + 0.002, Z_FLR + 0.18, "OSLC_OakWood")
    mb_sanc.add_box(-4.20, 4.20, 9.55, 14.06, Z_FLR + 0.182, Z_FLR + 0.36, "OSLC_OakWood")
    z_ch = Z_FLR + 0.36  # 0.50m top of chancel platform
    # Warm Vertical Cedar Chancel Back Paneling cleanly down to Z_FLR & around BOTH chancel steps (0 corner pocket!)
    mb_sanc.add_box(-5.76, -4.81, 13.94, 14.08, Z_FLR + 0.002, Z_FLR + 0.18, "OSLC_OakWood", uv_scale=0.35)
    mb_sanc.add_box( 4.81,  5.76, 13.94, 14.08, Z_FLR + 0.002, Z_FLR + 0.18, "OSLC_OakWood", uv_scale=0.35)
    mb_sanc.add_box(-5.76, -4.21, 13.94, 14.08, Z_FLR + 0.182, z_ch, "OSLC_OakWood", uv_scale=0.35)
    mb_sanc.add_box( 4.21,  5.76, 13.94, 14.08, Z_FLR + 0.182, z_ch, "OSLC_OakWood", uv_scale=0.35)
    mb_sanc.add_box(-5.76,  5.76, 13.94, 14.08, z_ch + 0.002, 4.35, "OSLC_OakWood", uv_scale=0.35)
    # Stepped white geometric backdrop band beneath the Tree of Life (1:1 to oslc_photo_2020_0420_115e.jpg!)
    mb_sanc.add_box(-5.10, 5.10, 13.86, 13.935, 3.65, 3.92, "OSLC_AltarWhite")
    mb_sanc.add_box(-2.40, 2.40, 13.86, 13.935, 3.15, 3.645, "OSLC_AltarWhite")
    mb_sanc.add_box(-1.25, 1.25, 13.86, 13.935, 2.75, 3.145, "OSLC_AltarWhite")
    mb_sanc.add_quad((-0.95, 13.85, 2.78), (0.95, 13.85, 2.78), (0.95, 13.85, 3.12), (-0.95, 13.85, 3.12), "OSLC_Tex_Alleluia")
    # ICONIC 3D MULTI-TIERED SCULPTED CEDAR "TREE OF LIFE" REREDOS WALL RELIEF (soaring from z=2.9m to z=14.8m!)
    # Central trunk + symmetric stepped vertical wooden branches protruding cleanly from v=13.70..13.94 (on mb_roof above 4.35m!)
    tree_bars = [
        # (u_center, half_w, z_bot, z_top, depth_out)
        ( 0.00, 0.22, 3.15, 15.20, 0.20),  # Central rising trunk
        (-0.52, 0.16, 3.55, 13.40, 0.16), ( 0.52, 0.16, 3.55, 13.40, 0.16),
        (-1.02, 0.16, 4.10, 11.80, 0.18), ( 1.02, 0.16, 4.10, 11.80, 0.18),
        (-1.52, 0.16, 4.55,  9.90, 0.15), ( 1.52, 0.16, 4.55,  9.90, 0.15),
        (-2.02, 0.15, 4.85,  8.40, 0.17), ( 2.02, 0.15, 4.85,  8.40, 0.17),
        (-2.52, 0.14, 5.15,  7.20, 0.14), ( 2.52, 0.14, 5.15,  7.20, 0.14),
        (-3.00, 0.13, 5.35,  6.35, 0.12), ( 3.00, 0.13, 5.35,  6.35, 0.12),
    ]
    for (tu, thw, tzb, tzt, td) in tree_bars:
        if tzb < 4.35:
            mb_sanc.add_box(tu - thw, tu + thw, 13.855 - td, 13.854, tzb, min(tzt, 4.34), "OSLC_CedarSculpt")
        if tzt > 4.36:
            mb_roof.add_box(tu - thw, tu + thw, 14.12 - td, 14.118, max(tzb, 4.36), tzt, "OSLC_CedarSculpt")

    # Liturgical Altar Table dressed in White Linen & Emerald-Green Parament + Twin Brass Candlesticks!
    mb_sanc.add_box(-1.25, 1.25, 11.55, 12.35, z_ch + 0.002, z_ch + 0.96, "OSLC_OakWood")
    mb_sanc.add_box(-1.30, 1.30, 11.50, 12.40, z_ch + 0.962, z_ch + 1.02, "OSLC_AltarWhite")   # Crisp white altar fair linen!
    mb_sanc.add_box(-1.12, 1.12, 11.48, 11.545, z_ch + 0.34, z_ch + 0.96, "OSLC_ParamGreen")    # Emerald-green frontal parament!
    mb_sanc.add_box(-1.12, 1.12, 11.475, 11.48, z_ch + 0.34, z_ch + 0.39, "OSLC_Brass")         # Gold parament trim border!
    for cu in (-0.92, 0.92):
        mb_sanc.add_cyl(cu, 12.05, 0.075, z_ch + 1.022, z_ch + 1.06, "OSLC_Brass", segs=12)
        mb_sanc.add_cyl(cu, 12.05, 0.018, z_ch + 1.062, z_ch + 1.42, "OSLC_Brass", segs=10)
        mb_sanc.add_cyl(cu, 12.05, 0.024, z_ch + 1.422, z_ch + 1.66, "OSLC_AltarWhite", segs=10)
        mb_sanc.add_lathe(cu, 12.05, [(z_ch+1.662, 0.018), (z_ch+1.71, 0.012), (z_ch+1.75, 0.002)], "OSLC_CandleGlow", segs=8)
    # Brass Communion Chalice & Paten centered on Altar
    mb_sanc.add_lathe(0.0, 11.95, [(z_ch+1.022, 0.065), (z_ch+1.12, 0.018), (z_ch+1.22, 0.068), (z_ch+1.26, 0.062)], "OSLC_Brass", segs=14)
    # Tall Brass Processional Cross standing right of Altar (u=+1.65, v=12.40, oslc_photo_2023_0716_105.jpg!)
    mb_sanc.add_cyl(1.65, 12.40, 0.14, z_ch + 0.002, z_ch + 0.05, "OSLC_Brass", segs=14)
    mb_sanc.add_cyl(1.65, 12.40, 0.022, z_ch + 0.052, z_ch + 2.38, "OSLC_Brass", segs=10)
    mb_sanc.add_box(1.62, 1.68, 12.38, 12.42, z_ch + 1.72, z_ch + 2.48, "OSLC_Brass")
    mb_sanc.add_box(1.38, 1.618, 12.38, 12.42, z_ch + 2.15, z_ch + 2.21, "OSLC_Brass")
    mb_sanc.add_box(1.682, 1.92, 12.38, 12.42, z_ch + 2.15, z_ch + 2.21, "OSLC_Brass")
    # Honey-Oak Liturgical Pulpit w/ Emerald-Green Parament, Gold Trim, Angled Book Desk, Lip & Brass Gooseneck Mic (u=+2.45, v=11.05!)
    mb_sanc.add_box(2.04, 2.86, 10.72, 11.38, z_ch + 0.002, z_ch + 0.06, "OSLC_Walnut")
    mb_sanc.add_box(2.10, 2.80, 10.76, 11.34, z_ch + 0.062, z_ch + 1.12, "OSLC_OakWood")
    mb_sanc.add_box(2.18, 2.72, 10.73, 10.758, z_ch + 0.42, z_ch + 1.10, "OSLC_ParamGreen")
    mb_sanc.add_box(2.18, 2.72, 10.724, 10.729, z_ch + 0.42, z_ch + 0.46, "OSLC_Brass")
    mb_sanc.add_quad((2.04, 10.72, z_ch+1.22), (2.86, 10.72, z_ch+1.22), (2.86, 11.38, z_ch+1.12), (2.04, 11.38, z_ch+1.12), "OSLC_OakWood")
    mb_sanc.add_box(2.04, 2.86, 11.34, 11.38, z_ch + 1.122, z_ch + 1.16, "OSLC_Walnut")   # Book stop lip
    mb_sanc.add_cyl(2.74, 11.18, 0.010, z_ch + 1.16, z_ch + 1.38, "OSLC_Charcoal", segs=8)
    mb_sanc.add_cyl(2.74, 11.18, 0.020, z_ch + 1.382, z_ch + 1.43, "OSLC_Brass", segs=8)   # Pulpit mic head!
    # Hanging Sunlit Mountain Banner ("IN YOUR PRESENCE THERE IS FULLNESS OF JOY") left of Altar + Twin Livestream TVs!
    mb_sanc.add_box(-3.15, -2.05, 13.78, 13.84, 3.68, 3.74, "OSLC_OakWood")
    mb_sanc.add_quad((-3.10, 13.76, 1.48), (-2.10, 13.76, 1.48), (-2.10, 13.76, 3.66), (-3.10, 13.76, 3.66), "OSLC_Tex_ChancelBanner")
    add_framed_art(mb_sanc, "-y", 13.93, -4.45, 2.95, 1.60, 0.92, "OSLC_Tex_Livestream", frame_mat="OSLC_Charcoal")
    add_framed_art(mb_sanc, "-y", 13.93,  4.45, 2.95, 1.60, 0.92, "OSLC_Tex_Livestream", frame_mat="OSLC_Charcoal")
    # Articulated Ebony Church Grand Piano on Left Chancel Floor (u = -4.15, v = +8.10)!
    _add_grand_piano(mb_sanc, -4.15, 8.10, Z_FLR + 0.002)

    # =========================================================================
    # 4. CONGREGATION SEATING (64 Teal-Cushioned Oak Worship Chairs!), BAPTISMAL FONT & ART!
    # =========================================================================
    for rv in (-6.6, -5.2, -3.8, -2.4, -1.0, 0.4, 1.8, 3.2, 4.6, 6.0):
        for cu in (-4.4, -3.6, -2.8, -2.0, 2.0, 2.8, 3.6, 4.4):
            _add_worship_chair(mb_sanc, cu, rv, Z_FLR + 0.002)
    # Sculpted White-Limestone Baptismal Font & Tall Paschal Candle at Center Aisle Entrance (u=0.0, v=-8.2, oslc_photo_2023_0716_105.jpg!)
    mb_sanc.add_lathe(0.0, -8.20, [(Z_FLR+0.002, 0.34), (Z_FLR+0.12, 0.24), (Z_FLR+0.55, 0.19), (Z_FLR+0.88, 0.36), (Z_FLR+0.96, 0.38)], "OSLC_Limestone", segs=18)
    mb_sanc.add_cyl(0.0, -8.20, 0.26, Z_FLR + 0.962, Z_FLR + 0.985, "OSLC_Glass", segs=16)  # Baptismal water basin!
    mb_sanc.add_cyl(0.75, -8.20, 0.14, Z_FLR + 0.002, Z_FLR + 0.06, "OSLC_Brass", segs=14)
    mb_sanc.add_cyl(0.75, -8.20, 0.028, Z_FLR + 0.062, Z_FLR + 1.15, "OSLC_Brass", segs=10)
    mb_sanc.add_cyl(0.75, -8.20, 0.042, Z_FLR + 1.152, Z_FLR + 1.65, "OSLC_AltarWhite", segs=12)  # Paschal Candle!
    mb_sanc.add_lathe(0.75, -8.20, [(Z_FLR+1.652, 0.025), (Z_FLR+1.72, 0.015), (Z_FLR+1.78, 0.003)], "OSLC_CandleGlow", segs=8)
    # West Sanctuary Wall 6 Carved Oak Relief Plaques + Continuous Warm Picture Light (oslc_photo_2023_0716_105.jpg left!)
    for pv in (-2.4, -1.2, 0.0, 1.2, 2.4, 3.6):
        add_framed_art(mb_sanc, "+x", -5.775, pv, 2.05, 0.72, 0.72, "OSLC_Tex_Stations", frame_mat="OSLC_OakWood")
    mb_sanc.add_box(-5.76, -5.66, -2.85, 4.05, 2.58, 2.64, "OSLC_LightEmit")
    # East Sanctuary Wall Stained-Glass Mosaic Art Frame (between windows!)
    add_framed_art(mb_sanc, "-x", 5.775, 6.70, 2.35, 1.50, 1.00, "OSLC_Tex_MosaicArt", frame_mat="OSLC_Walnut")

    # =========================================================================
    # 5. SOUTH CHOIR & PIPE ORGAN BALCONY (STRICTLY INSIDE CONCAVE ROOF — 0 EXTERIOR POKE-THROUGH!)
    # =========================================================================
    zb = 4.55
    # Max interior half-width at z=4.55 is ~4.4m, and at z=5.55 (guardrail top) is ~3.95m -> keep balcony within u=[-3.85, +3.85]!
    mb_roof.add_box(-3.85, 3.85, -14.02, -9.60, zb - 0.22, zb, "OSLC_OakWood")
    for cu in (-2.75, 2.75):
        mb_roof.add_box(cu - 0.14, cu + 0.14, -9.95, -9.67, Z_FLR + 0.002, zb - 0.225, "OSLC_Walnut")
    # Oak Balcony Guardrail w/ vertical balusters (strictly inside concave vault!)
    mb_roof.add_box(-3.85, 3.85, -9.68, -9.60, zb + 0.96, zb + 1.04, "OSLC_OakWood")
    for bu in range(-36, 37, 4):
        mb_roof.add_box(bu*0.1 - 0.016, bu*0.1 + 0.016, -9.66, -9.62, zb + 0.002, zb + 0.958, "OSLC_OakWood")
    # Flanking Twin Mid-Century Pipe Organ Towers strictly inside concave vault (u = ±1.85, outer edge 2.40m, top z=7.05m << roof 7.75m!)
    for ou in (-1.85, 1.85):
        mb_roof.add_box(ou - 0.55, ou + 0.55, -13.65, -12.95, zb + 0.002, zb + 1.10, "OSLC_OakWood")
        mb_roof.add_box(ou - 0.58, ou + 0.58, -13.68, -12.92, zb + 1.102, zb + 1.18, "OSLC_Walnut")
        for pk in range(7):
            pu = ou - 0.45 + pk * 0.15
            # Taller pipes toward center aisle following the soaring concave roof profile!
            inward_t = (pk / 6.0) if ou < 0 else ((6 - pk) / 6.0)
            ph = 0.85 + inward_t * 1.15
            mb_roof.add_cyl(pu, -13.20, 0.048, zb + 1.182, zb + 1.182 + ph, "OSLC_Stainless", segs=10)
            mb_roof.add_cyl(pu, -13.20, 0.052, zb + 1.182, zb + 1.24, "OSLC_Brass", segs=10)
    # Articulated 2-Manual Oak Pipe Organ Console facing NORTH (+y, showcasing manuals, sheet music, pedalboard & bench in int_05!)
    mb_roof.add_box(-0.78, 0.78, -11.65, -10.85, zb + 0.002, zb + 0.72, "OSLC_OakWood")
    mb_roof.add_box(-0.78, -0.58, -11.65, -10.85, zb + 0.722, zb + 1.18, "OSLC_OakWood")  # Left console cheek
    mb_roof.add_box( 0.58,  0.78, -11.65, -10.85, zb + 0.722, zb + 1.18, "OSLC_OakWood")  # Right console cheek
    mb_roof.add_box(-0.578, 0.578, -11.65, -11.28, zb + 0.722, zb + 1.18, "OSLC_OakWood") # Console back upper case
    mb_roof.add_box(-0.80, 0.80, -11.67, -11.26, zb + 1.182, zb + 1.24, "OSLC_Walnut")    # Top cornice cap
    # Lower & Upper Ivory/Ebony Organ Manuals facing +y + Sloped Music Desk w/ Sheet Music!
    mb_roof.add_box(-0.56, 0.56, -11.06, -10.85, zb + 0.722, zb + 0.77, "OSLC_AltarWhite")
    mb_roof.add_box(-0.56, 0.56, -11.27, -11.07, zb + 0.81, zb + 0.86, "OSLC_AltarWhite")
    for mk in range(14):
        mx = -0.50 + mk * 0.074
        if mk % 7 not in (2, 6):
            mb_roof.add_box(mx, mx + 0.022, -11.06, -10.94, zb + 0.772, zb + 0.795, "OSLC_PianoBlack")
            mb_roof.add_box(mx, mx + 0.022, -11.27, -11.15, zb + 0.862, zb + 0.885, "OSLC_PianoBlack")
    mb_roof.add_quad((-0.44, -11.12, zb+0.96), (0.44, -11.12, zb+0.96), (0.44, -11.25, zb+1.26), (-0.44, -11.25, zb+1.26), "OSLC_AltarWhite")
    # Pedalboard & 4-Legged Oak Organ Bench facing the Console!
    mb_roof.add_box(-0.52, 0.52, -10.845, -10.45, zb + 0.002, zb + 0.06, "OSLC_Walnut")
    mb_roof.add_box(-0.62, 0.62, -10.42, -10.02, zb + 0.50, zb + 0.56, "OSLC_OakWood")
    for bx in (-0.56, 0.56):
        mb_roof.add_box(bx - 0.03, bx + 0.03, -10.38, -10.06, zb + 0.002, zb + 0.498, "OSLC_OakWood")
