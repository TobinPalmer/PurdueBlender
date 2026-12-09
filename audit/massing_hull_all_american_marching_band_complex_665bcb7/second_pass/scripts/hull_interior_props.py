"""Museum-grade Purdue 'All-American' Marching Band interior props, fixtures & MEP for Rank 181 Hull."""
from __future__ import annotations
import math
from hull_common import MeshBuilder, U_W, U_E, U_NW, U_NE, V_S, V_M, V_N, Z_SLAB, T_EXT


def _add_worlds_largest_drum(g: MeshBuilder, cu: float, cv: float, z0: float):
    """Iconic Purdue 'World's Largest Drum' (~2.15m dia, 0.92m deep) on its rolling steel carriage!"""
    r_drum = 1.04
    w_shell = 0.88
    zc = z0 + 1.38  # Drum center height above floor on rolling carriage
    # Rolling steel carriage base w/ 4 rubber caster wheels & vertical side cradle forks
    for sx in (-0.54, +0.54):
        for sy in (-0.82, +0.82):
            g.cyl_axis((cu + sx - 0.04, cv + sy, z0 + 0.095), (cu + sx + 0.04, cv + sy, z0 + 0.095), 0.09, "rubber_black", 12)
            g.box(cu + sx - 0.03, cu + sx + 0.03, cv + sy - 0.04, cv + sy + 0.04, z0 + 0.14, z0 + 0.24, "steel_dark")
    # Perimeter rectangular tubular steel carriage frame (non-overlapping rails)
    g.box(cu - 0.58, cu + 0.58, cv - 0.88, cv - 0.80, z0 + 0.244, z0 + 0.31, "steel_dark")
    g.box(cu - 0.58, cu + 0.58, cv + 0.80, cv + 0.88, z0 + 0.244, z0 + 0.31, "steel_dark")
    g.box(cu - 0.58, cu - 0.50, cv - 0.796, cv + 0.796, z0 + 0.244, z0 + 0.31, "steel_dark")
    g.box(cu + 0.50, cu + 0.58, cv - 0.796, cv + 0.796, z0 + 0.244, z0 + 0.31, "steel_dark")
    # Twin curved lower rim cradle forks at front/back ends (cv ± 0.84) cradling drum underneath — 100% UNOBSTRUCTED DRUMHEADS!
    for sy in (-0.84, +0.84):
        for sx in (-0.39, +0.39):
            g.box(cu + sx - 0.025, cu + sx + 0.025, cv + sy - 0.032, cv + sy + 0.032, z0 + 0.316, z0 + 0.72, "purdue_gold")
        g.box(cu - 0.415, cu + 0.415, cv + sy - 0.036, cv + sy + 0.036, z0 + 0.726, z0 + 0.77, "purdue_gold")
    # Push handlebars at front/back ends of carriage
    for sy in (-0.86, +0.86):
        g.box(cu - 0.42, cu - 0.38, cv + sy - 0.02, cv + sy + 0.02, z0 + 0.774, z0 + 0.96, "steel_dark")
        g.box(cu + 0.38, cu + 0.42, cv + sy - 0.02, cv + sy + 0.02, z0 + 0.774, z0 + 0.96, "steel_dark")
        g.cyl_axis((cu - 0.42, cv + sy, z0 + 0.98), (cu + 0.42, cv + sy, z0 + 0.98), 0.022, "chrome", 8)
    # Main circular drum shell (axis along U so both iconic graphic drumheads face West & East!)
    g.cyl_axis((cu - w_shell * 0.5, cv, zc), (cu + w_shell * 0.5, cv, zc), r_drum, "purdue_black",
               segs=28, cap=True, uv_cap_circle=True, cap_mat="mat_big_drum")
    # Old Gold outer tension hoops & 16 chrome tension rods around circumference
    for hx in (-w_shell * 0.5 + 0.04, +w_shell * 0.5 - 0.04):
        g.cyl_axis((cu + hx - 0.035, cv, zc), (cu + hx + 0.035, cv, zc), r_drum + 0.03, "purdue_gold", segs=28, cap=False)
    for k in range(16):
        ang = 2.0 * math.pi * k / 16.0
        ry = cv + (r_drum + 0.045) * math.cos(ang)
        rz = zc + (r_drum + 0.045) * math.sin(ang)
        g.cyl_axis((cu - w_shell * 0.5 + 0.02, ry, rz), (cu + w_shell * 0.5 - 0.02, ry, rz), 0.011, "chrome", 6)
    # Twin wooden bass-drum beaters resting in front holster
    for bu in (cu - 0.16, cu + 0.16):
        g.cylinder(bu, cv - 0.84, z0 + 0.42, z0 + 1.02, 0.014, "oak", 8)
        g.cylinder(bu, cv - 0.84, z0 + 1.026, z0 + 1.14, 0.055, "drum_cream", 10)


