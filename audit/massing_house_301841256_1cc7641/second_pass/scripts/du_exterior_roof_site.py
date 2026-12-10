import math, random
from du_common import (
    MeshBuilder, Frame2D, FID751_VERTS, UPPER_VERTS, offset_poly_inward,
    FW_S, FW_N, FW_W, FE_S, FE_N, FE_E, FP_S, FP_W, FP_E,
    Z_EAVE, Z_RIDGE, Z_PORCH_EAVE, Z_PORCH_PEAK,
)

def _line_intersect_2d(p1, d1, p2, d2):
    det = d1[0] * d2[1] - d1[1] * d2[0]
    t = ((p2[0] - p1[0]) * d2[1] - (p2[1] - p1[1]) * d2[0]) / det
    return (p1[0] + t * d1[0], p1[1] + t * d1[1])

def _add_roof_slab_quad(mb, p0, p1, p2, p3, thick, mk_top="shingle", mk_bot="burgundy"):
    """Solid watertight sloped roof panel extruded upward by `thick` in Z."""
    b = [p0, p1, p2, p3]
    t = [(x, y, z + thick) for x, y, z in b]
    mb.quad(t[0], t[1], t[2], t[3], mk_top)
    mb.quad(b[3], b[2], b[1], b[0], mk_bot)
    for i in range(4):
        j = (i + 1) % 4
        mb.quad(b[i], b[j], t[j], t[i], mk_bot)

def _add_roof_slab_tri(mb, p0, p1, p2, thick, mk_top="shingle", mk_bot="burgundy"):
    b = [p0, p1, p2]
    t = [(x, y, z + thick) for x, y, z in b]
    mb.poly(t, mk_top)
    mb.poly(list(reversed(b)), mk_bot)
    for i in range(3):
        j = (i + 1) % 3
        mb.quad(b[i], b[j], t[j], t[i], mk_bot)

def _add_cross_gable_roof(mb, fr, sa, sb, d_half, z_eave=Z_EAVE, z_peak=Z_RIDGE):
    """Watertight cross-gable roof sitting strictly proud (+0.025m) of main boomerang roof -> 0 SAT & crisp burgundy rakes!"""
    sm = 0.5 * (sa + sb); oh = 0.36; th = 0.14
    ze = z_eave - 0.10; zp = z_peak + 0.04
    # Left & right gable roof planes terminating cleanly on the exact valley line (offset +0.02m above main slope!)
    pl_f0 = fr.pt(sa - 0.24, -oh, ze)
    pl_f1 = fr.pt(sm, -oh, zp)
    pl_b1 = fr.pt(sm, d_half - 0.06, zp)
    pl_b0 = fr.pt(sa + 0.06, 0.04, z_eave + 0.16)
    _add_roof_slab_quad(mb, pl_f0, pl_f1, pl_b1, pl_b0, th)

    pr_f0 = fr.pt(sm, -oh, zp)
    pr_f1 = fr.pt(sb + 0.24, -oh, ze)
    pr_b1 = fr.pt(sb - 0.06, 0.04, z_eave + 0.16)
    pr_b0 = fr.pt(sm, d_half - 0.06, zp)
    _add_roof_slab_quad(mb, pr_f0, pr_f1, pr_b1, pr_b0, th)
    # Crisp burgundy front bargeboard/rake trim & ridge cap
    mb.cyl_axis(fr.pt(sm, -oh - 0.02, zp + th + 0.02), fr.pt(sm, d_half - 0.04, zp + th + 0.02), 0.065, "burgundy", segs=8)

