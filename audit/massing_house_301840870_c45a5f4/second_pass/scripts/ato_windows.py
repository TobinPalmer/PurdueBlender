"""r03 window, arch and strip helpers for ATO (massing_house_301840870_c45a5f4).

- add_divided_window_uv: generic white timber window with heavy members (centre mullion / transom / meeting rail)
  and 25 mm muntin grids per region; one glass pane per cell (each pane centre stays clear for the glazing audit).
- add_casement_pair_uv: the 1920 Tudor paired casement + transom pattern (gsv_01/03, nrhp_photo_01/02):
  centre mullion, transom at 78 %, 2 columns per sash (4 across), 3 (1F) / 2-3 (2F) rows below, 2 rows above.
- add_revive_window_uv: 2023-24 Revive addition single-hung white aluminium unit with limestone head/sill and a
  raised blind stack above the upper pane centre (gsv_02/03/05 show white blinds at the top of most units).
- tudor_arch_pts / add_arch_frame: 4-centred Tudor arch outline and a hollow chamfered stone frame built
  from non-overlapping faces (no coplanar internal faces).
"""
from __future__ import annotations

import math

from mathutils import Vector

from ato_core import MeshBuilder, uv_to_world


def _box(mb: MeshBuilder, axis: str, a: float, b: float, d_a: float, d_b: float, za: float, zb: float, mat: str) -> None:
    if b <= a + 1e-4 or zb <= za + 1e-4:
        return
    if axis == "u":
        mb.add_box_uv(min(d_a, d_b), max(d_a, d_b), a, b, za, zb, mat)
    else:
        mb.add_box_uv(a, b, min(d_a, d_b), max(d_a, d_b), za, zb, mat)


def _glass(mb_glass: MeshBuilder, axis: str, d: float, sc: float, zc: float, w: float, h: float, out_dir: str, mat: str) -> None:
    if axis == "u":
        mb_glass.add_glass_quad_uv(d, sc, zc, w, h, out_dir, mat)
    else:
        mb_glass.add_glass_quad_uv(sc, d, zc, w, h, out_dir, mat)


def add_stone_surround(mb_trim: MeshBuilder, axis: str, pos: float, out: int, s0: float, s1: float, z0: float, z1: float, quoins: bool = True) -> None:
    """Limestone lintel, projecting sill and alternating quoin jambs (as r02 gothic window, kept)."""
    _box(mb_trim, axis, s0 - 0.12, s1 + 0.12, pos + out * 0.012, pos + out * 0.070, z1 + 0.012, z1 + 0.185, "limestone_trim")
    _box(mb_trim, axis, s0 - 0.13, s1 + 0.13, pos + out * 0.012, pos + out * 0.090, z0 - 0.140, z0 - 0.012, "limestone_trim")
    if not quoins:
        return
    qh = (z1 - z0) / 5.0
    for k in range(5):
        qw = 0.150 if k % 2 == 0 else 0.090
        za, zb = z0 + k * qh + 0.008, z0 + (k + 1) * qh - 0.008
        _box(mb_trim, axis, s0 - qw, s0 - 0.012, pos + out * 0.012, pos + out * 0.056, za, zb, "limestone_trim")
        _box(mb_trim, axis, s1 + 0.012, s1 + qw, pos + out * 0.012, pos + out * 0.056, za, zb, "limestone_trim")


