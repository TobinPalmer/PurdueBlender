"""r03 exterior of the 2023-24 Revive 314/318 four-storey addition (EXT-R2-1, current-state era).

Sources: Evergreen Campus Rentals listing photos (sources/revive_evergreen_*.jpg, dated listing 2024-25), archived
GSV frames gsv_02/03/05/06 (post-Aug-2024 imagery), West Lafayette HPC approval 2023-05-01 (dossier).
Massing/footprint: pavilion on Russell St + main south block + east block along the alley (dossier coverage
matrix: west/south/north faces photographed, east alley face and the walls above the house roof ESTIMATED).
Local frame u/v/z metres (ato_core.uv_to_world). Walls 0.32 m (0.14 brick/limestone + cavity + liner).
"""
from __future__ import annotations

from ato_core import MeshBuilder, add_wall_with_openings_uv
from ato_windows import add_revive_window_uv

ZB, Z1, Z2, Z3, Z4, ZR = -1.60, 1.15, 4.25, 7.30, 10.35, 13.40
WT, ET = 0.32, 0.14
WIN_Z = {1: (1.75, 3.75), 2: (4.80, 6.80), 3: (7.85, 9.85), 4: (10.90, 12.90)}
GARDEN_Z = (0.25, 0.95)
PARTY_U = -8.0  # W10 is a party wall with the house east of this u

# exterior faces in perimeter order: name, axis, pos, out, s_start, s_end, party
WALLS = [
    ("W1", "u", -22.4, -1, -5.53, -19.3, False),
    ("W2", "v", -19.3, -1, -22.4, -11.0, False),
    ("W3", "u", -11.0, +1, -19.3, -18.8, False),
    ("W4", "v", -18.8, -1, -11.0, 11.84, False),
    ("W5", "u", 11.84, +1, -18.8, 17.52, False),
    ("W6", "v", 17.52, +1, 11.84, 5.645, False),
    ("W7", "u", 5.645, -1, 17.52, 3.845, True),
    ("W8", "v", 3.845, +1, 5.645, 4.545, True),
    ("W9", "u", 4.545, -1, 3.845, -5.53, True),
    ("W10", "v", -5.53, +1, 4.545, -22.4, False),
]
CORNER_END = ["convex", "convex", "concave", "convex", "convex", "convex", "concave", "convex", "concave", "convex"]

# window columns (centre along s, paired unit?) - GSV/Evergreen rhythm, east face estimated
WINS = {
    "W1": [(-7.00, False), (-9.55, True), (-12.00, False), (-15.10, True), (-17.55, True)],
    "W2": [(-20.55, False), (-17.55, True), (-14.55, False), (-12.50, False)],
    "W4": [(-9.3, True), (-6.1, False), (-2.9, True), (0.3, False), (3.5, True), (6.7, False), (9.9, True)],
    "W5": [(-17.0 + 3.3 * k, k % 2 == 0) for k in range(10)] + [(15.70, True)],
    "W6": [(10.35, False)],
    "W10": [(-19.35, False), (-16.15, False), (-13.25, False), (-10.45, False)],
}
PARTY_DOORS = {"W7": [(11.40, 12.80)], "W10": [(-6.60, -5.00)]}

# interior outline (inner faces, 5 mm inset) and stair holes used by the interior modules
INNER = [(-22.075, -5.855), (-22.075, -18.975), (-11.325, -18.975), (-11.325, -18.475), (11.515, -18.475),
         (11.515, 17.195), (5.97, 17.195), (5.97, 3.52), (4.87, 3.52), (4.87, -5.855)]
STAIR_S = (1.40, 4.865, -8.70, -5.855)
STAIR_E = (8.00, 11.515, 14.75, 17.195)


def outline_with_holes() -> list[tuple[float, float]]:
    """INNER with the two stair-shaft notches (S1 at the W9/W10 inner corner, S2 at the NE inner corner)."""
    return [(-22.075, -5.855), (-22.075, -18.975), (-11.325, -18.975), (-11.325, -18.475), (11.515, -18.475),
            (11.515, 14.75), (8.00, 14.75), (8.00, 17.195), (5.97, 17.195), (5.97, 3.52), (4.87, 3.52),
            (4.87, -8.70), (1.40, -8.70), (1.40, -5.855)]


