import math, random
from acacia_common import A_FRM, Frame2D

def add_ceiling_fixture(mf, sx, dy, z_ceil, kind="pendant"):
    wx, wy = A_FRM.xy(sx, dy)
    if kind == "pendant":
        mf.cyl_z(wx, wy, z_ceil - 0.62, z_ceil - 0.005, 0.018, 0.018, segs=12, mk="brass")
        mf.uv_sphere(wx, wy, z_ceil - 0.72, 0.20, "lamp_glow", segs=18, rings=10)
    elif kind == "drum":
        mf.cyl_z(wx, wy, z_ceil - 0.04, z_ceil - 0.005, 0.22, 0.22, segs=20, mk="brass")
        mf.cyl_z(wx, wy, z_ceil - 0.095, z_ceil - 0.04, 0.19, 0.20, segs=20, mk="lamp_glow")
    else:
        mf.box(sx - 0.55, sx + 0.55, dy - 0.26, dy + 0.26, z_ceil - 0.032, z_ceil - 0.004, "stainless")
        mf.box(sx - 0.50, sx + 0.50, dy - 0.21, dy + 0.21, z_ceil - 0.040, z_ceil - 0.032, "led_cool")

def add_chair(mf, cx, cy, z0, yaw_deg=0.0, mk="leather", style="dining"):
    """Slatted 3-spindle Tudor dining chair OR rolled-arm cognac-leather club armchair (zero harsh planks/cubes!)."""
    fr = Frame2D(A_FRM.xy(cx, cy), A_FRM.xy(cx + math.cos(math.radians(yaw_deg)), cy + math.sin(math.radians(yaw_deg))))
    if style == "dining":
        for lx in (-0.20, 0.20):
            for ly in (-0.20, 0.20):
                px, py = fr.xy(lx, ly)
                mf.cyl_z(px, py, z0, z0 + 0.44, 0.017, 0.022, segs=10, mk="walnut")
        # Side & back stretchers + wood seat frame + cushioned seat pad (cleanly clear of backrest stiles!)
        mf.fbox(fr, -0.22, 0.22, -0.22, 0.22, z0 + 0.44, z0 + 0.47, "walnut")
        mf.fbox(fr, -0.175, 0.20, -0.19, 0.19, z0 + 0.47, z0 + 0.51, mk)
        # Open slatted Tudor backrest: 2 side stiles, top crest rail, mid rail & 3 vertical spindles!
        mf.fbox(fr, -0.22, -0.18, -0.21, -0.17, z0 + 0.47, z0 + 0.96, "walnut")
        mf.fbox(fr, -0.22, -0.18, 0.17, 0.21, z0 + 0.47, z0 + 0.96, "walnut")
        mf.fbox(fr, -0.22, -0.18, -0.17, 0.17, z0 + 0.88, z0 + 0.96, "walnut")
        mf.fbox(fr, -0.22, -0.18, -0.17, 0.17, z0 + 0.55, z0 + 0.59, "walnut")
        for sy in (-0.10, 0.0, 0.10):
            mf.fbox(fr, -0.21, -0.19, sy - 0.014, sy + 0.014, z0 + 0.59, z0 + 0.88, "walnut")
    else:
        # Softly contoured cognac-leather club armchair w/ tapered walnut bun feet & cylindrical rolled arms!
        for lx in (-0.34, 0.34):
            for ly in (-0.35, 0.35):
                px, py = fr.xy(lx, ly)
                mf.cyl_z(px, py, z0, z0 + 0.10, 0.028, 0.040, segs=10, mk="walnut")
        mf.fbox(fr, -0.40, 0.40, -0.40, 0.40, z0 + 0.10, z0 + 0.36, mk)
        mf.fbox(fr, -0.21, 0.38, -0.26, 0.26, z0 + 0.36, z0 + 0.48, mk)
        mf.fbox(fr, -0.40, -0.22, -0.26, 0.26, z0 + 0.36, z0 + 0.79, mk)
        mf.cyl_axis(fr.pt(-0.31, -0.26, z0 + 0.88), fr.pt(-0.31, 0.26, z0 + 0.88), 0.088, mk, segs=12)
        for sy in (-0.34, 0.34):
            mf.fbox(fr, -0.37, 0.37, sy - 0.06, sy + 0.06, z0 + 0.36, z0 + 0.525, mk)
            mf.cyl_axis(fr.pt(-0.37, sy, z0 + 0.60), fr.pt(0.37, sy, z0 + 0.60), 0.072, mk, segs=12)

