"""Knoy Hall second pass: pure-Python geometry (no bpy).

Ring, derived points, storey regions R1..R5, roof polygons, levels, face
opening schedule and the wall-panel generator used by
build_knoy_hall_second_pass.py.  Asset-local metres (+X east, +Y north,
origin at the manifest placement origin).

    python build_knoy_hall_geometry.py --selftest
    python build_knoy_hall_geometry.py --dump <out.json>
"""
import json
import math
import sys

REV = "r02"
T_WALL = 0.40          # wall thickness, outer face on the footprint line
GLASS_SET = 0.15       # glass plane behind the outer face

# ---------------------------------------------------------------- points
RING = [
    (-22.462, -29.385), (-15.465, -29.259), (-15.509, -14.372), (-16.863, -14.470),
    (-17.005, 2.721), (-22.010, 2.712), (-22.074, 6.648), (-21.160, 6.667),
    (-15.732, 13.524), (-15.798, 24.829), (-12.016, 28.708), (-14.637, 31.255),
    (-12.342, 33.409), (-9.818, 31.011), (5.230, 46.581), (12.042, 39.905),
    (7.200, 34.641), (13.878, 28.697), (11.398, 26.020), (18.169, 20.233),
    (15.605, 17.520), (22.463, 11.447), (9.982, -1.184), (10.098, -14.626),
    (16.609, -20.144), (16.928, -45.998), (-15.416, -46.581), (-15.454, -33.285),
    (-22.400, -33.412),
]
P = {"v%d" % i: xy for i, xy in enumerate(RING)}
P.update({
    "P_w": (-16.95, 11.985),      # on v7->v8
    "S1": (4.7, -9.228),          # on D
    "T32": (-1.75, -2.778),       # on D
    "T43": (-8.2, 3.672),         # on D
    "B21": (4.7, 4.25),
    "B32": (-1.75, 10.65),
    "B43": (-8.2, 17.0),
    "N1": (16.859, 16.409),       # on v20->v21
    "N3a": (12.596, 24.996),      # on v18->v19
    "N4a": (8.3857, 33.5856),     # on v16->v17
    "S4a": (-8.8, -46.4617),      # on v25->v26
    "S4b": (-8.8, -16.0),
    "S4c": (-15.5042, -16.0),     # on v1->v2
    "PH_sw": (-16.9515, -3.75),   # on v3->v4
    "PH_nw": (-16.9935, 4.65),    # on v4->P_w
    "PH_n": (-9.178, 4.65),       # on D
    "PH_se": (-0.778, -3.75),     # on D
    "T_ne": (-5.1879, 26.6122),
    "T_sw": (-7.4901, 24.3098),
})
D_SUM = -4.528                     # D line: x + y = D_SUM
FLAG_XY = (-6.75, 25.75)
FLAG_TOP = 28.4

# ---------------------------------------------------------------- levels
FFL = {1: 0.45, 2: 4.92, 3: 9.39, 4: 13.86, 5: 18.33}
F2F = 4.47
CEIL_H = 3.00                      # suspended ceiling above FFL
ROOF_Z = {"bump": 4.40, 1: 5.32, 2: 9.79, 3: 14.27, 4: 18.73, 5: 22.40}
PARAPET_Z = {"bump": 5.20, 1: 6.27, 2: 10.74, 3: 15.22, 4: 19.90, 5: 23.45}


def _vs(a, b):
    return ["v%d" % i for i in range(a, b + 1)]


REGIONS = {
    1: [_vs(0, 28)],
    2: [["v27", "v1", "v2", "v3", "v4", "P_w"] + _vs(8, 20)
        + ["N1", "B21", "S1", "v23", "v24", "v25", "v26"]],
    3: [["v26", "v27", "v1", "v2", "v3", "v4", "P_w"] + _vs(8, 18)
        + ["N3a", "B32", "T32", "v23", "v24", "v25"]],
    4: [["S4a", "S4b", "S4c", "v2", "v3", "v4", "P_w"] + _vs(8, 16)
        + ["N4a", "B43", "T43", "v23", "v24", "v25"]],
    5: [["PH_sw", "v4", "PH_nw", "PH_n", "PH_se"],
        ["v10", "v11", "v12", "v13", "T_ne", "T_sw"]],
}

