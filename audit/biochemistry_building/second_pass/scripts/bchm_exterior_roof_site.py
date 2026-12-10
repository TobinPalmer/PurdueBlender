import math, random
from bchm_common import (
    B_FRM, Frame2D, Z_CORN, Z_MANS, Z_CUP, Z_W81, Z_W81_P, Z_WLINK, Z_NW1, Z_IC1,
    W_EN, W_EP, W_SH, W_SP, W_CONN, W_W81, W_WN, W_NW1, W_IC1,
)

def _slope_quad(mb, a0, a1, b1, b0, z0, z1, mk="clay_tile"):
    mb.quad(B_FRM.pt(a0[0], a0[1], z0), B_FRM.pt(a1[0], a1[1], z0),
            B_FRM.pt(b1[0], b1[1], z1), B_FRM.pt(b0[0], b0[1], z1), mk)

def _add_copper_dormer(mb, fr, sc, z_base=Z_CORN + 0.14):
    """Iconic BCHM arched verdigris-green copper louvered roof dormer (matching sv_01..05!)."""
    hw = 0.68; h_side = 1.25; r_arch = hw + 0.06; d_in = 2.05
    # Cheek walls & limestone sill
    mb.fbox(fr, sc - hw - 0.06, sc + hw + 0.06, -0.05, 0.15, z_base - 0.08, z_base, "limestone")
    mb.fbox(fr, sc - hw - 0.04, sc - hw + 0.06, 0.02, d_in, z_base, z_base + h_side, "verdigris")
    mb.fbox(fr, sc + hw - 0.06, sc + hw + 0.04, 0.02, d_in, z_base, z_base + h_side, "verdigris")
    # Recessed dark-bronze louver backing + 8 crisp horizontal louver blades
    mb.fbox(fr, sc - hw + 0.06, sc + hw - 0.06, 0.18, 0.28, z_base, z_base + h_side + 0.45, "bronze")
    for k in range(8):
        zl = z_base + 0.10 + k * 0.145
        mb.fbox(fr, sc - hw + 0.06, sc + hw - 0.06, 0.06, 0.18, zl, zl + 0.055, "verdigris")
    # Arched verdigris copper barrel vault hood (10 segments)
    zc = z_base + h_side
    segs = 10
    pts_f, pts_b = [], []
    for i in range(segs + 1):
        ang = math.pi * i / segs
        sx = sc + r_arch * math.cos(ang)
        zz = zc + r_arch * 0.72 * math.sin(ang)
        pts_f.append(fr.pt(sx, -0.08, zz))
        pts_b.append(fr.pt(sx, d_in, zz))
    for i in range(segs):
        mb.quad(pts_f[i], pts_f[i + 1], pts_b[i + 1], pts_b[i], "verdigris")
    # Front arched tympanum face
    mb.poly(pts_f, "verdigris")