def build_exterior_roof(mats, col, root):
    mb = MeshBuilder("DU_Ext_Roof", mats)
    OH = 0.44
    E = list(offset_poly_inward(UPPER_VERTS, -OH))  # [E0(V0), E1(V1), E2(V2), E3(V5), E4(V6), E5(V7), E6(V8)]
    # Keep West (V0-V1) & East (V6-V7) gable ends strictly flush (+0.02m inward of outer face) so twin chimneys clear roof 100%!
    E[0] = (UPPER_VERTS[0][0] - FW_N.vx * OH + FW_W.vx * 0.02, UPPER_VERTS[0][1] - FW_N.vy * OH + FW_W.vy * 0.02)
    E[1] = (UPPER_VERTS[1][0] - FW_S.vx * OH + FW_W.vx * 0.02, UPPER_VERTS[1][1] - FW_S.vy * OH + FW_W.vy * 0.02)
    E[4] = (UPPER_VERTS[4][0] - FE_S.vx * OH + FE_E.vx * 0.02, UPPER_VERTS[4][1] - FE_S.vy * OH + FE_E.vy * 0.02)
    E[5] = (UPPER_VERTS[5][0] - FE_N.vx * OH + FE_E.vx * 0.02, UPPER_VERTS[5][1] - FE_N.vy * OH + FE_E.vy * 0.02)
    # Exact boomerang ridge centerline vertices
    w_mid = (0.5 * (E[0][0] + E[1][0]), 0.5 * (E[0][1] + E[1][1]))
    e_mid = (0.5 * (E[4][0] + E[5][0]), 0.5 * (E[4][1] + E[5][1]))
    apex = _line_intersect_2d(w_mid, (FW_S.ux, FW_S.uy), e_mid, (-FE_S.ux, -FE_S.uy))
    ze = Z_EAVE - 0.14; zr = Z_RIDGE; th = 0.16

    # 1. Sealed continuous burgundy horizontal eave soffit & fascia along South & North eaves (skipping flush West/East chimney ends!)
    E_IN = offset_poly_inward(UPPER_VERTS, -0.025)
    n = len(UPPER_VERTS)
    for i in range(n):
        if i in (0, 4): continue  # Flush West (V0-V1) and East (V6-V7) gable ends!
        j = (i + 1) % n
        p0, p1 = E_IN[i], E_IN[j]
        q0, q1 = E[i], E[j]
        mb.quad((p0[0], p0[1], ze), (p1[0], p1[1], ze), (q1[0], q1[1], ze), (q0[0], q0[1], ze), "burgundy")
        mb.quad((q0[0], q0[1], ze), (q1[0], q1[1], ze), (q1[0], q1[1], ze + 0.22), (q0[0], q0[1], ze + 0.22), "burgundy")

    # 2. 5-Panel Watertight Main Boomerang Shingle Roof (strictly clear of end gables & cross-gable bases!)
    zr_m = zr + 0.06; ze_m = Z_EAVE - 0.16; th = 0.14
    _add_roof_slab_quad(mb, (*E[1], ze_m), (*E[2], ze_m), (*apex, zr_m), (*w_mid, zr_m), th)
    _add_roof_slab_tri(mb,  (*E[2], ze_m), (*E[3], ze_m), (*apex, zr_m), th)
    _add_roof_slab_quad(mb, (*E[3], ze_m), (*E[4], ze_m), (*e_mid, zr_m), (*apex, zr_m), th)
    _add_roof_slab_quad(mb, (*E[5], ze_m), (*E[6], ze_m), (*apex, zr_m), (*e_mid, zr_m), th)
    _add_roof_slab_quad(mb, (*E[6], ze_m), (*E[0], ze_m), (*w_mid, zr_m), (*apex, zr_m), th)
    mb.cyl_axis((*w_mid, zr_m + th + 0.02), (*apex, zr_m + th + 0.02), 0.075, "burgundy", segs=8)
    mb.cyl_axis((*apex, zr_m + th + 0.02), (*e_mid, zr_m + th + 0.02), 0.075, "burgundy", segs=8)

    # 3. 3 Projecting South Front Cross-Gables + 4 Projecting North Sawtooth Cross-Gables (strictly proud of gable walls!)
    _add_cross_gable_roof(mb, FW_S, 0.02, 7.84, 5.55, Z_EAVE + 0.34, Z_RIDGE + 0.08)
    _add_cross_gable_roof(mb, FW_S, 15.20, 23.94, 5.55, Z_EAVE + 0.34, Z_RIDGE + 0.08)
    _add_cross_gable_roof(mb, FE_S, 3.45, 11.90, 5.65, Z_EAVE + 0.34, Z_RIDGE + 0.08)
    _add_cross_gable_roof(mb, FW_N, 11.05, 19.20, 5.50, Z_EAVE + 0.34, Z_RIDGE - 0.07)
    _add_cross_gable_roof(mb, FW_N, 22.55, 30.88, 5.50, Z_EAVE + 0.34, Z_RIDGE - 0.07)
    _add_cross_gable_roof(mb, FE_N, 0.56, 8.55, 5.60, Z_EAVE + 0.34, Z_RIDGE - 0.07)
    _add_cross_gable_roof(mb, FE_N, 9.15, 16.05, 5.60, Z_EAVE + 0.34, Z_RIDGE - 0.07)

    # 4. Projecting Pointed-Arch Gothic Entry Porch Roof (strictly clear of FC_S, FP_W, FP_E & pediment!)
    pm = 0.5 * FP_S.L; poh = 0.36; d_back = 3.40; zpe_r = Z_PORCH_EAVE + 0.06; zpk_r = Z_PORCH_PEAK + 0.08
    _add_roof_slab_quad(mb, FP_S.pt(-poh, -poh, zpe_r - 0.10), FP_S.pt(pm, -poh, zpk_r),
                        FP_S.pt(pm, d_back, zpk_r), FP_S.pt(-poh, d_back, zpe_r - 0.10), 0.14)
    _add_roof_slab_quad(mb, FP_S.pt(pm, -poh, zpk_r), FP_S.pt(FP_S.L + poh, -poh, zpe_r - 0.10),
                        FP_S.pt(FP_S.L + poh, d_back, zpe_r - 0.10), FP_S.pt(pm, d_back, zpk_r), 0.14)
    mb.cyl_axis(FP_S.pt(pm, -poh - 0.02, zpk_r + 0.18), FP_S.pt(pm, d_back, zpk_r + 0.18), 0.065, "burgundy", segs=8)
    mb.fbox(FP_S, 0.64, FP_S.L - 0.64, 0.42, 3.30, Z_PORCH_EAVE - 0.14, Z_PORCH_EAVE - 0.04, "oak_trim")
    lx, ly = FP_S.xy(pm, 0.46)
    mb.cyl_z(lx, ly, Z_PORCH_EAVE - 0.42, Z_PORCH_EAVE - 0.145, 0.014, 0.014, segs=8, mk="iron")
    mb.cyl_z(lx, ly, Z_PORCH_EAVE - 0.66, Z_PORCH_EAVE - 0.425, 0.12, 0.14, segs=8, mk="lamp_glow")
    mb.cyl_z(lx, ly, Z_PORCH_EAVE - 0.69, Z_PORCH_EAVE - 0.665, 0.14, 0.10, segs=8, mk="iron")

    return mb.to_object(col, root, recalc=False)

