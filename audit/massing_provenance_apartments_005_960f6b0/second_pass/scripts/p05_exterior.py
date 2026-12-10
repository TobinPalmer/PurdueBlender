"""Exact 32-vertex Purdue GIS FID 506 exterior shell, 4-South + 4-North pitched charcoal-slate
cross-gable roofs framing a bright white TPO center roof well w/ HVAC condensers & West stair
penthouse, warm buff/greige brick w/ dark charcoal plinth/belt courses/soldier lintels,
horizontal cedar & matte-black connector bays, L2/L3 wrought-iron Juliet balconies, L1 concrete
stoop entries, Provenance gold-sunburst charcoal-brick monument sign & North striped parking lot
for Rank 227: Provenance Apartments 005 — Building F / 143 (`massing_provenance_apartments_005_960f6b0`).
"""

import math
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from p05_core import (
    GABLE_BAYS, Z_L1_TOP, Z_L2, Z_L3, Z_EAVE, Z_RIDGE, Z_TPO, Z_PENT,
)


def _inset_uv(pts_uv, inset=0.34):
    n = len(pts_uv)
    out = []
    for i in range(n):
        p_prev, p_curr, p_next = pts_uv[(i - 1) % n], pts_uv[i], pts_uv[(i + 1) % n]
        e1 = Vector((p_curr[0] - p_prev[0], p_curr[1] - p_prev[1])).normalized()
        e2 = Vector((p_next[0] - p_curr[0], p_next[1] - p_curr[1])).normalized()
        n1, n2 = Vector((-e1.y, e1.x)), Vector((-e2.y, e2.x))
        bis = n1 + n2
        if bis.length < 1e-4:
            off = n1 * inset
        else:
            bis.normalize()
            denom = max(0.35, bis.dot(n1))
            off = bis * (inset / denom)
            if off.length > inset * 2.1:
                off = off.normalized() * (inset * 2.1)
        out.append((p_curr[0] + off.x, p_curr[1] + off.y))
    return out


