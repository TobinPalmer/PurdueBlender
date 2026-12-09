"""
Reusable museum-grade veterinary, livestock handling, and clinical interior fixtures for BRFM (R175).
All geometry strictly 0-SAT and matched to official PVM Virtual Tour photography.
"""
import math


def _add_ajar_leaf(mg, obj, uc, vc, zf, ang_deg, width, h_dr, door_mat, vision):
    """Propped-open 3D door leaf w/ optional recessed vision lite, dual stainless kickplates, chrome lever & hinges (0 SAT!)."""
    ar = math.radians(ang_deg)
    ca, sa = math.cos(ar), math.sin(ar)

    def lpt(du, dv, dz):
        return (uc + du * ca - dv * sa, vc + du * sa + dv * ca, zf + dz)

    a0, a1 = 0.028, max(0.45, width - 0.04)
    if vision and (a1 - a0) > 0.62:
        vw0, vw1 = a0 + 0.5 * (a1 - a0) - 0.19, a0 + 0.5 * (a1 - a0) + 0.19
        mg.box_rot(obj, door_mat, uc, vc, zf + 0.024, zf + 1.24, ang_deg, a0, a1, -0.022, 0.022)
        mg.box_rot(obj, door_mat, uc, vc, zf + 1.94, zf + h_dr - 0.008, ang_deg, a0, a1, -0.022, 0.022)
        mg.box_rot(obj, door_mat, uc, vc, zf + 1.246, zf + 1.934, ang_deg, a0, vw0, -0.022, 0.022)
        mg.box_rot(obj, door_mat, uc, vc, zf + 1.246, zf + 1.934, ang_deg, vw1, a1, -0.022, 0.022)
        mg.quad_glass_outward(obj, "glass_clear",
                              lpt(vw0 + 0.008, 0.0, 1.254), lpt(vw1 - 0.008, 0.0, 1.254),
                              lpt(vw1 - 0.008, 0.0, 1.926), lpt(vw0 + 0.008, 0.0, 1.926))
    else:
        mg.box_rot(obj, door_mat, uc, vc, zf + 0.024, zf + h_dr - 0.008, ang_deg, a0, a1, -0.022, 0.022)
    # Brushed stainless bottom kickplates & tubular chrome lever handles on BOTH faces + overhead closer bar!
    mg.box_rot(obj, "stainless", uc, vc, zf + 0.032, zf + 0.28, ang_deg, a0 + 0.03, a1 - 0.03, 0.025, 0.033)
    mg.box_rot(obj, "stainless", uc, vc, zf + 0.032, zf + 0.28, ang_deg, a0 + 0.03, a1 - 0.03, -0.033, -0.025)
    mg.box_rot(obj, "chrome", uc, vc, zf + 0.98, zf + 1.02, ang_deg, a1 - 0.16, a1 - 0.05, 0.028, 0.068)
    mg.box_rot(obj, "chrome", uc, vc, zf + 0.98, zf + 1.02, ang_deg, a1 - 0.16, a1 - 0.05, -0.068, -0.028)
    mg.box_rot(obj, "stainless", uc, vc, zf + h_dr - 0.11, zf + h_dr - 0.04, ang_deg, a0 + 0.08, a0 + 0.34, 0.026, 0.058)
    for hz in (0.34, 1.08, 1.82):
        mg.cyl(obj, "chrome", *lpt(0.014, 0.0, 0.0)[:2], zf + hz - 0.04, zf + hz + 0.04, 0.010, segs=6)