ROOFS = [  # name, storey whose roof it is, polygon, roof key
    ("R1_SWbump", 1, ["v28", "v0", "v1", "v27"], "bump"),
    ("R1_Wbump", 1, ["v4", "v5", "v6", "v7", "P_w"], "bump"),
    ("R1_NE", 1, ["B21", "N1", "v21", "v22", "v23", "S1"], 1),
    ("R2_terr", 2, ["N3a", "v19", "v20", "N1", "B21", "S1", "T32", "B32"], 2),
    ("R3_terrNE", 3, ["N4a", "v17", "v18", "N3a", "B32", "T32", "T43", "B43"], 3),
    ("R3_strip", 3, ["v26", "v27", "v1", "S4c", "S4b", "S4a"], 3),
    ("R4_south", 4, ["S4a", "S4b", "S4c", "v2", "v3", "PH_sw", "PH_se", "v23", "v24", "v25"], 4),
    ("R4_north", 4, ["PH_nw", "P_w", "v8", "v9", "v10", "T_sw", "T_ne", "v13", "v14", "v15",
                     "v16", "N4a", "B43", "T43", "PH_n"], 4),
    ("R5_PH", 5, ["PH_sw", "v4", "PH_nw", "PH_n", "PH_se"], 5),
    ("R5_T", 5, ["v10", "v11", "v12", "v13", "T_ne", "T_sw"], 5),
]


# ---------------------------------------------------------------- 2D helpers
def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def mul(a, s):
    return (a[0] * s, a[1] * s)


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def length(a):
    return math.hypot(a[0], a[1])


def unit(a):
    l = length(a)
    return (a[0] / l, a[1] / l)


def n_in(d):
    """Inward normal of a clockwise polygon edge with unit direction d."""
    return (d[1], -d[0])


def n_out(d):
    return (-d[1], d[0])


def pts(names):
    return [P[n] for n in names]


def signed_area(poly):
    s = 0.0
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        s += x1 * y2 - x2 * y1
    return 0.5 * s


def point_in_poly(p, poly):
    x, y = p
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            xi = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if xi > x:
                inside = not inside
    return inside


def seg_param(p, a, b):
    """(t, dist) of point p relative to segment a->b."""
    d = sub(b, a)
    L2 = dot(d, d)
    t = dot(sub(p, a), d) / L2
    q = add(a, mul(d, t))
    return t, length(sub(p, q))


def on_boundary(p, polys, tol=0.02):
    for poly in polys:
        n = len(poly)
        for i in range(n):
            t, dist = seg_param(p, poly[i], poly[(i + 1) % n])
            if dist < tol and -1e-6 <= t <= 1 + 1e-6:
                return True
    return False


def line_intersect(p, d, q, e):
    """Intersection of lines p + s d and q + t e (None if parallel)."""
    den = cross(d, e)
    if abs(den) < 1e-9:
        return None
    s = cross(sub(q, p), e) / den
    return add(p, mul(d, s))


def offset_polygon(poly, offsets):
    """Offset each edge i (poly[i]->poly[i+1]) by offsets[i] metres along its
    left normal of travel direction for a clockwise polygon this is outward;
    negative values move inward.  Returns the new vertex list."""
    n = len(poly)
    lines = []
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        d = unit(sub(b, a))
        o = mul(n_out(d), offsets[i])
        lines.append((add(a, o), d))
    out = []
    for i in range(n):
        p1, d1 = lines[i - 1]
        p2, d2 = lines[i]
        x = line_intersect(p1, d1, p2, d2)
        if x is None or length(sub(x, p2)) > 5.0:
            x = p2  # collinear neighbours: keep the shifted vertex
        out.append(x)
    return out


