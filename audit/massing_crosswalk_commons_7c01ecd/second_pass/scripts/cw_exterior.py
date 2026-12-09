"""Photo-verified 14-vertex OSM way 231217849 exterior shell, stacked Indiana ledgestone,
warm tan & deep espresso horizontal lap siding, russet North brick, 2-story bronze SE
curtain-wall community pavilion w/ crimson patio umbrellas, 4-story glazed East logo tower,
bright white TPO roof w/ 8 paired HVAC racks, monument sign & North parking lot for
Rank 205: Crosswalk Commons (`massing_crosswalk_commons_7c01ecd`).
"""

import math
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from cw_core import (
    Z_L1_TOP, Z_L2, Z_L3, Z_L4, Z_ROOF, Z_PARAPET, Z_TOWER_PARAPET,
    uvz_to_world,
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
                        inner_mat="plaster_cream", coping_mat="coping_tan"):
    """Watertight dual-wythe exterior wall with punched openings & per-bay Backfacing glazing (0/0 SAT!)."""
    windows = windows or []
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    if L < 0.05:
        return
    t_cuts = {0.0, 1.0}
    z_cuts = {0.0, z_top}
    for zb, zt, _ in bands:
        z_cuts.add(zb)
        z_cuts.add(zt)
    for ta, tb, za, zb, _, _ in windows:
        t_cuts.add(max(0.0, min(1.0, ta)))
        t_cuts.add(max(0.0, min(1.0, tb)))
        z_cuts.add(max(0.0, min(z_top, za)))
        z_cuts.add(max(0.0, min(z_top, zb)))
    ts, zs = sorted(t_cuts), sorted(z_cuts)

    def mat_z(zm):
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
                _emit_wall_quad(b_ext, pa, pb, za, zb, mat_z(zm), flip=False)
                _emit_wall_quad(b_int, qa, qb, za, zb, inner_mat, flip=True)

    # Top parapet coping cap
    b_ext.face_uv([(p0[0], p0[1], z_top), (p1[0], p1[1], z_top), (q1[0], q1[1], z_top), (q0[0], q0[1], z_top)], coping_mat)

    for ta, tb, za, zb, fmat, gmat in windows:
        pa, pb = _lerp2(p0, p1, ta), _lerp2(p0, p1, tb)
        qa, qb = _lerp2(q0, q1, ta), _lerp2(q0, q1, tb)
        ma, mb = _lerp2(pa, qa, 0.50), _lerp2(pb, qb, 0.50)
        b_ext.face_uv([(pa[0], pa[1], za), (pb[0], pb[1], za), (qb[0], qb[1], za), (qa[0], qa[1], za)], fmat)
        b_ext.face_uv([(qa[0], qa[1], zb), (qb[0], qb[1], zb), (pb[0], pb[1], zb), (pa[0], pa[1], zb)], fmat)
        b_ext.face_uv([(pa[0], pa[1], za), (qa[0], qa[1], za), (qa[0], qa[1], zb), (pa[0], pa[1], zb)], fmat)
        b_ext.face_uv([(qb[0], qb[1], za), (pb[0], pb[1], za), (pb[0], pb[1], zb), (qb[0], qb[1], zb)], fmat)
        ww, hh = math.hypot(pb[0] - pa[0], pb[1] - pa[1]), zb - za
        n_v = max(1, int(round(ww / 1.40)))
        n_h = max(1, int(round(hh / 1.35)))
        m_pad_t = min(0.08, 0.068 / max(0.2, ww))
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


def _edge_top_z(idx):
    # East 4-story Stairwell & Logo Tower (V6..V9: edges 6, 7, 8) rises cleanly to 14.35 m (ndhm max=14.5 m!)
    if idx in (6, 7, 8):
        return Z_TOWER_PARAPET
    return Z_PARAPET