def add_hospital_door(mg, obj, axis, coord, pos, zf, side=1, open_leaf=False,
                      door_mat="stainless", vision=True, plaque_mat="tex_suite", hw=0.52):
    """Cased hospital/office door w/ optional vision lite, kickplate, lever, propped-open ajar leaf & architectural room plaque."""
    h_dr = 2.16
    if axis == "u":
        mg.box(obj, "bronze_dark", coord - 0.088, coord + 0.088, pos - hw - 0.065, pos - hw, zf + 0.002, zf + h_dr + 0.065)
        mg.box(obj, "bronze_dark", coord - 0.088, coord + 0.088, pos + hw, pos + hw + 0.065, zf + 0.002, zf + h_dr + 0.065)
        mg.box(obj, "bronze_dark", coord - 0.088, coord + 0.088, pos - hw + 0.004, pos + hw - 0.004, zf + h_dr + 0.004, zf + h_dr + 0.065)
        if open_leaf is False:
            if vision:
                mg.box(obj, door_mat, coord - 0.024, coord + 0.024, pos - hw + 0.008, pos + hw - 0.008, zf + 0.008, zf + 1.24)
                mg.box(obj, door_mat, coord - 0.024, coord + 0.024, pos - hw + 0.008, pos + hw - 0.008, zf + 1.94, zf + h_dr - 0.004)
                mg.box(obj, door_mat, coord - 0.024, coord + 0.024, pos - hw + 0.008, pos - 0.22, zf + 1.246, zf + 1.934)
                mg.box(obj, door_mat, coord - 0.024, coord + 0.024, pos + 0.22, pos + hw - 0.008, zf + 1.246, zf + 1.934)
                mg.quad_glass_outward(obj, "glass_clear", (coord, pos - 0.21, zf + 1.254), (coord, pos + 0.21, zf + 1.254),
                                      (coord, pos + 0.21, zf + 1.926), (coord, pos - 0.21, zf + 1.926))
            else:
                mg.box(obj, door_mat, coord - 0.024, coord + 0.024, pos - hw + 0.008, pos + hw - 0.008, zf + 0.008, zf + h_dr - 0.004)
            mg.box(obj, "stainless", coord + 0.032, coord + 0.040, pos - hw + 0.04, pos + hw - 0.04, zf + 0.02, zf + 0.28)
            mg.box(obj, "stainless", coord - 0.040, coord - 0.032, pos - hw + 0.04, pos + hw - 0.04, zf + 0.02, zf + 0.28)
            hx = coord + (0.036 if side > 0 else -0.072)
            mg.box(obj, "chrome", hx, hx + 0.036, pos + 0.26, pos + 0.38, zf + 0.98, zf + 1.02)
        elif open_leaf != "none":
            s_sgn = (1 if open_leaf > 0 else -1) if isinstance(open_leaf, (int, float)) and not isinstance(open_leaf, bool) else (-1 if side > 0 else 1)
            leaf_w = min(1.06, 2.0 * hw - 0.04)
            ang = 90.0 - s_sgn * 74.0
            _add_ajar_leaf(mg, obj, coord + s_sgn * 0.105, pos - hw + 0.03, zf, ang, leaf_w, h_dr, door_mat, vision)
        if plaque_mat:
            px = coord + (0.088 if side > 0 else -0.104)
            mg.box(obj, "bronze_dark", px, px + 0.016, pos + hw + 0.14, pos + hw + 0.44, zf + 1.44, zf + 1.66)
            qx = coord + (0.114 if side > 0 else -0.114)
            if side > 0:
                mg.quad_uv(obj, plaque_mat, (qx, pos + hw + 0.15, zf + 1.45), (qx, pos + hw + 0.43, zf + 1.45),
                           (qx, pos + hw + 0.43, zf + 1.65), (qx, pos + hw + 0.15, zf + 1.65))
            else:
                mg.quad_uv(obj, plaque_mat, (qx, pos + hw + 0.43, zf + 1.45), (qx, pos + hw + 0.15, zf + 1.45),
                           (qx, pos + hw + 0.15, zf + 1.65), (qx, pos + hw + 0.43, zf + 1.65))
    else:
        mg.box(obj, "bronze_dark", pos - hw - 0.065, pos - hw, coord - 0.088, coord + 0.088, zf + 0.002, zf + h_dr + 0.065)
        mg.box(obj, "bronze_dark", pos + hw, pos + hw + 0.065, coord - 0.088, coord + 0.088, zf + 0.002, zf + h_dr + 0.065)
        mg.box(obj, "bronze_dark", pos - hw + 0.004, pos + hw - 0.004, coord - 0.088, coord + 0.088, zf + h_dr + 0.004, zf + h_dr + 0.065)
        if open_leaf is False:
            if vision:
                mg.box(obj, door_mat, pos - hw + 0.008, pos + hw - 0.008, coord - 0.024, coord + 0.024, zf + 0.008, zf + 1.24)
                mg.box(obj, door_mat, pos - hw + 0.008, pos + hw - 0.008, coord - 0.024, coord + 0.024, zf + 1.94, zf + h_dr - 0.004)
                mg.box(obj, door_mat, pos - hw + 0.008, pos - 0.22, coord - 0.024, coord + 0.024, zf + 1.246, zf + 1.934)
                mg.box(obj, door_mat, pos + 0.22, pos + hw - 0.008, coord - 0.024, coord + 0.024, zf + 1.246, zf + 1.934)
                mg.quad_glass_outward(obj, "glass_clear", (pos - 0.21, coord, zf + 1.254), (pos + 0.21, coord, zf + 1.254),
                                      (pos + 0.21, coord, zf + 1.926), (pos - 0.21, coord, zf + 1.926))
            else:
                mg.box(obj, door_mat, pos - hw + 0.008, pos + hw - 0.008, coord - 0.024, coord + 0.024, zf + 0.008, zf + h_dr - 0.004)
            mg.box(obj, "stainless", pos - hw + 0.04, pos + hw - 0.04, coord + 0.032, coord + 0.040, zf + 0.02, zf + 0.28)
            mg.box(obj, "stainless", pos - hw + 0.04, pos + hw - 0.04, coord - 0.040, coord - 0.032, zf + 0.02, zf + 0.28)
            hy = coord + (0.036 if side > 0 else -0.072)
            mg.box(obj, "chrome", pos + 0.26, pos + 0.38, hy, hy + 0.036, zf + 0.98, zf + 1.02)
        elif open_leaf != "none":
            s_sgn = (1 if open_leaf > 0 else -1) if isinstance(open_leaf, (int, float)) and not isinstance(open_leaf, bool) else (-1 if side > 0 else 1)
            leaf_w = min(1.06, 2.0 * hw - 0.04)
            ang = s_sgn * 74.0
            _add_ajar_leaf(mg, obj, pos - hw + 0.03, coord + s_sgn * 0.105, zf, ang, leaf_w, h_dr, door_mat, vision)
        if plaque_mat:
            py = coord + (0.088 if side > 0 else -0.104)
            mg.box(obj, "bronze_dark", pos + hw + 0.14, pos + hw + 0.44, py, py + 0.016, zf + 1.44, zf + 1.66)
            qy = coord + (0.114 if side > 0 else -0.114)
            if side > 0:
                mg.quad_uv(obj, plaque_mat, (pos + hw + 0.43, qy, zf + 1.45), (pos + hw + 0.15, qy, zf + 1.45),
                           (pos + hw + 0.15, qy, zf + 1.65), (pos + hw + 0.43, qy, zf + 1.65))
            else:
                mg.quad_uv(obj, plaque_mat, (pos + hw + 0.15, qy, zf + 1.45), (pos + hw + 0.43, qy, zf + 1.45),
                           (pos + hw + 0.43, qy, zf + 1.65), (pos + hw + 0.15, qy, zf + 1.65))


