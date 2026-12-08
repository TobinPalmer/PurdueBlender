"""Hovde Hall second pass: geometry and material library (Rossen batch, 2026-12-07).

Faces are authored in the building frame (u, v, z): u along the long axis toward NW, v toward the NE front.
The map (u, v) -> local (x, y) is a reflection (det -1), so every face is emitted with its vertex order
reversed; the hint vector passed to face() is the desired outward direction in (u, v, z).
"""
import math
import bpy
import bmesh

U = (-0.6334, 0.7738)
V = (0.7738, 0.6334)


def W(u, v, z):
    return (u * U[0] + v * V[0], u * U[1] + v * V[1], z)


def to_uv(x, y):
    return (x * U[0] + y * U[1], x * V[0] + y * V[1])


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _norm(a):
    l = math.sqrt(_dot(a, a))
    return (a[0] / l, a[1] / l, a[2] / l) if l > 1e-12 else (0.0, 0.0, 1.0)


def newell(pts):
    nx = ny = nz = 0.0
    n = len(pts)
    for i in range(n):
        x1, y1, z1 = pts[i]
        x2, y2, z2 = pts[(i + 1) % n]
        nx += (y1 - y2) * (z1 + z2)
        ny += (z1 - z2) * (x1 + x2)
        nz += (x1 - x2) * (y1 + y2)
    return _norm((nx, ny, nz))


def autouv(pts, n):
    if abs(n[2]) > 0.9:
        return [(p[0], p[1]) for p in pts]
    t = _norm((-n[1], n[0], 0.0))
    b = _cross(n, t)
    return [(_dot(p, t), _dot(p, b)) for p in pts]


class MB:
    """Mesh accumulator. face(): independent vertices (flat). vert()/poly(): shared vertices (smooth parts)."""

    def __init__(self, name):
        self.name = name
        self.V, self.F, self.M, self.UV, self.S = [], [], [], [], []

    def face(self, pts, mat, hint=None, uv=None, smooth=False):
        if len(pts) < 3:
            return
        n = newell(pts)
        if hint is not None and _dot(n, hint) < 0:
            pts = pts[::-1]
            n = (-n[0], -n[1], -n[2])
            if uv is not None:
                uv = uv[::-1]
        uvs = uv if uv is not None else autouv(pts, n)
        b = len(self.V)
        order = list(range(len(pts)))[::-1]
        for i in order:
            self.V.append(W(*pts[i]))
        self.F.append(tuple(range(b, b + len(pts))))
        self.UV.append([uvs[i] for i in order])
        self.M.append(mat)
        self.S.append(smooth)

    def vert(self, p):
        self.V.append(W(*p))
        return len(self.V) - 1

    def poly(self, idx, mat, uv, smooth=True):
        """idx/uv authored counter-clockwise seen from outside in (u, v, z); reversed on emission."""
        self.F.append(tuple(idx[::-1]))
        self.UV.append(list(uv[::-1]))
        self.M.append(mat)
        self.S.append(smooth)


def build(mb, mats, coll, parent, merge=False):
    if not mb.F:
        return None
    me = bpy.data.meshes.new(mb.name)
    me.from_pydata(mb.V, [], mb.F)
    names = []
    for m in mb.M:
        if m not in names:
            names.append(m)
    for n in names:
        me.materials.append(mats[n])
    idx = {n: i for i, n in enumerate(names)}
    me.polygons.foreach_set("material_index", [idx[m] for m in mb.M])
    uvl = me.uv_layers.new(name="UVMap")
    flat = [c for f in mb.UV for p in f for c in p]
    uvl.data.foreach_set("uv", flat)
    me.polygons.foreach_set("use_smooth", mb.S)
    if merge:
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0002)
        bm.to_mesh(me)
        bm.free()
    me.update()
    ob = bpy.data.objects.new(mb.name, me)
    coll.objects.link(ob)
    ob.parent = parent
    return ob


# ---------------------------------------------------------------- primitives

def box(mb, u0, u1, v0, v1, z0, z1, mat, skip=""):
    """Axis-aligned box in (u, v, z). skip: any of 'uUvVzZ' (lower = min side, upper = max side)."""
    m = (lambda k: mat.get(k, mat.get("*"))) if isinstance(mat, dict) else (lambda k: mat)
    if "u" not in skip:
        mb.face([(u0, v0, z0), (u0, v1, z0), (u0, v1, z1), (u0, v0, z1)], m("u"), (-1, 0, 0))
    if "U" not in skip:
        mb.face([(u1, v0, z0), (u1, v1, z0), (u1, v1, z1), (u1, v0, z1)], m("U"), (1, 0, 0))
    if "v" not in skip:
        mb.face([(u0, v0, z0), (u1, v0, z0), (u1, v0, z1), (u0, v0, z1)], m("v"), (0, -1, 0))
    if "V" not in skip:
        mb.face([(u0, v1, z0), (u1, v1, z0), (u1, v1, z1), (u0, v1, z1)], m("V"), (0, 1, 0))
    if "z" not in skip:
        mb.face([(u0, v0, z0), (u1, v0, z0), (u1, v1, z0), (u0, v1, z0)], m("z"), (0, 0, -1))
    if "Z" not in skip:
        mb.face([(u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1)], m("Z"), (0, 0, 1))


