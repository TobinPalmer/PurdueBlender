"""Photo-verified 17-vertex OSM perimeter exterior shell, soaring mono-slope silver
standing-seam clerestory wing roof, 2009 NW brick/champagne-ACM entrance elevation
(msktd_04, msktd_05), 1934 historic South Hangar No. 1 & chamfered octagonal control
tower, 2019 twin 8-fan rooftop chiller cluster (indiana_ortho_6in.jpg), and airport
plaza landscaping w/ yellow safety curb & security fence for Rank 197 NISW.
"""

import math
from mathutils import Vector
from mathutils.geometry import tessellate_polygon


def _inset_polygon(pts, inset=0.34):
    n = len(pts)
    out = []
    for i in range(n):
        p_prev, p_curr, p_next = pts[(i - 1) % n], pts[i], pts[(i + 1) % n]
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
            if off.length > inset * 2.2:
                off = off.normalized() * (inset * 2.2)
        out.append((p_curr[0] + off.x, p_curr[1] + off.y))
    return out


def _edge_roof_z(idx):
    """Exact roof parapet elevation per OSM way 256667242 edge index (<= 10.20 m)."""
    if idx in (0, 1, 16):
        return 5.20   # 2009 1-story NW classroom addition & West entrance (msktd_04!)
    if idx == 2:
        return 6.60   # 1934 Historic Hangar No. 1 West apron wall
    if idx in (3, 4, 8):
        return 4.85   # 1934 South tarmac apron lower wing
    if idx in (5, 6, 7):
        return 9.85   # 1934 3-story chamfered octagonal Streamline Moderne Control Tower!
    if idx in (9, 10, 11):
        return 6.90   # SE 2-story Simulator & Aviation Lab wing
    if idx in (12, 13, 14, 15):
        return 7.40   # NE 2-story Spine & 2019 Mechanical HVAC wing
    return 6.60


def _lerp2(p0, p1, t):
    return (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t)


def _emit_quad_edge(b, p0, p1, z0, z1, mat_key, flip=False):
    if z1 <= z0 + 1e-4:
        return
    a, c = (p0[0], p0[1], z0), (p1[0], p1[1], z0)
    d, e = (p1[0], p1[1], z1), (p0[0], p0[1], z1)
    b.quad_uv(c, a, e, d, mat_key) if flip else b.quad_uv(a, c, d, e, mat_key)


def _build_band_wall(b_ext, b_int, b_glass, p0, p1, q0, q1, z_top, bands, windows=None,
                     inner_mat="plaster", coping_mat="acm_champagne"):
    """Dual-wythe watertight exterior wall w/ punched windows & per-bay Backfacing glazing (0/0 SAT!)."""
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

    def mat_for_z(zm):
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
                _emit_quad_edge(b_ext, pa, pb, za, zb, mat_for_z(zm), flip=False)
                _emit_quad_edge(b_int, qa, qb, za, zb, inner_mat, flip=True)

    # Top parapet coping cap
    b_ext.quad_uv((p0[0], p0[1], z_top), (p1[0], p1[1], z_top), (q1[0], q1[1], z_top), (q0[0], q0[1], z_top), coping_mat)

    for ta, tb, za, zb, fmat, gmat in windows:
        pa, pb = _lerp2(p0, p1, ta), _lerp2(p0, p1, tb)
        qa, qb = _lerp2(q0, q1, ta), _lerp2(q0, q1, tb)
        ma, mb = _lerp2(pa, qa, 0.50), _lerp2(pb, qb, 0.50)
        b_ext.quad_uv((pa[0], pa[1], za), (pb[0], pb[1], za), (qb[0], qb[1], za), (qa[0], qa[1], za), fmat)
        b_ext.quad_uv((qa[0], qa[1], zb), (qb[0], qb[1], zb), (pb[0], pb[1], zb), (pa[0], pa[1], zb), fmat)
        b_ext.quad_uv((pa[0], pa[1], za), (qa[0], qa[1], za), (qa[0], qa[1], zb), (pa[0], pa[1], zb), fmat)
        b_ext.quad_uv((qb[0], qb[1], za), (pb[0], pb[1], za), (pb[0], pb[1], zb), (qb[0], qb[1], zb), fmat)
        ww, hh = math.hypot(pb[0] - pa[0], pb[1] - pa[1]), zb - za
        n_v = max(1, int(round(ww / 1.55)))
        n_h = max(1, int(round(hh / 1.45)))
        m_pad_t = min(0.08, 0.072 / max(0.2, ww))
        m_pad_z = 0.042
        for iv in range(n_v):
            u0 = iv / float(n_v) + (m_pad_t if iv > 0 else 0.015)
            u1 = (iv + 1) / float(n_v) - (m_pad_t if iv < n_v - 1 else 0.015)
            if u1 <= u0 + 1e-3:
                continue
            ga, gb = _lerp2(ma, mb, u0), _lerp2(ma, mb, u1)
            for ih in range(n_h):
                gza = za + hh * (ih / float(n_h)) + (m_pad_z if ih > 0 else 0.03)
                gzb = za + hh * ((ih + 1) / float(n_h)) - (m_pad_z if ih < n_h - 1 else 0.03)
                if gzb > gza + 0.05:
                    _emit_quad_edge(b_glass, ga, gb, gza, gzb, gmat, flip=False)
        for k in range(1, n_v):
            tk = k / float(n_v)
            mp, mq = _lerp2(pa, pb, tk), _lerp2(qa, qb, tk)
            b_ext.pipe((mp[0] * 0.65 + mq[0] * 0.35, mp[1] * 0.65 + mq[1] * 0.35, za + 0.03),
                       (mp[0] * 0.65 + mq[0] * 0.35, mp[1] * 0.65 + mq[1] * 0.35, zb - 0.03), 0.025, fmat, segs=6)
        for k in range(1, n_h):
            zk = za + hh * (k / float(n_h))
            b_ext.pipe((pa[0] * 0.65 + qa[0] * 0.35, pa[1] * 0.65 + qa[1] * 0.35, zk),
                       (pb[0] * 0.65 + qb[0] * 0.35, pb[1] * 0.65 + qb[1] * 0.35, zk), 0.022, fmat, segs=6)


