# ======================================================================== r04 interior: Heavilon Hall clock and rails
# Replaces the r03 clock() (int_gw.py; the later definition wins in the assembled builder). Geometry after the
# research lead's calibrated reading of the I25 close-up (42 in glass rail = 1.067 m scale), I26 / I18 views and the
# T06 pendulum facts (facade_and_detail_schedules.md 4B), re-read by the modeler on I25 (tour_clock_closeup.jpg):
# front / back double arch, condensed mesh Roman numerals, 60 minute ticks, silver 9-3 bar, pear bob, drive weight
# on a pulley at the left back leg. All sizes are photo estimates (dial-scale 1.96 m bezel = 660 px).

ROMAN_W = {"I": 0.18, "V": 0.44, "X": 0.44}          # glyph advance in numeral heights (condensed dial capitals)


def _ring_quads(mb, mat, C, w3, up, n3, r0, r1, d, m=48, nf=None):
    """Flat annulus r0..r1 in the dial plane, offset d along n3, facing nf (default n3)."""
    o = C + n3 * d
    for k in range(m):
        p, q = 2 * math.pi * k / m, 2 * math.pi * (k + 1) / m
        e0 = w3 * math.cos(p) + up * math.sin(p)
        e1 = w3 * math.cos(q) + up * math.sin(q)
        _face(mb, mat, [o + e0 * r0, o + e0 * r1, o + e1 * r1, o + e1 * r0], nf if nf is not None else n3)


def _disc(mb, mat, C, w3, up, n3, r, d, m=32, nf=None):
    o = C + n3 * d
    _face(mb, mat, [o + (w3 * math.cos(2 * math.pi * k / m) + up * math.sin(2 * math.pi * k / m)) * r
                    for k in range(m)], nf if nf is not None else n3)


def _rim(mb, mat, C, w3, up, n3, r, d0, d1, m=48):
    """Cylindrical edge band of radius r between depths d0 and d1 (normal outward)."""
    for k in range(m):
        p, q = 2 * math.pi * k / m, 2 * math.pi * (k + 1) / m
        e0 = w3 * math.cos(p) + up * math.sin(p)
        e1 = w3 * math.cos(q) + up * math.sin(q)
        _face(mb, mat, [C + e0 * r + n3 * d0, C + e1 * r + n3 * d0, C + e1 * r + n3 * d1, C + e0 * r + n3 * d1],
              e0 + e1)


def _pipe_arc(mb, mat, C, w3, up, n3, R, rt, d, m=24, k=8):
    """Round tube (radius rt) on the upper half circle of radius R about C in the dial plane, offset d along n3."""
    rings = []
    for i in range(m + 1):
        p = math.pi * i / m
        e = w3 * math.cos(p) + up * math.sin(p)
        Q = C + n3 * d + e * R
        rings.append((e, [Q + (e * math.cos(2 * math.pi * j / k) + n3 * math.sin(2 * math.pi * j / k)) * rt
                          for j in range(k)]))
    for (e0, r0), (e1, r1) in zip(rings, rings[1:]):
        for j in range(k):
            j1 = (j + 1) % k
            t = 2 * math.pi * (j + 0.5) / k
            _face(mb, mat, [r0[j], r0[j1], r1[j1], r1[j]], (e0 + e1) * (0.5 * math.cos(t)) + n3 * math.sin(t))


def _lathe(mb, mat, c, prof, m=16):
    """Surface of revolution about the vertical through c; prof = [(r, z), ...] top to bottom, z strictly falling."""
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        for j in range(m):
            p, q = 2 * math.pi * j / m, 2 * math.pi * (j + 1) / m
            pts = [Vector((c[0] + r0 * math.cos(p), c[1] + r0 * math.sin(p), z0)),
                   Vector((c[0] + r0 * math.cos(q), c[1] + r0 * math.sin(q), z0)),
                   Vector((c[0] + r1 * math.cos(q), c[1] + r1 * math.sin(q), z1)),
                   Vector((c[0] + r1 * math.cos(p), c[1] + r1 * math.sin(p), z1))]
            if r0 < 1e-6:
                pts = pts[1:]
            elif r1 < 1e-6:
                pts = pts[:3]
            h = (p + q) / 2
            _face(mb, mat, pts, Vector((math.cos(h), math.sin(h), (r0 - r1) / (z1 - z0))))


