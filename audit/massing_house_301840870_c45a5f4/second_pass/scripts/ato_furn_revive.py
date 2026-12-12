"""r03 Revive 314/318 apartment furniture (matched to the dated Evergreen listing photos, sources/revive_evergreen_*.jpg).

Espresso shaker cabinets + white quartz + stainless appliances (01/13/16/22), grey track-arm sofa + mustard accent chairs +
walnut mid-century console/dresser/coffee table (04/07/08/18), striped grey bedding (02/09/23), espresso vanity + white
top + wall mirror + tub-shower (03/15), stacked white W/D (21), white study tables + black chairs (05).
Built on ato_furn_lib.LF (local +y = front); 0 SAT by construction (>= 8 mm offsets or interpenetration).
"""
from __future__ import annotations

import math

from ato_furn_lib import LF


def _shaker_door(f: LF, x0, x1, z0, z1, y_front, mat="cab_espresso", pull="stainless_brushed", vertical=True) -> None:
    """Recessed-panel shaker door/drawer front on a carcass face at local y_front (door sits 8..20 mm proud)."""
    f.box(x0 + 0.004, x1 - 0.004, y_front - 0.006, y_front + 0.012, z0 + 0.004, z1 - 0.004, mat)
    f.box(x0 + 0.06, x1 - 0.06, y_front + 0.008, y_front + 0.020, z0 + 0.06, z1 - 0.06, mat) if (x1 - x0) > 0.2 and (z1 - z0) > 0.2 else None
    if vertical:
        xc = x1 - 0.05 if (x1 - x0) < 0.5 else 0.5 * (x0 + x1)
        f.box(xc - 0.007, xc + 0.007, y_front + 0.026, y_front + 0.040, z1 - 0.32 if z1 - z0 > 0.5 else z0 + 0.06, z1 - 0.06 if z1 - z0 > 0.5 else z1 - 0.06, pull)
    else:
        xc = 0.5 * (x0 + x1)
        zc = 0.5 * (z0 + z1)
        f.box(xc - 0.11, xc + 0.11, y_front + 0.026, y_front + 0.040, zc - 0.007, zc + 0.007, pull)


