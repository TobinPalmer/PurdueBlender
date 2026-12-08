


# ----------------------------------------------------------------------------------------------
# Laboratory fit-out kit: rooms in a (u, v) frame (v = depth from the window wall), wall benches,
# island benches, bench fume hoods, offices, store racks, troffer lights.
# The fit-out pattern (islands perpendicular to the windows, hoods on the corridor wall) is an
# ESTIMATE from public photos of Wetherill teaching and research labs (interior_layout.md "Labs").
# ----------------------------------------------------------------------------------------------

MATDEF['shelf'] = lambda n: mat_plain(n, (0.50, 0.51, 0.52), 0.45, 0.6)
MATDEF['instrument'] = lambda n: mat_plain(n, (0.78, 0.76, 0.70), 0.45)
MATDEF['instrument_dark'] = lambda n: mat_plain(n, (0.12, 0.13, 0.14), 0.4)
MATDEF['amber'] = lambda n: mat_plain(n, (0.35, 0.14, 0.03), 0.15)
MATDEF['reagent'] = lambda n: mat_plain(n, (0.80, 0.82, 0.84), 0.2)
MATDEF['strip_light'] = lambda n: mat_emit(n, (1.0, 0.93, 0.83), 3.2)
MATDEF['desk'] = lambda n: mat_plain(n, (0.52, 0.40, 0.27), 0.5, noise=0.06)
MATDEF['stool'] = lambda n: mat_plain(n, (0.06, 0.06, 0.07), 0.6)
MATDEF['carton'] = lambda n: mat_plain(n, (0.45, 0.33, 0.20), 0.85, noise=0.1)

_LINES = {}
FLAT_POLY = None


def lines_of(n):
    if n not in _LINES:
        L = list(corridor_lines(n))
        if n == 2:
            for s in (-1, 1):
                L.append(('x', s * LOBBY_W, -30.585, -20.075, [D(-22.5)]))
        _LINES[n] = L
    return _LINES[n]


def under_flat(x, y):
    """True where the attic ceiling is flat (at least KNEE_FLAT inside the roof wall line)."""
    global FLAT_POLY
    if FLAT_POLY is None:
        FLAT_POLY = offset_pts(RING_ROOF, -KNEE_FLAT - 0.05)
    return point_in_poly(x, y, FLAT_POLY)


def merge_iv(iv):
    out = []
    for a, b in sorted(iv):
        if out and a <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def free_iv(a, b, blocks):
    out, cur = [], a
    for (p, q) in merge_iv(blocks):
        if q <= cur or p >= b:
            continue
        if p > cur:
            out.append((cur, p))
        cur = max(cur, q)
    if cur < b:
        out.append((cur, b))
    return out


def grid(a, b, s):
    if b < a:
        return [(a + b) / 2.0] if b > a - 1.2 else []
    n = int((b - a) / s + 1e-6) + 1
    off = (b - a - (n - 1) * s) / 2.0
    return [a + off + k * s for k in range(n)]


class Room:
    def __init__(self, n, key, rect, front, win=True, kind=None, hood=None, v0=None, islands=True,
                 side_bench=None, attic=False, tv1=None, avoid=()):
        self.n, self.key, self.rect, self.front = n, key, rect, front
        x0, y0, x1, y1 = rect
        if front in 'SN':
            self.U0, self.U1, self.V = x0, x1, y1 - y0
        else:
            self.U0, self.U1, self.V = y0, y1, x1 - x0
        self.U = self.U1 - self.U0
        self.win, self.islands, self.attic, self.avoid = win, islands, attic, avoid
        self.kind = kind or ('office' if (islands and self.U < 3.2) else 'lab')
        self.hood = hood or (self.U0, self.U1)
        self.v0 = v0 if v0 is not None else (0.9 if win else 0.6)
        self.side_bench, self.tv1 = side_bench, tv1
        self.zf = FFL[n]
        self.zc = Z_FLAT_U if n == 5 else CEIL[n]

    def P(self, u, v):
        x0, y0, x1, y1 = self.rect
        f = self.front
        if f == 'S':
            return (u, y0 + v)
        if f == 'N':
            return (u, y1 - v)
        if f == 'W':
            return (x0 + v, u)
        return (x1 - v, u)

    def face(self, which):
        x0, y0, x1, y1 = self.rect
        f = self.front
        if which == 'back':
            return {'S': Face('y', y1, -1), 'N': Face('y', y0, 1), 'W': Face('x', x1, -1), 'E': Face('x', x0, 1)}[f]
        if which == 'front':
            return {'S': Face('y', y0, 1), 'N': Face('y', y1, -1), 'W': Face('x', x0, 1), 'E': Face('x', x1, -1)}[f]
        if f in 'SN':
            return Face('x', x0, 1) if which == 'u0' else Face('x', x1, -1)
        return Face('y', y0, 1) if which == 'u0' else Face('y', y1, -1)

    def side_range(self, va, vb):
        k = 1 if self.front in 'SN' else 0
        p, q = self.P(self.U0, va)[k], self.P(self.U0, vb)[k]
        return min(p, q), max(p, q)

    def doors(self, fc):
        out = []
        for (ax, c, a, b, ents) in lines_of(self.n):
            if ax != fc.axis or abs(c - fc.c) > 0.13:
                continue
            for e in ents:
                if a + 0.1 < e[0] and e[1] < b - 0.1:
                    out.append((e[0], e[1]))
        return out


