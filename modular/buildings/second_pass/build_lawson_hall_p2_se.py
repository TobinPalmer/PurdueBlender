# Lawson Hall second pass, part 2: SE pavilion (ashlar, storefront, band window under a segmental arch),
# curved entrance canopy with lettering, entrance steps, Tolopka Terrace, stone tower, south L3 bow bay.
import math
L = None   # set by the main builder
import build_lawson_hall_p1_walls as P1

se = P1.se; EF = P1.EF; SF = P1.SF; R = P1.RING
CC = (5.98, -3.204); CR = 7.704; CPHI = 1.0897          # canopy circle in the SE (u, n) frame

def add_mats(M):
    import bpy
    m = bpy.data.materials.new("LWSN_SP_PlazaPavers"); nt, b, out = L._bsdf(m)
    # red-brown pavers with grey bands on a 3.0 m square grid aligned to the SE (u, n) axes (photos 2006/2024)
    tc = nt.nodes.new("ShaderNodeTexCoord"); mxm = nt.nodes.new("ShaderNodeMath"); mxm.operation = "MAXIMUM"
    for k, ax in enumerate((P1.SE_T, P1.SE_N)):
        dp = nt.nodes.new("ShaderNodeVectorMath"); dp.operation = "DOT_PRODUCT"; dp.inputs[1].default_value = (ax[0], ax[1], 0.0)
        ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"; ad.inputs[1].default_value = 300.0
        md = nt.nodes.new("ShaderNodeMath"); md.operation = "MODULO"; md.inputs[1].default_value = 3.0
        lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0.35
        nt.links.new(tc.outputs["Object"], dp.inputs[0]); nt.links.new(dp.outputs["Value"], ad.inputs[0])
        nt.links.new(ad.outputs[0], md.inputs[0]); nt.links.new(md.outputs[0], lt.inputs[0]); nt.links.new(lt.outputs[0], mxm.inputs[k])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    mx.inputs[6].default_value = (0.33, 0.15, 0.10, 1); mx.inputs[7].default_value = (0.55, 0.52, 0.47, 1)
    nt.links.new(mxm.outputs[0], mx.inputs[0]); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.8; m.diffuse_color = (0.36, 0.2, 0.15, 1)
    M["pavers"] = m
    M["sframe"] = L.mat_plain("LWSN_SP_StorefrontFrame", (0.84, 0.84, 0.82), 0.35, 0.25)
    M["dframe"] = L.mat_plain("LWSN_SP_StorefrontDark", (0.045, 0.045, 0.05), 0.4, 0.5)
    M["fascia"] = L.mat_plain("LWSN_SP_CanopyFascia", (0.60, 0.55, 0.45), 0.55, 0.0, 0.04, 3.0)

def cpt(phi, r):
    return se(CC[0] + r * math.sin(phi), CC[1] + r * math.cos(phi))

def poly_xy(acc, pts, z, up=True):
    L.opoly(acc, [(p[0], p[1], z) for p in pts], (0, 0, 1 if up else -1))

def slab(key, pts, z0, z1, top_key=None):
    L.prism(L.A(key), L.cw(pts), z0, z1, top_key=top_key)

