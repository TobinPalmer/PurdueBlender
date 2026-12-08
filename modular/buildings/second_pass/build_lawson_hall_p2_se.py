# Lawson Hall second pass, part 2: SE pavilion (ashlar, storefront, band window under a segmental arch),
# curved entrance canopy with lettering, entrance steps, Tolopka Terrace, stone tower, south L3 bow bay.
import math
from mathutils import Vector
L = None   # set by the main builder
import build_lawson_hall_p1_walls as P1

se = P1.se; EF = P1.EF; SF = P1.SF; R = P1.RING
CC = (5.98, -3.204); CR = 7.704; CPHI = 1.0897          # canopy circle in the SE (u, n) frame
ZC0, ZC1, ZG = 10.1, 10.75, 11.15                        # pavilion cornice bottom / stone coping top / guard top

def add_mats(M):
    # r02 colours (facade_schedule.md section 3): red-brown plaza pavers (the grey band grid is geometry in part 3),
    # 0.62 grey door leaves; storefront frames use the shared clear-anodized "frame"; cast-stone canopy fascia.
    # r03: pavers lifted from (0.16, 0.09, 0.065) to (0.20, 0.11, 0.08) so the fan reads against the grey bands
    # (the 3-inch ortho shows a lighter pink-brown; E).
    M["pavers"] = L.mat_plain("LWSN_SP_PlazaPavers", (0.20, 0.11, 0.08), 0.8, 0.0, 0.12, 6.0)
    M["sframe"] = L.mat_plain("LWSN_SP_DoorLeaf", (0.62, 0.62, 0.62), 0.32, 0.4)
    M["fascia"] = L.mat_plain("LWSN_SP_CanopyFascia", (0.57, 0.52, 0.42), 0.55, 0.0, 0.04, 3.0)

def cpt(phi, r):
    return se(CC[0] + r * math.sin(phi), CC[1] + r * math.cos(phi))

def poly_xy(acc, pts, z, up=True):
    L.opoly(acc, [(p[0], p[1], z) for p in pts], (0, 0, 1 if up else -1))

def slab(key, pts, z0, z1, top_key=None):
    L.prism(L.A(key), L.cw(pts), z0, z1, top_key=top_key)

def bar(acc, p0, p1, r=0.022):
    """Square-section bar between two 3D points (rails, posts)."""
    a = Vector(p0); b = Vector(p1); d = b - a
    if d.length < 1e-6:
        return
    t = d.normalized(); up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
    u = t.cross(up).normalized() * r; v = t.cross(u).normalized() * r
    cs = [-u - v, u - v, u + v, -u + v]; A = [a + c for c in cs]; B = [b + c for c in cs]; mid = (a + b) / 2
    for i in range(4):
        q = [A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i]]; c = (q[0] + q[1] + q[2] + q[3]) / 4
        L.opoly(acc, [tuple(x) for x in q], tuple(c - mid))
    L.opoly(acc, [tuple(x) for x in A], tuple(-t)); L.opoly(acc, [tuple(x) for x in B], tuple(t))

