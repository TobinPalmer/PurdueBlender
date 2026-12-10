import math, random
from acacia_common import A_FRM, Frame2D, Z_L1, W_NORTH, W_MAIN, W_PORCH, W_SUN

def _add_leaf_tree(mb, bx, by, h=9.6, r_canopy=3.0, seed=11):
    """Lush organic branching campus oak with 320 multi-frond leaf cards (strictly clear of walls & windows!)."""
    rng = random.Random(seed)
    wx, wy = A_FRM.xy(bx, by)
    mb.cyl_z(wx, wy, -0.04, h * 0.42, 0.24, 0.15, segs=12, mk="walnut")
    tips = []
    for i in range(6):
        ang = 2 * math.pi * i / 6.0 + rng.uniform(-0.20, 0.20)
        br = r_canopy * rng.uniform(0.45, 0.72); bz = h * rng.uniform(0.58, 0.80)
        p_mid = (wx + 0.45 * br * math.cos(ang), wy + 0.45 * br * math.sin(ang), h * 0.44)
        p_tip = (wx + br * math.cos(ang), wy + br * math.sin(ang), bz)
        mb.cyl_axis((wx, wy, h * 0.34), p_mid, 0.09, "walnut", segs=8)
        mb.cyl_axis(p_mid, p_tip, 0.05, "walnut", segs=7)
        tips.append(p_tip)
    tips.append((wx, wy, h * 0.88))
    f_mats = ("foliage_dk", "foliage_mid", "foliage_lt")
    for k in range(324):
        cx, cy, cz = tips[k % len(tips)]
        th = rng.uniform(0, 2 * math.pi); ph = rng.uniform(-0.60, 1.15)
        rad = r_canopy * rng.uniform(0.12, 0.62)
        lx = cx + rad * math.cos(th) * math.cos(ph); ly = cy + rad * math.sin(th) * math.cos(ph)
        lz = max(h * 0.32, cz + rad * 0.78 * math.sin(ph))
        sz = rng.uniform(0.30, 0.52); a1 = rng.uniform(0, 2 * math.pi); tilt = rng.uniform(-0.55, 0.55)
        dx1, dy1 = sz * math.cos(a1), sz * math.sin(a1)
        dx2, dy2 = -sz * 0.65 * math.sin(a1), sz * 0.65 * math.cos(a1)
        dz1, dz2 = sz * 0.42 * math.sin(tilt), sz * 0.34 * math.cos(tilt)
        mk = f_mats[2 if lz > h * 0.72 else (1 if k % 3 else 0)]
        mb.quad((lx - dx1, ly - dy1, lz - dz1), (lx + dx2, ly + dy2, lz + dz2),
                (lx + dx1, ly + dy1, lz + dz1), (lx - dx2, ly - dy2, lz - dz2), mk)

def _add_hedge(mb, s0, s1, d0, d1, h=0.72, seed=42):
    rng = random.Random(seed)
    mb.box(s0, s1, d0, d1, -0.02, 0.05, "mulch")
    mb.box(s0 + 0.24, s1 - 0.24, d0 + 0.24, d1 - 0.24, 0.05, h * 0.48, "foliage_dk")
    L = max(s1 - s0, d1 - d0)
    f_mats = ("foliage_dk", "foliage_mid", "foliage_lt")
    for k in range(max(72, int(L * 38))):
        sx = rng.uniform(s0 + 0.10, s1 - 0.10); dy = rng.uniform(d0 + 0.10, d1 - 0.10)
        zz = rng.uniform(0.10, h + 0.05); wx, wy = A_FRM.xy(sx, dy)
        sz = rng.uniform(0.14, 0.24); ang = rng.uniform(0, 2 * math.pi)
        dx1, dy1 = sz * math.cos(ang), sz * math.sin(ang)
        dx2, dy2 = -sz * 0.65 * math.sin(ang), sz * 0.65 * math.cos(ang)
        mk = f_mats[2 if zz > h * 0.76 else (1 if k % 2 else 0)]
        mb.quad((wx - dx1, wy - dy1, zz - 0.05), (wx + dx2, wy + dy2, zz + 0.06),
                (wx + dx1, wy + dy1, zz + 0.05), (wx - dx2, wy - dy2, zz - 0.05), mk)