def region_polys(k):
    return [pts(r) for r in REGIONS.get(k, [])]


def roof_polys():
    return [(name, k, pts(names), key) for name, k, names, key in ROOFS]


def roof_at(p):
    """(name, roof_z, parapet_z) of the roof polygon containing p, or None."""
    for name, k, poly, key in roof_polys():
        if point_in_poly(p, poly):
            return name, ROOF_Z[key], PARAPET_Z[key]
    return None


# ---------------------------------------------------------------- faces
FACE_LINES = {
    "SB_E": ("v24", "v25"), "CH_A": ("v23", "v24"), "D": ("PH_n", "v23"),
    "ENT": ("v22", "v23"), "SED": ("v21", "v22"),
    "NE14": ("v14", "v15"), "J15": ("v15", "v16"), "NE16": ("v16", "v17"),
    "J17": ("v17", "v18"), "NE18": ("v18", "v19"), "J19": ("v19", "v20"),
    "NE20": ("v20", "v21"),
    "W_3_4": ("v3", "v4"), "W_4_Pw": ("v4", "P_w"), "W_Pw_8": ("P_w", "v8"),
    "W_8_9": ("v8", "v9"), "NW_9_10": ("v9", "v10"), "NW_13_14": ("v13", "v14"),
    "TW_10_11": ("v10", "v11"), "TW_11_12": ("v11", "v12"), "TW_12_13": ("v12", "v13"),
    "S": ("v25", "v26"), "W3": ("v26", "v2"), "JOG_2_3": ("v2", "v3"),
    "SWB_W": ("v28", "v0"), "SWB_N": ("v0", "v1"), "SWB_S": ("v27", "v28"),
    "WB_S": ("v4", "v5"), "WB_W": ("v5", "v6"), "WB_N": ("v6", "v7"), "WB_NE": ("v7", "P_w"),
    # risers (blank brick above lower roofs)
    "RS21_a": ("N1", "B21"), "RS21_b": ("B21", "S1"),
    "RS32_a": ("N3a", "B32"), "RS32_b": ("B32", "T32"),
    "RS43_a": ("N4a", "B43"), "RS43_b": ("B43", "T43"),
    "RS4S_e": ("S4a", "S4b"), "RS4S_n": ("S4b", "S4c"),
    # penthouse and tower above the roofs
    "PH_N": ("PH_nw", "PH_n"), "PH_S": ("PH_se", "PH_sw"),
    "TW_13_ne": ("v13", "T_ne"), "TW_ne_sw": ("T_ne", "T_sw"), "TW_sw_10": ("T_sw", "v10"),
}


def face_len(name):
    a, b = FACE_LINES[name]
    return length(sub(P[b], P[a]))


def _opening(face, k, u0, u1, z0, z1, n=1, kind="strip", **kw):
    o = {"face": face, "k": k, "u0": round(u0, 4), "u1": round(u1, 4),
         "z0": round(z0, 4), "z1": round(z1, 4), "n": int(n), "kind": kind}
    o.update(kw)
    return o


def strip(face, k, u0, u1, n=None, sill=0.95, head=2.30, **kw):
    if n is None:
        n = max(1, int(round((u1 - u0) / 1.5)))
    return _opening(face, k, u0, u1, FFL[k] + sill, FFL[k] + head, n, "strip", **kw)


def centred(face, k, panes, pane_w, **kw):
    L = face_len(face)
    w = panes * pane_w
    return strip(face, k, (L - w) / 2.0, (L + w) / 2.0, panes, **kw)


