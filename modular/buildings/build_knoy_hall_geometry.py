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

REV = "r04"
T_WALL = 0.40          # wall thickness, outer face on the footprint line
GLASS_SET = 0.15       # glass plane behind the outer face
PITCH = 0.9144         # strip-window pane module, 3 ft (research Round 3: pane counts / lengths)
APRON_H = 0.541        # brick apron under every strip: soldier 0.203 / 2 stretchers 0.135 / soldier 0.203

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
    "P_w": (-16.95, 11.985),      # on v7->v8 (r01 west wall point; unused since r02)
    # r02 west wall after the 2020 demolition of the west bump (cam67 timeline, research
    # Round 3).  It steps out 1.31 m at y 4.85 (research Round 3b / ANSWER 9 (b), commit
    # 10d183b6: 2018 QL2 LiDAR wall step at y 4.65-5.0, p24 CAD Stair 2S02 north face y
    # 5.0-5.3; y 6.67 was a vertex of the demolished bump).  W_s1 on v4->P_w, W_s2 on the
    # v8->v9 line.
    "W_s1": (-16.9924, 4.85),
    "W_s2": (-15.6814, 4.85),
    # r02 risers on D at the 2018 QL2 LiDAR parapet cliffs (ANSWER 9 (a), +-0.15 m): x 4.55,
    # -1.95, -8.35 = 10-pane (30 ft) steps.  B points due north of them; the 45-degree NE
    # riser lines to N1 / N3a / N4a are kept.
    "S1": (4.55, -9.078),         # on D
    "T32": (-1.95, -2.578),       # on D
    "T43": (-8.35, 3.822),        # on D
    "B21": (4.55, 4.100),
    "B32": (-1.95, 10.450),
    "B43": (-8.35, 16.8499),
    "N1": (16.859, 16.409),       # on v20->v21
    "N3a": (12.596, 24.996),      # on v18->v19
    "N4a": (8.3857, 33.5856),     # on v16->v17
    "S4a": (-8.8, -46.4617),      # on v25->v26
    "S4b": (-8.8, -16.0),
    "S4c": (-15.5042, -16.0),     # on v1->v2
    "PH_sw": (-16.9515, -3.75),   # on v3->v4
    # penthouse north wall flush with the west step (ANSWER 9 (b)/(d): PH_N at y ~4.85; cam67 /
    # cam68 show W_3_4 rising unbroken into the penthouse NW corner): PH_nw = W_s1
    "PH_nw": (-16.9924, 4.85),
    "PH_n": (-9.378, 4.85),       # on D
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


_WEST = ["v2", "v3", "v4", "W_s1", "W_s2"]   # r02: no west bumps (v27/v1 lie on v26->v2)

REGIONS = {
    1: [["v26"] + _WEST + ["WA0", "WA1"] + _vs(9, 21) + ["SEDr", "v22", "ENTr", "v23", "v24", "v25"]],
    2: [["v26"] + _WEST + _vs(9, 20) + ["N1", "B21", "S1", "v23", "v24", "v25"]],
    3: [["v26"] + _WEST + _vs(9, 18) + ["N3a", "B32", "T32", "v23", "v24", "v25"]],
    4: [["S4a", "S4b", "S4c"] + _WEST + _vs(9, 16)
        + ["N4a", "B43", "T43", "v23", "v24", "v25"]],
    5: [["PH_sw", "v4", "PH_nw", "PH_n", "PH_se"],
        ["v10", "v11", "v12", "v13", "T_ne", "T_sw"]],
}

