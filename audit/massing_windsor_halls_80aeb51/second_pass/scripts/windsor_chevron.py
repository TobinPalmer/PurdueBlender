"""Walter Scholer Collegiate Tudor Revival chevron residence-hall builder for Warren (FID 63), Wood (FID 64) & Vawter (FID 65).

r03 rebuild (review_r02 EXT-R2-1/2/3, INT-R2-1):
  * 8 window bays per wing face (hero photo rhythm) of paired dark-bronze leaded casements in quoined limestone surrounds
  * partly exposed garden level of small paired windows below the limestone water table
  * true 3-sided canted limestone bays: corbelled 2F-3F oriels (Warren/Vawter), 3-storey portal pavilion (Wood), 1-storey
    bay windows with copper hip roofs -- all floored, ceiled, plastered and opened to the rooms behind
  * Tudor (four-centred) arched limestone portals with label moulds and single dark-oak arched doors
  * brick wall-gables flush with the facade rising through the eave (limestone coping, kneelers, pinnacles, oculi)
  * dark iron gutters over a limestone eave course (no teal fascia), tall slender chimneys with limestone caps
"""
import math
from windsor_core import (
    GAP, Frame, MeshBuilder, add_wall_u, add_wall_v, add_tudor_win_u, add_tudor_win_v,
    add_opening_liners, add_extrude_az, add_tudor_arch_portal, add_iron_lantern, offset_convex_ring,
)

WT = 0.34          # exterior brick masonry wall thickness
HW = 0.72          # half width of a paired residence-hall casement window
SKIN = 0.30        # garden-level brick skin thickness (recessed basement windows)


def _face_child(fr: Frame, p, q):
    yaw = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
    return fr.child(p[0], p[1], yaw), math.hypot(q[0] - p[0], q[1] - p[1])


# ---------------------------------------------------------------------------------------------------------------
# Garden-level (basement) windows
# ---------------------------------------------------------------------------------------------------------------
def _dark_sash(mb_t, la0, la1, za, zb, d0, d1, mats, fr):
    sw = 0.04
    mf = mats["bronze_frame"]
    mb_t.add_box(la0, la1, d0, d1, za, za + sw, mf, fr=fr)
    mb_t.add_box(la0, la1, d0, d1, zb - sw, zb, mf, fr=fr)
    mb_t.add_box(la0, la0 + sw, d0, d1, za + sw, zb - sw, mf, fr=fr)
    mb_t.add_box(la1 - sw, la1, d0, d1, za + sw, zb - sw, mf, fr=fr)
    dm = 0.5 * (d0 + d1)
    mb_t.add_box(la0 + sw, la1 - sw, dm - 0.004, dm + 0.004, za + sw, zb - sw, mats["glass_dark_lite"], fr=fr)
    zm = 0.5 * (za + zb)
    mb_t.add_box(la0 + sw, la1 - sw, dm - 0.010, dm + 0.010, zm - 0.010, zm + 0.010, mf, fr=fr)


def _garden_window(mb_t, ac, mats, fr, recessed=True, hw=0.50, z0=0.24, z1=0.84):
    """Small paired basement casement with limestone sill/lintel/mullion. Face at v=0, outward +v."""
    ms = mats["limestone"]
    a0, a1 = ac - hw, ac + hw
    if recessed:
        add_opening_liners(mb_t, a0, a1, 0.0, -SKIN, z0, z1, ms, t=0.02, sill=False, fr=fr)
        mb_t.add_box(a0 - 0.06, a1 + 0.06, -0.15, 0.07, z0 - 0.07, z0 + 0.02, ms, fr=fr)
        mb_t.add_box(ac - 0.045, ac + 0.045, -0.20, -0.01, z0 + 0.02, z1 - 0.02, ms, fr=fr)
        for la0, la1 in ((a0 + 0.02, ac - 0.045), (ac + 0.045, a1 - 0.02)):
            _dark_sash(mb_t, la0 + GAP, la1 - GAP, z0 + 0.02 + GAP, z1 - 0.02 - GAP, -0.19, -0.14, mats, fr)
    else:
        mb_t.add_box(a0 - 0.10, a0, -0.01, 0.06, z0, z1, ms, fr=fr)
        mb_t.add_box(a1, a1 + 0.10, -0.01, 0.06, z0, z1, ms, fr=fr)
        mb_t.add_box(a0 - 0.08, a1 + 0.08, -0.01, 0.09, z0 - 0.07, z0, ms, fr=fr)
        mb_t.add_box(ac - 0.045, ac + 0.045, -0.01, 0.055, z0, z1, ms, fr=fr)
        for la0, la1 in ((a0, ac - 0.045), (ac + 0.045, a1)):
            _dark_sash(mb_t, la0 + GAP, la1 - GAP, z0 + GAP, z1 - GAP, 0.0, 0.035, mats, fr)
    mb_t.add_box(a0 - 0.10, a1 + 0.10, -0.02, 0.035 if recessed else 0.07, z1, z1 + 0.18, ms, fr=fr)


# ---------------------------------------------------------------------------------------------------------------
# 3-sided canted limestone bays (1-storey bay windows, corbelled oriels, Wood portal pavilion)
# ---------------------------------------------------------------------------------------------------------------
def _bay_inner_ring(bw, fw, dep, t, v_back):
    dx, dy = bw - fw, dep + 0.05
    L = math.hypot(dx, dy)
    nx, ny = dy / L, -dx / L
    px, py = -bw + nx * t, -0.05 + ny * t

    def x_at(v):
        return px + dx * (v - py) / dy
    xf, xb = x_at(dep - t), x_at(v_back)
    return [(xb, v_back), (-xb, v_back), (-xf, dep - t), (xf, dep - t)]


def _raised_panel(mb_t, a0, a1, z0, z1, ms, fr):
    if a1 - a0 < 0.2 or z1 - z0 < 0.2:
        return
    mb_t.add_box(a0, a1, -0.005, 0.022, z0, z1, ms, fr=fr)
    if a1 - a0 > 0.36 and z1 - z0 > 0.36:
        mb_t.add_bevel_box(a0 + 0.08, a1 - 0.08, 0.0, 0.040, z0 + 0.08, z1 - 0.08, ms, bevel=0.012, fr=fr)