def add_divided_window_uv(
    mb_trim: MeshBuilder, mb_glass: MeshBuilder, mb_int: MeshBuilder | None,
    axis: str, pos: float, out: int, s0: float, s1: float, z0: float, z1: float,
    vsplits: list[float], hsplits: list[float], grid, frame_mat: str = "window_white",
    glass_mat: str = "glass_arch", wall_thick: float = 0.26, liner_mat: str = "walnut_dark",
    ft: float = 0.058, heavy: float = 0.066, muntin: float = 0.025, surround: str | None = "quoin",
) -> None:
    """grid(ix, iz) -> (cols, rows) for the region between heavy members ix (along s) and iz (along z)."""
    out_dir = ("+u" if out > 0 else "-u") if axis == "u" else ("+v" if out > 0 else "-v")
    d0, d1 = pos - out * 0.030, pos - out * 0.140
    dm0, dm1 = pos - out * 0.060, pos - out * 0.112
    dg = pos - out * 0.086
    if surround == "quoin":
        add_stone_surround(mb_trim, axis, pos, out, s0, s1, z0, z1, True)
    elif surround == "plain":
        add_stone_surround(mb_trim, axis, pos, out, s0, s1, z0, z1, False)
    # outer frame
    _box(mb_trim, axis, s0 + 0.004, s0 + ft, d0, d1, z0 + 0.004, z1 - 0.004, frame_mat)
    _box(mb_trim, axis, s1 - ft, s1 - 0.004, d0, d1, z0 + 0.004, z1 - 0.004, frame_mat)
    _box(mb_trim, axis, s0 + ft + 0.006, s1 - ft - 0.006, d0, d1, z0 + 0.004, z0 + ft + 0.012, frame_mat)
    _box(mb_trim, axis, s0 + ft + 0.006, s1 - ft - 0.006, d0, d1, z1 - ft, z1 - 0.004, frame_mat)
    if mb_int is not None:
        di0, di1 = pos - out * 0.150, pos - out * (wall_thick + 0.014)
        _box(mb_int, axis, s0 - 0.002, s0 + 0.028, di0, di1, z0 + 0.036, z1 - 0.036, liner_mat)
        _box(mb_int, axis, s1 - 0.028, s1 + 0.002, di0, di1, z0 + 0.036, z1 - 0.036, liner_mat)
        _box(mb_int, axis, s0 - 0.002, s1 + 0.002, di0, di1, z0 + 0.004, z0 + 0.030, liner_mat)
        _box(mb_int, axis, s0 - 0.002, s1 + 0.002, di0, di1, z1 - 0.030, z1 - 0.004, liner_mat)
    is0, is1 = s0 + ft, s1 - ft
    iz0, iz1 = z0 + ft + 0.012, z1 - ft
    hh = 0.5 * heavy
    sx = [is0] + [s0 + (s1 - s0) * f for f in vsplits] + [is1]
    zx = [iz0] + [z0 + (z1 - z0) * f for f in hsplits] + [iz1]
    for k in range(1, len(sx) - 1):
        _box(mb_trim, axis, sx[k] - hh, sx[k] + hh, d0, d1, iz0 + 0.006, iz1 - 0.006, frame_mat)
    for k in range(1, len(zx) - 1):
        for j in range(len(sx) - 1):
            a = sx[j] + (hh + 0.006 if j > 0 else 0.006)
            b = sx[j + 1] - (hh + 0.006 if j < len(sx) - 2 else 0.006)
            _box(mb_trim, axis, a, b, d0, d1, zx[k] - hh, zx[k] + hh, frame_mat)
    hm = 0.5 * muntin
    for j in range(len(sx) - 1):
        ra = sx[j] + (hh if j > 0 else 0.0)
        rb = sx[j + 1] - (hh if j < len(sx) - 2 else 0.0)
        for i in range(len(zx) - 1):
            rz0 = zx[i] + (hh if i > 0 else 0.0)
            rz1 = zx[i + 1] - (hh if i < len(zx) - 2 else 0.0)
            cols, rows = grid(j, i)
            cw, rh = (rb - ra) / cols, (rz1 - rz0) / rows
            for c in range(1, cols):
                ms = ra + cw * c
                _box(mb_trim, axis, ms - hm, ms + hm, dm0, dm1, rz0 + 0.006, rz1 - 0.006, frame_mat)
            for r in range(1, rows):
                mz = rz0 + rh * r
                for c in range(cols):
                    a = ra + cw * c + (hm + 0.004 if c > 0 else 0.006)
                    b = ra + cw * (c + 1) - (hm + 0.004 if c < cols - 1 else 0.006)
                    _box(mb_trim, axis, a, b, dm0 + out * 0.004, dm1 - out * 0.004, mz - hm, mz + hm, frame_mat)
            for r in range(rows):
                pz0 = rz0 + rh * r + (hm + 0.003 if r > 0 else 0.004)
                pz1 = rz0 + rh * (r + 1) - (hm + 0.003 if r < rows - 1 else 0.004)
                for c in range(cols):
                    pa = ra + cw * c + (hm + 0.003 if c > 0 else 0.004)
                    pb = ra + cw * (c + 1) - (hm + 0.003 if c < cols - 1 else 0.004)
                    if pb - pa > 0.05 and pz1 - pz0 > 0.05:
                        _glass(mb_glass, axis, dg, 0.5 * (pa + pb), 0.5 * (pz0 + pz1), pb - pa, pz1 - pz0, out_dir, glass_mat)


