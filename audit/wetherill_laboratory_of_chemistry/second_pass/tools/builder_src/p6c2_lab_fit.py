

def facing_of(fc):
    """Direction a person at a desk against face fc looks (towards the wall)."""
    if fc.axis == 'x':
        return 'W' if fc.sign > 0 else 'E'
    return 'S' if fc.sign > 0 else 'N'


def islands_perp(R, cab, top, fit):
    nI = max(1, int((R.U + 0.2) / 3.2))
    centres = [R.U0 + R.U * (k + 0.5) / nI for k in range(nI)]
    va0, vb0 = R.v0, R.V - 2.25
    if vb0 - va0 < 1.5:
        return False
    if nI == 1 and va0 < 1.55:
        if any(abs((p + q) / 2.0 - centres[0]) < 1.0 for (p, q) in R.doors(R.face('front'))):
            return False
    F = Frame(R, False)
    segs = split_run(va0, vb0)
    for i, wc in enumerate(centres):
        lr = []
        for g in (-1, 1):
            gap = (wc - 0.75 - R.U0) if g < 0 else (R.U1 - wc - 0.75)
            if (i > 0 if g < 0 else i < nI - 1) or gap >= 1.2:
                lr.append(g)
        for (sa, sb) in segs:
            island(F, R.zf, wc, sa, sb, cab, top, fit, lr, _h(R.key, i, round(sa, 1)))
    return True


def bookshelf(fit, fc, u0, u1, zf, zc, seed):
    h = min(2.0, zc - zf - 0.3)
    fc.box(fit, u0, u0 + 0.02, 0.0, 0.35, zf, zf + h, 'oak')
    fc.box(fit, u1 - 0.02, u1, 0.0, 0.35, zf, zf + h, 'oak')
    fc.box(fit, u0, u1, 0.0, 0.02, zf, zf + h, 'oak')
    nl = max(2, int(h / 0.4))
    k = seed
    for i in range(nl + 1):
        z = zf + 0.05 + i * (h - 0.07) / nl
        fc.box(fit, u0, u1, 0.0, 0.35, z, z + 0.02, 'oak')
        if i == nl:
            break
        u = u0 + 0.05
        while u < u1 - 0.3:
            k = (k * 31 + 7) % 1000
            w = 0.25 + (k % 5) * 0.08
            hb = 0.22 + (k % 3) * 0.04
            fc.box(fit, u, min(u + w, u1 - 0.05), 0.03, 0.28, z + 0.02, z + 0.02 + hb,
                   ('carton', 'wood_panel', 'instrument', 'teal')[k % 4])
            u += w + 0.05 + (k % 2) * 0.25


def office(R, fit):
    zf = R.zf
    for side in ('u0', 'u1'):
        fc = R.face(side)
        a, b = R.side_range(R.v0, R.V - 1.0)
        blocks = [(p - 0.35, q + 0.35) for (p, q) in R.doors(fc)]
        for (s, t) in free_iv(a, b, blocks):
            if t - s < 1.2:
                continue
            fc.box(fit, s, t, 0.0, 0.75, zf + 0.72, zf + 0.75, 'desk')
            fc.box(fit, s, s + 0.03, 0.0, 0.72, zf, zf + 0.72, 'desk')
            fc.box(fit, t - 0.03, t, 0.0, 0.72, zf, zf + 0.72, 'desk')
            fc.box(fit, s, t, 0.0, 0.02, zf + 0.30, zf + 0.72, 'desk')
            nseat = max(1, int((t - s) / 1.6))
            for k in range(nseat):
                u = s + (t - s) * (k + 0.5) / nseat
                fc.box(fit, u - 0.27, u + 0.27, 0.12, 0.15, zf + 0.86, zf + 1.18, 'instrument_dark')
                fc.box(fit, u - 0.04, u + 0.04, 0.13, 0.20, zf + 0.75, zf + 0.86, 'instrument_dark')
                p = fc.p(u, 1.05, 0.0)
                chair(fit, fit, fit, p[0], p[1], facing_of(fc), zf, 'seat')


def troffers(R, acc, z=None):
    z = (R.zc if z is None else z) - 0.012
    vlo = 2.45 if R.attic else (1.2 if R.win else 0.9)
    vhi = R.V - 0.9 if R.tv1 is None else min(R.V - 0.9, R.tv1)
    for u in grid(R.U0 + 0.9, R.U1 - 0.9, 2.4):
        for v in grid(vlo, vhi, 2.4):
            c = R.P(u, v)
            if any(in_rect(c[0], c[1], r) for r in R.avoid):
                continue
            a, b = R.P(u - 0.3, v - 0.6), R.P(u + 0.3, v + 0.6)
            x0, x1 = sorted((a[0], b[0]))
            y0, y1 = sorted((a[1], b[1]))
            if R.attic and not all(under_flat(x, y) for x in (x0, x1) for y in (y0, y1)):
                continue
            acc.poly([(x0, y0, z - 0.002), (x1, y0, z - 0.002), (x1, y1, z - 0.002), (x0, y1, z - 0.002)],
                     'light_panel', (0, 0, -1))
            acc.box(x0 - 0.03, y0 - 0.03, z, x1 + 0.03, y1 + 0.03, z + 0.01, 'frame')


