import math
from lsps_common import (
    A_FRM, Frame2D, Z_B, Z_L1, Z_L1C, Z_L2, Z_L2C, Z_SLINK,
    W_MAIN, W_NLINK, W_SLINK, add_area_light,
)
from lsps_furniture import (
    add_ceiling_troffer, add_exit_sign, add_lab_stool, add_office_chair,
    add_microscope, add_monitor, add_lab_island, add_fume_hood,
    add_sample_dryer, add_soil_grinder_unit, add_bookcase, add_paneled_door,
    add_lush_seedling, add_potted_plant,
)

def add_partition(ms, s0, d0, s1, d1, z0, z1, doors=(), thick=0.14, mk="plaster", base=True):
    fr = Frame2D(A_FRM.xy(s0, d0), A_FRM.xy(s1, d1))
    holes = [(a, b, z0, min(z1 - 0.24, z0 + 2.24)) for a, b in doors]
    ms.wall_holes(fr, 0.0, fr.L, -0.5 * thick, 0.5 * thick, z0, z1, holes, mk, mk, "oak_trim")
    for a, b in doors:
        zt = min(z1 - 0.24, z0 + 2.24)
        ms.fbox(fr, a - 0.04, a, -0.5*thick - 0.014, 0.5*thick + 0.014, z0, zt + 0.05, "oak_trim")
        ms.fbox(fr, b, b + 0.04, -0.5*thick - 0.014, 0.5*thick + 0.014, z0, zt + 0.05, "oak_trim")
        ms.fbox(fr, a - 0.04, b + 0.04, -0.5*thick - 0.014, 0.5*thick + 0.014, zt, zt + 0.06, "oak_trim")
    if base:
        cur = 0.0
        for a, b in sorted(doors):
            if a - cur > 0.10:
                ms.fbox(fr, cur, a - 0.04, -0.5*thick - 0.012, 0.5*thick + 0.012, z0, z0 + 0.11, "charcoal")
            cur = max(cur, b + 0.04)
        if fr.L - cur > 0.10:
            ms.fbox(fr, cur, fr.L, -0.5*thick - 0.012, 0.5*thick + 0.012, z0, z0 + 0.11, "charcoal")