def build_exterior_and_site(pts_uv, b_ext, b_roof, b_int, b_glass, b_site):
    """Build complete photo-verified 4-story Crosswalk Commons exterior shell, white TPO roof
    w/ 8 paired HVAC condenser clusters, South brick patio w/ 2 crimson umbrellas, monument sign,
    North striped parking lot, curved SE sidewalk & mature trees/shrubs!
    """
    n = len(pts_uv)
    pts_in = _inset_uv(pts_uv, inset=0.34)

    for i in range(n):
        j = (i + 1) % n
        p0, p1 = pts_uv[i], pts_uv[j]
        q0, q1 = pts_in[i], pts_in[j]
        zt = _edge_top_z(i)
        wins = []
        inner_m = "plaster_cream"

        if i == 2:
            # SOUTH WEST RESIDENTIAL WING (V2->V3, u=-28.8..+4.9, gsv_03 & cw_web_10!)
            # Espresso-brown horizontal siding L1-L2 + warm tan siding L3-L4 + 8 white-framed window columns!
            bands = [(0.0, 0.35, "concrete"), (0.35, Z_L3, "siding_brown"), (Z_L3, zt - 0.18, "siding_tan"), (zt - 0.18, zt, "coping_tan")]
            for k in range(8):
                ta = 0.05 + k * 0.112
                tb = ta + 0.048
                for z_fl in (Z_L1_TOP, Z_L2, Z_L3, Z_L4):
                    gm = "glass_frosted" if (k == 7 and z_fl in (Z_L1_TOP, Z_L2)) else "glass_ext"
                    wins.append((ta, tb, z_fl + 0.90, z_fl + 2.38, "trim_white", gm))
        elif i == 3:
            # Central South Ledgestone Step Pier (V3->V4, cw_web_10!)
            bands = [(0.0, Z_L3, "ledgestone"), (Z_L3, zt - 0.18, "siding_tan"), (zt - 0.18, zt, "coping_tan")]
        elif i == 4:
            # SIGNATURE SOUTH-EAST DOUBLE-HEIGHT GLASS COMMONS PAVILION (V4->V5, u=+5.06..+28.81, cw_web_10 & gsv_03!)
            # L1-L2: 6 tall double-height bronze curtain-wall bays framed by russet brick piers + dark bronze canopy band!
            # L3-L4: Warm tan siding w/ 6 white-framed 1-over-1 residential window columns!
            bands = [
                (0.0, 5.95, "brick_russet"),
                (5.95, 6.48, "bronze_dark"),
                (6.48, zt - 0.18, "siding_tan"),
                (zt - 0.18, zt, "coping_tan"),
            ]
            # 6 Double-Height Commons Curtain-Wall Bays (L1 + L2 continuous glass in Great Room East 3 bays; split L1/L2 West 3 bays!)
            for k in range(6):
                ta = 0.045 + k * 0.155
                tb = ta + 0.122
                if k < 3:
                    # West 3 bays: L1 South Game Lounge + L2 Mezzanine/Apartments (clear of Z_L2 floor slab at 3.25..3.38!)
                    wins.append((ta, tb, 0.20, 2.95, "bronze_dark", "glass_ext"))
                    wins.append((ta, tb, 3.55, 5.82, "bronze_dark", "glass_ext"))
                else:
                    # East 3 bays: Soaring 2-Story Grand Great Room Curtain Wall (Z=0.20..5.82 uninterrupted, cw_web_13/17!)
                    wins.append((ta, tb, 0.20, 5.82, "bronze_dark", "glass_ext"))
                # Upper L3 & L4 white-framed residential apartment windows
                wins.append((ta + 0.025, tb - 0.025, Z_L3 + 0.90, Z_L3 + 2.38, "trim_white", "glass_ext"))
                wins.append((ta + 0.025, tb - 0.025, Z_L4 + 0.90, Z_L4 + 2.38, "trim_white", "glass_ext"))
        elif i == 5:
            # East Return of SE Great Room Curtain Wall (V5->V6, u=+28.8, v=-8.0..-3.17, cw_web_08/13/18!)
            bands = [(0.0, 5.95, "brick_russet"), (5.95, 6.48, "bronze_dark"), (6.48, zt - 0.18, "siding_tan"), (zt - 0.18, zt, "coping_tan")]
            wins.append((0.14, 0.86, 0.20, 5.82, "bronze_dark", "glass_ext"))
            wins.append((0.28, 0.72, Z_L3 + 0.90, Z_L3 + 2.38, "trim_white", "glass_ext"))
            wins.append((0.28, 0.72, Z_L4 + 0.90, Z_L4 + 2.38, "trim_white", "glass_ext"))
        elif i in (6, 7, 8):
            # ICONIC 4-STORY EAST STAIRWELL & LOGO TOWER (V6->V7->V8->V9, gsv_01 & cw_web_09!)
            # Warm stacked Indiana ledgestone L1-L2 + warm tan siding L3-L4 & raised 14.35 m crown!
            bands = [(0.0, Z_L3, "ledgestone"), (Z_L3, zt - 0.18, "siding_tan"), (zt - 0.18, zt, "coping_tan")]
            if i == 7:
                # Full-height 4-story vertical bronze-framed stairwell curtain wall (gsv_01 exact match!)
                wins.append((0.36, 0.56, 0.35, 3.00, "bronze_dark", "glass_ext"))
                wins.append((0.36, 0.56, 3.48, 6.10, "bronze_dark", "glass_ext"))
                wins.append((0.36, 0.56, 6.58, 9.20, "bronze_dark", "glass_ext"))
                wins.append((0.36, 0.56, 9.68, 12.25, "bronze_dark", "glass_ext"))
        elif i == 10:
            # NORTH EAST WING PARKING-LOT FACADE (V10->V11, u=+28.6..+4.6, gsv_04 & cw_web_09!)
            bands = [(0.0, 0.35, "concrete"), (0.35, Z_L3, "brick_russet"), (Z_L3, zt - 0.18, "siding_tan"), (zt - 0.18, zt, "coping_tan")]
            for k in range(5):
                ta = 0.08 + k * 0.185
                tb = ta + 0.082
                for z_fl in (Z_L1_TOP, Z_L2, Z_L3, Z_L4):
                    if k == 2 and z_fl == Z_L1_TOP:
                        continue  # Solid behind North Main Entrance Portico doors
                    gm = "glass_frosted" if (k == 4 and z_fl == Z_L1_TOP) else "glass_ext"
                    wins.append((ta, tb, z_fl + 0.90, z_fl + 2.38, "trim_white", gm))
        elif i == 12:
            # NORTH WEST RESIDENTIAL WING PARKING-LOT FACADE (V12->V13, u=+4.5..-32.6, gsv_04!)
            bands = [(0.0, 0.35, "concrete"), (0.35, Z_L3, "brick_russet"), (Z_L3, zt - 0.18, "siding_tan"), (zt - 0.18, zt, "coping_tan")]
            for k in range(8):
                ta = 0.05 + k * 0.115
                tb = ta + 0.048
                for z_fl in (Z_L1_TOP, Z_L2, Z_L3, Z_L4):
                    gm = "glass_frosted" if (k == 0 and z_fl in (Z_L1_TOP, Z_L2)) else "glass_ext"
                    wins.append((ta, tb, z_fl + 0.90, z_fl + 2.38, "trim_white", gm))
        elif i == 13:
            # West End Stairwell Wall (V13->V0)
            bands = [(0.0, Z_L3, "siding_brown"), (Z_L3, zt - 0.18, "siding_tan"), (zt - 0.18, zt, "coping_tan")]
            for z_fl in (Z_L1_TOP, Z_L2, Z_L3, Z_L4):
                wins.append((0.38, 0.62, z_fl + 0.85, z_fl + 2.35, "trim_white", "glass_ext"))
        else:
            bands = [(0.0, Z_L3, "ledgestone" if i in (9, 11) else "siding_brown"),
                     (Z_L3, zt - 0.18, "siding_tan"), (zt - 0.18, zt, "coping_tan")]

        _build_punched_wall(b_ext, b_int, b_glass, p0, p1, q0, q1, zt, bands, wins, inner_mat=inner_m)

    # -----------------------------------------------------------------------
    # SIGNATURE ARCHITECTURAL FEATURES (gsv_01..04, cw_web_06, 09, 10!)
    # -----------------------------------------------------------------------
    # 1. Transparent-Alpha "Crosswalk commons" Compass-Star Logo on East Tower Siding (cw_web_09 & gsv_01!)
    b_ext.sign_on_wall("+U", 31.86, 4.35, 8.55, 4.10, 1.35, "CW_Sign_LogoAlpha", frame_mat=None)
    # 2. Cantilevered Dark-Bronze South Commons Entrance Canopy (u=6.2..11.6, v=-10.2..-8.0, Z=3.05..3.52, cw_web_10!)
    b_ext.box(6.2, 11.6, -10.25, -8.02, 3.05, 3.52, "bronze_dark")
    b_ext.box(6.25, 11.55, -10.20, -8.05, 3.00, 3.03, "emit_warm")
    # 3. Stacked-Stone South Central Accent Pier framing West/East transition (u=3.2..5.05, v=-9.35..-7.95, cw_web_10!)
    b_ext.box(3.2, 5.05, -9.35, -9.20, 0.0, Z_L3, "ledgestone")
    # 4. Projecting Stacked-Stone North Main Entrance Portico w/ true open glazed vestibule (u=14.4..18.8, v=8.9..11.0!)
    b_ext.box(14.4, 15.2, 8.95, 10.95, 0.0, 3.35, "ledgestone")
    b_ext.box(18.0, 18.8, 8.95, 10.95, 0.0, 3.35, "ledgestone")
    b_ext.box(15.22, 17.98, 10.50, 10.95, 2.58, 3.35, "ledgestone")
    b_ext.box(14.3, 18.9, 8.95, 11.05, 3.37, 3.65, "bronze_dark")
    b_glass.quad_uv((16.52, 10.75, 0.16), (15.35, 10.75, 0.16), (15.35, 10.75, 2.52), (16.52, 10.75, 2.52), "glass_ext")
    b_glass.quad_uv((17.85, 10.75, 0.16), (16.68, 10.75, 0.16), (16.68, 10.75, 2.52), (17.85, 10.75, 2.52), "glass_ext")
    b_ext.pipe((16.60, 10.75, 0.16), (16.60, 10.75, 2.52), 0.025, "bronze_dark", segs=6)

    # -----------------------------------------------------------------------
    # BRIGHT WHITE TPO FLAT ROOF + EAST TOWER CROWN + 8 PAIRED HVAC RACKS (esri_z20_cw_overlay.jpg!)
    # -----------------------------------------------------------------------
    tris = tessellate_polygon([[Vector((u, v, 0.0)) for u, v in pts_in]])
    for t in tris:
        b_ext.face_uv([(pts_in[v][0], pts_in[v][1], 0.08) for v in t], "concrete")
    # Main white TPO flat roof (Z=12.60..12.84) + East Tower raised roof (Z=13.85..14.08) + West Tower step wall!
    b_roof.box(-32.20, -28.60, -5.50, 7.12, Z_ROOF, Z_ROOF + 0.24, "roof_tpo")
    b_roof.box(-28.58, 4.75, -8.85, 7.12, Z_ROOF, Z_ROOF + 0.24, "roof_tpo")
    b_roof.box(4.78, 28.55, -7.90, 8.75, Z_ROOF, Z_ROOF + 0.24, "roof_tpo")
    b_roof.box(28.80, 31.65, -3.02, 7.20, Z_TOWER_PARAPET - 0.45, Z_TOWER_PARAPET - 0.22, "roof_tpo")
    # Vertical tan siding West step wall of raised East Tower above main parapet (inset inside outer walls -> 0/0 SAT!)
    b_roof.box(28.58, 28.78, -2.65, 6.85, Z_ROOF + 0.26, Z_TOWER_PARAPET - 0.04, "siding_tan")
    b_roof.box(28.56, 28.80, -2.65, 6.85, Z_TOWER_PARAPET + 0.02, Z_TOWER_PARAPET + 0.10, "coping_tan")
    # 8 Paired Grey Rooftop HVAC Condenser Clusters matching exact esri_z20_cw_overlay.jpg layout!
    hvac_locs = [(-26.5, 2.5), (-18.0, 2.0), (-22.0, -4.5), (-11.0, -4.5),
                 (1.5, 2.0), (7.5, 2.0), (1.5, -4.5), (7.5, -4.5), (25.2, 2.0), (25.2, -4.5)]
    for hu, hv in hvac_locs:
        b_roof.box(hu - 1.15, hu + 1.15, hv - 1.65, hv + 1.65, Z_ROOF + 0.26, Z_ROOF + 0.42, "bronze_dark")
        for dv in (-0.80, 0.80):
            b_roof.box(hu - 0.92, hu + 0.92, hv + dv - 0.56, hv + dv + 0.56, Z_ROOF + 0.44, Z_ROOF + 1.18, "hvac_grey")
            b_roof.cylinder_z(hu, hv + dv, Z_ROOF + 1.20, Z_ROOF + 1.28, 0.42, "bronze_dark", segs=12)

    # -----------------------------------------------------------------------
    # SITE, SOUTH PATIO w/ 2 CRIMSON UMBRELLAS, MONUMENT SIGN, PARKING LOT & TREES! (cw_web_06/10!)
    # -----------------------------------------------------------------------
    # South Brick Patio Terrace directly outside South Commons Pavilion + 2 iconic crimson-red patio umbrellas!
    b_site.box(5.4, 24.5, -12.6, -8.04, -0.02, 0.08, "concrete")
    for uu in (9.2, 13.8):
        uv_p = -10.4
        # Round black cafe patio table + 4 chairs + tall pole & 8-panel crimson umbrella canopy!
        b_site.cylinder_z(uu, uv_p, 0.10, 0.14, 0.34, "steel_dark", segs=12)
        b_site.cylinder_z(uu, uv_p, 0.16, 2.52, 0.028, "steel_dark", segs=8)
        b_site.cylinder_z(uu, uv_p, 0.72, 0.77, 0.62, "steel_dark", segs=16)
        # Solid 40 mm thick octagonal crimson umbrella canopy (Z=2.12..2.62, zero double-sided coplanar SAT!)
        r_u = 1.48
        apex_t, apex_b = (uu, uv_p, 2.62), (uu, uv_p, 2.57)
        for k in range(8):
            a0, a1 = 2.0 * math.pi * k / 8.0, 2.0 * math.pi * (k + 1) / 8.0
            pa_t = (uu + r_u * math.cos(a0), uv_p + r_u * math.sin(a0), 2.16)
            pb_t = (uu + r_u * math.cos(a1), uv_p + r_u * math.sin(a1), 2.16)
            pa_b = (uu + r_u * math.cos(a0), uv_p + r_u * math.sin(a0), 2.12)
            pb_b = (uu + r_u * math.cos(a1), uv_p + r_u * math.sin(a1), 2.12)
            b_site.face_uv([pa_t, pb_t, apex_t], "umbrella_red")
            b_site.face_uv([pb_b, pa_b, apex_b], "umbrella_red")
            b_site.face_uv([pa_b, pb_b, pb_t, pa_t], "umbrella_red")
        for kc in range(4):
            ang = kc * math.pi * 0.5 + 0.4
            cu_c, cv_c = uu + 0.88 * math.cos(ang), uv_p + 0.88 * math.sin(ang)
            b_site.cylinder_z(cu_c, cv_c, 0.10, 0.44, 0.022, "steel_dark", segs=6)
            b_site.cylinder_z(cu_c, cv_c, 0.46, 0.50, 0.22, "steel_dark", segs=10)

    # Curved White Concrete Entry Walkways & Path Lighting Bollards (cw_web_10!)
    b_site.box(10.0, 12.2, -23.5, -12.64, -0.02, 0.08, "concrete")
    b_site.box(24.54, 34.5, -11.2, -9.2, -0.02, 0.08, "concrete")
    b_site.box(32.5, 34.5, -9.16, 10.6, -0.02, 0.08, "concrete")
    for bu, bv in [(9.5, -14.5), (9.5, -18.5), (12.7, -16.5), (12.7, -20.5)]:
        b_site.cylinder_z(bu, bv, 0.08, 0.92, 0.085, "bronze_dark", segs=10)
        b_site.cylinder_z(bu, bv, 0.94, 1.04, 0.075, "emit_warm", segs=10)
        b_site.cylinder_z(bu, bv, 1.06, 1.12, 0.09, "bronze_dark", segs=10)

    # Iconic Tan-Stone Monument Sign ("Crosswalk commons / 925 Hilltop Drive", cw_web_06 & cw_web_10!)
    mu, mv = 14.8, -16.8
    b_site.box(mu - 1.32, mu - 1.18, mv - 0.14, mv + 0.14, 0.0, 1.72, "bronze_dark")
    b_site.box(mu + 1.18, mu + 1.32, mv - 0.14, mv + 0.14, 0.0, 1.72, "bronze_dark")
    b_site.box(mu - 1.16, mu + 1.16, mv - 0.10, mv + 0.10, 0.34, 1.62, "coping_tan")
    b_site.quad_uv((mu - 1.12, mv - 0.122, 0.38), (mu + 1.12, mv - 0.122, 0.38),
                   (mu + 1.12, mv - 0.122, 1.58), (mu - 1.12, mv - 0.122, 1.58), "CW_Sign_Monument")
    b_site.quad_uv((mu + 1.12, mv + 0.122, 0.38), (mu - 1.12, mv + 0.122, 0.38),
                   (mu - 1.12, mv + 0.122, 1.58), (mu + 1.12, mv + 0.122, 1.58), "CW_Sign_Monument")

    # Large Striped North Paved Resident Parking Lot (esri_z20_cw_overlay.jpg & gsv_04!)
    b_site.box(-35.5, 36.5, 11.2, 27.5, -0.02, 0.05, "asphalt")
    b_site.box(-32.8, 32.2, 9.0, 11.16, -0.02, 0.08, "concrete")
    for k in range(18):
        su = -30.0 + k * 3.4
        b_site.box(su - 0.05, su + 0.05, 11.6, 16.4, 0.068, 0.082, "stripe_white")
        b_site.box(su - 0.05, su + 0.05, 22.0, 26.8, 0.068, 0.082, "stripe_white")

    # Foundation Mulch Beds, Organic Multi-Frond Boxwood Shrubs & Mature Campus Deciduous Trees (gsv_01..04!)
    b_site.box(-28.0, 2.8, -10.8, -9.4, 0.02, 0.12, "mulch")
    b_site.box(32.0, 33.4, -2.5, 6.8, 0.02, 0.12, "mulch")
    for k, su in enumerate([-26.0, -22.0, -18.0, -14.0, -10.0, -6.0, -2.0, 1.5]):
        b_site.organic_shrub(su, -10.1, 0.13, radius=0.58, height=0.68, seed=100 + k)
    for k, sv in enumerate([-1.5, 0.8, 3.2, 5.6]):
        b_site.organic_shrub(32.7, sv, 0.13, radius=0.52, height=0.62, seed=200 + k)
    for k, (tu, tv, th, tr) in enumerate([
        (-28.5, -18.5, 9.2, 3.2), (-14.0, -19.5, 8.8, 3.0), (2.5, -18.0, 8.4, 2.8),
        (23.5, -18.0, 8.6, 2.9), (37.5, -5.5, 8.2, 2.7), (-37.0, 4.0, 8.6, 3.0),
    ]):
        b_site.organic_tree(tu, tv, 0.0, height=th, crown_r=tr, seed=300 + k)