def fit_room(R, A):
    cab, top, H, fit, lit = A
    troffers(R, lit)
    if R.kind == 'none':
        return
    zf = R.zf
    back = R.face('back')
    bl = [(p - 0.35, q + 0.35) for (p, q) in R.doors(back)]
    lo, hi = max(R.U0 + 0.1, R.hood[0]), min(R.U1 - 0.1, R.hood[1])
    if R.kind == 'office':
        office(R, fit)
        best = None
        for (a, b) in free_iv(max(lo, R.U0 + 0.8), min(hi, R.U1 - 0.8), bl):
            if b - a >= 0.8 and (best is None or b - a > best[1] - best[0]):
                best = (a, b)
        if best:
            bookshelf(fit, back, best[0], min(best[1], best[0] + 2.4), zf, R.zc, _h(R.key, 'bk'))
        return
    nh = 0
    for (a, b) in free_iv(lo, hi, bl):
        u = a
        while nh < 2 and b - u >= 1.5:
            fume_hood(H, back, u, u + 1.5, zf, R.zc)
            u += 1.55
            nh += 1
        wall_bench(R, back, u, b, cab, top, fit)
    if R.attic:
        wall_bench(R, R.face('front'), R.U0 + 0.1, R.U1 - 0.1, cab, top, fit, upper=False)
        if R.U > 3.6 and R.V > 4.4:
            island(Frame(R, True), zf, (0.65 + R.V - 0.88) / 2.0, R.U0 + 1.2, R.U1 - 1.2, cab, top, fit, (-1, 1),
                   _h(R.key, 'par'))
        return
    ok = R.islands and islands_perp(R, cab, top, fit)
    sides = [R.side_bench] if R.side_bench else ([] if ok else (['u0', 'u1'] if R.U >= 3.0 else ['u0']))
    for sd in sides:
        fc = R.face(sd)
        a, b = R.side_range(R.v0, R.V - 0.95)
        blk = [(p - 0.35, q + 0.35) for (p, q) in R.doors(fc)]
        for (s, t) in free_iv(a, b, blk):
            wall_bench(R, fc, s, t, cab, top, fit)
    # Lab wall architectural trim & fixtures on side walls (prevents bare blank walls in int_lab_n3/w3):
    # dark vinyl cove base, wall service raceway, dry-erase whiteboard + drying pegboard + safety sign
    for idx_s, sd in enumerate(('u0', 'u1')):
        fc = R.face(sd)
        a, b = R.side_range(0.15, R.V - 0.15)
        blk = [(p - 0.15, q + 0.15) for (p, q) in R.doors(fc)]
        for (s, t) in free_iv(a, b, blk):
            if t - s < 0.4:
                continue
            fc.box(fit, s, t, 0.0, 0.015, zf, zf + 0.10, 'base_dark')
            if sd not in sides:
                fc.box(fit, s, t, 0.0, 0.03, zf + 1.12, zf + 1.18, 'steel')          # lab utility/gas raceway
                if t - s >= 2.2:
                    um = (s + t) / 2.0
                    if idx_s == 0:
                        # Framed dry-erase whiteboard + marker tray
                        fc.box(fit, um - 0.95, um + 0.95, 0.0, 0.028, zf + 1.24, zf + 2.28, 'steel')
                        fc.box(fit, um - 0.91, um + 0.91, 0.022, 0.032, zf + 1.28, zf + 2.24, 'label_white')
                        fc.box(fit, um - 0.95, um + 0.95, 0.0, 0.08, zf + 1.22, zf + 1.25, 'steel')
                    else:
                        # Glassware drying pegboard + chemical safety placard + wall cabinet
                        fc.box(fit, um - 0.65, um + 0.25, 0.0, 0.035, zf + 1.26, zf + 2.06, 'phenolic')
                        for px in range(4):
                            for pz in range(3):
                                fc.box(fit, um - 0.56 + px * 0.22, um - 0.52 + px * 0.22, 0.035, 0.11,
                                       zf + 1.38 + pz * 0.24, zf + 1.41 + pz * 0.24, 'label_white')
                        fc.box(fit, um + 0.40, um + 0.85, 0.0, 0.025, zf + 1.45, zf + 1.95, 'accent_green')
                        fc.box(fit, um + 0.45, um + 0.80, 0.022, 0.030, zf + 1.62, zf + 1.88, 'label_white')
    if not R.win and R.v0 >= 1.5:
        fr = R.face('front')
        blk = [(p - 0.35, q + 0.35) for (p, q) in R.doors(fr)]
        for (s, t) in free_iv(R.U0 + 0.1, R.U1 - 0.1, blk):
            wall_bench(R, fr, s, t, cab, top, fit)


STORE_RACKS = [(5.1, 5.7, -30.0, -23.4), (5.1, 5.7, -21.6, -20.3), (13.1, 13.7, -27.0, -20.6),
               (7.3, 7.9, -28.8, -21.6), (9.3, 9.9, -28.8, -21.6)]


def store_racks(fit, zf):
    """Chemistry stores on the 1st floor below the Commons (ESTIMATE): steel shelving with cartons."""
    for (x0, x1, y0, y1) in STORE_RACKS:
        npost = max(1, int(math.ceil((y1 - y0) / 1.8)))
        for k in range(npost + 1):
            y = y0 + (y1 - y0) * k / npost
            for x in (x0, x1 - 0.04):
                fit.box(x, max(y0, y - 0.02), zf, x + 0.04, min(y1, y + 0.02), zf + 2.1, 'shelf')
        for zl in (0.12, 0.72, 1.32, 1.92):
            fit.box(x0, y0, zf + zl, x1, y1, zf + zl + 0.03, 'shelf')
            k = _h(x0, y0, zl)
            y = y0 + 0.05
            while y < y1 - 0.35:
                k = (k * 37 + 11) % 1000
                w = 0.3 + (k % 4) * 0.08
                if k % 5 != 0 and zl < 1.9:
                    fit.box(x0 + 0.04, y, zf + zl + 0.03, x1 - 0.04, min(y + w, y1 - 0.05),
                            zf + zl + 0.28 + (k % 3) * 0.08, 'carton')
                y += w + 0.04