def pavilion(REP):
    F = L.Frame
    poly = [R[49], R[44], R[43], EF, SF, R[50]]
    slab("floor", poly, 0.0, P1.L1); slab("ceiling", poly, 4.94, 5.10, top_key="floor")
    # front EF->SF
    Ff = F(EF, SF); ops = []
    ops.append((0.12, 8.06, 0.90, 4.30))
    # storefront (2006/2024 photos): dark storefront frame, mullions and transom band; two pairs of white-framed
    # doors (wide stiles, top and bottom rails, vertical pulls) below the door head
    L.window(Ff, 0.12, 8.06, 0.90, 4.30, cols=1, transoms=(3.25,), sill=False, depth=0.25, glass="glass",
             frame="dframe", fr=0.08, mull=0.06)
    fa = L.A("sframe"); mt = L.A("metal"); dk = L.A("dframe")
    for us in (2.71, 3.40, 8.57, 9.26):                          # sidelight mullions, full height
        uf = 10.075 - us
        L.fbox(dk, Ff, uf - 0.035, uf + 0.035, 0.98, 4.22, 0.20, 0.285, top=False, bottom=False)
    for us in (3.95, 4.81, 5.67, 6.30, 7.16, 8.02):
        uf = 10.075 - us; wdt = 0.18 if us in (4.81, 7.16) else 0.12
        L.fbox(fa, Ff, uf - wdt / 2, uf + wdt / 2, 1.0, 3.16, 0.20, 0.285, top=False, bottom=False)
        L.fbox(dk, Ff, uf - 0.035, uf + 0.035, 3.28, 4.22, 0.20, 0.285, top=False, bottom=False)
    for us0, us1 in ((3.95, 5.67), (6.30, 8.02)):               # door top/bottom rails and vertical pull handles
        a, b = 10.075 - us1, 10.075 - us0; mc = (a + b) / 2
        L.fbox(fa, Ff, a, b, 1.0, 1.18, 0.20, 0.285)
        L.fbox(fa, Ff, a, b, 3.04, 3.16, 0.20, 0.285)
        for up in (mc - 0.215, mc + 0.19):
            L.fbox(mt, Ff, up, up + 0.025, 1.70, 2.60, 0.13, 0.17)
            for zz in (1.76, 2.50):
                L.fbox(mt, Ff, up, up + 0.025, zz, zz + 0.04, 0.17, 0.25, top=False, bottom=False)
    ops.append((0.505, 7.675, 6.75, 8.10))
    L.window(Ff, 0.505, 7.675, 6.75, 8.10, cols=8, sill=True, sill_h=0.2, blind=0.35)
    ops.append((0.2, 7.98, 8.10, 9.30, 0.08))                    # recessed panel under the segmental arch
    L.wall_run(Ff, 0.0, 10.25, ops, P1.T, lambda u, z: "ashlar", zbreaks=(4.30, 6.75, 8.10, 9.30))
    (ac, ar) = L.circle3((0.2, 8.45), (4.09, 9.30), (7.98, 8.45))
    a0 = math.atan2(8.45 - ar * 0 - ac[1], 0.2 - ac[0]); a1 = math.atan2(8.45 - ac[1], 7.98 - ac[0])
    pts = L.arc_pts(ac, ar, a0, a1, 24)
    outv = (-Ff.n.x, -Ff.n.y, 0.0); acc = L.A("ashlar"); sto = L.A("stone")
    for k in range(24):
        (u0, z0), (u1, z1) = pts[k], pts[k + 1]
        L.opoly(acc, [Ff.P(u0, -0.01, z0), Ff.P(u1, -0.01, z1), Ff.P(u1, -0.01, 9.30), Ff.P(u0, -0.01, 9.30)], outv)
        L.opoly(sto, [Ff.P(u0, -0.01, z0), Ff.P(u1, -0.01, z1), Ff.P(u1, 0.08, z1), Ff.P(u0, 0.08, z0)], (0, 0, -1))
        L.fbox(sto, Ff, u0, u1, min(z0, z1) - 0.0, max(z0, z1) + 0.22, -0.05, -0.01, top=True, bottom=False) if False else None
    # sides: south SF->P50, east P43->EF
    for (p0, p1, wa, wb, ul, salt) in ((SF, R[50], 1.55, 2.35, 0.6, 31), (R[43], EF, 0.33, 1.13, 2.05, 32)):
        Fs = F(p0, p1); so = []
        uc = Fs.L / 2
        so.append((uc - 0.54, uc + 0.54, 6.30, 8.10))
        L.window(Fs, uc - 0.54, uc + 0.54, 6.30, 8.10, blind=L.blind_frac(salt, 3), sill_h=0.2)
        so.append((wa, wb, 1.6, 3.6)); L.window(Fs, wa, wb, 1.6, 3.6, sill_h=0.2)
        L.wall_run(Fs, 0.0, 10.25, so, P1.T, lambda u, z: "ashlar", zbreaks=(4.30,))
        L.fbox(L.A("metal"), Fs, ul - 0.16, ul + 0.16, 2.75, 3.25, -0.18, -0.01)
        L.fbox(L.A("lantern"), Fs, ul - 0.12, ul + 0.12, 2.80, 3.20, -0.17, -0.02)
    # cornice / terrace guard
    prof = [(0, 10.25), (0.10, 10.32), (0.10, 10.50), (0.20, 10.58), (0.20, 10.82), (0.30, 10.90), (0.30, 11.05),
            (-0.30, 11.05), (-0.30, 10.0)]
    T1, T2, T3, T4 = P1.T1, P1.T2, P1.T3, P1.T4
    L.sweep_profile(L.A("stone"), [T1, R[43], EF, SF, R[50], T4], prof)
    terr = [T1, R[43], EF, SF, R[50], T4, T3, T2]
    slab("ceiling", terr, 9.70, 10.0, top_key="paving")

