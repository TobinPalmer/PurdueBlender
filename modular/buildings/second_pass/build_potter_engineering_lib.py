"""Potter Engineering second pass: geometry + material library (Rossen batch, 2026-12-07).

Imported by modular/buildings/build_potter_engineering_second_pass.py. Pure bpy, no addons.
Geometry is accumulated per named object ("bucket"), then created with from_pydata.
"""
import math

import bpy
from mathutils import Matrix, Vector

BUCKETS = {}
MATS = {}


class Acc:
    def __init__(self, name, evidence):
        self.name, self.evidence = name, evidence
        self.verts, self.faces, self.fmat, self.uvs = [], [], [], []


def bucket(name, evidence="M"):
    if name not in BUCKETS:
        BUCKETS[name] = Acc(name, evidence)
    return BUCKETS[name]


def newell(pts):
    n = Vector((0.0, 0.0, 0.0))
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        n.x += (a.y - b.y) * (a.z + b.z)
        n.y += (a.z - b.z) * (a.x + b.x)
        n.z += (a.x - b.x) * (a.y + b.y)
    return n


def auto_uv(p, n):
    if abs(n.z) > 0.7:
        return (p.x, p.y)
    t = Vector((-n.y, n.x, 0.0))
    if t.length < 1e-9:
        t = Vector((1.0, 0.0, 0.0))
    t.normalize()
    return (p.x * t.x + p.y * t.y, p.z)


def add_poly(acc, pts, mat, uvfn=None):
    pts = [Vector(p) for p in pts]
    n = newell(pts)
    if n.length < 1e-10:
        return
    n.normalize()
    base = len(acc.verts)
    acc.verts.extend([tuple(p) for p in pts])
    acc.faces.append(tuple(range(base, base + len(pts))))
    acc.fmat.append(mat)
    f = uvfn or auto_uv
    acc.uvs.append([f(p, n) for p in pts])


def prism(acc, A, v, mat, mat_fn=None, uvfn=None, caps=True):
    """Extrude planar polygon A (list of 3D points) by vector v. Outward normals."""
    A = [Vector(p) for p in A]
    v = Vector(v)
    if newell(A).dot(v) > 0:
        A = A[::-1]
    B = [p + v for p in A]

    def m(face):
        if mat_fn is None:
            return mat
        nn = newell([Vector(q) for q in face])
        if nn.length > 0:
            nn.normalize()
        return mat_fn(nn) or mat

    if caps:
        add_poly(acc, A, m(A), uvfn)
        add_poly(acc, B[::-1], m(B[::-1]), uvfn)
    k = len(A)
    for i in range(k):
        j = (i + 1) % k
        f = [A[j], A[i], B[i], B[j]]
        add_poly(acc, f, m(f), uvfn)


def box(acc, x0, y0, z0, x1, y1, z1, mat, mat_fn=None):
    if x1 < x0:
        x0, x1 = x1, x0
    if y1 < y0:
        y0, y1 = y1, y0
    if z1 < z0:
        z0, z1 = z1, z0
    if min(x1 - x0, y1 - y0, z1 - z0) < 1e-5:
        return
    prism(acc, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], (0, 0, z1 - z0), mat, mat_fn)


def quad_up(acc, x0, y0, x1, y1, z, mat):
    add_poly(acc, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat)


def quad_down(acc, x0, y0, x1, y1, z, mat):
    add_poly(acc, [(x0, y0, z), (x0, y1, z), (x1, y1, z), (x1, y0, z)], mat)


class Frame:
    """Face frame: P(s, d, z) = O + s*t + d*n (+z). n = (t.y, -t.x) is outward for a CCW outline."""

    def __init__(self, ox, oy, tx, ty):
        L = math.hypot(tx, ty)
        self.O = Vector((ox, oy, 0.0))
        self.t = Vector((tx / L, ty / L, 0.0))
        self.n = Vector((self.t.y, -self.t.x, 0.0))

    def P(self, s, d, z):
        return self.O + self.t * s + self.n * d + Vector((0, 0, z))


def seg_frame(x0, y0, x1, y1):
    F = Frame(x0, y0, x1 - x0, y1 - y0)
    return F, math.hypot(x1 - x0, y1 - y0)


