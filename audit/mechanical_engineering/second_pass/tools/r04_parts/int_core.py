# ======================================================================== r03 interior: core helpers
# Levels, layouts and their evidence: research/second_pass/buildings/mechanical_engineering/interior_layout.md
import mathutils.geometry as MG

SQ2 = math.sqrt(2.0)


class Fr:
    """Local plan frame: p(a, b) = o + ax * a + ay * b (metres). box() normalises min/max, skips degenerate boxes."""

    def __init__(self, o, ax, ay):
        self.o, self.ax, self.ay = Vector(o), Vector(ax).normalized(), Vector(ay).normalized()

    def p(self, a, b):
        return self.o + self.ax * a + self.ay * b

    def pts(self, ab):
        return [tuple(self.p(a, b)) for a, b in ab]

    def box(self, mb, mat, a0, b0, a1, b1, z0, z1, fm=None, skip=()):
        a0, a1 = sorted((a0, a1))
        b0, b1 = sorted((b0, b1))
        z0, z1 = sorted((z0, z1))
        if a1 - a0 < 1e-3 or b1 - b0 < 1e-3 or z1 - z0 < 1e-3:
            return
        mb.box(mat, self.p(a0, b0), self.ax, self.ay, a1 - a0, b1 - b0, z0, z1, skip=skip, fm=fm)


BAR = Fr(uv(0, 0), U2, V2)                                    # a = u, b = v (1932/1929/1942 and the low connector)
GF = Fr(uv(-17.36, 13.47), (U2 + V2) / SQ2, (V2 - U2) / SQ2)  # courtyard block: a along the NE face, b to the SW


def slab(mb, outer, holes, z, th, top, bot=None, side=None):
    """Floor plate / ceiling / roof deck on an arbitrary polygon (xy) with holes: top face at z, optional
    downward face at z - th and optional edge faces."""
    rings = [[Vector((p[0], p[1], 0.0)) for p in r] for r in [outer] + list(holes)]
    allp = [p for r in rings for p in r]
    for tri in MG.tessellate_polygon(rings):
        a, b, c = (allp[i] for i in tri)
        if (b - a).cross(c - a).z < 0:
            b, c = c, b
        if top:
            mb.poly(top, [(q.x, q.y, z) for q in (a, b, c)])
        if bot:
            mb.poly(bot, [(q.x, q.y, z - th) for q in (a, c, b)])
    if side and th > 0:
        for r in rings:
            for i in range(len(r)):
                p, q = r[i], r[(i + 1) % len(r)]
                mb.poly(side, [(p.x, p.y, z - th), (q.x, q.y, z - th), (q.x, q.y, z), (p.x, p.y, z)])


def plate(mb, F, ab, holes_ab, z, th, top, bot, side="int_white"):
    slab(mb, F.pts(ab), [F.pts(h) for h in holes_ab], z, th, top, bot, side)


def rect(a0, b0, a1, b1):
    return [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]


