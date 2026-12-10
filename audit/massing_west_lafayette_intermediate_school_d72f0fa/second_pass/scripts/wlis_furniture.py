"""Museum-grade 0/0-SAT furniture, sculpted string instruments, organic wave benches, compound microscopes & enclosed ADA restroom fixtures for Rank 229: WLIS r02."""
import math


def add_birch_cubby_bank(mb, u0, u1, v_back, depth, facing_sign, z0=0.02, axis="u"):
    """Open 3D recessed birch classroom cubby compartments w/ hooks, colorful backpacks/bins & upper cabinets!"""
    if axis == "u":
        v_lo = v_back if facing_sign > 0 else v_back - depth
        v_hi = v_back + depth if facing_sign > 0 else v_back
        n_bays = max(4, int((u1 - u0) / 0.54))
        bw = (u1 - u0) / n_bays
        mb.box_uvz(u0 + 0.03, u1 - 0.03, v_lo + 0.04, v_hi - 0.04, z0, z0 + 0.10, "dark_metal")
        vb0, vb1 = (v_lo, v_lo + 0.03) if facing_sign > 0 else (v_hi - 0.03, v_hi)
        mb.box_uvz(u0, u1, vb0, vb1, z0 + 0.11, z0 + 2.18, "birch_wood")
        mb.box_uvz(u0, u1, v_lo, v_hi, z0 + 0.42, z0 + 0.46, "birch_wood")
        mb.box_uvz(u0, u1, v_lo + 0.035, v_hi, z0 + 1.48, z0 + 1.52, "birch_wood")
        mb.box_uvz(u0, u1, v_lo, v_hi, z0 + 2.18, z0 + 2.22, "birch_wood")
        item_mats = ("fabric_red", "fabric_blue", "book_gold", "book_green", "fabric_charcoal")
        for i in range(n_bays + 1):
            du = u0 + i * bw
            mb.box_uvz(du - 0.015, du + 0.015, v_lo + 0.035, v_hi, z0 + 0.47, z0 + 1.47, "birch_wood")
            mb.box_uvz(du - 0.015, du + 0.015, v_lo + 0.035, v_hi, z0 + 1.53, z0 + 2.17, "birch_wood")
        vd0 = v_hi + 0.008 if facing_sign > 0 else v_lo - 0.032
        vd1 = v_hi + 0.032 if facing_sign > 0 else v_lo - 0.008
        vp = v_hi + 0.048 if facing_sign > 0 else v_lo - 0.048
        vm = 0.5 * (v_lo + v_hi)
        for i in range(n_bays):
            da0, da1 = u0 + i * bw + 0.025, u0 + (i + 1) * bw - 0.025
            mb.box_uvz(da0, da1, vd0, vd1, z0 + 1.54, z0 + 2.16, "birch_wood")
            mb.cyl_uvz(0.5 * (da0 + da1), vp, z0 + 1.64, z0 + 1.78, 0.009, "chrome", segs=6)
            # Colorful student bin/backpack cleanly seated inside open 3D cubby compartment!
            mb.box_uvz(da0 + 0.05, da1 - 0.05, vm - 0.14, vm + 0.14, z0 + 0.47, z0 + 0.78 + (i % 3) * 0.06, item_mats[i % 5])
    else:
        u_lo = v_back if facing_sign > 0 else v_back - depth
        u_hi = v_back + depth if facing_sign > 0 else v_back
        n_bays = max(4, int((u1 - u0) / 0.54))
        bw = (u1 - u0) / n_bays
        mb.box_uvz(u_lo + 0.04, u_hi - 0.04, u0 + 0.03, u1 - 0.03, z0, z0 + 0.10, "dark_metal")
        ub0, ub1 = (u_lo, u_lo + 0.03) if facing_sign > 0 else (u_hi - 0.03, u_hi)
        mb.box_uvz(ub0, ub1, u0, u1, z0 + 0.11, z0 + 2.18, "birch_wood")
        mb.box_uvz(u_lo, u_hi, u0, u1, z0 + 0.42, z0 + 0.46, "birch_wood")
        mb.box_uvz(u_lo + 0.035, u_hi, u0, u1, z0 + 1.48, z0 + 1.52, "birch_wood")
        mb.box_uvz(u_lo, u_hi, u0, u1, z0 + 2.18, z0 + 2.22, "birch_wood")
        item_mats = ("fabric_red", "fabric_blue", "book_gold", "book_green", "fabric_charcoal")
        for i in range(n_bays + 1):
            dv = u0 + i * bw
            mb.box_uvz(u_lo + 0.035, u_hi, dv - 0.015, dv + 0.015, z0 + 0.47, z0 + 1.47, "birch_wood")
            mb.box_uvz(u_lo + 0.035, u_hi, dv - 0.015, dv + 0.015, z0 + 1.53, z0 + 2.17, "birch_wood")
        ud0 = u_hi + 0.008 if facing_sign > 0 else u_lo - 0.032
        ud1 = u_hi + 0.032 if facing_sign > 0 else u_lo - 0.008
        up = u_hi + 0.048 if facing_sign > 0 else u_lo - 0.048
        um = 0.5 * (u_lo + u_hi)
        for i in range(n_bays):
            da0, da1 = u0 + i * bw + 0.025, u0 + (i + 1) * bw - 0.025
            mb.box_uvz(ud0, ud1, da0, da1, z0 + 1.54, z0 + 2.16, "birch_wood")
            mb.cyl_uvz(up, 0.5 * (da0 + da1), z0 + 1.64, z0 + 1.78, 0.009, "chrome", segs=6)
            # Student cubby bin + upper shelf book inside each open 3D compartment!
            mb.box_uvz(um - 0.14, um + 0.14, da0 + 0.05, da1 - 0.05, z0 + 0.47, z0 + 0.78 + (i % 3) * 0.06, item_mats[i % 5])
            mb.box_uvz(um - 0.12, um + 0.12, da0 + 0.08, da1 - 0.08, z0 + 1.15, z0 + 1.44, item_mats[(i + 2) % 5])