def _canted_bay(mb_t, mb_g, mb_in, mb_sh, fr: Frame, mats, bw, fw, dep, T, z_base, z_top, rows,
                n_front=3, n_side=1, floors=(), ceilings=(), slabs=(), seats=(), v_back=-(WT + 0.026),
                base=True, corbel=None, roof="hip", door=None, plaque_mat=None, pinnacles=False, z_int_top=None):
    ms, md = mats["limestone"], mats["drywall"]
    outer = [(-bw, -0.05), (bw, -0.05), (fw, dep), (-fw, dep)]
    pts = [(-bw, -0.05), (-fw, dep), (fw, dep), (bw, -0.05)]
    z_int0 = floors[0][0] if floors else z_base
    z_int1 = z_int_top if z_int_top is not None else (max(ceilings) + 0.02 if ceilings else z_top)
    for i in range(3):
        frf, Lf = _face_child(fr, pts[i], pts[i + 1])
        front = (i == 1)
        m = 0.20 if front else 0.18
        ops = [(m, Lf - m, za, zb) for (za, zb, tr) in rows]
        if door is not None and front:
            ac = 0.5 * Lf
            ops.append((ac - door["a"], ac + door["a"], z_base, door["zs"] + door["rise"]))
        add_wall_u(mb_t, -T, 0.0, 0.0, Lf, z_base, z_top, ms, openings=ops, fr=frf)
        for (za, zb, tr) in rows:
            add_tudor_win_u(mb_t, mb_g, m, Lf - m, 0.0, -T, za, zb, True, mats, n_cols=(n_front if front else n_side),
                            transom=tr, surround=False, lintel=False, fr=frf)
        if z_int1 - z_int0 > 0.3:
            add_wall_u(mb_in, -T - 0.026, -T - 0.004, 0.02, Lf - 0.02, z_int0 + GAP, z_int1, md, openings=ops, fr=frf)
        # carved raised panels: below first window row, spandrels between rows, parapet band
        bands = []
        if rows:
            z_lo = (door["z_top"] + 0.22) if door is not None else z_base + 0.12
            bands.append((z_lo, rows[0][0] - 0.16))
            for r0, r1 in zip(rows[:-1], rows[1:]):
                bands.append((r0[1] + 0.12, r1[0] - 0.16))
            bands.append((rows[-1][1] + 0.12, z_top - 0.12))
        nc = n_front if front else n_side
        for (bz0, bz1) in bands:
            if bz1 - bz0 < 0.25:
                continue
            if door is not None and front and bz0 < door["z_top"] + 0.5:
                # carved shield / crest panel over the arched portal
                ac = 0.5 * Lf
                _raised_panel(mb_t, ac - 0.95, ac + 0.95, bz0, bz1, ms, frf)
                mb_t.add_cyl_v(ac, 0.03, 0.075, 0.5 * (bz0 + bz1), min(0.30, 0.4 * (bz1 - bz0)), ms, segs=24, fr=frf)
                continue
            w = (Lf - 2 * m) / nc
            for k in range(nc):
                _raised_panel(mb_t, m + k * w + 0.05, m + (k + 1) * w - 0.05, bz0, bz1, ms, frf)
        if door is not None and not front:
            add_iron_lantern(mb_t, 0.5 * Lf, 0.0, door["zs"] + 0.15, +1, mats, fr=frf)
            if plaque_mat is not None and i == 2:
                ua, ub = 0.5 * Lf - 0.36, 0.5 * Lf + 0.36
                z0p = z_base + 1.05
                mb_t.add_box(ua - 0.05, ub + 0.05, 0.0, 0.03, z0p - 0.05, z0p + 0.57, mats["bronze_frame"], fr=frf)
                mb_t.add_quad((ua, 0.034, z0p), (ub, 0.034, z0p), (ub, 0.034, z0p + 0.52), (ua, 0.034, z0p + 0.52),
                              plaque_mat, uvs=((1, 0), (0, 0), (0, 1), (1, 1)), fr=frf)
        if door is not None and front:
            frd = frf.child(0.5 * Lf, 0.0, 0.0)
            add_tudor_arch_portal(mb_t, door["a"], door["zs"], door["rise"], door["A"], door["z_top"],
                                  0.08, -T - 0.03, z_base, mats, door_d=(-0.14, -0.20), facing_plus_d=True, fr=frd)
        for zf in seats:
            lo, hi = (0.30, Lf - 0.30) if front else (0.40, Lf - 0.12)
            if i == 2 and not front:
                lo, hi = 0.12, Lf - 0.40
            dv = -T - 0.026
            mb_in.add_box(lo, hi, dv - 0.44, dv, zf + 0.015, zf + 0.40, mats["walnut"], fr=frf)
            mb_in.add_bevel_box(lo + 0.02, hi - 0.02, dv - 0.42, dv - 0.01, zf + 0.40, zf + 0.49, mats["fabric_navy"], bevel=0.03, fr=frf)
            for k in range(max(1, int((hi - lo) / 0.55))):
                cu = lo + (k + 0.5) * (hi - lo) / max(1, int((hi - lo) / 0.55))
                mb_in.add_bevel_box(cu - 0.19, cu + 0.19, dv - 0.12, dv - 0.02, zf + 0.49, zf + 0.84, mats["fabric_gold"], bevel=0.04, fr=frf)
    # corner colonettes at the canted front corners (hide the mitre seams)
    for sx in (-1, 1):
        mb_t.add_cyl_z(sx * fw, dep - 0.02, z_base, z_top, 0.085, ms, segs=10, fr=fr)
    # base / corbel
    if base:
        mb_t.add_prism(outer, 0.0, z_base, ms, fr=fr)
        mb_t.add_prism(offset_convex_ring(outer, -0.05), z_base - 0.14, z_base + 0.02, ms, fr=fr)
    if corbel is not None:
        cz0, cz1 = corbel
        mb_t.add_prism(offset_convex_ring(outer, -0.06), cz1, z_base + 0.02, ms, fr=fr)
        steps = (0.82, 0.62, 0.42)
        hz = (cz1 - cz0) / len(steps)
        for k, sc in enumerate(steps):
            ring = [(x * (0.35 + 0.65 * sc), (y + 0.05) * sc - 0.05) for (x, y) in outer]
            mb_t.add_prism(ring, cz1 - (k + 1) * hz, cz1 - k * hz - 0.01, ms, fr=fr)
            if k < len(steps) - 1:
                mb_t.add_prism(offset_convex_ring(ring, -0.03), cz1 - k * hz - 0.10, cz1 - k * hz - 0.01, ms, fr=fr)
        mb_t.add_sphere(0.0, dep * 0.30, cz0 + 0.02, 0.12, ms, subdivs=2, fr=fr)
    # floors / slabs / ceilings / seats
    for (zf, fmat) in floors:
        mb_in.add_prism(_bay_inner_ring(bw, fw, dep, T + 0.01, v_back), zf + GAP, zf + 0.015, fmat, fr=fr)
    for zs_ in slabs:
        mb_sh.add_prism(_bay_inner_ring(bw, fw, dep, T - 0.01, -WT + 0.03), zs_ - 0.16, zs_, mats["concrete"], fr=fr)
    for zc in ceilings:
        mb_in.add_prism(_bay_inner_ring(bw, fw, dep, T + 0.01, -(WT + 0.004)), zc, zc + 0.02, mats["ceil_white"], fr=fr)
    # top
    if roof == "hip":
        mb_t.add_prism(outer, z_top, z_top + 0.40, ms, fr=fr)
        corn = offset_convex_ring(outer, -0.08)
        mb_t.add_prism(corn, z_top + 0.40, z_top + 0.52, ms, fr=fr)
        E = offset_convex_ring(outer, -0.10)
        ze = z_top + 0.52
        TL, TR = (-bw + 0.55, -0.03, ze + 0.45), (bw - 0.55, -0.03, ze + 0.45)
        e = [(p[0], p[1], ze + 0.003) for p in E]
        mc = mats["copper_dk"]
        mb_t.add_tri(e[0], e[3], TL, mc, fr=fr)
        mb_t.add_quad(e[3], e[2], TR, TL, mc, fr=fr)
        mb_t.add_tri(e[2], e[1], TR, mc, fr=fr)
        mb_t.add_box(-bw + 0.5, bw - 0.5, -0.10, 0.02, ze + 0.40, ze + 0.50, mc, fr=fr)   # flashing at the wall
    else:
        mb_t.add_prism(offset_convex_ring(outer, -0.06), z_top, z_top + 0.12, ms, fr=fr)
        mb_t.add_prism(offset_convex_ring(outer, -0.02), z_top + 0.12, z_top + 0.20, ms, fr=fr)
        if pinnacles:
            for sx in (-1, 1):
                mb_t.add_box(sx * fw - 0.13, sx * fw + 0.13, dep - 0.15, dep + 0.11, z_top + 0.20, z_top + 0.75, ms, fr=fr)
                mb_t.add_cyl_z(sx * fw, dep - 0.02, z_top + 0.75, z_top + 1.15, 0.19, ms, segs=4, r_top=0.01, fr=fr)
            mb_t.add_box(-0.35, 0.35, dep - 0.16, dep + 0.06, z_top + 0.20, z_top + 0.62, ms, fr=fr)
            mb_t.add_cyl_z(0.0, dep - 0.05, z_top + 0.62, z_top + 1.30, 0.16, ms, segs=4, r_top=0.01, fr=fr)


# ---------------------------------------------------------------------------------------------------------------
# Brick wall-gable through the eave (face frame: wall at v in [-WT, 0], outward +v)
# ---------------------------------------------------------------------------------------------------------------
def _wall_gable(mb_sh, mb_tr, mb_rf, frf, ac, gh, z_e, z_eo, slope, mats, kind="lancet"):
    ms, mb = mats["limestone"], mats["brick_tudor"]
    ht = 2.0 * gh
    apex = z_e + ht
    add_extrude_az(mb_sh, [(ac - gh, z_e), (ac + gh, z_e), (ac, apex)], -WT, 0.0, mb, fr=frf)
    # limestone rake coping (sits on the rake), kneelers and apex pinnacle
    cth = math.atan2(ht, gh)
    lift = 0.09 / math.cos(cth)
    for sx in (-1, 1):
        p0 = (ac + sx * (gh + 0.06), -0.15, z_e + lift - 0.12)
        p1 = (ac, -0.15, apex + lift)
        mb_tr.add_beam(p0, p1, 0.48, 0.18, ms, fr=frf)
        z_kn = z_eo + (0.32 + 0.47) * slope + 0.06 - z_e
        ka, kb = sorted((ac + sx * (gh + 0.20), ac + sx * (gh - 0.44)))
        mb_tr.add_box(ka, kb, -0.47, 0.10, z_e - 0.22, z_e + max(0.55, z_kn), ms, fr=frf)
        mb_tr.add_box(ka - 0.03, kb + 0.03, -0.50, 0.13, z_e + max(0.55, z_kn), z_e + max(0.55, z_kn) + 0.10, ms, fr=frf)
    mb_tr.add_box(ac - 0.17, ac + 0.17, -0.33, 0.03, apex - 0.05, apex + 0.75, ms, fr=frf)
    mb_tr.add_box(ac - 0.21, ac + 0.21, -0.37, 0.07, apex + 0.75, apex + 0.85, ms, fr=frf)
    mb_tr.add_cyl_z(ac, -0.15, apex + 0.85, apex + 1.30, 0.26, ms, segs=4, r_top=0.01, fr=frf)
    # gable opening
    if kind == "oculus":
        zc = z_e + 0.42 * ht
        mb_tr.add_cyl_v(ac, -0.04, 0.05, zc, 0.50, ms, segs=28, fr=frf)
        mb_tr.add_cyl_v(ac, 0.05, 0.065, zc, 0.36, mats["bronze_frame"], segs=28, fr=frf)
        for k in range(-3, 4):
            zz = zc + k * 0.09
            hwz = math.sqrt(max(0.0, 0.33 ** 2 - (k * 0.09) ** 2))
            mb_tr.add_box(ac - hwz, ac + hwz, 0.065, 0.085, zz - 0.012, zz + 0.012, mats["iron_black"], fr=frf)
        for ang in (0, 90, 180, 270):
            ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            mb_tr.add_box(ac + ca * 0.43 - 0.06, ac + ca * 0.43 + 0.06, 0.05, 0.08, zc + sa * 0.43 - 0.06, zc + sa * 0.43 + 0.06, ms, fr=frf)
    else:
        z0, z1 = z_e + 0.30, z_e + 0.30 + min(1.25, 0.55 * ht)
        mb_tr.add_box(ac - 0.58, ac + 0.58, -0.02, 0.05, z0 - 0.10, z1 + 0.16, ms, fr=frf)
        for la0, la1 in ((ac - 0.44, ac - 0.06), (ac + 0.06, ac + 0.44)):
            _dark_sash(mb_t=mb_tr, la0=la0, la1=la1, za=z0, zb=z1, d0=0.05, d1=0.075, mats=mats, fr=frf)
    # slate cross-gable roof running back into the main roof
    sl = mats["slate_roof"]
    back = -3.2
    fa, fb = (ac - gh - 0.12, 0.08, z_e - 0.06), (ac, 0.08, apex + 0.07)
    ba, bb = (ac - gh - 0.12, back, z_e - 0.06), (ac, back, apex + 0.07)
    s_len = math.hypot(gh + 0.12, ht + 0.13) * 0.5
    uvs = ((0, 0), (1.6, 0), (1.6, s_len), (0, s_len))
    mb_rf.add_quad(fa, ba, bb, fb, sl, uvs=uvs, fr=frf)
    fa2, ba2 = (ac + gh + 0.12, 0.08, z_e - 0.06), (ac + gh + 0.12, back, z_e - 0.06)
    mb_rf.add_quad(ba2, fa2, fb, bb, sl, uvs=uvs, fr=frf)


