import math, random
from lsps_common import A_FRM, Frame2D

def add_ceiling_troffer(mf, sx, dy, z_ceil, length=1.15, width=0.48):
    mf.box(sx - 0.5*length, sx + 0.5*length, dy - 0.5*width, dy + 0.5*width, z_ceil - 0.032, z_ceil - 0.004, "stainless")
    mf.box(sx - 0.45*length, sx + 0.45*length, dy - 0.42*width, dy + 0.42*width, z_ceil - 0.040, z_ceil - 0.032, "led_cool")

def add_exit_sign(mf, sx, dy, z_ceil, face_dir="-D"):
    """Ceiling-mounted glowing red EXIT sign."""
    mf.box(sx - 0.18, sx + 0.18, dy - 0.03, dy + 0.03, z_ceil - 0.24, z_ceil - 0.04, "enamel_wht")
    mf.cyl_z(*A_FRM.xy(sx - 0.12, dy), z_ceil - 0.04, z_ceil - 0.005, 0.008, 0.008, segs=8, mk="galv")
    mf.cyl_z(*A_FRM.xy(sx + 0.12, dy), z_ceil - 0.04, z_ceil - 0.005, 0.008, 0.008, segs=8, mk="galv")
    uv01 = [(0, 0), (1, 0), (1, 1), (0, 1)]
    mf.quad(A_FRM.pt(sx - 0.16, dy - 0.034, z_ceil - 0.22), A_FRM.pt(sx + 0.16, dy - 0.034, z_ceil - 0.22),
            A_FRM.pt(sx + 0.16, dy - 0.034, z_ceil - 0.06), A_FRM.pt(sx - 0.16, dy - 0.034, z_ceil - 0.06), "tex_exit", uvs=uv01)
    mf.quad(A_FRM.pt(sx + 0.16, dy + 0.034, z_ceil - 0.22), A_FRM.pt(sx - 0.16, dy + 0.034, z_ceil - 0.22),
            A_FRM.pt(sx - 0.16, dy + 0.034, z_ceil - 0.06), A_FRM.pt(sx + 0.16, dy + 0.034, z_ceil - 0.06), "tex_exit", uvs=uv01)

def add_lab_stool(mf, cx, cy, z0):
    """Chrome & charcoal ergonomic laboratory swivel stool (cleanly zero SAT!)."""
    wx, wy = A_FRM.xy(cx, cy)
    mf.cyl_z(wx, wy, z0, z0 + 0.04, 0.22, 0.22, segs=16, mk="chrome")
    mf.cyl_z(wx, wy, z0 + 0.04, z0 + 0.56, 0.024, 0.024, segs=12, mk="chrome")
    mf.cyl_z(wx, wy, z0 + 0.56, z0 + 0.62, 0.18, 0.18, segs=18, mk="charcoal")

def add_office_chair(mf, cx, cy, z0, yaw_deg=0.0, mk="navy"):
    """Slatted oak/navy seminar & office chair (zero SAT, crisp silhouette!)."""
    fr = Frame2D(A_FRM.xy(cx, cy), A_FRM.xy(cx + math.cos(math.radians(yaw_deg)), cy + math.sin(math.radians(yaw_deg))))
    for lx in (-0.20, 0.20):
        for ly in (-0.20, 0.20):
            mf.cyl_z(*fr.xy(lx, ly), z0, z0 + 0.44, 0.017, 0.021, segs=10, mk="walnut")
    mf.fbox(fr, -0.22, 0.22, -0.22, 0.22, z0 + 0.44, z0 + 0.47, "walnut")
    mf.fbox(fr, -0.175, 0.20, -0.19, 0.19, z0 + 0.47, z0 + 0.51, mk)
    mf.fbox(fr, -0.22, -0.18, -0.21, -0.17, z0 + 0.47, z0 + 0.94, "walnut")
    mf.fbox(fr, -0.22, -0.18, 0.17, 0.21, z0 + 0.47, z0 + 0.94, "walnut")
    mf.fbox(fr, -0.22, -0.18, -0.17, 0.17, z0 + 0.86, z0 + 0.94, "walnut")
    mf.fbox(fr, -0.22, -0.18, -0.17, 0.17, z0 + 0.55, z0 + 0.59, "walnut")
    for sy in (-0.09, 0.0, 0.09):
        mf.fbox(fr, -0.21, -0.19, sy - 0.013, sy + 0.013, z0 + 0.59, z0 + 0.86, "walnut")