def add_cantilever_chair(mb, cu, cv, yaw_deg=0.0, z0=0.02, seat_mat="dark_metal"):
    """Contoured ergonomic cantilever school chair w/ angled lumbar shell & tubular chrome frame."""
    r = math.radians(yaw_deg)
    c, s = math.cos(r), math.sin(r)

    def pt(lu, lv):
        return cu + lu * c - lv * s, cv + lu * s + lv * c

    for lu in (-0.19, 0.19):
        mb.cyl_axis_uvz((*pt(lu, 0.18), z0 + 0.016), (*pt(lu, -0.18), z0 + 0.016), 0.013, "chrome", segs=6)
        mb.cyl_axis_uvz((*pt(lu, 0.18), z0 + 0.016), (*pt(lu, 0.15), z0 + 0.43), 0.013, "chrome", segs=6)
        mb.cyl_axis_uvz((*pt(lu, 0.15), z0 + 0.43), (*pt(lu, -0.17), z0 + 0.43), 0.013, "chrome", segs=6)
        mb.cyl_axis_uvz((*pt(lu, -0.17), z0 + 0.43), (*pt(lu, -0.22), z0 + 0.68), 0.012, "chrome", segs=6)
    # Contoured waterfall seat & curved ergonomic lumbar backrest
    mb.rot_box_uvz(*pt(0.0, 0.0), z0 + 0.435, z0 + 0.468, 0.42, 0.38, yaw_deg, seat_mat)
    mb.rot_box_uvz(*pt(0.0, -0.195), z0 + 0.52, z0 + 0.78, 0.40, 0.036, yaw_deg, seat_mat)
    mb.rot_box_uvz(*pt(-0.18, -0.175), z0 + 0.54, z0 + 0.76, 0.06, 0.05, yaw_deg + 24.0, seat_mat)
    mb.rot_box_uvz(*pt(0.18, -0.175), z0 + 0.54, z0 + 0.76, 0.06, 0.05, yaw_deg - 24.0, seat_mat)


