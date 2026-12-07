# Lawson Hall second-pass builder library (geometry accumulators, wall runs, windows, materials).
# Pure bpy/mathutils; deterministic. Imported by build_lawson_hall_second_pass.py.
import bpy, math
from mathutils import Vector

# ---------------------------------------------------------------- accumulators
class Acc:
    def __init__(self):
        self.v = []; self.f = []; self.uv = []
    def poly(self, pts, uvs=None):
        i = len(self.v)
        self.v.extend([tuple(p) for p in pts])
        self.f.append(list(range(i, i + len(pts))))
        self.uv.append(list(uvs) if uvs else [(p[0], p[1] if len(p) < 3 else p[2]) for p in pts])

ACC = {}
OPEN = []   # (Frame, u0, u1, z0, z1) for every cut opening (reveal / interior audit)
def A(key):
    if key not in ACC:
        ACC[key] = Acc()
    return ACC[key]

def flush(coll, root, mats, prefix="LWSN_SP_", flip=True):
    """One mesh per key. Builders emit faces wound inward; flip=True reverses every face (and its UVs)
    so that the saved normals face outward."""
    made = []
    for key in sorted(ACC):
        a = ACC[key]
        if not a.f:
            continue
        faces = [list(reversed(f)) for f in a.f] if flip else a.f
        uvs_all = [list(reversed(u)) for u in a.uv] if flip else a.uv
        me = bpy.data.meshes.new(prefix + key)
        me.from_pydata(a.v, [], faces)
        uvl = me.uv_layers.new(name="UVMap")
        for poly, uvs in zip(me.polygons, uvs_all):
            for li, uv in zip(poly.loop_indices, uvs):
                uvl.data[li].uv = uv
        me.materials.append(mats[key.split("@")[0]])
        me.validate(clean_customdata=False)
        me.update()
        ob = bpy.data.objects.new(prefix + key, me)
        coll.objects.link(ob)
        ob.parent = root
        made.append(ob)
    ACC.clear()
    return made

# ---------------------------------------------------------------- frames
class Frame:
    """Wall run frame: u along p0->p1, d inward (right of travel for a clockwise ring), z up."""
    def __init__(self, p0, p1, uoff=0.0):
        self.p0 = Vector((p0[0], p0[1])); d = Vector((p1[0] - p0[0], p1[1] - p0[1]))
        self.L = d.length; self.t = d / self.L
        self.n = Vector((self.t.y, -self.t.x)); self.uoff = uoff
    def P(self, u, d, z):
        q = self.p0 + self.t * u + self.n * d
        return (q.x, q.y, z)
    def u_of_x(self, x): return (x - self.p0.x) / self.t.x
    def u_of_y(self, y): return (y - self.p0.y) / self.t.y

def fbox(acc, F, u0, u1, z0, z1, d0, d1, top=True, bottom=True):
    P = F.P; uo = F.uoff
    acc.poly([P(u0, d0, z0), P(u1, d0, z0), P(u1, d0, z1), P(u0, d0, z1)], [(uo+u0, z0), (uo+u1, z0), (uo+u1, z1), (uo+u0, z1)])
    acc.poly([P(u1, d1, z0), P(u0, d1, z0), P(u0, d1, z1), P(u1, d1, z1)], [(uo+u1, z0), (uo+u0, z0), (uo+u0, z1), (uo+u1, z1)])
    acc.poly([P(u0, d1, z0), P(u0, d0, z0), P(u0, d0, z1), P(u0, d1, z1)], [(d1, z0), (d0, z0), (d0, z1), (d1, z1)])
    acc.poly([P(u1, d0, z0), P(u1, d1, z0), P(u1, d1, z1), P(u1, d0, z1)], [(d0, z0), (d1, z0), (d1, z1), (d0, z1)])
    if top:
        acc.poly([P(u0, d0, z1), P(u1, d0, z1), P(u1, d1, z1), P(u0, d1, z1)], [(uo+u0, d0), (uo+u1, d0), (uo+u1, d1), (uo+u0, d1)])
    if bottom:
        acc.poly([P(u0, d1, z0), P(u1, d1, z0), P(u1, d0, z0), P(u0, d0, z0)], [(uo+u0, d1), (uo+u1, d1), (uo+u1, d0), (uo+u0, d0)])