def obox(mb, cu, cv, tu, tv, hl, hw, z0, z1, mat, skip=""):
    """Oriented box: centre (cu, cv), unit long axis (tu, tv), half length hl, half width hw."""
    nu, nv = -tv, tu
    c = [(cu - tu * hl - nu * hw, cv - tv * hl - nv * hw), (cu + tu * hl - nu * hw, cv + tv * hl - nv * hw),
         (cu + tu * hl + nu * hw, cv + tv * hl + nv * hw), (cu - tu * hl + nu * hw, cv - tv * hl + nv * hw)]
    sides = [((0, 1), (-nu, -nv)), ((1, 2), (tu, tv)), ((2, 3), (nu, nv)), ((3, 0), (-tu, -tv))]
    for k, ((a, b), h) in enumerate(sides):
        if str(k) in skip:
            continue
        mb.face([(c[a][0], c[a][1], z0), (c[b][0], c[b][1], z0), (c[b][0], c[b][1], z1), (c[a][0], c[a][1], z1)],
                mat, (h[0], h[1], 0))
    if "z" not in skip:
        mb.face([(p[0], p[1], z0) for p in c], mat, (0, 0, -1))
    if "Z" not in skip:
        mb.face([(p[0], p[1], z1) for p in c], mat, (0, 0, 1))


class Plane:
    """Local wall frame: a = along the wall, d = outward offset from the outer face (0) (negative = inward), z."""

    def __init__(self, axis, fixed, osign):
        self.axis, self.fixed, self.o = axis, fixed, osign

    def P(self, a, d, z):
        off = self.fixed + self.o * d
        return (a, off, z) if self.axis == "v" else (off, a, z)

    def nd(self, s=1.0):
        return (0, self.o * s, 0) if self.axis == "v" else (self.o * s, 0, 0)

    def na(self, s=1.0):
        return (s, 0, 0) if self.axis == "v" else (0, s, 0)


def lbox(mb, pl, a0, a1, d0, d1, z0, z1, mat, skip=""):
    """Box in a wall frame. skip letters: 'b' back (d0 side), 'f' front (d1), 'l' a0 end, 'r' a1 end, 'z' bottom, 'Z' top."""
    P = pl.P
    if "b" not in skip:
        mb.face([P(a0, d0, z0), P(a1, d0, z0), P(a1, d0, z1), P(a0, d0, z1)], mat, pl.nd(-1))
    if "f" not in skip:
        mb.face([P(a0, d1, z0), P(a1, d1, z0), P(a1, d1, z1), P(a0, d1, z1)], mat, pl.nd(1))
    if "l" not in skip:
        mb.face([P(a0, d0, z0), P(a0, d1, z0), P(a0, d1, z1), P(a0, d0, z1)], mat, pl.na(-1))
    if "r" not in skip:
        mb.face([P(a1, d0, z0), P(a1, d1, z0), P(a1, d1, z1), P(a1, d0, z1)], mat, pl.na(1))
    if "z" not in skip:
        mb.face([P(a0, d0, z0), P(a1, d0, z0), P(a1, d1, z0), P(a0, d1, z0)], mat, (0, 0, -1))
    if "Z" not in skip:
        mb.face([P(a0, d0, z1), P(a1, d0, z1), P(a1, d1, z1), P(a0, d1, z1)], mat, (0, 0, 1))


def lprism(mb, pl, poly_az, d0, d1, mat, back=False):
    """Extrude a polygon given in (a, z) of the wall plane from d0 to d1 (front face at d1)."""
    P = pl.P
    mb.face([P(a, d1, z) for a, z in poly_az], mat, pl.nd(1))
    if back:
        mb.face([P(a, d0, z) for a, z in poly_az], mat, pl.nd(-1))
    n = len(poly_az)
    cx = sum(p[0] for p in poly_az) / n
    cz = sum(p[1] for p in poly_az) / n
    for i in range(n):
        a1, z1 = poly_az[i]
        a2, z2 = poly_az[(i + 1) % n]
        ma, mz = (a1 + a2) / 2 - cx, (z1 + z2) / 2 - cz
        ea, ez = a2 - a1, z2 - z1
        na_, nz_ = ez, -ea
        if na_ * ma + nz_ * mz < 0:
            na_, nz_ = -na_, -nz_
        h = pl.na(na_)
        mb.face([P(a1, d0, z1), P(a2, d0, z2), P(a2, d1, z2), P(a1, d1, z1)], mat, (h[0], h[1], nz_))