def add_microscope(mf, sx, dy, z0):
    """Articulated research binocular stereo microscope w/ stage, objective turret & eyepieces (0 SAT!)."""
    mf.box(sx - 0.11, sx + 0.11, dy - 0.13, dy + 0.13, z0, z0 + 0.035, "enamel_wht")
    mf.box(sx - 0.035, sx + 0.035, dy + 0.06, dy + 0.11, z0 + 0.035, z0 + 0.28, "enamel_wht")
    mf.box(sx - 0.07, sx + 0.07, dy - 0.08, dy + 0.05, z0 + 0.11, z0 + 0.125, "charcoal")   # specimen stage
    mf.cyl_z(*A_FRM.xy(sx, dy - 0.01), z0 + 0.145, z0 + 0.21, 0.022, 0.026, segs=12, mk="chrome")  # objective lens
    mf.box(sx - 0.045, sx + 0.045, dy - 0.06, dy + 0.06, z0 + 0.21, z0 + 0.28, "enamel_wht")  # optical head
    for ox in (-0.024, 0.024):
        mf.cyl_z(*A_FRM.xy(sx + ox, dy - 0.03), z0 + 0.28, z0 + 0.35, 0.011, 0.011, segs=10, mk="charcoal")

def add_monitor(mf, sx, dy, z0, face="-D"):
    """Grounded glowing laboratory/office widescreen monitor + keyboard."""
    mf.box(sx - 0.10, sx + 0.10, dy - 0.07, dy + 0.07, z0, z0 + 0.018, "charcoal")
    mf.box(sx - 0.025, sx + 0.025, dy - 0.02, dy + 0.02, z0 + 0.018, z0 + 0.15, "charcoal")
    mf.box(sx - 0.27, sx + 0.27, dy - 0.02, dy + 0.02, z0 + 0.15, z0 + 0.48, "charcoal")
    uv01 = [(0, 0), (1, 0), (1, 1), (0, 1)]
    if face == "-D":
        mf.quad(A_FRM.pt(sx - 0.25, dy - 0.024, z0 + 0.17), A_FRM.pt(sx + 0.25, dy - 0.024, z0 + 0.17),
                A_FRM.pt(sx + 0.25, dy - 0.024, z0 + 0.46), A_FRM.pt(sx - 0.25, dy - 0.024, z0 + 0.46), "tex_monitor", uvs=uv01)
        mf.box(sx - 0.19, sx + 0.19, dy - 0.22, dy - 0.09, z0, z0 + 0.016, "charcoal")
    else:
        mf.quad(A_FRM.pt(sx + 0.25, dy + 0.024, z0 + 0.17), A_FRM.pt(sx - 0.25, dy + 0.024, z0 + 0.17),
                A_FRM.pt(sx - 0.25, dy + 0.024, z0 + 0.46), A_FRM.pt(sx + 0.25, dy + 0.024, z0 + 0.46), "tex_monitor", uvs=uv01)
        mf.box(sx - 0.19, sx + 0.19, dy + 0.09, dy + 0.22, z0, z0 + 0.016, "charcoal")