def wall(mb, F, a0, b0, a1, b1, z0, z1, doors=(), mat="int_wall", th=0.15, wins=(), dh=2.2, dw=1.0):
    """Partition centred on an axis-aligned line of frame F. doors: centres along the wall (wood leaf in a dark
    frame); wins: (centre, width, sill z, head z) interior glazing in dark bronze frames."""
    along_a = abs(a1 - a0) >= abs(b1 - b0)
    s0, s1 = sorted((a0, a1)) if along_a else sorted((b0, b1))
    c = (b0 + b1) / 2 if along_a else (a0 + a1) / 2
    doors = [d for d in doors if s0 + 0.05 <= d - dw / 2 and d + dw / 2 <= s1 - 0.05]
    wins = [w for w in wins if s0 + 0.05 <= w[0] - w[1] / 2 and w[0] + w[1] / 2 <= s1 - 0.05]
    holes = [(d - dw / 2, d + dw / 2, z0, min(z1, z0 + dh)) for d in doors] + \
            [(w - ww / 2, w + ww / 2, za, zb) for w, ww, za, zb in wins]

    def bx(m, sa, sb, d0, d1, za, zb):
        if along_a:
            F.box(mb, m, sa, c + d0, sb, c + d1, za, zb)
        else:
            F.box(mb, m, c + d0, sa, c + d1, sb, za, zb)

    for (sa, sb, za, zb) in rect_fill(s0, s1, z0, z1, holes):
        bx(mat, sa, sb, -th / 2, th / 2, za, zb)
    e = th / 2 + 0.012
    for d in doors:
        zt = min(z1, z0 + dh)
        bx("door", d - dw / 2 + 0.04, d + dw / 2 - 0.04, -0.022, 0.022, z0, zt - 0.04)
        for s in (d - dw / 2, d + dw / 2 - 0.05):
            bx("frame", s, s + 0.05, -e, e, z0, zt)
        bx("frame", d - dw / 2, d + dw / 2, -e, e, zt - 0.05, zt)
    for w, ww, za, zb in wins:
        bx("rail_glass", w - ww / 2, w + ww / 2, -0.01, 0.01, za, zb)
        for s in (w - ww / 2, w + ww / 2 - 0.06):
            bx("frame", s, s + 0.06, -e, e, za, zb)
        bx("frame", w - ww / 2, w + ww / 2, -e, e, za, za + 0.06)
        bx("frame", w - ww / 2, w + ww / 2, -e, e, zb - 0.06, zb)
        n = int(ww / 1.6)
        for k in range(1, n + 1):
            s = w - ww / 2 + ww * k / (n + 1)
            bx("frame", s - 0.03, s + 0.03, -e, e, za, zb)


def lights(mb, F, a0, b0, a1, b1, z, sa=2.4, sb=2.4, pa=0.6, pb=1.2):
    """Emissive 0.6 x 1.2 ceiling panels on a grid, hung just below the ceiling at z."""
    a0, a1 = sorted((a0, a1))
    b0, b1 = sorted((b0, b1))
    na, nb = max(1, int((a1 - a0) / sa)), max(1, int((b1 - b0) / sb))
    for i in range(na):
        for j in range(nb):
            ca, cb = a0 + (a1 - a0) * (i + 0.5) / na, b0 + (b1 - b0) * (j + 0.5) / nb
            F.box(mb, "int_light", ca - pa / 2, cb - pb / 2, ca + pa / 2, cb + pb / 2, z - 0.025, z - 0.002,
                  skip=("top",))


def flight(mb, F, a0, b0, a1, b1, z0, z1, axis="b", rev=False, mat="terrazzo"):
    """Straight solid stair in the rectangle, rising z0 -> z1 along +axis (rev: along -axis); 0.17 m risers."""
    L = (b1 - b0) if axis == "b" else (a1 - a0)
    n = max(2, int(round((z1 - z0) / 0.17)))
    for k in range(n):
        s0, s1 = L * k / n, L * (k + 1) / n
        if rev:
            s0, s1 = L - s1, L - s0
        zt = z0 + (z1 - z0) * (k + 1) / n
        zb = max(z0, zt - 0.42)
        if axis == "b":
            F.box(mb, "int_white", a0, b0 + s0, a1, b0 + s1, zb, zt, fm={"top": mat})
        else:
            F.box(mb, "int_white", a0 + s0, b0, a0 + s1, b1, zb, zt, fm={"top": mat})