def fbox(acc, F, s0, s1, d0, d1, z0, z1, mat, mat_in=None, mat_out=None):
    if s1 < s0:
        s0, s1 = s1, s0
    if d1 < d0:
        d0, d1 = d1, d0
    if min(s1 - s0, d1 - d0, z1 - z0) < 1e-5:
        return
    A = [F.P(s0, d0, z0), F.P(s1, d0, z0), F.P(s1, d1, z0), F.P(s0, d1, z0)]
    fn = None
    if mat_in or mat_out:
        nvec = F.n

        def fn(nn):
            c = nn.dot(nvec)
            if mat_in and c < -0.9:
                return mat_in
            if mat_out and c > 0.9:
                return mat_out
            return None
    prism(acc, A, (0, 0, z1 - z0), mat, fn)


def fprism_dz(acc, F, poly, s0, s1, mat, mat_fn=None):
    """Polygon in (d, z) extruded along s from s0 to s1."""
    A = [F.P(s0, d, z) for d, z in poly]
    prism(acc, A, F.t * (s1 - s0), mat, mat_fn)


def fprism_sz(acc, F, poly, d0, d1, mat):
    """Polygon in (s, z) extruded along d from d0 to d1."""
    A = [F.P(s, d0, z) for s, z in poly]
    prism(acc, A, F.n * (d1 - d0), mat)


def fquad(acc, F, s0, s1, d, z0, z1, mat, outward=True):
    pts = [F.P(s0, d, z0), F.P(s1, d, z0), F.P(s1, d, z1), F.P(s0, d, z1)]
    if newell([Vector(p) for p in pts]).dot(F.n) < 0:
        pts = pts[::-1]
    if not outward:
        pts = pts[::-1]
    add_poly(acc, pts, mat)


def stair_flight(acc, F, s0, w0, w1, z0, rise, n, g, mat, waist=0.34):
    """Sawtooth flight rising along +s from s0 (bottom riser) with n risers of rise/n, tread g; width d in [w0, w1]."""
    h = rise / n
    pts = [(s0, z0)]
    for i in range(n):
        pts.append((s0 + i * g, z0 + (i + 1) * h))
        if i < n - 1:
            pts.append((s0 + (i + 1) * g, z0 + (i + 1) * h))
    send = s0 + (n - 1) * g
    pts.append((send, z0 + n * h - waist))
    s_star = s0 + max(0.0, (waist - h)) * g / h
    pts.append((s_star, z0))
    fprism_sz(acc, F, pts, w0, w1, mat)


def rects_minus(rect, holes):
    """Axis-aligned rect minus axis-aligned holes -> list of rects (grid decomposition)."""
    x0, y0, x1, y1 = rect
    xs = sorted({x0, x1} | {min(max(h[i], x0), x1) for h in holes for i in (0, 2)})
    ys = sorted({y0, y1} | {min(max(h[i], y0), y1) for h in holes for i in (1, 3)})
    out = []
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            cx, cy = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            if xs[i + 1] - xs[i] < 1e-4 or ys[j + 1] - ys[j] < 1e-4:
                continue
            if any(h[0] < cx < h[2] and h[1] < cy < h[3] for h in holes):
                continue
            out.append((xs[i], ys[j], xs[i + 1], ys[j + 1]))
    # merge along y within the same x column
    out.sort()
    merged = []
    for r in out:
        if merged and abs(merged[-1][0] - r[0]) < 1e-6 and abs(merged[-1][2] - r[2]) < 1e-6 and abs(merged[-1][3] - r[1]) < 1e-6:
            m = merged[-1]
            merged[-1] = (m[0], m[1], m[2], r[3])
        else:
            merged.append(r)
    return merged


# ----------------------------------------------------------------------------------------------
# Materials (procedural, Cycles)
# ----------------------------------------------------------------------------------------------

def _mat(name):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    MATS[name] = m
    return m, nt, out


def _bsdf(nt, color, rough, metal=0.0):
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return b


def plain(name, color, rough=0.6, metal=0.0, noise=0.0, nscale=4.0):
    m, nt, out = _mat(name)
    b = _bsdf(nt, color, rough, metal)
    if noise > 0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = nscale
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs["Factor"].default_value = noise
        mix.inputs[6].default_value = (*color, 1.0)
        mix.inputs[7].default_value = (color[0] * 0.8, color[1] * 0.8, color[2] * 0.8, 1.0)
        nt.links.new(nz.outputs["Fac"], mix.inputs["Factor"])
        nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    nt.links.new(b.outputs[0], out.inputs[0])
    return m