# ---------------------------------------------------------------------------------------------------------------
# One long wing face (outer or courtyard), in a face frame (wall at v in [-WT, 0], outward +v)
# ---------------------------------------------------------------------------------------------------------------
def _wing_face(mb_sh, mb_tr, mb_gl, mb_rf, mb_in, frf, a_lo, a_hi, centers, w_wing, z_f1, z_f2, z_f3, z_eave, z_ridge,
               mats, omit_1f=(), bay_bis=(), frosted_2f=(), subway_a=None, gables=(), big_gables=(), downspouts=()):
    rows = [(z_f1 + 0.80, z_f1 + 2.85, 1), (z_f2 + 0.82, z_f2 + 2.38, 2), (z_f3 + 0.80, z_f3 + 2.32, 3)]
    ops, wins, gops, gwins, bays = [], [], [], [], []
    for bi, a in centers:
        for za, zb, fl in rows:
            if fl == 1 and bi in bay_bis:
                ops.append((a - 1.35, a + 1.35, z_f1 + 0.084, z_f1 + 3.00))
                continue
            if fl == 1 and bi in omit_1f:
                continue
            ops.append((a - HW, a + HW, za, zb))
            wins.append((a, za, zb, fl, fl == 2 and bi in frosted_2f))
        if bi in bay_bis:
            bays.append(a)
            gops.append((a - 1.35, a + 1.35, z_f1 - 0.001, z_f1 + 0.2))
        elif bi not in omit_1f:
            gops.append((a - 0.50, a + 0.50, 0.24, 0.84))
            gwins.append(a)
    # brick wall + garden skin + water table
    add_wall_u(mb_sh, -WT, 0.0, a_lo, a_hi, z_f1 + 0.084, z_eave, mats["brick_tudor"], openings=ops, fr=frf)
    add_wall_u(mb_sh, -SKIN, 0.0, a_lo, a_hi, 0.0, z_f1 + 0.084, mats["brick_tudor"], openings=gops, fr=frf)
    for (a0, a1) in _intervals_minus(a_lo - 0.03, a_hi + 0.03, [(a - 1.62, a + 1.62) for a in bays]):
        mb_tr.add_box(a0, a1, -0.02, 0.05, z_f1 - 0.06, z_f1 + 0.08, mats["limestone"], fr=frf)
    for a in gwins:
        _garden_window(mb_tr, a, mats, frf, recessed=True)
    for (a, za, zb, fl, fro) in wins:
        add_tudor_win_u(mb_tr, mb_gl, a - HW, a + HW, 0.0, -WT, za, zb, True, mats, n_cols=2, transom=(fl == 1),
                        frosted=fro, fr=frf)
    # interior plaster liners (subway tile in the bath)
    for fl_i, (zf, zc) in enumerate(((z_f1, z_f2 - 0.16), (z_f2, z_f3 - 0.16), (z_f3, z_eave - 0.16)), 1):
        segs = [(a_lo + 0.02, a_hi - 0.02, mats["drywall"])]
        if subway_a is not None and fl_i == 2:
            sa, sb = subway_a
            segs = [(a_lo + 0.02, sa, mats["drywall"]), (sa, sb, mats["subway_tile"]), (sb, a_hi - 0.02, mats["drywall"])]
        for s0, s1, mm in segs:
            add_wall_u(mb_in, -WT - 0.026, -WT - 0.004, s0, s1, zf + GAP, zc + 0.004, mm, openings=ops, fr=frf)
    # canted 1-storey limestone bay windows (copper hip roof), opened to the room
    for a in bays:
        frb = frf.child(a, 0.0, 0.0)
        _canted_bay(mb_tr, mb_gl, mb_in, mb_sh, frb, mats, 1.60, 0.95, 0.90, 0.22, z_f1, z_f1 + 3.05,
                    [(z_f1 + 0.80, z_f1 + 2.85, True)], n_front=3, n_side=1,
                    floors=[(z_f1, mats["oak_floor"])], ceilings=[z_f1 + 3.00], seats=[z_f1], roof="hip",
                    z_int_top=z_f1 + 3.02)
        add_opening_liners(mb_in, a - 1.35, a + 1.35, -WT - 0.026, -0.02, z_f1 + 0.084, z_f1 + 2.985, mats["drywall"],
                           sill=False, fr=frf)
    # eave: limestone eave course everywhere, iron gutter + soffit only where the roof eave runs
    z_eo = z_eave - 0.06
    run = 0.32 + 0.5 * w_wing
    slope = (z_ridge - z_eo) / run
    sl_tot = math.hypot(run, z_ridge - z_eo)
    vm = -0.5 * w_wing
    mb_tr.add_box(a_lo - 0.02, a_hi + 0.02, -0.02, 0.15, z_eave - 0.30, z_eave - 0.10, mats["limestone"], fr=frf)
    mb_tr.add_box(a_lo - 0.02, a_hi + 0.02, -0.02, 0.09, z_eave - 0.38, z_eave - 0.30, mats["limestone"], fr=frf)
    spans = []
    for bi, a in centers:
        if bi in gables:
            gh = 1.75 if bi in big_gables else 1.45
            spans.append((a - gh, a + gh, a, gh, bi in big_gables))
    spans.sort()
    edges = [(s[0], s[1]) for s in spans]
    for (s0, s1) in _intervals_minus(a_lo, a_hi, edges):
        _roof_strip(mb_rf, frf, s0, s1, 0.32, z_eo, slope, vm, z_ridge, sl_tot, mats)
        mb_tr.add_box(s0, s1, 0.20, 0.40, z_eo - 0.17, z_eo - 0.02, mats["iron_black"], fr=frf)
        mb_tr.add_box(s0, s1, 0.0, 0.30, z_eo - 0.06, z_eo - 0.03, mats["bronze_frame"], fr=frf)
    for (g0, g1, ac, gh, big) in spans:
        _roof_strip(mb_rf, frf, g0, g1, -0.36, z_eo, slope, vm, z_ridge, sl_tot, mats)
        _wall_gable(mb_sh, mb_tr, mb_rf, frf, ac, gh, z_eave, z_eo, slope, mats, kind=("oculus" if big else "lancet"))
    for a in downspouts:
        mb_tr.add_cyl_z(a, 0.11, 0.0, z_eo - 0.12, 0.055, mats["iron_black"], segs=10, fr=frf)
        mb_tr.add_box(a - 0.09, a + 0.09, 0.03, 0.30, z_eo - 0.40, z_eo - 0.12, mats["iron_black"], fr=frf)
        for zz in (1.6, 4.5, 7.5):
            mb_tr.add_box(a - 0.07, a + 0.07, -0.01, 0.17, zz, zz + 0.04, mats["iron_black"], fr=frf)
    return slope


def _roof_strip(mb_rf, frf, a0, a1, v_start, z_eo, slope, vm, z_ridge, sl_tot, mats):
    if a1 - a0 < 0.01:
        return
    z0 = z_eo + (0.32 - v_start) * slope
    run = 0.32 - vm
    s0 = (0.32 - v_start) / run * sl_tot
    uvs = ((a0 * 0.5, s0 * 0.5), (a1 * 0.5, s0 * 0.5), (a1 * 0.5, sl_tot * 0.5), (a0 * 0.5, sl_tot * 0.5))
    mb_rf.add_quad((a0, v_start, z0), (a1, v_start, z0), (a1, vm, z_ridge), (a0, vm, z_ridge), mats["slate_roof"],
                   uvs=uvs, fr=frf)