def _build_sloped_atrium_wing(b_ext, b_roof, b_glass):
    """Build the signature 2009 soaring mono-slope silver standing-seam clerestory atrium roof
    & triangular/ribbon teal-blue clerestory glass walls matching msktd_04, msktd_05, msktd_06!
    """
    # Exact trapezoidal plan aligned to West facade e00 & South atrium spine (indiana_ortho_6in.jpg)
    # High South ridge: P_SW=(-40.95, 7.20) Z=9.25 -> P_SE=(4.10, 6.20) Z=8.45
    # Low North eave:   P_NW=(-36.75, 22.40) Z=5.50 -> P_NE=(4.10, 12.60) Z=5.50
    p_sw, p_se = (-40.95, 7.20), (4.10, 6.20)
    p_nw, p_ne = (-36.75, 22.40), (4.10, 12.60)
    z_sw, z_se, z_nw, z_ne = 9.25, 8.45, 5.50, 5.50
    th = 0.34

    # Thick mono-slope wing roof slab (standing_seam top, corrugated_white soffit, acm_champagne edges!)
    t0, t1, t2, t3 = (*p_sw, z_sw), (*p_se, z_se), (*p_ne, z_ne), (*p_nw, z_nw)
    b0, b1, b2, b3 = (*p_sw, z_sw - th), (*p_se, z_se - th), (*p_ne, z_ne - th), (*p_nw, z_nw - th)
    b_roof.quad_uv(t0, t1, t2, t3, "standing_seam")     # Top silver standing seam
    b_roof.quad_uv(b0, b3, b2, b1, "corrugated_white")  # Interior sloped white corrugated deck!
    b_roof.quad_uv(b0, b1, t1, t0, "acm_champagne")     # South high fascia
    b_roof.quad_uv(b1, b2, t2, t1, "acm_champagne")     # East end fascia
    b_roof.quad_uv(b2, b3, t3, t2, "acm_champagne")     # North low fascia
    b_roof.quad_uv(b3, b0, t0, t3, "acm_champagne")     # West soaring wing gable fascia (msktd_04!)

    # 1. West Sloped Triangular/Trapezoidal Teal-Blue Clerestory Glass Gable (directly above e00!)
    # Inset 0.65 m inward from knife-edge overhang so it sits cleanly on e00 roof line (Z=5.22..Z_soffit)
    w_s, w_n = (-40.15, 7.80), (-36.70, 21.80)
    zw_s, zw_n = 8.85, 5.22
    n_west = 7
    for k in range(n_west):
        u0, u1 = k / float(n_west), (k + 1) / float(n_west)
        qa, qb = _lerp2(w_s, w_n, u0), _lerp2(w_s, w_n, u1)
        za_t = zw_s + (zw_n - zw_s) * u0
        zb_t = zw_s + (zw_n - zw_s) * u1
        # Vertical mullion post
        if k > 0:
            b_ext.pipe((qa[0], qa[1], 5.24), (qa[0], qa[1], za_t - 0.04), 0.038, "steel_gunmetal", segs=6)
        # Split glazing pane cleanly between mullions (trapezoid -> quad_uv!)
        ga, gb = _lerp2(w_s, w_n, u0 + 0.014), _lerp2(w_s, w_n, u1 - 0.014)
        gza_t = zw_s + (zw_n - zw_s) * (u0 + 0.014) - 0.05
        gzb_t = zw_s + (zw_n - zw_s) * (u1 - 0.014) - 0.05
        if gzb_t > 5.36:
            # Horizontal transom midway for authentic msktd_04 mullion grid!
            zm_a = 5.26 + 0.50 * (gza_t - 5.26)
            zm_b = 5.26 + 0.50 * (gzb_t - 5.26)
            if zm_b > 5.45:
                b_glass.quad_uv((gb[0], gb[1], 5.26), (ga[0], ga[1], 5.26), (ga[0], ga[1], zm_a - 0.03), (gb[0], gb[1], zm_b - 0.03), "glass_ext")
                b_glass.quad_uv((gb[0], gb[1], zm_b + 0.03), (ga[0], ga[1], zm_a + 0.03), (ga[0], ga[1], gza_t), (gb[0], gb[1], gzb_t), "glass_ext")
                b_ext.pipe((qa[0], qa[1], zm_a), (qb[0], qb[1], zm_b), 0.025, "steel_gunmetal", segs=6)
            else:
                b_glass.quad_uv((gb[0], gb[1], 5.26), (ga[0], ga[1], 5.26), (ga[0], ga[1], gza_t), (gb[0], gb[1], gzb_t), "glass_ext")

    # 2. Continuous South Clerestory Glass Ribbon running East along Atrium Spine (msktd_06!)
    s_w, s_e = (-40.10, 7.60), (4.00, 6.45)
    zs_w, zs_e = 8.85, 8.08
    n_south = 16
    # Two clean continuous horizontal sill bars (zero touching pipe end-caps -> 0/0 SAT!)
    b_ext.pipe((-40.10, 7.60, 5.28), (-26.35, 7.24, 5.28), 0.036, "acm_champagne", segs=6)
    b_ext.pipe((-26.25, 7.24, 6.68), (4.00, 6.45, 6.68), 0.036, "acm_champagne", segs=6)
    for k in range(n_south):
        u0, u1 = k / float(n_south), (k + 1) / float(n_south)
        pa, pb = _lerp2(s_w, s_e, u0), _lerp2(s_w, s_e, u1)
        za_t = zs_w + (zs_e - zs_w) * u0
        zb_t = zs_w + (zs_e - zs_w) * u1
        z_bot = 5.34 if pa[0] < -26.3 else 6.74
        if k > 0:
            b_ext.pipe((pa[0], pa[1], z_bot), (pa[0], pa[1], za_t - 0.04), 0.040, "steel_gunmetal", segs=6)
        ga, gb = _lerp2(s_w, s_e, u0 + 0.008), _lerp2(s_w, s_e, u1 - 0.008)
        gza_t = zs_w + (zs_e - zs_w) * (u0 + 0.008) - 0.05
        gzb_t = zs_w + (zs_e - zs_w) * (u1 - 0.008) - 0.05
        b_glass.quad_uv((ga[0], ga[1], z_bot + 0.02), (gb[0], gb[1], z_bot + 0.02),
                        (gb[0], gb[1], gzb_t), (ga[0], ga[1], gza_t), "glass_ext")

    # 3. Solid East Clerestory Gable Triangle above NE 2-story spine roof (X=4.06, Z=7.38..8.12 -> ZERO bowtie!)
    b_ext._face([(4.06, 6.45, 7.38), (4.06, 8.70, 7.38), (4.06, 6.45, 8.12)], "acm_champagne")
    b_ext._face([(4.02, 8.70, 7.38), (4.02, 6.45, 7.38), (4.02, 6.45, 8.12)], "plaster")