def wbox(acc, x0, x1, y0, y1, z0, z1):
    # Frame along +x at y1: its d axis points to -y, so d 0..(y1-y0) spans y1 down to y0.
    F = Frame((x0, y1), (x1, y1))
    fbox(acc, F, 0, x1 - x0, z0, z1, 0, y1 - y0)

def newell(pts):
    nx = ny = nz = 0.0
    for i in range(len(pts)):
        a = pts[i]; b = pts[(i + 1) % len(pts)]
        nx += (a[1] - b[1]) * (a[2] + b[2]); ny += (a[2] - b[2]) * (a[0] + b[0]); nz += (a[0] - b[0]) * (a[1] + b[1])
    return (nx, ny, nz)

def opoly(acc, pts, out, uvs=None):
    """Add a polygon wound INWARD (pre-flip) relative to the outward direction `out`."""
    n = newell(pts)
    if n[0] * out[0] + n[1] * out[1] + n[2] * out[2] > 0:
        pts = list(reversed(pts)); uvs = list(reversed(uvs)) if uvs else None
    acc.poly(pts, uvs)

def cw(pts):
    """Return the xy polygon in clockwise order (negative signed area)."""
    s = 0.0
    for i in range(len(pts)):
        a = pts[i]; b = pts[(i + 1) % len(pts)]
        s += a[0] * b[1] - b[0] * a[1]
    return list(pts) if s < 0 else list(reversed(pts))

def obox(acc, center, ax, ay, hz, z0, z1):
    """Oriented box: center xy, half-axis vectors ax, ay (xy tuples), z0..z1."""
    cx, cy = center
    c = [(cx - ax[0] - ay[0], cy - ax[1] - ay[1]), (cx + ax[0] - ay[0], cy + ax[1] - ay[1]),
         (cx + ax[0] + ay[0], cy + ax[1] + ay[1]), (cx - ax[0] + ay[0], cy - ax[1] + ay[1])]
    prism(acc, cw(c), z0, z1)

def prism(acc, pts, z0, z1, side=True, top=True, bottom=True, top_key=None):
    """Extrude a closed xy polygon between z0 and z1."""
    n = len(pts)
    if side:
        s = 0.0
        for i in range(n):
            a = pts[i]; b = pts[(i + 1) % n]
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            acc.poly([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], [(s, z0), (s+L, z0), (s+L, z1), (s, z1)])
            s += L
    if top:
        (A(top_key) if top_key else acc).poly([(p[0], p[1], z1) for p in pts], [(p[0], p[1]) for p in pts])
    if bottom:
        acc.poly([(p[0], p[1], z0) for p in reversed(pts)], [(p[0], p[1]) for p in reversed(pts)])

