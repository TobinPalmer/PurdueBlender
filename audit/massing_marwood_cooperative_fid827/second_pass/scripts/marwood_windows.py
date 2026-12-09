"""Reusable Tudor architectural window banks, doors, limestone balustrades, and site props for Marwood."""
import math


def add_tudor_window(mg, face, pos_perp, span0, span1, z0, z1, wall_t=0.24, n_sashes=2, panes_v=3,
                     quoins=True, frosted=False, interior_casing=True):
    """Build a complete recessed Tudor wood casement window with alternating dark-brick quoins,
    soldier header, rowlock sill, dark reddish-brown wood sashes/mullions, and outward-facing single-sheet glass.
    face: '-u' (front WNW), '+u' (rear ESE), '-v' (south SSW), '+v' (north NNE).
    pos_perp: outer face coordinate along the wall normal axis (wall spans inward by wall_t).
    span0..span1: opening bounds along the wall horizontal axis (v for ±u walls, u for ±v walls).
    """
    glass_mat = "MRW_GlassFrosted" if frosted else "MRW_GlassExt"
    w = span1 - span0
    h = z1 - z0

    def box_loc(d0, d1, s0, s1, zz0, zz1, mat, fm=None):
        """d = inward distance from outer wall face (negative = proud outside, positive = inside wall)."""
        if face == "-u":
            mg.add_box(pos_perp + d0, pos_perp + d1, s0, s1, zz0, zz1, mat, fm)
        elif face == "+u":
            mg.add_box(pos_perp - d1, pos_perp - d0, s0, s1, zz0, zz1, mat, fm)
        elif face == "-v":
            mg.add_box(s0, s1, pos_perp + d0, pos_perp + d1, zz0, zz1, mat, fm)
        elif face == "+v":
            mg.add_box(s0, s1, pos_perp - d1, pos_perp - d0, zz0, zz1, mat, fm)

    # 1. Alternating dark-brick quoins + soldier header + rowlock sill (strictly proud outside wall, 0 SAT!)
    if quoins:
        # Rowlock brick sill below opening (d1 = 0.0 so top face never overlaps wall opening sill!)
        box_loc(-0.055, 0.0, span0 - 0.14, span1 + 0.14, z0 - 0.11, z0, "MRW_DarkBrick")
        # Soldier brick header above opening
        box_loc(-0.032, 0.0, span0 - 0.14, span1 + 0.14, z1, z1 + 0.14, "MRW_DarkBrick")
        # Alternating wide/narrow brick quoin courses down both jambs
        n_q = max(4, int(round(h / 0.16)))
        qh = h / n_q
        for k in range(n_q):
            qw = 0.18 if (k % 2 == 0) else 0.10
            qz0 = z0 + k * qh
            qz1 = z0 + (k + 1) * qh - 0.006
            box_loc(-0.030, 0.0, span0 - qw, span0, qz0, qz1, "MRW_DarkBrick")
            box_loc(-0.030, 0.0, span1, span1 + qw, qz0, qz1, "MRW_DarkBrick")

    # 2. Outer perimeter dark-wood frame (jambs, head, sill inside wall thickness)
    ft = 0.055
    box_loc(0.02, wall_t - 0.01, span0, span0 + ft, z0, z1, "MRW_TudorTimber")
    box_loc(0.02, wall_t - 0.01, span1 - ft, span1, z0, z1, "MRW_TudorTimber")
    box_loc(0.02, wall_t - 0.01, span0 + ft, span1 - ft, z1 - ft, z1, "MRW_TudorTimber")
    box_loc(0.02, wall_t - 0.01, span0 + ft, span1 - ft, z0, z0 + ft, "MRW_TudorTimber")

    # 3. Interior oak/cream trim stool & casing (strictly on interior face!)
    if interior_casing:
        box_loc(wall_t, wall_t + 0.04, span0 - 0.07, span1 + 0.07, z0 - 0.04, z0 + 0.02, "MRW_OakFurn")
        box_loc(wall_t, wall_t + 0.02, span0 - 0.06, span0 + 0.01, z0 + 0.02, z1 + 0.06, "MRW_TudorTimber")
        box_loc(wall_t, wall_t + 0.02, span1 - 0.01, span1 + 0.06, z0 + 0.02, z1 + 0.06, "MRW_TudorTimber")
        box_loc(wall_t, wall_t + 0.02, span0 + 0.01, span1 - 0.01, z1 - 0.01, z1 + 0.06, "MRW_TudorTimber")

    # 4. Casement sashes, vertical mullions & horizontal muntin bars
    in_s0, in_s1 = span0 + ft, span1 - ft
    in_z0, in_z1 = z0 + ft, z1 - ft
    sw = (in_s1 - in_s0) / n_sashes
    for i in range(n_sashes):
        sa = in_s0 + i * sw
        sb = sa + sw
        # Sash stiles & rails
        st = 0.036
        box_loc(0.08, 0.145, sa, sa + st, in_z0, in_z1, "MRW_TudorTimber")
        box_loc(0.08, 0.145, sb - st, sb, in_z0, in_z1, "MRW_TudorTimber")
        box_loc(0.08, 0.145, sa + st, sb - st, in_z1 - st, in_z1, "MRW_TudorTimber")
        box_loc(0.08, 0.145, sa + st, sb - st, in_z0, in_z0 + st, "MRW_TudorTimber")
        # Horizontal muntins (offset cleanly in depth from vertical center muntin so 0 SAT!)
        if panes_v >= 2:
            for m in range(1, panes_v):
                mz = in_z0 + st + (in_z1 - in_z0 - 2 * st) * (m / panes_v)
                box_loc(0.095, 0.118, sa + st, sb - st, mz - 0.009, mz + 0.009, "MRW_TudorTimber")
        # Vertical center muntin for wide sashes (strictly behind horizontal muntin in depth -> 0 SAT!)
        if sw > 0.62:
            mc = 0.5 * (sa + sb)
            box_loc(0.119, 0.136, mc - 0.009, mc + 0.009, in_z0 + st, in_z1 - st, "MRW_TudorTimber")

        # 5. Single-sheet outward-facing architectural glazing emitted per muntin cell (0 blocked glazing!)
        gd = 0.148
        ga, gb = sa + st, sb - st
        gz0, gz1 = in_z0 + st, in_z1 - st
        s_edges = [ga, 0.5 * (ga + gb), gb] if sw > 0.62 else [ga, gb]
        z_edges = [gz0 + (gz1 - gz0) * (k / max(1, panes_v)) for k in range(max(1, panes_v) + 1)]
        pad = 0.010
        for isub in range(len(s_edges) - 1):
            sa_sub = s_edges[isub] + (pad if isub > 0 else 0.0)
            sb_sub = s_edges[isub + 1] - (pad if isub < len(s_edges) - 2 else 0.0)
            for jsub in range(len(z_edges) - 1):
                za_sub = z_edges[jsub] + (pad if jsub > 0 else 0.0)
                zb_sub = z_edges[jsub + 1] - (pad if jsub < len(z_edges) - 2 else 0.0)
                if sb_sub <= sa_sub + 0.01 or zb_sub <= za_sub + 0.01:
                    continue
                if face == "-u":
                    mg.add_quad((pos_perp + gd, sb_sub, za_sub), (pos_perp + gd, sa_sub, za_sub),
                                (pos_perp + gd, sa_sub, zb_sub), (pos_perp + gd, sb_sub, zb_sub), glass_mat)
                elif face == "+u":
                    mg.add_quad((pos_perp - gd, sa_sub, za_sub), (pos_perp - gd, sb_sub, za_sub),
                                (pos_perp - gd, sb_sub, zb_sub), (pos_perp - gd, sa_sub, zb_sub), glass_mat)
                elif face == "-v":
                    mg.add_quad((sa_sub, pos_perp + gd, za_sub), (sb_sub, pos_perp + gd, za_sub),
                                (sb_sub, pos_perp + gd, zb_sub), (sa_sub, pos_perp + gd, zb_sub), glass_mat)
                elif face == "+v":
                    mg.add_quad((sb_sub, pos_perp - gd, za_sub), (sa_sub, pos_perp - gd, za_sub),
                                (sa_sub, pos_perp - gd, zb_sub), (sb_sub, pos_perp - gd, zb_sub), glass_mat)