def _intervals_minus(lo, hi, cuts):
    out, cur = [], lo
    for (c0, c1) in sorted(cuts):
        if c0 > cur:
            out.append((cur, min(c0, hi)))
        cur = max(cur, c1)
    if hi > cur:
        out.append((cur, hi))
    return [(a, b) for (a, b) in out if b - a > 0.01]


def _add_wing_section(mb_sh, mb_tr, mb_gl, mb_rf, mb_in, fr_w: Frame, u0, u1, w_wing,
                      z_f1, z_f2, z_f3, z_eave, z_ridge, mats, is_right: bool, n_bays=8,
                      bay_win=(), frosted_2f_in_bays=(), omit_1f_in=False, omit_1f_out_bays=(), subway_2f_in_u=None,
                      omit_1f_end=False, end_v_cols=(-6.6, -4.2), end_1f_cols=None, gables_out=(1, 3, 5, 7), gables_in=(1, 4), big_gables_in=(4,), chimney=True):
    """One rectangular 45-deg chevron arm (u in [u0,u1], v in [-w_wing, 0]); outer face v=0, courtyard face v=-w."""
    L = u1 - u0
    margin = 1.8
    step = (L - 2 * margin) / n_bays
    centers_u = [u0 + margin + (k + 0.5) * step for k in range(n_bays)]

    def j_of(bi):
        return bi if is_right else n_bays - 1 - bi

    # solid plinth core (garden skins wrap it), floor slabs
    pu0 = u0 + (0.02 if is_right else SKIN)
    pu1 = u1 - (SKIN if is_right else 0.02)
    mb_sh.add_box(pu0, pu1, -w_wing + SKIN, -SKIN, 0.0, z_f1, mats["brick_tudor"], fr=fr_w)
    for zf in (z_f2, z_f3):
        mb_sh.add_box(u0 + 0.01, u1 - 0.01, -w_wing + WT - 0.02, -WT + 0.02, zf - 0.16, zf, mats["concrete"], fr=fr_w)
    mb_sh.add_box(u0 + 0.01, u1 - 0.01, -w_wing + WT - 0.02, -WT + 0.02, z_eave - 0.16, z_eave + 0.02, mats["concrete"], fr=fr_w)
    for zf, zc in ((z_f1, z_f2 - 0.16), (z_f2, z_f3 - 0.16), (z_f3, z_eave - 0.16)):
        mb_in.add_box(u0 + 0.02, u1 - 0.02, -w_wing + WT + 0.026, -WT - 0.026, zf + GAP, zf + 0.015,
                      mats["carpet_warm"] if zf > z_f1 + 0.5 else mats["oak_floor"], fr=fr_w)
        mb_in.add_box(u0 + 0.02, u1 - 0.02, -w_wing + WT + 0.004, -WT - 0.004, zc - 0.024, zc + 0.004, mats["ceil_white"], fr=fr_w)

    # the two long faces
    fr_out = fr_w
    fr_in = fr_w.child(0.0, -w_wing, 180.0)
    u_end = u1 if is_right else u0
    for side, frf, sg in (("out", fr_out, 1.0), ("in", fr_in, -1.0)):
        a_lo, a_hi = sorted((sg * u0, sg * u1))
        centers = [(bi, sg * uc) for bi, uc in enumerate(centers_u)]
        omit = set(range(n_bays)) if (side == "in" and omit_1f_in) else (set(omit_1f_out_bays) if side == "out" else set())
        bays = {bi for (s, bi) in bay_win if s == side}
        g_j = gables_out if side == "out" else gables_in
        gables = {bi for bi in range(n_bays) if j_of(bi) in g_j}
        big = {bi for bi in range(n_bays) if side == "in" and j_of(bi) in big_gables_in}
        sub = None
        if side == "in" and subway_2f_in_u is not None:
            sub = tuple(sorted((sg * subway_2f_in_u[0], sg * subway_2f_in_u[1])))
        # downspouts: outer end + pier between core-relative bays 3/4
        pier_bi = (3 if is_right else n_bays - 4)
        pier_u = centers_u[pier_bi] + 0.5 * step if is_right else centers_u[pier_bi] - 0.5 * step
        ds = [sg * (u_end - (0.42 if is_right else -0.42)), sg * pier_u]
        slope = _wing_face(mb_sh, mb_tr, mb_gl, mb_rf, mb_in, frf, a_lo, a_hi, centers, w_wing, z_f1, z_f2, z_f3,
                           z_eave, z_ridge, mats, omit_1f=omit, bay_bis=bays,
                           frosted_2f=(set(frosted_2f_in_bays) if side == "in" else set()),
                           subway_a=sub, gables=gables, big_gables=big, downspouts=ds)

    # ridge cap
    vm = -0.5 * w_wing
    mb_rf.add_box(u0, u1, vm - 0.13, vm + 0.13, z_ridge - 0.06, z_ridge + 0.05, mats["slate_roof"], fr=fr_w)

    # outer end wall (+ garden skin), limestone-coped full-width end gable
    ue0, ue1 = (u_end - WT, u_end) if is_right else (u_end, u_end + WT)
    v_cols = tuple(end_v_cols)
    cols_1f = () if omit_1f_end else (tuple(end_1f_cols) if end_1f_cols is not None else v_cols)
    rows = [(z_f1 + 0.80, z_f1 + 2.85), (z_f2 + 0.82, z_f2 + 2.38), (z_f3 + 0.80, z_f3 + 2.32)]
    end_ops = [(vc - HW, vc + HW, za, zb) for (za, zb) in rows for vc in (cols_1f if za < z_f2 else v_cols)]
    add_wall_v(mb_sh, ue0, ue1, -w_wing + WT + GAP, -WT - GAP, z_f1 + 0.084, z_eave, mats["brick_tudor"], openings=end_ops, fr=fr_w)
    for (va, vb, za, zb) in end_ops:
        add_tudor_win_v(mb_tr, mb_gl, va, vb, u_end, ue0 if is_right else ue1, za, zb, is_right, mats, n_cols=2,
                        transom=(za < z_f2), fr=fr_w)
    for zf, zc in ((z_f1, z_f2 - 0.16), (z_f2, z_f3 - 0.16), (z_f3, z_eave - 0.16)):
        ui0, ui1 = (ue0 - 0.026, ue0 - 0.006) if is_right else (ue1 + 0.006, ue1 + 0.026)
        add_wall_v(mb_in, ui0, ui1, -w_wing + WT + 0.03, -WT - 0.03, zf + GAP, zc - 0.026, mats["drywall"], openings=end_ops, fr=fr_w)
    fr_e = fr_w.child(u_end, 0.0, -90.0) if is_right else fr_w.child(u_end, 0.0, 90.0)
    es = 1.0 if is_right else -1.0          # end-frame a = -v (right) or a = v (left)
    e_lo, e_hi = sorted((-es * (-w_wing + SKIN), -es * (-SKIN)))
    g_cols = [-es * vc for vc in cols_1f]
    add_wall_u(mb_sh, -SKIN, 0.0, e_lo, e_hi, 0.0, z_f1 + 0.084, mats["brick_tudor"],
               openings=[(a - 0.5, a + 0.5, 0.24, 0.84) for a in g_cols], fr=fr_e)
    for a in g_cols:
        _garden_window(mb_tr, a, mats, fr_e, recessed=True)
    e_lo2, e_hi2 = sorted((-es * (-w_wing - 0.05), -es * 0.05))
    mb_tr.add_box(e_lo2, e_hi2, -0.02, 0.05, z_f1 - 0.06, z_f1 + 0.08, mats["limestone"], fr=fr_e)
    mb_tr.add_box(e_lo2, e_hi2, -0.02, 0.15, z_eave - 0.30, z_eave - 0.10, mats["limestone"], fr=fr_e)

    guv = ((0, 0), (w_wing * 0.5, 0), (w_wing * 0.25, (z_ridge - z_eave) * 0.5))
    if is_right:
        mb_sh.add_tri((u_end, -w_wing, z_eave + GAP), (u_end, 0.0, z_eave + GAP), (u_end, vm, z_ridge + 0.25), mats["brick_tudor"], uvs=guv, fr=fr_w)
        mb_sh.add_tri((ue0, 0.0, z_eave + GAP), (ue0, -w_wing, z_eave + GAP), (ue0, vm, z_ridge + 0.25), mats["brick_tudor"], uvs=guv, fr=fr_w)
    else:
        mb_sh.add_tri((u_end, 0.0, z_eave + GAP), (u_end, -w_wing, z_eave + GAP), (u_end, vm, z_ridge + 0.25), mats["brick_tudor"], uvs=guv, fr=fr_w)
        mb_sh.add_tri((ue1, -w_wing, z_eave + GAP), (ue1, 0.0, z_eave + GAP), (ue1, vm, z_ridge + 0.25), mats["brick_tudor"], uvs=guv, fr=fr_w)
    mb_tr.add_beam((u_end, -w_wing - 0.10, z_eave + 0.16), (u_end, vm - 0.12, z_ridge + 0.30), 0.46, 0.18, mats["limestone"], fr=fr_w)
    mb_tr.add_beam((u_end, +0.10, z_eave + 0.16), (u_end, vm + 0.12, z_ridge + 0.30), 0.46, 0.18, mats["limestone"], fr=fr_w)
    for vk in (-w_wing - 0.05, 0.05):
        ka, kb = sorted((u_end - es * 0.40, u_end + es * 0.10))
        va, vb = sorted((vk, vk + (0.55 if vk < -1 else -0.55)))
        mb_tr.add_box(ka, kb, va, vb, z_eave - 0.25, z_eave + 0.65, mats["limestone"], fr=fr_w)
    mb_tr.add_box(u_end - 0.20, u_end + 0.20, vm - 0.20, vm + 0.20, z_ridge + 0.20, z_ridge + 0.95, mats["limestone"], fr=fr_w)
    mb_tr.add_cyl_z(u_end, vm, z_ridge + 0.95, z_ridge + 1.45, 0.27, mats["limestone"], segs=4, r_top=0.01, fr=fr_w)
    # end-gable attic louvre in a limestone Tudor surround
    lu0, lu1 = (u_end + 0.004, u_end + 0.07) if is_right else (u_end - 0.07, u_end - 0.004)
    mb_tr.add_box(lu0, lu1, vm - 0.50, vm + 0.50, z_eave + 2.2, z_eave + 3.5, mats["limestone"], fr=fr_w)
    lb0, lb1 = (u_end + 0.07, u_end + 0.085) if is_right else (u_end - 0.085, u_end - 0.07)
    mb_tr.add_box(lb0, lb1, vm - 0.36, vm + 0.36, z_eave + 2.34, z_eave + 3.36, mats["bronze_frame"], fr=fr_w)
    for k in range(7):
        zz = z_eave + 2.42 + k * 0.13
        sb0, sb1 = (u_end + 0.085, u_end + 0.11) if is_right else (u_end - 0.11, u_end - 0.085)
        mb_tr.add_box(sb0, sb1, vm - 0.34, vm + 0.34, zz, zz + 0.03, mats["iron_black"], fr=fr_w)

    # tall slender chimney through the courtyard roof slope near the outer end (hero photo)
    if chimney:
        cu = (u1 - 2.2) if is_right else (u0 + 2.2)
        z_top = z_ridge + 3.3
        cv0, cv1 = -w_wing + 0.10, -w_wing + 1.40
        mb_rf.add_box(cu - 0.75, cu + 0.75, cv0, cv1, z_eave + 0.02, z_top - 0.40, mats["brick_tudor"], fr=fr_w)
        mb_rf.add_box(cu - 0.80, cu + 0.80, cv0 - 0.05, cv1 + 0.05, z_ridge + 0.40, z_ridge + 0.58, mats["limestone"], fr=fr_w)
        mb_rf.add_box(cu - 0.86, cu + 0.86, cv0 - 0.11, cv1 + 0.11, z_top - 0.40, z_top - 0.22, mats["limestone"], fr=fr_w)
        mb_rf.add_box(cu - 0.80, cu + 0.80, cv0 - 0.05, cv1 + 0.05, z_top - 0.22, z_top, mats["brick_tudor"], fr=fr_w)
        mb_rf.add_box(cu - 0.86, cu + 0.86, cv0 - 0.11, cv1 + 0.11, z_top, z_top + 0.10, mats["limestone"], fr=fr_w)
        for pu in (cu - 0.38, cu + 0.38):
            mb_rf.add_cyl_z(pu, 0.5 * (cv0 + cv1), z_top + 0.10, z_top + 0.62, 0.15, mats["limestone"], segs=16, r_top=0.11, fr=fr_w)
            mb_rf.add_cyl_z(pu, 0.5 * (cv0 + cv1), z_top + 0.62, z_top + 0.64, 0.085, mats["soot_dark"], segs=16, fr=fr_w)


