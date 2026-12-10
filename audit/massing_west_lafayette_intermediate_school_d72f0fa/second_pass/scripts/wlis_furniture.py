"""Modular 0/0-SAT architectural furniture primitives for Rank 229: WLIS (1:1 Schmidt Associates photos)."""
import math


def add_birch_cubby_bank(mb, u0, u1, v_back, depth, facing_sign, z0=0.02):
    """Full-wall birch classroom cubbies/coat lockers with upper cabinets & toe-kick (schmidt_interior_classroom.jpg)."""
    v_lo = v_back if facing_sign > 0 else v_back - depth
    v_hi = v_back + depth if facing_sign > 0 else v_back
    n_bays = max(3, int((u1 - u0) / 0.56))
    bw = (u1 - u0) / n_bays
    # Recessed dark toe-kick & back panel
    mb.box_uvz(u0 + 0.04, u1 - 0.04, v_lo + 0.04, v_hi - 0.04, z0, z0 + 0.10, "dark_metal")
    vb0, vb1 = (v_lo, v_lo + 0.03) if facing_sign > 0 else (v_hi - 0.03, v_hi)
    mb.box_uvz(u0, u1, vb0, vb1, z0 + 0.11, z0 + 2.15, "birch_wood")
    # Bench seat, mid coat shelf, top upper-cabinet deck
    mb.box_uvz(u0, u1, v_lo, v_hi, z0 + 0.42, z0 + 0.46, "birch_wood")
    mb.box_uvz(u0, u1, v_lo + 0.035, v_hi, z0 + 1.50, z0 + 1.54, "birch_wood")
    mb.box_uvz(u0, u1, v_lo, v_hi, z0 + 2.16, z0 + 2.20, "birch_wood")
    # Vertical cubby dividers & upper cabinet doors w/ sleek chrome pulls
    for i in range(n_bays + 1):
        du = u0 + i * bw
        mb.box_uvz(du - 0.015, du + 0.015, v_lo + 0.035, v_hi, z0 + 0.47, z0 + 1.49, "birch_wood")
        mb.box_uvz(du - 0.015, du + 0.015, v_lo + 0.035, v_hi, z0 + 1.55, z0 + 2.15, "birch_wood")
    v_door0 = v_hi + 0.008 if facing_sign > 0 else v_lo - 0.032
    v_door1 = v_hi + 0.032 if facing_sign > 0 else v_lo - 0.008
    v_pull = v_hi + 0.052 if facing_sign > 0 else v_lo - 0.052
    for i in range(n_bays):
        da0, da1 = u0 + i * bw + 0.025, u0 + (i + 1) * bw - 0.025
        mb.box_uvz(da0, da1, v_door0, v_door1, z0 + 1.56, z0 + 2.14, "birch_wood")
        mb.cyl_uvz(0.5 * (da0 + da1), v_pull, z0 + 1.66, z0 + 1.80, 0.009, "chrome", segs=6)


def add_cantilever_chair(mb, cu, cv, yaw_deg=0.0, z0=0.02, seat_mat="dark_metal"):
    """Curved ergonomic black classroom cantilever chair (zero overlapping boxes)."""
    r = math.radians(yaw_deg)
    c, s = math.cos(r), math.sin(r)

    def pt(lu, lv):
        return cu + lu * c - lv * s, cv + lu * s + lv * c

    # Sled legs
    for lu in (-0.19, 0.19):
        p_f = (*pt(lu, 0.18), z0 + 0.018)
        p_b = (*pt(lu, -0.18), z0 + 0.018)
        p_t = (*pt(lu, 0.16), z0 + 0.43)
        mb.cyl_axis_uvz(p_f, p_b, 0.014, "chrome", segs=6)
        mb.cyl_axis_uvz(p_f, p_t, 0.014, "chrome", segs=6)
    # Contoured seat & curved backrest
    mb.rot_box_uvz(*pt(0.0, 0.0), z0 + 0.44, z0 + 0.48, 0.42, 0.40, yaw_deg, seat_mat)
    mb.rot_box_uvz(*pt(0.0, -0.19), z0 + 0.50, z0 + 0.80, 0.40, 0.045, yaw_deg, seat_mat)