def add_wall_with_openings(mg, face, pos_perp, wall_t, s_start, s_end, z_bot, z_top, openings,
                           ext_mat, int_mat="MRW_PlasterInt", edge_mat=None):
    """Build a solid exterior wall segmented cleanly around rectangular openings (zero overlapping wall/window!).
    openings: list of (s0, s1, z0, z1) sorted by s0 (non-overlapping in s).
    """
    em = edge_mat or ext_mat

    def emit(s0, s1, za, zb):
        if s1 <= s0 + 1e-4 or zb <= za + 1e-4:
            return
        if face == "-u":
            fm = {0: ext_mat, 1: int_mat, 2: em, 3: em, 4: em, 5: em}
            mg.add_box(pos_perp, pos_perp + wall_t, s0, s1, za, zb, ext_mat, fm)
        elif face == "+u":
            fm = {0: int_mat, 1: ext_mat, 2: em, 3: em, 4: em, 5: em}
            mg.add_box(pos_perp - wall_t, pos_perp, s0, s1, za, zb, ext_mat, fm)
        elif face == "-v":
            fm = {0: em, 1: em, 2: ext_mat, 3: int_mat, 4: em, 5: em}
            mg.add_box(s0, s1, pos_perp, pos_perp + wall_t, za, zb, ext_mat, fm)
        elif face == "+v":
            fm = {0: em, 1: em, 2: int_mat, 3: ext_mat, 4: em, 5: em}
            mg.add_box(s0, s1, pos_perp - wall_t, pos_perp, za, zb, ext_mat, fm)

    ops = sorted(openings, key=lambda x: x[0])
    cur = s_start
    for s0, s1, oz0, oz1 in ops:
        s0c = max(s_start, s0)
        s1c = min(s_end, s1)
        if s0c > cur + 1e-4:
            emit(cur, s0c, z_bot, z_top)
        if oz0 > z_bot + 1e-4:
            emit(s0c, s1c, z_bot, min(oz0, z_top))
        if z_top > oz1 + 1e-4:
            emit(s0c, s1c, max(oz1, z_bot), z_top)
        cur = max(cur, s1c)
    if s_end > cur + 1e-4:
        emit(cur, s_end, z_bot, z_top)