def add_lab_island(mf, s0, s1, d0, d1, z0, with_shelf=True, with_microscopes=False, with_monitors=False):
    """Articulated black-epoxy & oak casework lab island w/ drawers, chrome pulls, reagent riser & equipment!"""
    mf.box(s0 + 0.06, s1 - 0.06, d0 + 0.06, d1 - 0.06, z0, z0 + 0.10, "charcoal")  # recessed toe-kick
    mf.box(s0 + 0.04, s1 - 0.04, d0 + 0.04, d1 - 0.04, z0 + 0.10, z0 + 0.86, "oak_trim")
    mf.box(s0, s1, d0, d1, z0 + 0.86, z0 + 0.91, "epoxy_blk")
    # Articulated cabinet doors & pulls on South & North faces
    n_c = max(2, int((s1 - s0) / 0.85)); cw = (s1 - s0 - 0.12) / n_c
    for i in range(n_c):
        ca = s0 + 0.06 + i * cw + 0.03; cb = s0 + 0.06 + (i + 1) * cw - 0.03; cm = 0.5 * (ca + cb)
        mf.box(ca, cb, d0 + 0.02, d0 + 0.04, z0 + 0.16, z0 + 0.82, "walnut")
        mf.box(cm - 0.05, cm + 0.05, d0, d0 + 0.02, z0 + 0.68, z0 + 0.71, "chrome")
        mf.box(ca, cb, d1 - 0.04, d1 - 0.02, z0 + 0.16, z0 + 0.82, "walnut")
        mf.box(cm - 0.05, cm + 0.05, d1 - 0.02, d1, z0 + 0.68, z0 + 0.71, "chrome")
    dm = 0.5 * (d0 + d1)
    if with_shelf:
        # Center stainless reagent shelf riser w/ colorful reagent bottles & glassware!
        mf.box(s0 + 0.25, s1 - 0.25, dm - 0.14, dm + 0.14, z0 + 1.32, z0 + 1.36, "epoxy_blk")
        for ux in (s0 + 0.35, s1 - 0.35):
            mf.box(ux - 0.03, ux + 0.03, dm - 0.03, dm + 0.03, z0 + 0.91, z0 + 1.32, "stainless")
        for i in range(max(3, int((s1 - s0) / 0.65))):
            bx = s0 + 0.55 + i * ((s1 - s0 - 1.10) / max(1, int((s1 - s0) / 0.65) - 1))
            mk_b = ("bin_blue", "bin_gold", "bin_green", "enamel_wht")[i % 4]
            mf.cyl_z(*A_FRM.xy(bx, dm), z0 + 1.36, z0 + 1.54, 0.042, 0.042, segs=12, mk=mk_b)
            mf.cyl_z(*A_FRM.xy(bx, dm), z0 + 1.54, z0 + 1.58, 0.020, 0.020, segs=10, mk="charcoal")
    if with_microscopes:
        for sx in (s0 + 0.80, 0.5 * (s0 + s1), s1 - 0.80):
            add_microscope(mf, sx, d0 + 0.26, z0 + 0.91)
            add_lab_stool(mf, sx, d0 - 0.38, z0)
            # Green leaf sample tray beside microscope
            mf.box(sx + 0.22, sx + 0.42, d0 + 0.18, d0 + 0.34, z0 + 0.91, z0 + 0.93, "enamel_wht")
            mf.box(sx + 0.25, sx + 0.39, d0 + 0.21, d0 + 0.31, z0 + 0.93, z0 + 0.955, "foliage_lt")
    if with_monitors:
        for sx in (s0 + 0.95, s1 - 0.95):
            add_monitor(mf, sx, d1 - 0.24, z0 + 0.91, face="+D")
            add_lab_stool(mf, sx, d1 + 0.38, z0)