def add_student_desk_pod(mb, cu, cv, z0=0.02, with_chromebooks=True):
    """Collaborative 4-desk maple student pod with 4 cantilever chairs & open Chromebooks."""
    for du, dv, yaw in ((-0.46, -0.36, 0.0), (0.46, -0.36, 0.0), (-0.46, 0.36, 180.0), (0.46, 0.36, 180.0)):
        xu, xv = cu + du, cv + dv
        # Maple desk top (0.84 x 0.62 m) + 4 slim chrome legs
        mb.box_uvz(xu - 0.42, xu + 0.42, xv - 0.31, xv + 0.31, z0 + 0.68, z0 + 0.72, "birch_wood")
        for lu in (-0.36, 0.36):
            for lv in (-0.25, 0.25):
                mb.cyl_uvz(xu + lu, xv + lv, z0, z0 + 0.675, 0.018, "chrome", segs=6)
        # Chair pulled slightly back
        cy_off = -0.52 if dv < 0 else 0.52
        add_cantilever_chair(mb, xu, xv + cy_off, yaw_deg=yaw, z0=z0)
        # Open Chromebook on 2 diagonal desks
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


def add_stem_lab_table(mb, cu, cv, z0=0.02):
    """Mobile maple STEM/Science lab table with 4 round birch/steel stools (schmidt_interior_science_classroom.jpg)."""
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


def add_stem_casework_wall(mb, u0, u1, v_back, depth, facing_sign, z0=0.02):
    """Birch STEM lab cabinets, dark epoxy countertop & twin hollow recessed stainless sinks."""
    v_lo = v_back if facing_sign > 0 else v_back - depth
    v_hi = v_back + depth if facing_sign > 0 else v_back
    mb.box_uvz(u0 + 0.04, u1 - 0.04, v_lo + 0.04, v_hi - 0.04, z0, z0 + 0.10, "dark_metal")
    mb.box_uvz(u0, u1, v_lo, v_hi, z0 + 0.11, z0 + 0.86, "birch_wood")
    # Dark epoxy countertop sliced cleanly around 2 hollow recessed stainless lab sinks!
    s1, s2 = u0 + (u1 - u0) * 0.32, u0 + (u1 - u0) * 0.68
    sw, sd = 0.24, 0.18
    vm = 0.5 * (v_lo + v_hi)
    spans = [(u0, s1 - sw), (s1 + sw, s2 - sw), (s2 + sw, u1)]
    for sa, sb in spans:
        mb.box_uvz(sa, sb, v_lo - 0.01, v_hi + 0.01, z0 + 0.865, z0 + 0.91, "epoxy_lab")
    for sc in (s1, s2):
        # Front & back epoxy rims around sink opening
        mb.box_uvz(sc - sw, sc + sw, v_lo - 0.01, vm - sd, z0 + 0.865, z0 + 0.91, "epoxy_lab")
        mb.box_uvz(sc - sw, sc + sw, vm + sd, v_hi + 0.01, z0 + 0.865, z0 + 0.91, "epoxy_lab")
        # Genuine recessed hollow stainless basin + curved gooseneck lab faucet
        mb.box_uvz(sc - sw + 0.01, sc + sw - 0.01, vm - sd + 0.01, vm + sd - 0.01, z0 + 0.82, z0 + 0.84, "silver_metal")
        fv = (v_lo + 0.07) if facing_sign > 0 else (v_hi - 0.07)
        mb.cyl_uvz(sc, fv, z0 + 0.915, z0 + 1.18, 0.016, "chrome", segs=8)
        mb.cyl_axis_uvz((sc, fv, z0 + 1.18), (sc, vm, z0 + 1.12), 0.014, "chrome", segs=8)
    # Articulated cabinet door fronts & chrome pulls
    n_doors = max(4, int((u1 - u0) / 0.55))
    dw = (u1 - u0) / n_doors
    vd0 = v_hi + 0.008 if facing_sign > 0 else v_lo - 0.028
    vd1 = v_hi + 0.028 if facing_sign > 0 else v_lo - 0.008
    vp = v_hi + 0.044 if facing_sign > 0 else v_lo - 0.044
    for i in range(n_doors):
        mb.box_uvz(u0 + i * dw + 0.02, u0 + (i + 1) * dw - 0.02, vd0, vd1, z0 + 0.13, z0 + 0.84, "birch_wood")
        mb.cyl_uvz(u0 + (i + 0.5) * dw, vp, z0 + 0.72, z0 + 0.80, 0.009, "chrome", segs=6)