def storefront(Ff, ops):
    # r02 (facade_schedule.md SE storefront + my cs_2006_movie_se_wide crop): uniform clear-anodized frames; a central
    # glazed vestibule box (projection 0.5 m; research says ~0.65, reduced to keep a 0.7 m landing: E) holding
    # [sidelight | 2-leaf door | centre bay | 2-leaf door | sidelight], door head 3.05, 4 equal transom lights to 4.15;
    # flanking recessed single-pane windows with a knee rail 0.75 above the landing.
    PJ = 0.5; ua, ub = 1.505, 6.675; Z0, ZD, ZT = P1.L1, 3.05, 4.15
    fr = L.A("frame"); fa = L.A("sframe"); mt = L.A("metal")
    ops.append((0.12, 8.06, Z0, 4.30))
    for u0, u1 in ((0.12, ua), (ub, 8.06)):
        L.window(Ff, u0, u1, Z0, 4.30, 1, (ZD,), sill=False, depth=0.25, glass="glass", frame="frame", fr=0.08, mull=0.06)
        L.fbox(fr, Ff, u0 + 0.05, u1 - 0.05, Z0 + 0.72, Z0 + 0.78, 0.14, 0.19)          # knee rail
    P = lambda u, d: tuple(Ff.P(u, d, 0)[:2])
    Fb = L.Frame(P(ua, -PJ), P(ub, -PJ)); W = ub - ua
    kw = dict(sill=False, depth=0.06, glass="glass", frame="frame", fr=0.06, mull=0.05)
    sl, dw = 0.55, 1.72; cw = W - 2 * sl - 2 * dw                                          # centre bay 0.63
    xs = [0.0, sl, sl + dw, sl + dw + cw, sl + 2 * dw + cw, W]
    L.window(Fb, xs[0], xs[1], Z0, ZT, 1, (ZD,), **kw)
    L.window(Fb, xs[4], xs[5], Z0, ZT, 1, (ZD,), **kw)
    L.window(Fb, xs[2], xs[3], Z0, ZD, 1, (), **kw)
    L.window(Fb, xs[1], xs[4], ZD, ZT, 4, (), **kw)                                          # 4 transom lights
    for d0, d1 in ((xs[1], xs[2]), (xs[3], xs[4])):
        dm = (d0 + d1) / 2
        for l0, l1 in ((d0, dm), (dm, d1)):                                                  # door leaves
            L.window(Fb, l0, l1, Z0, ZD, 1, (), sill=False, depth=0.06, glass="glass", frame="sframe", fr=0.13, mull=0.05)
            L.fbox(fa, Fb, l0 + 0.1, l1 - 0.1, Z0 + 0.05, Z0 + 0.25, 0.0, 0.06)             # bottom rail
            L.fbox(mt, Fb, l0 + 0.12, l1 - 0.12, Z0 + 0.98, Z0 + 1.03, -0.06, -0.01)        # push bar
    for p0, p1 in ((P(ua, 0.25), P(ua, -PJ)), (P(ub, -PJ), P(ub, 0.25))):                   # glazed side returns
        Fr = L.Frame(p0, p1)
        L.window(Fr, 0.0, Fr.L, Z0, ZT, 1, (ZD,), **kw)
    L.fbox(fr, Ff, ua - 0.03, ub + 0.03, ZT, 4.30, -PJ - 0.03, 0.25)                       # head and box top