ROOFS = [  # name, storey whose roof it is, polygon, roof key
    ("R1_NE", 1, ["B21", "N1", "v21", "v22", "v23", "S1"], 1),
    ("R2_terr", 2, ["N3a", "v19", "v20", "N1", "B21", "S1", "T32", "B32"], 2),
    ("R3_terrNE", 3, ["N4a", "v17", "v18", "N3a", "B32", "T32", "T43", "B43"], 3),
    ("R3_strip", 3, ["v26", "S4c", "S4b", "S4a"], 3),
    ("R4_south", 4, ["S4a", "S4b", "S4c", "v2", "v3", "PH_sw", "PH_se", "v23", "v24", "v25"], 4),
    ("R4_north", 4, ["W_s2", "v9", "v10", "T_sw", "T_ne", "v13", "v14", "v15", "v16", "N4a",
                     "B43", "T43", "PH_n"], 4),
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


# r02 ENT/SED L1 recess (0.50 m behind the fascia) and the W_N west entrance alcove: their
# ends split R1 so that slabs and interiors stay behind them (builder inset_polys adds the
# RECESSED_EDGES depth to its inset on those R1 edges).
RECESS_DEP = 0.50       # ENT/SED L1 recess depth
RECESS_SED_U0 = 2.85    # SED: brick pier from v21 to here, recess from here to v22
RECESS_ENT_U1 = 3.83    # ENT: recess from v22 to here, brick pier from here to the porch
P["SEDr"] = add(P["v21"], mul(unit(sub(P["v22"], P["v21"])), RECESS_SED_U0))
P["ENTr"] = add(P["v22"], mul(unit(sub(P["v23"], P["v22"])), RECESS_ENT_U1))
# W_N entrance alcove (ANSWER 9 (d): flickr_69087768, cam67): y 12.5..16.2, recessed about
# 1.2-1.5 m (mid value used), brick lintel head z 2.65-2.75, 4 leaves, no transom.
ALCOVE_Y = (12.5, 16.2)
ALCOVE_DEP = 1.35
ALCOVE_HEAD_Z = 2.70


def _on_wn(y):
    a, b = P["W_s2"], P["v9"]
    return add(a, mul(sub(b, a), (y - a[1]) / (b[1] - a[1])))


P["WA0"] = _on_wn(ALCOVE_Y[0])
P["WA1"] = _on_wn(ALCOVE_Y[1])
RECESSED_EDGES = {("SEDr", "v22"): RECESS_DEP, ("v22", "ENTr"): RECESS_DEP,
                  ("WA0", "WA1"): ALCOVE_DEP}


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
    "W_3_4": ("v3", "v4"), "W_4_s1": ("v4", "W_s1"), "W_STEP": ("W_s1", "W_s2"),
    "W_N": ("W_s2", "v9"), "NW_9_10": ("v9", "v10"), "NW_13_14": ("v13", "v14"),
    "TW_10_11": ("v10", "v11"), "TW_11_12": ("v11", "v12"), "TW_12_13": ("v12", "v13"),
    "S": ("v25", "v26"), "W3": ("v26", "v2"), "JOG_2_3": ("v2", "v3"),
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


def strip(face, k, u0, u1, n=None, sill=1.20, head=2.30, **kw):
    """Strip window at storey k: glass FFL+sill..FFL+head with n panes (default: the PITCH
    module).  r02 default heights FFL+1.20..2.30 (research Round 3), apron below."""
    if n is None:
        n = max(1, int(round((u1 - u0) / PITCH)))
    return _opening(face, k, u0, u1, FFL[k] + sill, FFL[k] + head, n, "strip", **kw)


def centred(face, k, panes, pane_w=PITCH, **kw):
    L = face_len(face)
    w = panes * pane_w
    return strip(face, k, (L - w) / 2.0, (L + w) / 2.0, panes, **kw)


RAMP_Y = -10.6          # approach ramp axis (ramp walls at y -12.6 and -8.6)
# r02 porch (research Round 3 with the p38 projective reading, about +-0.2 m): the porch
# opening on ENT runs from u 5.73 (below the 'TE' of TECHNOLOGY) to the v23 corner, with no
# pier there.  Its back is a storefront at depth 2.80 that ends on a diagonal brick wall
# continuing the CH_A line beyond v23 to DIAG_END (u 11.04, depth 2.78 on ENT).  The ENT/SED
# L1 strip sits in a 0.50 m recess under the fascia (fascia bottom z 3.38).
PORCH_U0 = 5.73
STORE_DEP = 2.80        # storefront plane, depth behind the ENT face
DIAG_END = (7.30, -12.25)
FASCIA_Z = (3.38, 6.27)  # fascia band over porch and recess: bottom z, coping top z


def ramp_u():
    """u on ENT where the ramp axis meets the face (walk and vestibule centre)."""
    A, B = P["v22"], P["v23"]
    return (RAMP_Y - A[1]) / (B[1] - A[1]) * length(sub(B, A))


def porch_u():
    """(u0, u1) of the porch opening on ENT: PORCH_U0 to the v23 corner (no pier)."""
    return PORCH_U0, face_len("ENT")


def openings():
    """r02 schedule: pane counts on the PITCH module from research Round 3 and Round 3b
    (dossier README sections 3 and 5); estimate=True marks positions or sizes the photos do
    not resolve."""
    o = []
    L = face_len
    for k in (1, 2, 3, 4):                       # SB_E: 24-pane strips
        o.append(strip("SB_E", k, 1.25, 23.20, 24))
    o.append(centred("CH_A", 1, 6))
    for k in (2, 3, 4):                          # chamfer: wraps from D at v23
        o.append(strip("CH_A", k, 0.0, 7.85, 8, corner_start="D"))
    for k, n in ((2, 8), (3, 18), (4, 28)):      # D: 10-pane steps, ~0.5 m jamb at the riser
        o.append(strip("D", k, L("D") - n * PITCH, L("D"), n, corner_end="CH_A"))
    # ENT/SED L1: recessed band under the fascia.  Dark glass z 2.50-3.29 (mean of three
    # photo readings, featured / p38 / hist152; research gives 2.40-3.35) with the brick
    # apron directly below.  Wall from v21 to SED u 2.85 and ENT u 3.83..5.73 stays at the
    # face (brick piers).
    o.append(_opening("SED", 1, RECESS_SED_U0, L("SED"), -0.05, FASCIA_Z[0], 1, "recess",
                      corner_end="ENT"))
    o.append(strip("SED", 1, RECESS_SED_U0, L("SED"), 16, sill=2.05, head=2.84, corner_end="ENT",
                   inset=RECESS_DEP))
    o.append(_opening("ENT", 1, 0.0, RECESS_ENT_U1, -0.05, FASCIA_Z[0], 1, "recess",
                      corner_start="SED"))
    o.append(strip("ENT", 1, 0.0, RECESS_ENT_U1, 4, sill=2.05, head=2.84, corner_start="SED",
                   inset=RECESS_DEP))
    pu0, pu1 = porch_u()
    o.append(_opening("ENT", 1, pu0, pu1, FFL[1], FASCIA_Z[0], 1, "porch"))
    o.append(_opening("J15", 1, (L("J15") - 1.8) / 2, (L("J15") + 1.8) / 2, FFL[1],
                      FFL[1] + 2.25, 2, "door", estimate=True))
    for k in (1, 2, 3):
        o.append(centred("NE16", k, 6))
    for k in (1, 2):
        o.append(centred("NE18", k, 6))
    o.append(centred("NE20", 1, 6))
    for k in (1, 2, 3, 4):
        o.append(strip("NW_9_10", k, 0.66, 4.32, 4))
    o.append(_opening("NW_13_14", 1, 1.0, 2.8, FFL[1], FFL[1] + 2.25, 2, "door",
                      estimate=True))
    o.append(strip("NW_13_14", 1, 4.25, 17.97, 15))
    for k in (2, 3, 4):
        o.append(strip("NW_13_14", k, 0.60, 17.97, 19))
    # west entrance alcove on the post-2020 wall (ANSWER 9 (d); alcove depth is an estimate)
    o.append(_opening("W_N", 1, length(sub(P["WA0"], P["W_s2"])),
                      length(sub(P["WA1"], P["W_s2"])), FFL[1], ALCOVE_HEAD_Z, 4, "entrance",
                      alcove=ALCOVE_DEP, estimate=True))
    for k in (2, 3, 4):                          # 18 panes, ~1.76 m piers at both ends
        o.append(centred("W_N", k, 18))
    o.append(_opening("S", 1, 1.4, 3.2, FFL[1], FFL[1] + 2.25, 2, "door", estimate=True))
    for k in (1, 2, 3):
        o.append(strip("S", k, 6.91, 31.60, 27))
    o.append(strip("S", 4, 6.91, 24.28, 19))
    o.append(strip("RS4S_e", 4, 1.0, 6.5, 6))
    o.append(_opening("RS4S_e", 4, 6.5, 8.3, ROOF_Z[3] + 0.2, ROOF_Z[3] + 2.3, 2, "door",
                      tan=True, estimate=True))
    o.append(strip("RS4S_e", 4, 8.3, 28.4, 22))
    o.append(strip("W3", 1, 5.8, 11.3, 6))
    o.append(_opening("W3", 1, 13.8, 15.8, FFL[1], FFL[1] + 2.40, 2, "door", estimate=True))
    o.append(strip("W3", 1, 18.2, 31.0, 14))
    o.append(strip("W3", 3, 5.6, 31.2, 28))
    # penthouse door and louver are on PH_S facing R4_south; PH_N is blank brick (ANSWER 9
    # (d): cam67 / cam68).  PH_S runs west from PH_se, so u = PH_se.x - x.
    phx = P["PH_se"][0]
    o.append(_opening("PH_S", 5, phx + 10.85, phx + 11.80, ROOF_Z[4], ROOF_Z[4] + 2.10, 1,
                      "door", tan=True))
    o.append(_opening("PH_S", 5, phx + 8.35, phx + 9.00, 20.60, 21.25, 1, "louver"))
    # tower roof door: tan 0.95 x 2.10 m on TW_sw_10, u 0.50-1.45 from T_sw; TW_ne_sw is blank
    # brick (ANSWER 10, research README section 6)
    o.append(_opening("TW_sw_10", 5, 0.50, 1.45, ROOF_Z[4], ROOF_Z[4] + 2.10, 1, "door", tan=True))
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
                        zb = -0.05  # match the plaza underside, avoid 10 cm air gap in grade renders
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


# ------------------------------------------------------------ L1 rooms (r02)
# r02 L1 room fill (r01 review: L1 sparse, no L1 doors, open L1 sight lines).  Every wall and
# door below is an ESTIMATE read from Liu (2016) dissertation Fig. 3.19(d) (Knoy 1st-floor plan,
# 4-point similarity on ring corners v26/v25/v14/v24, rms 0.15 m; walls about +-0.3-0.5 m; see
# audit/knoy_hall/second_pass/l1_fill_plan.md) and RESEARCH ANSWER 12 (core rooms, labs 106 /
# 114).  Room dividers that end on L1 strip glazing are moved (<= 0.5 m) onto the nearest mullion.
L1_T = 0.14
L1_DOOR_W = 0.90
L1_SOURCE = ("estimate: Liu 2016 Fig. 3.19(d) 1st-floor plan (rms 0.15 m, walls +-0.3-0.5 m) "
             "and RESEARCH ANSWER 12; dividers snapped to L1 mullions")
_TR = "KNOY_Ground_TracePartition_"
_DUP = "rebuilt on the same line with door gaps (r02 L1 rows)"
_LAB = "contradicts RESEARCH ANSWER 12 lab rooms 106 / 114 (first-pass generic lab grid)"
_CORE = "contradicts RESEARCH ANSWER 12 core walls (y -12.0 / -6.8 / -1.85, x -2.0) or the concourse"
L1_TRACE_DROP = {
    "00": "inside Liu's south corridor (y -42.1..-39.8)",
    "01": _DUP, "02": _DUP, "05": _DUP, "06": _DUP,
    "04": "inside the ANSWER 12 SE corridor (walls x+y = -4.2 / -7.6)",
    "17": "duplicate of trace 05 (0.1 m apart)",
    "23": "1.15 m off Liu's inner-block wall u 10.90: rebuilt at u 10.90",
    "25": "0.4-0.75 m beside trace 06 (sliver); Liu shows one wall (E2 SW wall)",
    "26": "runs through the NE-strip room labels in Liu; no Liu wall within 1.5 m",
}
for _n in ("08", "09", "11", "12", "13"):
    L1_TRACE_DROP[_n] = _LAB
for _n in ("10", "14", "15", "16"):
    L1_TRACE_DROP[_n] = _CORE


def l1_trace_drop(name):
    """Reason to drop first-pass L1 trace object `name` (None = keep)."""
    if not name.startswith(_TR):
        return None
    key = name[len(_TR):len(_TR) + 2]
    return L1_TRACE_DROP.get(key)


def uv(u, v):
    """NE-wing 45-degree frame: u = (x+y)/sqrt2, v = (y-x)/sqrt2."""
    s = 1.0 / math.sqrt(2.0)
    return ((u - v) * s, (u + v) * s)


_R1N = set(REGIONS[1][0])
L1_FACES = [f for f, (fa, fb) in FACE_LINES.items() if fa in _R1N and fb in _R1N]


def _ray_exit(p, n, reach=12.0):
    """First crossing of the ray p + t n with an L1 facade line: (t, face name, u on face)."""
    best = None
    q = add(p, mul(n, reach))
    for face in L1_FACES:
        an, bn = FACE_LINES[face]
        a, b = P[an], P[bn]
        f = sub(b, a)
        den = cross(sub(q, p), f)
        if abs(den) < 1e-12:
            continue
        t = cross(sub(a, p), f) / den
        s = cross(sub(a, p), sub(q, p)) / den
        if 0.0 < t <= 1.0 and -1e-6 <= s <= 1.0 + 1e-6 and (best is None or t < best[0]):
            best = (t, face, s * length(f))
    if best is None:
        return None
    return best[0] * reach, best[1], best[2]


def l1_snap(p, n, d, tol=0.5):
    """Shift (along d) that moves the divider from p along n onto the nearest L1 mullion of the
    strip it meets, or 0.0 if it meets brick or no mullion lies within tol."""
    hit = _ray_exit(p, n)
    if hit is None:
        return 0.0
    _, face, u = hit
    best = None
    for o in openings():
        if o["face"] != face or o["k"] != 1 or o["kind"] != "strip":
            continue
        if not (o["u0"] - 0.05 <= u <= o["u1"] + 0.05):
            continue
        pw = (o["u1"] - o["u0"]) / o["n"]
        for i in range(o["n"] + 1):
            du = o["u0"] + i * pw - u
            if abs(du) <= tol and (best is None or abs(du) < abs(best)):
                best = du
    if best is None:
        return 0.0
    a, b = FACE_LINES[face]
    fd = unit(sub(P[b], P[a]))
    c = dot(fd, d)
    return best / c if abs(c) > 0.5 else 0.0


def _row(a, b, cuts, side, depth, open_rooms=(), no_door=(), snap=True, t=L1_T, door_at=1.1,
         wall=True, close_end=False):
    """Rooms along corridor wall a->b.  cuts: distances from a of the room dividers, which run
    `depth` metres to the left (side +1) or right (side -1) of a->b (the builder clips them to
    the footprint).  One door per room in the corridor wall, centred door_at from the room's
    start; open_rooms are left open (passages), no_door rooms get a plain wall."""
    d = unit(sub(b, a))
    n = n_out(d) if side > 0 else n_in(d)
    L = length(sub(b, a))
    walls, doors, ss = [], [], []
    for i, s in enumerate(cuts):
        if snap and 0.3 < s < L - 0.3:
            s += l1_snap(add(a, mul(d, s)), n, d)
        ss.append(s)
        if i == len(cuts) - 1 and not close_end and s >= L - 1e-6:
            continue
        p = add(a, mul(d, s))
        walls.append((p, add(p, mul(n, depth)), t))
    bounds = [0.0] + [s for s in ss if 1e-6 < s < L - 1e-6] + [L]
    gaps = []
    for i in range(len(bounds) - 1):
        s0, s1 = bounds[i], bounds[i + 1]
        if i in open_rooms:
            gaps.append((s0, s1))
            continue
        if i in no_door or s1 - s0 < 1.2:
            continue
        c = s0 + door_at if s1 - s0 >= door_at + 0.45 + 0.6 else 0.5 * (s0 + s1)
        gaps.append((c - 0.5 * L1_DOOR_W, c + 0.5 * L1_DOOR_W))
        doors.append((add(a, mul(d, c)), d, L1_DOOR_W, t))
    if wall:
        s = 0.0
        for g0, g1 in gaps:
            if g0 - s > 0.05:
                walls.append((add(a, mul(d, s)), add(a, mul(d, g0)), t))
            s = g1
        if L - s > 0.05:
            walls.append((add(a, mul(d, s)), b, t))
    return walls, doors


def _run(a, b, door_s=(), t=L1_T):
    """Plain wall a->b with 0.9 m door gaps centred at distances door_s from a."""
    d = unit(sub(b, a))
    L = length(sub(b, a))
    walls, doors, s = [], [], 0.0
    for c in sorted(door_s):
        walls.append((add(a, mul(d, s)), add(a, mul(d, c - 0.5 * L1_DOOR_W)), t))
        doors.append((add(a, mul(d, c)), d, L1_DOOR_W, t))
        s = c + 0.5 * L1_DOOR_W
    walls.append((add(a, mul(d, s)), b, t))
    return walls, doors


def _uvrun(u0, v0, u1, v1, door_s=()):
    return _run(uv(u0, v0), uv(u1, v1), door_s)


def _cat(parts):
    walls, doors = [], []
    for w, d in parts:
        walls += w
        doors += d
    return walls, doors


def l1_rooms_sw():
    """West, south, lab and core rooms (Liu Fig. 3.19(d) + ANSWER 12).  Estimates."""
    out = []
    # west rooms (corridor wall x -12.25); room 3 holds the W3 door passage, the last is WC 199
    a = (-12.25, -42.45)
    ys = (-42.45, -39.80, -36.35, -33.25, -30.15, -27.05, -23.80, -20.70, -17.40, -14.40, -10.4, -6.5,
          -2.45)
    out.append(_row(a, (-12.25, -2.45), [y - a[1] for y in ys], +1, 5.5, open_rooms=(3,),
                    close_end=True))
    # SW corner room: stub and door in the south-corridor line
    out.append(([((-12.25, -42.1), (-11.91, -42.1), L1_T)], [((-11.46, -42.1), (1.0, 0.0), L1_DOOR_W, L1_T)]))
    # south rooms (corridor wall y -42.1) up to the stair C hall (x 12.85)
    a = (-11.01, -42.1)
    xs = (-11.01, -8.90, -5.75, -2.60, 0.65, 3.85, 7.0, 10.2, 12.85)
    out.append(_row(a, (12.85, -42.1), [x - a[0] for x in xs], -1, 5.0, close_end=True))
    # stair C hall west wall (hall x 12.85..16.6, y -46..-39.45; door from the south corridor)
    out.append(_run((12.85, -42.1), (12.85, -39.45), [1.35]))
    # lab block (ANSWER 12: 106 x -9.8..-3.1, y -40.0..-23.4; 114 main bay x -3.1..7.6,
    # y -32.4..-15.8 + classroom bay x -3.1..4.2, y -40.0..-32.4; doors on the south corridor)
    out.append(_run((-9.9, -40.0), (10.5, -40.0), [x + 9.9 for x in (-8.5, -4.4, -2.0, 3.1, 5.0)]))
    out.append(_run((-3.1, -40.0), (-3.1, -15.8)))
    out.append(_run((-9.9, -23.4), (-3.1, -23.4), [3.9]))
    out.append(_run((-9.9, -17.7), (-3.1, -17.7)))
    out.append(_run((-3.1, -32.4), (7.6, -32.4), [3.6, 8.9]))
    out.append(_run((4.2, -40.0), (4.2, -32.4)))
    out.append(_run((7.6, -40.0), (7.6, -15.8)))
    out.append(_run((-3.1, -15.8), (7.6, -15.8), [5.1]))
    # mid column (x 7.6..10.5) and east rooms (x 12.85..SB_E)
    a = (10.5, -40.0)
    out.append(_row(a, (10.5, -23.05), [y - a[1] for y in (-36.05, -32.95, -29.60, -26.65, -23.05)],
                    +1, 2.9, snap=False, close_end=True))
    a = (12.85, -39.45)
    out.append(_row(a, (12.85, -22.45), [y - a[1] for y in (-39.45, -36.1, -32.85, -29.5, -25.55, -22.45)],
                    -1, 4.5, close_end=True))
    # west corridor east wall (ANSWER 12: x -9.9, y -40.0..+5.2) with the lift alcove
    # (x -9.9..-9.14, y -0.42..+1.99) in front of lift 1E01
    out.append(_run((-9.9, -40.0), (-9.9, -0.42), [y + 40.0 for y in (-30.0, -21.5, -13.0, -10.6, -4.0)]))
    out.append(_run((-9.9, 1.99), (-9.9, 5.2)))
    out.append(_run((-9.9, -0.42), (-9.14, -0.42)))
    out.append(_run((-9.9, 1.99), (-9.14, 1.99)))
    # core (ANSWER 12) and the diagonal along the concourse (x + y = -4.7)
    out.append(_run((-9.9, -1.85), (-2.85, -1.85)))
    out.append(_run((-9.9, -6.8), (-2.0, -6.8)))
    out.append(_run((-9.9, -12.0), (-1.8, -12.0)))
    out.append(_run((-2.0, -12.0), (-2.0, -2.7)))
    out.append(_run((-9.9, 5.2), (-2.0, -2.7)))
    out.append(_run((-1.8, -5.8), (7.2, -14.8), [3.5, 8.0]))
    out.append(_run((0.2, -4.4), (7.2, -11.4), [4.0]))
    return _cat(out)


def l1_rooms_ne():
    """NE wing rooms in the uv frame (Liu Fig. 3.19(d)).  Corridors: E1 v -3.95..-1.8,
    E2 u 18.05..20.25, W3 v 22.85..24.8, W2 u 5.35..7.55, W1 v 13.35..15.2.  Estimates."""
    out = []
    # E1: NW wall (rebuilds trace 05) and the SE-strip rooms; room 3 is the passage to the SED door
    out.append(_uvrun(0.0, -1.8, 18.05, -1.8, [3.6, 6.9, 12.0, 15.1]))
    out.append(_row(uv(2.25, -3.95), uv(20.25, -3.95), [0.0, 9.55, 14.6, 15.8, 18.0], -1, 4.6,
                    open_rooms=(3,), close_end=True))
    # E2: SW wall (rebuilds trace 06) and the NE-strip rooms
    out.append(_uvrun(18.05, -1.8, 18.05, 22.85, [1.1, 5.1, 9.4, 13.55, 18.1, 22.15]))
    out.append(_row(uv(20.25, -3.95), uv(20.25, 22.85), [3.15, 6.35, 9.55, 12.75, 15.95, 19.1, 22.3],
                    -1, 10.75))
    # inner block (trace 23 rebuilt at u 10.90; trace 24 extended; row split v 19.25)
    out.append(_uvrun(10.90, -1.8, 10.90, 22.85))
    out.append(_uvrun(14.0, 16.3, 14.0, 22.85))
    out.append(_uvrun(7.55, 19.25, 18.05, 19.25))
    # W3: SE wall and the NW-strip rooms out to the stair A zone (Liu cross walls at v 25.6..27.8:
    # u 8.8 / 11.8 / 14.05 / 17.2 / 20.3 / 23.6 / 28.9 / 30.55; stair A x 4.28..6.82, y 39.68..44.16).
    # SE of W3 beyond E2 (u > 20.25) stays open: Liu's trajectory band drifts SE there (v 23.7 -> 22.6).
    out.append(_uvrun(7.55, 22.85, 18.05, 22.85, [1.1, 4.45, 7.55]))
    out.append(_row(uv(7.55, 24.8), uv(30.55, 24.8), [1.25, 4.25, 6.5, 9.65, 12.75, 16.05, 21.35, 23.0],
                    +1, 4.2, no_door=(0, 7), close_end=True))
    # W2 walls; west-cluster rooms off W2 (Liu room centres v 18.8 / 21.8 / 24.7 -> v 17.3 / 20.3 / 23.2)
    out.append(_uvrun(7.55, 15.4, 7.55, 22.85, [1.1, 4.95]))
    out.append(_uvrun(5.35, 15.2, 5.35, 24.8, [1.1, 3.2, 6.2, 8.8]))
    for v in (17.3, 20.3, 23.2):
        out.append(_uvrun(5.35, v, -4.5, v))
    # W1 walls
    out.append(_uvrun(0.0, 13.35, 5.35, 13.35))
    out.append(_uvrun(-2.0, 15.2, 3.23, 15.2))
    return _cat(out)


def l1_rooms():
    """(walls, doors): walls [((ax, ay), (bx, by), t)], doors [((cx, cy), unit dir, width, t)]."""
    return _cat([l1_rooms_sw(), l1_rooms_ne()])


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
    # r02 checks
    for o in ops:
        if o["kind"] == "strip":
            pw = (o["u1"] - o["u0"]) / o["n"]
            check(abs(pw - PITCH) <= 0.08, "%s k%d strip pane %.3f m on the PITCH module"
                  % (o["face"], o["k"], pw))
        check(0.0 <= o["u0"] < o["u1"] <= face_len(o["face"]) + 1e-3,
              "%s k%d %s u %.2f..%.2f within face" % (o["face"], o["k"], o["kind"], o["u0"], o["u1"]))
    spans = {}
    for o in ops:
        if o["kind"] != "recess" and not o.get("inset"):
            spans.setdefault((o["face"], o["k"]), []).append((o["u0"], o["u1"]))
    for (f, k), sp in sorted(spans.items()):
        sp.sort()
        check(all(sp[i][1] <= sp[i + 1][0] + 1e-6 for i in range(len(sp) - 1)),
              "%s k%d openings do not overlap" % (f, k))
    check(length(sub(P["PH_nw"], P["W_s1"])) < 1e-6, "PH_nw flush with the west step W_s1")
    check(P["PH_n"][0] < P["T43"][0] < P["T32"][0] < P["PH_se"][0] < P["S1"][0],
          "D order PH_n, T43, T32, PH_se, S1")
    for nm, a, b in (("W_s1", "v4", "P_w"), ("v8", "W_s2", "v9"), ("v27", "v26", "v2"),
                     ("v1", "v26", "v2"), ("S4c", "v26", "v2"), ("WA0", "W_s2", "v9"),
                     ("WA1", "W_s2", "v9")):
        t, dist = seg_param(P[nm], P[a], P[b])
        check(dist < 0.01 and 0.0 < t < 1.0, "%s on %s->%s (off %.4f m)" % (nm, a, b, dist))
    for lo, hi in (("S1", "B21"), ("T32", "B32"), ("T43", "B43")):
        check(abs(P[lo][0] - P[hi][0]) < 1e-6, "riser %s->%s runs north" % (lo, hi))
    for b_, n_ in (("B21", "N1"), ("B32", "N3a"), ("B43", "N4a")):
        dx, dy = sub(P[n_], P[b_])
        check(abs(dx - dy) < 0.01, "riser %s->%s at 45 degrees" % (b_, n_))
    check(point_in_poly(FLAG_XY, pts(REGIONS[5][1])), "flagpole inside tower")
    # r02 L1 rooms
    x, y = uv(3.0, -2.0)
    check(abs((x + y) / math.sqrt(2.0) - 3.0) < 1e-9 and abs((y - x) / math.sqrt(2.0) + 2.0) < 1e-9,
          "uv() round trip")
    walls, doors = l1_rooms()
    check(all(length(sub(b, a)) >= 0.25 for a, b, _ in walls), "L1 room walls >= 0.25 m (%d walls)" % len(walls))

    def _pd(p, a, b):
        ab = sub(b, a)
        l2 = dot(ab, ab)
        t = 0.0 if l2 < 1e-12 else max(0.0, min(1.0, dot(sub(p, a), ab) / l2))
        return length(sub(p, add(a, mul(ab, t))))
    near = [c for c, _, _, _ in doors if min(_pd(c, a, b) for a, b, _ in walls) < 0.4]
    check(not near, "L1 door centres >= 0.4 m from every wall (%d doors; near %s)"
          % (len(doors), ["%.2f,%.2f" % c for c in near]))
    check(l1_trace_drop(_TR + "05_AccessSide") is not None and l1_trace_drop(_TR + "03") is None
          and l1_trace_drop("KNOY_L2_TypicalPlan_InteriorPartitions") is None, "l1_trace_drop keys")
    bad = [f for f in L1_FACES if f.startswith(("RS", "PH_")) or f in ("TW_13_ne", "D")]
    check(not bad, "L1_FACES holds storey-1 faces only (%d faces; bad %s)" % (len(L1_FACES), bad))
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
