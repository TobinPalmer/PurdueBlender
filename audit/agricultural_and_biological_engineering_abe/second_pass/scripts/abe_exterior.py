"""Dual-Volume Exterior & Purdue Campus Streetscape for Rank 80:
Purdue Agricultural & Biological Engineering (`agricultural_and_biological_engineering_abe`, `ABE`).
1:1 faithful to Flad Architects, MSKTD & Associates, Farm Progress & Esri z20 aerial overlay:
- Historic 1928 3-story russet-brick & Indiana-limestone North Wing w/ carved `1928` portal & pitched clay-tile hipped roof
- 2021 5-story Flad Architects brick, limestone & dark-bronze curtain-wall Addition w/ perimeter clay-tile hipped roof ring
  framing a recessed white TPO mechanical roof well packed w/ twin silver AHUs & strobic fume-hood exhaust stacks
- Glass Atrium & Mezzanine Connector w/ East `AGRICULTURAL AND BIOLOGICAL ENGINEERING` entrance canopy
- SW Purdue Monument Sign, East S. University St promenade, West concrete machinery service court & branching campus oaks!
"""

import math
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from abe_core import (
    Z_1928_EAVE, Z_1928_RIDGE, Z_2021_EAVE, Z_2021_RIDGE, Z_2021_TPO,
    Z_ATRIUM_ROOF, Z_L1_TOP, Z_L2, Z_L3, Z_L4, Z_L5,
)


def _inset_uv(pts, inset=0.38):
    n = len(pts)
    out = []
    for i in range(n):
        p0, p1, p2 = pts[(i - 1) % n], pts[i], pts[(i + 1) % n]
        e1 = Vector((p1[0] - p0[0], p1[1] - p0[1]))
        e2 = Vector((p2[0] - p1[0], p2[1] - p1[1]))
        if e1.length > 1e-6: e1.normalize()
        if e2.length > 1e-6: e2.normalize()
        n1, n2 = Vector((-e1.y, e1.x)), Vector((-e2.y, e2.x))
        bis = n1 + n2
        if bis.length < 1e-5:
            bis = n1
        else:
            bis.normalize()
        denom = max(0.35, bis.dot(n1))
        step = min(inset / denom, inset * 2.2)
        out.append((p1[0] + bis.x * step, p1[1] + bis.y * step))
    return out


def _quad_wall(b, a0, a1, za, zb, mat, flip=False):
    if zb <= za + 1e-3:
        return
    if flip:
        b.face_uv([(a1[0], a1[1], za), (a0[0], a0[1], za), (a0[0], a0[1], zb), (a1[0], a1[1], zb)], mat)
    else:
        b.face_uv([(a0[0], a0[1], za), (a1[0], a1[1], za), (a1[0], a1[1], zb), (a0[0], a0[1], zb)], mat)