def bands_split(z0, z1, bands, default):
    """Split [z0, z1] at band boundaries; bands = [(zb0, zb1, mat), ...]."""
    cuts = sorted(set([z0, z1] + [b[0] for b in bands if z0 < b[0] < z1] + [b[1] for b in bands if z0 < b[1] < z1]))
    out = []
    for i in range(len(cuts) - 1):
        za, zb = cuts[i], cuts[i + 1]
        if zb - za < 1e-6:
            continue
        zm = (za + zb) / 2
        m = default
        for b in bands:
            if b[0] <= zm < b[1]:
                m = b[2]
        out.append((za, zb, m))
    return out


def wall(mb, pl, a0, a1, z0, z1, th, holes=(), bands=(), omat="brick", imat="plaster", rmat=None, rdepth=0.2,
         caps="", inner=True):
    """Wall slab with rectangular openings (a0, a1, z0, z1). Outer face split by z bands. Reveals: outer rdepth in
    the band material (or rmat), the rest in imat."""
    P = pl.P
    hs = []
    for h in holes:
        ha0, ha1, hz0, hz1 = max(h[0], a0), min(h[1], a1), max(h[2], z0), min(h[3], z1)
        if ha1 - ha0 > 1e-4 and hz1 - hz0 > 1e-4:
            hs.append((ha0, ha1, hz0, hz1))
    xs = sorted(set([a0, a1] + [h[0] for h in hs] + [h[1] for h in hs]))
    for i in range(len(xs) - 1):
        xa, xb = xs[i], xs[i + 1]
        xm = (xa + xb) / 2
        solid = [(z0, z1)]
        for h in hs:
            if h[0] < xm < h[1]:
                nxt = []
                for (za, zb) in solid:
                    if h[3] <= za or h[2] >= zb:
                        nxt.append((za, zb))
                        continue
                    if h[2] > za:
                        nxt.append((za, h[2]))
                    if h[3] < zb:
                        nxt.append((h[3], zb))
                solid = nxt
        for (za, zb) in solid:
            for (qa, qb, m) in bands_split(za, zb, bands, omat):
                mb.face([P(xa, 0, qa), P(xb, 0, qa), P(xb, 0, qb), P(xa, 0, qb)], m, pl.nd(1))
            if inner:
                mb.face([P(xa, -th, za), P(xb, -th, za), P(xb, -th, zb), P(xa, -th, zb)], imat, pl.nd(-1))
    rd = min(rdepth, th)

    def rmat_at(z):
        if rmat:
            return rmat
        for b in bands:
            if b[0] <= z < b[1]:
                return b[2]
        return omat

    for (ha0, ha1, hz0, hz1) in hs:
        segs = [(0, -rd, None), (-rd, -th, imat)] if th > rd + 1e-4 else [(0, -th, None)]
        for (dA, dB, mm) in segs:
            if mm is None:
                for (qa, qb, m) in bands_split(hz0, hz1, bands, omat):
                    m = rmat or m
                    mb.face([P(ha0, dA, qa), P(ha0, dB, qa), P(ha0, dB, qb), P(ha0, dA, qb)], m, pl.na(1))
                    mb.face([P(ha1, dA, qa), P(ha1, dB, qa), P(ha1, dB, qb), P(ha1, dA, qb)], m, pl.na(-1))
                mt, mbot = rmat_at(hz1 - 1e-3), rmat_at(hz0 + 1e-3)
            else:
                mb.face([P(ha0, dA, hz0), P(ha0, dB, hz0), P(ha0, dB, hz1), P(ha0, dA, hz1)], mm, pl.na(1))
                mb.face([P(ha1, dA, hz0), P(ha1, dB, hz0), P(ha1, dB, hz1), P(ha1, dA, hz1)], mm, pl.na(-1))
                mt = mbot = mm
            if hz1 < z1 - 1e-4:
                mb.face([P(ha0, dA, hz1), P(ha1, dA, hz1), P(ha1, dB, hz1), P(ha0, dB, hz1)], mt, (0, 0, -1))
            if hz0 > z0 + 1e-4:
                mb.face([P(ha0, dA, hz0), P(ha1, dA, hz0), P(ha1, dB, hz0), P(ha0, dB, hz0)], mbot, (0, 0, 1))
    if "Z" in caps:
        mb.face([P(a0, 0, z1), P(a1, 0, z1), P(a1, -th, z1), P(a0, -th, z1)], caps_mat(bands, omat, z1), (0, 0, 1))
    if "z" in caps:
        mb.face([P(a0, 0, z0), P(a1, 0, z0), P(a1, -th, z0), P(a0, -th, z0)], caps_mat(bands, omat, z0 + 1e-3), (0, 0, -1))
    if "l" in caps:
        mb.face([P(a0, 0, z0), P(a0, -th, z0), P(a0, -th, z1), P(a0, 0, z1)], omat, pl.na(-1))
    if "r" in caps:
        mb.face([P(a1, 0, z0), P(a1, -th, z0), P(a1, -th, z1), P(a1, 0, z1)], omat, pl.na(1))