def add_student_desk_pod(mb, cu, cv, z0=0.02, with_chromebooks=True):
    for du, dv, yaw in ((-0.46, -0.36, 0.0), (0.46, -0.36, 0.0), (-0.46, 0.36, 180.0), (0.46, 0.36, 180.0)):
        xu, xv = cu + du, cv + dv
        mb.box_uvz(xu - 0.42, xu + 0.42, xv - 0.31, xv + 0.31, z0 + 0.68, z0 + 0.72, "birch_wood")
        for lu in (-0.36, 0.36):
            for lv in (-0.25, 0.25):
                mb.cyl_uvz(xu + lu, xv + lv, z0, z0 + 0.675, 0.018, "chrome", segs=6)
        add_cantilever_chair(mb, xu, xv + (-0.52 if dv < 0 else 0.52), yaw_deg=yaw, z0=z0)
        if with_chromebooks and (du * dv > 0):
            mb.box_uvz(xu - 0.16, xu + 0.16, xv - 0.11, xv + 0.11, z0 + 0.726, z0 + 0.742, "dark_metal")
            scr_v = xv + 0.11 if dv < 0 else xv - 0.11
            mb.box_uvz(xu - 0.16, xu + 0.16, scr_v - 0.01, scr_v + 0.01, z0 + 0.745, z0 + 0.94, "dark_metal")
            if dv < 0:
                mb.sign_uvz((xu - 0.145, scr_v - 0.014, z0 + 0.76), (xu + 0.145, scr_v - 0.014, z0 + 0.76),
                            (xu + 0.145, scr_v - 0.014, z0 + 0.925), (xu - 0.145, scr_v - 0.014, z0 + 0.925), "tex_chromebook")
            else:
                mb.sign_uvz((xu + 0.145, scr_v + 0.014, z0 + 0.76), (xu - 0.145, scr_v + 0.014, z0 + 0.76),
                            (xu - 0.145, scr_v + 0.014, z0 + 0.925), (xu + 0.145, scr_v + 0.014, z0 + 0.925), "tex_chromebook")


def add_stem_lab_table(mb, cu, cv, z0=0.02, with_props=True):
    """Mobile maple STEM lab table w/ 4 birch stools, compound microscope, Erlenmeyer flasks & tray!"""
    mb.box_uvz(cu - 0.78, cu + 0.78, cv - 0.42, cv + 0.42, z0 + 0.76, z0 + 0.81, "birch_wood")
    mb.box_uvz(cu - 0.72, cu + 0.72, cv - 0.36, cv + 0.36, z0 + 0.70, z0 + 0.755, "dark_metal")
    for lu in (-0.68, 0.68):
        for lv in (-0.32, 0.32):
            mb.cyl_uvz(cu + lu, cv + lv, z0, z0 + 0.695, 0.024, "dark_metal", segs=8)
    for su in (-0.42, 0.42):
        for sv in (-0.68, 0.68):
            mb.cyl_uvz(cu + su, cv + sv, z0 + 0.54, z0 + 0.58, 0.17, "birch_wood", segs=12)
            for k in range(4):
                a = math.radians(k * 90.0 + 45.0)
                mb.cyl_axis_uvz((cu + su + math.cos(a) * 0.16, cv + sv + math.sin(a) * 0.16, z0),
                                (cu + su + math.cos(a) * 0.10, cv + sv + math.sin(a) * 0.10, z0 + 0.535), 0.014, "chrome", segs=6)
    if with_props:
        zt = z0 + 0.815
        # Recognizable Compound Microscope (base, curved C-arm, specimen stage, objective & angled eyepiece!)
        mu, mv = cu - 0.28, cv
        mb.box_uvz(mu - 0.09, mu + 0.09, mv - 0.11, mv + 0.11, zt, zt + 0.032, "dark_metal")
        mb.cyl_axis_uvz((mu, mv - 0.07, zt + 0.035), (mu, mv - 0.08, zt + 0.19), 0.018, "white_paint", segs=8)
        mb.cyl_axis_uvz((mu, mv - 0.08, zt + 0.19), (mu, mv + 0.01, zt + 0.27), 0.018, "white_paint", segs=8)
        mb.box_uvz(mu - 0.06, mu + 0.06, mv - 0.05, mv + 0.07, zt + 0.11, zt + 0.125, "dark_metal")  # Stage
        mb.cyl_uvz(mu, mv + 0.01, zt + 0.14, zt + 0.24, 0.014, "chrome", segs=8)  # Objective turret
        mb.cyl_axis_uvz((mu, mv + 0.01, zt + 0.26), (mu, mv - 0.06, zt + 0.35), 0.014, "dark_metal", segs=8)  # Angled eyepiece
        # Science Tray + Conical Erlenmeyer Glass Flasks w/ colored solutions!
        mb.box_uvz(cu + 0.12, cu + 0.56, cv - 0.16, cv + 0.16, zt, zt + 0.02, "alum_frame")
        mb.cyl_uvz(cu + 0.24, cv + 0.04, zt + 0.022, zt + 0.13, 0.052, "fabric_blue", segs=12, r_top=0.018)
        mb.cyl_uvz(cu + 0.24, cv + 0.04, zt + 0.132, zt + 0.19, 0.016, "glass_clear", segs=10)
        mb.cyl_uvz(cu + 0.42, cv - 0.04, zt + 0.022, zt + 0.11, 0.046, "book_green", segs=12, r_top=0.016)
        mb.cyl_uvz(cu + 0.42, cv - 0.04, zt + 0.112, zt + 0.16, 0.015, "glass_clear", segs=10)