RAMP_Y = -10.6          # approach ramp axis (ramp walls at y -12.6 and -8.6)
# r02 photo measurement (pixel reading of p38, 960x643; not a survey, about +-0.2 m): the
# ENT/SED corner v22 is at x 631 and the v23 corner at x 189; coping top y 275 / 165 and
# fascia bottom y 398.75 / 361.7 at v22 / v23 fix a projective map u(x) along ENT
# (vanishing point x ~1381, horizon y ~462, i.e. eye ~1.5 m above FFL 1). The dark porch
# recess ends at x 489.5 -> u 5.75, below the 'TE' of TECHNOLOGY; it runs south to a slim
# brick pier at v23 (the tree hides that pier; its width is an estimate). r01 had a 4.6 m
# opening centred on the ramp, which was too narrow.
PORCH_U0 = 5.75         # north end of the porch opening (p38 measurement above)
PORCH_PIER = 0.35       # brick pier kept at the v23 corner (estimate)


def ramp_u():
    """u on ENT where the ramp axis meets the face (walk and vestibule centre)."""
    A, B = P["v22"], P["v23"]
    return (RAMP_Y - A[1]) / (B[1] - A[1]) * length(sub(B, A))


def porch_u():
    """(u0, u1) of the porch opening on ENT: PORCH_U0 to the pier at v23."""
    return PORCH_U0, face_len("ENT") - PORCH_PIER


def openings():
    o = []
    L = face_len
    for k in (1, 2, 3, 4):                       # SB_E: four full strips
        o.append(strip("SB_E", k, 0.95, L("SB_E") - 0.95, 16))
    o.append(centred("CH_A", 1, 5, 1.2))
    for k in (2, 3, 4):                          # chamfer: wraps from D at v23
        o.append(strip("CH_A", k, 0.0, L("CH_A") - 0.95, 5, corner_start="D"))
    for k, u0 in ((2, 20.53), (3, 11.405), (4, 2.283)):
        o.append(strip("D", k, u0, L("D"), None, corner_end="CH_A"))
    # ENT/SED L1 band (r02, pixel reading of p38 with the PORCH_U0 projective map; the
    # featured and hist152 photos agree: porch end u 5.71 / ~5.75, strip end ~3.8): the strip
    # wraps the ENT/SED corner and runs on ENT from the corner to x 542.5 -> u 3.83 (brick
    # pier from there to the porch at u 5.75) and on SED to the corner. Heights from the same
    # three photos, scaled on the 2.87 m fascia: dark glass z 2.44-3.26 / 2.52-3.31 /
    # 2.54-3.31 (featured / p38 / hist152) and below it a light, vertically striped band down
    # to z 1.64 / 1.90 / 1.68 (what it is, louvres or blinds, is open: RESEARCH REQUEST 7b).
    # Means used: band z 1.74-2.50, glass z 2.50-3.29. The ENT pane count (5, SED-like
    # ~0.77 m panes) is an estimate: the mullions are not resolvable in the photos.
    o.append(strip("ENT", 1, 0.0, 3.83, 5, sill=1.29, head=2.84, corner_start="SED",
                   lower_panel=FFL[1] + 2.05))
    pu0, pu1 = porch_u()
    o.append(_opening("ENT", 1, pu0, pu1, FFL[1], 3.40, 1, "porch"))
    o.append(strip("SED", 1, 3.41, L("SED"), 20, sill=1.29, head=2.84, corner_end="ENT",
                   lower_panel=FFL[1] + 2.05))
    for k in (1, 2, 3, 4):
        o.append(centred("NE14", k, 4, 1.4))
    for k in (1, 2, 3):
        o.append(centred("NE16", k, 4, 1.4))
    for k in (1, 2):
        o.append(centred("NE18", k, 4, 1.4))
    o.append(centred("NE20", 1, 4, 1.4))
    o.append(_opening("J19", 1, (L("J19") - 1.8) / 2, (L("J19") + 1.8) / 2, FFL[1], FFL[1] + 2.25,
                      2, "door", estimate=True))
    for k in (1, 2, 3, 4):
        o.append(strip("W_3_4", k, 1.0, L("W_3_4") - 1.0, 10, estimate=True))
        o.append(strip("W_8_9", k, 1.0, L("W_8_9") - 1.0, 6, estimate=True))
        o.append(strip("NW_9_10", k, 1.0, L("NW_9_10") - 1.0, 2, estimate=True))
    for k in (2, 3, 4):
        o.append(strip("W_4_Pw", k, 0.8, L("W_4_Pw") - 0.8, None, estimate=True))
    o.append(_opening("NW_13_14", 1, 1.5, 3.3, FFL[1], FFL[1] + 2.25, 2, "door", estimate=True,
                      canopy=True))
    o.append(strip("NW_13_14", 1, 4.3, L("NW_13_14") - 1.0, None, estimate=True))
    for k in (2, 3, 4):
        o.append(strip("NW_13_14", k, 1.0, L("NW_13_14") - 1.0, 13, estimate=True))
    o.append(_opening("TW_11_12", 1, 0.9, 1.95, FFL[1], FFL[1] + 2.2, 1, "door", estimate=True))
    for k in (1, 2, 3):
        o.append(strip("S", k, 1.0, L("S") - 1.0, 20, estimate=True))
    s4a_u = length(sub(P["S4a"], P["v25"]))
    o.append(strip("S", 4, 1.0, s4a_u - 1.0, 16, estimate=True))
    o.append(strip("W3", 1, 1.0, 12.4, 8, estimate=True))
    o.append(strip("W3", 1, 18.22, 31.2, 9, estimate=True))
    for k in (2, 3):
        o.append(strip("W3", k, 1.0, 31.2, 20, estimate=True))
    o.append(_opening("SWB_N", 1, 1.0, 4.0, 0.0, 3.6, 1, "overhead", estimate=True))
    o.append(_opening("SWB_N", 1, 5.2, 6.15, FFL[1], FFL[1] + 2.2, 1, "door", estimate=True,
                      stoop=True))
    o.append(_opening("WB_W", 1, 1.5, 2.45, FFL[1], FFL[1] + 2.2, 1, "door", estimate=True,
                      stoop=True))
    return o