def kitchen_run(mb, u, v, z0, face, length=3.6, fridge=True, range_x=1.6, sink_x=2.7, dw=True, uppers=True) -> None:
    """Base run along a wall (wall at local y=-0.32), starting at local x=0.  Fridge occupies the first 0.84 m."""
    f = LF(mb, u, v, z0, face)
    x = 0.0
    if fridge:
        f.box(0.02, 0.82, -0.30, 0.42, 0.016, 1.76, "stainless_brushed")
        f.box(0.03, 0.81, 0.415, 0.432, 1.10, 1.74, "stainless_satin")
        f.box(0.03, 0.81, 0.415, 0.432, 0.04, 1.08, "stainless_satin")
        for zz in ((1.18, 1.60), (0.62, 1.02)):
            f.box(0.06, 0.08, 0.44, 0.47, zz[0], zz[1], "stainless_brushed")
        f.box(0.0, 0.84, -0.30, 0.30, 1.80, 2.20, "cab_espresso")
        _shaker_door(f, 0.0, 0.42, 1.80, 2.20, 0.30, vertical=False)
        _shaker_door(f, 0.42, 0.84, 1.80, 2.20, 0.30, vertical=False)
        x = 0.86
    f.box(x + 0.02, length - 0.02, -0.30, 0.50, 0.016, 0.10, "timber_espresso")  # recessed toe kick
    f.box(x, length, -0.30, 0.56, 0.09, 0.885, "cab_espresso")
    for a, b, c, d in ((x - 0.01, sink_x - 0.40, -0.32, 0.62), (sink_x + 0.40, length + 0.02, -0.32, 0.62),
                       (sink_x - 0.392, sink_x + 0.392, -0.32, -0.12), (sink_x - 0.392, sink_x + 0.392, 0.42, 0.62)):
        f.box(a, b, c, d, 0.895, 0.925, "quartz_counter")
    f.box(x, length, -0.32, -0.31, 0.932, 1.02, "quartz_counter")  # 90 mm splash
    k = x
    while k < length - 0.25:
        w = min(0.60, length - k)
        if abs(k + 0.38 - range_x) < 0.30:
            # slide-in range: stainless body, black glass top, oven window, knobs
            f.box(k + 0.01, k + 0.75, -0.28, 0.66, 0.03, 0.915, "stainless_brushed")
            f.box(k + 0.02, k + 0.74, -0.26, 0.60, 0.918, 0.935, "charcoal_metal")
            f.box(k + 0.12, k + 0.64, 0.655, 0.672, 0.30, 0.66, "glass_frosted")
            f.box(k + 0.06, k + 0.70, 0.652, 0.70, 0.72, 0.74, "stainless_brushed")
            for kk in range(4):
                f.cyl(k + 0.14 + kk * 0.16, 0.676, 0.82, 0.86, 0.02, 0.02, "charcoal_metal", 10)
            if uppers:
                f.box(k + 0.01, k + 0.75, -0.30, 0.10, 1.55, 1.95, "stainless_brushed")  # OTR microwave
                f.box(k + 0.06, k + 0.55, 0.095, 0.112, 1.62, 1.88, "charcoal_metal")
                f.box(k + 0.004, k + 0.756, -0.30, 0.04, 1.98, 2.20, "cab_espresso")
            k += 0.76
            continue
        if dw and abs(k + 0.30 - sink_x - 0.66) < 0.31:
            f.box(k + 0.005, k + 0.595, 0.566, 0.578, 0.12, 0.88, "stainless_brushed")
            f.box(k + 0.05, k + 0.55, 0.574, 0.60, 0.80, 0.82, "stainless_satin")
            k += 0.60
            continue
        _shaker_door(f, k, k + w, 0.68, 0.885, 0.56, vertical=False)
        _shaker_door(f, k, k + 0.5 * w, 0.10, 0.67, 0.56)
        _shaker_door(f, k + 0.5 * w, k + w, 0.10, 0.67, 0.56)
        if uppers and k < length - 0.5:
            f.box(k + 0.004, k + w - 0.004, -0.30, 0.04, 1.45, 2.20, "cab_espresso")
            f.box(k + 0.012, k + w - 0.012, -0.29, 0.03, 1.43, 1.452, "oak_warm")  # light under-rim strip (Evergreen 22)
            _shaker_door(f, k, k + 0.5 * w, 1.46, 2.19, 0.04)
            _shaker_door(f, k + 0.5 * w, k + w, 1.46, 2.19, 0.04)
        k += w
    # undermount stainless sink + gooseneck faucet
    f.box(sink_x - 0.38, sink_x + 0.38, -0.10, 0.40, 0.70, 0.88, "stainless_brushed")
    f.cyl(sink_x, -0.20, 0.92, 1.30, 0.016, 0.016, "chrome_metal", 10)
    f.box(sink_x - 0.012, sink_x + 0.012, -0.20, 0.02, 1.27, 1.30, "chrome_metal")