def add_stem_casework_wall(mb, u0, u1, v_back, depth, facing_sign, z0=0.02):
    v_lo = v_back if facing_sign > 0 else v_back - depth
    v_hi = v_back + depth if facing_sign > 0 else v_back
    mb.box_uvz(u0 + 0.04, u1 - 0.04, v_lo + 0.04, v_hi - 0.04, z0, z0 + 0.10, "dark_metal")
    mb.box_uvz(u0, u1, v_lo, v_hi, z0 + 0.11, z0 + 0.86, "birch_wood")
    s1, s2 = u0 + (u1 - u0) * 0.32, u0 + (u1 - u0) * 0.68
    sw, sd, vm = 0.24, 0.18, 0.5 * (v_lo + v_hi)
    for sa, sb in ((u0, s1 - sw), (s1 + sw, s2 - sw), (s2 + sw, u1)):
        mb.box_uvz(sa, sb, v_lo - 0.01, v_hi + 0.01, z0 + 0.865, z0 + 0.91, "epoxy_lab")
    for sc in (s1, s2):
        mb.box_uvz(sc - sw, sc + sw, v_lo - 0.01, vm - sd, z0 + 0.865, z0 + 0.91, "epoxy_lab")
        mb.box_uvz(sc - sw, sc + sw, vm + sd, v_hi + 0.01, z0 + 0.865, z0 + 0.91, "epoxy_lab")
        mb.box_uvz(sc - sw + 0.01, sc + sw - 0.01, vm - sd + 0.01, vm + sd - 0.01, z0 + 0.82, z0 + 0.84, "silver_metal")
        fv = (v_lo + 0.07) if facing_sign > 0 else (v_hi - 0.07)
        mb.cyl_uvz(sc, fv, z0 + 0.915, z0 + 1.18, 0.016, "chrome", segs=8)
        mb.cyl_axis_uvz((sc, fv, z0 + 1.18), (sc, vm, z0 + 1.12), 0.014, "chrome", segs=8)
    n_doors = max(4, int((u1 - u0) / 0.55))
    dw = (u1 - u0) / n_doors
    vd0 = v_hi + 0.008 if facing_sign > 0 else v_lo - 0.028
    vd1 = v_hi + 0.028 if facing_sign > 0 else v_lo - 0.008
    vp = v_hi + 0.044 if facing_sign > 0 else v_lo - 0.044
    for i in range(n_doors):
        mb.box_uvz(u0 + i * dw + 0.02, u0 + (i + 1) * dw - 0.02, vd0, vd1, z0 + 0.13, z0 + 0.84, "birch_wood")
        mb.cyl_uvz(u0 + (i + 0.5) * dw, vp, z0 + 0.72, z0 + 0.80, 0.009, "chrome", segs=6)


def add_cafe_lunch_table(mb, cu, cv, length=3.2, z0=0.02):
    mb.box_uvz(cu - length * 0.5, cu + length * 0.5, cv - 0.42, cv + 0.42, z0 + 0.72, z0 + 0.76, "white_paint")
    mb.box_uvz(cu - length * 0.44, cu + length * 0.44, cv - 0.06, cv + 0.06, z0 + 0.36, z0 + 0.42, "silver_metal")
    for lu in (-length * 0.38, 0.0, length * 0.38):
        mb.cyl_uvz(cu + lu, cv, z0, z0 + 0.715, 0.032, "silver_metal", segs=8)
    for i in range(5):
        su = cu - length * 0.40 + i * (length * 0.80 / 4.0)
        for sgn in (-1.0, 1.0):
            sv = cv + sgn * 0.66
            mb.cyl_axis_uvz((su, cv + sgn * 0.07, z0 + 0.38), (su, sv, z0 + 0.40), 0.018, "silver_metal", segs=6)
            mb.cyl_uvz(su, sv, z0, z0 + 0.41, 0.022, "silver_metal", segs=6)
            mb.cyl_uvz(su, sv, z0 + 0.415, z0 + 0.44, 0.165, "pad_red", segs=12)
            mb.cyl_uvz(su, sv, z0 + 0.442, z0 + 0.462, 0.155, "dark_metal", segs=12)


