"""High-detail interior furniture & mechanical props for Rank 167 TREC r02."""
import math
from trec_core import Z_L1


def add_tapered_cone(mb, uc, vc, z0, mats, height=0.38):
    """True tapered multi-tier conical orange traffic cone with white reflective collar."""
    mb.add_box(uc - 0.13, uc + 0.13, vc - 0.13, vc + 0.13, z0, z0 + 0.028, mats["cone_orange"])
    tiers = [
        (0.028, 0.12, 0.088, mats["cone_orange"]),
        (0.122, 0.21, 0.068, mats["cone_orange"]),
        (0.212, 0.28, 0.050, mats["goal_white"]),
        (0.282, height, 0.030, mats["cone_orange"]),
    ]
    for za, zb, rad, mt in tiers:
        mb.add_cyl(uc, vc, z0 + za, z0 + zb, rad, mt, segs=12)


def add_ergonomic_chair(mb, uc, vc, z0, facing_sign_v, mats):
    """Contoured curved ergonomic task chair with 5-star caster base, armrests & curved lumbar backrest."""
    dk = mats["metal_dark"]
    ch = mats["stainless"]
    up = mats["pad_charcoal"]
    # 5-star rolling caster base
    for k in range(5):
        ang = 2.0 * math.pi * k / 5.0
        ex = uc + 0.30 * math.cos(ang)
        ey = vc + 0.30 * math.sin(ang)
        mb.add_cyl_axis((uc, vc, z0 + 0.085), (ex, ey, z0 + 0.050), 0.020, dk, segs=6)
        mb.add_cyl(ex, ey, z0 + 0.005, z0 + 0.048, 0.025, dk, segs=8)
    # Chrome pneumatic lift + under-seat tilt mechanism
    mb.add_cyl(uc, vc, z0 + 0.085, z0 + 0.42, 0.028, ch, segs=10)
    mb.add_box(uc - 0.12, uc + 0.12, vc - 0.12, vc + 0.12, z0 + 0.422, z0 + 0.455, dk)
    # Contoured waterfall seat cushion
    mb.add_box(uc - 0.25, uc + 0.25, vc - 0.22, vc + 0.22, z0 + 0.458, z0 + 0.515, up)
    mb.add_cyl_axis((uc - 0.24, vc + facing_sign_v * 0.22, z0 + 0.486),
                    (uc + 0.24, vc + facing_sign_v * 0.22, z0 + 0.486), 0.028, up, segs=8)
    # Curved rear support spine strictly behind backrest
    vb = vc - facing_sign_v * 0.24
    mb.add_cyl_axis((uc, vc - facing_sign_v * 0.12, z0 + 0.44), (uc, vb - facing_sign_v * 0.04, z0 + 0.52), 0.020, dk, segs=6)
    mb.add_cyl_axis((uc, vb - facing_sign_v * 0.04, z0 + 0.52), (uc, vb - facing_sign_v * 0.06, z0 + 0.84), 0.020, dk, segs=6)
    # 5-segment horizontally & vertically contoured curved lumbar backrest
    seg_w = 0.095
    for idx, off_u in enumerate((-2, -1, 0, 1, 2)):
        curve_v = facing_sign_v * (0.042 - 0.012 * (off_u * off_u))
        x0 = uc + off_u * seg_w - seg_w * 0.48
        x1 = uc + off_u * seg_w + seg_w * 0.48
        vy = vb + curve_v
        mb.add_box(x0, x1, vy - 0.026, vy + 0.026, z0 + 0.55, z0 + 0.78, up)
        mb.add_box(x0, x1, vy - facing_sign_v * 0.025 - 0.022, vy - facing_sign_v * 0.025 + 0.022,
                   z0 + 0.784, z0 + 0.99, up)
    # Curved T-armrests
    for sgn in (-1, 1):
        au = uc + sgn * 0.28
        mb.add_cyl_axis((uc + sgn * 0.20, vc, z0 + 0.46), (au, vc, z0 + 0.52), 0.015, dk, segs=6)
        mb.add_cyl(au, vc, z0 + 0.52, z0 + 0.67, 0.016, dk, segs=6)
        mb.add_box(au - 0.035, au + 0.035, vc - 0.14, vc + 0.14, z0 + 0.672, z0 + 0.705, up)