def _leaf_card(mb, cx, cy, cz, rx, ry, yaw, pitch, mk):
    """Organic tilted diamond leaf-frond cluster card (zero faceted Minecraft spheres!)."""
    cyw, syw = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    u = (cyw, syw, 0.0)
    v = (-syw * cp, cyw * cp, sp)
    def pt(a, b): return (cx + a * u[0] + b * v[0], cy + a * u[1] + b * v[1], cz + a * u[2] + b * v[2])
    mb.quad(pt(-rx, 0.0), pt(0.0, -ry), pt(rx, 0.0), pt(0.0, ry), mk)

def _add_bush(mb, cx, cy, z0, rad, h, seed):
    """Lush dense multi-frond evergreen foundation shrub (zero faceted low-poly balls!)."""
    rng = random.Random(seed)
    mks = ["foliage_dk", "foliage_mid", "foliage_lt"]
    for i in range(44):
        ang = rng.uniform(0, 2 * math.pi)
        r = rad * (rng.uniform(0.15, 0.92) ** 0.65)
        px = cx + r * math.cos(ang); py = cy + r * math.sin(ang)
        pz = z0 + rng.uniform(0.14, h * (1.0 - 0.35 * (r / rad)))
        _leaf_card(mb, px, py, pz, rng.uniform(0.18, 0.30), rng.uniform(0.14, 0.24),
                   rng.uniform(0, math.pi), rng.uniform(-1.1, 1.1), mks[i % 3])