def add_cafe_lunch_table(mb, cu, cv, length=3.2, z0=0.02):
    """Iconic WLIS mobile folding cafeteria table with 10 black red-rimmed round stools (schmidt_interior_cafeteria.jpg)."""
    # White laminate tabletop + steel underframe
    mb.box_uvz(cu - length * 0.5, cu + length * 0.5, cv - 0.42, cv + 0.42, z0 + 0.72, z0 + 0.76, "white_paint")
    mb.box_uvz(cu - length * 0.44, cu + length * 0.44, cv - 0.06, cv + 0.06, z0 + 0.36, z0 + 0.42, "silver_metal")
    for lu in (-length * 0.38, 0.0, length * 0.38):
        mb.cyl_uvz(cu + lu, cv, z0, z0 + 0.715, 0.032, "silver_metal", segs=8)
    # 5 stools on each side: black seat + bright crimson rim + swing arm!
    for i in range(5):
        su = cu - length * 0.40 + i * (length * 0.80 / 4.0)
        for sgn in (-1.0, 1.0):
            sv = cv + sgn * 0.66
            mb.cyl_axis_uvz((su, cv + sgn * 0.07, z0 + 0.38), (su, sv, z0 + 0.40), 0.018, "silver_metal", segs=6)
            mb.cyl_uvz(su, sv, z0, z0 + 0.41, 0.022, "silver_metal", segs=6)
            mb.cyl_uvz(su, sv, z0 + 0.415, z0 + 0.44, 0.165, "pad_red", segs=12)
            mb.cyl_uvz(su, sv, z0 + 0.442, z0 + 0.462, 0.155, "dark_metal", segs=12)


def add_media_wave_bench(mb, cu, cv, yaw_deg=0.0, z0=0.02):
    """Sculptural red & charcoal two-tone curved Media Center lounge wave bench (schmidt_interior_media_center.jpg)."""
    r = math.radians(yaw_deg)
    c, s = math.cos(r), math.sin(r)
    for k in range(5):
        ang = math.radians(-40.0 + k * 20.0)
        lu = math.sin(ang) * 2.1
        lv = (1.0 - math.cos(ang)) * 1.15
        xu, xv = cu + lu * c - lv * s, cv + lu * s + lv * c
        seg_yaw = yaw_deg - math.degrees(ang)
        mat_s = "fabric_red" if k % 2 == 0 else "fabric_charcoal"
        mb.rot_box_uvz(xu, xv, z0, z0 + 0.44, 0.78, 0.72, seg_yaw, mat_s)
        mb.rot_box_uvz(xu - math.sin(math.radians(seg_yaw)) * 0.24, xv + math.cos(math.radians(seg_yaw)) * 0.24,
                       z0 + 0.445, z0 + 0.82, 0.74, 0.18, seg_yaw, mat_s)


def add_media_bookcase(mb, cu, cv, length=3.0, yaw_deg=0.0, z0=0.02):
    """Low birch library bookcase packed with colorful hardcover books (schmidt_interior_media_center.jpg)."""
    r = math.radians(yaw_deg)
    c, s = math.cos(r), math.sin(r)

    def pt(lu, lv):
        return cu + lu * c - lv * s, cv + lu * s + lv * c

    mb.rot_box_uvz(*pt(0.0, 0.0), z0, z0 + 0.08, length, 0.54, yaw_deg, "dark_metal")
    for shz in (0.09, 0.45, 0.81, 1.16):
        mb.rot_box_uvz(*pt(0.0, 0.0), z0 + shz, z0 + shz + 0.035, length, 0.56, yaw_deg, "birch_wood")
    for eu in (-length * 0.48, 0.0, length * 0.48):
        mb.rot_box_uvz(*pt(eu, 0.0), z0 + 0.128, z0 + 1.155, 0.04, 0.54, yaw_deg, "birch_wood")
    # Colorful book clusters on all 3 shelves
    b_mats = ("book_blue", "fabric_red", "book_gold", "book_green", "fabric_charcoal")
    for s_idx, shz in enumerate((0.13, 0.49, 0.85)):
        for b_idx in range(9):
            bu = -length * 0.42 + b_idx * (length * 0.84 / 8.0)
            if abs(bu) < 0.08:
                continue
            bh = 0.24 + ((b_idx + s_idx) % 3) * 0.035
            mb.rot_box_uvz(*pt(bu, 0.0), z0 + shz, z0 + shz + bh, 0.22, 0.36, yaw_deg, b_mats[(b_idx + s_idx) % 5])