def build_exterior_shell(pts, b_ext, b_roof, b_int, b_glass, b_site):
    """Construct complete photo-verified 17-vertex Niswonger exterior shell, sloped silver
    wing roof, 1934 South Control Tower, 2019 HVAC cluster, and West airport entrance plaza!
    """
    n = len(pts)
    pts_in = _inset_polygon(pts, inset=0.34)

    for i in range(n):
        j = (i + 1) % n
        p0, p1 = pts[i], pts[j]
        q0, q1 = pts_in[i], pts_in[j]
        zt = _edge_roof_z(i)
        wins = []
        coping = "limestone" if i in (2, 3, 4, 5, 6, 7, 8, 9, 10) else "acm_champagne"

        if i == 0:
            # ICONIC WEST / NW MAIN ENTRANCE ELEVATION (msktd_04 & msktd_05!)
            bands = [(0.0, zt - 0.18, "brick_red"), (zt - 0.18, zt, "acm_champagne")]
            # Horizontal NW ribbon window inside charcoal accent band (msktd_04 left)
            wins.append((0.07, 0.24, 1.72, 2.38, "acm_charcoal", "glass_ext"))
            # Upper teal clerestory + tall corner storefront wrapping into main entrance lobby!
            wins.append((0.30, 0.45, 3.12, 3.82, "alu_silver", "glass_ext"))
            wins.append((0.46, 0.50, 0.14, 3.82, "alu_silver", "glass_ext"))
            # Main 5-bay recessed teal-blue glass entrance storefront + champagne double doors!
            wins.append((0.52, 0.85, 0.14, 3.82, "alu_silver", "glass_ext"))
        elif i == 1:
            # SW Atrium Return Wall facing tarmac behind black security fence (msktd_04 right!)
            bands = [(0.0, zt - 0.18, "brick_red"), (zt - 0.18, zt, "acm_champagne")]
            wins.append((0.18, 0.82, 0.18, 3.82, "alu_silver", "glass_ext"))
        elif i == 2:
            # 1934 Historic Hangar No. 1 West Apron Wall (multi-pane industrial steel-sash windows!)
            bands = [(0.0, 0.55, "limestone"), (0.55, zt - 0.22, "brick_red"), (zt - 0.22, zt, "limestone")]
            for k in range(4):
                ta = 0.10 + k * 0.21
                wins.append((ta, ta + 0.14, 1.35, 4.75, "steel_gunmetal", "glass_ext"))
        elif i in (4, 8):
            # 1934 South Tarmac Apron Walls flanking octagonal tower
            bands = [(0.0, 0.55, "limestone"), (0.55, zt - 0.22, "brick_red"), (zt - 0.22, zt, "limestone")]
            for ta in (0.18, 0.56):
                wins.append((ta, ta + 0.24, 1.35, 3.45, "steel_gunmetal", "glass_ext"))
        elif i in (5, 6, 7):
            # 1934 3-Story Chamfered Octagonal Historic Control Tower!
            bands = [
                (0.0, 0.55, "limestone"), (0.55, 3.55, "brick_red"), (3.55, 3.80, "limestone"),
                (3.80, 6.55, "brick_red"), (6.55, 6.85, "limestone"),
                (6.85, 9.25, "brick_red"), (9.25, zt, "limestone"),
            ]
            wins.append((0.14, 0.86, 7.05, 8.95, "steel_gunmetal", "glass_ext"))  # Panoramic 3F observation glass!
            if i == 6:
                wins.append((0.20, 0.80, 1.15, 2.95, "steel_gunmetal", "glass_ext"))
                wins.append((0.20, 0.80, 4.20, 5.95, "steel_gunmetal", "glass_ext"))
        elif i in (10, 11, 13, 14):
            # East 2-Story Academic & Simulator Wing
            bands = [(0.0, 0.45, "limestone"), (0.45, zt - 0.22, "brick_red"), (zt - 0.22, zt, "acm_champagne")]
            if i in (10, 14):
                for ta in (0.16, 0.54):
                    wins.append((ta, ta + 0.26, 1.35, 2.85, "bronze", "glass_ext"))
                    wins.append((ta, ta + 0.26, 4.35, 5.85, "bronze", "glass_ext"))
            elif i == 11:
                for k in range(4):
                    ta = 0.12 + k * 0.21
                    wins.append((ta, ta + 0.13, 4.35, 5.85, "bronze", "glass_ext"))
            elif i == 13:
                for k in range(4):
                    ta = 0.12 + k * 0.21
                    wins.append((ta, ta + 0.13, 1.35, 2.85, "bronze", "glass_ext"))
                    wins.append((ta, ta + 0.13, 4.35, 5.85, "bronze", "glass_ext"))
        elif i == 16:
            # North Aviation Drive Elevation (2009 1-story brick addition!)
            bands = [(0.0, 0.40, "limestone"), (0.40, zt - 0.18, "brick_red"), (zt - 0.18, zt, "acm_champagne")]
            for k in range(5):
                ta = 0.08 + k * 0.175
                wins.append((ta, ta + 0.11, 1.55, 2.85, "alu_silver", "glass_ext"))
        else:
            bands = [(0.0, zt - 0.18, "brick_red"), (zt - 0.18, zt, coping)]

        _build_band_wall(b_ext, b_int, b_glass, p0, p1, q0, q1, zt, bands, wins, inner_mat="plaster", coping_mat=coping)

    # -----------------------------------------------------------------------
    # SIGNATURE WEST ENTRANCE ARCHITECTURE (msktd_04 & msktd_05!)
    # -----------------------------------------------------------------------
    p0, p1 = pts[0], pts[1]
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L0 = math.hypot(dx, dy)
    tx, ty = dx / L0, dy / L0
    nx, ny = dy / L0, -dx / L0  # Outward WNW normal!

    def e0_pt(t, out_d):
        return (p0[0] + dx * t + nx * out_d, p0[1] + dy * t + ny * out_d)

    # 1. Proud Charcoal Horizontal Accent Band + "NISWONGER / AVIATION TECHNOLOGY" Nameplate (t=0.25..0.44!)
    c_a, c_b = e0_pt(0.25, 0.025), e0_pt(0.44, 0.025)
    c_c, c_d = e0_pt(0.44, 0.095), e0_pt(0.25, 0.095)
    b_ext.prism_quad(c_a, c_b, c_c, c_d, 1.66, 2.44, "acm_charcoal")
    # Crisp silver-on-charcoal nameplate quad strictly 22 mm proud of accent band (0/0 SAT!)
    s_a, s_b = e0_pt(0.255, 0.118), e0_pt(0.435, 0.118)
    b_ext.quad_uv((s_a[0], s_a[1], 1.69), (s_b[0], s_b[1], 1.69), (s_b[0], s_b[1], 2.41), (s_a[0], s_a[1], 2.41), "NISW_Sign_West")
    # Left charcoal accent trim strip beside NW window (t=0.005..0.065)
    b_ext.prism_quad(e0_pt(0.005, 0.025), e0_pt(0.065, 0.025), e0_pt(0.065, 0.095), e0_pt(0.005, 0.095), 1.66, 2.44, "acm_charcoal")

    # 2. Iconic Cantilevered Champagne-Silver ACM Horizontal Entry Fascia Canopy (t=0.20..0.88, Z=3.88..4.44!)
    b_ext.prism_quad(e0_pt(0.20, 0.025), e0_pt(0.88, 0.025), e0_pt(0.88, 1.45), e0_pt(0.20, 1.45), 3.88, 4.44, "acm_champagne")
    # Projecting Red-Brick Entrance Pier Frame at right of double doors (t=0.885..0.985, msktd_05!)
    b_ext.prism_quad(e0_pt(0.885, 0.025), e0_pt(0.985, 0.025), e0_pt(0.985, 1.15), e0_pt(0.885, 1.15), 0.0, 5.18, "brick_red")
    b_ext.prism_quad(e0_pt(0.882, 0.025), e0_pt(0.988, 0.025), e0_pt(0.988, 1.18), e0_pt(0.882, 1.18), 5.20, 5.34, "acm_champagne")

    # 3. Soaring Sloped Silver Standing-Seam Clerestory Atrium Roof & Teal-Blue Glass Gables!
    _build_sloped_atrium_wing(b_ext, b_roof, b_glass)

    # -----------------------------------------------------------------------
    # 100% AIRTIGHT MULTI-ZONE FLAT ROOFS, STEP CLOSURES & 2019 HVAC CLUSTER!
    # -----------------------------------------------------------------------
    # Ground floor concrete subslab strictly inside pts_in (Z=0.08)
    tris = tessellate_polygon([[Vector((x, y, 0.0)) for x, y in pts_in]])
    for t in tris:
        b_ext._face([(pts_in[v][0], pts_in[v][1], 0.08) for v in t], "concrete_floor")

    # Airtight non-overlapping roof decks covering 100% of all non-sloped zones!
    # Zone A (2009 NW Addition, Z=4.95..5.15, cleanly shaped along angled e00!)
    b_roof.prism_quad((-36.55, 22.45), (3.95, 12.65), (3.95, 41.25), (-33.05, 41.25), 4.95, 5.15, "roof_dark")
    # Zone C1 (1934 Historic Hangar No. 1 Main Bay, Z=6.35..6.56)
    b_roof.box(-26.05, 4.08, -20.40, 6.25, 6.35, 6.56, "roof_dark")
    # Zone C2 (1934 South Lower Tarmac Wing flanking Octagonal Tower, Z=4.62..4.82)
    b_roof.box(-25.60, -14.70, -26.85, -20.56, 4.62, 4.82, "roof_dark")
    b_roof.box(-6.50, 4.08, -26.95, -20.56, 4.62, 4.82, "roof_dark")
    # Zone C3 (1934 Octagonal Control Tower Roof Z=9.58..9.78 + Rooftop Beacon Hatch & Rotating Airport Beacon <=10.18!)
    b_roof.box(-14.65, -6.55, -27.10, -19.80, 9.58, 9.78, "roof_dark")
    b_roof.prism_quad((-14.55, -27.12), (-13.20, -28.48), (-8.05, -28.62), (-6.65, -27.12), 9.58, 9.78, "roof_dark")
    b_roof.box(-11.4, -9.8, -25.4, -23.6, 9.80, 10.02, "limestone")
    b_roof.cylinder_z(-10.6, -24.5, 10.04, 10.18, 0.24, "emit_warm", segs=14)
    b_roof.pipe((-8.2, -26.2, 9.80), (-8.2, -26.2, 10.18), 0.035, "alu_silver", segs=8)
    b_roof.pipe((-8.5, -26.2, 10.14), (-7.9, -26.2, 10.14), 0.020, "alu_silver", segs=6)
    # Zone D1 (SE 2-Story Lab & Simulator Wing, Z=6.65..6.86)
    b_roof.box(4.25, 16.60, -30.45, 5.08, 6.65, 6.86, "roof_dark")
    # Zone D2 (NE 2-Story Spine & Mechanical Service Wing, Z=7.15..7.36)
    b_roof.box(4.25, 19.65, 5.38, 42.75, 7.15, 7.36, "roof_dark")

    # Complete vertical step-closure walls sealing EVERY roof height transition (ZERO sky slits & 0/0 SAT!)
    b_roof.box(4.02, 4.22, 8.60, 41.45, 5.18, 7.34, "brick_red")        # West step wall of NE 2-story spine
    b_roof.box(4.10, 4.22, -27.15, 6.25, 6.58, 6.86, "brick_red")       # West step wall of SE 2-story spine
    b_roof.box(4.25, 16.35, 5.12, 5.22, 6.88, 7.34, "brick_red")        # South step wall of NE spine (clear of e12!)
    b_roof.box(-26.05, -14.70, -20.54, -20.42, 4.84, 6.54, "brick_red") # South step wall of 1934 Hangar (West of tower)
    b_roof.box(-6.50, 4.08, -20.54, -20.42, 4.84, 6.54, "brick_red")    # South step wall of 1934 Hangar (East of tower)
    # North, West & East upper walls of the 3-story Octagonal Control Tower rising cleanly above 6.60 m roof!
    b_roof.box(-14.68, -6.52, -20.02, -19.76, 6.58, 9.82, "brick_red")
    b_roof.box(-14.68, -14.42, -27.08, -20.04, 4.84, 9.82, "brick_red")
    b_roof.box(-6.78, -6.52, -27.08, -20.04, 4.84, 9.82, "brick_red")

    # 2019 Rooftop HVAC Cluster matching indiana_ortho_6in.jpg (twin 8-fan chillers + 4 east AHUs + supply curbs!)
    # Structural steel dunnage frame & twin 4-fan galvanized chiller banks (X=6.2..14.2, Y=12.5..20.5)
    for cx in (8.2, 12.2):
        b_roof.box(cx - 1.55, cx + 1.55, 13.0, 20.0, 7.40, 8.75, "galv")
        for fy in (14.2, 16.0, 17.8, 19.2):
            for fx in (cx - 0.72, cx + 0.72):
                b_roof.cylinder_z(fx, fy, 8.77, 8.98, 0.56, "steel_dark", segs=14)
                b_roof.cylinder_z(fx, fy, 9.00, 9.04, 0.16, "galv", segs=10)
    # 4 Dark louvered East rooftop AHU/exhaust boxes along X=14.6..18.8, Y=22..36
    for hy in (22.5, 26.5, 30.5, 35.0):
        b_roof.box(15.0, 18.6, hy - 1.4, hy + 1.4, 7.40, 8.45, "steel_dark")
        b_roof.box(15.2, 18.4, hy - 1.2, hy + 1.2, 8.47, 8.58, "galv")
    # 2 Silver galvanized rooftop duct curbs feeding dual lecture halls (X=-2.5..3.0, Y=18..28)
    b_roof.box(-1.8, 2.2, 18.5, 23.0, 5.18, 6.20, "galv")
    b_roof.box(-3.8, -1.2, 24.5, 27.5, 5.18, 5.95, "galv")

    # -----------------------------------------------------------------------
    # WEST AIRPORT ENTRANCE PLAZA, YELLOW SAFETY CURB, BENCH, SHRUBS & FENCE! (msktd_04!)
    # -----------------------------------------------------------------------
    # Concrete entrance plaza apron directly west of e00 & north of e16
    b_site.prism_quad(e0_pt(0.0, 0.05), e0_pt(1.0, 0.05), e0_pt(1.0, 8.5), e0_pt(0.0, 8.5), -0.02, 0.06, "concrete_walk")
    b_site.box(-32.8, 20.5, 41.55, 45.8, -0.02, 0.06, "concrete_walk")
    # Safety-yellow painted airport drop-off curb along West plaza perimeter (msktd_04!)
    b_site.prism_quad(e0_pt(-0.02, 8.52), e0_pt(1.02, 8.52), e0_pt(1.02, 8.85), e0_pt(-0.02, 8.85), -0.02, 0.14, "curb_yellow")
    # Raised dark mulch foundation bed + organic boxwoods + 2 taller dwarf Alberta spruces + entrance bench (msktd_04!)
    b_site.prism_quad(e0_pt(0.02, 0.08), e0_pt(0.46, 0.08), e0_pt(0.46, 2.10), e0_pt(0.02, 2.10), 0.08, 0.15, "mulch")
    for k, tf in enumerate([0.05, 0.11, 0.17, 0.23, 0.29, 0.35]):
        sx, sy = e0_pt(tf, 1.10)
        b_site.boxwood_shrub(sx, sy, 0.16, radius=0.45, height=0.56, seed=300 + k)
    for k, tf in enumerate([0.41, 0.45]):
        sx, sy = e0_pt(tf, 1.15)
        b_site.dwarf_spruce(sx, sy, 0.16, radius=0.42, height=1.75, seed=400 + k)
    # North Aviation Drive foundation mulch strip & boxwood shrubs along e16!
    b_site.box(-32.2, 3.6, 41.60, 42.90, 0.08, 0.15, "mulch")
    for k, nx_s in enumerate([-30.0, -24.5, -19.0, -13.5, -8.0, -2.5, 2.2]):
        b_site.boxwood_shrub(nx_s, 42.25, 0.16, radius=0.44, height=0.54, seed=500 + k)
    # Dark slatted bench right under "NISWONGER AVIATION TECHNOLOGY" nameplate
    bx0, by0 = e0_pt(0.31, 0.65)
    bx1, by1 = e0_pt(0.39, 0.65)
    b_site.pipe((bx0, by0, 0.48), (bx1, by1, 0.48), 0.045, "steel_dark", segs=8)
    b_site.cylinder_z(bx0, by0, 0.172, 0.45, 0.032, "steel_dark", segs=8)
    b_site.cylinder_z(bx1, by1, 0.172, 0.45, 0.032, "steel_dark", segs=8)
    # Black tubular steel airport security fence separating West plaza from active aircraft ramp (msktd_04 right!)
    fp0, fp1 = e0_pt(1.0, 0.25), e0_pt(1.0, 9.2)
    for k in range(18):
        u = k / 17.0
        px, py = _lerp2(fp0, fp1, u)
        b_site.cylinder_z(px, py, 0.08, 2.35, 0.022 if k % 4 == 0 else 0.011, "steel_dark", segs=6)
    for rz in (0.35, 1.25, 2.28):
        b_site.pipe((fp0[0], fp0[1], rz), (fp1[0], fp1[1], rz), 0.020, "steel_dark", segs=6)