# ---------------------------------------------------------------- walls
def wall_run(F, z0, z1, opens, thick, mat_fn, zbreaks=(), ubreaks=(), d0=-0.01, cap=True, reveal_key=None, inner=True):
    us = {0.0, F.L}; zs = {z0, z1}
    ops = []
    for o in opens:
        a = max(0.0, o[0]); b = min(F.L, o[1]); c = max(z0, o[2]); d = min(z1, o[3])
        rd = o[4] if len(o) > 4 else thick
        if b - a > 1e-4 and d - c > 1e-4:
            ops.append((a, b, c, d, rd)); us |= {a, b}; zs |= {c, d}
            if rd >= thick:
                OPEN.append((F, a, b, c, d))
    for z in zbreaks:
        if z0 < z < z1: zs.add(z)
    for u in ubreaks:
        if 0 < u < F.L: us.add(u)
    us = sorted(us); zs = sorted(zs); P = F.P; uo = F.uoff
    for i in range(len(us) - 1):
        ua, ub = us[i], us[i + 1]
        if ub - ua < 1e-5: continue
        for j in range(len(zs) - 1):
            za, zb = zs[j], zs[j + 1]
            if zb - za < 1e-5: continue
            hit = [o for o in ops if ua >= o[0] - 1e-6 and ub <= o[1] + 1e-6 and za >= o[2] - 1e-6 and zb <= o[3] + 1e-6]
            key = mat_fn((ua + ub) / 2, (za + zb) / 2)
            ac = A(key)
            if hit:
                rd = hit[0][4]
                if rd < thick:   # shallow recess: back face at rd, inner face kept
                    ac.poly([P(ua, rd, za), P(ub, rd, za), P(ub, rd, zb), P(ua, rd, zb)], [(uo+ua, za), (uo+ub, za), (uo+ub, zb), (uo+ua, zb)])
                    if inner:
                        ac.poly([P(ub, thick, za), P(ua, thick, za), P(ua, thick, zb), P(ub, thick, zb)], [(uo+ub, za), (uo+ua, za), (uo+ua, zb), (uo+ub, zb)])
                continue
            ac.poly([P(ua, d0, za), P(ub, d0, za), P(ub, d0, zb), P(ua, d0, zb)], [(uo+ua, za), (uo+ub, za), (uo+ub, zb), (uo+ua, zb)])
            if inner:
                ac.poly([P(ub, thick, za), P(ua, thick, za), P(ua, thick, zb), P(ub, thick, zb)], [(uo+ub, za), (uo+ua, za), (uo+ua, zb), (uo+ub, zb)])
    for (a, b, c, d, rd) in ops:
        rk = reveal_key or mat_fn((a + b) / 2, c - 0.05 if c - 0.05 > z0 else c + 0.01)
        ac = A(rk); th = min(rd, thick)
        ac.poly([P(a, d0, c), P(a, th, c), P(a, th, d), P(a, d0, d)], [(d0, c), (th, c), (th, d), (d0, d)])
        ac.poly([P(b, th, c), P(b, d0, c), P(b, d0, d), P(b, th, d)], [(th, c), (d0, c), (d0, d), (th, d)])
        ac.poly([P(a, d0, c), P(b, d0, c), P(b, th, c), P(a, th, c)], [(uo+a, d0), (uo+b, d0), (uo+b, th), (uo+a, th)])
        ac.poly([P(a, th, d), P(b, th, d), P(b, d0, d), P(a, d0, d)], [(uo+a, th), (uo+b, th), (uo+b, d0), (uo+a, d0)])
    if cap:
        A(mat_fn(F.L / 2, z1 - 0.01)).poly([P(0, d0, z1), P(F.L, d0, z1), P(F.L, thick, z1), P(0, thick, z1)])

def coping(F, ztop, thick, h=0.07, over=0.05, ext0=0.0, ext1=0.0, key="coping"):
    fbox(A(key), F, -ext0, F.L + ext1, ztop - 0.005, ztop + h, -over - 0.01, thick + over)