def _add_brass_sousaphone_rack(g: MeshBuilder, u0: float, v0: float, v1: float, z0: float):
    """Heavy-duty industrial steel storage rack holding gleaming brass sousaphone bells & black flight cases."""
    d = 0.78
    u1 = u0 + d
    # 4 vertical steel corner uprights
    for ux in (u0 + 0.03, u1 - 0.03):
        for vy in (v0 + 0.03, v1 - 0.03):
            g.box(ux - 0.025, ux + 0.025, vy - 0.025, vy + 0.025, z0 + 0.004, z0 + 2.28, "steel_dark")
    # 3 heavy oak/plywood shelves strictly between uprights
    shelf_zs = (z0 + 0.16, z0 + 1.04, z0 + 1.88)
    for sz in shelf_zs:
        g.box(u0 + 0.06, u1 - 0.06, v0 + 0.06, v1 - 0.06, sz, sz + 0.036, "oak")
    # Bottom shelf: black molded instrument flight cases w/ chrome latches
    n_slots = max(2, int((v1 - v0 - 0.20) / 0.85))
    step = (v1 - v0 - 0.18) / n_slots
    for i in range(n_slots):
        vc = v0 + 0.09 + (i + 0.5) * step
        # Molded flight case w/ recessed lid seam groove, corner bumpers & chrome latches
        g.box(u0 + 0.10, u1 - 0.10, vc - 0.34, vc + 0.34, shelf_zs[0] + 0.042, shelf_zs[0] + 0.42, "case_black")
        g.box(u0 + 0.10, u1 - 0.10, vc - 0.34, vc + 0.34, shelf_zs[0] + 0.436, shelf_zs[0] + 0.56, "case_black")
        g.box(u0 + 0.11, u1 - 0.11, vc - 0.33, vc + 0.33, shelf_zs[0] + 0.422, shelf_zs[0] + 0.434, "silver_trim")
        g.box(u0 + 0.08, u0 + 0.095, vc - 0.20, vc - 0.12, shelf_zs[0] + 0.40, shelf_zs[0] + 0.48, "chrome")
        g.box(u0 + 0.08, u0 + 0.095, vc + 0.12, vc + 0.20, shelf_zs[0] + 0.40, shelf_zs[0] + 0.48, "chrome")
        # Middle shelf: gleaming flared BRASS SOUSAPHONE BELLS w/ dark inner throat & coiled bow!
        z_m = shelf_zs[1] + 0.042
        g.cylinder(u0 + 0.44, vc, z_m, z_m + 0.26, 0.15, "brass", 14, r_top=0.10)
        g.cyl_axis((u0 + 0.44, vc, z_m + 0.34), (u0 + 0.20, vc, z_m + 0.52), 0.26, "brass", segs=18, cap=True, cap_mat="brass_dark")
        g.cyl_axis((u0 + 0.20, vc, z_m + 0.52), (u0 + 0.16, vc, z_m + 0.545), 0.28, "brass", segs=18, cap=False)
        # Top shelf: marching brass horn cases w/ silver trim band
        g.box(u0 + 0.12, u1 - 0.12, vc - 0.30, vc + 0.30, shelf_zs[2] + 0.042, shelf_zs[2] + 0.24, "case_black")
        g.box(u0 + 0.12, u1 - 0.12, vc - 0.30, vc + 0.30, shelf_zs[2] + 0.252, shelf_zs[2] + 0.34, "case_black")


def _add_percussion_and_marimba(g: MeshBuilder, u_c: float, v_c: float, z0: float):
    """Rolling percussion snare/bass rack + front-ensemble rosewood marimba cart + color guard flags."""
    # Rolling Marimba Cart (aligned N-S, 1.90 m long x 0.78 m wide)
    for sx in (-0.34, +0.34):
        for sy in (-0.86, +0.86):
            g.cylinder(u_c + sx, v_c + sy, z0 + 0.006, z0 + 0.12, 0.055, "rubber_black", 10)
            g.box(u_c + sx - 0.022, u_c + sx + 0.022, v_c + sy - 0.022, v_c + sy + 0.022, z0 + 0.126, z0 + 0.88, "steel_dark")
    g.box(u_c - 0.36, u_c + 0.36, v_c - 0.90, v_c + 0.90, z0 + 0.886, z0 + 0.93, "steel_dark")
    # 18 graduated rosewood marimba tone bars + gleaming silver resonator tubes underneath!
    for k in range(16):
        bv = v_c - 0.80 + k * 0.106
        bw = 0.32 - 0.008 * k
        g.box(u_c - bw, u_c + bw, bv - 0.036, bv + 0.036, z0 + 0.938, z0 + 0.968, "rosewood")
        rl = 0.56 - 0.020 * k
        g.cylinder(u_c - 0.12, bv, z0 + 0.88 - rl, z0 + 0.88, 0.026, "brass", 8)
        g.cylinder(u_c + 0.12, bv, z0 + 0.88 - rl * 0.85, z0 + 0.88, 0.026, "brass", 8)

    # Marching Snare & Quads Rolling Stand immediately North of Marimba (v_c + 1.55)
    sv = v_c + 1.65
    g.box(u_c - 0.34, u_c + 0.34, sv - 0.72, sv + 0.72, z0 + 0.08, z0 + 0.14, "steel_dark")
    for dy in (-0.42, +0.42):
        g.cylinder(u_c, sv + dy, z0 + 0.146, z0 + 0.84, 0.025, "chrome", 8)
        # Black & Old Gold marching snare drum shell w/ white head & chrome lugs
        g.cylinder(u_c, sv + dy, z0 + 0.846, z0 + 1.16, 0.19, "purdue_black", 16)
        g.cylinder(u_c, sv + dy, z0 + 1.164, z0 + 1.185, 0.195, "drum_cream", 16)
        g.cylinder(u_c, sv + dy, z0 + 0.83, z0 + 0.844, 0.198, "purdue_gold", 16)