def add_partition(mg, obj, axis, coord, a0, a1, zf, zc, doors=None, wall_mat="wall_cmu", cove_sides=(1, -1)):
    """Full-height interior partition cleanly split around cased doors + coved baseboards (0 SAT!)."""
    doors = sorted(doors or [], key=lambda d: d[0])
    h_dr = 2.16
    segs = []
    cur = a0
    for d in doors:
        dp, side, open_leaf, door_mat, vision, plaque_mat = d[:6]
        hw = d[6] if len(d) > 6 else 0.52
        da, db = dp - hw - 0.072, dp + hw + 0.072
        if da > cur + 0.02:
            segs.append((cur, da))
        if axis == "u":
            mg.box(obj, wall_mat, coord - 0.07, coord + 0.07, da + 0.006, db - 0.006, zf + h_dr + 0.072, zc)
        else:
            mg.box(obj, wall_mat, da + 0.006, db - 0.006, coord - 0.07, coord + 0.07, zf + h_dr + 0.072, zc)
        add_hospital_door(mg, obj, axis, coord, dp, zf, side, open_leaf, door_mat, vision, plaque_mat, hw=hw)
        cur = db
    if a1 > cur + 0.02:
        segs.append((cur, a1))
    for sa, sb in segs:
        if axis == "u":
            mg.box(obj, wall_mat, coord - 0.07, coord + 0.07, sa, sb, zf + 0.002, zc)
            for cs in cove_sides:
                c0, c1 = (coord + 0.074, coord + 0.088) if cs > 0 else (coord - 0.088, coord - 0.074)
                mg.box(obj, "epoxy_cove", c0, c1, sa + 0.01, sb - 0.01, zf + 0.024, zf + 0.14)
        else:
            mg.box(obj, wall_mat, sa, sb, coord - 0.07, coord + 0.07, zf + 0.002, zc)
            for cs in cove_sides:
                c0, c1 = (coord + 0.074, coord + 0.088) if cs > 0 else (coord - 0.088, coord - 0.074)
                mg.box(obj, "epoxy_cove", sa + 0.01, sb - 0.01, c0, c1, zf + 0.024, zf + 0.14)