# ---------------------------------------------------------------- panels
def _poly_vertex_names(k):
    s = set()
    for r in REGIONS.get(k, []):
        s.update(r)
    return s


def _riser_dir(vname, k_up, d):
    """Direction of the R(k_up) edge at vertex vname that is not collinear
    with d (the riser leaving the wall line), or None."""
    for r in REGIONS.get(k_up, []):
        if vname not in r:
            continue
        i = r.index(vname)
        for j in (i - 1, (i + 1) % len(r)):
            e = unit(sub(P[r[j]], P[vname]))
            if abs(cross(e, d)) > 0.05:
                return e
    return None


def _match_face(p, q):
    for name, (a, b) in FACE_LINES.items():
        A, B = P[a], P[b]
        L = length(sub(B, A))
        tp, dp = seg_param(p, A, B)
        tq, dq = seg_param(q, A, B)
        if dp < 0.03 and dq < 0.03 and -0.002 <= tp <= 1.002 and -0.002 <= tq <= 1.002 and tq > tp:
            return name, tp * L, tq * L
    return None, None, None


def panels():
    out = []
    for k in (1, 2, 3, 4, 5):
        up = region_polys(k + 1)
        dn = region_polys(k - 1)
        up_names = _poly_vertex_names(k + 1)
        dn_names = _poly_vertex_names(k - 1)
        for pi, rnames in enumerate(REGIONS[k]):
            n = len(rnames)
            for i in range(n):
                an, bn = rnames[i], rnames[(i + 1) % n]
                A, B = P[an], P[bn]
                d = unit(sub(B, A))
                prev_d = unit(sub(A, P[rnames[i - 1]]))
                next_d = unit(sub(P[rnames[(i + 2) % n]], B))
                # split points strictly inside the edge
                splits = []
                for vn in (up_names | dn_names):
                    if vn in (an, bn):
                        continue
                    t, dist = seg_param(P[vn], A, B)
                    if dist < 0.02 and 1e-4 < t < 1 - 1e-4:
                        splits.append((t, vn))
                splits.sort()
                chain = [(0.0, an)] + splits + [(1.0, bn)]
                for j in range(len(chain) - 1):
                    (t0, n0), (t1, n1) = chain[j], chain[j + 1]
                    p, q = P[n0], P[n1]
                    if length(sub(q, p)) < 0.01:
                        continue
                    mid = mul(add(p, q), 0.5)
                    above = bool(up) and on_boundary(mid, up)
                    below = k == 1 or (bool(dn) and on_boundary(mid, dn))
                    # bottom
                    if k == 1:
                        zb = -0.15
                    elif below:
                        zb = FFL[k]
                    else:
                        r = roof_at(add(mid, mul(n_out(d), 0.3)))
                        zb = min(FFL[k], r[1] - 0.25) if r else FFL[k]
                    # top
                    rin = roof_at(add(mid, mul(n_in(d), 0.3)))
                    if above:
                        zt = FFL[k + 1]
                    else:
                        zt = rin[2] if rin else FFL[k] + F2F
                    roof_line = None if above else (rin[1] if rin else None)
                    # inner end points
                    ends = []
                    for (tt, vn, pt, adj_d, is_start) in ((t0, n0, p, prev_d, True),
                                                          (t1, n1, q, next_d, False)):
                        inner_line_p = add(pt, mul(n_in(d), T_WALL))
                        if tt in (0.0, 1.0):
                            if abs(cross(d, adj_d)) < 1e-3:
                                ends.append(inner_line_p)
                            else:
                                x = line_intersect(add(pt, mul(n_in(adj_d), T_WALL)), adj_d,
                                                   inner_line_p, d)
                                ends.append(x if x and length(sub(x, inner_line_p)) < 3.0
                                            else inner_line_p)
                        else:
                            rd = _riser_dir(vn, k + 1, d) if vn in up_names else None
                            x = line_intersect(pt, rd, inner_line_p, d) if rd else None
                            ends.append(x if x and length(sub(x, inner_line_p)) < 3.0
                                        else inner_line_p)
                    face, fu0, fu1 = _match_face(p, q)
                    out.append({
                        "k": k, "poly": pi, "edge": "%s-%s" % (an, bn), "from": n0, "to": n1,
                        "p": p, "q": q, "pi": ends[0], "qi": ends[1], "d": d,
                        "zb": round(zb, 4), "zt": round(zt, 4), "above": above, "below": below,
                        "roof_line": roof_line, "face": face, "u0": fu0, "u1": fu1,
                    })
    return out