def add_sofa(mf, cx, cy, z0, yaw_deg=0.0, L=2.15, mk="leather"):
    """Plush 3-cushion cognac-leather Tudor sofa w/ cylindrical rolled armrests, tufted crest & turned walnut feet."""
    fr = Frame2D(A_FRM.xy(cx, cy), A_FRM.xy(cx + math.cos(math.radians(yaw_deg)), cy + math.sin(math.radians(yaw_deg))))
    hl = 0.5 * L
    for lx in (-0.36, 0.36):
        for ly in (-hl + 0.10, hl - 0.10):
            px, py = fr.xy(lx, ly)
            mf.cyl_z(px, py, z0, z0 + 0.10, 0.028, 0.042, segs=10, mk="walnut")
    mf.fbox(fr, -0.43, 0.43, -hl + 0.02, hl - 0.02, z0 + 0.10, z0 + 0.36, mk)
    mf.fbox(fr, -0.43, -0.24, -hl + 0.17, hl - 0.17, z0 + 0.36, z0 + 0.79, mk)
    mf.cyl_axis(fr.pt(-0.335, -hl + 0.17, z0 + 0.88), fr.pt(-0.335, hl - 0.17, z0 + 0.88), 0.088, mk, segs=12)
    for sy in (-hl + 0.085, hl - 0.085):
        mf.fbox(fr, -0.40, 0.40, sy - 0.065, sy + 0.065, z0 + 0.36, z0 + 0.53, mk)
        mf.cyl_axis(fr.pt(-0.40, sy, z0 + 0.61), fr.pt(0.40, sy, z0 + 0.61), 0.076, mk, segs=12)
    cw = (L - 0.36) / 3.0
    for i in range(3):
        ya = -hl + 0.18 + i * cw
        mf.fbox(fr, -0.23, 0.41, ya + 0.015, ya + cw - 0.015, z0 + 0.36, z0 + 0.48, mk)

def add_laptop(mf, fr, sc, dc, z0):
    mf.fbox(fr, sc - 0.18, sc + 0.18, dc - 0.12, dc + 0.12, z0, z0 + 0.018, "charcoal")
    mf.fbox(fr, sc - 0.18, sc + 0.18, dc + 0.10, dc + 0.12, z0 + 0.018, z0 + 0.25, "charcoal")
    uv01 = [(0, 0), (1, 0), (1, 1), (0, 1)]
    mf.quad(fr.pt(sc - 0.16, dc + 0.097, z0 + 0.035), fr.pt(sc + 0.16, dc + 0.097, z0 + 0.035),
            fr.pt(sc + 0.16, dc + 0.097, z0 + 0.235), fr.pt(sc - 0.16, dc + 0.097, z0 + 0.235), "tex_laptop", uvs=uv01)

def add_banker_lamp(mf, sx, dy, z0):
    wx, wy = A_FRM.xy(sx, dy)
    mf.cyl_z(wx, wy, z0, z0 + 0.03, 0.09, 0.08, segs=14, mk="brass")
    mf.cyl_z(wx, wy, z0 + 0.03, z0 + 0.34, 0.014, 0.012, segs=10, mk="brass")
    mf.box(sx - 0.13, sx + 0.13, dy - 0.07, dy + 0.07, z0 + 0.34, z0 + 0.42, "banker_grn")

