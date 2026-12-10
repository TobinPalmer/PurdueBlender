import math
from bchm_common import B_FRM, Frame2D

def add_led_troffer(mf, sx, dy, z_ceil, w=1.24, h=0.58):
    """Visible architectural recessed ceiling LED troffer (brushed bezel + glowing diffuser)."""
    mf.box(sx - 0.5 * w, sx + 0.5 * w, dy - 0.5 * h, dy + 0.5 * h, z_ceil - 0.032, z_ceil - 0.002, "stainless")
    mf.box(sx - 0.5 * w + 0.05, sx + 0.5 * w - 0.05, dy - 0.5 * h + 0.05, dy + 0.5 * h - 0.05,
           z_ceil - 0.040, z_ceil - 0.032, "led_cool")

def add_ceiling_drum(mf, sx, dy, z_ceil, r=0.22):
    """Visible flush brass-rimmed ceiling drum fixture (restrooms & corridors)."""
    wx, wy = B_FRM.xy(sx, dy)
    mf.cyl_z(wx, wy, z_ceil - 0.04, z_ceil - 0.002, r, r, segs=22, mk="brass")
    mf.cyl_z(wx, wy, z_ceil - 0.095, z_ceil - 0.04, r * 0.88, r * 0.94, segs=22, mk="lamp_glow")

def add_ceiling_can(mf, sx, dy, z_ceil, r=0.12):
    """Recessed circular auditorium/hall ceiling downlight can."""
    wx, wy = B_FRM.xy(sx, dy)
    mf.cyl_z(wx, wy, z_ceil - 0.025, z_ceil - 0.002, r, r, segs=18, mk="chrome")
    mf.cyl_z(wx, wy, z_ceil - 0.034, z_ceil - 0.025, r * 0.78, r * 0.78, segs=18, mk="lamp_glow")

def add_safety_shower(mf, sx, dy, z0, arm_dir="+E"):
    """Proper OSHA green emergency drench safety shower & eyewash station (downward bell + pull rod + bowl!)."""
    sgn = 1.0 if arm_dir == "+E" else -1.0
    wx, wy = B_FRM.xy(sx, dy)
    # Main vertical green supply standpipe
    mf.cyl_z(wx, wy, z0 + 0.012, z0 + 2.38, 0.028, 0.028, segs=14, mk="safety_grn")
    # Overhead horizontal arm extending into lab
    hx, hy = B_FRM.xy(sx + sgn * 0.42, dy)
    mf.cyl_axis((wx, wy, z0 + 2.34), (hx, hy, z0 + 2.34), 0.024, "safety_grn", segs=12)
    # Downward-flaring emergency drench showerhead bell (narrow top, wide flared bottom!)
    mf.cyl_z(hx, hy, z0 + 2.15, z0 + 2.31, 0.145, 0.038, segs=20, mk="safety_grn")
    # Vertical stainless pull-rod & triangular pull handle
    px, py = B_FRM.xy(sx + sgn * 0.24, dy + 0.12)
    mf.cyl_z(px, py, z0 + 1.56, z0 + 2.30, 0.010, 0.010, segs=10, mk="stainless")
    mf.box(sx + sgn * 0.24 - 0.08, sx + sgn * 0.24 + 0.08, dy + 0.11, dy + 0.13, z0 + 1.46, z0 + 1.56, "safety_yel")
    # Mid-height green eyewash basin + twin yellow nozzle dust caps + push paddle
    ex, ey = B_FRM.xy(sx + sgn * 0.28, dy)
    mf.cyl_axis((wx, wy, z0 + 0.98), (ex, ey, z0 + 0.98), 0.020, "safety_grn", segs=10)
    mf.cyl_z(ex, ey, z0 + 0.96, z0 + 1.07, 0.08, 0.16, segs=20, mk="safety_grn")
    for oy in (-0.06, 0.06):
        nx, ny = B_FRM.xy(sx + sgn * 0.28, dy + oy)
        mf.cyl_z(nx, ny, z0 + 1.07, z0 + 1.12, 0.018, 0.018, segs=12, mk="safety_yel")
    mf.box(sx + sgn * 0.28 - 0.05, sx + sgn * 0.28 + 0.05, dy + 0.17, dy + 0.24, z0 + 1.02, z0 + 1.14, "safety_yel")