def canopy(REP):
    n = 48
    arc = [cpt(CPHI - 2 * CPHI * k / n, CR) for k in range(n + 1)]          # from the east end to the west end
    prof = [(0, 4.30), (0, 4.85), (-0.02, 4.85), (-0.02, 4.88), (0, 4.88), (0, 6.0), (-0.30, 6.0), (-0.30, 4.30), (0, 4.30)]
    L.sweep_profile(L.A("fascia"), arc, prof)
    inner = [cpt(CPHI - 2 * CPHI * k / n, CR - 0.05) for k in range(n + 1)]
    poly = inner + [R[50], SF, EF, R[43]]
    poly_xy(L.A("ceiling"), poly, 4.45, up=False)
    poly_xy(L.A("roof"), poly, 5.85, up=True)
    for k in range(1, 12):
        phi = CPHI * 0.9 - 2 * CPHI * 0.9 * k / 12
        c = cpt(phi, CR - 1.1)
        L.wbox(L.A("light"), c[0] - 0.12, c[0] + 0.12, c[1] - 0.12, c[1] + 0.12, 4.43, 4.45)

def steps(REP):
    pv = L.A("paving"); st = L.A("stone")
    land = [se(1.15, 2.35), SF, EF, se(10.82, 2.35), se(10.82, 4.3), se(1.15, 4.3)]
    slab("paving", land, 0.0, P1.L1)
    Fst = L.Frame(se(1.70, 4.3), se(10.30, 4.3))        # runs +u; right of travel = +n (outward), so use negative d
    for k in range(6):
        n0, n1 = 4.3 + 0.32 * k, 4.3 + 0.32 * (k + 1)
        top = P1.L1 - 0.1286 * (k + 1)
        L.fbox(pv, Fst, 0.0, 8.60, 0.0, top, n0 - 4.3, n1 - 4.3)
    for (u0, u1) in ((1.15, 1.70), (10.30, 10.82)):
        Fc = L.Frame(se(u0, 4.3), se(u1, 4.3))
        L.fbox(L.A("ashlar"), Fc, 0.0, u1 - u0, 0.0, 1.05, -1.95, 1.92)
        L.fbox(st, Fc, -0.03, u1 - u0 + 0.03, 1.05, 1.13, -1.98, 1.92)
    for ur in (4.81, 7.16):
        for k in range(4):
            nn = 4.45 + 0.55 * k; z = P1.L1 - 0.1286 * (k * 0.55 / 0.32) if k else P1.L1
            c = se(ur, nn)
            L.wbox(L.A("metal"), c[0] - 0.025, c[0] + 0.025, c[1] - 0.025, c[1] + 0.025, max(z, 0.0), max(z, 0.0) + 0.95)
        a = se(ur, 4.45); b = se(ur, 6.10)
        L.sweep_profile(L.A("metal"), [(a[0], a[1]), (b[0], b[1])], [(0.025, 1.83), (0.025, 1.87), (-0.025, 1.87), (-0.025, 1.83)]) if False else None
        Fr = L.Frame(se(ur - 0.025, 4.45), se(ur + 0.025, 4.45))
        acc = L.A("metal")
        for k in range(10):
            d0 = 0.165 * k; d1 = d0 + 0.165
            z0 = P1.L1 + 0.92 - 0.1286 * (d0 / 0.32); z1 = P1.L1 + 0.92 - 0.1286 * (d1 / 0.32)
            L.fbox(acc, Fr, 0.0, 0.05, min(z0, z1) - 0.02, max(z0, z1) + 0.02, -d1, -d0)