def _add_iron_rail(mb, p0, p1, z0, h=0.92, step=0.22):
    """Crisp black wrought-iron front terrace picket railing (exact sv_04, sv_05, acacia_front_porch.jpg!)."""
    x0, y0 = p0; x1, y1 = p1; L = math.hypot(x1 - x0, y1 - y0)
    mb.cyl_axis(A_FRM.pt(x0, y0, z0 + h), A_FRM.pt(x1, y1, z0 + h), 0.020, "iron", segs=8)
    mb.cyl_axis(A_FRM.pt(x0, y0, z0 + 0.10), A_FRM.pt(x1, y1, z0 + 0.10), 0.016, "iron", segs=8)
    n = max(2, int(L / step))
    for i in range(n + 1):
        t = i / n
        wx, wy = A_FRM.xy(x0 + t * (x1 - x0), y0 + t * (y1 - y0))
        mb.cyl_z(wx, wy, z0, z0 + h, 0.012, 0.012, segs=6, mk="iron")

def build_site(mb):
    """Elevated West brick front terraces w/ iron railings & Acacia/AKAKIA sign, curving walkway,
    SW stone monument sign, Purdue street lamps, hedges & campus trees (strictly Y_local <= +9.8m!).
    """
    ms0, ms1, md0, md1 = W_MAIN
    uv01 = [(0, 0), (1, 0), (1, 1), (0, 1)]

    # 1. ELEVATED WEST FRONT BRICK TERRACE PATIOS FLANKING PORCH (exact sv_04, sv_05, acacia_front_porch.jpg!)
    # South Terrace: s=[-6.45..-4.35], d=[-20.45..-8.38], Z=0..Z_L1=0.85m
    mb.box(-6.45, ms0, -20.45, -8.38, 0.0, Z_L1 - 0.10, "brick")
    mb.box(-6.52, ms0, -20.50, -8.38, Z_L1 - 0.10, Z_L1, "limestone")
    # 3 Brick terrace piers w/ limestone caps along South terrace front edge (s=-6.45)
    for py in (-19.8, -14.5, -10.5):
        mb.box(-6.62, -6.02, py - 0.30, py + 0.30, 0.0, Z_L1 + 1.05, "brick")
        mb.box(-6.68, -5.96, py - 0.36, py + 0.36, Z_L1 + 1.05, Z_L1 + 1.18, "limestone")
    _add_iron_rail(mb, (-6.32, -19.5), (-6.32, -14.8), Z_L1, h=0.92)
    _add_iron_rail(mb, (-6.32, -14.2), (-6.32, -10.8), Z_L1, h=0.92)
    _add_iron_rail(mb, (-6.32, -10.2), (-6.32, -8.42), Z_L1, h=0.92)
    # Iconic Black & Gold "Acacia / AKAKIA" Chapter Patio Banner on South Front Railing (exact sv_04/05!)
    fr_ps = Frame2D(A_FRM.xy(-6.40, -10.9), A_FRM.xy(-6.40, -14.1))
    mb.fbox(fr_ps, 0.25, 2.95, -0.05, 0.03, Z_L1 + 0.18, Z_L1 + 1.52, "iron")
    mb.quad(fr_ps.pt(0.30, -0.056, Z_L1 + 0.22), fr_ps.pt(2.90, -0.056, Z_L1 + 0.22),
            fr_ps.pt(2.90, -0.056, Z_L1 + 1.48), fr_ps.pt(0.30, -0.056, Z_L1 + 1.48), "tex_patio", uvs=uv01)

    # North Terrace: s=[-6.45..-4.35], d=[-2.34..+1.55], Z=0..Z_L1=0.85m w/ wooden picnic table (acacia_front_porch.jpg!)
    mb.box(-6.45, ms0, -2.34, 1.55, 0.0, Z_L1 - 0.10, "brick")
    mb.box(-6.52, ms0, -2.34, 1.55, Z_L1 - 0.10, Z_L1, "limestone")
    _add_iron_rail(mb, (-6.32, -2.30), (-6.32, 1.48), Z_L1, h=0.92)
    # Wooden picnic table on North terrace
    mb.box(-5.70, -4.90, -1.25, 0.45, Z_L1 + 0.72, Z_L1 + 0.78, "walnut")
    for ox in (-6.05, -4.55):
        mb.box(ox - 0.15, ox + 0.15, -1.20, 0.40, Z_L1 + 0.42, Z_L1 + 0.47, "walnut")
    for dy_p in (-0.95, 0.15):
        mb.box(-5.95, -4.65, dy_p - 0.05, dy_p + 0.05, Z_L1, Z_L1 + 0.72, "walnut")

    # 2. CURVING WEST ENTRY WALKWAY, WALDRON ST SIDEWALK & SW MONUMENT SIGN (exact esri_z20!)
    # Curving concrete walkway from porch steps (-8.1, -5.36) gracefully out to Waldron St sidewalk (s=-14.8)!
    pts_w = [(-8.05, -5.36), (-9.8, -5.55), (-11.6, -6.25), (-13.2, -7.15), (-15.0, -7.65)]
    for i in range(len(pts_w) - 1):
        a, b = pts_w[i], pts_w[i + 1]
        fr_w = Frame2D(A_FRM.xy(*a), A_FRM.xy(*b))
        mb.fbox(fr_w, -0.08, fr_w.L + 0.08, -0.92, 0.92, -0.02, 0.04, "concrete")
    # West Waldron Street sidewalk (s=[-16.6..-14.8], d=[-27.5..+9.0]) & South 6th St walk (d=[-27.5..-25.8], s=[-14.8..12.2])
    mb.box(-16.6, -14.8, -27.5, 9.0, -0.02, 0.04, "concrete")
    mb.box(-14.8, 12.2, -27.5, -25.8, -0.02, 0.04, "concrete")
    # South Sun Room low red-brick courtyard wall (exact sv_01 & sv_02!)
    mb.box(-4.40, 8.35, -25.60, -25.25, 0.0, 0.78, "brick")
    mb.box(-4.46, 8.41, -25.66, -25.19, 0.78, 0.88, "limestone")
    # East Alley Asphalt Parking Strip (s=[10.5..13.8], d=[-25.8..+8.5] — strictly Y_local <= +8.5, 0 neighbor collisions!)
    mb.box(10.5, 13.8, -25.8, 8.5, -0.03, 0.02, "asphalt")

    # 3. SW CORNER DIAGONAL STONE "ACACIA FRATERNITY • 608 WALDRON" MONUMENT SIGN (45-deg facing Waldron & 6th St!)
    fr_m = Frame2D(A_FRM.xy(-13.3, -22.2), A_FRM.xy(-11.1, -24.4))  # -D faces directly SW toward intersection!
    mb.fbox(fr_m, 0.0, fr_m.L, -0.28, 0.28, 0.0, 0.34, "brick")
    mb.fbox(fr_m, 0.08, fr_m.L - 0.08, -0.24, 0.24, 0.34, 1.48, "limestone")
    mb.fbox(fr_m, -0.04, fr_m.L + 0.04, -0.32, 0.32, 1.48, 1.62, "limestone")
    # Double-sided bronze/limestone chapter monument plaque (crisp from SW intersection AND NE lawn!)
    mb.quad(fr_m.pt(0.20, -0.248, 0.44), fr_m.pt(fr_m.L - 0.20, -0.248, 0.44),
            fr_m.pt(fr_m.L - 0.20, -0.248, 1.38), fr_m.pt(0.20, -0.248, 1.38), "tex_monument", uvs=uv01)
    mb.quad(fr_m.pt(fr_m.L - 0.20, 0.248, 0.44), fr_m.pt(0.20, 0.248, 0.44),
            fr_m.pt(0.20, 0.248, 1.38), fr_m.pt(fr_m.L - 0.20, 0.248, 1.38), "tex_monument", uvs=uv01)

    # 4. HERITAGE PURDUE STREET LAMPS, FOUNDATION BOXWOOD HEDGES & 4 BRANCHING CAMPUS OAKS
    for lx, ly in [(-14.2, -4.0), (-14.2, -16.5), (-5.0, -25.2)]:
        wx, wy = A_FRM.xy(lx, ly)
        mb.cyl_z(wx, wy, 0.0, 0.48, 0.14, 0.09, segs=12, mk="iron")
        mb.cyl_z(wx, wy, 0.48, 3.15, 0.055, 0.04, segs=12, mk="iron")
        mb.uv_sphere(wx, wy, 3.45, 0.20, "lamp_glow", segs=16, rings=10)
    _add_hedge(mb, -7.8, -6.6, -20.2, -9.2, h=0.68, seed=71)
    _add_hedge(mb, -9.9, -8.8, 1.8, 7.2, h=0.72, seed=72)
    _add_hedge(mb, -4.2, 3.5, -25.0, -24.0, h=0.68, seed=73)
    # 4 Branching Campus Trees (positioned strictly inside parcel Y_local <= +9.8m & clear of ALL windows & entry!)
    for tx, ty, th, tr, sd in [
        (-13.2, 4.8, 9.2, 2.8, 301),
        (-12.8, -19.5, 9.6, 2.9, 302),
        (-7.5, -25.2, 8.8, 2.6, 303),
        (11.8, -24.5, 8.6, 2.5, 304),
    ]:
        _add_leaf_tree(mb, tx, ty, h=th, r_canopy=tr, seed=sd)