def pavilion(REP):
    F = L.Frame
    poly = [R[49], R[44], R[43], EF, SF, R[50]]
    slab("floor", poly, 0.0, P1.L1); slab("ceiling", poly, 4.94, 5.10, top_key="floor")
    Ff = F(EF, SF); ops = []
    storefront(Ff, ops)
    # L2 band window 6.35-7.85 under a recessed segmental-arch panel, crown 8.8 (facade_schedule.md SE, r02)
    ops.append((0.505, 7.675, 6.35, 7.85))
    L.window(Ff, 0.505, 7.675, 6.35, 7.85, cols=8, sill=True, sill_h=0.2, blind=0.35)
    SPR, CRN = 8.0, 8.8
    ops.append((0.2, 7.98, 7.85, CRN, 0.08))                     # recessed panel under the segmental arch
    L.wall_run(Ff, 0.0, ZC0, ops, P1.T, lambda u, z: "ashlar", zbreaks=(4.30, 6.35, 7.85, CRN))
    (ac, ar) = L.circle3((0.2, SPR), (4.09, CRN), (7.98, SPR))
    a0 = math.atan2(SPR - ac[1], 0.2 - ac[0]); a1 = math.atan2(SPR - ac[1], 7.98 - ac[0])
    pts = L.arc_pts(ac, ar, a0, a1, 24)
    outv = (-Ff.n.x, -Ff.n.y, 0.0); acc = L.A("ashlar"); sto = L.A("stone")
    for k in range(24):
        (u0, z0), (u1, z1) = pts[k], pts[k + 1]
        L.opoly(acc, [Ff.P(u0, -0.01, z0), Ff.P(u1, -0.01, z1), Ff.P(u1, -0.01, CRN), Ff.P(u0, -0.01, CRN)], outv)
        L.opoly(sto, [Ff.P(u0, -0.01, z0), Ff.P(u1, -0.01, z1), Ff.P(u1, 0.08, z1), Ff.P(u0, 0.08, z0)], (0, 0, -1))
    # sides: south SF->P50, east P43->EF
    for (p0, p1, wa, wb, ul, salt) in ((SF, R[50], 1.55, 2.35, 0.6, 31), (R[43], EF, 0.33, 1.13, 2.05, 32)):
        Fs = F(p0, p1); so = []
        uc = Fs.L / 2
        so.append((uc - 0.54, uc + 0.54, 6.30, 8.10))
        L.window(Fs, uc - 0.54, uc + 0.54, 6.30, 8.10, blind=L.blind_frac(salt, 3), sill_h=0.2)
        so.append((wa, wb, 1.6, 3.6)); L.window(Fs, wa, wb, 1.6, 3.6, sill_h=0.2)
        L.wall_run(Fs, 0.0, ZC0, so, P1.T, lambda u, z: "ashlar", zbreaks=(4.30,))
        L.fbox(L.A("metal"), Fs, ul - 0.16, ul + 0.16, 2.75, 3.25, -0.18, -0.01)
        L.fbox(L.A("lantern"), Fs, ul - 0.12, ul + 0.12, 2.80, 3.20, -0.17, -0.02)
    # cornice 10.1-10.75 with a stone coping, brick inner face and a 2-rail silver tube guard to 11.15 (r02)
    prof = [(0, ZC0), (0.08, ZC0 + 0.06), (0.08, 10.32), (0.16, 10.38), (0.16, 10.60), (0.24, 10.65), (0.24, ZC1),
            (-0.30, ZC1), (-0.30, 10.0)]
    T1, T2, T3, T4 = P1.T1, P1.T2, P1.T3, P1.T4
    path = [T1, R[43], EF, SF, R[50], T4]
    L.sweep_profile(L.A("stone"), path, prof)
    L.sweep_profile(L.A("brick"), path, [(-0.30, 10.0), (-0.30, ZC1 - 0.02), (-0.42, ZC1 - 0.02), (-0.42, 10.0)])
    mt = L.A("metal")
    for zz in (ZG - 0.22, ZG):
        L.sweep_profile(mt, path, [(-0.13, zz - 0.04), (-0.13, zz), (-0.17, zz), (-0.17, zz - 0.04)])
    for i in range(len(path) - 1):
        a, b = path[i], path[i + 1]; seg = math.dist(a, b); n = max(1, round(seg / 1.5))
        inw = ((b[1] - a[1]) / seg, -(b[0] - a[0]) / seg)
        for k in range(n + (1 if i == len(path) - 2 else 0)):
            f = k / n; x = a[0] + (b[0] - a[0]) * f + inw[0] * 0.15; y = a[1] + (b[1] - a[1]) * f + inw[1] * 0.15
            L.wbox(mt, x - 0.02, x + 0.02, y - 0.02, y + 0.02, ZC1, ZG)
    terr = [T1, R[43], EF, SF, R[50], T4, T3, T2]
    slab("ceiling", terr, 9.70, 10.0, top_key="paving")

def canopy(REP):
    # r02: cast-stone fascia 4.60-5.87, soffit 4.75, 6 soffit downlights (facade_schedule.md SE canopy)
    n = 48
    arc = [cpt(CPHI - 2 * CPHI * k / n, CR) for k in range(n + 1)]          # from the east end to the west end
    prof = [(0, 4.60), (0, 5.15), (-0.02, 5.15), (-0.02, 5.18), (0, 5.18), (0, 5.87), (-0.30, 5.87), (-0.30, 4.60), (0, 4.60)]
    L.sweep_profile(L.A("fascia"), arc, prof)
    inner = [cpt(CPHI - 2 * CPHI * k / n, CR - 0.05) for k in range(n + 1)]
    poly = inner + [R[50], SF, EF, R[43]]
    poly_xy(L.A("ceiling"), poly, 4.75, up=False)
    poly_xy(L.A("roof"), poly, 5.75, up=True)
    for k in range(6):
        phi = CPHI * 0.75 - 2 * CPHI * 0.75 * k / 5
        c = cpt(phi, CR - 1.1)
        L.wbox(L.A("light"), c[0] - 0.12, c[0] + 0.12, c[1] - 0.12, c[1] + 0.12, 4.73, 4.75)