def _numeral(mb, mat, C, d, s, n3, body, r0, H, dd):
    """Radial dial numeral: baseline at radius r0, height H, reading along s, foot toward the centre (I25)."""
    strokes, x = [], 0.0
    for ch in body:          # (x_foot, x_head, width, foot serif) in numeral heights
        a = ROMAN_W[ch]
        if ch == "I":
            strokes.append((x + a / 2, x + a / 2, 0.10, True))
        elif ch == "V":
            strokes += [(x + a / 2, x + 0.07, 0.10, False), (x + a / 2, x + a - 0.07, 0.04, False)]
        else:
            strokes += [(x + a - 0.08, x + 0.08, 0.10, True), (x + 0.08, x + a - 0.08, 0.04, True)]
        x += a
    o = C + n3 * dd

    def P(u, v):
        return o + s * ((u - x / 2) * H) + d * (r0 + v * H)
    for (xf, xh, wd, fs) in strokes:
        _face(mb, mat, [P(xf - wd / 2, 0.0), P(xf + wd / 2, 0.0), P(xh + wd / 2, 1.0), P(xh - wd / 2, 1.0)], n3)
        for (xx, v0, v1) in ((xh, 0.96, 1.0),) + (((xf, 0.0, 0.04),) if fs else ()):
            _face(mb, mat, [P(xx - wd / 2 - 0.035, v0), P(xx + wd / 2 + 0.035, v0),
                            P(xx + wd / 2 + 0.035, v1), P(xx - wd / 2 - 0.035, v1)], n3)


def _hand(mb, mat, C, w3, up, n3, phi, L, wd, dd, spade=None):
    """Tapered blade from a short counterweight tail to a point at radius L (optional spade at spade * L)."""
    d = w3 * math.sin(phi) + up * math.cos(phi)
    s = w3 * math.cos(phi) - up * math.sin(phi)
    o = C + n3 * dd
    tl = o - d * (0.16 * L)
    _face(mb, mat, [tl - s * wd * 0.8, o + d * (L - 0.06) - s * wd * 0.35, o + d * L,
                    o + d * (L - 0.06) + s * wd * 0.35, tl + s * wd * 0.8], n3)
    if spade:
        q = o + d * (spade * L)
        _face(mb, mat, [q - d * 0.07, q - s * wd * 2.2, q + d * 0.09, q + s * wd * 2.2], n3)