def track_sofa(mb, u, v, z0, face, length=2.10, mat="fabric_grey", pillow="fabric_mustard") -> None:
    """Grey track-arm sofa (Evergreen 08/18): tapered walnut legs, boxy cushions, flat arms, mustard pillow."""
    f = LF(mb, u, v, z0, face)
    hl = 0.5 * length
    for x in (-hl + 0.08, hl - 0.08):
        for y in (-0.36, 0.38):
            f.cyl(x, y, 0.016, 0.14, 0.018, 0.026, "walnut_furn", 8)
    f.box(-hl + 0.16, hl - 0.16, -0.40, 0.42, 0.13, 0.36, mat)
    f.box(-hl + 0.17, hl - 0.17, -0.46, -0.22, 0.33, 0.82, mat)
    n = 2 if length < 2.3 else 3
    cw = (length - 0.36 - 0.01 * (n - 1)) / n
    for k in range(n):
        a = -hl + 0.18 + k * (cw + 0.01)
        f.box(a + 0.012, a + cw - 0.012, -0.24, 0.45, 0.34, 0.50, mat)
        f.prism_yz([(-0.25, 0.48), (-0.06, 0.49), (-0.12, 0.80), (-0.28, 0.79)], a + 0.022, a + cw - 0.022, mat)
    for s in (-1, 1):
        x0, x1 = (hl - 0.18, hl) if s > 0 else (-hl, -hl + 0.18)
        f.box(x0, x1, -0.47, 0.46, 0.12, 0.64, mat)
    if pillow:
        f.prism_yz([(-0.22, 0.49), (-0.08, 0.51), (-0.12, 0.76), (-0.27, 0.74)], hl - 0.60, hl - 0.24, pillow)


def accent_chair(mb, u, v, z0, face, mat="fabric_mustard") -> None:
    """Mustard mid-century bucket lounge chair on splayed walnut legs (Evergreen 04/07/08)."""
    f = LF(mb, u, v, z0, face)
    for x in (-0.25, 0.25):
        for y in (-0.22, 0.24):
            f.cyl(x, y, 0.016, 0.24, 0.012, 0.02, "walnut_furn", 8)
    f.box(-0.34, 0.34, -0.30, 0.36, 0.24, 0.30, "walnut_furn")
    f.box(-0.31, 0.31, -0.22, 0.40, 0.29, 0.45, mat)
    shell = [(-0.40, 0.27), (-0.18, 0.27), (-0.22, 0.72), (-0.30, 0.82), (-0.44, 0.78)]
    f.prism_yz(shell, -0.36, 0.36, mat)
    for x0, x1 in ((0.30, 0.40), (-0.40, -0.30)):
        f.prism_yz([(-0.42, 0.26), (0.36, 0.26), (0.38, 0.52), (0.20, 0.58), (-0.30, 0.74), (-0.44, 0.70)], x0, x1, mat)


def coffee_table(mb, u, v, z0, face, lx=1.10, ly=0.55) -> None:
    f = LF(mb, u, v, z0, face)
    for x in (-0.5 * lx + 0.10, 0.5 * lx - 0.10):
        for y in (-0.5 * ly + 0.08, 0.5 * ly - 0.08):
            f.cyl(x, y, 0.016, 0.36, 0.012, 0.022, "walnut_furn", 8)
    f.box(-0.5 * lx, 0.5 * lx, -0.5 * ly, 0.5 * ly, 0.36, 0.42, "walnut_furn")
    f.box(-0.5 * lx + 0.12, 0.5 * lx - 0.12, -0.5 * ly + 0.10, 0.5 * ly - 0.10, 0.15, 0.17, "walnut_furn")


def tv_console(mb, u, v, z0, face, width=1.50, tv=1.25) -> None:
    """Walnut mid-century console on splayed legs + flat TV (wall at local -y)."""
    f = LF(mb, u, v, z0, face)
    hw = 0.5 * width
    for x in (-hw + 0.06, hw - 0.06):
        for y in (-0.14, 0.14):
            f.cyl(x, y, 0.016, 0.30, 0.012, 0.02, "walnut_furn", 8)
    f.box(-hw, hw, -0.20, 0.20, 0.30, 0.66, "walnut_furn")
    for k in range(2):
        a = -hw + 0.04 + k * (width - 0.08) / 2
        f.box(a + 0.006, a + (width - 0.08) / 2 - 0.006, 0.194, 0.212, 0.34, 0.62, "walnut_dark")
        f.box(a + 0.20, a + 0.32, 0.206, 0.226, 0.56, 0.58, "brass_metal")
    hw2 = 0.5 * tv
    f.box(-0.12, 0.12, -0.12, 0.04, 0.665, 0.69, "charcoal_metal")
    f.box(-0.03, 0.03, -0.06, -0.02, 0.69, 0.80, "charcoal_metal")
    f.box(-hw2, hw2, -0.08, -0.04, 0.78, 0.78 + 0.5625 * tv, "charcoal_metal")
    f.box(-hw2 + 0.012, hw2 - 0.012, -0.046, -0.032, 0.792, 0.768 + 0.5625 * tv, "laptop_screen")