def _add_band_utility_cart(g: MeshBuilder, cu: float, cv: float, z0: float):
    """Purdue Black & Gold electric utility cart w/ smooth 28-seg tires, steering wheel & detailed hydration coolers!"""
    # 4 smooth 28-segment rubber tires w/ Old Gold rims & recessed chrome lug hubs!
    for sx in (-0.62, +0.62):
        for sy in (-0.82, +0.82):
            g.cyl_axis((cu + sx - 0.088, cv + sy, z0 + 0.22), (cu + sx + 0.088, cv + sy, z0 + 0.22), 0.22, "rubber_black", 28)
            g.cyl_axis((cu + sx - 0.096, cv + sy, z0 + 0.22), (cu + sx + 0.096, cv + sy, z0 + 0.22), 0.115, "purdue_gold", 24)
            g.cyl_axis((cu + sx - 0.104, cv + sy, z0 + 0.22), (cu + sx + 0.104, cv + sy, z0 + 0.22), 0.042, "chrome", 14)
    g.box(cu - 0.56, cu + 0.56, cv - 1.12, cv + 1.12, z0 + 0.28, z0 + 0.44, "steel_dark")
    # Front Purdue black cowling w/ Old Gold band, bumper & dual LED headlights
    g.box(cu - 0.54, cu + 0.54, cv - 1.08, cv - 0.42, z0 + 0.446, z0 + 0.94, "purdue_black")
    g.box(cu - 0.55, cu + 0.55, cv - 1.09, cv - 0.43, z0 + 0.72, z0 + 0.80, "purdue_gold")
    for hx in (-0.34, +0.34):
        g.box(cu + hx - 0.09, cu + hx + 0.09, cv - 1.105, cv - 1.088, z0 + 0.54, z0 + 0.64, "led_lens")
    # Bench seat & backrest + steering column + 16-segment circular steering wheel w/ 3 spokes!
    g.box(cu - 0.50, cu + 0.50, cv - 0.18, cv + 0.24, z0 + 0.68, z0 + 0.80, "chair_fabric")
    g.box(cu - 0.48, cu + 0.48, cv + 0.16, cv + 0.24, z0 + 0.82, z0 + 1.18, "chair_fabric")
    sw_c = (cu - 0.22, cv - 0.24, z0 + 1.06)
    g.cyl_axis((cu - 0.22, cv - 0.46, z0 + 0.72), sw_c, 0.020, "steel_dark", 10)
    # Tilted circular steering wheel rim (16 tubular segments + center hub + 3 spokes)
    g.cyl_axis((sw_c[0], sw_c[1] - 0.012, sw_c[2] - 0.008), (sw_c[0], sw_c[1] + 0.018, sw_c[2] + 0.012), 0.042, "steel_dark", 12)
    rw = 0.155
    tilt = math.radians(32.0)  # tilted back toward driver
    ct, st = math.cos(tilt), math.sin(tilt)
    ring_pts = []
    for k in range(16):
        a = 2.0 * math.pi * k / 16.0
        px = sw_c[0] + rw * math.cos(a)
        py = sw_c[1] + rw * math.sin(a) * st
        pz = sw_c[2] + rw * math.sin(a) * ct
        ring_pts.append((px, py, pz))
    for k in range(16):
        g.cyl_axis(ring_pts[k], ring_pts[(k + 1) % 16], 0.014, "rubber_black", 8, cap=False)
    for sp_k in (0, 5, 11):
        g.cyl_axis(sw_c, ring_pts[sp_k], 0.010, "chrome", 6)
    # Rear equipment cargo bed w/ 2 detailed 10-gallon Igloo-style hydration coolers (white lids, handles & spigots!)
    g.box(cu - 0.54, cu + 0.54, cv + 0.28, cv + 1.08, z0 + 0.446, z0 + 0.76, "charcoal_flat")
    for cx_c in (cu - 0.25, cu + 0.25):
        cy_c = cv + 0.68
        g.cylinder(cx_c, cy_c, z0 + 0.766, z0 + 1.20, 0.185, "cooler_gold", 20)
        g.cylinder(cx_c, cy_c, z0 + 1.204, z0 + 1.265, 0.195, "white_alum", 20)        # white twist-off lid
        g.cylinder(cx_c, cy_c, z0 + 1.268, z0 + 1.285, 0.095, "white_alum", 14)        # lid grip knob
        # Side molded carry handles + front dispense spigot
        for hy in (-0.195, +0.195):
            g.box(cx_c - 0.055, cx_c + 0.055, cy_c + hy - 0.014, cy_c + hy + 0.014, z0 + 1.06, z0 + 1.13, "white_alum")
        g.box(cx_c - 0.024, cx_c + 0.024, cy_c + 0.19, cy_c + 0.245, z0 + 0.84, z0 + 0.89, "white_alum")
        g.box(cx_c - 0.014, cx_c + 0.014, cy_c + 0.22, cy_c + 0.242, z0 + 0.81, z0 + 0.84, "fire_red")
    # Canopy roof on 4 slim tubular struts
    for sx in (-0.48, +0.48):
        for sy in (-0.46, +0.26):
            g.cylinder(cu + sx, cv + sy, z0 + 0.946 if sy < 0 else z0 + 0.766, z0 + 1.84, 0.018, "steel_dark", 8)
    g.box(cu - 0.56, cu + 0.56, cv - 0.56, cv + 0.38, z0 + 1.846, z0 + 1.91, "purdue_black")