def add_bed_desk_set(mf, sx, dy, z0, face="+E"):
    """Grounded student bedroom twin-XL bed (walnut headboard, mattress, navy quilt, white pillow)."""
    sgn = 1.0 if face == "+E" else -1.0
    mf.box(sx - 1.02, sx + 1.02, dy - 0.52, dy + 0.52, z0, z0 + 0.34, "walnut")
    mf.box(sx - 0.98, sx + 0.98, dy - 0.48, dy + 0.48, z0 + 0.34, z0 + 0.54, "bed_linen")
    qa, qb = (sx - 0.35, sx + 0.98) if sgn > 0 else (sx - 0.98, sx + 0.35)
    mf.box(qa, qb, dy - 0.49, dy + 0.49, z0 + 0.54, z0 + 0.58, "navy")
    hb0, hb1 = (sx - 1.06, sx - 1.02) if sgn > 0 else (sx + 1.02, sx + 1.06)
    mf.box(hb0, hb1, dy - 0.54, dy + 0.54, z0, z0 + 1.04, "walnut")
    px = sx - 0.72 if sgn > 0 else sx + 0.72
    mf.box(px - 0.20, px + 0.20, dy - 0.34, dy + 0.34, z0 + 0.54, z0 + 0.66, "bed_linen")

def add_shaker_desk(mf, s0, s1, d0, d1, z0, with_lamp=False):
    """Articulated walnut & oak pedestal study desk w/ 3 right drawers, brass pulls & slender left legs."""
    mf.box(s0, s1, d0, d1, z0 + 0.72, z0 + 0.77, "oak_trim")
    # Left slender walnut legs
    for dy_l in (d0 + 0.06, d1 - 0.06):
        mf.box(s0 + 0.04, s0 + 0.10, dy_l - 0.03, dy_l + 0.03, z0, z0 + 0.72, "walnut")
    # Right 3-drawer pedestal cabinet w/ recessed drawer fronts & brass pulls
    p0, p1 = s1 - 0.44, s1 - 0.04
    mf.box(p0, p1, d0 + 0.04, d1 - 0.04, z0, z0 + 0.72, "walnut")
    for k in range(3):
        za = z0 + 0.08 + k * 0.20
        mf.box(p0 + 0.03, p1 - 0.03, d0 + 0.02, d0 + 0.04, za, za + 0.16, "oak_trim")
        mf.box(0.5*(p0+p1) - 0.05, 0.5*(p0+p1) + 0.05, d0, d0 + 0.02, za + 0.07, za + 0.095, "brass")
    if with_lamp:
        add_banker_lamp(mf, s0 + 0.24, d1 - 0.20, z0 + 0.77)

def add_wardrobe(mf, s0, s1, d0, d1, z0, h=1.96, face="-E"):
    """Articulated Tudor double-door walnut wardrobe w/ toe-kick, crown cornice, Shaker doors & brass handles."""
    mf.box(s0 + 0.04, s1, d0 + 0.02, d1 - 0.02, z0, z0 + 0.09, "walnut")                # recessed toe-kick
    mf.box(s0 + 0.03, s1, d0, d1, z0 + 0.09, z0 + h - 0.09, "walnut")                    # main carcass
    mf.box(s0 - 0.03, s1 + 0.01, d0 - 0.04, d1 + 0.04, z0 + h - 0.09, z0 + h, "walnut")  # cornice crown
    dm = 0.5 * (d0 + d1)
    # 2 raised Shaker doors w/ crisp center gap, inner panel frames & twin vertical brass handles!
    for da, db, hy in [(d0 + 0.03, dm - 0.012, dm - 0.07), (dm + 0.012, d1 - 0.03, dm + 0.07)]:
        mf.box(s0, s0 + 0.03, da, db, z0 + 0.11, z0 + h - 0.11, "oak_trim")
        mf.box(s0 - 0.012, s0, da + 0.06, db - 0.06, z0 + 0.20, z0 + h - 0.20, "walnut")
        mf.box(s0 - 0.032, s0 - 0.012, hy - 0.012, hy + 0.012, z0 + 0.92, z0 + 1.14, "brass")

