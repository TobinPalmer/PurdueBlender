"""Turn plan sheets into interior primitives (system python). Output JSON read by build_interior.py (Blender)."""
import math, json, pymupdf

def vector_paths(pdf, disp_w, page=0, clip=None):
    """Paths of a CAD sheet in display pixels (page scaled so its width = disp_w)."""
    p = pymupdf.open(pdf)[page]; M = p.rotation_matrix; S = disp_w / p.rect.width
    out = []
    for g in p.get_drawings():
        items = []
        for it in g['items']:
            if it[0] == 'l': pts = [it[1], it[2]]
            elif it[0] == 'c': pts = [it[1], it[2], it[3], it[4]]
            elif it[0] == 're': r = it[1]; pts = [r.tl, r.tr, r.br, r.bl, r.tl]
            else: q = it[1]; pts = [q.ul, q.ur, q.lr, q.ll, q.ul]
            items.append((it[0], [tuple((a * M) * S) for a in pts]))
        if not items: continue
        xs = [q[0] for _, ps in items for q in ps]; ys = [q[1] for _, ps in items for q in ps]
        box = (min(xs), min(ys), max(xs), max(ys))
        if clip and not (box[0] >= clip[0] and box[1] >= clip[1] and box[2] <= clip[2] and box[3] <= clip[3]): continue
        out.append(dict(items=items, box=box, color=g.get('color'), width=round(g.get('width') or 0, 2)))
    return out

def split_doors(paths, small, labels=None, green=lambda c: c is not None and c[1] > 0.5 and c[0] < 0.3):
    """Segments by kind. Drops text/glyphs (tiny paths) and door swing arcs; door leaves come back separately."""
    segs, arcs, curves, greens = [], [], [], []
    for g in paths:
        x0, y0, x1, y1 = g['box']
        isg = green(g['color'])
        if max(x1 - x0, y1 - y0) < small and not isg: continue
        longest = max(math.dist(ps[0], ps[-1]) for _, ps in g['items'])
        if not isg and longest < small * 1.45 and min(x1 - x0, y1 - y0) <= small * 1.6 and max(x1 - x0, y1 - y0) < 60:
            for kind, ps in g['items']:  # stroked room-number text
                if labels is not None: labels.extend(zip(ps, ps[1:]) if kind != 'c' else [(ps[0], ps[3])])
            continue
        for kind, ps in g['items']:
            if kind == 'c':
                curves.append(ps)
                if math.dist(ps[0], ps[3]) < 24: arcs.append((ps[0], ps[3]))
                else:  # long curve = curved wall or desk row: sample it
                    bz = lambda t: tuple((1-t)**3*ps[0][i] + 3*(1-t)**2*t*ps[1][i] + 3*(1-t)*t*t*ps[2][i] + t**3*ps[3][i] for i in (0, 1))
                    q = [bz(k / 6) for k in range(7)]; segs.extend(zip(q, q[1:]))
            else:
                for a, b in zip(ps, ps[1:]):
                    (greens if isg else segs).append((a, b))
    walls, leaves = [], []
    ends = [(e, math.dist(a, b)) for a, b in arcs for e in (a, b)]
    for a, b in segs:
        L = math.dist(a, b)
        leaf = any(min(math.dist(a, e), math.dist(b, e)) < 1.6 and 0.5 * c < L < 0.95 * c for e, c in ends)
        (leaves if leaf else walls).append((a, b))
    return walls, leaves, curves, greens

def inpoly(p, poly):
    x, y = p; c = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c

def segdist(p, a, b):
    ax, ay = a; bx, by = b; dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((p[0] - ax) * dx + (p[1] - ay) * dy) / L))
    return math.hypot(p[0] - ax - t * dx, p[1] - ay - t * dy)

def polydist(p, poly):
    return min(segdist(p, a, b) for a, b in zip(poly, poly[1:] + poly[:1]))

def pieces(a, b, step):
    n = max(1, int(math.dist(a, b) / step) + 1)
    return [((a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n),
             (a[0] + (b[0] - a[0]) * (i + 1) / n, a[1] + (b[1] - a[1]) * (i + 1) / n)) for i in range(n)]