def holes_for_panel(pan, ops):
    """Openings clipped to a panel, in face u and z.  Each hole gets
    clip_start / clip_end when it touches a panel end."""
    res = []
    if pan["face"] is None:
        return res
    for o in ops:
        if o["face"] != pan["face"]:
            continue
        if o["z1"] <= pan["zb"] + 1e-6 or o["z0"] >= pan["zt"] - 1e-6:
            continue
        u0 = max(o["u0"], pan["u0"])
        u1 = min(o["u1"], pan["u1"])
        if u1 - u0 < 0.05:
            continue
        h = dict(o)
        h["u0"], h["u1"] = u0, u1
        h["z0"] = max(o["z0"], pan["zb"])
        h["z1"] = min(o["z1"], pan["zt"])
        h["clip_start"] = u0 <= pan["u0"] + 1e-4
        h["clip_end"] = u1 >= pan["u1"] - 1e-4
        res.append(h)
    return res


def roof_slab_polygon(name):
    """Roof polygon offset: edges under a riser +0.2 (outward, under the
    upper wall); edges on the storey's own wall line -0.2 (inside it)."""
    for nm, k, names, key in ROOFS:
        if nm != name:
            continue
        poly = pts(names)
        offs = []
        for i in range(len(poly)):
            mid = mul(add(poly[i], poly[(i + 1) % len(poly)]), 0.5)
            if on_boundary(mid, region_polys(k + 1)):
                offs.append(0.2)
            else:
                offs.append(-0.2)
        return offset_polygon(poly, offs)
    raise KeyError(name)