def add_barstool(mb, uc, vc, z0, facing_sign_v, mats):
    """High-top architectural barstool with chrome footrest ring & curved low backrest."""
    ch = mats["stainless"]
    dk = mats["metal_dark"]
    wal = mats["walnut"]
    # Weighted circular base + brushed chrome center column
    mb.add_cyl(uc, vc, z0 + 0.004, z0 + 0.032, 0.21, dk, segs=16)
    mb.add_cyl(uc, vc, z0 + 0.034, z0 + 0.72, 0.026, ch, segs=12)
    # 8-segment brushed-chrome footrest ring + 4 radial spokes at z0 + 0.28
    rf = 0.185
    zf = z0 + 0.28
    pts = [(uc + rf * math.cos(2 * math.pi * i / 8), vc + rf * math.sin(2 * math.pi * i / 8), zf) for i in range(8)]
    for i in range(8):
        mb.add_cyl_axis(pts[i], pts[(i + 1) % 8], 0.011, ch, segs=6)
    for i in range(0, 8, 2):
        mb.add_cyl_axis((uc, vc, zf), pts[i], 0.010, ch, segs=6)
    # Thick sculpted walnut seat cushion
    mb.add_cyl(uc, vc, z0 + 0.722, z0 + 0.780, 0.20, wal, segs=16)
    # Dual chrome backrest posts + curved 3-segment low walnut backrest (on rear -facing_sign_v side)
    vb = vc - facing_sign_v * 0.185
    for su in (-0.11, 0.11):
        mb.add_cyl_axis((uc + su, vb, z0 + 0.76), (uc + su, vb - facing_sign_v * 0.03, z0 + 0.99), 0.011, ch, segs=6)
    for off_u in (-1, 0, 1):
        cv = facing_sign_v * (0.025 * abs(off_u))
        x0 = uc + off_u * 0.115 - 0.056
        x1 = uc + off_u * 0.115 + 0.056
        vy = vb - facing_sign_v * 0.03 + cv
        mb.add_box(x0, x1, vy - 0.022, vy + 0.022, z0 + 0.92, z0 + 1.05, wal)


def add_lounge_sofa(mb, uc, vc, z0, length, facing_v, mats):
    """Plush beveled spectator lounge sofa with full rear back, 3 cushions & Purdue Gold throw pillows."""
    up = mats["pad_charcoal"]
    oak = mats["oak"]
    gold = mats["locker_gold"]
    hw = length * 0.5
    # Oak plinth rail & 4 tapered legs
    mb.add_box(uc - hw + 0.04, uc + hw - 0.04, vc - 0.40, vc + 0.40, z0 + 0.12, z0 + 0.19, oak)
    for xu in (uc - hw + 0.10, uc + hw - 0.10):
        for yv in (vc - 0.34, vc + 0.34):
            mb.add_cyl(xu, yv, z0 + 0.005, z0 + 0.118, 0.028, oak, segs=8)
    # Full-height continuous rear back panel (zero cushion poke-through!)
    v_back0 = vc - facing_v * 0.42
    v_back1 = vc - facing_v * 0.28
    lo_b, hi_b = min(v_back0, v_back1), max(v_back0, v_back1)
    mb.add_box(uc - hw, uc + hw, lo_b, hi_b, z0 + 0.192, z0 + 0.84, up)
    # Rounded wide upholstered armrests on Left & Right
    for sgn in (-1, 1):
        ax0 = (uc - hw) if sgn < 0 else (uc + hw - 0.18)
        ax1 = ax0 + 0.18
        v_a0, v_a1 = (hi_b + 0.004, vc + 0.42) if facing_v > 0 else (vc - 0.42, lo_b - 0.004)
        mb.add_box(ax0, ax1, v_a0, v_a1, z0 + 0.192, z0 + 0.64, up)
    # 3 tailored seat cushions + 3 plush back cushions strictly between armrests
    in_w = length - 0.38
    cw = in_w / 3.0
    for i in range(3):
        cx0 = (uc - in_w * 0.5) + i * cw + 0.012
        cx1 = cx0 + cw - 0.024
        vs0, vs1 = (hi_b + 0.006, vc + 0.43) if facing_v > 0 else (vc - 0.43, lo_b - 0.006)
        mb.add_box(cx0, cx1, vs0, vs1, z0 + 0.195, z0 + 0.44, up)
        vb0, vb1 = (hi_b + 0.006, hi_b + 0.17) if facing_v > 0 else (lo_b - 0.17, lo_b - 0.006)
        mb.add_box(cx0, cx1, vb0, vb1, z0 + 0.445, z0 + 0.86, up)
    # 2 Purdue Gold accent throw pillows tucked at ends
    for sgn in (-1, 1):
        pu = uc + sgn * (in_w * 0.5 - 0.18)
        vp = (hi_b + 0.24) if facing_v > 0 else (lo_b - 0.24)
        mb.add_box(pu - 0.13, pu + 0.13, vp - 0.06, vp + 0.06, z0 + 0.448, z0 + 0.72, gold)