def dresser(mb, u, v, z0, face, width=1.20, height=0.82) -> None:
    """Walnut mid-century 6-drawer dresser with brass pulls (Evergreen 09)."""
    f = LF(mb, u, v, z0, face)
    hw = 0.5 * width
    for x in (-hw + 0.06, hw - 0.06):
        for y in (-0.16, 0.16):
            f.cyl(x, y, 0.016, 0.20, 0.012, 0.022, "walnut_furn", 8)
    f.box(-hw, hw, -0.23, 0.23, 0.20, height, "walnut_furn")
    rows = 3
    hrow = (height - 0.24) / rows
    for c in range(2):
        for r in range(rows):
            x0 = -hw + 0.02 + c * (width - 0.04) / 2
            x1 = x0 + (width - 0.04) / 2
            z0d = 0.22 + r * hrow
            f.box(x0 + 0.005, x1 - 0.005, 0.22, 0.242, z0d + 0.006, z0d + hrow - 0.006, "walnut_dark")
            f.box(0.5 * (x0 + x1) - 0.07, 0.5 * (x0 + x1) + 0.07, 0.236, 0.256, z0d + 0.5 * hrow - 0.008, z0d + 0.5 * hrow + 0.008, "brass_metal")


def tub_bath(mb, u0, u1, v0, v1, z0, tub_wall="u1") -> None:
    """Revive bathroom (Evergreen 03/15): 1.52 m tub-shower + subway-tile surround on the u1 end (tub spans v), curtain,
    toilet, espresso vanity with white top + undermount basin + large mirror.  Room expects u1-u0 >= 2.1, v1-v0 >= 1.55."""
    lv = v1 - v0
    tub_u0 = u1 - 0.78
    mb.add_box_uv(tub_u0 + 0.06, u1 - 0.06, v0 + 0.06, v1 - 0.06, z0 + 0.03, z0 + 0.14, "porcelain_white")
    mb.add_box_uv(tub_u0, tub_u0 + 0.08, v0 + 0.008, v1 - 0.008, z0 + 0.016, z0 + 0.50, "porcelain_white")
    mb.add_box_uv(u1 - 0.068, u1 - 0.008, v0 + 0.008, v1 - 0.008, z0 + 0.016, z0 + 0.50, "porcelain_white")
    for a, b in ((v0 + 0.012, v0 + 0.08), (v1 - 0.08, v1 - 0.012)):
        mb.add_box_uv(tub_u0 + 0.07, u1 - 0.058, a, b, z0 + 0.016, z0 + 0.494, "porcelain_white")
    for a, b in ((v0 + 0.006, v0 + 0.016), (v1 - 0.016, v1 - 0.006)):
        mb.add_box_uv(tub_u0 + 0.02, u1 - 0.02, a, b, z0 + 0.52, z0 + 2.05, "subway_tile")
    mb.add_box_uv(u1 - 0.016, u1 - 0.006, v0 + 0.03, v1 - 0.03, z0 + 0.52, z0 + 2.05, "subway_tile")
    mb.add_cyl_uv(u1 - 0.07, v0 + 0.5 * lv, z0 + 1.85, z0 + 1.93, 0.04, 0.06, "chrome_metal", segs=12)
    mb.add_box_uv(tub_u0 - 0.02, tub_u0 + 0.0, v0 + 0.02, v1 - 0.02, z0 + 1.98, z0 + 2.00, "chrome_metal")
    mb.add_box_uv(tub_u0 + 0.01, tub_u0 + 0.025, v0 + 0.04, v0 + 0.55, z0 + 0.62, z0 + 1.96, "bed_white")  # shower curtain (open)
    # toilet beside the tub
    tv = v0 + 0.42
    toilet_simple(mb, tub_u0 - 0.45, v0, z0, "+v")
    # vanity (espresso carcass, white top, undermount basin, faucet) on the u0 end + mirror
    mb.add_box_uv(u0 + 0.008, u0 + 0.56, v0 + 0.03, v1 - 0.03, z0 + 0.10, z0 + 0.84, "cab_espresso")
    mb.add_box_uv(u0 + 0.012, u0 + 0.52, v0 + 0.05, v1 - 0.05, z0 + 0.016, z0 + 0.11, "timber_espresso")
    mb.add_box_uv(u0 + 0.008, u0 + 0.60, v0 + 0.012, v1 - 0.012, z0 + 0.85, z0 + 0.88, "quartz_counter")
    mb.add_box_uv(u0 + 0.552, u0 + 0.576, v0 + 0.06, v0 + 0.5 * lv - 0.01, z0 + 0.14, z0 + 0.80, "cab_espresso")
    mb.add_box_uv(u0 + 0.552, u0 + 0.576, v0 + 0.5 * lv + 0.01, v1 - 0.06, z0 + 0.14, z0 + 0.80, "cab_espresso")
    for vv in (v0 + 0.5 * lv - 0.08, v0 + 0.5 * lv + 0.08):
        mb.add_box_uv(u0 + 0.572, u0 + 0.595, vv - 0.006, vv + 0.006, z0 + 0.56, z0 + 0.74, "stainless_brushed")
    mb.add_cyl_uv(u0 + 0.12, v0 + 0.5 * lv, z0 + 0.885, z0 + 1.10, 0.015, 0.015, "chrome_metal", segs=10)
    mb.add_box_uv(u0 + 0.012, u0 + 0.022, v0 + 0.06, v1 - 0.06, z0 + 1.00, z0 + 2.00, "mirror_glass")
    mb.add_box_uv(u0 + 0.10, u0 + 0.20, v1 - 0.30, v1 - 0.20, z0 + 2.10, z0 + 2.16, "brass_metal")