# ---------------------------------------------------------------- checks
def selftest():
    ok = True

    def check(cond, msg):
        nonlocal ok
        print(("PASS " if cond else "FAIL ") + msg)
        ok = ok and cond

    for k, rs in REGIONS.items():
        for r in rs:
            check(signed_area(pts(r)) < 0, "R%d polygon clockwise (area %.1f)" % (k, -signed_area(pts(r))))
    for nm, k, names, key in ROOFS:
        check(signed_area(pts(names)) < 0, "roof %s clockwise" % nm)
    a1 = -signed_area(pts(REGIONS[1][0]))
    aroof = sum(-signed_area(pts(n)) for _, _, n, _ in ROOFS)
    check(abs(a1 - aroof) < 0.5, "roof polygons tile R1: %.2f vs %.2f" % (aroof, a1))
    for k in (1, 2, 3, 4):
        ak = sum(-signed_area(p) for p in region_polys(k))
        ak1 = sum(-signed_area(p) for p in region_polys(k + 1))
        ar = sum(-signed_area(pts(n)) for _, kk, n, _ in ROOFS if kk == k)
        check(abs((ak - ak1) - ar) < 0.5, "storey %d roofs = R%d - R%d: %.2f vs %.2f" % (k, k, k + 1, ar, ak - ak1))
    for nm in ("S1", "T32", "T43", "PH_n", "PH_se"):
        check(abs(sum(P[nm]) - D_SUM) < 0.01, "%s on D" % nm)
    pans = panels()
    ops = openings()
    check(all(p["zt"] > p["zb"] + 0.3 for p in pans), "all panels have height (%d panels)" % len(pans))
    nof = [p["edge"] for p in pans if p["face"] is None]
    check(not nof, "every panel matched to a face (%s)" % ",".join(nof))
    used = set()
    for pan in pans:
        for h in holes_for_panel(pan, ops):
            used.add((h["face"], h["k"], h["u0"] if not h["clip_start"] else -1))
    faces_with_ops = {(o["face"], o["k"]) for o in ops}
    placed = {(f, k) for f, k, _ in used}
    miss = sorted(faces_with_ops - placed)
    check(not miss, "every opening lands in a panel (%s)" % miss)
    check(point_in_poly(FLAG_XY, pts(REGIONS[5][1])), "flagpole inside tower")
    return ok


def dump(path):
    pans = panels()
    data = {
        "revision": REV, "frame": "asset-local metres, +X east, +Y north",
        "levels_ffl_m": FFL, "roof_z_m": {str(k): v for k, v in ROOF_Z.items()},
        "parapet_top_m": {str(k): v for k, v in PARAPET_Z.items()},
        "source": "Indiana 2018 QL2 LiDAR raw-point roof percentiles per zone (see reference_index.json lidar_2018_ql2); floor-to-floor 4.47 m Gateway 2018 p24",
        "points": {k: [round(v[0], 4), round(v[1], 4)] for k, v in P.items()},
        "regions": {str(k): v for k, v in REGIONS.items()},
        "roofs": [{"name": n, "storey": k, "polygon": names, "roof_z": ROOF_Z[key],
                   "parapet_top": PARAPET_Z[key],
                   "area_m2": round(-signed_area(pts(names)), 2)} for n, k, names, key in ROOFS],
        "faces": {n: {"line": list(v), "length_m": round(face_len(n), 3)} for n, v in FACE_LINES.items()},
        "openings": openings(),
        "panel_count": len(pans),
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    print("wrote", path)


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(0 if selftest() else 1)
    if "--dump" in sys.argv:
        dump(sys.argv[sys.argv.index("--dump") + 1])