def add_wire_ball_cage(mb, uc, vc, z0, w_u, d_v, mats):
    """Open-framed steel wire mesh athletic ball bin holding a dense cluster of 6 smooth soccer balls."""
    dk = mats["metal_dark"]
    hu, hv = w_u * 0.5, d_v * 0.5
    # Base tray + 4 vertical corner posts + mid/top perimeter rails
    mb.add_box(uc - hu, uc + hu, vc - hv, vc + hv, z0, z0 + 0.022, dk)
    for su in (-hu + 0.015, hu - 0.015):
        for sv in (-hv + 0.015, hv - 0.015):
            mb.add_cyl(uc + su, vc + sv, z0 + 0.022, z0 + 0.34, 0.010, dk, segs=6)
    for hz in (z0 + 0.17, z0 + 0.33):
        mb.add_cyl_axis((uc - hu + 0.015, vc - hv + 0.015, hz), (uc + hu - 0.015, vc - hv + 0.015, hz), 0.009, dk, segs=6)
        mb.add_cyl_axis((uc - hu + 0.015, vc + hv - 0.015, hz), (uc + hu - 0.015, vc + hv - 0.015, hz), 0.009, dk, segs=6)
        mb.add_cyl_axis((uc - hu + 0.015, vc - hv + 0.015, hz), (uc - hu + 0.015, vc + hv - 0.015, hz), 0.009, dk, segs=6)
        mb.add_cyl_axis((uc + hu - 0.015, vc - hv + 0.015, hz), (uc + hu - 0.015, vc + hv - 0.015, hz), 0.009, dk, segs=6)
    # 6 smooth 16x10 soccer balls clustered inside wire bin (bottom 4 + top 2)
    r = 0.105
    dx, dy = min(0.12, hu - r - 0.02), min(0.12, hv - r - 0.02)
    for idx, (bu, bv, bz) in enumerate((
        (-dx, -dy, r + 0.024), (dx, -dy, r + 0.024), (-dx, dy, r + 0.024), (dx, dy, r + 0.024),
        (-dx * 0.45, 0.0, r * 2.55), (dx * 0.55, 0.02, r * 2.55),
    )):
        bmat = mats["goal_white"] if idx % 3 != 2 else mats["locker_gold"]
        mb.add_sphere(uc + bu, vc + bv, z0 + bz, r, bmat, segs=16, rings=10)