def toilet_simple(mb, u, v, z0, face) -> None:
    f = LF(mb, u, v, z0, face)
    f.box(-0.20, 0.20, 0.03, 0.21, 0.40, 0.76, "porcelain_white")
    f.box(-0.215, 0.215, 0.02, 0.225, 0.768, 0.80, "porcelain_white")
    f.cyl(0.0, 0.40, 0.016, 0.36, 0.12, 0.16, "porcelain_white", 18)
    f.prism_yz([(0.21, 0.35), (0.62, 0.35), (0.63, 0.42), (0.21, 0.42)], -0.19, 0.19, "porcelain_white")
    f.prism_yz([(0.22, 0.428), (0.64, 0.428), (0.65, 0.448), (0.22, 0.448)], -0.20, 0.20, "porcelain_white")


def stacked_wd(mb, u, v, z0, face) -> None:
    """Stacked front-load washer + dryer (Evergreen 21)."""
    f = LF(mb, u, v, z0, face)
    for z in (0.016, 0.88):
        f.box(-0.30, 0.30, -0.30, 0.32, z, z + 0.85, "porcelain_white")
        f.box(-0.28, 0.28, 0.324, 0.334, z + 0.70, z + 0.82, "paint_grey")
        f.prism_xz([(0.21 * math.cos(2 * math.pi * k / 20), z + 0.38 + 0.21 * math.sin(2 * math.pi * k / 20)) for k in range(20)], 0.322, 0.345, "chrome_metal")
        f.prism_xz([(0.16 * math.cos(2 * math.pi * k / 20), z + 0.38 + 0.16 * math.sin(2 * math.pi * k / 20)) for k in range(20)], 0.336, 0.352, "glass_frosted")