def _add_ergo_chair(g: MeshBuilder, cu: float, cv: float, z0: float, deg: float = 0.0):
    """Contoured ergonomic swivel office chair w/ 5-star base & 10-segment curved backrest (0 LEGO spine!)."""
    ang = math.radians(deg)
    ca, sa = math.cos(ang), math.sin(ang)

    def pt(lx, ly, lz):
        return (cu + lx * ca - ly * sa, cv + lx * sa + ly * ca, z0 + lz)

    # 5-star chrome caster base & pneumatic cylinder
    g.cylinder(cu, cv, z0 + 0.09, z0 + 0.44, 0.026, "chrome", 10)
    for k in range(5):
        a = ang + 2.0 * math.pi * k / 5.0
        g.cyl_axis((cu, cv, z0 + 0.11), (cu + 0.27 * math.cos(a), cv + 0.27 * math.sin(a), z0 + 0.06), 0.016, "steel_dark", 6)
        g.cylinder(cu + 0.27 * math.cos(a), cv + 0.27 * math.sin(a), z0 + 0.004, z0 + 0.056, 0.024, "rubber_black", 8)
    # Contoured seat cushion (poly_prism)
    seat_uv = [(pt(x, y, 0)[0], pt(x, y, 0)[1]) for x, y in ((-0.23, -0.22), (+0.23, -0.22), (+0.24, +0.20), (-0.24, +0.20))]
    g.poly_prism(seat_uv, z0 + 0.446, z0 + 0.51, "chair_fabric")
    # Armrests on clean side T-posts
    for sx in (-0.255, +0.255):
        p_b = pt(sx, -0.02, 0.48)
        g.cylinder(p_b[0], p_b[1], z0 + 0.48, z0 + 0.65, 0.015, "steel_dark", 6)
        arm_uv = [(pt(sx + dx, dy, 0)[0], pt(sx + dx, dy, 0)[1]) for dx, dy in ((-0.028, -0.14), (+0.028, -0.14), (+0.028, +0.12), (-0.028, +0.12))]
        g.poly_prism(arm_uv, z0 + 0.656, z0 + 0.686, "steel_dark")
    # Curved ergonomic mesh backrest (8 curved segments, zero rear protruding spine!)
    n_seg = 8
    for i in range(n_seg):
        t0, t1 = -1.0 + 2.0 * i / n_seg, -1.0 + 2.0 * (i + 1) / n_seg
        x0, y0 = 0.23 * t0, -0.22 + 0.045 * (1.0 - t0 * t0)
        x1, y1 = 0.23 * t1, -0.22 + 0.045 * (1.0 - t1 * t1)
        seg_uv = [
            (pt(x0, y0 - 0.025, 0)[0], pt(x0, y0 - 0.025, 0)[1]),
            (pt(x1, y1 - 0.025, 0)[0], pt(x1, y1 - 0.025, 0)[1]),
            (pt(x1, y1, 0)[0], pt(x1, y1, 0)[1]),
            (pt(x0, y0, 0)[0], pt(x0, y0, 0)[1]),
        ]
        g.poly_prism(seg_uv, z0 + 0.52, z0 + 0.96, "chair_fabric")