def caps_mat(bands, omat, z):
    for b in bands:
        if b[0] <= z < b[1] + 1e-6:
            return b[2]
    return omat


def poly_out(poly, closed):
    """Outward unit normals per segment for a polygon/polyline with the interior on the LEFT (CCW)."""
    n = len(poly)
    segs = n if closed else n - 1
    out = []
    for i in range(segs):
        a, b = poly[i], poly[(i + 1) % n]
        dx, dy = b[0] - a[0], b[1] - a[1]
        l = math.hypot(dx, dy)
        out.append((dy / l, -dx / l))
    return out


def ccw(poly):
    s = 0.0
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        s += x1 * y2 - x2 * y1
    return poly if s > 0 else poly[::-1]


def miter(poly, closed):
    """Per-vertex offset vectors (unit-offset miters) for interior-left polylines."""
    outs = poly_out(poly, closed)
    n = len(poly)
    res = []
    for i in range(n):
        if closed:
            n1, n2 = outs[i - 1], outs[i % len(outs)]
        else:
            n1 = outs[max(i - 1, 0)]
            n2 = outs[min(i, len(outs) - 1)]
        mx, my = n1[0] + n2[0], n1[1] + n2[1]
        l = math.hypot(mx, my)
        mx, my = mx / l, my / l
        s = 1.0 / max(mx * n1[0] + my * n1[1], 0.2)
        res.append((mx * s, my * s))
    return res


def sweep(mb, poly, closed, profile, mat, caps=True):
    """Sweep a (d, z) profile along an interior-left polyline. Profile ordered bottom-at-wall to top-at-wall."""
    mit = miter(poly, closed)
    outs = poly_out(poly, closed)
    n = len(poly)
    segs = n if closed else n - 1

    def O(i, k):
        d, z = profile[k]
        return (poly[i][0] + mit[i][0] * d, poly[i][1] + mit[i][1] * d, z)

    for s in range(segs):
        i, j = s, (s + 1) % n
        ou, ov = outs[s]
        for k in range(len(profile) - 1):
            dd = profile[k + 1][0] - profile[k][0]
            dz = profile[k + 1][1] - profile[k][1]
            hd, hz = dz, -dd
            mb.face([O(i, k), O(j, k), O(j, k + 1), O(i, k + 1)], mat, (ou * hd, ov * hd, hz))
    if caps and not closed:
        for (i, j) in ((0, 1), (n - 1, n - 2)):
            du, dv = poly[i][0] - poly[j][0], poly[i][1] - poly[j][1]
            pts = [O(i, k) for k in range(len(profile))]
            mb.face(pts, mat, (du, dv, 0))


def dentils(mb, p0, p1, out, z0, z1, depth, width, pitch, mat, d0=0.0, margin=0.1):
    """Row of dentil blocks along the segment p0->p1 on the outer face offset d0 (out = outward unit (u, v))."""
    du, dv = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(du, dv)
    tu, tv = du / L, dv / L
    n = int((L - 2 * margin) / pitch)
    if n < 1:
        return
    start = (L - (n - 1) * pitch) / 2
    for k in range(n):
        s = start + k * pitch
        cu = p0[0] + tu * s + out[0] * (d0 + depth / 2)
        cv = p0[1] + tv * s + out[1] * (d0 + depth / 2)
        obox(mb, cu, cv, tu, tv, width / 2, depth / 2, z0, z1, mat, skip="")


def lathe(mb, cu, cv, prof, nseg, mat, smooth=True, cap_top=False, cap_bot=False, ellip=(1.0, 1.0)):
    """Surface of revolution, profile [(r, z), ...] bottom to top. Shared vertices for smooth shading."""
    rings = []
    for (r, z) in prof:
        ring = []
        for k in range(nseg):
            a = 2 * math.pi * k / nseg
            ring.append(mb.vert((cu + r * ellip[0] * math.cos(a), cv + r * ellip[1] * math.sin(a), z)))
        rings.append(ring)
    for i in range(len(prof) - 1):
        z0, z1 = prof[i][1], prof[i + 1][1]
        for k in range(nseg):
            k2 = (k + 1) % nseg
            idx = [rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]]
            uv = [(k / nseg * 2.5, z0), ((k + 1) / nseg * 2.5, z0), ((k + 1) / nseg * 2.5, z1), (k / nseg * 2.5, z1)]
            mb.poly(idx, mat, uv, smooth)
    if cap_top:
        mb.poly(list(rings[-1]), mat, [(0, 0)] * nseg, False)
    if cap_bot:
        mb.poly(list(rings[0][::-1]), mat, [(0, 0)] * nseg, False)