# ---------------------------------------------------------------- windows
def window(F, u0, u1, zb, zt, cols=1, transoms=(), depth=0.15, fr=0.065, mull=0.05, sill=True,
           blind=None, glass="glass", frame="frame", sill_key="stone", sill_h=0.33, curtain=False):
    P = F.P
    A(glass).poly([P(u0, depth, zb), P(u1, depth, zb), P(u1, depth, zt), P(u0, depth, zt)])
    fa = A(frame); dA = depth - 0.05; dB = depth + 0.035
    fbox(fa, F, u0, u1, zb, zb + fr, dA, dB)
    fbox(fa, F, u0, u1, zt - fr, zt, dA, dB)
    fbox(fa, F, u0, u0 + fr, zb + fr, zt - fr, dA, dB, top=False, bottom=False)
    fbox(fa, F, u1 - fr, u1, zb + fr, zt - fr, dA, dB, top=False, bottom=False)
    for k in range(1, cols):
        uc = u0 + (u1 - u0) * k / cols
        fbox(fa, F, uc - mull / 2, uc + mull / 2, zb + fr, zt - fr, dA, dB - 0.005, top=False, bottom=False)
    for zt_ in transoms:
        fbox(fa, F, u0 + fr, u1 - fr, zt_ - mull / 2, zt_ + mull / 2, dA, dB - 0.005)
    if sill:
        fbox(A(sill_key), F, u0 - 0.05, u1 + 0.05, zb - sill_h, zb + 0.012, -0.06, depth)
    if blind is not None and blind > 0:
        zc = zt - blind * (zt - zb)
        A("blind").poly([P(u0 + 0.02, depth + 0.12, zc), P(u1 - 0.02, depth + 0.12, zc), P(u1 - 0.02, depth + 0.12, zt - 0.02), P(u0 + 0.02, depth + 0.12, zt - 0.02)])
    if curtain:
        A("curtain").poly([P(u0 + 0.02, depth + 0.2, zb + 0.02), P(u1 - 0.02, depth + 0.2, zb + 0.02), P(u1 - 0.02, depth + 0.2, zt - 0.02), P(u0 + 0.02, depth + 0.2, zt - 0.02)])

def blind_frac(i, salt=0):
    h = (i * 7919 + salt * 104729) % 97
    if h % 3 == 0:
        return None
    return 0.15 + 0.6 * ((h * 37) % 11) / 10.0

# ---------------------------------------------------------------- arcs
def circle3(a, b, c):
    ax, ay = a; bx, by = b; cx, cy = c
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    ux = ((ax*ax + ay*ay) * (by - cy) + (bx*bx + by*by) * (cy - ay) + (cx*cx + cy*cy) * (ay - by)) / d
    uy = ((ax*ax + ay*ay) * (cx - bx) + (bx*bx + by*by) * (ax - cx) + (cx*cx + cy*cy) * (bx - ax)) / d
    return (ux, uy), math.hypot(ax - ux, ay - uy)

def arc_pts(cen, r, a0, a1, n):
    return [(cen[0] + r * math.cos(a0 + (a1 - a0) * k / n), cen[1] + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]

def sweep_profile(acc, path, prof, closed=False):
    """Sweep a 2D profile [(d_out, z)] along a polyline path (xy) whose outward side is LEFT of travel.
    Uses mitred joints."""
    n = len(path)
    def nrm(i):
        if closed:
            a = path[(i - 1) % n]; b = path[i]; c = path[(i + 1) % n]
        else:
            a = path[max(i - 1, 0)]; b = path[i]; c = path[min(i + 1, n - 1)]
        def left(p, q):
            dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy) or 1.0
            return (-dy / L, dx / L)
        if i == 0 and not closed: return left(path[0], path[1]), 1.0
        if i == n - 1 and not closed: return left(path[-2], path[-1]), 1.0
        l1 = left(a, b); l2 = left(b, c)
        m = (l1[0] + l2[0], l1[1] + l2[1]); L = math.hypot(*m) or 1.0
        m = (m[0] / L, m[1] / L); cosh = max(0.3, m[0] * l1[0] + m[1] * l1[1])
        return m, 1.0 / cosh
    rings = []
    for i in range(n):
        m, s = nrm(i)
        rings.append([(path[i][0] + m[0] * d * s, path[i][1] + m[1] * d * s, z) for (d, z) in prof])
    segs = range(n if closed else n - 1)
    k = len(prof); dist = 0.0
    for i in segs:
        r0 = rings[i]; r1 = rings[(i + 1) % n]
        L = math.hypot(path[(i + 1) % n][0] - path[i][0], path[(i + 1) % n][1] - path[i][1])
        for j in range(k - 1):
            acc.poly([r0[j], r1[j], r1[j + 1], r0[j + 1]], [(dist, prof[j][1]), (dist + L, prof[j][1]), (dist + L, prof[j + 1][1]), (dist, prof[j + 1][1])])
        dist += L
    if not closed:
        for r in (rings[0], rings[-1]):
            acc.poly(r, [(p[0], p[2]) for p in r])