class Frame:
    """Island frame: w across the island, s along it (s = v for perpendicular, s = u for parallel islands)."""

    def __init__(self, R, swap):
        self.R, self.swap = R, swap

    def P(self, w, s):
        return self.R.P(s, w) if self.swap else self.R.P(w, s)

    def box(self, acc, w0, w1, s0, s1, z0, z1, mat):
        a, b = self.P(w0, s0), self.P(w1, s1)
        acc.box(a[0], a[1], z0, b[0], b[1], z1, mat)


def bottles(acc, fc, u0, u1, d, z, seed):
    k = seed
    u = u0 + 0.15 + (k % 5) * 0.08
    while u < u1 - 0.25:
        k = (k * 37 + 11) % 1000
        for j in range(2 + k % 3):
            r = 0.028 + ((k + j) % 3) * 0.008
            if u + 2 * r > u1 - 0.05:
                break
            h = 0.12 + ((k + 2 * j) % 4) * 0.035
            p = fc.p(u + r, d, 0.0)
            acc.cyl(p[0], p[1], z, z + h, r, ('amber', 'reagent', 'glass')[(k + j) % 3], 6)
            u += 2 * r + 0.025
        u += 0.6 + (k % 4) * 0.2


def stool(acc, x, y, zf):
    acc.cyl(x, y, zf, zf + 0.03, 0.21, 'stool', 6)
    acc.cyl(x, y, zf + 0.03, zf + 0.60, 0.025, 'steel', 4, cap=False)
    acc.cyl(x, y, zf + 0.60, zf + 0.65, 0.17, 'stool', 8)


def wall_bench(R, fc, u0, u1, cab, top, fit, upper=True):
    zf = R.zf
    if u1 - u0 < 0.6:
        return
    fc.box(cab, u0 + 0.02, u1 - 0.02, 0.06, 0.58, zf, zf + 0.10, 'black_mat')
    fc.box(cab, u0, u1, 0.0, 0.62, zf + 0.10, zf + 0.86, 'casework')
    nd = max(1, int(round((u1 - u0) / 0.6)))
    for k in range(1, nd):
        u = u0 + (u1 - u0) * k / nd
        fc.box(cab, u - 0.004, u + 0.004, 0.62, 0.624, zf + 0.12, zf + 0.84, 'black_mat')
    fc.box(top, u0, u1, 0.0, 0.65, zf + 0.86, zf + 0.90, 'phenolic')
    fc.box(top, u0, u1, 0.0, 0.015, zf + 0.90, zf + 1.05, 'phenolic')
    if not upper:
        bottles(fit, fc, u0, u1, 0.45, zf + 0.90, _h(R.key, round(u0, 1), 'k'))
        return
    levels = [zl for zl in ((1.45,) if R.attic else (1.45, 1.85)) if zf + zl + 0.35 < R.zc]
    for zl in levels:
        fc.box(fit, u0, u1, 0.0, 0.30, zf + zl, zf + zl + 0.02, 'shelf')
        bottles(fit, fc, u0, u1, 0.15, zf + zl + 0.02, _h(R.key, round(u0, 1), zl))
    if levels:
        ns = max(1, int((u1 - u0) / 1.2))
        for k in range(ns + 1):
            u = u0 + 0.03 + (u1 - u0 - 0.06) * k / ns
            fc.box(fit, u - 0.012, u + 0.012, 0.0, 0.02, zf + 1.05, zf + levels[-1] + 0.25, 'steel')


