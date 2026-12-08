# ======================================================================== r03 interior: Gatewood (shared constants/helpers)
# Gatewood levels: floor 1 at 0.15 (double height to the 7.3 slab soffit; small rooms get a 4.0 drop ceiling),
# floor 2 at 7.9 (soffit 7.3), floor 3 at 12.9 (soffit 11.75; r04: I22 puts Gatewood F3 1.118 m above bar F3 11.85,
# held 0.35 under the row-3 sills at 13.25); ceilings 15.45 (W block, east wing), 19.4 / 17.5
# (courtyard block under the hip / light well), 11.9 under the atrium roof. Plates are inset on exterior faces and
# reach the party line where the neighbour owns the wall slot. Room names/numbers: Purdue room lists and photos;
# positions are estimates (interior_layout.md).
GW_LV = [(0.15, None), (7.9, 7.3), (12.9, 11.75)]
W_F1 = [(-28.44, 2.85), (-25.87, 2.85), (-25.87, 4.15), (-20.91, 4.15), (-20.91, 2.85), (-4.11, 2.85),
        (-4.11, 13.95), (-18.335, 13.95), (-30.87, 26.485), (-40.18, 17.175)]
W_UP = [(-28.44, 2.85), (-4.11, 2.85), (-4.11, 13.95), (-18.335, 13.95), (-30.87, 26.485), (-40.18, 17.175)]
G3P = [(0, 0.68), (0.68, 0), (33.85, 0), (33.85, 18.75), (21.75, 18.75), (21.75, 17.255), (13.65, 17.255),
       (13.65, 18.75), (0, 18.75)]
LOW = [(0, 5.5), (-3.76, 5.5), (-3.76, 14.30), (-16.53, 14.30), (6.825, 37.655), (5.03, 39.45), (26.8, 39.45),
       (26.8, 19.55), (0, 19.55)]
VOID_A = [(-11.7, 18.6), (-1.2, 18.6), (-1.2, 23.4), (-6.9, 23.4)]
# void B (2025 floor-2 plan p14 + atrium photo): legs along the floor-2 corridor (v 27.43) and the void-edge
# corridor (u 9.2), far edge on GF a = 32.1 in front of the clock landing, closed by the courtyard-block face (b = 0)
VOID_B = [(-3.4, 27.43), (9.2, 27.43), (9.2, 32.31), (5.34, 36.17)]
EAST = [(26.8, 39.8), (26.8, 53.99), (9.365, 53.99), (6.04, 50.665), (2.86, 53.845), (-0.32, 50.665),
        (-3.5, 53.845), (-6.4325, 50.9125), (4.68, 39.8)]
LOBBY = [(6.04, 50.665), (9.22, 53.845), (6.955, 56.11), (3.775, 52.93)]
W_ST = (-13.0, 9.0, -9.7, 18.4)     # W block switch-back stair (GF frame)
G3_ST = (0.25, 4.2, 3.55, 13.4)     # courtyard-block stair (GF frame)
E_ST = (23.35, 44.5, 26.3, 53.5)    # east wing stair (BAR frame); r04: west edge 23.0 -> 23.35 (enclosure wall EW)
EW, ES = 23.2, 42.98   # r04: east stair enclosure walls on the facade piers (u 22.98-24.16 NE face, v 42.36-43.59 E face)


def xy(F, ab):
    return F.pts(ab) if F is not None else [tuple(p) for p in ab]


def uvp(ab):
    """BAR-frame (u, v) list -> xy list."""
    return [tuple(uv(u, v)) for u, v in ab]


def gfp(ab):
    return GF.pts(ab)


def ok_xy(p, poly, excl=()):
    return pip(p, poly) and not any(pip(p, e) for e in excl)


def fits(F, a0, b0, a1, b1, poly, excl=(), m=0.4):
    """True when the rectangle (grown by m) lies inside poly (xy) and outside every excluded polygon."""
    pts = [tuple(F.p(a, b))[:2] for a in (a0 - m, (a0 + a1) / 2, a1 + m) for b in (b0 - m, (b0 + b1) / 2, b1 + m)]
    return all(ok_xy(p, poly, excl) for p in pts)