def loft(mb, lo, hi, mat, hint_up=1.0):
    """Closed loft between two polygons (u, v, z) of equal length; polygons in the same winding."""
    pl2 = [(p[0], p[1]) for p in lo]
    s = 0.0
    for i in range(len(pl2)):
        x1, y1 = pl2[i]
        x2, y2 = pl2[(i + 1) % len(pl2)]
        s += x1 * y2 - x2 * y1
    sign = 1.0 if s > 0 else -1.0
    n = len(lo)
    for i in range(n):
        j = (i + 1) % n
        dx, dy = lo[j][0] - lo[i][0], lo[j][1] - lo[i][1]
        ou, ov = dy * sign, -dx * sign
        mb.face([lo[i], lo[j], hi[j], hi[i]], mat, (ou, ov, hint_up))


# ---------------------------------------------------------------- materials

def _node(nt, t, loc=(0, 0)):
    n = nt.nodes.new(t)
    n.location = loc
    return n


def _set(node, names, val):
    for nm in names if isinstance(names, (list, tuple)) else [names]:
        if nm in node.inputs:
            try:
                node.inputs[nm].default_value = val
                return True
            except Exception:
                pass
    return False


def new_mat(name, color=(0.8, 0.8, 0.8), rough=0.6, metal=0.0, emit=None, estr=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = _node(nt, "ShaderNodeOutputMaterial", (600, 0))
    bs = _node(nt, "ShaderNodeBsdfPrincipled", (300, 0))
    nt.links.new(bs.outputs[0], out.inputs[0])
    _set(bs, "Base Color", (*color, 1.0))
    _set(bs, "Roughness", rough)
    _set(bs, "Metallic", metal)
    if emit:
        _set(bs, ["Emission Color", "Emission"], (*emit, 1.0))
        _set(bs, "Emission Strength", estr)
    m.diffuse_color = (*color, 1.0)
    return m, nt, bs


def _uv(nt):
    tc = _node(nt, "ShaderNodeTexCoord", (-900, 0))
    return tc.outputs["UV"]


def _bump(nt, bs, height, strength=0.3, dist=0.02, invert=False):
    bp = _node(nt, "ShaderNodeBump", (100, -300))
    bp.inputs["Strength"].default_value = strength
    _set(bp, "Distance", dist)
    bp.invert = invert
    nt.links.new(height, bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])


def _mix_sockets(mx):
    """(factor, A, B, result) colour sockets of a ShaderNodeMix in RGBA mode, found by type, not by index."""
    fac = next((s for s in mx.inputs if s.name == "Factor" and s.type == "VALUE"), mx.inputs[0])
    cols = [s for s in mx.inputs if s.type == "RGBA"]
    res = [s for s in mx.outputs if s.type == "RGBA"]
    return fac, cols[0], cols[1], res[0]


def _noise_mix(nt, color_socket, c_var, scale=3.0, fac=0.25):
    nz = _node(nt, "ShaderNodeTexNoise", (-500, 300))
    nz.inputs["Scale"].default_value = scale
    mx = _node(nt, "ShaderNodeMix", (0, 200))
    mx.data_type = "RGBA"
    mx.blend_type = "MULTIPLY"
    f, a, b, r = _mix_sockets(mx)
    f.default_value = fac
    nt.links.new(color_socket, a)
    nt.links.new(nz.outputs["Color"], b)
    return r


def mat_brick(name, c1, c2, mortar, bw=0.215, rh=0.0677, msize=0.009, rough=0.85, bump=0.35, offset=0.5,
              noise=0.2):
    m, nt, bs = new_mat(name, c1, rough)
    br = _node(nt, "ShaderNodeTexBrick", (-500, 0))
    br.offset = offset
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = msize
    br.inputs["Brick Width"].default_value = bw
    br.inputs["Row Height"].default_value = rh
    _set(br, "Mortar Smooth", 0.1)
    _set(br, "Bias", 0.0)
    br.inputs["Color1"].default_value = (*c1, 1)
    br.inputs["Color2"].default_value = (*c2, 1)
    br.inputs["Mortar"].default_value = (*mortar, 1)
    nt.links.new(_uv(nt), br.inputs["Vector"])
    col = _noise_mix(nt, br.outputs["Color"], None, 4.0, noise) if noise > 0 else br.outputs["Color"]
    nt.links.new(col, bs.inputs["Base Color"])
    if bump > 0:
        _bump(nt, bs, br.outputs["Fac"], bump, 0.01, invert=True)
    return m


def mat_noise(name, color, rough=0.6, scale=6.0, fac=0.15, metal=0.0, bump=0.0):
    m, nt, bs = new_mat(name, color, rough, metal)
    rgb = _node(nt, "ShaderNodeRGB", (-500, 0))
    rgb.outputs[0].default_value = (*color, 1)
    col = _noise_mix(nt, rgb.outputs[0], None, scale, fac)
    nt.links.new(col, bs.inputs["Base Color"])
    if bump > 0:
        nz = _node(nt, "ShaderNodeTexNoise", (-500, -300))
        nz.inputs["Scale"].default_value = scale * 4
        _bump(nt, bs, nz.outputs["Fac"], bump, 0.005)
    return m