_SEEN_POSTS = set()


def add_cattle_fence_seg(mg, obj, p0_uv, p1_uv, zf, height=1.78, solid_kick=0.58, posts=True):
    """Authentic BRFM heavy galvanized 5-bar tubular steel cattle fence w/ solid sheet-metal lower kick panel & rubber post boots!"""
    u0, v0 = p0_uv
    u1, v1 = p1_uv
    du, dv = u1 - u0, v1 - v0
    L = math.hypot(du, dv)
    if L < 0.20:
        return
    ang = math.degrees(math.atan2(dv, du))
    uc, vc = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    if posts:
        for px, py in [(u0, v0), (u1, v1)]:
            pk = (obj, round(px, 2), round(py, 2))
            if pk in _SEEN_POSTS:
                continue
            _SEEN_POSTS.add(pk)
            mg.cyl(obj, "rubber_black", px, py, zf + 0.004, zf + 0.12, 0.068, segs=12)
            mg.cyl(obj, "galvanized", px, py, zf + 0.124, zf + height + 0.08, 0.056, segs=12)
    # Solid galvanized lower sheet-metal kick panel (prevents hooves catching — exact match to BRFM photos!)
    if solid_kick > 0.10:
        mg.box_rot(obj, "galvanized", uc, vc, zf + 0.08, zf + solid_kick, ang, -0.5 * L + 0.08, 0.5 * L - 0.08, -0.022, 0.022)
    # 5 heavy horizontal galvanized tubular rails above kick panel
    z_start = max(0.32, solid_kick + 0.14)
    n_rails = 5
    for ri in range(n_rails):
        rz = zf + z_start + ri * ((height - z_start) / max(1, n_rails - 1))
        mg.pipe(obj, "galvanized", (u0, v0, rz), (u1, v1, rz), 0.026, segs=8)
    # Vertical stiffener pickets for long panels
    if L > 2.2:
        n_mid = int(L / 1.45)
        for mi in range(1, n_mid):
            t = mi / n_mid
            mx, my = u0 + du * t, v0 + dv * t
            mg.pipe(obj, "galvanized", (mx, my, zf + solid_kick + 0.02), (mx, my, zf + height), 0.020, segs=6)