def add_lsps_bath(ms, mf, s0, s1, d0, d1, z0, z1, n_sinks=3, lights_col=None, root=None, tag="1F", south_door=None, north_win_z=(1.00, 2.90)):
    """4-wall white subway-tiled ADA Restroom (vanity on South wall, frosted daylight window on North wall w/ 0 blockage,
    ajar 6-panel oak/walnut door, deeper hollow porcelain basins + soap pumps, open-view ADA toilet & chrome grab bars!).
    """
    ms.box(s0 + 0.02, s1 - 0.02, d0 + 0.02, d1 - 0.02, z0, z0 + 0.012, "bath_flr")
    ms.box(s0 + 0.02, s0 + 0.06, d0 + 0.02, d1 - 0.02, z0, z1, "subway_tile")
    ms.box(s1 - 0.06, s1 - 0.02, d0 + 0.02, d1 - 0.02, z0, z1, "subway_tile")
    # North tile wall split cleanly below/above frosted ribbon window (0 blocked glazing!)
    ms.box(s0 + 0.06, s1 - 0.06, d1 - 0.06, d1 - 0.02, z0, north_win_z[0], "subway_tile")
    ms.box(s0 + 0.06, s1 - 0.06, d1 - 0.06, d1 - 0.02, north_win_z[1], z1, "subway_tile")
    # South tile wall split cleanly around doorway
    if south_door:
        sa, sb = south_door
        if sa - (s0 + 0.06) > 0.05: ms.box(s0 + 0.06, sa, d0 + 0.02, d0 + 0.06, z0, z1, "subway_tile")
        if (s1 - 0.06) - sb > 0.05: ms.box(sb, s1 - 0.06, d0 + 0.02, d0 + 0.06, z0, z1, "subway_tile")
        zt_d = min(z1 - 0.24, z0 + 2.24)
        ms.box(sa, sb, d0 + 0.02, d0 + 0.06, zt_d, z1, "subway_tile")
        add_paneled_door(mf, sa + 0.06, d0 + 0.08, z0 + 0.02, zt_d - 0.04, width=min(1.00, sb - sa - 0.14), yaw_deg=90.0)
    # Shaker oak vanity along East tile wall (s=[s1-0.66..s1-0.08], d=[d0+0.60..d1-0.90]) facing West!
    vx0, vx1, vy0, vy1 = s1 - 0.66, s1 - 0.08, d0 + 0.55, d1 - 1.05
    vl = vy1 - vy0; step = vl / n_sinks
    mf.box(vx0 + 0.06, vx1, vy0, vy1, z0 + 0.012, z0 + 0.14, "walnut")
    mf.box(vx0, vx1, vy0, vy1, z0 + 0.14, z0 + 0.64, "oak_trim")
    mf.box(vx0, vx0 + 0.10, vy0, vy1, z0 + 0.64, z0 + 0.80, "oak_trim")
    zt, ztop = z0 + 0.80, z0 + 0.85
    cur = vy0 - 0.02
    for i in range(n_sinks):
        dc = vy0 + (i + 0.5) * step
        mf.box(vx0 - 0.02, vx0, vy0 + i * step + 0.04, vy0 + (i + 1) * step - 0.04, z0 + 0.18, z0 + 0.75, "walnut")
        mf.box(vx0 - 0.04, vx0 - 0.02, dc - 0.06, dc + 0.06, z0 + 0.60, z0 + 0.63, "chrome")
        mf.box(vx0 - 0.02, vx1, cur, dc - 0.24, zt, ztop, "limestone")
        mf.box(vx0 - 0.02, vx0 + 0.10, dc - 0.24, dc + 0.24, zt, ztop, "limestone")
        mf.box(vx1 - 0.10, vx1, dc - 0.24, dc + 0.24, zt, ztop, "limestone")
        mf.box(vx0 + 0.10, vx1 - 0.10, dc - 0.24, dc + 0.24, zt - 0.16, zt - 0.12, "basin_shadow")
        mf.cyl_z(*A_FRM.xy(0.5*(vx0+vx1), dc), zt - 0.12, zt - 0.112, 0.026, 0.026, segs=12, mk="chrome")
        mf.box(vx0 + 0.10, vx1 - 0.10, dc - 0.24, dc - 0.20, zt - 0.12, ztop, "porcelain")
        mf.box(vx0 + 0.10, vx1 - 0.10, dc + 0.20, dc + 0.24, zt - 0.12, ztop, "porcelain")
        mf.box(vx0 + 0.10, vx0 + 0.14, dc - 0.20, dc + 0.20, zt - 0.12, ztop, "porcelain")
        mf.box(vx1 - 0.14, vx1 - 0.10, dc - 0.20, dc + 0.20, zt - 0.12, ztop, "porcelain")
        fx, fy = A_FRM.xy(vx1 - 0.05, dc)
        mf.cyl_z(fx, fy, ztop, ztop + 0.20, 0.015, 0.013, segs=12, mk="chrome")
        mf.cyl_axis(A_FRM.pt(vx1 - 0.05, dc, ztop + 0.20), A_FRM.pt(vx1 - 0.20, dc, ztop + 0.17), 0.012, "chrome", segs=10)
        sx_p, sy_p = A_FRM.xy(vx1 - 0.05, dc + 0.16)
        mf.cyl_z(sx_p, sy_p, ztop, ztop + 0.11, 0.024, 0.020, segs=10, mk="stainless")
        cur = dc + 0.24
    mf.box(vx0 - 0.02, vx1, cur, vy1 + 0.02, zt, ztop, "limestone")
    # Mirror + Linear LED Bar + Stainless Towel Dispenser & Prominently Visible Open-Chute Stainless Waste Bin on East wall
    mf.box(s1 - 0.11, s1 - 0.08, vy0 + 0.04, vy1 - 0.04, z0 + 1.05, z0 + 1.98, "walnut")
    mf.box(s1 - 0.12, s1 - 0.11, vy0 + 0.12, vy1 - 0.12, z0 + 1.12, z0 + 1.91, "mirror")
    mf.box(s1 - 0.16, s1 - 0.08, vy0 + 0.18, vy1 - 0.18, z0 + 2.04, z0 + 2.12, "led_cool")
    mf.box(s1 - 0.20, s1 - 0.08, vy1 + 0.16, vy1 + 0.56, z0 + 1.08, z0 + 1.50, "stainless")
    mf.box(s1 - 0.36, s1 - 0.08, vy1 + 0.16, vy1 + 0.56, z0 + 0.012, z0 + 0.66, "stainless")
    mf.box(s1 - 0.32, s1 - 0.12, vy1 + 0.20, vy1 + 0.52, z0 + 0.66, z0 + 0.675, "charcoal")
    # Grounded Commercial ADA Flush-Valve Porcelain Toilet on West tile wall (zero floating tank!) + Chrome Sloan Flushometer,
    # bilateral grab bars, TP dispenser & cleanly butt-jointed floor-anchored charcoal privacy partition w/ chrome shoe & headrail!
    mf.box(s0 + 0.08, s0 + 1.20, d0 + 2.72, d0 + 2.78, z0 + 0.24, z0 + 2.02, "charcoal")
    mf.box(s0 + 1.20, s0 + 1.34, d0 + 2.70, d0 + 2.80, z0 + 0.12, z0 + 2.06, "charcoal")
    mf.box(s0 + 1.19, s0 + 1.35, d0 + 2.69, d0 + 2.81, z0 + 0.012, z0 + 0.12, "chrome")
    mf.box(s0 + 0.08, s0 + 1.20, d0 + 2.72, d0 + 2.78, z0 + 2.02, z0 + 2.08, "chrome")
    td = d0 + 1.98
    tx, ty = A_FRM.xy(s0 + 0.50, td)
    mf.box(s0 + 0.06, s0 + 0.34, td - 0.13, td + 0.13, z0 + 0.24, z0 + 0.44, "porcelain")
    mf.cyl_z(tx, ty, z0 + 0.012, z0 + 0.42, 0.14, 0.19, segs=18, mk="porcelain")
    mf.cyl_z(tx, ty, z0 + 0.42, z0 + 0.46, 0.195, 0.195, segs=18, mk="porcelain")
    mf.cyl_z(*A_FRM.xy(s0 + 0.20, td), z0 + 0.44, z0 + 0.80, 0.022, 0.022, segs=12, mk="chrome")
    mf.cyl_z(*A_FRM.xy(s0 + 0.20, td), z0 + 0.80, z0 + 0.86, 0.036, 0.032, segs=12, mk="chrome")
    mf.cyl_axis(A_FRM.pt(s0 + 0.06, td, z0 + 0.72), A_FRM.pt(s0 + 0.175, td, z0 + 0.72), 0.016, "chrome", segs=10)
    mf.cyl_axis(A_FRM.pt(s0 + 0.20, td + 0.025, z0 + 0.72), A_FRM.pt(s0 + 0.20, td + 0.14, z0 + 0.72), 0.011, "chrome", segs=8)
    mf.cyl_axis(A_FRM.pt(s0 + 0.14, d0 + 2.62, z0 + 0.88), A_FRM.pt(s0 + 1.18, d0 + 2.62, z0 + 0.88), 0.019, "chrome", segs=10)
    mf.cyl_axis(A_FRM.pt(s0 + 0.14, d0 + 1.48, z0 + 0.88), A_FRM.pt(s0 + 0.14, d0 + 2.46, z0 + 0.88), 0.019, "chrome", segs=10)
    mf.box(s0 + 0.44, s0 + 0.64, d0 + 2.64, d0 + 2.72, z0 + 0.66, z0 + 0.80, "stainless")
    add_ceiling_troffer(mf, 0.5 * (s0 + s1), 0.5 * (d0 + d1), z1, length=1.10, width=0.45)
    add_ceiling_troffer(mf, 0.5 * (s0 + s1), d1 - 1.35, z1, length=1.10, width=0.45)
    if lights_col:
        lx, ly = A_FRM.xy(0.5 * (s0 + s1), 0.5 * (d0 + d1))
        add_area_light(f"Light_Bath_{tag}", lights_col, root, lx, ly, z1 - 0.16, 2.2, 2.2, 240.0)