def minisplit(mb, u, v, z, face) -> None:
    f = LF(mb, u, v, z, face)
    f.box(-0.40, 0.40, 0.008, 0.22, 0.0, 0.29, "porcelain_white")
    f.box(-0.36, 0.36, 0.22, 0.226, 0.03, 0.08, "paint_grey")


def round_table(mb, u, v, z0, chairs=2, top="paint_grey") -> None:
    """Round grey-top dining table with black base + grey upholstered chairs (Evergreen 17/23)."""
    mb.add_cyl_uv(u, v, z0 + 0.016, z0 + 0.03, 0.24, 0.24, "charcoal_metal", segs=20)
    mb.add_cyl_uv(u, v, z0 + 0.03, z0 + 0.72, 0.03, 0.03, "charcoal_metal", segs=10)
    mb.add_cyl_uv(u, v, z0 + 0.725, z0 + 0.755, 0.45, 0.45, top, segs=28)
    for k in range(chairs):
        a = 2 * math.pi * k / chairs + 0.6
        cu, cv = u + 0.62 * math.cos(a), v + 0.62 * math.sin(a)
        yaw = math.degrees(a) + 180
        r = math.radians(yaw)
        for s1 in (-1, 1):
            for s2 in (-1, 1):
                mb.add_cyl_uv(cu + 0.18 * (s1 * math.cos(r) - s2 * math.sin(r)), cv + 0.18 * (s1 * math.sin(r) + s2 * math.cos(r)), z0 + 0.016, z0 + 0.44, 0.011, 0.011, "charcoal_metal", segs=6)
        mb.add_box_rot_uv(cu, cv, z0 + 0.44, z0 + 0.50, 0.46, 0.46, yaw, "fabric_grey")
        mb.add_box_rot_uv(cu - 0.22 * math.cos(r), cv - 0.22 * math.sin(r), z0 + 0.52, z0 + 0.86, 0.06, 0.44, yaw, "fabric_grey")


def study_table(mb, u, v, z0, face, lx=1.50, ly=0.60, chairs=2) -> None:
    """White laminate study table on black legs + black stacking chairs (Evergreen 05)."""
    from ato_furn_lib import mesh_chair
    f = LF(mb, u, v, z0, face)
    for x in (-0.5 * lx + 0.05, 0.5 * lx - 0.05):
        f.box(x - 0.02, x + 0.02, -0.5 * ly + 0.05, 0.5 * ly - 0.05, 0.016, 0.72, "charcoal_metal")
    f.box(-0.5 * lx + 0.08, 0.5 * lx - 0.08, -0.5 * ly + 0.10, -0.5 * ly + 0.13, 0.55, 0.70, "charcoal_metal")
    f.box(-0.5 * lx, 0.5 * lx, -0.5 * ly, 0.5 * ly, 0.725, 0.755, "table_white")
    for k in range(chairs):
        x = -0.5 * lx + (k + 0.5) * lx / chairs
        cu, cv = f.p(x, 0.5 * ly + 0.22)
        mesh_chair(mb, cu, cv, z0, f.yaw(0, -1))


def mailboxes(mb, u, v, z0, face, width=2.4) -> None:
    f = LF(mb, u, v, z0, face)
    f.box(-0.5 * width, 0.5 * width, -0.20, 0.0, 0.40, 1.90, "alum_dark")
    cols, rows = int(width / 0.30), 5
    for c in range(cols):
        for r in range(rows):
            x0 = -0.5 * width + 0.02 + c * (width - 0.04) / cols
            z = 0.45 + r * 0.29
            f.box(x0 + 0.006, x0 + (width - 0.04) / cols - 0.006, -0.004, 0.010, z + 0.006, z + 0.28, "stainless_satin")
            f.box(x0 + 0.03, x0 + 0.06, 0.010, 0.020, z + 0.20, z + 0.24, "brass_metal")