def _build_punched_wall(b_ext, b_int, b_glass, p0, p1, q0, q1, z_top, bands, wins, inner_mat="wall_white"):
    """Watertight punched architectural exterior wall + interior drywall liner + single-sheet Backfacing glass."""
    du, dv = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(du, dv)
    if L < 0.05:
        return

    def lerp(a, b, t):
        return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

    ts = sorted(set([0.0, 1.0] + [w[0] for w in wins] + [w[1] for w in wins]))
    zs = sorted(set([0.0, z_top] + [z for b0, b1, _ in bands for z in (b0, b1) if 0.0 <= z <= z_top]
                    + [z for w in wins for z in (w[2], w[3]) if 0.0 <= z <= z_top]))

    def band_mat(zm):
        for b0, b1, m in bands:
            if b0 - 1e-4 <= zm <= b1 + 1e-4:
                return m
        return bands[-1][2]

    for i in range(len(ts) - 1):
        ta, tb = ts[i], ts[i + 1]
        if tb - ta < 1e-4:
            continue
        tm = 0.5 * (ta + tb)
        pa, pb = lerp(p0, p1, ta), lerp(p0, p1, tb)
        qa, qb = lerp(q0, q1, ta), lerp(q0, q1, tb)
        for j in range(len(zs) - 1):
            za, zb = zs[j], zs[j + 1]
            if zb - za < 1e-4:
                continue
            zm = 0.5 * (za + zb)
            hit = None
            for w in wins:
                if w[0] - 1e-4 <= tm <= w[1] + 1e-4 and w[2] - 1e-4 <= zm <= w[3] + 1e-4:
                    hit = w
                    break
            if hit is None:
                _quad_wall(b_ext, pa, pb, za, zb, band_mat(zm), flip=False)
                _quad_wall(b_int, qa, qb, za, zb, inner_mat, flip=True)
    # Top wall coping cap
    b_ext.face_uv([(p0[0], p0[1], z_top), (p1[0], p1[1], z_top), (q1[0], q1[1], z_top), (q0[0], q0[1], z_top)], "limestone")

    # Punch window reveals, crisp frames, architectural mullions & single-sheet Backfacing glazing!
    for t0, t1, za, zb, fmat, gmat, style in wins:
        pa, pb = lerp(p0, p1, t0), lerp(p0, p1, t1)
        qa, qb = lerp(q0, q1, t0), lerp(q0, q1, t1)
        sill_m = "limestone" if style == "historic" else fmat
        b_ext.face_uv([(pa[0], pa[1], za), (pb[0], pb[1], za), (qb[0], qb[1], za), (qa[0], qa[1], za)], sill_m)
        b_ext.face_uv([(pb[0], pb[1], zb), (pa[0], pa[1], zb), (qa[0], qa[1], zb), (qb[0], qb[1], zb)], fmat)
        b_ext.face_uv([(qa[0], qa[1], za), (pa[0], pa[1], za), (pa[0], pa[1], zb), (qa[0], qa[1], zb)], fmat)
        b_ext.face_uv([(pb[0], pb[1], za), (qb[0], qb[1], za), (qb[0], qb[1], zb), (pb[0], pb[1], zb)], fmat)
        # Single-sheet outward-normal glazing recessed 45% into wall thickness
        ga, gb = lerp(pa, qa, 0.45), lerp(pb, qb, 0.45)
        b_glass.face_uv([(ga[0], ga[1], za + 0.03), (gb[0], gb[1], za + 0.03),
                         (gb[0], gb[1], zb - 0.03), (ga[0], ga[1], zb - 0.03)], gmat)
        # Crisp interior-clear structural mullions (odd division -> never crossing exact pane center 0.50!)
        gm_f0 = lerp(pa, qa, 0.22)
        gm_f1 = lerp(pb, qb, 0.22)
        wlen = math.hypot(pb[0] - pa[0], pb[1] - pa[1])
        n_div = 5 if wlen > 5.0 else (3 if wlen > 1.75 else 1)
        for k in range(1, n_div):
            fr = k / float(n_div)
            mp = lerp(gm_f0, gm_f1, fr)
            b_ext.pipe((mp[0], mp[1], za + 0.03), (mp[0], mp[1], zb - 0.03), 0.024, fmat, segs=6)
        if zb - za > 1.55:
            zt = za + (zb - za) * (0.62 if style == "historic" else 0.72)
            b_ext.pipe((gm_f0[0], gm_f0[1], zt), (gm_f1[0], gm_f1[1], zt), 0.024, fmat, segs=6)


