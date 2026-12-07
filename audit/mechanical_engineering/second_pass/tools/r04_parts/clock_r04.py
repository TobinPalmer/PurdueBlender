# ======================================================================== r04 interior: Heavilon Hall clock and rails
# Replaces the r03 clock() (int_gw.py; the later definition wins in the assembled builder). Geometry after the
# research lead's calibrated reading of the I25 close-up (42 in glass rail = 1.067 m scale), I26 / I18 views and the
# T06 pendulum facts (facade_and_detail_schedules.md 4B). All sizes are photo estimates.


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


def _arch_tube(mb, mat, C, w3, up, n3, r, hw, m=18):
    """Square tube (half width hw) on the upper half circle of radius r about C, centred on the dial frame plane."""
    def P(e, rr, d):
        return C + e * rr + n3 * d
    for k in range(m):
        p, q = math.pi * k / m, math.pi * (k + 1) / m
        e0 = w3 * math.cos(p) + up * math.sin(p)
        e1 = w3 * math.cos(q) + up * math.sin(q)
        em = e0 + e1
        _face(mb, mat, [P(e0, r - hw, hw), P(e0, r + hw, hw), P(e1, r + hw, hw), P(e1, r - hw, hw)], n3)
        _face(mb, mat, [P(e0, r - hw, -hw), P(e0, r + hw, -hw), P(e1, r + hw, -hw), P(e1, r - hw, -hw)], -n3)
        _face(mb, mat, [P(e0, r + hw, -hw), P(e1, r + hw, -hw), P(e1, r + hw, hw), P(e0, r + hw, hw)], em)
        _face(mb, mat, [P(e0, r - hw, -hw), P(e1, r - hw, -hw), P(e1, r - hw, hw), P(e0, r - hw, hw)], -em)