def elevator_door(mb, u, v, z0, face) -> None:
    f = LF(mb, u, v, z0, face)
    f.box(-0.62, 0.62, 0.008, 0.03, 0.016, 2.30, "stainless_satin")
    f.box(-0.52, -0.005, 0.024, 0.044, 0.024, 2.12, "stainless_brushed")
    f.box(0.005, 0.52, 0.024, 0.044, 0.024, 2.12, "stainless_brushed")
    f.box(0.72, 0.84, 0.008, 0.025, 1.00, 1.24, "stainless_satin")
    f.box(0.76, 0.80, 0.025, 0.035, 1.08, 1.12, "lamp_shade")


def treadmill(mb, u, v, z0, face) -> None:
    f = LF(mb, u, v, z0, face)
    f.box(-0.38, 0.38, -0.95, 0.80, 0.016, 0.20, "charcoal_metal")
    f.box(-0.24, 0.24, -0.90, 0.70, 0.195, 0.215, "rubber_black")
    for x in (-0.36, 0.36):
        f.box(x - 0.03, x + 0.03, -0.92, -0.80, 0.19, 1.25, "charcoal_metal")
    f.box(-0.40, 0.40, -1.00, -0.80, 1.20, 1.45, "charcoal_metal")
    f.box(-0.26, 0.26, -0.805, -0.79, 1.24, 1.42, "laptop_screen")


def exercise_bike(mb, u, v, z0, face) -> None:
    f = LF(mb, u, v, z0, face)
    f.box(-0.28, 0.28, -0.50, -0.42, 0.016, 0.08, "charcoal_metal")
    f.box(-0.28, 0.28, 0.42, 0.50, 0.016, 0.08, "charcoal_metal")
    f.box(-0.04, 0.04, -0.46, 0.46, 0.08, 0.14, "charcoal_metal")
    f.prism_yz([(-0.46 + 0.20 * math.cos(2 * math.pi * k / 16) + 0.20, 0.36 + 0.20 * math.sin(2 * math.pi * k / 16)) for k in range(16)], -0.03, 0.03, "paint_grey")
    f.box(-0.03, 0.03, 0.05, 0.12, 0.13, 0.86, "charcoal_metal")
    f.box(-0.10, 0.10, 0.00, 0.24, 0.85, 0.92, "rubber_black")
    f.box(-0.025, 0.025, -0.40, -0.33, 0.13, 1.10, "charcoal_metal")
    f.box(-0.24, 0.24, -0.44, -0.36, 1.10, 1.14, "charcoal_metal")


def weight_bench(mb, u, v, z0, face) -> None:
    f = LF(mb, u, v, z0, face)
    for y in (-0.55, 0.55):
        f.box(-0.20, 0.20, y - 0.03, y + 0.03, 0.016, 0.06, "charcoal_metal")
        f.box(-0.03, 0.03, y - 0.03, y + 0.03, 0.05, 0.40, "charcoal_metal")
    f.box(-0.14, 0.14, -0.62, 0.62, 0.395, 0.47, "rubber_black")
    # dumbbell rack behind
    f.box(-0.80, 0.80, -1.10, -0.85, 0.016, 0.06, "charcoal_metal")
    for x in (-0.75, 0.75):
        f.box(x - 0.03, x + 0.03, -1.0, -0.94, 0.05, 0.80, "charcoal_metal")
    for z in (0.40, 0.75):
        f.box(-0.78, 0.78, -1.06, -0.88, z, z + 0.03, "charcoal_metal")
        for k in range(6):
            x = -0.62 + k * 0.25
            f.rod_y(-1.04, -0.90, x, z + 0.10, 0.06, "rubber_black")