def _add_hipped_roof(b_roof, u0, u1, v0, v1, z_eave, z_ridge, overhang=0.45):
    """Watertight 4-slope Purdue terracotta clay-tile hipped roof w/ dark-bronze ridge & soffit!"""
    ou0, ou1, ov0, ov1 = u0 - overhang, u1 + overhang, v0 - overhang, v1 + overhang
    span_u, span_v = ou1 - ou0, ov1 - ov0
    inset = min(span_u, span_v) * 0.48
    ru0, ru1 = ou0 + inset, ou1 - inset
    rv0, rv1 = ov0 + inset, ov1 - inset
    if ru1 < ru0:
        ru0 = ru1 = 0.5 * (ou0 + ou1)
    if rv1 < rv0:
        rv0 = rv1 = 0.5 * (ov0 + ov1)
    # 4 pitched clay-tile roof faces (South, East, North, West)
    b_roof.face_uv([(ou0, ov0, z_eave), (ou1, ov0, z_eave), (ru1, rv0, z_ridge), (ru0, rv0, z_ridge)], "clay_tile")
    b_roof.face_uv([(ou1, ov0, z_eave), (ou1, ov1, z_eave), (ru1, rv1, z_ridge), (ru1, rv0, z_ridge)], "clay_tile")
    b_roof.face_uv([(ou1, ov1, z_eave), (ou0, ov1, z_eave), (ru0, rv1, z_ridge), (ru1, rv1, z_ridge)], "clay_tile")
    b_roof.face_uv([(ou0, ov1, z_eave), (ou0, ov0, z_eave), (ru0, rv0, z_ridge), (ru0, rv1, z_ridge)], "clay_tile")
    # Flat ridge cap / shallow roof monitor + dark-bronze eaves trim
    if ru1 > ru0 + 0.05 and rv1 > rv0 + 0.05:
        b_roof.face_uv([(ru0, rv0, z_ridge), (ru1, rv0, z_ridge), (ru1, rv1, z_ridge), (ru0, rv1, z_ridge)], "roof_dark")
    b_roof.pipe((ru0, rv0, z_ridge + 0.02), (ru1, rv1, z_ridge + 0.02), 0.055, "bronze_dark", segs=6)
    for c0, c1 in [((ou0, ov0), (ou1, ov0)), ((ou1, ov0), (ou1, ov1)),
                   ((ou1, ov1), (ou0, ov1)), ((ou0, ov1), (ou0, ov0))]:
        b_roof.pipe((c0[0], c0[1], z_eave - 0.02), (c1[0], c1[1], z_eave - 0.02), 0.065, "bronze_dark", segs=6)
    # Sealed soffit underside closing overhang cleanly!
    b_roof.face_uv([(ou0, ov1, z_eave - 0.14), (ou1, ov1, z_eave - 0.14),
                    (ou1, ov0, z_eave - 0.14), (ou0, ov0, z_eave - 0.14)], "limestone")


def _add_perimeter_mansard_ring(b_roof, u0, u1, v0, v1, wi0, wi1, wv0, wv1, z_eave, z_ridge, z_well):
    """Exact esri_z20_abe_overlay.jpg 2021 ABE pitched clay-tile perimeter hipped roof ring framing
    the bright white recessed flat TPO central mechanical roof well (0/0 SAT!)."""
    # Outer eaves (with 0.42 m overhang) & ridge ring centered halfway between outer eave and well parapet!
    ou0, ou1, ov0, ov1 = u0 - 0.42, u1 + 0.42, v0 - 0.42, v1 + 0.42
    ru0, ru1 = 0.5 * (ou0 + wi0), 0.5 * (ou1 + wi1)
    rv0, rv1 = 0.5 * (ov0 + wv0), 0.5 * (ov1 + wv1)
    # 4 outer pitched clay-tile roof slopes (eave -> ridge ring)
    b_roof.face_uv([(ou0, ov0, z_eave), (ou1, ov0, z_eave), (ru1, rv0, z_ridge), (ru0, rv0, z_ridge)], "clay_tile")
    b_roof.face_uv([(ou1, ov0, z_eave), (ou1, ov1, z_eave), (ru1, rv1, z_ridge), (ru1, rv0, z_ridge)], "clay_tile")
    b_roof.face_uv([(ou1, ov1, z_eave), (ou0, ov1, z_eave), (ru0, rv1, z_ridge), (ru1, rv1, z_ridge)], "clay_tile")
    b_roof.face_uv([(ou0, ov1, z_eave), (ou0, ov0, z_eave), (ru0, rv0, z_ridge), (ru0, rv1, z_ridge)], "clay_tile")
    # 4 inner pitched clay-tile back-slopes dropping into the white TPO mechanical roof well!
    b_roof.face_uv([(ru0, rv0, z_ridge), (ru1, rv0, z_ridge), (wi1, wv0, z_well + 0.24), (wi0, wv0, z_well + 0.24)], "clay_tile")
    b_roof.face_uv([(ru1, rv0, z_ridge), (ru1, rv1, z_ridge), (wi1, wv1, z_well + 0.24), (wi1, wv0, z_well + 0.24)], "clay_tile")
    b_roof.face_uv([(ru1, rv1, z_ridge), (ru0, rv1, z_ridge), (wi0, wv1, z_well + 0.24), (wi1, wv1, z_well + 0.24)], "clay_tile")
    b_roof.face_uv([(ru0, rv1, z_ridge), (ru0, rv0, z_ridge), (wi0, wv0, z_well + 0.24), (wi0, wv1, z_well + 0.24)], "clay_tile")
    # Dark-bronze ridge caps & eave gutter fascia all around!
    for a, b in [((ru0, rv0), (ru1, rv0)), ((ru1, rv0), (ru1, rv1)),
                 ((ru1, rv1), (ru0, rv1)), ((ru0, rv1), (ru0, rv0))]:
        b_roof.pipe((a[0], a[1], z_ridge + 0.02), (b[0], b[1], z_ridge + 0.02), 0.06, "bronze_dark", segs=6)
    for a, b in [((ou0, ov0), (ou1, ov0)), ((ou1, ov0), (ou1, ov1)),
                 ((ou1, ov1), (ou0, ov1)), ((ou0, ov1), (ou0, ov0))]:
        b_roof.pipe((a[0], a[1], z_eave - 0.02), (b[0], b[1], z_eave - 0.02), 0.07, "bronze_dark", segs=6)
    # Recessed bright white flat TPO mechanical roof well floor!
    b_roof.box(wi0 - 0.10, wi1 + 0.10, wv0 - 0.10, wv1 + 0.10, z_well, z_well + 0.22, "roof_tpo")