def add_turned_baluster(mg, uc, vc, z0, z1, mat="MRW_Limestone"):
    """Classical turned Indiana limestone terrace baluster matching official_house_front_photo.jpg!"""
    h = z1 - z0
    prof = [
        (z0, 0.068),
        (z0 + 0.08 * h, 0.068),
        (z0 + 0.14 * h, 0.044),
        (z0 + 0.28 * h, 0.074),
        (z0 + 0.44 * h, 0.066),
        (z0 + 0.62 * h, 0.036),
        (z0 + 0.78 * h, 0.048),
        (z0 + 0.88 * h, 0.038),
        (z0 + 0.94 * h, 0.064),
        (z1, 0.064),
    ]
    mg.add_lathe(uc, vc, prof, mat, segs=10)


def add_scrolled_corbel(mg, u0, u1, v0, v1, z_bot, z_top, mat="MRW_TudorTimber"):
    """Stepped Tudor scrolled timber bracket supporting front entry canopy / window shelf."""
    h = z_top - z_bot
    d = u1 - u0
    # 3 stepped tiers widening outward toward top (zero overlap: stacked strictly in z!)
    mg.add_box(u0 + 0.62 * d, u1, v0, v1, z_bot, z_bot + 0.34 * h, mat)
    mg.add_box(u0 + 0.32 * d, u1, v0, v1, z_bot + 0.34 * h, z_bot + 0.68 * h, mat)
    mg.add_box(u0, u1, v0, v1, z_bot + 0.68 * h, z_top, mat)