def tread_z(nn):
    i = int((nn - 4.3) / 0.32) if nn >= 4.3 else -1
    return P1.L1 if i < 0 else (0.0 if i >= 6 else P1.L1 - 0.1286 * (i + 1))

def nose_z(nn):
    return max(0.0, P1.L1 - 0.1286 * max(0.0, nn - 4.3) / 0.32)

def sloped_block(key, u0, u1, n0, n1, za, zb):
    """Solid in the SE (u, n) frame from z 0; the top slopes from za at n0 to zb at n1."""
    a = L.A(key); c = [(*se(u, n), 0.0) for u, n in ((u0, n0), (u1, n0), (u1, n1), (u0, n1))]
    t = [(p[0], p[1], z) for p, z in zip(c, (za, za, zb, zb))]
    Tv = (P1.SE_T[0], P1.SE_T[1], 0.0); Nv = (P1.SE_N[0], P1.SE_N[1], 0.0)
    for (i, j), h in (((0, 3), (-Tv[0], -Tv[1], 0.0)), ((1, 2), Tv), ((0, 1), (-Nv[0], -Nv[1], 0.0)), ((3, 2), Nv)):
        L.opoly(a, [c[i], c[j], t[j], t[i]], h)
    L.opoly(a, t, (0, 0, 1))

def stair_rail(ur, nn0, nn1, posts, h=0.92):
    mt = L.A("metal")
    for k in range(posts):
        nn = nn0 + (nn1 - nn0) * k / (posts - 1); c = se(ur, nn)
        bar(mt, (c[0], c[1], tread_z(nn)), (c[0], c[1], nose_z(nn) + h), 0.022)
    a, b = se(ur, nn0), se(ur, nn1)
    bar(mt, (a[0], a[1], nose_z(nn0) + h), (b[0], b[1], nose_z(nn1) + h), 0.025)
    bar(mt, (a[0], a[1], nose_z(nn0) + h * 0.55), (b[0], b[1], nose_z(nn1) + h * 0.55), 0.016)

def steps(REP):
    # r02: landing + 6 treads (7 risers); 2 stone planters with planting, top sloping 1.05 -> 0.55; 4 full-flight
    # rails (cheeks and door-pair centres) plus a short centre U-rail (facade_schedule.md SE; my gibraltar crop)
    pv = L.A("paving")
    land = [se(1.15, 2.35), SF, EF, se(10.82, 2.35), se(10.82, 4.3), se(1.15, 4.3)]
    slab("paving", land, 0.0, P1.L1)
    Fst = L.Frame(se(1.70, 4.3), se(10.30, 4.3))        # runs +u; d > 0 is +n (outward, down the flight)
    for k in range(6):
        n0, n1 = 4.3 + 0.32 * k, 4.3 + 0.32 * (k + 1)
        L.fbox(pv, Fst, 0.0, 8.60, 0.0, P1.L1 - 0.1286 * (k + 1), n0 - 4.3, n1 - 4.3)
    for (u0, u1) in ((0.75, 1.70), (10.30, 11.25)):
        sloped_block("ashlar", u0, u1, 2.6, 4.3, 1.05, 1.05)
        sloped_block("ashlar", u0, u1, 4.3, 6.4, 1.05, 0.55)
        sloped_block("grass", u0 + 0.08, u1 - 0.08, 2.68, 4.3, 1.22, 1.22)
        sloped_block("grass", u0 + 0.08, u1 - 0.08, 4.3, 6.32, 1.22, 0.70)
    for ur in (1.85, 4.81, 7.16, 10.15):
        stair_rail(ur, 4.35, 6.15, 4)
    stair_rail(5.98, 4.35, 5.0, 2)