def grid_fill(mb, F, a0, b0, a1, b1, z, poly, kind="bench", excl=(), sa=3.8, sb=2.8):
    """Furniture grid on frame F, keeping only items that fit inside poly and outside excl (xy polygons)."""
    na, nb = max(1, int((a1 - a0) / sa)), max(1, int((b1 - b0) / sb))
    for i in range(na):
        for j in range(nb):
            ca, cb = a0 + (a1 - a0) * (i + 0.5) / na, b0 + (b1 - b0) * (j + 0.5) / nb
            if kind == "bench" and fits(F, ca - 1.4, cb - 0.45, ca + 1.4, cb + 0.45, poly, excl, 0.7):
                bench(mb, F, ca - 1.4, cb - 0.45, 2.8, 0.9, z)
            elif kind == "machine" and fits(F, ca - 0.9, cb - 0.6, ca + 0.9, cb + 0.6, poly, excl, 0.8):
                if (i + j) % 3 == 2:
                    bench(mb, F, ca - 1.2, cb - 0.45, 2.4, 0.9, z)
                else:
                    machine(mb, F, ca - 0.9, cb - 0.6, 1.8, 1.2, z, h=1.8)
            elif kind == "desk" and fits(F, ca - 1.5, cb - 0.8, ca + 1.5, cb + 0.8, poly, excl, 0.5):
                for s in (-0.75, 0.75):   # four-desk pod with low screens
                    table(mb, F, ca + s - 0.7, cb - 0.75, 1.4, 0.7, z)
                    table(mb, F, ca + s - 0.7, cb + 0.05, 1.4, 0.7, z)
                    chair(mb, F, ca + s, cb - 1.05, z, face="+b")
                    chair(mb, F, ca + s, cb + 1.05, z, face="-b")
                F.box(mb, "furn_dark", ca - 1.45, cb - 0.02, ca + 1.45, cb + 0.02, z + 0.74, z + 1.2)
            elif kind == "study" and fits(F, ca - 0.9, cb - 0.9, ca + 0.9, cb + 0.9, poly, excl, 0.4):
                table(mb, F, ca - 0.6, cb - 0.6, 1.2, 1.2, z)
                for (da, db, f) in ((0, -0.85, "+b"), (0, 0.85, "-b"), (-0.85, 0, "+a"), (0.85, 0, "-a")):
                    chair(mb, F, ca + da, cb + db, z, face=f)
            elif kind == "lounge" and fits(F, ca - 1.2, cb - 1.2, ca + 1.2, cb + 1.2, poly, excl, 0.4):
                sofa(mb, F, ca - 1.0, cb - 1.2, 2.0, 0.8, z, back="-b")
                sofa(mb, F, ca - 1.0, cb + 0.4, 2.0, 0.8, z, back="+b")
                F.box(mb, "wood", ca - 0.5, cb - 0.3, ca + 0.5, cb + 0.3, z, z + 0.4)


def plights(mb, F, a0, b0, a1, b1, z, poly, excl=(), sa=2.4, sb=2.4):
    """Ceiling panels on a grid, kept only where the panel lies inside poly / outside excl."""
    na, nb = max(1, int((a1 - a0) / sa)), max(1, int((b1 - b0) / sb))
    for i in range(na):
        for j in range(nb):
            ca, cb = a0 + (a1 - a0) * (i + 0.5) / na, b0 + (b1 - b0) * (j + 0.5) / nb
            if fits(F, ca - 0.3, cb - 0.6, ca + 0.3, cb + 0.6, poly, excl, 0.2):
                F.box(mb, "int_light", ca - 0.3, cb - 0.6, ca + 0.3, cb + 0.6, z - 0.025, z - 0.002, skip=("top",))


def row(mb, F, rooms, b0, b1, z0, z1, cw, win, front="-a", dc=None, ceil=None, ends=(False, False)):
    """Room row between b0 and b1 along a: rooms = [(a0, a1, kind)], cross walls at each a0 (after the first;
    ends adds the outer end walls), corridor wall on line b = cw with a door per room (dc: door offset from a0) and
    a cased opening for 'open' rooms, fill + lights, optional drop ceiling height for the row."""
    doors, holes = [], []
    for (a0, a1, kind) in rooms:
        if kind == "open":
            holes.append((a0 + 0.15, a1 - 0.15, z0, min(z1, z0 + 3.2)))
            lights(mb, F, a0 + 0.4, min(b0, b1) + 0.4, a1 - 0.4, max(b0, b1) - 0.4, ceil if ceil else z1)
            continue
        if kind == "void":
            continue
        doors.append(a0 + (dc if dc else (1.0 if a1 - a0 > 2.6 else (a1 - a0) / 2)))
        if kind != "none":
            room_fill(mb, F, kind, a0 + 0.075, min(b0, b1), a1 - 0.075, max(b0, b1), z0, win, front=front)
        zl = ceil if ceil else z1
        lights(mb, F, a0 + 0.4, min(b0, b1) + 0.4, a1 - 0.4, max(b0, b1) - 0.4, zl)
        if ceil:
            F.box(mb, "int_white", a0, min(b0, b1), a1, max(b0, b1), ceil, ceil + 0.05, fm={"bottom": "ceil_bar"})
    pwall(mb, F, rooms[0][0], cw, rooms[-1][1], cw, z0, z1, holes=holes, doors=doors)
    for (a0, a1, kind) in rooms[1:]:
        wall(mb, F, a0, b0, a0, b1, z0, z1)
    for flag, a in zip(ends, (rooms[0][0], rooms[-1][1])):
        if flag:
            wall(mb, F, a, b0, a, b1, z0, z1)