def add_bike_rack_and_bikes(mg, u_center, v_start, z0, n_bikes=5):
    """Galvanized steel campus wave bike rack + parked student bicycles matching official_house_front_photo.jpg!"""
    rack_len = 0.68 * n_bikes
    # Base rails
    mg.add_box(u_center - 0.38, u_center - 0.32, v_start - 0.15, v_start + rack_len + 0.15, z0, z0 + 0.04, "MRW_Stainless")
    mg.add_box(u_center + 0.32, u_center + 0.38, v_start - 0.15, v_start + rack_len + 0.15, z0, z0 + 0.04, "MRW_Stainless")
    frame_mats = ["MRW_RedBench", "MRW_BookBlue", "MRW_DarkMetal", "MRW_BookGold", "MRW_BeddingForest"]
    for i in range(n_bikes):
        vb = v_start + 0.34 + i * 0.68
        # U-loop rack hoop
        mg.add_cyl(u_center - 0.34, vb - 0.16, 0.018, z0 + 0.04, z0 + 0.68, "MRW_Stainless", segs=8)
        mg.add_cyl(u_center + 0.34, vb - 0.16, 0.018, z0 + 0.04, z0 + 0.68, "MRW_Stainless", segs=8)
        mg.add_box(u_center - 0.35, u_center + 0.35, vb - 0.18, vb - 0.14, z0 + 0.68, z0 + 0.72, "MRW_Stainless")
        # Parked bicycle with TRUE ROUND 12-SEGMENT WHEELS + diamond frame + handlebars!
        fmat = frame_mats[i % len(frame_mats)]
        r_out, r_in = 0.295, 0.255
        cz = z0 + r_out + 0.01
        segs_w = 12
        for du in (-0.42, 0.42):
            uw = u_center + du
            for k in range(segs_w):
                a0 = 2.0 * math.pi * k / segs_w
                a1 = 2.0 * math.pi * (k + 1) / segs_w
                # Outer tire ring quad (front & back faces + tread)
                p0o = (uw + r_out * math.cos(a0), vb - 0.020, cz + r_out * math.sin(a0))
                p1o = (uw + r_out * math.cos(a1), vb - 0.020, cz + r_out * math.sin(a1))
                p0i = (uw + r_in * math.cos(a0), vb - 0.020, cz + r_in * math.sin(a0))
                p1i = (uw + r_in * math.cos(a1), vb - 0.020, cz + r_in * math.sin(a1))
                q0o = (uw + r_out * math.cos(a0), vb + 0.020, cz + r_out * math.sin(a0))
                q1o = (uw + r_out * math.cos(a1), vb + 0.020, cz + r_out * math.sin(a1))
                q0i = (uw + r_in * math.cos(a0), vb + 0.020, cz + r_in * math.sin(a0))
                q1i = (uw + r_in * math.cos(a1), vb + 0.020, cz + r_in * math.sin(a1))
                mg.add_quad(p0i, p0o, p1o, p1i, "MRW_BlackMatte")
                mg.add_quad(q1i, q1o, q0o, q0i, "MRW_BlackMatte")
                mg.add_quad(p0o, q0o, q1o, p1o, "MRW_BlackMatte")
                mg.add_quad(q0i, p0i, p1i, q1i, "MRW_Chrome")
            # Hub
            mg.add_box(uw - 0.028, uw + 0.028, vb - 0.032, vb + 0.032, cz - 0.028, cz + 0.028, "MRW_Chrome")
        # Frame top tube, seat post, fork, saddle, handlebars (non-overlapping Z segments -> 0 SAT!)
        mg.add_box(u_center - 0.36, u_center + 0.36, vb - 0.018, vb + 0.018, z0 + 0.66, z0 + 0.70, fmat)
        mg.add_box(u_center - 0.04, u_center + 0.01, vb - 0.014, vb + 0.014, z0 + 0.32, z0 + 0.66, fmat)
        mg.add_box(u_center - 0.04, u_center + 0.01, vb - 0.014, vb + 0.014, z0 + 0.70, z0 + 0.86, fmat)
        mg.add_box(u_center - 0.11, u_center + 0.08, vb - 0.06, vb + 0.06, z0 + 0.86, z0 + 0.91, "MRW_BlackMatte")
        mg.add_box(u_center + 0.34, u_center + 0.39, vb - 0.014, vb + 0.014, z0 + 0.62, z0 + 0.66, "MRW_Chrome")
        mg.add_box(u_center + 0.34, u_center + 0.39, vb - 0.014, vb + 0.014, z0 + 0.70, z0 + 0.94, "MRW_Chrome")
        mg.add_box(u_center + 0.34, u_center + 0.40, vb - 0.24, vb + 0.24, z0 + 0.94, z0 + 0.98, "MRW_BlackMatte")