def add_detailed_ahu(mb, mats):
    """Detailed commercial galvanized HVAC Air-Handling Unit + grounded riser pipes & valves for NW Mech."""
    # Concrete housekeeping pad solidly grounded on Z_L1
    mb.add_box(-14.70, -12.25, 31.90, 35.70, Z_L1 + 0.004, Z_L1 + 0.14, mats["concrete"])
    # Main insulated galvanized AHU cabinet + flanged overhead duct collar
    mb.add_box(-14.60, -12.35, 32.00, 35.60, Z_L1 + 0.142, Z_L1 + 2.45, mats["hvac_galv"])
    mb.add_box(-14.25, -12.75, 32.55, 34.45, Z_L1 + 2.452, Z_L1 + 2.54, mats["alum_silver"])
    mb.add_box(-14.18, -12.82, 32.62, 34.38, Z_L1 + 2.542, 3.91, mats["hvac_galv"])

    # South face (v = 32.00, facing int_11 camera!): 2 framed service doors w/ latches, 3D slatted intake louver, gauge & disconnect box
    # Left hinged service door panel + dark gasket + heavy chrome T-handle
    mb.add_box(-14.48, -13.52, 31.975, 31.995, Z_L1 + 0.30, Z_L1 + 2.28, mats["metal_dark"])
    mb.add_box(-14.45, -13.55, 31.950, 31.973, Z_L1 + 0.33, Z_L1 + 2.25, mats["alum_silver"])
    mb.add_box(-13.66, -13.60, 31.915, 31.948, Z_L1 + 1.18, Z_L1 + 1.44, mats["metal_dark"])
    # Right lower 3D slatted dark intake louver grille (6 horizontal blades!)
    mb.add_box(-13.38, -12.48, 31.965, 31.995, Z_L1 + 0.36, Z_L1 + 1.32, mats["metal_dark"])
    for bi in range(6):
        bz = Z_L1 + 0.44 + bi * 0.15
        mb.add_box(-13.34, -12.52, 31.930, 31.963, bz, bz + 0.032, mats["alum_silver"])
    # Electrical disconnect box w/ red rotary handle + round white pressure dial gauge above louver
    mb.add_box(-13.35, -12.92, 31.910, 31.995, Z_L1 + 1.52, Z_L1 + 2.08, mats["transformer_gray"])
    mb.add_box(-13.02, -12.95, 31.880, 31.908, Z_L1 + 1.72, Z_L1 + 1.94, mats["red_fdc"])
    mb.add_cyl_axis((-12.68, 31.99, Z_L1 + 1.82), (-12.68, 31.93, Z_L1 + 1.82), 0.10, mats["metal_dark"], segs=14)
    mb.add_cyl_axis((-12.68, 31.928, Z_L1 + 1.82), (-12.68, 31.915, Z_L1 + 1.82), 0.082, mats["goal_white"], segs=14)

    # West face (u = -14.60, facing shelves): framed access hatch & intake louver
    mb.add_box(-14.63, -14.608, 32.35, 33.65, Z_L1 + 0.45, Z_L1 + 2.15, mats["alum_silver"])
    mb.add_box(-14.66, -14.632, 32.45, 32.54, Z_L1 + 1.15, Z_L1 + 1.38, mats["metal_dark"])
    mb.add_box(-14.63, -14.608, 33.90, 35.30, Z_L1 + 0.45, Z_L1 + 2.15, mats["louver_gray"], uv_scale=1.5)

    # Grounded Yellow & Red Safety Riser Pipes (anchored cleanly to Z_L1 floor w/ steel escutcheons + 90 deg elbows into AHU!)
    for pv, rad, pmat, eh in ((32.22, 0.032, mats["bollard_yellow"], 1.38), (32.50, 0.026, mats["red_fdc"], 1.82)):
        mb.add_cyl(-14.84, pv, Z_L1 + 0.004, Z_L1 + 0.036, 0.068, mats["metal_dark"], segs=10)
        mb.add_cyl(-14.84, pv, Z_L1 + 0.038, 3.90, rad, pmat, segs=10)
        mb.add_cyl_axis((-14.84, pv, Z_L1 + eh), (-14.60, pv, Z_L1 + eh), rad * 0.90, pmat, segs=8)
        mb.add_cyl_axis((-14.74, pv, Z_L1 + eh + 0.04), (-14.74, pv, Z_L1 + eh + 0.12), 0.065, mats["locker_gold"], segs=10)