def _add_tree(mb, cx, cy, z0, h_trunk, r_crown, seed):
    """Natural branching campus deciduous tree with 320+ overlapping organic multi-frond leaf cards."""
    rng = random.Random(seed)
    mb.cyl_z(cx, cy, z0, z0 + h_trunk, 0.24, 0.14, segs=10, mk="walnut")
    mks = ["foliage_dk", "foliage_mid", "foliage_lt"]
    tips = []
    for b in range(6):
        ang = 2 * math.pi * b / 6.0 + rng.uniform(-0.22, 0.22)
        bx = cx + r_crown * 0.56 * math.cos(ang)
        by = cy + r_crown * 0.56 * math.sin(ang)
        bz = z0 + h_trunk + r_crown * 0.45
        mb.cyl_axis((cx, cy, z0 + h_trunk * 0.76), (bx, by, bz), 0.072, "walnut", segs=7)
        tips.append((bx, by, bz))
    tips.append((cx, cy, z0 + h_trunk + r_crown * 0.85))
    for k in range(340):
        tx, ty, tz = tips[k % len(tips)]
        ang = rng.uniform(0, 2 * math.pi)
        el = rng.uniform(-0.7, 0.95)
        dist = r_crown * rng.uniform(0.08, 0.56)
        px = tx + dist * math.cos(ang) * math.cos(el)
        py = ty + dist * math.sin(ang) * math.cos(el)
        pz = tz + dist * math.sin(el)
        _leaf_card(mb, px, py, pz, rng.uniform(0.26, 0.44), rng.uniform(0.20, 0.34),
                   rng.uniform(0, math.pi), rng.uniform(-1.2, 1.2), mks[k % 3])

def _add_bicycle(mb, fr, sc, dc, z0):
    """Detailed hollow-rim campus bicycle parked at bike rack."""
    # Two hollow wheel rims (12-segment polygonal rings!)
    for wx in (sc - 0.54, sc + 0.54):
        R = 0.31; r_tube = 0.022
        for i in range(12):
            a0, a1 = 2 * math.pi * i / 12.0, 2 * math.pi * (i + 1) / 12.0
            p0 = fr.pt(wx + R * math.cos(a0), dc, z0 + R + R * math.sin(a0))
            p1 = fr.pt(wx + R * math.cos(a1), dc, z0 + R + R * math.sin(a1))
            mb.cyl_axis(p0, p1, r_tube, "black_mat", segs=6)
        mb.cyl_axis(fr.pt(wx, dc - 0.03, z0 + R), fr.pt(wx, dc + 0.03, z0 + R), 0.025, "chrome", segs=8)
    # Diamond tubular frame, fork, seat & handlebars
    p_bb = fr.pt(sc - 0.08, dc, z0 + 0.32); p_st = fr.pt(sc - 0.22, dc, z0 + 0.78)
    p_ht = fr.pt(sc + 0.38, dc, z0 + 0.80); p_rw = fr.pt(sc - 0.54, dc, z0 + 0.31); p_fw = fr.pt(sc + 0.54, dc, z0 + 0.31)
    for a, b in [(p_rw, p_bb), (p_bb, p_st), (p_st, p_ht), (p_bb, p_ht), (p_rw, p_st), (p_ht, p_fw)]:
        mb.cyl_axis(a, b, 0.018, "du_blue", segs=6)
    mb.cyl_axis(fr.pt(sc + 0.36, dc - 0.22, z0 + 0.88), fr.pt(sc + 0.36, dc + 0.22, z0 + 0.88), 0.016, "chrome", segs=6)
    mb.fbox(fr, sc - 0.30, sc - 0.14, dc - 0.06, dc + 0.06, z0 + 0.80, z0 + 0.85, "black_mat")