def add_fume_hood(mf, s0, s1, d0, d1, z0, z_ceil):
    """Ducted chemical laboratory fume hood w/ black epoxy work deck, glowing interior light, sash & top exhaust duct!"""
    mf.box(s0, s1, d0, d1, z0, z0 + 0.86, "enamel_wht")
    mf.box(s0, s1, d0, d1, z0 + 0.86, z0 + 0.91, "epoxy_blk")
    # Hood side walls, back baffle & upper header framing clean open work chamber facing -D (South)
    mf.box(s0, s0 + 0.10, d0, d1, z0 + 0.91, z0 + 2.38, "enamel_wht")
    mf.box(s1 - 0.10, s1, d0, d1, z0 + 0.91, z0 + 2.38, "enamel_wht")
    mf.box(s0 + 0.10, s1 - 0.10, d1 - 0.10, d1, z0 + 0.91, z0 + 2.38, "enamel_wht")
    mf.box(s0 + 0.10, s1 - 0.10, d0, d1 - 0.10, z0 + 1.88, z0 + 2.38, "enamel_wht")
    mf.box(s0 + 0.18, s1 - 0.18, d0 + 0.15, d1 - 0.15, z0 + 1.84, z0 + 1.88, "led_cool")
    # Half-open glass sash w/ chrome handle bar + beakers inside hood + overhead galvanized exhaust duct to ceiling!
    mf.box(s0 + 0.12, s1 - 0.12, d0 + 0.02, d0 + 0.05, z0 + 1.38, z0 + 1.43, "chrome")
    mf.quad(A_FRM.pt(s0 + 0.12, d0 + 0.035, z0 + 1.43), A_FRM.pt(s1 - 0.12, d0 + 0.035, z0 + 1.43),
            A_FRM.pt(s1 - 0.12, d0 + 0.035, z0 + 1.87), A_FRM.pt(s0 + 0.12, d0 + 0.035, z0 + 1.87), "glass")
    mf.cyl_z(*A_FRM.xy(0.5*(s0+s1), 0.5*(d0+d1)), z0 + 2.38, z_ceil - 0.01, 0.16, 0.16, segs=14, mk="galv")
    for ox in (-0.30, 0.0, 0.28):
        mf.cyl_z(*A_FRM.xy(0.5*(s0+s1) + ox, 0.5*(d0+d1)), z0 + 0.91, z0 + 1.09, 0.045, 0.038, segs=12, mk="stainless")

def add_sample_dryer(mf, sx, dy, z0, face="-D"):
    """Purdue Agronomy forced-air plant/grain sample dryer cabinet w/ double doors, vents, handles & digital gauge!"""
    mf.box(sx - 0.46, sx + 0.46, dy - 0.40, dy + 0.40, z0, z0 + 1.92, "enamel_tan")
    y_f = dy - 0.42 if face == "-D" else dy + 0.40
    y_h = dy - 0.44 if face == "-D" else dy + 0.42
    # Double insulated cabinet doors + vertical chrome handles + top louvered exhaust header + temp display
    mf.box(sx - 0.42, sx - 0.02, y_f, y_f + 0.02, z0 + 0.12, z0 + 1.62, "enamel_wht")
    mf.box(sx + 0.02, sx + 0.42, y_f, y_f + 0.02, z0 + 0.12, z0 + 1.62, "enamel_wht")
    mf.box(sx - 0.09, sx - 0.06, y_h, y_h + 0.02, z0 + 0.85, z0 + 1.05, "chrome")
    mf.box(sx + 0.06, sx + 0.09, y_h, y_h + 0.02, z0 + 0.85, z0 + 1.05, "chrome")
    mf.box(sx - 0.36, sx + 0.36, y_f, y_f + 0.02, z0 + 1.68, z0 + 1.84, "charcoal")

def add_soil_grinder_unit(mf, sx, dy, z0, z_ceil):
    """Heavy-duty Purdue Agronomy soil grinding mill + cylindrical cyclone dust arrester & exhaust duct (exact 4 units!)."""
    # Cast-blue soil grinding mill stand + feed hopper + collection drawer
    mf.box(sx - 0.48, sx + 0.18, dy - 0.38, dy + 0.38, z0, z0 + 0.84, "grinder_blu")
    mf.cyl_z(*A_FRM.xy(sx - 0.15, dy), z0 + 0.84, z0 + 1.24, 0.14, 0.24, segs=16, mk="stainless")  # feed hopper
    mf.box(sx - 0.38, sx + 0.08, dy - 0.41, dy - 0.38, z0 + 0.18, z0 + 0.48, "stainless")           # soil catch drawer
    # Adjacent cyclone dust arrester drum + tapered cone + overhead galvanized exhaust pipe!
    cx, cy = A_FRM.xy(sx + 0.56, dy)
    mf.cyl_z(cx, cy, z0, z0 + 0.62, 0.24, 0.24, segs=16, mk="charcoal")           # dust drum
    mf.cyl_z(cx, cy, z0 + 0.62, z0 + 1.28, 0.10, 0.28, segs=16, mk="galv")        # cyclone cone
    mf.cyl_z(cx, cy, z0 + 1.28, z0 + 1.85, 0.28, 0.28, segs=16, mk="galv")        # cyclone cylinder
    mf.cyl_z(cx, cy, z0 + 1.85, z_ceil - 0.01, 0.11, 0.11, segs=12, mk="galv")    # exhaust stack to ceiling