def island(F, zf, wc, sa, sb, cab, top, fit, stools_lr, seed):
    """Island bench centred on w = wc from s = sa to sb; cup sink at the sb (aisle) end."""
    F.box(cab, wc - 0.70, wc + 0.70, sa + 0.05, sb - 0.05, zf, zf + 0.10, 'black_mat')
    F.box(cab, wc - 0.75, wc + 0.75, sa, sb, zf + 0.10, zf + 0.86, 'casework')
    nr = max(1, int(round((sb - sa) / 0.9)))
    for k in range(1, nr):
        s = sa + (sb - sa) * k / nr
        for g in (-1, 1):
            F.box(cab, wc + g * 0.75, wc + g * 0.754, s - 0.004, s + 0.004, zf + 0.12, zf + 0.84, 'black_mat')
    F.box(top, wc - 0.78, wc + 0.78, sa - 0.03, sb + 0.03, zf + 0.86, zf + 0.90, 'phenolic')
    se = sb - 0.5
    F.box(fit, wc - 0.06, wc + 0.06, sa, se, zf + 0.90, zf + 1.15, 'casework')
    for zl in (1.25, 1.68):
        F.box(fit, wc - 0.19, wc + 0.19, sa + 0.05, se, zf + zl, zf + zl + 0.025, 'shelf')
    for s in (sa + 0.08, (sa + se) / 2.0, se - 0.03):
        F.box(fit, wc - 0.015, wc + 0.015, s - 0.015, s + 0.015, zf + 1.15, zf + 1.71, 'steel')
    F.box(fit, wc - 0.16, wc + 0.16, sb - 0.42, sb - 0.12, zf + 0.900, zf + 0.906, 'steel')       # cup sink
    p = F.P(wc, sb - 0.45)
    fit.cyl(p[0], p[1], zf + 0.90, zf + 1.22, 0.012, 'steel', 6, cap=False)                      # gooseneck
    for g in (-1, 1):
        k = _h(seed, g)
        s = sa + 0.3
        while s < se - 0.6:
            k = (k * 37 + 11) % 1000
            if k % 4 == 0:
                # Detailed benchtop analytical instrument: stepped chassis, recessed dark LCD display & keypad
                w = 0.36 + (k % 3) * 0.10
                ih = 0.22 + (k % 4) * 0.06
                wa, wb = sorted((wc + g * 0.24, wc + g * 0.62))
                F.box(fit, wa, wb, s, s + w, zf + 0.90, zf + 0.90 + ih, ('instrument', 'instrument_dark')[k % 2])
                F.box(fit, wa + 0.02, wb - 0.02, s + 0.03, s + w - 0.03, zf + 0.90 + ih, zf + 0.90 + ih + 0.04, 'steel')
                face_w = wb if g > 0 else wa
                F.box(fit, face_w - 0.015, face_w + 0.015, s + 0.05, s + w * 0.58, zf + 0.90 + ih * 0.42,
                      zf + 0.90 + ih * 0.86, 'display')
                s += w + 0.32
            elif k % 4 == 1:
                for j in range(2 + k % 3):
                    q = F.P(wc + g * 0.1, s + j * 0.09)
                    fit.cyl(q[0], q[1], zf + 1.275, zf + 1.415 + (j % 2) * 0.05, 0.035,
                            ('amber', 'reagent', 'glass')[(k + j) % 3], 6)
                s += 0.6
            else:
                s += 0.45
    for g in stools_lr:
        for t in (0.3, 0.7):
            q = F.P(wc + g * 1.1, sa + (sb - sa) * t)
            stool(fit, q[0], q[1], zf)


def split_run(a, b, smax=5.6, gap=1.2):
    L = b - a
    n = max(1, int(math.ceil((L + gap) / (smax + gap))))
    s = (L - (n - 1) * gap) / n
    return [(a + k * (s + gap), a + k * (s + gap) + s) for k in range(n)]