# ---------------------------------------------------------------------------------------------------------------
# Complete hall
# ---------------------------------------------------------------------------------------------------------------
def build_chevron_hall(mb_sh, mb_tr, mb_gl, mb_rf, mb_in, fr_hall: Frame, cfg: dict, mats):
    """Build a complete Walter Scholer Tudor-Revival chevron residence hall (Warren, Wood, or Vawter)."""
    w_wing = 11.27
    z_f1, z_f2, z_f3 = cfg["z_f1"], cfg["z_f2"], cfg["z_f3"]
    z_eave, z_ridge, z_gable = cfg["z_eave"], cfg["z_ridge"], cfg["z_gable"]
    L_left, L_right = cfg["L_left"], cfg["L_right"]
    portal_on_courtyard = cfg.get("portal_on_courtyard", False)
    is_warren = (cfg["plaque_key"] == "tex_plaque_warren")
    is_vawter = (cfg["plaque_key"] == "tex_plaque_vawter")
    is_wood = portal_on_courtyard
    ms = mats["limestone"]
    rows3 = [(z_f1 + 0.80, z_f1 + 2.85), (z_f2 + 0.82, z_f2 + 2.38), (z_f3 + 0.80, z_f3 + 2.32)]

    # ===================== 1. CENTRAL CORE =====================
    core_poly = [(-6.50, 0.0), (-11.22, -4.72), (-3.25, -12.69), (-2.88, -13.32),
                 (+2.88, -13.32), (+3.25, -12.69), (+11.22, -4.72), (+6.50, 0.0)]
    mb_sh.add_prism(core_poly, 0.0, z_f1, mats["brick_tudor"], fr=fr_hall)
    mb_tr.add_box(-6.55, +6.55, -0.05, +0.06, z_f1 - 0.06, z_f1 + 0.08, ms, fr=fr_hall)
    mb_tr.add_box(-3.00, +3.00, -13.37, -13.26, z_f1 - 0.06, z_f1 + 0.08, ms, fr=fr_hall)
    core_in = [(-6.10, -0.36), (-10.65, -4.72), (-3.05, -12.35), (-2.65, -12.92),
               (+2.65, -12.92), (+3.05, -12.35), (+10.65, -4.72), (+6.10, -0.36)]
    core_f2_parts = [
        [(-6.10, -0.36), (-10.65, -4.72), (-3.05, -12.35), (-2.65, -12.92), (+1.48, -12.92), (+1.48, -0.36)],
        [(+1.50, -0.36), (+1.50, -8.68), (+6.70, -8.68), (+10.65, -4.72), (+6.10, -0.36)],
        [(+1.50, -12.92), (+2.65, -12.92), (+3.05, -12.35), (+4.85, -10.52), (+1.50, -10.52)],
    ]
    for p2 in core_f2_parts:
        mb_sh.add_prism(p2, z_f2 - 0.16, z_f2, mats["concrete"], fr=fr_hall)
        mb_in.add_prism(p2, z_f2 + GAP, z_f2 + 0.015, mats["oak_floor"], fr=fr_hall)
        mb_in.add_prism(p2, z_f2 - 0.182, z_f2 - 0.165, mats["ceil_white"], fr=fr_hall)
    for zf in (z_f3, z_eave):
        mb_sh.add_prism(core_in, zf - 0.16, zf + (0.04 if zf == z_eave else 0.0), mats["concrete"], fr=fr_hall)
    mb_in.add_prism(core_in, z_f1 + GAP, z_f1 + 0.015, mats["lobby_tile"], fr=fr_hall)
    mb_in.add_prism(core_in, z_f3 - 0.182, z_f3 - 0.162, mats["ceil_white"], fr=fr_hall)
    mb_in.add_prism(core_in, z_f3 + GAP, z_f3 + 0.015, mats["carpet_warm"], fr=fr_hall)
    mb_in.add_prism(core_in, z_eave - 0.182, z_eave - 0.160, mats["ceil_white"], fr=fr_hall)
    add_wall_u(mb_in, -6.55, -6.41, -6.20, +6.20, z_f3 + 0.018, z_eave - 0.165, mats["drywall"],
               openings=[(-0.90, +0.90, z_f3, z_f3 + 2.15)], fr=fr_hall)

    if not portal_on_courtyard:
        # ---- Warren / Vawter street front: Tudor-arched portal, corbelled 2F-3F oriel, crow-stepped gable ----
        p_door = (-0.72, +0.72, z_f1 + 0.084, z_f1 + 2.50)
        f_wins = [(sx * 4.5 - HW, sx * 4.5 + HW, za, zb) for (za, zb) in rows3 for sx in (-1, 1)]
        o_ops = [(-1.75, 1.75, z_f2 + 0.02, z_f3 - 0.20), (-1.75, 1.75, z_f3 + 0.02, z_eave - 0.20)]
        add_wall_u(mb_sh, -WT, 0.0, -6.50, +6.50, z_f1 + 0.084, z_eave, mats["brick_tudor"], openings=[p_door] + f_wins + o_ops, fr=fr_hall)
        for zf, zc in ((z_f1, z_f2 - 0.16), (z_f2, z_f3 - 0.16), (z_f3, z_eave - 0.16)):
            add_wall_u(mb_in, -WT - 0.026, -WT - 0.006, -6.10, +6.10, zf + GAP, zc - 0.026, mats["drywall"],
                       openings=[p_door] + f_wins + o_ops, fr=fr_hall)
        for (u0, u1, za, zb) in f_wins:
            add_tudor_win_u(mb_tr, mb_gl, u0, u1, 0.0, -WT, za, zb, True, mats, n_cols=2, transom=(za < z_f2), fr=fr_hall)
        for (u0, u1, za, zb) in o_ops:
            add_opening_liners(mb_in, u0, u1, -WT - 0.026, -0.03, za, zb, mats["drywall"], sill=False, fr=fr_hall)
        for sx in (-1, 1):
            _garden_window(mb_tr, sx * 4.5, mats, fr_hall, recessed=False)
        # portal
        add_tudor_arch_portal(mb_tr, 0.72, z_f1 + 1.95, 0.55, 1.22, z_f1 + 2.78, +0.10, -WT - 0.045, z_f1, mats,
                              door_d=(-0.18, -0.24), facing_plus_d=True, fr=fr_hall)
        lant_u, plq_u = (-1.75, (1.85, 2.95)) if is_warren else (1.75, (-2.95, -1.85))
        add_iron_lantern(mb_tr, lant_u, 0.0, z_f1 + 2.25, +1, mats, fr=fr_hall)
        pa, pb = plq_u
        mb_tr.add_box(pa - 0.05, pb + 0.05, 0.0, 0.03, z_f1 + 1.50, z_f1 + 2.20, mats["bronze_frame"], fr=fr_hall)
        mb_tr.add_quad((pa, +0.034, z_f1 + 1.55), (pb, +0.034, z_f1 + 1.55), (pb, +0.034, z_f1 + 2.15), (pa, +0.034, z_f1 + 2.15),
                       mats[cfg["plaque_key"]], uvs=((1, 0), (0, 0), (0, 1), (1, 1)), fr=fr_hall)
        # corbelled 3-sided oriel over 2F-3F, opened to the 2F/3F lounges
        _canted_bay(mb_tr, mb_gl, mb_in, mb_sh, fr_hall, mats, 2.0, 1.15, 0.85, 0.22, z_f2, z_eave + 0.25,
                    [(z_f2 + 0.80, z_f2 + 2.40, False), (z_f3 + 0.78, z_f3 + 2.36, False)], n_front=3, n_side=1,
                    floors=[(z_f2, mats["oak_floor"]), (z_f3, mats["carpet_warm"])], slabs=[z_f3],
                    ceilings=[z_f3 - 0.20, z_eave - 0.20], seats=[z_f2, z_f3], v_back=-0.36,
                    base=False, corbel=(z_f1 + 2.98, z_f2 - 0.16), roof="flat", z_int_top=z_eave - 0.18)
        # limestone entry steps with stepped cheek walls and iron rails
        for s in range(6):
            zs_top = z_f1 - s * (z_f1 / 6.0)
            mb_tr.add_box(-2.10, +2.10, +0.06 + s * 0.42, +0.06 + (s + 1) * 0.42, 0.0, zs_top, ms, fr=fr_hall)
        for sx in (-1, 1):
            ca, cb = sorted((sx * 2.10, sx * 2.55))
            mb_tr.add_box(ca, cb, 0.06, 1.30, 0.0, z_f1 + 0.42, ms, fr=fr_hall)
            mb_tr.add_box(ca - 0.03, cb + 0.03, 0.03, 1.33, z_f1 + 0.42, z_f1 + 0.52, ms, fr=fr_hall)
            mb_tr.add_box(ca, cb, 1.30, 2.62, 0.0, z_f1 * 0.45 + 0.30, ms, fr=fr_hall)
            mb_tr.add_box(ca - 0.03, cb + 0.03, 1.27, 2.65, z_f1 * 0.45 + 0.30, z_f1 * 0.45 + 0.40, ms, fr=fr_hall)
        for ru in (-1.92, +1.92):
            mb_tr.add_cyl_z(ru, +0.25, z_f1 + GAP, z_f1 + 0.90, 0.022, mats["iron_black"], segs=8, fr=fr_hall)
            mb_tr.add_cyl_z(ru, +2.42, 0.22, 1.08, 0.022, mats["iron_black"], segs=8, fr=fr_hall)
            mb_tr.add_beam((ru, +0.25, z_f1 + 0.92), (ru, +2.42, 1.10), 0.044, 0.038, mats["iron_black"], fr=fr_hall)
            for k in range(1, 6):
                t = k / 6.0
                vv = 0.25 + t * 2.17
                zt = (z_f1 + 0.92) + t * (1.10 - (z_f1 + 0.92))
                zb_ = z_f1 - (vv - 0.06) / 0.42 * (z_f1 / 6.0)
                mb_tr.add_cyl_z(ru, vv, max(0.02, zb_), zt, 0.012, mats["iron_black"], segs=6, fr=fr_hall)
        # crow-stepped limestone-coped central gable with small gable windows and attic louvre
        mb_sh.add_tri((-6.50, 0.0, z_eave + GAP), (+6.50, 0.0, z_eave + GAP), (0.0, 0.0, z_gable), mats["brick_tudor"],
                      uvs=((0, 0), (6.5, 0), (3.25, (z_gable - z_eave) * 0.5)), fr=fr_hall)
        mb_tr.add_box(-0.62, +0.62, +0.0, +0.07, z_eave + 2.60, z_eave + 4.20, ms, fr=fr_hall)
        mb_tr.add_box(-0.46, +0.46, +0.07, +0.085, z_eave + 2.74, z_eave + 4.06, mats["bronze_frame"], fr=fr_hall)
        for k in range(8):
            zz = z_eave + 2.82 + k * 0.15
            mb_tr.add_box(-0.44, 0.44, 0.085, 0.11, zz, zz + 0.035, mats["iron_black"], fr=fr_hall)
        for sx in (-1, 1):
            gz0 = z_eave + 0.35
            gz1 = gz0 + 1.05
            mb_tr.add_box(sx * 4.5 - 0.62, sx * 4.5 + 0.62, -0.02, 0.05, gz0 - 0.12, gz1 + 0.20, ms, fr=fr_hall)
            for la0, la1 in ((sx * 4.5 - 0.48, sx * 4.5 - 0.06), (sx * 4.5 + 0.06, sx * 4.5 + 0.48)):
                _dark_sash(mb_tr, la0, la1, gz0, gz1, 0.05, 0.075, mats, fr_hall)
        for k in range(6):
            frac = k / 6.0
            xu = 6.50 * (1.0 - frac)
            zs = z_eave + frac * (z_gable - z_eave)
            for sx in (-1, 1):
                a0_, a1_ = sorted((sx * (xu + 0.12), sx * (xu - 1.20)))
                mb_tr.add_box(a0_, a1_, -0.36, +0.12, zs, zs + (z_gable - z_eave) / 6.0 + 0.10, mats["brick_tudor"], fr=fr_hall)
                mb_tr.add_box(a0_ - 0.04, a1_ + 0.04, -0.40, +0.16, zs + (z_gable - z_eave) / 6.0 + 0.10,
                              zs + (z_gable - z_eave) / 6.0 + 0.26, ms, fr=fr_hall)
        mb_tr.add_box(-0.22, 0.22, -0.30, 0.10, z_gable, z_gable + 0.70, ms, fr=fr_hall)
        mb_tr.add_cyl_z(0.0, -0.10, z_gable + 0.70, z_gable + 1.20, 0.28, ms, segs=4, r_top=0.01, fr=fr_hall)
    else:
        # ---- Wood west (3rd St) face ----
        f_wins = [(-4.82, -3.38, za, zb) for (za, zb) in rows3] + [(3.38, 4.82, za, zb) for (za, zb) in rows3] + \
                 [(-1.30, 1.30, za, zb) for (za, zb) in rows3]
        add_wall_u(mb_sh, -WT, 0.0, -6.50, +6.50, z_f1 + 0.084, z_eave, mats["brick_tudor"], openings=f_wins, fr=fr_hall)
        for zf, zc in ((z_f1, z_f2 - 0.16), (z_f2, z_f3 - 0.16), (z_f3, z_eave - 0.16)):
            add_wall_u(mb_in, -WT - 0.026, -WT - 0.006, -6.10, +6.10, zf + GAP, zc - 0.026, mats["drywall"], openings=f_wins, fr=fr_hall)
        for (u0, u1, za, zb) in f_wins:
            add_tudor_win_u(mb_tr, mb_gl, u0, u1, 0.0, -WT, za, zb, True, mats, n_cols=(3 if (u1 - u0) > 2.2 else 2),
                            transom=(za < z_f2), fr=fr_hall)
        for ac in (-4.1, 0.0, 4.1):
            _garden_window(mb_tr, ac, mats, fr_hall, recessed=False, hw=(0.62 if ac == 0.0 else 0.50))
        mb_sh.add_tri((-6.50, 0.0, z_eave + GAP), (+6.50, 0.0, z_eave + GAP), (0.0, 0.0, z_gable), mats["brick_tudor"],
                      uvs=((0, 0), (6.5, 0), (3.25, (z_gable - z_eave) * 0.5)), fr=fr_hall)
        mb_tr.add_box(-0.62, +0.62, +0.0, +0.07, z_eave + 2.60, z_eave + 4.20, ms, fr=fr_hall)
        mb_tr.add_box(-0.46, +0.46, +0.07, +0.085, z_eave + 2.74, z_eave + 4.06, mats["bronze_frame"], fr=fr_hall)
        for k in range(8):
            zz = z_eave + 2.82 + k * 0.15
            mb_tr.add_box(-0.44, 0.44, 0.085, 0.11, zz, zz + 0.035, mats["iron_black"], fr=fr_hall)
        mb_tr.add_beam((-6.62, -0.15, z_eave + 0.14), (-0.10, -0.15, z_gable + 0.16), 0.48, 0.18, ms, fr=fr_hall)
        mb_tr.add_beam((+6.62, -0.15, z_eave + 0.14), (+0.10, -0.15, z_gable + 0.16), 0.48, 0.18, ms, fr=fr_hall)
        mb_tr.add_box(-0.20, 0.20, -0.32, 0.06, z_gable + 0.05, z_gable + 0.80, ms, fr=fr_hall)
        mb_tr.add_cyl_z(0.0, -0.13, z_gable + 0.80, z_gable + 1.30, 0.27, ms, segs=4, r_top=0.01, fr=fr_hall)
        for sx in (-1, 1):
            ka, kb = sorted((sx * 6.95, sx * 6.25))
            mb_tr.add_box(ka, kb, -0.45, 0.12, z_eave - 0.25, z_eave + 0.70, ms, fr=fr_hall)

    # ---- courtyard central wall (v in [-13.32, -13.32+WT]) + corner piers ----
    if portal_on_courtyard:
        c_ops = [(-1.40, 1.40, z_f1 + 0.084, z_f1 + 2.70), (-2.20, 2.20, z_f2 + 0.02, z_f3 - 0.20), (-2.20, 2.20, z_f3 + 0.02, z_eave - 0.20)]
    else:
        c_ops = [(-0.62, 0.62, z_f1 + 0.084, z_f1 + 2.55), (-1.80, +1.80, z_f2 + 0.82, z_f2 + 2.42), (-1.80, +1.80, z_f3 + 0.80, z_f3 + 2.38)]
    add_wall_u(mb_sh, -13.32, -13.32 + WT, -3.45, +3.45, z_f1 + 0.084, z_eave, mats["brick_tudor"], openings=c_ops, fr=fr_hall)
    for sgn in (-1, +1):
        u_a, u_b = (2.85, 3.65) if sgn > 0 else (-3.65, -2.85)
        mb_sh.add_box(u_a, u_b, -13.32, -12.50, z_f1, z_eave, mats["brick_tudor"], fr=fr_hall)
        di_a, di_b = (2.74, 3.82) if sgn > 0 else (-3.82, -2.74)
        for zf, zc in ((z_f1, z_f2 - 0.16), (z_f2, z_f3 - 0.16), (z_f3, z_eave - 0.16)):
            mb_in.add_box(di_a, di_b, -12.98, -12.26, zf + GAP, zc + 0.004, mats["drywall"], fr=fr_hall)
    for zf, zc in ((z_f1, z_f2 - 0.16), (z_f2, z_f3 - 0.16), (z_f3, z_eave - 0.16)):
        add_wall_u(mb_in, -13.32 + WT + 0.004, -13.32 + WT + 0.026, -3.20, +3.20, zf + GAP, zc + 0.004, mats["drywall"],
                   openings=c_ops, fr=fr_hall)
    fr_cy = fr_hall.child(0.0, -13.32, 180.0)       # courtyard face frame: a = -u, outward +v
    if portal_on_courtyard:
        # 3-storey canted limestone portal pavilion (hero photo): arched door, lanterns, plaque, 2F/3F leaded bays
        door = {"a": 0.62, "zs": z_f1 + 2.0, "rise": 0.55, "A": 1.10, "z_top": z_f1 + 2.85}
        _canted_bay(mb_tr, mb_gl, mb_in, mb_sh, fr_cy, mats, 2.60, 1.75, 0.90, 0.30, z_f1, z_eave + 0.35,
                    [(z_f2 + 0.80, z_f2 + 2.40, False), (z_f3 + 0.78, z_f3 + 2.36, False)], n_front=3, n_side=1,
                    floors=[(z_f1, mats["lobby_tile"]), (z_f2, mats["oak_floor"]), (z_f3, mats["carpet_warm"])],
                    slabs=[z_f2, z_f3], ceilings=[z_f2 - 0.20, z_f3 - 0.20, z_eave - 0.20], seats=[z_f2, z_f3],
                    v_back=-0.36, base=True, roof="flat", door=door, plaque_mat=mats[cfg["plaque_key"]],
                    pinnacles=True, z_int_top=z_eave - 0.18)
        for (u0, u1, za, zb) in c_ops:
            add_opening_liners(mb_in, u0, u1, -WT - 0.026, -0.03, za, zb, mats["drywall"], sill=False, fr=fr_cy)
        # plaster the main-wall face inside the 1F vestibule above the inner opening
        add_wall_u(mb_in, 0.0, 0.022, -2.25, 2.25, z_f1 + 0.015, z_f2 - 0.20, mats["drywall"],
                   openings=[(-1.40, 1.40, z_f1, z_f1 + 2.70)], fr=fr_cy)
        for s in range(5):
            mb_tr.add_box(-1.50, 1.50, 0.90 + s * 0.36, 0.90 + (s + 1) * 0.36, 0.0, z_f1 - s * (z_f1 / 5.0), ms, fr=fr_cy)
        for sx in (-1, 1):
            ca, cb = sorted((sx * 1.50, sx * 1.85))
            mb_tr.add_box(ca, cb, 0.90, 2.70, 0.0, 0.55, ms, fr=fr_cy)
            mb_tr.add_box(ca - 0.03, cb + 0.03, 0.87, 2.73, 0.55, 0.65, ms, fr=fr_cy)
        # courtyard gable above the pavilion: blind paired lancets + carved niche
        mb_sh.add_tri((-4.20, -13.32, z_eave + GAP), (+4.20, -13.32, z_eave + GAP), (0.0, -13.32, z_gable), mats["brick_tudor"],
                      uvs=((0, 0), (4.2, 0), (2.1, (z_gable - z_eave) * 0.5)), fr=fr_hall)
        g0, g1 = z_eave + 1.10, z_eave + 2.60
        mb_tr.add_box(-0.70, 0.70, -0.02, 0.05, g0 - 0.12, g1 + 0.18, ms, fr=fr_cy)
        for la0, la1 in ((-0.56, -0.06), (0.06, 0.56)):
            _dark_sash(mb_tr, la0, la1, g0, g1, 0.05, 0.075, mats, fr_cy)
        mb_tr.add_box(-0.42, 0.42, -0.02, 0.10, z_eave + 3.20, z_eave + 4.70, ms, fr=fr_cy)
        mb_tr.add_box(-0.28, 0.28, 0.10, 0.12, z_eave + 3.34, z_eave + 4.40, mats["slate_roof"], fr=fr_cy)
        mb_tr.add_cyl_z(0.0, 0.16, z_eave + 3.34, z_eave + 4.25, 0.16, ms, segs=12, r_top=0.10, fr=fr_cy)
        mb_tr.add_beam((-4.32, -0.15, z_eave + 0.16), (-0.10, -0.15, z_gable + 0.16), 0.48, 0.18, ms, fr=fr_cy)
        mb_tr.add_beam((+4.32, -0.15, z_eave + 0.16), (+0.10, -0.15, z_gable + 0.16), 0.48, 0.18, ms, fr=fr_cy)
        mb_tr.add_box(-0.20, 0.20, -0.32, 0.06, z_gable + 0.05, z_gable + 0.80, ms, fr=fr_cy)
        mb_tr.add_cyl_z(0.0, -0.13, z_gable + 0.80, z_gable + 1.30, 0.27, ms, segs=4, r_top=0.01, fr=fr_cy)
    else:
        add_tudor_arch_portal(mb_tr, 0.62, z_f1 + 2.0, 0.55, 1.05, z_f1 + 2.82, +0.08, -WT - 0.04, z_f1, mats,
                              door_d=(-0.16, -0.22), facing_plus_d=True, fr=fr_cy)
        for (u0, u1, za, zb) in c_ops[1:]:
            add_tudor_win_u(mb_tr, mb_gl, u0, u1, 0.0, -WT, za, zb, True, mats, n_cols=3, fr=fr_cy)
        for s in range(4):
            mb_tr.add_box(-1.30, 1.30, 0.08 + s * 0.36, 0.08 + (s + 1) * 0.36, 0.0, z_f1 - s * (z_f1 / 4.0), ms, fr=fr_cy)
        mb_sh.add_tri((-3.20, -13.32, z_eave + GAP), (+3.20, -13.32, z_eave + GAP), (0.0, -13.32, z_ridge - 0.60), mats["brick_tudor"],
                      uvs=((0, 0), (3.2, 0), (1.6, (z_ridge - z_eave) * 0.5)), fr=fr_hall)
        mb_tr.add_beam((-3.32, -0.15, z_eave + 0.16), (-0.10, -0.15, z_ridge - 0.44), 0.48, 0.18, ms, fr=fr_cy)
        mb_tr.add_beam((+3.32, -0.15, z_eave + 0.16), (+0.10, -0.15, z_ridge - 0.44), 0.48, 0.18, ms, fr=fr_cy)
        mb_tr.add_cyl_v(0.0, -0.04, 0.05, z_eave + 2.3, 0.45, ms, segs=28, fr=fr_cy)
        mb_tr.add_cyl_v(0.0, 0.05, 0.065, z_eave + 2.3, 0.32, mats["bronze_frame"], segs=28, fr=fr_cy)

    # ---- core angled shoulders (45-deg links) ----
    for sgn in (-1, +1):
        fr_sh = fr_hall.child(sgn * 6.50, 0.0, -45.0 * sgn)
        ua, ub = (0.02, 6.66) if sgn > 0 else (-6.66, -0.02)
        wc = 3.30 * sgn
        sh_ops = [(wc - HW, wc + HW, za, zb) for (za, zb) in rows3]
        add_wall_u(mb_sh, -WT, 0.0, ua, ub, z_f1 + 0.084, z_eave, mats["brick_tudor"], openings=sh_ops, fr=fr_sh)
        mb_tr.add_box(ua, ub, -0.02, +0.06, z_f1 - 0.06, z_f1 + 0.08, ms, fr=fr_sh)
        mb_tr.add_box(ua, ub, -0.02, 0.15, z_eave - 0.30, z_eave - 0.10, ms, fr=fr_sh)
        for zf, zc in ((z_f1, z_f2 - 0.16), (z_f2, z_f3 - 0.16), (z_f3, z_eave - 0.16)):
            add_wall_u(mb_in, -WT - 0.026, -WT - 0.006, ua, ub, zf + GAP, zc - 0.026, mats["drywall"], openings=sh_ops, fr=fr_sh)
            mb_in.add_box(ua, ub, -WT - 0.048, -WT - 0.026, zf + GAP, zf + 0.14, mats["walnut"], fr=fr_sh)
        for (u0, u1, za, zb) in sh_ops:
            add_tudor_win_u(mb_tr, mb_gl, u0, u1, 0.0, -WT, za, zb, True, mats, n_cols=2, transom=(za < z_f2), fr=fr_sh)
        _garden_window(mb_tr, wc, mats, fr_sh, recessed=False)
        mb_tr.add_box(min(ua, ub) - 0.02, max(ua, ub) + 0.02, 0.20, 0.40, z_eave - 0.23, z_eave - 0.08, mats["iron_black"], fr=fr_sh)
    if not portal_on_courtyard:
        mb_tr.add_box(-6.52, 6.52, -0.02, 0.15, z_eave - 0.30, z_eave - 0.10, ms, fr=fr_hall)

    # ---- core slate roof joining both 45-deg wing ridges ----
    z_eo = z_eave - 0.06
    rL, rR = (-7.23, -8.70, z_ridge), (+7.23, -8.70, z_ridge)
    sl = mats["slate_roof"]
    ruv = ((0, 0), (6.6, 0), (4.5, 3.6), (2.1, 3.6))
    mb_rf.add_quad((-6.65, +0.32, z_eo), (+6.65, +0.32, z_eo), (+4.50, -6.66, z_ridge), (-4.50, -6.66, z_ridge), sl, uvs=ruv, fr=fr_hall)
    mb_rf.add_quad((+6.65, +0.32, z_eo), (+11.45, -4.48, z_eo), rR, (+4.50, -6.66, z_ridge), sl, uvs=ruv, fr=fr_hall)
    mb_rf.add_quad((-11.45, -4.48, z_eo), (-6.65, +0.32, z_eo), (-4.50, -6.66, z_ridge), rL, sl, uvs=ruv, fr=fr_hall)
    mb_rf.add_quad((+3.10, -13.60, z_eo), (-3.10, -13.60, z_eo), (-4.50, -6.66, z_ridge), (+4.50, -6.66, z_ridge), sl, uvs=ruv, fr=fr_hall)
    mb_rf.add_tri((+3.10, -13.60, z_eo), (+4.50, -6.66, z_ridge), rR, sl, uvs=((0, 0), (3.6, 0), (3.6, 3.6)), fr=fr_hall)
    mb_rf.add_tri((-3.10, -13.60, z_eo), rL, (-4.50, -6.66, z_ridge), sl, uvs=((0, 0), (3.6, 0), (3.6, 3.6)), fr=fr_hall)
    mb_rf.add_quad((-6.50, +0.02, z_eave), (-6.50, -6.66, z_eave), (0.0, -6.66, z_gable - 0.15), (0.0, +0.02, z_gable), sl, uvs=ruv, fr=fr_hall)
    mb_rf.add_quad((+6.50, -6.66, z_eave), (+6.50, +0.02, z_eave), (0.0, +0.02, z_gable), (0.0, -6.66, z_gable - 0.15), sl, uvs=ruv, fr=fr_hall)
    if portal_on_courtyard:
        mb_rf.add_quad((-4.20, -13.34, z_eave), (-4.20, -6.66, z_eave), (0.0, -6.66, z_gable - 0.15), (0.0, -13.34, z_gable), sl, uvs=ruv, fr=fr_hall)
        mb_rf.add_quad((+4.20, -6.66, z_eave), (+4.20, -13.34, z_eave), (0.0, -13.34, z_gable), (0.0, -6.66, z_gable - 0.15), sl, uvs=ruv, fr=fr_hall)
    mb_tr.add_box(-6.60, 6.60, 0.20, 0.40, z_eo - 0.17, z_eo - 0.02, mats["iron_black"], fr=fr_hall) if portal_on_courtyard else None
    # core chimney (tall, limestone-capped)
    cz0, cz1 = z_eave + 0.02, z_ridge + 3.0
    mb_rf.add_box(5.35, 6.65, -10.15, -8.85, cz0, cz1 - 0.30, mats["brick_tudor"], fr=fr_hall)
    mb_rf.add_box(5.25, 6.75, -10.25, -8.75, z_ridge + 0.30, z_ridge + 0.48, ms, fr=fr_hall)
    mb_rf.add_box(5.24, 6.76, -10.26, -8.74, cz1 - 0.30, cz1 - 0.14, ms, fr=fr_hall)
    mb_rf.add_box(5.30, 6.70, -10.20, -8.80, cz1 - 0.14, cz1, mats["brick_tudor"], fr=fr_hall)
    mb_rf.add_box(5.24, 6.76, -10.26, -8.74, cz1, cz1 + 0.09, ms, fr=fr_hall)
    for pv in (-9.82, -9.18):
        mb_rf.add_cyl_z(6.0, pv, cz1 + 0.09, cz1 + 0.58, 0.14, ms, segs=16, r_top=0.10, fr=fr_hall)

    # ===================== 2. LEFT & RIGHT 45-deg CHEVRON WINGS =====================
    fr_right = fr_hall.child(+11.22, -4.72, -45.0)
    fr_left = fr_hall.child(-11.22, -4.72, +45.0)
    nr, nl = cfg["n_bays_r"], cfg["n_bays_l"]
    if is_wood:
        bay_r, bay_l = [("in", 4)], []
    else:
        bay_r, bay_l = [("out", 0)], [("out", nl - 1)]
    _add_wing_section(mb_sh, mb_tr, mb_gl, mb_rf, mb_in, fr_right, +0.02, L_right, w_wing,
                      z_f1, z_f2, z_f3, z_eave, z_ridge, mats, True, n_bays=nr,
                      bay_win=bay_r, omit_1f_in=is_warren, omit_1f_end=is_warren,
                      # Wood: the SW dining connector abuts the end wall from x=-25.2 (v<-4.9) -> only the
                      # outer 1F end column stays open; columns re-centred symmetrically on the gable (vm=-5.65)
                      end_v_cols=((-7.6, -3.7) if is_wood else (-6.6, -4.2)),
                      end_1f_cols=((-3.7,) if is_wood else None))
    _add_wing_section(mb_sh, mb_tr, mb_gl, mb_rf, mb_in, fr_left, -L_left, -0.02, w_wing,
                      z_f1, z_f2, z_f3, z_eave, z_ridge, mats, False, n_bays=nl,
                      bay_win=bay_l,
                      frosted_2f_in_bays=((2, 3) if is_wood else ()),
                      omit_1f_in=is_vawter,
                      omit_1f_out_bays=((0, 1) if is_wood else ()),
                      subway_2f_in_u=((-23.70, -16.00) if is_wood else None))

    return {"core": fr_hall, "right": fr_right, "left": fr_left}