def add_headgate_stanchion(mg, obj, uc, vc, zf, ang_deg=0.0):
    """Signature BRFM heavy galvanized cattle headgate stanchion w/ matte-black molded top cap (pvm_int_cattle_stalls_01.jpg)!"""
    ar = math.radians(ang_deg)
    ca, sa = math.cos(ar), math.sin(ar)

    def lpt(du, dv, dz):
        return (uc + du * ca - dv * sa, vc + du * sa + dv * ca, zf + dz)

    # Heavy tubular outer frame posts (width = 0.96 m, height = 1.96 m)
    for sx in (-0.46, 0.46):
        mg.cyl(obj, "rubber_black", *lpt(sx, 0.0, 0.0)[:2], zf + 0.004, zf + 0.10, 0.062, segs=10)
        mg.cyl(obj, "galvanized", *lpt(sx, 0.0, 0.0)[:2], zf + 0.104, zf + 1.88, 0.048, segs=10)
    # Twin vertical head-catch clamping bars + lower kick bar
    for sx in (-0.18, 0.18):
        mg.pipe(obj, "galvanized", lpt(sx, 0.0, 0.14), lpt(sx, 0.0, 1.82), 0.032, segs=8)
    mg.box_rot(obj, "galvanized", uc, vc, zf + 0.08, zf + 0.24, ang_deg, -0.42, 0.42, -0.055, 0.055)
    # Iconic matte-black molded protective top headgate housing!
    mg.box_rot(obj, "steel_dark", uc, vc, zf + 1.86, zf + 2.08, ang_deg, -0.52, 0.52, -0.14, 0.14)
    # Side manual release lever arm
    mg.pipe(obj, "galvanized", lpt(0.46, 0.0, 1.38), lpt(0.68, 0.22, 1.56), 0.018, segs=6)


def add_trench_grate(mg, obj, u0, u1, v0, v1, zf):
    """Flush stainless slotted floor washdown trench drain (0 SAT!)."""
    mg.box(obj, "steel_dark", u0, u1, v0, v1, zf + 0.002, zf + 0.007)
    long_v = (v1 - v0) >= (u1 - u0)
    if long_v:
        mg.box(obj, "stainless", u0 - 0.03, u0 - 0.004, v0, v1, zf + 0.004, zf + 0.016)
        mg.box(obj, "stainless", u1 + 0.004, u1 + 0.03, v0, v1, zf + 0.004, zf + 0.016)
        n = max(8, int((v1 - v0) / 0.22))
        for i in range(n):
            vy = v0 + 0.06 + i * ((v1 - v0 - 0.12) / max(1, n - 1))
            mg.box(obj, "stainless", u0 + 0.004, u1 - 0.004, vy - 0.035, vy + 0.035, zf + 0.009, zf + 0.016)
    else:
        mg.box(obj, "stainless", u0, u1, v0 - 0.03, v0 - 0.004, zf + 0.004, zf + 0.016)
        mg.box(obj, "stainless", u0, u1, v1 + 0.004, v1 + 0.03, zf + 0.004, zf + 0.016)
        n = max(8, int((u1 - u0) / 0.22))
        for i in range(n):
            ux = u0 + 0.06 + i * ((u1 - u0 - 0.12) / max(1, n - 1))
            mg.box(obj, "stainless", ux - 0.035, ux + 0.035, v0 + 0.004, v1 - 0.004, zf + 0.009, zf + 0.016)