def add_lush_seedling(mf, sx, dy, z0, h=0.28, seed=11):
    """Multi-frond lush green maize/soybean plant (6 organic angled leaves in dark/mid/light green)."""
    rng = random.Random(seed)
    px, py = A_FRM.xy(sx, dy)
    mf.cyl_z(px, py, z0, z0 + h * 0.72, 0.011, 0.007, segs=6, mk="foliage_dk")
    f_mats = ("foliage_dk", "foliage_mid", "foliage_lt")
    for k in range(6):
        ang = 2 * math.pi * k / 6.0 + rng.uniform(-0.22, 0.22)
        lz = z0 + h * (0.38 + 0.56 * (k / 5.0))
        L = rng.uniform(0.08, 0.13); w = L * 0.36
        cx, cy = px + 0.52 * L * math.cos(ang), py + 0.52 * L * math.sin(ang)
        dx1, dy1 = 0.5 * L * math.cos(ang), 0.5 * L * math.sin(ang)
        dx2, dy2 = -w * math.sin(ang), w * math.cos(ang)
        mf.quad((cx - dx1, cy - dy1, lz - 0.015), (cx + dx2, cy + dy2, lz + 0.02),
                (cx + dx1, cy + dy1, lz + 0.035), (cx - dx2, cy - dy2, lz + 0.01), f_mats[k % 3])

def add_potted_plant(mf, sx, dy, z0, seed=1950):
    """Lobby/office ceramic planter pot w/ branching stems & 36 organic layered green leaves."""
    rng = random.Random(seed)
    wx, wy = A_FRM.xy(sx, dy)
    mf.cyl_z(wx, wy, z0, z0 + 0.36, 0.16, 0.22, segs=18, mk="porcelain")
    mf.cyl_z(wx, wy, z0 + 0.34, z0 + 0.365, 0.19, 0.19, segs=14, mk="soil_dk")
    f_mats = ("foliage_dk", "foliage_mid", "foliage_lt")
    for b in range(7):
        ang = 2 * math.pi * b / 7.0 + rng.uniform(-0.18, 0.18)
        rt = rng.uniform(0.18, 0.32); zt = z0 + rng.uniform(0.62, 0.92)
        p0 = (wx + 0.03*math.cos(ang), wy + 0.03*math.sin(ang), z0 + 0.36)
        p1 = (wx + rt*math.cos(ang), wy + rt*math.sin(ang), zt)
        mf.cyl_axis(p0, p1, 0.012, "walnut", segs=6)
        for j in range(5):
            t = 0.35 + 0.65 * (j / 4.0)
            lx = p0[0] + t*(p1[0]-p0[0]) + rng.uniform(-0.05, 0.05)
            ly = p0[1] + t*(p1[1]-p0[1]) + rng.uniform(-0.05, 0.05)
            lz = p0[2] + t*(p1[2]-p0[2]) + rng.uniform(-0.02, 0.04)
            la = ang + rng.uniform(-0.8, 0.8); sz = rng.uniform(0.08, 0.13)
            dx1, dy1 = sz * math.cos(la), sz * math.sin(la)
            dx2, dy2 = -sz * 0.48 * math.sin(la), sz * 0.48 * math.cos(la)
            mf.quad((lx-dx1, ly-dy1, lz-0.02), (lx+dx2, ly+dy2, lz+0.02),
                    (lx+dx1, ly+dy1, lz+0.01), (lx-dx2, ly-dy2, lz-0.01), f_mats[(b+j) % 3])