def add_conf_table_props(mf, sx0, sx1, dy, z_top, add_laptop_fn):
    """Dress bare conference/boardroom tables w/ laptops, navy leather folios, speakerphone, carafe & glasses."""
    mid = 0.5 * (sx0 + sx1)
    # Center charcoal conference speakerphone puck + stainless coffee carafe + 2 clear glasses
    cx, cy = B_FRM.xy(mid, dy)
    mf.cyl_z(cx, cy, z_top, z_top + 0.045, 0.14, 0.11, segs=18, mk="charcoal")
    kx, ky = B_FRM.xy(mid + 0.42, dy + 0.06)
    mf.cyl_z(kx, ky, z_top, z_top + 0.24, 0.065, 0.052, segs=20, mk="stainless")
    mf.cyl_z(kx, ky, z_top + 0.24, z_top + 0.27, 0.054, 0.036, segs=18, mk="charcoal")
    for ox in (0.62, 0.76):
        gx, gy = B_FRM.xy(mid + ox, dy - 0.05)
        mf.cyl_z(gx, gy, z_top, z_top + 0.11, 0.034, 0.038, segs=16, mk="glass")
    # Open glowing laptops + navy leather presentation folios at seat positions
    span = sx1 - sx0
    lap_xs = [sx0 + 0.95, sx1 - 0.95] if span > 5.0 else [sx0 + 0.85]
    for lx in lap_xs:
        add_laptop_fn(mf, Frame2D(B_FRM.xy(lx, dy - 0.45), B_FRM.xy(lx + 1.0, dy - 0.45)), 0.0, 0.0, z_top)
    n_fol = 4 if span > 5.0 else 3
    for i in range(n_fol):
        fx = sx0 + 0.75 + i * ((span - 1.50) / max(1, n_fol - 1))
        mf.box(fx - 0.14, fx + 0.14, dy + 0.42, dy + 0.64, z_top, z_top + 0.016, "navy")
        if abs(fx - lap_xs[0]) > 0.55 and (len(lap_xs) < 2 or abs(fx - lap_xs[1]) > 0.55):
            mf.box(fx - 0.14, fx + 0.14, dy - 0.64, dy - 0.42, z_top, z_top + 0.016, "navy")

def add_potted_plant(mf, sx, dy, z0):
    """Crisp ceramic planter pot w/ layered green indoor ficus foliage."""
    wx, wy = B_FRM.xy(sx, dy)
    mf.cyl_z(wx, wy, z0, z0 + 0.42, 0.16, 0.22, segs=20, mk="charcoal")
    mf.cyl_z(wx, wy, z0 + 0.42, z0 + 0.92, 0.025, 0.016, segs=10, mk="walnut")
    for k in range(18):
        ang = k * 1.15; rad = 0.10 + (k % 3) * 0.08; zz = z0 + 0.68 + (k % 5) * 0.11
        lx = wx + rad * math.cos(ang); ly = wy + rad * math.sin(ang)
        dx, dy2 = 0.11 * math.cos(ang + 0.6), 0.11 * math.sin(ang + 0.6)
        px, py = -0.08 * math.sin(ang + 0.6), 0.08 * math.cos(ang + 0.6)
        mk = "foliage_lt" if k % 3 == 0 else ("foliage_mid" if k % 2 else "foliage_dk")
        mf.quad((lx - dx, ly - dy2, zz - 0.03), (lx + px, ly + py, zz + 0.04),
                (lx + dx, ly + dy2, zz + 0.03), (lx - px, ly - py, zz - 0.03), mk)