def add_cello_bass_rack(mb, cu, cv, n_inst=5, yaw_deg=0.0, z0=0.02):
    """Birch wooden string-instrument rack lined with glossy sculpted cellos & upright double basses."""
    r = math.radians(yaw_deg)
    c, s = math.cos(r), math.sin(r)
    L = n_inst * 0.62 + 0.24

    def pt(lu, lv):
        return cu + lu * c - lv * s, cv + lu * s + lv * c

    # Birch rack frame (base deck, end uprights & upper neck rest rail)
    mb.rot_box_uvz(*pt(0.0, 0.0), z0, z0 + 0.06, L, 0.68, yaw_deg, "birch_wood")
    for eu in (-L * 0.48, L * 0.48):
        mb.rot_box_uvz(*pt(eu, -0.26), z0 + 0.065, z0 + 1.55, 0.05, 0.12, yaw_deg, "birch_wood")
    mb.rot_box_uvz(*pt(0.0, -0.26), z0 + 1.44, z0 + 1.52, L - 0.08, 0.06, yaw_deg, "birch_wood")
    # Sculpted mahogany cellos/basses standing cleanly inside each slot
    for i in range(n_inst):
        iu = -L * 0.5 + 0.43 + i * 0.62
        # Endpin, lower bout, upper bout, neck/fingerboard & scroll
        mb.cyl_uvz(*pt(iu, 0.04), z0 + 0.065, z0 + 0.24, 0.012, "chrome", segs=6)
        mb.sphere_uvz(*pt(iu, 0.04), z0 + 0.52, 0.21, 0.11, 0.28, "violin_wood", subdivs=2, yaw_deg=yaw_deg)
        mb.sphere_uvz(*pt(iu, 0.02), z0 + 0.90, 0.16, 0.095, 0.22, "violin_wood", subdivs=2, yaw_deg=yaw_deg)
        mb.rot_box_uvz(*pt(iu, -0.02), z0 + 1.12, z0 + 1.62, 0.045, 0.04, yaw_deg, "dark_metal")
        mb.sphere_uvz(*pt(iu, -0.02), z0 + 1.68, 0.035, 0.04, 0.05, "violin_wood", subdivs=1, yaw_deg=yaw_deg)


def add_orchestra_chair_stand(mb, cu, cv, yaw_deg=0.0, z0=0.02):
    """Musician chair + angled black sheet-music stand with white sheet music."""
    add_cantilever_chair(mb, cu, cv, yaw_deg=yaw_deg, z0=z0)
    r = math.radians(yaw_deg)
    su, sv = cu - math.sin(r) * 0.72, cv + math.cos(r) * 0.72
    mb.cyl_uvz(su, sv, z0, z0 + 0.04, 0.18, "dark_metal", segs=8)
    mb.cyl_uvz(su, sv, z0 + 0.045, z0 + 1.02, 0.015, "dark_metal", segs=6)
    mb.rot_box_uvz(su, sv, z0 + 1.03, z0 + 1.34, 0.48, 0.03, yaw_deg, "dark_metal")
    mb.rot_box_uvz(su + math.sin(r) * 0.02, sv - math.cos(r) * 0.02, z0 + 1.07, z0 + 1.31, 0.38, 0.01, yaw_deg, "white_paint")