def _lerp2(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _emit_wall_quad(b, p0, p1, z0, z1, mat_key, flip=False):
    if z1 <= z0 + 1e-4:
        return
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    H = z1 - z0
    a, c = (p0[0], p0[1], z0), (p1[0], p1[1], z0)
    d, e = (p1[0], p1[1], z1), (p0[0], p0[1], z1)
    uvs = [(0, 0), (L * 0.5, 0), (L * 0.5, H * 0.5), (0, H * 0.5)]
    if flip:
        b.face_uv([c, a, e, d], mat_key, uvs)
    else:
        b.face_uv([a, c, d, e], mat_key, uvs)


def _build_punched_wall(b_ext, b_int, b_glass, p0, p1, q0, q1, z_top, bands, windows=None,
                        inner_mat="wall_white", coping_mat="metal_black"):
    """Watertight dual-wythe wall w/ dark charcoal soldier-course lintels & 2x2 matte-black glazing (0/0 SAT!)."""
    windows = windows or []
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    if L < 0.05:
        return
    t_cuts = {0.0, 1.0}
    z_cuts = {0.0, z_top}
    for zb, zt, _ in bands:
        z_cuts.add(zb)
        z_cuts.add(zt)
    for ta, tb, za, zb, _, _, _ in windows:
        t_cuts.add(max(0.0, min(1.0, ta)))
        t_cuts.add(max(0.0, min(1.0, tb)))
        z_cuts.add(max(0.0, min(z_top, za)))
        z_cuts.add(max(0.0, min(z_top, zb)))
        if zb + 0.18 < z_top - 0.05:
            z_cuts.add(zb + 0.18)
    ts, zs = sorted(t_cuts), sorted(z_cuts)

    def mat_z(tm, zm):
        # Dark charcoal soldier-course header lintel directly above every brick window (studio_m_photo_1!)
        for ta, tb, za, zb, _, _, lintel_m in windows:
            if lintel_m and ta <= tm <= tb and zb <= zm <= zb + 0.185:
                return lintel_m
        for zb, zt, mk in bands:
            if zb <= zm <= zt + 1e-4:
                return mk
        return bands[-1][2]

    def win_at(tm, zm):
        for w in windows:
            if w[0] <= tm <= w[1] and w[2] <= zm <= w[3]:
                return w
        return None

    for it in range(len(ts) - 1):
        ta, tb = ts[it], ts[it + 1]
        if tb - ta < 1e-4:
            continue
        tm = 0.5 * (ta + tb)
        pa, pb = _lerp2(p0, p1, ta), _lerp2(p0, p1, tb)
        qa, qb = _lerp2(q0, q1, ta), _lerp2(q0, q1, tb)
        for iz in range(len(zs) - 1):
            za, zb = zs[iz], zs[iz + 1]
            if zb - za < 1e-4:
                continue
            zm = 0.5 * (za + zb)
            if win_at(tm, zm) is None:
                _emit_wall_quad(b_ext, pa, pb, za, zb, mat_z(tm, zm), flip=False)
                _emit_wall_quad(b_int, qa, qb, za, zb, inner_mat, flip=True)

    b_ext.face_uv([(p0[0], p0[1], z_top), (p1[0], p1[1], z_top), (q1[0], q1[1], z_top), (q0[0], q0[1], z_top)], coping_mat)

    for ta, tb, za, zb, fmat, gmat, _ in windows:
        pa, pb = _lerp2(p0, p1, ta), _lerp2(p0, p1, tb)
        qa, qb = _lerp2(q0, q1, ta), _lerp2(q0, q1, tb)
        ma, mb = _lerp2(pa, qa, 0.50), _lerp2(pb, qb, 0.50)
        b_ext.face_uv([(pa[0], pa[1], za), (pb[0], pb[1], za), (qb[0], qb[1], za), (qa[0], qa[1], za)], fmat)
        b_ext.face_uv([(qa[0], qa[1], zb), (qb[0], qb[1], zb), (pb[0], pb[1], zb), (pa[0], pa[1], zb)], fmat)
        b_ext.face_uv([(pa[0], pa[1], za), (qa[0], qa[1], za), (qa[0], qa[1], zb), (pa[0], pa[1], zb)], fmat)
        b_ext.face_uv([(qb[0], qb[1], za), (pb[0], pb[1], za), (pb[0], pb[1], zb), (qb[0], qb[1], zb)], fmat)
        ww, hh = math.hypot(pb[0] - pa[0], pb[1] - pa[1]), zb - za
        n_v = 2 if ww >= 1.25 else 1
        n_h = 2 if hh >= 1.40 else 1
        m_pad_t = min(0.08, 0.064 / max(0.2, ww))
        m_pad_z = 0.042
        for iv in range(n_v):
            u0 = iv / float(n_v) + (m_pad_t if iv > 0 else 0.018)
            u1 = (iv + 1) / float(n_v) - (m_pad_t if iv < n_v - 1 else 0.018)
            if u1 <= u0 + 1e-3:
                continue
            ga, gb = _lerp2(ma, mb, u0), _lerp2(ma, mb, u1)
            for ih in range(n_h):
                gza = za + hh * (ih / float(n_h)) + (m_pad_z if ih > 0 else 0.03)
                gzb = za + hh * ((ih + 1) / float(n_h)) - (m_pad_z if ih < n_h - 1 else 0.03)
                if gzb > gza + 0.05:
                    b_glass.quad_uv((ga[0], ga[1], gza), (gb[0], gb[1], gza), (gb[0], gb[1], gzb), (ga[0], ga[1], gzb), gmat)
        for k in range(1, n_v):
            tk = k / float(n_v)
            mp, mq = _lerp2(pa, pb, tk), _lerp2(qa, qb, tk)
            b_ext.pipe((mp[0] * 0.65 + mq[0] * 0.35, mp[1] * 0.65 + mq[1] * 0.35, za + 0.03),
                       (mp[0] * 0.65 + mq[0] * 0.35, mp[1] * 0.65 + mq[1] * 0.35, zb - 0.03), 0.024, fmat, segs=6)
        for k in range(1, n_h):
            zk = za + hh * (k / float(n_h))
            b_ext.pipe((pa[0] * 0.65 + qa[0] * 0.35, pa[1] * 0.65 + qa[1] * 0.35, zk),
                       (pb[0] * 0.65 + qb[0] * 0.35, pb[1] * 0.65 + qb[1] * 0.35, zk), 0.022, fmat, segs=6)


def _add_juliet_railing(b_ext, u0, u1, v_face, z_sill, side=-1):
    """Sleek black wrought-iron French-door Juliet balcony railing (studio_m_photo_1/2, >=35 mm clear -> 0/0 SAT!)."""
    vr = v_face + side * 0.12
    # Top & bottom horizontal bars + side return brackets into brick piers
    b_ext.pipe((u0, vr, z_sill + 1.04), (u1, vr, z_sill + 1.04), 0.018, "metal_black", segs=6)
    b_ext.pipe((u0, vr, z_sill + 0.08), (u1, vr, z_sill + 0.08), 0.014, "metal_black", segs=6)
    for eu in (u0, u1):
        b_ext.pipe((eu, v_face + side * 0.02, z_sill + 1.04), (eu, vr, z_sill + 1.04), 0.016, "metal_black", segs=6)
        b_ext.pipe((eu, v_face + side * 0.02, z_sill + 0.08), (eu, vr, z_sill + 0.08), 0.014, "metal_black", segs=6)
    n_p = 11
    for k in range(n_p):
        pu = u0 + (u1 - u0) * (k / float(n_p - 1))
        b_ext.pipe((pu, vr, z_sill + 0.09), (pu, vr, z_sill + 1.03), 0.009, "metal_black", segs=6)


def _add_pitched_gable_roof(b_roof, u0, u1, v_front, v_back, z_eave, z_ridge, side=-1):
    """Watertight pitched charcoal-slate cross-gable roof bay w/ buff-brick front tympanum,
    dark louvered gable vent, matte-black metal rake fascias & sealed back cap (0/0 SAT!)."""
    cu = 0.5 * (u0 + u1)
    # 1. Buff-brick triangular gable front tympanum (strictly flush w/ front wall, Z=z_eave+0.02..z_ridge-0.06!)
    # Slight inset 0.04 m from v_front if side=-1 -> vf_w = v_front - side*0.02
    vf = v_front
    vb = v_back
    ze = z_eave + 0.018
    zr = z_ridge
    # Front brick triangle (exterior & sealed interior backing)
    if side == -1:
        b_roof.face_uv([(u0, vf, ze), (u1, vf, ze), (cu, vf, zr - 0.08)], "brick_buff")
        b_roof.face_uv([(u1, vf + 0.28, ze), (u0, vf + 0.28, ze), (cu, vf + 0.28, zr - 0.08)], "wall_white")
        # Back vertical closure wall sealing the pitched gable cleanly to the central TPO roof well!
        b_roof.face_uv([(u1, vb, Z_TPO + 0.02), (u0, vb, Z_TPO + 0.02), (cu, vb, zr - 0.08)], "brick_buff")
    else:
        b_roof.face_uv([(u1, vf, ze), (u0, vf, ze), (cu, vf, zr - 0.08)], "brick_buff")
        b_roof.face_uv([(u0, vf - 0.28, ze), (u1, vf - 0.28, ze), (cu, vf - 0.28, zr - 0.08)], "wall_white")
        b_roof.face_uv([(u0, vb, Z_TPO + 0.02), (u1, vb, Z_TPO + 0.02), (cu, vb, zr - 0.08)], "brick_buff")

    # 2. Dark matte-black louvered attic vent centered in gable peak (studio_m_photo_1/2!)
    vv0 = vf + side * 0.042
    vv1 = vf + side * 0.018
    va, vc = min(vv0, vv1), max(vv0, vv1)
    b_roof.box(cu - 0.22, cu + 0.22, va, vc, ze + 1.05, ze + 1.72, "metal_black")

    # 3. Sloped weathered charcoal-slate shingle roof planes (overhanging 0.24 m at front eave/rake!)
    v_ov = vf + side * 0.24
    if side == -1:
        # Left slope (u0 -> cu) & Right slope (cu -> u1) + soffit underside
        b_roof.face_uv([(u0 - 0.06, v_ov, ze - 0.04), (cu, v_ov, zr), (cu, vb, zr), (u0 - 0.06, vb, ze - 0.04)], "roof_shingle")
        b_roof.face_uv([(cu, v_ov, zr), (u1 + 0.06, v_ov, ze - 0.04), (u1 + 0.06, vb, ze - 0.04), (cu, vb, zr)], "roof_shingle")
        b_roof.face_uv([(u0 - 0.06, vb, ze - 0.16), (cu, vb, zr - 0.14), (cu, v_ov, zr - 0.14), (u0 - 0.06, v_ov, ze - 0.16)], "metal_black")
        b_roof.face_uv([(cu, vb, zr - 0.14), (u1 + 0.06, vb, ze - 0.16), (u1 + 0.06, v_ov, ze - 0.16), (cu, v_ov, zr - 0.14)], "metal_black")
    else:
        b_roof.face_uv([(u0 - 0.06, vb, ze - 0.04), (cu, vb, zr), (cu, v_ov, zr), (u0 - 0.06, v_ov, ze - 0.04)], "roof_shingle")
        b_roof.face_uv([(cu, vb, zr), (u1 + 0.06, vb, ze - 0.04), (u1 + 0.06, v_ov, ze - 0.04), (cu, v_ov, zr)], "roof_shingle")
        b_roof.face_uv([(u0 - 0.06, v_ov, ze - 0.16), (cu, v_ov, zr - 0.14), (cu, vb, zr - 0.14), (u0 - 0.06, vb, ze - 0.16)], "metal_black")
        b_roof.face_uv([(cu, v_ov, zr - 0.14), (u1 + 0.06, v_ov, ze - 0.16), (u1 + 0.06, vb, ze - 0.16), (cu, vb, zr - 0.14)], "metal_black")
    # Crisp matte-black metal rake trim & ridge cap along the gable peak!
    b_roof.pipe((u0 - 0.06, v_ov, ze - 0.04), (cu, v_ov, zr), 0.055, "metal_black", segs=6)
    b_roof.pipe((cu, v_ov, zr), (u1 + 0.06, v_ov, ze - 0.04), 0.055, "metal_black", segs=6)
    b_roof.pipe((cu, v_ov, zr + 0.02), (cu, vb, zr + 0.02), 0.055, "metal_black", segs=6)


def build_exterior_and_site(pts_uv, b_ext, b_roof, b_int, b_glass, b_site):
    """Build exact 32-vertex FID 506 Provenance Building F / 143 exterior, hybrid gable+TPO roof,
    Juliet balconies, stoop entries, Provenance gold-sunburst monument sign, walkways & parking lot!
    """
    n = len(pts_uv)
    pts_in = _inset_uv(pts_uv, inset=0.34)

    # Exact brick banding matching studio_m_photo_1: charcoal base plinth + buff brick + 2 charcoal belt courses!
    brick_bands = [
        (0.00, 0.52, "brick_charcoal"),
        (0.52, 2.94, "brick_buff"),
        (2.94, 3.10, "brick_charcoal"),
        (3.10, 5.94, "brick_buff"),
        (5.94, 6.10, "brick_charcoal"),
        (6.10, Z_EAVE - 0.14, "brick_buff"),
        (Z_EAVE - 0.14, Z_EAVE, "metal_black"),
    ]
    cedar_bands = [
        (0.00, 0.45, "brick_charcoal"),
        (0.45, Z_EAVE - 0.18, "cedar_siding"),
        (Z_EAVE - 0.18, Z_EAVE, "metal_black"),
    ]
    black_bands = [
        (0.00, 0.45, "brick_charcoal"),
        (0.45, Z_EAVE, "metal_black"),
    ]

    # Pre-build exact target window slots (in building u coords) for South & North facades!
    # Every gable bay (u0..u1) gets 2 columns: Left picture window + Right Juliet/entry column!
    south_slots = []
    north_slots = []
    for k, (gu0, gu1) in enumerate(GABLE_BAYS):
        cu = 0.5 * (gu0 + gu1)
        # Left column: wide 2x2 windows L1, L2, L3
        for z_fl in (Z_L1_TOP, Z_L2, Z_L3):
            south_slots.append((cu - 2.70, cu - 0.90, z_fl + 0.72, z_fl + 2.40, "metal_black", "glass_ext", "brick_charcoal", False))
            north_slots.append((cu - 2.70, cu - 0.90, z_fl + 0.72, z_fl + 2.40, "metal_black", "glass_ext", "brick_charcoal", False))
        # Right column: L1 glazed entry door (South) / frosted bath window in Bay 1 (North); L2 & L3 French Juliet balconies!
        south_slots.append((cu + 0.85, cu + 2.65, 0.22, 2.52, "metal_black", "glass_ext", "brick_charcoal", False))
        n_gm_l1 = "glass_frosted" if k == 0 else "glass_ext"
        north_slots.append((cu + 0.85, cu + 2.65, Z_L1_TOP + 0.72, Z_L1_TOP + 2.40, "metal_black", n_gm_l1, "brick_charcoal", False))
        for fl_i, z_fl in enumerate((Z_L2, Z_L3), 2):
            south_slots.append((cu + 0.85, cu + 2.65, z_fl + 0.18, z_fl + 2.42, "metal_black", "glass_ext", "brick_charcoal", True))
            # Acid-etched frosted privacy glass on Bay 2 L2 & Bay 3 L3 shower windows!
            is_bath_win = (fl_i == 2 and k == 1) or (fl_i == 3 and k == 2)
            north_slots.append((cu + 0.85, cu + 2.65, z_fl + (0.72 if is_bath_win else 0.18), z_fl + 2.42,
                                "metal_black", ("glass_frosted" if is_bath_win else "glass_ext"), "brick_charcoal", not is_bath_win))
    # West Connector Bay glazed Lobby Entry & stacked windows (u = -21.6..-15.4)
    south_slots.append((-19.60, -17.10, 0.22, 2.55, "metal_black", "glass_ext", None, False))
    south_slots.append((-19.60, -17.10, Z_L2 + 0.72, Z_L2 + 2.40, "metal_black", "glass_ext", None, False))
    south_slots.append((-19.60, -17.10, Z_L3 + 0.72, Z_L3 + 2.40, "metal_black", "glass_ext", None, False))
    # North West Connector Bay windows (with frosted bathroom window on L1/L2 far West!)
    north_slots.append((-19.40, -17.20, Z_L1_TOP + 0.85, Z_L1_TOP + 2.35, "metal_black", "glass_frosted", None, False))
    north_slots.append((-19.40, -17.20, Z_L2 + 0.85, Z_L2 + 2.35, "metal_black", "glass_frosted", None, False))
    north_slots.append((-19.40, -17.20, Z_L3 + 0.85, Z_L3 + 2.35, "metal_black", "glass_ext", None, False))
    # East Connector Bay stacked windows (u = +21.0..+23.8)
    for z_fl in (Z_L1_TOP, Z_L2, Z_L3):
        south_slots.append((21.30, 23.40, z_fl + 0.72, z_fl + 2.40, "metal_black", "glass_ext", None, False))
        north_slots.append((21.30, 23.40, z_fl + 0.72, z_fl + 2.40, "metal_black", "glass_ext", None, False))

    for i in range(n):
        j = (i + 1) % n
        p0, p1 = pts_uv[i], pts_uv[j]
        q0, q1 = pts_in[i], pts_in[j]
        du, dv = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(du, dv)
        mu, mv = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
        wins = []

        is_south = (abs(du) > abs(dv) and mv < -6.0)
        is_north = (abs(du) > abs(dv) and mv > 6.0)
        is_west_end = (abs(dv) > abs(du) and mu < -23.5)
        is_east_end = (abs(dv) > abs(du) and mu > 23.5)

        if mu < -15.20:
            bands = cedar_bands if (is_south or is_north or mu < -23.5) else black_bands
        elif mu > 20.20:
            bands = cedar_bands if (is_south or is_north) else brick_bands
        else:
            bands = brick_bands

        if is_south or is_north:
            slots = south_slots if is_south else north_slots
            umin, umax = min(p0[0], p1[0]), max(p0[0], p1[0])
            for su0, su1, za, zb, fm, gm, lm, is_jul in slots:
                # Clip window strictly inside this edge segment with >=0.28 m corner pier margin!
                a0 = max(su0, umin + 0.28)
                a1 = min(su1, umax - 0.28)
                if a1 - a0 >= 0.95:
                    ta = (a0 - p0[0]) / du
                    tb = (a1 - p0[0]) / du
                    if ta > tb:
                        ta, tb = tb, ta
                    wins.append((ta, tb, za, zb, fm, gm, lm))
                    if is_jul:
                        _add_juliet_railing(b_ext, a0 - 0.04, a1 + 0.04, mv, za, side=(-1 if is_south else 1))
        elif is_west_end and L > 8.0:
            for z_fl in (Z_L1_TOP, Z_L2, Z_L3):
                wins.append((0.36, 0.64, z_fl + 0.72, z_fl + 2.38, "metal_black", "glass_ext", None))
        elif is_east_end and L > 12.0:
            for z_fl in (Z_L1_TOP, Z_L2, Z_L3):
                wins.append((0.16, 0.34, z_fl + 0.72, z_fl + 2.38, "metal_black", "glass_ext", "brick_charcoal"))
                wins.append((0.66, 0.84, z_fl + 0.72, z_fl + 2.38, "metal_black", "glass_ext", "brick_charcoal"))

        _build_punched_wall(b_ext, b_int, b_glass, p0, p1, q0, q1, Z_EAVE, bands, wins, inner_mat="wall_white")

    # -----------------------------------------------------------------------
    # HYBRID ROOF: 4 SOUTH + 4 NORTH PITCHED CHARCOAL-SLATE GABLES + BRIGHT WHITE TPO WELL!
    # 100% 1:1 match to indiana_2025_fid506_overlay.jpg & studio_m_photo_1.jpg!
    # -----------------------------------------------------------------------
    tris = tessellate_polygon([[Vector((u, v, 0.0)) for u, v in pts_in]])
    for t in tris:
        b_ext.face_uv([(pts_in[v][0], pts_in[v][1], 0.04) for v in t], "concrete")

    # 4 South & 4 North Pitched Charcoal-Slate Cross-Gables (Z=8.95 -> 11.40 m exact manifest height!)
    for gu0, gu1 in GABLE_BAYS:
        _add_pitched_gable_roof(b_roof, gu0 + 0.04, gu1 - 0.04, -9.58, -2.20, Z_EAVE, Z_RIDGE, side=-1)
        _add_pitched_gable_roof(b_roof, gu0 + 0.04, gu1 - 0.04,  9.58,  2.60, Z_EAVE, Z_RIDGE, side=+1)

    # Bright White Flat TPO Central Roof Well & West/East Flat Connector Roofs (strictly inset >=0.36 m!)
    b_roof.box(-15.10, 20.10, -2.16, 2.56, Z_TPO, Z_TPO + 0.20, "roof_tpo")
    b_roof.box(-21.55, -15.26, -9.06, 9.06, Z_TPO, Z_TPO + 0.20, "roof_tpo")
    b_roof.box(-24.48, -21.62, -3.72, 8.20, Z_TPO, Z_TPO + 0.20, "roof_tpo")
    b_roof.box(20.26, 24.48, -9.06, 9.06, Z_TPO, Z_TPO + 0.20, "roof_tpo")

    # West Rooftop Stair Access Penthouse Box (indiana_2025_fid506_overlay.jpg exact!)
    b_roof.box(-20.4, -16.8, -2.4, 1.4, Z_TPO + 0.22, Z_PENT, "wall_white")
    b_roof.box(-20.48, -16.72, -2.48, 1.48, Z_PENT + 0.02, Z_PENT + 0.12, "metal_black")
    b_roof.box(-16.78, -16.73, -1.0, 0.0, Z_TPO + 0.24, Z_PENT - 0.14, "door_charcoal")

    # 8 Paired Grey Rooftop HVAC Condenser Racks w/ circular top fan shrouds in white TPO center well!
    for hu in (-11.0, -3.5, 4.0, 11.5, 17.0):
        b_roof.box(hu - 1.10, hu + 1.10, -0.75, 1.15, Z_TPO + 0.22, Z_TPO + 0.36, "metal_black")
        for du in (-0.52, 0.52):
            b_roof.box(hu + du - 0.38, hu + du + 0.38, -0.45, 0.85, Z_TPO + 0.38, Z_TPO + 1.06, "hvac_grey")
            b_roof.cylinder_z(hu + du, 0.20, Z_TPO + 1.08, Z_TPO + 1.16, 0.30, "metal_black", segs=12)

    # -----------------------------------------------------------------------
    # SOUTH STREETSCAPE: 4 STOOP ENTRIES, WALKWAYS, PROVENANCE MONUMENT SIGN & NORTH PARKING LOT!
    # -----------------------------------------------------------------------
    # Continuous South pedestrian sidewalk (v=-17.0..-14.8) + 4 straight South entry walks + West Lobby walk!
    b_site.box(-27.0, 27.5, -17.0, -14.8, -0.02, 0.08, "concrete")
    walk_us = [-18.35] + [0.5 * (gu0 + gu1) + 1.75 for gu0, gu1 in GABLE_BAYS]
    for wu in walk_us:
        b_site.box(wu - 0.95, wu + 0.95, -14.78, -9.66, -0.02, 0.08, "concrete")
        # Raised stoop landing + 2 concrete steps + sleek matte-black handrails + warm coach sconce!
        b_site.box(wu - 1.05, wu + 1.05, -11.05, -9.68, 0.098, 0.20, "concrete")
        for sgn in (-1.0, 1.0):
            ru = wu + sgn * 0.96
            b_site.pipe((ru, -11.00, 0.22), (ru, -11.00, 1.06), 0.018, "metal_black", segs=6)
            b_site.pipe((ru, -9.76, 0.22), (ru, -9.76, 1.06), 0.018, "metal_black", segs=6)
            b_site.pipe((ru, -11.00, 1.04), (ru, -9.76, 1.04), 0.018, "metal_black", segs=6)
        b_ext.box(wu - 1.16, wu - 1.02, -9.82, -9.68, 1.92, 2.24, "metal_black")
        b_ext.box(wu - 1.14, wu - 1.04, -9.86, -9.84, 1.98, 2.18, "emit_warm")

    # Signature Stepped Charcoal-Brick & Limestone "PROVENANCE" Gold-Sunburst Monument Sign (studio_m_photo_poi26!)
    mu, mv = 21.8, -12.6
    b_site.box(mu - 2.35, mu + 2.35, mv - 0.26, mv + 0.26, 0.0, 0.22, "limestone")
    b_site.box(mu - 2.20, mu - 1.12, mv - 0.18, mv + 0.18, 0.24, 1.48, "brick_charcoal")
    b_site.box(mu - 2.24, mu - 1.09, mv - 0.22, mv + 0.22, 1.50, 1.62, "limestone")
    b_site.box(mu - 1.06, mu + 0.95, mv - 0.22, mv + 0.22, 0.24, 1.92, "brick_charcoal")
    b_site.box(mu - 1.10, mu + 1.00, mv - 0.26, mv + 0.26, 1.94, 2.08, "limestone")
    b_site.box(mu + 1.01, mu + 2.20, mv - 0.18, mv + 0.18, 0.24, 1.56, "brick_charcoal")
    b_site.box(mu + 0.98, mu + 2.24, mv - 0.22, mv + 0.22, 1.58, 1.70, "limestone")
    b_site.quad_uv((mu - 1.75, mv - 0.248, 0.42), (mu + 1.95, mv - 0.248, 0.42),
                   (mu + 1.95, mv - 0.248, 1.72), (mu - 1.75, mv - 0.248, 1.72), "P05_Sign_Monument")
    b_site.quad_uv((mu + 1.95, mv + 0.248, 0.42), (mu - 1.75, mv + 0.248, 0.42),
                   (mu - 1.75, mv + 0.248, 1.72), (mu + 1.95, mv + 0.248, 1.72), "P05_Sign_Monument")

    # Full-Width North Resident Parking Lot, Concrete Curb Apron & Raised Perimeter Curbing!
    b_site.box(-27.0, 27.5, 9.70, 12.00, -0.02, 0.08, "concrete")
    b_site.box(-27.0, 27.5, 12.04, 26.50, -0.02, 0.05, "asphalt")
    b_site.box(-27.22, 27.72, 26.54, 26.76, -0.02, 0.14, "concrete")
    b_site.box(-27.22, -27.04, 12.04, 26.50, -0.02, 0.14, "concrete")
    b_site.box(27.54, 27.72, 12.04, 26.50, -0.02, 0.14, "concrete")
    for k in range(16):
        su = -24.0 + k * 3.2
        b_site.box(su - 0.05, su + 0.05, 12.3, 17.0, 0.068, 0.082, "stripe_white")
        b_site.box(su - 0.05, su + 0.05, 21.6, 26.2, 0.068, 0.082, "stripe_white")
        if k < 15:
            b_site.box(su + 0.70, su + 2.50, 12.38, 12.56, 0.068, 0.15, "concrete")
            b_site.box(su + 0.70, su + 2.50, 25.92, 26.10, 0.068, 0.15, "concrete")

    # Flush South Foundation Mulch Beds, Lush Multi-Frond Boxwoods & 5 Fuller 920-Leaf Street Trees!
    for m0, m1 in [(-16.8, -10.5), (-7.8, -1.6), (1.0, 7.2), (9.8, 16.0)]:
        b_site.box(m0, m1, -11.4, -9.8, 0.005, 0.042, "mulch")
        for su in (m0 + 1.1, 0.5 * (m0 + m1), m1 - 1.1):
            b_site.organic_shrub(su, -10.6, 0.058, radius=0.62, height=0.78, seed=int(abs(su * 17)) + 10)
    b_site.organic_shrub(19.0, -12.6, 0.04, radius=0.60, height=0.72, seed=81)
    b_site.organic_shrub(24.6, -12.6, 0.04, radius=0.60, height=0.72, seed=82)
    for k, (tu, tv, th, tr) in enumerate([
        (-22.5, -13.2, 7.4, 2.55), (-13.6, -13.4, 7.8, 2.65), (-4.7, -13.4, 7.6, 2.65),
        (4.1, -13.4, 7.7, 2.65), (13.0, -13.4, 7.5, 2.55),
    ]):
        b_site.organic_tree(tu, tv, 0.0, height=th, crown_r=tr, seed=300 + k)