def add_lobby_vitrine_artifacts(mf, z0):
    """Museum-grade historic chemistry artifacts inside East Lobby glassware display case (s=[14.0..18.2], d=12.08)."""
    # Articulated Shaker walnut paneling + recessed toe-kick + cap rail on lower display cabinet (z0..z0+0.85)
    mf.box(14.04, 18.16, 11.82, 12.40, z0, z0 + 0.10, "charcoal")
    mf.box(14.00, 18.20, 11.75, 12.40, z0 + 0.10, z0 + 0.81, "walnut")
    mf.box(13.97, 18.23, 11.72, 12.42, z0 + 0.81, z0 + 0.85, "oak_trim")
    for px in (14.14, 15.16, 16.18, 17.20):
        mf.box(px, px + 0.86, 11.725, 11.75, z0 + 0.16, z0 + 0.74, "oak_trim")
    # Hollow 4-pane glass vitrine + oak top cornice + interior glass display shelf
    mf.box(14.05, 18.15, 11.78, 11.81, z0 + 0.85, z0 + 2.28, "glass")
    mf.box(14.05, 18.15, 12.35, 12.38, z0 + 0.85, z0 + 2.28, "glass")
    mf.box(14.05, 14.08, 11.81, 12.35, z0 + 0.85, z0 + 2.28, "glass")
    mf.box(18.12, 18.15, 11.81, 12.35, z0 + 0.85, z0 + 2.28, "glass")
    mf.box(13.98, 18.22, 11.73, 12.43, z0 + 2.28, z0 + 2.40, "walnut")
    mf.box(14.12, 18.08, 11.86, 12.30, z0 + 1.48, z0 + 1.52, "oak_trim")
    # Bottom shelf: cobalt & amber reagent flasks + antique brass analytical balance + museum cards!
    for sx, mk_l in [(14.65, "cobalt_liq"), (15.15, "amber_liq"), (17.25, "cobalt_liq"), (17.65, "amber_liq")]:
        wx, wy = B_FRM.xy(sx, 12.08)
        mf.cyl_z(wx, wy, z0 + 0.85, z0 + 1.02, 0.11, 0.06, segs=24, mk=mk_l)
        mf.cyl_z(wx, wy, z0 + 1.02, z0 + 1.24, 0.058, 0.026, segs=24, mk="glass")
        mf.box(sx - 0.08, sx + 0.08, 11.88, 11.96, z0 + 0.85, z0 + 0.91, "porcelain")
    # Center antique brass analytical balance (s=16.10, d=12.08)
    bx, by = B_FRM.xy(16.10, 12.08)
    mf.box(15.72, 16.48, 11.92, 12.24, z0 + 0.85, z0 + 0.91, "walnut")
    mf.cyl_z(bx, by, z0 + 0.91, z0 + 1.32, 0.025, 0.018, segs=16, mk="brass")
    mf.box(15.80, 16.40, 12.06, 12.10, z0 + 1.30, z0 + 1.34, "brass")
    for ox in (-0.25, 0.25):
        px, py = B_FRM.xy(16.10 + ox, 12.08)
        mf.cyl_z(px, py, z0 + 1.04, z0 + 1.30, 0.008, 0.008, segs=10, mk="brass")
        mf.cyl_z(px, py, z0 + 1.00, z0 + 1.04, 0.095, 0.095, segs=18, mk="gold")
    # Upper shelf: antique brass compound microscope (s=15.6) + volumetric glassware (s=14.7, 16.7, 17.5)
    mx, my = B_FRM.xy(15.60, 12.08)
    mf.box(15.46, 15.74, 11.96, 12.20, z0 + 1.52, z0 + 1.56, "charcoal")
    mf.cyl_z(mx, my, z0 + 1.56, z0 + 1.72, 0.028, 0.022, segs=14, mk="brass")
    mf.box(15.50, 15.70, 11.99, 12.17, z0 + 1.72, z0 + 1.75, "charcoal")
    mf.cyl_axis(B_FRM.pt(15.56, 12.08, z0 + 1.76), B_FRM.pt(15.68, 12.08, z0 + 2.04), 0.028, "brass", segs=16)
    for sx, mk_l in [(14.70, "amber_liq"), (16.70, "cobalt_liq"), (17.50, "amber_liq")]:
        wx, wy = B_FRM.xy(sx, 12.08)
        mf.cyl_z(wx, wy, z0 + 1.52, z0 + 1.72, 0.085, 0.085, segs=24, mk=mk_l)
        mf.cyl_z(wx, wy, z0 + 1.72, z0 + 1.98, 0.026, 0.026, segs=20, mk="glass")