def build_interior_l1(ms, mf, lights_col, root):
    """Complete 1F LSPS Research Program:
    - West Terrazzo Entry Lobby & Spine Corridor (d=[-5.4..-2.4]) w/ LSPS Directory & Soil Core Display Case
    - Room 101 Plant & Pest Diagnostic Laboratory (PPDL): black-epoxy islands, microscopes, sample intake, fume hood & chart
    - Agronomy Sample Drying Suite: EXACT 15 forced-air sample dryers!
    - Soil Grinding & Sieving Lab: EXACT 4 industrial soil grinders w/ cyclone dust arresters!
    - East Soil Chemistry & ICP-OES Spectroscopy Wet Lab w/ twin ducted fume hoods
    - South Greenhouse Headhouse Connector Link w/ stainless potting benches & maize/soybean flats
    - 4-wall subway-tiled 1F ADA Restroom & Center L1->L2 / B->L1 Stairwell + North Lilly Connector!
    """
    z0, z1 = Z_L1, Z_L1C
    ins = 0.34; t = 0.14
    ms0, ms1, md0, md1 = W_MAIN; ns0, ns1, nd0, nd1 = W_NLINK; ss0, ss1, sd0, sd1 = W_SLINK

    # 1F Floor Slabs (terrazzo lobby/corridor/links + seamless lab floor in lab suites; stairwell cut at s=[-3.6..-0.6], d=[-2.3..+1.8]!)
    ms.box(ms0 + ins, ms1 - ins, md0 + ins, -5.40, z0 - t, z0, "lab_floor")
    ms.box(ms0 + ins, ms1 - ins, -5.40, -2.40, z0 - t, z0, "terrazzo")       # Main West->East terrazzo spine corridor!
    ms.box(ms0 + ins, -23.02, -2.40, md1 - ins, z0 - t, z0, "terrazzo")      # Seamless West Entry Lobby terrazzo!
    ms.box(-23.02, -3.70, -2.40, md1 - ins, z0 - t, z0, "lab_floor")
    ms.box(0.50, ms1 - ins, -2.40, md1 - ins, z0 - t, z0, "lab_floor")
    ms.box(-3.70, 0.50, 1.80, md1 - ins, z0 - t, z0, "terrazzo")             # North link landing!
    ms.box(ns0 + ins, ns1 - ins, nd0, nd1 - ins, z0 - t, z0, "terrazzo")     # North Lilly Hall 1F Connector
    ms.box(ss0 + ins, ss1 - ins, sd0 + ins, md0 + ins, z0 - t, z0, "concrete_flr")  # South Greenhouse Headhouse Link
    # 1F Ceilings (leaving clean stairwell shaft open over s=[-3.6..0.4], d=[-2.3..+1.8]!)
    ms.box(ms0 + ins, ms1 - ins, md0 + ins, -2.40, z1, z1 + t, "ceiling")
    ms.box(ms0 + ins, -3.75, -2.40, md1 - ins, z1, z1 + t, "ceiling")
    ms.box(0.45, ms1 - ins, -2.40, md1 - ins, z1, z1 + t, "ceiling")
    ms.box(-3.75, 0.45, 1.85, md1 - ins, z1, z1 + t, "ceiling")
    ms.box(ns0 + ins, ns1 - ins, nd0, nd1 - ins, z1, z1 + t, "ceiling")
    ms.box(ss0 + ins, ss1 - ins, sd0 + ins, md0 + ins, Z_SLINK - 0.36, Z_SLINK - 0.28, "ceiling")

    # =========================================================================
    # 1. COHERENT 1F PARTITIONS (EVERY N/S WALL ALIGNED TO BRICK PIERS -> 0 BLOCKED GLAZING!)
    # =========================================================================
    # Corridor South wall (d=-5.40, stops cleanly at s=28.40 clear of East service door!) & North wall (stops at s=20.38 clear of East Bay #3 window!)
    add_partition(ms, -23.83, -5.40, 28.40, -5.40, z0, z1, doors=[(2.0, 3.6), (10.0, 11.4), (20.8, 22.8), (32.0, 33.6), (45.2, 46.8)], mk="plaster")
    add_partition(ms, -23.02, -2.40, 20.38, -2.40, z0, z1, doors=[(2.0, 3.6), (11.5, 13.1), (20.2, 22.4), (25.2, 26.4), (32.0, 33.6)], mk="plaster")
    # South suite dividers (strictly on South brick piers s=-23.83, -14.23, -4.63, +6.17, +20.57!)
    for sx in (-23.83, -14.23, -4.63, 6.17, 20.57):
        add_partition(ms, sx, -12.56, sx, -5.40, z0, z1, doors=(), mk="plaster")
    # North suite dividers (strictly on North brick piers s=-23.02, -13.42, -3.82, +1.18, +5.98, +20.38!)
    for sx in (-23.02, -13.42, -3.82, 1.18, 5.98, 20.38):
        add_partition(ms, sx, -2.40, sx, 3.37, z0, z1, doors=(), mk="plaster")

    # =========================================================================
    # 2. WEST ENTRY LOBBY (s=[-30.4..-23.0], d=[-5.4..+3.3]) w/ DIRECTORY & SOIL CORE CASE!
    # =========================================================================
    # Mounted flush on East Lobby partition wall (s=-23.10, d=-1.6..+1.2), facing West (-D) cleanly into Lobby!
    fr_dir = Frame2D(A_FRM.xy(-23.10, 1.2), A_FRM.xy(-23.10, -1.6))
    mf.art_panel(fr_dir, 0.25, 2.55, -0.05, 0.0, z0 + 1.20, z0 + 2.45, "-D", "tex_dir", "charcoal")
    add_potted_plant(mf, -29.2, 2.55, z0, seed=1950)
    add_potted_plant(mf, -23.6, 2.55, z0, seed=1951)
    # Articulated Soil Core & Crop Specimen Museum Display Case along North Lobby wall (s=[-28.6..-24.4], d=[2.55..3.25])
    mf.box(-28.54, -24.46, 2.62, 3.25, z0, z0 + 0.10, "charcoal")
    mf.box(-28.6, -24.4, 2.55, 3.25, z0 + 0.10, z0 + 0.85, "walnut")
    for k_p in range(4):
        pa = -28.50 + k_p * 1.02; pb = pa + 0.92
        mf.box(pa, pb, 2.532, 2.55, z0 + 0.18, z0 + 0.77, "oak_trim")
        mf.box(pa + 0.07, pb - 0.07, 2.522, 2.532, z0 + 0.25, z0 + 0.70, "walnut")
        mf.box(0.5*(pa+pb) - 0.10, 0.5*(pa+pb) + 0.10, 2.514, 2.522, z0 + 0.60, z0 + 0.64, "brass")
    mf.box(-28.6, -24.4, 2.55, 3.25, z0 + 0.85, z0 + 0.90, "limestone")
    for k, sx_c in enumerate((-27.8, -26.8, -25.8, -24.9)):
        wx, wy = A_FRM.xy(sx_c, 2.90)
        mf.cyl_z(wx, wy, z0 + 0.90, z0 + 1.32, 0.065, 0.065, segs=14, mk="soil_dk" if k % 2 == 0 else "soil_lt")
        mf.cyl_z(wx, wy, z0 + 1.32, z0 + 1.56, 0.065, 0.065, segs=14, mk="soil_lt" if k % 2 == 0 else "soil_dk")
    mf.box(-28.5, -24.5, 2.58, 3.22, z0 + 1.88, z0 + 1.94, "walnut")
    for cx_v in (-28.48, -24.52):
        mf.box(cx_v - 0.03, cx_v + 0.03, 2.60, 2.66, z0 + 0.90, z0 + 1.88, "chrome")
        mf.box(cx_v - 0.03, cx_v + 0.03, 3.16, 3.22, z0 + 0.90, z0 + 1.88, "chrome")
    # Lobby waiting bench along South alcove + glowing EXIT sign & troffers
    mf.box(-28.5, -25.6, -5.20, -4.60, z0 + 0.42, z0 + 0.48, "oak_trim")
    for ox in (-28.35, -25.75):
        mf.box(ox - 0.04, ox + 0.04, -5.15, -4.65, z0, z0 + 0.42, "charcoal")
    add_exit_sign(mf, -23.4, -3.9, z1)
    add_exit_sign(mf, -1.8, -3.9, z1)
    add_exit_sign(mf, 20.5, -3.9, z1)
    for sx_t in (-27.0, -18.0, -9.0, 0.0, 10.0, 20.0, 27.0):
        add_ceiling_troffer(mf, sx_t, -3.9, z1)
    lx, ly = A_FRM.xy(-27.0, -3.5)
    add_area_light("Light_Lobby1F", lights_col, root, lx, ly, z1 - 0.18, 4.0, 3.0, 360.0)

    # =========================================================================
    # 3. ROOM 101 — PLANT & PEST DIAGNOSTIC LABORATORY (PPDL: s=[-23.7..-14.3], d=[-12.5..-5.5] & [-30.4..-23.9])
    # =========================================================================
    # West PPDL Intake & Reception Bench (s=[-30.3..-24.0], d=[-12.4..-5.5])
    add_lab_island(mf, -29.2, -25.0, -9.4, -7.8, z0, with_shelf=False, with_microscopes=True, with_monitors=True)
    # Main PPDL Microscopy & Plant Pathology Lab (s=[-23.7..-14.3], d=[-12.5..-5.5])
    # Door 1 enters at s=[-21.83..-20.23] -> chart & fume hood placed cleanly East of doorway!
    add_lab_island(mf, -22.6, -15.6, -9.6, -8.1, z0, with_shelf=True, with_microscopes=True, with_monitors=True)
    add_fume_hood(mf, -16.3, -14.5, -6.30, -5.52, z0, z1)
    fr_pc = Frame2D(A_FRM.xy(-16.6, -5.52), A_FRM.xy(-19.8, -5.52))
    mf.art_panel(fr_pc, 0.20, 3.00, 0.0, 0.05, z0 + 1.25, z0 + 2.55, "+D", "tex_chart", "charcoal")
    fr_sf = Frame2D(A_FRM.xy(-14.32, -8.2), A_FRM.xy(-14.32, -10.0))
    mf.art_panel(fr_sf, 0.25, 1.55, -0.04, 0.0, z0 + 1.18, z0 + 2.48, "-D", "tex_safety", "charcoal")
    for sx_t in (-21.0, -17.0): add_ceiling_troffer(mf, sx_t, -9.0, z1)
    lx, ly = A_FRM.xy(-19.0, -9.0)
    add_area_light("Light_PPDL_101", lights_col, root, lx, ly, z1 - 0.18, 6.0, 4.0, 420.0)

    # =========================================================================
    # 4. AGRONOMY SAMPLE DRYING SUITE — EXACT 15 FORCED-AIR SAMPLE DRYERS (s=[-14.1..-4.7], d=[-12.5..-5.5])!
    # =========================================================================
    # North bank (7 dryers cleanly East of Door 2 s=[-13.83..-12.43]) + South bank (8 dryers facing North) = 15 EXACT!
    for i in range(7):
        add_sample_dryer(mf, -11.80 + i * 1.08, -5.92, z0, face="-D")
    for i in range(8):
        add_sample_dryer(mf, -13.30 + i * 1.08, -10.95, z0, face="+D")
    # Rolling stainless grain-sample cart w/ 4 caster wheels, lower utility shelf, push-handle & protocol sign on back wall!
    mf.box(-10.4, -8.6, -8.90, -8.10, z0 + 0.80, z0 + 0.85, "stainless")
    mf.box(-10.26, -8.74, -8.78, -8.22, z0 + 0.26, z0 + 0.30, "stainless")
    for ox in (-10.3, -8.7):
        for oy in (-8.82, -8.18):
            mf.cyl_z(*A_FRM.xy(ox, oy), z0, z0 + 0.09, 0.042, 0.042, segs=12, mk="charcoal")
            mf.box(ox - 0.025, ox + 0.025, oy - 0.025, oy + 0.025, z0 + 0.09, z0 + 0.80, "galv")
    mf.cyl_z(*A_FRM.xy(-10.36, -8.82), z0 + 0.85, z0 + 1.02, 0.014, 0.014, segs=8, mk="chrome")
    mf.cyl_z(*A_FRM.xy(-10.36, -8.18), z0 + 0.85, z0 + 1.02, 0.014, 0.014, segs=8, mk="chrome")
    mf.cyl_axis(A_FRM.pt(-10.36, -8.82, z0 + 1.02), A_FRM.pt(-10.36, -8.18, z0 + 1.02), 0.014, "chrome", segs=8)
    mf.box(-10.2, -9.5, -8.76, -8.24, z0 + 0.85, z0 + 1.18, "bin_gold")
    mf.box(-9.3, -8.8, -8.76, -8.24, z0 + 0.85, z0 + 1.18, "bin_green")
    fr_dp = Frame2D(A_FRM.xy(-4.72, -7.2), A_FRM.xy(-4.72, -9.8))
    mf.art_panel(fr_dp, 0.20, 2.40, -0.04, 0.0, z0 + 1.18, z0 + 2.42, "-D", "tex_dry_proto", "charcoal")
    for sx_t in (-11.5, -7.2): add_ceiling_troffer(mf, sx_t, -8.4, z1)
    lx, ly = A_FRM.xy(-9.4, -8.4)
    add_area_light("Light_Dryers_1F", lights_col, root, lx, ly, z1 - 0.18, 6.0, 3.5, 380.0)

    # =========================================================================
    # 5. SOIL GRINDING & SIEVING LAB — EXACT 4 CYCLONE SOIL GRINDERS (s=[6.3..20.4], d=[-12.5..-5.5])!
    # =========================================================================
    # Placed cleanly East of Door 4 (s=[8.17..9.77])!
    for i in range(4):
        add_soil_grinder_unit(mf, 11.2 + i * 2.70, -6.15, z0, z1)
    # Stainless soil sieving & weighing worktable w/ brass sieves, soil trays & lab stools
    mf.box(8.0, 18.6, -10.2, -8.8, z0 + 0.86, z0 + 0.91, "stainless")
    for ox in (8.2, 13.3, 18.4):
        for oy in (-10.1, -8.9):
            mf.box(ox - 0.03, ox + 0.03, oy - 0.03, oy + 0.03, z0, z0 + 0.86, "galv")
    for k in range(5):
        sx_s = 9.4 + k * 2.0
        mf.cyl_z(*A_FRM.xy(sx_s, -9.5), z0 + 0.91, z0 + 1.03, 0.12, 0.12, segs=16, mk="brass")  # brass soil sieve
        mf.box(sx_s + 0.25, sx_s + 0.65, -9.8, -9.2, z0 + 0.91, z0 + 0.99, "soil_dk")            # soil core tray
    for sx_st in (9.6, 12.6, 15.6, 18.0):
        add_lab_stool(mf, sx_st, -10.65, z0)
    fr_gs = Frame2D(A_FRM.xy(20.48, -8.0), A_FRM.xy(20.48, -9.8))
    mf.art_panel(fr_gs, 0.25, 1.55, -0.04, 0.0, z0 + 1.18, z0 + 2.48, "-D", "tex_safety", "charcoal")
    for sx_t in (9.5, 13.5, 17.5): add_ceiling_troffer(mf, sx_t, -8.5, z1)
    lx, ly = A_FRM.xy(13.4, -8.8)
    add_area_light("Light_Grinders_1F", lights_col, root, lx, ly, z1 - 0.18, 8.0, 4.0, 400.0)

    # =========================================================================
    # 6. EAST SOIL CHEMISTRY & ICP-OES SPECTROSCOPY WET LAB (s=[20.7..30.5], d=[-12.5..+3.3])
    # =========================================================================
    # Twin fume hoods placed cleanly East of Door 5 (s=[21.37..22.97]) and West of Corridor end (28.40)!
    add_lab_island(mf, 21.8, 28.8, -9.8, -8.3, z0, with_shelf=False, with_microscopes=False, with_monitors=False)
    add_lab_island(mf, 21.8, 28.8, 0.2, 1.6, z0, with_shelf=True, with_microscopes=True, with_monitors=False)
    add_fume_hood(mf, 23.3, 25.5, -6.30, -5.52, z0, z1)
    add_fume_hood(mf, 26.0, 28.2, -6.30, -5.52, z0, z1)
    # Articulated Benchtop ICP-OES Soil Spectrometer (stepped chassis, dark LED panel, glowing plasma bay, autosampler vial rack & intake arm!)
    mf.box(24.45, 26.05, -9.55, -8.60, z0 + 0.91, z0 + 1.14, "enamel_wht")
    mf.box(25.10, 26.05, -9.55, -8.60, z0 + 1.14, z0 + 1.48, "enamel_wht")
    mf.box(25.20, 25.95, -9.57, -9.55, z0 + 1.20, z0 + 1.42, "charcoal")
    mf.box(25.26, 25.44, -9.58, -9.57, z0 + 1.34, z0 + 1.38, "foliage_lt")
    mf.box(24.45, 25.10, -9.42, -8.60, z0 + 1.14, z0 + 1.42, "charcoal")
    mf.box(24.64, 24.90, -9.44, -9.42, z0 + 1.22, z0 + 1.34, "led_cool")
    mf.cyl_z(*A_FRM.xy(24.78, -8.95), z0 + 1.42, z0 + 1.58, 0.075, 0.075, segs=12, mk="stainless")
    # Adjacent Autosampler Vial Rack (12 sample vials + stainless peristaltic intake arm!)
    mf.box(23.62, 24.36, -9.48, -8.70, z0 + 0.91, z0 + 0.99, "stainless")
    v_mats = ("bin_blue", "bin_gold", "bin_green")
    for ix in range(4):
        for iy in range(3):
            vx_v = 23.74 + ix * 0.16; vy_v = -9.34 + iy * 0.22
            mf.cyl_z(*A_FRM.xy(vx_v, vy_v), z0 + 0.99, z0 + 1.12, 0.028, 0.024, segs=10, mk=v_mats[(ix + iy) % 3])
    mf.cyl_z(*A_FRM.xy(24.22, -8.78), z0 + 0.99, z0 + 1.32, 0.016, 0.016, segs=8, mk="chrome")
    mf.cyl_axis(A_FRM.pt(24.22, -8.78, z0 + 1.32), A_FRM.pt(23.95, -9.12, z0 + 1.24), 0.012, "chrome", segs=8)
    mf.cyl_axis(A_FRM.pt(24.22, -8.78, z0 + 1.32), A_FRM.pt(24.44, -9.00, z0 + 1.28), 0.012, "chrome", segs=8)
    add_monitor(mf, 22.85, -9.15, z0 + 0.91, face="-D")
    add_monitor(mf, 27.4, -9.15, z0 + 0.91, face="-D")
    for k_f, (fx_f, mk_f) in enumerate([(22.1, "bin_blue"), (22.35, "bin_gold"), (28.1, "bin_green"), (28.35, "bin_blue")]):
        mf.cyl_z(*A_FRM.xy(fx_f, -9.35), z0 + 0.91, z0 + 1.14, 0.055, 0.025, segs=12, mk=mk_f)
    for sx_st in (23.0, 25.2, 27.4):
        add_lab_stool(mf, sx_st, -10.30, z0)
    fr_cs = Frame2D(A_FRM.xy(20.68, -7.8), A_FRM.xy(20.68, -9.6))
    mf.art_panel(fr_cs, 0.25, 1.55, 0.0, 0.04, z0 + 1.18, z0 + 2.48, "+D", "tex_safety", "charcoal")
    for sx_t in (23.5, 27.5):
        add_ceiling_troffer(mf, sx_t, -8.8, z1); add_ceiling_troffer(mf, sx_t, 0.8, z1)
    lx, ly = A_FRM.xy(25.5, -9.0)
    add_area_light("Light_Chem1F_S", lights_col, root, lx, ly, z1 - 0.18, 6.0, 4.0, 420.0)
    lx2, ly2 = A_FRM.xy(25.5, 0.8)
    add_area_light("Light_Chem1F_N", lights_col, root, lx2, ly2, z1 - 0.18, 6.0, 3.0, 360.0)

    # =========================================================================
    # 7. NORTH 1F LABS, 1F ADA BATH, CENTER STAIRWELL & SOUTH GREENHOUSE LINK!
    # =========================================================================
    # North West Sample Prep & Entomology Lab (s=[-22.9..-13.5] & [-13.3..-3.9], d=[-2.3..+3.3])
    add_lab_island(mf, -21.8, -14.6, -0.2, 1.3, z0, with_shelf=True, with_microscopes=True, with_monitors=False)
    add_lab_island(mf, -12.2, -5.0, -0.2, 1.3, z0, with_shelf=True, with_microscopes=False, with_monitors=True)
    # North East Soil Analysis Lab (s=[6.1..20.2], d=[-2.3..+3.3])
    add_lab_island(mf, 7.6, 18.8, -0.2, 1.3, z0, with_shelf=True, with_microscopes=True, with_monitors=True)
    lx_n, ly_n = A_FRM.xy(13.2, 0.5)
    add_area_light("Light_NorthLab1F", lights_col, root, lx_n, ly_n, z1 - 0.18, 8.0, 3.0, 380.0)
    # 1F ADA Restroom (s=[1.26..5.90], d=[-2.32..3.32], frosted North window Z=1.05..2.85 -> 0 blocked glazing!)
    add_lsps_bath(ms, mf, 1.26, 5.90, -2.32, 3.32, z0, z1, n_sinks=3, lights_col=lights_col, root=root, tag="1F",
                  south_door=(2.16, 3.44), north_win_z=(1.00, 2.90))
    # Center Stairwell (s=[-3.60..+0.40], d=[-2.30..+1.80]): concrete & steel L1->L2 stair flight + B->L1 stair!
    n_st = 16; dx = 3.80 / n_st; dz = (Z_L2 - Z_L1) / n_st
    for i in range(n_st):
        ms.box(-3.55 + i * dx, -3.55 + (i + 1) * dx, 0.15, 1.65, Z_L1, Z_L1 + (i + 1) * dz, "concrete")
    mf.cyl_axis(A_FRM.pt(-3.55, 0.18, Z_L1 + 0.94), A_FRM.pt(0.25, 0.18, Z_L2 + 0.94), 0.025, "iron", segs=8)
    # Basement stair flight descending East->West along South edge of stairwell (s=[0.25..-3.55], d=[-2.15..-0.55], Z_L1->Z_B)
    dz_b = (Z_L1 - Z_B) / n_st
    for i in range(n_st):
        ms.box(0.25 - (i + 1) * dx, 0.25 - i * dx, -2.15, -0.65, Z_B, Z_L1 - (i + 1) * dz_b, "concrete")
    # 1F Greenhouse Headhouse Staging Area (s=[1.2..5.5], d=[-10.4..-8.6]) keeping West passage (-4.5..+0.8) clear to South Link!
    mf.box(1.4, 5.2, -10.0, -8.8, z0 + 0.84, z0 + 0.89, "stainless")
    for ox in (1.5, 3.3, 5.1):
        for oy in (-9.9, -8.9):
            mf.box(ox - 0.03, ox + 0.03, oy - 0.03, oy + 0.03, z0, z0 + 0.84, "galv")
    for k_h, sx_h in enumerate((2.1, 3.3, 4.5)):
        mf.box(sx_h - 0.42, sx_h + 0.42, -9.75, -9.05, z0 + 0.89, z0 + 0.98, "soil_dk")
        for p_i, (ox, oy) in enumerate([(-0.18, -0.14), (0.18, -0.14), (-0.18, 0.14), (0.18, 0.14)]):
            add_lush_seedling(mf, sx_h + ox, -9.40 + oy, z0 + 0.98, h=0.32, seed=400 + 20*k_h + p_i)
    add_ceiling_troffer(mf, 1.2, -8.8, z1)
    # South 1-Story Greenhouse Headhouse Connector (s=[-3.3..+0.2], d=[-17.4..-12.9]) w/ stainless potting benches & seedling flats!
    for sx_b in (-2.90, -0.65):
        mf.box(sx_b, sx_b + 0.72, -16.9, -13.3, z0 + 0.84, z0 + 0.89, "stainless")
        for dy_l in (-16.8, -15.1, -13.4):
            mf.box(sx_b + 0.04, sx_b + 0.10, dy_l - 0.03, dy_l + 0.03, z0, z0 + 0.84, "galv")
            mf.box(sx_b + 0.62, sx_b + 0.68, dy_l - 0.03, dy_l + 0.03, z0, z0 + 0.84, "galv")
        for f_i, dy_f in enumerate((-16.3, -15.1, -13.9)):
            mf.box(sx_b + 0.10, sx_b + 0.62, dy_f - 0.35, dy_f + 0.35, z0 + 0.89, z0 + 0.98, "soil_dk")
            for p_i, (ox, oy) in enumerate([(-0.12, -0.17), (0.12, -0.17), (-0.12, 0.17), (0.12, 0.17)]):
                add_lush_seedling(mf, sx_b + 0.36 + ox, dy_f + oy, z0 + 0.98, h=0.34, seed=200 + 20*f_i + p_i + int(sx_b*10))
    lx_g, ly_g = A_FRM.xy(-1.55, -15.2)
    add_area_light("Light_GreenhouseLink", lights_col, root, lx_g, ly_g, Z_SLINK - 0.55, 2.0, 3.0, 260.0)