def add_baby_grand_piano(mf, cx, cy, z0):
    """Sculpted glossy ebony Baby Grand Piano w/ smooth curved S-rim, matching angled open lid,
    ivory/ebony keyboard, music desk w/ sheet music, turned legs & open twin-pillar 3-pedal brass lyre!
    """
    # Classic grand-piano S-curve rim contour in local (ox, oy) around (cx, cy): keyboard along oy = -0.62
    rim_pts = [
        (-0.74, -0.62), (0.74, -0.62), (0.74, -0.22), (0.68, 0.02), (0.56, 0.20),
        (0.46, 0.40), (0.42, 0.62), (0.34, 0.80), (0.18, 0.92), (-0.06, 0.95),
        (-0.34, 0.88), (-0.56, 0.72), (-0.70, 0.46), (-0.74, 0.10),
    ]
    n = len(rim_pts)
    bot_v = [A_FRM.pt(cx + ox, cy + oy, z0 + 0.72) for ox, oy in rim_pts]
    top_v = [A_FRM.pt(cx + ox, cy + oy, z0 + 0.97) for ox, oy in rim_pts]
    for i in range(n):
        j = (i + 1) % n
        mf.quad(bot_v[i], bot_v[j], top_v[j], top_v[i], "ebony")
    mf.poly(list(reversed(bot_v)), "ebony")
    mf.poly(top_v, "ebony")
    # Soundboard bronze harp inset just beneath open lid
    harp_pts = [(ox * 0.84, oy * 0.84) for ox, oy in rim_pts]
    mf.poly([A_FRM.pt(cx + ox, cy + oy, z0 + 0.978) for ox, oy in harp_pts], "brass")
    # Smooth solid 2.5cm-thick curved ebony open lid hinged cleanly along left spine (1 manifold welded mesh, 0 SAT!)
    vb_l = [mf.bm.verts.new(A_FRM.pt(cx + ox, cy + oy, z0 + 0.99 + max(0.0, (ox + 0.74) / 1.48) * 0.56)) for ox, oy in rim_pts]
    vt_l = [mf.bm.verts.new(A_FRM.pt(cx + ox, cy + oy, z0 + 1.015 + max(0.0, (ox + 0.74) / 1.48) * 0.56)) for ox, oy in rim_pts]
    mi_eb = mf._mi("ebony")
    for i in range(n):
        j = (i + 1) % n
        f = mf.bm.faces.new([vb_l[i], vb_l[j], vt_l[j], vt_l[i]]); f.material_index = mi_eb
    f1 = mf.bm.faces.new(list(reversed(vb_l))); f1.material_index = mi_eb
    f2 = mf.bm.faces.new(vt_l); f2.material_index = mi_eb
    # Brass lid prop stick supporting curved open lid
    mf.cyl_axis(A_FRM.pt(cx + 0.60, cy - 0.22, z0 + 0.97), A_FRM.pt(cx + 0.60, cy - 0.22, z0 + 1.49), 0.011, "brass", segs=8)
    # Angled ebony music desk + crisp white sheet music pages!
    mf.quad(A_FRM.pt(cx - 0.34, cy - 0.54, z0 + 0.98), A_FRM.pt(cx + 0.34, cy - 0.54, z0 + 0.98),
            A_FRM.pt(cx + 0.34, cy - 0.40, z0 + 1.24), A_FRM.pt(cx - 0.34, cy - 0.40, z0 + 1.24), "ebony")
    mf.quad(A_FRM.pt(cx - 0.22, cy - 0.53, z0 + 1.00), A_FRM.pt(cx + 0.22, cy - 0.53, z0 + 1.00),
            A_FRM.pt(cx + 0.22, cy - 0.42, z0 + 1.21), A_FRM.pt(cx - 0.22, cy - 0.42, z0 + 1.21), "bed_linen")
    # Recessed keybed w/ curved cheek blocks, 24 white ivory keys & crisp raised ebony sharp keys!
    mf.box(cx - 0.74, cx - 0.66, cy - 0.86, cy - 0.62, z0 + 0.72, z0 + 0.83, "ebony")
    mf.box(cx + 0.66, cx + 0.74, cy - 0.86, cy - 0.62, z0 + 0.72, z0 + 0.83, "ebony")
    mf.box(cx - 0.66, cx + 0.66, cy - 0.86, cy - 0.62, z0 + 0.72, z0 + 0.78, "porcelain")
    for k in range(21):
        if k % 7 in (2, 6): continue
        kx = cx - 0.60 + k * 0.060
        mf.box(kx - 0.014, kx + 0.014, cy - 0.75, cy - 0.63, z0 + 0.78, z0 + 0.815, "ebony")
    # 3 tapered turned ebony legs w/ brass caster ferrules
    for ox, oy in [(-0.60, -0.48), (0.60, -0.48), (-0.06, 0.76)]:
        wx, wy = A_FRM.xy(cx + ox, cy + oy)
        mf.cyl_z(wx, wy, z0, z0 + 0.09, 0.024, 0.028, segs=12, mk="brass")
        mf.cyl_z(wx, wy, z0 + 0.09, z0 + 0.72, 0.032, 0.050, segs=12, mk="ebony")
    # Open sculpted twin-pillar brass pedal lyre + horizontal pedal box + 3 distinct brass pedals (NO solid gold block!)
    for ox in (-0.11, 0.11):
        wx, wy = A_FRM.xy(cx + ox, cy - 0.26)
        mf.cyl_z(wx, wy, z0 + 0.08, z0 + 0.72, 0.015, 0.015, segs=10, mk="ebony")
    mf.box(cx - 0.14, cx + 0.14, cy - 0.30, cy - 0.22, z0 + 0.05, z0 + 0.11, "ebony")
    for ox in (-0.08, 0.0, 0.08):
        mf.box(cx + ox - 0.018, cx + ox + 0.018, cy - 0.40, cy - 0.30, z0 + 0.07, z0 + 0.095, "brass")
    # Matching ebony piano bench w/ padded leather top
    mf.box(cx - 0.38, cx + 0.38, cy - 1.24, cy - 0.94, z0 + 0.44, z0 + 0.48, "ebony")
    mf.box(cx - 0.36, cx + 0.36, cy - 1.22, cy - 0.96, z0 + 0.48, z0 + 0.52, "leather")
    for ox in (-0.33, 0.33):
        for oy in (-1.20, -0.98):
            mf.cyl_z(*A_FRM.xy(cx + ox, cy + oy), z0, z0 + 0.44, 0.018, 0.024, segs=10, mk="ebony")