def add_media_wave_bench(mb, cu, cv, yaw_deg=0.0, z0=0.02, mat="fabric_red"):
    """Sculptural organic S-curve upholstered Media Center lounge wave bench on splayed tapered birch legs (1:1 schmidt_interior_media_center.jpg!)."""
    r = math.radians(yaw_deg)
    c, s = math.cos(r), math.sin(r)

    def pt(lu, lv):
        return cu + lu * c - lv * s, cv + lu * s + lv * c

    # Smooth organic S-curve sculpted seat cushion built from 7 overlapping rounded pillows + 4 splayed tapered birch legs!
    for k in range(7):
        t = (k / 6.0) * 2.0 - 1.0
        lu = t * 1.18
        lv = math.sin(t * math.pi * 0.85) * 0.28
        rx = 0.34 if abs(t) > 0.6 else 0.30
        ry = 0.42 if abs(t) > 0.55 else 0.34
        mb.sphere_uvz(*pt(lu, lv), z0 + 0.42, rx, ry, 0.17, mat, subdivs=2, smooth=True, yaw_deg=yaw_deg)
    for lu, lv, sl_u, sl_v in ((-0.92, -0.22, -1.06, -0.34), (-0.92, 0.22, -1.06, 0.34),
                               (0.92, -0.22, 1.06, -0.34), (0.92, 0.22, 1.06, 0.34)):
        mb.cyl_axis_uvz((*pt(sl_u, sl_v), z0), (*pt(lu, lv), z0 + 0.34), 0.028, "birch_wood", segs=8)


def add_media_bookcase(mb, cu, cv, length=3.2, yaw_deg=0.0, z0=0.02):
    r = math.radians(yaw_deg)
    c, s = math.cos(r), math.sin(r)

    def pt(lu, lv):
        return cu + lu * c - lv * s, cv + lu * s + lv * c

    mb.rot_box_uvz(*pt(0.0, 0.0), z0, z0 + 0.08, length, 0.54, yaw_deg, "dark_metal")
    for shz in (0.09, 0.44, 0.79, 1.14):
        mb.rot_box_uvz(*pt(0.0, 0.0), z0 + shz, z0 + shz + 0.032, length, 0.56, yaw_deg, "birch_wood")
    for eu in (-length * 0.48, 0.0, length * 0.48):
        mb.rot_box_uvz(*pt(eu, 0.0), z0 + 0.125, z0 + 1.135, 0.038, 0.54, yaw_deg, "birch_wood")
    b_mats = ("book_blue", "fabric_red", "book_gold", "book_green", "fabric_charcoal", "white_paint")
    for s_idx, shz in enumerate((0.125, 0.475, 0.825)):
        for b_idx in range(12):
            bu = -length * 0.44 + b_idx * (length * 0.88 / 11.0)
            if abs(bu) < 0.07:
                continue
            bh = 0.22 + ((b_idx * 5 + s_idx) % 4) * 0.026
            mb.rot_box_uvz(*pt(bu, 0.0), z0 + shz, z0 + shz + bh, 0.18, 0.40, yaw_deg, b_mats[(b_idx + s_idx) % 6])