def _add_belfry_cupola(mb, cx=12.90, cy=7.22):
    """Monumental Central Brick & Verdigris-Copper Belfry Cupola Tower (Z = 14.70 .. 24.10m, exact LiDAR max=24.11m!)."""
    # 1. Square red-brick lower pedestal drum (5.4m x 5.4m, Z = 14.70 .. 18.55m)
    hs = 2.70; z0 = 14.70; z1 = 18.25
    mb.box(cx - hs, cx + hs, cy - hs, cy + hs, z0, z1, "brick_red")
    # Limestone corner quoins & base water table
    mb.box(cx - hs - 0.10, cx + hs + 0.10, cy - hs - 0.10, cy + hs + 0.10, z0, z0 + 0.35, "limestone")
    for sx in (-1, 1):
        for sy in (-1, 1):
            qx0 = (cx + hs - 0.24) if sx > 0 else (cx - hs - 0.06)
            qx1 = (cx + hs + 0.06) if sx > 0 else (cx - hs + 0.24)
            qy0 = (cy + hs - 0.24) if sy > 0 else (cy - hs - 0.06)
            qy1 = (cy + hs + 0.06) if sy > 0 else (cy - hs + 0.24)
            for k in range(5):
                zq = z0 + 0.55 + k * 0.65
                mb.box(qx0, qx1, qy0, qy1, zq, zq + 0.34, "limestone")
    # 4 recessed arched fanlight louvered windows on the brick drum
    for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        if dx != 0:
            x0, x1 = (cx + hs - 0.02, cx + hs + 0.08) if dx > 0 else (cx - hs - 0.08, cx - hs + 0.02)
            mb.box(x0, x1, cy - 0.92, cy + 0.92, 15.65, 17.55, "limestone")
            mb.box(x0 + (0.04 if dx > 0 else -0.04), x1 + (0.04 if dx > 0 else -0.04), cy - 0.72, cy + 0.72, 15.80, 17.35, "bronze")
        else:
            y0, y1 = (cy + hs - 0.02, cy + hs + 0.08) if dy > 0 else (cy - hs - 0.08, cy - hs + 0.02)
            mb.box(cx - 0.92, cx + 0.92, y0, y1, 15.65, 17.55, "limestone")
            mb.box(cx - 0.72, cx + 0.72, y0 + (0.04 if dy > 0 else -0.04), y1 + (0.04 if dy > 0 else -0.04), 15.80, 17.35, "bronze")
    # Projecting limestone drum cornice & verdigris copper deck cap (18.25 .. 18.75m)
    mb.box(cx - hs - 0.26, cx + hs + 0.26, cy - hs - 0.26, cy + hs + 0.26, 18.25, 18.58, "limestone")
    mb.box(cx - hs - 0.14, cx + hs + 0.14, cy - hs - 0.14, cy + hs + 0.14, 18.58, 18.78, "verdigris")

    # 2. Recessed square verdigris-green copper belfry lantern (3.70m x 3.70m, Z = 18.78 .. 21.65m)
    hb = 1.85; zb0 = 18.78; zb1 = 21.38
    mb.box(cx - hb + 0.12, cx + hb - 0.12, cy - hb + 0.12, cy + hb - 0.12, zb0, zb1, "bronze")
    # Corner verdigris copper pilasters
    for sx in (-1, 1):
        for sy in (-1, 1):
            px0 = cx + sx * hb - (0.42 if sx > 0 else 0.0)
            px1 = cx + sx * hb + (0.0 if sx > 0 else 0.42)
            py0 = cy + sy * hb - (0.42 if sy > 0 else 0.0)
            py1 = cy + sy * hb + (0.0 if sy > 0 else 0.42)
            mb.box(px0, px1, py0, py1, zb0, zb1, "verdigris")
    # Horizontal verdigris louver blades on all 4 lantern faces
    for k in range(11):
        zl = zb0 + 0.22 + k * 0.21
        mb.box(cx - hb - 0.02, cx + hb + 0.02, cy - hb + 0.42, cy + hb - 0.42, zl, zl + 0.06, "verdigris")
        mb.box(cx - hb + 0.42, cx + hb - 0.42, cy - hb - 0.02, cy + hb + 0.02, zl, zl + 0.06, "verdigris")
    # Belfry verdigris cornice (21.38 .. 21.68m)
    mb.box(cx - hb - 0.24, cx + hb + 0.24, cy - hb - 0.24, cy + hb + 0.24, 21.38, 21.68, "verdigris")

    # 3. Steep verdigris-green copper pyramidal spire roof (21.68 .. 23.45m) + copper ball finial to 24.10m!
    rp = hb + 0.18; zp0 = 21.68; zp1 = 23.45
    c0 = B_FRM.pt(cx - rp, cy - rp, zp0); c1 = B_FRM.pt(cx + rp, cy - rp, zp0)
    c2 = B_FRM.pt(cx + rp, cy + rp, zp0); c3 = B_FRM.pt(cx - rp, cy + rp, zp0)
    apex = B_FRM.pt(cx, cy, zp1)
    for a, b in [(c0, c1), (c1, c2), (c2, c3), (c3, c0)]:
        mb.poly([a, b, apex], "verdigris")
    fx, fy = B_FRM.xy(cx, cy)
    mb.cyl_z(fx, fy, zp1 - 0.08, zp1 + 0.65, 0.055, 0.014, segs=14, mk="verdigris")
    mb.uv_sphere(fx, fy, zp1 + 0.20, 0.18, "verdigris", segs=16, rings=10)