# ---------------------------------------------------------------- materials
def _bsdf(m):
    m.use_nodes = True
    nt = m.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    out = nt.nodes.new("ShaderNodeOutputMaterial"); b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs[0])
    return nt, b, out

def mat_plain(name, rgb, rough=0.6, metal=0.0, noise=0.0, scale=3.0):
    m = bpy.data.materials.new(name); nt, b, out = _bsdf(m)
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if noise > 0:
        tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 6
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMix"); mr.data_type = "RGBA"
        mr.inputs[6].default_value = (rgb[0] * (1 - noise), rgb[1] * (1 - noise), rgb[2] * (1 - noise), 1)
        mr.inputs[7].default_value = (min(1, rgb[0] * (1 + noise)), min(1, rgb[1] * (1 + noise)), min(1, rgb[2] * (1 + noise)), 1)
        nt.links.new(nz.outputs["Fac"], mr.inputs[0]); nt.links.new(mr.outputs[2], b.inputs["Base Color"])
    m.diffuse_color = (*rgb, 1)
    return m

def mat_brick(name, c1, c2, mortar, bw, bh, msize=0.010, rough=0.85, offset=0.5, bias=0.0, freq=2):
    m = bpy.data.materials.new(name); nt, b, out = _bsdf(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = offset; br.offset_frequency = freq
    br.inputs["Color1"].default_value = (*c1, 1); br.inputs["Color2"].default_value = (*c2, 1)
    br.inputs["Mortar"].default_value = (*mortar, 1)
    br.inputs["Scale"].default_value = 1.0; br.inputs["Mortar Size"].default_value = msize
    br.inputs["Mortar Smooth"].default_value = 0.1; br.inputs["Bias"].default_value = bias
    br.inputs["Brick Width"].default_value = bw; br.inputs["Row Height"].default_value = bh
    nt.links.new(tc.outputs["UV"], br.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.5
    nt.links.new(tc.outputs["UV"], nz.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
    mx.inputs[0].default_value = 0.25
    nt.links.new(br.outputs["Color"], mx.inputs[6]); nt.links.new(nz.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25
    nt.links.new(br.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (*c1, 1)
    return m

def mat_emit(name, rgb, strength=3.0, base=(0.8, 0.8, 0.8)):
    m = bpy.data.materials.new(name); nt, b, out = _bsdf(m)
    b.inputs["Base Color"].default_value = (*base, 1)
    try:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
    except KeyError:
        b.inputs["Emission"].default_value = (*rgb, 1)
    b.inputs["Emission Strength"].default_value = strength
    m.diffuse_color = (*rgb, 1)
    return m

def mat_glass(name, tint=(0.50, 0.57, 0.62), refl=(0.85, 0.88, 0.92), mixbase=0.42, rough=0.02):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (*tint, 1)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs[0].default_value = (*refl, 1); gl.inputs["Roughness"].default_value = rough
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    mth = nt.nodes.new("ShaderNodeMath"); mth.operation = "ADD"; mth.use_clamp = True
    mth.inputs[1].default_value = mixbase
    nt.links.new(lw.outputs["Fresnel"], mth.inputs[0])
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mth.outputs[0], mix.inputs[0]); nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(gl.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    m.diffuse_color = (0.2, 0.25, 0.3, 0.4)
    try:
        m.blend_method = "BLEND"
    except Exception:
        pass
    return m