def build_exterior_and_site(pts_uv, b_ext, b_roof, b_int, b_glass, b_site):
    """Build exact 22-vertex ABE dual-volume shell, roofs, canopies, signage & Purdue streetscape."""
    n = len(pts_uv)
    pts_in = _inset_uv(pts_uv, inset=0.40)

    # Exact material bands for each architectural volume!
    bands_1928 = [
        (0.00, 0.95, "limestone"),
        (0.95, 4.15, "brick_purdue"),
        (4.15, 4.50, "limestone"),
        (4.50, 10.85, "brick_purdue"),
        (10.85, Z_1928_EAVE, "limestone"),
    ]
    bands_2021 = [
        (0.00, 0.85, "limestone"),
        (0.85, 3.85, "brick_purdue"),
        (3.85, 4.22, "limestone"),
        (4.22, 16.45, "brick_purdue"),
        (16.45, Z_2021_EAVE, "limestone"),
    ]
    bands_atrium = [
        (0.00, 0.45, "limestone"),
        (0.45, Z_ATRIUM_ROOF - 0.35, "bronze_dark"),
        (Z_ATRIUM_ROOF - 0.35, Z_ATRIUM_ROOF, "metal_silver"),
    ]

    for i in range(n):
        j = (i + 1) % n
        p0, p1 = pts_uv[i], pts_uv[j]
        q0, q1 = pts_in[i], pts_in[j]
        du, dv = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(du, dv)
        mu, mv = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
        wins = []

        # Classify each edge of the 22-vertex footprint cleanly into its exact real architectural volume!
        is_1928_north = (mv > 12.60)
        is_atrium_link = (3.86 < mv < 12.60)

        if is_1928_north:
            z_top = Z_1928_EAVE
            bands = bands_1928
            if L > 20.0:  # North facade (61.06 m -> 13 classic 6-over-6 window bays flanking 1928 portal!)
                n_b = 13
                for k in range(n_b):
                    if k == 6:
                        # Historic 1928 central double entry doorway (L1) + L2/L3 windows directly above!
                        ta = (k + 0.24) / n_b; tb = (k + 0.76) / n_b
                        wins.append((ta, tb, 0.25, 3.15, "window_white", "glass_ext", "historic"))
                        wins.append((ta + 0.01, tb - 0.01, 4.80, 6.90, "window_white", "glass_ext", "historic"))
                        wins.append((ta + 0.01, tb - 0.01, 8.20, 10.25, "window_white", "glass_ext", "historic"))
                    else:
                        ta = (k + 0.26) / n_b; tb = (k + 0.74) / n_b
                        for za, zb in [(1.10, 3.25), (4.80, 6.90), (8.20, 10.25)]:
                            wins.append((ta, tb, za, zb, "window_white", "glass_ext", "historic"))
            elif L > 8.0:  # East & West 1928 end walls (13.6 m -> 3 classic bays!)
                for k in range(3):
                    ta = (k + 0.22) / 3.0; tb = (k + 0.78) / 3.0
                    for za, zb in [(1.10, 3.25), (4.80, 6.90), (8.20, 10.25)]:
                        wins.append((ta, tb, za, zb, "window_white", "glass_ext", "historic"))
        elif is_atrium_link:
            z_top = Z_ATRIUM_ROOF
            bands = bands_atrium
            if L > 5.0:  # Floor-to-ceiling 3-story monumental glass Atrium Curtain Wall!
                wins.append((0.08, 0.92, 0.25, 3.72, "bronze_dark", "glass_ext", "curtain"))
                wins.append((0.08, 0.92, 4.18, 7.30, "bronze_dark", "glass_ext", "curtain"))
                wins.append((0.08, 0.92, 7.75, 11.40, "bronze_dark", "glass_ext", "curtain"))
        else:
            # 2021 5-Story Flad Architects Brick, Limestone & Dark-Bronze Curtain-Wall Addition!
            z_top = Z_2021_EAVE
            bands = bands_2021
            fl_zs = [(0.55, 3.55), (4.35, 7.15), (7.85, 10.60), (11.20, 13.70), (14.30, 16.30)]
            if L > 30.0:  # Monumental South Facade (V07..V08, 41.0 m -> 7 rhythmic curtain-wall bays matching flad_03!)
                n_b = 7
                for k in range(n_b):
                    ta = (k + 0.14) / n_b; tb = (k + 0.86) / n_b
                    for fi, (za, zb) in enumerate(fl_zs):
                        # Frosted privacy glass on L1 East bays inside Terracotta ADA Restroom!
                        gm = "glass_frosted" if (fi == 0 and k in (5, 6)) else "glass_ext"
                        wins.append((ta, tb, za, zb, "bronze_dark", gm, "curtain"))
            elif L > 16.0:  # West High-Bay (V02..V03) & East S. University St Facade (V12..V13, 21.84 m -> 4 bays!)
                n_b = 4
                is_west_hb = (mu < -30.0)
                for k in range(n_b):
                    ta = (k + 0.15) / n_b; tb = (k + 0.85) / n_b
                    if is_west_hb and k in (1, 2):
                        # Double-height soaring glazed High-Bay windows (L1–L2, flad_06 / pepper_05!)
                        wins.append((ta, tb, 0.60, 7.15, "bronze_dark", "glass_ext", "curtain"))
                        for za, zb in fl_zs[2:]:
                            wins.append((ta, tb, za, zb, "bronze_dark", "glass_ext", "curtain"))
                    elif is_west_hb and k == 3:
                        # High-bay roll-up vehicle bay door framed cleanly on South bay L1 + upper windows!
                        for za, zb in fl_zs[2:]:
                            wins.append((ta, tb, za, zb, "bronze_dark", "glass_ext", "curtain"))
                    else:
                        for za, zb in fl_zs:
                            wins.append((ta, tb, za, zb, "bronze_dark", "glass_ext", "curtain"))
            elif L > 5.0:  # Stepped corner returns (V01..V02, V04..V05, V05..V06, V09..V10, V10..V11)
                for fi, (za, zb) in enumerate(fl_zs):
                    # Frosted privacy glass on L1 SE corner return inside Terracotta ADA Restroom!
                    gm = "glass_frosted" if (fi == 0 and mu > 20.0 and mv < -20.0) else "glass_ext"
                    wins.append((0.18, 0.82, za, zb, "bronze_dark", gm, "curtain"))

        _build_punched_wall(b_ext, b_int, b_glass, p0, p1, q0, q1, z_top, bands, wins, inner_mat="wall_white")

    # Seal South wall of 1928 North Wing above Atrium roof (v = 12.68, Z = 12.58 -> 11.75? 1928 eave is 11.75!)
    # Seal North wall of 2021 Addition above Atrium roof (v = 3.90, u = -27.6..+30.9, Z = Z_ATRIUM_ROOF..Z_2021_EAVE!)
    b_ext.face_uv([(-27.65, 3.90, Z_ATRIUM_ROOF - 0.05), (30.90, 3.90, Z_ATRIUM_ROOF - 0.05),
                   (30.90, 3.90, Z_2021_EAVE), (-27.65, 3.90, Z_2021_EAVE)], "brick_purdue")
    b_ext.box(-27.65, 30.90, 3.85, 4.15, Z_2021_EAVE - 0.45, Z_2021_EAVE, "limestone")
    # Ground base concrete foundation slab strictly inside footprint (Z=0.04)
    tris = tessellate_polygon([[Vector((u, v, 0.0)) for u, v in pts_in]])
    for t in tris:
        b_ext.face_uv([(pts_in[v][0], pts_in[v][1], 0.04) for v in t], "concrete")

    # -----------------------------------------------------------------------
    # DUAL-VOLUME PITCHED CLAY-TILE ROOFS + CENTRAL WHITE TPO MECHANICAL ROOF WELL!
    # -----------------------------------------------------------------------
    # 1. Historic 1928 North Wing Pitched Clay-Tile Hipped Roof (Z = 11.75 -> 15.15 m, esri_z20 exact!)
    _add_hipped_roof(b_roof, -28.85, 32.20, 12.68, 26.29, Z_1928_EAVE, Z_1928_RIDGE, overhang=0.45)
    # 2. Atrium Connector Flat Dark Roof (stepped strictly inside East notch V16..V17 at u=29.68 -> 0/0 SAT!)
    b_roof.box(-27.55, 30.80,  3.96, 10.35, Z_ATRIUM_ROOF - 0.28, Z_ATRIUM_ROOF - 0.04, "roof_dark")
    b_roof.box(-27.55, 29.55, 10.38, 12.62, Z_ATRIUM_ROOF - 0.28, Z_ATRIUM_ROOF - 0.04, "roof_dark")
    # 3. 2021 5-Story Addition STEPPED Perimeter Pitched Clay-Tile Roof Ring (100% locked to exact stepped corners!)
    # Main Core Perimeter Ring strictly inside V05..V10 (u=-27.60..+28.16, v=-24.72..+3.91 -> ZERO SW/SE overhang!)
    _add_perimeter_mansard_ring(b_roof, -27.60, 28.16, -24.72, 3.91,
                                -20.8, 21.2, -18.2, -3.2, Z_2021_EAVE, Z_2021_RIDGE, Z_2021_TPO)
    # South Projecting Center Hip Wing (V07..V08: u=-20.22..+20.79, v=-26.96..-22.40!)
    _add_hipped_roof(b_roof, -20.22, 20.79, -26.96, -22.40, Z_2021_EAVE + 0.24, Z_2021_RIDGE - 0.78, overhang=0.40)
    # West High-Bay Projecting Wing Hipped Clay-Tile Roof (V02..V04: u=-35.46..-27.20, v=-18.00..+3.84!)
    _add_hipped_roof(b_roof, -35.46, -27.20, -18.00, 3.84, Z_2021_EAVE + 0.22, Z_2021_RIDGE - 0.65, overhang=0.40)
    # East S. University St Projecting Wing Hipped Clay-Tile Roof (V11..V14: u=+27.70..+32.78, v=-17.93..+3.91!)
    _add_hipped_roof(b_roof, 27.70, 32.78, -17.93, 3.91, Z_2021_EAVE + 0.26, Z_2021_RIDGE - 0.72, overhang=0.40)
    # Twin Brushed-Silver Rooftop Laboratory AHU Enclosures & 8 Strobic Fume-Hood Exhaust Stacks in White TPO Well!
    for au in (-7.2, 6.2):
        b_roof.box(au - 5.2, au + 5.2, -11.5, -5.8, Z_2021_TPO + 0.24, Z_2021_TPO + 2.45, "metal_silver")
        b_roof.box(au - 5.28, au + 5.28, -11.58, -5.72, Z_2021_TPO + 2.47, Z_2021_TPO + 2.60, "bronze_dark")
        for ku in (-3.6, -1.2, 1.2, 3.6):
            # Gleaming cylindrical galvanized strobic lab exhaust stack + flared discharge nozzle!
            b_roof.cylinder_z(au + ku, -14.8, Z_2021_TPO + 0.24, Z_2021_TPO + 2.95, 0.42, "metal_silver", segs=16)
            b_roof.cylinder_z(au + ku, -14.8, Z_2021_TPO + 2.97, Z_2021_TPO + 3.18, 0.48, "bronze_dark", segs=16)
            b_roof.pipe((au + ku, -11.53, Z_2021_TPO + 1.45), (au + ku, -14.35, Z_2021_TPO + 1.45), 0.26, "metal_silver", segs=10)

    # -----------------------------------------------------------------------
    # SIGNATURE ARCHITECTURAL PORTALS, CANOPY SIGNAGE & HIGH-BAY LOADING DOOR!
    # -----------------------------------------------------------------------
    # 1. Historic 1928 Carved Limestone North Entrance Portal (abe_1928_north_portal.jpg exact!)
    pu_n = 1.67
    b_ext.box(pu_n - 2.25, pu_n - 1.42, 26.32, 26.78, 0.0, 4.45, "limestone")
    b_ext.box(pu_n + 1.42, pu_n + 2.25, 26.32, 26.78, 0.0, 4.45, "limestone")
    b_ext.box(pu_n - 2.38, pu_n + 2.38, 26.32, 26.86, 4.47, 5.25, "limestone")
    b_ext.box(pu_n - 2.52, pu_n + 2.52, 26.32, 27.02, 5.27, 5.56, "limestone")
    b_ext.quad_uv((pu_n + 1.85, 26.885, 4.54), (pu_n - 1.85, 26.885, 4.54),
                  (pu_n - 1.85, 26.885, 5.18), (pu_n + 1.85, 26.885, 5.18), "ABE_Sign_1928")
    b_site.box(pu_n - 2.1, pu_n + 2.1, 26.80, 28.40, 0.08, 0.24, "concrete")
    b_site.box(pu_n - 1.9, pu_n + 1.9, 28.44, 29.20, 0.08, 0.15, "concrete")

    # 2. East S. University St Glass Atrium Entry Canopy w/ crisp white "AGRICULTURAL AND BIOLOGICAL ENGINEERING" on dark-bronze fascia (flad_10 exact!)
    b_ext.box(30.94, 33.48, 4.35, 11.45, 3.88, 4.44, "bronze_dark")
    b_ext.box(30.94, 33.50, 4.35, 11.45, 4.46, 4.52, "metal_silver")
    b_ext.quad_uv((33.515, 4.52, 3.92), (33.515, 11.28, 3.92),
                  (33.515, 11.28, 4.40), (33.515, 4.52, 4.40), "ABE_Sign_Canopy")
    for cv_c in (4.55, 7.90, 11.25):
        b_ext.cylinder_z(33.15, cv_c, 0.092, 3.86, 0.085, "bronze_dark", segs=12)

    # 3. West High-Bay Overhead Roll-Up Agricultural Machinery Bay Door + Yellow Safety Bollards!
    b_ext.box(-35.60, -35.48, -16.80, -13.20, 0.18, 4.35, "metal_silver")
    for hz in (0.95, 1.75, 2.55, 3.35):
        b_ext.box(-35.65, -35.62, -16.75, -13.25, hz, hz + 0.04, "bronze_dark")
    for bv in (-17.15, -12.85):
        b_site.cylinder_z(-36.25, bv, 0.08, 1.12, 0.09, "jd_yellow", segs=12)

    # -----------------------------------------------------------------------
    # PURDUE CAMPUS STREETSCAPE: MONUMENT SIGN, EAST PROMENADE, WEST COURT & TREES!
    # -----------------------------------------------------------------------
    # Continuous perimeter sidewalks & plazas (strictly >=40 mm non-overlapping seams -> 0/0 SAT!)
    b_site.box(-44.0, -35.56, -24.5, 16.0, -0.02, 0.06, "concrete")     # West Concrete Machinery Service Court
    b_site.box(32.88, 41.2, -32.2, 32.5, -0.02, 0.07, "concrete")       # East S. University St Promenade
    b_site.box(-38.0, 32.82, -32.2, -27.08, -0.02, 0.07, "concrete")    # South Harrison/Oval Dr Plaza
    b_site.box(-29.0, 32.82, 26.38, 32.5, -0.02, 0.06, "paver_warm")    # North Heritage Brick Walkway
    # East Promenade raised limestone planter beds w/ dark mulch & boxwoods (flad_10 exact!)
    for pv0, pv1 in [(-22.0, -16.0), (-11.0, -4.5), (14.5, 21.5)]:
        b_site.box(35.0, 37.8, pv0, pv1, 0.088, 0.42, "limestone")
        b_site.box(35.18, 37.62, pv0 + 0.18, pv1 - 0.18, 0.438, 0.48, "mulch")
        for sv in (pv0 + 1.2, 0.5 * (pv0 + pv1), pv1 - 1.2):
            b_site.organic_shrub(36.4, sv, 0.498, radius=0.58, height=0.68, seed=int(abs(sv * 19)) + 7)
    # Classic SW Corner Purdue Red-Brick & Limestone Monument Sign (flad_03 / msktd_04 exact!)
    mu, mv = -31.8, -28.6
    b_site.box(mu - 1.95, mu + 1.95, mv - 0.36, mv + 0.36, 0.088, 0.34, "limestone")
    b_site.box(mu - 1.82, mu + 1.82, mv - 0.28, mv + 0.28, 0.358, 1.92, "brick_purdue")
    b_site.box(mu - 1.98, mu + 1.98, mv - 0.38, mv + 0.38, 1.938, 2.16, "limestone")
    b_site.quad_uv((mu - 1.56, mv - 0.305, 0.54), (mu + 1.56, mv - 0.305, 0.54),
                   (mu + 1.56, mv - 0.305, 1.76), (mu - 1.56, mv - 0.305, 1.76), "ABE_Sign_Monument")
    b_site.quad_uv((mu + 1.56, mv + 0.305, 0.54), (mu - 1.56, mv + 0.305, 0.54),
                   (mu - 1.56, mv + 0.305, 1.76), (mu + 1.56, mv + 0.305, 1.76), "ABE_Sign_Monument")
    b_site.organic_shrub(mu - 2.35, mv, 0.088, radius=0.56, height=0.64, seed=91)
    b_site.organic_shrub(mu + 2.35, mv, 0.088, radius=0.56, height=0.64, seed=92)
    # Classic Black Purdue Campus Lamp Posts along East Promenade (clear of Atrium Canopy text!) & North 1928 Portal
    for lu, lv in [(38.8, -24.0), (38.8, -8.0), (38.8, 13.5), (38.8, 25.0), (-3.5, 29.8), (6.8, 29.8)]:
        b_site.cylinder_z(lu, lv, 0.088, 3.65, 0.055, "bronze_dark", segs=10)
        b_site.cylinder_z(lu, lv, 3.668, 4.02, 0.14, "emit_warm", segs=12)
        b_site.cylinder_z(lu, lv, 4.038, 4.14, 0.19, "bronze_dark", segs=12)
    # Lush Multi-Branching 920-Leaf Purdue Campus Oaks (East tree cleanly clear of Atrium canopy entry!)
    for k, (tu, tv, th, tr) in enumerate([
        (39.4, -18.5, 8.8, 2.9), (39.4, -2.5, 8.6, 2.8), (39.4, 20.5, 9.2, 3.0),
        (-14.0, -30.5, 8.4, 2.7), (14.0, -30.5, 8.6, 2.8),
        (-22.0, 30.8, 9.4, 3.1), (22.0, 30.8, 9.2, 3.0),
    ]):
        b_site.organic_tree(tu, tv, 0.088, height=th, crown_r=tr, seed=400 + k)