def clock(mb, c_xy, n_xy, z0=7.9):
    """r04 Heavilon Hall clock (1895) on the floor-2 landing nose, dial facing n_xy (I25 re-read).
    Frame: two identical brown round-tube arches (tube 0.066 m, centreline R 1.045 m, i.e. 2.16 m outer, just
    outside the 1.96 m bezel) standing one behind the other 0.40 m apart, joined by web plates and a tie at the dial
    axis. The translucent white annulus dial (1.88 m, silver bezel 1.96 m, clear 0.88 m centre) hangs in the front
    arch with a silver bar across the 9-3 line, condensed radial Roman numerals with IIII (0.26 m), 60 minute
    ticks and black hands set as in I25 (minute ~0:01, hour ~11:06). The green cast-iron cabriole movement table on
    its oak plinth stands behind the dial (~0.5 m, between the back legs); a leading-off rod rises to the dial
    centre; the drive weight hangs from a pulley on the left back leg; the pendulum (wood rod, dark pear bob)
    hangs in the glass / stainless vitrine under the slab."""
    n = Vector(n_xy[:2]).normalized()
    w = Vector((-n.y, n.x))                       # the viewer's right when facing the dial
    n3, up = Vector((n.x, n.y, 0.0)), Vector((0.0, 0.0, 1.0))
    w3 = Vector((w.x, w.y, 0.0))
    CF = Fr(Vector(c_xy[:2]), w, n)              # a across the dial, b toward the viewer
    bm = -0.5                                     # movement / pendulum axis behind the dial plane (I25 estimate)
    CM = Fr(Vector(c_xy[:2]) + n * bm, w, n)
    # ---- plinth and movement
    CM.box(mb, "oak", -0.75, -0.45, 0.75, 0.45, z0, z0 + 0.08)
    zp = z0 + 0.08
    for a in (-0.52, 0.47):                       # cabriole legs with pad feet
        for b in (-0.27, 0.22):
            CM.box(mb, "iron_green", a - 0.03, b - 0.03, a + 0.08, b + 0.08, zp, zp + 0.04)
            CM.box(mb, "iron_green", a, b, a + 0.05, b + 0.05, zp + 0.04, z0 + 0.67)
    CM.box(mb, "iron_green", -0.58, -0.32, 0.58, 0.32, z0 + 0.67, z0 + 0.72)          # bedplate
    for b in (-0.2, 0.14):                        # arched A-frames carrying the wheel train
        for sg in (-1.0, 1.0):
            p0 = Vector((*CM.p(sg * 0.46, b), z0 + 0.72))
            p1 = Vector((*CM.p(sg * 0.40, b), z0 + 0.72))
            p2 = Vector((*CM.p(sg * 0.07, b), z0 + 1.22))
            p3 = Vector((*CM.p(sg * 0.13, b), z0 + 1.22))
            _face(mb, "iron_green", [p0, p1, p2, p3], n3)
        CM.box(mb, "iron_green", -0.14, b - 0.01, 0.14, b + 0.01, z0 + 1.2, z0 + 1.25)
    for (a, zz, r) in ((-0.12, 0.98, 0.2), (0.17, 0.9, 0.13), (0.05, 1.12, 0.09), (-0.2, 1.16, 0.07)):
        Cw = Vector((*CM.p(a, 0.17), z0 + zz))
        _disc(mb, "brass", Cw, w3, up, n3, r, 0.0, m=24)
        _ring_quads(mb, "brass", Cw, w3, up, n3, r * 0.82, r * 0.9, 0.006, m=24)
        CM.box(mb, "brass", a - 0.012, -0.2, a + 0.012, 0.17, z0 + zz - 0.012, z0 + zz + 0.012)   # arbor
    # ---- frame: front arch in the dial plane, back arch 0.40 m behind (I25: back legs read left of the front ones)
    zc = z0 + 2.25
    R, rt, bb = 1.045, 0.033, -0.40
    za = zc + 0.02                                # slightly stilted springing (I25: crown gap > side gap)
    C, Ca = Vector((*CF.p(0.0, 0.0), zc)), Vector((*CF.p(0.0, 0.0), za))
    for b in (0.0, bb):
        for sg in (-1.0, 1.0):
            cyl(mb, "frame_brown", CF.p(sg * R, b), rt, z0, za, n=10, cap=False)
        _pipe_arc(mb, "frame_brown", Ca, w3, up, n3, R, rt, b)
    for sg in (-1.0, 1.0):
        CF.box(mb, "frame_brown", sg * (R - 0.09), bb - 0.09, sg * (R + 0.09), 0.09, z0, z0 + 0.02)  # base plate
        for (zw0, zw1) in ((0.53, 0.67), (1.28, 1.50)):                               # web plates (I25)
            CF.box(mb, "frame_brown", sg * (R - 0.006), bb, sg * (R + 0.006), 0.0, z0 + zw0, z0 + zw1)
        CF.box(mb, "frame_brown", sg * (R - 0.02), bb, sg * (R + 0.02), 0.0, zc - 0.02, zc + 0.02)   # axis tie
        CF.box(mb, "frame_brown", sg * 0.955, -0.02, sg * (R - rt + 0.005), 0.06, zc - 0.05, zc + 0.05)  # bracket
    CF.box(mb, "steel", -0.05, -0.015, 0.05, 0.06, zc + 0.96, za + R - rt + 0.005)     # crown clip
    # ---- dial (front face 0.08 ahead of the frame plane)
    bd = 0.08
    _ring_quads(mb, "clock_face", C, w3, up, n3, 0.44, 0.94, bd)
    _ring_quads(mb, "clock_face", C, w3, up, n3, 0.44, 0.94, bd - 0.025, nf=-n3)
    _ring_quads(mb, "steel", C, w3, up, n3, 0.94, 0.98, bd + 0.004)                   # silver bezel
    _rim(mb, "steel", C, w3, up, n3, 0.98, bd - 0.03, bd + 0.004)
    _disc(mb, "glass", C, w3, up, n3, 0.44, bd - 0.012)                               # clear centre window
    CF.box(mb, "steel", -0.95, bd + 0.005, 0.95, bd + 0.015, zc - 0.075, zc - 0.045)   # silver 9-3 bar
    for k in range(60):                                                               # minute ticks
        phi = 2 * math.pi * k / 60
        d = w3 * math.sin(phi) + up * math.cos(phi)
        s = w3 * math.cos(phi) - up * math.sin(phi)
        o = C + n3 * (bd + 0.003)
        _face(mb, "metal_dark", [o + d * 0.85 - s * 0.0125, o + d * 0.85 + s * 0.0125,
                                 o + d * 0.915 + s * 0.0125, o + d * 0.915 - s * 0.0125], n3)
    for k, body in enumerate(ROMAN):              # radial numerals, IIII at 4 (meshes, not FONT objects)
        phi = math.radians(30 * k)
        d = w3 * math.sin(phi) + up * math.cos(phi)
        s = w3 * math.cos(phi) - up * math.sin(phi)
        _numeral(mb, "metal_dark", C, d, s, n3, body, 0.53, 0.26, bd + 0.003)
    _hand(mb, "metal_dark", C, w3, up, n3, math.radians(333), 0.74, 0.04, bd + 0.025, spade=0.62)   # hour
    _hand(mb, "metal_dark", C, w3, up, n3, math.radians(5), 0.90, 0.028, bd + 0.035)                # minute
    _disc(mb, "metal_dark", C, w3, up, n3, 0.045, bd + 0.045, m=20)                   # centre boss
    _rim(mb, "metal_dark", C, w3, up, n3, 0.045, bd + 0.02, bd + 0.045, m=20)
    cyl(mb, "steel", CF.p(0.0, -0.1), 0.008, zp, zc, n=8)                            # leading-off rod
    # ---- drive weight on a pulley at the left back leg (I25)
    CF.box(mb, "frame_brown", -(R + 0.02), bb - 0.015, -(R + 0.22), bb + 0.015, zc - 0.03, zc + 0.01)
    _disc(mb, "steel", Vector((*CF.p(-(R + 0.19), bb + 0.02), zc - 0.06)), w3, up, n3, 0.05, 0.0, m=16)
    CF.box(mb, "steel", -(R + 0.243), bb - 0.003, -(R + 0.237), bb + 0.003, z0 + 1.26, zc - 0.06)   # cable
    CF.box(mb, "metal_dark", -(R + 0.34), bb - 0.08, -(R + 0.14), bb + 0.08, z0 + 1.02, z0 + 1.26)  # weight
    CF.box(mb, "brass", -(R + 0.3), bb + 0.08, -(R + 0.18), bb + 0.085, z0 + 1.1, z0 + 1.18)        # label
    # ---- pendulum vitrine under the slab (soffit z0 - 0.6): wood rod stub and dark pear bob near the top
    zs, zv = z0 - 0.6, 6.45
    CM.box(mb, "glass", -0.275, -0.275, 0.275, 0.275, zv, zs, skip=("top",))
    for a in (-0.255, 0.255):
        for b in (-0.255, 0.255):
            cyl(mb, "steel", CM.p(a, b), 0.018, zv - 0.03, zs, n=10, cap=False)
    for zr in (zv + 0.12, zv - 0.03):                                                 # stainless foot frames
        for (a0, b0, a1, b1) in ((-0.265, -0.265, 0.265, -0.245), (-0.265, 0.245, 0.265, 0.265),
                                 (-0.265, -0.245, -0.245, 0.245), (0.245, -0.245, 0.265, 0.245)):
            CM.box(mb, "steel", a0, b0, a1, b1, zr, zr + 0.025)
    CM.box(mb, "oak", -0.014, -0.014, 0.014, 0.014, zs - 0.06, zs)
    _lathe(mb, "metal_dark", CM.p(0.0, 0.0), [(0.0, zs - 0.05), (0.03, zs - 0.055), (0.06, zs - 0.075),
                                              (0.085, zs - 0.11), (0.09, zs - 0.14), (0.085, zs - 0.17),
                                              (0.07, zs - 0.21), (0.05, zs - 0.25), (0.03, zs - 0.285),
                                              (0.014, zs - 0.31), (0.012, zs - 0.32), (0.0, zs - 0.335)])