def _add_leaf_tree(mb, bx, by, h=9.5, r_canopy=3.6, seed=11):
    """Lush organic branching campus tree with 320+ multi-frond leaf cards (zero faceted spheres!)."""
    rng = random.Random(seed)
    wx, wy = B_FRM.xy(bx, by)
    # Tapered trunk + 5 spreading main boughs
    mb.cyl_z(wx, wy, -0.05, h * 0.42, 0.26, 0.16, segs=12, mk="walnut")
    bough_tips = []
    for i in range(6):
        ang = 2 * math.pi * i / 6.0 + rng.uniform(-0.22, 0.22)
        br = r_canopy * rng.uniform(0.45, 0.72)
        bz = h * rng.uniform(0.58, 0.80)
        p_mid = (wx + 0.45 * br * math.cos(ang), wy + 0.45 * br * math.sin(ang), h * 0.44)
        p_tip = (wx + br * math.cos(ang), wy + br * math.sin(ang), bz)
        mb.cyl_axis((wx, wy, h * 0.34), p_mid, 0.095, "walnut", segs=8)
        mb.cyl_axis(p_mid, p_tip, 0.055, "walnut", segs=7)
        bough_tips.append(p_tip)
    bough_tips.append((wx, wy, h * 0.88))
    # 336 lush layered diamond/quad leaf-frond cards clustered organically around boughs!
    f_mats = ("foliage_dk", "foliage_mid", "foliage_lt")
    for k in range(336):
        cx, cy, cz = bough_tips[k % len(bough_tips)]
        th = rng.uniform(0, 2 * math.pi); ph = rng.uniform(-0.65, 1.15)
        rad = r_canopy * rng.uniform(0.12, 0.62)
        lx = cx + rad * math.cos(th) * math.cos(ph)
        ly = cy + rad * math.sin(th) * math.cos(ph)
        lz = max(h * 0.32, cz + rad * 0.78 * math.sin(ph))
        sz = rng.uniform(0.32, 0.56)
        a1 = rng.uniform(0, 2 * math.pi); tilt = rng.uniform(-0.55, 0.55)
        dx1, dy1 = sz * math.cos(a1), sz * math.sin(a1)
        dx2, dy2 = -sz * 0.65 * math.sin(a1), sz * 0.65 * math.cos(a1)
        dz1 = sz * 0.45 * math.sin(tilt); dz2 = sz * 0.35 * math.cos(tilt)
        mk = f_mats[2 if lz > h * 0.72 else (1 if k % 3 else 0)]
        mb.quad((lx - dx1, ly - dy1, lz - dz1), (lx + dx2, ly + dy2, lz + dz2),
                (lx + dx1, ly + dy1, lz + dz1), (lx - dx2, ly - dy2, lz - dz2), mk)

def _add_hedge_row(mb, s0, s1, d0, d1, h=0.82, seed=42):
    """Continuous dark-mulch foundation bed + dense multi-frond boxwood hedge (zero blocky boxes!)."""
    rng = random.Random(seed)
    mb.box(s0, s1, d0, d1, -0.02, 0.06, "mulch")
    mb.box(s0 + 0.28, s1 - 0.28, d0 + 0.28, d1 - 0.28, 0.06, h * 0.50, "foliage_dk")
    L = max(s1 - s0, d1 - d0)
    n_cards = max(84, int(L * 42))
    f_mats = ("foliage_dk", "foliage_mid", "foliage_lt")
    for k in range(n_cards):
        sx = rng.uniform(s0 + 0.12, s1 - 0.12)
        dy = rng.uniform(d0 + 0.12, d1 - 0.12)
        zz = rng.uniform(0.12, h + 0.05)
        wx, wy = B_FRM.xy(sx, dy)
        sz = rng.uniform(0.15, 0.26); ang = rng.uniform(0, 2 * math.pi)
        dx1, dy1 = sz * math.cos(ang), sz * math.sin(ang)
        dx2, dy2 = -sz * 0.65 * math.sin(ang), sz * 0.65 * math.cos(ang)
        mk = f_mats[2 if zz > h * 0.78 else (1 if k % 2 else 0)]
        mb.quad((wx - dx1, wy - dy1, zz - 0.06), (wx + dx2, wy + dy2, zz + 0.07),
                (wx + dx1, wy + dy1, zz + 0.05), (wx - dx2, wy - dy2, zz - 0.05), mk)