def tower(REP):
    T2, T3 = P1.T2, P1.T3
    B3 = (1.612, -33.512); B2 = (5.862, -29.282)
    F = L.Frame
    # r03: Tolopka Terrace door (facade_schedule.md SE tower; cs_2006_dedication_terrace_door, w23_crop_c): glazed
    # [sidelight 0.6 | door pair 2.4 | sidelight 0.6] standing on the deck (10.0), door head 12.0, 6-light transom to
    # 12.75, clear-anodized frames, bottom rails and push bars on the terrace side (d < 0.2 = outside).
    Ft = F(T2, T3); ua, ub, Z0, ZD, ZT = 1.2, 4.8, 10.0, 12.0, 12.75; ops = [(ua, ub, Z0, ZT)]
    kw = dict(sill=False, depth=0.2, glass="glass", frame="frame", fr=0.07, mull=0.05)
    L.window(Ft, ua, ua + 0.6, Z0, ZD, 1, (), **kw)
    L.window(Ft, ub - 0.6, ub, Z0, ZD, 1, (), **kw)
    L.window(Ft, ua, ub, ZD, ZT, 6, (), **kw)
    fr = L.A("frame"); mt = L.A("metal"); um = (ua + ub) / 2
    for l0, l1 in ((ua + 0.6, um), (um, ub - 0.6)):
        L.window(Ft, l0, l1, Z0, ZD, 1, (), sill=False, depth=0.2, glass="glass", frame="frame", fr=0.11, mull=0.05)
        L.fbox(fr, Ft, l0 + 0.09, l1 - 0.09, Z0 + 0.04, Z0 + 0.24, 0.12, 0.20)          # bottom rail
        L.fbox(mt, Ft, l0 + 0.12, l1 - 0.12, Z0 + 0.98, Z0 + 1.03, 0.06, 0.11)          # push bar
    L.wall_run(Ft, 10.0, 16.4, ops, P1.T, lambda u, z: "ashlar2", zbreaks=())
    for (p0, p1) in ((T3, B3), (B3, B2), (B2, T2)):
        L.wall_run(F(p0, p1), 10.0, 16.4, [], P1.T, lambda u, z: "ashlar2", zbreaks=())
    for uc in (0.75, 5.25):
        L.fbox(L.A("metal"), Ft, uc - 0.12, uc + 0.12, 12.0, 12.45, -0.16, -0.01)
        L.fbox(L.A("lantern"), Ft, uc - 0.09, uc + 0.09, 12.05, 12.40, -0.15, -0.02)
    path = [T2, T3, B3, B2]
    prof = [(0, 16.4), (0.12, 16.5), (0.12, 16.75), (0.25, 16.85), (0.25, 17.1), (-0.45, 17.1)]
    L.sweep_profile(L.A("stone"), path, prof, closed=True)
    inset = [((p[0] * 3 + (T2[0] + B3[0]) / 2) / 4, (p[1] * 3 + (T2[1] + B3[1]) / 2) / 4) for p in path]
    slab("roof", inset, 16.9, 17.08)
    cx, cy = (T2[0] + B3[0]) / 2, (T2[1] + B3[1]) / 2
    for (dx, dy) in ((-1.5, 0.0), (0.0, 0.0), (1.5, 0.0)):
        L.wbox(L.A("metal"), cx + dx - 0.012, cx + dx + 0.012, cy + dy - 0.012, cy + dy + 0.012, 17.08, 17.7)

