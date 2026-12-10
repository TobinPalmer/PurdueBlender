import math, random
from lsps_common import A_FRM, W_MAIN

def _add_shrub_bed(mb, s0, s1, d0, d1, h=0.68, seed=1950):
    rng = random.Random(seed)
    mb.box(s0, s1, d0, d1, -0.02, 0.04, "mulch")
    mb.box(s0 + 0.20, s1 - 0.20, d0 + 0.20, d1 - 0.20, 0.04, h * 0.44, "foliage_dk")
    L = max(s1 - s0, d1 - d0)
    f_mats = ("foliage_dk", "foliage_mid", "foliage_lt")
    for k in range(max(72, int(L * 36))):
        sx = rng.uniform(s0 + 0.08, s1 - 0.08); dy = rng.uniform(d0 + 0.08, d1 - 0.08)
        zz = rng.uniform(0.08, h + 0.04); wx, wy = A_FRM.xy(sx, dy)
        sz = rng.uniform(0.13, 0.22); ang = rng.uniform(0, 2 * math.pi)
        dx1, dy1 = sz * math.cos(ang), sz * math.sin(ang)
        dx2, dy2 = -sz * 0.62 * math.sin(ang), sz * 0.62 * math.cos(ang)
        mk = f_mats[2 if zz > h * 0.74 else (1 if k % 2 else 0)]
        mb.quad((wx - dx1, wy - dy1, zz - 0.04), (wx + dx2, wy + dy2, zz + 0.05),
                (wx + dx1, wy + dy1, zz + 0.04), (wx - dx2, wy - dy2, zz - 0.04), mk)