def _add_cafe_table(mb, bx, by, z=0.10):
    """Outdoor café table w/ 3 metal bistro chairs on the South brick patio terrace (exact sv_04/05!)."""
    wx, wy = B_FRM.xy(bx, by)
    mb.cyl_z(wx, wy, z, z + 0.04, 0.34, 0.34, segs=18, mk="iron")
    mb.cyl_z(wx, wy, z + 0.04, z + 0.73, 0.035, 0.035, segs=12, mk="iron")
    mb.cyl_z(wx, wy, z + 0.73, z + 0.77, 0.56, 0.56, segs=24, mk="bronze")
    for k in range(3):
        ang = 2 * math.pi * k / 3.0 + 0.4
        cx, cy = wx + 0.76 * math.cos(ang), wy + 0.76 * math.sin(ang)
        mb.cyl_z(cx, cy, z + 0.44, z + 0.47, 0.22, 0.22, segs=16, mk="iron")
        for a2 in (0.4, 2.0, 3.6, 5.2):
            mb.cyl_z(cx + 0.16 * math.cos(a2), cy + 0.16 * math.sin(a2), z, z + 0.44, 0.015, 0.015, segs=8, mk="iron")
        bx2, by2 = cx + 0.19 * math.cos(ang), cy + 0.19 * math.sin(ang)
        mb.cyl_z(bx2, by2, z + 0.46, z + 0.84, 0.018, 0.018, segs=8, mk="iron")
        mb.cyl_z(bx2, by2, z + 0.72, z + 0.86, 0.14, 0.14, segs=12, mk="iron")

def _add_campus_lamp(mb, bx, by):
    """Purdue heritage black cast-iron street lamp post w/ warm glowing globe."""
    wx, wy = B_FRM.xy(bx, by)
    mb.cyl_z(wx, wy, 0.0, 0.55, 0.16, 0.11, segs=14, mk="iron")
    mb.cyl_z(wx, wy, 0.55, 3.35, 0.065, 0.045, segs=14, mk="iron")
    mb.cyl_z(wx, wy, 3.35, 3.55, 0.13, 0.08, segs=14, mk="iron")
    mb.uv_sphere(wx, wy, 3.78, 0.22, "lamp_glow", segs=16, rings=10)
    mb.cyl_z(wx, wy, 3.96, 4.10, 0.14, 0.02, segs=14, mk="iron")

def _add_bicycle(mb, bx, by, yaw_deg=0.0):
    """Crisp campus bicycle w/ hollow spoked rims parked at NW bike rack."""
    fr = Frame2D(B_FRM.xy(bx, by), B_FRM.xy(bx + math.cos(math.radians(yaw_deg)), by + math.sin(math.radians(yaw_deg))))
    # Two hollow polygonal wheels (radius 0.32m)
    for sx in (-0.52, 0.52):
        segs = 16; r = 0.32; cz = 0.34
        for i in range(segs):
            a0 = 2 * math.pi * i / segs; a1 = 2 * math.pi * (i + 1) / segs
            mb.cyl_axis(fr.pt(sx + r * math.cos(a0), 0.0, cz + r * math.sin(a0)),
                        fr.pt(sx + r * math.cos(a1), 0.0, cz + r * math.sin(a1)), 0.022, "charcoal", segs=6)
    # Diamond frame, handlebars & seat
    mb.cyl_axis(fr.pt(-0.52, 0, 0.34), fr.pt(-0.08, 0, 0.36), 0.018, "lab_blue", segs=8)
    mb.cyl_axis(fr.pt(-0.08, 0, 0.36), fr.pt(-0.18, 0, 0.80), 0.018, "lab_blue", segs=8)
    mb.cyl_axis(fr.pt(-0.18, 0, 0.80), fr.pt(0.38, 0, 0.82), 0.018, "lab_blue", segs=8)
    mb.cyl_axis(fr.pt(-0.08, 0, 0.36), fr.pt(0.38, 0, 0.82), 0.018, "lab_blue", segs=8)
    mb.cyl_axis(fr.pt(0.38, 0, 0.82), fr.pt(0.52, 0, 0.34), 0.018, "lab_blue", segs=8)
    mb.cyl_axis(fr.pt(0.36, -0.24, 0.90), fr.pt(0.36, 0.24, 0.90), 0.016, "chrome", segs=8)
    mb.fbox(fr, -0.28, -0.10, -0.07, 0.07, 0.84, 0.89, "charcoal")