def mat_checker(name, c1, c2, size, rough=0.2):
    m, nt, bs = new_mat(name, c1, rough)
    ck = _node(nt, "ShaderNodeTexChecker", (-500, 0))
    ck.inputs["Scale"].default_value = 1.0 / size
    ck.inputs["Color1"].default_value = (*c1, 1)
    ck.inputs["Color2"].default_value = (*c2, 1)
    nt.links.new(_uv(nt), ck.inputs["Vector"])
    nt.links.new(_noise_mix(nt, ck.outputs["Color"], None, 8.0, 0.08), bs.inputs["Base Color"])
    return m


def mat_wave(name, color, color2, scale, rough=0.6, bump=0.4, axis="Y", wtype="BANDS", fac_noise=0.15, dist=0.02):
    """Wave texture pattern; used for tile courses, flush panelling, blinds."""
    m, nt, bs = new_mat(name, color, rough)
    wv = _node(nt, "ShaderNodeTexWave", (-500, 0))
    wv.wave_type = wtype
    wv.bands_direction = axis
    wv.inputs["Scale"].default_value = scale
    _set(wv, "Distortion", 0.0)
    _set(wv, "Detail", 0.0)
    nt.links.new(_uv(nt), wv.inputs["Vector"])
    ramp = _node(nt, "ShaderNodeMix", (-200, 0))
    ramp.data_type = "RGBA"
    f, a, b, r = _mix_sockets(ramp)
    a.default_value = (*color, 1)
    b.default_value = (*color2, 1)
    nt.links.new(wv.outputs["Fac"], f)
    nt.links.new(_noise_mix(nt, r, None, 5.0, fac_noise), bs.inputs["Base Color"])
    if bump > 0:
        _bump(nt, bs, wv.outputs["Fac"], bump, dist)
    return m