def bow(REP):
    # r02: x -11.27..+0.92, stone ledge 9.95-10.45, spandrel 10.45-11.28, vision 11.28-13.45, upper 13.45-14.50,
    # 8 panels (facade_schedule.md S bow)
    Fs = REP["_Fs"]
    def face(x, out):
        u = Fs.u_of_x(x); return Fs.P(u, -out, 0)[:2]
    XW, XE, ZL0, ZB0, ZS, ZV, ZB1 = -11.27, 0.92, 9.95, 10.45, 11.28, 13.45, 14.50
    a, b, c = face(XW, 0.3), face((XW + XE) / 2, 1.2), face(XE, 0.3)
    cen, r = L.circle3(a, b, c)
    a0 = math.atan2(a[1] - cen[1], a[0] - cen[0]); a1 = math.atan2(c[1] - cen[1], c[0] - cen[0])
    if a1 < a0: a1 += 2 * math.pi
    N = 8
    def P(k, rr):
        t = a0 + (a1 - a0) * k / N; return (cen[0] + rr * math.cos(t), cen[1] + rr * math.sin(t))
    rows = ((ZB0, ZS, "spandrel"), (ZS, ZV, "glass"), (ZV, ZB1, "glass"))
    for k in range(N):
        p, q = P(k, r), P(k + 1, r); m = P(k + 0.5, r)
        out = (m[0] - cen[0], m[1] - cen[1], 0.0)
        for (z0, z1, key) in rows:
            L.opoly(L.A(key), [(p[0], p[1], z0), (q[0], q[1], z0), (q[0], q[1], z1), (p[0], p[1], z1)], out)
        p2, q2 = P(k, r - 0.18), P(k + 1, r - 0.18)
        L.opoly(L.A("curtain"), [(p2[0], p2[1], ZS + 0.04), (q2[0], q2[1], ZS + 0.04), (q2[0], q2[1], ZV - 0.05), (p2[0], p2[1], ZV - 0.05)], out)
    for k in range(N + 1):
        p = P(k, r); t = a0 + (a1 - a0) * k / N
        ax = (-math.sin(t) * 0.04, math.cos(t) * 0.04); ay = (math.cos(t) * 0.06, math.sin(t) * 0.06)
        L.obox(L.A("frame"), p, ax, ay, 0, ZB0, ZB1)
    for zt in (ZS, ZV):
        for k in range(N):
            p, q = P(k, r), P(k + 1, r); cm = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
            dx, dy = (q[0] - p[0]) / 2, (q[1] - p[1]) / 2; t = a0 + (a1 - a0) * (k + 0.5) / N
            L.obox(L.A("frame"), cm, (dx, dy), (math.cos(t) * 0.05, math.sin(t) * 0.05), 0, zt - 0.03, zt + 0.03)
    wall_a, wall_c = face(XW, -0.05), face(XE, -0.05)
    ledge = [wall_a] + [P(k / 2.0, r + 0.12) for k in range(2 * N + 1)] + [wall_c]
    slab("stone", ledge, ZL0, ZB0); slab("stone", ledge, ZB1, ZB1 + 0.20, top_key="coping")
    for (w, e) in ((wall_a, a), (wall_c, c)):
        Fr = L.Frame(w, e)
        L.fbox(L.A("stone"), Fr, 0.0, Fr.L, ZB0, ZB1, -0.10, 0.10)

def build(ctx, REP):
    REP["_Fs"] = ctx["Fs"]
    pavilion(REP); canopy(REP); steps(REP); tower(REP); bow(REP)
    del REP["_Fs"]
    REP["notes"].append("part2 pavilion/canopy/steps/tower/bow built")

def letters(coll, root, mats, REP):
    import bpy
    cu = bpy.data.curves.new("LWSN_SP_tmp_text", "FONT")
    cu.body = "LAWSON COMPUTER SCIENCE BUILDING"; cu.align_x = "CENTER"; cu.size = 0.40; cu.extrude = 0.0075
    ob = bpy.data.objects.new("LWSN_SP_tmp_text", cu); bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ys = [v.co.y for v in me.vertices]; xs = [v.co.x for v in me.vertices]
    y0 = min(ys); s = 0.28 / (max(ys) - y0); rt = CR + 0.02
    for v in me.vertices:
        x, y, z = v.co.x * s, (v.co.y - y0) * s, v.co.z
        phi = x / rt; rr = rt + 0.0075 + z
        X, Y = cpt(phi, rr); v.co = (X, Y, 5.45 - 0.14 + y)
    me.update(); me.materials.append(mats["metal"])
    out = bpy.data.objects.new("LWSN_SP_Canopy_Lettering", me); coll.objects.link(out); out.parent = root
    bpy.data.objects.remove(ob, do_unlink=True); bpy.data.curves.remove(cu)
    REP["lettering_width_m"] = round((max(xs) - min(xs)) * s, 3)
    return [out]