def ustair(mb, F, a0, b0, a1, b1, levels, mat="terrazzo", land=1.3):
    """Switch-back stair: up along b on the a0 half, half landing at b1, back along -b on the a1 half. The floor
    landings are the slabs at b0..b0+land (cut the slab holes over a0..a1, b0+land..b1)."""
    am = (a0 + a1) / 2
    for zl, zh in zip(levels, levels[1:]):
        zm = (zl + zh) / 2
        flight(mb, F, a0, b0 + land, am - 0.06, b1 - land, zl, zm, "b", mat=mat)
        F.box(mb, "int_white", a0, b1 - land, a1, b1, zm - 0.3, zm, fm={"top": mat})
        flight(mb, F, am + 0.06, b0 + land, a1, b1 - land, zm, zh, "b", rev=True, mat=mat)
    F.box(mb, "int_white", am - 0.06, b0 + land, am + 0.06, b1 - land, levels[0], levels[-1] + 1.0)
    F.box(mb, "wood", am - 0.08, b0 + land, am + 0.08, b1 - land, levels[-1] + 1.0, levels[-1] + 1.06)


def seg_rail(mb, P0, P1, z, h=1.07):
    """Glass balustrade with a wood handrail and a dark shoe along the segment P0 -> P1 (xy)."""
    P0, P1 = Vector(P0[:2]), Vector(P1[:2])
    d = P1 - P0
    L = d.length
    if L < 0.05:
        return
    t = d / L
    n = Vector((-t.y, t.x))
    mb.box("rail_glass", P0 - n * 0.012, t, n, L, 0.024, z + 0.05, z + h - 0.06)
    mb.box("wood", P0 - n * 0.045, t, n, L, 0.09, z + h - 0.06, z + h)
    mb.box("metal_rail", P0 - n * 0.035, t, n, L, 0.07, z, z + 0.05)


# ---------------------------------------------------------------- furniture (simple boxes, one mesh per material)
def table(mb, F, a, b, la, lb, z, top="desk", h=0.74):
    F.box(mb, top, a, b, a + la, b + lb, z + h - 0.04, z + h)
    if la >= lb:
        for s in (a + 0.06, a + la - 0.11):
            F.box(mb, "furn_dark", s, b + 0.08, s + 0.05, b + lb - 0.08, z, z + h - 0.04)
    else:
        for s in (b + 0.06, b + lb - 0.11):
            F.box(mb, "furn_dark", a + 0.08, s, a + la - 0.08, s + 0.05, z, z + h - 0.04)


def chair(mb, F, a, b, z, face="+b", mat="chair"):
    """Task chair centred at (a, b); the back is on the side opposite 'face' (r04: mat = shell colour)."""
    F.box(mb, mat, a - 0.23, b - 0.23, a + 0.23, b + 0.23, z + 0.42, z + 0.49)
    F.box(mb, "furn_dark", a - 0.03, b - 0.03, a + 0.03, b + 0.03, z, z + 0.42)
    off = {"+b": (0, -1), "-b": (0, 1), "+a": (-1, 0), "-a": (1, 0)}[face]
    if off[1]:
        bb = b + off[1] * 0.21
        F.box(mb, mat, a - 0.22, bb - 0.03, a + 0.22, bb + 0.03, z + 0.49, z + 0.92)
    else:
        aa = a + off[0] * 0.21
        F.box(mb, mat, aa - 0.03, b - 0.22, aa + 0.03, b + 0.22, z + 0.49, z + 0.92)


def bench(mb, F, a, b, la, lb, z, top="lab_top"):
    F.box(mb, "lab_base", a, b, a + la, b + lb, z, z + 0.86)
    F.box(mb, top, a - 0.03, b - 0.03, a + la + 0.03, b + lb + 0.03, z + 0.86, z + 0.91)


def machine(mb, F, a, b, la, lb, z, h=1.6):
    F.box(mb, "machine", a, b, a + la, b + lb, z, z + h * 0.62)
    F.box(mb, "machine", a + la * 0.15, b + lb * 0.2, a + la * 0.65, b + lb * 0.8, z + h * 0.62, z + h)
    F.box(mb, "lab_base", a + la * 0.65, b + lb * 0.3, a + la * 0.95, b + lb * 0.7, z + h * 0.62, z + h * 0.7)