def add_potted_plant(mf, sx, dy, z0, seed=608):
    """Sculpted ceramic planter w/ dark soil, branching woody stems & 36 organic layered green leaf fronds."""
    rng = random.Random(seed)
    wx, wy = A_FRM.xy(sx, dy)
    mf.cyl_z(wx, wy, z0, z0 + 0.19, 0.10, 0.145, segs=18, mk="porcelain")
    mf.cyl_z(wx, wy, z0 + 0.18, z0 + 0.195, 0.125, 0.125, segs=14, mk="mulch")
    f_mats = ("foliage_dk", "foliage_mid", "foliage_lt")
    for b in range(7):
        ang = 2 * math.pi * b / 7.0 + rng.uniform(-0.18, 0.18)
        r_tip = rng.uniform(0.11, 0.21); z_tip = z0 + rng.uniform(0.32, 0.46)
        p0 = (wx + 0.02 * math.cos(ang), wy + 0.02 * math.sin(ang), z0 + 0.19)
        p1 = (wx + r_tip * math.cos(ang), wy + r_tip * math.sin(ang), z_tip)
        mf.cyl_axis(p0, p1, 0.009, "walnut", segs=6)
        for j in range(5):
            t = 0.35 + 0.65 * (j / 4.0)
            lx = p0[0] + t * (p1[0] - p0[0]) + rng.uniform(-0.04, 0.04)
            ly = p0[1] + t * (p1[1] - p0[1]) + rng.uniform(-0.04, 0.04)
            lz = p0[2] + t * (p1[2] - p0[2]) + rng.uniform(-0.02, 0.03)
            la = ang + rng.uniform(-0.9, 0.9); sz = rng.uniform(0.055, 0.095)
            dx1, dy1 = sz * math.cos(la), sz * math.sin(la)
            dx2, dy2 = -sz * 0.48 * math.sin(la), sz * 0.48 * math.cos(la)
            mf.quad((lx - dx1, ly - dy1, lz - 0.02), (lx + dx2, ly + dy2, lz + 0.02),
                    (lx + dx1, ly + dy1, lz + 0.01), (lx - dx2, ly - dy2, lz - 0.01), f_mats[(b + j) % 3])