def tower(REP):
    T2, T3 = P1.T2, P1.T3
    B3 = (1.612, -33.512); B2 = (5.862, -29.282)
    F = L.Frame
    Ft = F(T2, T3); ops = [(1.2, 4.8, 10.0, 12.75)]
    L.window(Ft, 1.2, 4.8, 10.0, 12.75, cols=6, transoms=(12.0,), sill=False, depth=0.2)
    L.fbox(L.A("frame"), Ft, 2.88, 3.12, 10.0, 12.0, 0.15, 0.24, top=False, bottom=False)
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
    Fs = REP["_Fs"]
    def face(x, out):
        u = Fs.u_of_x(x); return Fs.P(u, -out, 0)[:2]
    a, b, c = face(-10.6, 0.3), face(-5.15, 1.2), face(0.3, 0.3)
    cen, r = L.circle3(a, b, c)
    a0 = math.atan2(a[1] - cen[1], a[0] - cen[0]); a1 = math.atan2(c[1] - cen[1], c[0] - cen[0])
    if a1 < a0: a1 += 2 * math.pi
    N = 8
    def P(k, rr):
        t = a0 + (a1 - a0) * k / N; return (cen[0] + rr * math.cos(t), cen[1] + rr * math.sin(t))
    rows = ((10.20, 10.97, "spandrel"), (10.97, 13.40, "glass"), (13.40, 14.55, "glass"))
    for k in range(N):
        p, q = P(k, r), P(k + 1, r); m = P(k + 0.5, r)
        out = (m[0] - cen[0], m[1] - cen[1], 0.0)
        for (z0, z1, key) in rows:
            L.opoly(L.A(key), [(p[0], p[1], z0), (q[0], q[1], z0), (q[0], q[1], z1), (p[0], p[1], z1)], out)
        p2, q2 = P(k, r - 0.18), P(k + 1, r - 0.18)
        L.opoly(L.A("curtain"), [(p2[0], p2[1], 11.0), (q2[0], q2[1], 11.0), (q2[0], q2[1], 13.35), (p2[0], p2[1], 13.35)], out)
    for k in range(N + 1):
        p = P(k, r); t = a0 + (a1 - a0) * k / N
        ax = (-math.sin(t) * 0.04, math.cos(t) * 0.04); ay = (math.cos(t) * 0.06, math.sin(t) * 0.06)
        L.obox(L.A("frame"), p, ax, ay, 0, 10.20, 14.55)
    for zt in (10.97, 13.40):
        for k in range(N):
            p, q = P(k, r), P(k + 1, r); cm = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
            dx, dy = (q[0] - p[0]) / 2, (q[1] - p[1]) / 2; t = a0 + (a1 - a0) * (k + 0.5) / N
            L.obox(L.A("frame"), cm, (dx, dy), (math.cos(t) * 0.05, math.sin(t) * 0.05), 0, zt - 0.03, zt + 0.03)
    wall_a, wall_c = face(-10.6, -0.05), face(0.3, -0.05)
    ledge = [wall_a] + [P(k / 2.0, r + 0.12) for k in range(2 * N + 1)] + [wall_c]
    slab("stone", ledge, 9.53, 10.20); slab("stone", ledge, 14.55, 14.75, top_key="coping")
    for (w, e) in ((wall_a, a), (wall_c, c)):
        out = (e[0] - cen[0], e[1] - cen[1], 0.0)
        L.wbox(L.A("stone"), min(w[0], e[0]) - 0.15, max(w[0], e[0]) + 0.15, min(w[1], e[1]), max(w[1], e[1]), 10.20, 14.55) if False else None
        Fr = L.Frame(w, e)
        L.fbox(L.A("stone"), Fr, 0.0, Fr.L, 10.20, 14.55, -0.10, 0.10)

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