def add_restroom_fixtures(mb, u0, u1, v0, v1, z0=0.02):
    """4-Wall ADA student restroom fixtures: hollow porcelain undermount sinks, Sloan flushometer toilet, grab bars, mirror & stainless towel/bin."""
    # Twin-basin vanity cleanly centered on the solid v1 north wall!
    vu0, vu1, vv0, vv1 = u0 + 0.35, u0 + 2.55, v1 - 0.62, v1 - 0.04
    mb.box_uvz(vu0, vu1, vv0, vv1, z0, z0 + 0.80, "birch_wood")
    # Articulated birch vanity cabinet doors & chrome pulls
    for di in range(4):
        da0 = vu0 + 0.04 + di * ((vu1 - vu0 - 0.08) / 4.0)
        da1 = da0 + ((vu1 - vu0 - 0.08) / 4.0) - 0.03
        mb.box_uvz(da0, da1, vv0 - 0.022, vv0 - 0.004, z0 + 0.10, z0 + 0.78, "birch_wood")
        mb.cyl_uvz(0.5 * (da0 + da1), vv0 - 0.038, z0 + 0.64, z0 + 0.74, 0.009, "chrome", segs=6)
    # Solid-surface countertop sliced cleanly around 2 hollow recessed porcelain undermount bowls!
    s1, s2 = vu0 + 0.62, vu1 - 0.62
    sw, sd, vm = 0.21, 0.16, 0.5 * (vv0 + vv1)
    for sa, sb in ((vu0 - 0.01, s1 - sw), (s1 + sw, s2 - sw), (s2 + sw, vu1 + 0.01)):
        mb.box_uvz(sa, sb, vv0 - 0.01, vv1 + 0.01, z0 + 0.805, z0 + 0.85, "limestone")
    for sc in (s1, s2):
        mb.box_uvz(sc - sw, sc + sw, vv0 - 0.01, vm - sd, z0 + 0.805, z0 + 0.85, "limestone")
        mb.box_uvz(sc - sw, sc + sw, vm + sd, vv1 + 0.01, z0 + 0.805, z0 + 0.85, "limestone")
        # True hollow recessed white porcelain basin + dark drain + chrome gooseneck faucet
        mb.box_uvz(sc - sw + 0.01, sc + sw - 0.01, vm - sd + 0.01, vm + sd - 0.01, z0 + 0.74, z0 + 0.76, "porcelain")
        mb.cyl_uvz(sc, vm, z0 + 0.762, z0 + 0.77, 0.025, "dark_metal", segs=8)
        mb.cyl_uvz(sc, vv1 - 0.07, z0 + 0.855, z0 + 1.04, 0.014, "chrome", segs=8)
        mb.cyl_axis_uvz((sc, vv1 - 0.07, z0 + 1.04), (sc, vm, z0 + 0.99), 0.012, "chrome", segs=8)
    # Frameless mirror + glowing LED vanity bar cleanly on solid v1 wall!
    mb.box_uvz(vu0 + 0.08, vu1 - 0.08, v1 - 0.04, v1 - 0.015, z0 + 1.14, z0 + 2.08, "mirror")
    mb.box_uvz(vu0 + 0.16, vu1 - 0.16, v1 - 0.10, v1 - 0.02, z0 + 2.14, z0 + 2.22, "light_panel")
    # Brushed-stainless paper towel dispenser + open-chute waste bin clearly visible between vanity & stall on v1 wall!
    mb.box_uvz(vu1 + 0.38, vu1 + 0.78, v1 - 0.16, v1 - 0.02, z0 + 1.18, z0 + 1.62, "silver_metal")
    mb.box_uvz(vu1 + 0.34, vu1 + 0.82, v1 - 0.30, v1 - 0.02, z0 + 0.01, z0 + 0.68, "silver_metal")
    mb.box_uvz(vu1 + 0.38, vu1 + 0.78, v1 - 0.26, v1 - 0.06, z0 + 0.685, z0 + 0.70, "dark_metal")
    # Commercial ADA toilet w/ Sloan chrome flushometer cleanly visible on right side of stall!
    tu, tv = u1 - 0.72, v1 - 0.46
    mb.cyl_uvz(tu, tv, z0, z0 + 0.40, 0.16, "porcelain", segs=12, r_top=0.20, smooth=True)
    mb.sphere_uvz(tu, tv - 0.04, z0 + 0.40, 0.19, 0.24, 0.06, "porcelain", subdivs=2)
    mb.cyl_uvz(tu, v1 - 0.12, z0 + 0.42, z0 + 0.68, 0.024, "chrome", segs=8)
    mb.cyl_axis_uvz((tu, v1 - 0.12, z0 + 0.64), (tu + 0.12, v1 - 0.12, z0 + 0.64), 0.014, "chrome", segs=6)
    # Stainless ADA rear & side grab bars cleanly at Z = 0.92 (24 cm above flushometer!) + chrome TP holder
    mb.cyl_axis_uvz((tu - 0.45, v1 - 0.07, z0 + 0.92), (tu + 0.45, v1 - 0.07, z0 + 0.92), 0.018, "chrome", segs=8)
    mb.cyl_axis_uvz((u1 - 0.07, v1 - 1.20, z0 + 0.92), (u1 - 0.07, v1 - 0.15, z0 + 0.92), 0.018, "chrome", segs=8)
    mb.box_uvz(u1 - 0.16, u1 - 0.03, v1 - 0.85, v1 - 0.65, z0 + 0.62, z0 + 0.76, "silver_metal")
    # Privacy stall partition separating towel/vanity & ADA toilet (cleanly angled/sized so toilet is proud in frame!)
    mb.box_uvz(u1 - 1.65, u1 - 1.60, v1 - 1.25, v1 - 0.03, z0 + 0.30, z0 + 1.98, "dark_metal")
    mb.cyl_uvz(u1 - 1.625, v1 - 1.20, z0, z0 + 0.295, 0.022, "chrome", segs=6)