def sofa(mb, F, a, b, la, lb, z, back="-b"):
    F.box(mb, "sofa", a, b, a + la, b + lb, z, z + 0.43)
    if back in ("-b", "+b"):
        bb = b if back == "-b" else b + lb - 0.2
        F.box(mb, "sofa", a, bb, a + la, bb + 0.2, z + 0.43, z + 0.82)
    else:
        aa = a if back == "-a" else a + la - 0.2
        F.box(mb, "sofa", aa, b, aa + 0.2, b + lb, z + 0.43, z + 0.82)


def wboard(mb, F, a0, b0, a1, b1, z):
    """Whiteboard 1.2 m high on a wall line (thin box), aluminium edge."""
    F.box(mb, "board", a0, b0, a1, b1, z + 0.9, z + 2.1)
    F.box(mb, "lab_base", a0, b0, a1, b1, z + 0.86, z + 0.9)


def classroom(mb, F, a0, b0, a1, b1, z, front="-b", rows=None, tw=0.45, bspan=None):
    """Rows of 2-seat tables with black chairs facing 'front' (a whiteboard on the front wall)."""
    if front in ("-b", "+b"):
        span, depth = (a0 + 0.9, a1 - 0.9), (b0 + 1.9, b1 - 0.8) if front == "-b" else (b0 + 0.8, b1 - 1.9)
    else:
        span, depth = (b0 + 0.9, b1 - 0.9), (a0 + 1.9, a1 - 0.8) if front == "-a" else (a0 + 0.8, a1 - 1.9)
    n = rows or max(2, int((depth[1] - depth[0]) / 1.25))
    m = max(1, int((span[1] - span[0] + 0.6) / 2.0))
    for i in range(n):
        d = depth[0] + (depth[1] - depth[0]) * (i + 0.5) / n
        for j in range(m):
            s = span[0] + (span[1] - span[0]) * (j + 0.5) / m
            if front in ("-b", "+b"):
                table(mb, F, s - 0.8, d - tw / 2, 1.6, tw, z)
                cb = d + (0.45 if front == "-b" else -0.45)
                for k in (-0.4, 0.4):
                    chair(mb, F, s + k, cb, z, face="+b" if front == "+b" else "-b")
            else:
                table(mb, F, d - tw / 2, s - 0.8, tw, 1.6, z)
                ca = d + (0.45 if front == "-a" else -0.45)
                for k in (-0.4, 0.4):
                    chair(mb, F, ca, s + k, z, face="+a" if front == "+a" else "-a")
    # bspan: explicit board extent along the front wall (keeps the board on a solid stretch, off the windows)
    s0, s1 = bspan if bspan else ((a0 + 1.5, a1 - 1.5) if front in ("-b", "+b") else (b0 + 1.5, b1 - 1.5))
    if front == "-b":
        wboard(mb, F, s0, b0, s1, b0 + 0.03, z)
    elif front == "+b":
        wboard(mb, F, s0, b1 - 0.03, s1, b1, z)
    elif front == "-a":
        wboard(mb, F, a0, s0, a0 + 0.03, s1, z)
    else:
        wboard(mb, F, a1 - 0.03, s0, a1, s1, z)


def office(mb, F, a0, b0, a1, b1, z, win="-b"):
    """One desk under the window wall with a chair, a bookcase on the back wall."""
    ca, cb = (a0 + a1) / 2, (b0 + b1) / 2
    if win in ("-b", "+b"):
        bd = b0 + 0.6 if win == "-b" else b1 - 1.35
        table(mb, F, ca - 0.75, bd, 1.5, 0.75, z)
        chair(mb, F, ca, bd + (1.15 if win == "-b" else -0.4), z, face=win)
        bb = b1 - 0.4 if win == "-b" else b0 + 0.05
        F.box(mb, "furn_dark", a0 + 0.3, bb, min(a1 - 0.3, a0 + 1.3), bb + 0.35, z, z + 1.8)
    else:
        ad = a0 + 0.6 if win == "-a" else a1 - 1.35
        table(mb, F, ad, cb - 0.75, 0.75, 1.5, z)
        chair(mb, F, ad + (1.15 if win == "-a" else -0.4), cb, z, face=win)
        aa = a1 - 0.4 if win == "-a" else a0 + 0.05
        F.box(mb, "furn_dark", aa, b0 + 0.3, aa + 0.35, min(b1 - 0.3, b0 + 1.3), z, z + 1.8)