def piers(P0, P1, fam, F):
    """Frame-a coordinates of the pier midpoints between the window centres of facade P0 -> P1 (bays())."""
    A, B = Vector(P0), Vector(P1)
    t = (B - A).normalized()
    cen = [A + t * c for c in bays((B - A).length, fam)[0]]
    a = sorted((p - F.o).dot(F.ax) for p in cen)
    return [(x + y) / 2 for x, y in zip(a, a[1:])]


def snap(x, mids, tol=1.8):
    m = min(mids, key=lambda q: abs(q - x)) if mids else x
    return m if abs(m - x) <= tol else x


def iwall(mb, F, a0, b0, a1, b1, z0, z1, pitch=3.4, ww=2.6, doors=(), sill=0.9, head=3.1, mat="int_wall"):
    """Corridor wall with a run of dark-framed interior windows on 'pitch' (doors take precedence)."""
    along_a = abs(a1 - a0) >= abs(b1 - b0)
    s0, s1 = sorted((a0, a1)) if along_a else sorted((b0, b1))
    wins = []
    n = int((s1 - s0) / pitch)
    for k in range(n):
        c = s0 + (s1 - s0 - n * pitch) / 2 + pitch * (k + 0.5)
        if all(abs(c - d) > ww / 2 + 0.7 for d in doors):
            wins.append((c, ww, z0 + sill, z0 + head))
    wall(mb, F, a0, b0, a1, b1, z0, z1, doors=doors, mat=mat, wins=wins)


def party_runs(mb, p0, p1, z0, zmax, m_out="int_wall_gw", m_in="int_wall", only=None, cased=(), clip=None):
    """Party wall in the hidden runs of the exterior edge p0 -> p1 (ccw, so 'out' points at the neighbour):
    z0 .. min(cov, zmax); only = covering height to accept (e.g. 13.3 for the atrium); clip = (smin, smax)."""
    A, t, out, L = _edge(p0, p1)
    for (s0, s1, cov) in runs(A, t, out, L):
        if cov <= 0.0 or (only is not None and abs(cov - only) > 0.05):
            continue
        if clip:
            s0, s1 = max(s0, clip[0]), min(s1, clip[1])
            if s1 - s0 < 0.05:
                continue
        zt = min(cov, zmax)
        if zt - z0 < 0.05:
            continue
        cs = [c for c in cased if c[0] >= s0 + 0.05 and c[1] <= s1 - 0.05 and c[3] <= zt]
        party(mb, A, t, out, s0, s1, z0, zt, m_out, m_in, (), cs)


ROMAN = ("XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI")


def _face(mb, mat, pts, n3):
    """Planar polygon whose normal is turned to face n3."""
    nrm = (pts[1] - pts[0]).cross(pts[2] - pts[0])
    mb.poly(mat, pts if nrm.dot(n3) >= 0 else pts[::-1])