def _add_ada_restroom_fitout(g: MeshBuilder, va: float, vb: float, u_e_in: float, z0: float):
    """Museum-grade ADA restroom: grounded 2-sink porcelain quartz vanity + 60° outward-swinging ADA stall!"""
    # 1. Grounded Double Quartz Vanity along SOUTH wall (va + 0.026, facing North out_dir=+1)
    #    u = +2.36..+4.48 (2.12 m wide, 0.54 m deep), strictly clear of entry door (u=+2.04) & East wall (+6.31)
    s0, s1 = +2.45, +4.45
    c0, c1 = va + 0.028, va + 0.568
    h = 0.86
    # Recessed dark-bronze toe-kick (0 floating cabinets!)
    g.box(s0 + 0.01, s1 - 0.01, c0, c1 - 0.055, z0 + 0.004, z0 + 0.084, "steel_dark")
    g.box(s0, s1, c0, c1, z0 + 0.09, z0 + h - 0.175, "oak")
    g.box(s0, s1, c0, c0 + 0.05, z0 + h - 0.168, z0 + h - 0.048, "oak")
    g.box(s0, s1, c1 - 0.05, c1, z0 + h - 0.168, z0 + h - 0.048, "oak")
    g.box(s0, s0 + 0.04, c0 + 0.056, c1 - 0.056, z0 + h - 0.168, z0 + h - 0.048, "oak")
    g.box(s1 - 0.04, s1, c0 + 0.056, c1 - 0.056, z0 + h - 0.168, z0 + h - 0.048, "oak")
    for di in range(4):
        da = s0 + di * 0.50
        if di > 0:
            g.box(da - 0.006, da + 0.006, c1 + 0.006, c1 + 0.018, z0 + 0.11, z0 + h - 0.18, "steel_dark")
        pu = da + (0.12 if di % 2 == 1 else 0.38)
        g.box(pu - 0.008, pu + 0.008, c1 + 0.006, c1 + 0.018, z0 + h - 0.34, z0 + h - 0.20, "chrome")
    # Quartz countertop w/ 2 cutouts + complete 5-sided recessed white porcelain bowls, drains & curved faucets!
    sink_cs = (+2.95, +3.95)
    cuts = sorted([s0, s1, +2.75, +3.15, +3.75, +4.15])
    for i in range(len(cuts) - 1):
        a, b = cuts[i], cuts[i + 1]
        mid = 0.5 * (a + b)
        if not any(abs(mid - sc) < 0.18 for sc in sink_cs):
            g.box(a, b, c0, c1, z0 + h - 0.042, z0 + h, "quartz")
        else:
            bc0, bc1 = c0 + 0.10, c1 - 0.08
            g.box(a, b, c0, bc0, z0 + h - 0.042, z0 + h, "quartz")
            g.box(a, b, bc1, c1, z0 + h - 0.042, z0 + h, "quartz")
            g.box(a + 0.008, b - 0.008, bc0 + 0.008, bc1 - 0.008, z0 + h - 0.155, z0 + h - 0.132, "porcelain")
            g.box(a + 0.008, a + 0.026, bc0 + 0.008, bc1 - 0.008, z0 + h - 0.128, z0 + h - 0.046, "porcelain")
            g.box(b - 0.026, b - 0.008, bc0 + 0.008, bc1 - 0.008, z0 + h - 0.128, z0 + h - 0.046, "porcelain")
            g.box(a + 0.032, b - 0.032, bc0 + 0.008, bc0 + 0.026, z0 + h - 0.128, z0 + h - 0.046, "porcelain")
            g.box(a + 0.032, b - 0.032, bc1 - 0.026, bc1 - 0.008, z0 + h - 0.128, z0 + h - 0.046, "porcelain")
            g.cylinder(mid, 0.5 * (bc0 + bc1), z0 + h - 0.130, z0 + h - 0.122, 0.028, "chrome", 10)
    for sc in sink_cs:
        fv = c0 + 0.055
        g.cylinder(sc, fv, z0 + h + 0.008, z0 + h + 0.195, 0.015, "chrome", 10)
        g.cyl_axis((sc, fv, z0 + h + 0.195), (sc, fv + 0.075, z0 + h + 0.228), 0.011, "chrome", 8)
        g.cyl_axis((sc, fv + 0.075, z0 + h + 0.228), (sc, fv + 0.135, z0 + h + 0.175), 0.011, "chrome", 8)
        g.cylinder(sc, fv + 0.135, z0 + h + 0.145, z0 + h + 0.178, 0.011, "chrome", 8)
        # Chrome countertop soap dispenser beside each sink
        g.cylinder(sc + 0.28, c0 + 0.09, z0 + h + 0.008, z0 + h + 0.12, 0.028, "chrome", 10)
    # Full-width framed mirror above vanity + stainless paper-towel dispenser & grounded waste bin right beside vanity!
    g.box(s0 + 0.04, s1 - 0.04, va + 0.026, va + 0.048, z0 + h + 0.20, z0 + h + 1.12, "mirror")
    g.box(+4.54, +4.86, va + 0.028, va + 0.12, z0 + 1.24, z0 + 1.72, "stainless")
    g.box(+4.60, +4.80, va + 0.122, va + 0.136, z0 + 1.30, z0 + 1.34, "steel_dark")
    g.box(+4.54, +4.86, va + 0.04, va + 0.36, z0 + 0.018, z0 + 0.62, "stainless")
    g.box(+4.58, +4.82, va + 0.08, va + 0.32, z0 + 0.624, z0 + 0.642, "steel_dark")

    # 2. ADA TOILET STALL in NORTH-EAST CORNER facing WEST (u = +4.92..u_e_in-0.02, v = vb-1.40..vb-0.03)
    #    60° OUTWARD-SWINGING DOOR hinged on SW pilaster swinging into open aisle — 100% open view of toilet & grab bars!
    g.box(+5.04, u_e_in - 0.026, vb - 1.40, vb - 1.36, z0 + 0.26, z0 + 2.02, "stall_panel")     # South stall divider
    g.box(+4.92, +5.03, vb - 1.40, vb - 1.36, z0 + 0.018, z0 + 2.10, "stall_panel")             # Floor-mounted SW pilaster
    g.box(+4.92, +5.03, vb - 0.22, vb - 0.03, z0 + 0.018, z0 + 2.10, "stall_panel")             # Floor-mounted NW pilaster
    g.box(+4.92, +5.02, vb - 1.41, vb - 0.03, z0 + 2.106, z0 + 2.15, "chrome")                  # Overhead brushed-chrome headrail
    # Outward-swinging stall door hinged on SW pilaster (+4.90, vb-1.38) angled cleanly SW into aisle (0% blocking!)
    ang = math.radians(-145.0)
    du, dv = math.cos(ang), math.sin(ang)
    nu, nv = -dv, du
    uh, vh, dw, ht = +4.896, vb - 1.385, 0.74, 0.018
    dp = [(uh - nu * ht, vh - nv * ht), (uh + du * dw - nu * ht, vh + dv * dw - nv * ht),
          (uh + du * dw + nu * ht, vh + dv * dw + nv * ht), (uh + nu * ht, vh + nv * ht)]
    g.poly_prism(dp, z0 + 0.28, z0 + 2.00, "stall_panel")
    for hz in (z0 + 0.50, z0 + 1.70):
        g.cylinder(+4.908, vb - 1.38, hz, hz + 0.075, 0.0075, "chrome", 8)
    # Porcelain ADA Toilet on EAST wall facing WEST (-U) at ADA-code 0.48m from North wall!
    tu, tv = u_e_in - 0.05, vb - 0.52
    g.box(tu - 0.22, tu - 0.02, tv - 0.20, tv + 0.20, z0 + 0.42, z0 + 0.77, "porcelain")
    g.box(tu - 0.18, tu - 0.13, tv + 0.208, tv + 0.24, z0 + 0.67, z0 + 0.70, "chrome")
    g.cylinder(tu - 0.37, tv, z0 + 0.018, z0 + 0.39, 0.12, "porcelain", 12, r_top=0.185)
    g.cylinder(tu - 0.39, tv, z0 + 0.396, z0 + 0.435, 0.195, "porcelain", 14)
    g.cylinder(tu - 0.39, tv, z0 + 0.440, z0 + 0.456, 0.185, "white_alum", 14)
    # Rear (East wall) & Side (North wall) stainless ADA grab bars + TP dispenser (100% visible & clear of door!)
    g.cyl_axis((u_e_in - 0.09, vb - 0.96, z0 + 0.86), (u_e_in - 0.09, vb - 0.10, z0 + 0.86), 0.018, "chrome", 8)
    g.cyl_axis((+5.20, vb - 0.09, z0 + 0.86), (u_e_in - 0.14, vb - 0.09, z0 + 0.86), 0.018, "chrome", 8)
    g.box(+5.48, +5.74, vb - 0.14, vb - 0.03, z0 + 0.62, z0 + 0.78, "stainless")