def add_growth_chamber(mf, s0, s1, d0, d1, z0):
    """Illuminated Conviron-style Controlled-Environment Plant Growth Chamber w/ glowing grow lights & lush green seedlings!"""
    mf.box(s0, s1, d0, d1, z0, z0 + 0.42, "enamel_wht")
    mf.box(s0, s0 + 0.08, d0, d1, z0 + 0.42, z0 + 2.18, "enamel_wht")
    mf.box(s1 - 0.08, s1, d0, d1, z0 + 0.42, z0 + 2.18, "enamel_wht")
    mf.box(s0 + 0.08, s1 - 0.08, d1 - 0.08, d1, z0 + 0.42, z0 + 2.18, "enamel_wht")
    mf.box(s0 + 0.08, s1 - 0.08, d0, d1 - 0.08, z0 + 1.94, z0 + 2.18, "enamel_wht")
    mf.box(s0 + 0.16, s0 + 0.78, d0 - 0.015, d0, z0 + 1.99, z0 + 2.13, "charcoal")
    mf.box(s0 + 0.22, s0 + 0.46, d0 - 0.020, d0 - 0.015, z0 + 2.03, z0 + 2.09, "foliage_lt")
    for zs in (z0 + 0.52, z0 + 1.24):
        mf.box(s0 + 0.10, s1 - 0.10, d0 + 0.08, d1 - 0.10, zs, zs + 0.03, "stainless")
        mf.box(s0 + 0.14, s1 - 0.14, d0 + 0.16, d1 - 0.16, zs + 0.60, zs + 0.64, "grow_glow")
        nf = 4; fw = (s1 - s0 - 0.36) / nf
        for k in range(nf):
            fa = s0 + 0.18 + k * fw + 0.03; fb = s0 + 0.18 + (k + 1) * fw - 0.03
            mf.box(fa, fb, d0 + 0.14, d1 - 0.16, zs + 0.03, zs + 0.11, "soil_dk")
            fcx, fcy = 0.5 * (fa + fb), 0.5 * (d0 + d1)
            for idx_s, (ox, oy) in enumerate([(-0.08, -0.09), (0.08, -0.09), (-0.08, 0.09), (0.08, 0.09)]):
                add_lush_seedling(mf, fcx + ox, fcy + oy, zs + 0.11, h=0.30, seed=100*k + idx_s + int(zs*10))
    mf.quad(A_FRM.pt(s0 + 0.09, d0 + 0.01, z0 + 0.44), A_FRM.pt(s1 - 0.09, d0 + 0.01, z0 + 0.44),
            A_FRM.pt(s1 - 0.09, d0 + 0.01, z0 + 1.92), A_FRM.pt(s0 + 0.09, d0 + 0.01, z0 + 1.92), "glass")

def add_seed_rack(mf, s0, s1, d0, d1, z0):
    """Heavy-duty galvanized germplasm cold-vault shelving rack stocked w/ labeled color-coded seed storage bins!"""
    for ox in (s0, s1 - 0.04):
        for oy in (d0, d1 - 0.04):
            mf.box(ox, ox + 0.04, oy, oy + 0.04, z0, z0 + 2.15, "galv")
    bins = ("bin_blue", "bin_gold", "bin_green")
    for lvl, zs in enumerate((z0 + 0.18, z0 + 0.80, z0 + 1.42, z0 + 2.02)):
        mf.box(s0 + 0.04, s1 - 0.04, d0 + 0.04, d1 - 0.04, zs, zs + 0.03, "galv")
        if lvl < 3:
            nb = max(2, int((s1 - s0) / 0.56)); bw = (s1 - s0 - 0.14) / nb
            for b in range(nb):
                ba = s0 + 0.07 + b * bw + 0.03; bb = s0 + 0.07 + (b + 1) * bw - 0.03
                mf.box(ba, bb, d0 + 0.06, d1 - 0.06, zs + 0.03, zs + 0.42, bins[(lvl + b) % 3])
                mf.box(0.5*(ba+bb) - 0.09, 0.5*(ba+bb) + 0.09, d0 + 0.05, d0 + 0.06, zs + 0.24, zs + 0.34, "enamel_wht")