def _dirs(i: int):
    _, _, _, _, sa, sb, _ = WALLS[i]
    return sa, sb, (1 if sb > sa else -1)


def layer_range(i: int, d_in: float, d_out: float, gap: float = 0.006) -> tuple[float, float]:
    """s-range of a perimeter layer (depth d_in behind / d_out in front of the face) with clean corners."""
    sa, sb, dr = _dirs(i)
    cs, ce = CORNER_END[i - 1], CORNER_END[i]
    a = sa + dr * (d_in + gap) if cs == "convex" else sa - dr * (gap + max(d_in, 0.0))
    b = sb + dr * d_out if ce == "convex" else sb - dr * (d_out + gap)
    return (min(a, b), max(a, b))


def liner_range(i: int) -> tuple[float, float]:
    sa, sb, dr = _dirs(i)
    cs, ce = CORNER_END[i - 1], CORNER_END[i]
    a = sa + dr * (WT + 0.006) if cs == "convex" else sa - dr * 0.150
    b = sb - dr * WT if ce == "convex" else sb + dr * WT
    return (min(a, b), max(a, b))


def _box_layer(mb: MeshBuilder, axis: str, pos: float, out: int, s0: float, s1: float, d_a: float, d_b: float,
               z0: float, z1: float, mat: str) -> None:
    """d measured outward from the face (negative = into the wall)."""
    p0, p1 = pos + out * d_a, pos + out * d_b
    if axis == "u":
        mb.add_box_uv(min(p0, p1), max(p0, p1), s0, s1, z0, z1, mat)
    else:
        mb.add_box_uv(s0, s1, min(p0, p1), max(p0, p1), z0, z1, mat)


def _openings(name: str, seg_z0: float, seg_z1: float) -> list[tuple[float, float, float, float]]:
    ops = []
    for sc, pair in WINS.get(name, []):
        hw = 0.80 if pair else 0.50
        for fl, (za, zb) in WIN_Z.items():
            if za >= seg_z0 and zb <= seg_z1:
                ops.append((sc - hw, sc + hw, za, zb))
        if name != "W10" or sc < -11.4:
            za, zb = GARDEN_Z
            if za >= seg_z0 and zb <= seg_z1:
                ops.append((sc - hw, sc + hw, za, zb))
    if name == "W6":  # corridor-end window above the north exit door, exit door at 1F
        for fl in (2, 3, 4):
            za, zb = WIN_Z[fl]
            if za >= seg_z0 and zb <= seg_z1:
                ops.append((6.0, 7.0, za, zb))
        if seg_z1 > 1.15 and seg_z0 < 3.40:
            ops.append((6.0, 7.0, 1.15, 3.40))
    for a, b in PARTY_DOORS.get(name, []):
        for za, zb in ((1.15, 3.45), (4.25, 6.55)):
            if za >= seg_z0 - 0.1 and zb <= seg_z1:
                ops.append((a, b, za, zb))
    return ops


def _segments(party: bool):
    if party:
        return [(ZB, 1.065, "limestone_ashlar", "fB"), (1.065, 4.12, "plaster_warm", "f1"), (4.12, 7.165, "plaster_warm", "f2"),
                (7.165, 10.215, "brick_revive", "f3"), (10.215, ZR, "brick_revive", "f4")]
    return [(ZB, 1.065, "limestone_ashlar", "fB"), (1.065, 1.20, "limestone_ashlar", "f1"), (1.20, 4.12, "brick_revive", "f1"),
            (4.12, 7.165, "brick_revive", "f2"), (7.165, 10.215, "brick_revive", "f3"), (10.215, ZR, "brick_revive", "f4")]