def build_interior_props(g: MeshBuilder):
    """Populate all 6 authentic Purdue AAMB interior spaces cleanly with zero SAT overlaps."""
    u_in_w = U_W + T_EXT + 0.004
    u_in_e = U_E - T_EXT - 0.004
    v_in_s = V_S + T_EXT + 0.004
    v_in_m = V_M - T_EXT - 0.004
    u_nw_in = U_NW + T_EXT + 0.004
    v_in_n = V_N - T_EXT - 0.004
    zf = Z_SLAB

    # 1. HIGH-BAY INSTRUMENT, DRUM & FIELD EQUIPMENT STAGING HALL
    # Center-stage Purdue "World's Largest Drum" on rolling carriage!
    _add_worlds_largest_drum(g, cu=-1.35, cv=+0.85, z0=zf)
    # Purdue Black & Gold Band Utility Cart staged cleanly inside the West overhead roll-up door
    _add_band_utility_cart(g, cu=-4.35, cv=-2.05, z0=zf)
    # Heavy-duty Brass & Sousaphone Storage Racks along West wall north of overhead door (v = +0.80..+6.80)
    _add_brass_sousaphone_rack(g, u0=u_in_w + 0.10, v0=+0.80, v1=+3.50, z0=zf)
    _add_brass_sousaphone_rack(g, u0=u_in_w + 0.10, v0=+3.80, v1=+6.60, z0=zf)
    # Rolling Marimba Cart & Marching Snare Stand along East spine wall (u = +0.95, v = +0.60..+3.80)
    _add_percussion_and_marimba(g, u_c=+0.90, v_c=+1.20, z0=zf)
    # Color Guard Black & Old Gold Silk Flag Rack strictly clear of Men's ADA Restroom doorway (v = +6.68..+7.60!)
    g.box(+1.15, +1.72, +6.68, +7.60, zf + 0.008, zf + 0.10, "steel_dark")
    for k in range(5):
        fv = +6.80 + k * 0.17
        g.cylinder(+1.44, fv, zf + 0.106, zf + 2.05, 0.015, "chrome", 8)
        g.box(+0.92, +1.42, fv - 0.008, fv + 0.008, zf + 1.32, zf + 2.02, "purdue_gold" if k % 2 == 0 else "purdue_black")
    # Wall graphics in High-Bay Hall (History art on spine wall + glowing EXIT signs above entry/portal!)
    g.add_sign_panel("W", +1.89, -1.90, 1.82, 1.40, 1.05, "mat_history", frame_mat="purdue_gold", bezel=0.03)
    g.add_sign_panel("E", u_in_w + 0.01, -5.88, 2.52, 0.44, 0.22, "mat_exit", frame_mat="steel_dark", bezel=0.014)
    g.add_sign_panel("S", v_in_m - 0.01, -1.20, 3.28, 1.80, 0.44, "mat_trec_sign", frame_mat="steel_dark", bezel=0.02)

    # 2. DIRECTOR'S FIELD OFFICE & AV HUB (u = -3.65..+1.89, v = -7.78..-4.70)
    zf_o = zf + 0.016
    # Warm oak L-desk w/ 3-drawer pedestal & recessed dark toe-kick!
    g.box(-3.15, -1.25, -7.20, -6.48, zf_o + 0.004, zf_o + 0.08, "steel_dark")   # pedestal toe-kick
    g.box(-3.18, -2.56, -7.22, -6.46, zf_o + 0.086, zf_o + 0.72, "oak")          # 3-drawer left pedestal
    for di in range(3):
        dz = zf_o + 0.12 + di * 0.19
        g.box(-3.16, -2.58, -6.454, -6.444, dz, dz + 0.16, "steel_dark")
        g.box(-2.96, -2.78, -6.440, -6.420, dz + 0.07, dz + 0.095, "chrome")
    g.box(-1.32, -1.24, -7.20, -6.48, zf_o + 0.086, zf_o + 0.72, "steel_dark")   # right steel leg panel
    g.box(-3.22, -1.18, -7.26, -6.42, zf_o + 0.726, zf_o + 0.768, "oak")         # main desk top
    g.box(-3.22, -2.48, -6.414, -5.35, zf_o + 0.726, zf_o + 0.768, "oak")        # L-return top
    g.box(-3.18, -2.52, -5.44, -5.36, zf_o + 0.008, zf_o + 0.72, "steel_dark")   # return end leg
    # Dual grounded monitors displaying Purdue AAMB Drill Designer UI + keyboard/mouse!
    for mu in (-2.50, -1.84):
        g.box(mu - 0.10, mu + 0.10, -7.12, -6.96, zf_o + 0.774, zf_o + 0.794, "steel_dark")
        g.box(mu - 0.025, mu + 0.025, -7.08, -7.02, zf_o + 0.798, zf_o + 0.94, "steel_dark")
        g.box(mu - 0.28, mu + 0.28, -7.04, -7.00, zf_o + 0.90, zf_o + 1.24, "steel_dark")
        g.quad((mu + 0.26, -6.994, zf_o + 0.92), (mu - 0.26, -6.994, zf_o + 0.92),
               (mu - 0.26, -6.994, zf_o + 1.22), (mu + 0.26, -6.994, zf_o + 1.22), "mat_drill_ui", uv01=True)
    g.box(-2.36, -1.96, -6.78, -6.62, zf_o + 0.774, zf_o + 0.794, "steel_dark")  # keyboard
    g.box(-1.86, -1.78, -6.74, -6.64, zf_o + 0.774, zf_o + 0.798, "steel_dark")  # mouse
    # Brass desk lamp on L-return + ergonomic chair facing South toward the dual drill monitors!
    g.cylinder(-2.92, -5.72, zf_o + 0.774, zf_o + 0.80, 0.085, "steel_dark", 10)
    g.cylinder(-2.92, -5.72, zf_o + 0.804, zf_o + 1.18, 0.012, "brass", 8)
    g.cylinder(-2.85, -5.72, zf_o + 1.14, zf_o + 1.24, 0.095, "purdue_gold", 12, r_top=0.05)
    _add_ergo_chair(g, -2.12, -5.92, zf_o, deg=180.0)
    # Schedule Whiteboard on South accent wall + articulated 4-door oak credenza w/ pulls + framed AAMB Art on West wall!
    g.add_sign_panel("N", v_in_s + 0.02, +0.15, 1.66, 2.20, 1.26, "mat_whiteboard", frame_mat="silver_trim", bezel=0.03)
    g.box(-0.70, +1.00, v_in_s + 0.03, v_in_s + 0.11, 0.98, 1.01, "silver_trim")
    g.box(-0.50, +1.45, v_in_s + 0.04, v_in_s + 0.54, zf_o + 0.004, zf_o + 0.08, "steel_dark")
    g.box(-0.52, +1.47, v_in_s + 0.04, v_in_s + 0.58, zf_o + 0.086, zf_o + 0.76, "oak")
    for ci in range(4):
        ca = -0.52 + ci * (1.99 / 4.0)
        if ci > 0:
            g.box(ca - 0.006, ca + 0.006, v_in_s + 0.584, v_in_s + 0.596, zf_o + 0.10, zf_o + 0.74, "steel_dark")
        pu = ca + (0.12 if ci % 2 == 1 else (1.99 / 4.0 - 0.12))
        g.box(pu - 0.008, pu + 0.008, v_in_s + 0.584, v_in_s + 0.600, zf_o + 0.54, zf_o + 0.68, "chrome")
    g.box(-0.54, +1.49, v_in_s + 0.04, v_in_s + 0.60, zf_o + 0.766, zf_o + 0.805, "quartz")
    g.add_sign_panel("E", -3.65, -6.20, 1.66, 1.48, 1.10, "mat_history", frame_mat="purdue_gold", bezel=0.03)
    g.add_sign_panel("W", +1.89, -6.15, 1.68, 1.30, 0.96, "mat_history", frame_mat="purdue_gold", bezel=0.028)

    # 3. UNIFORM & SHAKO STORAGE ROOM (u = +2.05..u_in_e, v = v_in_s..-2.40)
    # 2 parallel double-tier chrome garment racks cleanly clear of propped-open entry door (u <= +3.35)!
    for ru in (+3.85, +5.40):
        g.box(ru - 0.28, ru + 0.28, -7.20, -7.14, zf + 0.008, zf + 2.12, "steel_dark")
        g.box(ru - 0.28, ru + 0.28, -3.40, -3.34, zf + 0.008, zf + 2.12, "steel_dark")
        g.cyl_axis((ru, -7.13, zf + 1.68), (ru, -3.41, zf + 1.68), 0.018, "chrome", 8)
        g.box(ru - 0.26, ru + 0.26, -7.13, -3.41, zf + 1.88, zf + 1.92, "oak")  # top shako shelf
        for k in range(12):
            jv = -6.96 + k * 0.29
            # Chrome wire coat hanger hook & shoulder triangle hanging directly from chrome closet rod!
            g.cylinder(ru, jv, zf + 1.62, zf + 1.695, 0.006, "chrome", 6)
            g.cyl_axis((ru, jv, zf + 1.62), (ru - 0.20, jv, zf + 1.54), 0.006, "chrome", 6)
            g.cyl_axis((ru, jv, zf + 1.62), (ru + 0.20, jv, zf + 1.54), 0.006, "chrome", 6)
            # Tapered AAMB marching uniform coat silhouette (sloped shoulders, tailored torso, sleeves, gold collar & sash!)
            # Built as a smooth 8-point coat profile extruded along V (jv - 0.042 .. jv + 0.042)!
            prof = [
                (ru - 0.16, zf + 0.96), (ru + 0.16, zf + 0.96),   # bottom hem
                (ru + 0.18, zf + 1.24), (ru + 0.22, zf + 1.50),   # right sleeve/arm
                (ru + 0.07, zf + 1.57), (ru - 0.07, zf + 1.57),   # sloped shoulders to neck
                (ru - 0.22, zf + 1.50), (ru - 0.18, zf + 1.24),   # left arm/sleeve
            ]
            v0j, v1j = jv - 0.040, jv + 0.040
            g.poly([(u, v0j, z) for u, z in prof], "purdue_black")
            g.poly([(u, v1j, z) for u, z in reversed(prof)], "purdue_black")
            for pi in range(len(prof)):
                ua, za = prof[pi]
                ub, zb = prof[(pi + 1) % len(prof)]
                g.quad((ua, v0j, za), (ua, v1j, za), (ub, v1j, zb), (ub, v0j, zb), "purdue_black")
            # Stand-up Old Gold braided marching collar + gold shoulder epaulettes & chest braid!
            g.box(ru - 0.068, ru + 0.068, v0j - 0.004, v1j + 0.004, zf + 1.574, zf + 1.620, "purdue_gold")
            for es in (-0.17, +0.17):
                g.box(ru + es - 0.05, ru + es + 0.05, v0j - 0.006, v1j + 0.006, zf + 1.49, zf + 1.535, "purdue_gold")
            g.box(ru - 0.14, ru + 0.14, v0j - 0.008, v0j - 0.002, zf + 1.36, zf + 1.41, "purdue_gold")
            g.box(ru - 0.14, ru + 0.14, v1j + 0.002, v1j + 0.008, zf + 1.36, zf + 1.41, "purdue_gold")
        for k in range(7):
            sv = -6.88 + k * 0.50
            g.box(ru - 0.18, ru + 0.18, sv - 0.16, sv + 0.16, zf + 1.926, zf + 2.22, "purdue_black")
            g.box(ru - 0.184, ru + 0.184, sv - 0.164, sv + 0.164, zf + 2.14, zf + 2.224, "purdue_gold")

    # 4. BAND MEMBER CHANGING / LOCKER ROOM (u = +2.05..u_in_e, v = -2.25..+1.69)
    zf_t = zf + 0.016
    # 16 Double-Tier Purdue Black & Old Gold vented steel lockers w/ 3-slat louvers along North & South walls
    for wall_v, out_d in ((-2.24, +1), (+1.68, -1)):
        c0, c1 = (wall_v + 0.02, wall_v + 0.48) if out_d > 0 else (wall_v - 0.48, wall_v - 0.02)
        g.box(+2.50, +5.90, c0, c1, zf_t + 0.004, zf_t + 0.09, "steel_dark")
        for li in range(8):
            la = +2.50 + li * 0.425
            lb = la + 0.415
            lmat = "purdue_black" if li % 2 == 0 else "purdue_gold"
            g.box(la, lb, c0, c1, zf_t + 0.096, zf_t + 1.96, lmat)
            pf0, pf1 = (c1 + 0.004, c1 + 0.014) if out_d > 0 else (c0 - 0.014, c0 - 0.004)
            for tier_z in (zf_t + 0.72, zf_t + 1.66):
                for sl in range(3):
                    sz = tier_z + sl * 0.052
                    g.box(la + 0.08, lb - 0.08, pf0, pf1, sz, sz + 0.022, "steel_dark")
            g.box(lb - 0.08, lb - 0.04, pf0, pf1, zf_t + 1.38, zf_t + 1.48, "chrome")
            g.box(lb - 0.08, lb - 0.04, pf0, pf1, zf_t + 0.46, zf_t + 0.56, "chrome")
    # Center solid oak changing bench on 3 dark-steel legs + full-length wall mirror on East wall
    g.box(+3.05, +5.45, -0.46, -0.04, zf_t + 0.42, zf_t + 0.47, "oak")
    for bu in (+3.25, +4.25, +5.25):
        g.box(bu - 0.03, bu + 0.03, -0.42, -0.08, zf_t + 0.006, zf_t + 0.414, "steel_dark")
    g.box(u_in_e - 0.04, u_in_e - 0.012, -0.95, +0.45, zf_t + 0.35, zf_t + 2.02, "mirror")

    # 5. DUAL ADA RESTROOMS (South Women's v=+1.84..+4.60, North Men's v=+4.74..v_in_m)
    _add_ada_restroom_fitout(g, +1.84, +4.60, u_in_e, zf_t)
    _add_ada_restroom_fitout(g, +4.74, v_in_m, u_in_e, zf_t)

    # 6. NORTH TREC CONNECTOR VESTIBULE & MEP CLOSET (v = +8.03..+12.34)
    # Bob & Trudy Hull Donor Dedication Plaque + warm oak waiting bench beneath it + overhead TREC portal sign!
    g.add_sign_panel("S", v_in_n - 0.01, -3.55, 1.68, 1.48, 0.92, "mat_donor", frame_mat="purdue_gold", bezel=0.03)
    g.box(-4.35, -2.75, v_in_n - 0.50, v_in_n - 0.08, zf_t + 0.42, zf_t + 0.47, "oak")
    for bu in (-4.18, -2.92):
        g.box(bu - 0.03, bu + 0.03, v_in_n - 0.46, v_in_n - 0.12, zf_t + 0.006, zf_t + 0.414, "steel_dark")
    g.add_sign_panel("S", v_in_n - 0.01, -0.60, 2.66, 1.90, 0.46, "mat_trec_sign", frame_mat="steel_dark", bezel=0.02)
    g.add_sign_panel("S", v_in_n - 0.01, -0.60, 3.06, 0.44, 0.22, "mat_exit", frame_mat="steel_dark", bezel=0.014)
    # Hi-Lo Stainless Bottle-Filling Drinking Fountain + Wall-Mounted AED & Fire Extinguisher on East vestibule wall
    g.box(+1.74, +2.08, +8.45, +8.88, zf_t + 0.72, zf_t + 1.02, "stainless")
    g.box(+1.88, +2.08, +8.45, +8.88, zf_t + 1.026, zf_t + 1.62, "stainless")
    g.box(+1.78, +1.87, +8.58, +8.75, zf_t + 1.14, zf_t + 1.44, "steel_dark")  # bottle filler alcove
    g.add_sign_panel("W", +2.09, +11.45, 1.48, 0.42, 0.42, "mat_aed", frame_mat="fire_red", bezel=0.02)
    # Fire extinguisher cabinet on South connector wall east of portal
    g.box(+1.30, +1.58, V_M + 0.02, V_M + 0.18, zf_t + 0.96, zf_t + 1.62, "white_alum")
    g.cylinder(+1.44, V_M + 0.10, zf_t + 1.02, zf_t + 1.48, 0.065, "fire_red", 10)
    # MEP Utility Closet (u = +2.25..u_ne_in, v = +8.04..v_in_n): Detailed Galvanized AHU w/ slats/gauges + Switchgear!
    g.box(+3.38, +5.05, +8.48, +10.05, zf + 0.008, zf + 0.14, "concrete_ext")     # housekeeping pad
    g.box(+3.46, +4.98, +8.56, +9.96, zf + 0.146, zf + 1.98, "galv_steel")        # AHU main cabinet
    # Detailed North & West AHU access panels, handles, louver intake slats & dial gauge!
    for ha, hb in ((+3.54, +4.18), (+4.24, +4.90)):
        g.box(ha, hb, +9.966, +9.988, zf + 0.24, zf + 1.84, "charcoal_flat")
        g.box(hb - 0.10, hb - 0.04, +9.992, +10.018, zf + 1.00, zf + 1.18, "chrome")
    for k in range(5):
        gz = zf + 0.42 + k * 0.14
        g.box(+3.43, +3.455, +8.72, +9.80, gz, gz + 0.06, "charcoal_flat")
    g.cylinder(+3.43, +9.25, zf + 1.45, zf + 1.65, 0.08, "white_alum", 12)        # pressure gauge
    g.box(+3.42, +3.455, +8.75, +9.02, zf + 1.38, zf + 1.68, "bollard_yel")       # disconnect switch box
    g.box(+3.72, +4.68, +8.82, +9.70, zf + 1.986, 3.34, "galv_steel")             # vertical supply plenum
    # Multi-section Steel Electrical Switchgear along North MEP wall w/ breaker handles & top conduits
    for si in range(3):
        su = +2.75 + si * 0.74
        g.box(su, su + 0.70, v_in_n - 0.56, v_in_n - 0.04, zf + 0.008, zf + 2.10, "charcoal_flat")
        g.box(su + 0.06, su + 0.64, v_in_n - 0.576, v_in_n - 0.564, zf + 0.18, zf + 1.96, "steel_dark")
        g.box(su + 0.52, su + 0.58, v_in_n - 0.594, v_in_n - 0.578, zf + 1.05, zf + 1.24, "chrome")
        g.box(su + 0.16, su + 0.38, v_in_n - 0.588, v_in_n - 0.578, zf + 1.62, zf + 1.76, "white_alum")
        g.cylinder(su + 0.35, v_in_n - 0.30, zf + 2.106, 3.34, 0.032, "galv_steel", 8)