# ---------------------------------------------------------------- atrium skylights (gw_low roof, p46 roof plan)
# r04 (research ANSWER 9): five 2.8 m square glass pyramids in one row on the courtyard (GF) axis over void B,
# centres GF a = 12.80 + 3.95 k, b = -2.10, over one recessed ceiling coffer (GF a 11.4-30.0, b -3.5..-0.7)
SKY_R = 1.98  # half-diagonal of the 2.8 m square curb (a diamond in uv)
SKY_A = [12.80 + 3.95 * k for k in range(5)]
SKY_B = -2.10


def skylights():
    """uv centres of the five pyramid skylights (GF a = SKY_A, b = SKY_B)."""
    return [(-17.36 + (a - SKY_B) / SQ2, 13.47 + (a + SKY_B) / SQ2) for a in SKY_A]


def sky_coffer():
    """xy outline of the recessed atrium ceiling coffer under the skylight row (11.9 -> 12.15)."""
    return gfp(rect(11.4, -3.5, 30.0, -0.7))


def sky_shafts():
    """xy outlines of the 2.6 m white shafts rising from the coffer plane (12.15) to the roof deck (12.7)."""
    return [gfp(rect(a - 1.3, SKY_B - 1.3, a + 1.3, SKY_B + 1.3)) for a in SKY_A]


def sky_poly(c, r):
    u, v = c
    return [tuple(uv(u + r, v)), tuple(uv(u, v + r)), tuple(uv(u - r, v)), tuple(uv(u, v - r))]


def skylight(mb, c):
    """Pyramid skylight (ANSWER 9; heights are estimates): white 2.6 m shaft from the 12.15 coffer plane to the
    12.7 deck, 0.1 m dark-bronze curb to 13.15, glass pyramid to 13.78 with hip and mid rafters."""
    Pi = [Vector(p) for p in sky_poly(c, SKY_R - 0.1 * SQ2)]
    Po = [Vector(p) for p in sky_poly(c, SKY_R)]
    for i in range(4):  # sky_poly runs clockwise in world xy: [a, b, b', a'] faces point into the shaft
        a, b = Pi[i], Pi[(i + 1) % 4]
        ao, bo = Po[i], Po[(i + 1) % 4]
        mb.poly("int_white", [(a.x, a.y, 12.15), (b.x, b.y, 12.15), (b.x, b.y, 12.7), (a.x, a.y, 12.7)])
        mb.poly("bronze_dark", [(a.x, a.y, 12.7), (b.x, b.y, 12.7), (b.x, b.y, 13.15), (a.x, a.y, 13.15)])
        mb.poly("bronze_dark", [(bo.x, bo.y, 12.7), (ao.x, ao.y, 12.7), (ao.x, ao.y, 13.15), (bo.x, bo.y, 13.15)])
        mb.poly("bronze_dark", [(a.x, a.y, 13.15), (b.x, b.y, 13.15), (bo.x, bo.y, 13.15), (ao.x, ao.y, 13.15)])
    cx = Vector(uv(*c))
    apex = (cx.x, cx.y, 13.78)
    for i in range(4):
        ao, bo = Po[i], Po[(i + 1) % 4]
        mb.poly("glass", [(bo.x, bo.y, 13.15), (ao.x, ao.y, 13.15), apex])
        m = (ao + bo) / 2
        for q in (ao, m):  # hip and mid rafters
            bar(mb, "bronze_dark", (q.x, q.y, 13.18), (apex[0], apex[1], apex[2] + 0.02), 0.06, 0.06)