def build_site(mb):
    """Authentic LSPS West Entry Apron & East Service Dock (1:1 sv_02_west_russell_mid_zoom.jpg!),
    strictly confined inside LSPS parcel bounds (0 neighbor collisions!).
    """
    ms0, ms1, md0, md1 = W_MAIN

    # 1. WEST MAIN ENTRY WALKWAY, CONCRETE APRON & CURB (s=[-34.6..-30.83], exact sv_02!)
    mb.box(-34.60, ms0, -4.10, -0.95, -0.02, 0.04, "concrete")          # entry sidewalk straight out from Bay #2 door
    mb.box(-34.60, -33.20, -12.90, 3.80, -0.02, 0.04, "concrete")       # West perimeter walk & curb
    mb.box(-33.20, ms0, -12.80, -4.10, -0.02, 0.03, "concrete")         # utility transformer gravel/concrete pad
    # 2 Articulated Dark-Green Pad-Mounted Utility Transformers (beveled lids, recessed door seams, latches, voltage plates & cooling fins!) + 6 Bollards
    for s0_x, s1_x, d0_x, d1_x, hx_x in [(-32.25, -31.15, -7.85, -6.75, 1.38), (-32.35, -31.15, -11.05, -9.45, 1.18)]:
        dc_x = 0.5 * (d0_x + d1_x)
        mb.box(s0_x + 0.03, s1_x - 0.03, d0_x + 0.03, d1_x - 0.03, 0.03, 0.09, "charcoal")
        mb.box(s0_x, s1_x, d0_x, d1_x, 0.09, hx_x - 0.072, "xfmr_green")
        mb.box(s0_x + 0.015, s1_x - 0.015, d0_x + 0.015, d1_x - 0.015, hx_x - 0.072, hx_x - 0.056, "charcoal")
        mb.box(s0_x - 0.025, s1_x + 0.025, d0_x - 0.025, d1_x + 0.025, hx_x - 0.056, hx_x, "xfmr_green")
        # Twin recessed front access doors on West face + center seam + chrome latches + warning plate
        mb.box(s0_x - 0.014, s0_x, d0_x + 0.06, dc_x - 0.012, 0.16, hx_x - 0.12, "xfmr_green")
        mb.box(s0_x - 0.014, s0_x, dc_x + 0.012, d1_x - 0.06, 0.16, hx_x - 0.12, "xfmr_green")
        mb.box(s0_x - 0.010, s0_x, dc_x - 0.012, dc_x + 0.012, 0.16, hx_x - 0.12, "charcoal")
        mb.box(s0_x - 0.032, s0_x - 0.014, dc_x - 0.08, dc_x - 0.04, 0.62, 0.78, "chrome")
        mb.box(s0_x - 0.032, s0_x - 0.014, dc_x + 0.04, dc_x + 0.08, 0.62, 0.78, "chrome")
        mb.box(s0_x - 0.020, s0_x - 0.014, dc_x + 0.14, dc_x + 0.36, hx_x - 0.34, hx_x - 0.22, "bin_gold")
        # Side vertical radiator cooling fins (North & South faces, strictly non-overlapping!)
        for k_f in range(5):
            fx_c = s0_x + 0.18 + k_f * ((s1_x - s0_x - 0.36) / 4.0)
            mb.box(fx_c - 0.015, fx_c + 0.015, d0_x - 0.045, d0_x, 0.22, hx_x - 0.14, "xfmr_green")
            mb.box(fx_c - 0.015, fx_c + 0.015, d1_x, d1_x + 0.045, 0.22, hx_x - 0.14, "xfmr_green")
    for bx, by in [(-32.70, -6.30), (-32.70, -8.35), (-32.70, -9.20), (-32.70, -11.55), (-31.50, -11.55), (-32.70, -12.40)]:
        wx, wy = A_FRM.xy(bx, by)
        mb.cyl_z(wx, wy, 0.03, 1.08, 0.068, 0.068, segs=12, mk="bollard_yel")
        mb.uv_sphere(wx, wy, 1.08, 0.068, "bollard_yel", segs=12, rings=6)
    # Red Fire Hydrant Standpipe + Silver Gooseneck Parking Light Pole on NW lawn (exact sv_02!)
    hx, hy = A_FRM.xy(-32.45, 2.25)
    mb.cyl_z(hx, hy, 0.0, 0.68, 0.085, 0.075, segs=12, mk="hydrant_red")
    mb.uv_sphere(hx, hy, 0.72, 0.082, "hydrant_red", segs=12, rings=6)
    lx, ly = A_FRM.xy(-33.65, -0.45)
    mb.cyl_z(lx, ly, 0.0, 0.42, 0.14, 0.11, segs=12, mk="concrete")
    mb.cyl_z(lx, ly, 0.42, 6.20, 0.075, 0.052, segs=12, mk="galv")
    mb.cyl_axis(A_FRM.pt(-33.65, -0.45, 6.18), A_FRM.pt(-34.55, -0.45, 6.55), 0.035, "galv", segs=8)
    mb.box(-34.78, -34.36, -0.60, -0.30, 6.45, 6.58, "galv")
    mb.box(-34.74, -34.40, -0.56, -0.34, 6.42, 6.45, "lamp_glow")
    # Foundation shrub beds on NW lawn (strictly clear of windows!)
    _add_shrub_bed(mb, -32.65, -31.00, 0.10, 3.60, h=0.62, seed=1950)
    _add_shrub_bed(mb, -29.80, -23.00, 3.85, 4.95, h=0.66, seed=1951)

    # 2. EAST SERVICE & LOADING APRON (s=[30.98..33.4], exact gis_footprint_overlay.jpg!)
    mb.box(ms1, 33.40, -12.80, 3.60, -0.02, 0.04, "asphalt")
    mb.box(ms1, 32.60, -8.35, -4.65, 0.0, 0.18, "concrete")             # East service stoop pad
    for by in (-8.25, -4.75):
        wx, wy = A_FRM.xy(32.50, by)
        mb.cyl_z(wx, wy, 0.18, 1.18, 0.065, 0.065, segs=12, mk="bollard_yel")
    # North & South perimeter concrete drainage aprons
    mb.box(ms0, -3.10, 3.72, 4.70, -0.02, 0.03, "concrete")
    mb.box(0.50, ms1, 3.72, 4.70, -0.02, 0.03, "concrete")