def mat_glass(name, trans=(0.5, 0.54, 0.56), refl=(0.85, 0.88, 0.92), base=0.12):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = _node(nt, "ShaderNodeOutputMaterial", (600, 0))
    tr = _node(nt, "ShaderNodeBsdfTransparent", (100, 100))
    tr.inputs["Color"].default_value = (*trans, 1)
    gl = _node(nt, "ShaderNodeBsdfGlossy", (100, -100))
    gl.inputs["Color"].default_value = (*refl, 1)
    _set(gl, "Roughness", 0.04)
    lw = _node(nt, "ShaderNodeLayerWeight", (-300, 200))
    lw.inputs["Blend"].default_value = 0.35
    add = _node(nt, "ShaderNodeMath", (-100, 200))
    add.operation = "ADD"
    add.use_clamp = True
    add.inputs[1].default_value = base
    nt.links.new(lw.outputs["Fresnel"], add.inputs[0])
    mix = _node(nt, "ShaderNodeMixShader", (350, 0))
    nt.links.new(add.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(gl.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    m.diffuse_color = (0.3, 0.35, 0.4, 0.5)
    try:
        m.blend_method = "BLEND"
    except Exception:
        pass
    return m


def make_materials():
    M = {}
    # r02 (r01 review M3): warmer red-brown units and a mortar closer in value to the brick, so the wall still reads
    # red-brown at distance (photo median hue ~22 deg, sat ~0.35); albedo mean with 18 % joints ~ sRGB (136, 99, 79).
    M["brick"] = mat_brick("HOVD2_Brick_Red", (0.30, 0.12, 0.058), (0.235, 0.09, 0.045), (0.30, 0.275, 0.24),
                           noise=0.12)
    M["brick_int"] = M["brick"]
    M["lime"] = mat_brick("HOVD2_Limestone_Ashlar", (0.62, 0.56, 0.42), (0.58, 0.52, 0.39), (0.50, 0.46, 0.36),
                          bw=1.25, rh=0.62, msize=0.006, rough=0.75, bump=0.2, noise=0.25)
    M["lime_s"] = mat_noise("HOVD2_Limestone_Smooth", (0.63, 0.57, 0.43), 0.7, 3.0, 0.2, bump=0.08)
    M["lime_c"] = mat_noise("HOVD2_Limestone_Carved", (0.60, 0.54, 0.40), 0.75, 8.0, 0.3, bump=0.3)
    M["soldier"] = mat_brick("HOVD2_Brick_Soldier_Course", (0.30, 0.12, 0.058), (0.235, 0.09, 0.045),
                             (0.30, 0.275, 0.24), bw=0.072, rh=0.215, offset=0.0, noise=0.12)
    M["tile"] = mat_wave("HOVD2_Roof_Barrel_Tile", (0.30, 0.078, 0.042), (0.20, 0.05, 0.03), 1.4, 0.72, 0.6,
                         axis="X", fac_noise=0.2, dist=0.04)
    M["ridge"] = mat_noise("HOVD2_Roof_Ridge_Tile", (0.25, 0.065, 0.036), 0.7, 4.0, 0.2)
    M["membrane"] = mat_noise("HOVD2_Roof_Membrane", (0.45, 0.45, 0.43), 0.8, 2.0, 0.15)
    M["frame"] = new_mat("HOVD2_Window_Frame_White", (0.74, 0.74, 0.71), 0.45)[0]
    M["glass"] = mat_glass("HOVD2_Glass")
    M["metal"] = new_mat("HOVD2_Metal_Dark", (0.06, 0.06, 0.06), 0.4, 0.8)[0]
    M["rail_white"] = new_mat("HOVD2_Railing_White", (0.78, 0.78, 0.75), 0.45)[0]
    M["unit"] = mat_noise("HOVD2_Rooftop_Unit", (0.55, 0.56, 0.55), 0.5, 3.0, 0.1, metal=0.3)
    M["door_ext"] = mat_noise("HOVD2_Door_Wood_Ext", (0.16, 0.08, 0.04), 0.45, 9.0, 0.25)
    M["bronze"] = new_mat("HOVD2_Bronze", (0.22, 0.14, 0.07), 0.35, 0.9)[0]
    M["step"] = mat_noise("HOVD2_Stair_Limestone", (0.60, 0.56, 0.47), 0.75, 5.0, 0.2, bump=0.1)
    # interior
    M["plaster"] = mat_noise("HOVD2_Plaster_Wall", (0.78, 0.75, 0.68), 0.9, 2.0, 0.06)
    M["ceiling"] = mat_brick("HOVD2_Ceiling_Tile", (0.84, 0.84, 0.81), (0.82, 0.82, 0.79), (0.55, 0.55, 0.53),
                             bw=0.61, rh=0.61, msize=0.012, rough=0.95, bump=0.1, offset=0.0, noise=0.05)
    M["ceil_plaster"] = mat_noise("HOVD2_Ceiling_Plaster", (0.86, 0.84, 0.78), 0.9, 2.0, 0.04)
    M["floor_office"] = mat_brick("HOVD2_Floor_Linoleum_Tile", (0.42, 0.33, 0.24), (0.38, 0.30, 0.22),
                                  (0.30, 0.24, 0.18), bw=0.305, rh=0.305, msize=0.004, rough=0.45, bump=0.05,
                                  offset=0.0, noise=0.12)
    M["terrazzo"] = mat_noise("HOVD2_Terrazzo_Corridor", (0.60, 0.57, 0.50), 0.3, 40.0, 0.25)
    M["marble"] = mat_checker("HOVD2_Lobby_Marble_Checker", (0.80, 0.78, 0.72), (0.16, 0.15, 0.14), 0.61, 0.15)
    M["carpet_blue"] = mat_noise("HOVD2_Carpet_Navy", (0.05, 0.07, 0.17), 1.0, 30.0, 0.2)
    M["carpet_red"] = mat_noise("HOVD2_Carpet_Burgundy", (0.22, 0.04, 0.05), 1.0, 30.0, 0.2)
    M["wood_dark"] = mat_wave("HOVD2_Wood_Dark_Walnut", (0.12, 0.06, 0.03), (0.08, 0.04, 0.02), 6.0, 0.4, 0.05,
                              axis="Y", wtype="BANDS", fac_noise=0.2)
    M["panel"] = mat_brick("HOVD2_Wood_Flush_Panelling", (0.13, 0.065, 0.035), (0.11, 0.055, 0.03),
                           (0.05, 0.025, 0.012), bw=0.40, rh=2.7, msize=0.004, rough=0.35, bump=0.1, offset=0.0,
                           noise=0.15)
    M["wood_mid"] = mat_noise("HOVD2_Wood_Oak_Furniture", (0.30, 0.18, 0.09), 0.5, 10.0, 0.2)
    M["steel"] = mat_noise("HOVD2_Steel_Grey_Furniture", (0.34, 0.35, 0.34), 0.5, 4.0, 0.08, metal=0.4)
    M["fabric"] = mat_noise("HOVD2_Chair_Fabric", (0.10, 0.12, 0.16), 0.9, 20.0, 0.1)
    M["leather"] = mat_noise("HOVD2_Leather_Brown", (0.16, 0.07, 0.035), 0.5, 12.0, 0.15)
    M["paper"] = new_mat("HOVD2_Paper_Books", (0.55, 0.50, 0.40), 0.8)[0]
    M["blind"] = mat_wave("HOVD2_Venetian_Blind", (0.86, 0.85, 0.80), (0.70, 0.69, 0.65), 12.0, 0.6, 0.2,
                          axis="Y", fac_noise=0.02, dist=0.005)
    M["light"] = new_mat("HOVD2_Ceiling_Light_Panel", (0.9, 0.9, 0.86), 0.5, emit=(1.0, 0.96, 0.88), estr=3.0)[0]
    M["lamp"] = new_mat("HOVD2_Lamp_Glow_Warm", (0.9, 0.85, 0.7), 0.5, emit=(1.0, 0.85, 0.6), estr=6.0)[0]
    M["brass"] = new_mat("HOVD2_Brass", (0.75, 0.55, 0.28), 0.3, 1.0)[0]
    M["radiator"] = mat_wave("HOVD2_Radiator", (0.70, 0.68, 0.62), (0.45, 0.44, 0.40), 5.0, 0.5, 0.4, axis="X")
    M["canvas"] = mat_noise("HOVD2_Portrait_Canvas", (0.10, 0.075, 0.05), 0.55, 3.0, 0.35)
    # painted half-length sitters on the lobby portraits (generic, subjects not identified): flat paint shapes
    M["skin"] = mat_noise("HOVD2_Portrait_Paint_Skin", (0.55, 0.38, 0.28), 0.5, 8.0, 0.15)
    M["suit"] = mat_noise("HOVD2_Portrait_Paint_Suit", (0.035, 0.035, 0.04), 0.55, 6.0, 0.2)
    M["suit2"] = mat_noise("HOVD2_Portrait_Paint_Suit_Grey", (0.12, 0.12, 0.125), 0.55, 6.0, 0.2)
    M["shirt"] = new_mat("HOVD2_Portrait_Paint_Shirt", (0.75, 0.74, 0.70), 0.5)[0]
    M["hair"] = mat_noise("HOVD2_Portrait_Paint_Hair_Grey", (0.30, 0.29, 0.27), 0.6, 12.0, 0.25)
    M["hair2"] = mat_noise("HOVD2_Portrait_Paint_Hair_Dark", (0.10, 0.07, 0.05), 0.6, 12.0, 0.25)
    M["tie"] = new_mat("HOVD2_Portrait_Paint_Tie", (0.25, 0.04, 0.05), 0.5)[0]
    M["photo"] = mat_noise("HOVD2_Framed_Photo", (0.35, 0.33, 0.30), 0.4, 15.0, 0.4)
    # r02 interior additions (r01 review T, L4, L5, IM3): reeded walnut panelling (reed pitch ~0.075 m, estimate),
    # restroom finishes, reception carpet/counter/upholstery, signage and lift trim
    M["panel_reed"] = mat_wave("HOVD2_Wood_Reeded_Panelling", (0.13, 0.065, 0.035), (0.085, 0.042, 0.022), 4.19,
                               0.35, 0.25, axis="X", fac_noise=0.15, dist=0.006)
    M["porcelain"] = new_mat("HOVD2_Porcelain_White", (0.82, 0.82, 0.80), 0.12)[0]
    M["partition"] = mat_noise("HOVD2_Toilet_Partition_Grey", (0.50, 0.49, 0.46), 0.4, 6.0, 0.05)
    M["wall_tile"] = mat_brick("HOVD2_Restroom_Wall_Tile", (0.80, 0.79, 0.74), (0.78, 0.77, 0.72), (0.62, 0.61, 0.58),
                               bw=0.15, rh=0.15, msize=0.003, rough=0.2, bump=0.05, offset=0.0, noise=0.04)
    M["floor_tile"] = mat_brick("HOVD2_Restroom_Floor_Tile", (0.42, 0.42, 0.40), (0.39, 0.39, 0.37),
                                (0.30, 0.30, 0.28), bw=0.30, rh=0.30, msize=0.004, rough=0.4, bump=0.05, offset=0.0,
                                noise=0.06)
    M["carpet_tan"] = mat_wave("HOVD2_Carpet_Tan_Linear", (0.36, 0.29, 0.20), (0.30, 0.24, 0.165), 2.0, 1.0, 0.05,
                               axis="X", fac_noise=0.3, dist=0.003)
    M["counter_top"] = new_mat("HOVD2_Counter_Top_Dark", (0.035, 0.033, 0.03), 0.25)[0]
    M["uph_cream"] = mat_noise("HOVD2_Upholstery_Cream", (0.66, 0.60, 0.48), 0.85, 25.0, 0.08)
    M["sign_dark"] = new_mat("HOVD2_Sign_Dark", (0.04, 0.04, 0.045), 0.35)[0]
    M["sign_white"] = new_mat("HOVD2_Sign_Letters_White", (0.85, 0.85, 0.82), 0.4)[0]
    M["stainless"] = new_mat("HOVD2_Stainless_Steel", (0.55, 0.55, 0.53), 0.3, 1.0)[0]
    M["mirror"] = new_mat("HOVD2_Mirror", (0.9, 0.9, 0.9), 0.03, 1.0)[0]
    M["base_wood"] = M["wood_dark"]
    return M