def add_red_hose_reel(mg, obj, uc, vc, zf, wall_dir="+V", z_mount=2.45):
    """Signature bright-red wall-mounted retractable washdown hose reel seen throughout BRFM barn & treatment photos!"""
    ang = {"-V": 0.0, "+V": 180.0, "-U": -90.0, "+U": 90.0}[wall_dir]
    ar = math.radians(ang)
    ca, sa = math.cos(ar), math.sin(ar)

    def lpt(du, dv, dz):
        return (uc + du * ca - dv * sa, vc + du * sa + dv * ca, zf + dz)

    mg.box_rot(obj, "steel_dark", uc, vc, zf + z_mount - 0.22, zf + z_mount + 0.22, ang, -0.18, 0.18, 0.012, 0.052)
    mg.box_rot(obj, "safety_red", uc, vc, zf + z_mount - 0.08, zf + z_mount + 0.08, ang, -0.14, 0.14, 0.058, 0.29)
    # Red drum cheeks + coiled black rubber hose
    for sx in (-0.11, 0.11):
        mg.pipe(obj, "safety_red", lpt(sx - 0.018, 0.24, z_mount), lpt(sx + 0.018, 0.24, z_mount), 0.26, segs=16)
    mg.pipe(obj, "rubber_black", lpt(-0.088, 0.24, z_mount), lpt(0.088, 0.24, z_mount), 0.22, segs=14)
    # Hanging hose tail + spray nozzle + yellow bumper stop
    mg.pipe(obj, "rubber_black", lpt(0.0, 0.34, z_mount - 0.18), lpt(0.0, 0.34, z_mount - 0.68), 0.018, segs=8)
    mg.cyl(obj, "safety_yellow", *lpt(0.0, 0.34, 0.0)[:2], zf + z_mount - 0.74, zf + z_mount - 0.68, 0.036, segs=10)
    mg.pipe(obj, "chrome", lpt(0.0, 0.34, z_mount - 0.74), lpt(0.0, 0.42, z_mount - 0.86), 0.016, 0.010, segs=8)


def add_unit_heater(mg, obj, uc, vc, z_ceil, ang_deg=0.0):
    """Hanging beige louvered ceiling hydronic unit heater (pvm_int_drive_through_01.jpg & pvm_int_cattle_stalls_01.jpg)!"""
    mg.box_rot(obj, "heater_beige", uc, vc, z_ceil - 0.96, z_ceil - 0.28, ang_deg, -0.40, 0.40, -0.34, 0.34)
    for li in range(5):
        zl = z_ceil - 0.88 + li * 0.12
        mg.box_rot(obj, "steel_dark", uc, vc, zl, zl + 0.03, ang_deg, -0.32, 0.32, 0.345, 0.38)
    for sx in (-0.30, 0.30):
        mg.pipe(obj, "chrome", (uc + sx, vc, z_ceil - 0.28), (uc + sx, vc, z_ceil - 0.008), 0.012, segs=6)


def add_surgical_lamp(mg, obj, uc, vc, z_ceil, z_head=2.55, arm_du=0.55, arm_dv=0.25):
    """Articulated white ceiling-mounted circular multi-LED veterinary surgical lamp (pvm_int_cattle_treatment_01.jpg & pvm_int_surgery_01.jpg)!"""
    mg.cyl(obj, "hdpe_white", uc, vc, z_ceil - 0.12, z_ceil - 0.008, 0.18, segs=14)
    mg.cyl(obj, "hdpe_white", uc, vc, z_head + 0.48, z_ceil - 0.125, 0.048, segs=12)
    mg.pipe(obj, "hdpe_white", (uc, vc, z_head + 0.50), (uc + arm_du * 0.55, vc + arm_dv * 0.55, z_head + 0.38), 0.032, segs=8)
    mg.pipe(obj, "hdpe_white", (uc + arm_du * 0.55, vc + arm_dv * 0.55, z_head + 0.38), (uc + arm_du, vc + arm_dv, z_head + 0.16), 0.026, segs=8)
    hx, hy = uc + arm_du, vc + arm_dv
    mg.oval_cyl(obj, "hdpe_white", hx, hy, z_head, z_head + 0.14, 0.38, 0.38, segs=18, ru_top=0.18, rv_top=0.18)
    mg.cyl(obj, "led_exam", hx, hy, z_head - 0.025, z_head - 0.004, 0.32, segs=16)
    mg.cyl(obj, "chrome", hx, hy, z_head - 0.14, z_head - 0.028, 0.018, segs=8)