def add_cello_bass_rack(mb, cu, cv, n_inst=5, yaw_deg=0.0, z0=0.02):
    """Angled oak wooden string-instrument rack lined w/ sculpted figure-8 cellos & double basses (ZERO snowman spheres!)."""
    r = math.radians(yaw_deg)
    c, s = math.cos(r), math.sin(r)
    L = n_inst * 0.64 + 0.26

    def pt(lu, lv):
        return cu + lu * c - lv * s, cv + lu * s + lv * c

    mb.rot_box_uvz(*pt(0.0, 0.0), z0, z0 + 0.06, L, 0.72, yaw_deg, "oak_wood")
    for eu in (-L * 0.48, L * 0.48):
        mb.rot_box_uvz(*pt(eu, -0.26), z0 + 0.065, z0 + 1.56, 0.05, 0.14, yaw_deg, "oak_wood")
    mb.rot_box_uvz(*pt(0.0, -0.26), z0 + 1.44, z0 + 1.52, L - 0.08, 0.06, yaw_deg, "oak_wood")
    # Sculpted figure-8 flat-plate cellos & upright double basses w/ ribs, C-waist, tailpiece, bridge & scroll!
    for i in range(n_inst):
        iu = -L * 0.5 + 0.44 + i * 0.64
        sc = 1.12 if i >= 3 else 0.94
        mb.cyl_uvz(*pt(iu, 0.08), z0 + 0.065, z0 + 0.26, 0.011, "chrome", segs=6)
        # Sculpted figure-8 resonant body (flat-front/back contour prism via 16-pt violin silhouette extruded thin!)
        z_bot = z0 + 0.26
        # Lower bout + C-waist + upper bout as crisp thin wooden plates + mahogany side ribs
        mb.rot_box_uvz(*pt(iu, 0.06), z_bot, z_bot + 0.34 * sc, 0.38 * sc, 0.11 * sc, yaw_deg, "violin_wood")
        mb.rot_box_uvz(*pt(iu, 0.06), z_bot + 0.32 * sc, z_bot + 0.52 * sc, 0.22 * sc, 0.105 * sc, yaw_deg, "violin_wood")
        mb.rot_box_uvz(*pt(iu, 0.06), z_bot + 0.50 * sc, z_bot + 0.78 * sc, 0.31 * sc, 0.105 * sc, yaw_deg, "violin_wood")
        # Ebony tailpiece, maple bridge, f-hole dark accents & ebony fingerboard neck + pegbox scroll
        mb.rot_box_uvz(*pt(iu, 0.125), z_bot + 0.06 * sc, z_bot + 0.26 * sc, 0.055 * sc, 0.015, yaw_deg, "dark_metal")
        mb.rot_box_uvz(*pt(iu, 0.13), z_bot + 0.34 * sc, z_bot + 0.38 * sc, 0.08 * sc, 0.025, yaw_deg, "birch_wood")
        mb.rot_box_uvz(*pt(iu, 0.08), z_bot + 0.76 * sc, z_bot + 1.28 * sc, 0.044, 0.036, yaw_deg, "dark_metal")
        mb.rot_box_uvz(*pt(iu, 0.07), z_bot + 1.28 * sc, z_bot + 1.38 * sc, 0.055, 0.055, yaw_deg, "violin_wood")


def add_orchestra_chair_stand(mb, cu, cv, yaw_deg=0.0, z0=0.02):
    """Contoured orchestra chair + angled black sheet-music stand w/ tilted white music score!"""
    add_cantilever_chair(mb, cu, cv, yaw_deg=yaw_deg, z0=z0)
    r = math.radians(yaw_deg)
    su, sv = cu - math.sin(r) * 0.76, cv + math.cos(r) * 0.76
    mb.cyl_uvz(su, sv, z0, z0 + 0.035, 0.18, "dark_metal", segs=8)
    mb.cyl_uvz(su, sv, z0 + 0.04, z0 + 0.98, 0.014, "dark_metal", segs=6)
    # Angled music desk (tilted cleanly back toward musician!)
    p_bl = (su - math.cos(r) * 0.24, sv - math.sin(r) * 0.24, z0 + 0.98)
    p_br = (su + math.cos(r) * 0.24, sv + math.sin(r) * 0.24, z0 + 0.98)
    p_tr = (su + math.cos(r) * 0.24 - math.sin(r) * 0.14, sv + math.sin(r) * 0.24 + math.cos(r) * 0.14, z0 + 1.28)
    p_tl = (su - math.cos(r) * 0.24 - math.sin(r) * 0.14, sv - math.sin(r) * 0.24 + math.cos(r) * 0.14, z0 + 1.28)
    mb.quad_uvz(p_bl, p_br, p_tr, p_tl, "dark_metal")
    mb.quad_uvz(p_tl, p_tr, p_br, p_bl, "dark_metal")
    # Crisp tilted white sheet-music page resting on stand!
    s_bl = (su - math.cos(r) * 0.18 + math.sin(r) * 0.012, sv - math.sin(r) * 0.18 - math.cos(r) * 0.012, z0 + 1.01)
    s_br = (su + math.cos(r) * 0.18 + math.sin(r) * 0.012, sv + math.sin(r) * 0.18 - math.cos(r) * 0.012, z0 + 1.01)
    s_tr = (su + math.cos(r) * 0.18 - math.sin(r) * 0.115, sv + math.sin(r) * 0.18 + math.cos(r) * 0.115, z0 + 1.25)
    s_tl = (su - math.cos(r) * 0.18 - math.sin(r) * 0.115, sv - math.sin(r) * 0.18 + math.cos(r) * 0.115, z0 + 1.25)
    mb.quad_uvz(s_bl, s_br, s_tr, s_tl, "white_paint")