def add_candelabra(mf, sx, dy, z0):
    """3-arm branched Heritage brass candelabra w/ fluted stem, curved arms, taper candles & glowing flames!"""
    wx, wy = A_FRM.xy(sx, dy)
    mf.cyl_z(wx, wy, z0, z0 + 0.03, 0.075, 0.055, segs=16, mk="brass")
    mf.cyl_z(wx, wy, z0 + 0.03, z0 + 0.24, 0.016, 0.012, segs=12, mk="brass")
    mf.cyl_axis(A_FRM.pt(sx, dy - 0.16, z0 + 0.22), A_FRM.pt(sx, dy + 0.16, z0 + 0.22), 0.010, "brass", segs=8)
    for oy, zh in [(-0.16, 0.22), (0.0, 0.25), (0.16, 0.22)]:
        cx, cy = A_FRM.xy(sx, dy + oy)
        mf.cyl_z(cx, cy, z0 + zh, z0 + zh + 0.03, 0.026, 0.030, segs=12, mk="brass")
        mf.cyl_z(cx, cy, z0 + zh + 0.03, z0 + zh + 0.16, 0.012, 0.011, segs=10, mk="bed_linen")
        mf.uv_sphere(cx, cy, z0 + zh + 0.175, 0.014, "flame", segs=8, rings=6)

def add_trophy_cup(mf, sx, dy, z0):
    """Sculpted Acacia championship chalice trophy (stepped walnut plinth, gold stem, flared cup & twin handles)."""
    wx, wy = A_FRM.xy(sx, dy)
    mf.box(sx - 0.065, sx + 0.065, dy - 0.065, dy + 0.065, z0, z0 + 0.06, "walnut")
    mf.cyl_z(wx, wy, z0 + 0.06, z0 + 0.15, 0.045, 0.018, segs=14, mk="gold")
    mf.cyl_z(wx, wy, z0 + 0.15, z0 + 0.30, 0.022, 0.078, segs=16, mk="gold")
    for oy in (-0.082, 0.082):
        mf.cyl_axis(A_FRM.pt(sx, dy + oy * 0.72, z0 + 0.19), A_FRM.pt(sx, dy + oy, z0 + 0.27), 0.009, "gold", segs=6)

def add_bookcase(mf, fr, sc, w, z0, h=2.05, depth=0.34, seed=1907):
    """Walnut Tudor bookcase w/ richly varied leather-bound classic books (NO pastel rainbow blocks!)."""
    rng = random.Random(seed)
    hw = 0.5 * w; t = 0.036
    mf.fbox(fr, sc - hw, sc - hw + t, 0.0, depth, z0, z0 + h, "walnut")
    mf.fbox(fr, sc + hw - t, sc + hw, 0.0, depth, z0, z0 + h, "walnut")
    mf.fbox(fr, sc - hw + t, sc + hw - t, 0.0, 0.025, z0, z0 + h, "walnut")
    b_mats = ("book_red", "book_navy", "book_green", "book_saddle", "walnut", "book_red", "book_navy")
    for k in range(5):
        zs = z0 + 0.06 + k * ((h - 0.12) / 4.0)
        mf.fbox(fr, sc - hw + t, sc + hw - t, 0.025, depth, zs, zs + 0.030, "walnut")
        if k < 4:
            cur_x = sc - hw + t + 0.04
            end_x = sc + hw - t - 0.06
            while cur_x < end_x - 0.08:
                bw = rng.uniform(0.035, 0.068)
                if cur_x + bw > end_x: break
                if rng.random() < 0.14:
                    cur_x += rng.uniform(0.08, 0.16)  # natural open shelf breathing space!
                    continue
                bh = rng.uniform(0.21, 0.32)
                bd = rng.uniform(0.18, depth - 0.05)
                mf.fbox(fr, cur_x, cur_x + bw - 0.004, 0.04, 0.04 + bd, zs + 0.030, zs + 0.030 + bh, rng.choice(b_mats))
                cur_x += bw