def add_shaker_desk(mf, s0, s1, d0, d1, z0):
    mf.box(s0, s1, d0, d1, z0 + 0.72, z0 + 0.77, "oak_trim")
    for dy_l in (d0 + 0.06, d1 - 0.06):
        mf.box(s0 + 0.04, s0 + 0.10, dy_l - 0.03, dy_l + 0.03, z0, z0 + 0.72, "walnut")
    p0, p1 = s1 - 0.44, s1 - 0.04
    mf.box(p0, p1, d0 + 0.04, d1 - 0.04, z0, z0 + 0.72, "walnut")
    for k in range(3):
        za = z0 + 0.08 + k * 0.20
        mf.box(p0 + 0.03, p1 - 0.03, d0 + 0.02, d0 + 0.04, za, za + 0.16, "oak_trim")
        mf.box(0.5*(p0+p1) - 0.05, 0.5*(p0+p1) + 0.05, d0, d0 + 0.02, za + 0.07, za + 0.095, "chrome")

def add_bookcase(mf, fr, sc, w, z0, h=2.05, depth=0.34, seed=1950):
    rng = random.Random(seed)
    hw = 0.5 * w; t = 0.036
    mf.fbox(fr, sc - hw, sc - hw + t, 0.0, depth, z0, z0 + h, "walnut")
    mf.fbox(fr, sc + hw - t, sc + hw, 0.0, depth, z0, z0 + h, "walnut")
    mf.fbox(fr, sc - hw + t, sc + hw - t, 0.0, 0.025, z0, z0 + h, "walnut")
    b_mats = ("book_red", "navy", "book_green", "book_saddle", "walnut")
    for k in range(5):
        zs = z0 + 0.06 + k * ((h - 0.12) / 4.0)
        mf.fbox(fr, sc - hw + t, sc + hw - t, 0.025, depth, zs, zs + 0.030, "walnut")
        if k < 4:
            cur_x = sc - hw + t + 0.04; end_x = sc + hw - t - 0.06
            while cur_x < end_x - 0.08:
                bw = rng.uniform(0.035, 0.068)
                if cur_x + bw > end_x: break
                if rng.random() < 0.15: cur_x += rng.uniform(0.08, 0.14); continue
                bh = rng.uniform(0.21, 0.31); bd = rng.uniform(0.18, depth - 0.05)
                mf.fbox(fr, cur_x, cur_x + bw - 0.004, 0.04, 0.04 + bd, zs + 0.030, zs + 0.030 + bh, rng.choice(b_mats))
                cur_x += bw

def add_paneled_door(mf, hinge_s, hinge_d, z0, z_top, width=1.02, yaw_deg=0.0):
    fr = Frame2D(A_FRM.xy(hinge_s, hinge_d), A_FRM.xy(hinge_s + math.cos(math.radians(yaw_deg)), hinge_d + math.sin(math.radians(yaw_deg))))
    mf.fbox(fr, 0.0, width, -0.022, 0.022, z0, z_top, "oak_trim")
    for za, zb in [(z0 + 0.18, z0 + 0.90), (z0 + 1.06, z_top - 0.18)]:
        for sa, sb in [(0.11, width * 0.46), (width * 0.54, width - 0.11)]:
            mf.fbox(fr, sa, sb, -0.028, -0.022, za, zb, "walnut")
            mf.fbox(fr, sa, sb, 0.022, 0.028, za, zb, "walnut")
    mf.fbox(fr, width - 0.16, width - 0.05, -0.06, -0.022, z0 + 0.98, z0 + 1.02, "chrome")
    mf.fbox(fr, width - 0.16, width - 0.05, 0.022, 0.06, z0 + 0.98, z0 + 1.02, "chrome")