def clock(mb, c_xy, n_xy, z0=7.9):
    """r04 Heavilon Hall clock (1895) on the floor-2 landing nose, dial facing n_xy: light-oak plinth, green
    cast-iron cabriole movement table (bedplate 0.72, arched A-frames to 1.25) with brass wheels, open dark-bronze
    double-tube frame (ladder stanchions rising into a half-round arch), translucent white annulus dial (1.88 m,
    bronze bezel 1.96 m, clear 0.88 m centre, white + spider), radial Roman numerals with IIII, spade hands at 10:10,
    and the glass / stainless pendulum vitrine under the slab. The research gives a 2.15 m frame, which would put the
    inner tube behind the 1.96 m bezel; the tubes are set just outside the bezel instead (2.34 m)."""
    n = Vector(n_xy[:2]).normalized()
    w = Vector((-n.y, n.x))                       # the viewer's right when facing the dial
    n3, up = Vector((n.x, n.y, 0.0)), Vector((0.0, 0.0, 1.0))
    w3 = Vector((w.x, w.y, 0.0))
    CF = Fr(Vector(c_xy[:2]), w, n)              # a across the dial, b toward the viewer
    # ---- plinth and movement
    CF.box(mb, "oak", -0.75, -0.45, 0.75, 0.45, z0, z0 + 0.08)
    zp = z0 + 0.08
    for a in (-0.52, 0.47):                       # cabriole legs with pad feet
        for b in (-0.27, 0.22):
            CF.box(mb, "iron_green", a - 0.03, b - 0.03, a + 0.08, b + 0.08, zp, zp + 0.04)
            CF.box(mb, "iron_green", a, b, a + 0.05, b + 0.05, zp + 0.04, z0 + 0.67)
    CF.box(mb, "iron_green", -0.58, -0.32, 0.58, 0.32, z0 + 0.67, z0 + 0.72)          # bedplate
    for b in (-0.2, 0.14):                        # arched A-frames carrying the wheel train
        for sg in (-1.0, 1.0):
            p0 = Vector((*CF.p(sg * 0.46, b), z0 + 0.72))
            p1 = Vector((*CF.p(sg * 0.40, b), z0 + 0.72))
            p2 = Vector((*CF.p(sg * 0.07, b), z0 + 1.22))
            p3 = Vector((*CF.p(sg * 0.13, b), z0 + 1.22))
            _face(mb, "iron_green", [p0, p1, p2, p3], n3)
        CF.box(mb, "iron_green", -0.14, b - 0.01, 0.14, b + 0.01, z0 + 1.2, z0 + 1.25)
    for (a, zz, r) in ((-0.12, 0.98, 0.2), (0.17, 0.9, 0.13), (0.05, 1.12, 0.09), (-0.2, 1.16, 0.07)):
        Cw = Vector((*CF.p(a, -0.03), z0 + zz))
        _disc(mb, "brass", Cw, w3, up, n3, r, 0.0, m=24)
        _ring_quads(mb, "brass", Cw, w3, up, n3, r * 0.82, r * 0.9, 0.006, m=24)
        CF.box(mb, "brass", a - 0.012, -0.2, a + 0.012, 0.14, z0 + zz - 0.012, z0 + zz + 0.012)   # arbor
    # ---- frame: two ladder stanchions (tubes 0.14 apart, three web plates) rising into a double half-round arch
    zc = z0 + 2.25
    ri, ro, hw = 1.01, 1.15, 0.022
    for sg in (-1.0, 1.0):
        for r in (ri, ro):
            a0, a1 = sorted((sg * (r - hw), sg * (r + hw)))
            CF.box(mb, "bronze_dark", a0, -hw, a1, hw, z0, zc)
        a0, a1 = sorted((sg * (ri - 0.06), sg * (ro + 0.06)))
        CF.box(mb, "bronze_dark", a0, -0.12, a1, 0.12, z0, z0 + 0.02)                 # base plate
        a0, a1 = sorted((sg * ri, sg * ro))
        for zw in (0.4, 1.25, 2.0):
            CF.box(mb, "bronze_dark", a0, -0.012, a1, 0.012, z0 + zw - 0.04, z0 + zw + 0.04)
    C = Vector((*CF.p(0.0, 0.0), zc))
    for r in (ri, ro):
        _arch_tube(mb, "bronze_dark", C, w3, up, n3, r, hw)
    for sg in (-1.0, 1.0):                        # dial brackets at 3 / 9 o'clock and at the crown
        a0, a1 = sorted((sg * 0.96, sg * ri))
        CF.box(mb, "bronze_dark", a0, -hw, a1, 0.06, zc - 0.03, zc + 0.03)
    CF.box(mb, "bronze_dark", -0.03, -hw, 0.03, 0.06, zc + 0.96, zc + ri)
    # ---- dial (front face 0.08 ahead of the frame plane)
    bd = 0.08
    _ring_quads(mb, "clock_face", C, w3, up, n3, 0.44, 0.94, bd)
    _ring_quads(mb, "clock_face", C, w3, up, n3, 0.44, 0.94, bd - 0.025, nf=-n3)
    _ring_quads(mb, "bronze", C, w3, up, n3, 0.94, 0.98, bd + 0.004)
    _rim(mb, "bronze", C, w3, up, n3, 0.98, bd - 0.03, bd + 0.004)
    _ring_quads(mb, "bronze", C, w3, up, n3, 0.42, 0.45, bd + 0.004, m=32)
    _ring_quads(mb, "metal_dark", C, w3, up, n3, 0.885, 0.9, bd + 0.002)          # minute track
    _disc(mb, "glass", C, w3, up, n3, 0.43, bd - 0.012)                          # clear centre window
    CF.box(mb, "clock_face", -0.43, bd - 0.01, 0.43, bd, zc - 0.012, zc + 0.012)  # white + arbor spider
    CF.box(mb, "clock_face", -0.012, bd - 0.01, 0.012, bd, zc - 0.43, zc + 0.43)
    h = math.atan2(w.y, w.x)
    for k, body in enumerate(ROMAN):              # radial numerals (spin = clock angle; FONT objects, see main)
        phi = math.radians(30 * k)
        d = w3 * math.sin(phi) + up * math.cos(phi)
        P = C + d * (0.69 - 0.047) + n3 * (bd + 0.012)
        TEXTS.append(("Clock_Numeral_%02d" % k, body, 0.13, (P.x, P.y, P.z), h, "metal_dark", phi))
    for phi, L, wd in ((math.radians(305), 0.40, 0.045), (math.radians(60), 0.64, 0.03)):   # spade hands, 10:10
        d = w3 * math.sin(phi) + up * math.cos(phi)
        s = w3 * math.cos(phi) - up * math.sin(phi)
        b0 = C + n3 * (bd + 0.03) - d * 0.1
        tip = b0 + d * (L + 0.1)
        _face(mb, "metal_dark", [b0 - s * wd, tip - s * wd * 0.4, tip + s * wd * 0.4, b0 + s * wd], n3)
        _face(mb, "metal_dark", [tip - d * 0.15, tip - d * 0.075 - s * wd * 1.8, tip + d * 0.02,
                                 tip - d * 0.075 + s * wd * 1.8], n3)
    CF.box(mb, "metal_dark", -0.035, bd, 0.035, bd + 0.045, zc - 0.035, zc + 0.035)     # centre boss
    # ---- pendulum vitrine under the slab (soffit z0 - 0.6), bob and weight
    zs, zv = z0 - 0.6, 6.45
    CF.box(mb, "glass", -0.275, -0.275, 0.275, 0.275, zv, zs, skip=("top",))
    for a in (-0.275, 0.255):
        for b in (-0.275, 0.255):
            CF.box(mb, "steel", a, b, a + 0.02, b + 0.02, zv, zs)
    CF.box(mb, "steel", -0.285, -0.285, 0.285, 0.285, zv - 0.03, zv)
    CB = Vector((*CF.p(0.0, 0.0), zv + 0.32))
    for sd in (-1.0, 1.0):
        _disc(mb, "metal_dark", CB, w3, up, n3, 0.12, sd * 0.025, m=20, nf=n3 * sd)
    _rim(mb, "metal_dark", CB, w3, up, n3, 0.12, -0.025, 0.025, m=20)
    CF.box(mb, "brass", -0.008, -0.008, 0.008, 0.008, zv + 0.44, zs)                  # rod
    cyl(mb, "metal_dark", CF.p(0.16, 0.12), 0.065, zv + 0.4, zv + 0.72)              # 200 lb weight
    CF.box(mb, "steel", 0.157, 0.117, 0.163, 0.123, zv + 0.72, zs)                    # cable


def glass_rail(mb, P0, P1, z, h=1.07):
    """r04: frameless clear glass guard with a thin stainless cap (clock landing nose, I25)."""
    P0, P1 = Vector(P0[:2]), Vector(P1[:2])
    d = P1 - P0
    L = d.length
    if L < 0.05:
        return
    t = d / L
    n = Vector((-t.y, t.x))
    mb.box("rail_glass", P0 - n * 0.01, t, n, L, 0.02, z, z + h - 0.02)
    mb.box("steel", P0 - n * 0.018, t, n, L, 0.036, z + h - 0.02, z + h)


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