def _walls(B) -> None:
    ext, trim, glass = B["ext"], B["trim"], B["glass"]
    for i, (name, axis, pos, out, sa, sb, party) in enumerate(WALLS):
        s0, s1 = layer_range(i, ET, 0.0)
        is0, is1 = liner_range(i)
        runs = [(s0, s1, party)]
        if name == "W10":
            runs = [(s0, PARTY_U - 0.0015, False), (PARTY_U + 0.0015, s1, True)]
        for r0, r1, pty in runs:
            segs = _segments(pty)
            for k, (z0, z1, mat, fk) in enumerate(segs):
                za = z0 + (0.0015 if k > 0 else 0.0)
                zb = z1 - 0.0015
                ops = _openings(name, z0, z1)
                ops = [o for o in ops if o[1] > r0 and o[0] < r1]
                add_wall_with_openings_uv(ext, B[fk], axis, pos, out, r0, r1, za, zb, ops, mat, "paint_white",
                                          wall_thick=WT, ext_thick=ET, int_s0=max(is0, r0), int_s1=min(is1, r1))
        # windows (white aluminium single/paired units, limestone sill + head)
        for sc, pair in WINS.get(name, []):
            hw = 0.80 if pair else 0.50
            for fl, (za, zb) in WIN_Z.items():
                add_revive_window_uv(trim, glass, B["f%d" % fl], axis, pos, out, sc - hw, sc + hw, za, zb, wall_thick=WT, pair=pair)
            if name != "W10" or sc < -11.4:
                add_revive_window_uv(trim, glass, B["fB"], axis, pos, out, sc - hw, sc + hw, *GARDEN_Z, wall_thick=WT, pair=pair,
                                     head="none", blind=0.80)
        if name == "W6":
            for fl in (2, 3, 4):
                add_revive_window_uv(trim, glass, B["f%d" % fl], axis, pos, out, 6.0, 7.0, *WIN_Z[fl], wall_thick=WT)
    # party doorways: jamb/head linings through the 0.32 m addition wall (+ the 0.26 m house wall on W7)
    for (u0, u1) in ((5.385, 5.955),):
        for za, zb in ((1.15, 3.45), (4.25, 6.55)):
            fk = "f1" if za < 2 else "f2"
            for v0, v1 in ((11.40, 11.425), (12.775, 12.80)):
                B[fk].add_box_uv(u0, u1, v0, v1, za + 0.006, zb - 0.006, "oak_dark")
            B[fk].add_box_uv(u0, u1, 11.40, 12.80, zb - 0.004, zb + 0.004, "oak_dark")
    for za, zb in ((1.15, 3.45), (4.25, 6.55)):
        fk = "f1" if za < 2 else "f2"
        for u0, u1 in ((-6.60, -6.575), (-5.025, -5.00)):
            B[fk].add_box_uv(u0, u1, -5.845, -5.535, za + 0.006, zb - 0.006, "oak_dark")
        B[fk].add_box_uv(-6.60, -5.00, -5.845, -5.535, zb - 0.004, zb + 0.004, "oak_dark")


def _quoin_corner(trim: MeshBuilder, Uc: float, a: int, Vc: float, b: int, legs_a, legs_b, z0: float = 0.0, z1: float = 14.14) -> None:
    """Quoined limestone corner pilaster: one L-shaped solid per course (no coplanar internal faces)."""
    n = 23
    p = (z1 - z0) / n
    for k in range(n):
        la, lb = legs_a[k % 2], legs_b[k % 2]
        pts = [(Uc + a * 0.066, Vc + b * 0.066), (Uc + a * 0.066, Vc - b * la), (Uc + a * 0.006, Vc - b * la),
               (Uc + a * 0.006, Vc + b * 0.006), (Uc - a * lb, Vc + b * 0.006), (Uc - a * lb, Vc + b * 0.066)]
        za = z0 + k * p + 0.003
        trim.add_quad_3d_thick([(u, v, za) for u, v in pts], p - 0.006, "limestone_trim")