def add_casement_pair_uv(mb_trim, mb_glass, mb_int, axis, pos, out, s0, s1, z0, z1, rows_lo: int = 3, rows_hi: int = 2,
                         cols_per_sash: int = 2, transom: float = 0.78, surround: str | None = "quoin", wall_thick: float = 0.26) -> None:
    """1920 paired Tudor casements with transom lights (EXT-R2-3)."""
    def grid(ix, iz):
        return (cols_per_sash, rows_lo if iz == 0 else rows_hi)
    add_divided_window_uv(mb_trim, mb_glass, mb_int, axis, pos, out, s0, s1, z0, z1, [0.5], [transom], grid,
                          surround=surround, wall_thick=wall_thick)


def add_dh_grid_uv(mb_trim, mb_glass, mb_int, axis, pos, out, s0, s1, z0, z1, cols: int = 4, rows: int = 2,
                   surround: str | None = "quoin", wall_thick: float = 0.26) -> None:
    """Double-hung sash, cols x rows lights per sash (NRHP: 16-light DH in the 6th bay / tower south face)."""
    add_divided_window_uv(mb_trim, mb_glass, mb_int, axis, pos, out, s0, s1, z0, z1, [], [0.5], lambda ix, iz: (cols, rows),
                          surround=surround, wall_thick=wall_thick)


def add_revive_window_uv(mb_trim: MeshBuilder, mb_glass: MeshBuilder, mb_int: MeshBuilder | None, axis: str, pos: float, out: int,
                         s0: float, s1: float, z0: float, z1: float, wall_thick: float = 0.32, pair: bool = False,
                         head: str = "lintel", blind: float = 0.86, sill: bool = True) -> None:
    """Revive addition window: white aluminium single-hung (or paired) unit, limestone sill + lintel, blinds stacked high."""
    out_dir = ("+u" if out > 0 else "-u") if axis == "u" else ("+v" if out > 0 else "-v")
    ft = 0.055
    d0, d1 = pos - out * 0.070, pos - out * 0.165
    dg = pos - out * 0.120
    if sill:
        _box(mb_trim, axis, s0 - 0.07, s1 + 0.07, pos + out * 0.012, pos + out * 0.085, z0 - 0.120, z0 - 0.012, "limestone_trim")
    if head == "lintel":
        _box(mb_trim, axis, s0 - 0.14, s1 + 0.14, pos + out * 0.012, pos + out * 0.040, z1 + 0.012, z1 + 0.300, "limestone_trim")
    # limestone-coloured return reveal 0..0.07 inside the brick opening (precast jamb)
    _box(mb_trim, axis, s0 - 0.006, s0 + 0.004, pos - out * 0.004, pos - out * 0.066, z0, z1, "limestone_trim")
    _box(mb_trim, axis, s1 - 0.004, s1 + 0.006, pos - out * 0.004, pos - out * 0.066, z0, z1, "limestone_trim")
    units = [(s0, 0.5 * (s0 + s1) - 0.045), (0.5 * (s0 + s1) + 0.045, s1)] if pair else [(s0, s1)]
    if pair:
        _box(mb_trim, axis, units[0][1] + 0.006, units[1][0] - 0.006, d0, d1, z0 + 0.004, z1 - 0.004, "alum_white")
    for a, b in units:
        _box(mb_trim, axis, a + 0.008, a + ft, d0, d1, z0 + 0.004, z1 - 0.004, "alum_white")
        _box(mb_trim, axis, b - ft, b - 0.008, d0, d1, z0 + 0.004, z1 - 0.004, "alum_white")
        _box(mb_trim, axis, a + ft + 0.006, b - ft - 0.006, d0, d1, z0 + 0.004, z0 + ft + 0.02, "alum_white")
        _box(mb_trim, axis, a + ft + 0.006, b - ft - 0.006, d0, d1, z1 - ft, z1 - 0.004, "alum_white")
        zm = z0 + 0.52 * (z1 - z0)
        _box(mb_trim, axis, a + ft + 0.006, b - ft - 0.006, d0 - out * 0.006, d1 + out * 0.006, zm - 0.035, zm + 0.035, "alum_white")
        for pz0, pz1 in ((z0 + ft + 0.024, zm - 0.039), (zm + 0.039, z1 - ft - 0.004)):
            _glass(mb_glass, axis, dg, 0.5 * (a + b), 0.5 * (pz0 + pz1), b - a - 2 * ft - 0.012, pz1 - pz0, out_dir, "glass_revive")
    if mb_int is not None:
        di0, di1 = pos - out * 0.172, pos - out * (wall_thick + 0.012)
        _box(mb_int, axis, s0 - 0.002, s0 + 0.020, di0, di1, z0, z1, "paint_white")
        _box(mb_int, axis, s1 - 0.020, s1 + 0.002, di0, di1, z0, z1, "paint_white")
        _box(mb_int, axis, s0 - 0.002, s1 + 0.002, di0, di1 - out * 0.03, z0 - 0.012, z0 + 0.014, "paint_white")
        _box(mb_int, axis, s0 + 0.024, s1 - 0.024, di0, di1, z1 - 0.022, z1 - 0.004, "paint_white")
        # raised white blind stack (top of opening) - stays above the upper pane centre (no blocked glazing)
        zb0 = z0 + blind * (z1 - z0)
        _box(mb_int, axis, s0 + 0.03, s1 - 0.03, pos - out * 0.200, pos - out * 0.240, zb0, z1 - 0.026, "blind_white")