class Scene:
    def __init__(self): self.boxes = []; self.polys = []; self.cyl = []
    def wall(self, a, b, z0, z1, mat='wall', t=0.08, group='Int_Walls'):
        if math.dist(a, b) < 0.03: return
        self.boxes.append(dict(a=[round(a[0], 3), round(a[1], 3)], b=[round(b[0], 3), round(b[1], 3)],
                               t=t, z0=round(z0, 3), z1=round(z1, 3), mat=mat, g=group))
    def slab(self, outer, holes, z0, z1, mat='slab', group='Int_Slab'):
        self.polys.append(dict(outer=outer, holes=holes, z0=z0, z1=z1, mat=mat, g=group))
    def rect(self, x0, y0, x1, y1, z0, z1, mat, group):
        self.wall((x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2), z0, z1, mat, abs(y1 - y0), group)

    # --- stairs: p0 -> p1 is the walking line in metres
    def flight(self, p0, p1, width, z0, z1, group='Int_Stairs'):
        n = max(3, round((z1 - z0) / 0.17)); dx, dy = (p1[0] - p0[0]) / n, (p1[1] - p0[1]) / n
        h = (z1 - z0) / n
        for i in range(n):
            a = (p0[0] + dx * i, p0[1] + dy * i); b = (p0[0] + dx * (i + 1), p0[1] + dy * (i + 1))
            top = z0 + h * (i + 1)
            self.wall(a, b, max(z0, top - 0.32), top, 'stair', width, group)
        L = math.dist(p0, p1); nx, ny = -(p1[1] - p0[1]) / L, (p1[0] - p0[0]) / L
        for s in (-1, 1):
            for i in range(n):
                a = (p0[0] + dx * i + s * nx * width / 2, p0[1] + dy * i + s * ny * width / 2)
                b = (a[0] + dx, a[1] + dy); top = z0 + h * (i + 1)
                self.wall(a, b, top + 0.9, top + 0.96, 'rail', 0.06, group)

    def switchback(self, r, axis, landing_hi, z0, z1, group='Int_Stairs'):
        """r = (x0,y0,x1,y1) metres. Two flights side by side running along axis; landing at the high or low end."""
        x0, y0, x1, y1 = r; zm = (z0 + z1) / 2
        if axis == 'x':
            land = 1.4; w = (y1 - y0) / 2 - 0.08
            ya, yb = y0 + (y1 - y0) * 0.25, y0 + (y1 - y0) * 0.75
            far, near = (x1 - land, x0 + 0.9) if landing_hi else (x0 + land, x1 - 0.9)
            self.flight((near, ya), (far, ya), w, z0, zm, group)
            self.flight((far, yb), (near, yb), w, zm, z1, group)
            lx = (x1 - land, x1) if landing_hi else (x0, x0 + land)
            self.rect(lx[0], y0, lx[1], y1, zm - 0.22, zm, 'stair', group)
        else:
            land = 1.4; w = (x1 - x0) / 2 - 0.08
            xa, xb = x0 + (x1 - x0) * 0.25, x0 + (x1 - x0) * 0.75
            far, near = (y1 - land, y0 + 0.9) if landing_hi else (y0 + land, y1 - 0.9)
            self.flight((xa, near), (xa, far), w, z0, zm, group)
            self.flight((xb, far), (xb, near), w, zm, z1, group)
            ly = (y1 - land, y1) if landing_hi else (y0, y0 + land)
            self.rect(x0, ly[0], x1, ly[1], zm - 0.22, zm, 'stair', group)

    def elevator(self, r, z_floors, z_bot, z_top, door_side, group='Int_Elevators'):
        """Shaft with an opening and closed doors on door_side ('N','S','E','W') at every landing."""
        x0, y0, x1, y1 = r
        sides = dict(S=((x0, y0), (x1, y0)), N=((x0, y1), (x1, y1)), W=((x0, y0), (x0, y1)), E=((x1, y0), (x1, y1)))
        for s, (a, b) in sides.items():
            if s != door_side: self.wall(a, b, z_bot, z_top, 'core', 0.15, group); continue
            L = math.dist(a, b); u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); dw = min(1.1, L * 0.65)
            p = lambda d: (a[0] + u[0] * d, a[1] + u[1] * d)
            self.wall(a, p((L - dw) / 2), z_bot, z_top, 'core', 0.15, group)
            self.wall(p((L + dw) / 2), b, z_bot, z_top, 'core', 0.15, group)
            zs = sorted(z_floors)
            for i, z in enumerate(zs):
                nxt = zs[i + 1] if i + 1 < len(zs) else z_top
                self.wall(p((L - dw) / 2), p((L + dw) / 2), z + 2.2, nxt, 'core', 0.15, group)
                self.wall(p((L - dw) / 2), p(L / 2 - 0.02), z, z + 2.2, 'metal', 0.06, group)
                self.wall(p(L / 2 + 0.02), p((L + dw) / 2), z, z + 2.2, 'metal', 0.06, group)
        self.rect(x0 + 0.1, y0 + 0.1, x1 - 0.1, y1 - 0.1, z_floors[0] + 0.0, z_floors[0] + 0.05, 'metal', group)

    def dump(self, path, **extra):
        json.dump(dict(boxes=self.boxes, polys=self.polys, **extra), open(path, 'w'))