def _perimeter(B) -> None:
    ext, trim = B["ext"], B["trim"]
    for i, (name, axis, pos, out, sa, sb, party) in enumerate(WALLS):
        # parapet (full wall thickness) + limestone coping
        s0, s1 = layer_range(i, WT, 0.0)
        _box_layer(ext, axis, pos, out, s0, s1, -WT, 0.0, ZR + 0.0015, 14.15, "brick_revive")
        c0, c1 = layer_range(i, WT + 0.085, 0.085)
        _box_layer(trim, axis, pos, out, c0, c1, -(WT + 0.085), 0.085, 14.152, 14.40, "limestone_trim")
        if party:
            continue
        # projecting limestone stringcourse over the base (omitted behind the house terrace and at the exit door)
        g0, g1 = layer_range(i, -0.012, 0.09)
        pieces = [(g0, g1)]
        if name == "W10":
            pieces = [(g0, -11.45)]
        if name == "W6":
            pieces = [(5.66, 5.90), (7.10, g1)]
        for p0, p1 in pieces:
            if p1 > p0 + 0.05:
                _box_layer(trim, axis, pos, out, p0, p1, 0.012, 0.09, 1.20, 1.35, "limestone_trim")
    # quoined corner pilasters (gsv_03/05: pavilion corners; main SE + NE corners estimated)
    _quoin_corner(trim, -22.4, -1, -5.53, +1, (0.75, 0.45), (0.45, 0.75))
    _quoin_corner(trim, -22.4, -1, -19.3, -1, (0.75, 0.45), (0.45, 0.75))
    _quoin_corner(trim, -11.0, +1, -19.3, -1, (0.494, 0.494), (0.45, 0.75))
    _quoin_corner(trim, 11.84, +1, -18.8, -1, (0.75, 0.45), (0.45, 0.75))
    _quoin_corner(trim, 11.84, +1, 17.52, +1, (0.75, 0.45), (0.45, 0.75))


def _roof(B) -> None:
    ext, trim = B["ext"], B["trim"]
    pts = [(u, v, 13.25) for u, v in INNER]
    ext.add_quad_3d_thick(pts, 0.17, "roof_flat_dark")
    zt = 13.42
    # condensing units for the apartment mini-splits on galvanised rails (aerials, estimated layout)
    for row_v in (-16.6, -14.6):
        trim.add_box_uv(-9.0, 9.0, row_v - 0.55, row_v - 0.47, zt, zt + 0.10, "galvanized")
        trim.add_box_uv(-9.0, 9.0, row_v + 0.47, row_v + 0.55, zt, zt + 0.10, "galvanized")
        for k in range(10):
            uc = -8.2 + k * 1.8
            trim.add_box_uv(uc - 0.45, uc + 0.45, row_v - 0.42, row_v + 0.42, zt + 0.11, zt + 1.00, "paint_grey")
            trim.add_cyl_uv(uc, row_v, zt + 1.005, zt + 1.04, 0.33, 0.33, "charcoal_metal", segs=18)
    for row_u in (8.6, 10.4):
        trim.add_box_uv(row_u - 0.55, row_u - 0.47, -9.0, 10.0, zt, zt + 0.10, "galvanized")
        trim.add_box_uv(row_u + 0.47, row_u + 0.55, -9.0, 10.0, zt, zt + 0.10, "galvanized")
        for k in range(10):
            vc = -8.2 + k * 1.95
            trim.add_box_uv(row_u - 0.42, row_u + 0.42, vc - 0.45, vc + 0.45, zt + 0.11, zt + 1.00, "paint_grey")
            trim.add_cyl_uv(row_u, vc, zt + 1.005, zt + 1.04, 0.33, 0.33, "charcoal_metal", segs=18)
    # roof hatch over the core stair, elevator vent, plumbing vents
    trim.add_box_uv(2.40, 3.40, -7.80, -6.80, zt, zt + 0.55, "paint_grey")
    trim.add_box_uv(2.36, 3.44, -7.84, -6.76, zt + 0.56, zt + 0.62, "galvanized")
    trim.add_box_uv(-0.60, 0.70, -7.60, -6.20, zt, zt + 0.80, "galvanized")
    for vu, vv in ((-18.0, -9.0), (-14.0, -15.5), (-4.0, -10.0), (2.0, -16.0), (6.5, -2.0), (6.5, 8.0), (-18.0, -15.0)):
        trim.add_cyl_uv(vu, vv, zt, zt + 0.45, 0.06, 0.06, "charcoal_metal", segs=10)