def tudor_arch_pts(half_w: float, rise: float, n_small: int = 5, n_large: int = 8, phi_deg: float = 60.0, r_frac: float = 0.35):
    """4-centred Tudor arch from left spring (-a,0) over apex (0,rise) to right spring (a,0)."""
    a = half_w
    r1 = r_frac * a
    phi = math.radians(phi_deg)
    c1x = -a + r1

    def apex(R):
        x2 = c1x + (R - r1) * math.cos(phi)
        y2 = -(R - r1) * math.sin(phi)
        if R * R - x2 * x2 <= 0:
            return -1e9, x2, y2
        return y2 + math.sqrt(R * R - x2 * x2), x2, y2

    lo, hi = r1 + 1e-3, 40.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if apex(mid)[0] < rise:
            lo = mid
        else:
            hi = mid
    R = 0.5 * (lo + hi)
    _, x2, y2 = apex(R)
    left = []
    for i in range(n_small + 1):
        t = math.pi - phi * i / n_small
        left.append((c1x + r1 * math.cos(t), r1 * math.sin(t)))
    t0 = math.pi - phi
    ta = math.acos(max(-1.0, min(1.0, -x2 / R)))
    for i in range(1, n_large + 1):
        t = t0 + (ta - t0) * i / n_large
        left.append((x2 + R * math.cos(t), y2 + R * math.sin(t)))
    left[-1] = (0.0, rise)
    right = [(-x, z) for x, z in reversed(left[:-1])]
    return left + right


def _w(axis: str, d: float, s: float, z: float):
    return uv_to_world(d, s, z) if axis == "u" else uv_to_world(s, d, z)


def _face(mb: MeshBuilder, axis: str, pts_dsz, mat: str, scale: float = 0.48) -> None:
    pw = [_w(axis, *p) for p in pts_dsz]
    if len(pw) < 3:
        return
    n = (Vector(pw[1]) - Vector(pw[0])).cross(Vector(pw[2]) - Vector(pw[0]))
    if n.length < 1e-9 and len(pw) > 3:
        n = (Vector(pw[2]) - Vector(pw[0])).cross(Vector(pw[3]) - Vector(pw[0]))
    mb._add_face_uv(pw, [mb._box_project_uv(p, n, scale) for p in pw], mat)


def opening_outline(sc: float, z_floor: float, spring: float, half_w: float, rise: float):
    """Open polyline: bottom-left -> arch -> bottom-right (s, z)."""
    arch = [(sc + x, spring + z) for x, z in tudor_arch_pts(half_w, rise)]
    return [(sc - half_w, z_floor)] + arch + [(sc + half_w, z_floor)]


def _offset_outline(pl, dist: float, sc: float):
    """Offset an opening outline outward (away from the opening) by dist."""
    out = []
    n = len(pl)
    for i, (s, z) in enumerate(pl):
        if i == 0:
            out.append((s - dist, z))
            continue
        if i == n - 1:
            out.append((s + dist, z))
            continue
        ps, pz = pl[i - 1]
        ns, nz = pl[i + 1]
        ts, tz = ns - ps, nz - pz
        L = math.hypot(ts, tz) or 1.0
        nx, nzv = -tz / L, ts / L  # left normal of a clockwise outline = away from the opening
        out.append((s + nx * dist, z + nzv * dist))
    return out