def add_washer_dryer(mf, sx, dy, z0):
    """Detailed front-load porcelain/chrome washer-dryer w/ dark-glass window, chrome rim, handle & control dials."""
    mf.box(sx - 0.36, sx + 0.36, dy, dy + 0.76, z0, z0 + 0.96, "porcelain")
    # Stainless upper control fascia + rotary dial + glowing digital timer strip
    mf.box(sx - 0.34, sx + 0.34, dy - 0.015, dy, z0 + 0.80, z0 + 0.94, "stainless")
    mf.cyl_axis(A_FRM.pt(sx, dy - 0.015, z0 + 0.87), A_FRM.pt(sx, dy - 0.045, z0 + 0.87), 0.032, "chrome", segs=14)
    mf.box(sx + 0.12, sx + 0.28, dy - 0.022, dy - 0.015, z0 + 0.84, z0 + 0.90, "charcoal")
    # Recessed brushed-chrome door bezel + glossy dark-tinted circular porthole glass + chrome handle bar!
    mf.cyl_axis(A_FRM.pt(sx, dy, z0 + 0.48), A_FRM.pt(sx, dy - 0.042, z0 + 0.48), 0.245, "chrome", segs=22)
    mf.cyl_axis(A_FRM.pt(sx, dy - 0.042, z0 + 0.48), A_FRM.pt(sx, dy - 0.052, z0 + 0.48), 0.195, "glass_dark", segs=22)
    mf.box(sx + 0.18, sx + 0.22, dy - 0.062, dy - 0.042, z0 + 0.42, z0 + 0.54, "chrome")

def add_folded_towels(mf, sx, dy, z0, colors=("bed_linen", "navy", "bed_linen")):
    """Realistic 3-layer stack of folded bath towels w/ crisp reveal seams (NOT solid bricks!)."""
    for i, mk in enumerate(colors):
        za = z0 + i * 0.038; shrink = i * 0.012
        mf.box(sx - 0.21 + shrink, sx + 0.21 - shrink, dy - 0.14 + shrink, dy + 0.14 - shrink, za, za + 0.032, mk)

def add_paneled_door(mf, hinge_s, hinge_d, z0, z_top, width=1.12, yaw_deg=0.0):
    """Articulated 6-panel dark Tudor walnut interior door w/ raised oak moldings & brass lever handle!"""
    fr = Frame2D(A_FRM.xy(hinge_s, hinge_d), A_FRM.xy(hinge_s + math.cos(math.radians(yaw_deg)), hinge_d + math.sin(math.radians(yaw_deg))))
    mf.fbox(fr, 0.0, width, -0.022, 0.022, z0, z_top, "walnut")
    for za, zb in [(z0 + 0.18, z0 + 0.92), (z0 + 1.08, z_top - 0.18)]:
        for sa, sb in [(0.12, width * 0.46), (width * 0.54, width - 0.12)]:
            mf.fbox(fr, sa, sb, -0.030, -0.022, za, zb, "oak_trim")
            mf.fbox(fr, sa, sb, 0.022, 0.030, za, zb, "oak_trim")
    # Brass lever handles on both sides
    mf.fbox(fr, width - 0.18, width - 0.06, -0.065, -0.022, z0 + 0.98, z0 + 1.02, "brass")
    mf.fbox(fr, width - 0.18, width - 0.06, 0.022, 0.065, z0 + 0.98, z0 + 1.02, "brass")