def clock(mb, c_xy, n_xy, z0=7.9):
    """Heavilon Hall tower clock as shown in the Gatewood atrium (Purdue atrium photo purdue_gatewood_atrium.jpg;
    'Clock' symbol at the apex of the 2025 floor-2 plan): a square dark tower frame on the floor-2 apex landing,
    white dial with black Roman numerals facing down the atrium (n_xy), glass mechanism case under the dial at rail
    height, and a small glass pendulum box hung below the floor-2 slab. Sizes are estimates from the photo."""
    n = Vector(n_xy[:2]).normalized()
    w = Vector((-n.y, n.x))                       # the viewer's right when facing the dial
    n3, up = Vector((n.x, n.y, 0.0)), Vector((0.0, 0.0, 1.0))
    w3 = Vector((w.x, w.y, 0.0))
    CF = Fr(Vector(c_xy[:2]), w, n)              # a across the dial, b toward the viewer
    CF.box(mb, "furn_dark", -0.85, -0.55, 0.85, 0.45, z0, z0 + 0.3)              # plinth
    CF.box(mb, "glass", -0.7, -0.4, 0.7, 0.3, z0 + 0.3, z0 + 1.05)               # mechanism case
    for a in (-0.72, 0.68):
        for b in (-0.42, 0.28):
            CF.box(mb, "furn_dark", a, b, a + 0.04, b + 0.04, z0 + 0.3, z0 + 1.05)
    CF.box(mb, "furn_dark", -0.85, -0.55, 0.85, 0.45, z0 + 1.05, z0 + 1.15)
    CF.box(mb, "furn_dark", -1.05, -0.45, 1.05, 0.25, z0 + 1.15, z0 + 3.25)      # dial housing (2.1 m square)
    CF.box(mb, "wood", -1.12, -0.52, 1.12, 0.32, z0 + 3.25, z0 + 3.4)            # cornice
    apex = Vector((*CF.p(0.0, -0.1), z0 + 3.85))
    cap = [Vector((*CF.p(a, b), z0 + 3.4)) for a, b in ((-1.12, -0.52), (1.12, -0.52), (1.12, 0.32), (-1.12, 0.32))]
    for k in range(4):
        p, q = cap[k], cap[(k + 1) % 4]
        mid = (p + q) / 2
        _face(mb, "furn_dark", [p, q, apex], Vector((mid.x - apex.x, mid.y - apex.y, 0.0)))
    zc, r = z0 + 2.15, 0.9
    C = Vector((*CF.p(0.0, 0.262), zc))
    m = 32
    ring = [C + w3 * (r * math.cos(2 * math.pi * k / m)) + up * (r * math.sin(2 * math.pi * k / m)) for k in range(m)]
    _face(mb, "clock_face", ring, n3)
    for k in range(m):                            # bronze bezel ring
        a, b = ring[k], ring[(k + 1) % m]
        _face(mb, "bronze", [a, b, C + (b - C) * 1.1 + n3 * 0.004, C + (a - C) * 1.1 + n3 * 0.004], n3)
    h = math.atan2(w.y, w.x)
    for k, body in enumerate(ROMAN):              # numerals upright round the dial (FONT objects, see main)
        phi = math.radians(30 * k)
        P = C + w3 * (0.7 * math.sin(phi)) + up * (0.7 * math.cos(phi)) + n3 * 0.018
        TEXTS.append(("Clock_Numeral_%02d" % k, body, 0.15, (P.x, P.y, P.z - 0.055), h, "metal_dark"))
    for phi, L, wd in ((math.radians(300), 0.42, 0.05), (math.radians(60), 0.66, 0.035)):   # hands at 10:10
        d = w3 * math.sin(phi) + up * math.cos(phi)
        s = w3 * math.cos(phi) - up * math.sin(phi)
        b0 = C + n3 * 0.03 - d * 0.1
        _face(mb, "metal_dark", [b0 - s * wd, b0 + d * (L + 0.1) - s * wd * 0.4, b0 + d * (L + 0.1) + s * wd * 0.4,
                                 b0 + s * wd], n3)
    CF.box(mb, "metal_dark", -0.04, 0.262, 0.04, 0.3, zc - 0.04, zc + 0.04)        # centre boss
    # pendulum box below the floor-2 slab (soffit 7.3)
    CF.box(mb, "furn_dark", -0.33, -0.28, 0.33, 0.28, z0 - 2.5, z0 - 2.4)
    CF.box(mb, "glass", -0.3, -0.25, 0.3, 0.25, z0 - 2.4, z0 - 0.6)
    for a in (-0.32, 0.28):
        for b in (-0.27, 0.23):
            CF.box(mb, "furn_dark", a, b, a + 0.04, b + 0.04, z0 - 2.4, z0 - 0.6)
    CF.box(mb, "bronze", -0.015, -0.015, 0.015, 0.015, z0 - 2.0, z0 - 0.6)          # rod
    CF.box(mb, "bronze", -0.14, -0.03, 0.14, 0.03, z0 - 2.15, z0 - 1.87)            # bob