def build_exterior_roof_site(mb):
    """Build sloped terracotta clay-tile mansard roof, 15 verdigris dormers, monumental 24.10m
    Belfry Cupola, 1981 bronze penthouse, annex TPO roofs, downspouts, patio terrace, walks & trees.
    """
    en_s0, en_s1, en_d0, en_d1 = W_EN
    ep_s0, ep_s1, ep_d0, ep_d1 = W_EP
    sh_s0, sh_s1, sh_d0, sh_d1 = W_SH
    sp_s0, sp_s1, sp_d0, sp_d1 = W_SP
    cn_s0, cn_s1, cn_d0, cn_d1 = W_CONN
    w8_s0, w8_s1, w8_d0, w8_d1 = W_W81
    wn_s0, wn_s1, wn_d0, wn_d1 = W_WN
    nw_s0, nw_s1, nw_d0, nw_d1 = W_NW1
    ic_s0, ic_s1, ic_d0, ic_d1 = W_IC1

    # 1. SLOPED TERRACOTTA CLAY-TILE HIPPED MANSARD PERIMETER ROOF (Z_CORN=12.95 -> Z_MANS=15.30m)
    ov = 0.26; ins = 2.55; ze = Z_CORN; zm = Z_MANS
    # Recessed dark-membrane mechanical roof deck inside the L-wing mansard (Z=14.70m, exact LiDAR p50!)
    mb.box(en_s0 + ins - 0.15, en_s1 - ins + 0.15, en_d0 + ins - 0.15, en_d1 - ins + 0.15, 14.55, 14.72, "roof_dark")
    mb.box(sh_s0 + ins - 0.15, en_s0 + ins, sh_d0 + ins - 0.15, sh_d1 - ins + 0.15, 14.55, 14.72, "roof_dark")
    # Inner vertical parapet curb lining the recessed well (14.72 .. 15.30m)
    mb.box(en_s0 + ins - 0.15, en_s1 - ins + 0.15, en_d1 - ins, en_d1 - ins + 0.15, 14.72, zm + 0.04, "verdigris")
    mb.box(en_s1 - ins, en_s1 - ins + 0.15, en_d0 + ins, en_d1 - ins, 14.72, zm + 0.04, "verdigris")
    mb.box(sh_s0 + ins - 0.15, en_s1 - ins + 0.15, sh_d0 + ins - 0.15, sh_d0 + ins, 14.72, zm + 0.04, "verdigris")
    mb.box(sh_s0 + ins - 0.15, sh_s0 + ins, sh_d0 + ins, sh_d1 - ins, 14.72, zm + 0.04, "verdigris")
    mb.box(sh_s0 + ins, en_s0 + ins, sh_d1 - ins, sh_d1 - ins + 0.15, 14.72, zm + 0.04, "verdigris")
    mb.box(en_s0 + ins - 0.15, en_s0 + ins, sh_d1 - ins, en_d1 - ins, 14.72, zm + 0.04, "verdigris")

    # Outer terracotta clay-tile mansard slopes (clean watertight mitered quads!)
    # East slope (full N-S run along S. University St, outer line at ep_s1+ov for proud center & en_s1+ov ends)
    _slope_quad(mb, (en_s1 + ov, en_d0 - ov), (en_s1 + ov, en_d1 + ov),
                (en_s1 - ins, en_d1 - ins), (en_s1 - ins, en_d0 + ins), ze, zm, "clay_tile")
    # Center East proud bay hipped clay-tile cap seamlessly tucking into main East mansard (zero ears!)
    _slope_quad(mb, (ep_s1 + ov, ep_d0 - ov), (ep_s1 + ov, ep_d1 + ov),
                (en_s1 - ins, ep_d1 - ins), (en_s1 - ins, ep_d0 + ins), ze, zm, "clay_tile")
    mb.poly([B_FRM.pt(en_s1 + ov, ep_d1 + ov, ze), B_FRM.pt(ep_s1 + ov, ep_d1 + ov, ze),
             B_FRM.pt(en_s1 - ins, ep_d1 - ins, zm)], "clay_tile")
    mb.poly([B_FRM.pt(ep_s1 + ov, ep_d0 - ov, ze), B_FRM.pt(en_s1 + ov, ep_d0 - ov, ze),
             B_FRM.pt(en_s1 - ins, ep_d0 + ins, zm)], "clay_tile")
    # North slope (State St)
    _slope_quad(mb, (en_s1 + ov, en_d1 + ov), (en_s0 - ov, en_d1 + ov),
                (en_s0 + ins, en_d1 - ins), (en_s1 - ins, en_d1 - ins), ze, zm, "clay_tile")
    # South main slope (1938 South wing + East leg)
    _slope_quad(mb, (sh_s0 - ov, sh_d0 - ov), (en_s1 + ov, en_d0 - ov),
                (en_s1 - ins, en_d0 + ins), (sh_s0 + ins, sh_d0 + ins), ze, zm, "clay_tile")
    # South Portico Pavilion hipped clay-tile projection roof (W_SP)
    _slope_quad(mb, (sp_s0 - ov, sp_d0 - ov), (sp_s1 + ov, sp_d0 - ov),
                (sp_s1 - 1.6, sp_d1 + 0.5), (sp_s0 + 1.6, sp_d1 + 0.5), ze, zm - 0.06, "clay_tile")
    mb.poly([B_FRM.pt(sp_s1 + ov, sp_d0 - ov, ze), B_FRM.pt(sp_s1 + ov, sp_d1, ze),
             B_FRM.pt(sp_s1 - 1.6, sp_d1 + 0.5, zm - 0.06)], "clay_tile")
    mb.poly([B_FRM.pt(sp_s0 - ov, sp_d1, ze), B_FRM.pt(sp_s0 - ov, sp_d0 - ov, ze),
             B_FRM.pt(sp_s0 + 1.6, sp_d1 + 0.5, zm - 0.06)], "clay_tile")
    # West slope of South Wing, North inner-court slope of South Wing, and West inner-court slope of East-North Wing
    _slope_quad(mb, (sh_s0 - ov, sh_d1 + ov), (sh_s0 - ov, sh_d0 - ov),
                (sh_s0 + ins, sh_d0 + ins), (sh_s0 + ins, sh_d1 - ins), ze, zm, "clay_tile")
    _slope_quad(mb, (en_s0 + ins, sh_d1 + ov), (sh_s0 - ov, sh_d1 + ov),
                (sh_s0 + ins, sh_d1 - ins), (en_s0 + ins, sh_d1 - ins), ze, zm, "clay_tile")
    _slope_quad(mb, (en_s0 - ov, en_d1 + ov), (en_s0 - ov, sh_d1 - ins),
                (en_s0 + ins, sh_d1 - ins), (en_s0 + ins, en_d1 - ins), ze, zm, "clay_tile")

    # 2. 15 ICONIC ARCHED VERDIGRIS-GREEN COPPER LOUVERED DORMERS (5 East, 4 South, 4 West Court, 2 North!)
    fr_de_end = Frame2D(B_FRM.xy(en_s1 + 0.02, en_d0), B_FRM.xy(en_s1 + 0.02, en_d1))
    for d_y in (7.5, 51.5):
        _add_copper_dormer(mb, fr_de_end, d_y)
    fr_de_mid = Frame2D(B_FRM.xy(ep_s1 + 0.02, en_d0), B_FRM.xy(ep_s1 + 0.02, en_d1))
    for d_y in (19.2, 29.85, 40.5):
        _add_copper_dormer(mb, fr_de_mid, d_y)
    fr_ds = Frame2D(B_FRM.xy(sh_s0, sh_d0 - 0.02), B_FRM.xy(en_s1, sh_d0 - 0.02))
    for s_x in (4.5, 10.2, 26.8, 30.8):
        _add_copper_dormer(mb, fr_ds, s_x)
    fr_dw = Frame2D(B_FRM.xy(en_s0 - 0.02, en_d1), B_FRM.xy(en_s0 - 0.02, sh_d1))
    for d_y in (6.5, 14.5, 22.5, 30.5):
        _add_copper_dormer(mb, fr_dw, d_y)
    fr_dn = Frame2D(B_FRM.xy(en_s1, en_d1 + 0.02), B_FRM.xy(en_s0, en_d1 + 0.02))
    for s_x in (5.2, 13.4):
        _add_copper_dormer(mb, fr_dn, s_x)

    # 3. MONUMENTAL CENTRAL BRICK & VERDIGRIS-COPPER BELFRY CUPOLA (Z = 14.70 .. 24.10m!)
    _add_belfry_cupola(mb, cx=12.90, cy=7.22)

    # 4. HISTORIC LAB FUME-HOOD EXHAUST STACKS & ROOF MECHANICALS (in recessed dark-membrane well)
    for sx, sy, sh in [(10.5, 25.5, 2.3), (15.2, 25.5, 2.3), (10.5, 19.0, 2.1), (15.2, 19.0, 2.1),
                       (10.5, -13.0, 2.1), (15.2, -13.0, 2.1), (-5.5, -14.5, 2.2), (1.0, -14.5, 2.2)]:
        wx, wy = B_FRM.xy(sx, sy)
        mb.box(sx - 0.45, sx + 0.45, sy - 0.45, sy + 0.45, 14.72, 15.35, "galv")
        mb.cyl_z(wx, wy, 15.35, 14.72 + sh, 0.24, 0.20, segs=16, mk="galv")
        mb.cyl_z(wx, wy, 14.72 + sh, 14.72 + sh + 0.16, 0.34, 0.10, segs=16, mk="galv")

    # 5. SE CONNECTOR ROOF, 1981 WEST WING ROOF + GIANT INSET BRONZE PENTHOUSE (Z = 13.20 .. 17.85m!)
    mb.box(cn_s0, cn_s1, cn_d0, cn_d1, Z_CORN - 0.18, Z_CORN, "roof_dark")
    mb.box(w8_s0 + 0.30, w8_s1 - 0.30, w8_d0 + 0.30, w8_d1 - 0.30, Z_W81 - 0.24, Z_W81 - 0.06, "roof_dark")
    mb.box(wn_s0 + 0.30, wn_s1, wn_d0 + 0.30, wn_d1 - 0.30, Z_WLINK - 0.22, Z_WLINK - 0.06, "roof_dark")
    # Giant inset dark-bronze louvered rooftop mechanical penthouse (LiDAR p90=17.72, max=17.94m!)
    px0, px1, py0, py1 = -32.20, -17.70, -19.80, -3.40
    mb.box(px0, px1, py0, py1, Z_W81 - 0.06, Z_W81_P - 0.14, "bronze")
    mb.box(px0 - 0.08, px1 + 0.08, py0 - 0.08, py1 + 0.08, Z_W81_P - 0.14, Z_W81_P + 0.04, "bronze")
    mb.box(px0 + 0.10, px1 - 0.10, py0 + 0.10, py1 - 0.10, Z_W81_P - 0.05, Z_W81_P + 0.02, "roof_white")
    # Horizontal louver accent ribs & vertical pilasters on penthouse
    for k in range(10):
        zl = Z_W81 + 0.45 + k * 0.40
        mb.box(px0 - 0.05, px1 + 0.05, py0 - 0.05, py1 + 0.05, zl, zl + 0.08, "charcoal")
    # 4 tall galvanized lab fume-hood exhaust stacks on 1981 penthouse
    for sx, sy in [(-29.0, -7.5), (-25.0, -7.5), (-21.0, -7.5), (-25.0, -15.0)]:
        wx, wy = B_FRM.xy(sx, sy)
        mb.cyl_z(wx, wy, Z_W81_P, Z_W81_P + 1.55, 0.36, 0.30, segs=18, mk="galv")

    # 6. NW 1-STORY ANNEX & INNER-COURT 1-STORY ANNEX FLAT WHITE-TPO ROOFS
    mb.box(nw_s0 + 0.30, nw_s1, nw_d0 + 0.30, nw_d1 - 0.30, Z_NW1 - 0.22, Z_NW1 - 0.05, "roof_white")
    mb.box(-5.5, -2.5, 30.8, 33.4, Z_NW1 - 0.05, Z_NW1 + 0.95, "galv")
    mb.box(ic_s0 + 0.30, ic_s1, ic_d0 + 0.30, ic_d1 - 0.30, Z_IC1 - 0.22, Z_IC1 - 0.05, "roof_white")
    mb.box(-2.8, 0.8, -2.5, 1.2, Z_IC1 - 0.05, Z_IC1 + 1.15, "galv")

    # 7. VERDIGRIS-GREEN COPPER DOWNSPOUTS AT HISTORIC CORNERS (exact sv_01/02!)
    for sx, sy in [(en_s1 + 0.08, ep_d1 + 0.14), (en_s1 + 0.08, ep_d0 - 0.14),
                   (en_s1 + 0.08, en_d0 + 0.25), (sp_s1 + 0.10, sp_d1 - 0.10), (sp_s0 - 0.10, sp_d1 - 0.10)]:
        wx, wy = B_FRM.xy(sx, sy)
        mb.cyl_z(wx, wy, 0.05, Z_CORN - 0.05, 0.065, 0.065, segs=10, mk="verdigris")
        mb.box(sx - 0.14, sx + 0.14, sy - 0.14, sy + 0.14, Z_CORN - 0.45, Z_CORN - 0.05, "verdigris")

    # 8. SITE HARDSCAPE: SOUTH BRICK PATIO TERRACE, SIDEWALKS, NW PAD, LAMPS & BIKE RACK
    # South brick & limestone café seating patio flanking AGRICULTURAL CHEMISTRY steps (exact sv_04/05!)
    for sa, sb in [(-10.5, -0.3), (10.7, 21.0)]:
        mb.box(sa, sb, -27.9, -23.0, -0.02, 0.10, "concrete")
        mb.box(sa, sb, -28.15, -27.85, 0.0, 0.56, "brick_red")
        mb.box(sa - 0.04, sb + 0.04, -28.22, -27.78, 0.56, 0.66, "limestone")
    for tx, ty in [(-8.0, -25.6), (-3.2, -25.6), (13.4, -25.6), (18.2, -25.6)]:
        _add_cafe_table(mb, tx, ty, z=0.10)
    # S. University St East sidewalk + East portico connector + South Ag Mall walkway (zero corner overlap!)
    mb.box(27.0, 30.2, -31.8, 40.0, -0.03, 0.05, "concrete")
    mb.box(22.9, 27.0, 4.2, 10.2, -0.03, 0.05, "concrete")
    mb.box(-38.0, 27.0, -31.8, -28.6, -0.03, 0.05, "concrete")
    mb.box(2.0, 8.3, -28.6, -26.0, -0.03, 0.05, "concrete")
    # NW Asphalt receiving pad & bike rack w/ 3 campus bicycles (tight to BCHM parcel, 0 Smith Hall overlap!)
    mb.box(-12.5, -8.3, 27.5, 35.8, -0.03, 0.03, "asphalt")
    mb.box(-12.5, -8.8, 23.6, 26.2, -0.03, 0.05, "concrete")
    for rx in (-11.9, -10.7, -9.5):
        wx, wy = B_FRM.xy(rx, 24.9)
        mb.cyl_z(wx, wy - 0.35, 0.05, 0.78, 0.024, 0.024, segs=10, mk="iron")
        mb.cyl_z(wx, wy + 0.35, 0.05, 0.78, 0.024, 0.024, segs=10, mk="iron")
        mb.cyl_axis((wx, wy - 0.35, 0.78), (wx, wy + 0.35, 0.78), 0.024, "iron", segs=10)
    _add_bicycle(mb, -11.7, 24.9, yaw_deg=88.0)
    _add_bicycle(mb, -10.5, 24.9, yaw_deg=92.0)
    _add_bicycle(mb, -9.3, 24.9, yaw_deg=85.0)
    # 4 Heritage Purdue campus street lamps
    for lx, ly in [(26.4, 15.5), (26.4, -2.5), (12.5, -28.4), (-2.0, -28.4)]:
        _add_campus_lamp(mb, lx, ly)

    # 9. CONTINUOUS BOXWOOD FOUNDATION HEDGES & 7 LUSH MULTI-FROND BRANCHING TREES (clear of porticos!)
    _add_hedge_row(mb, 23.1, 24.5, 13.0, 20.6, h=0.85, seed=101)
    _add_hedge_row(mb, 23.1, 24.5, -6.2, 1.4, h=0.85, seed=102)
    _add_hedge_row(mb, 22.3, 23.7, 22.2, 35.8, h=0.85, seed=103)
    _add_hedge_row(mb, 22.3, 23.7, -21.8, -8.2, h=0.85, seed=104)
    _add_hedge_row(mb, 4.4, 21.4, 37.2, 38.6, h=0.82, seed=105)
    _add_hedge_row(mb, -34.8, -15.2, -25.0, -23.5, h=0.88, seed=106)
    for tx, ty, th, tr, sd in [
        (25.2, 32.5, 9.4, 3.2, 201),
        (25.2, -16.5, 9.6, 3.2, 202),
        (16.0, 39.2, 9.6, 3.2, 203),
        (-18.5, -26.8, 9.4, 3.2, 204),
        (-33.5, -26.8, 9.8, 3.3, 205),
        (-36.5, 3.8, 9.4, 3.2, 206),
        (-22.5, 4.2, 9.0, 3.2, 207),
    ]:
        _add_leaf_tree(mb, tx, ty, h=th, r_canopy=tr, seed=sd)