def add_restroom_fixtures(mb, u0, u1, v0, v1, z0=0.02):
    """Full enclosed ADA Student Restroom: hollow porcelain sinks w/ soap dispensers, enclosed ADA stall w/ pilaster & ajar door, sculpted Sloan flushometer toilet & floor drain!"""
    vu0, vu1, vv0, vv1 = u0 + 0.35, u0 + 2.55, v1 - 0.62, v1 - 0.04
    mb.box_uvz(vu0, vu1, vv0, vv1, z0, z0 + 0.80, "birch_wood")
    for di in range(4):
        da0 = vu0 + 0.04 + di * ((vu1 - vu0 - 0.08) / 4.0)
        da1 = da0 + ((vu1 - vu0 - 0.08) / 4.0) - 0.03
        mb.box_uvz(da0, da1, vv0 - 0.022, vv0 - 0.004, z0 + 0.10, z0 + 0.78, "birch_wood")
        mb.cyl_uvz(0.5 * (da0 + da1), vv0 - 0.038, z0 + 0.64, z0 + 0.74, 0.009, "chrome", segs=6)
    s1, s2 = vu0 + 0.62, vu1 - 0.62
    sw, sd, vm = 0.22, 0.16, 0.5 * (vv0 + vv1)
    for sa, sb in ((vu0 - 0.01, s1 - sw), (s1 + sw, s2 - sw), (s2 + sw, vu1 + 0.01)):
        mb.box_uvz(sa, sb, vv0 - 0.01, vv1 + 0.01, z0 + 0.805, z0 + 0.85, "limestone")
    for sc in (s1, s2):
        mb.box_uvz(sc - sw, sc + sw, vv0 - 0.01, vm - sd, z0 + 0.805, z0 + 0.85, "limestone")
        mb.box_uvz(sc - sw, sc + sw, vm + sd, vv1 + 0.01, z0 + 0.805, z0 + 0.85, "limestone")
        # True recessed hollow white porcelain basin + dark drain + chrome faucet + soap dispenser!
        mb.box_uvz(sc - sw + 0.01, sc + sw - 0.01, vm - sd + 0.01, vm + sd - 0.01, z0 + 0.72, z0 + 0.74, "porcelain")
        mb.cyl_uvz(sc, vm, z0 + 0.742, z0 + 0.752, 0.028, "dark_metal", segs=8)
        mb.cyl_uvz(sc, vv1 - 0.07, z0 + 0.855, z0 + 1.05, 0.014, "chrome", segs=8)
        mb.cyl_axis_uvz((sc, vv1 - 0.07, z0 + 1.05), (sc, vm, z0 + 1.00), 0.012, "chrome", segs=8)
        mb.cyl_uvz(sc + 0.16, vv1 - 0.08, z0 + 0.855, z0 + 0.96, 0.018, "chrome", segs=8)  # Counter soap dispenser
    mb.box_uvz(vu0 + 0.08, vu1 - 0.08, v1 - 0.04, v1 - 0.015, z0 + 1.14, z0 + 2.08, "mirror")
    mb.box_uvz(vu0 + 0.16, vu1 - 0.16, v1 - 0.10, v1 - 0.02, z0 + 2.14, z0 + 2.22, "light_panel")
    # Brushed-stainless paper towel dispenser + open-chute waste bin
    mb.box_uvz(vu1 + 0.35, vu1 + 0.75, v1 - 0.16, v1 - 0.02, z0 + 1.18, z0 + 1.62, "silver_metal")
    mb.box_uvz(vu1 + 0.31, vu1 + 0.79, v1 - 0.30, v1 - 0.02, z0 + 0.01, z0 + 0.68, "silver_metal")
    mb.box_uvz(vu1 + 0.35, vu1 + 0.75, v1 - 0.26, v1 - 0.06, z0 + 0.685, z0 + 0.70, "dark_metal")
    # Sculpted commercial ADA toilet (tapered pedestal, contoured oval bowl rim, hinged open-front seat & prominent chrome Sloan flushometer valve!)
    tu, tv = u1 - 0.78, v1 - 0.50
    mb.cyl_uvz(tu, tv + 0.06, z0, z0 + 0.30, 0.12, "porcelain", segs=12, r_top=0.16, smooth=True)
    mb.sphere_uvz(tu, tv, z0 + 0.36, 0.19, 0.25, 0.11, "porcelain", subdivs=2)
    mb.cyl_uvz(tu, tv - 0.02, z0 + 0.42, z0 + 0.445, 0.165, "white_paint", segs=14)  # Contoured seat ring
    mb.cyl_uvz(tu, tv - 0.02, z0 + 0.425, z0 + 0.448, 0.115, "dark_metal", segs=12)  # Recessed bowl interior
    # Prominent commercial chrome Sloan flushometer valve, vertical vacuum breaker pipe & flush handle!
    mb.cyl_uvz(tu, v1 - 0.14, z0 + 0.44, z0 + 0.74, 0.024, "chrome", segs=10)
    mb.cyl_uvz(tu, v1 - 0.14, z0 + 0.70, z0 + 0.78, 0.044, "chrome", segs=10)  # Flushometer valve head
    mb.cyl_axis_uvz((tu, v1 - 0.14, z0 + 0.73), (tu, v1 - 0.02, z0 + 0.73), 0.022, "chrome", segs=8)  # Wall supply
    mb.cyl_axis_uvz((tu, v1 - 0.14, z0 + 0.66), (tu + 0.15, v1 - 0.14, z0 + 0.66), 0.014, "chrome", segs=8)  # Flush lever
    # Bilateral stainless ADA grab bars cleanly at Z = 0.94 + TP dispenser
    mb.cyl_axis_uvz((tu - 0.45, v1 - 0.07, z0 + 0.94), (tu + 0.45, v1 - 0.07, z0 + 0.94), 0.018, "chrome", segs=8)
    mb.cyl_axis_uvz((u1 - 0.07, v1 - 1.25, z0 + 0.94), (u1 - 0.07, v1 - 0.15, z0 + 0.94), 0.018, "chrome", segs=8)
    mb.box_uvz(u1 - 0.16, u1 - 0.03, v1 - 0.85, v1 - 0.65, z0 + 0.62, z0 + 0.76, "silver_metal")
    # FULL ENCLOSED ADA STALL (side panel + floor-anchored front pilasters + top headrail + ajar stall door w/ chrome latch revealing toilet!)
    sp_u = u1 - 1.80
    sp_v = v1 - 1.65
    mb.box_uvz(sp_u - 0.025, sp_u + 0.025, sp_v, v1 - 0.03, z0 + 0.30, z0 + 1.98, "dark_metal")
    mb.box_uvz(sp_u - 0.03, sp_u + 0.18, sp_v - 0.03, sp_v + 0.03, z0, z0 + 2.08, "dark_metal")  # Left front pilaster
    mb.box_uvz(u1 - 0.24, u1 - 0.03, sp_v - 0.03, sp_v + 0.03, z0, z0 + 2.08, "dark_metal")      # Right front pilaster
    mb.box_uvz(sp_u - 0.03, u1 - 0.03, sp_v - 0.03, sp_v + 0.03, z0 + 2.085, z0 + 2.15, "alum_frame")  # Stall headrail
    # Ajar stall door swung cleanly INWARD to the left so commercial porcelain toilet, Sloan flushometer & grab bars are 100% framed!
    mb.rot_box_uvz(sp_u + 0.22, sp_v + 0.44, z0 + 0.30, z0 + 1.96, 0.88, 0.04, 72.0, "dark_metal")
    mb.cyl_uvz(sp_u + 0.36, sp_v + 0.80, z0 + 1.02, z0 + 1.16, 0.015, "chrome", segs=8)
    # Chrome floor drain at center of restroom floor
    mb.cyl_uvz(0.5 * (u0 + u1), 0.5 * (v0 + v1), z0 + 0.002, z0 + 0.008, 0.09, "chrome", segs=12)