def glass_rail(mb, P0, P1, z, h=1.07):
    """r04: frameless clear glass guard in a stainless base shoe with a round stainless cap rail (clock landing
    nose, I25)."""
    P0, P1 = Vector(P0[:2]), Vector(P1[:2])
    d = P1 - P0
    L = d.length
    if L < 0.05:
        return
    t = d / L
    n = Vector((-t.y, t.x))
    mb.box("steel", P0 - n * 0.035, t, n, L, 0.07, z, z + 0.1)                      # base shoe
    mb.box("rail_glass", P0 - n * 0.01, t, n, L, 0.02, z + 0.1, z + h - 0.04)
    t3, n3, up = Vector((t.x, t.y, 0.0)), Vector((n.x, n.y, 0.0)), Vector((0.0, 0.0, 1.0))
    A = Vector((P0.x, P0.y, z + h - 0.025))
    B = A + t3 * L
    for j in range(8):                                                                # round cap rail
        e0 = n3 * math.cos(math.pi * j / 4) + up * math.sin(math.pi * j / 4)
        e1 = n3 * math.cos(math.pi * (j + 1) / 4) + up * math.sin(math.pi * (j + 1) / 4)
        _face(mb, "steel", [A + e0 * 0.025, B + e0 * 0.025, B + e1 * 0.025, A + e1 * 0.025], e0 + e1)


def wood_rail(mb, P0, P1, z, h=1.07):
    """r04: side-bridge guard with three warm-wood rails on steel posts (I26)."""
    P0, P1 = Vector(P0[:2]), Vector(P1[:2])
    d = P1 - P0
    L = d.length
    if L < 0.05:
        return
    t = d / L
    n = Vector((-t.y, t.x))
    k = max(1, int(round(L / 1.2)))
    for i in range(k + 1):
        s = min(max(L * i / k - 0.025, 0.0), L - 0.05)
        mb.box("steel", P0 + t * s - n * 0.025, t, n, 0.05, 0.05, z, z + h - 0.02)
    for zr in (0.38, 0.72, h - 0.07):
        mb.box("wood", P0 - n * 0.035, t, n, L, 0.07, z + zr, z + zr + 0.07)