def add_swivel_chair(mg, obj, uc, vc, zf, ang_deg=0.0, mat="chair_charcoal"):
    ang = math.radians(ang_deg)
    ca0, sa0 = math.cos(ang), math.sin(ang)

    def lpt(du, dv, dz):
        return (uc + du * ca0 - dv * sa0, vc + du * sa0 + dv * ca0, zf + dz)

    mg.cyl(obj, "chrome", uc, vc, zf + 0.08, zf + 0.44, 0.024, segs=12)
    for k in range(5):
        a = math.radians(ang_deg + k * 72.0)
        ca, sa = math.cos(a), math.sin(a)
        mg.pipe(obj, "chrome", (uc + 0.02 * ca, vc + 0.02 * sa, zf + 0.085),
                (uc + 0.27 * ca, vc + 0.27 * sa, zf + 0.052), 0.016, 0.012, segs=6)
        mg.cyl(obj, "bronze_dark", uc + 0.27 * ca, vc + 0.27 * sa, zf + 0.004, zf + 0.044, 0.020, segs=8)
    mg.oval_cyl(obj, mat, uc, vc, zf + 0.444, zf + 0.515, 0.25, 0.24, segs=16, ru_top=0.23, rv_top=0.22, ang_deg=ang_deg)
    mg.pipe(obj, "chrome", lpt(0.0, -0.14, 0.46), lpt(0.0, -0.24, 0.62), 0.018, segs=8)
    mg.oval_cyl(obj, mat, *lpt(0.0, -0.23, 0.0)[:2], zf + 0.56, zf + 0.96, 0.22, 0.048, segs=16, ru_top=0.18, rv_top=0.036, ang_deg=ang_deg)
    for sx in (-0.25, 0.25):
        mg.pipe(obj, "chrome", lpt(sx, 0.0, 0.47), lpt(sx, 0.0, 0.66), 0.014, segs=8)
        mg.pipe(obj, "bronze_dark", lpt(sx, -0.11, 0.67), lpt(sx, 0.13, 0.67), 0.022, segs=8)


def add_sculpted_toilet(mg, obj, uc, vc, zf, face_dir="+V"):
    ang = {"+V": 0.0, "-V": 180.0, "-U": 90.0, "+U": -90.0}[face_dir]
    ar = math.radians(ang)
    ca, sa = math.cos(ar), math.sin(ar)

    def lpt(du, dv, dz=0.0):
        return (uc + du * ca - dv * sa, vc + du * sa + dv * ca, zf + dz)

    pb = lpt(0.0, 0.05)
    mg.oval_cyl(obj, "porcelain", pb[0], pb[1], zf + 0.005, zf + 0.24, 0.135, 0.175, segs=16, ru_top=0.115, rv_top=0.145, ang_deg=ang)
    pbowl = lpt(0.0, 0.10)
    mg.oval_cyl(obj, "porcelain", pbowl[0], pbowl[1], zf + 0.242, zf + 0.415, 0.130, 0.165, segs=16, ru_top=0.192, rv_top=0.250, ang_deg=ang)
    mg.oval_cyl(obj, "chair_charcoal", pbowl[0], pbowl[1], zf + 0.418, zf + 0.446, 0.186, 0.240, segs=16, ru_top=0.180, rv_top=0.232, ang_deg=ang)
    mg.pipe(obj, "chrome", lpt(0.0, -0.15, 0.40), lpt(0.0, -0.15, 0.84), 0.022, segs=10)
    mg.cyl(obj, "chrome", *lpt(0.0, -0.15, 0.0)[:2], zf + 0.72, zf + 0.85, 0.044, segs=10)
    mg.pipe(obj, "chrome", lpt(0.0, -0.28, 0.78), lpt(0.0, -0.15, 0.78), 0.020, segs=8)
    mg.pipe(obj, "chrome", lpt(0.04, -0.15, 0.78), lpt(0.18, -0.15, 0.78), 0.013, segs=8)