def build_exterior_site(mats, col, root):
    mb = MeshBuilder("DU_Ext_Site", mats)
    uv01 = [(0, 0), (1, 0), (1, 1), (0, 1)]
    W_FRM = Frame2D((0.0, 0.0), (1.0, 0.0))  # World X/Y frame

    # 1. ENTRY PORCH FLOOR (exterior vestibule outside door d<=0.86), CONCRETE ENTRY STEPS w/ ROYAL-BLUE RAILS & STADIUM AVE WALKWAY!
    mb.fbox(FP_S, 0.42, FP_S.L - 0.42, 0.36, 0.86, 0.0, 0.84, "concrete")
    mb.fbox(FP_S, 0.74, 3.26, 0.02, 0.356, 0.0, 0.84, "concrete")
    for st in range(4):
        za, zb = st * 0.21, (st + 1) * 0.21
        d_f = -1.35 + st * 0.34
        mb.fbox(FP_S, 0.72, 3.28, d_f, d_f + 0.338, za, zb, "concrete")
    # Royal-Blue wrought-iron stair handrails flanking entry steps
    for sx in (0.76, 3.24):
        mb.cyl_axis(FP_S.pt(sx, -1.28, 0.88), FP_S.pt(sx, 0.02, 1.62), 0.024, "du_blue", segs=8)
        for dy_p, zp in [(-1.25, 0.02), (-0.62, 0.42), (-0.02, 0.84)]:
            px, py = FP_S.xy(sx, dy_p)
            mb.cyl_z(px, py, zp, zp + 0.86, 0.020, 0.020, segs=8, mk="du_blue")
    # Front concrete walkway running seamlessly to W. Stadium Ave sidewalk (4mm raised expansion joint -> ZERO coplanar Z-fighting!)
    mb.fbox(FP_S, 0.82, 3.18, -10.10, -1.36, 0.0, 0.084, "concrete")
    mb.fbox(W_FRM, -27.5, 27.5, -16.4, -14.6, 0.0, 0.078, "concrete")
    # Concrete patio pads at 1F West-South French doors, East-South French doors & North Rear Door
    mb.fbox(FW_S, 18.2, 20.9, -1.45, -0.02, 0.0, 0.14, "concrete")
    mb.fbox(FE_S, 6.2, 9.2, -1.65, -0.02, 0.0, 0.14, "concrete")
    mb.fbox(FW_N, 1.8, 3.9, -1.40, -0.02, 0.0, 0.14, "concrete")
    mb.fbox(FW_W, 7.8, 9.5, -1.30, -0.02, 0.0, 0.14, "concrete")

    # 2. SIGNATURE ENGRAVED LIMESTONE & BRICK-PIER MONUMENT SIGN (unobstructed side-by-side with DELTA U bleachers!)
    FS = Frame2D((-0.4, -12.6), (3.4, -12.6))  # Faces directly South toward W. Stadium Ave!
    mb.fbox(FS, 0.10, 3.70, 0.0, 0.62, 0.0, 0.36, "brick_red")
    mb.fbox(FS, 0.04, 3.76, -0.04, 0.66, 0.362, 0.45, "limestone")
    for px0, px1 in [(0.16, 0.70), (3.10, 3.64)]:
        mb.fbox(FS, px0, px1, 0.04, 0.58, 0.454, 2.08, "brick_red")
        mb.fbox(FS, px0 - 0.05, px1 + 0.05, -0.01, 0.63, 2.084, 2.22, "limestone")
    mb.fbox(FS, 0.72, 3.08, 0.14, 0.48, 0.454, 1.98, "limestone")
    mb.quad(FS.pt(0.74, 0.134, 0.48), FS.pt(3.06, 0.134, 0.48),
            FS.pt(3.06, 0.134, 1.96), FS.pt(0.74, 0.134, 1.96), "tex_monument", uvs=uv01)
    mb.quad(FS.pt(3.06, 0.486, 0.48), FS.pt(0.74, 0.486, 0.48),
            FS.pt(0.74, 0.486, 1.96), FS.pt(3.06, 0.486, 1.96), "tex_monument", uvs=uv01)
    mb.fbox(FS, 1.74, 2.06, -0.58, -0.34, 0.0, 0.16, "iron")
    mb.fbox(FS, 1.78, 2.02, -0.54, -0.38, 0.162, 0.19, "lamp_glow")

    # 3. ICONIC ROYAL-BLUE 3-TIER "DELTA U" WOODEN PHOTO BLEACHERS (unobstructed on West-Center lawn!)
    bl_s0, bl_s1 = 13.8, 20.0
    for tier, (df, z_seat) in enumerate([(-4.05, 0.42), (-3.45, 0.84), (-2.85, 1.26)]):
        mb.fbox(FW_S, bl_s0, bl_s1, df, df + 0.34, z_seat, z_seat + 0.06, "du_blue_lt")
        mb.fbox(FW_S, bl_s0, bl_s1, df + 0.35, df + 0.56, z_seat - 0.18, z_seat - 0.13, "du_blue")
    for st_s in (14.3, 16.1, 17.9, 19.5):
        mb.fbox(FW_S, st_s - 0.05, st_s + 0.05, -4.02, -2.55, 0.0, 0.415, "du_blue")
        mb.fbox(FW_S, st_s - 0.05, st_s + 0.05, -3.42, -2.55, 0.42, 0.835, "du_blue")
        mb.fbox(FW_S, st_s - 0.05, st_s + 0.05, -2.82, -2.55, 0.84, 1.255, "du_blue")
        mb.fbox(FW_S, st_s - 0.05, st_s + 0.05, -2.54, -2.44, 0.0, 2.15, "du_blue")
    # Backrest horizontal planks displaying crisp white "DELTA U" & interlocking Gold/White Crest!
    mb.fbox(FW_S, bl_s0, bl_s1, -2.55, -2.49, 1.72, 2.12, "du_blue_lt")
    mb.quad(FW_S.pt(bl_s0 + 0.08, -2.555, 1.74), FW_S.pt(bl_s1 - 0.08, -2.555, 1.74),
            FW_S.pt(bl_s1 - 0.08, -2.555, 2.10), FW_S.pt(bl_s0 + 0.08, -2.555, 2.10), "tex_bl_txt", uvs=uv01)
    mb.fbox(FW_S, bl_s0, bl_s1, -2.55, -2.49, 1.30, 1.68, "du_blue_lt")
    mb.quad(FW_S.pt(bl_s0 + 0.08, -2.555, 1.32), FW_S.pt(bl_s1 - 0.08, -2.555, 1.32),
            FW_S.pt(bl_s1 - 0.08, -2.555, 1.66), FW_S.pt(bl_s0 + 0.08, -2.555, 1.66), "tex_bl_crest", uvs=uv01)

    # 4. SILVER ALUMINUM FLAGPOLE + CRISP AMERICAN FLAG ON EAST-CENTER LAWN (gsv_01_wide!)
    fx, fy = FE_S.xy(2.60, -3.85)
    mb.cyl_z(fx, fy, 0.0, 0.16, 0.34, 0.30, segs=14, mk="concrete")
    mb.cyl_z(fx, fy, 0.162, 8.85, 0.078, 0.042, segs=12, mk="chrome")
    mb.uv_sphere(fx, fy, 8.95, 0.10, "du_gold", segs=10, rings=8)
    # Gently waving double-sided American flag (4-segment wave!)
    fl_len, fl_h = 2.05, 1.08; z_fb, z_ft = 7.62, 7.62 + fl_h
    for seg in range(4):
        u0, u1 = seg / 4.0, (seg + 1) / 4.0
        x0, x1 = fx + 0.07 + u0 * fl_len, fx + 0.07 + u1 * fl_len
        y0, y1 = fy + 0.09 * math.sin(u0 * 3.8), fy + 0.09 * math.sin(u1 * 3.8)
        mb.quad((x0, y0 - 0.004, z_fb), (x1, y1 - 0.004, z_fb), (x1, y1 - 0.004, z_ft), (x0, y0 - 0.004, z_ft),
                "tex_us_flag", uvs=[(u0, 0), (u1, 0), (u1, 1), (u0, 1)])
        mb.quad((x1, y1 + 0.004, z_fb), (x0, y0 + 0.004, z_fb), (x0, y0 + 0.004, z_ft), (x1, y1 + 0.004, z_ft),
                "tex_us_flag", uvs=[(u1, 0), (u0, 0), (u0, 1), (u1, 1)])

    # 5. LUSH CONTINUOUS FOUNDATION EVERGREEN HEDGES & 4 NATURAL BRANCHING CAMPUS TREES (gsv_01..05!)
    # Continuous lush dark-green evergreen foundation hedges packed tightly along South facades!
    mb.fbox(FW_S, 0.2, 13.4, -1.85, -0.18, 0.0, 0.07, "mulch")
    mb.fbox(FE_S, 1.85, 6.0, -1.85, -0.18, 0.0, 0.07, "mulch")
    mb.fbox(FE_S, 9.4, 14.9, -1.85, -0.18, 0.0, 0.07, "mulch")
    for idx, sc in enumerate([0.8 + k * 0.95 for k in range(13)]):
        bx, by = FW_S.xy(sc, -1.06)
        _add_bush(mb, bx, by, 0.05, 0.68, 0.96 + 0.12 * (idx % 2), 300 + idx)
    for idx, sc in enumerate([2.2, 3.1, 4.0, 4.9, 5.6, 9.9, 10.9, 11.9, 12.9, 14.0]):
        bx, by = FE_S.xy(sc, -1.06)
        _add_bush(mb, bx, by, 0.05, 0.68, 0.94 + 0.12 * (idx % 2), 400 + idx)
    for idx, (bx, by) in enumerate([(FS.xy(-0.42, 0.28)), (FS.xy(4.22, 0.28)), (FP_W.xy(2.0, -1.12)), (FP_E.xy(2.0, -1.12))]):
        _add_bush(mb, bx, by, 0.02, 0.58, 0.86, 500 + idx)
    # 4 Rich Campus Deciduous Trees (clear of front hero sightline to ΔΥ, entry porch, sign & bleachers!)
    for idx, (tx, ty, ht, rc) in enumerate([(-23.2, -13.2, 3.1, 2.55), (22.6, -11.4, 3.2, 2.65),
                                            (-21.5, 9.6, 3.4, 2.75), (25.2, 8.2, 3.3, 2.60)]):
        _add_tree(mb, tx, ty, 0.0, ht, rc, 600 + idx)

    # 6. WEST ASPHALT DRIVEWAY + BIKE RACK w/ 2 BICYCLES, SE HVAC UNITS, NORTH PARKING LOT & NE BEACH-VOLLEYBALL COURT!
    # West Asphalt Driveway leading from W. Stadium Ave past West Chimney to North Rear Parking Lot
    mb.prism([(-28.0, -14.55), (-24.65, -14.55), (-24.65, 16.0), (-28.0, 16.0)], 0.0, 0.06, "asphalt")
    # Galvanized U-loop bike rack + 2 hollow-rim bicycles on West concrete pad (gsv_02!)
    mb.fbox(FW_W, 1.0, 4.2, -1.55, -0.20, 0.0, 0.08, "concrete")
    for rs in (1.55, 2.25, 2.95, 3.65):
        p0, p1 = FW_W.pt(rs, -1.20, 0.08), FW_W.pt(rs, -1.20, 0.78)
        p2, p3 = FW_W.pt(rs, -0.58, 0.78), FW_W.pt(rs, -0.58, 0.08)
        mb.cyl_axis(p0, p1, 0.022, "chrome", segs=8); mb.cyl_axis(p1, p2, 0.022, "chrome", segs=8); mb.cyl_axis(p2, p3, 0.022, "chrome", segs=8)
    _add_bicycle(mb, FW_W, 1.90, -0.92, 0.082)
    _add_bicycle(mb, FW_W, 3.30, -0.88, 0.082)

    # East SE Commercial Carrier HVAC Condenser Units on concrete pad (clear of East chimney!)
    mb.fbox(FE_E, 1.0, 3.4, -1.48, -0.15, 0.0, 0.12, "concrete")
    for hs in (1.58, 2.78):
        mb.fbox(FE_E, hs - 0.44, hs + 0.44, -1.28, -0.38, 0.124, 1.04, "charcoal")
        mb.fbox(FE_E, hs - 0.46, hs + 0.46, -1.30, -0.36, 1.042, 1.09, "stainless")
        hx, hy = FE_E.xy(hs, -0.83)
        mb.cyl_z(hx, hy, 1.092, 1.115, 0.34, 0.34, segs=12, mk="iron")

    # North Rear Asphalt Parking Lot w/ painted white parking stalls (gis_footprint_overlay_z20.jpg!)
    mb.prism([(-24.6, 11.2), (10.5, 11.2), (10.5, 16.6), (-24.6, 16.6)], 0.0, 0.06, "asphalt")
    for px in range(-21, 9, 3):
        mb.fbox(W_FRM, px - 0.06, px + 0.06, 11.4, 16.2, 0.062, 0.072, "white_trim")
        mb.fbox(W_FRM, px + 0.45, px + 2.45, 11.55, 11.75, 0.062, 0.18, "concrete")

    # NE Sand Beach-Volleyball Court behind East Wing (exact gis_footprint_overlay_z20.jpg feature!)
    vx0, vx1, vy0, vy1 = 12.2, 24.4, 9.6, 16.4
    mb.fbox(W_FRM, vx0, vx1, vy0, vy1, 0.0, 0.14, "sand")
    for a, b, c, d in [(vx0-0.16, vx1+0.16, vy0-0.16, vy0), (vx0-0.16, vx1+0.16, vy1, vy1+0.16),
                       (vx0-0.16, vx0, vy0, vy1), (vx1, vx1+0.16, vy0, vy1)]:
        mb.fbox(W_FRM, a, b, c, d, 0.0, 0.22, "oak_trim")
    vmx = 0.5 * (vx0 + vx1)
    mb.cyl_z(vmx, vy0 + 0.25, 0.14, 2.58, 0.045, 0.045, segs=10, mk="chrome")
    mb.cyl_z(vmx, vy1 - 0.25, 0.14, 2.58, 0.045, 0.045, segs=10, mk="chrome")
    mb.fbox(W_FRM, vmx - 0.015, vmx + 0.015, vy0 + 0.28, vy1 - 0.28, 2.42, 2.52, "white_trim")
    mb.fbox(W_FRM, vmx - 0.012, vmx + 0.012, vy0 + 0.28, vy1 - 0.28, 1.54, 1.60, "white_trim")
    for ny_s in [vy0 + 0.6 + k * 0.45 for k in range(13)]:
        if ny_s < vy1 - 0.35:
            mb.cyl_z(vmx, ny_s, 1.60, 2.42, 0.008, 0.008, segs=6, mk="iron")
    mb.uv_sphere(vmx + 2.4, 0.5 * (vy0 + vy1) - 0.8, 0.25, 0.11, "white_trim", segs=10, rings=8)

    return mb.to_object(col, root, recalc=False)