def _downspouts(B) -> None:
    trim = B["trim"]
    spots = [("W10", -14.70), ("W10", -11.70), ("W4", -4.5), ("W4", 5.1), ("W5", -9.0), ("W5", 4.6), ("W2", -16.0)]
    for name, sc in spots:
        _, axis, pos, out, _, _, _ = next(w for w in WALLS if w[0] == name)
        d = pos + out * 0.13
        if axis == "u":
            trim.add_cyl_uv(d, sc, 0.02, 13.05, 0.05, 0.05, "alum_dark", segs=12)
            trim.add_box_uv(min(pos + out * 0.03, pos + out * 0.24), max(pos + out * 0.03, pos + out * 0.24), sc - 0.14, sc + 0.14, 13.06, 13.34, "alum_dark")
            trim.add_box_uv(min(pos, pos + out * 0.20), max(pos, pos + out * 0.20), sc - 0.08, sc + 0.08, 13.62, 13.74, "alum_dark")
        else:
            trim.add_cyl_uv(sc, d, 0.02, 13.05, 0.05, 0.05, "alum_dark", segs=12)
            trim.add_box_uv(sc - 0.14, sc + 0.14, min(pos + out * 0.03, pos + out * 0.24), max(pos + out * 0.03, pos + out * 0.24), 13.06, 13.34, "alum_dark")
            trim.add_box_uv(sc - 0.08, sc + 0.08, min(pos, pos + out * 0.20), max(pos, pos + out * 0.20), 13.62, 13.74, "alum_dark")


def _north_exit_and_services(B) -> None:
    """Assumed north exit door of the east block (stair egress to the permit lot) + east-face meter bank."""
    trim, f1 = B["trim"], B["f1"]
    vp = 17.52
    for a, b in ((6.0, 6.06), (6.94, 7.0)):
        trim.add_box_uv(a + 0.004, b - 0.004, vp - 0.16, vp - 0.02, 1.16, 3.39, "alum_dark")
    trim.add_box_uv(6.064, 6.936, vp - 0.16, vp - 0.02, 3.30, 3.39, "alum_dark")
    trim.add_box_uv(6.07, 6.93, vp - 0.12, vp - 0.08, 1.165, 3.29, "paint_grey")  # steel door leaf
    trim.add_box_uv(6.80, 6.84, vp - 0.07, vp - 0.03, 2.10, 2.30, "stainless_brushed")
    f1.add_box_uv(6.07, 6.93, vp - 0.30, vp - 0.12, 2.05, 2.09, "stainless_brushed")  # panic bar inside
    for a, b in ((6.0, 6.025), (6.975, 7.0)):
        f1.add_box_uv(a, b, vp - WT - 0.004, vp - 0.17, 1.16, 3.39, "paint_white")
    trim.add_box_uv(5.80, 7.20, vp + 0.012, vp + 0.95, 3.62, 3.72, "alum_dark")  # canopy
    trim.add_box_uv(6.40, 6.60, vp + 0.012, vp + 0.10, 3.45, 3.58, "lamp_shade")
    # concrete stoop + steps east, painted steel rail
    trim.add_box_uv(5.70, 7.80, vp + 0.012, 18.92, 0.0, 1.135, "concrete_walk")
    for k in range(6):
        u0 = 7.80 + k * 0.30
        trim.add_box_uv(u0, u0 + 0.30, 17.62, 18.92, 0.0, 1.135 - (k + 1) * 0.19 + 0.0, "concrete_walk")
    for hv in (17.68, 18.86):
        trim.add_prism_uz([(7.80, 2.05), (9.60, 0.97), (9.60, 1.01), (7.80, 2.09)], hv - 0.02, hv + 0.02, "iron_black")
        for hu in (7.82, 9.58):
            trim.add_box_uv(hu - 0.02, hu + 0.02, hv - 0.02, hv + 0.02, 1.135 if hu < 8 else 0.02, 2.06 if hu < 8 else 0.98, "iron_black")
    trim.add_box_uv(5.72, 7.78, 18.88, 18.92, 2.07, 2.11, "iron_black")
    # meter bank / electrical service on the east alley face (gsv_02 alley glimpse; layout estimated)
    pe = 11.84
    trim.add_box_uv(pe + 0.012, pe + 0.20, 0.20, 1.80, 0.30, 1.60, "galvanized")
    for k in range(6):
        vc = 0.36 + k * 0.26
        trim.add_cyl_uv(pe + 0.22, vc, 1.10, 1.30, 0.07, 0.07, "glass_frosted", segs=12)
    trim.add_box_uv(pe + 0.012, pe + 0.14, 0.60, 1.40, 1.62, 2.40, "paint_grey")


def build_addition(B: dict[str, MeshBuilder]) -> None:
    _walls(B)
    _perimeter(B)
    _roof(B)
    _downspouts(B)
    _north_exit_and_services(B)