def add_stainless_sink(mg, obj, uc, vc, zf, wall_dir="+V"):
    ang = {"-V": 0.0, "+V": 180.0, "-U": 90.0, "+U": -90.0}[wall_dir]
    ar = math.radians(ang)
    ca, sa = math.cos(ar), math.sin(ar)

    def lpt(du, dv, dz):
        return (uc + du * ca - dv * sa, vc + du * sa + dv * ca, zf + dz)

    mg.box_rot(obj, "stainless", uc, vc, zf + 0.66, zf + 0.90, ang, -0.44, 0.44, -0.26, 0.26)
    mg.box_rot(obj, "steel_dark", uc, vc, zf + 0.904, zf + 0.916, ang, -0.34, 0.34, -0.16, 0.16)
    mg.box_rot(obj, "stainless", uc, vc, zf + 0.906, zf + 1.14, ang, -0.44, 0.44, -0.26, -0.21)
    for sx in (-0.38, 0.38):
        for sy in (-0.21, 0.21):
            mg.pipe(obj, "stainless", lpt(sx, sy, 0.004), lpt(sx, sy, 0.66), 0.018, segs=8)
    mg.pipe(obj, "chrome", lpt(0.0, -0.20, 0.91), lpt(0.0, -0.20, 1.18), 0.014, segs=8)
    mg.pipe(obj, "chrome", lpt(0.0, -0.20, 1.18), lpt(0.0, -0.02, 1.16), 0.013, segs=8)
    mg.pipe(obj, "chrome", lpt(0.0, 0.0, 0.42), lpt(0.0, 0.0, 0.655), 0.022, segs=8)
    mg.pipe(obj, "chrome", lpt(0.0, 0.0, 0.42), lpt(0.0, -0.26, 0.48), 0.022, segs=8)


def add_transport_cart(mg, obj, uc, vc, zf, ang_deg=0.0):
    ang = math.radians(ang_deg)
    ca, sa = math.cos(ang), math.sin(ang)

    def lpt(du, dv, dz):
        return (uc + du * ca - dv * sa, vc + du * sa + dv * ca, zf + dz)

    mg.box_rot(obj, "stainless", uc, vc, zf + 0.16, zf + 0.19, ang_deg, -0.28, 0.28, -0.50, 0.50)
    mg.box_rot(obj, "stainless", uc, vc, zf + 0.80, zf + 0.84, ang_deg, -0.28, 0.28, -0.50, 0.50)
    for lx in (-0.25, 0.25):
        for ly in (-0.47, 0.47):
            z_top = 1.00 if ly < 0 else 0.90
            mg.pipe(obj, "chrome", lpt(lx, ly, 0.075), lpt(lx, ly, z_top), 0.015, segs=8)
            mg.cyl(obj, "bronze_dark", *lpt(lx, ly, 0.0)[:2], zf + 0.004, zf + 0.070, 0.034, segs=8)
    mg.pipe(obj, "chrome", lpt(-0.25, -0.47, 1.00), lpt(0.25, -0.47, 1.00), 0.015, segs=8)
    mg.box_rot(obj, "hdpe_white", uc, vc, zf + 0.848, zf + 1.06, ang_deg, -0.20, 0.20, -0.34, 0.06)
    mg.box_rot(obj, "locker_blue", uc, vc, zf + 0.848, zf + 1.02, ang_deg, -0.20, 0.20, 0.12, 0.40)