def brick_like(name, c1, c2, mortar, bw, rh, msize, rough, offset=0.5, bump=0.25, metal=0.0):
    m, nt, out = _mat(name)
    b = _bsdf(nt, c1, rough, metal)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = offset
    br.offset_frequency = 2
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = msize
    br.inputs["Brick Width"].default_value = bw
    br.inputs["Row Height"].default_value = rh
    br.inputs["Color1"].default_value = (*c1, 1.0)
    br.inputs["Color2"].default_value = (*c2, 1.0)
    br.inputs["Mortar"].default_value = (*mortar, 1.0)
    nt.links.new(tc.outputs["UV"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    if bump > 0:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.invert = True
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.01
        nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs[0])
    return m


def precast(name, color):
    m, nt, out = _mat(name)
    b = _bsdf(nt, color, 0.82)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.5
    nz.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (*color, 1.0)
    mix.inputs[7].default_value = (color[0] * 0.9, color[1] * 0.9, color[2] * 0.88, 1.0)
    nt.links.new(nz.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    nz2 = nt.nodes.new("ShaderNodeTexNoise")
    nz2.inputs["Scale"].default_value = 45.0
    nt.links.new(tc.outputs["Object"], nz2.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.06
    nt.links.new(nz2.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs[0])
    return m


def glass(name, tint=(0.42, 0.45, 0.45), base=0.3, span=0.6):
    m, nt, out = _mat(name)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (*tint, 1.0)
    gl = _bsdf(nt, (0.01, 0.012, 0.012), 0.04)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.2
    ma = nt.nodes.new("ShaderNodeMath")
    ma.operation = "MULTIPLY_ADD"
    ma.inputs[1].default_value = span
    ma.inputs[2].default_value = base
    nt.links.new(lw.outputs["Fresnel"], ma.inputs[0])
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(ma.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(gl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    return m


def emission(name, color, strength):
    m, nt, out = _mat(name)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1.0)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def terrazzo(name):
    m, nt, out = _mat(name)
    b = _bsdf(nt, (0.42, 0.40, 0.36), 0.28)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vz = nt.nodes.new("ShaderNodeTexVoronoi")
    vz.inputs["Scale"].default_value = 90.0
    nt.links.new(tc.outputs["Object"], vz.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.interpolation = "CONSTANT"
    e = cr.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.40, 0.38, 0.34, 1)
    e[1].position, e[1].color = 0.80, (0.62, 0.60, 0.55, 1)
    e3 = e.new(0.92)
    e3.color = (0.16, 0.15, 0.14, 1)
    nt.links.new(vz.outputs["Color"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(b.outputs[0], out.inputs[0])
    return m


def checker(name, c1, c2, scale, rough):
    m, nt, out = _mat(name)
    b = _bsdf(nt, c1, rough)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ch = nt.nodes.new("ShaderNodeTexChecker")
    ch.inputs["Scale"].default_value = scale
    ch.inputs["Color1"].default_value = (*c1, 1)
    ch.inputs["Color2"].default_value = (*c2, 1)
    nt.links.new(tc.outputs["UV"], ch.inputs["Vector"])
    nt.links.new(ch.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(b.outputs[0], out.inputs[0])
    return m


def make_materials():
    brick_like("POTR_SP_Brick_RedBrown", (0.25, 0.072, 0.045), (0.19, 0.058, 0.038), (0.40, 0.38, 0.34), 0.203, 0.0677, 0.012, 0.85)
    precast("POTR_SP_Precast_Cream", (0.60, 0.56, 0.47))
    precast("POTR_SP_Precast_Coping", (0.56, 0.53, 0.45))
    glass("POTR_SP_Glass_Window")
    glass("POTR_SP_Glass_Storefront", (0.50, 0.53, 0.53), 0.25, 0.6)
    plain("POTR_SP_Frame_DarkBronze", (0.035, 0.028, 0.022), 0.4, 0.6)
    plain("POTR_SP_Roof_Membrane", (0.42, 0.42, 0.41), 0.9, 0, 0.3, 0.5)
    brick_like("POTR_SP_RedMetal_StandingSeam", (0.33, 0.045, 0.035), (0.33, 0.045, 0.035), (0.22, 0.03, 0.025), 100.0, 0.40, 0.02, 0.45, 0.0, 0.3, 0.3)
    plain("POTR_SP_Concrete", (0.45, 0.44, 0.41), 0.9, 0, 0.25, 3)
    plain("POTR_SP_Concrete_Foundation", (0.33, 0.32, 0.30), 0.95, 0, 0.3, 3)
    plain("POTR_SP_Bollard_Yellow", (0.80, 0.55, 0.02), 0.45)
    plain("POTR_SP_Rail_Metal", (0.10, 0.10, 0.11), 0.4, 0.8)
    plain("POTR_SP_Equipment", (0.50, 0.52, 0.53), 0.5, 0.4)
    plain("POTR_SP_Planting", (0.05, 0.10, 0.035), 0.9, 0, 0.5, 6)
    plain("POTR_SP_Mulch", (0.07, 0.045, 0.03), 1.0)
    plain("POTR_SP_Interior_Wall", (0.66, 0.64, 0.58), 0.9)
    terrazzo("POTR_SP_Interior_Terrazzo")
    checker("POTR_SP_Interior_VCT", (0.55, 0.54, 0.50), (0.46, 0.46, 0.43), 1.64, 0.5)
    plain("POTR_SP_Interior_Carpet", (0.10, 0.11, 0.14), 1.0, 0, 0.4, 40)
    brick_like("POTR_SP_Interior_AcousticCeiling", (0.74, 0.74, 0.71), (0.72, 0.72, 0.69), (0.42, 0.42, 0.42), 1.22, 0.61, 0.012, 0.95, 0.0, 0.0)
    emission("POTR_SP_Interior_LightPanel", (1.0, 0.97, 0.90), 3.0)
    plain("POTR_SP_Interior_Wood", (0.33, 0.19, 0.09), 0.5)
    plain("POTR_SP_Interior_Furniture_Dark", (0.05, 0.05, 0.055), 0.6)
    plain("POTR_SP_Interior_Metal_Grey", (0.40, 0.41, 0.42), 0.45, 0.5)
    plain("POTR_SP_Interior_LabTop_Black", (0.02, 0.02, 0.02), 0.25)
    plain("POTR_SP_Interior_Screen", (0.85, 0.85, 0.84), 0.9)
    plain("POTR_SP_Interior_Monitor", (0.01, 0.01, 0.012), 0.15)
    plain("POTR_SP_Interior_Upholstery_Blue", (0.04, 0.09, 0.17), 0.8)
    plain("POTR_SP_Interior_Upholstery_Rust", (0.30, 0.10, 0.05), 0.8)
    plain("POTR_SP_Interior_StairConcrete", (0.50, 0.49, 0.46), 0.8)
    plain("POTR_SP_Interior_SteelDeck", (0.30, 0.31, 0.32), 0.5, 0.6)
    plain("POTR_SP_Interior_ElevatorSteel", (0.60, 0.60, 0.62), 0.25, 1.0)
    plain("POTR_SP_Interior_AHU", (0.55, 0.57, 0.58), 0.45, 0.5)
    plain("POTR_SP_Interior_Shelving", (0.55, 0.56, 0.52), 0.5, 0.3)
    plain("POTR_SP_Interior_Books", (0.25, 0.14, 0.08), 0.8, 0, 0.8, 30)
    plain("POTR_SP_Interior_Cabinet", (0.42, 0.35, 0.25), 0.6)
    plain("POTR_SP_Interior_DoorWood", (0.30, 0.17, 0.08), 0.5)
    plain("POTR_SP_Interior_Restroom_Partition", (0.45, 0.47, 0.50), 0.4, 0.2)
    plain("POTR_SP_Interior_Porcelain", (0.85, 0.85, 0.83), 0.2)
    plain("POTR_SP_Interior_DonorWall", (0.20, 0.13, 0.07), 0.4)
    plain("POTR_SP_Interior_Plant", (0.04, 0.12, 0.03), 0.8)


def finalize(coll, root):
    made = []
    for name, acc in BUCKETS.items():
        if not acc.faces:
            continue
        me = bpy.data.meshes.new(name)
        me.from_pydata(acc.verts, [], acc.faces)
        names = []
        for mname in acc.fmat:
            if mname not in names:
                names.append(mname)
        for mname in names:
            me.materials.append(MATS[mname])
        idx = {n: i for i, n in enumerate(names)}
        me.polygons.foreach_set("material_index", [idx[m] for m in acc.fmat])
        uvl = me.uv_layers.new(name="UVMap")
        flat = []
        for f in acc.uvs:
            for u, v in f:
                flat.extend((u, v))
        uvl.data.foreach_set("uv", flat)
        me.validate(clean_customdata=False)
        me.update()
        ob = bpy.data.objects.new(name, me)
        coll.objects.link(ob)
        ob.parent = root
        ob.matrix_parent_inverse = Matrix.Identity(4)
        ob["rossen_sp_evidence"] = acc.evidence
        made.append(ob)
    return made