def add_arch_frame(mb: MeshBuilder, axis: str, d_front: float, d_back: float, rect, pl, mat: str,
                   chamfer: float = 0.0, sc: float | None = None) -> None:
    """Solid stone frame: rectangle rect=(s0,s1,z0,z1) minus the arched opening pl; optional 45-degree front chamfer.

    d_front is the exposed face plane; d_back the inner face. Built as one surface without internal faces.
    """
    s0, s1, z0, z1 = rect
    if sc is None:
        sc = 0.5 * (s0 + s1)
    sgn = 1.0 if d_back > d_front else -1.0
    plf = _offset_outline(pl, chamfer, sc) if chamfer > 0 else pl
    d_ch = d_front + sgn * chamfer

    def region_faces(d, outline):
        spring_z = outline[1][1]
        cz = spring_z
        faces = []
        # jamb strips below spring
        faces.append([(d, s0, z0), (d, outline[0][0], z0), (d, outline[1][0], spring_z), (d, s0, spring_z)])
        faces.append([(d, outline[-1][0], z0), (d, s1, z0), (d, s1, spring_z), (d, outline[-2][0], spring_z)])
        arch = outline[1:-1]

        def hit(p):
            ds, dz = p[0] - sc, p[1] - cz
            cands = []
            if ds < -1e-9:
                t = (s0 - sc) / ds
                cands.append((t, "L"))
            if ds > 1e-9:
                t = (s1 - sc) / ds
                cands.append((t, "R"))
            if dz > 1e-9:
                t = (z1 - cz) / dz
                cands.append((t, "T"))
            t, e = min(cands)
            return (sc + ds * t, cz + dz * t), e
        hits = [hit(p) for p in arch]
        hits[0] = ((s0, spring_z), "L")
        hits[-1] = ((s1, spring_z), "R")
        for i in range(len(arch) - 1):
            (o0, e0), (o1, e1) = hits[i], hits[i + 1]
            poly = [arch[i], arch[i + 1], o1]
            if e0 != e1:
                corner = (s0, z1) if "L" in (e0, e1) else (s1, z1)
                poly.append(corner)
            poly.append(o0)
            faces.append([(d, s, z) for s, z in poly])
        return faces

    for f in region_faces(d_front, plf):
        _face(mb, axis, f, mat)
    for f in region_faces(d_back, pl):
        _face(mb, axis, list(reversed(f)), mat)
    # chamfer band + reveal
    if chamfer > 0:
        for i in range(len(pl) - 1):
            _face(mb, axis, [(d_front, *plf[i]), (d_front, *plf[i + 1]), (d_ch, *pl[i + 1]), (d_ch, *pl[i])], mat)
    for i in range(len(pl) - 1):
        _face(mb, axis, [(d_ch, *pl[i]), (d_ch, *pl[i + 1]), (d_back, *pl[i + 1]), (d_back, *pl[i])], mat)
    # outer boundary sides
    _face(mb, axis, [(d_front, s0, z0), (d_front, s0, z1), (d_back, s0, z1), (d_back, s0, z0)], mat)
    _face(mb, axis, [(d_front, s1, z0), (d_back, s1, z0), (d_back, s1, z1), (d_front, s1, z1)], mat)
    _face(mb, axis, [(d_front, s0, z1), (d_front, s1, z1), (d_back, s1, z1), (d_back, s0, z1)], mat)
    _face(mb, axis, [(d_front, s0, z0), (d_back, s0, z0), (d_back, pl[0][0], z0), (d_ch, pl[0][0], z0), (d_front, plf[0][0], z0)], mat)
    _face(mb, axis, [(d_front, plf[-1][0], z0), (d_ch, pl[-1][0], z0), (d_back, pl[-1][0], z0), (d_back, s1, z0), (d_front, s1, z0)], mat)


def add_arched_slab(mb: MeshBuilder, axis: str, d0: float, d1: float, pl, mat: str, inset: float = 0.008) -> None:
    """Convex slab filling an arched opening outline (door leaf / firebox back), inset on all sides."""
    sc = 0.5 * (pl[0][0] + pl[-1][0])
    poly = []
    for s, z in pl:
        ds = -inset if s > sc else inset
        poly.append((s + ds, z + (inset if z <= pl[0][1] + 1e-6 else -inset)))
    if axis == "u":
        mb.add_prism_vz(poly, min(d0, d1), max(d0, d1), mat)
    else:
        mb.add_prism_uz(poly, min(d0, d1), max(d0, d1), mat)
